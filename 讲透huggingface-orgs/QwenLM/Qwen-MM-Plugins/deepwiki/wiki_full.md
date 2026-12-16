# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)
- [docs/assets/architecture.svg](docs/assets/architecture.svg)

</details>



Qwen-MM-Plugins is an open-source platform providing native multimodal capabilities to AI agents via **Agent Skills** and **Model Context Protocol (MCP) Tools**. It allows any compatible agent harness to perform high-fidelity vision tasks, long-video reasoning, 3D modeling, and media generation using the Qwen family of models.

The project is structured as a collection of independent **capabilities**, each residing in `src/capabilities/` [AGENTS.md:7-7](). Each capability can contain a natural language "Skill" definition and a programmatic MCP server [README.md:19-19]().

### Modular Architecture

The system follows a two-tier architecture designed to bridge the gap between an LLM's reasoning and the local execution environment.

1.  **Agent Skills**: Markdown-based instructions (`SKILL.md`) and reference materials that teach the agent how to reason about a specific domain (e.g., how to build a 3D scene in Blender) [AGENTS.md:51-51]().
2.  **MCP Servers**: Python-based servers that expose local tools (FFmpeg, Blender, FreeCAD) or remote APIs (DashScope, Serper) to the agent using the Model Context Protocol [AGENTS.md:9-15]().

#### System Connectivity Diagram
This diagram illustrates how natural language skills and programmatic MCP servers interact within the codebase to provide capabilities to a harness.

```mermaid
graph TD
    subgraph "Natural Language Space"
        [Skill_Definition] --> |"SKILL.md"| [Agent_Harness]
        [References] --> |"references/"| [Agent_Harness]
    end

    subgraph "Code Entity Space"
        [Agent_Harness] --> |"JSON-RPC (stdio)"| [mcp_framework.py]
        [mcp_framework.py] --> |"auto-discovery"| [Capability_Package]
        
        subgraph "Capability_Package (e.g., qwen_mm_plugins_core)"
            [__init__.py:SPECS] --> [Tool_Registry]
            [Tool_Registry] --> [readers/image.py]
            [Tool_Registry] --> [apis/vision_chat.py]
        end
        
        [Capability_Package] --> |"uses"| [src/shared/]
        [src/shared/] --> [api_openai.py]
        [src/shared/] --> [api_dashscope.py]
    end

    [Agent_Harness] -.-> |"Harnesses: Claude Code, Qwen Code, Codex"| [Harness_Types]
```
**Sources:** [AGENTS.md:48-81](), [mcp_framework.py:1-20](), [README.md:32-35]()

### The Six Capabilities

The platform currently ships with six production-ready capabilities. Each can be installed independently via the marketplace [README.md:23-31]().

| Capability | Purpose | Key Components |
| :--- | :--- | :--- |
| **Core** | Foundational vision & web search | `readers/`, `renderers/`, `apis/` [AGENTS.md:9-9]() |
| **Video Memory** | Reasoning over long videos (1h+) | `toolkit.py`, `schema.py`, `embeddings.py` [AGENTS.md:10-10]() |
| **Video Edit** | Media generation and editing | `shared.api_dashscope`, `ffmpeg` workflows [AGENTS.md:11-11]() |
| **Blender** | 3D modeling and rendering | `vendor/addon.py`, `execute_blender_code` [AGENTS.md:12-12]() |
| **FreeCAD** | Parametric CAD and FEM analysis | `FreeCADMCP` addon, `CalculiX` [AGENTS.md:13-13]() |
| **Edu-Agent** | Tutorial video generation | `hyperframes`, `Qwen-TTS` (Skill-only) [AGENTS.md:14-14]() |

**Sources:** [.claude-plugin/marketplace.json:5-36](), [AGENTS.md:9-15]()

### How Skills and MCP Servers Work Together

Capabilities are delivered through a "Skill + Server" package. The **Skill** provides the mental model and workflow, while the **MCP Server** provides the "hands" to execute actions.

For example, in the **Video Memory** capability:
- The **Skill** (`src/capabilities/video-memory/skill/`) contains the mandatory logic: if a user asks about a video, the agent *must* build or query memory instead of extracting random frames [AGENTS.md:17-25]().
- The **MCP Server** (`src/capabilities/video-memory/qwen_mm_plugins_video_memory/`) provides the `search_nodes` and `get_summary` tools to perform the actual retrieval [AGENTS.md:67-67]().

#### Code Interaction Diagram
The following diagram maps the logical components of a capability to their specific implementation files.

```mermaid
graph LR
    subgraph "Capability: qwen-mm-plugins-video-memory"
        [Skill_Layer] --> |"Logic & Policy"| [AGENTS.md:17-25]
        [Skill_Layer] --> |"Pipeline"| [src/capabilities/video-memory/skill/script/build_memory/]
        
        [MCP_Server_Layer] --> |"Tool Definitions"| [src/capabilities/video-memory/qwen_mm_plugins_video_memory/__init__.py]
        [MCP_Server_Layer] --> |"Implementation"| [src/capabilities/video-memory/qwen_mm_plugins_video_memory/toolkit.py]
        
        [MCP_Server_Layer] -.-> |"Registration"| [.claude-plugin/marketplace.json]
    end
```
**Sources:** [AGENTS.md:60-72](), [.claude-plugin/marketplace.json:12-15]()

### Next Steps

For detailed information on setting up and using Qwen-MM-Plugins, refer to the following child pages:

*   **[Installation & Configuration](#1.1)**: Learn how to use the `install.sh` script, configure `~/.qwen-mm-plugins/config`, and register plugins in various harnesses like Claude Code or Gemini CLI.
*   **[Core Concepts: Skills, MCP Servers & Harnesses](#1.2)**: A deep dive into the plugin manifest formats (`.mcp.json`, `.claude-plugin/plugin.json`), the `SYSTEM_DEPS` engine, and the relationship between agent harnesses and MCP transports.

---

# Page: Installation & Configuration

# Installation & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/en/installation.md](docs/en/installation.md)
- [docs/zh/installation.md](docs/zh/installation.md)
- [install.sh](install.sh)
- [pyproject.toml](pyproject.toml)

</details>



Qwen-MM-Plugins provides a unified installation and configuration experience across various agent harnesses. Each capability consists of two components: a **Skill** (which provides the model with system prompts and tool definitions) and an optional **MCP Server** (the executable backend providing the tools) [README.md:17-19]().

## Installation Workflow

The project supports three primary installation paths: the guided interactive installer, marketplace-based installation for supported harnesses, and manual registration for non-marketplace environments.

### 1. Recommended: Guided Installer (`install.sh`)
The `install.sh` script is the primary entry point for managing plugins. It handles installation, configuration of API keys, system dependency verification, and uninstallation [install.sh:9-12]().

**Usage:**
```bash
curl -fsSL https://raw.githubusercontent.com/QwenLM/Qwen-MM-Plugins/main/install.sh | bash
```

The installer iterates through a catalog of capabilities defined in `CAP_ITEMS` [install.sh:26-32]() and supports two integration models:
*   **Marketplace Harnesses:** Claude Code, Codex, Qoder, and OpenClaw. These use native `plugin install` verbs [install.sh:44]().
*   **Config Harnesses:** Qwen Code and Gemini CLI. These use native verbs like `extensions install` or `mcp add` + `skills install` [install.sh:45]().

### 2. Marketplace Installation
For harnesses with native marketplace support, the plugins can be added by pointing to the repository URL [README.md:60-76]().

| Harness | Command Example |
| :--- | :--- |
| **Claude Code** | `claude plugin marketplace add <URL>` then `claude plugin install qwen-mm-plugins-<cap>@qwen-mm-plugins` |
| **Codex** | `codex plugin marketplace add <URL>` then `codex plugin add qwen-mm-plugins-<cap>@qwen-mm-plugins` |
| **Qwen Code** | `qwen extensions install <URL>:qwen-mm-plugins-<cap> --consent` |

### 3. Manual Harness Registration
For environments like `opencode`, `pi`, or `QwenPaw`, registration requires manually linking the skill directory and adding the MCP server to the harness configuration file [docs/en/installation.md:20-22]().

**Data Flow: Manual Registration**
The diagram below illustrates how a manual installation maps local code entities to the harness environment.

"Manual Registration Data Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Prompt: 'Summarize this video'"]
    end

    subgraph "Code Entity Space"
        subgraph "Repository Structure"
            SkillDir["src/capabilities/<cap>/skill/"]
            MCPEntry["qwen-mm-plugins-<cap> (Entry Point)"]
        end

        subgraph "Harness Environment (~/.claude/ or ~/.config/)"
            HarnessSkill["Harness Skill Link"]
            HarnessConfig["mcpServers Configuration"]
        end
        
        PyProject["pyproject.toml [project.scripts]"]
    end

    SkillDir -- "Symbolic Link" --> HarnessSkill
    MCPEntry -- "Referenced in" --> HarnessConfig
    PyProject -- "Defines" --> MCPEntry
    User -- "Triggers" --> HarnessSkill
    HarnessSkill -- "Calls Tool via" --> HarnessConfig
```
Sources: [docs/en/installation.md:31-42](), [pyproject.toml:71-77]()

---

## Configuration (`~/.qwen-mm-plugins/config`)

The project uses a shared configuration file located at `~/.qwen-mm-plugins/config` [install.sh:21-22](). This allows both CLI and GUI-based harnesses to share a single source of truth for API keys and environment settings [README.md:42-43]().

### Key Configuration Fields
The configuration is categorized into functional groups defined in `CONFIG_GROUPS` [install.sh:89]().

| Group | Variables | Purpose |
| :--- | :--- | :--- |
| **Credentials** | `DASHSCOPE_API_KEY`, `SERPER_API_KEY` | Authentication for vision, OCR, ASR, and web search [install.sh:56-58](). |
| **Directories** | `QWEN_MM_CACHE`, `QWEN_MM_MAX_TOTAL_FRAMES` | Resource limits and artifact caching [install.sh:61-63](). |
| **OSS Storage** | `OSS_AK`, `OSS_SK`, `OSS_BUCKET` | Used to serve large media files via signed URLs [install.sh:69-72](). |
| **Hosts** | `BLENDER_BINARY`, `FREECAD_BINARY` | Paths and ports for 3D/CAD thin-client communication [install.sh:79-84](). |

### Configuration Logic
The shared library `src/shared/env.py` manages variable resolution. It prioritizes the shell environment, then falls back to the `~/.qwen-mm-plugins/config` file.

**Implementation Mapping**
"Configuration Resolution Strategy"
```mermaid
graph LR
    subgraph "Natural Language Space"
        APIKey["API Credentials"]
        Storage["Cloud Storage"]
    end

    subgraph "Code Entity Space"
        EnvPy["src/shared/env.py"]
        ConfigSpec["install.sh: CONFIG_SPEC"]
        ConfigFile["~/.qwen-mm-plugins/config"]
        SystemEnv["OS Environment Variables"]
    end

    APIKey --> ConfigSpec
    Storage --> ConfigSpec
    ConfigSpec -- "Writes to" --> ConfigFile
    SystemEnv -- "1st Priority" --> EnvPy
    ConfigFile -- "2nd Priority" --> EnvPy
```
Sources: [install.sh:55-88](), [README.md:93-94]()

---

## Dependency Profiles

Dependencies are managed via `uvx` using isolated profiles defined in `pyproject.toml`. Users do not need to manually run `pip install` for Python dependencies; they are fetched on first launch [README.md:84]().

### Python Extras
The `[project.optional-dependencies]` section defines the following profiles [pyproject.toml:47-69]():
*   `core`: Includes `api` (OpenAI, DashScope) and `viz` (PDF, SVG, LaTeX, 3D renderers).
*   `memory`: Adds `video-memory` graph-memory support.
*   `all`: Installs all capabilities including `blender` and `freecad` clients.

### System Dependencies
Certain capabilities require external binaries that must be installed via the system package manager (e.g., `apt` or `brew`) [docs/en/installation.md:157-166]().

| Tool | Capability Requirement |
| :--- | :--- |
| `ffmpeg` | Video/Audio reading, video-memory, video-edit |
| `libreoffice` | Visualizing Office/DrawIO documents |
| `texlive` | Rendering LaTeX |
| `chromium` | Web screenshots via Playwright |

### Verification
The installer provides a diagnostic command to check for missing system tools:
```bash
bash install.sh verify
```
This command invokes the `--check-system` flag on the MCP servers, which uses the `SYSTEM_DEPS` engine in the framework to report status [README.md:84](), [docs/en/installation.md:169]().

Sources: [pyproject.toml:47-69](), [docs/en/installation.md:151-166](), [install.sh:7]()

---

# Page: Core Concepts: Skills, MCP Servers & Harnesses

# Core Concepts: Skills, MCP Servers & Harnesses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [src/capabilities/core/.claude-plugin/plugin.json](src/capabilities/core/.claude-plugin/plugin.json)
- [src/capabilities/core/.codex-plugin/plugin.json](src/capabilities/core/.codex-plugin/plugin.json)
- [src/capabilities/core/.mcp.json](src/capabilities/core/.mcp.json)

</details>



This page details the technical architecture of Qwen-MM-Plugins, focusing on the two-tier capability model, the plugin manifest structure, and how various agent harnesses consume these components to provide multimodal intelligence.

## The Two-Tier Model: Agent Skills vs. MCP Servers

Qwen-MM-Plugins operates on a hybrid architecture where each "Capability" is composed of two distinct but complementary layers: the **Agent Skill** (Natural Language Space) and the **MCP Server** (Code/Tool Space).

### 1. Agent Skill (The "Brain")
An Agent Skill is a set of high-level instructions, workflows, and reference materials that guide an LLM on *how* and *when* to use specific tools. It bridges the gap between a user's vague intent (e.g., "Summarize this 2-hour video") and the precise sequence of tool calls required to fulfill it.
*   **Location:** Typically found in a `skill/` directory within a capability folder [AGENTS.md:49-51]().
*   **Key File:** `SKILL.md` (or `README.md` in some contexts), which contains the system prompts and behavioral constraints [AGENTS.md:51]().
*   **Mandatory Usage:** For complex tasks like long-video QA, the `qwen-mm-plugins-video-memory` skill is mandatory to prevent the agent from attempting inefficient manual frame extraction [AGENTS.md:17-25]().

### 2. MCP Server (The "Hands")
The Model Context Protocol (MCP) server is the execution engine. It exposes a set of programmatic "Tools" that the agent can call.
*   **Location:** A Python package directory (e.g., `qwen_mm_plugins_core/`) [AGENTS.md:52]().
*   **Interface:** Every server implements a standard entry point via `__main__.py` which calls `mcp_framework.run_main` [AGENTS.md:54]().
*   **Registry:** Tools are registered using a `TOOL` dictionary and a `handle` function pattern, which the `mcp_framework.build_registry` function discovers [AGENTS.md:53]().

### Diagram: Two-Tier Capability Flow
This diagram illustrates how a user request flows through the Skill layer into the Code Entity space of the MCP Server.

"User Intent to Tool Execution"
```mermaid
graph TD
    subgraph "Natural Language Space (Agent Skill)"
        A["User Prompt"] --> B["SKILL.md Instructions"]
        B --> C["Workflow Decision"]
    end

    subgraph "Code Entity Space (MCP Server)"
        C -- "JSON-RPC Call" --> D["mcp_framework.py:serve()"]
        D --> E["Tool Registry (SPECS)"]
        E --> F["handle_tool_call()"]
        F --> G["src/shared/ Library"]
    end

    subgraph "Physical Execution"
        G --> H["ffmpeg / DashScope / Blender"]
    end
```
**Sources:** [AGENTS.md:45-81](), [src/capabilities/core/.claude-plugin/plugin.json:5-11]()

---

## Capabilities and Manifests

A **Capability** is a modular unit of functionality. The project currently supports six primary capabilities [AGENTS.md:9-15]():
1.  `core`: Vision, OCR, and document rendering.
2.  `video-memory`: Long-video graph-based retrieval.
3.  `video-edit`: DashScope generation and ffmpeg editing.
4.  `blender`: 3D modeling via live Blender integration.
5.  `freecad`: Parametric CAD via XML-RPC.
6.  `edu-agent`: Educational video generation (Skill-only).

### Plugin Manifests
Manifest files define how a capability is registered within an agent harness.

| File | Role | Harness |
| :--- | :--- | :--- |
| `.claude-plugin/plugin.json` | Defines skills and MCP server commands [src/capabilities/core/.claude-plugin/plugin.json:1-12]() | Claude Code |
| `.codex-plugin/plugin.json` | Maps to skills and references MCP config [src/capabilities/core/.codex-plugin/plugin.json:1-7]() | Codex |
| `.mcp.json` | Defines the specific `uvx` or `python` command to launch the server [src/capabilities/core/.mcp.json:1-12]() | General MCP Clients |
| `marketplace.json` | Global registry for all plugins in the repo [.claude-plugin/marketplace.json:1-37]() | Multi-plugin installers |

**Sources:** [src/capabilities/core/.claude-plugin/plugin.json:1-13](), [src/capabilities/core/.mcp.json:1-13](), [.claude-plugin/marketplace.json:5-36]()

---

## Harness Consumption & Data Flow

Agent harnesses (like Claude Code, Qwen Code, or Gemini CLI) consume these plugins by reading the manifests and initializing the MCP servers as subprocesses.

### Execution Lifecycle
1.  **Registration:** The harness reads `.claude-plugin/plugin.json` to find the `mcpServers` definition [src/capabilities/core/.claude-plugin/plugin.json:6-11]().
2.  **Initialization:** The harness executes the command (usually `uvx` with a specific extra like `[core]`) [src/capabilities/core/.mcp.json:4-9]().
3.  **Discovery:** The harness sends a `tools/list` request. The server's `__init__.py` uses `mcp_framework.build_registry()` to return the tool schemas [AGENTS.md:53]().
4.  **Interaction:** The agent (LLM) selects a tool based on the `SKILL.md` context. The harness sends a JSON-RPC request to the server's `stdio` [AGENTS.md:38]().

### Diagram: Harness to Code Entity Mapping
This diagram shows the mapping between harness configuration and the underlying Python code entities.

"Harness Configuration to Code Mapping"
```mermaid
graph LR
    subgraph "Harness Config (.mcp.json)"
        CMD["command: uvx"]
        ARG["args: qwen-mm-plugins-core"]
    end

    subgraph "Python Package (src/capabilities/core/)"
        ARG --> ENTRY["__main__.py:run_main()"]
        ENTRY --> REG["__init__.py:SPECS"]
        REG --> TOOL["tools/ (handle functions)"]
    end

    subgraph "Shared Infrastructure"
        TOOL --> FRAME["mcp_framework.py"]
        TOOL --> SH["src/shared/"]
    end
```
**Sources:** [AGENTS.md:31-38](), [src/capabilities/core/.mcp.json:1-12](), [AGENTS.md:52-54]()

### Key Functions and Classes
*   `mcp_framework.run_main()`: The standard entry point for all servers, handling signal interrupts and stdio transport [AGENTS.md:81]().
*   `mcp_framework.build_registry()`: Scans the capability package for `TOOL` dictionaries and `handle` functions to register with FastMCP [AGENTS.md:53]().
*   `shared.api_openai`: Provides OpenAI-compatible chat clients for vision tasks [AGENTS.md:57]().
*   `shared.api_dashscope`: Handles asynchronous generation for video and image editing [AGENTS.md:75]().

**Sources:** [AGENTS.md:80-81](), [AGENTS.md:57](), [AGENTS.md:75]()

---

# Page: MCP Framework

# MCP Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)

</details>



The **MCP Framework** is the unifying engine that powers all Model Context Protocol (MCP) servers in the Qwen-MM-Plugins repository. It provides a standardized way to define tools, handle system dependencies, and execute servers across different capabilities such as vision, 3D modeling, and video memory.

By centralizing tool discovery and schema normalization in `mcp_framework.py`, the repository ensures that all plugins behave consistently when consumed by harnesses like Claude Code or Qwen Code [src/mcp_framework.py:1-10]().

### Framework Architecture

The framework acts as a bridge between the high-level tool definitions in each capability and the underlying MCP transport layer (FastMCP).

**Natural Language to Code Mapping**
| Concept | Code Entity | Role |
| :--- | :--- | :--- |
| **Tool Definition** | `TOOL` dict | Metadata for the LLM (name, description, parameters). |
| **Tool Logic** | `handle()` function | The actual Python code executed when a tool is called. |
| **Registry** | `build_registry()` | Auto-discovery mechanism for all tools in a package. |
| **Dependency Check** | `SYSTEM_DEPS` | Declarative list of required binaries (e.g., `ffmpeg`). |
| **Execution** | `run_main()` | The entry point for starting the stdio server. |

Sources: [src/mcp_framework.py:11-81](), [src/capabilities/example/qwen_mm_plugins_example/__init__.py:8-15]()

### Core Components

The framework is divided into two primary layers: the execution logic and a shared utility library.

#### 1. Tool Registry & Server Execution
Every MCP server in this project follows a strict structural pattern. Instead of manual registration, the framework uses `build_registry()` to scan capability packages for a standard `SPECS` list. This list contains modules that define a `TOOL` dictionary and a `handle` function. 

The framework also handles:
*   **Schema Normalization**: Converting Pydantic models or dictionaries into JSON Schema for the MCP protocol.
*   **Diagnostics**: The `--check-system` flag allows users to verify if all required system binaries and environment variables are present before running the server.
*   **Async Loop**: Managing the `anyio` event loop for high-performance tool execution.

For details, see [mcp_framework.py: Tool Registry & Server Execution](#2.1).

Sources: [src/mcp_framework.py:20-150](), [src/capabilities/core/qwen_mm_plugins_core/__init__.py:10-30]()

#### 2. Shared Library (`src/shared/`)
While `mcp_framework.py` manages the protocol and lifecycle, `src/shared/` provides the "muscles" for the tools. This library contains reusable modules for:
*   **Media Processing**: FFmpeg wrappers for video and PIL-based image handling.
*   **API Clients**: Unified interfaces for OpenAI-compatible models and DashScope generation.
*   **Environment**: Centralized configuration management via `~/.qwen-mm-plugins/config`.

For details, see [Shared Library (src/shared/)](#2.2).

Sources: [src/shared/env.py:1-20](), [src/shared/video.py:1-50](), [src/shared/api_dashscope.py:1-30]()

### System Workflow

The following diagram illustrates how the `mcp_framework.py` coordinates between a capability's tools and the MCP Host (e.g., Claude Desktop).

**Tool Discovery and Execution Flow**
```mermaid
graph TD
    subgraph "Code Entity Space"
        A["mcp_framework.run_main()"] --> B["build_registry(SPECS)"]
        B --> C["FastMCP.tool()"]
        C --> D["tool_schema() normalization"]
    end

    subgraph "Natural Language Space"
        Host["MCP Host (Claude/Qwen)"] -- "tools/call" --> E["handle(**params)"]
        E -- "uses" --> Lib["src/shared/ utilities"]
    end

    subgraph "Diagnostics"
        F["--check-system"] --> G["SYSTEM_DEPS check"]
    end
```
Sources: [src/mcp_framework.py:192-250](), [src/capabilities/example/qwen_mm_plugins_example/__main__.py:1-10]()

### Standard Server Structure
All capabilities (e.g., `core`, `blender`, `video-memory`) implement this interface to ensure compatibility with the framework:

| File | Purpose | Framework Interaction |
| :--- | :--- | :--- |
| `__init__.py` | Defines `SPECS` and `SYSTEM_DEPS`. | Imported by `run_main` to discover tools. |
| `__main__.py` | Calls `mcp_framework.run_main()`. | Standardized entry point for all servers. |
| `tools/` | Contains individual tool modules. | Each module must expose `TOOL` and `handle`. |

Sources: [src/capabilities/core/qwen_mm_plugins_core/__init__.py:1-40](), [src/capabilities/core/qwen_mm_plugins_core/__main__.py:1-10]()

---

# Page: mcp_framework.py: Tool Registry & Server Execution

# mcp_framework.py: Tool Registry & Server Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



The `src/mcp_framework.py` module serves as the standardized backbone for all Model Context Protocol (MCP) servers in the Qwen-MM-Plugins ecosystem [src/mcp_framework.py:1-81](). It provides a unified interface for tool discovery, schema normalization, system dependency checking, and server lifecycle management, ensuring that every capability (e.g., `core`, `video-memory`, `blender`) behaves consistently when consumed by an agent harness like Claude Code or Qwen Code [src/mcp_framework.py:243-324]().

## Tool Discovery & Registry Pattern

The framework utilizes an auto-discovery pattern that allows capability packages to define tools as simple Python dictionaries and handler functions without manual registration boilerplate.

### build_registry() and SPECS
The `build_registry()` function iterates through a capability's `SPECS` list [src/mcp_framework.py:243-243](). Each entry in `SPECS` typically contains:
*   **TOOL**: A dictionary defining the tool's name, description, and input schema (often using Pydantic) [src/capabilities/example/qwen_mm_plugins_example/tools/echo.py:6-14]().
*   **handle**: An asynchronous function that executes the tool logic [src/capabilities/example/qwen_mm_plugins_example/tools/echo.py:17-19]().

### Tool Schema Normalization
To ensure compatibility with the MCP specification, `tool_schema()` converts Pydantic models into standard JSON Schema [src/mcp_framework.py:223-241](). It strips internal Pydantic metadata and ensures that the `description` field is correctly mapped for the LLM to understand the tool's purpose [src/mcp_framework.py:234-237]().

### Tool Registration Flow
The following diagram illustrates how a tool defined in a capability is discovered and registered by the framework.

**Diagram: Tool Discovery and Registration**
```mermaid
graph TD
    subgraph "Capability Package (e.g. core)"
        INIT["__init__.py"] -- "contains" --> SPECS["SPECS List"]
        SPECS -- "references" --> TOOL_DEF["TOOL (Dict)"]
        SPECS -- "references" --> HANDLER["handle (Async Func)"]
    end

    subgraph "mcp_framework.py"
        REG["build_registry(mcp, specs)"]
        NORM["tool_schema(pydantic_model)"]
    end

    INIT -- "calls" --> REG
    REG -- "processes each spec" --> NORM
    NORM -- "returns JSON Schema" --> REG
    REG -- "mcp.tool()" --> FAST_MCP["FastMCP Server Instance"]
```
**Sources:** [src/mcp_framework.py:223-261](), [src/capabilities/example/qwen_mm_plugins_example/__init__.py:10-25]()

## Server Execution Loop

The execution of an MCP server is managed through `run_main()`, which handles CLI arguments, system diagnostics, and the startup of the `FastMCP` server [src/mcp_framework.py:326-368]().

### Execution Sequence
1.  **Argument Parsing**: The framework supports flags like `--check-system` for diagnostics and `--version` for metadata [src/mcp_framework.py:330-340]().
2.  **System Check**: If `--check-system` is passed, it executes the `SYSTEM_DEPS` engine to verify external binaries [src/mcp_framework.py:342-345]().
3.  **FastMCP Initialization**: Creates a `FastMCP` instance with the capability's name [src/mcp_framework.py:263-270]().
4.  **AnyIO Loop**: The `serve()` function uses `anyio` to run the server on `stdio` transport, which is the primary communication channel for MCP [src/mcp_framework.py:313-324]().

**Diagram: Server Startup and Execution**
```mermaid
sequenceDiagram
    participant User as CLI / Harness
    participant Main as __main__.py
    participant Framework as mcp_framework.py
    participant FastMCP as mcp.server.fastmcp

    User->>Main: python3 -m capability
    Main->>Framework: run_main(pkg_name, specs, deps, version)
    
    alt --check-system
        Framework->>Framework: check_system_deps(deps)
        Framework-->>User: Print Diagnostic Report
    else standard execution
        Framework->>Framework: build_registry(specs)
        Framework->>Framework: serve(mcp_instance)
        Framework->>FastMCP: run(transport="stdio")
        FastMCP->>User: JSON-RPC over Stdin/Stdout
    end
```
**Sources:** [src/mcp_framework.py:313-368](), [src/capabilities/core/qwen_mm_plugins_core/__main__.py:1-10]()

## SYSTEM_DEPS Engine

A core feature of the framework is the `SYSTEM_DEPS` engine, which manages external non-Python dependencies (e.g., `ffmpeg`, `blender`, `magick`) [src/mcp_framework.py:84-143]().

### Dependency Declaration
Each capability defines a `SYSTEM_DEPS` list of `SysDep` objects [src/mcp_framework.py:84-91](). Each `SysDep` includes:
*   `binary`: The executable name to check in the system PATH [src/mcp_framework.py:85-85]().
*   `flag`: The command to check the version (e.g., `-version`) [src/mcp_framework.py:86-86]().
*   `required`: Boolean indicating if the server can function without it [src/mcp_framework.py:88-88]().
*   `install`: A hint string for the user on how to install the missing tool [src/mcp_framework.py:89-89]().

### Diagnostic Reporting
The `check_system_deps()` function performs the following for each dependency:
1.  Uses `shutil.which` to locate the binary [src/mcp_framework.py:112-113]().
2.  Executes the binary with the provided flag to verify it works [src/mcp_framework.py:121-125]().
3.  Aggregates results into a `SystemReport` [src/mcp_framework.py:146-154]().

| Feature | Description | Code Pointer |
| :--- | :--- | :--- |
| **SysDep Class** | Dataclass for defining external binary requirements. | [src/mcp_framework.py:84-91]() |
| **check_system_deps** | Logic for probing the host OS for required binaries. | [src/mcp_framework.py:104-143]() |
| **--check-system** | CLI flag to trigger the diagnostic report. | [src/mcp_framework.py:330-330]() |

**Sources:** [src/mcp_framework.py:84-154](), [src/mcp_framework.py:330-345]()

## Key Functions Reference

### `serve(mcp: FastMCP)`
Starts the server using the `stdio` transport. It wraps the `mcp.run()` call within an `anyio.run` block to support asynchronous execution and proper signal handling [src/mcp_framework.py:313-324]().

### `run_main(name, version, specs, system_deps, ...)`
The entry point for all MCP servers. It handles:
*   Printing the version and exiting [src/mcp_framework.py:338-340]().
*   Running system diagnostics [src/mcp_framework.py:342-345]().
*   Initializing the `FastMCP` server and registering tools via `build_registry` [src/mcp_framework.py:347-361]().
*   Executing the `on_start` and `list_tools` hooks if provided by the capability [src/mcp_framework.py:356-365]().

### `tool_schema(model: Type[BaseModel])`
A utility that normalizes Pydantic models into a format suitable for MCP tool definitions. It specifically handles the extraction of the `description` attribute from the Pydantic class docstring or fields to populate the tool's metadata [src/mcp_framework.py:223-241]().

**Sources:** [src/mcp_framework.py:223-241](), [src/mcp_framework.py:313-368]()

---

# Page: Shared Library (src/shared/)

# Shared Library (src/shared/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



The `src/shared/` directory contains the foundational utility layer for the Qwen-MM-Plugins ecosystem [CLAUDE.md:80-80](). It provides a set of reusable modules that handle environment configuration, media processing, API communication, and execution control, ensuring consistency across all capabilities [CONTRIBUTING.md:24-25]().

## Architectural Role

The shared library acts as the interface between the high-level MCP tool logic and the underlying system resources or external APIs. By centralizing these functions, the codebase maintains a "capability isolation" rule where capability-specific logic resides in `src/capabilities/` while cross-cutting concerns are handled here [CONTRIBUTING.md:24-25]().

### Data Flow and Dependency Mapping

The following diagram illustrates how the shared entities connect Natural Language Space (via Agent Skills) to the Code Entity Space of the shared library.

**Shared Utility Integration Map**
```mermaid
graph TD
    subgraph "Natural Language Space (Agent Skills)"
        A["'Read this video'"]
        B["'Generate an image'"]
        C["'What is in this photo?'"]
    end

    subgraph "Code Entity Space (src/shared/)"
        direction TB
        subgraph "Media Processing"
            V["video.py (FFmpeg)"]
            I["image.py"]
        end
        
        subgraph "API Clients"
            OA["api_openai.py (Vision)"]
            DS["api_dashscope.py (Gen)"]
        end

        subgraph "Core Infrastructure"
            E["env.py (Config/Keys)"]
            CB["content.py (MCP Blocks)"]
            AL["applaunch.py"]
        end
    end

    A --> V
    B --> DS
    C --> OA
    V --> CB
    DS --> E
    OA --> E
    I --> CB
```
Sources: [CLAUDE.md:80-80](), [CONTRIBUTING.md:24-25]()

---

## Core Infrastructure

### Environment and Configuration (`env.py`)
This module manages system environment variables and the shared configuration file located at `~/.qwen-mm-plugins/config`. It provides the `get_env` function, which is the standard way for tools to retrieve API keys (e.g., `DASHSCOPE_API_KEY`) and local settings.
*   **Key Function**: `get_env()` handles the lookup priority between environment variables and the local config file.

### MCP Content Builders (`content.py`)
Standardizes the creation of MCP content blocks. This ensures that whether a tool is returning a base64 image from the `core` capability or a video summary from `video-memory`, the JSON structure adheres to the Model Context Protocol.

### Application Lifecycle (`applaunch.py` & `retry.py`)
*   **applaunch.py**: Manages the lifecycle of external GUI applications like Blender and FreeCAD. It handles process spawning and health checks [CLAUDE.md:76-77]().
*   **retry.py**: Provides decorators for handling transient failures in network calls or subprocess executions, commonly used in API clients.

Sources: [CLAUDE.md:80-81](), [AGENTS.md:80-81]()

---

## Media Processing

The shared library provides high-performance wrappers for media manipulation, primarily used by the `qwen-mm-plugins-core` capability [CLAUDE.md:55-56]().

### Video Utilities (`video.py`)
Wraps `ffmpeg` and `ffprobe` to provide structured access to video data.
*   **Functionality**: Frame extraction, metadata retrieval (resolution, FPS, duration), and video segmenting.
*   **Usage Rule**: While `video.py` provides the low-level extraction, the `video-memory` skill is preferred for high-level QA to avoid redundant frame extraction [CLAUDE.md:17-25]().

### Image Utilities (`image.py`)
Handles image loading, resizing, and format conversion. It supports the "dynamic-resolution" pattern used by Qwen vision models to optimize token usage while preserving detail.

**Media Processing Pipeline**
```mermaid
graph LR
    subgraph "Input Source"
        P["File Path"]
        B["Base64 String"]
    end

    subgraph "src/shared/video.py"
        FF["FFmpeg Wrapper"]
        FP["FFprobe Metadata"]
    end

    subgraph "src/shared/image.py"
        DR["Dynamic Resizer"]
        CV["Format Converter"]
    end

    subgraph "MCP Output"
        CB["content.py (Content Blocks)"]
    end

    P --> FF
    P --> FP
    FF --> DR
    DR --> CV
    CV --> CB
```
Sources: [CLAUDE.md:17-25](), [CLAUDE.md:55-56]()

---

## API Clients

These modules provide standardized, asynchronous clients for interacting with Large Multimodal Models (LMMs).

### OpenAI-Compatible Client (`api_openai.py`)
A wrapper for OpenAI-compatible chat completion endpoints. It is primarily used for:
*   **Vision Chat**: Sending images/videos to models for description [CLAUDE.md:57-57]().
*   **OCR & Grounding**: Processing visual coordinates and text extraction [CLAUDE.md:57-57]().

### DashScope Client (`api_dashscope.py`)
An async client specifically for Alibaba Cloud's DashScope services. It powers the generation tools in the `video-edit` capability [CLAUDE.md:73-75]().
*   **Supported Services**:
    *   `qwen_image`: Image generation.
    *   `qwen_tts`: Text-to-speech.
    *   `wan_s2v` / `wan_t2v`: Video generation (Sora-like capabilities).
    *   `happyhorse`: Specialized video generation.

Sources: [CLAUDE.md:11-11](), [CLAUDE.md:73-75]()

---

## Performance and Caching

### Cache Management (`cache.py`)
Provides a unified caching interface (typically disk-based) to store:
1.  **API Responses**: Reducing costs and latency for repetitive queries.
2.  **Processed Media**: Storing resized frames or extracted audio to speed up subsequent tool calls.
3.  **Embeddings**: Used by `video-memory` to store semantic vectors [CLAUDE.md:71-71]().

### Execution Flow
The shared library ensures that every MCP server follows a consistent startup and execution pattern via the `mcp_framework.py` (which sits atop the shared library) [CLAUDE.md:81-81]().

**Tool Execution Sequence**
```mermaid
sequenceDiagram
    participant T as MCP Tool (src/capabilities)
    participant S as shared.api_openai
    participant C as shared.cache
    participant E as shared.env

    T->>E: get_env("OPENAI_API_KEY")
    E-->>T: API Key
    T->>C: check_cache(prompt_hash)
    alt Cache Hit
        C-->>T: Cached Result
    else Cache Miss
        T->>S: vision_chat(media, prompt)
        S-->>T: LLM Response
        T->>C: update_cache(prompt_hash, response)
    end
    T->>T: Return Result
```
Sources: [CLAUDE.md:68-71](), [CLAUDE.md:80-81](), [CONTRIBUTING.md:28-29]()

---

# Page: Capabilities

# Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [AGENTS.md](AGENTS.md)
- [README.md](README.md)

</details>



The `qwen-mm-plugins` repository is organized into modular units called **capabilities**. Each capability is located within `src/capabilities/<name>/` and typically consists of an **Agent Skill** (high-level reasoning and workflow guidance) and an **MCP Server** (the low-level tools that perform the work).

This architecture allows for strict isolation of dependencies and specialized logic, ranging from foundational vision tasks to complex 3D modeling and hierarchical video memory.

### Capability Overview

| Capability | Purpose | Components |
|:---|:---|:---|
| **Core Vision** | Foundational multimodal reading and analysis. | Skill + MCP Server |
| **Video Memory** | Hierarchical graph-based QA for long-form video. | Skill + MCP Server |
| **Video Edit** | Creative generation and FFmpeg-based editing. | Skill + MCP Server |
| **Blender** | 3D modeling via a live Blender instance. | Skill + MCP Server |
| **FreeCAD** | Parametric CAD and FEM analysis via FreeCAD. | Skill + MCP Server |
| **Edu-Agent** | Automated Chinese educational video generation. | Skill Only |
| **Example** | Template for developing new capabilities. | Skill + MCP Server |

Sources: [.claude-plugin/marketplace.json:5-36](), [AGENTS.md:7-15](), [README.md:23-30]()

---

### System Architecture: Code to Capability Mapping

The following diagram illustrates how the "Natural Language Space" (Capabilities) maps to the "Code Entity Space" (Packages and Entry Points).

**Capability to Package Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Capabilities)"
        C1["Core Vision"]
        C2["Video Memory"]
        C3["Video Edit"]
        C4["Blender"]
        C5["FreeCAD"]
    end

    subgraph "Code Entity Space (src/capabilities/)"
        P1["qwen_mm_plugins_core"]
        P2["qwen_mm_plugins_video_memory"]
        P3["qwen_mm_plugins_video_edit"]
        P4["qwen_mm_plugins_blender"]
        P5["qwen_mm_plugins_freecad"]
    end

    C1 --> P1
    C2 --> P2
    C3 --> P3
    C4 --> P4
    C5 --> P5

    subgraph "Execution Entry Points"
        E1["__main__.py (Core)"]
        E2["__main__.py (Memory)"]
        E3["__main__.py (Edit)"]
    end

    P1 --> E1
    P2 --> E2
    P3 --> E3
```
Sources: [AGENTS.md:48-81](), [.claude-plugin/marketplace.json:5-36]()

---

### 3.1 Core Vision Capability (`qwen-mm-plugins-core`)
The foundational capability of the platform. It provides dynamic-resolution reading for images, videos, and documents. It includes a comprehensive suite of vision APIs for OCR, grounding (bounding box detection), and segmentation.

*   **Key Tools:** `read_image`, `read_video`, `ocr`, `grounding`, `vision_chat`.
*   **Unique Feature:** Implements a `stdio_streaming.py` transport for handling large media payloads over standard input/output.
*   **Details:** See [Core Vision Capability (qwen-mm-plugins-core)](#3.1).

Sources: [AGENTS.md:9](), [AGENTS.md:50-59](), [README.md:25]()

### 3.2 Video Memory Capability (`qwen-mm-plugins-video-memory`)
Designed for "Long Video QA," this capability builds a hierarchical graph (Root → SuperEvent → MacroEvent → Subgraph) to allow models to reason over hours of footage without hitting context window limits.

*   **Key Tools:** `get_summary`, `search_nodes`, `search_ocr_text`, `search_by_time`.
*   **Logic:** Uses an `EmbeddingIndex` (stored in `embeddings.npz`) for semantic retrieval.
*   **Details:** See [Video Memory Capability (qwen-mm-plugins-video-memory)](#3.2).

Sources: [AGENTS.md:10](), [AGENTS.md:60-72](), [README.md:26]()

### 3.3 Video Edit Capability (`qwen-mm-plugins-video-edit`)
Combines creative generation with programmatic editing. It leverages DashScope APIs for generating assets and FFmpeg for stitching them into final products.

*   **Key Tools:** `qwen_image`, `qwen_tts`, `wan_s2v` (Video Generation).
*   **Workflow:** Orchestrates complex editing tasks via the `shared.video` utility.
*   **Details:** See [Video Edit Capability (qwen-mm-plugins-video-edit)](#3.3).

Sources: [AGENTS.md:11](), [AGENTS.md:73-75](), [README.md:27]()

### 3.4 Blender Capability (`qwen-mm-plugins-blender`)
A thin-client MCP server that communicates with a live Blender instance. It allows the agent to write and execute Python code directly within the Blender environment to create 3D scenes.

*   **Key Tools:** `execute_blender_code`, `get_viewport_screenshot`, `import_asset`.
*   **Integration:** Requires the `vendor/addon.py` to be installed in Blender.
*   **Details:** See [Blender Capability (qwen-mm-plugins-blender)](#3.4).

Sources: [AGENTS.md:12](), [AGENTS.md:76](), [README.md:28]()

### 3.5 FreeCAD Capability (`qwen-mm-plugins-freecad`)
Similar to the Blender capability, this provides a bridge to FreeCAD for parametric CAD modeling and Finite Element Method (FEM) analysis.

*   **Key Tools:** `create_object`, `run_fem_analysis`, `get_view`.
*   **Integration:** Uses XML-RPC to communicate with the `FreeCADMCP` addon.
*   **Details:** See [FreeCAD Capability (qwen-mm-plugins-freecad)](#3.5).

Sources: [AGENTS.md:13](), [AGENTS.md:77](), [README.md:29]()

### 3.6 Edu-Agent Capability (`qwen-mm-plugins-edu-agent`)
A **skill-only** capability (no MCP server). It defines a complex reasoning workflow to transform educational prompts into multi-step Chinese explainer videos.

*   **Mechanism:** Uses the model's existing tools (like those in `core` or `video-edit`) to solve problems and generate scripts.
*   **Details:** See [Edu-Agent Capability (qwen-mm-plugins-edu-agent)](#3.6).

Sources: [AGENTS.md:14](), [AGENTS.md:78](), [README.md:30]()

### 3.7 Example Capability (`qwen-mm-plugins-example`)
The canonical reference for developers. It demonstrates the standard directory structure and the `TOOL` + `handle` pattern used throughout the repository.

*   **Key Tools:** `echo`, `describe`, `config_probe`.
*   **Details:** See [Example Capability (qwen-mm-plugins-example)](#3.7).

Sources: [AGENTS.md:15](), [AGENTS.md:79]()

---

### Tool Discovery and Registry

All capabilities (except `edu-agent`) use the `mcp_framework.py` to expose their tools. The following diagram shows how a tool definition in code becomes an MCP tool.

**Tool Registration Flow**
```mermaid
graph LR
    subgraph "Capability Code (e.g., core)"
        T1["TOOL dict (metadata)"]
        H1["handle() function (logic)"]
    end

    subgraph "mcp_framework.py"
        R1["build_registry()"]
        S1["tool_schema()"]
        M1["FastMCP.tool()"]
    end

    T1 --> R1
    H1 --> R1
    R1 --> S1
    S1 --> M1
    M1 --> "MCP Client (Claude/Qwen)"
```
Sources: [src/mcp_framework.py:1-81](), [AGENTS.md:81]()

---

# Page: Core Vision Capability (qwen-mm-plugins-core)

# Core Vision Capability (qwen-mm-plugins-core)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookbooks/core/usage.md](cookbooks/core/usage.md)
- [src/capabilities/core/qwen_mm_plugins_core/__init__.py](src/capabilities/core/qwen_mm_plugins_core/__init__.py)
- [src/capabilities/core/qwen_mm_plugins_core/__main__.py](src/capabilities/core/qwen_mm_plugins_core/__main__.py)
- [src/capabilities/core/qwen_mm_plugins_core/apis/__init__.py](src/capabilities/core/qwen_mm_plugins_core/apis/__init__.py)
- [src/capabilities/core/qwen_mm_plugins_core/apis/asr.py](src/capabilities/core/qwen_mm_plugins_core/apis/asr.py)
- [src/capabilities/core/qwen_mm_plugins_core/apis/grounding.py](src/capabilities/core/qwen_mm_plugins_core/apis/grounding.py)
- [src/capabilities/core/qwen_mm_plugins_core/apis/image_search.py](src/capabilities/core/qwen_mm_plugins_core/apis/image_search.py)
- [src/capabilities/core/qwen_mm_plugins_core/apis/ocr.py](src/capabilities/core/qwen_mm_plugins_core/apis/ocr.py)
- [src/capabilities/core/qwen_mm_plugins_core/apis/segmentation.py](src/capabilities/core/qwen_mm_plugins_core/apis/segmentation.py)
- [src/capabilities/core/qwen_mm_plugins_core/apis/vision_chat.py](src/capabilities/core/qwen_mm_plugins_core/apis/vision_chat.py)
- [src/capabilities/core/qwen_mm_plugins_core/apis/web_extractor.py](src/capabilities/core/qwen_mm_plugins_core/apis/web_extractor.py)
- [src/capabilities/core/qwen_mm_plugins_core/apis/web_search.py](src/capabilities/core/qwen_mm_plugins_core/apis/web_search.py)
- [src/capabilities/core/qwen_mm_plugins_core/oss.py](src/capabilities/core/qwen_mm_plugins_core/oss.py)
- [src/capabilities/core/qwen_mm_plugins_core/producers/crop.py](src/capabilities/core/qwen_mm_plugins_core/producers/crop.py)
- [src/capabilities/core/qwen_mm_plugins_core/producers/draw_bbox.py](src/capabilities/core/qwen_mm_plugins_core/producers/draw_bbox.py)
- [src/capabilities/core/qwen_mm_plugins_core/producers/save_view.py](src/capabilities/core/qwen_mm_plugins_core/producers/save_view.py)
- [src/capabilities/core/qwen_mm_plugins_core/readers/__init__.py](src/capabilities/core/qwen_mm_plugins_core/readers/__init__.py)

</details>



The `qwen-mm-plugins-core` capability provides the foundational vision and multimodal processing layer for the Qwen-MM-Plugins ecosystem. It enables agents to read, visualize, and analyze diverse media types—including images, videos, PDFs, and 3D models—while providing high-level APIs for OCR, grounding, segmentation, and web-based visual search.

## System Architecture

The core capability is structured as a unified MCP server that auto-discovers tools across four functional subpackages: `readers`, `visualizers`, `apis`, and `producers` [src/capabilities/core/qwen_mm_plugins_core/__init__.py:13-13](). It utilizes a streaming stdio transport to maintain a low memory footprint when processing large video files [src/capabilities/core/qwen_mm_plugins_core/__init__.py:15-16]().

### Data Flow: Natural Language to Vision Code Entities

The following diagram illustrates how a natural language request from a user is routed through the MCP server to specific implementation modules within the core capability.

**Vision Tool Routing & Implementation**
```mermaid
graph TD
    User["User Natural Language Query"] --> Harness["MCP Harness (e.g., Claude Code)"]
    Harness --> Server["qwen-mm-plugins-core Server"]
    
    subgraph "Registry (mcp_framework)"
        Server --> SPECS["SPECS (Tool Definitions)"]
        Server --> Handlers["get_handler() Mapping"]
    end

    subgraph "Implementation Space (qwen_mm_plugins_core)"
        Handlers --> R["readers/ (Dynamic Resolution)"]
        Handlers --> V["visualizers/ (Renderers)"]
        Handlers --> A["apis/ (Remote/Local ML)"]
        Handlers --> P["producers/ (Image Ops)"]
    end

    R --> read_image["read_image.py"]
    R --> read_video["read_video.py"]
    
    V --> visualize["visualize.py"]
    visualize --> renderers["renderers/ (PDF, Office, 3D)"]

    A --> vision_chat["vision_chat.py (OpenAI-compatible)"]
    A --> grounding["grounding.py (Object Detection)"]
    A --> asr["asr.py (Qwen3-ASR)"]
    
    P --> save_view["save_view.py (Frame Extraction)"]
    P --> draw_bbox["draw_bbox.py (Annotation)"]
```
**Sources:** [src/capabilities/core/qwen_mm_plugins_core/__init__.py:1-16](), [src/capabilities/core/qwen_mm_plugins_core/apis/grounding.py:27-35](), [src/capabilities/core/qwen_mm_plugins_core/apis/asr.py:60-70]()

---

## Tool Categories

### 1. Readers & Visualizers
These tools ingest raw files and convert them into a format the VLM can understand.
*   **`read_image` / `read_video`**: Handles dynamic-resolution parsing. `read_video` uses `ffmpeg` and `ffprobe` to extract frames at optimal FPS [src/capabilities/core/qwen_mm_plugins_core/__init__.py:22-27]().
*   **`visualize`**: A multi-format renderer that supports PDF, Office (via LibreOffice), SVG, DrawIO, LaTeX (via `pdflatex`), and 3D files (via Blender or Matplotlib) [src/capabilities/core/qwen_mm_plugins_core/__init__.py:29-48]().

### 2. Multimodal APIs (`apis/`)
These tools interface with remote DashScope models or self-hosted servers.

| Tool | Function | Primary Implementation |
| :--- | :--- | :--- |
| `vision_chat` | Multi-turn chat with images/videos | `call_openai_chat` [src/capabilities/core/qwen_mm_plugins_core/apis/vision_chat.py:115-115]() |
| `ocr` | Text recognition and layout extraction | `encode_image_source` + DashScope [src/capabilities/core/qwen_mm_plugins_core/apis/ocr.py:54-78]() |
| `grounding` | Object detection (returns pixel bboxes) | `parse_grounding` (JSON or ref/box tags) [src/capabilities/core/qwen_mm_plugins_core/apis/grounding.py:100-102]() |
| `segmentation` | Text-prompted mask generation | `SAM3` via HTTP POST to `SAM3_SERVER_URL` [src/capabilities/core/qwen_mm_plugins_core/apis/segmentation.py:52-58]() |
| `transcribe_audio`| Speech-to-text (SRT/JSON) | `qwen3-asr-flash` with local ASR fallback [src/capabilities/core/qwen_mm_plugins_core/apis/asr.py:150-165]() |

### 3. Producers (`producers/`)
Tools that generate new image assets for user inspection or further processing.
*   **`draw_bbox`**: Uses `shared.image.draw_boxes` to annotate images with detections [src/capabilities/core/qwen_mm_plugins_core/apis/grounding.py:177-177]().
*   **`save_view`**: Extracts specific pages from documents or frames from videos into standalone files [cookbooks/core/usage.md:26-26]().

---

## Implementation Details

### Grounding & Parsing Logic
The `grounding` tool implements a robust parsing strategy to handle VLM outputs. It first attempts to parse a structured JSON array (`[{"label": "...", "bbox_2d": [x1, y1, x2, y2]}]`) [src/capabilities/core/qwen_mm_plugins_core/apis/grounding.py:38-71](). If JSON parsing fails, it falls back to a regex-based parser (`_parse_ref_box`) that looks for `<ref>label</ref><box>(x1,y1),(x2,y2)</box>` tags [src/capabilities/core/qwen_mm_plugins_core/apis/grounding.py:74-97]().

### Audio Transcription Pipeline
The `transcribe_audio` tool (ASR) uses a tiered execution model:
1.  **Audio Extraction**: Uses `ffmpeg` to extract mono PCM 16kHz audio from video files [src/capabilities/core/qwen_mm_plugins_core/apis/asr.py:85-96]().
2.  **DashScope Primary**: Attempts transcription via `qwen3-asr-flash` [src/capabilities/core/qwen_mm_plugins_core/apis/asr.py:124-147]().
3.  **Self-Hosted Fallback**: If `DASHSCOPE_API_KEY` is missing or the service fails, it attempts to reach a round-robin list of local servers defined in `ASR_SERVER_URLS` [src/capabilities/core/qwen_mm_plugins_core/apis/asr.py:104-122]().

### Web Search & Image Search
The capability integrates with **Serper.dev** for live internet access:
*   **`web_search`**: Returns organic Google search results [src/capabilities/core/qwen_mm_plugins_core/apis/web_search.py:59-63]().
*   **`image_search`**: Performs reverse image search. Because Serper Lens requires a public URL, local images are optionally uploaded to a temporary public host (`uguu.se`) after obtaining explicit user consent (`allow_public_upload=True`) [src/capabilities/core/qwen_mm_plugins_core/apis/image_search.py:170-174]().

**Web Search Data Flow**
```mermaid
sequenceDiagram
    participant A as Agent
    participant S as Core MCP Server
    participant U as Public Host (uguu.se)
    participant L as Serper API

    A->>S: image_search(local_path, allow_public_upload=True)
    S->>S: _crop_bbox() (if needed)
    S->>U: _upload_public(file)
    U-->>S: Return temporary URL
    S->>L: _lens_search(image_url)
    L-->>S: Return Organic Results
    S-->>A: Formatted Results + Source Links
```
**Sources:** [src/capabilities/core/qwen_mm_plugins_core/apis/image_search.py:99-122](), [src/capabilities/core/qwen_mm_plugins_core/apis/image_search.py:145-174]()

---

## System Dependencies

The core capability relies on several system-level binaries that cannot be installed via `pip`. These are managed by the `SYSTEM_DEPS` engine in the framework [src/capabilities/core/qwen_mm_plugins_core/__init__.py:22-22]().

| Dependency | Purpose | Tools Affected |
| :--- | :--- | :--- |
| `ffmpeg` / `ffprobe` | Media processing | `read_video`, `transcribe_audio`, `save_view` |
| `blender` | High-quality 3D rendering | `visualize` (3D files) |
| `libreoffice` | Document conversion | `visualize` (Office, DrawIO) |
| `pdflatex` | LaTeX rendering | `visualize` (.tex) |
| `playwright` | Web snapshots | `visualize` (HTML) |

**Sources:** [src/capabilities/core/qwen_mm_plugins_core/__init__.py:22-57]()

## Environment Configuration

*   **`DASHSCOPE_API_KEY`**: Required for `vision_chat`, `ocr`, `grounding`, and `transcribe_audio` [cookbooks/core/usage.md:48-48]().
*   **`SERPER_API_KEY`**: Required for `web_search`, `web_extractor`, and `image_search` [cookbooks/core/usage.md:50-50]().
*   **`SAM3_SERVER_URL`**: Required for the `segmentation` tool [cookbooks/core/usage.md:51-51]().
*   **`ASR_SERVER_URLS`**: Optional comma-separated list for local ASR fallback [src/capabilities/core/qwen_mm_plugins_core/apis/asr.py:99-101]().

**Sources:** [cookbooks/core/usage.md:46-53](), [src/capabilities/core/qwen_mm_plugins_core/apis/asr.py:99-101]()

---

# Page: Video Memory Capability (qwen-mm-plugins-video-memory)

# Video Memory Capability (qwen-mm-plugins-video-memory)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [cookbooks/video-memory/usage.md](cookbooks/video-memory/usage.md)

</details>



The `qwen-mm-plugins-video-memory` capability provides a hierarchical graph-based memory system designed for long-video Question Answering (QA). Instead of processing a long video (e.g., 1 hour) by extracting a few sparse frames, this system builds a persistent, searchable memory structure that allows an Agent to "drill down" from high-level summaries to specific temporal events and entity relationships [AGENTS.md:10-10]().

## Hierarchical Graph Structure

The memory is organized into a 4-level hierarchy to balance global context with local detail. This structure is defined in the `HierarchicalGraphMemory` data model [src/capabilities/video-memory/qwen_mm_plugins_video_memory/schema.py:64-70]().

| Level | Entity | Description |
| :--- | :--- | :--- |
| **Level 1** | **Root** (`VideoRoot`) | The top-level summary, including title, themes, key entities, and overall tone [src/capabilities/video-memory/qwen_mm_plugins_video_memory/schema.py:53-62](). |
| **Level 2** | **SuperEvent** | High-level narrative arcs or major chapters of the video [src/capabilities/video-memory/qwen_mm_plugins_video_memory/schema.py:44-51](). |
| **Level 3** | **MacroEvent** | Specific scenes or segments within a SuperEvent, associated with a time range [src/capabilities/video-memory/qwen_mm_plugins_video_memory/schema.py:34-42](). |
| **Level 4** | **Subgraph** | Detailed data within a MacroEvent, including specific entity interactions, OCR text, ASR (speech) nodes, and edges representing relationships [src/capabilities/video-memory/qwen_mm_plugins_video_memory/schema.py:10-32](). |

**Sources:** [src/capabilities/video-memory/qwen_mm_plugins_video_memory/schema.py:10-70](), [cookbooks/video-memory/usage.md:10-12]()

## Build Pipeline

The memory is built once per video and stored in a directory adjacent to the source file (typically `<video_path>.memory/`) [cookbooks/video-memory/usage.md:52-52](). The build process is a 3-phase pipeline managed by the skill's script components.

### Build Workflow Diagram

```mermaid
graph TD
    subgraph "Phase 1: Extraction & Inference"
        A["build_memory.sh"] --> B["pipeline_worker.py"]
        B --> C["LLM Inference (llm_client.py)"]
        C --> D["Local Cache / Temp Files"]
    end

    subgraph "Phase 2: Graph Assembly"
        D --> E["build_graph.py"]
        E --> F["graph_memory.json"]
    end

    subgraph "Phase 3: Indexing"
        F --> G["embeddings.py"]
        G --> H["embeddings.npz"]
    end

    style F stroke-width:4px
    style H stroke-width:4px
```
**Sources:** [src/capabilities/video-memory/skill/script/build_memory/build_memory.sh](), [src/capabilities/video-memory/qwen_mm_plugins_video_memory/embeddings.py:1-20]()

### Key Pipeline Components
*   **`build_memory.sh`**: The entry point for the build process [src/capabilities/video-memory/skill/script/build_memory/build_memory.sh]().
*   **`pipeline_worker.py`**: Orchestrates frame extraction and calls to the VLM (Vision-Language Model) to describe segments [src/capabilities/video-memory/skill/script/build_memory/pipeline_worker.py]().
*   **`build_graph.py`**: Aggregates the worker outputs into the hierarchical JSON structure defined in `schema.py` [src/capabilities/video-memory/skill/script/build_memory/build_graph.py]().
*   **`EmbeddingIndex`**: Generates vector embeddings for all nodes (entities, events, OCR, ASR) and saves them to `embeddings.npz` using `numpy` for fast semantic search [src/capabilities/video-memory/qwen_mm_plugins_video_memory/embeddings.py:22-60]().

## Query Tools (MCP Server)

The MCP server provides a suite of tools that allow an Agent to navigate the memory. The server uses a `MemoryToolkit` to load and query the graph [src/capabilities/video-memory/qwen_mm_plugins_video_memory/toolkit.py:10-15]().

### Drill-down & Search Tools
| Tool Name | Implementation Function | Purpose |
| :--- | :--- | :--- |
| `get_summary` | `handle_get_summary` | Returns the `VideoRoot` metadata [cookbooks/video-memory/usage.md:14-14](). |
| `get_super_events` | `handle_get_super_events` | Lists high-level narrative chapters [cookbooks/video-memory/usage.md:15-15](). |
| `get_macro_events` | `handle_get_macro_events` | Lists segments, optionally filtered by SuperEvent [cookbooks/video-memory/usage.md:16-16](). |
| `get_subgraph` | `handle_get_subgraph` | Retrieves detailed entities/edges for a specific MacroEvent [cookbooks/video-memory/usage.md:17-17](). |
| `search_nodes` | `handle_search_nodes` | Semantic search across all nodes using embeddings [cookbooks/video-memory/usage.md:18-18](). |
| `search_ocr_text` | `handle_search_ocr` | Semantic search specifically for on-screen text [cookbooks/video-memory/usage.md:20-20](). |
| `search_asr_text` | `handle_search_asr` | Semantic search for spoken dialogue [cookbooks/video-memory/usage.md:21-21](). |
| `enumerate_events` | `handle_enumerate` | Chronological list of events for counting/frequency tasks [cookbooks/video-memory/usage.md:19-19](). |
| `search_by_time` | `handle_search_time` | Finds events occurring within a specific timestamp [cookbooks/video-memory/usage.md:22-22](). |

**Sources:** [src/capabilities/video-memory/qwen_mm_plugins_video_memory/tools/]() (directory), [cookbooks/video-memory/usage.md:12-22]()

## Media Delivery: OSS vs. Base64

During the build phase, the system must send video clips or frames to the VLM. It supports two modes:
1.  **Base64 (Default)**: Encodes frames directly into the API request.
2.  **OSS (Object Storage Service)**: Uploads clips to Alibaba Cloud OSS and provides signed URLs to the VLM. This is preferred for large videos to reduce request payload size and improve reliability [cookbooks/video-memory/usage.md:56-68]().

**Sources:** [cookbooks/video-memory/usage.md:56-68](), [src/capabilities/video-memory/skill/script/build_memory/llm_client.py]()

## Implementation Mapping

The following diagram maps high-level system concepts to the specific code entities that implement them.

```mermaid
graph LR
    subgraph "Natural Language Space"
        NQ["'What happened at 05:00?'"]
        NS["'Search for a red car'"]
        NG["'Summarize the video'"]
    end

    subgraph "Code Entity Space (MCP Server)"
        NQ --> T1["search_by_time"]
        NS --> T2["search_nodes"]
        NG --> T3["get_summary"]
        
        T1 & T2 & T3 --> TK["MemoryToolkit (toolkit.py)"]
        TK --> L["loader.py (get_toolkit)"]
        L --> S["schema.py (HierarchicalGraphMemory)"]
        L --> E["embeddings.py (EmbeddingIndex)"]
    end

    subgraph "Storage Space"
        S -.-> JSON["graph_memory.json"]
        E -.-> NPZ["embeddings.npz"]
    end
```
**Sources:** [src/capabilities/video-memory/qwen_mm_plugins_video_memory/loader.py:5-15](), [src/capabilities/video-memory/qwen_mm_plugins_video_memory/toolkit.py:10-80](), [src/capabilities/video-memory/qwen_mm_plugins_video_memory/schema.py:64-70]()

---

# Page: Video Edit Capability (qwen-mm-plugins-video-edit)

# Video Edit Capability (qwen-mm-plugins-video-edit)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [cookbooks/video-edit/usage.md](cookbooks/video-edit/usage.md)

</details>



The `qwen-mm-plugins-video-edit` capability provides a comprehensive suite for video generation and programmatic editing. It combines high-level DashScope generation tools (Image, TTS, Video) with a structured "Agent Skill" that orchestrates complex editing workflows using `ffmpeg`.

## Overview

The capability is divided into two primary layers:
1.  **MCP Server**: Provides a set of tools for generating multimedia assets (images, audio, and video clips) via the DashScope API.
2.  **Agent Skill**: A set of markdown-based instructions and reference materials that guide the LLM through a structured "workflow/engine/craft/looks/review" pipeline to perform precise video editing.

Sources: [.claude-plugin/marketplace.json:17-20](), [cookbooks/video-edit/usage.md:3-4]()

---

## DashScope Generation Tools

The MCP server exposes several tools that interface with DashScope models to create the raw assets required for a video project.

### Tool Catalog

| Tool Name | Model / Service | Purpose |
| :--- | :--- | :--- |
| `qwen_image` | Qwen-Image | Image generation, editing, and translation. |
| `qwen_tts` | Qwen3-TTS-Flash | High-speed text-to-speech generation. |
| `wan_s2v` | Wan2.2-S2V | Digital-human lip-sync video generation. |
| `wan_t2v` | Wan2.7 Series | Text-to-video generation. |
| `happyhorse` | HappyHorse | Specialized video generation and editing. |

### Technical Implementation
The generation tools follow the standard `mcp_framework.py` pattern. Each tool is defined in the `src/capabilities/video-edit/tools/` directory (implied by framework structure) and utilizes the shared `api_dashscope.py` client for asynchronous API calls.

**Data Flow: Asset Generation**
The following diagram illustrates how the "Natural Language Space" (User Request) transitions into "Code Entity Space" through the MCP tools.

Title: DashScope Generation Toolflow
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["'Generate a video of a cat running'"]
    end

    subgraph "Code Entity Space: MCP Server"
        Handle["handle_wan_t2v()"]
        DashClient["api_dashscope.py: DashScopeClient"]
    end

    subgraph "External Services"
        DashAPI["DashScope API Endpoint"]
    end

    UserReq -->|Triggers| Handle
    Handle -->|Calls| DashClient
    DashClient -->|POST Request| DashAPI
    DashAPI -->|Video URL/Data| DashClient
    DashClient -->|ContentBlock| Handle
    Handle -->|JSON Response| UserReq
```

Sources: [cookbooks/video-edit/usage.md:10-15](), [.claude-plugin/marketplace.json:17-20]()

---

## Video Editing Skill (Agent Skill)

While the MCP server handles asset creation, the actual logic for "editing" (cutting, stitching, adding effects) is managed by the **Agent Skill**. This skill provides the LLM with the domain knowledge to orchestrate `ffmpeg` commands.

### Skill Structure
The skill is organized into several sub-directories that define the "Editing Intelligence":

*   **`workflows/`**: End-to-end recipes for common tasks (e.g., "Create a 15s social media ad").
*   **`engines/`**: A selection matrix for rendering engines, primarily focusing on `ffmpeg` parameter optimization.
*   **`craft/`**: Technical references for editing techniques (transitions, overlays, timing).
*   **`looks/`**: Style guides for visual consistency and color grading.
*   **`review/`**: QA checklists to verify the generated video against the user's requirements.

### FFmpeg Orchestration
The skill instructs the LLM to use the `ffmpeg` binary (often available via the environment or a shared utility like `src/shared/video.py`) to process assets.

**Logic Flow: Video Editing Pipeline**
This diagram maps the conceptual editing phases to the code-based skill structure.

Title: Skill-Based Editing Workflow
```mermaid
graph LR
    subgraph "Skill Framework"
        W["workflows/ (Strategy)"]
        E["engines/ (FFmpeg Logic)"]
        C["craft/ (Technique)"]
        L["looks/ (Aesthetics)"]
        R["review/ (QA)"]
    end

    subgraph "Execution"
        FF["ffmpeg-based editing"]
    end

    W --> C
    C --> L
    L --> E
    E --> FF
    FF --> R
```

Sources: [cookbooks/video-edit/usage.md:17-20]()

---

## Configuration & Environment

The capability requires access to the DashScope platform. Credentials can be provided via environment variables or the shared configuration file.

### Required Environment Variables
| Variable | Description |
| :--- | :--- |
| `DASHSCOPE_API_KEY` | **Required**. Used by all generation tools to authenticate with DashScope. |
| `DASHSCOPE_BASE_URL` | *Optional*. Used to override the default API endpoint (e.g., for proxies). |

### System Dependencies
To function correctly, the environment must have:
1.  **FFmpeg**: For video processing and stitching.
2.  **DashScope Access**: Valid API key for asset generation.

Sources: [cookbooks/video-edit/usage.md:31-38]()

---

# Page: Blender Capability (qwen-mm-plugins-blender)

# Blender Capability (qwen-mm-plugins-blender)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookbooks/blender/usage.md](cookbooks/blender/usage.md)
- [src/capabilities/blender/qwen_mm_plugins_blender/__init__.py](src/capabilities/blender/qwen_mm_plugins_blender/__init__.py)
- [src/capabilities/blender/qwen_mm_plugins_blender/__main__.py](src/capabilities/blender/qwen_mm_plugins_blender/__main__.py)
- [src/capabilities/blender/qwen_mm_plugins_blender/_launch.py](src/capabilities/blender/qwen_mm_plugins_blender/_launch.py)
- [src/capabilities/blender/qwen_mm_plugins_blender/loader.py](src/capabilities/blender/qwen_mm_plugins_blender/loader.py)
- [src/capabilities/blender/qwen_mm_plugins_blender/tools/download_polyhaven_asset.py](src/capabilities/blender/qwen_mm_plugins_blender/tools/download_polyhaven_asset.py)
- [src/capabilities/blender/qwen_mm_plugins_blender/tools/execute_blender_code.py](src/capabilities/blender/qwen_mm_plugins_blender/tools/execute_blender_code.py)
- [src/capabilities/blender/qwen_mm_plugins_blender/tools/generate_hunyuan3d_model.py](src/capabilities/blender/qwen_mm_plugins_blender/tools/generate_hunyuan3d_model.py)
- [src/capabilities/blender/qwen_mm_plugins_blender/tools/generate_hyper3d_model_via_images.py](src/capabilities/blender/qwen_mm_plugins_blender/tools/generate_hyper3d_model_via_images.py)
- [src/capabilities/blender/qwen_mm_plugins_blender/tools/generate_hyper3d_model_via_text.py](src/capabilities/blender/qwen_mm_plugins_blender/tools/generate_hyper3d_model_via_text.py)
- [src/capabilities/blender/qwen_mm_plugins_blender/tools/get_scene_info.py](src/capabilities/blender/qwen_mm_plugins_blender/tools/get_scene_info.py)
- [src/capabilities/blender/qwen_mm_plugins_blender/tools/get_viewport_screenshot.py](src/capabilities/blender/qwen_mm_plugins_blender/tools/get_viewport_screenshot.py)
- [src/capabilities/blender/qwen_mm_plugins_blender/tools/search_polyhaven_assets.py](src/capabilities/blender/qwen_mm_plugins_blender/tools/search_polyhaven_assets.py)
- [src/capabilities/blender/qwen_mm_plugins_blender/vendor/addon.py](src/capabilities/blender/qwen_mm_plugins_blender/vendor/addon.py)
- [src/capabilities/blender/qwen_mm_plugins_blender/vendor/blender_startup.py](src/capabilities/blender/qwen_mm_plugins_blender/vendor/blender_startup.py)
- [src/capabilities/blender/skill/SKILL.md](src/capabilities/blender/skill/SKILL.md)

</details>



The Blender capability provides a thin-client MCP server that interfaces with a live Blender session. It allows agents to perform complex 3D modeling, lighting, rendering, and asset management by executing Python code (`bpy`) and interacting with specialized 3D generative services.

## Architecture Overview

The system operates as a **Thin Client** model. The MCP server (running in the agent's environment) communicates over TCP to a **Blender Addon** (running inside the Blender process).

### Component Interaction
*   **MCP Server**: A stdio-based server that exposes 22 tools to the agent [src/capabilities/blender/qwen_mm_plugins_blender/__init__.py:1-8]().
*   **Blender Addon**: A bundled Python script (`vendor/addon.py`) that acts as a TCP server inside Blender, listening for commands [src/capabilities/blender/qwen_mm_plugins_blender/vendor/addon.py]().
*   **Auto-Launch Mechanism**: If no Blender instance is found, the server can automatically download (on Linux-x86_64) and launch Blender with the addon enabled [src/capabilities/blender/qwen_mm_plugins_blender/_launch.py:53-56]().

### Natural Language to Code Entity Space (Architecture)

```mermaid
graph TD
    subgraph "Agent / Harness Space"
        A["Agent Prompt"] --> B["MCP Client (e.g. Claude Code)"]
    end

    subgraph "MCP Server Space (qwen-mm-plugins-blender)"
        B --> C["mcp_framework.run_main()"]
        C --> D["Tool Handlers (e.g. execute_blender_code.py)"]
        D --> E["loader.BlenderConnection"]
    end

    subgraph "Blender Process Space"
        E -- "TCP (default: 9876)" --> F["vendor/addon.py (TCP Server)"]
        F --> G["Blender Python API (bpy)"]
        G --> H["3D Scene / Cycles Renderer"]
    end

    style E stroke-width:2px
    style F stroke-width:2px
```
**Sources:** [src/capabilities/blender/qwen_mm_plugins_blender/loader.py:27-46](), [src/capabilities/blender/qwen_mm_plugins_blender/vendor/addon.py](), [src/capabilities/blender/qwen_mm_plugins_blender/__init__.py:43-50]()

## Auto-Launch and Provisioning

The capability features a sophisticated `launch_app` mechanism to ensure a Blender session is available without manual user intervention.

*   **Binary Discovery**: The system searches for `blender` on the `PATH` or at standard locations like `/Applications/Blender.app` on macOS [src/capabilities/blender/qwen_mm_plugins_blender/_launch.py:27-32]().
*   **Auto-Download**: On Linux-x86_64, if Blender is missing, it downloads a pinned version (4.2.x) into the user's cache directory [src/capabilities/blender/qwen_mm_plugins_blender/_launch.py:53-60]().
*   **Headless Support**: On Linux servers without a display, it automatically wraps the command with `xvfb-run` to provide a virtual frame buffer, as Blender commands often require a UI context to execute properly [src/capabilities/blender/qwen_mm_plugins_blender/_launch.py:157-162]().
*   **Startup Script**: Blender is launched using `blender_startup.py`, which ensures the `addon.py` is loaded and the TCP server starts immediately [src/capabilities/blender/qwen_mm_plugins_blender/_launch.py:156-157]().

**Sources:** [src/capabilities/blender/qwen_mm_plugins_blender/_launch.py:1-178](), [src/capabilities/blender/qwen_mm_plugins_blender/loader.py:122-134]()

## Tool Categories

The capability exposes 22 tools divided into functional groups.

### Core Scene Tools
These tools provide the primary interface for modeling and inspection.

| Tool Name | Description | Key Implementation |
|:---|:---|:---|
| `execute_blender_code` | Runs arbitrary `bpy` code. The "workhorse" for modeling. | [src/capabilities/blender/qwen_mm_plugins_blender/tools/execute_blender_code.py:25-33]() |
| `get_scene_info` | Returns a JSON summary of objects, materials, and lights. | [src/capabilities/blender/qwen_mm_plugins_blender/tools/get_scene_info.py:22-29]() |
| `get_viewport_screenshot` | Captures the current 3D view as a PNG image. | [src/capabilities/blender/qwen_mm_plugins_blender/tools/get_viewport_screenshot.py:28-45]() |

### Asset & Generation Tools
The server integrates with external services to bring assets into the scene.

*   **PolyHaven**: Tools for searching and downloading HDRIs, textures, and models [src/capabilities/blender/qwen_mm_plugins_blender/tools/download_polyhaven_asset.py:29-73]().
*   **Sketchfab**: Integration for searching and importing community models.
*   **Hyper3D (Rodin)**: Generates 3D assets from text prompts or images [src/capabilities/blender/qwen_mm_plugins_blender/tools/generate_hyper3d_model_via_text.py:42-74]().
*   **Hunyuan3D**: Alternative 3D generation backend [src/capabilities/blender/qwen_mm_plugins_blender/tools/generate_hunyuan3d_model.py:37-58]().

### Natural Language to Code Entity Space (Tool Execution)

```mermaid
sequenceDiagram
    participant A as Agent
    participant T as tool/execute_blender_code.py
    participant L as loader.BlenderConnection
    participant B as Blender Addon (addon.py)

    A->>T: handle({"code": "bpy.ops.mesh.primitive_cube_add()"})
    T->>L: get_connection().send_command("execute_code", params)
    L->>L: _io_lock (ensure thread safety)
    L->>B: TCP JSON: {"type": "execute_code", "params": {...}}
    B->>B: exec(code, globals_dict)
    B-->>L: JSON: {"status": "success", "result": "..."}
    L-->>T: dict response
    T-->>A: MCP Content (text)
```
**Sources:** [src/capabilities/blender/qwen_mm_plugins_blender/loader.py:87-117](), [src/capabilities/blender/qwen_mm_plugins_blender/tools/execute_blender_code.py:25-33]()

## Data Flow & Connection Management

The `loader.py` module manages the lifecycle of the TCP connection.

1.  **Singleton Connection**: `get_connection()` maintains a persistent `BlenderConnection` object to avoid the overhead of re-connecting for every tool call [src/capabilities/blender/qwen_mm_plugins_blender/loader.py:136-167]().
2.  **Thread Safety**: Since MCP servers handle tool calls in worker threads, an `_io_lock` (threading.Lock) is used to prevent multiple threads from interleaving data on the same socket [src/capabilities/blender/qwen_mm_plugins_blender/loader.py:33](), [src/capabilities/blender/qwen_mm_plugins_blender/loader.py:92]().
3.  **JSON Framing**: Because TCP is stream-oriented, `_receive_full_response` implements a chunked receiver that validates the JSON structure to ensure a complete message is received before returning [src/capabilities/blender/qwen_mm_plugins_blender/loader.py:48-85]().
4.  **Error Handling**: If the socket times out or the connection is lost, the socket is cleared (`self.sock = None`), triggering a re-connection attempt on the next tool call [src/capabilities/blender/qwen_mm_plugins_blender/loader.py:105-116]().

**Sources:** [src/capabilities/blender/qwen_mm_plugins_blender/loader.py:27-117]()

## Environment Configuration

Configuration is managed via environment variables or the shared config file.

| Variable | Default | Purpose |
|:---|:---|:---|
| `BLENDER_HOST` | `localhost` | Target IP for the Blender session [src/capabilities/blender/qwen_mm_plugins_blender/loader.py:149](). |
| `BLENDER_PORT` | `9876` | Target TCP port [src/capabilities/blender/qwen_mm_plugins_blender/loader.py:150](). |
| `QWEN_MM_AUTOLAUNCH` | `0` | If `1`, triggers `_maybe_autolaunch` on the first tool call [src/capabilities/blender/qwen_mm_plugins_blender/loader.py:122-134](). |
| `BLENDER_BINARY` | `None` | Explicit path to the Blender executable [src/capabilities/blender/qwen_mm_plugins_blender/_launch.py:122-125](). |

**Sources:** [cookbooks/blender/usage.md:56-70](), [src/capabilities/blender/qwen_mm_plugins_blender/loader.py:149-150]()

---

# Page: FreeCAD Capability (qwen-mm-plugins-freecad)

# FreeCAD Capability (qwen-mm-plugins-freecad)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [cookbooks/freecad/usage.md](cookbooks/freecad/usage.md)
- [src/capabilities/blender/NOTICE.md](src/capabilities/blender/NOTICE.md)

</details>



The FreeCAD capability provides a parametric CAD interface for AI agents, enabling the automated creation, modification, and analysis of 3D engineering models. It implements a thin-client MCP server that communicates with a live FreeCAD instance via XML-RPC.

## Overview and Purpose

This capability allows models to drive a **real, running** FreeCAD instance to build parametric parts, perform boolean operations, export standard formats (STEP/STL), and run Finite Element Method (FEM) simulations.

The architecture consists of three main components:
1.  **MCP Server**: A Python thin-client that exposes 14 specialized tools.
2.  **FreeCADMCP Addon**: A vendored XML-RPC server that runs inside FreeCAD's Python environment.
3.  **Auto-Launch Mechanism**: A lifecycle manager that ensures FreeCAD is running and configured with the necessary addon before tool execution.

**Sources:**
- `[.claude-plugin/marketplace.json:32-35]()`
- `[cookbooks/freecad/usage.md:3-9]()`

---

## System Architecture & Data Flow

The following diagram illustrates the bridge between Natural Language requests and the underlying code entities that execute CAD operations.

### CAD Execution Bridge

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Create a 10mm cube'"]
    end

    subgraph "Code Entity Space (MCP Server)"
        B["mcp_framework.py"]
        C["create_object.py"]
        D["loader.py (FreeCADClient)"]
    end

    subgraph "External Process (FreeCAD)"
        E["vendor/addon.py (XML-RPC Server)"]
        F["FreeCAD App (C++/Python)"]
    end

    A -- "Dispatched to" --> B
    B -- "Invokes TOOL" --> C
    C -- "Uses Client" --> D
    D -- "XML-RPC Call" --> E
    E -- "Executes" --> F
```

**Sources:**
- `[src/capabilities/freecad/tools/create_object.py:1-20]()`
- `[cookbooks/freecad/usage.md:15-18]()`

---

## Tool Surface

The capability exposes 14 tools categorized by their functional domain.

| Category | Tools | Description |
| :--- | :--- | :--- |
| **Documents** | `create_document`, `list_documents`, `reload_document` | Lifecycle management for FreeCAD `.FCStd` files. |
| **Objects** | `create_object`, `edit_object`, `delete_object`, `get_object`, `get_objects` | Parametric manipulation of geometry (Cube, Cylinder, Sphere, etc.). |
| **Library** | `get_parts_list`, `insert_part_from_library` | Access to pre-defined component libraries. |
| **System** | `get_view`, `execute_code`, `execute_code_async` | Viewport screenshots and raw Python execution within FreeCAD. |
| **Analysis** | `run_fem_analysis` | Invokes CalculiX for structural analysis. |

**Sources:**
- `[cookbooks/freecad/usage.md:20-34]()`

---

## Implementation Details

### Auto-Launch and Lifecycle
The server uses an auto-launch mechanism triggered by the first tool call. If `QWEN_MM_AUTOLAUNCH` is enabled, the server attempts to locate the FreeCAD binary via the `FREECAD_BINARY` environment variable or the system `PATH`. On Linux-x86_64, it can automatically download the AppImage to the `QWEN_MM_CACHE` directory if missing.

### XML-RPC Communication
Communication between the MCP server and FreeCAD is handled by a thin client.
- **Server side**: The `FreeCADMCP` addon (located in `vendor/`) starts an XML-RPC server inside FreeCAD, typically on port `9875`.
- **Client side**: The MCP tools use a `FreeCADClient` to serialize parameters and send commands to the running instance.

### FEM Analysis
The `run_fem_analysis` tool integrates with the CalculiX solver. This requires the `calculix-ccx` package to be installed on the host system.

**Sources:**
- `[cookbooks/freecad/usage.md:55-64]()`
- `[cookbooks/freecad/usage.md:88-89]()`

---

## Deployment & Configuration

### Environment Variables
The behavior of the FreeCAD capability can be tuned using the following variables in `~/.qwen-mm-plugins/config`:

| Variable | Default | Role |
| :--- | :--- | :--- |
| `FREECAD_RPC_PORT` | `9875` | The port for XML-RPC communication. |
| `QWEN_MM_AUTOLAUNCH` | `1` | Automatically start FreeCAD on first tool call. |
| `FREECAD_MCP_HEADLESS` | `0` | If `1`, runs FreeCAD without a GUI (requires `xvfb` on Linux). |
| `FREECAD_BINARY` | `None` | Manual path to the FreeCAD executable. |

### Headless Operation
For cloud or SSH environments, the capability supports headless rendering via `xvfb`. This is necessary for tools like `get_view` which require a virtual frame buffer to capture screenshots.

```mermaid
sequenceDiagram
    participant A as Agent
    participant M as MCP Server
    participant X as Xvfb (Virtual Display)
    participant F as FreeCAD Instance

    A->>M: get_view(view_name="top")
    M->>X: Ensure display :99 active
    M->>F: XML-RPC: Gui.ActiveDocument.ActiveView.saveImage(...)
    F-->>M: Image Data (Base64/Path)
    M-->>A: Visual Content Block
```

**Sources:**
- `[cookbooks/freecad/usage.md:45-51]()`
- `[cookbooks/freecad/usage.md:64-64]()`

---

## Attribution and Licensing

The `qwen-mm-plugins-freecad` capability is based on and vendors code from `neka-nat/freecad-mcp`.

- **License**: MIT (for vendored portions).
- **Upstream**: [neka-nat/freecad-mcp](https://github.com/neka-nat/freecad-mcp).
- **Third-party Licenses**: Detailed in the capability's `NOTICE.md` and `vendor/LICENSE`.

**Sources:**
- `[cookbooks/freecad/usage.md:90-95]()`
- `[src/capabilities/blender/NOTICE.md:1-21]()` *(Note: Similar attribution structure followed for FreeCAD as referenced in the Blender capability documentation)*

---

# Page: Edu-Agent Capability (qwen-mm-plugins-edu-agent)

# Edu-Agent Capability (qwen-mm-plugins-edu-agent)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [cookbooks/edu-agent/usage.md](cookbooks/edu-agent/usage.md)

</details>



The `qwen-mm-plugins-edu-agent` is a specialized **Agent Skill** designed to transform complex math and science problems into high-quality Chinese educational explainer videos or interactive pages [src/capabilities/edu-agent/.claude-plugin/plugin.json:1-10](). Unlike other capabilities in the suite, this is a **skill-only** implementation; it does not provide a standalone MCP server but instead provides the agent with a structured workflow to scaffold, render, and voice educational content [cookbooks/edu-agent/usage.md:4-5]().

## System Architecture & Data Flow

The Edu-Agent operates as a multi-stage pipeline that bridges natural language problem-solving with programmatic media generation. It leverages `hyperframes` for visual rendering and `Qwen-TTS` for high-quality audio narration.

### Video Generation Pipeline
The transformation from a problem statement (text or image) to a final MP4 video follows a strict four-stage sequence:

1.  **Solve & Script**: The model analyzes the input problem and decomposes the solution into ordered explanation steps [cookbooks/edu-agent/usage.md:13]().
2.  **Render (Hyperframes)**: For each step, the agent scaffolds an animated scene using the `npx hyperframes` CLI [cookbooks/edu-agent/usage.md:14]().
3.  **Voice (Qwen-TTS)**: The agent generates narration for each step using the DashScope API [cookbooks/edu-agent/usage.md:15]().
4.  **Stitch (FFmpeg)**: The resulting visual frames and audio segments are muxed into a final MP4 container or an interactive HTML page [cookbooks/edu-agent/usage.md:16]().

### Data Flow Diagram: Natural Language to Explainer Video
This diagram illustrates how the Agent Skill orchestrates external tools and APIs to fulfill a request.

**Pipeline Orchestration**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["User Math/Science Problem (Text/Image)"]
        Script["Step-by-Step Script (Chinese)"]
    end

    subgraph "Code Entity Space"
        AgentSkill["Edu-Agent Skill (SKILL.md)"]
        Hyperframes["hyperframes CLI (Node.js)"]
        DashScope["DashScope API (Qwen-TTS)"]
        FFmpeg["ffmpeg executable"]
    end

    Input --> AgentSkill
    AgentSkill --> Script
    Script --> Hyperframes
    Script --> DashScope
    Hyperframes -->|"Visual Frames"| FFmpeg
    DashScope -->|"Audio Segments"| FFmpeg
    FFmpeg --> Output["Final MP4 Explainer Video"]
```
Sources: [cookbooks/edu-agent/usage.md:9-17](), [src/capabilities/edu-agent/.claude-plugin/plugin.json:1-10]()

## Prerequisites and Environment

Because the Edu-Agent is a skill-only plugin, its runtime dependencies must be prepared manually on the host system rather than through the `uvx` MCP installer [cookbooks/edu-agent/usage.md:18-19]().

### System Requirements
| Category | Requirement | Purpose |
| :--- | :--- | :--- |
| **Runtime** | Node.js ≥ 18 | Execution of the `hyperframes` rendering engine [cookbooks/edu-agent/usage.md:32]() |
| **CLI Tools** | `ffmpeg` | Stitches frames and audio into video [cookbooks/edu-agent/usage.md:34]() |
| **Python Libraries** | `dashscope`, `soundfile`, `numpy`, `requests` | Audio generation and data processing [cookbooks/edu-agent/usage.md:33]() |
| **API Keys** | `DASHSCOPE_API_KEY` | Authentication for Qwen-TTS narration [cookbooks/edu-agent/usage.md:35]() |

### Configuration
Environment variables and API keys can be managed via:
*   Global config: `~/.qwen-mm-plugins/config` [cookbooks/edu-agent/usage.md:39]()
*   Guided installer: `bash install.sh` [cookbooks/edu-agent/usage.md:39]()
*   Verification: `bash install.sh verify` [cookbooks/edu-agent/usage.md:39]()

## Design System and References

The capability relies on a structured design system to ensure consistency in the generated educational content.

*   **design-system.md**: Defines the visual and pedagogical standards for the generated scenes, ensuring that math and science notations are rendered correctly within the `hyperframes` environment.
*   **references/**: Contains assets and templates used by the agent to scaffold the explainer videos.

### Component Interaction
```mermaid
graph LR
    subgraph "Agent Skill Context"
        Skill["Edu-Agent (SKILL.md)"]
        DesignSys["design-system.md"]
        RefDir["references/ structure"]
    end

    subgraph "External Tooling"
        NodeJS["Node.js (hyperframes)"]
        PyEnv["Python (dashscope/soundfile)"]
    end

    Skill --> DesignSys
    Skill --> RefDir
    DesignSys --> NodeJS
    RefDir --> PyEnv
```
Sources: [cookbooks/edu-agent/usage.md:30-40](), [src/capabilities/edu-agent/.claude-plugin/plugin.json:1-10]()

## Installation
The Edu-Agent is registered as part of the `qwen-mm-plugins` marketplace and can be installed via the Claude plugin system:

```bash
claude plugin marketplace add https://github.com/QwenLM/Qwen-MM-Plugins.git
claude plugin install qwen-mm-plugins-edu-agent@qwen-mm-plugins
```
Sources: [cookbooks/edu-agent/usage.md:25-28](), [.claude-plugin/marketplace.json:22-25]()

---

# Page: Example Capability (qwen-mm-plugins-example)

# Example Capability (qwen-mm-plugins-example)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/en/how_to_add_new_capability.md](docs/en/how_to_add_new_capability.md)
- [docs/zh/how_to_add_new_capability.md](docs/zh/how_to_add_new_capability.md)

</details>



The **Example Capability** serves as the canonical template and architectural reference for developing new plugins within the Qwen-MM-Plugins ecosystem. Located under `src/capabilities/example/`, it demonstrates the standard directory structure, the `TOOL` + `handle` discovery pattern, lazy dependency loading, and the integration of system-level dependencies.

## Purpose and Scope

The `qwen-mm-plugins-example` capability is not intended for production use but acts as a "runnable documentation" for developers. It provides five reference tools that cover common plugin behaviors:
*   **Echo**: Basic text processing and Pydantic argument validation.
*   **Swatch**: Image generation using `PIL` and shared content utilities.
*   **Film Strip**: Multi-frame image output, mimicking video processing tools.
*   **Describe**: Integration with OpenAI-compatible vision APIs via `shared.env`.
*   **Config Probe**: Demonstrates the configuration precedence logic (Environment > Config File > Default).

Sources: [docs/en/how_to_add_new_capability.md:5-23](), [src/capabilities/example/qwen_mm_plugins_example/tools/echo.py:33-43]()

## Architecture & Data Flow

The Example capability follows the two-tier architecture of the repository: an **Agent Skill** (high-level NL instructions) and an **MCP Server** (low-level tool execution).

### Natural Language to Code Mapping

The following diagram bridges the conceptual "Natural Language Space" (how an LLM or User perceives the capability) to the "Code Entity Space" (how the files and functions are structured).

**Natural Language to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (LLM/User View)"
        A["Skill: Example Assistant"]
        B["Tool: echo(message, repeat)"]
        C["Tool: swatch(color)"]
    end

    subgraph "Code Entity Space (src/capabilities/example/)"
        direction LR
        A1["SKILL.md"]
        B1["tools/echo.py"]
        C1["tools/swatch.py"]
        D1["__init__.py"]
        E1["mcp_framework.py"]
    end

    A -.->|Refers to| A1
    B -.->|Implemented in| B1
    C -.->|Implemented in| C1
    
    B1 -->|Exports TOOL dict| D1
    C1 -->|Exports TOOL dict| D1
    D1 -->|build_registry| E1
    
    style A1 stroke-dasharray: 5 5
    style B1 stroke-dasharray: 5 5
    style C1 stroke-dasharray: 5 5
```
Sources: [docs/en/how_to_add_new_capability.md:11-23](), [docs/en/how_to_add_new_capability.md:27-44]()

### Execution Data Flow

When a harness (like Claude Code or Gemini CLI) invokes a tool, the data flows through the Pydantic validation layer before reaching the implementation `handle`.

**Tool Execution Flow**
```mermaid
sequenceDiagram
    participant H as Harness (Claude/Codex)
    participant F as mcp_framework.py
    participant T as tools/echo.py (handle)
    participant S as shared/content.py

    H->>F: Call "echo" with {message: "hi", repeat: 2}
    F->>F: Validate against EchoArgs(BaseModel)
    F->>T: handle({"message": "hi", "repeat": 2})
    T->>S: Formulate MCP Content Block
    S-->>T: [{"type": "text", "text": "hi hi"}]
    T-->>F: Return List[Dict]
    F-->>H: JSON-RPC Response
```
Sources: [docs/en/how_to_add_new_capability.md:41-46](), [src/capabilities/example/qwen_mm_plugins_example/tools/echo.py:33-43]()

## Key Implementation Patterns

### 1. Tool Auto-Discovery
The capability uses `build_registry` in `__init__.py` to scan the `tools/` directory. Each tool file must export:
*   `TOOL`: A dictionary containing `name`, `description`, and `args` (a Pydantic `BaseModel`).
*   `handle(arguments: dict)`: The execution logic returning MCP-compliant content blocks.

Sources: [docs/en/how_to_add_new_capability.md:27-44](), [src/capabilities/example/qwen_mm_plugins_example/__init__.py:1-17]()

### 2. Lazy Imports
To keep the MCP server lightweight and avoid unnecessary dependency errors, heavy libraries are imported inside the `handle` function. For example, `swatch.py` only imports `PIL` when the tool is actually invoked.

Sources: [docs/en/how_to_add_new_capability.md:47-48](), [CONTRIBUTING.md:28-29]()

### 3. SYSTEM_DEPS Declaration
Non-Python dependencies (like `ffmpeg` or `magick`) are declared in the `SYSTEM_DEPS` table in `__init__.py`. The framework uses this to power the `--check-system` diagnostic flag.

| Field | Description |
| :--- | :--- |
| `label` | Human-readable name of the dependency. |
| `tools` | List of CLI binaries required (e.g., `["ffmpeg", "ffprobe"]`). |
| `hint` | Instructions for the user if the tool is missing. |

Sources: [docs/en/how_to_add_new_capability.md:47-48](), [src/capabilities/example/qwen_mm_plugins_example/__init__.py:1-17]()

## Shared Library Integration

The Example capability demonstrates how to leverage `src/shared/` utilities to ensure consistency across the codebase:

| Shared Module | Usage in Example |
| :--- | :--- |
| `shared.env` | Used by `config_probe.py` to demonstrate `get_env` precedence. |
| `shared.content` | Used by `swatch.py` and `film_strip.py` to generate standard image/text blocks. |
| `shared.api_openai` | Used by `describe.py` to interact with external LLMs. |

Sources: [docs/en/how_to_add_new_capability.md:93-105](), [src/capabilities/example/qwen_mm_plugins_example/tools/config_probe.py:1-22]()

## Development Entry Points

To test the example capability or use it as a base for a new one:

1.  **Direct Execution**: Run the server shim directly: `python3 src/capabilities/example/qwen_mm_plugins_example --version`.
2.  **System Check**: Verify dependencies: `python3 src/capabilities/example/qwen_mm_plugins_example --check-system`.
3.  **Cloning**: Copy the directory to `src/capabilities/<new_name>/` and update the `pyproject.toml` registration as detailed in the "Adding a New Capability" guide.

Sources: [docs/en/how_to_add_new_capability.md:51-61](), [docs/en/how_to_add_new_capability.md:63-91]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This guide provides a high-level overview of the development workflow for the Qwen-MM-Plugins repository. It covers the lifecycle of a contribution, from adding new capabilities to testing and continuous integration.

The repository follows a modular "Capability" architecture where each feature is isolated within its own directory under `src/capabilities/` [CLAUDE.md:48-49](). Developers interact with a shared framework and a set of automation scripts to ensure cross-harness compatibility (Claude Code, Codex, etc.).

### Development Workflow Overview

The development process typically follows these stages:
1.  **Environment Setup**: Using `scripts/dev-install.sh` to set up editable installs and dependency profiles [CONTRIBUTING.md:12-16]().
2.  **Implementation**: Adding or modifying code within `src/capabilities/<name>/` or `src/shared/` [CONTRIBUTING.md:24-25]().
3.  **Local Debugging**: Running MCP servers directly from source via `python3 src/capabilities/<cap>/<pkg>` [CLAUDE.md:30-31]().
4.  **Verification**: Running the `pytest` suite and `ruff` for linting [CLAUDE.md:40-42]().

### Development Entity Mapping

The following diagram maps the logical development tasks to the specific code entities and scripts responsible for them.

**Diagram: Task-to-Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Task_Add["Add New Feature"]
        Task_Debug["Debug Tool Execution"]
        Task_Verify["Verify Code Quality"]
    end

    subgraph "Code Entity Space"
        Script_Install["scripts/dev-install.sh"]
        Script_DevPlugin["scripts/dev-plugin.sh"]
        Framework["src/mcp_framework.py"]
        CapabilityDir["src/capabilities/&lt;name&gt;/"]
        SharedLib["src/shared/"]
        Pytest["tests/conftest.py"]
        Ruff["ruff.toml"]
    end

    Task_Add --> CapabilityDir
    Task_Add --> Framework
    Task_Debug --> Script_DevPlugin
    Task_Debug --> Script_Install
    Task_Verify --> Pytest
    Task_Verify --> Ruff
    
    CapabilityDir -.-> SharedLib
    Framework -.-> CapabilityDir
```
Sources: [CLAUDE.md:48-81](), [CONTRIBUTING.md:12-42]()

---

### Adding a New Capability
Adding a capability involves creating a structured directory that may include an **Agent Skill** (`skill/` directory with `SKILL.md`) and an **MCP Server** package [CLAUDE.md:7-15](). The MCP server must follow the `TOOL` dictionary and `handle` function pattern for auto-discovery by the framework [CLAUDE.md:53, 67]().

For a step-by-step walkthrough of directory layouts, manifest files (`plugin.json`), and registration in `pyproject.toml`, see **[Adding a New Capability](#4.1)**.

### Local Development & Debugging
Developers can test MCP servers using standard I/O by piping JSON-RPC calls directly into the server package [CLAUDE.md:38](). The repository provides `scripts/dev-install.sh` to manage environment profiles (e.g., `core`, `all`) and `scripts/dev-plugin.sh` to exercise the full plugin chain within a harness [CONTRIBUTING.md:12-16]().

For details on the four debugging modes and using `--check-system` diagnostics, see **[Local Development & Debugging](#4.2)**.

### Testing
The test suite, located in `tests/`, uses `pytest` and features auto-discovery via `conftest.py`. It includes layers for smoke/schema testing, asset rendering, and protocol verification [CLAUDE.md:41](). Some tests are marked for "reachability" to distinguish between local unit tests and those requiring external API access [CONTRIBUTING.md:44-45]().

For information on adding tests for new plugins and managing test markers, see **[Testing](#4.3)**.

### CI/CD & Scripts
Continuous Integration is handled via GitHub Actions (`ci.yml`), covering multi-platform testing (Ubuntu, macOS, Windows) and manifest validation via `check_manifests.py`. The repository also includes utility scripts for generating documentation and visualizing session traces [CLAUDE.md:80-84]().

**Diagram: CI Pipeline Logic**
```mermaid
graph LR
    subgraph "CI Workflow (ci.yml)"
        Trigger["git push"] --> Lint["ruff check"]
        Lint --> Manifest["check_manifests.py"]
        Manifest --> TestMatrix["Pytest Matrix"]
    end

    subgraph "Environment Profiles"
        Base["dev-install.sh (base)"]
        Core["dev-install.sh (core)"]
        All["dev-install.sh (all)"]
    end

    TestMatrix --> Base
    TestMatrix --> Core
    TestMatrix --> All
```
Sources: [CONTRIBUTING.md:12-16](), [CLAUDE.md:40-42]()

For details on the CI matrix, dependency management with `uv`, and trace visualization tools, see **[CI/CD & Scripts](#4.4)**.

---

### Key Contribution Rules
*   **Isolation**: Keep capability-specific code in `src/capabilities/<name>/` [CONTRIBUTING.md:24]().
*   **Lazy Imports**: Dependencies should be imported lazily to keep the base footprint small [CONTRIBUTING.md:29]().
*   **Compatibility**: Preserve existing MCP tool signatures (names, inputs, outputs) to avoid breaking harnesses [CONTRIBUTING.md:26-27]().
*   **Shared Code**: Only move code to `src/shared/` if it is utilized by multiple capabilities [CONTRIBUTING.md:25]().

Sources: [CONTRIBUTING.md:24-32]()

---

# Page: Adding a New Capability

# Adding a New Capability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/en/how_to_add_new_capability.md](docs/en/how_to_add_new_capability.md)
- [docs/zh/how_to_add_new_capability.md](docs/zh/how_to_add_new_capability.md)
- [pyproject.toml](pyproject.toml)
- [scripts/check_manifests.py](scripts/check_manifests.py)

</details>



This page provides a technical step-by-step guide for developers to extend the Qwen-MM-Plugins ecosystem by adding new capabilities. A capability in this repository is a modular unit that can contain an **Agent Skill** (high-level natural language instructions) and/or an **MCP Server** (low-level tools and APIs) [docs/en/how_to_add_new_capability.md:5-5]().

## Directory Layout

Each capability resides in a dedicated subdirectory under `src/capabilities/<name>/`. The internal structure follows a strict convention to support auto-discovery and multi-harness compatibility [docs/en/how_to_add_new_capability.md:9-23]().

```text
src/capabilities/<capability_name>/
├── skill/
│   └── SKILL.md                  # Natural language instructions & frontmatter
├── <import_name>/                # MCP server package (e.g., qwen_mm_plugins_example)
│   ├── __init__.py               # Tool registry & system dependency declaration
│   ├── __main__.py               # Generic entry shim (copied verbatim)
│   └── tools/                    # Tool implementations (.py files)
├── .claude-plugin/
│   └── plugin.json               # Manifest for Claude Code
├── .codex-plugin/
│   └── plugin.json               # Manifest for Qwen Code / Codex
└── .mcp.json                     # Shared MCP configuration for Codex/Qoder
```

**Sources:** [docs/en/how_to_add_new_capability.md:9-23](), [scripts/check_manifests.py:28-33]()

---

## The Agent Skill (SKILL.md)

The `skill/SKILL.md` file defines how the LLM should use the capability. It contains YAML frontmatter for metadata and a Markdown body for behavioral instructions [docs/en/how_to_add_new_capability.md:13-13]().

*   **Name**: A concise name for the skill.
*   **Description**: A one-sentence summary of what the skill enables.
*   **Body**: Detailed workflows, constraints, and examples for the agent.

**Sources:** [docs/en/how_to_add_new_capability.md:13-13](), [docs/en/how_to_add_new_capability.md:90-91]()

---

## MCP Server Implementation

The MCP server package name must be a valid Python identifier (e.g., `qwen_mm_plugins_mytool`) [docs/en/how_to_add_new_capability.md:14-14]().

### 1. Tool Auto-Discovery (`__init__.py`)
The `__init__.py` file initializes the server by calling `build_registry`. This function scans the specified subpackages (usually `tools/`) for `TOOL` and `handle` exports [docs/en/how_to_add_new_capability.md:15-15]().

### 2. Tool Convention (`TOOL` + `handle`)
Each tool is defined in its own file under `tools/`. It must export a `TOOL` dictionary containing a Pydantic `args` model and a `handle` function [docs/en/how_to_add_new_capability.md:27-44]().

**Data Flow: Natural Language to Tool Execution**

| Natural Language Space | Bridge Entity | Code Entity Space |
| :--- | :--- | :--- |
| "Echo this message" | `TOOL["name"]` | `echo.py` |
| Argument Schema | `EchoArgs(BaseModel)` | `TOOL["args"]` |
| Execution Logic | `handle(arguments)` | `def handle(...)` |
| Response Content | MCP Content Blocks | `[{"type": "text", ...}]` |

**Sources:** [docs/en/how_to_add_new_capability.md:27-46](), [docs/zh/how_to_add_new_capability.md:27-46]()

### 3. System Dependencies (`SYSTEM_DEPS`)
Capabilities requiring external binaries (e.g., `ffmpeg`, `blender`) must declare them in the `SYSTEM_DEPS` table in `__init__.py`. This allows the framework to perform diagnostics via the `--check-system` flag [docs/en/how_to_add_new_capability.md:47-47]().

**Sources:** [docs/en/how_to_add_new_capability.md:47-47](), [CONTRIBUTING.md:28-29]()

---

## Registration and Manifests

A new capability must be registered in three places to be recognized by the build system and various agent harnesses [scripts/check_manifests.py:2-19]().

### 1. `pyproject.toml`
You must add the capability to the global project configuration to enable installation via `pip` or `uv` [docs/en/how_to_add_new_capability.md:65-83]():
*   **`[project.scripts]`**: Define the console entry point: `qwen-mm-plugins-<name> = "<import_name>.__main__:main"` [pyproject.toml:71-77]().
*   **`[project.optional-dependencies]`**: List required Python packages [pyproject.toml:47-65]().
*   **`[tool.setuptools.package-dir]`**: Map the import name to the physical directory [pyproject.toml:95-103]().

### 2. Plugin Manifests
Each harness requires a specific manifest format [scripts/check_manifests.py:111-145]():
*   **Claude Code**: `.claude-plugin/plugin.json` containing `name`, `version`, and `mcpServers` [docs/en/how_to_add_new_capability.md:84-87]().
*   **Qwen Code/Codex**: `.codex-plugin/plugin.json` and a separate `.mcp.json` [docs/en/how_to_add_new_capability.md:88-88]().

### 3. Marketplace Registration
Add the capability to `.claude-plugin/marketplace.json` so it can be discovered by the `claude plugin install` command [docs/en/how_to_add_new_capability.md:84-84]().

**Sources:** [docs/en/how_to_add_new_capability.md:65-88](), [pyproject.toml:71-103](), [scripts/check_manifests.py:2-19]()

---

## Capability Architecture Diagram

The following diagram illustrates how a capability integrates with the shared framework and external harnesses.

**Capability Integration Flow**
```mermaid
graph TD
    subgraph "Harness_Space"
        [Claude_Code]
        [Qwen_Code_Codex]
    end

    subgraph "Capability_Directory"
        [SKILL.md]
        [plugin.json]
        [mcp_json]
        
        subgraph "MCP_Package"
            [__init__.py_Registry]
            [__main__.py_Shim]
            [tools_dir]
        end
    end

    subgraph "Core_Framework"
        [mcp_framework.py]
        [shared_library]
    end

    [Claude_Code] --> [plugin.json]
    [Qwen_Code_Codex] --> [mcp_json]
    [plugin.json] --> [__main__.py_Shim]
    [__main__.py_Shim] --> [mcp_framework.py]
    [mcp_framework.py] --> [__init__.py_Registry]
    [__init__.py_Registry] --> [tools_dir]
    [tools_dir] -.-> [shared_library]
```

**Sources:** [docs/en/how_to_add_new_capability.md:9-23](), [scripts/check_manifests.py:2-19](), [CONTRIBUTING.md:24-25]()

---

## Development Checklist

1.  **Template**: Copy `src/capabilities/example/` to `src/capabilities/<your-name>/` [docs/en/how_to_add_new_capability.md:5-5]().
2.  **Rename**: Rename the inner package directory to a valid Python identifier [docs/en/how_to_add_new_capability.md:65-65]().
3.  **Tools**: Implement tools in `tools/` using the `TOOL` + `handle` pattern [docs/en/how_to_add_new_capability.md:27-27]().
4.  **Shared Utils**: Use `src/shared/` for common tasks like image processing (`shared.image`) or environment access (`shared.env`) [docs/en/how_to_add_new_capability.md:93-104]().
5.  **Manifests**: Update all `plugin.json` files and `marketplace.json` [docs/en/how_to_add_new_capability.md:84-88]().
6.  **Verify**: Run `scripts/check_manifests.py` to ensure all registration surfaces are consistent [scripts/check_manifests.py:2-19]().
7.  **Test**: Run `python3 -m pytest tests/` after adding the new capability to the test suite [CONTRIBUTING.md:39-39]().

**Sources:** [docs/en/how_to_add_new_capability.md:5-104](), [CONTRIBUTING.md:34-42](), [scripts/check_manifests.py:1-19]()

---

# Page: Local Development & Debugging

# Local Development & Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/local_development.md](docs/en/local_development.md)
- [docs/zh/local_development.md](docs/zh/local_development.md)
- [scripts/dev-install.sh](scripts/dev-install.sh)
- [scripts/dev-plugin.sh](scripts/dev-plugin.sh)

</details>



This page outlines the four primary methodologies for developing and debugging Qwen-MM-Plugins locally. These modes range from low-level unit testing of Python logic to end-to-end validation of the Model Context Protocol (MCP) and harness integration. All commands should be executed from the repository root.

## 1. Editable Installation & Unit Testing

The most direct way to debug basic functionality is via an editable install. This allows you to `import` capability packages directly into your Python environment and have changes to the source code take effect immediately without re-installation [docs/en/local_development.md:7-9]().

### dev-install.sh
The `scripts/dev-install.sh` script automates this process using `uv` (if a venv is active) or `pip` [scripts/dev-install.sh:16-20](). It supports three dependency profiles:
*   **Base**: Enough to import modules and run servers from source [scripts/dev-install.sh:6]().
*   **Core**: Includes vision and the full visualization stack [scripts/dev-install.sh:7]().
*   **All**: Includes heavy dependencies like `geopandas`, `trimesh`, and `playwright` [scripts/dev-install.sh:8]().

```bash
scripts/dev-install.sh core
python -m pytest tests/
```

**Sources:** [docs/en/local_development.md:7-20](), [scripts/dev-install.sh:1-24]()

---

## 2. Direct Source Execution

MCP servers can be executed directly as Python modules. The `__main__.py` in each capability package automatically appends the `src/` directory and its own capability path to `sys.path`, enabling execution from any working directory [docs/en/local_development.md:22-32]().

### Diagnostic Flags
Every MCP server supports standard diagnostic flags for environment verification:
*   `--version`: Prints the current version.
*   `--check-system`: Executes the `SYSTEM_DEPS` check to verify external binaries (like `ffmpeg` or `magick`) are available.

### Stdio Testing
Because MCP utilizes JSON-RPC over standard input/output, you can manually pipe requests to the server to verify tool registration and basic responses [docs/en/local_development.md:27-30]().

**Source-to-Process Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["Developer"]
    end

    subgraph "Code Entity Space"
        CMD["python3 src/capabilities/core/qwen_mm_plugins_core"]
        Main["__main__.py"]
        Framework["mcp_framework.py"]
        Registry["TOOL Registry"]
    end

    User -- "Runs" --> CMD
    CMD -- "Invokes" --> Main
    Main -- "Calls run_main()" --> Framework
    Framework -- "Discovers" --> Registry
```

**Sources:** [docs/en/local_development.md:22-32]()

---

## 3. Harness Integration Debugging

To debug how a harness (like Claude Code) interacts with the server, you can register the local source directory directly. This bypasses the plugin marketplace and installation lifecycle.

### Registration Workflow
1.  **Skill Symlinking**: Create a symbolic link from the capability's `skill` directory to the harness's skill path [docs/en/local_development.md:39-40]().
2.  **MCP Registration**: Add the MCP server using a direct `python3` command pointing to the source directory [docs/en/local_development.md:41-42]().

```bash
# Example for Claude Code
ln -s "$(pwd)/src/capabilities/core/skill" ~/.claude/skills/qwen-mm-plugins-core
claude mcp add qwen-mm-plugins-core -- python3 "$(pwd)/src/capabilities/core/qwen_mm_plugins_core"
```

In this mode, tool names follow the format `mcp__<capability_name>__<tool_name>` (e.g., `mcp__qwen-mm-plugins-core__vision_chat`) [docs/en/local_development.md:44-45](). To pick up code changes, simply trigger a reconnection in the harness (e.g., via `/mcp` in Claude Code).

**Sources:** [docs/en/local_development.md:34-48]()

---

## 4. Full Plugin Chain Verification

To verify the `plugin.json` manifest, marketplace registration, and the `uvx` installation flow, use `scripts/dev-plugin.sh`. This exercises the "Production-like" path using local un-pushed code [docs/en/local_development.md:49-52]().

### dev-plugin.sh Logic
The script performs an in-place modification of the capability's manifests (`.claude-plugin/plugin.json` and `.mcp.json`):
1.  It replaces the remote Git reference (`git+https://github.com/QwenLM/Qwen-MM-Plugins.git@main`) with a local `file://` URI [scripts/dev-plugin.sh:34-39]().
2.  It injects the `--refresh` flag into the `uvx` arguments to ensure the local package is rebuilt on every launch [scripts/dev-plugin.sh:40-42]().

**Data Flow: Local Marketplace Simulation**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Dev["Developer"]
        Harness["Harness (e.g. Claude)"]
    end

    subgraph "Code Entity Space"
        Script["dev-plugin.sh"]
        Manifest["plugin.json"]
        Marketplace["marketplace.json"]
        UVX["uvx --refresh file://..."]
    end

    Dev -- "Executes" --> Script
    Script -- "Modifies" --> Manifest
    Dev -- "marketplace add" --> Marketplace
    Marketplace -- "Reads local" --> Manifest
    Harness -- "Spawns" --> UVX
    UVX -- "Loads" --> Dev
```

### Reversion
It is critical to run `scripts/dev-plugin.sh <cap> --revert` before committing changes, as the script modifies files tracked by Git to point to your local filesystem [scripts/dev-plugin.sh:24-28]().

**Sources:** [docs/en/local_development.md:49-64](), [scripts/dev-plugin.sh:1-64]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.gitignore](.gitignore)
- [docs/en/testing.md](docs/en/testing.md)
- [docs/zh/testing.md](docs/zh/testing.md)

</details>



The Qwen-MM-Plugins test suite is located in the `tests/` directory and is designed to validate MCP servers, shared framework components, and rendering logic across diverse environments. The suite employs a multi-layered approach ranging from in-process smoke tests to end-to-end protocol validation using subprocess execution.

## Test Infrastructure & Auto-Discovery

The testing environment is initialized via `tests/conftest.py`, which performs dynamic path manipulation to ensure plugins are importable without manual installation.

### Path Management and Discovery
`conftest.py` automatically adds the `src/` directory and every sub-directory within `src/capabilities/` to `sys.path` [docs/en/testing.md:7-8](). This allows tests to simply `import qwen_mm_plugins_<capability_name>` regardless of whether the package has been installed in the current environment.

### Protocol Testing (mcp_call)
For end-to-end validation, the suite provides the `mcp_call()` fixture. This utility launches a specific MCP server as a subprocess, enabling tests to exercise the full `initialize` -> `tools/list` -> `tools/call` lifecycle over a real stdio transport [docs/en/testing.md:41-42]().

### Data Flow: Test Execution
The following diagram illustrates how a test interacts with the plugin code via different layers.

**Test Interaction Layers**
```mermaid
graph TD
    subgraph "Test Space"
        A["pytest (tests/test_*.py)"]
    end

    subgraph "Execution Layers"
        B["In-Process (Direct Import)"]
        C["mcp_call() Fixture (Subprocess)"]
    end

    subgraph "Code Entity Space"
        D["src/mcp_framework.py"]
        E["src/capabilities/<cap>/"]
        F["FastMCP / stdio"]
    end

    A --> B
    A --> C
    B --> D
    B --> E
    C --> F
    F --> D
    F --> E
```
**Sources:** [docs/en/testing.md:5-12](), [docs/en/testing.md:41-42]()

---

## Test Layers

Testing is organized into four distinct layers based on the complexity and output of the plugin.

### 1. Smoke & Schema Layer (Required)
Validates that the MCP server correctly exports its tool definitions and that the `handle()` functions respond to basic inputs.
*   **Target:** `list_tools()` and `get_handler()`.
*   **Example:** `tests/test_example.py` for local logic; `tests/test_video_edit.py` for remote service stubs [docs/en/testing.md:27-37]().

### 2. Rendering & Asset Layer
Validates tools that produce visual or textual assets (e.g., PDF rendering, SVG generation).
*   **Small Assets:** Stored in `tests/assets/` and tested via `test_renderers.py` [docs/en/testing.md:39-40]().
*   **Large/Real Assets:** Stored in `tests/assets/real/` and tested via `test_visualize_real.py` [docs/en/testing.md:39-40]().
*   **Behavior:** Tests are designed to `skip` (rather than fail) if specific system dependencies (like FFmpeg or FreeCAD) are missing [docs/en/testing.md:39-40]().

### 3. Protocol & stdio Layer
Ensures the server adheres to the Model Context Protocol (MCP) when communicating over stdio.
*   **Target:** Subprocess communication, initialization handshake, and error handling for missing configurations (e.g., missing `graph_memory.json`) [docs/en/testing.md:14-15](), [docs/en/testing.md:41-42]().

### 4. Anti-Drift Layer
Guards against regressions in duplicated logic or version mismatches.
*   **Target:** Byte-identical file checks and version consistency (e.g., `mcp_framework.__version__`) [docs/en/testing.md:21-21]().
*   **Implementation:** Managed in `tests/test_repo_sync.py` [docs/en/testing.md:43-44]().

---

## Existing Test Suite

| Test File | Target Component | Description |
| :--- | :--- | :--- |
| `test_tools.py` | `qwen-mm-plugins-core` | In-process `handle()` calls and full stdio lifecycle [docs/en/testing.md:11-12](). |
| `test_mcp_framework.py` | `src/mcp_framework.py` | Validates `tool_schema` transforms and `build_registry` [docs/en/testing.md:12-13](). |
| `test_api_clients.py` | `src/shared/` | Tests `api_openai`, `api_dashscope`, and `retry` logic [docs/en/testing.md:13-14](). |
| `test_video_memory.py` | `video-memory` | Protocol testing for graph memory queries [docs/en/testing.md:14-15](). |
| `test_blender.py` | `blender` | Surface tests for thin-client and app-launch degradation [docs/en/testing.md:18-19](). |
| `test_launch_autoinstall.py`| App Launchers | Hermetic testing of auto-downloaders via monkeypatching [docs/en/testing.md:19-20](). |
| `test_repo_sync.py` | Project Integrity | Consistency of build copies and framework versions [docs/en/testing.md:21-21](). |

**Sources:** [docs/en/testing.md:9-21]()

---

## Continuous Integration (CI)

The project uses GitHub Actions (`.github/workflows/ci.yml`) to run tests across Linux and macOS.

### CI Workflow Steps
1.  **Environment Setup:** Uses `uv` to sync all extras and dependencies [ .github/workflows/ci.yml:24-32]().
2.  **Service-Free Testing:** Executes `pytest` with the marker `-m "not reachability"`. This excludes tests that require external network access or specific hardware [ .github/workflows/ci.yml:34-46]().
3.  **Manifest Validation:** Runs `scripts/check_manifests.py` to ensure `.mcp.json` and other plugin manifests are consistent [ .github/workflows/ci.yml:48-50]().
4.  **Syntax Check:** Performs `bash -n` checks on all installation and capability-specific shell scripts [ .github/workflows/ci.yml:52-57]().

**Sources:** [.github/workflows/ci.yml:1-57]()

---

## Adding Tests for a New Plugin

When contributing a new capability, follow this workflow:

### Step 1: Create Smoke Test
Create `tests/test_<yourname>.py`.
```python
import qwen_mm_plugins_<yourname> as m

def test_lists_tools():
    # Verify tool discovery
    assert {t["name"] for t in m.list_tools()} == {"my_tool"}

def test_handler():
    # Verify basic response structure
    result = m.get_handler("my_tool")({"param": "val"})
    assert result[0]["type"] == "text"
```
**Sources:** [docs/en/testing.md:29-37]()

### Step 2: Add Protocol Tests
If the server has complex stdio behavior, add a test case using the `mcp_call` fixture to simulate a real client interaction [docs/en/testing.md:41-42]().

### Step 3: Register Anti-Drift Guards
If your plugin duplicates any files (e.g., shared scripts), add a check in `tests/test_repo_sync.py` to ensure they stay in sync [docs/en/testing.md:43-44]().

### Step 4: Verification
Run the local suite and linter:
```bash
python3 -m pytest tests/test_<yourname>.py -v
ruff format . && ruff check . --fix
```
**Sources:** [docs/en/testing.md:47-51]()

---

# Page: CI/CD & Scripts

# CI/CD & Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [ruff.toml](ruff.toml)
- [scripts/check_manifests.py](scripts/check_manifests.py)
- [scripts/gen_env_docs.py](scripts/gen_env_docs.py)
- [scripts/trace_viz/_trace_html.py](scripts/trace_viz/_trace_html.py)
- [scripts/trace_viz/claude_session_viz.py](scripts/trace_viz/claude_session_viz.py)
- [scripts/trace_viz/codex_session_viz.py](scripts/trace_viz/codex_session_viz.py)

</details>



This page covers the automated validation workflows and utility scripts used to maintain the Qwen-MM-Plugins codebase. The project employs a multi-platform GitHub Actions CI suite and specialized scripts for manifest validation, documentation generation, and session visualization.

## GitHub Actions CI Workflow

The project's primary CI pipeline is defined in `.github/workflows/ci.yml`. It ensures cross-platform compatibility and code integrity through a matrix of tests and syntax checks.

### Test Matrix and Environment
The `test` job runs on both `ubuntu-latest` and `macos-latest` [.github/workflows/ci.yml:12-18](). It utilizes `uv` for high-performance dependency management and environment isolation [.github/workflows/ci.yml:24-32](). 

A separate `windows-checkout` job validates that the repository can be checked out on Windows without path-related errors (e.g., reserved DOS names or forbidden characters) [.github/workflows/ci.yml:59-68]().

### CI Pipeline Steps
1.  **Dependency Resolution**: Uses `uv sync --all-extras` to ensure all capability-specific dependencies can be resolved for Python 3.12 [.github/workflows/ci.yml:31-32]().
2.  **Pytest Execution**: Runs the test suite while explicitly excluding "reachability" tests (which require external network/API access) using the `-m "not reachability"` marker [.github/workflows/ci.yml:34-46]().
3.  **Manifest Validation**: On Linux runners, it executes `scripts/check_manifests.py` to ensure consistency between registration files [.github/workflows/ci.yml:48-50]().
4.  **Bash Syntax Checks**: Uses `bash -n` to validate the syntax of all shell scripts, including installers and video-memory build pipelines [.github/workflows/ci.yml:52-58]().

### CI Data Flow and Entity Association

The following diagram illustrates how the CI workflow interacts with various codebase entities to validate a Pull Request.

**CI Validation Logic**
```mermaid
graph TD
    PR["Pull Request / Push"] --> CI_YML[".github/workflows/ci.yml"]
    
    subgraph "Validation Engines"
        CI_YML --> UV["uv sync (Dependency Check)"]
        CI_YML --> PYTEST["pytest -m 'not reachability'"]
        CI_YML --> MANIFEST["scripts/check_manifests.py"]
        CI_YML --> BASH_N["bash -n (Syntax Check)"]
    end
    
    PYTEST --> TESTS["tests/conftest.py"]
    MANIFEST --> PYPROJECT["pyproject.toml"]
    MANIFEST --> MARKET["marketplace.json"]
    MANIFEST --> PLUGIN_JSON[".claude-plugin/plugin.json"]
    
    BASH_N --> INSTALL["install.sh"]
    BASH_N --> MEM_SH["build_memory.sh"]
```
**Sources:** [.github/workflows/ci.yml:1-68](), [scripts/check_manifests.py:1-20]()

---

## Manifest Validation (`check_manifests.py`)

The `scripts/check_manifests.py` utility is a critical diagnostic tool that prevents "registration drift." It verifies that a capability is correctly declared across three distinct surfaces:

1.  **Marketplace**: `.claude-plugin/marketplace.json` must point to a valid directory containing a `plugin.json` [scripts/check_manifests.py:8-9]().
2.  **Plugin Manifests**: The `.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`, and `.mcp.json` files within a capability folder must have matching names and versions [scripts/check_manifests.py:10-13]().
3.  **Python Packaging**: `pyproject.toml` must contain the correct `[project.scripts]` entry point and `[tool.setuptools.package-dir]` mapping for the capability's MCP server [scripts/check_manifests.py:14-15]().

**Key Functions:**
*   `framework_version()`: Extracts the current version from `src/mcp_framework.py` to ensure all manifests are in sync [scripts/check_manifests.py:55-61]().
*   `check_capability()`: The main validation loop that enforces the `qwen-mm-plugins-` prefix and verifies that skill-only capabilities do not accidentally declare MCP servers [scripts/check_manifests.py:106-160]().

**Sources:** [scripts/check_manifests.py:1-160]()

---

## Documentation & Utility Scripts

### Environment Variable Docs (`gen_env_docs.py`)
This script automates the generation of Markdown tables for environment variables. It parses `src/shared/env.py` using the Python `ast` module to read the `CONFIG_FIELDS` list without executing the code [scripts/gen_env_docs.py:31-48]().
*   **Verification Mode**: When run with `--check`, it verifies that every variable defined in the code is documented in `CLAUDE.md` [scripts/gen_env_docs.py:66-88]().

### Trace Visualization (`trace_viz/`)
The `trace_viz` package is used to generate the interactive HTML traces found in the project's cookbooks. It normalizes session logs from different agent harnesses into a unified format.

| Script | Purpose |
|:---|:---|
| `_trace_html.py` | Shared rendering engine. Converts a normalized conversation into HTML with folded thinking blocks and filmstrip image views [scripts/trace_viz/_trace_html.py:1-25](). |
| `claude_session_viz.py` | Parses Claude Code `.jsonl` session files [scripts/trace_viz/claude_session_viz.py:1-23](). |
| `codex_session_viz.py` | Parses Codex `rollout-*.jsonl` files, handling specific logic for encrypted reasoning and data-URI images [scripts/trace_viz/codex_session_viz.py:1-21](). |

**Trace Rendering Flow**
```mermaid
graph LR
    CLAUDE_JSONL["Claude .jsonl"] --> CLAUDE_VIZ["claude_session_viz.py"]
    CODEX_JSONL["Codex .jsonl"] --> CODEX_VIZ["codex_session_viz.py"]
    
    CLAUDE_VIZ --> NORM["Normalized Conversation Object"]
    CODEX_VIZ --> NORM
    
    NORM --> HTML_RENDER["_trace_html.py:render_html()"]
    HTML_RENDER --> OUTPUT["Cookbook Trace (.html)"]
    
    subgraph "Normalization Logic"
        NORM -- "Turn" --> USER["user_text"]
        NORM -- "Turn" --> BLOCKS["blocks (text/thinking/tool)"]
        NORM -- "Turn" --> RESULTS["results (images/text)"]
    end
```
**Sources:** [scripts/trace_viz/_trace_html.py:7-25](), [scripts/trace_viz/claude_session_viz.py:35-126](), [scripts/trace_viz/codex_session_viz.py:65-131]()

---

## Linting Configuration

The project uses `ruff` for linting and formatting, configured in `ruff.toml`.

*   **Rules**: Focuses on `E` (Error), `F` (Pyflakes), `W` (Warning), and `I` (Isort) [ruff.toml:19]().
*   **Exclusions**: Specifically excludes third-party vendored code in Blender and FreeCAD capabilities to avoid false positives on application-injected globals [ruff.toml:11-16]().
*   **First-Party Imports**: Explicitly defines `mcp_framework`, `shared`, and all capability packages as first-party to ensure deterministic import grouping [ruff.toml:25-34]().

**Sources:** [ruff.toml:1-35]()

---

# Page: Cookbooks & Usage Examples

# Cookbooks & Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookbooks/blender/usage.md](cookbooks/blender/usage.md)
- [cookbooks/core/usage.md](cookbooks/core/usage.md)
- [cookbooks/edu-agent/usage.md](cookbooks/edu-agent/usage.md)
- [cookbooks/freecad/usage.md](cookbooks/freecad/usage.md)
- [cookbooks/video-edit/usage.md](cookbooks/video-edit/usage.md)
- [cookbooks/video-memory/usage.md](cookbooks/video-memory/usage.md)

</details>



This section provides a practical guide to using **Qwen-MM-Plugins** through worked examples, visual traces, and capability-specific recipes. The `cookbooks/` directory serves as a living library of what the agent can achieve when equipped with these plugins.

### Overview of Capability Cookbooks

The cookbooks are organized by capability, each providing the necessary installation steps, environment configuration, and "Cases"—real-world examples of the agent solving complex multimodal tasks.

| Capability | Primary Focus | Key Tools |
| :--- | :--- | :--- |
| **Core & Vision** | Foundation vision & web | `read_video`, `vision_chat`, `grounding`, `web_search` |
| **Video Memory** | Long-video analysis | `get_super_events`, `search_nodes`, `search_ocr_text` |
| **Video Edit** | Content generation | `wan_t2v`, `qwen_tts`, `happyhorse`, `qwen_image` |
| **Blender** | 3D modeling & rendering | `execute_blender_code`, `search_polyhaven_assets` |
| **FreeCAD** | Parametric CAD & FEM | `create_object`, `run_fem_analysis`, `execute_code` |
| **Edu-Agent** | Educational videos | *Skill-only (no MCP tools)* |

### Connecting Natural Language to Code Entities

The following diagrams illustrate how user intent is translated into specific code executions across different plugin domains.

**Diagram 1: Vision and Web Orchestration**
This diagram bridges the gap between a user asking to "find and describe an object" and the underlying `qwen-mm-plugins-core` tool implementations.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["'Find the cakes in this image and tell me where they are'"]
    end

    subgraph "Code Entity Space (qwen-mm-plugins-core)"
        direction LR
        Grounding["grounding() [src/capabilities/core/mcp/tools/apis.py]"]
        DrawBBox["draw_bbox() [src/capabilities/core/mcp/tools/producers.py]"]
        VisionChat["vision_chat() [src/capabilities/core/mcp/tools/apis.py]"]
    end

    UserQuery --> Grounding
    Grounding --> DrawBBox
    DrawBBox --> VisionChat
    VisionChat --> Result["Annotated Image + Description"]
```
**Sources:** [cookbooks/core/usage.md:16-25](), [src/capabilities/core/mcp/tools/apis.py:1-100](), [src/capabilities/core/mcp/tools/producers.py:1-50]()

**Diagram 2: 3D Asset Creation Workflow**
This diagram shows how a request for a 3D model triggers the thin-client architecture of the Blender plugin.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Request["'Generate a 3D chair and render it in Cycles'"]
    end

    subgraph "Code Entity Space (qwen-mm-plugins-blender)"
        direction TB
        Launch["_launch.py [src/capabilities/blender/mcp/_launch.py]"]
        ExecCode["execute_blender_code() [src/capabilities/blender/mcp/tools/scene.py]"]
        Hyper3D["generate_hyper3d_model_via_text() [src/capabilities/blender/mcp/tools/assets.py]"]
        Addon["blender-mcp addon [vendor/addon.py]"]
    end

    Request --> Launch
    Launch --> Hyper3D
    Hyper3D --> ExecCode
    ExecCode -- "XML-RPC / Stdio" --> Addon
```
**Sources:** [cookbooks/blender/usage.md:16-37](), [src/capabilities/blender/mcp/_launch.py:1-20](), [src/capabilities/blender/mcp/tools/scene.py:1-30]()

---

### Detailed Cookbook Links

#### [Core & Vision Cookbook](#5.1)
Covers foundational multimodal operations. It includes examples of reading 35-page PDFs, extracting figures, and performing spatial grounding (bounding boxes) on images.
*   **Key Example:** Using `read_video` and `read_image` in tandem with `web_search` to identify landmarks.
*   **Details:** For detailed traces and DashScope API setup, see [Core & Vision Cookbook](#5.1).
*   **Sources:** [cookbooks/core/usage.md:1-89]()

#### [3D Modeling Cookbooks (Blender & FreeCAD)](#5.2)
Focuses on long-form video understanding and automated video production.
*   **Memory:** Demonstrates the 4-level graph hierarchy (`Root` → `SuperEvent` → `MacroEvent` → `Subgraph`) used to query 30-minute videos.
*   **Edit:** Demonstrates using `wan_t2v` and `qwen_tts` to generate assets that are then stitched by the agent's editing skill.
*   **Sources:** [cookbooks/video-memory/usage.md:1-80](), [cookbooks/video-edit/usage.md:1-48]()

#### [3D Modeling Cookbooks (Blender & FreeCAD)](#5.2)
Explains how to drive professional 3D software via an agent.
*   **Blender:** Focuses on creative modeling, asset import from PolyHaven/Sketchfab, and high-quality rendering.
*   **FreeCAD:** Focuses on engineering tasks, including parametric part creation and Finite Element Analysis (FEM) using `run_fem_analysis`.
*   **Details:** For tool listings and auto-launch configuration, see [3D Modeling Cookbooks (Blender & FreeCAD)](#5.2).
*   **Sources:** [cookbooks/blender/usage.md:1-97](), [cookbooks/freecad/usage.md:1-95]()

---

### How to Add New Cookbook Entries
The project encourages adding "Cases" to existing cookbooks. A case can be added in two formats:
1.  **Trace:** A full session rendered to a self-contained HTML page using the project's trace visualization tools.
2.  **Result:** A simple query paired with a public link to the produced artifact (e.g., a generated MP4 or a `.blend` file) and a preview screenshot.

**Sources:** [cookbooks/core/usage.md:73-80](), [cookbooks/blender/usage.md:73-80]()

---

# Page: Core & Vision Cookbook

# Core & Vision Cookbook

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookbooks/core/assets/cc-basic-use.png](cookbooks/core/assets/cc-basic-use.png)
- [cookbooks/core/assets/codex-api-use.png](cookbooks/core/assets/codex-api-use.png)
- [cookbooks/core/assets/qwenwork-install.png](cookbooks/core/assets/qwenwork-install.png)
- [cookbooks/core/usage.md](cookbooks/core/usage.md)

</details>



This cookbook provides worked examples and technical deep-dives for the `qwen-mm-plugins-core` capability. It serves as the foundational vision layer for the Qwen-MM-Plugins ecosystem, enabling agents to perceive, analyze, and manipulate multimodal content through a unified MCP interface.

## Purpose and Scope

The `qwen-mm-plugins-core` capability bridges the gap between raw binary files (images, videos, documents) and the LLM's reasoning space. It provides:
1.  **Native Content Reading**: Direct ingestion of visual data into the model's context window.
2.  **Multimodal APIs**: High-level reasoning tasks (OCR, Grounding, ASR) powered by DashScope.
3.  **Visual Output Utilities**: Tools to modify or annotate visual data (cropping, drawing bounding boxes).
4.  **Web Perception**: Integrating real-time search and extraction to ground visual findings in world knowledge.

### Architectural Overview: Natural Language to Code Entity Space

The following diagram illustrates how natural language requests from a user are routed through the MCP server to specific Python implementations within the `core` capability.

**Diagram 1: Request Routing to Core Entities**
```mermaid
graph TD
    User["User Prompt"] -- "Natural Language" --> Harness["Agent Harness (Claude Code / Codex)"]
    Harness -- "MCP Tool Call" --> Server["src/capabilities/core/mcp_server/__main__.py"]
    
    subgraph "Core Capability Entities"
        Server -- "tool: read_image" --> ImageReader["src/capabilities/core/mcp_server/readers/image_reader.py"]
        Server -- "tool: visualize" --> DocRenderer["src/capabilities/core/mcp_server/renderers/"]
        Server -- "tool: vision_chat" --> DashScopeAPI["src/capabilities/core/mcp_server/apis/vision_chat.py"]
        Server -- "tool: draw_bbox" --> Producer["src/capabilities/core/mcp_server/producers/draw_bbox.py"]
    end

    ImageReader -- "uses" --> ImageLib["src/shared/image.py"]
    DashScopeAPI -- "calls" --> DSClient["src/shared/api_dashscope.py"]
```
**Sources:** [src/capabilities/core/mcp_server/__main__.py:1-50](), [src/shared/image.py:1-20](), [src/shared/api_dashscope.py:1-30]()

---

## Implementation Details

### Content Reading & Dynamic Resolution
The core capability handles complex media through specialized "Readers". Unlike standard text plugins, `qwen-mm-plugins-core` implements dynamic-resolution reading to preserve detail in large images or long documents.

*   **`read_image`**: Uses `src/shared/image.py` to process images. It supports normalization and base64 encoding for direct model injection [cookbooks/core/usage.md:11-12]().
*   **`read_video`**: Automatically extracts frames at optimized FPS and resolution to fit within context limits [cookbooks/core/usage.md:13-13]().
*   **`visualize`**: A polymorphic tool that routes files to specific renderers (PDF, Office, SVG, 3D, GIS) based on MIME type [cookbooks/core/usage.md:14-14]().

### Multimodal API Integration
Tools prefixed with `vision_`, `ocr`, or `transcribe_` act as proxies to DashScope's specialized models.

| Tool | Implementation Role | Backend Requirement |
| :--- | :--- | :--- |
| `vision_chat` | Multi-turn VLM conversation | `DASHSCOPE_API_KEY` |
| `ocr` | Text-in-image extraction | `DASHSCOPE_API_KEY` |
| `grounding` | Object detection (pixel bboxes) | `DASHSCOPE_API_KEY` |
| `transcribe_audio` | ASR to SRT/Text/JSON | `DASHSCOPE_API_KEY` |
| `segmentation` | Text-prompted SAM3 segmentation | `SAM3_SERVER_URL` |

**Sources:** [cookbooks/core/usage.md:16-21](), [cookbooks/core/usage.md:46-52]()

---

## Worked Examples (Traces)

### Case 1: Video Analysis and Document Extraction
In this scenario, the agent uses `read_video` to summarize a promotional clip and then uses `visualize` to extract a specific figure from a technical PDF.

**Trace Flow:**
1.  **Input**: "Summarize the video `promo.mp4` and find Figure 2 in `specs.pdf`."
2.  **Action**: Agent calls `read_video(path="promo.mp4")`.
3.  **Action**: Agent calls `visualize(path="specs.pdf")`.
4.  **Result**: The agent provides a timestamped summary and a high-resolution crop of the requested figure.

▶ **[View Trace HTML: Basic Use](https://qianwen-res.oss-accelerate.aliyuncs.com/Qwen-MM-Plugins/asserts/core/case-core-cc-basic-use.html)**
![Claude Code trace — video + PDF figure](cookbooks/core/assets/cc-basic-use.png)
**Sources:** [cookbooks/core/usage.md:59-67]()

### Case 2: Object Detection & Grounding
This case demonstrates the interaction between `grounding` (detecting objects) and `draw_bbox` (visualizing the detection for the user).

**Diagram 2: Grounding and Annotation Data Flow**
```mermaid
sequenceDiagram
    participant LLM as Agent (LLM)
    participant Ground as Tool: grounding
    participant Draw as Tool: draw_bbox
    participant OS as Local Filesystem

    LLM->>Ground: grounding(image_path="cakes.png", target="cake")
    Ground-->>LLM: returns [{"box_2d": [100, 200, 300, 400], "label": "cake"}]
    LLM->>Draw: draw_bbox(image_path="cakes.png", bboxes=[...])
    Draw->>OS: Save annotated image to /tmp/
    Draw-->>LLM: returns path to annotated_cakes.png
    LLM-->>User: "I found the cakes, see annotated image."
```
**Sources:** [cookbooks/core/usage.md:19-25](), [cookbooks/core/usage.md:69-79]()

▶ **[View Trace HTML: API Use](https://qianwen-res.oss-accelerate.aliyuncs.com/Qwen-MM-Plugins/asserts/core/case-core-codex-api-use.html)**
![Codex trace — cake detection + place identification](cookbooks/core/assets/codex-api-use.png)

---

## Installation and Environment

The core capability requires specific environment variables to enable the full suite of multimodal APIs.

### Setup via Marketplace
```bash
claude plugin marketplace add https://github.com/QwenLM/Qwen-MM-Plugins.git
claude plugin install qwen-mm-plugins-core@qwen-mm-plugins
```
**Sources:** [cookbooks/core/usage.md:39-42]()

### Configuration Table
| Variable | Usage |
| :--- | :--- |
| `DASHSCOPE_API_KEY` | Required for `vision_chat`, `ocr`, `grounding`, `transcribe_audio`. |
| `SERPER_API_KEY` | Required for `web_search`, `web_extractor`, `image_search`. |
| `SAM3_SERVER_URL` | Optional; point to a self-hosted SAM3 instance for `segmentation`. |

**Sources:** [cookbooks/core/usage.md:46-52]()

### GUI Installation
Plugins can also be installed via natural language commands in supported harnesses like QwenWork.
![QwenWork installing qwen-mm-plugins core](cookbooks/core/assets/qwenwork-install.png)
**Sources:** [cookbooks/core/usage.md:80-89]()

---

# Page: 3D Modeling Cookbooks (Blender & FreeCAD)

# 3D Modeling Cookbooks (Blender & FreeCAD)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cookbooks/blender/assets/blender-cube-render.png](cookbooks/blender/assets/blender-cube-render.png)
- [cookbooks/blender/assets/blender-viewport.png](cookbooks/blender/assets/blender-viewport.png)
- [cookbooks/blender/usage.md](cookbooks/blender/usage.md)
- [cookbooks/freecad/assets/freecad-bracket-iso.png](cookbooks/freecad/assets/freecad-bracket-iso.png)
- [cookbooks/freecad/usage.md](cookbooks/freecad/usage.md)

</details>



This page provides technical documentation and worked examples for the 3D modeling capabilities within the Qwen-MM-Plugins ecosystem. These capabilities enable agents to perform complex 3D scene creation, asset generation, and parametric CAD modeling by driving live instances of Blender and FreeCAD.

## Overview of 3D Capabilities

The 3D modeling suite consists of two primary capabilities:
1.  **Blender Capability (`qwen-mm-plugins-blender`)**: Focused on artistic 3D modeling, high-fidelity rendering (Cycles/Eevee), and AI-assisted asset generation [cookbooks/blender/usage.md:3-5]().
2.  **FreeCAD Capability (`qwen-mm-plugins-freecad`)**: Focused on engineering-grade parametric CAD, boolean geometry, and Finite Element Method (FEM) analysis [cookbooks/freecad/usage.md:3-5]().

Both capabilities function as **thin-client MCP servers** that communicate with a running application instance via a bundled addon [cookbooks/blender/usage.md:16-16](), [cookbooks/freecad/usage.md:15-15]().

### Natural Language to 3D Code Space Mapping

The following diagram illustrates how natural language requests are translated into specific tool calls and executed within the application environments.

**Diagram: 3D Command Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User: 'Render a gold cube'"]
        B["User: 'Create a 10mm bolt'"]
    end

    subgraph "Agent Skill / MCP Server"
        direction TB
        A --> C["execute_blender_code"]
        B --> D["create_object"]
        
        subgraph "src/capabilities/blender/tools/"
            C
            C1["get_viewport_screenshot"]
        end
        
        subgraph "src/capabilities/freecad/tools/"
            D
            D1["run_fem_analysis"]
        end
    end

    subgraph "Application Space (Code Entity Space)"
        C -- "vendor/addon.py" --> E["Blender Python API (bpy)"]
        D -- "XML-RPC" --> F["FreeCAD Python API (App/Gui)"]
        E --> G["Cycles Renderer"]
        F --> H["CalculiX Solver"]
    end
```
**Sources:** [cookbooks/blender/usage.md:21-25](), [cookbooks/freecad/usage.md:20-34](), [src/capabilities/blender/tools/]() (inferred from tool list), [src/capabilities/freecad/tools/]() (inferred from tool list).

---

## Blender Cookbook

The Blender capability drives a live Blender instance to model scenes, manage assets, and render artifacts.

### Key Tools & Workflows
*   **Scene Manipulation**: `execute_blender_code` is the primary tool for running arbitrary Python scripts using the `bpy` module [cookbooks/blender/usage.md:22-22]().
*   **Asset Sourcing**: Integrated tools for PolyHaven (textures/HDRI) and Sketchfab (3D models) [cookbooks/blender/usage.md:27-31]().
*   **AI Generation**: Support for Hyper3D (Rodin) and Hunyuan3D for generating models from text or images [cookbooks/blender/usage.md:33-37]().
*   **Feedback Loop**: `get_viewport_screenshot` allows the agent to "see" the current state of the 3D scene [cookbooks/blender/usage.md:25-25]().

### Example: Scene Creation and Rendering
When an agent is asked to create a scene, it typically follows this data flow:

**Diagram: Blender Asset & Render Pipeline**
```mermaid
sequenceDiagram
    participant Agent
    participant MCP as Blender MCP Server
    participant App as Blender (Live Instance)
    participant AI as Hyper3D/Hunyuan3D

    Agent->>MCP: generate_hyper3d_model_via_text("a futuristic chair")
    MCP->>AI: Request Generation
    AI-->>MCP: Model ID
    MCP->>Agent: Job Status (Polling)
    Agent->>MCP: import_generated_asset()
    MCP->>App: vendor/addon.py: Load GLB
    Agent->>MCP: execute_blender_code("setup_cycles_lighting()")
    MCP->>App: bpy.ops.render.render()
    App-->>Agent: Rendered PNG (via Screenshot)
```
**Sources:** [cookbooks/blender/usage.md:33-38](), [cookbooks/blender/usage.md:22-25]().

### Visual Artifacts
Blender outputs include high-quality renders and viewport captures used for agent reasoning.
*   **Viewport Capture**: [cookbooks/blender/assets/blender-viewport.png]()
*   **Cycles Render**: [cookbooks/blender/assets/blender-cube-render.png]()

---

## FreeCAD Cookbook

The FreeCAD capability is designed for precise, parametric modeling where geometry is defined by constraints and operations rather than artistic sculpting.

### Key Tools & Workflows
*   **Parametric Objects**: `create_object` and `edit_object` manipulate the FreeCAD document tree [cookbooks/freecad/usage.md:24-24]().
*   **Engineering Library**: `insert_part_from_library` allows importing standard components [cookbooks/freecad/usage.md:27-27]().
*   **Simulation**: `run_fem_analysis` utilizes the CalculiX solver to perform structural analysis on created parts [cookbooks/freecad/usage.md:34-34]().
*   **Export**: The agent can export results to `STEP` or `STL` formats for manufacturing [cookbooks/freecad/usage.md:4-4]().

### Example: Parametric Part Creation
The following table describes the typical tool sequence for creating a mechanical bracket:

| Step | Tool | Action |
| :--- | :--- | :--- |
| 1 | `create_document` | Initializes a new `.FCStd` project [cookbooks/freecad/usage.md:21-21](). |
| 2 | `create_object` | Creates a `Part::Box` as the base [cookbooks/freecad/usage.md:24-24](). |
| 3 | `execute_code` | Applies a fillet to the edges using the FreeCAD Python API [cookbooks/freecad/usage.md:31-31](). |
| 4 | `get_view` | Captures an Isometric view for verification [cookbooks/freecad/usage.md:30-30](). |

### Visual Artifacts
FreeCAD outputs typically focus on geometry verification and analysis results.
*   **Isometric View**: [cookbooks/freecad/assets/freecad-bracket-iso.png]()

---

## Technical Implementation Details

### Auto-Launch Mechanism
Both capabilities implement an auto-launch logic. If the application (Blender/FreeCAD) is not running, the MCP server attempts to:
1.  Check for the binary via `BLENDER_BINARY` or `FREECAD_BINARY` [cookbooks/blender/usage.md:64](), [cookbooks/freecad/usage.md:61]().
2.  On Linux-x86_64, auto-download the application to `QWEN_MM_CACHE` if missing [cookbooks/blender/usage.md:61-63](), [cookbooks/freecad/usage.md:58-60]().
3.  Launch the application with the bundled addon injected (e.g., via `blender_startup.py`) [cookbooks/blender/usage.md:17-19]().

### Headless Operation
For cloud environments, the capabilities support headless execution using `xvfb`. This is required when no physical display is attached to the host [cookbooks/blender/usage.md:48-52](), [cookbooks/freecad/usage.md:45-49]().

### Troubleshooting
*   **First Call Latency**: The initial tool call may take 1-2 minutes if the application needs to be downloaded (~300MB for Blender, ~1GB for FreeCAD) [cookbooks/blender/usage.md:84-85](), [cookbooks/freecad/usage.md:84-85]().
*   **API Keys**: External asset services (Sketchfab, Hyper3D) require keys configured within the Blender application settings, not the MCP server environment [cookbooks/blender/usage.md:88-90]().

**Sources:**
*   [cookbooks/blender/usage.md:1-98]()
*   [cookbooks/freecad/usage.md:1-95]()
*   [cookbooks/blender/assets/blender-viewport.png:1-15]()
*   [cookbooks/blender/assets/blender-cube-render.png:1-10]()
*   [cookbooks/freecad/assets/freecad-bracket-iso.png:1-18]()

---

# Page: Project & Community

# Project & Community

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [SECURITY.md](SECURITY.md)

</details>



The Qwen-MM-Plugins project is an open-source initiative designed to extend the capabilities of Large Multimodal Models (LMMs) through a modular Model Context Protocol (MCP) framework. This page provides a high-level overview of how the community interacts with the codebase, the standards for contribution, and the policies governing security and licensing.

## Governance and Standards

The project follows a modular contribution model where each capability is isolated to minimize dependency bloat and ensure system stability. Maintainers prioritize backward compatibility for MCP tool signatures to prevent breaking existing agent workflows in harnesses like Claude Code or Qwen Code.

### Key Technical Standards
*   **Capability Isolation**: All capability-specific logic must reside within `src/capabilities/<name>/` [CONTRIBUTING.md:24-25]().
*   **Lazy Loading**: To keep the base installation lightweight, optional heavy dependencies must be imported lazily within tool handlers [CONTRIBUTING.md:28-29]().
*   **Dependency Profiles**: The project uses `uv` for dependency management, supporting `base`, `core`, and `all` profiles to accommodate different hardware and use cases [CONTRIBUTING.md:12-16]().
*   **Code Quality**: The project enforces strict linting and formatting using `ruff` [CONTRIBUTING.md:39-42]().

## Contribution Lifecycle

Contributions are managed through GitHub Issues and Pull Requests. The lifecycle ensures that every change is verified against the supported MCP harnesses and does not leak sensitive information.

### Verification Flow
Contributors are expected to verify their changes locally before submission. This includes running the `pytest` suite and checking system dependencies via the `--check-system` flag available in MCP servers.

| Stage | Action | Code Entity / Tool |
| :--- | :--- | :--- |
| **Development** | Install dev environment | `scripts/dev-install.sh` |
| **Linting** | Format and check code | `ruff format .` / `ruff check .` |
| **Testing** | Execute test suite | `python3 -m pytest tests/` |
| **Submission** | Fill PR Template | `.github/PULL_REQUEST_TEMPLATE.md` |

For a detailed guide on contribution standards, see [Contributing](#6.1).

## Project Structure & Code Mapping

The following diagram bridges the community-facing contribution concepts to the underlying code entities.

### Contribution to Code Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        "Bug Report"["Bug Report"]
        "Feature PR"["Feature PR"]
        "Security Disclosure"["Security Disclosure"]
    end

    subgraph "Code Entity Space"
        "IssueTemplate"[".github/ISSUE_TEMPLATE/bug_report.yml"]
        "PRTemplate"[".github/PULL_REQUEST_TEMPLATE.md"]
        "SecurityPolicy"["SECURITY.md"]
        "ContribGuide"["CONTRIBUTING.md"]
    end

    "Bug Report" --> "IssueTemplate"
    "Feature PR" --> "PRTemplate"
    "Feature PR" --> "ContribGuide"
    "Security Disclosure" --> "SecurityPolicy"
```
Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:1-66](), [.github/PULL_REQUEST_TEMPLATE.md:1-14](), [CONTRIBUTING.md:1-56](), [SECURITY.md:1-29]()

## Security and Compliance

The project maintains a strict security policy to protect users' API keys and local data. Vulnerabilities are handled through private disclosure channels rather than public issues.

### Security and Licensing Overview
*   **Security Policy**: Managed via `SECURITY.md`, emphasizing the use of GitHub private vulnerability reporting [SECURITY.md:13-14]().
*   **Licensing**: The core project is licensed under **Apache License 2.0** [LICENSE:2-3]().
*   **Attribution**: Third-party components, such as the Blender and FreeCAD addons, may carry their own licenses (e.g., MIT) as noted in their respective directories.

For details on security reporting and licensing terms, see [Security & Licensing](#6.2).

### Security Reporting Workflow
```mermaid
sequenceDiagram
    participant Reporter as "Contributor/Security Researcher"
    participant GH as "GitHub Private Advisory"
    participant Maintainer as "Project Maintainers"
    participant Repo as "Main Branch / Releases"

    Reporter->>GH: "Submit Vulnerability Report"
    Note over GH: "Reference SECURITY.md for requirements"
    GH->>Maintainer: "Notify Maintainers"
    Maintainer->>Maintainer: "Investigate & Develop Fix"
    Maintainer->>Repo: "Merge Security Patch"
    Maintainer->>Reporter: "Coordinate Disclosure"
```
Sources: [SECURITY.md:9-29](), [CONTRIBUTING.md:53-55]()

## Child Pages

*   **[Contributing](#6.1)**: Deep dive into capability isolation, lazy import patterns, MCP backward compatibility, and the verification lifecycle.
*   **[Security & Licensing](#6.2)**: Detailed security disclosure process, Apache 2.0 terms, and third-party license notices.

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [ruff.toml](ruff.toml)

</details>



This page outlines the technical standards and verification processes for contributing to the Qwen-MM-Plugins repository. Adherence to these rules ensures capability isolation, backward compatibility for Model Context Protocol (MCP) clients, and a stable dependency graph across diverse execution environments.

## Development Principles

### Capability Isolation
To maintain a modular architecture, code must be strictly partitioned based on its scope. 
- **Local Scope**: All capability-specific logic, including MCP tool handlers and internal helpers, must reside under `src/capabilities/<name>/` [CONTRIBUTING.md:24-25]().
- **Shared Scope**: Code should only be placed in `src/shared/` if it is utilized by two or more distinct capabilities [CONTRIBUTING.md:24-25]().
- **Vendored Code**: Third-party code (e.g., Blender or FreeCAD addons) that runs within external application environments is stored in `src/capabilities/<cap>/qwen_mm_plugins_<cap>/vendor/` and is excluded from standard linting to maintain upstream parity [ruff.toml:11-16]().

### Lazy Import Pattern
Because the repository supports multiple dependency profiles, contributors must use **lazy imports** for optional dependencies. This prevents `ImportError` when a user installs a specific profile (e.g., `core`) but the codebase contains top-level imports for a different profile (e.g., `video-edit`).
- Declare all non-Python system requirements (like `ffmpeg` or `blender`) in the capability's `SYSTEM_DEPS` table [CONTRIBUTING.md:28-29]().
- Import heavy libraries (e.g., `torch`, `cv2`, `moviepy`) inside the tool `handle` functions rather than at the module level.

### MCP Backward Compatibility
The plugins are consumed by various harnesses (Claude Code, Qwen Code, etc.). Changing an existing tool's signature can break active agent sessions.
- **Names & Schemas**: Preserve existing MCP tool names, input parameters, and output structures unless a change is strictly required to fix broken functionality [CONTRIBUTING.md:26-27]().
- **Documentation**: Any unavoidable interface changes must be explicitly documented in the Pull Request [CONTRIBUTING.md:26-27]().

## Dependency Management

The project uses a tiered dependency structure managed via `scripts/dev-install.sh`. Contributors should install the profile corresponding to the area they are modifying.

| Profile | Command | Scope |
| :--- | :--- | :--- |
| **Base** | `scripts/dev-install.sh` | Basic MCP framework and shared utilities [CONTRIBUTING.md:13](). |
| **Core** | `scripts/dev-install.sh core` | Vision, OCR, and visualization capabilities [CONTRIBUTING.md:14](). |
| **All** | `scripts/dev-install.sh all` | Full runtime profile including video editing and 3D modeling [CONTRIBUTING.md:15](). |

**Sources:** [CONTRIBUTING.md:9-16]()

## Code Quality Standards

### Ruff Configuration
The project uses `ruff` for linting and formatting. The configuration focuses on identifying functional issues (unused imports/variables) while allowing flexibility for long strings common in LLM tool descriptions.

- **Target Version**: Python 3.10 [ruff.toml:5]().
- **Line Length**: 120 characters [ruff.toml:6]().
- **Ignored Rules**: `E501` (Line length) is ignored to accommodate long tool descriptions and URLs [ruff.toml:20]().
- **First-Party Imports**: The `mcp_framework`, `shared`, and all capability packages are explicitly marked as first-party to ensure deterministic import sorting [ruff.toml:25-34]().

### Verification Lifecycle
Before submitting a PR, developers must execute the following verification suite:
1. **Testing**: Run `python3 -m pytest tests/` to ensure no regressions [CONTRIBUTING.md:39]().
2. **Formatting**: Run `ruff format .` [CONTRIBUTING.md:40]().
3. **Linting**: Run `ruff check .` [CONTRIBUTING.md:41]().

**Sources:** [CONTRIBUTING.md:34-42](), [ruff.toml:1-35]()

## Pull Request Requirements

All contributions must follow the standard PR template to ensure auditability and safety.

### PR Template Checklist
- **Verification**: List all commands run and their results. Explicitly state if any tests were skipped due to missing hardware (e.g., GPU) or GUI applications [CONTRIBUTING.md:44-46](), [.github/PULL_REQUEST_TEMPLATE.md:5-7]().
- **Compatibility**: Confirm that tool signatures are unchanged or explain the rationale for changes [.github/PULL_REQUEST_TEMPLATE.md:9-12]().
- **Data Safety**: Ensure no API keys, credentials, private media, or machine-specific configurations (like absolute paths) are committed [.github/PULL_REQUEST_TEMPLATE.md:13](), [CONTRIBUTING.md:30-31]().

### Contribution Logic Flow
The following diagram illustrates the lifecycle of a contribution from local development to PR submission.

**Contribution Verification Workflow**
```mermaid
graph TD
    subgraph "Local_Development"
        A["Modify src/capabilities/"] --> B["Apply Lazy Imports"]
        B --> C["Update SYSTEM_DEPS"]
    end

    subgraph "Verification_Phase"
        C --> D["scripts/dev-install.sh <profile>"]
        D --> E["python3 -m pytest tests/"]
        E --> F["ruff format & ruff check"]
    end

    subgraph "Submission_Phase"
        F --> G["Fill PULL_REQUEST_TEMPLATE.md"]
        G --> H{"Compatibility Check"}
        H -- "Interface Changed" --> I["Explain in PR"]
        H -- "No Change" --> J["Submit PR"]
        I --> J
    end
```
**Sources:** [CONTRIBUTING.md:24-42](), [.github/PULL_REQUEST_TEMPLATE.md:1-14]()

## Entity Mapping: Code to Standards

This diagram maps specific codebase entities to the contribution rules they enforce.

**Standard Enforcement Mapping**
```mermaid
graph LR
    subgraph "Code_Entities"
        direction TB
        Ruff["ruff.toml"]
        Shared["src/shared/"]
        Caps["src/capabilities/"]
        Framework["src/mcp_framework.py"]
        Template[".github/PULL_REQUEST_TEMPLATE.md"]
    end

    subgraph "Contribution_Rules"
        direction TB
        Isolation["Capability Isolation"]
        Formatting["Linting & Style"]
        BackwardCompat["MCP Signature Stability"]
        SharedLogic["Multi-capability Utility"]
    end

    Caps --> Isolation
    Shared --> SharedLogic
    Ruff --> Formatting
    Framework --> BackwardCompat
    Template --> BackwardCompat
```
**Sources:** [CONTRIBUTING.md:1-56](), [ruff.toml:1-35](), [.github/PULL_REQUEST_TEMPLATE.md:1-14]()

---

# Page: Security & Licensing

# Security & Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [SECURITY.md](SECURITY.md)
- [src/capabilities/blender/NOTICE.md](src/capabilities/blender/NOTICE.md)
- [src/capabilities/blender/qwen_mm_plugins_blender/vendor/LICENSE](src/capabilities/blender/qwen_mm_plugins_blender/vendor/LICENSE)

</details>



This page outlines the security policies, vulnerability reporting procedures, and licensing structure for the Qwen-MM-Plugins project. Given the project's architecture—which involves executing code in external environments like Blender and FreeCAD and handling sensitive media—maintaining a clear security and attribution boundary is critical.

## Security Policy

The project maintains a proactive stance on security, focusing on the protection of user data (API keys, private media) and the integrity of the execution environment.

### Supported Versions
Security fixes are prioritized for the following branches:
*   The latest stable release.
*   The current `main` branch.

Users are encouraged to verify suspected issues against the `main` branch before reporting, as older versions may not receive backported fixes [SECURITY.md:3-7]().

### Vulnerability Reporting
Qwen-MM-Plugins follows a responsible disclosure process. Developers and users should **not** open public GitHub issues for suspected vulnerabilities [SECURITY.md:9-11]().

**Reporting Process:**
1.  **Private Reporting:** Use the [GitHub private vulnerability reporting](https://github.com/QwenLM/Qwen-MM-Plugins/security/advisories/new) interface [SECURITY.md:13-14]().
2.  **Required Information:** Reports should include the affected version/commit, impact, reproduction steps, a minimal Proof of Concept (PoC), and suggested mitigations [SECURITY.md:16-19]().
3.  **Data Sanitization:** Reporters must remove all API keys, credentials, and private media from their reports [SECURITY.md:21-22]().
4.  **Coordination:** Maintainers will acknowledge the report and coordinate a fix before public disclosure [SECURITY.md:26-28]().

### Data Flow & Security Boundaries
The following diagram illustrates how sensitive data (Credentials and Media) flows through the system and where security boundaries are enforced.

**Data Sensitivity and Security Boundaries**
```mermaid
graph TD
    subgraph "User Environment"
        [Config_File] -- "API Keys" --> [Shared_Env_Module]
        [Local_Media] -- "Path Reference" --> [MCP_Servers]
    end

    subgraph "MCP Framework Boundary"
        [Shared_Env_Module] --> [Capability_Logic]
        [Capability_Logic] -- "Sanitized Request" --> [External_APIs]
    end

    subgraph "External Process Isolation"
        [MCP_Servers] -- "Socket/XML-RPC" --> [Blender_Addon]
        [MCP_Servers] -- "Socket/XML-RPC" --> [FreeCAD_Addon]
    end

    [Config_File]:::secret
    [Local_Media]:::secret
    [External_APIs]:::untrusted

    classDef secret stroke-width:4px
    classDef untrusted stroke-dasharray: 5 5
```
**Sources:** [SECURITY.md:21-22](), [src/capabilities/blender/NOTICE.md:11-15]()

---

## Licensing

The Qwen-MM-Plugins project is primarily licensed under the **Apache License 2.0**. However, due to its modular nature and integration with third-party software, specific components are subject to different license terms.

### Apache License 2.0
The core framework, most capabilities, and the overall distribution are governed by the Apache 2.0 license [LICENSE:2-5](). This allows for:
*   **Commercial use, reproduction, and distribution** [LICENSE:67-72]().
*   **Patent grants** from contributors to users [LICENSE:74-82]().
*   **Redistribution requirements**, including providing a copy of the license and maintaining attribution notices [LICENSE:90-106]().

### Third-Party Vendored Licenses
Certain capabilities vendor third-party code to facilitate integration with external tools. These are documented in `NOTICE.md` files within the respective capability directories.

#### Blender Capability
The Blender capability (`qwen-mm-plugins-blender`) vendors and derives code from the **blender-mcp** project by Siddharth Ahuja [src/capabilities/blender/NOTICE.md:3-6]().

*   **License:** MIT License [src/capabilities/blender/qwen_mm_plugins_blender/vendor/LICENSE:1-21]().
*   **Vendored Files:** 
    *   `vendor/addon.py`: The in-Blender socket server [src/capabilities/blender/NOTICE.md:11-13]().
    *   `vendor/blender_startup.py`: The startup shim [src/capabilities/blender/NOTICE.md:14-15]().
*   **Derived Work:** The MCP tool surface in `loader.py` and `tools/*.py` is ported from the upstream project but adapted to the `mcp_framework` [src/capabilities/blender/NOTICE.md:16-19]().

#### FreeCAD Capability
The FreeCAD capability utilizes a similar vendoring pattern for its `FreeCADMCP` addon, ensuring communication via XML-RPC.

### License Attribution Mapping
The following diagram maps specific code entities to their respective licenses and upstream sources.

**License Attribution Mapping**
```mermaid
graph LR
    subgraph "Apache 2.0 (Primary)"
        [mcp_framework.py]
        [src/shared/]
        [qwen-mm-plugins-core]
    end

    subgraph "MIT (Vendored)"
        [blender_vendor_addon] -- "derived from" --> [ahujasid/blender-mcp]
        [blender_loader] -- "ported from" --> [ahujasid/blender-mcp]
    end

    subgraph "GPL Reference (Not Included)"
        [Official_Blender_MCP] -- "distinct from" --> [blender_vendor_addon]
    end

    [blender_vendor_addon]:::file
    [blender_loader]:::file
    
    classDef file font-family:monospace
```
**Sources:** [src/capabilities/blender/NOTICE.md:1-31](), [LICENSE:1-5]()

---

## NOTICE Files and Attribution

The project includes `NOTICE` files to comply with Section 4(d) of the Apache 2.0 License [LICENSE:107-112]().

| Capability | Upstream Project | License | Location of Terms |
| :--- | :--- | :--- | :--- |
| **Blender** | `ahujasid/blender-mcp` | MIT | `src/capabilities/blender/NOTICE.md` |
| **FreeCAD** | `FreeCADMCP` | MIT/Apache | `src/capabilities/freecad/NOTICE.md` |

**Compliance Note:** When distributing derivative works of this project, users must include a readable copy of the attribution notices contained within these `NOTICE` files [LICENSE:108-111]().

**Sources:** [LICENSE:107-122](), [src/capabilities/blender/NOTICE.md:1-21]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)

</details>



This page provides definitions for codebase-specific terminology, abbreviations, and domain concepts used throughout the **Qwen-MM-Plugins** project. It serves as a technical reference for onboarding engineers to understand the relationship between high-level agent concepts and their underlying implementation in the Python source code.

## Core Architectural Terms

### Agent Skill
A high-level definition of a capability provided to an AI agent (e.g., Claude Code, Qwen Code). A skill consists of a `SKILL.md` file containing system prompts that explain to the model *when* and *how* to use specific tools, along with a `references/` directory for examples [src/capabilities/core/skill/SKILL.md:1-5](). Skills are the "brain" that orchestrates the "hands" (MCP Tools).

### MCP Server (Model Context Protocol)
A standardized server implementation that exposes executable functions (tools) to an AI agent. In this repository, each capability typically contains a Python package that implements an MCP server using the `mcp_framework.py` [src/mcp_framework.py:1-10](). These servers communicate via standard input/output (stdio) using JSON-RPC [AGENTS.md:37-38]().

### Harness
The client application or environment that hosts the AI agent and consumes the plugins. Supported harnesses include **Claude Code**, **Codex**, **Qwen Code**, **Gemini CLI**, and **OpenClaw** [.claude-plugin/marketplace.json:1-37]().

### Capability
A modular unit of functionality located under `src/capabilities/<name>/`. A capability is the packageable combination of an **Agent Skill** and/or an **MCP Server** [AGENTS.md:7-8]().

---

## Domain Concepts & Logic

### Dynamic-Resolution Reading
A vision processing technique where images, video frames, and documents are automatically scaled to the vision-language (VL) model's patch grid. This ensures that fine details in high-resolution assets (like 4K screenshots) and small thumbnails are both preserved without manual resizing [README.md:101-104]().

### Hierarchical Graph Memory
A four-level data structure used by `qwen-mm-plugins-video-memory` to enable QA over long videos. The hierarchy consists of:
1.  **Root**: The entire video.
2.  **SuperEvent**: High-level segments.
3.  **MacroEvent**: Mid-level event clusters.
4.  **Subgraph**: Detailed temporal nodes.
Implementation is found in `schema.py` [src/capabilities/video-memory/qwen_mm_plugins_video_memory/schema.py:1-20]() and managed by the `MemoryToolkit` [src/capabilities/video-memory/qwen_mm_plugins_video_memory/toolkit.py:1-15]().

### Thin-Client MCP
A design pattern used for **Blender** and **FreeCAD** where the MCP server acts as a lightweight proxy. It sends commands (often Python code) via RPC (XML-RPC or custom sockets) to a "live" instance of the software running a dedicated addon [src/capabilities/blender/SKILL.md:1-10](), [src/capabilities/freecad/SKILL.md:1-10]().

---

## Code Entity Mapping

### Natural Language Space to Code Entity Space: Core Vision
The following diagram maps user-facing vision capabilities to the specific Python modules and functions that implement them.

**Vision Capability Mapping**
```mermaid
graph TD
    subgraph "Natural Language / User Request"
        UserReq["'Read this image/video'"]
        OCRReq["'Extract text from image'"]
        GroundReq["'Draw boxes around cars'"]
    end

    subgraph "Code Entity Space (qwen-mm-plugins-core)"
        UserReq --> ReaderFunc["read_image() / read_video()"]
        OCRReq --> OCRTool["apis/ocr.py"]
        GroundReq --> GroundTool["apis/grounding.py"]
        
        ReaderFunc --> ImgMod["readers/image.py"]
        ReaderFunc --> VidMod["readers/video.py"]
        
        OCRTool --> DashScope["shared/api_dashscope.py"]
        GroundTool --> OpenAICompat["shared/api_openai.py"]
    end
```
**Sources:** [AGENTS.md:50-59](), [src/capabilities/core/qwen_mm_plugins_core/__init__.py:1-20]()

### Natural Language Space to Code Entity Space: Framework Execution
The following diagram illustrates how a "Tool" defined in a capability is registered and executed by the shared framework.

**MCP Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language / Agent Intent"
        AgentIntent["Agent decides to call 'execute_blender_code'"]
    end

    subgraph "Code Entity Space (Framework & Capability)"
        AgentIntent --> JSONRPC["JSON-RPC via stdio"]
        JSONRPC --> RunMain["mcp_framework.run_main()"]
        RunMain --> FastMCP["FastMCP Server Instance"]
        
        subgraph "Capability Registration"
            Registry["mcp_framework.build_registry()"]
            ToolDict["TOOL = {...} dictionary"]
            HandleFunc["handle() function"]
        end
        
        FastMCP --> HandleFunc
        HandleFunc --> Logic["Capability Logic (e.g., blender/loader.py)"]
    end
```
**Sources:** [src/mcp_framework.py:15-40](), [src/capabilities/example/qwen_mm_plugins_example/__init__.py:5-15](), [AGENTS.md:81-82]()

---

## Technical Terms Table

| Term | Implementation / Code Pointer | Description |
| :--- | :--- | :--- |
| **TOOL Registry** | `build_registry()` in [src/mcp_framework.py:15-30]() | The mechanism that scans a capability package for `TOOL` dictionaries and `handle` functions to expose them as MCP tools. |
| **SYSTEM_DEPS** | `SYSTEM_DEPS` list in `__init__.py` | A declaration of non-Python system requirements (e.g., `ffmpeg`, `blender`) used by `--check-system` diagnostics [src/mcp_framework.py:80-90](). |
| **Shared Library** | `src/shared/` | Reusable utilities for API clients (`api_dashscope.py`), environment management (`env.py`), and media processing (`video.py`) [AGENTS.md:80](). |
| **Harness Config** | `~/.qwen-mm-plugins/config` | A shared JSON/TOML file used to store API keys and global settings across different agent environments [README.md:92-94](). |
| **Lazy Import** | Used in `handle()` functions | The practice of importing heavy dependencies (like `torch` or `cv2`) only inside the tool execution function to keep server startup fast [CONTRIBUTING.md:28-29](). |
| **OSS Transport** | `oss.py` in `core` | Logic for handling media storage and retrieval, distinguishing between local file paths and base64-encoded data [AGENTS.md:55](). |

**Sources:** [src/mcp_framework.py:1-100](), [AGENTS.md:1-85](), [README.md:1-120](), [CONTRIBUTING.md:1-56]()