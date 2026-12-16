# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/advanced/configuration.mdx](docs/advanced/configuration.mdx)
- [docs/contributing.mdx](docs/contributing.mdx)
- [docs/index.mdx](docs/index.mdx)
- [docs/llm-providers/anthropic.mdx](docs/llm-providers/anthropic.mdx)
- [docs/llm-providers/openrouter.mdx](docs/llm-providers/openrouter.mdx)
- [docs/llm-providers/overview.mdx](docs/llm-providers/overview.mdx)
- [docs/quickstart.mdx](docs/quickstart.mdx)
- [scripts/install.sh](scripts/install.sh)

</details>



This page introduces Strix as an autonomous AI penetration-testing system, detailing its core purpose, key capabilities, local CLI vs. managed cloud operational modes, and a map of the wiki.

## Purpose and Scope

Strix is an open-source autonomous AI-powered penetration testing system that uses Large Language Models (LLMs) to control security testing agents [pyproject.toml:2-4](), [README.md:9-12](), [README.md:45-48](). These agents operate inside isolated Docker containers equipped with comprehensive security tools, executing dynamic tests to discover, exploit, and validate vulnerabilities in applications.

Unlike legacy static analysis tools that generate false positives or manual testing that requires extensive security expertise, Strix automates the complete penetration testing lifecycle and validates vulnerabilities through working proof-of-concept (PoC) exploits [README.md:47-55](). The console entrypoint is registered in `pyproject.toml` as `strix.interface.main:main` [pyproject.toml:57-60]().

### Entrypoint and Execution Dispatch

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NL3["Command Line Scan Invocation"]
        NL4["Sandbox Isolation"]
    end
    subgraph CodeEntitySpace["Code Entity Space"]
        CE3["strix.interface.main:main"]
        CE4["strix.runtime.docker_client:StrixDockerSandboxClient"]
    end
    NL3 --> CE3
    NL4 --> CE4
```
Sources: [pyproject.toml:57-60](), [README.md:45-55](), [strix.spec:163-164]()

## Key Features

Strix combines multi-agent collaboration with a rich tool ecosystem to provide robust automated security assessments:

- **Full Pentesting Toolkit**: Built-in capabilities for reconnaissance, active exploitation, and vulnerability validation out of the box [README.md:50-51]().
- **Multi-Agent Orchestration**: Graph-based coordination of specialist agents that scale and divide complex attack surfaces [README.md:51-52]().
- **Real Exploit Validation**: Generates working PoCs and reproducible evidence rather than theoretical findings [README.md:52-53]().
- **Developer-First CLI & Reports**: Actionable findings, remediation guidance, and compliance-ready reports in Markdown, JSON, and SARIF formats [README.md:53-55](), [pyproject.toml:1-20]().

Sources: [README.md:48-56](), [pyproject.toml:1-20]()

## Local CLI vs Managed Cloud

Strix provides two flexible operational models depending on infrastructure requirements and deployment context:

| Deployment Mode | Description | Key Requirements |
|-----------------|-------------|------------------|
| **Open Source CLI (Self-Hosted)** | Free, fully local execution using your own LLM API key and local Docker daemon. Ideal for local dev loops and air-gapped environments. | Docker, LLM API key (`STRIX_LLM`, `LLM_API_KEY`) [README.md:76-92](), [docs/advanced/configuration.mdx:10-16]() |
| **Managed Cloud (`app.strix.ai`)** | Fully managed platform adding team dashboards, continuous scanning, scheduling, PR reviews, and downloadable encrypted PDF/DOCX reports. | Strix Cloud account and CLI login [README.md:107-118]() |

### Operational Modes and Package Mapping

```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        NL1["Self-Hosted Open-Source CLI"]
        NL2["Managed Cloud Platform"]
    end
    subgraph CodeEntitySpace["Code Entity Space"]
        CE1["strix.interface.main:main & strix.runtime"]
        CE2["strix.interface.viewer & Cloud Client"]
    end
    NL1 --> CE1
    NL2 --> CE2
```
Sources: [README.md:100-118](), [pyproject.toml:57-60](), [strix.spec:114-151]()

## Wiki Map and Child Pages

This wiki is organized into architectural and functional sections. For detailed technical information, refer to the child pages:

- **[Architecture Overview](#1.1)** — End-to-end system architecture covering the interface layer, core execution engine, agent graph, LLM layer, tool catalog, Docker sandbox runtime, and telemetry.
- **[Project Structure](#1.2)** — Codebase layout by package (`strix/agents`, `core`, `config`, `llm`, `tools`, `runtime`, `report`, `skills`, `interface`, `telemetry`, `utils`), support directories, and build configurations in `pyproject.toml`.

Sources: [pyproject.toml:35-100](), [strix.spec:1-281]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/advanced/configuration.mdx](docs/advanced/configuration.mdx)
- [scripts/install.sh](scripts/install.sh)
- [strix/core/agents.py](strix/core/agents.py)
- [strix/core/execution.py](strix/core/execution.py)
- [strix/core/hooks.py](strix/core/hooks.py)
- [strix/core/runner.py](strix/core/runner.py)
- [strix/tools/agents_graph/tools.py](strix/tools/agents_graph/tools.py)
- [strix/tools/mcp/client.py](strix/tools/mcp/client.py)
- [tests/test_agent_tool_registration.py](tests/test_agent_tool_registration.py)
- [tests/test_budget_pause_policy.py](tests/test_budget_pause_policy.py)
- [tests/test_execution.py](tests/test_execution.py)
- [tests/test_execution_transient_retry.py](tests/test_execution_transient_retry.py)
- [tests/test_hooks.py](tests/test_hooks.py)
- [tests/test_mcp_client.py](tests/test_mcp_client.py)
- [tests/test_runner_root_prompt.py](tests/test_runner_root_prompt.py)

</details>



## Purpose and Scope

This document provides a comprehensive, deep-technical overview of Strix's system architecture, detailing how subsystems interact to execute autonomous AI-driven penetration testing. It covers the structural organization across layers, component abstractions, message paths, state models, execution loops, tool binding, Docker sandboxing, and observability.

Strix is built on top of the `openai-agents` SDK, extending it with multi-agent orchestration, security domain knowledge packs, bounded tool pipelines, and managed container runtimes.

Sources: [README.md:45-56](), [strix/core/runner.py:1-54]()

---

## System Layers and Architecture

The Strix codebase is structured into explicit architectural layers. Upper layers depend on lower layers, maintaining strict separation of concerns between interfaces, orchestration, language models, tools, and execution runtimes.

### Overall System Architecture

```mermaid
graph TB
    subgraph "User_Interface_Layer"
        Main["main()"]
        CLI["CLI Headless Mode"]
        TUI["TUI App"]
    end

    subgraph "Core_Execution_Engine"
        ScanRunner["run_strix_scan()"]
        AgentLoop["run_agent_loop()"]
        Coordinator["AgentCoordinator"]
    end

    subgraph "Agent_Graph_and_Factory"
        Factory["build_strix_agent()"]
        Prompt["render_system_prompt()"]
        Subagent["spawn_child_agent()"]
    end

    subgraph "LLM_and_Model_Layer"
        Settings["load_settings()"]
        Models["configure_sdk_model_defaults()"]
        Hooks["ReportUsageHooks"]
    end

    subgraph "Tool_System"
        Tools["FunctionTools"]
        OutputStore["bound_and_store()"]
    end

    subgraph "Sandbox_Runtime"
        SessionManager["session_manager.py"]
        DockerClient["StrixDockerSandboxClient"]
        Container["Docker Container"]
    end

    Main --> CLI
    Main --> TUI
    CLI --> ScanRunner
    TUI --> ScanRunner
    ScanRunner --> Coordinator
    ScanRunner --> AgentLoop
    AgentLoop --> Coordinator
    AgentLoop --> Factory
    Factory --> Prompt
    AgentLoop --> Hooks
    AgentLoop --> SessionManager
    SessionManager --> DockerClient
    DockerClient --> Container
    AgentLoop --> Tools
    Tools --> OutputStore
```

Sources: [strix/core/runner.py:1-54](), [strix/core/execution.py:1-50](), [strix/core/agents.py:45-70](), [strix/agents/factory.py:1-35]()

---

## Natural Language Space to Code Entity Space: Execution Mapping

To bridge abstract domain concepts to concrete codebase symbols, the following diagram maps functional execution roles to their defining classes and functions.

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        NC1["Scan Orchestrator"]
        NC2["Agent Graph Manager"]
        NC3["Turn Execution Loop"]
        NC4["Sandbox Manager"]
        NC5["Vulnerability Reporter"]
    end

    subgraph "Code_Entity_Space"
        CE1["run_strix_scan()<br/>strix/core/runner.py"]
        CE2["AgentCoordinator<br/>strix/core/agents.py"]
        CE3["run_agent_loop()<br/>strix/core/execution.py"]
        CE4["session_manager<br/>strix/runtime/session_manager.py"]
        CE5["get_global_report_state()<br/>strix/report/state.py"]
    end

    NC1 --> CE1
    NC2 --> CE2
    NC3 --> CE3
    NC4 --> CE4
    NC5 --> CE5
```

Sources: [strix/core/runner.py:1-50](), [strix/core/agents.py:56-70](), [strix/core/execution.py:1-40](), [strix/report/state.py:46-50]()

---

## Natural Language Space to Code Entity Space: Tool & Runtime Mapping

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        NL1["Tool Output Bounding"]
        NL2["System Prompt Renderer"]
        NL3["Multi-Agent Messaging"]
        NL4["Docker Client Integration"]
    end

    subgraph "Code_Entity_Space"
        CE1["_with_bounded_result()<br/>strix/agents/factory.py"]
        CE2["render_system_prompt()<br/>strix/agents/prompt.py"]
        CE3["send_message_to_agent()<br/>strix/tools/agents_graph/tools.py"]
        CE4["StrixDockerSandboxClient<br/>strix/runtime/docker_client.py"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
    NL4 --> CE4
```

Sources: [strix/agents/factory.py:1-35](), [strix/agents/prompt.py:1-20](), [strix/tools/agents_graph/tools.py:170-176]()

---

## Core Execution Engine and Scan Runner

The entry point for executing security assessments is `run_strix_scan` [strix/core/runner.py:1-54](). It coordinates the initialization phase, sandbox provisioning, MCP server attachment, session seeding, and cleanup.

### Run Lifecycle Flow

| Phase | Responsibility | Key Code Entity / File |
|-------|----------------|------------------------|
| **1. Configuration & Logging** | Resolves settings and establishes log files | `setup_scan_logging`, `load_settings` [strix/core/runner.py:21-51]() |
| **2. Sandbox Provisioning** | Allocates container and Caido proxy sidecar | `session_manager.create_or_reuse` [strix/core/runner.py:49]() |
| **3. Agent Initialization** | Registers root agent and builds prompt context | `AgentCoordinator.register`, `build_root_task` [strix/core/agents.py:56-70](), [strix/core/runner.py:41]() |
| **4. Execution Loop** | Drives turns, handles compaction and retries | `run_agent_loop` [strix/core/execution.py:1-50]() |
| **5. Teardown & Reporting** | Persists run results, flushes state, cleans up sandbox | `session_manager.cleanup` [strix/core/runner.py:49]() |

Sources: [strix/core/runner.py:1-54](), [strix/core/execution.py:1-50]()

---

## Agent Graph and Orchestration

Strix uses an addressable multi-agent topology governed by `AgentCoordinator` [strix/core/agents.py:56-70](). The root agent handles high-level orchestration, decomposing targets and delegating specialized testing tasks to child agents via `create_agent` [strix/tools/agents_graph/tools.py:1-20]().

### Agent Coordinator State Structure

```mermaid
classDiagram
    class AgentCoordinator {
        +statuses: dict[str, Status]
        +parent_of: dict[str, str]
        +names: dict[str, str]
        +runtimes: dict[str, AgentRuntime]
        +register(agent_id, name, parent_id)
        +attach_runtime(agent_id, session, task)
        +trigger_budget_stop()
        +claim_reserve_notification()
    }

    class AgentRuntime {
        +session: Session
        +task: asyncio.Task
        +stream: Any
        +wake: asyncio.Event
        +mailbox: list[dict]
        +resumable: bool
    }

    AgentCoordinator --> AgentRuntime : "manages runtimes"
```

Sources: [strix/core/agents.py:41-70](), [strix/tools/agents_graph/tools.py:1-20]()

---

## Tool System and Execution Pipeline

All agent tools are decorated with `@function_tool` [strix/tools/agents_graph/tools.py:13]() or registered as custom tools [strix/agents/factory.py:1-35](). Tool outputs are automatically bounded, coerced, and spilled when they exceed token or byte limits.

```mermaid
sequenceDiagram
    participant Agent as "SandboxAgent"
    participant Tool as "FunctionTool"
    participant Bounded as "_with_bounded_result()"
    participant Store as "output_store.py"

    Agent->>Tool: Invoke tool with arguments
    Tool->>Bounded: Execute on_invoke_tool
    Bounded->>Store: bound_and_store(result)
    Store-->>Bounded: Return truncated/spilled text reference
    Bounded-->>Agent: Bounded output string
```

Sources: [strix/agents/factory.py:1-35](), [strix/tools/output_store.py:50-56]()

---

## Docker Sandbox Runtime

Agents execute commands within an isolated Docker container managed by sandbox clients [strix/core/execution.py:76-87](). Network traffic is intercepted and inspected via an in-container Caido proxy sidecar.

```mermaid
graph LR
    subgraph "Docker_Sandbox_Container"
        Entrypoint["docker-entrypoint.sh"]
        Caido["Caido Proxy Sidecar"]
        Tools["Security Tooling"]
        Workspace["/workspace"]
    end

    AgentLoop -->|exec_command| Workspace
    Workspace --> Tools
    Tools -->|HTTP/S traffic| Caido
```

Sources: [strix/core/execution.py:76-87](), [strix/runtime/session_manager.py:1-50]()

---

## Reporting and Telemetry

Findings and telemetry are managed globally through report states and usage hooks.

- **Global Report State**: `get_global_report_state()` tracks vulnerabilities, dependency reports, and run metadata [strix/report/state.py:46-50]().
- **Usage Hooks**: `ReportUsageHooks` enforces budget limits and tracks token consumption [strix/core/hooks.py:152-163]().

Sources: [strix/report/state.py:46-50](), [strix/core/hooks.py:152-163]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-release.yml](.github/workflows/build-release.yml)
- [.github/workflows/ci-package.yml](.github/workflows/ci-package.yml)
- [docs/llm-providers/bedrock.mdx](docs/llm-providers/bedrock.mdx)
- [docs/llm-providers/vertex.mdx](docs/llm-providers/vertex.mdx)
- [pyproject.toml](pyproject.toml)
- [strix.spec](strix.spec)
- [strix/tools/__init__.py](strix/tools/__init__.py)
- [strix/tools/todo/__init__.py](strix/tools/todo/__init__.py)
- [strix/utils/__init__.py](strix/utils/__init__.py)
- [strix/utils/resource_paths.py](strix/utils/resource_paths.py)
- [tests/test_provider_dependencies.py](tests/test_provider_dependencies.py)
- [uv.lock](uv.lock)

</details>



This page documents the physical layout of the Strix codebase, detailing package responsibilities under `strix/`, top-level non-Python directories (`docs/`, `skills/`, `containers/`, `scripts/`, `tests/`), and dependency/build management in `pyproject.toml` and `uv.lock` [pyproject.toml:1-78](), [uv.lock:1-3]().

---

## Repository Root and Dependency Management

The root of the repository houses project metadata, packaging scripts, and development workflows. Strix uses `uv` for deterministic dependency resolution via `uv.lock` [uv.lock:1-3](), and `hatchling` as the build backend specified in `pyproject.toml` [pyproject.toml:76-78]().

```
strix/                          ← repository root
├── strix/                      ← Core Python package
│   ├── agents/                 ← Agent graph and execution loops
│   ├── core/                   ← Run state, path management, and sessions
│   ├── config/                 ← Configuration schema and environment validation
│   ├── llm/                    ← Provider routing and model wrappers
│   ├── tools/                  ← Built-in pentesting and system tools [strix/tools/__init__.py:1-11]()
│   ├── runtime/                ← Sandbox orchestration (Docker)
│   ├── report/                 ← Vulnerability aggregation, deduplication, SARIF
│   ├── skills/                 ← Internal agent knowledge base (Markdown)
│   ├── interface/              ← CLI, TUI sidecar bridge, and local viewer
│   ├── telemetry/              ← PostHog analytics and logging
│   └── utils/                  ← Shared utility functions
├── docs/                       ← Documentation site and usage guides
├── skills/                     ← Top-level consumer coding-agent skills (npx skills)
├── containers/                 ← Sandbox Dockerfile and entrypoints
├── scripts/                    ← Build hooks, installers, and release helpers
├── tests/                      ← pytest test suite
├── pyproject.toml              ← Project metadata, dependencies, and tool settings [pyproject.toml:1-78]()
├── uv.lock                     ← Deterministic lock file [uv.lock:1-3]()
├── Makefile                    ← Development automation tasks
└── strix.spec                  ← PyInstaller build specification
```

The package name is defined as `strix-agent` [pyproject.toml:2-2](). The CLI entry point maps `strix` to `strix.interface.main:main` [pyproject.toml:57-58](). Python 3.12+ is strictly required [pyproject.toml:7-7](). Core runtime dependencies such as `google-auth` and `boto3` for Vertex AI and AWS Bedrock integrations are included as standard package dependencies rather than optional extras [pyproject.toml:35-40](), verified in `tests/test_provider_dependencies.py` [tests/test_provider_dependencies.py:19-25]().

Sources: [pyproject.toml:1-78](), [uv.lock:1-3](), [strix/tools/__init__.py:1-11](), [tests/test_provider_dependencies.py:19-25]()

---

## Codebase Layout by Package (`strix/`)

The core package `strix/` is modularized into functional packages. Below is the package layout and role mapping across all subsystems:

| Package | Key Modules / Role | Sources |
|---|---|---|
| `strix/agents/` | Agent construction (`build_strix_agent`), execution loop (`run_agent_loop`), and agent coordinator (`AgentCoordinator`). | [pyproject.toml:80-81]() |
| `strix/core/` | Session paths (`paths.py`), state persistence, and run record management. | [pyproject.toml:80-81]() |
| `strix/config/` | Environment settings, configuration schema loaders (`strix/config/`), and startup validation. | [pyproject.toml:41-42](), [pyproject.toml:80-81]() |
| `strix/llm/` | Model provider routing, context management, history compaction, and turn guard wrappers (`strix/llm/__init__.py`). | [pyproject.toml:35-38](), [pyproject.toml:80-81]() |
| `strix/tools/` | Tool execution architecture, schema coercion, shell, apply_patch, browser, and scanning tools. Host-side SDK function tools live in `<family>/tool[s].py` [strix/tools/__init__.py:3-7](). | [strix/tools/__init__.py:1-11](), [pyproject.toml:80-81]() |
| `strix/runtime/` | Docker sandbox client (`strix/runtime/`), container session managers, and sidecar bootstrapping. | [pyproject.toml:44](), [pyproject.toml:80-81]() |
| `strix/report/` | Vulnerability reporting tools, state aggregation, deduplication judges, SARIF export, and PDF generation. | [pyproject.toml:49-50](), [pyproject.toml:80-81]() |
| `strix/skills/` | Internal knowledge packs (vulnerabilities, frameworks, cloud, protocols) loaded by agents via tools. | [pyproject.toml:80-81]() |
| `strix/interface/` | Entrypoint (`main.py`), non-interactive CLI runner, Go TUI bridge, and local FastAPI/React viewer. | [pyproject.toml:57-58](), [pyproject.toml:80-81]() |
| `strix/telemetry/` | Telemetry integration (PostHog/Scarf) and event log sanitization. | [pyproject.toml:80-81]() |
| `strix/utils/` | Common helper functions, string normalization, and utility decorators including resource path resolution (`resource_paths.py`) [strix/utils/resource_paths.py:5-13](). | [pyproject.toml:80-81](), [strix/utils/resource_paths.py:5-13]() |

Sources: [pyproject.toml:35-81](), [strix/tools/__init__.py:1-11](), [strix/utils/resource_paths.py:5-13]()

---

## Code Entity to System Mapping

The following diagrams bridge natural language concepts to their exact Python package and module entities on disk.

Title: "Package to Code Entity Association"
```mermaid
graph TD
    subgraph "Natural Language Space"
        AgentSystem["Agent Orchestration & Loops"]
        SandboxEnv["Docker Sandbox Runtime"]
        ToolCatalog["Tool System & Proxy"]
        Reporting["Report Generation & SARIF"]
    end

    subgraph "Code Entity Space"
        AgentsPkg["strix/agents/\n(build_strix_agent, run_agent_loop)"]
        RuntimePkg["strix/runtime/\n(StrixDockerSandboxClient)"]
        ToolsPkg["strix/tools/\n(strix/tools/__init__.py)"]
        ReportPkg["strix/report/\nstrix/interface/viewer/report_pdf.py"]
    end

    AgentSystem --> AgentsPkg
    SandboxEnv --> RuntimePkg
    ToolCatalog --> ToolsPkg
    Reporting --> ReportPkg
```

Title: "LLM, Config and Core Entity Association"
```mermaid
graph TD
    subgraph "Natural Language Space"
        ConfigLayer["Configuration & Environment"]
        LLMManagement["LLM Routing & Context Budget"]
        CorePaths["Run State & Path Management"]
    end

    subgraph "Code Entity Space"
        ConfigPkg["strix/config/\n(validate_environment)"]
        LLMPkg["strix/llm/\nstrix/llm/__init__.py"]
        CorePkg["strix/core/\n(paths.py)"]
    end

    ConfigLayer --> ConfigPkg
    LLMManagement --> LLMPkg
    CorePaths --> CorePkg
```

Sources: [pyproject.toml:80-81](), [strix/tools/__init__.py:1-11]()

---

## Non-Python Directories

Beyond the `strix/` Python package, several auxiliary directories support documentation, container execution, testing, and distribution:

*   `docs/`: Contains Markdown documentation files, site definitions (`docs.json`), and API/tool reference assets including cloud provider guides [docs/llm-providers/vertex.mdx:1-45](), [docs/llm-providers/bedrock.mdx:1-47]().
*   `skills/`: Houses consumer-facing coding-agent skills (compatible with `npx skills add usestrix/strix`) that allow external agents (Cursor, Claude Code) to invoke Strix workflows.
*   `containers/`: Contains the `Dockerfile` and `docker-entrypoint.sh` for the sandbox environment, preinstalled with security tooling like Nuclei, Playwright, ffuf, httpx, and Katana.
*   `scripts/`: Holds utility and build scripts, including the TUI sidecar build hook (`scripts/tui_sidecar_hook.py`) and installation scripts (`scripts/install.sh`) [pyproject.toml:96-97]().
*   `tests/`: The `pytest`-based test suite covering unit, integration, and regression tests [pyproject.toml:68-69]().

Sources: [pyproject.toml:68-69](), [pyproject.toml:96-97](), [docs/llm-providers/vertex.mdx:1-45](), [docs/llm-providers/bedrock.mdx:1-47]()

---

## Build, Packaging, and Distribution

Strix build configuration and packaging rely on `hatchling` custom build hooks and PyInstaller specs [pyproject.toml:76-98]().

### TUI Sidecar Integration
Strix bundles a compiled Go TUI sidecar (Bubble Tea) [strix.spec:10-16]().
*   **Compilation**: The `Makefile` target `tui-build` compiles the Go source into `build/sidecar/strix-tui` [strix.spec:11-14]().
*   **Packaging Hook**: `scripts/tui_sidecar_hook.py` hooks into `hatchling` builds to force-include the compiled binary as a package resource [pyproject.toml:96-98]().
*   **PyInstaller**: `strix.spec` collects this binary into the frozen standalone executable bundle alongside metadata, Jinja templates, and markdown skills [strix.spec:10-45]().

### Runtime State and Artifact Persistence
Scans produce output runs structured under standard filesystem paths managed by core modules, reports, and resource path locators [strix/utils/resource_paths.py:5-13]().

Title: "Artifact Persistence and Storage Layout"
```mermaid
graph TD
    subgraph "Natural Language: Scan Output"
        ScanRun["Active Scan Artifacts"]
    end

    subgraph "Code Entity Space"
        PathsModule["strix.core.paths\nrun_dir_for()"]
        ResourcePath["strix.utils.resource_paths\nget_strix_resource_path()"]
        ReportState["strix.report\nrun.json, vulnerabilities.json"]
    end

    subgraph "Filesystem Storage"
        RunDir["strix_runs/{run_name}/"]
        StateDir["strix_runs/{run_name}/.state/"]
        DbFile["agents.db (SQLite WAL)"]
        JsonFile["run.json"]
    end

    ScanRun --> PathsModule --> RunDir
    ScanRun --> ResourcePath
    RunDir --> StateDir --> DbFile
    RunDir --> ReportState --> JsonFile
```

Sources: [pyproject.toml:76-98](), [strix.spec:10-45](), [strix/utils/resource_paths.py:5-13]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/advanced/configuration.mdx](docs/advanced/configuration.mdx)
- [scripts/install.sh](scripts/install.sh)

</details>



Overview of setup and first usage, linking to installation, configuration, and first-scan pages. Strix is an autonomous AI penetration-testing system designed to be developer-first, offering both an interactive TUI for manual exploration and a non-interactive mode for CI/CD integration [docs/index.mdx:6]().

For detailed information about specific setup steps, see the child pages:
- [Installation](#2.1) — Installation via `scripts/install.sh`, pipx/uv, PyInstaller binaries, Docker prerequisites, and sandbox image pulling.
- [Configuration](#2.2) — Settings schema (`STRIX_LLM`, `LLM_API_KEY`, context, runtime, telemetry, integrations), `~/.strix/cli-config.json` loader, and `validate_environment` startup checks [docs/advanced/configuration.mdx:1-143]().
- [Running Your First Scan](#2.3) — Walkthrough of `strix --target ...` for local code, repos, web apps and API specs, CLI arguments, run artifacts in `strix_runs/`, and `strix view`.

---

## Prerequisites and Initialization

Before running Strix, ensure your environment meets core prerequisites including running Docker and a valid LLM API key [README.md:76-79](). The initialization process validates environment variables via `validate_environment()` [strix/interface/environment.py:34]() and checks the Docker sandbox container image `ghcr.io/usestrix/strix-sandbox:1.3.0` [scripts/install.sh:7]().

### System Initialization Flow
```mermaid
graph TD
    User[""UserCommand""] -- "strix --target [T]" --> Main[""strix.interface.main.main()""]
    Main --> EnvVal[""strix.interface.environment.validate_environment()""]
    Main --> DockerCheck[""strix.interface.utils.check_docker_connection()""]
    
    subgraph "Code Entity Space"
        DockerCheck -- "Success" --> Runtime[""strix.runtime.docker_runtime.StrixDockerSandboxClient""]
        Runtime --> Container[""ghcr.io/usestrix/strix-sandbox:1.3.0""]
        Container --> Entrypoint[""docker-entrypoint.sh""]
    end

    subgraph "Agent Space"
        Entrypoint --> AgentLoop[""strix.agents.base.BaseAgent.agent_loop()""]
        AgentLoop --> Skills[""strix/skills/ registry""]
        AgentLoop --> ToolExec[""strix.tools.execute_tool()""]
    end

    AgentLoop --> Tracer[""strix.telemetry.tracer.Tracer""]
    Tracer --> Report[""penetration_test_report.md""]
```
Sources: [README.md:76-79](), [scripts/install.sh:7](), [scripts/install.sh:177-207](), [strix/interface/environment.py:34]()

---

## 2.1 Installation

Strix offers multiple installation mechanisms tailored to your environment, such as automated shell scripts (`scripts/install.sh`), package managers (`pipx`, `uv`), and PyInstaller precompiled binaries. The installation process checks dependencies like `tar` [scripts/install.sh:60-63]() and `unzip` [scripts/install.sh:67-70](), configures the binary directory at `~/.strix/bin` [scripts/install.sh:73](), and pulls the mandatory sandbox container image `ghcr.io/usestrix/strix-sandbox:1.3.0` [scripts/install.sh:7]().

For detailed installation instructions, environment preparation, and binary management, see [Installation](#2.1).

Sources: [README.md:80-108](), [scripts/install.sh:1-219]()

---

## 2.2 Configuration

Strix relies heavily on environment variables modeled via `Settings` and configuration parameters (`STRIX_LLM`, `LLM_API_KEY`, runtime options, and telemetry toggles) defined in configuration schemas [docs/advanced/configuration.mdx:6-125](). Startup checks are enforced by environment validation utilities which verify required variables such as `STRIX_LLM` and provider keys like `LLM_API_KEY` [docs/advanced/configuration.mdx:10-16]().

### Configuration and Validation Flow
```mermaid
graph LR
    Env[""Environment Variables""] --> Settings[""strix.config.settings.load_settings()""]
    Settings --> LlmSet[""strix.config.settings.LlmSettings""]
    Settings --> RuntimeSet[""strix.config.settings.RuntimeSettings""]
    Settings --> IntSet[""strix.config.settings.IntegrationSettings""]
    
    LlmSet --> ValEnv[""strix.interface.environment.validate_environment()""]
    IntSet --> ValEnv
    
    ValEnv -- "Missing Vars" --> Exit[""sys.exit(1)""]
    ValEnv -- "Valid" --> Run[""Scan Execution Pipeline""]
```
Sources: [docs/advanced/configuration.mdx:6-137]()

For detailed configuration schemas, validation checks, and provider setups, see [Configuration](#2.2).

Sources: [docs/advanced/configuration.mdx:1-143]()

---

## 2.3 Running Your First Scan

Once installed and configured, Strix accepts a variety of targets including local directories, remote Git repositories, live web applications, and OpenAPI/Postman specs [README.md:90-92](). 

### Target Mapping
```mermaid
graph CLI[""CLI Input""]
    CLI --> Args[""strix.interface.cli_args.parse_arguments()""]
    
    Args --> TargetInfo[""args.targets_info""]
    
    TargetInfo -- "Local Path" --> Local[""./app-directory""]
    TargetInfo -- "Git URL" --> Remote[""https://github.com/org/repo""]
    TargetInfo -- "Web URL" --> Web[""https://your-app.com""]
    
    Local --> Scan[""strix.core.runner.run_strix_scan()""]
    Remote --> Scan
    Web --> Scan
    
    Scan --> Agent[""strix.agents.strix_agent.StrixAgent""]
```
Sources: [README.md:90-95]()

Executing a scan provisions the workspace, invokes the agent graph, and saves run transcripts and vulnerability reports into `strix_runs/<run-name>` [README.md:95](). Results can subsequently be explored via the local web dashboard using `strix view`.

For a complete walkthrough of command-line arguments, headless execution, run artifacts, and dashboard viewing, see [Running Your First Scan](#2.3).

Sources: [README.md:80-96]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/advanced/configuration.mdx](docs/advanced/configuration.mdx)
- [scripts/install.sh](scripts/install.sh)
- [strix/interface/update_check.py](strix/interface/update_check.py)
- [tests/test_install_script.py](tests/test_install_script.py)
- [tests/test_update_check.py](tests/test_update_check.py)

</details>



This page covers the technical details of installing Strix, including system prerequisites, installation methods via `scripts/install.sh` [scripts/install.sh:1-175](), package managers (`pipx`, `uv`, `pip`) [strix/interface/update_check.py:59-68](), PyInstaller standalone binaries, Docker daemon requirements, and sandbox container image provisioning. For configuring LLM credentials after setup, see **2.2 Configuration**. For running your first scan, see **2.3 Running Your First Scan**.

Sources: [scripts/install.sh:1-175](), [strix/interface/update_check.py:59-68]()

---

## Prerequisites

Strix relies on containerized execution for running security testing tools safely. The following requirements must be met prior to installation:

| Requirement | Minimum Version | Code Reference / Purpose |
|------------|----------------|--------------------------|
| **Docker** | Latest stable | Manages sandbox containers (`ghcr.io/usestrix/strix-sandbox:1.3.0`) for isolated tool execution [scripts/install.sh:7](), [scripts/install.sh:179-185](). |
| **Operating System** | - | Linux (x86_64, arm64), macOS (x86_64, arm64), or Windows (x86_64) [scripts/install.sh:43-50](). |
| **Python** | 3.12+ | Required for source-based installations. |
| **uv** | Latest | Fast Python package and dependency manager used in local builds. |
| **Go** | 1.24.x | Required to compile the Bubble Tea TUI sidecar (`strix-tui`). |

Sources: [scripts/install.sh:7](), [scripts/install.sh:43-50](), [scripts/install.sh:179-185]()

---

## Installation Methods

### 1. Production Installation (Recommended Shell Script)

The primary end-user installation vector is the automated shell script `scripts/install.sh` [scripts/install.sh:1-175](). It identifies the target OS and architecture, downloads the correct PyInstaller archive from GitHub Releases, configures shell PATH entries, and pulls the Docker sandbox image.

Title: "Production Installation Flow"
```mermaid
flowchart TD
    Start["UserExecutesCurlScript"] --> DetectPlatform["Detect raw OS and Arch<br/>uname -s, uname -m<br/>scripts/install.sh:19"]
    
    DetectPlatform --> ValidatePlatform{"Platform supported?<br/>scripts/install.sh:43"}
    ValidatePlatform -->|No| ErrorExit["Exit 1 with Unsupported OS/Arch<br/>scripts/install.sh:47"]
    ValidatePlatform -->|Yes| CheckExisting["check_existing_installation()<br/>scripts/install.sh:102"]
    
    CheckExisting --> RemoveOld["Remove legacy binaries<br/>pipx uninstall strix-agent<br/>scripts/install.sh:118"]
    RemoveOld --> CheckVersion["check_version()<br/>scripts/install.sh:132"]
    
    CheckVersion --> FetchRelease["Fetch latest version from<br/>GitHub API /releases/latest<br/>scripts/install.sh:77"]
    
    FetchRelease --> Download["download_and_install()<br/>curl release archive<br/>scripts/install.sh:146"]
    Download --> Extract["Extract archive to tmpdir<br/>scripts/install.sh:161"]
    Extract --> MoveBinary["Move to $HOME/.strix/bin/strix<br/>chmod 755<br/>scripts/install.sh:167"]
    
    MoveBinary --> CheckDocker["check_docker()<br/>scripts/install.sh:177"]
    CheckDocker --> DockerDaemon{"docker info<br/>running?"}
    
    DockerDaemon -->|No| WarnDaemon["Warn user and exit<br/>scripts/install.sh:187"]
    DockerDaemon -->|Yes| PullSandbox["docker pull ghcr.io/usestrix/strix-sandbox:1.3.0<br/>scripts/install.sh:198"]
    
    PullSandbox --> Complete["Installation Complete"]
    WarnDaemon --> Complete
```

Sources: [scripts/install.sh:1-207](), [scripts/install.sh:19-50](), [scripts/install.sh:77](), [scripts/install.sh:102-130](), [scripts/install.sh:146-175](), [scripts/install.sh:177-207]()

#### Execution Command

```bash
# Install the latest release
curl -sSL https://strix.ai/install | bash

# Install a specific tagged version
curl -sSL https://strix.ai/install | VERSION=1.3.0 bash
```

Sources: [scripts/install.sh:1-10]()

---

### 2. Development Installation

For contributors and developers building from source, Strix provides automated build hooks alongside `uv` package management.

```bash
# Clone the repository
git clone https://github.com/usestrix/strix.git
cd strix

# Install dependencies, compile the Go TUI sidecar, and build the package
./scripts/build.sh
```

The build script verifies environment prerequisites, syncs dependencies via `uv sync --frozen`, compiles the Bubble Tea Go interface (`strix-tui`), and invokes PyInstaller.

Sources: [strix/interface/update_check.py:55-78]()

---

### 3. Package Managers & PyInstaller Binaries

Strix can also be installed or upgraded via package manager runtimes or standalone binary distributions handled by `strix/interface/update_check.py` [strix/interface/update_check.py:59-78]().

| Installation Method | Detection Mechanism | Upgrade Command |
|--------------------|---------------------|-----------------|
| **Binary / PyInstaller** | `sys.frozen` is true [strix/interface/update_check.py:55-56]() | `strix --update` [strix/interface/update_check.py:73]() |
| **pipx** | `/pipx/` in `sys.prefix` [strix/interface/update_check.py:62-64]() | `pipx upgrade strix-agent` [strix/interface/update_check.py:74]() |
| **uv** tool | `/uv/tools/` in `sys.prefix` [strix/interface/update_check.py:65-66]() | `uv tool upgrade strix-agent` [strix/interface/update_check.py:75]() |
| **pip** / standard | Default Python site-packages [strix/interface/update_check.py:67]() | `pip install --upgrade strix-agent` [strix/interface/update_check.py:76]() |

Sources: [strix/interface/update_check.py:55-78]()

---

## Post-Installation Setup & Directory Structure

After a successful installation, Strix establishes a local directory structure under the user's home folder [scripts/install.sh:73-75]():

Title: "Post-Installation Directory Layout"
```mermaid
graph TB
    Home["$HOME/"] --> StrixDir[".strix/"]
    StrixDir --> BinDir["bin/"]
    StrixDir --> UpdateCache["update-check.json<br/>(strix/interface/update_check.py)"]
    
    BinDir --> Binary["strix<br/>(PyInstaller Binary)"]
    
    ShellRC["Shell Config File<br/>~/.bashrc, ~/.zshrc"] -.->|"Appends PATH export"| BinDir
    
    DockerDaemon["Docker Daemon"] -.->|"Pulls during installation"| SandboxImg["ghcr.io/usestrix/strix-sandbox:1.3.0<br/>(scripts/install.sh)"]
```

Sources: [scripts/install.sh:73-75](), [strix/interface/update_check.py:43]()

---

## Verification and Background Updates

Once installed, verify the binary availability and runtime version:

```bash
# Verify binary path
which strix

# Check installed version
strix --version
```

Strix features a non-blocking background update checker implemented in `strix/interface/update_check.py` [strix/interface/update_check.py:177-189](). It queries release channels at most once every 24 hours (`CHECK_INTERVAL_SECONDS` [strix/interface/update_check.py:40]), caches results in `~/.strix/update-check.json` [strix/interface/update_check.py:43](), and notifies users if a newer semantic version is available.

Sources: [strix/interface/update_check.py:40-43](), [strix/interface/update_check.py:177-189]()

---

## Docker Sandbox Image Setup

Strix runs agent tool invocations inside an isolated container (`ghcr.io/usestrix/strix-sandbox:1.3.0` [scripts/install.sh:7]()). 

### Container Architecture & Tooling

The sandbox image bundles security utilities including `nuclei`, `playwright`, `ffuf`, `httpx`, and `katana`, along with a Python-based execution harness. If the automated installation script fails to pull the image, it can be provisioned manually:

```bash
# Manually pull the official sandbox container
docker pull ghcr.io/usestrix/strix-sandbox:1.3.0
```

Sources: [scripts/install.sh:7]()

---

## Implementation Mapping

The following diagram bridges natural language installation concepts to concrete code entities across the repository.

Title: "Installation Code Entity Mapping"
```mermaid
classDiagram
    class InstallScript {
        <<shell script>>
        +scripts/install.sh()
        +check_docker()
        +download_and_install()
    }
    
    class UpdateCheckModule {
        <<python module>>
        +strix/interface/update_check.py
        +is_binary_install()
        +get_install_method()
        +get_upgrade_command()
        +start_background_check()
    }

    InstallScript --> UpdateCheckModule : "Deploys binary managed by"
```

Sources: [scripts/install.sh:1-175](), [strix/interface/update_check.py:1-78]()

---

## Troubleshooting

### Issue: "strix: command not found"
Ensure `$HOME/.strix/bin` is present in your shell profile's `PATH` variable [scripts/install.sh:209-219](). Reload your shell configuration via `source ~/.bashrc` or `source ~/.zshrc`.

### Issue: Docker daemon not running
Strix requires an active Docker daemon to instantiate sandbox sessions [scripts/install.sh:179-192](). Verify daemon status with `docker info`.

### Issue: Sandbox image pull timeout or failure
If network restrictions prevent pulling `ghcr.io/usestrix/strix-sandbox:1.3.0`, retry manually [scripts/install.sh:203]().

Sources: [scripts/install.sh:179-219]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strix/config/loader.py](strix/config/loader.py)
- [strix/config/models.py](strix/config/models.py)
- [strix/config/settings.py](strix/config/settings.py)
- [strix/core/inputs.py](strix/core/inputs.py)
- [strix/interface/environment.py](strix/interface/environment.py)
- [strix/report/dedupe.py](strix/report/dedupe.py)
- [tests/test_config_loader.py](tests/test_config_loader.py)
- [tests/test_dedupe_model.py](tests/test_dedupe_model.py)
- [tests/test_inputs.py](tests/test_inputs.py)
- [tests/test_models.py](tests/test_models.py)
- [tests/test_runner_rate_limit.py](tests/test_runner_rate_limit.py)
- [tests/test_unknown_tool_recovery.py](tests/test_unknown_tool_recovery.py)

</details>



This page details the configuration subsystem of Strix, an autonomous AI penetration-testing system. Strix uses a tiered configuration architecture powered by `pydantic-settings` [strix/config/settings.py:1-8]() that prioritizes environment variables for runtime flexibility while maintaining a persistent configuration file at `~/.strix/cli-config.json` [strix/config/loader.py:26-52]() for user convenience. This page covers the complete settings schema, the JSON configuration loader, file persistence logic, and startup environment validation checks.

---

## Configuration Architecture and Precedence

The configuration system aggregates parameters for LLM providers, dedicated deduplication models, sandbox runtimes, context management, telemetry, and external integrations into a unified `Settings` model.

Title: Configuration Precedence and Data Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        Env["Environment Variables<br/>(STRIX_LLM, LLM_API_KEY, etc.)"]
        ConfigFile["CLI Config File<br/>(~/.strix/cli-config.json)"]
        Defaults["Pydantic Defaults<br/>(strix/config/settings.py)"]
    end

    subgraph "Code Entity Space: strix/config"
        Loader["load_settings()<br/>(loader.py)"]
        SettingsObj["Settings Class<br/>(settings.py)"]
        LlmSettings["LlmSettings<br/>(settings.py)"]
        DedupeSettings["DedupeSettings<br/>(settings.py)"]
        RuntimeSettings["RuntimeSettings<br/>(settings.py)"]
        ContextSettings["ContextSettings<br/>(settings.py)"]
        TelemetrySettings["TelemetrySettings<br/>(settings.py)"]
        IntegrationSettings["IntegrationSettings<br/>(settings.py)"]
    end

    Defaults --> Loader
    ConfigFile --> Loader
    Env --> Loader
    Loader --> SettingsObj
    SettingsObj --> LlmSettings
    SettingsObj --> DedupeSettings
    SettingsObj --> RuntimeSettings
    SettingsObj --> ContextSettings
    SettingsObj --> TelemetrySettings
    SettingsObj --> IntegrationSettings
```

**Implementation Detail**: The settings classes inherit from `BaseSettings` with `case_sensitive=False` and `extra="ignore"` [strix/config/settings.py:22-26](). They utilize `AliasChoices` to allow multiple environment variable names (e.g., `LLM_API_KEY` or `OPENAI_API_KEY`) to populate a single field [strix/config/settings.py:38-42](). The `load_settings()` function memoizes the resolved configuration in a module-level `_cached` variable, ensuring consistency throughout the application lifecycle [strix/config/loader.py:28-52]().

Sources: [strix/config/settings.py:1-198](), [strix/config/loader.py:26-52]()

---

## Settings Schema

The configuration schema is partitioned into specialized sub-models corresponding to distinct domains of the application environment.

### LLM Settings (`LlmSettings`)
Controls model selection, endpoint routing, timeouts, tool call limits, and reasoning behavior [strix/config/settings.py:29-91]().
- `model`: Mapped from `STRIX_LLM` [strix/config/settings.py:32]().
- `api_type`: Mapped from `STRIX_API_TYPE` or `STRIX_FORCE_API` to force `'responses'` or `'chat_completions'` API paths [strix/config/settings.py:33-37]().
- `api_key`: Mapped via validation alias choices `LLM_API_KEY` and `OPENAI_API_KEY` [strix/config/settings.py:38-42]().
- `api_base`: Mapped via validation alias choices `LLM_API_BASE`, `OPENAI_API_BASE`, `OPENAI_BASE_URL`, `LITELLM_BASE_URL`, and `OLLAMA_API_BASE` [strix/config/settings.py:43-52]().
- `extra_headers`: Mapped from `LLM_EXTRA_HEADERS` for custom gateway authentication and routing headers [strix/config/settings.py:53-57]().
- `reasoning_effort`: Mapped from `STRIX_REASONING_EFFORT`, defaulting to `"high"` among options like `none`, `minimal`, `low`, `medium`, `high`, `xhigh`, `max` [strix/config/settings.py:11](), [strix/config/settings.py:58]().
- `force_required_tool_choice` and `prompt_cache`: Controls strict tool choice enforcement and prompt caching blocks [strix/config/settings.py:59-66]().
- `cache_block_tokens`: Defaults to `128` tokens [strix/config/settings.py:70]().
- `timeout`, `stream_idle_timeout`, and `max_tool_calls_per_turn`: Defaults to `300` seconds for timeouts and `32` for maximum tool calls per turn [strix/config/settings.py:79-90]().

### Dedicated Deduplication Model (`DedupeSettings`)
Enables offloading vulnerability deduplication checks to a separate model [strix/config/settings.py:98-118]().
- `model`: Mapped from `STRIX_DEDUPE_MODEL` [strix/config/settings.py:101]().
- `reasoning_effort`: Mapped from `STRIX_DEDUPE_REASONING_EFFORT` [strix/config/settings.py:102-105]().
- `api_key` and `api_base`: Mapped from `DEDUPE_LLM_API_KEY` and `DEDUPE_LLM_API_BASE` [strix/config/settings.py:106-107]().
- `extra_headers`: Mapped from `DEDUPE_LLM_EXTRA_HEADERS` [strix/config/settings.py:108-112]().

### Context and Compaction (`ContextSettings`)
Defines limits for context window accounting, tool output size caps, and history compaction [strix/config/settings.py:120-138]().
- `auto_compact`: Mapped from `STRIX_CONTEXT_AUTO_COMPACT` (default `True`) [strix/config/settings.py:125]().
- `compact_buffer_tokens`: Defaults to `20,000` tokens [strix/config/settings.py:126]().
- `tool_output_max_bytes`: Mapped from `STRIX_TOOL_OUTPUT_MAX_BYTES` (default `51200`, minimum `1024` bytes to ensure truncation notices fit) [strix/config/settings.py:135-137]().

### Runtime, Telemetry, and Integrations
- `RuntimeSettings`: Configures the sandbox Docker image (`STRIX_IMAGE`, default `ghcr.io/usestrix/strix-sandbox:1.3.0`), backend (`STRIX_RUNTIME_BACKEND`, default `"docker"`), and live context image limits (`STRIX_MAX_CONTEXT_IMAGES`, default `3`) [strix/config/settings.py:140-150]().
- `TelemetrySettings`: Controls opt-out telemetry via `STRIX_TELEMETRY` (default `True`) [strix/config/settings.py:152-156]().
- `IntegrationSettings`: Manages API keys for Perplexity (`PERPLEXITY_API_KEY`), Exa (`EXA_API_KEY`), and Postman (`POSTMAN_API_KEY`), alongside search provider selection (`STRIX_WEB_SEARCH_PROVIDER`) [strix/config/settings.py:162-194]().

Sources: [strix/config/settings.py:1-214]()

---

## Configuration Loader and Persistence

The `strix/config/loader.py` module manages loading configuration files, merging environment overrides, and persisting active variables back to disk [strix/config/loader.py:1-168]().

### Key Functions
- `load_settings() -> Settings`: Resolves settings from environment variables, fallback JSON files (`~/.strix/cli-config.json`), and Pydantic defaults, memoizing the result in `_cached` [strix/config/loader.py:36-52]().
- `apply_config_override(path: Path) -> None`: Switches the active configuration file path and invalidates the cached settings instance [strix/config/loader.py:55-61]().
- `persist_current() -> None`: Merges currently-set environment variables into the active JSON configuration file with `0o600` file permissions [strix/config/loader.py:63-90](). If any core LLM connection parameter (`model`, `api_key`, `api_base`) is modified, stale credentials are automatically dropped [strix/config/loader.py:140-155]().
- `_read_json_overrides(path: Path) -> dict`: Reads the `env` block from the JSON file, ensuring that any variable explicitly present in `os.environ` wins over persisted file values [strix/config/loader.py:106-133]().

Sources: [strix/config/loader.py:1-168](), [strix/utils/secret_files.py:1-31]()

---

## Startup Environment Validation

Before initiating scans, Strix validates the runtime environment using `validate_environment()` in `strix/interface/environment.py` [strix/interface/environment.py:34-164]().

Title: Environment Validation and Startup Data Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        CLI["CLI Main Entrypoint"]
        User["User Terminal"]
    end

    subgraph "Code Entity Space: strix/interface"
        Validate["validate_environment()<br/>(environment.py)"]
        LoadSettings["load_settings()<br/>(loader.py)"]
        CheckCodex["codex.subscription_model()<br/>(codex.py)"]
        CheckAuth["codex.is_authenticated()<br/>(codex.py)"]
        CheckSearch["_missing_web_search_vars()<br/>(environment.py)"]
        ConsoleError["Rich Console Panel<br/>(Console, Panel)"]
    end

    CLI --> Validate
    Validate --> LoadSettings
    LoadSettings --> CheckCodex
    CheckCodex -->|"Is Subscription Model"| CheckAuth
    CheckCodex -->|"Standard Provider Model"| CheckSearch
    CheckSearch -->|"Missing Required/Optional Vars"| ConsoleError
    ConsoleError --> Exit["sys.exit(1)"]
    CheckAuth -->|"Not Authenticated"| User
```

### Validation Rules
1. **Codex Subscriptions**: If `STRIX_LLM` matches a subscription model, Strix checks authentication via `codex.is_authenticated()` [strix/interface/environment.py:42-43](). If not signed in, it displays an error pointing to `strix auth login chatgpt` and exits with code `1` [strix/interface/environment.py:44-49]().
2. **Required Variables**: Ensures `STRIX_LLM` is configured for standard providers [strix/interface/environment.py:53-54]().
3. **Optional Integrations**: Evaluates web search provider requirements (`_missing_web_search_vars`) to ensure required keys (`EXA_API_KEY` or `PERPLEXITY_API_KEY`) are present when respective web search integrations are active [strix/interface/environment.py:23-31]().
4. **Error Formatting**: Missing required variables trigger formatted Rich panels detailing missing keys and example export commands prior to termination [strix/interface/environment.py:64-159]().

Sources: [strix/interface/environment.py:23-164](), [strix/config/codex.py:1-190]()

---

# Page: Running Your First Scan

# Running Your First Scan

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/integrations/ci-cd.mdx](docs/integrations/ci-cd.mdx)
- [docs/integrations/github-actions.mdx](docs/integrations/github-actions.mdx)
- [docs/usage/cli.mdx](docs/usage/cli.mdx)
- [skills/ci-security-scanning-with-strix/SKILL.md](skills/ci-security-scanning-with-strix/SKILL.md)
- [skills/penetration-testing-with-strix/SKILL.md](skills/penetration-testing-with-strix/SKILL.md)
- [strix/interface/cli.py](strix/interface/cli.py)
- [strix/interface/cli_args.py](strix/interface/cli_args.py)
- [strix/interface/main.py](strix/interface/main.py)
- [strix/interface/resume_picker.py](strix/interface/resume_picker.py)
- [strix/interface/utils.py](strix/interface/utils.py)
- [strix/report/runs.py](strix/report/runs.py)
- [tests/test_cli_fail_on.py](tests/test_cli_fail_on.py)
- [tests/test_cli_resume_picker.py](tests/test_cli_resume_picker.py)
- [tests/test_resume_picker.py](tests/test_resume_picker.py)
- [tests/test_run_summaries.py](tests/test_run_summaries.py)

</details>



## Purpose and Scope

This page walks through executing your first security scan with Strix using the command-line interface (`strix --target ...`). It covers target type inference across local code repositories, deployed web applications, and API specifications, CLI argument configuration, run artifact generation in `strix_runs/`, and local run visualization via `strix view`.

Sources: [strix/interface/cli_args.py:1](), [docs/usage/cli.mdx:1]()

---

## Prerequisites and Initialization Flow

Before initiating a scan, Strix performs a series of validation and bootstrap checks within the `main()` entrypoint [strix/interface/main.py:1]() to ensure that Docker, required environment variables, and LLM connections are operational.

### Initialization Architecture

```mermaid
flowchart TB
    subgraph NaturalLanguage["User Request Space"]
        UserInput["strix --target <target>"]
    end

    subgraph CodeEntitySpace["Code Entity Implementation Space"]
        Main["main() [strix/interface/main.py:1]"]
        ParseArgs["parse_arguments() [strix/interface/cli_args.py:59]"]
        CheckDocker["check_docker_installed() [strix/interface/environment.py:29]"]
        PullImage["pull_docker_image() [strix/interface/environment.py:30]"]
        ValidateEnv["validate_environment() [strix/interface/environment.py:31]"]
        WarmLLM["warm_up_llm() [strix/interface/main.py:111]"]
        RunCli["run_cli() [strix/interface/cli.py:41]"]
    end

    UserInput --> Main
    Main --> ParseArgs
    ParseArgs --> CheckDocker
    CheckDocker --> PullImage
    PullImage --> ValidateEnv
    ValidateEnv --> WarmLLM
    WarmLLM --> RunCli
```
Sources: [strix/interface/main.py:1](), [strix/interface/cli_args.py:59](), [strix/interface/environment.py:29](), [strix/interface/environment.py:30](), [strix/interface/environment.py:31](), [strix/interface/main.py:111](), [strix/interface/cli.py:41]()

- **Docker Check**: `check_docker_installed()` queries the local Docker daemon to ensure containerized agent sandboxing is available [strix/interface/environment.py:29]().
- **Environment Validation**: `validate_environment()` verifies configuration schema variables such as `STRIX_LLM` and provider API keys [strix/interface/environment.py:31]().
- **Model Warm-up**: `warm_up_llm()` executes a preflight connection test against the configured LLM provider to catch credential or endpoint errors early [strix/interface/main.py:111]().

Sources: [strix/interface/main.py:1](), [strix/interface/environment.py:29](), [strix/interface/environment.py:31](), [strix/interface/main.py:111]()

---

## Target Type Inference and Staging

When you invoke `strix --target <target>`, the CLI inspects the target string and classifies it into specific execution modes using target inference heuristics, populating target structures and managing bind mounts or extra files via `session_manager`.

### Target Classification and Staging Pipeline

```mermaid
flowchart LR
    subgraph NaturalLanguage["Target Spec"]
        RawTarget["--target <string>"]
    end

    subgraph CodeSpace["Inference & Staging Space"]
        ParseArgs["parse_arguments() [strix/interface/cli_args.py:59]"]
        BuildTargets["build_targets_info() [strix/interface/cli_args.py:13]"]
        CollectSources["collect_local_sources() [strix/interface/utils.py:17]"]
        BuildMounts["attach_workspace_mount() [strix/interface/scan_setup.py:13]"]
    end

    RawTarget --> ParseArgs
    ParseArgs --> BuildTargets
    BuildTargets --> CollectSources
    CollectSources --> BuildMounts
```
Sources: [strix/interface/cli_args.py:13](), [strix/interface/cli_args.py:59](), [strix/interface/utils.py:17](), [strix/interface/scan_setup.py:13]()

### Supported Target Types

1. **Web Applications & Domains (`web_application`, `domain`, `ip`)**:
   - Tested via black-box network tools and browser agents against live endpoints [docs/usage/cli.mdx:14]().
   - Example: `strix --target https://example.com` [docs/usage/cli.mdx:134]()
2. **Git Repositories (`repository`)**:
   - Cloned into the run workspace for white-box source code analysis [docs/usage/cli.mdx:14]().
   - Example: `strix --target https://github.com/user/repo` [docs/usage/cli.mdx:68]()
3. **Local Code Directories (`local_code`)**:
   - Collected and mounted via `attach_workspace_mount()` **writable** into the sandbox container [docs/usage/cli.mdx:20](), [strix/interface/scan_setup.py:13]().
   - Example: `strix --target ./my-project` [docs/usage/cli.mdx:73]()
4. **API Specifications (`api_spec`)**:
   - OpenAPI/Swagger YAML/JSON files or Postman collections (`postman://<uuid>`) staged to authorize in-scope base URLs and direct API testing [docs/usage/cli.mdx:14]().
   - Example: `strix --target ./openapi.yaml --target https://api.example.com` [docs/usage/cli.mdx:76]()

Sources: [docs/usage/cli.mdx:14](), [docs/usage/cli.mdx:20](), [docs/usage/cli.mdx:68](), [docs/usage/cli.mdx:73](), [docs/usage/cli.mdx:76](), [docs/usage/cli.mdx:134](), [strix/interface/scan_setup.py:13]()

---

## CLI Arguments Reference

The `strix` CLI accepts multiple options for configuring scan behavior, budgets, and operational modes, parsed via `parse_arguments()` [strix/interface/cli_args.py:59]().

| Argument | Default | Description |
|----------|---------|-------------|
| `--target, -t` | None | Target URL, repository, local path, IP, or API spec file. Repeatable [docs/usage/cli.mdx:14](). |
| `--target-list` | None | Path to file containing targets (one per non-comment line) [docs/usage/cli.mdx:28](). |
| `--instruction` | None | Inline custom prompt instructions or credentials for the scan [docs/usage/cli.mdx:32](). |
| `--scan-mode, -m` | `deep` | Scan depth level: `quick`, `standard`, or `deep` [docs/usage/cli.mdx:47](). |
| `--scope-mode` | `auto` | Code scope mode: `auto`, `diff`, or `full` [docs/usage/cli.mdx:51](). |
| `--non-interactive, -n` | `False` | Run headlessly without TUI (suitable for CI/CD) [docs/usage/cli.mdx:59](). |
| `--max-budget` | None | Maximum cumulative LLM spend in USD across all agents [docs/usage/cli.mdx:77](). |
| `--max-turns` | `500` | Maximum reasoning turns allotted per agent [docs/usage/cli.mdx:117](). |
| `--workspace-file` | None | Mount extra files (e.g. wordlists) into `/workspace` [docs/usage/cli.mdx:40](). |

Sources: [docs/usage/cli.mdx:14](), [docs/usage/cli.mdx:28](), [docs/usage/cli.mdx:32](), [docs/usage/cli.mdx:40](), [docs/usage/cli.mdx:47](), [docs/usage/cli.mdx:51](), [docs/usage/cli.mdx:59](), [docs/usage/cli.mdx:77](), [docs/usage/cli.mdx:117](), [strix/interface/cli_args.py:59]()

---

## Run Artifacts in `strix_runs/`

Every execution generates a unique timestamped run directory under the local base runs directory `strix_runs/<run-name>` [strix/interface/cli.py:61](). 

### Run Directory Layout
- `run.json`: Top-level scan metadata, status, target info, and timing summary.
- `.state/agents.json`: Agent graph topology, parent-child mappings, and active statuses [strix/report/runs.py:59]().
- `vulnerabilities/`: Markdown reports generated for each discovered vulnerability.
- `vulnerabilities.json`: Aggregated JSON index of all verified findings.

Sources: [strix/interface/cli.py:61](), [strix/report/runs.py:59]()

---

## Local Viewer Dashboard (`strix view`)

You can inspect both running and completed scans locally using the built-in single-page application viewer.

```bash
strix view [<run-name>]
```

### Viewer Architecture & Execution

```mermaid
flowchart TB
    subgraph CLICommand["CLI Interface Space"]
        ViewCmd["run_view() [strix/interface/viewer/cli.py:31]"]
    end

    subgraph HttpServer["Server & Transcript Space"]
        Serve["serve() [strix/interface/viewer/server.py:1]"]
    end

    ViewCmd --> Serve
```
Sources: [strix/interface/viewer/cli.py:31](), [strix/interface/viewer/server.py:1]()

- **Zero-Dependency HTTP Server**: `serve()` starts a standard library `ThreadingHTTPServer` that serves prebuilt frontend assets and reads run artifacts directly off disk per-request [strix/interface/viewer/server.py:1]().
- **Token Authorization**: Generates a secure per-process session capability token (`secrets.token_urlsafe(32)`) printed in the CLI output (`strix view`), ensuring that only operators with access to the console link can review transcript histories [strix/interface/viewer/cli.py:71](), [strix/interface/viewer/server.py:141]().

Sources: [strix/interface/viewer/cli.py:71](), [strix/interface/viewer/server.py:1](), [strix/interface/viewer/server.py:141]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strix/agents/factory.py](strix/agents/factory.py)
- [strix/agents/prompts/system_prompt.jinja](strix/agents/prompts/system_prompt.jinja)

</details>



This page outlines the fundamental domain concepts behind Strix operation. Strix operates as an autonomous AI penetration-testing system that coordinates specialized agents, enforces strict scopes over diverse targets, and executes bounded security tools within an isolated runtime sandbox [README.md:47-51](). 

As a parent overview, this page summarizes key execution concepts and links directly to detailed child pages for each domain.

Sources: [README.md:47-51]()

---

## 3.1 Targets, Scope and Diff-Scope

Strix supports multiple target types, including local directories, Git repositories, live web applications, IP addresses, and OpenAPI/Postman API specifications [strix/core/inputs.py:121-146](). Target type inference processes user arguments via `build_root_task` to establish a secure working boundary [strix/core/inputs.py:108-172]().

Scope context building ensures agents operate exclusively within authorized assets [strix/core/inputs.py:108-172](). Diff-scope modes (`auto`, `diff`, and `full`) rendered via `_render_diff_scope` restrict analysis to modified files during pull-request or CI/CD scans, reducing token overhead and focusing remediation efforts [strix/core/inputs.py:39-55](). Workspace staging maps assets safely into container paths [strix/core/inputs.py:124-125]().

For detailed target type inference, workspace staging, and scope parsing, see [Targets, Scope and Diff-Scope](#3.1).

Sources: [strix/core/inputs.py:39-172]()

---

## 3.2 Agent Specialization and Skills

Agents in Strix achieve domain expertise through specialized **skills**—structured markdown knowledge packages stored in the internal registry [strix/agents/prompts/system_prompt.jinja:1-11](). Skills cover vulnerability classes, testing frameworks, protocols, and cloud technologies [strix/agents/factory.py:21-31]().

Skills are loaded dynamically via the `load_skill` tool or injected upon agent initialization through the `create_agent` coordination interface [strix/agents/factory.py:21-31](). This modular design allows root orchestrators to instantiate domain-specific subagents tailored for tasks like API security testing or cryptographic review [strix/tools/agents_graph/tools.py:15-18]().

For details on skill loading mechanics, frontmatter formats, and skill categories, see [Agent Specialization and Skills](#3.2).

Sources: [strix/agents/factory.py:21-31](), [strix/agents/prompts/system_prompt.jinja:1-11](), [strix/tools/agents_graph/tools.py:15-18]()

---

## 3.3 Multi-Agent Workflow

Strix implements a "Graph of Agents" orchestration pattern where a central root agent decomposes assessment objectives and delegates operational subtasks to child specialists [strix/agents/prompts/system_prompt.jinja:3-11](). 

Agents coordinate via shared mailboxes, synchronization primitives (`wait_for_agents`), and an overarching coverage ledger and threat model that prevents redundant work and tracks discovered attack surfaces [strix/tools/agents_graph/tools.py:79-128](). Status settlement and budget pausing govern agent lifecycles across the graph.

For a full breakdown of agent graphs, delegation topologies, and threat model sharing, see [Multi-Agent Workflow](#3.3).

Sources: [strix/agents/prompts/system_prompt.jinja:3-11](), [strix/tools/agents_graph/tools.py:79-128]()

---

## 3.4 Tool Execution Model

The agent tool system provides capabilities ranging from shell execution and file patching to browser interaction and vulnerability reporting [strix/agents/factory.py:12-55](). Tool execution is governed by argument coercion schemas, output size bounding to prevent context overflow via `_bound_result` [strix/agents/factory.py:136-141](), and automatic spilling of large outputs to workspace files.

Errors encountered during tool execution are safely captured and formatted via `_format_tool_error` before being returned to the model as structured feedback, enabling autonomous error recovery without crashing the agent loop [strix/agents/factory.py:143-146]().

For details on tool registration, schema validation, and output handling, see [Tool Execution Model](#3.4).

Sources: [strix/agents/factory.py:12-55](), [strix/agents/factory.py:136-146]()

---

## 3.5 Scan Modes and Reasoning Effort

Scan execution adapts to different operational speeds via `quick`, `standard`, and `deep` scan mode skill packs [AGENTS.md:33-35](). These modes toggle between black-box surface mapping and deep white-box source auditing.

Additionally, model reasoning-effort settings (such as `reasoning_effort` and extended thinking parameters) are passed directly to supported frontier models via `make_model_settings` to control depth of analysis and chain-of-thought generation [strix/config/models.py:89-107]().

For information on scan modes, skill pack selection, and model reasoning parameters, see [Scan Modes and Reasoning Effort](#3.5).

Sources: [AGENTS.md:33-35](), [strix/config/models.py:89-107]()

---

## Core Concepts Architecture

### Diagram: Mapping Core Concepts to Code Entities

```mermaid
graph TD
    subgraph "Target_and_Scope_Space"
    Input["strix/core/inputs.py"] -->|"build_root_task"| RootTask["Root Task and Scope Context"]
    end

    subgraph "Agent_and_Skill_Space"
    Factory["strix/agents/factory.py"] -->|"build_strix_agent"| Agent["SandboxAgent"]
    Registry["strix/skills/"] -->|"load_skill"| Agent
    end

    subgraph "Execution_and_Tools"
    Coord["strix/tools/agents_graph/tools.py"] -->|"AgentCoordinator"| Graph["Graph of Agents"]
    Tools["strix/tools/"] -->|"FunctionTool"| Sandbox["Docker Sandbox Runtime"]
    end

    RootTask --> Agent
    Agent --> Coord
    Agent --> Tools
```

Sources: [strix/core/inputs.py:108-172](), [strix/agents/factory.py:21-55](), [strix/tools/agents_graph/tools.py:15-128]()

### Diagram: Natural Language Space to Code Entity Space

```mermaid
graph TD
    subgraph "Natural_Language_Space"
    NLScan["User Scan Command"] -->|"--scan-mode quick"| NLMode["Scan Mode Selection"]
    NLTarget["Target Specification"] -->|"--target ./repo"| NLInputs["Target Parsing"]
    end

    subgraph "Code_Entity_Space"
    NLInputs -->|"build_root_task()"| CoreInputs["strix/core/inputs.py"]
    NLMode -->|"make_model_settings()"| ModelCfg["strix/config/models.py"]
    ModelCfg -->|"_CodexResponsesModel"| Provider["StrixProvider"]
    CoreInputs -->|"_render_diff_scope()"| DiffScope["Diff-Scope Parser"]
    end
```

Sources: [strix/core/inputs.py:39-172](), [strix/config/models.py:81-110]()

---

# Page: Targets, Scope and Diff-Scope

# Targets, Scope and Diff-Scope

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strix/agents/prompts/scope.jinja](strix/agents/prompts/scope.jinja)
- [strix/interface/cli.py](strix/interface/cli.py)
- [strix/interface/main.py](strix/interface/main.py)
- [strix/interface/utils.py](strix/interface/utils.py)
- [strix/skills/custom/api_spec_testing.md](strix/skills/custom/api_spec_testing.md)
- [strix/tools/mcp/__init__.py](strix/tools/mcp/__init__.py)
- [strix/tools/mcp/agent_tools.py](strix/tools/mcp/agent_tools.py)
- [strix/tools/mcp/config.py](strix/tools/mcp/config.py)
- [strix/tools/mcp/registry.py](strix/tools/mcp/registry.py)
- [strix/tools/mcp/session.py](strix/tools/mcp/session.py)
- [strix/utils/api_spec.py](strix/utils/api_spec.py)
- [tests/test_runner_mcp.py](tests/test_runner_mcp.py)

</details>



This leaf page details how Strix identifies, classifies, and processes penetration-testing targets, builds scope context for agents, and handles diff-scope modes (`auto`/`diff`/`full`) alongside workspace and API-spec staging.

---

## Target Type Inference and Classification

Strix automatically classifies input targets to determine whether a scan requires white-box code analysis or black-box network/web testing [strix/utils/api_spec.py:77-90](). Target type inference inspects the format of input strings—evaluating filesystem paths, URI schemes, git repositories, network addresses, and API specifications.

### Diagram: Target Type Inference Flow (Natural Language to Code Entities)
```mermaid
flowchart TD
    UserTargetInput[""User Target String""] --> detect_spec_format[""detect_spec_format(path: Path)<br/>strix/utils/api_spec.py""]
    
    detect_spec_format -->|Valid Spec| APISpec[""[api_spec]<br/>classify_spec(raw)<br/>strix/utils/api_spec.py""]
    
    detect_spec_format -->|Not Spec| PathExists[""Path(target).exists()<br/>strix/core/inputs.py""]
    
    PathExists -->|Exists| LocalCode[""[local_code]<br/>target_path = path<br/>strix/core/inputs.py""]
    
    PathExists -->|Not Exists| SchemeMatch[""re.match('^https?://')"""]
    
    SchemeMatch -->|Matches| GitHubCheck[""'github.com' in URL?""]
    
    GitHubCheck -->|Yes| Repository[""[repository]<br/>target_repo = URL<br/>strix/core/inputs.py""]
    GitHubCheck -->|No| WebApp[""[web_application]<br/>target_url = URL<br/>strix/core/inputs.py""]
    
    SchemeMatch -->|No| SSHCheck[""target.startswith('git@')""]
    
    SSHCheck -->|Yes| RepoSSH[""[repository]<br/>target_repo = SSH URL<br/>strix/core/inputs.py""]
    SSHCheck -->|No| IPCheck[""ipaddress.ip_address()<br/>succeeds?""]
    
    IPCheck -->|Yes| IPAddress[""[ip_address]<br/>target_ip = IP<br/>strix/core/inputs.py""]
    IPCheck -->|No| Error[""ValueError: Invalid target""]
    
    APISpec --> targets_info[""targets_info list<br/>strix/interface/cli.py""]
    LocalCode --> targets_info
    Repository --> targets_info
    RepoSSH --> targets_info
    WebApp --> targets_info
    IPAddress --> targets_info
```
Sources: [strix/utils/api_spec.py:77-90](), [strix/interface/cli.py:41-107]()

---

## Target Types and Workspace Staging

Strix supports multiple target categories, each mapped to specific processing mechanics and sandbox staging configurations:

| Target Type | Example Input | Testing Mode | Processing & Staging Role |
|-------------|---------------+--------------|---------------------------|
| `local_code` | `./app-directory` | White-box | Local filesystem directory mounted live and writable into `/workspace` with metadata protected. |
| `repository` | `https://github.com/org/repo` | White-box | Cloned into a temporary run directory and made writable for agent patches. |
| `api_spec` | `./openapi.yaml` | Black-box | Parsed via `load_spec()` and `classify_spec()` to extract base URLs and contract definitions (`OpenAPI`, `Swagger`, `Postman`) [strix/utils/api_spec.py:40-74](). |
| `web_application` | `https://app.example.com` | Black-box | Target URL preserved for web enumeration and proxy integration. |
| `ip_address` | `192.168.1.42` | Black-box | Network target for infrastructure and service enumeration. |

### API Specification Processing
When an API specification is provided, Strix inspects the file contents without executing full code analysis. The helper functions `detect_spec_format()` and `classify_spec()` distinguish between OpenAPI 3.x, Swagger 2.0, and Postman v2.1 collections [strix/utils/api_spec.py:65-90](). Authorized base URLs are extracted using `_openapi_base_urls()` or `_swagger_base_urls()` [strix/utils/api_spec.py:126-145]() and handed to the agent via workspace staging and prompt compilation [strix/skills/custom/api_spec_testing.md:8-15]().

Sources: [strix/utils/api_spec.py:40-145](), [strix/skills/custom/api_spec_testing.md:8-15]()

---

## Scope Context Building and Task Prompting

Once targets are classified and staged, Strix constructs the primary execution prompt and scope parameters via task builders in the core engine [strix/interface/cli.py:88-101](). This function compiles repositories, local codebases, URLs, IP addresses, and API specifications into a structured directive block for the root agent.

### Diagram: Scope Context Building (Natural Language to Code Entities)
```mermaid
flowchart TD
    ScanConfig[""scan_config dict<br/>strix/interface/cli.py""] --> build_root_task[""build_root_task(scan_config: dict[str, Any])""]
    
    build_root_task --> RenderRepos[""_render_api_spec / Repositories""]
    build_root_task --> RenderDiff[""_render_diff_scope(diff_scope: dict)""]
    build_root_task --> RenderFiles[""_render_workspace_files(scan_config: dict)""]
    
    RenderRepos --> CompiledTask[""Root Task Instructions<br/>agent.instructions""]
    RenderDiff --> CompiledTask
    RenderFiles --> CompiledTask
```
Sources: [strix/interface/cli.py:88-101](), [strix/agents/prompts/scope.jinja:1-16]()

### Supporting Functions and Templates
- `build_root_task()`: Iterates over targets and builds categorized sections for repositories, web apps, IP addresses, and API specs.
- `scope.jinja`: Renders the `AUTHORIZED TARGETS` block and manages MCP connection mappings injected into the agent prompt context [strix/agents/prompts/scope.jinja:11-16]().
- `_render_diff_scope()`: Appends pull-request diff constraints when diff-scope mode is active.
- `_render_workspace_files()`: Ingests auxiliary read-only files provided by the user.

Sources: [strix/agents/prompts/scope.jinja:1-34](), [strix/interface/cli.py:88-101]()

---

## Diff-Scope Modes and Constraints

Strix supports granular diff-scope handling for pull requests and CI/CD integrations. The diff-scope configuration governs which code areas receive primary assessment versus context-only treatment.

### Diff-Scope Modes
- **`auto`**: Automatically detects whether a git diff base is available (e.g., in CI environments or PR branches) and restricts primary analysis to changed files if applicable [strix/interface/cli.py:98-99]().
- **`diff`**: Strictly enforces diff-based scoping, prioritizing analyzable files modified in the pull request while keeping deleted or unmodified files as context-only.
- **`full`**: Evaluates the entire repository or target surface regardless of git diff status.

When diff-scope is active, scope rendering helpers inject constraint headers into the agent's initial prompt, ensuring specialists focus their vulnerability enumeration on modified components.

Sources: [strix/interface/cli.py:88-101]()

---

# Page: Agent Specialization and Skills

# Agent Specialization and Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strix/agents/prompt.py](strix/agents/prompt.py)
- [strix/skills/README.md](strix/skills/README.md)
- [strix/skills/__init__.py](strix/skills/__init__.py)
- [strix/skills/cloud/azure.md](strix/skills/cloud/azure.md)
- [strix/skills/custom/source_aware_sast.md](strix/skills/custom/source_aware_sast.md)
- [strix/skills/vulnerabilities/argument_injection.md](strix/skills/vulnerabilities/argument_injection.md)
- [strix/skills/vulnerabilities/rce.md](strix/skills/vulnerabilities/rce.md)
- [strix/tools/load_skill/tool.py](strix/tools/load_skill/tool.py)
- [tests/test_skill_dir_extension.py](tests/test_skill_dir_extension.py)

</details>



This page documents the Skills system: how skill files are structured, how the runtime loads them, and how agents are specialized with skills (up to 5 per agent) to create targeted security experts. It covers the skills repository structure under `strix/skills/` [strix/skills/README.md:1-40](), the `load_skill` tool [strix/tools/load_skill/tool.py:10-26](), prompt composition rules [strix/agents/prompt.py:20-126](), and how loaded skills are managed through the registry [strix/skills/__init__.py:7-7]().

---

## Skills Overview and Purpose

Skills are specialized knowledge packages that enhance Strix agents with deep expertise in specific vulnerability types, technologies, and testing methodologies [strix/skills/README.md:3-5](). While LLMs possess broad security knowledge, they often lack nuanced techniques—such as parser quirks, bypass methods, validation tricks, and chain attacks—used by experienced pentesters [strix/skills/README.md:5-5](). 

Skills inject this specialized knowledge directly into the agent's context, providing:
- **Advanced techniques** — Non-obvious methods specific to the task and domain [strix/skills/README.md:66-66]().
- **Practical examples** — Working payloads, commands, or test cases with variations [strix/skills/README.md:67-67]().
- **Validation methods** — How to confirm findings and avoid false positives [strix/skills/README.md:68-68]().
- **Tooling Playbooks** — Canonical CLI syntax and sandbox-safe patterns for tools like `nmap`, `nuclei`, or `sqlmap` [strix/skills/README.md:36-36]().

Sources: [strix/skills/README.md:1-72]()

---

## Skill Categories and Registry Structure

Skills are located under `strix/skills/`, organized into category subdirectories [strix/skills/__init__.py:10-84](). The file stem (filename without `.md`) serves as the skill identifier [strix/skills/__init__.py:60-84](). Internal categories such as `scan_modes`, `coordination`, and `analysis` are handled specially by the system [strix/skills/__init__.py:26-26]().

| Category | Purpose | Example Skills |
| :--- | :--- | :--- |
| **`/vulnerabilities`** | Advanced testing for core vulnerability classes [strix/skills/README.md:32-32]() | `rce`, `argument_injection`, `semantic_confusion` [strix/skills/README.md:46-51]() |
| **`/frameworks`** | Specific testing methods for popular frameworks [strix/skills/README.md:33-33]() | `fastapi`, `django`, `nextjs` |
| **`/technologies`** | Specialized techniques for third-party services [strix/skills/README.md:34-34]() | `supabase`, `firebase`, `auth0`, `electron_desktop_apps` [strix/skills/README.md:52-52]() |
| **`/protocols`** | Protocol-specific testing patterns [strix/skills/README.md:35-35]() | `graphql`, `websocket`, `oauth` |
| **`/tooling`** | Sandbox CLI playbooks for core tools [strix/skills/README.md:36-36]() | `nmap`, `nuclei`, `ffuf`, `subfinder`, `katana` |
| **`/cloud`** | Cloud provider security testing [strix/skills/README.md:37-37]() | `aws`, `azure`, `gcp` |
| **`/reconnaissance`** | Advanced information gathering and enumeration [strix/skills/README.md:38-38]() | `asset_discovery`, `infrastructure_lifecycle` [strix/skills/README.md:50-50]() |
| **`/custom`** | Community-contributed or specialized workflows [strix/skills/README.md:39-39]() | `source_aware_sast`, `npx_confusion` [strix/skills/README.md:43-45]() |

Sources: [strix/skills/README.md:28-56](), [strix/skills/__init__.py:17-84](), [strix/agents/prompt.py:41-50]()

---

## Skill File Format and Metadata

Each skill is a Markdown file containing YAML frontmatter for metadata (`name` and `description`) [strix/skills/README.md:70-70](), [tests/test_skill_dir_extension.py:73-85]().

```markdown
---
name: source-aware-sast
description: Practical source-aware SAST and AST playbook for semgrep, ast-grep, gitleaks, and trivy fs
---

# Source-Aware SAST Playbook

Use this skill for source-heavy analysis...
```

During loading, the system uses `_FRONTMATTER_PATTERN` to strip this YAML metadata before injecting the content into agent prompts [strix/skills/__init__.py:16-16](), [strix/skills/__init__.py:168-183]().

Sources: [strix/skills/custom/source_aware_sast.md:1-4](), [strix/skills/README.md:60-72](), [strix/skills/__init__.py:16-16](), [strix/skills/__init__.py:168-183]()

---

## Skill Loading Architecture

Skills are loaded into agent execution contexts through two primary mechanisms:

1. **Static Prompt Injection via `strix/skills`**: When an agent is instantiated, `render_system_prompt()` calls `_resolve_skills()` to gather baseline and requested skills, passing them to `load_skills()` to inject markdown contents into the Jinja2 template [strix/agents/prompt.py:24-123]().
2. **Dynamic In-Conversation Retrieval via `load_skill`**: Agents can call the `load_skill` tool during execution to fetch reference material for an un-preloaded technology or vulnerability type [strix/tools/load_skill/tool.py:11-36]().

### Key Code Entities and Functions

- `strix.skills.load_skills(skill_names: list[str]) -> dict[str, str]`: Reads markdown files corresponding to requested identifiers, parses frontmatter, and returns a mapping of skill names to bodies [strix/skills/__init__.py:10-84]().
- `strix.skills.validate_requested_skills(requested: list[str]) -> str | None`: Ensures requested skills exist within registered directories and disambiguates bare names [tests/test_skill_dir_extension.py:199-202]().
- `strix.tools.load_skill.tool.load_skill(ctx, skills)`: Function tool decorated with `@function_tool(timeout=10)` that allows an agent to request up to 5 skills dynamically [strix/tools/load_skill/tool.py:10-26]().
- `strix.skills.register_skill_dir(path: Path)`: Allows runtime registration of external skill directories, where most recently registered paths take precedence [strix/skills/__init__.py:37-51]().

Title: "SkillRegistryAndLoader"

```mermaid
graph TD
    subgraph "Natural Language Space"
        Req["UserRequestedSkills"]
        DynamicReq["AgentToolCallLoadSkill"]
    end

    subgraph "Code Entity Space"
        FS["strix/skills/__init__.py:load_skills()"]
        Val["strix/skills/__init__.py:validate_requested_skills()"]
        Tool["strix/tools/load_skill/tool.py:load_skill()"]
        Reg["strix/skills/__init__.py:register_skill_dir()"]
        ResPath["strix/utils/resource_paths.py:get_strix_resource_path()"]
    end

    Req --> Val
    Val --> FS
    DynamicReq --> Tool
    Tool --> FS
    FS --> ResPath
    Reg --> FS
```

Sources: [strix/skills/__init__.py:10-84](), [strix/tools/load_skill/tool.py:10-36](), [tests/test_skill_dir_extension.py:50-62]()

---

## Agent Specialization Rules and Prompt Resolution

The system enforces specialization constraints to prevent generalist LLM drift during complex penetration testing workflows [strix/agents/prompt.py:24-75]().

### Specialization Order and Defaults

The `_resolve_skills` function constructs an ordered, deduplicated list of skills for every agent spawn [strix/agents/prompt.py:24-75]():
1. **Requested Skills** — Any explicitly requested skill names [strix/agents/prompt.py:53-53]().
2. **Scan Modes** — `scan_modes/<scan_mode>` (e.g., `scan_modes/deep`), plus `scan_modes/diff` if diff-scoping is active [strix/agents/prompt.py:54-56]().
3. **Core Tooling** — `tooling/agent_browser` and `tooling/python` [strix/agents/prompt.py:57-58]().
4. **Analysis Closures** — `analysis/counterevidence` and `analysis/severity_calibration` [strix/agents/prompt.py:59-60]().
5. **Orchestration Guidance** — `coordination/root_agent` (injected for root agents only) [strix/agents/prompt.py:61-62]().
6. **Whitebox Extensions** — `coordination/source_aware_whitebox`, `custom/source_aware_sast`, `analysis/source_aware_discovery`, and `analysis/fix_verification` (injected when `is_whitebox=True`) [strix/agents/prompt.py:63-67]().

Title: "PromptResolutionAndSpecialization"

```mermaid
graph TD
    subgraph "Natural Language Space"
        RootAgent["RootAgentOrchestration"]
        WhiteboxAgent["WhiteboxSourceAnalysis"]
        SpecialistAgent["SpecializedSecuritySubagent"]
    end

    subgraph "Code Entity Space"
        Resolve["strix/agents/prompt.py:_resolve_skills()"]
        Render["strix/agents/prompt.py:render_system_prompt()"]
        Template["strix/agents/prompts/system_prompt.jinja"]
    end

    RootAgent --> Resolve
    WhiteboxAgent --> Resolve
    SpecialistAgent --> Resolve
    Resolve --> Render
    Render --> Template
```

Sources: [strix/agents/prompt.py:20-126]()

---

## Data Flow: From Request to System Prompt

Title: "SkillsDataFlow"

```mermaid
sequenceDiagram
    participant AF as "strix/agents (Agent Factory)"
    participant Tool as "strix/tools/load_skill/tool.py (load_skill)"
    participant Mod as "strix/skills/__init__.py (load_skills)"
    participant Prompt as "strix/agents/prompt.py (render_system_prompt)"

    AF->>Prompt: "render_system_prompt(skills=['auth0', 'gcp'], is_root=True)"
    Prompt->>Prompt: "_resolve_skills(...) builds ordered skill list"
    Prompt->>Mod: "load_skills(skills_to_load)"
    
    Tool->>Mod: "load_skills(['sql_injection']) during execution"
    
    Mod->>Mod: "Parse frontmatter & read .md files"
    Mod-->>Prompt: "Returns dict[name, markdown_body]"
    Mod-->>Tool: "Returns dict[name, markdown_body]"
    
    Prompt->>Prompt: "Jinja2 render system_prompt.jinja"
    Prompt-->>AF: "Specialized System Prompt"
```

Sources: [strix/tools/load_skill/tool.py:11-36](), [strix/skills/__init__.py:168-183](), [strix/agents/prompt.py:20-126]()

---

# Page: Multi-Agent Workflow

# Multi-Agent Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strix/core/agents.py](strix/core/agents.py)
- [strix/core/execution.py](strix/core/execution.py)
- [strix/core/hooks.py](strix/core/hooks.py)
- [strix/interface/tui/internal/render/coverage_test.go](strix/interface/tui/internal/render/coverage_test.go)
- [strix/interface/tui/internal/render/threat_model.go](strix/interface/tui/internal/render/threat_model.go)
- [strix/interface/viewer/frontend/src/components/live/tool-renderers/ThreatModelRenderer.tsx](strix/interface/viewer/frontend/src/components/live/tool-renderers/ThreatModelRenderer.tsx)
- [strix/skills/coordination/root_agent.md](strix/skills/coordination/root_agent.md)
- [strix/tools/agents_graph/tools.py](strix/tools/agents_graph/tools.py)
- [strix/tools/threat_model/tools.py](strix/tools/threat_model/tools.py)
- [tests/test_agent_tool_registration.py](tests/test_agent_tool_registration.py)
- [tests/test_budget_pause_policy.py](tests/test_budget_pause_policy.py)
- [tests/test_execution.py](tests/test_execution.py)
- [tests/test_execution_transient_retry.py](tests/test_execution_transient_retry.py)
- [tests/test_hooks.py](tests/test_hooks.py)
- [tests/test_threat_model_tool.py](tests/test_threat_model_tool.py)

</details>



This page provides full technical details on the Graph of Agents architecture in Strix, explaining how root orchestration, child specialists, delegation patterns, coverage ledgers, and threat model sharing are implemented across the codebase.

---

## Purpose and Scope

Strix employs a hierarchical multi-agent execution model where a root orchestrator coordinates specialized child agents to execute concurrent security verification tasks [strix/skills/coordination/root_agent.md:1-16](). This section details the data structures, synchronization primitives, tool hooks, and state ledgers that allow agents to operate independently while maintaining a coherent global view of target coverage and threat models.

Sources: [strix/skills/coordination/root_agent.md:1-16]()

---

## Agent Graph Data Model

Multi-agent state is globally managed by `AgentCoordinator` (`strix.core.agents.AgentCoordinator`), which tracks parent-child topologies, agent statuses, inbox queues, and runtime handles [strix/core/agents.py:56-82]().

### Key Component Registry

| Field / Attribute | Type | Role |
|---|---|---|
| `statuses` | `dict[str, Status]` | Maps agent UUIDs to their current execution state (`running`, `waiting`, `completed`, `stopped`, `crashed`, `failed`, `budget_paused`) [strix/core/agents.py:25-25](), [strix/core/agents.py:60-60]() |
| `parent_of` | `dict[str, str | None]` | Adjacency map linking child `agent_id` to its parent `agent_id` [strix/core/agents.py:61-61]() |
| `names` | `dict[str, str]` | Stores human-readable names assigned to each agent [strix/core/agents.py:62-62]() |
| `runtimes` | `dict[str, AgentRuntime]` | Maps agent IDs to execution primitives including SDK memory sessions, `asyncio.Task`, and wake events [strix/core/agents.py:42-54](), [strix/core/agents.py:69-69]() |
| `_budget_stopped` / `_reserve_stopped` | `bool` | Scan-wide coordination flags managing budget thresholds and root preservation [strix/core/agents.py:75-76]() |

Sources: [strix/core/agents.py:25-82]()

### Persistence and Graph Snapshots

The graph state can be mirrored to disk via `AgentCoordinator` snapshot hooks [strix/core/agents.py:83-84]() to ensure resume capability across CLI session restarts. Scan-wide coordination flags reside directly on `AgentCoordinator` to propagate shutdown signals across the entire tree [strix/core/agents.py:73-77]().

**Diagram: Natural Language Space to Code Entity Space — Agent Coordination Architecture**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Root["RootOrchestrator"]
        Child["ChildSpecialist"]
    end

    subgraph "CodeEntitySpace"
        AC["AgentCoordinator (strix/core/agents.py)"]
        RT["AgentRuntime (strix/core/agents.py)"]
        ToolCreate["create_agent (strix/tools/agents_graph/tools.py)"]
        ToolMsg["send_message_to_agent (strix/tools/agents_graph/tools.py)"]
    end

    Root --> |"delegates via"| ToolCreate
    Child --> |"communicates via"| ToolMsg
    ToolCreate --> AC
    ToolMsg --> AC
    AC --> |"manages"| RT
```

Sources: [strix/core/agents.py:42-82](), [strix/tools/agents_graph/tools.py:1-20]()

---

## Spawning, Delegation, and Root Orchestration

The root agent is instantiated without a `parent_id` [strix/skills/coordination/root_agent.md:6-10](). Its system prompt embeds directives which explicitly forbid it from executing hands-on scanning, fuzzing, or payload generation directly [strix/skills/coordination/root_agent.md:8-10](). Instead, the root agent decomposes targets into discrete tasks and delegates execution to specialized subagents via `create_agent` [strix/skills/coordination/root_agent.md:14-17]().

### `create_agent` Execution Flow

1. **Tool Invocation**: An agent calls `create_agent` specifying a `name`, `task`, and requested `skills` [strix/tools/agents_graph/tools.py:252-258]().
2. **Skill Validation**: The platform validates requested skills against the local skill registry using `validate_requested_skills` [strix/tools/agents_graph/tools.py:19-19]().
3. **Coordinator Registration**: The `AgentCoordinator` registers the new node, updating `parent_of`, `names`, and `statuses` [strix/core/agents.py:56-82]().
4. **Loop Initialization**: Spawning provisions a new SDK memory context and spins up `run_agent_loop` inside an independent `asyncio.Task` [strix/core/agents.py:42-54]().

Sources: [strix/tools/agents_graph/tools.py:1-20](), [strix/core/agents.py:42-82](), [strix/skills/coordination/root_agent.md:8-17]()

---

## Shared Threat Modeling

To prevent multiple agents from deriving conflicting security boundaries, Strix maintains a run-scoped threat model store mirrored to `{state_dir}/threat_models.json` [strix/tools/threat_model/tools.py:1-15]().

### Threat Model Operations

- **Normalization**: Targets (URLs, IPs, git repositories, checkout paths) are normalized into a stable identifier via `_target_identity` [strix/tools/threat_model/tools.py:139-156](), ensuring an agent querying a repository via its clone URL or local path retrieves the exact same document.
- **Initialization**: The first agent to assess a target calls `save_threat_model` to establish the baseline [strix/tools/threat_model/tools.py:19-20](), [strix/skills/coordination/root_agent.md:30-32]().
- **Amendment**: Subagents append findings or boundary corrections using `amend_threat_model`, creating an attributed addendum log rather than overwriting the baseline [strix/tools/threat_model/tools.py:19-20](), [strix/skills/coordination/root_agent.md:36-36]().
- **Retrieval**: Agents consult `get_threat_model` to read the shared baseline and any active amendments [strix/skills/coordination/root_agent.md:30-30]().

**Diagram: Natural Language Space to Code Entity Space — Threat Model Collaboration**

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        ThreatAnalysis["SharedThreatModel"]
        ReconAgent["ReconSpecialist"]
        HunterAgent["VulnerabilityHunter"]
    end

    subgraph "CodeEntitySpace"
        Store["_MODELS (strix/tools/threat_model/tools.py)"]
        GetTool["get_threat_model (strix/tools/threat_model/tools.py)"]
        SaveTool["save_threat_model (strix/tools/threat_model/tools.py)"]
        AmendTool["amend_threat_model (strix/tools/threat_model/tools.py)"]
    end

    ReconAgent --> |"calls"| SaveTool
    SaveTool --> Store
    HunterAgent --> |"calls"| GetTool
    GetTool --> Store
    HunterAgent --> |"calls"| AmendTool
    AmendTool --> Store
```

Sources: [strix/tools/threat_model/tools.py:1-58](), [strix/skills/coordination/root_agent.md:30-37]()

---

## Coverage Ledger

Strix maintains a shared coverage ledger across agents to track validated endpoints, executed fuzzing passes, and pending follow-up items. 

### Coverage Tools and State

Agents interact with the coverage ledger using core tool functions tested in `strix/interface/tui/internal/render/coverage_test.go`:
- `list_coverage`: Inspects current coverage records and identifies items marked as `needs_follow_up`.
- `record_coverage`: Logs newly mapped attack surfaces or executed test vectors.
- `update_coverage`: Modifies existing coverage entries or marks items as resolved.

Before finalizing a scan (`finish_scan`), the root agent is instructed to reconcile all `needs_follow_up` coverage entries, delegating unresolved items or marking them closed via `update_coverage` [strix/skills/coordination/root_agent.md:38-40]().

Sources: [strix/interface/tui/internal/render/coverage_test.go:10-74](), [strix/skills/coordination/root_agent.md:38-40]()

---

## Inter-Agent Communication and Coordination

### Message Passing

Agents exchange targeted communications using `send_message_to_agent`, which appends payloads to the recipient's SDK session and wakes up the target runtime [strix/tools/agents_graph/tools.py:169-194](), [strix/core/agents.py:42-54](). 

### Lifecycle Synchronization Tools

- **`view_agent_graph`**: Serializes the multi-agent hierarchy and status counts via `coordinator.graph_snapshot` [strix/tools/agents_graph/tools.py:118-166]().
- **`wait_for_agents`**: Parks the calling agent in a `waiting` status until a child finishes or an inbox message arrives [strix/core/agents.py:38-38]().
- **`agent_finish`**: Terminates a subagent and submits a structured completion report (including authoritative vulnerability report IDs) to its parent [strix/tools/agents_graph/tools.py:29-74]().
- **`finish_scan`**: The root-only termination tool that verifies all child agents have settled before closing the execution engine [tests/test_execution.py:189-195]().

Sources: [strix/tools/agents_graph/tools.py:29-166](), [strix/core/agents.py:38-54](), [tests/test_execution.py:189-195]()

---

## Budget Constraints and Lifecycle Termination

Execution bounds are enforced globally through `AgentCoordinator` and `ReportUsageHooks` (`strix.core.hooks.ReportUsageHooks`):
- **Budget Exceeded**: When token or cost budgets are exhausted, `ReportUsageHooks` raises `BudgetExceededError`, triggering scan-wide stops [strix/core/hooks.py:53-55](), [tests/test_hooks.py:67-86]().
- **Subagent Reserve**: Subagents receive `SubagentBudgetReservedError` when preempted at the 90% reserve threshold to preserve token quota for the root agent to compile final reports [strix/core/hooks.py:50-59](), [tests/test_hooks.py:114-122]().
- **Budget Pause**: Execution can be temporarily suspended for budget replenishment via `pause_for_budget` and `resume_budget` under `budget_policy="pause"` [strix/core/agents.py:126-174](), [tests/test_budget_pause_policy.py:1-20]().

Sources: [strix/core/hooks.py:36-71](), [strix/core/agents.py:126-174](), [tests/test_hooks.py:50-122](), [tests/test_budget_pause_policy.py:1-20]()

---

# Page: Tool Execution Model

# Tool Execution Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strix/agents/factory.py](strix/agents/factory.py)
- [strix/agents/prompts/system_prompt.jinja](strix/agents/prompts/system_prompt.jinja)
- [strix/config/__init__.py](strix/config/__init__.py)
- [strix/tools/nullish.py](strix/tools/nullish.py)
- [strix/tools/output_store.py](strix/tools/output_store.py)
- [tests/test_agent_factory_shell.py](tests/test_agent_factory_shell.py)
- [tests/test_agent_factory_tool_arguments.py](tests/test_agent_factory_tool_arguments.py)
- [tests/test_notes.py](tests/test_notes.py)
- [tests/test_output_store.py](tests/test_output_store.py)

</details>



## Purpose and Scope
This document covers the technical implementation of how Strix registers, argument-coerces, bounds, spills oversized outputs to the workspace, and formats exceptions returned to the model context.

Sources: [strix/agents/factory.py:1-161](), [strix/tools/output_store.py:1-166]()

---

## Tool Registration and Routing

Tools are registered and decorated during agent construction inside `build_strix_agent()` [strix/agents/factory.py:1-161](). Before an invoked tool result enters agent history or is returned to the model loop, it passes through capability wrappers and middleware like `_with_bounded_result()` and `_with_coerced_arguments()` [strix/agents/factory.py:149-160]().

**Natural Language Space to Code Entity Space: Execution Routing & Tool Registration**

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Agent["AgentTurnOrLLMModel"]
    end

    subgraph "CodeEntitySpace"
        AgentFactory["build_strix_agent()<br/>strix/agents/factory.py"]
        Bounded["_with_bounded_result()<br/>strix/agents/factory.py"]
        Coerced["_with_coerced_arguments()<br/>strix/agents/factory.py"]
        OutputStore["bound_and_store()<br/>strix/tools/output_store.py:143-167"]
        
        subgraph "ToolCatalogs"
            Reporting["ReportingTools<br/>strix/tools/reporting/tool.py"]
            Notes["NotesTools<br/>strix/tools/notes/tools.py"]
            Shell["ShellCapability<br/>exec_command"]
        end

        AgentFactory -->|"wraps"| Bounded
        Bounded -->|"wraps"| Coerced
        Coerced -->|"invokes"| Reporting
        Coerced -->|"invokes"| Notes
        Coerced -->|"invokes"| Shell
    end

    Agent -->|"GeneratesToolCall"| Coerced
    Reporting -->|"ResultString"| OutputStore
    Notes -->|"ResultString"| OutputStore
    Shell -->|"ResultString"| OutputStore
```

Sources: [strix/agents/factory.py:1-161]()

---

## Argument Coercion and Nullish Handling

When LLMs generate arguments for tools, they frequently provide structured containers as encoded JSON strings, or send nullish stand-ins (`"null"`, `"none"`, `"nil"`, `"undefined"`) for optional filter arguments. Strix normalizes these payloads via `_coerce_argument()`, `_decode_structured()`, and `is_nullish()` [strix/tools/nullish.py:11-23](), [strix/agents/factory.py:199-216]().

### Coercion Logic
- **Array/Object Decoding**: If a schema specifies an `array` or `object` parameter, string values are parsed via `json.loads` in `_decode_structured()` [strix/agents/factory.py:199-211](). If an empty string is provided, it defaults to `[]` or `{}`.
- **String Encoding**: Structured inputs passed where a string is expected are re-serialized to JSON strings [tests/test_agent_factory_tool_arguments.py:49-52]().
- **Nullish Normalization**: Values matching `NULLISH_STRINGS` on nullable parameters are normalized to `None` using `clean_optional()` [strix/tools/nullish.py:11-23](), [tests/test_agent_factory_tool_arguments.py:160-168]().

**Natural Language Space to Code Entity Space: Argument Coercion Flow**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ModelInput["LLMToolArguments<br/>JSONOrStringVariants"]
    end

    subgraph "CodeEntitySpace"
        CoerceFunc["_with_coerced_arguments()<br/>strix/agents/factory.py"]
        CheckNull["is_nullish()<br/>strix/tools/nullish.py:14-16"]
        CleanOpt["clean_optional()<br/>strix/tools/nullish.py:19-23"]
        ToolInvoke["ToolExecution"]

        ModelInput --> CoerceFunc
        CoerceFunc --> CheckNull
        CheckNull -->|"NullishString"| CleanOpt
        CleanOpt --> SetNone["ReturnNone"]
        CheckNull -->|"ValidValue"| DecodeStruct["_decode_structured()<br/>strix/agents/factory.py:199-211"]
        DecodeStruct --> ToolInvoke
    end
```

Sources: [strix/tools/nullish.py:11-23](), [strix/agents/factory.py:199-216](), [tests/test_agent_factory_tool_arguments.py:1-195]()

---

## Output Bounding and Workspace Spilling

To prevent context exhaustion from large command outputs or file reads, Strix bounds tool results using `output_store` [strix/tools/output_store.py:1-166]().

### Bounding and Spill Process
1. **Limit Check**: Runtime limits fetch `tool_output_max_lines` and `tool_output_max_bytes` from `ContextSettings` [strix/config/__init__.py:1-41](), [tests/test_agent_factory_shell.py:40-41]().
2. **Head/Tail Slicing**: `_head_tail()` computes whether the text exceeds line or byte limits, retaining prefix and suffix lines while calculating dropped counts [strix/tools/output_store.py:76-125]().
3. **Workspace Spill**: If a spill writer is configured via `configure_spill_writer()`, the full output is written to `/workspace/.tool-output/<id>.txt`. The agent receives a head-and-tail preview combined with a workspace spill notice indicating the sandbox file path [strix/tools/output_store.py:28-166](), [tests/test_output_store.py:88-109]().

Sources: [strix/tools/output_store.py:1-166](), [tests/test_output_store.py:1-156]()

---

## Error Return and Exception Handling

When tool execution raises an exception, Strix catches the error and formats it into a bounded text result using `_format_tool_error()` [strix/agents/factory.py:143-147](). This ensures that unhandled stack traces or oversized error logs do not overflow the model context window.

Sources: [strix/agents/factory.py:143-147]()

---

# Page: Scan Modes and Reasoning Effort

# Scan Modes and Reasoning Effort

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strix/config/models.py](strix/config/models.py)
- [strix/config/settings.py](strix/config/settings.py)
- [strix/core/inputs.py](strix/core/inputs.py)
- [strix/report/dedupe.py](strix/report/dedupe.py)
- [strix/skills/coordination/source_aware_whitebox.md](strix/skills/coordination/source_aware_whitebox.md)
- [strix/skills/scan_modes/deep.md](strix/skills/scan_modes/deep.md)
- [strix/skills/scan_modes/quick.md](strix/skills/scan_modes/quick.md)
- [strix/skills/scan_modes/standard.md](strix/skills/scan_modes/standard.md)
- [tests/test_inputs.py](tests/test_inputs.py)
- [tests/test_models.py](tests/test_models.py)
- [tests/test_runner_rate_limit.py](tests/test_runner_rate_limit.py)
- [tests/test_unknown_tool_recovery.py](tests/test_unknown_tool_recovery.py)

</details>



## Purpose and Scope

This page details the implementation of scan modes (`quick`, `standard`, `deep`) and reasoning-effort configurations in Strix. It covers how scan mode skill packs steer agent testing methodology, how black-box versus white-box behavior is enforced, and how `reasoning_effort` settings influence model behavior, computational depth, and token consumption through settings classes and provider routing layers.

Sources: `[strix/skills/scan_modes/quick.md:1-8]()`, `[strix/skills/scan_modes/standard.md:1-8]()`, `[strix/skills/scan_modes/deep.md:1-8]()`, `[strix/config/models.py:85-112]()`

---

## Scan Modes and Skill Packs

Strix supports three distinct scan modes that dictate breadth, depth, and structural methodology during security assessments. These modes are packaged as markdown skill packs located under `strix/skills/scan_modes/` and are dynamically loaded into agent contexts at runtime.

| Scan Mode | Description / Focus | Primary Reference File |
| :--- | :--- | :--- |
| `quick` | Time-boxed rapid assessment targeting high-impact vulnerabilities | `[strix/skills/scan_modes/quick.md:1-8]()` |
| `standard` | Balanced security assessment with systematic methodology | `[strix/skills/scan_modes/standard.md:1-8]()` |
| `deep` | Exhaustive security assessment with maximum coverage and vulnerability chaining | `[strix/skills/scan_modes/deep.md:1-8]()` |

Sources: `[strix/skills/scan_modes/quick.md:1-8]()`, `[strix/skills/scan_modes/standard.md:1-8]()`, `[strix/skills/scan_modes/deep.md:1-8]()`

### Behavioral Directives Across Modes

Scan modes alter agent planning via explicit methodology instructions:
- **Quick Mode**: Focuses on recent changes (`git diff`), fast static triage (`semgrep`, `gitleaks`, `trufflehog`, `trivy fs`), and high-impact target vectors such as authentication bypass, IDOR, RCE, SQLi, SSRF, and exposed secrets `[strix/skills/scan_modes/quick.md:16-41]()`.
- **Standard Mode**: Implements structured reconnaissance, module and route mapping, dependency vulnerability analysis, business logic analysis, and systematic input/access control validation `[strix/skills/scan_modes/standard.md:14-73]()`.
- **Deep Mode**: Mandates exhaustive reconnaissance, structural AST mapping (`ast-grep`/`sg`, Tree-sitter), comprehensive business logic storyboarding, deep input validation across all parameters, multi-step vulnerability chaining, and persistent testing `[strix/skills/scan_modes/deep.md:14-138]()`.

Sources: `[strix/skills/scan_modes/quick.md:16-41]()`, `[strix/skills/scan_modes/standard.md:14-73]()`, `[strix/skills/scan_modes/deep.md:14-138]()`

---

## Black-Box vs White-Box Behavior

Strix dynamically adjusts its operational behavior based on whether repository source code is available (white-box) or only external network interfaces/endpoints are accessible (black-box):

- **White-Box Behavior**: Agents invoke source-aware static triage tools (`semgrep`, `ast-grep` / `sg`, `tree-sitter`, `gitleaks`, `trufflehog`, `trivy fs`) to map code structures, identify insecure sinks, trace handlers from HTTP endpoints to database queries, and direct dynamic validation `[strix/skills/coordination/source_aware_whitebox.md:6-36]()`.
- **Black-Box Behavior**: Agents rely on external reconnaissance, endpoint crawling, port scanning, content discovery, proxy traffic capture via Caido, and API parameter enumeration without local repository access `[strix/skills/scan_modes/quick.md:26-30]()`, `[strix/skills/scan_modes/standard.md:28-34]()`, `[strix/skills/scan_modes/deep.md:36-46]()`.

Sources: `[strix/skills/scan_modes/quick.md:26-30]`, `[strix/skills/scan_modes/standard.md:28-34]`, `[strix/skills/scan_modes/deep.md:36-46]`, `[strix/skills/coordination/source_aware_whitebox.md:6-36]`

---

## Reasoning-Effort Settings and Model Effects

Reasoning effort controls the internal thinking depth and compute budget allocated by reasoning-capable models before emitting responses.

### Configuration Parameters

Reasoning configuration is handled via `LlmSettings` and `_CodexResponsesModel` `[strix/config/models.py:85-112]()`:
- `STRIX_REASONING_EFFORT`: Global reasoning effort setting `[strix/config/settings.py:58-58]()`.
- Valid effort levels (`ReasoningEffort`): `"none"`, `"minimal"`, `"low"`, `"medium"`, `"high"`, `"xhigh"`, `"max"` `[strix/config/settings.py:11-11]()`.
- In `_CodexResponsesModel._codex_settings` `[strix/config/models.py:98-111]()`, effort levels are clamped and mapped to backend-accepted parameters (`"minimal"` maps to `"low"`, `"xhigh"` and `"max"` map to `"high"`).

Sources: `[strix/config/models.py:85-112]()`, `[strix/config/settings.py:11-11]`, `[strix/config/settings.py:58-58]()`, `[tests/test_models.py:147-157]()`

---

## Technical Implementation and Data Flow

### Reasoning Effort Resolution

Configuration values flow from environment variables into settings where `_CodexResponsesModel` `[strix/config/models.py:85-112]()` translates the effort string into provider parameters.

Diagram: Reasoning Configuration and Model Settings Flow

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Effort["Environment Variable: STRIX_REASONING_EFFORT"]
        NL_Mode["CLI Argument: --scan-mode"]
    end

    subgraph "CodeEntitySpace"
        LlmSettings["LlmSettings (strix/config/settings.py:29)"]
        ReasoningType["ReasoningEffort (strix/config/settings.py:11)"]
        CodexModel["_CodexResponsesModel (strix/config/models.py:85)"]
        CodexSettings["_codex_settings (strix/config/models.py:98)"]
    end

    NL_Effort -->|"Parses into"| LlmSettings
    NL_Mode -->|"Selects skill pack"| CodexModel
    LlmSettings -->|"Supplies ReasoningEffort"| ReasoningType
    ReasoningType -->|"Passed to"| CodexModel
    CodexModel -->|"Executes"| CodexSettings

    style NL_Effort stroke-dasharray: 5 5
    style NL_Mode stroke-dasharray: 5 5
```

Sources: `[strix/config/models.py:85-112]()`, `[strix/config/settings.py:11-58]()`

### Methodology and Triage Execution Flow

During execution, selected scan mode skill packs instruct agents on which static triage and dynamic validation tools to invoke.

Diagram: Scan Mode Skill Packs to Execution Engine Data Flow

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL_SkillDesc["Skill Descriptions in Markdown (strix/skills/scan_modes/)"]
    end

    subgraph "CodeEntitySpace"
        QuickSkill["quick.md (strix/skills/scan_modes/quick.md)"]
        StandardSkill["standard.md (strix/skills/scan_modes/standard.md)"]
        DeepSkill["deep.md (strix/skills/scan_modes/deep.md)"]
        InputsBuilder["build_root_task (strix/core/inputs.py:108)"]
        ModelSettings["make_model_settings (strix/core/inputs.py:16)"]
    end

    NL_SkillDesc -->|"Loaded by"| QuickSkill
    NL_SkillDesc -->|"Loaded by"| StandardSkill
    NL_SkillDesc -->|"Loaded by"| DeepSkill
    QuickSkill -->|"Steers execution"| InputsBuilder
    StandardSkill -->|"Steers execution"| InputsBuilder
    DeepSkill -->|"Steers execution"| InputsBuilder
    InputsBuilder -->|"Parameters"| ModelSettings

    style NL_SkillDesc stroke-dasharray: 5 5
```

Sources: `[strix/skills/scan_modes/deep.md:16-35]()`, `[strix/skills/scan_modes/quick.md:1-8]()`, `[strix/skills/scan_modes/standard.md:1-8]()`, `[strix/core/inputs.py:108-146]()`

---

## Impact on Resource Management

Scan modes and reasoning effort directly affect context window utilization and execution budgets:
- **Context Compaction**: Deep scans generate large transcripts, requiring structured history truncation and compact buffer management via `ContextSettings` `[strix/config/settings.py:120-138]()`.
- **Tool Output Bounding**: Scanner outputs (such as `semgrep`, `trivy`, or AST queries) are bounded to prevent context flooding (`tool_output_max_tokens`, `tool_output_max_lines`) `[strix/config/settings.py:131-137]()`.
- **Dedicated Models**: Offloading specialized subtasks preserves main-model reasoning and token budgets during comprehensive deep scans.

Sources: `[strix/config/models.py:85-169]()`, `[strix/config/settings.py:120-138]()`, `[strix/skills/scan_modes/deep.md:1-155]()`

---

# Page: Agent System

# Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strix/agents/factory.py](strix/agents/factory.py)
- [strix/agents/prompts/system_prompt.jinja](strix/agents/prompts/system_prompt.jinja)
- [strix/core/agents.py](strix/core/agents.py)
- [strix/core/execution.py](strix/core/execution.py)
- [strix/core/hooks.py](strix/core/hooks.py)
- [strix/tools/agents_graph/tools.py](strix/tools/agents_graph/tools.py)
- [tests/test_agent_tool_registration.py](tests/test_agent_tool_registration.py)
- [tests/test_budget_pause_policy.py](tests/test_budget_pause_policy.py)
- [tests/test_execution.py](tests/test_execution.py)
- [tests/test_execution_transient_retry.py](tests/test_execution_transient_retry.py)
- [tests/test_hooks.py](tests/test_hooks.py)

</details>



The Agent System is the core intelligence layer of Strix, implementing an autonomous, LLM-driven architecture for security testing. This page provides a high-level overview of agent construction, execution loops, graph coordination, inter-agent communication, and run orchestration. 

For deeper technical details, see the child pages:
- [Agent Factory and System Prompts](#4.1) — Construction via `build_strix_agent`, tool assembly, and system prompts.
- [Execution Engine and Agent Loop](#4.2) — The `run_agent_loop` execution model, error handling, and compaction.
- [Agent Coordinator and Graph State](#4.3) — Graph topology, statuses, snapshots, and budget pausing via `AgentCoordinator`.
- [Inter-Agent Communication](#4.4) — Messaging tools, mailboxes, and asynchronous wake events.
- [Scan Runner and Run Lifecycle](#4.5) — Orchestration via `run_strix_scan`, sandbox provisioning, and run resumption.

---

## 4.1 Agent Factory and System Prompts

Agents are instantiated dynamically via `build_strix_agent` [strix/agents/factory.py:1](), which configures their base and specialized toolsets, argument coercion wrappers [strix/agents/factory.py:213](), result bounding [strix/agents/factory.py:142](), and system prompts rendered from `strix/agents/prompts/system_prompt.jinja` [strix/agents/prompts/system_prompt.jinja:1](). The prompt template enforces strict behavioral directives depending on whether the agent is the root orchestrator or a specialized subagent [strix/agents/prompts/system_prompt.jinja:3-10]().

Diagram: Agent Construction & Factory Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        AgentFactory["Agent Factory"]
        PromptRendering["System Prompt Template"]
        ToolAssembly["Tool Assembly & Bounding"]
    end

    subgraph "Code Entity Space"
        BuildAgent["strix.agents.factory.py:build_strix_agent"]
        RenderPrompt["strix.agents.prompt.py:render_system_prompt"]
        TemplateFile["strix/agents/prompts/system_prompt.jinja"]
        BoundTool["strix.agents.factory.py:_with_bounded_result"]
    end

    AgentFactory --> BuildAgent
    PromptRendering --> RenderPrompt
    RenderPrompt --> TemplateFile
    ToolAssembly --> BoundTool
```
Sources: [strix/agents/factory.py:1-161](), [strix/agents/prompts/system_prompt.jinja:1-60]()

For full details, see [Agent Factory and System Prompts](#4.1).

---

## 4.2 Execution Engine and Agent Loop

The execution engine runs inside `run_agent_loop` [strix/core/execution.py:1](), driving each agent through iterative turns against LLM providers. It manages transient model error retries [strix/core/execution.py:178](), tool-call recoveries, turn guards, automatic context compaction on overflow [strix/core/execution.py:41](), and parking/status settlement.

For full details, see [Execution Engine and Agent Loop](#4.2).

Sources: [strix/core/execution.py:1-43](), [strix/core/execution.py:178-195]()

---

## 4.3 Agent Coordinator and Graph State

The `AgentCoordinator` [strix/core/agents.py:56]() manages global multi-agent graph state, including parent-child topologies, agent statuses (`running`, `waiting`, `completed`, `stopped`, `crashed`, `failed`, `budget_paused`) [strix/core/agents.py:25](), wait kinds (`user`, `agents`, `stalled`) [strix/core/agents.py:38](), persistence snapshots, and budget enforcement pauses [strix/core/agents.py:126]().

Diagram: Coordinator & Graph State Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        Coordinator["Agent Coordinator"]
        StateTracking["Graph Topology & Statuses"]
        BudgetHandling["Budget Pausing & Stops"]
    end

    subgraph "Code Entity Space"
        CoordClass["strix.core.agents.AgentCoordinator"]
        StatusType["strix.core.agents.Status"]
        WaitKindType["strix.core.agents.WaitKind"]
        PauseMethod["strix.core.agents.AgentCoordinator.pause_for_budget"]
    end

    Coordinator --> CoordClass
    StateTracking --> StatusType
    StateTracking --> WaitKindType
    BudgetHandling --> PauseMethod
```
Sources: [strix/core/agents.py:25-70](), [strix/core/agents.py:126-155]()

For full details, see [Agent Coordinator and Graph State](#4.3).

---

## 4.4 Inter-Agent Communication

Agents coordinate via graph tools in `strix.tools.agents_graph.tools` [strix/tools/agents_graph/tools.py:1]() such as `create_agent`, `send_message_to_agent`, `wait_for_agents`, `agent_finish`, and `stop_agent`. Messages populate agent mailboxes, triggering wake events and immediate interruptions when necessary.

For full details, see [Inter-Agent Communication](#4.4).

Sources: [strix/tools/agents_graph/tools.py:1-194]()

---

## 4.5 Scan Runner and Run Lifecycle

The overall scan is orchestrated by `run_strix_scan`, which sets up run directories, provisions sandbox containers, attaches MCP servers, composes opening prompts, handles resumption from `agents.json`, and manages graceful teardown and error handling.

For full details, see [Scan Runner and Run Lifecycle](#4.5).

Sources: [strix/agents/factory.py:1-80]()

---

# Page: Agent Factory and System Prompts

# Agent Factory and System Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strix/agents/factory.py](strix/agents/factory.py)
- [strix/agents/prompt.py](strix/agents/prompt.py)
- [strix/agents/prompts/system_prompt.jinja](strix/agents/prompts/system_prompt.jinja)
- [strix/skills/__init__.py](strix/skills/__init__.py)
- [strix/tools/load_skill/tool.py](strix/tools/load_skill/tool.py)
- [tests/test_skill_dir_extension.py](tests/test_skill_dir_extension.py)

</details>



This page covers the construction and prompt configuration of Strix agents. It details `build_strix_agent` in `strix/agents/factory.py`, base and extra tool assembly, argument coercion and result bounding decorators, and the `system_prompt.jinja` template rendering pipeline (`strix/agents/prompt.py`), including root versus subagent behavioral directives.

Sources: [strix/agents/factory.py:1-790](), [strix/agents/prompts/system_prompt.jinja:1-69]()

---

## Agent Factory and Tool Assembly

Strix agents are constructed via factory functions that provision a `SandboxAgent` with a pre-registered catalog of tools, capability wrappers, and lifecycle hooks [strix/agents/factory.py:1-14](). 

### Tool Assembly and Decorators
Before tools are passed to the agent runtime, they undergo preprocessing to enforce size limits and type safety:
*   **Result Bounding (`_with_bounded_result`)**: Wraps function tools to automatically cap output size using `_bound_result`, preventing context window flooding from verbose CLI tools or large file reads [strix/agents/factory.py:149-160]().
*   **Argument Coercion (`_coerce_argument`)**: Normalizes parameters provided by the LLM, correcting mismatched types (e.g., parsing JSON strings into arrays or dictionaries) to prevent validation failures [strix/agents/factory.py:213-218]().
*   **Tool Catalog**: Assembles core security capabilities including notes (`strix/tools/notes/tools.py`), todos (`strix/tools/todo/tools.py`), coverage tracking (`strix/tools/coverage/tools.py`), threat modeling (`strix/tools/threat_model/tools.py`), reporting (`strix/tools/reporting/tool.py`), agent graph coordination (`strix/tools/agents_graph/tools.py`), and MCP integration (`strix/tools/mcp`) [strix/agents/factory.py:21-78]().

Title: "Tool Assembly and Wrapping Pipeline"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        ToolInvoke["LLM_Tool_Call"]
    end

    subgraph "CodeEntitySpace"
        BaseTool["FunctionTool_or_CustomTool"]
        Coerce["_coerce_argument"]
        Bound["_with_bounded_result"]
        Store["bound_and_store"]
        Invoke["SandboxAgent_on_invoke_tool"]
    end

    ToolInvoke --> Coerce
    Coerce --> BaseTool
    BaseTool --> Bound
    Bound --> Store
    Store --> Invoke
```
Sources: [strix/agents/factory.py:1-160](), [strix/agents/factory.py:213-218]()

---

## System Prompt Architecture and Jinja Rendering

Strix agents are controlled by a comprehensive system prompt defined in `strix/agents/prompts/system_prompt.jinja`. This template combines static behavioral rules with dynamic content such as specialized skills, available tools, and environment context, rendered via `render_system_prompt()` [strix/agents/prompt.py:78-150]().

### Template Structure and Data Flow

Title: "Prompt Directives to Code Execution"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Core["core_capabilities"]
        Comm["communication_rules"]
        Exec["execution_guidelines"]
        RootDir["root_agent_directive"]
    end
    
    subgraph "CodeEntitySpace"
        Render["render_system_prompt"]
        Resolve["_resolve_skills"]
        LoadSkill["load_skills"]
        Env["Environment_render"]
    end

    Render --> Resolve
    Resolve --> LoadSkill
    LoadSkill --> Env
    RootDir --> Env
    Core --> Env
    Comm --> Env
    Exec --> Env
```
Sources: [strix/agents/prompts/system_prompt.jinja:1-69](), [strix/agents/prompt.py:24-125]()

### Section Purposes

| Section | Purpose | Code Pointers |
|---------|---------|---|
| `root_agent_directive` | Restricts the Root Agent to orchestration and delegation, forbidding hands-on testing. | [strix/agents/prompts/system_prompt.jinja:4-10]() |
| `core_capabilities` | Defines the agent's role identity as an advanced AI application security validation agent. | [strix/agents/prompts/system_prompt.jinja:13-18]() |
| `communication_rules` | Constrains output formatting, inter-agent messaging, and tool-call requirements. | [strix/agents/prompts/system_prompt.jinja:20-58]() |
| `execution_guidelines` | Defines authorization, system-verified scope, and testing mandates. | [strix/agents/prompts/system_prompt.jinja:60-69]() |

Sources: [strix/agents/prompts/system_prompt.jinja:1-69]()

---

## Root vs. Subagent Directives

The system prompt template uses Jinja conditional evaluation (`{% if is_root %}`) to branch behavior between the root orchestration agent and child specialists [strix/agents/prompts/system_prompt.jinja:3-11]().

*   **Root Agent (`is_root=True`)**: 
    *   Instructed that its job is **orchestration, not hands-on testing** [strix/agents/prompts/system_prompt.jinja:5]()
    *   Forbidden from running scanners, crawlers, fuzzers, or payload spraying directly; must delegate via `create_agent` [strix/agents/prompts/system_prompt.jinja:6]()
    *   Treats general methodology instructions in the prompt as delegation requirements rather than direct tasks [strix/agents/prompts/system_prompt.jinja:7]()
    *   Focuses turns on decomposition, monitoring subagents, tracking coverage, and aggregating final reports [strix/agents/prompts/system_prompt.jinja:9]()
*   **Subagents (`is_root=False`)**:
    *   Executes the hands-on recon, mapping, scanning, and payload validation tasks described throughout the prompt [strix/agents/prompts/system_prompt.jinja:7]()
    *   Reports findings back via `agent_finish` [strix/tools/agents_graph/tools.py:1-30]()

Sources: [strix/agents/prompts/system_prompt.jinja:3-11](), [strix/agents/prompt.py:78-125]()

---

## Dynamic Skill Integration

The prompt renderer incorporates modular knowledge packs (`skills`) managed by `strix/skills` [strix/agents/prompt.py:24-75]().

### Skill Resolution Logic (`_resolve_skills`)
1.  **Requested Skills**: Appends caller-requested skills in order [strix/agents/prompt.py:53]().
2.  **Scan Mode**: Injects `scan_modes/<mode>` (e.g., deep, standard, quick) plus `scan_modes/diff` if scoped to a change set [strix/agents/prompt.py:54-56]().
3.  **Core Tooling**: Injects `tooling/agent_browser` and `tooling/python` [strix/agents/prompt.py:57-58]().
4.  **Analysis Rubrics**: Injects `analysis/counterevidence` and `analysis/severity_calibration` [strix/agents/prompt.py:59-60]().
5.  **Role/Mode Overlays**: Adds `coordination/root_agent` when `is_root=True`, and source-aware/fix-verification skills when `is_whitebox=True` [strix/agents/prompt.py:61-68]().

Sources: [strix/agents/prompt.py:24-75](), [strix/skills/__init__.py:1-65]()

---

## Lifecycle Hooks and Behavioral Rules

The system prompt enforces strict operational constraints depending on whether the run is interactive or autonomous [strix/agents/prompts/system_prompt.jinja:33-58]().

*   **Interactive Behavior**: Turns end only via explicit lifecycle calls. To yield to a user, the agent must call `wait_for_user` [strix/agents/prompts/system_prompt.jinja:36-38](). Plain text alone does not stop execution [strix/agents/prompts/system_prompt.jinja:37]().
*   **Autonomous Behavior**: Agents work without seeking user confirmation [strix/agents/prompts/system_prompt.jinja:50-52](). Text-only turns trigger system retry nudges; agents must act exclusively through tools [strix/agents/prompts/system_prompt.jinja:56-57]().
*   **Termination Tools**: Subagents must terminate via `agent_finish`, while root agents complete via `finish_scan` [strix/agents/prompts/system_prompt.jinja:40](), [strix/agents/prompts/system_prompt.jinja:57]().

Sources: [strix/agents/prompts/system_prompt.jinja:33-58](), [strix/skills/__init__.py:1-183]()

---

# Page: Execution Engine and Agent Loop

# Execution Engine and Agent Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strix/core/agents.py](strix/core/agents.py)
- [strix/core/execution.py](strix/core/execution.py)
- [strix/core/hooks.py](strix/core/hooks.py)
- [strix/core/sessions.py](strix/core/sessions.py)
- [strix/tools/agents_graph/tools.py](strix/tools/agents_graph/tools.py)
- [tests/test_agent_tool_registration.py](tests/test_agent_tool_registration.py)
- [tests/test_budget_pause_policy.py](tests/test_budget_pause_policy.py)
- [tests/test_execution.py](tests/test_execution.py)
- [tests/test_execution_transient_retry.py](tests/test_execution_transient_retry.py)
- [tests/test_hooks.py](tests/test_hooks.py)
- [tests/test_session_fd.py](tests/test_session_fd.py)

</details>



This page details the implementation of Strix's execution engine centered around `run_agent_loop` [strix/core/execution.py:1](). It covers runtime polling, turn guards, tool-call recovery, transient error retries, context window compaction on overflow, and agent parking and status settlement managed via `AgentCoordinator` [strix/core/agents.py:56-82]() and SDK execution infrastructure.

---

## 1. Engine Initialization and Runtime Attachment

The execution engine drives individual agents through structured reasoning cycles. Each agent execution starts by binding a session and registering its execution hooks.

### Initialization Workflow
- **Runtime Attachment**: `run_agent_loop` registers the SDK session, interrupt handlers, and resumable flag via `coordinator.attach_runtime` [strix/core/agents.py:42-54]().
- **Initial Input Seeding**: Commits the opening task or identity payload into the SQLite-backed session upfront via `seed_initial_input` so it survives initial turn failures [strix/core/sessions.py:48-57]().
- **Budget Validation**: Before executing any generation turns, the loop verifies that scan budgets are not exceeded using the registered `ReportUsageHooks` [strix/core/hooks.py:152-186]().

### Natural Language to Code Entity Mapping
This diagram bridges the conceptual agent startup and runtime attachment to the concrete functions and classes handling them in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NC1["Agent Initialization"] --> NC2["Session Seeding & Budget Check"]
        NC2 --> NC3["Runtime Execution Attachment"]
    end

    subgraph "Code Entity Space"
        CC1["strix.core.execution.run_agent_loop()"] --> CC2["strix.core.sessions.seed_initial_input()"]
        CC1 --> CC3["strix.core.agents.AgentCoordinator.attach_runtime()"]
        CC3 --> CC4["strix.core.agents.AgentRuntime"]
    end

    NC1 -.-> CC1
    NC2 -.-> CC2
    NC3 -.-> CC3
```
Sources: [strix/core/execution.py:1](), [strix/core/agents.py:41-82](), [strix/core/sessions.py:43-57]()

---

## 2. Polling, Turn Guards, and Wait Collapsing

When agents coordinate via tools like `wait_for_agents`, multiple poll or wait requests can be queued within a single model response. Without guards, an orchestrator queueing multiple waits would block sequentially.

### Turn Guard Mechanisms
- **Turn Markers**: Hooks track the model turn counter and usage flags at the start of every inference loop [strix/core/hooks.py:24-34]().
- **Collapsing Repeated Waits**: Tools inspect the current turn counter. Only the first wait call in a given turn performs an actual blocking wait (`timeout`); subsequent calls within the same turn immediately return an `"already_waited"` outcome.
- **Wake Events**: The `AgentRuntime` utilizes an `asyncio.Event` (`wake`) to unblock waiting loops immediately when messages arrive or budget flags change [strix/core/agents.py:41-54]().

```mermaid
sequenceDiagram
    participant Agent as "Agent Model"
    participant Tool as "wait_for_agents"
    participant Runtime as "AgentCoordinator"

    Agent->>Tool: "Call wait_for_agents (1st time)"
    Tool->>Runtime: "Check if turned already"
    Runtime-->>Tool: "Park for timeout / message"
    Agent->>Tool: "Call wait_for_agents (2nd time in same turn)"
    Tool->>Runtime: "Turn marker matches current"
    Tool-->>Agent: "Return 'already_waited' instantly"
```
Sources: [strix/core/agents.py:41-69](), [strix/core/execution.py:1]()

---

## 3. Transient Error Retries and Tool-Call Recovery

During execution, models and transport layers can experience intermittent network failures, rate limiting, or tool invocation malformations.

### Transient Error Handling
- **Error Classification**: `_is_transient_model_error` identifies retryable exceptions, including `APITimeoutError`, `APIConnectionError`, standard network errors (`TimeoutError`, `ConnectionError`, `OSError`), and HTTP status codes >= 400 (excluding 401, 402, 403, 404) [strix/core/execution.py:178-189](). Content guardrail violations are explicitly excluded via `codex.is_content_guardrail_error` [strix/core/execution.py:179-180]().
- **Exponential Backoff**: Transient errors trigger retries up to `_MAX_TRANSIENT_MODEL_RETRIES` (5 attempts) with exponential backoff base delays (`_TRANSIENT_MODEL_RETRY_BASE_DELAY_S` = 2.0s, capped at 90.0s) [strix/core/execution.py:162-194]().
- **History Salvage**: If a stream or run cycle crashes unexpectedly, `_salvage_stream_to_session` persists partial history so that revived or retried loops do not lose context [strix/core/execution.py:196-205]().

### Image Rejection Recovery
- When tool outputs contain screenshots or images rejected by the provider, `_with_image_scrub` and `scrub_images_from_items` replace image blocks with placeholder text [strix/core/execution.py:143-159](). If necessary, `strip_all_images_from_session` strips all image payloads [strix/core/sessions.py:159-174]().

Sources: [strix/core/execution.py:143-205](), [strix/core/sessions.py:159-174]()

---

## 4. Context Compaction and Overflow Management

As conversation lengths and tool outputs grow, agents risk hitting context window limits.

### Compaction Flow
- **Overflow Detection**: `is_context_overflow` monitors token usage and model response errors to detect context window exhaustion [strix/core/execution.py:41]().
- **Compaction Routine**: `_compact_session` invokes `maybe_compact` alongside agent instructions and tool descriptions to summarize older dialogue turns while preserving critical state [strix/core/execution.py:125-137]().
- **Image Budget Enforcement**: `enforce_image_budget` elides older inline screenshots beyond a configured threshold to maintain token efficiency [strix/core/sessions.py:177-192]().

### Natural Language to Code Entity Mapping (Compaction)
```mermaid
graph TD
    subgraph "Natural Language Space"
        N1["Context Window Overflow"] --> N2["Summarize Old Turns"]
        N2 --> N3["Image Budget Reduction"]
    end

    subgraph "Code Entity Space"
        C1["strix.llm.compaction.is_context_overflow()"] --> C2["strix.core.execution._compact_session()"]
        C2 --> C3["strix.core.sessions.replace_session_items()"]
        C3 --> C4["strix.core.sessions.enforce_image_budget()"]
    end

    N1 -.-> C1
    N2 -.-> C2
    N3 -.-> C4
```
Sources: [strix/core/execution.py:41](), [strix/core/execution.py:125-137](), [strix/core/sessions.py:177-192]()

---

## 5. Parking, Status Settlement, and Termination

When an agent finishes executing, errors out, or exhausts its turn budget, it transitions through settlement phases.

### Status Settlement
- **Terminal States**: Agents settle into terminal statuses defined by `TERMINAL_STATUSES` (`completed`, `stopped`, `crashed`, `failed`) [strix/core/agents.py:29]() and active statuses (`running`, `waiting`, `budget_paused`) [strix/core/agents.py:33]().
- **Interactive Parking**: In interactive or pause modes, agents park rather than exiting immediately, awaiting potential user messages or budget extensions via `AgentCoordinator.park_for_budget` or `AgentCoordinator.pause_for_budget` [strix/core/agents.py:126-144]().
- **Budget Policies**: Supports policies (`stop` vs `pause`) governed by `ReportUsageHooks` which trigger `BudgetExceededError` or park agents when cost thresholds are met [strix/core/hooks.py:26-71]().

Sources: [strix/core/agents.py:25-174](), [strix/core/hooks.py:26-186]()

---

# Page: Agent Coordinator and Graph State

# Agent Coordinator and Graph State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strix/core/agents.py](strix/core/agents.py)
- [strix/core/execution.py](strix/core/execution.py)
- [strix/core/hooks.py](strix/core/hooks.py)
- [strix/tools/agents_graph/tools.py](strix/tools/agents_graph/tools.py)
- [tests/test_agent_graph_coordination.py](tests/test_agent_graph_coordination.py)
- [tests/test_agent_tool_registration.py](tests/test_agent_tool_registration.py)
- [tests/test_budget_pause_policy.py](tests/test_budget_pause_policy.py)
- [tests/test_execution.py](tests/test_execution.py)
- [tests/test_execution_transient_retry.py](tests/test_execution_transient_retry.py)
- [tests/test_hooks.py](tests/test_hooks.py)
- [tests/test_wait_dedupe.py](tests/test_wait_dedupe.py)

</details>



## Purpose and Scope

This document details the multi-agent coordination infrastructure in Strix, focusing on the agent graph registry, parent-child topology, execution statuses, `WaitKind` categories, snapshots, resume/respawn flows, and budget pausing mechanisms. The coordination system centers around the `AgentCoordinator` class, which acts as the single source of truth for graph state, runtime tasks, mailboxes, and resume checkpoints across the autonomous swarm.

Sources: [strix/core/agents.py:25-72](), [tests/test_execution.py:109-144]()

---

## Agent Graph Registry and Statuses

The agent graph is managed by the `AgentCoordinator`, which tracks lifecycle states, hierarchical parent-child linkages, execution metrics, and runtime handles [strix/core/agents.py:56-82]().

### Core Registry Structures

The `AgentCoordinator` maintains several internal dictionaries to coordinate the swarm:

| Attribute | Type | Purpose |
|------------|------|---------|
| `statuses` | `dict[str, Status]` | Current lifecycle state: `running`, `waiting`, `completed`, `stopped`, `crashed`, `failed`, `budget_paused` [strix/core/agents.py:25-25](). |
| `parent_of` | `dict[str, str | None]` | Maps every `agent_id` to its parent; `None` indicates the root agent [strix/core/agents.py:61-61](). |
| `names` | `dict[str, str]` | Human-readable names assigned to agents [strix/core/agents.py:62-62](). |
| `metadata` | `dict[str, dict[str, Any]]` | Assigned tasks, extra parameters, and skills [strix/core/agents.py:63-63](). |
| `pending_counts` | `dict[str, int]` | Number of unread messages in each agent's inbox [strix/core/agents.py:64-64](). |
| `runtimes` | `dict[str, AgentRuntime]` | Live execution handles (`asyncio.Task`, SDK `Session`, `wake` event, and `mailbox`) [strix/core/agents.py:41-54](), [strix/core/agents.py:69-69](). |
| `wait_kinds` | `dict[str, WaitKind]` | Categorizes why an agent parked (`user`, `agents`, `stalled`) [strix/core/agents.py:38-38](), [strix/core/agents.py:68-68](). |

Sources: [strix/core/agents.py:25-82]()

### Lifecycle Statuses and Wait Kinds

Every agent registered in the graph transitions through statuses defined by `Status` [strix/core/agents.py:25-25]() and can be parked under specific `WaitKind` conditions [strix/core/agents.py:38-38]():

- **Statuses**: `running`, `waiting`, `completed`, `stopped`, `crashed`, `failed`, `budget_paused` [strix/core/agents.py:25-25](). Terminal statuses are grouped in `TERMINAL_STATUSES` (`completed`, `stopped`, `crashed`, `failed`) [strix/core/agents.py:29-29]().
- **WaitKinds**: `user` (awaiting user input), `agents` (waiting on subagents to complete or respond), and `stalled` (waiting without active work) [strix/core/agents.py:38-38](). Only an agent waiting on other agents is re-checked on a timer [strix/core/agents.py:31-37]().

Sources: [strix/core/agents.py:25-40]()

---

## Parent/Child Topology and Message Routing

Relationships are established during the `register` invocation on the `AgentCoordinator` and drive how messages, wake events, and completions propagate through the swarm.

### Message Delivery and Reachability

Agents communicate by sending messages to target agent IDs. The coordinator verifies reachability, updates pending message counts, writes to SDK sessions, and sets wake flags.

Title: "Agent Message Delivery Flow"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NLMsg["NLMsg: 'Are the SQL injection findings validated?'"]
        TargetAgent["TargetAgent: 'validator-agent'"]
    end

    subgraph "Code_Entity_Space"
        SendAPI["AgentCoordinator.send()"]
        ReachCheck["AgentCoordinator.reachability()"]
        Mailbox["AgentRuntime.mailbox"]
        WakeEvent["AgentRuntime.wake.set()"]
    end

    NLMsg --> SendAPI
    TargetAgent --> SendAPI
    SendAPI --> ReachCheck
    ReachCheck -- "Active_Resumable" --> Mailbox
    Mailbox --> WakeEvent
```

Sources: [strix/core/agents.py:56-82](), [tests/test_execution.py:111-155]()

If a non-interactive child agent reaches a terminal status (`completed`, `stopped`, `failed`, `crashed`), it becomes unreachable because its run loop has returned and its mailbox will never be read again.

Sources: [strix/core/agents.py:29-30](), [strix/core/agents.py:41-54]()

---

## Snapshots, Persistence, and Restore/Respawn

The `AgentCoordinator` supports durable state persistence to allow scans to be resumed or inspected.

### Snapshot Mechanics

Whenever agents register, change statuses, or adjust budgets, the coordinator serializes graph metadata via `_maybe_snapshot()` to disk (typically under `agents.json`) [strix/core/agents.py:83-85]().

### Subagent Restore and Hydration

When a scan is resumed from disk (e.g., via `strix view` or CLI resume commands), the state file (`agents.json`) is read to reconstruct `statuses`, `parent_of`, `names`, and `errors`, while underlying session transcripts are reloaded from SQLite session stores using `open_agent_session` [strix/core/sessions.py:43-46]().

Sources: [strix/core/agents.py:83-85](), [strix/core/sessions.py:43-46]()

---

## Budget Pausing, Stops, and Resumes

The `AgentCoordinator` orchestrates cost and turn budget constraints across the swarm, providing mechanisms to pause, resume, or force-stop agents when budget limits are reached.

Title: "Budget Control and Pause Propagation Flow"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        BudgetLimit["BudgetLimit: 'Scan reached USD cost limit'"]
        UserAction["UserAction: 'User clicks Extend Budget'"]
    end

    subgraph "Code_Entity_Space"
        PauseFn["AgentCoordinator.pause_for_budget()"]
        ResumeFn["AgentCoordinator.resume_budget()"]
        TriggerStop["AgentCoordinator.trigger_budget_stop()"]
        WakeAll["AgentRuntime.wake.set()"]
    end

    BudgetLimit --> PauseFn
    BudgetLimit --> TriggerStop
    TriggerStop --> WakeAll
    UserAction --> ResumeFn
    ResumeFn -- "Wakes paused agents" --> WakeAll
```

Sources: [strix/core/agents.py:93-176](), [tests/test_execution.py:111-187]()

### Key Budget Control Methods

- `trigger_budget_stop()`: Signals a scan-wide stop and wakes every parked agent so they immediately exit [strix/core/agents.py:93-99]().
- `pause_for_budget(agent_id)`: Transitions an agent to the `budget_paused` state when interactive limits are hit [strix/core/agents.py:126-130]().
- `resume_budget()`: Resumes all `budget_paused` agents by incrementing the epoch and setting wake events [strix/core/agents.py:156-174]().
- `claim_reserve_notification()`: Claims the subagent reserve stop signal once, waking all runtimes and alerting the root agent to wind down [tests/test_execution.py:157-187]().

Sources: [strix/core/agents.py:93-176](), [tests/test_execution.py:157-187]()

---

## Sources
- [strix/core/agents.py:25-176]()
- [strix/core/sessions.py:43-46]()
- [strix/core/execution.py:1-43]()
- [tests/test_execution.py:111-187]()

---

# Page: Inter-Agent Communication

# Inter-Agent Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strix/core/agents.py](strix/core/agents.py)
- [strix/core/execution.py](strix/core/execution.py)
- [strix/core/hooks.py](strix/core/hooks.py)
- [strix/interface/tui/internal/app/selection.go](strix/interface/tui/internal/app/selection.go)
- [strix/interface/tui/internal/app/spinner_test.go](strix/interface/tui/internal/app/spinner_test.go)
- [strix/interface/tui/internal/render/agents_graph.go](strix/interface/tui/internal/render/agents_graph.go)
- [strix/interface/tui/internal/render/spinner.go](strix/interface/tui/internal/render/spinner.go)
- [strix/tools/agents_graph/tools.py](strix/tools/agents_graph/tools.py)
- [tests/test_agent_tool_registration.py](tests/test_agent_tool_registration.py)
- [tests/test_budget_pause_policy.py](tests/test_budget_pause_policy.py)
- [tests/test_execution.py](tests/test_execution.py)
- [tests/test_execution_transient_retry.py](tests/test_execution_transient_retry.py)
- [tests/test_hooks.py](tests/test_hooks.py)

</details>



This page documents the mechanism for communication and coordination between autonomous agents within the Strix system. Agents interact via a message queue system and runtimes managed by an `AgentCoordinator` (`strix/core/agents.py`), utilizing specialized graph tools such as `create_agent`, `send_message_to_agent`, `wait_for_agents`, `agent_finish`, and `stop_agent` [strix/tools/agents_graph/tools.py:1-196]().

Inter-agent messages are delivered as structured data blocks injected into the recipient agent's conversation history, session memory, and runtime mailboxes, triggering wake events and interruptions when necessary [strix/core/agents.py:35-49]().

Sources: [strix/core/agents.py:35-49](), [strix/tools/agents_graph/tools.py:1-196]()

---

## The Agent Coordinator, Mailboxes, and Wake Events

The `AgentCoordinator` class (`strix/core/agents.py`) serves as the central message bus and state manager for the multi-agent graph. It tracks agent statuses, parent-child relationships, pending message counts, recovery counters, and runtime mailboxes.

### AgentRuntime and Mailboxes
Each active agent possesses an `AgentRuntime` data structure (`strix/core/agents.py`) containing:
- `session`: The backing SDK memory session (`Session | None`) [strix/core/agents.py:43-43]().
- `task`: The underlying `asyncio.Task` executing the agent loop [strix/core/agents.py:44-44]().
- `mailbox`: A list of dictionaries buffering incoming messages (`list[dict[str, Any]]`) [strix/core/agents.py:52-52]().
- `wake`: An `asyncio.Event` used to release waiting agents from blocks or polls [strix/core/agents.py:51-51]().
- `interrupt_on_message`: A boolean flag determining whether incoming messages interrupt the current turn [strix/core/agents.py:46-46]().

### Message Delivery Mechanism and Interruption
When an agent dispatches a message via the coordinator, the execution flow follows these steps:
1. **Target Resolution:** Locates the recipient agent by its unique identifier [strix/tools/agents_graph/tools.py:131-156]().
2. **Reachability Check:** Validates whether the target agent is live (`running`, `waiting`) or in a terminal state (`completed`, `stopped`, `failed`, `crashed`). For non-interactive runs, messaging a terminated child fails to prevent writing to dead mailboxes [strix/tools/agents_graph/tools.py:173-196]().
3. **Persistence:** Appends the message to the target agent's `mailbox` and increments `pending_counts` [strix/core/agents.py:35-49]().
4. **Wake & Interruption:** Sets the target runtime's `wake` event (`runtime.wake.set()`), releasing agents parked in `wait_for_agents` or interrupting active LLM turns [strix/core/agents.py:35-49](), [strix/core/execution.py:186-230]().

Sources: [strix/core/agents.py:35-54](), [strix/tools/agents_graph/tools.py:131-196](), [strix/core/execution.py:186-230]()

---

## Multi-Agent Graph Tools (`agents_graph`)

Agents access coordination functionality through tools registered in the `strix.tools.agents_graph.tools` module [strix/tools/agents_graph/tools.py:1-20]().

### `create_agent`
Used by the root or orchestrators to spawn specialized subagents (e.g., reconnaissance, vulnerability validators) with targeted scopes and instructions.

### `send_message_to_agent`
Agents invoke `send_message_to_agent` to push information, queries, or instructions to peers or children [strix/tools/agents_graph/tools.py:173-196]().

| Parameter | Type | Description |
|---|---|---|
| `target_agent_id` | `str` | The unique ID of the recipient. |
| `message` | `str` | The body of the message (payloads, URLs, instructions). |
| `message_type` | `Literal` | `query`, `instruction`, or `information`. |
| `priority` | `Literal` | `low`, `normal`, `high`, or `urgent`. |

Sources: [strix/tools/agents_graph/tools.py:173-196]()

### `wait_for_agents` and Wait Guarding
Agents use `wait_for_agents` to pause execution until a subagent responds or a new message arrives. To prevent models from writing redundant poll loops, the system tracks state via session keys (`LLM_TURN_KEY`) and graph structures [strix/tools/agents_graph/tools.py:120-170]().

### `agent_finish` and Completion Reporting
When a child agent finishes its task, it invokes `agent_finish`. This sends a structured completion report rendered by `_render_completion_report` to the parent agent [strix/tools/agents_graph/tools.py:66-117](). The report includes:
- **Status:** `SUCCESS` or `FAILED` [strix/tools/agents_graph/tools.py:84-89]()
- **Timestamp:** ISO formatted via `datetime.now(UTC)` [strix/tools/agents_graph/tools.py:85-85]()
- **Task Summary and Findings:** Authoritative vulnerability report IDs fetched directly from the global report state (`get_global_report_state()`) rather than prose descriptions [strix/tools/agents_graph/tools.py:32-52]()

### `stop_agent`
Allows an orchestrator or parent agent to forcefully terminate a running subagent by updating its status to `stopped` and canceling its execution task [strix/tools/agents_graph/tools.py:1-196]().

Sources: [strix/tools/agents_graph/tools.py:1-196]()

---

## Communication Architecture Diagrams

### Diagram: Message Routing through Code Entities
This diagram maps the flow of a message from the `send_message_to_agent` tool call through the `AgentCoordinator` to the recipient's session and runtime wake event.

```mermaid
graph TD
    SenderAgentContext["SenderAgentContext"] --> T1["send_message_to_agent"]
    T1 --> CF["coordinator_from_context"]
    CF --> AC["AgentCoordinator"]
    AC --> RT["AgentRuntime"]
    RT --> Mailbox["mailbox.append"]
    RT --> SESS["Session"]
    RT --> Wake["wake.set"]
    Wake --> Loop["run_agent_loop"]
```

Sources: [strix/tools/agents_graph/tools.py:131-210](), [strix/core/execution.py:186-230](), [strix/core/agents.py:35-54]()

---

### Diagram: Subagent Completion Flow
This diagram illustrates the process of a child agent finishing its task and notifying the parent via `agent_finish`.

```mermaid
sequenceDiagram
    participant Child as "ChildAgent"
    participant Tool as "agent_finish"
    participant Coord as "AgentCoordinator"
    participant Parent as "ParentAgent"

    Child->>Tool: "Invoke with result & findings"
    Note over Tool: "_render_completion_report"
    Tool->>Coord: "set_status(completed)"
    Coord->>Coord: "Resolve parent_id"
    Coord->>Parent: "send report_text"
    Coord->>Parent: "runtime.wake.set()"
    Note over Parent: "Exit wait_for_agents"
    Parent->>Parent: "Process report in next turn"
```

Sources: [strix/tools/agents_graph/tools.py:31-117](), [strix/core/execution.py:226-230]()

---

## Summary of Communication Tools

| Tool Name | Implementation | Primary Purpose |
|---|---|---|
| `create_agent` | [strix/tools/agents_graph/tools.py:1-196]() | Spawns a specialized child agent under the current agent. |
| `send_message_to_agent` | [strix/tools/agents_graph/tools.py:173-196]() | Direct peer-to-peer or parent-to-child messaging with wake/interrupt support. |
| `wait_for_agents` | [strix/tools/agents_graph/tools.py:120-170]() | Pauses execution to wait for subagent updates or mailbox messages. |
| `agent_finish` | [strix/tools/agents_graph/tools.py:1-196]() | Terminates child agent and sends structured completion reports to parent. |
| `stop_agent` | [strix/tools/agents_graph/tools.py:1-196]() | Terminates a running subagent from a parent context. |
| `view_agent_graph` | [strix/tools/agents_graph/tools.py:120-170]() | Inspects the hierarchy, mailbox counts, and statuses of all agents. |

Sources: [strix/tools/agents_graph/tools.py:1-196](), [strix/core/agents.py:35-54]()

---

# Page: Scan Runner and Run Lifecycle

# Scan Runner and Run Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strix/core/runner.py](strix/core/runner.py)
- [strix/tools/mcp/client.py](strix/tools/mcp/client.py)
- [tests/test_mcp_client.py](tests/test_mcp_client.py)
- [tests/test_runner_interrupt.py](tests/test_runner_interrupt.py)
- [tests/test_runner_root_prompt.py](tests/test_runner_root_prompt.py)
- [tests/test_runner_teardown.py](tests/test_runner_teardown.py)

</details>



This page details the orchestration engine responsible for executing Strix security scans. It covers the entry point `run_strix_scan` [strix/core/runner.py:1](), run directory initialization, logging setup, resumption workflows from `agents.json`, sandbox provisioning, Model Context Protocol (MCP) server attachment, prompt composition, teardown procedures, and error handling.

Sources: `strix/core/runner.py` [strix/core/runner.py:1-195]()

---

## 1. Orchestration Architecture and Lifecycle Flow

The scan runner coordinates the entire lifecycle of a penetration testing session. It bridges high-level user configurations with the low-level Docker sandbox runtime, agent coordination loops, and persistent storage.

### Architecture Flow Diagram
```mermaid
graph TD
    A["UserScanRequest"] --> B["run_strix_scan"]
    B --> C["run_dir_for & setup_scan_logging"]
    C --> D["create_or_reuse"]
    D --> E["McpRegistry Connection"]
    E --> F["render_system_prompt & build_root_task"]
    F --> G["build_strix_agent & open_agent_session"]
    G --> H["run_agent_loop"]
    H --> I["Teardown & Cleanup"]
    
    subgraph "Code Entity Space"
        B["strix.core.runner.run_strix_scan"]
        C["strix.core.paths.run_dir_for"]
        D["strix.runtime.session_manager.create_or_reuse"]
        E["strix.tools.mcp.McpRegistry"]
        F["strix.agents.prompt.render_system_prompt"]
        G["strix.agents.factory.build_strix_agent"]
        H["strix.core.execution.run_agent_loop"]
        I["strix.runtime.session_manager.cleanup"]
    end
```

Sources: `strix/core/runner.py` [strix/core/runner.py:1-195](), `strix/core/paths.py` [strix/core/paths.py:40](), `strix/runtime/session_manager.py` [strix/runtime/session_manager.py:1-49]()

---

## 2. Run Directories, Logging, and State Persistence

When `run_strix_scan` is invoked, it establishes an isolated run workspace on disk:
- **Run Directory Allocation**: `run_dir_for(scan_id)` resolves the unique path where scan artifacts, findings, memory databases, and logs are written [strix/core/runner.py:46]().
- **Scan Logging**: `setup_scan_logging(run_dir)` configures file and console handlers, while `set_scan_id(scan_id)` binds the correlation ID to the logging context [strix/core/runner.py:51]().
- **State Hydration**: Todo items and scratchpad notes are rehydrated from disk via `hydrate_todos_from_disk` and `hydrate_notes_from_disk` located in the runtime state directory [tests/test_runner_root_prompt.py:78-79]().

Sources: `strix/core/runner.py` [strix/core/runner.py:46-51](), `tests/test_runner_root_prompt.py` [tests/test_runner_root_prompt.py:78-79]()

---

## 3. Sandbox Provisioning and MCP Attachment

Before launching the root agent loop, the runner prepares the execution environment:
- **Sandbox Management**: `session_manager.create_or_reuse()` provisions or attaches to the Docker container sandbox and configures any required sidecars [tests/test_runner_root_prompt.py:81-82]().
- **MCP Connection Roster**: The runner initializes Model Context Protocol (MCP) registries, establishes connections, and builds status payloads via `_mcp_roster_payload()` and `_record_mcp_connections()` [strix/core/runner.py:86-126]().
- **Status Persistence**: Connection statuses (`name`, `provider`, `tool_count`, `dead`) are periodically persisted to `run.json` via `_persist_mcp_status()` so external interfaces (like the local viewer or TUI) can monitor health [strix/core/runner.py:135-148]().

### MCP Attachment Sequence
```mermaid
sequenceDiagram
    participant Runner as "run_strix_scan"
    participant SessMgr as "session_manager"
    participant McpReg as "McpRegistry"
    participant ReportState as "ReportState"

    Runner->>SessMgr: "create_or_reuse(scan_config, image)"
    SessMgr-->>Runner: "Client, Session, Caido Client"
    Runner->>McpReg: "Connect configured MCP servers"
    McpReg-->>Runner: "ConnectedMcpServer list"
    Runner->>ReportState: "record_mcp_connections()"
    Runner->>ReportState: "record_mcp_connection_status()"
```

Sources: `strix/core/runner.py` [strix/core/runner.py:86-148](), `tests/test_runner_root_prompt.py` [tests/test_runner_root_prompt.py:81-88]()

---

## 4. Prompt Composition and Instruction Overrides

The root agent's prompt and operational parameters are constructed dynamically:
- **Scope Context**: `build_scope_context()` generates authorized target constraints and environment limits [strix/core/runner.py:43]().
- **Extra Context Merging**: `_merge_root_prompt_context()` combines built-in scope keys with any `extra_system_prompt_context`, rejecting overlapping reserved keys with a `ValueError` [strix/core/runner.py:150-163]().
- **Instructions Override**: `_compose_root_instructions_override()` appends specialized user overrides underneath the system-verified scope, ensuring user instructions cannot weaken authorized constraints [strix/core/runner.py:165-195]().
- **Agent Construction**: `build_strix_agent()` assembles the base tools, extra tools, and Jinja-rendered system prompts [strix/core/runner.py:19]().

### Prompt Composition Architecture
```mermaid
graph TD
    A["ScopeContext"] --> C["_merge_root_prompt_context"]
    B["ExtraSystemPromptContext"] --> C
    C --> D["_compose_root_instructions_override"]
    E["RootInstructionsOverride"] --> D
    D --> F["build_strix_agent"]
    
    subgraph "Code Entity Space"
        C["strix.core.runner._merge_root_prompt_context"]
        D["strix.core.runner._compose_root_instructions_override"]
        F["strix.agents.factory.build_strix_agent"]
    end
```

Sources: `strix/core/runner.py` [strix/core/runner.py:19-43](), [strix/core/runner.py:150-195](), `tests/test_runner_root_prompt.py` [tests/test_runner_root_prompt.py:135-160]()

---

## 5. Execution Loop, Error Handling, and Teardown

The root agent executes within `run_agent_loop()` under strict supervision [strix/core/runner.py:34](). 
- **Rate Limit Handling**: Persistent `RateLimitError` exceptions from model providers are caught gracefully, logging a resume hint and stopping the root agent with status `stopped` rather than crashing the process [tests/test_runner_root_prompt.py:110-112]().
- **User Interrupts**: `KeyboardInterrupt` or `asyncio.CancelledError` preserve the `running` state of the root agent, allowing seamless resumption [tests/test_runner_interrupt.py:64-86]().
- **Real Failures**: Unhandled exceptions (such as `RuntimeError`) correctly transition the root agent state to `failed` [tests/test_runner_interrupt.py:89-108]().
- **Teardown**: Active child agents attached to the `AgentCoordinator` are settled and cancelled cleanly before sessions and sandbox resources are closed via `session_manager.cleanup()` [tests/test_runner_teardown.py:61-93]().

Sources: `strix/core/runner.py` [strix/core/runner.py:34](), `tests/test_runner_root_prompt.py` [tests/test_runner_root_prompt.py:110-112](), `tests/test_runner_interrupt.py` [tests/test_runner_interrupt.py:64-108](), `tests/test_runner_teardown.py` [tests/test_runner_teardown.py:61-93]()

---

# Page: LLM Integration

# LLM Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strix/config/models.py](strix/config/models.py)
- [strix/config/settings.py](strix/config/settings.py)
- [strix/core/inputs.py](strix/core/inputs.py)
- [strix/llm/__init__.py](strix/llm/__init__.py)
- [strix/report/dedupe.py](strix/report/dedupe.py)
- [tests/test_inputs.py](tests/test_inputs.py)
- [tests/test_models.py](tests/test_models.py)
- [tests/test_runner_rate_limit.py](tests/test_runner_rate_limit.py)
- [tests/test_unknown_tool_recovery.py](tests/test_unknown_tool_recovery.py)

</details>



## Purpose and Scope

This page provides a high-level overview of how Strix integrates with Large Language Models (LLMs) to power its autonomous penetration-testing agents. The LLM integration layer handles provider configuration via `LlmSettings`, model routing through `StrixProvider`, prompt and input construction, and context management across various backends [strix/config/models.py:21-23](), [strix/config/settings.py:29-97](). 

As a parent page, this document summarizes the key architectural pillars. For deep technical details, implementation specifics, and configuration guides, refer to the child pages:
- [Model Providers and Routing](#5.1) — Details on `StrixProvider`, guard model wrappers (`_TurnGuardModel`, `_NonStreamingModel`, `_CodexResponsesModel`), retry policies, tool-call ID handling, and stream idle timeouts [strix/config/models.py:71-178](), [strix/config/settings.py:79-84]().
- [Inputs, Prompts and Model Settings](#5.2) — Details on `build_root_task`, `build_scope_context`, `child_initial_input`, `make_model_settings`, and prompt caching injection points [strix/core/inputs.py:108](), [tests/test_inputs.py:11-16]().
- [Context Budget and Compaction](#5.3) — Details on context window accounting, auto-compaction, history truncation, summarization, and tool output limits [strix/config/settings.py:120-138]().
- [Provider Setup Guides](#5.4) — Provider-specific configuration instructions under `docs/llm-providers` for OpenAI, Anthropic, Azure, Bedrock, Vertex, OpenRouter, Novita, local models, and ChatGPT subscription auth [tests/test_models.py:21-86]().

Sources: [strix/config/models.py:21-43](), [strix/config/settings.py:29-138](), [tests/test_models.py:21-86]()

---

## Architecture Overview

Strix bridges high-level security agent logic and low-level provider APIs using a modular provider architecture [strix/config/models.py:21-22](). The subsystem translates user targets into structured tasks, configures model settings like reasoning effort and prompt caching, and wraps responses to handle provider quirks, timeouts, or streaming limitations [strix/config/models.py:82-178](), [strix/config/settings.py:58-90]().

Title: "LLM Integration and Routing Architecture"
```mermaid
graph TB
    subgraph "strix/config/settings.py"
        LlmSettings["LlmSettings"]
        ContextSettings["ContextSettings"]
    end

    subgraph "strix/core/inputs.py"
        build_root_task["build_root_task"]
        make_model_settings["make_model_settings"]
        child_initial_input["child_initial_input"]
    end

    subgraph "strix/config/models.py"
        StrixProvider["StrixProvider"]
        MultiProvider["MultiProvider"]
        CodexModel["_CodexResponsesModel"]
        NonStreamingModel["_NonStreamingModel"]
        TurnGuardModel["_TurnGuardModel"]
    end

    LlmSettings --> StrixProvider
    build_root_task --> MultiProvider
    make_model_settings --> MultiProvider
    StrixProvider --> MultiProvider
    MultiProvider --> CodexModel
    MultiProvider --> NonStreamingModel
    MultiProvider --> TurnGuardModel
    ContextSettings --> StrixProvider
```

Sources: [strix/config/models.py:21-178](), [strix/config/settings.py:29-138](), [strix/core/inputs.py:108-172]()

---

## 5.1. Model Providers and Routing

Strix uses `StrixProvider` and `MultiProvider` to interface with different LLM vendors [strix/config/models.py:21-22](). To handle provider-specific edge cases, the system wraps models in specialized classes such as `_TurnGuardModel`, `_NonStreamingModel` (for gateways lacking Server-Sent Events), and `_CodexResponsesModel` (for ChatGPT subscription backends) [strix/config/models.py:82-178](), [tests/test_models.py:176-178](). Robust error handling, including statusless mid-stream error retries and configurable timeout thresholds (`LLM_TIMEOUT`, `LLM_STREAM_IDLE_TIMEOUT`), ensures resilience against transient quota or connection failures [strix/config/models.py:72-80](), [strix/config/settings.py:79-84]().

For details, see [Model Providers and Routing](#5.1).

Sources: [strix/config/models.py:21-178](), [strix/config/settings.py:79-84](), [tests/test_models.py:176-178]()

---

## 5.2. Inputs, Prompts and Model Settings

Scan configuration and targets are translated into execution prompts via pure input builders like `build_root_task`, `build_scope_context`, and `child_initial_input` [strix/core/inputs.py:108-172](), [tests/test_inputs.py:11-16](). Model parameters—including reasoning efforts (`STRIX_REASONING_EFFORT`) and prompt caching injection points for providers—are assembled dynamically using `make_model_settings` [strix/config/settings.py:58-66](), [tests/test_inputs.py:65-90]().

For details, see [Inputs, Prompts and Model Settings](#5.2).

Sources: [strix/config/settings.py:58-66](), [strix/core/inputs.py:108-172](), [tests/test_inputs.py:11-90]()

---

## 5.3. Context Budget and Compaction

To prevent agent memory overflow during extensive penetration-testing workflows, Strix monitors context window utilization through `ContextSettings` [strix/config/settings.py:120-138](). It applies auto-compaction, history truncation, summarization, and strict token/line limits on tool outputs via helpers like `TurnToolCallLimiter` to keep token usage within model limits [strix/config/models.py:45](), [strix/config/settings.py:125-133]().

For details, see [Context Budget and Compaction](#5.3).

Sources: [strix/config/models.py:45](), [strix/config/settings.py:120-138]()

---

## 5.4. Provider Setup Guides

Strix supports a wide range of upstream providers and local execution models. Configuration schemas and environment variables (`STRIX_LLM`, `LLM_API_KEY`, `LLM_API_BASE`) are documented under `docs/llm-providers` [strix/config/settings.py:32-52](), [tests/test_models.py:21-86](). This includes setup instructions for OpenAI, Anthropic, Azure, Amazon Bedrock, Google Vertex AI, OpenRouter, Novita, local models, and ChatGPT subscription authentication [tests/test_models.py:55-98]().

For details, see [Provider Setup Guides](#5.4).

Sources: [strix/config/settings.py:32-52](), [tests/test_models.py:21-98]()

---

# Page: Model Providers and Routing

# Model Providers and Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [strix/config/codex.py](strix/config/codex.py)
- [strix/config/models.py](strix/config/models.py)
- [strix/config/settings.py](strix/config/settings.py)
- [strix/config/tool_call_ids.py](strix/config/tool_call_ids.py)
- [strix/config/tool_call_limits.py](strix/config/tool_call_limits.py)
- [strix/core/inputs.py](strix/core/inputs.py)
- [strix/llm/request_log.py](strix/llm/request_log.py)
- [strix/report/dedupe.py](strix/report/dedupe.py)
- [tests/test_disable_streaming.py](tests/test_disable_streaming.py)
- [tests/test_execution_request_log.py](tests/test_execution_request_log.py)
- [tests/test_inputs.py](tests/test_inputs.py)
- [tests/test_llm_request_log.py](tests/test_llm_request_log.py)
- [tests/test_model_retry.py](tests/test_model_retry.py)
- [tests/test_models.py](tests/test_models.py)
- [tests/test_runner_rate_limit.py](tests/test_runner_rate_limit.py)
- [tests/test_stream_idle_timeout.py](tests/test_stream_idle_timeout.py)
- [tests/test_tool_call_ids.py](tests/test_tool_call_ids.py)
- [tests/test_tool_call_ids_providers.py](tests/test_tool_call_ids_providers.py)
- [tests/test_tool_call_limits.py](tests/test_tool_call_limits.py)
- [tests/test_unknown_tool_recovery.py](tests/test_unknown_tool_recovery.py)

</details>



## Purpose and Scope
This page documents model providers, routing logic, and guard model wrappers in Strix. It covers `StrixProvider`, request normalization, guard wrappers (`_TurnGuardModel`, `_NonStreamingModel`, `_CodexResponsesModel`), retry policies (`DEFAULT_MODEL_RETRY`), tool-call ID uniqueness handling (`TurnCallIdRewriter`), per-response tool-call limits (`TurnToolCallLimiter`), and stream idle/request timeouts.

Sources: [strix/config/models.py:1-179](), [strix/config/tool_call_limits.py:1-46]()

## StrixProvider and Model Routing Architecture
The `StrixProvider` class handles model resolution, applying process-wide defaults and routing requests through LiteLLM or direct SDK clients [strix/config/models.py:255-290](). It normalizes model identifiers, handles prefix parsing, and applies authentication credentials [strix/config/models.py:293-315]().

Title: "StrixProvider and Model Routing Architecture"
```mermaid
graph TD
    subgraph "RoutingLayer"
        SP["StrixProvider"]
        MP["MultiProvider"]
    end
    
    subgraph "ModelWrappers"
        TGM["_TurnGuardModel"]
        NSM["_NonStreamingModel"]
        CRM["_CodexResponsesModel"]
    end
    
    subgraph "ExecutionBackend"
        LL["LiteLLM / OpenAI SDK"]
    end
    
    SP --> MP
    MP --> TGM
    TGM --> NSM
    NSM --> CRM
    CRM --> LL
```
Sources: [strix/config/models.py:81-179](), [strix/config/models.py:255-315]()

## Guard Model Wrappers (`_TurnGuardModel`, `_NonStreamingModel`, `_CodexResponsesModel`)
Strix decorates resolved models with guard wrappers to handle specific operational constraints:
- `_TurnGuardModel`: Enforces turn-level safety constraints, such as unique tool-call IDs via `TurnCallIdRewriter` and tool-call volume capping via `TurnToolCallLimiter` [strix/config/models.py:41-42]().
- `_NonStreamingModel`: Wraps models to support endpoints/gateways that reject Server-Sent Events (`stream:true`), issuing a single non-streaming `get_response` and replaying it as a terminal stream event [strix/config/models.py:170-179]().
- `_CodexResponsesModel`: Specialized responses model for the ChatGPT subscription backend, handling reasoning effort levels and content guardrail errors [strix/config/models.py:85-112]().

Sources: [strix/config/models.py:41-43](), [strix/config/models.py:85-179](), [tests/test_disable_streaming.py:1-193]()

## Retry Policies and Statusless Error Recovery
Strix defines retry policies for model interaction [strix/config/models.py:293-315](). 
- `_retry_statusless_provider_errors`: Specifically retries statusless provider errors (such as mid-stream quota or billing errors lacking an HTTP status code), while avoiding aborts and content guardrail violations [strix/config/models.py:75-83]().
- Retries on network errors, timeouts, rate limits (429), and server errors (500, 502, 503, 504) [tests/test_model_retry.py:41-78]().

Sources: [strix/config/models.py:75-83](), [tests/test_model_retry.py:1-90]()

## Tool-Call ID Handling and Runaway Limits
Some providers restart their tool-call ID counters per turn (e.g., `exec_command:0`), which leads to ID collisions across conversation history. Strix solves this via `TurnCallIdRewriter` and `dedupe_input` [strix/config/models.py:44](). Furthermore, `TurnToolCallLimiter` caps the number of tool calls permitted in a single assistant response to prevent infinite wait/poll runaway loops [strix/config/tool_call_limits.py:1-46]().

Sources: [strix/config/models.py:44](), [strix/config/tool_call_limits.py:1-46](), [tests/test_tool_call_ids.py:1-186]()

## Stream Idle Timeouts and Request Configuration
Strix manages per-request model timeouts using `request_timeout_extra_args(timeout_s)` [strix/config/models.py:68-72](). This returns a plain float dictionary `{"timeout": timeout_s}` that remains JSON-serializable when `ModelSettings.to_json_dict()` is called for tracing spans [tests/test_models.py:35-40]().

Sources: [strix/config/models.py:68-72](), [tests/test_models.py:35-40]()

## Natural Language Space to Code Entity Space Mappings

### Diagram 1: Provider and Wrapper Routing Mapping
Title: "Provider and Wrapper Routing Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["Model Provider Routing"]
        NL2["Turn Guarding and Safety"]
        NL3["Non-Streaming Gateway"]
        NL4["Codex Subscription Backend"]
    end
    subgraph "CodeEntitySpace"
        CE1["StrixProvider"]
        CE2["_TurnGuardModel"]
        CE3["_NonStreamingModel"]
        CE4["_CodexResponsesModel"]
    end
    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
    NL4 --> CE4
```
Sources: [strix/config/models.py:85-179](), [strix/config/models.py:255-290]()

### Diagram 2: Resiliency and Tool-Call Pipeline Mapping
Title: "Resiliency and Tool-Call Pipeline Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace2"
        R1["Statusless Error Recovery"]
        R2["Tool-Call ID Deduping"]
        R3["Runaway Limit Control"]
        R4["Request Timeout Configuration"]
    end
    subgraph "CodeEntitySpace2"
        CR1["_retry_statusless_provider_errors"]
        CR2["TurnCallIdRewriter"]
        CR3["TurnToolCallLimiter"]
        CR4["request_timeout_extra_args"]
    end
    R1 --> CR1
    R2 --> CR2
    R3 --> CR3
    R4 --> CR4
```
Sources: [strix/config/models.py:68-83](), [strix/config/tool_call_ids.py:1-100](), [strix/config/tool_call_limits.py:1-46]()

---

# Page: Inputs, Prompts and Model Settings

# Inputs, Prompts and Model Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strix/config/models.py](strix/config/models.py)
- [strix/config/settings.py](strix/config/settings.py)
- [strix/core/inputs.py](strix/core/inputs.py)
- [strix/interface/scan_setup.py](strix/interface/scan_setup.py)
- [strix/llm/warmup.py](strix/llm/warmup.py)
- [strix/report/__init__.py](strix/report/__init__.py)
- [strix/report/dedupe.py](strix/report/dedupe.py)
- [tests/test_import_warmup.py](tests/test_import_warmup.py)
- [tests/test_inputs.py](tests/test_inputs.py)
- [tests/test_models.py](tests/test_models.py)
- [tests/test_preflight_header_values.py](tests/test_preflight_header_values.py)
- [tests/test_preflight_timeout.py](tests/test_preflight_timeout.py)
- [tests/test_runner_rate_limit.py](tests/test_runner_rate_limit.py)
- [tests/test_unknown_tool_recovery.py](tests/test_unknown_tool_recovery.py)

</details>



This page details how Strix constructs scan tasks, initializes child agent inputs, builds fine-grained model settings, injects prompt caching parameters, and performs background import warm-ups and network preflight checks prior to execution.

Sources: [strix/core/inputs.py:1-172](), [strix/llm/warmup.py:1-60](), [strix/interface/scan_setup.py:61-122](), [strix/config/settings.py:29-97]()

## Root Task and Workspace Input Construction

The `build_root_task` function transforms user configuration, targets, and diff-scope flags into a structured markdown prompt passed to the root agent [strix/core/inputs.py:108-172](). It categorizes targets into repositories, local codebases, web applications, IP addresses, and API specifications.

**Target Processing Flow**
```mermaid
graph TD
    A["scan_config_dict"] --> B["build_root_task"]
    B --> C["_render_diff_scope"]
    B --> D["_render_api_spec"]
    B --> E["_render_workspace_files"]
    C --> F["MarkdownRootTask"]
    D --> F
    E --> F
```
Sources: [strix/core/inputs.py:39-172]()

- **Repositories & Local Codebases**: Maps paths to `/workspace` subdirectories, identifying writable live directories while marking control paths like `.git`, `.agents`, and `.codex` as read-only [strix/core/inputs.py:127-139]().
- **API Specifications**: Invokes `_render_api_spec` to register OpenAPI or Postman contracts as direct test scopes pointing at their workspace file locations [strix/core/inputs.py:58-80]().
- **Workspace Files**: Processes user-provided supporting files (e.g., wordlists or notes) as read-only context rather than assessment targets [strix/core/inputs.py:83-106]().

**Natural Language to Code Entity Mapping: Root Tasks**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL1["UserTargetURLOrDirectory"]
        NL2["CustomPentestingInstructions"]
    end
    subgraph "CodeEntitySpace"
        NL1 --> CE1["build_root_task"]
        NL2 --> CE1
        CE1 --> CE2["_render_workspace_files"]
        CE1 --> CE3["_render_api_spec"]
    end
```
Sources: [strix/core/inputs.py:58-106](), [strix/core/inputs.py:108-172]()

Sources: [strix/core/inputs.py:39-172]()

## Child Agent Initial Input Generation

When an agent delegates a task to a subagent, `child_initial_input` constructs the initial message payload [tests/test_inputs.py:30-63](). It manages the injection of parent history as inherited context while preventing consecutive role collisions in the conversation sequence [tests/test_inputs.py:41-63]().

- **Without History**: Returns a single user message containing the child's identity and assigned task description [tests/test_inputs.py:30-39]().
- **With History**: Prefixes the prompt with `Inherited context from parent` when prior conversation items exist, ensuring strict alternation of roles (`user` vs `assistant`) [tests/test_inputs.py:41-63]().

Sources: [tests/test_inputs.py:30-63]()

## Model Settings and Reasoning Configuration

The `make_model_settings` utility constructs SDK `ModelSettings` objects, applying timeouts, reasoning efforts, and extra body parameters [strix/core/inputs.py:8-22](), [tests/test_inputs.py:148-158]().

- **Timeouts**: Wraps scalar float values via `request_timeout_extra_args` to ensure they serialize cleanly within Pydantic model configurations [strix/config/models.py:68-72](), [tests/test_models.py:30-45]().
- **Reasoning Effort**: Maps extended effort levels (such as `"max"`) directly into `extra_body` payloads for raw provider transmission when native SDK enums lack support [tests/test_inputs.py:147-158]().

Sources: [strix/config/models.py:68-72](), [strix/core/inputs.py:8-22](), [tests/test_inputs.py:147-158](), [tests/test_models.py:30-45]()

## Prompt Caching Injection Points

Strix optimizes long-running security audit context windows by configuring prompt caching injection points for Anthropic and Bedrock models through `make_model_settings` [tests/test_inputs.py:65-146]().

- **Bedrock Claude**: Injects cache control settings into the `system` message, `tool_config`, and the final message (`index: -1`) [tests/test_inputs.py:70-75]().
- **Native Anthropic / OpenRouter / Vertex AI**: Restricts injections to the `system` message and the final user message (`index: -1`), avoiding `tool_config` leaks that cause 400 validation errors on non-Bedrock endpoints [tests/test_inputs.py:77-90]().

**Natural Language to Code Entity Mapping: Prompt Caching**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NLPrompt["LongAuditTranscriptAndSystemInstructions"]
    end
    subgraph "CodeEntitySpace"
        NLPrompt --> CEModel["make_model_settings"]
        CEModel --> CEPoints["cache_control_injection_points"]
        CEPoints --> CEBedrock["Bedrock: system, tool_config, index:-1"]
        CEPoints --> CEAnthropic["Anthropic/OpenRouter: system, index:-1"]
    end
```
Sources: [tests/test_inputs.py:65-146]()

Sources: [tests/test_inputs.py:65-146]()

## LLM Warm-Up and Preflight Validation

To eliminate startup latency and catch configuration errors early, Strix combines background import warm-ups with explicit credential safety and endpoint preflight checks.

- **Import Warm-Up**: `start_import_warmup` spawns a daemon thread (`strix-import-warmup`) to pre-import heavy scan dependencies (`strix.core.runner`, `litellm`, `caido_sdk_client`) concurrently with CLI argument parsing and Docker checks [strix/llm/warmup.py:25-54](). The main thread calls `wait_for_import_warmup` before accessing the agent graph to prevent CPython import lock cycles [strix/llm/warmup.py:57-60](), [tests/test_import_warmup.py:63-82]().
- **Header-Safe Credential Validation**: `check_header_safe_credentials` inspects API keys and extra headers for non-ASCII or invisible control characters that would corrupt outgoing HTTP headers [strix/interface/scan_setup.py:83-100](), [tests/test_preflight_header_values.py:35-77]().
- **Model Preflight**: `preflight_model_connection` executes a lightweight probe request (`Reply with just 'OK'`) against the configured model route within an asynchronous timeout wrapper (`LLM_PREFLIGHT_TIMEOUT`, defaulting to 30 seconds) before scan execution begins [strix/interface/scan_setup.py:103-122](), [strix/config/settings.py:80](), [tests/test_preflight_timeout.py:39-93]().

Sources: [strix/llm/warmup.py:25-60](), [strix/interface/scan_setup.py:83-122](), [strix/config/settings.py:79-81](), [tests/test_import_warmup.py:63-82](), [tests/test_preflight_header_values.py:35-77](), [tests/test_preflight_timeout.py:39-93]()

---

# Page: Context Budget and Compaction

# Context Budget and Compaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strix/config/__init__.py](strix/config/__init__.py)
- [strix/llm/compaction.py](strix/llm/compaction.py)
- [strix/llm/context_budget.py](strix/llm/context_budget.py)
- [strix/tools/output_store.py](strix/tools/output_store.py)
- [tests/test_agent_factory_shell.py](tests/test_agent_factory_shell.py)
- [tests/test_compaction.py](tests/test_compaction.py)
- [tests/test_context_budget.py](tests/test_context_budget.py)
- [tests/test_output_store.py](tests/test_output_store.py)

</details>



## Purpose and Scope

Context window accounting, auto-compaction, history truncation/summarization, and tool output token/line limits. Strix implements an automated summarization system and specialized session management utilities to ensure that as an autonomous agent performs a penetration test, the growing history of tool outputs (including large terminal outputs and screenshots) does not exceed the model's context window while preserving critical security findings, credentials, and state.

Sources: [strix/llm/compaction.py:1-8](), [strix/config/settings.py:85-103]()

## Overview

Strix agents maintain conversation histories that grow significantly as they execute tools and receive verbose outputs. The memory management system prevents context overflow through two primary mechanisms:

1. **Conversation Compaction**: When a session exceeds the model's context window, older turns are summarized into a dense, security-focused Markdown checkpoint using the `maybe_compact` logic in `strix/llm/compaction.py`. [strix/llm/compaction.py:3-8]()
2. **Tool Output Bounding and Spilling**: Verbose tool outputs are bounded or spilled directly into the sandbox workspace via `strix/tools/output_store.py`, providing a head/tail preview to the model while keeping full outputs accessible via file-reading tools. [strix/tools/output_store.py:1-7]()

Sources: [strix/llm/compaction.py:1-8](), [strix/tools/output_store.py:1-7](), [strix/config/settings.py:85-115]()

## Token Budget and Context Windows

Strix uses `litellm` to resolve model-specific token limits. The `context_budget` module determines the capacity of the active model and tracks usage.

* **Context Discovery**: `context_window(model)` resolves the input token capacity [strix/llm/context_budget.py:65-69](), falling back to configured context tokens if the model is unmapped in LiteLLM.
* **Token Counting**: `count_tokens(model, text)` calculates usage. If the tokenizer is unavailable, it falls back to UTF-8 byte length as a conservative upper bound [strix/llm/context_budget.py:76-89]().
* **Overflow Detection**: `is_context_overflow(exc)` identifies if an API error is due to context exhaustion. It handles standard `ContextWindowExceededError` and parses `BadRequestError` messages for providers like OpenRouter using `_OVERFLOW_MARKERS` [strix/llm/compaction.py:51-63](), while explicitly excluding rate-limiting or quota errors via `_OVERFLOW_EXCLUSIONS` [strix/llm/compaction.py:44-50]().

Sources: [strix/llm/context_budget.py:65-89](), [strix/llm/compaction.py:44-80](), [tests/test_context_budget.py:15-62]()

## Conversation Compaction

When `maybe_compact` is triggered, Strix splits the history into a "head" (to be summarized) and a "tail" (kept verbatim).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        History["FullConversationHistory"]
        Findings["SecurityFindingsAndCredentials"]
    end

    subgraph "CodeEntitySpace"
        MC["strix.llm.compaction.maybe_compact"]
        SS["strix.llm.compaction._select_split"]
        SI["strix.llm.compaction._serialize_item"]
        GP["StrixProvider.get_model"]
        CB["ContextSettings.compact_buffer_tokens"]
    end

    History --> MC
    MC --> SS
    SS --> SI
    CB -- "ThresholdCheck" --> MC
    SI -- "SerializedHead" --> GP
    GP -- "LLMSummary" --> Findings
```
**Diagram: Conversation Compaction Logic Flow**

Sources: [strix/llm/compaction.py:34-143](), [strix/config/settings.py:85-103](), [tests/test_compaction.py:114-120]()

### Implementation Details
1. **Split Selection**: `_select_split` finds a safe index to truncate the history. It ensures that tool calls are never separated from their corresponding outputs to maintain valid provider input. [strix/llm/compaction.py:114-120]()
2. **Security-Focused Summarization**: The agent uses a specialized system prompt (`_SUMMARY_INSTRUCTIONS`) that directs the LLM to be exhaustive regarding vulnerabilities, payloads, credentials, and dead ends. [strix/llm/compaction.py:96-143]()
3. **Checkpointing**: The resulting summary is wrapped in `<conversation-checkpoint>` tags and prepended to the preserved "tail" of the conversation. [strix/llm/compaction.py:34]()
4. **Configuration**: Compaction is governed by `ContextSettings`, including `compact_buffer_tokens` and `keep_tokens` which define the minimum "tail" size to preserve verbatim. [strix/config/settings.py:91-92]()

Sources: [strix/llm/compaction.py:34-143](), [strix/config/settings.py:85-103](), [tests/test_compaction.py:114-120]()

## Tool Output Bounding and Workspace Spilling

To prevent large tool outputs from saturating the context window, Strix uses the output store subsystem defined in `strix/tools/output_store.py`.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        RawOutput["OversizedToolOutput"]
        PreviewNotice["HeadTailPreviewWithSpillPath"]
    end

    subgraph "CodeEntitySpace"
        BT["strix.tools.output_store.bound_text"]
        BS["strix.tools.output_store.bound_and_store"]
        HT["strix.tools.output_store._head_tail"]
        SW["strix.tools.output_store.WORKSPACE_SPILL_DIR"]
    end

    RawOutput --> BS
    BS --> HT
    HT --> BT
    HT -- "SpillFile" --> SW
    BS --> PreviewNotice
```
**Diagram: Tool Output Spilling and Bounding Architecture**

Sources: [strix/tools/output_store.py:1-166](), [tests/test_output_store.py:1-156]()

### Implementation Details
1. **Head/Tail Slicing**: `_head_tail` splits text exceeding `max_lines` or `max_bytes` into prefix and suffix portions while reserving space for truncation or spill notices. Multibyte characters are preserved safely without mid-character splitting. [strix/tools/output_store.py:51-125]()
2. **Sandbox Spilling**: `bound_and_store` writes full outputs exceeding limits to `/workspace/.tool-output/<id>.txt` using an injected `SpillWriter`. The agent receives a truncated head/tail view containing the precise file path so it can inspect full outputs via command execution if required. [strix/tools/output_store.py:28-36](), [strix/tools/output_store.py:143-166]()
3. **Execution Caps**: Tool parameters such as `max_output_tokens` on shell executions are automatically injected or clamped against settings ceilings. [tests/test_agent_factory_shell.py:30-68]()

Sources: [strix/tools/output_store.py:1-166](), [tests/test_agent_factory_shell.py:30-68]()

## Vulnerability Report Deduplication

Strix employs LLM-based deduplication to ensure the same vulnerability is not reported multiple times, which effectively "compresses" the final report output.

* **Dedicated Model**: Users can route deduplication tasks to a cheaper model using `STRIX_DEDUPE_MODEL` to save costs on the primary reasoning model. [strix/config/settings.py:71]()
* **Reasoning Effort**: The deduplication model's thinking effort can be tuned independently via `STRIX_DEDUPE_REASONING_EFFORT`. [strix/config/settings.py:72-75]()
* **Environment Validation**: Deduplication settings support independent API keys and base URLs via `DEDUPE_LLM_API_KEY` and `DEDUPE_LLM_API_BASE`. [strix/config/settings.py:76-77]()

Sources: [strix/config/settings.py:68-83]()

---

# Page: Provider Setup Guides

# Provider Setup Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/contributing.mdx](docs/contributing.mdx)
- [docs/index.mdx](docs/index.mdx)
- [docs/llm-providers/anthropic.mdx](docs/llm-providers/anthropic.mdx)
- [docs/llm-providers/azure.mdx](docs/llm-providers/azure.mdx)
- [docs/llm-providers/local.mdx](docs/llm-providers/local.mdx)
- [docs/llm-providers/openai.mdx](docs/llm-providers/openai.mdx)
- [docs/llm-providers/openrouter.mdx](docs/llm-providers/openrouter.mdx)
- [docs/llm-providers/overview.mdx](docs/llm-providers/overview.mdx)
- [docs/quickstart.mdx](docs/quickstart.mdx)
- [strix/interface/auth_cli.py](strix/interface/auth_cli.py)
- [tests/test_llm_extra_headers.py](tests/test_llm_extra_headers.py)

</details>



This page documents provider-specific configuration settings for Strix across commercial cloud providers, local self-hosted runtimes, OpenAI-compatible gateways, and ChatGPT subscription authentication, bridging user configuration to underlying code entities.

---

## 1. Commercial Cloud Providers

Strix leverages LiteLLM and direct SDK bindings to support major commercial LLM APIs via provider routing prefixes and corresponding environment variables [docs/llm-providers/overview.mdx:6]().

### OpenAI
Configure native OpenAI models or compatible endpoints using the `openai/` prefix:
```bash
export STRIX_LLM="openai/gpt-5.4"
export LLM_API_KEY="sk-..."
export LLM_API_BASE="https://your-proxy.com/v1" # Optional for custom proxies
```
Sources: `docs/llm-providers/openai.mdx:1-32`

### Anthropic
Configure Anthropic Claude models using the `anthropic/` prefix:
```bash
export STRIX_LLM="anthropic/claude-sonnet-4-6"
export LLM_API_KEY="sk-ant-..."
```
Sources: `docs/llm-providers/anthropic.mdx:1-25`

### OpenRouter
Access 100+ models via a single API route:
```bash
export STRIX_LLM="openrouter/z-ai/glm-5.3"
export LLM_API_KEY="sk-or-..."
```
Sources: `docs/llm-providers/openrouter.mdx:1-41`

### Azure OpenAI
Azure OpenAI deployments require specific base, key, and API version parameters:
```bash
export STRIX_LLM="azure/your-gpt5-deployment"
export AZURE_API_KEY="your-azure-api-key"
export AZURE_API_BASE="https://your-resource.openai.azure.com"
export AZURE_API_VERSION="2025-11-01-preview"
```
Sources: `docs/llm-providers/azure.mdx:1-38`

### Google Vertex AI
Vertex AI requires installing the optional vertex extra and using Google Cloud Application Default Credentials or a service account:
```bash
pipx install "strix-agent[vertex]"
export STRIX_LLM="vertex_ai/gemini-3-pro-preview"
export VERTEXAI_PROJECT="your-project-id"
export VERTEXAI_LOCATION="global"
```
Sources: `docs/llm-providers/vertex.mdx:1-54`

### AWS Bedrock
AWS Bedrock requires installing the optional bedrock extra and standard AWS credentials:
```bash
pipx install "strix-agent[bedrock]"
export STRIX_LLM="bedrock/anthropic.claude-4-5-sonnet-20251022-v1:0"
export AWS_REGION="us-east-1"
```
Sources: `docs/llm-providers/bedrock.mdx:1-56`

### Novita AI
Novita AI provides cost-efficient inference via an OpenAI-compatible interface:
```bash
export STRIX_LLM="openai/moonshotai/kimi-k2.5"
export LLM_API_KEY="your-novita-api-key"
export LLM_API_BASE="https://api.novita.ai/openai"
```
Sources: `docs/llm-providers/novita.mdx:1-39`

Sources: `docs/llm-providers/openai.mdx:1-32`, `docs/llm-providers/anthropic.mdx:1-25`, `docs/llm-providers/openrouter.mdx:1-41`, `docs/llm-providers/azure.mdx:1-38`, `docs/llm-providers/vertex.mdx:1-54`, `docs/llm-providers/bedrock.mdx:1-56`, `docs/llm-providers/novita.mdx:1-39`, `docs/llm-providers/overview.mdx:1-78`

---

## 2. Local Models and Gateways

Running Strix with local open-weight models (via Ollama, vLLM, or LM Studio) ensures complete data privacy for air-gapped environments [docs/llm-providers/local.mdx:1-6]().

### Custom Headers and Gateway Routing
Gateways requiring tenant identification or custom metadata accept `LLM_EXTRA_HEADERS` as a JSON string, which `configure_sdk_model_defaults()` merges into LiteLLM and native OpenAI client headers [tests/test_llm_extra_headers.py:41-74]():
```bash
export STRIX_LLM="openai/your-model"
export LLM_API_BASE="https://your-gateway.example/v1"
export LLM_API_KEY="your-bearer-token"
export LLM_EXTRA_HEADERS='{"X-Feature-Key":"value","X-Tenant":"acme"}'
```
Sources: `docs/llm-providers/local.mdx:58-69`, `tests/test_llm_extra_headers.py:41-74`

### Tool Calling Requirements
Strix is strictly tool-driven: every working turn requires native structured `tool_calls` [docs/llm-providers/local.mdx:75-77](). Inference servers must be configured to parse tool tokens natively rather than leaking them as raw text:
- **llama.cpp (`llama-server`)**: Run with `--jinja`, matching chat templates, and disabled or aligned reasoning formats (`--reasoning-format`) [docs/llm-providers/local.mdx:91-95]().
- **Ollama**: Ensure model templates support tools, disable model thinking modes (e.g., `think: false`), and raise `num_ctx` to at least 16k–32k tokens [docs/llm-providers/local.mdx:96-100]().
- **vLLM**: Start with `--enable-auto-tool-choice` and a matching `--tool-call-parser` (`hermes`, `qwen3_xml`, or `llama3_json`) [docs/llm-providers/local.mdx:101-104]().

Sources: `docs/llm-providers/local.mdx:1-109`

Sources: `docs/llm-providers/local.mdx:1-109`, `tests/test_llm_extra_headers.py:41-74`

---

## 3. ChatGPT Subscription Authentication (`strix auth`)

Strix allows running assessments using a ChatGPT Plus/Pro subscription instead of metered API keys [strix/interface/auth_cli.py:99-102](). Authentication is managed through the `strix auth` CLI tool, which executes an OAuth PKCE flow against OpenAI Codex endpoints and persists tokens in `~/.strix/subscription-auth.json` [strix/interface/auth_cli.py:1-6]().

Title: "OAuth Authentication Flow for ChatGPT Subscription"
```mermaid
graph TD
    NLSpace1[""Natural Language Space: strix auth login chatgpt""] --> CESpace1[""Code Entity Space: strix/interface/auth_cli.py:run_auth()""]
    CESpace1 --> CESpace2[""Code Entity Space: strix/interface/auth_cli.py:_login()""]
    CESpace2 --> CESpace3[""Code Entity Space: strix/interface/auth_cli.py:_run_oauth_flow()""]
    CESpace3 --> CESpace4[""Code Entity Space: strix/interface/auth_cli.py:_CallbackServer""]
    CESpace4 --> CESpace5[""Code Entity Space: strix.config.codex.exchange_code()""]
```
Sources: `strix/interface/auth_cli.py:44-180`

Title: "Detailed OAuth Execution Sequence"
```mermaid
graph TD
    CLI["run_auth(argv)"] --> Login["_login(console, rest)"]
    Login --> GenPKCE["codex.generate_pkce()"]
    GenPKCE --> BuildURL["codex.build_authorize_url()"]
    BuildURL --> Flow["_run_oauth_flow()"]
    Flow --> Server["_CallbackServer"]
    Server --> |"Redirect Callback"| Finish["_finish(code, state, ...)"]
    Flow --> |"Manual Fallback"| ManualPrompt["console.input()"]
    ManualPrompt --> Finish
    Finish --> Exchange["codex.exchange_code()"]
    Exchange --> Save["codex.save_record()"]
```
Sources: `strix/interface/auth_cli.py:44-180`

### Authentication Commands
- `strix auth login chatgpt`: Initiates the browser-based OAuth PKCE login flow. Supports `--manual` to paste redirect URLs manually without starting a local callback server [strix/interface/auth_cli.py:69-81]().
- `strix auth status`: Verifies active session presence and token validity [strix/interface/auth_cli.py:57]().
- `strix auth logout`: Clears saved session credentials from disk [strix/interface/auth_cli.py:58]().

Sources: `strix/interface/auth_cli.py:1-191`

---

## 4. Provider Routing Architecture

Title: "LLM Configuration and Header Injection Architecture"
```mermaid
graph TD
    NLSpace2[""Natural Language Space: Environment Variables STRIX_LLM & LLM_EXTRA_HEADERS""] --> CESpace6[""Code Entity Space: strix.config.loader.load_settings()""]
    CESpace6 --> CESpace7[""Code Entity Space: strix.config.models.configure_sdk_model_defaults()""]
    CESpace7 --> CESpace8[""Code Entity Space: litellm.headers / _openai_shared.get_default_openai_client()""]
```
Sources: `strix/config/loader.py:1-50`, `strix/config/models.py:1-60`, `tests/test_llm_extra_headers.py:41-74`

Title: "Detailed Configuration Flow"
```mermaid
graph TD
    Env["Environment Variables (STRIX_LLM, LLM_EXTRA_HEADERS)"] --> Loader["strix.config.loader:load_settings()"]
    Loader --> Settings["StrixSettings / LLMSettings"]
    Settings --> ConfigSDK["strix.config.models:configure_sdk_model_defaults()"]
    ConfigSDK --> LiteLLMCheck{"Is LiteLLM / Custom Base?"}
    LiteLLMCheck -->|Yes| SetLitellm["litellm.headers = LLM_EXTRA_HEADERS"]
    ConfigSDK -->|Native OpenAI| SetClient["_openai_shared.get_default_openai_client().default_headers"]
```
Sources: `strix/config/loader.py:1-50`, `strix/config/models.py:1-60`, `tests/test_llm_extra_headers.py:41-74`

Sources: `strix/config/loader.py:1-50`, `strix/config/models.py:1-60`, `tests/test_llm_extra_headers.py:41-74`

---

# Page: Tool System

# Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strix/tools/__init__.py](strix/tools/__init__.py)
- [strix/tools/todo/__init__.py](strix/tools/todo/__init__.py)

</details>



The tool system provides the interface through which autonomous agents interact with target environments, execute security testing routines, manage persistent state, and coordinate with each other. This page offers a high-level overview of the tool architecture, built-in tool catalog, proxy/browser tooling, and Model Context Protocol (MCP) integrations.

For deep technical details, see the child pages:
- [Tool Execution Architecture](#6.1) — Tool registration, schema coercion, bounded results, `output_store` spilling, nullish handling, and unknown-tool recovery.
- [Available Tools](#6.2) — Catalog of built-in tools: `shell`, `apply_patch`, `agent_browser`, `view_image`, `notes`, `todo`, `thinking`, `coverage`, `threat_model`, `web_search`, `respond`, `finish`, `reporting`, and `load_skill`.
- [HTTP Proxy and Browser Tooling](#6.3) — Caido-backed proxy tools and `caido_api` client, request/response inspection and replay, plus browser/Python exploit tooling skills.
- [MCP Integration](#6.4) — Model Context Protocol support: `mcp-servers.json` config, client/session/registry, supervised sessions, failure handling, and exposing MCP tools to agents.

---

## 6.1 Tool Execution Architecture

The tool execution plumbing transforms raw Python functions and SDK capabilities into structured tools that LLMs can reliably invoke. Handled primarily via `strix/agents/factory.py`, the system implements robust argument coercion for schema mismatches, result bounding to prevent context window overflow, error normalization to catch exceptions without crashing agent loops, and custom output spilling through `output_store` [strix/agents/factory.py:1-154]().

For detailed mechanics on tool registration, schema validation, and execution handling, see [Tool Execution Architecture](#6.1).

### Tool Transformation Flow

```mermaid
---
title: "Tool Transformation Flow"
---
flowchart TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NL["LLM Tool Call Request"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        FUNC["strix/agents/factory.py"]
        COERCE["_coerce_argument"]
        BOUND["_with_bounded_result"]
        ERR["_format_tool_error"]
        AGENT["SandboxAgent Execution"]
    end

    NL --> FUNC
    FUNC --> COERCE
    COERCE --> BOUND
    BOUND --> ERR
    ERR --> AGENT
```
Sources: [strix/agents/factory.py:112-154]()

---

## 6.2 Available Tools

Strix provides a comprehensive catalog of built-in tools organized into functional families. These span administrative orchestration (`create_agent`, `wait_for_agents`), filesystem and shell execution, knowledge management (`notes`, `todo`), reconnaissance (`web_search`, proxy tools), and formal vulnerability reporting (`create_vulnerability_report`) [strix/agents/factory.py:21-72](). Storage layers such as per-run notes and per-agent todos are backed by JSON stores [strix/tools/todo/__init__.py:1-1](), while reasoning primitives provide safe side-effect-free cognitive planning.

For a full reference guide to all built-in capabilities, see [Available Tools](#6.2).

### Tool Catalog Routing

```mermaid
---
title: "Tool Catalog Routing"
---
flowchart TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        REQ["Agent Tool Invocation"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        TODO["strix/tools/todo/__init__.py"]
        FACTORY["strix/agents/factory.py"]
    end

    REQ --> FACTORY
    FACTORY --> TODO
```
Sources: [strix/agents/factory.py:21-72](), [strix/tools/todo/__init__.py:1-1]()

---

## 6.3 HTTP Proxy and Browser Tooling

For web application assessment and dynamic vulnerability verification, Strix integrates proxy and browser capabilities. The proxy tooling relies on Caido-backed backend services and the `caido_api` client for capturing, inspecting, replaying traffic, and defining scope rules [strix/agents/factory.py:42-49](). Alongside browser automation tools (`agent_browser`), these primitives enable agents to interact with running web services, inspect DOM states, capture screenshots (`view_image`), and execute targeted web exploitation scripts.

For details on configuration and usage, see [HTTP Proxy and Browser Tooling](#6.3).

Sources: [strix/agents/factory.py:42-49]()

---

## 6.4 MCP Integration

To extend agent capabilities beyond the core tool catalog, Strix supports the Model Context Protocol (MCP). Configured via `mcp-servers.json`, the MCP subsystem manages client sessions, registries, and supervised execution loops [strix/agents/factory.py:32](). This allows agents to discover and invoke external MCP tools seamlessly while maintaining resilience against failures.

For implementation details and configuration schemas, see [MCP Integration](#6.4).

Sources: [strix/agents/factory.py:32]()

---

## Summary of Key Code Entities

| Symbol | File | Role |
|---|---|---|
| `build_strix_agent` | [strix/agents/factory.py:1]() | Assembles root and child agents with their complete tool suites. |
| `_with_bounded_result` | [strix/agents/factory.py:1]() | Caps tool outputs before they enter agent message histories. |
| `_coerce_argument` | [strix/agents/factory.py:1]() | Handles schema and type coercion for model inputs. |

Sources: [strix/agents/factory.py:1-154](), [strix/tools/__init__.py:1-11]()

---

# Page: Tool Execution Architecture

# Tool Execution Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strix/config/__init__.py](strix/config/__init__.py)
- [strix/tools/nullish.py](strix/tools/nullish.py)
- [strix/tools/output_store.py](strix/tools/output_store.py)
- [tests/test_agent_factory_shell.py](tests/test_agent_factory_shell.py)
- [tests/test_agent_factory_tool_arguments.py](tests/test_agent_factory_tool_arguments.py)
- [tests/test_notes.py](tests/test_notes.py)
- [tests/test_output_store.py](tests/test_output_store.py)
- [tests/test_tool_param_descriptions.py](tests/test_tool_param_descriptions.py)

</details>



## Purpose and Scope

This document specifies the architecture for executing security testing tools within Strix. It details how agent tools are registered, how argument schemas are coerced, how outputs are bounded and spilled to the workspace via `output_store` [strix/tools/output_store.py:1-7](), how nullish values are normalized [strix/tools/nullish.py:1-6](), and how runtime errors and unknown tools are handled to allow model self-correction [tests/test_agent_factory_tool_arguments.py:1-12]().

Sources: [strix/tools/output_store.py:1-166](), [strix/tools/nullish.py:1-23](), [tests/test_output_store.py:1-156]()

## Overview

The tool execution architecture bridges Natural Language Space (LLM model tool calls) and Code Entity Space (Python function handlers, sandboxed shells, and SDK toolsets). The agent factory intercepts tool invocations through wrapper layers that enforce argument shape safety, resolve nullish inputs, bound output lengths to protect the context window, spill oversized content to sandbox storage, and gracefully recover from execution or invocation errors.

Key mechanisms:
- **Registration and Tool Assembly**: `build_strix_agent` collects tools and attaches wrapping layers [tests/test_agent_factory_shell.py:113-118]().
- **Argument Coercion & Nullish Normalization**: `_with_coerced_arguments` [tests/test_agent_factory_tool_arguments.py:35-37]() and `is_nullish` [strix/tools/nullish.py:14-16]() clean up malformed or placeholder arguments.
- **Result Bounding**: `bound_text` [strix/tools/output_store.py:131-141]() enforces line and byte limits.
- **Output Spilling**: `bound_and_store` [strix/tools/output_store.py:143-166]() writes full outputs to `WORKSPACE_SPILL_DIR` (`/workspace/.tool-output`) [strix/tools/output_store.py:28]().
- **Unknown-Tool Recovery**: `tool_not_found_behavior="return_error_to_model"` passes unregistered tool names back to the model as an error message instead of crashing the run.

Sources: [strix/tools/output_store.py:1-166](), [strix/tools/nullish.py:1-23](), [tests/test_output_store.py:1-156](), [tests/test_agent_factory_tool_arguments.py:1-38]()

## Tool Registration and Wrapping Pipeline

Tools are registered when constructing agents. Before execution reaches the underlying `FunctionTool.on_invoke_tool` callback, decorators inject argument coercion, output bounding, and environment defaults (such as shell execution flags and maximum output tokens) [tests/test_agent_factory_shell.py:30-42]().

### Diagram: Natural Language to Code Entity Tool Invocation Pipeline
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        LLM["LLMModelToolCallOutput"]
    end

    subgraph "CodeEntitySpace"
        Coerce["_with_coerced_arguments"]
        NullCheck["strix.tools.nullish.is_nullish"]
        BoundRes["_with_bounded_result"]
        FormatErr["_format_tool_error"]
    end

    subgraph "RuntimeExecutionSpace"
        Invoke["agents.tool.FunctionTool.on_invoke_tool"]
        Store["strix.tools.output_store.bound_and_store"]
        Spill["strix.tools.output_store.WORKSPACE_SPILL_DIR"]
    end

    LLM --> Coerce
    Coerce --> NullCheck
    NullCheck --> BoundRes
    BoundRes --> Invoke
    Invoke -- "Success" --> Store
    Invoke -- "Exception" --> FormatErr
    Store -- "Exceeds limits" --> Spill
```
Sources: [strix/tools/output_store.py:1-166](), [tests/test_agent_factory_shell.py:30-68](), [tests/test_agent_factory_tool_arguments.py:16-38]()

## Schema Coercion and Nullish Handling

Language models frequently pass parameters with incorrect types (e.g., passing a JSON-serialized string where an array or object is expected, or submitting string placeholders like `"null"` or `"none"` for optional filter fields) [tests/test_agent_factory_tool_arguments.py:49-115](). Strix normalizes these inputs dynamically.

- **Structured Decoding**: `_decode_structured` parses string-encoded JSON payloads when the schema mandates an `array` or `object`, defaulting to empty containers `[]` or `{}` if the string is blank [tests/test_agent_factory_tool_arguments.py:63-115]().
- **Nullish Normalization**: `is_nullish` [strix/tools/nullish.py:14-16]() and `clean_optional` [strix/tools/nullish.py:19-23]() identify strings like `"null"`, `"none"`, `"nil"`, or `"undefined"` [strix/tools/nullish.py:11]() and convert them to Python `None` when parameters are optional or nullable [tests/test_agent_factory_tool_arguments.py:161-192]().

Sources: [strix/tools/nullish.py:1-23](), [tests/test_agent_factory_tool_arguments.py:1-195]()

## Bounded Results and Output Store Spilling

To prevent context window exhaustion from voluminous command outputs (such as large directory listings or file reads), results are processed through `bound_text` [strix/tools/output_store.py:131-141]() or `bound_and_store` [strix/tools/output_store.py:143-166]().

### Diagram: Output Bounding and Spilling Execution Flow
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ModelInput["AgentLoopContext"]
    end

    subgraph "CodeEntitySpace"
        BoundAndStore["strix.tools.output_store.bound_and_store"]
        HeadTail["_head_tail"]
        CheckSpill["SpillWriterRegistry"]
        FormatNotice["_WORKSPACE_SPILL_NOTICE"]
    end

    subgraph "SandboxRuntimeSpace"
        SpillDisk["WORKSPACE_SPILL_DIR"]
    end

    ModelInput --> BoundAndStore
    BoundAndStore --> HeadTail
    HeadTail -- "Small output" --> ModelInput
    HeadTail -- "Oversized output" --> CheckSpill
    CheckSpill -- "Writer available" --> SpillDisk
    SpillDisk --> FormatNotice
    FormatNotice --> ModelInput
```
Sources: [strix/tools/output_store.py:1-166](), [tests/test_output_store.py:1-156]()

- **Head/Tail Slicing**: `_head_tail` [strix/tools/output_store.py:76-124]() preserves the prefix and suffix lines of oversized outputs while calculating precise dropped line and byte counts.
- **Workspace Spilling**: When a `SpillWriter` is registered via `configure_spill_writer` [strix/tools/output_store.py:39-45](), full outputs are written to `/workspace/.tool-output/<id>.txt` [strix/tools/output_store.py:28](). The agent receives a concise preview containing head/tail lines and a notice with the file path, allowing subsequent inspection via shell tools like `grep`, `sed`, or `cat` [strix/tools/output_store.py:23-26]().

Sources: [strix/tools/output_store.py:1-166](), [tests/test_output_store.py:1-156]()

## Error Handling and Unknown-Tool Recovery

When tool execution raises an exception, the traceback and exception details are formatted into a string that is passed back to the model as the tool result. This prevents unhandled exceptions from crashing agent turns.

Additionally, Strix configures runs with tool-not-found recovery policies to handle unknown or hallucinated tool names (e.g., when a model invokes an unregistered tool). Instead of raising a fatal error, the unknown tool call is returned to the model as an error message, enabling the agent to self-correct on the next turn.

Sources: [strix/tools/output_store.py:1-166](), [strix/tools/nullish.py:1-23](), [tests/test_agent_factory_tool_arguments.py:1-12]()

---

# Page: Available Tools

# Available Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tools/overview.mdx](docs/tools/overview.mdx)
- [strix/interface/tui/internal/render/coverage_test.go](strix/interface/tui/internal/render/coverage_test.go)
- [strix/interface/tui/internal/render/threat_model.go](strix/interface/tui/internal/render/threat_model.go)
- [strix/interface/viewer/frontend/src/components/live/tool-renderers/ThreatModelRenderer.tsx](strix/interface/viewer/frontend/src/components/live/tool-renderers/ThreatModelRenderer.tsx)
- [strix/skills/coordination/root_agent.md](strix/skills/coordination/root_agent.md)
- [strix/tools/agent_browser/README.md](strix/tools/agent_browser/README.md)
- [strix/tools/apply_patch/README.md](strix/tools/apply_patch/README.md)
- [strix/tools/notes/tools.py](strix/tools/notes/tools.py)
- [strix/tools/shell/README.md](strix/tools/shell/README.md)
- [strix/tools/thinking/tool.py](strix/tools/thinking/tool.py)
- [strix/tools/threat_model/tools.py](strix/tools/threat_model/tools.py)
- [strix/tools/todo/tools.py](strix/tools/todo/tools.py)
- [strix/tools/view_image/README.md](strix/tools/view_image/README.md)
- [strix/tools/web_search/tool.py](strix/tools/web_search/tool.py)
- [tests/test_threat_model_tool.py](tests/test_threat_model_tool.py)
- [tests/test_todo.py](tests/test_todo.py)
- [tests/test_web_search.py](tests/test_web_search.py)

</details>



This page catalogs the built-in security testing, state management, and utility tools available to Strix agents. These tools serve as the primary execution mechanism through which agents interact with target systems, manage execution state, coordinate tasks, document security findings, and execute external intelligence gathering.

---

## Tool Architecture and Execution Model

Strix employs a capability-based tool system where tools are injected into the agent's context based on the runtime environment (Sandbox vs. Local). Tools are defined as asynchronous functions decorated with the `@function_tool` decorator [strix/tools/finish/tool.py:138-139](). 

### Tool System Data Flow
The following diagram illustrates how an agent's natural language intent is transformed into executable code, bridging the gap between the LLM's reasoning and underlying system calls.

**Agent-to-Code Tool Execution Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space (LLM)"]
        Intent[""I need to check system files or records""]
        XML[""&lt;tool_code&gt;exec_command(cmd='cat /etc/passwd')&lt;/tool_code&gt;""]
    end

    subgraph "StrixOrchestration" ["Strix Orchestration (Python)"]
        Parser[""strix.agents.base.BaseAgent.parse_tool_invocations""]
        Executor[""strix.agents.base.BaseAgent.execute_tool""]
        Wrapper[""agents.RunContextWrapper""]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space (Implementation)"]
        Shell[""agents.sandbox.capabilities.tools.shell_tool.ShellTool""]
        Notes[""strix.tools.notes.tools.hydrate_notes_from_disk""]
        Todo[""strix.tools.todo.tools.hydrate_todos_from_disk""]
        ThreatModel[""strix.tools.threat_model.tools.get_threat_model""]
    end

    subgraph "RuntimeEnvironment" ["Runtime Environment"]
        Local[""Local High-Privilege Runtime""]
        Sandbox[""Docker Sandbox (Exploitation/Shell)""]
        ToolServer[""strix.runtime.tool_server.HTTP_API""]
    end

    Intent --> XML
    XML --> Parser
    Parser --> Executor
    Executor --> Wrapper
    Wrapper --> Shell
    Wrapper --> Notes
    Wrapper --> Todo
    Wrapper --> ThreatModel

    Shell --> ToolServer
    Local --- Wrapper
```
Sources: [strix/tools/finish/tool.py:138-145](), [strix/tools/notes/tools.py:32-44](), [strix/tools/todo/tools.py:41-75](), [strix/tools/threat_model/tools.py:139-156]()

---

## Core Execution & Interaction Tools

### 1. Shell Execution (`exec_command` & `write_stdin`)
The primary tool for shell-based interaction within the sandbox. It allows for executing arbitrary CLI tools (`nmap`, `ffuf`, `python3`, etc.) [strix/skills/tooling/python.md:8-12]().
*   `write_stdin` streams input into a running process started with `tty=true` [strix/tools/shell/README.md:8-24]().
*   Traffic is automatically routed through the Caido proxy via environment variables [strix/tools/shell/README.md:30-32]().
*   Implemented via upstream `agents.sandbox.capabilities.tools.shell_tool.ShellTool` [strix/tools/shell/README.md:25-26]().

### 2. File Patching (`apply_patch`)
Modifies source files and configuration items within the sandbox environment using structured patch blocks [strix/tools/apply_patch/README.md:1-8]().

### 3. Browser Control (`agent_browser`)
Headless browser automation tool wrapping Chromium for web application mapping, UI inspection, and DOM interaction [strix/tools/agent_browser/README.md:1-8]().

### 4. Image Viewing (`view_image`)
Loads screenshots generated during browser sessions from `/workspace/.agent-browser-screenshots/` and delivers them as image content blocks for vision-capable models via `ViewImageTool` [strix/tools/view_image/README.md:1-17]().

### 5. User Interaction (`respond`)
Enables agents to send direct interactive prompts or queries back to the human operator during execution [tests/test_respond_to_user.py:1-15]().

Sources: [strix/tools/shell/README.md:1-32](), [strix/tools/apply_patch/README.md:1-10](), [strix/tools/agent_browser/README.md:1-12](), [strix/tools/view_image/README.md:1-17](), [tests/test_respond_to_user.py:1-15]()

---

## State, Reasoning & Memory Tools

### 1. Notes Storage (`notes`)
Per-run persistent scratchpad mirrored to `{state_dir}/notes.json` [strix/tools/notes/tools.py:1-30](). Hydrated via `hydrate_notes_from_disk` [strix/tools/notes/tools.py:55-84]() and supports category filtering (`general`, `findings`, `methodology`, `questions`, `plan`, `wiki`) and authorship tracking [strix/tools/notes/tools.py:24-44]().

### 2. Todo System (`todo`)
Per-agent task lists mirrored to `{state_dir}/todos.json` [strix/tools/todo/tools.py:1-43]() and initialized via `hydrate_todos_from_disk` [strix/tools/todo/tools.py:41-75](). Tasks are prioritized (`critical`, `high`, `normal`, `low`) and automatically sorted by status and priority rank [strix/tools/todo/tools.py:20-32]().

### 3. Thinking Tool (`thinking`)
Records private chain-of-thought notes via `think` with no external side effects, aiding in complex multi-step planning and tool output analysis [strix/tools/thinking/tool.py:10-37]().

### 4. Threat Modeling (`threat_model`)
Run-scoped threat models (`get_threat_model`, `save_threat_model`, `amend_threat_model`) defining attacker identity, trust boundaries, and attack surfaces [strix/tools/threat_model/tools.py:1-59](). Models are keyed by a normalized target identity derived through `_target_identity` and support attributed subagent addenda [strix/tools/threat_model/tools.py:139-157]().

### 5. Coverage Tracking (`coverage`)
Records tested assets, risk classes, and evaluation outcomes (`record_coverage`, `update_coverage`, `list_coverage`) to ensure negative space and coverage gaps are tracked before scan completion [strix/tools/finish/tool.py:96-135]().

### 6. Skill Loading (`load_skill`)
Dynamically loads internal knowledge packs and skill documentation from `strix/skills` into the agent's active execution context.

Sources: [strix/tools/notes/tools.py:1-84](), [strix/tools/todo/tools.py:1-75](), [strix/tools/thinking/tool.py:10-37](), [strix/tools/threat_model/tools.py:1-157](), [strix/tools/finish/tool.py:96-135]()

---

## Search & External Intelligence Tools

### 1. Web Search (`web_search`)
Real-time security research capability integrating Perplexity (`sonar-reasoning-pro`) or Exa API [strix/tools/web_search/tool.py:1-63](). Provider selection is resolved through `_resolve_provider` [strix/tools/web_search/tool.py:164-184]().
*   Applies a specialized system prompt `_SYSTEM_PROMPT` prioritizing CVE details, CVSS scores, exploit PoCs, and Kali-compatible instructions [strix/tools/web_search/tool.py:24-46]().

Sources: [strix/tools/web_search/tool.py:1-184](), [tests/test_web_search.py:37-63]()

---

## Completion & Reporting Tools

### 1. Vulnerability Reporting (`reporting`)
Files validated findings through `create_vulnerability_report` and `update_vulnerability_report`, enforcing CVE/CWE format verification and computing CVSS v3 vectors [strix/tools/reporting/tool.py:1-145]().

### 2. Scan Finalization (`finish`)
Terminates the scan via `finish_scan` (root-agent only), persisting the customer-facing narrative sections (executive summary, methodology, technical analysis, recommendations) and performing pre-flight coverage verification [strix/tools/finish/tool.py:18-162](). Subagents use `agent_finish` to signal completion.

**Reporting and Completion Execution Flow**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace" ["Natural Language Space (LLM)"]
        Finding[""Identified SQLi vulnerability in input""]
        FinishIntent[""Testing complete, compile report""]
    end

    subgraph "StrixOrchestration" ["Strix Orchestration (Python)"]
        ReportTool[""strix.tools.reporting.tool.create_vulnerability_report""]
        FinishTool[""strix.tools.finish.tool.finish_scan""]
        State[""strix.report.state.get_global_report_state""]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space (Implementation)"]
        Coverage[""strix.tools.coverage.tools.get_coverage_entries""]
        Summary[""strix.tools.finish.tool._coverage_summary""]
    end

    Finding --> ReportTool
    FinishIntent --> FinishTool
    ReportTool --> State
    FinishTool --> Coverage
    Coverage --> Summary
    Summary --> State
```
Sources: [strix/tools/reporting/tool.py:1-145](), [strix/tools/finish/tool.py:18-162]()

---

# Page: HTTP Proxy and Browser Tooling

# HTTP Proxy and Browser Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [containers/Dockerfile](containers/Dockerfile)
- [containers/docker-entrypoint.sh](containers/docker-entrypoint.sh)
- [docs/tools/proxy.mdx](docs/tools/proxy.mdx)
- [strix/runtime/caido_bootstrap.py](strix/runtime/caido_bootstrap.py)
- [strix/skills/tooling/agent_browser.md](strix/skills/tooling/agent_browser.md)
- [strix/skills/tooling/python.md](strix/skills/tooling/python.md)
- [strix/tools/proxy/caido_api.py](strix/tools/proxy/caido_api.py)
- [strix/tools/proxy/tools.py](strix/tools/proxy/tools.py)
- [tests/test_proxy_client.py](tests/test_proxy_client.py)

</details>



This page details the implementation of Caido-backed HTTP proxy tools, the `caido_api` client architecture, request/response inspection and replay plumbing, and the browser/Python exploit tooling skills available within the Strix agent sandbox.

---

## Purpose and Scope

Strix integrates [Caido](https://caido.io) as an in-container security proxy sidecar [docs/tools/proxy.mdx](). All sandbox browser and command-line traffic is routed through Caido via environment variables (`HTTP_PROXY`), granting agents and scripts complete visibility and manipulation capabilities over HTTP/HTTPS traffic. 

The proxy tooling system comprises:
- **Proxy Sidecar Bootstrap**: Concurrent container initialization and client connection management via `CaidoBootstrapHandle` [strix/runtime/caido_handle.py]() and `bootstrap_caido` [strix/runtime/caido_bootstrap.py]().
- **Shared Caido API Client**: Lock-serialized GraphQL transport wrapper (`caido_api.py`) preventing transport collision races [strix/tools/proxy/caido_api.py]().
- **Host-Side Agent Tools**: `@function_tool` wrappers exposing HTTPQL filtering, request listing, and inspection to agents [strix/tools/proxy/tools.py]().
- **Request Replay & Framing**: Raw request construction (`build_raw_request`) handling dynamic `Content-Length` and `Transfer-Encoding` adjustments [strix/tools/proxy/caido_api.py]().
- **Sandbox Exploit & Tooling Skills**: Specialized markdown skill playbooks (`python.md`, `agent_browser.md`, `katana.md`, `httpx.md`, `ffuf.md`) guiding agent execution in the sandbox [strix/skills/tooling/python.md](), [strix/skills/tooling/agent_browser.md](), [strix/skills/tooling/katana.md]().

Sources: `docs/tools/proxy.mdx` [docs/tools/proxy.mdx](), `strix/runtime/caido_handle.py` [strix/runtime/caido_handle.py](), `strix/runtime/caido_bootstrap.py` [strix/runtime/caido_bootstrap.py](), `strix/tools/proxy/caido_api.py` [strix/tools/proxy/caido_api.py](), `strix/tools/proxy/tools.py` [strix/tools/proxy/tools.py](), `strix/skills/tooling/python.md` [strix/skills/tooling/python.md](), `strix/skills/tooling/agent_browser.md` [strix/skills/tooling/agent_browser.md]()

---

## 1. Caido Proxy Sidecar and Bootstrap Architecture

The Caido CLI runs as an in-container sidecar listening on `127.0.0.1:48080` inside the Docker sandbox [containers/docker-entrypoint.sh:41-47](). Because guest-side polling and project creation take a few seconds, Strix decouples proxy bring-up from scan startup using `CaidoBootstrapHandle` [strix/runtime/caido_handle.py]() and `bootstrap_caido` [strix/runtime/caido_bootstrap.py:81-115]().

### Bootstrap Lifecycle and Code Mapping

The following diagram bridges natural language execution stages to specific code symbols within the bootstrap and runtime package.

```mermaid
graph TD
    Start["ScanExecutionStart"] --> LaunchContainer["SpawnSandboxContainer"]
    LaunchContainer --> StartBootstrap["Schedule bootstrap_caido() Task"]
    StartBootstrap --> WrapHandle["Wrap in CaidoBootstrapHandle"]
    WrapHandle --> ReturnSession["Return Sandbox Session Immediately"]
    
    subgraph CodeEntitySpace ["Code Entity Implementation Space"]
        StartBootstrap --> LoginGuest["_login_as_guest() in caido_bootstrap.py"]
        LoginGuest --> CheckReady["HTTP 200/400 GraphQL Check"]
        CheckReady --> ConnectClient["Client.connect() via caido_sdk_client"]
        ConnectClient --> CreateProj["client.project.create()"]
        CreateProj --> SelectProj["client.project.select(project.id)"]
    end

    ReturnSession --> FirstToolCall["First Proxy Tool Call / _ctx_client()"]
    FirstToolCall --> AwaitHandle["await handle.get()"]
    SelectProj --> AwaitHandle
    AwaitHandle --> ExecuteProxyCall["Execute GraphQL Request"]
```
*Figure 1: Concurrent Caido bootstrap lifecycle mapping `CaidoBootstrapHandle` [strix/runtime/caido_handle.py]() to `bootstrap_caido` [strix/runtime/caido_bootstrap.py]() and `_login_as_guest` [strix/runtime/caido_bootstrap.py:32-78]().*

Sources: `strix/runtime/caido_bootstrap.py` [strix/runtime/caido_bootstrap.py:32-115](), `containers/docker-entrypoint.sh` [containers/docker-entrypoint.sh:41-48]()

---

## 2. Caido API Client and Transport Serialization

The Caido GraphQL SDK client relies on a transport connection that is **not concurrency-safe**; parallel calls raise a `"Transport is already connected"` or collision error [strix/tools/proxy/caido_api.py:107-120](). 

To ensure task safety, `caido_api.py` and `tools.py` employ module-level locks (`_CLIENT_LOCK`, `_CAIDO_CALL_LOCK`) [strix/tools/proxy/caido_api.py:43](), [strix/tools/proxy/tools.py:51]().

### Client Management Functions

| Function / Symbol | File Path | Role |
|-------------------|-----------|------|
| `get_client()` | `strix/tools/proxy/caido_api.py` | Retrieves or initializes the cached singleton Caido client under `_CLIENT_LOCK` [strix/tools/proxy/caido_api.py:92-105](). |
| `call_with_client(fn)` | `strix/tools/proxy/caido_api.py` | Serializes sandbox-side script calls to the Caido client via `_CLIENT_LOCK` [strix/tools/proxy/caido_api.py:107-120](). |
| `_call(client, fn)` | `strix/tools/proxy/tools.py` | Serializes host-side tool calls through `_CAIDO_CALL_LOCK` [strix/tools/proxy/tools.py:66-70](). |
| `_ctx_client(ctx)` | `strix/tools/proxy/tools.py` | Resolves the client or `CaidoBootstrapHandle` from the run context wrapper [strix/tools/proxy/tools.py:54-63](). |

```mermaid
graph TD
    AgentToolCall["AgentCallsProxyTool"] --> GetCtxClient["_ctx_client(ctx)"]
    GetCtxClient --> CheckHandle{"Client or CaidoBootstrapHandle?"}
    CheckHandle -- "CaidoBootstrapHandle" --> AwaitHandle["await handle.get()"]
    CheckHandle -- "Direct Client" --> AcquireLock["Acquire _CAIDO_CALL_LOCK"]
    AwaitHandle --> AcquireLock
    AcquireLock --> RunGraphql["Execute caido_api._call() with Fn"]
    RunGraphql --> ReleaseLock["Release Lock & Return Result"]
```
*Figure 2: Serialization flow for proxy tool invocations across host and sandbox boundaries linking `_ctx_client` [strix/tools/proxy/tools.py:54-63]() and `_call` [strix/tools/proxy/tools.py:66-70]().*

Sources: `strix/tools/proxy/caido_api.py` [strix/tools/proxy/caido_api.py:92-120](), `strix/tools/proxy/tools.py` [strix/tools/proxy/tools.py:54-70](), `tests/test_proxy_client.py` [tests/test_proxy_client.py:108-144]()

---

## 3. Host-Side Proxy Tools Catalog

Agents interact with the Caido proxy via `@function_tool` decorators defined in `strix/tools/proxy/tools.py` [strix/tools/proxy/tools.py:140-141]().

### Key Host-Side Tools

- **`list_requests`**: Queries captured HTTP traffic using Caido's HTTPQL filter syntax. Supports integer fields (`resp.code.eq:200`), text fields (`req.method.eq:"POST"`, `req.path.cont:"/api/"`), and cursor-based pagination (`first`, `after`) [strix/tools/proxy/tools.py:141-190]().
- **`view_request`**: Fetches full request and response raw bytes for a given `request_id`.
- **`repeat_request`**: Replays a captured request with explicit modifications (URL, headers, body, cookies).
- **`list_sitemap`** / **`view_sitemap_entry`**: Explores the discovered endpoint tree structure.
- **`scope_rules`**: Manages allowlists and denylists for Caido scopes.

Sources: `strix/tools/proxy/tools.py` [strix/tools/proxy/tools.py:140-190]()

---

## 4. Request Replay and Framing Header Handling

When replaying or modifying requests via `repeat_request` or `build_raw_request`, framing headers require special handling to prevent protocol desyncs or target truncation [strix/tools/proxy/caido_api.py:173-200]().

### Replay Data Flow & Framing Adjustments

```mermaid
graph TD
    InputReq["Original Captured Request & Body"] --> Modify["Apply Modifications via repeat_request()"]
    Modify --> CheckBody["Inspect New Body Length in build_raw_request()"]
    CheckBody --> DropStale["Drop Stale Framing Headers: Content-Length & Transfer-Encoding"]
    DropStale --> RecomputeLen{"Is Body Non-Empty?"}
    RecomputeLen -- "Yes" --> SetContentLen["Set Content-Length: len(body.encode('utf-8'))"]
    RecomputeLen -- "No" --> OmitLen["Omit Content-Length Header"]
    SetContentLen --> EmitRaw["Emit ConnectionInfoInput & Raw Bytes"]
    OmitLen --> EmitRaw
```
*Figure 3: Raw request construction and framing header sanitization in `build_raw_request` [strix/tools/proxy/caido_api.py:173-200]().*

Sources: `strix/tools/proxy/caido_api.py` [strix/tools/proxy/caido_api.py:173-200](), `tests/test_proxy_client.py` [tests/test_proxy_client.py:155-197]()

---

## 5. Sandbox Python and Browser Exploit Tooling Skills

Sandbox agents are equipped with specialized skill playbooks (`strix/skills/tooling/`) that provide patterns for script writing, proxy automation, and browser interactions [strix/skills/tooling/python.md](), [strix/skills/tooling/agent_browser.md]().

### Pre-installed Sandbox Libraries & Environment
The sandbox Python environment resides at `/app/.venv` [strix/skills/tooling/python.md:95](). Pre-installed packages available for exploit scripts include:
- `requests`, `httpx` [strix/skills/tooling/python.md:98]()
- `beautifulsoup4` (`bs4`), `lxml` [strix/skills/tooling/python.md:98]()
- `pyjwt` (`jwt`), `cryptography` [strix/skills/tooling/python.md:98-99]()

### Python Caido Integration
Scripts running inside the sandbox import the baked-in `caido_api` module to query traffic, inspect endpoints, or automate replays:

```python
import asyncio
from caido_api import list_requests, repeat_request, view_request

async def main():
    posts = await list_requests(
        httpql_filter='req.method.eq:"POST" AND req.path.cont:"/api/"',
        first=50,
    )
    for edge in posts.edges:
        req_id = edge.node.request.id
        await repeat_request(req_id, modifications={"body": '{"test": true}'})

asyncio.run(main())
```

### Agent Browser CLI Tooling (`agent-browser`)
Headless Chromium automation is managed via the `agent-browser` CLI tool, invoked through `exec_command` [strix/skills/tooling/agent_browser.md:15-20](). 
- **Accessibility Tree Snapshotting**: Generates compact `@eN` references (`agent-browser snapshot -i`), reducing token overhead to ~200-400 tokens per page view [strix/skills/tooling/agent_browser.md:11-13]().
- **Proxy Routing**: Automatically routes browser traffic through Caido via preconfigured `HTTP_PROXY` and `HTTPS_PROXY` variables, excluding localhost CDP traffic (`NO_PROXY=localhost,127.0.0.1`) [strix/skills/tooling/agent_browser.md:16-20]().
- **Session Isolation**: Because browser sessions are shared globally by default, agents must pass `--session <agent-name>` on every command to maintain isolated profiles and state [strix/skills/tooling/agent_browser.md:62-74]().

Sources: `strix/skills/tooling/python.md` [strix/skills/tooling/python.md:1-109](), `strix/skills/tooling/agent_browser.md` [strix/skills/tooling/agent_browser.md:1-174](), `containers/Dockerfile` [containers/Dockerfile:111-136]()

---

# Page: MCP Integration

# MCP Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strix/agents/prompts/scope.jinja](strix/agents/prompts/scope.jinja)
- [strix/core/runner.py](strix/core/runner.py)
- [strix/tools/mcp/__init__.py](strix/tools/mcp/__init__.py)
- [strix/tools/mcp/agent_tools.py](strix/tools/mcp/agent_tools.py)
- [strix/tools/mcp/client.py](strix/tools/mcp/client.py)
- [strix/tools/mcp/config.py](strix/tools/mcp/config.py)
- [strix/tools/mcp/failures.py](strix/tools/mcp/failures.py)
- [strix/tools/mcp/registry.py](strix/tools/mcp/registry.py)
- [strix/tools/mcp/session.py](strix/tools/mcp/session.py)
- [tests/test_mcp_client.py](tests/test_mcp_client.py)
- [tests/test_mcp_resilience.py](tests/test_mcp_resilience.py)
- [tests/test_runner_mcp.py](tests/test_runner_mcp.py)
- [tests/test_runner_root_prompt.py](tests/test_runner_root_prompt.py)

</details>



## Purpose and Scope

This page documents the Model Context Protocol (MCP) support in Strix. Strix implements an MCP client architecture that enables agents to discover and invoke tools hosted on external MCP servers via Streamable HTTP or local Stdio transports. Rather than loading every tool schema into the agent's system prompt upfront, Strix utilizes a generic dispatch model (`list_mcps`, `search_mcp_tools`, `get_mcp_tool_schema`, `call_mcp`, and compatibility fallback `describe_mcp`) managed through a per-run registry, dedicated supervising session tasks for fault containment, and robust failure classification.

Sources: `[strix/tools/mcp/__init__.py:1-75]`, `[strix/tools/mcp/agent_tools.py:1-173]`

---

## Configuration Schema and Loading

MCP connections are configured using Pydantic models defined in `strix/tools/mcp/config.py`. Each connection requires a unique `name`, a transport type (`http` or `stdio`), and transport-specific parameters (`url` or `command`).

```mermaid
graph TD
    title "MCP Connection Configuration Schema"
    McpConnectionConfig["McpConnectionConfig strix/tools/mcp/config.py"] --> BearerAuth["BearerAuth strix/tools/mcp/config.py"]
    McpConnectionConfig --> HttpTrans["Transport: http url, http_timeout_seconds, sse_read_timeout_seconds"]
    McpConnectionConfig --> StdioTrans["Transport: stdio command, args, env"]
    McpConnectionConfig --> AllowedTools["Allowed Tools Filter allowed_tools"]
    McpConnectionConfig --> Limits["Limits and Timeouts max_concurrent_calls, session_timeout_seconds"]
```

Sources: `[strix/tools/mcp/config.py:1-92]`, `[strix/tools/mcp/loader.py:1-40]`

The configuration enforces strict extra-field rejection (`extra="forbid"`) and validates transport requirements `[strix/tools/mcp/config.py:30-92]`:
- **HTTP Transport**: Requires a valid `url` `[strix/tools/mcp/config.py:87-89]`. Authentication tokens are wrapped in `BearerAuth` and sent via `Authorization: Bearer <token>` headers `[strix/tools/mcp/config.py:18-28]`.
- **Stdio Transport**: Requires an executable `command`, optional argument lists (`args`), and environment variables (`env`) `[strix/tools/mcp/config.py:52-59]`.
- **Tool Allowlist**: `allowed_tools` restricts accessible tools when specified; otherwise, all server-listed tools are exposed `[strix/tools/mcp/config.py:61-64]`.

Sources: `[strix/tools/mcp/config.py:30-92]`

---

## Client Connection and Transports

The client layer (`strix/tools/mcp/client.py`) constructs SDK servers and establishes connections. It provides specialized wrappers such as `_QuietMCPServerStdio` to intercept subprocess `stderr` output (preventing server startup banners from corrupting the TUI interface) `[strix/tools/mcp/client.py:93-121]`.

HTTP servers are initialized with an `httpx_client_factory` that injects an `HttpStatusRecorder` into response event hooks to track non-success HTTP status codes without retaining sensitive request payloads `[strix/tools/mcp/client.py:155-176]`, `[strix/tools/mcp/failures.py:131-150]`.

```mermaid
graph TD
    title "Client Connection Architecture and Transport Building"
    connect_mcp_servers["connect_mcp_servers strix/tools/mcp/client.py"] --> _build_server["_build_server strix/tools/mcp/client.py"]
    _build_server --> T_HTTP["MCPServerStreamableHttp"]
    _build_server --> T_STDIO["_QuietMCPServerStdio"]
    T_HTTP --> HttpStatusRecorder["HttpStatusRecorder strix/tools/mcp/failures.py"]
    T_STDIO --> SupervisedMcpSession["SupervisedMcpSession strix/tools/mcp/session.py"]
    T_HTTP --> SupervisedMcpSession
```

Sources: `[strix/tools/mcp/client.py:1-178]`, `[strix/tools/mcp/failures.py:131-150]`

---

## Supervised Sessions and Task Isolation

To prevent background transport failures (e.g., HTTP 403 or connection drops in underlying `anyio` task groups) from killing the main agent execution loop, Strix encapsulates each MCP connection within a `SupervisedMcpSession` (`strix/tools/mcp/session.py`) `[strix/tools/mcp/session.py:1-44]`.

```mermaid
graph TD
    title "Supervised Session Isolation Lifecycle"
    AgentCall["Agent Call / List Tools"] --> Queue["Job Queue"]
    Queue --> Task["Dedicated Supervising asyncio.Task"]
    Task --> Connect["Server connect / Call Scope"]
    Connect -->|"Background Error"| Capture["Captured in Supervising Task Only"]
    Capture -->|"Isolation"| Main["Main Agent Loop Unaffected"]
```

Sources: `[strix/tools/mcp/session.py:1-156]`

Key architectural benefits of `SupervisedMcpSession`:
- **Containment**: Transport cancel scopes are entered on a dedicated supervising task. Failures cancel only that session's task rather than propagating to the main execution engine `[strix/tools/mcp/session.py:20-23]`.
- **Co-located Teardown**: `connect()` and `cleanup()` execute on the same task, avoiding cross-task cancellation errors `[strix/tools/mcp/session.py:24-25]`.
- **Queue-Based Dispatch**: Agents interact via asynchronous jobs passed over a queue, receiving fallback error values instead of raw cancellations `[strix/tools/mcp/session.py:26-29]`.

Sources: `[strix/tools/mcp/session.py:20-29]`

---

## Failure Classification and Resilience

Failures encountered during MCP calls or session establishment are analyzed by `classify()` in `strix/tools/mcp/failures.py` `[strix/tools/mcp/failures.py:119-129]`. Errors are mapped into discrete `FailureKind` categories: `auth`, `permission`, `rate_limit`, `server`, `transport`, `timeout`, `protocol`, and `unknown` `[strix/tools/mcp/failures.py:16-18]`.

- **Retry Discipline**: Non-fatal categories (like `rate_limit`, `server`, and `timeout`) trigger automatic retries utilizing exponential backoff with jitter (`_retry_delay`) `[strix/tools/mcp/session.py:98-103]` and parsed `Retry-After` headers (supporting both integer seconds and HTTP date formats) `[strix/tools/mcp/failures.py:49-63]`.
- **Quarantine and Retirement**: Persistent server errors result in temporary connection quarantine, while authentication failures (`401`) permanently retire the connection `[strix/tools/mcp/session.py:33-37]`.

Sources: `[strix/tools/mcp/failures.py:1-150]`, `[strix/tools/mcp/session.py:33-37]`

---

## Exposing MCP Tools to Agents

Rather than registering separate SDK tools for every remote capability, Strix exposes a generic discovery and dispatch toolset defined in `strix/tools/mcp/agent_tools.py` `[strix/tools/mcp/agent_tools.py:1-23]`:

1. `list_mcps`: Returns available connections, IDs, descriptions, and tool counts without schemas `[strix/tools/mcp/agent_tools.py:63-89]`.
2. `search_mcp_tools`: Searches a connection's tools using a capability query and returns a ranked candidate set `[strix/tools/mcp/agent_tools.py:147-173]`.
3. `get_mcp_tool_schema`: Fetches the exact input JSON schema for a single specific tool `[strix/tools/mcp/agent_tools.py:1-50]`.
4. `call_mcp`: Executes a specific tool on a remote connection using provided JSON arguments `[strix/tools/mcp/agent_tools.py:1-50]`.
5. `describe_mcp`: Returns a connection's full tool catalog as a compatibility fallback when targeted search is insufficient `[strix/tools/mcp/agent_tools.py:92-119]`.

```mermaid
graph TD
    title "Natural Language Space to Code Entity Space: MCP Tool Discovery and Dispatch"
    NL1["\"What tools can I reach?\""] --> C1["strix/tools/mcp/agent_tools.py:list_mcps"]
    NL2["\"Search for file read tools\""] --> C2["strix/tools/mcp/agent_tools.py:search_mcp_tools"]
    NL3["\"Get schema for read_file\""] --> C3["strix/tools/mcp/agent_tools.py:get_mcp_tool_schema"]
    NL4["\"Run read_file with args\""] --> C4["strix/tools/mcp/agent_tools.py:call_mcp"]
    C1 --> McpRegistry["strix/tools/mcp/registry.py:McpRegistry"]
    C2 --> McpRegistry
    C3 --> McpRegistry
    C4 --> McpRegistry
    McpRegistry --> SupervisedMcpSession["strix/tools/mcp/session.py:SupervisedMcpSession"]
```

Sources: `[strix/tools/mcp/agent_tools.py:1-173]`, `[strix/tools/mcp/registry.py:1-40]`, `[strix/tools/mcp/session.py:1-156]`

---

## Run Integration and Status Sinking

Top-level scan orchestration initializes MCP servers, populates the `McpRegistry`, and persists connection health statuses `[tests/test_runner_mcp.py:1-184]`. 

- **Startup Summary**: Logs connected server counts and aggregated tool statistics `[tests/test_runner_mcp.py:73-107]`.
- **Status Persistence**: Writes non-secret connection status rosters (name, provider, tool count, health state) to `run.json` via `_persist_mcp_status` so that viewer dashboards and TUI interfaces can poll connection telemetry without exposing bearer tokens `[tests/test_runner_mcp.py:147-184]`.

```mermaid
graph TD
    title "Natural Language Space to Code Entity Space: Scan Runner and MCP Status Persistence"
    NL_RUN["\"Execute autonomous penetration test scan\""] --> Code_Runner["strix/core/runner.py:run_strix_scan"]
    Code_Runner --> Code_Attach["strix/tools/mcp/client.py:attach_mcp_requests"]
    Code_Attach --> Code_Registry["strix/tools/mcp/registry.py:McpRegistry"]
    Code_Registry --> Code_Persist["strix/core/runner.py:_persist_mcp_status"]
    Code_Persist --> RunJson["run.json"]
```

Sources: `[strix/core/runner.py:86-148]`, `[tests/test_runner_mcp.py:1-184]`, `[strix/tools/mcp/client.py:1-178]`, `[strix/tools/mcp/registry.py:1-50]`

---

# Page: Runtime Environment

# Runtime Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/usage/instructions.mdx](docs/usage/instructions.mdx)
- [strix/runtime/deferred_session.py](strix/runtime/deferred_session.py)
- [strix/runtime/session_manager.py](strix/runtime/session_manager.py)
- [tests/test_deferred_session.py](tests/test_deferred_session.py)
- [tests/test_local_sources.py](tests/test_local_sources.py)
- [tests/test_session_entries.py](tests/test_session_entries.py)

</details>



## Purpose and Scope

The Runtime Environment provides isolated, instrumented containerized sandboxes in which autonomous security agents execute tools, interact with targets, and analyze results. Strix leverages the `openai-agents` SDK runtime abstraction, augmenting it with customized client implementations, bind-mount session management, specialized Kali Linux container images, and in-container proxy sidecars [strix/runtime/__init__.py:1](), [strix/runtime/backends.py:1-55](). 

This page serves as a high-level overview of the containerized sandbox infrastructure. For deeper technical details, refer to the following child pages:
- For session creation, caching, bind mounts vs. manifest uploads, protected metadata, extra workspace files, and backend registry, see [Sandbox Session Manager](#7.1).
- For container creation, raw-socket capabilities, networks, port resolution, resource and log limits, and deletion policies, see [Docker Sandbox Client](#7.2).
- For container image tooling (`containers/Dockerfile` and `containers/docker-entrypoint.sh`), entrypoint scripts, certificate trust, and environment bootstrap, see [Sandbox Container Image](#7.3).
- For the in-container proxy sidecar startup (`caido_bootstrap` and `caido_handle`), proxy environment variables, and client lifecycle, see [Caido Proxy Sidecar](#7.4).

Sources: [strix/runtime/__init__.py:1](), [strix/runtime/backends.py:1-55]()

---

## High-Level Architecture

Strix coordinates scans by provisioning an isolated runtime container per run [strix/runtime/backends.py:20-50](). Within this environment, security tools, headless browsers (`agent-browser`), and agent processes operate under strict resource and network controls [strix/runtime/docker_client.py:69-111](). All HTTP/HTTPS communications are automatically intercepted by an in-container Caido proxy sidecar for traffic inspection and analysis [containers/docker-entrypoint.sh:20-118]().

The following diagram bridges natural language descriptions to the underlying code entities that implement the runtime environment.

**Runtime Component-to-Code Entity Mapping**

```mermaid
graph TB
    subgraph "Host Control Plane"
        SM["SessionManager"]
        BE["BackendRegistry"]
        DC["StrixDockerSandboxClient"]
    end

    subgraph "Sandbox Container Image"
        DF["DockerfileDefinition"]
        EP["EntrypointBootstrap"]
    end

    subgraph "Runtime Services"
        CS["CaidoProxySidecar"]
        AB["AgentBrowserCLI"]
    end

    SM -->|"build_bind_mounts()<br/>build_manifest_entries()"| BE
    BE -->|"_docker_backend()"| DC
    DC -->|"StrixDockerSandboxClient<br/>StrixDockerSandboxSession"| DF
    DF -->|"kalilinux/kali-rolling:latest"| EP
    EP -->|"starts proxy on port 48080"| CS
    EP -->|"configures env & certs"| AB
```

Sources: [strix/runtime/session_manager.py:54-78](), [strix/runtime/backends.py:20-55](), [strix/runtime/docker_client.py:126-173](), [containers/Dockerfile:1-38](), [containers/docker-entrypoint.sh:1-48]()

---

## 7.1 Sandbox Session Manager

The session manager (`strix/runtime/session_manager.py`) orchestrates the host-side lifecycle of scan workspaces [strix/runtime/session_manager.py:1-22](). It determines whether to provision local sources via bind mounts or manifest file uploads, protects sensitive metadata directories (such as `.git`, `.agents`, and `.codex`), and stages extra files before sandbox instantiation [strix/runtime/session_manager.py:42-178](), [tests/test_session_entries.py:34-118]().

```mermaid
graph LR
    Local["LocalSources"] -->|"build_bind_mounts()"| SM["SessionManager"]
    SM -->|"build_manifest_entries()"| BE["Manifest"]
    SM -->|"build_extra_file_archive()"| BE
```

Sources: [strix/runtime/session_manager.py:1-178](), [tests/test_session_entries.py:1-120]()

For complete details on session caching, bind mounts versus manifest uploads, protected metadata, extra workspace files, and backend registry, see [Sandbox Session Manager](#7.1).

---

## 7.2 Docker Sandbox Client

Strix implements `StrixDockerSandboxClient` and `StrixDockerSandboxSession` (`strix/runtime/docker_client.py`) to subclass and extend the `openai-agents` Docker SDK client [strix/runtime/docker_client.py:1-21](). This integration preserves the container image's entrypoint, injects raw-socket network capabilities (`NET_ADMIN`, `NET_RAW`), sets up host-gateway resolutions (`host.docker.internal`), and enforces resource constraints and container log rotation [strix/runtime/docker_client.py:1-173]().

The sequence below illustrates the instantiation flow between backend invocation and sandbox startup:

**Sandbox Provisioning Sequence**

```mermaid
sequenceDiagram
    participant Orchestrator as RunStrixScan
    participant Backend as BackendsModule
    participant Client as StrixDockerSandboxClient
    participant Docker as DockerDaemon
    
    Orchestrator->>Backend: get_backend("docker")(...)
    Backend->>Client: StrixDockerSandboxClient(...)
    Client->>Docker: client.create(options, manifest)
    Docker-->>Client: ContainerCreated
    Client->>Docker: session.start()
    Docker-->>Client: ContainerRunning
    Client-->>Orchestrator: SandboxSessionActive
```

Sources: [strix/runtime/docker_client.py:1-173](), [strix/runtime/backends.py:20-55]()

For detailed information on container creation, raw-socket capabilities, port resolution, resource caps, and deletion policies, see [Docker Sandbox Client](#7.2).

---

## 7.3 Sandbox Container Image

The container environment is defined by `containers/Dockerfile` and bootstrapped via `containers/docker-entrypoint.sh` [containers/Dockerfile:1-38](), [containers/docker-entrypoint.sh:1-48](). Built on top of `kalilinux/kali-rolling:latest`, the image pre-installs a comprehensive suite of security testing utilities (including `nuclei`, `playwright`, `ffuf`, `httpx`, `katana`, `nmap`, and `sqlmap`), configures system-wide certificate authorities, and initializes user permissions for the `pentester` user [containers/Dockerfile:1-163]().

Sources: [containers/Dockerfile:1-163](), [containers/docker-entrypoint.sh:1-131]()

For deep-dive documentation on preinstalled tooling, certificate trust bootstrapping, and environment configuration, see [Sandbox Container Image](#7.3).

---

## 7.4 Caido Proxy Sidecar

Running alongside the main agent execution loop inside the container, Caido (`caido-cli`) serves as an in-container intercepting HTTP/HTTPS proxy sidecar listening on port `48080` [strix/runtime/session_manager.py:33-35](). The entrypoint script (`containers/docker-entrypoint.sh`) starts the proxy daemon, imports the custom testing CA certificate, verifies the GraphQL API readiness via `curl`, and exports system-wide proxy environment variables (`http_proxy`, `https_proxy`, `ALL_PROXY`) so all command-line tools and browser automation transparently route traffic through Caido [containers/docker-entrypoint.sh:20-118]().

Sources: [containers/docker-entrypoint.sh:20-118](), [strix/runtime/session_manager.py:19-32]()

For specifications on proxy bootstrap (`caido_bootstrap`), handle coordination (`caido_handle`), environment variable configuration, and client lifecycle management, see [Caido Proxy Sidecar](#7.4).

---

# Page: Sandbox Session Manager

# Sandbox Session Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/usage/instructions.mdx](docs/usage/instructions.mdx)
- [strix/runtime/backends.py](strix/runtime/backends.py)
- [strix/runtime/deferred_session.py](strix/runtime/deferred_session.py)
- [strix/runtime/docker_connection.py](strix/runtime/docker_connection.py)
- [strix/runtime/session_manager.py](strix/runtime/session_manager.py)
- [tests/test_deferred_session.py](tests/test_deferred_session.py)
- [tests/test_docker_connection.py](tests/test_docker_connection.py)
- [tests/test_local_sources.py](tests/test_local_sources.py)
- [tests/test_session_entries.py](tests/test_session_entries.py)

</details>



## Purpose and Scope

This document details the sandbox creation, session lifecycle, and runtime backend management in Strix. Strix utilizes a containerized sandbox environment powered by the Agents SDK to provide an isolated workspace for autonomous security agents. It covers session caching via `_SESSION_CACHE`, backend selection through the backend registry (`strix/runtime/backends.py`), workspace provisioning via bind mounts vs. manifest uploads, metadata protection for sensitive directories (`.git`, `.agents`, `.codex`), and extra file staging.

Sources: [strix/runtime/session_manager.py:1-177](), [strix/runtime/backends.py:1-106]()

---

## Sandbox Creation Overview

The `create_or_reuse` function in `strix/runtime/session_manager.py` serves as the primary entry point for establishing or recovering a sandboxed execution session. It coordinates backend selection, container lifecycle management, bind-mount preparation, and Caido sidecar initialization.

### Sandbox Creation and Code Entity Mapping

The following diagram bridges the natural language concepts of session creation and container initialization to their concrete code entities within the codebase.

```mermaid
sequenceDiagram
    participant NLScanRunner as "Scan Runner"
    participant SMCreateOrReuse as "strix/runtime/session_manager.py:create_or_reuse"
    participant SBackend as "strix/runtime/backends.py:_docker_backend"
    participant SDClient as "strix/runtime/docker_client.py:StrixDockerSandboxClient"
    participant CBootstrap as "strix/runtime/caido_bootstrap.py:bootstrap_caido"
    
    NLScanRunner->>SMCreateOrReuse: "Initialize session for scan"
    SMCreateOrReuse->>SMCreateOrReuse: "Check _SESSION_CACHE"
    
    alt "Cache Miss"
        SMCreateOrReuse->>SMCreateOrReuse: "build_bind_mounts(local_sources)"
        SMCreateOrReuse->>SMCreateOrReuse: "build_manifest_entries(local_sources)"
        SMCreateOrReuse->>SBackend: "_docker_backend(image, manifest, exposed_ports, bind_mounts)"
        SBackend->>SDClient: "create(options=options, manifest=manifest)"
        SDClient-->>SBackend: "session"
        SBackend->>SBackend: "session.start()"
        SBackend-->>SMCreateOrReuse: "client, session"
        
        SMCreateOrReuse->>CBootstrap: "bootstrap_caido(session, host_url, container_url)"
        CBootstrap-->>SMCreateOrReuse: "caido_client"
        
        SMCreateOrReuse->>SMCreateOrReuse: "Store bundle in _SESSION_CACHE[scan_id]"
    end
    
    SMCreateOrReuse-->>NLScanRunner: "Return session bundle"
```

Sources: [strix/runtime/session_manager.py:1-177](), [strix/runtime/backends.py:20-52]()

---

## Session Management and Reuse

Strix maintains a session cache to enable multiple agent operations within the same scan to share a single sandbox container, ensuring state persistence and optimizing performance.

- **Cache Store:** `_SESSION_CACHE` is a module-level dictionary mapping `scan_id` keys to session bundle dictionaries containing the SDK client, active session, and Caido client [strix/runtime/session_manager.py:42-42]().
- **Reuse and Cleanup:** If a `scan_id` is present in `_SESSION_CACHE`, the existing session bundle is returned immediately [strix/runtime/session_manager.py:1-177](). The cleanup procedures ensure that upon scan termination, resources are properly reclaimed.

Sources: [strix/runtime/session_manager.py:42-177]()

---

## Bind Mounts vs. Manifest Uploads

Depending on the selected runtime backend, source code and workspace directories reach the sandbox container either via host bind mounts or by uploading manifest entries during session start.

- **Bind Mounts:** For backends supporting host bind mounts (such as the default Docker backend), `build_bind_mounts` resolves local paths and maps them directly into `/workspace/<subdir>` with read-write access [strix/runtime/session_manager.py:69-82]().
- **Manifest Uploads:** For remote or non-bind-mount backends where `backend_supports_bind_mounts` returns `False`, `build_manifest_entries` constructs `LocalDir` manifest objects so the Agents SDK uploads local directory contents into the container during initialization [strix/runtime/session_manager.py:85-93](), [strix/runtime/backends.py:101-102]().

### Source and Manifest Mapping Architecture

```mermaid
flowchart TD
    Start["strix/runtime/session_manager.py:create_or_reuse"] --> CheckBackend{"strix/runtime/backends.py:backend_supports_bind_mounts"}
    CheckBackend -->|Yes| BuildBind["strix/runtime/session_manager.py:build_bind_mounts"]
    CheckBackend -->|No| BuildManifest["strix/runtime/session_manager.py:build_manifest_entries"]
    BuildBind --> BuildExtraFiles["strix/runtime/session_manager.py:build_extra_file_archive"]
    BuildManifest --> BuildExtraFiles
    BuildExtraFiles --> Return["Return session bundle"]
```

Sources: [strix/runtime/session_manager.py:69-93](), [strix/runtime/backends.py:101-102](), [tests/test_session_entries.py:41-177]()

---

## Protected Metadata and Extra Workspace Files

When mounting user source directories, Strix provides explicit protections for sensitive version control and agent instruction directories, alongside mechanisms for staging extra workspace files.

- **Protected Metadata:** Folders listed in `_PROTECTED_METADATA_NAMES` (`.git`, `.agents`, `.codex`) can be remounted as read-only sub-mounts to prevent agents from unintentionally mutating sensitive repository metadata or instruction stores [strix/runtime/session_manager.py:47-47](), [strix/runtime/session_manager.py:69-82]().
- **Extra Files:** Orchestrator-provided configuration or wordlists are packed into a single tar archive via `build_extra_file_archive` [strix/runtime/session_manager.py:152-177](). Path validation (`_extra_file_rel_path`) rejects absolute paths outside `/workspace` and `..` directory traversal attempts [strix/runtime/session_manager.py:96-113](). Collision detection (`_collides_with_source_root`) prevents extra files from overwriting local source trees [strix/runtime/session_manager.py:127-140]().

Sources: [strix/runtime/session_manager.py:47-140](), [tests/test_session_entries.py:51-121]()

---

## Backend Registry

The runtime backend registry (`strix/runtime/backends.py`) manages pluggable sandbox runtime implementations selected via configuration settings like `STRIX_RUNTIME_BACKEND` [strix/runtime/backends.py:1-106]().

- **Registry Interface:** `get_backend(name)` looks up registered backend factories, raising an error for unknown backend names to catch configuration typos early [strix/runtime/backends.py:61-76]().
- **Custom Backends:** Downstream integrations can register custom backends using `register_backend`, specifying whether the backend supports host bind mounts [strix/runtime/backends.py:79-99](), [tests/test_session_entries.py:17-22]().

Sources: [strix/runtime/backends.py:1-106](), [tests/test_session_entries.py:17-22]()

---

# Page: Docker Sandbox Client

# Docker Sandbox Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strix/runtime/__init__.py](strix/runtime/__init__.py)
- [strix/runtime/backends.py](strix/runtime/backends.py)
- [strix/runtime/docker_client.py](strix/runtime/docker_client.py)
- [strix/runtime/docker_connection.py](strix/runtime/docker_connection.py)
- [strix/telemetry/logging.py](strix/telemetry/logging.py)
- [tests/test_docker_client_delete.py](tests/test_docker_client_delete.py)
- [tests/test_docker_connection.py](tests/test_docker_connection.py)
- [tests/test_pty_warning_filter.py](tests/test_pty_warning_filter.py)
- [tests/test_unraisable_hook.py](tests/test_unraisable_hook.py)

</details>



The purpose and scope of this page is to detail the concrete Docker runtime implementation for containerized security testing in Strix. It covers `StrixDockerSandboxClient` and `StrixDockerSandboxSession`, which specialize the OpenAI Agents SDK's Docker sandbox primitives to support raw-socket operations, robust resource caps, log rotation, container networking, and safe teardown [strix/runtime/docker_client.py:1-21]().

## Architecture & Code Entity Mapping

The Docker client architecture bridges abstract runtime calls to concrete Docker SDK operations via specialized subclasses and configuration helpers [strix/runtime/docker_client.py:54-218]().

Title: "Docker Sandbox Client Code Entity Space"
```mermaid
graph TB
    subgraph "Docker Client Module [strix/runtime/docker_client.py]"
        SDS["StrixDockerSandboxSession"]
        REP["_resolve_exposed_port"]
        SDC["StrixDockerSandboxClient"]
        CC["_create_container"]
        DEL["delete"]
        ASN["_apply_sandbox_network"]
        ARL["_apply_resource_limits"]
        ALL["_apply_log_limits"]
        ARLBL["_apply_run_labels"]
    end

    subgraph "Agents SDK Integration"
        DSC["DockerSandboxClient"]
        DSS["DockerSandboxSession"]
    end

    subgraph "Tests [tests/test_docker_client_delete.py]"
        TDD["test_delete_swallows_best_effort_kill_errors"]
        TDN["test_delete_noop_without_container_id"]
    end

    DSC --> SDC
    DSS --> SDS
    SDC --> CC
    SDC --> DEL
    SDC --> ASN
    SDC --> ARL
    SDC --> ALL
    SDC --> ARLBL
    SDS --> REP
    DEL --> TDD
    DEL --> TDN
```
Sources: [strix/runtime/docker_client.py:54-218](), [tests/test_docker_client_delete.py:45-92]()

## Container Creation and SDK Overrides

The Agents SDK implementation of `DockerSandboxClient._create_container` does not expose an extension hook for modifying `create_kwargs` before invoking `containers.create` [strix/runtime/docker_client.py:4-7](). To inject penetration-testing capabilities, Strix subclasses `DockerSandboxClient` and reimplements `_create_container` with three core deltas [strix/runtime/docker_client.py:5-21]():

1. **Entrypoint Preservation**: The SDK overrides the container entrypoint with `entrypoint=["tail"]`. Strix drops this override and instead supplies `command=["tail", "-f", "/dev/null"]` [strix/runtime/docker_client.py:9-13](). This ensures the image's custom `docker-entrypoint.sh` executes fully (starting the `caido-cli` sidecar and proxy configurations) before the keep-alive command runs [strix/runtime/docker_client.py:11-13]().
2. **Raw-Socket Capabilities**: Strix appends `NET_ADMIN` and `NET_RAW` to `cap_add` [strix/runtime/docker_client.py:14-15](). These capabilities are mandatory for tools like `nmap -sS` (SYN scans) and custom packet-crafting utilities.
3. **Host Connectivity**: It registers `host.docker.internal` pointing to the host-gateway in `extra_hosts`, enabling the agent to probe services running on the host machine [strix/runtime/docker_client.py:16-17]().

Sources: [strix/runtime/docker_client.py:1-21]()

## Network Configuration and Port Resolution

Sandbox networking is managed via environment configuration and session methods to locate container endpoints [strix/runtime/docker_client.py:54-162]().

Title: "Exposed Port Resolution Sequence"
```mermaid
sequenceDiagram
    participant AG as "Agent / Tool"
    participant SES as "StrixDockerSandboxSession"
    participant DC as "Docker Container"

    AG->>SES: "_resolve_exposed_port(port)" [strix/runtime/docker_client.py:129]
    SES->>DC: "container.reload()" [strix/runtime/docker_client.py:131]
    DC-->>SES: "Updated container attrs"
    SES->>SES: "Extract NetworkSettings.Networks[sandbox_network]" [strix/runtime/docker_client.py:146-147]
    SES->>SES: "Read IPAddress / GlobalIPv6Address" [strix/runtime/docker_client.py:148]
    SES-->>AG: "ExposedPortEndpoint(host, port, tls=False)" [strix/runtime/docker_client.py:161]
```
Sources: [strix/runtime/docker_client.py:129-161]()

### Sandbox Networks
If `STRIX_DOCKER_SANDBOX_NETWORK` is defined in the environment, `_apply_sandbox_network` attaches the container to that custom network and pops default port bindings, isolating sandbox traffic or joining it to an existing test topology [strix/runtime/docker_client.py:54-67]().

### Port Resolution Implementation
`StrixDockerSandboxSession._resolve_exposed_port()` reloads container attributes from the Docker daemon, queries the network settings for the specific `sandbox_network`, and extracts the container IP address to construct an `ExposedPortEndpoint` [strix/runtime/docker_client.py:129-162](). If container reload fails or the container is not attached to the expected network, an `ExposedPortUnavailableError` is raised [strix/runtime/docker_client.py:132-159]().

Sources: [strix/runtime/docker_client.py:54-162]()

## Resource and Log Limits

To prevent runaway tools from exhausting host resources or filling disk space, Strix enforces strict cgroup limits and log rotation policies [strix/runtime/docker_client.py:69-111]().

* **Resource Limits (`_apply_resource_limits`)**: Configurable opt-in caps read from environment variables [strix/runtime/docker_client.py:69-91]():
  * Memory limit via `STRIX_SANDBOX_MEM_LIMIT` [strix/runtime/docker_client.py:72-74]()
  * Shared memory size via `STRIX_SANDBOX_SHM_SIZE` [strix/runtime/docker_client.py:76-78]()
  * CPU quotas via `STRIX_SANDBOX_CPUS` (converted to `nano_cpus`) [strix/runtime/docker_client.py:80-86]()
  * Process limits via `STRIX_SANDBOX_PIDS_LIMIT` [strix/runtime/docker_client.py:87-90]()
* **Log Limits (`_apply_log_limits`)**: Enabled by default to bound the container's `json-file` log output. It configures a max size (`STRIX_SANDBOX_LOG_MAX_SIZE`, defaulting to `50m`) and rotation count (`STRIX_SANDBOX_LOG_MAX_FILE`, defaulting to `3`) [strix/runtime/docker_client.py:93-110](). Setting `STRIX_SANDBOX_LOG_MAX_SIZE` to `0` or `off` opts out to unbounded Docker defaults [strix/runtime/docker_client.py:104-105]().
* **Run Labeling (`_apply_run_labels`)**: Automatically injects `strix-run-id` and `strix-run-type` container labels when `STRIX_RUN_ID` is set in the environment [strix/runtime/docker_client.py:113-124]().

Sources: [strix/runtime/docker_client.py:69-124]()

## Container Deletion and Teardown

`StrixDockerSandboxClient.delete()` implements robust, best-effort teardown to release resources immediately [tests/test_docker_client_delete.py:1-10]() :

1. It checks whether a `container_id` is present on the session state [tests/test_docker_client_delete.py:80-84]().
2. If present, it attempts to explicitly `kill()` the container via the Docker client before delegating to the parent SDK's `delete()` method [tests/test_docker_client_delete.py:1-10]().
3. The kill operation is wrapped in a suppression block covering `requests.exceptions.ConnectionError` (triggered if the Docker daemon socket is already gone), `docker.errors.NotFound`, and `docker.errors.APIError`, ensuring teardown always proceeds cleanly without crashing on stale state [tests/test_docker_client_delete.py:45-68]().

Sources: [tests/test_docker_client_delete.py:1-92]()

---

# Page: Sandbox Container Image

# Sandbox Container Image

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [containers/Dockerfile](containers/Dockerfile)
- [containers/docker-entrypoint.sh](containers/docker-entrypoint.sh)
- [docs/tools/proxy.mdx](docs/tools/proxy.mdx)
- [strix/skills/tooling/agent_browser.md](strix/skills/tooling/agent_browser.md)
- [strix/skills/tooling/ffuf.md](strix/skills/tooling/ffuf.md)
- [strix/skills/tooling/httpx.md](strix/skills/tooling/httpx.md)
- [strix/skills/tooling/katana.md](strix/skills/tooling/katana.md)
- [strix/skills/tooling/python.md](strix/skills/tooling/python.md)

</details>



## Purpose and Scope
This page documents the Kali Linux Docker container image that serves as the isolated sandbox environment for Strix agents. It covers the multi-stage build process defined in `containers/Dockerfile`, the container initialization sequence in `containers/docker-entrypoint.sh`, preinstalled security tooling (`nuclei`, `agent-browser`, `ffuf`, `httpx`, `katana`, etc.), certificate trust infrastructure, and environment bootstrap mechanisms.

Sources: [containers/Dockerfile:1-163](), [containers/docker-entrypoint.sh:1-131]()

---

## Base Image and Multi-Stage Build
The sandbox container uses a multi-stage Docker build to keep the runtime image lean while incorporating a comprehensive security toolkit [containers/Dockerfile:1-25]().

### Build Stages and Pipeline
- **`gobuilder` Stage**: Based on `kalilinux/kali-rolling:latest`, this stage installs `golang-go` and compiles statically linked Go binaries (`httpx`, `katana`, `vulnx`, `gospider`, `interactsh-client`, `govulncheck`) into `/out/bin` [containers/Dockerfile:6-20]().
- **Runtime Stage**: Also based on `kalilinux/kali-rolling:latest`, it provisions system packages, language runtimes, non-root user credentials, and copies the compiled binaries [containers/Dockerfile:25-162]().

### User Management and Permissions
A non-root user `pentester` is created to execute agent commands safely, while `root` is retained for system-level package management and certificate installation [containers/Dockerfile:34-36,84-86]().

| Property | Value | Code Reference |
|---|---|---|
| Username | `pentester` | [containers/Dockerfile:34]() |
| Shell | `/bin/bash` | [containers/Dockerfile:34]() |
| Groups | `sudo` (NOPASSWD enabled) | [containers/Dockerfile:35-36]() |
| Login Notice | Suppressed | `~/.hushlogin` [containers/Dockerfile:37]() |

**Diagram: Container Build and Code Entity Mapping**

```mermaid
graph TD
    subgraph "gobuilder [containers/Dockerfile]"
        GB["kalilinux/kali-rolling:latest"] --> GO["golang-go git ca-certificates"]
        GO --> BIN["go install httpx, katana, vulnx, gospider, interactsh-client, govulncheck"]
    end

    subgraph "RuntimeStage [containers/Dockerfile]"
        RT["kalilinux/kali-rolling:latest"] --> USR["useradd pentester (sudo)"]
        USR --> APT["apt-get install python, nodejs, nmap, ffuf, nuclei"]
        BIN --> COPY["COPY --from=gobuilder /out/bin /home/pentester/go/bin"]
        APT --> ENTRY["docker-entrypoint.sh"]
        COPY --> ENTRY
    end
```
Sources: [containers/Dockerfile:1-94](), [containers/docker-entrypoint.sh:1-18]()

---

## Directory Layout
The container initializes structured directory paths for workspace mounting, proxy certificates, global packages, and third-party tools [containers/Dockerfile:39-40,103-104](), [containers/docker-entrypoint.sh:130]().

| Path | Owner | Purpose |
|---|---|---|
| `/workspace` | `pentester` | Mount point for target source code or scan workspace [containers/docker-entrypoint.sh:130]() |
| `/app/certs` | `pentester` | TLS root CA private key, certificate, and PKCS12 store [containers/Dockerfile:39-40]() |
| `/home/pentester/tools` | `pentester` | Additional security scripts and cloned repositories [containers/Dockerfile:39-40]() |
| `/home/pentester/go/bin` | `pentester` | Compiled static Go security binaries [containers/Dockerfile:94]() |
| `/home/pentester/.npm-global` | `pentester` | Global Node.js package prefix (`retire`, `eslint`, `agent-browser`) [containers/Dockerfile:103-111]() |

Sources: [containers/Dockerfile:39-94,103-111](), [containers/docker-entrypoint.sh:130]()

---

## Preinstalled Security Tooling and Runtimes
The sandbox embeds an extensive collection of security assessment tools across multiple ecosystems.

### Core Security Tools
- **Automated Scanners & Fuzzers**: `nuclei` (with pre-updated templates via `nuclei -update-templates`) [containers/Dockerfile:96](), `ffuf` [containers/Dockerfile:55](), `dirsearch` [containers/Dockerfile:99](), `arjun` [containers/Dockerfile:98](), `sqlmap` [containers/Dockerfile:55](), `nmap` [containers/Dockerfile:54]().
- **Reconnaissance & Probing**: `httpx` [containers/Dockerfile:15](), `katana` [containers/Dockerfile:16](), `subfinder` [containers/Dockerfile:55](), `gospider` [containers/Dockerfile:18](), `interactsh-client` [containers/Dockerfile:19]().
- **Capability Management**: `nmap` binaries are explicitly granted raw socket and admin capabilities via `setcap cap_net_raw,cap_net_admin,cap_net_bind_service+eip` to allow unprivileged execution by the `pentester` user [containers/Dockerfile:64]().

### Language Runtimes and Parsers
- **Python**: Managed via `apt` [containers/Dockerfile:48]() and Astral `uv` installed at `/usr/local/bin` [containers/Dockerfile:88](); preinstalled packages include `requests`, `httpx`, `beautifulsoup4`, `lxml`, `pyjwt`, and `cryptography` in `/app/.venv` [strix/skills/tooling/python.md:95-99](). The image also includes the `caido_api` module for proxy automation [strix/skills/tooling/python.md:2-3,24-36]().
- **Node.js**: Configured with global NPM modules including `agent-browser` (Chromium CDP automation) [containers/Dockerfile:111]() and `@ast-grep/cli` [containers/Dockerfile:109]().
- **Tree-sitter**: Pre-cloned parsers for Java, JavaScript, Python, Go, Bash, JSON, YAML, and TypeScript are registered in `/home/pentester/.config/tree-sitter/config.json` [containers/Dockerfile:137-162]().

**Diagram: Sandbox Tooling and Environment Bootstrap Flow**

```mermaid
graph TD
    subgraph "SandboxRuntime [containers/Dockerfile]"
        NMAP["nmap (setcap cap_net_raw)"]
        NUKE["nuclei (templates updated)"]
        FFUF["ffuf (fuzzing engine)"]
        BROWSER["agent-browser (Chromium CDP)"]
    end

    subgraph "EnvironmentBootstrap [containers/docker-entrypoint.sh]"
        ENTRY["docker-entrypoint.sh"] --> PROXY["Export http_proxy / https_proxy"]
        PROXY --> NMAP
        PROXY --> NUKE
        PROXY --> FFUF
        PROXY --> BROWSER
    end
```
Sources: [containers/Dockerfile:54-162](), [containers/docker-entrypoint.sh:82-118](), [strix/skills/tooling/python.md:2-36]()

---

## SSL and CA Certificate Trust
To allow transparent traffic inspection by the in-container Caido proxy, Strix generates and trusts a local Root CA during container build [containers/Dockerfile:67-86]().

### Certificate Generation Pipeline
1. **Key Generation**: An elliptic-curve private key (`prime256v1`) is generated at `/app/certs/ca.key` [containers/Dockerfile:67]().
2. **Self-Signed Certificate**: A 10-year Root CA certificate is minted at `/app/certs/ca.crt` with `CA:TRUE` constraints and digital signature key usages [containers/Dockerfile:68-73]().
3. **PKCS12 Bundle**: Exported to `/app/certs/ca.p12` with a blank password for proxy consumption [containers/Dockerfile:74-82]().
4. **System Trust**: Copied to `/usr/local/share/ca-certificates/ca.crt` and registered via `update-ca-certificates` as `root` [containers/Dockerfile:84-86]().
5. **Browser Trust**: During entrypoint initialization, `certutil` injects the CA into the NSS database (`nssdb`) located at `/home/pentester/.pki/nssdb` so that headless Chromium instances trust intercepted traffic [containers/docker-entrypoint.sh:120-124]().

Sources: [containers/Dockerfile:67-86](), [containers/docker-entrypoint.sh:120-124]()

---

## Environment Bootstrap and Entrypoint Sequence
The container startup is managed by `containers/docker-entrypoint.sh`, which coordinates user permission mapping, Caido proxy startup, environment variable injection, and workspace handover [containers/docker-entrypoint.sh:1-131]().

### Execution Sequence
1. **UID/GID Remapping**: If `STRIX_HOST_UID` is provided, the script dynamically rewrites the `pentester` user/group IDs in `/etc/passwd` and `/etc/group` and corrects ownership on `/home/pentester`, `/app/certs`, and `/workspace` before dropping privileges via `setpriv` [containers/docker-entrypoint.sh:4-18]().
2. **Caido Proxy Startup**: Launches `caido-cli` listening on `0.0.0.0:48080`, importing the CA certificate and allowing domain overrides via `STRIX_CAIDO_ALLOWED_DOMAINS` [containers/docker-entrypoint.sh:20-47]().
3. **API Readiness Check**: Polls `http://localhost:48080/graphql/` for up to 30 seconds to verify proxy readiness [containers/docker-entrypoint.sh:52-68]().
4. **Proxy Environment Injection**: Writes proxy configuration to `/etc/profile.d/proxy.sh`, `/etc/environment`, `/etc/wgetrc`, and appends environment exports to bash and zsh configurations [containers/docker-entrypoint.sh:84-116]().
5. **Browser Trust Setup**: Initializes NSS database and trusts the Root CA for headless browser instances [containers/docker-entrypoint.sh:120-124]().
6. **Handover**: Changes working directory to `/workspace` and executes the requested command (`exec "$@"`) [containers/docker-entrypoint.sh:130-131]().

Sources: [containers/docker-entrypoint.sh:1-131]()

---

# Page: Caido Proxy Sidecar

# Caido Proxy Sidecar

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strix/runtime/caido_bootstrap.py](strix/runtime/caido_bootstrap.py)
- [strix/runtime/caido_handle.py](strix/runtime/caido_handle.py)
- [strix/tools/proxy/caido_api.py](strix/tools/proxy/caido_api.py)
- [strix/tools/proxy/tools.py](strix/tools/proxy/tools.py)
- [tests/test_caido_bootstrap.py](tests/test_caido_bootstrap.py)
- [tests/test_caido_handle.py](tests/test_caido_handle.py)
- [tests/test_proxy_client.py](tests/test_proxy_client.py)

</details>



This section details the Caido proxy sidecar architecture, covering how the in-container proxy is started via `bootstrap_caido` [strix/runtime/caido_bootstrap.py:81-115](), how it is managed concurrently with scan startup using `CaidoBootstrapHandle` [strix/runtime/caido_handle.py:25-60](), proxy environment variables, and the lifecycle of the Caido client interacting with the agent runtime environment and proxy tools.

## 1. Overview and Scope

Strix integrates Caido as an in-container security proxy sidecar to facilitate HTTP/HTTPS traffic interception, inspection, and replay during autonomous penetration tests. Because setting up the Caido sidecar involves guest-side polling and GraphQL authentication, Strix defers full client resolution while allowing session bring-up to return immediately via asynchronous handles.

The primary components involved in the Caido proxy sidecar subsystem are:
- `strix/runtime/caido_bootstrap.py`: Manages guest token acquisition, readiness probing via `curl`, Caido GraphQL client connection, and temporary project creation [strix/runtime/caido_bootstrap.py:1-115]().
- `strix/runtime/caido_handle.py`: Implements `CaidoBootstrapHandle`, wrapping the in-flight bootstrap task to handle concurrent resolution, shielding against caller cancellation, and safe resource cleanup via `aclose()` [strix/runtime/caido_handle.py:25-60]().
- `strix/tools/proxy/caido_api.py`: Provides client caching, guest login, and serialized execution helpers against the shared Caido SDK client [strix/tools/proxy/caido_api.py:41-128]().
- `strix/tools/proxy/tools.py`: Implements host-side `@function_tool` wrappers around `caido_api` with concurrency serialization locks [strix/tools/proxy/tools.py:47-68]().

```mermaid
graph TD
    SM["SessionManager"] -->|Spawns| CB["bootstrap_caido"]
    CB -->|Wraps in| CH["CaidoBootstrapHandle"]
    CH -->|Resolves Client| AC["caido_api.py"]
    DE["docker-entrypoint.sh"] -->|Starts| CC["CaidoCLI"]
    CB -->|Executes curl healthcheck| CC
    CC -->|Returns Access Token| CB
    AC -->|GraphQL over HTTP| CC

    classDef default stroke:#000,fill:#fff;
```
*Diagram 1: Natural Language to Code Entity Space — Caido Bootstrap and Client Interaction.*

Sources: `strix/runtime/caido_bootstrap.py`, `strix/runtime/caido_handle.py`, `strix/tools/proxy/caido_api.py`, `strix/tools/proxy/tools.py`

---

## 2. Caido Bootstrap Implementation

The Caido CLI runs inside the sandbox container listening on `127.0.0.1:48080`. The bootstrap sequence executes the following lifecycle steps [strix/runtime/caido_bootstrap.py:32-115]():

1. **Guest Login Mutation**: Executes a `curl` command via `session.exec()` targeting the container's GraphQL endpoint (`/graphql`) with the `LoginAsGuest` mutation [strix/runtime/caido_bootstrap.py:46-57]():
   ```json
   {"query":"mutation LoginAsGuest { loginAsGuest { token { accessToken } } }"}
   ```
2. **Readiness Probe & Retries**: Because Caido's GraphQL listener may take several seconds to initialize upon container startup, `_login_as_guest()` retries up to 10 times with exponential backoff (`min(2.0 * i, 8.0)`) [strix/runtime/caido_bootstrap.py:45-76]().
3. **Client Initialization & Project Setup**: Upon receiving a valid `accessToken`, `bootstrap_caido()` instantiates the `caido_sdk_client.Client`, connects to the proxy, creates a temporary sandbox project (`CreateProjectOptions(name="sandbox", temporary=True)`), and selects it [strix/runtime/caido_bootstrap.py:81-115]().

```mermaid
sequenceDiagram
    participant SM as SessionManager
    participant CB as bootstrap_caido
    participant S as BaseSandboxSession
    participant C as CaidoCLI

    SM->>CB: bootstrap_caido
    loop Retry up to 10 attempts
        CB->>S: session_exec_curl
        S->>C: POST_graphql
        C-->>S: JSON_Token
        S-->>CB: ExecResult
    end
    CB->>C: Client_connect
    CB->>C: project_create
    CB-->>SM: Connected_Client
```
*Diagram 2: Caido Bootstrap Sequence and Readiness Probing.*

Sources: `strix/runtime/caido_bootstrap.py`

---

## 3. Concurrent Handle Lifecycle

To prevent the Caido bootstrap from blocking initial container startup, `CaidoBootstrapHandle` wraps the background `asyncio.Task` [strix/runtime/caido_handle.py:25-35]():

- **`get()`**: Waits for the bootstrap task to complete using `asyncio.shield()` to protect against individual caller cancellations (e.g., tool timeouts) [strix/runtime/caido_handle.py:36-42]().
- **`peek()`**: Returns the client immediately if the bootstrap task has finished cleanly; otherwise returns `None` [strix/runtime/caido_handle.py:44-48]().
- **`aclose()`**: Safely cancels in-flight bootstrap tasks or closes active client transports [strix/runtime/caido_handle.py:50-60]().

```mermaid
classDiagram
    class CaidoBootstrapHandle {
        -_task: asyncio_Task
        +get() Client
        +peek() Client
        +aclose() void
    }
    class Client {
        +connect()
        +aclose()
    }
    CaidoBootstrapHandle --> Client : resolves
```
*Diagram 3: Code Entity Space — CaidoBootstrapHandle and SDK Client Relationship.*

Sources: `strix/runtime/caido_handle.py`

---

## 4. Client Caching, Serialization, and Concurrency

Because the Caido GraphQL transport is not concurrency-safe (parallel calls raise `Transport is already connected`), both sandbox-imported helpers (`caido_api.call_with_client`) and host-side proxy tool wrappers (`tools._call`) serialize execution using module-level asynchronous locks (`_CLIENT_LOCK` and `_CAIDO_CALL_LOCK`) [strix/tools/proxy/caido_api.py:107-120](), [strix/tools/proxy/tools.py:47-68]():

- **`caido_url()`**: Resolves the Caido base URL from the `STRIX_CAIDO_URL` environment variable, defaulting to `http://127.0.0.1:48080` [strix/tools/proxy/caido_api.py:56-58]().
- **`get_client()` / `call_with_client()`**: Manages a shared `_CLIENT_CACHE` dictionary mapping cache keys to `Client` instances under `_CLIENT_LOCK` [strix/tools/proxy/caido_api.py:92-120](). Failed initializations are prevented from poisoning the cache [tests/test_proxy_client.py:81-93]().
- **`_ctx_client()`**: Resolves the client from the agent run context wrapper `RunContextWrapper`, handling `CaidoBootstrapHandle` resolution lazily at tool execution time [strix/tools/proxy/tools.py:53-63]().

Sources: `strix/tools/proxy/caido_api.py`, `strix/tools/proxy/tools.py`, `tests/test_proxy_client.py`

---

## 5. Environment Variables and Port Configuration

The Caido sidecar relies on specific environment bindings and container networking configurations:
- `STRIX_CAIDO_URL`: Configures the base URL used by the Caido SDK client to reach the sidecar proxy instance [strix/tools/proxy/caido_api.py:56-58]().
- `STRIX_HOST_UID` / `STRIX_HOST_GID`: Mapped on Linux environments to ensure proper bind-mount ownership inside the container.
- `STRIX_DOCKER_SANDBOX_NETWORK`: Configures the custom Docker sandbox network used by container sessions.

Sources: `strix/tools/proxy/caido_api.py`, `strix/runtime/session_manager.py`, `strix/runtime/docker_client.py`

---

# Page: Reporting and Findings

# Reporting and Findings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strix/skills/custom/dependency_cve_scanning.md](strix/skills/custom/dependency_cve_scanning.md)
- [strix/tools/finish/tool.py](strix/tools/finish/tool.py)
- [strix/tools/reporting/tool.py](strix/tools/reporting/tool.py)
- [tests/test_reporting_fields.py](tests/test_reporting_fields.py)

</details>



## Purpose and Scope

This page provides a high-level overview of the reporting and findings subsystem within Strix. This subsystem is responsible for capturing, validating, deduplicating, persisting, and exporting security vulnerabilities discovered during autonomous penetration-testing runs. It coordinates agent-filed findings with structured markdown files, CSV indices, SARIF outputs, PDF executive summaries, and token/cost ledgers [strix/tools/reporting/tool.py:1-6](), [strix/report/state.py:195-203](), [strix/report/writer.py:19-24]().

As a parent page, this document outlines the core architecture and connects to detailed child pages. For implementation specifics, see the child pages listed below:
- **Vulnerability Reporting Tools**: See [Vulnerability Reporting Tools](#8.1)
- **Report State and Artifact Writing**: See [Report State and Artifact Writing](#8.2)
- **Finding Deduplication**: See [Finding Deduplication](#8.3)
- **SARIF and PDF Export**: See [SARIF and PDF Export](#8.4)
- **Usage, Cost and Pricing Tracking**: See [Usage, Cost and Pricing Tracking](#8.5)

---

## Reporting Architecture Overview

The reporting pipeline manages the lifecycle of a vulnerability from its initial discovery by an agent tool execution through validation, artifact generation, and final export. The core state is held in memory by `ReportState` [strix/report/state.py:195-203]() and written atomically to disk via utility functions in `strix/report/writer.py` [strix/report/writer.py:19-24]().

**Natural Language to Code Entity Mapping: Reporting & Persistence Pipeline**
```mermaid
graph TB
    subgraph "Natural Language Space"
        AgentReporting["Agent Finding Submission"]
        ValidationGate["Schema & CVSS Validation"]
        Deduplication["Finding Deduplication"]
        ArtifactPersistence["Atomic Artifact Writing"]
        ExportPipeline["SARIF and PDF Export"]
    end

    subgraph "Code Entity Space"
        ToolModule["create_vulnerability_report<br/>strix/tools/reporting/tool.py"]
        ReportStateClass["class ReportState<br/>strix/report/state.py"]
        WriterModule["module writer<br/>strix/report/writer.py"]
        SarifModule["write_sarif<br/>strix/report/sarif.py"]
        PdfModule["report_pdf.py<br/>strix/interface/viewer/report_pdf.py"]
    end

    AgentReporting --> ToolModule
    ValidationGate --> ToolModule
    Deduplication --> ReportStateClass
    ArtifactPersistence --> WriterModule
    ExportPipeline --> SarifModule
    ExportPipeline --> PdfModule

    ToolModule -->|"updates"| ReportStateClass
    ReportStateClass -->|"persists via"| WriterModule
    ReportStateClass -->|"exports via"| SarifModule
```
**Sources:** [strix/tools/reporting/tool.py:1-150](), [strix/report/state.py:195-203](), [strix/report/writer.py:1-25]()

---

## Sub-Topics and Child Pages

### 8.1 Vulnerability Reporting Tools
Agents file findings using tools such as `create_vulnerability_report`, `update_vulnerability_report`, and `create_dependency_report` [strix/tools/reporting/tool.py:1-6](). These tools enforce required text fields (description, impact, remediation steps, evidence, assumptions) [strix/tools/reporting/tool.py:157-168](), validate CVSS 3.1 breakdowns [strix/tools/reporting/tool.py:29-39](), and apply counterevidence and fix-verification gates.

For details, see [Vulnerability Reporting Tools](#8.1).

**Sources:** [strix/tools/reporting/tool.py:1-168]()

### 8.2 Report State and Artifact Writing
The `ReportState` class manages runtime state across a scan session [strix/report/state.py:195-203](). Artifact writers handle atomic writes for `run.json`, individual vulnerability markdown files (`vulnerabilities/*.md`), `vulnerabilities.json`, and the CSV index (`vulnerabilities.csv`) while ensuring CSV formula-injection neutralization and safe fence wrapping [strix/report/writer.py:19-24]().

For details, see [Report State and Artifact Writing](#8.2).

**Sources:** [strix/report/state.py:195-203](), [strix/report/writer.py:19-24]()

### 8.3 Finding Deduplication
To prevent redundant findings, Strix executes duplication checks using `check_duplicate` [tests/test_reporting_fields.py:12-16](), dependency-identity matching, and LLM judge evaluations configured through dedicated deduplication models.

For details, see [Finding Deduplication](#8.3).

**Sources:** [tests/test_reporting_fields.py:12-16]()

### 8.4 SARIF and PDF Export
Scans are exported into standardized formats including `findings.sarif` (complying with SARIF 2.1.0 and STRIDE mappings) as well as encrypted, branded executive PDF reports generated via internal viewer pipeline scripts.

For details, see [SARIF and PDF Export](#8.4).

**Sources:** [strix/tools/reporting/tool.py:1-6]()

### 8.5 Usage, Cost and Pricing Tracking
Token usage is accounted for through SDK-native usage tracking mechanisms and ledger classes, integrated with LiteLLM cost callbacks and pricing tables to calculate per-run expenses, handle model subscription runs, and track costs per agent.

For details, see [Usage, Cost and Pricing Tracking](#8.5).

**Sources:** [strix/tools/reporting/tool.py:1-6]()

---

## Artifact Structure Mapping

**Natural Language to Code Entity Mapping: Artifact Storage Structure**
```mermaid
graph TD
    subgraph "Natural Language Space"
        RunDirectory["Run Directory Output"]
        VulnerabilityFiles["Vulnerability Markdown Files"]
        SpreadsheetIndex["CSV Vulnerability Index"]
        UsageLedgerState["Token and Cost Ledger"]
    end

    subgraph "Code Entity Space"
        RunDirFunc["run_dir_for<br/>strix/core/paths.py"]
        WriteVuln["write_vulnerabilities<br/>strix/report/writer.py"]
        CsvWriter["csv.DictWriter<br/>strix/report/writer.py"]
        UsageLedgerClass["class LLMUsageLedger<br/>strix/report/usage.py"]
    end

    RunDirectory --> RunDirFunc
    VulnerabilityFiles --> WriteVuln
    SpreadsheetIndex --> CsvWriter
    UsageLedgerState --> UsageLedgerClass

    RunDirFunc -->|"creates base path"| WriteVuln
    WriteVuln -->|"writes"| CsvWriter
```
**Sources:** [strix/tools/reporting/tool.py:1-6]()

---

# Page: Vulnerability Reporting Tools

# Vulnerability Reporting Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strix/skills/custom/dependency_cve_scanning.md](strix/skills/custom/dependency_cve_scanning.md)
- [strix/skills/vulnerabilities/information_disclosure.md](strix/skills/vulnerabilities/information_disclosure.md)
- [strix/tools/finish/tool.py](strix/tools/finish/tool.py)
- [strix/tools/reporting/tool.py](strix/tools/reporting/tool.py)
- [tests/test_reporting_fields.py](tests/test_reporting_fields.py)
- [tests/test_reporting_tool.py](tests/test_reporting_tool.py)

</details>



## Purpose and Scope

This page covers the technical implementation and operational mechanics of Strix's vulnerability reporting tools (`strix/tools/reporting/tool.py`) [strix/tools/reporting/tool.py:1-6](). It details how penetration-testing agents file, update, query, and review security findings during a scan. Specifically, it documents `create_vulnerability_report`, `update_vulnerability_report`, `create_dependency_report`, `list_reports`, and `get_report`, along with mandatory validation gates, CVSS v3.1 calculations, counterevidence logic, and dependency software composition analysis (SCA) integration [strix/tools/reporting/tool.py:1-6](), [tests/test_reporting_fields.py:1-23]().

Sources: [strix/tools/reporting/tool.py:1-6](), [tests/test_reporting_fields.py:1-23]()

---

## Reporting Tool Catalog and Signatures

Strix exposes a dedicated set of function tools for agents to record security findings and review them as context accumulates across multi-agent workflows [strix/tools/reporting/tool.py:1-6](). 

The core reporting functions and their underlying worker implementations are:
- `create_vulnerability_report`: Files a dynamic or static finding. It delegates validation and storage to `_do_create` [tests/test_reporting_fields.py:17]().
- `update_vulnerability_report`: Modifies an existing report by ID (e.g., adding downstream evidence or adjusting mitigation notes). It delegates to `_do_update` [tests/test_reporting_fields.py:19]().
- `create_dependency_report`: Files a supply-chain vulnerability based on lockfile analysis and advisory data without requiring a dynamic PoC. It delegates to `_do_create_dependency` [tests/test_reporting_fields.py:18]().
- `list_reports`: Allows any agent, notably the orchestrator, to review summaries of all filed findings filtered by severity, finding class, or target.
- `get_report`: Retrieves the complete markdown and technical payload of a specific finding by its identifier (`vuln-0001`, etc.).

### Natural Language Space to Code Entity Space: Report Creation Flow

Title: "Vulnerability Reporting Tool Execution Pipeline"
```mermaid
sequenceDiagram
    participant Agent as "AgentInstance<br/>(agents)"
    participant Tool as "create_vulnerability_report<br/>(strix.tools.reporting.tool)"
    participant Worker as "_do_create<br/>(strix.tools.reporting.tool)"
    participant Validator as "_validate_required_text<br/>(strix.tools.reporting.tool)"
    participant CVSS as "_calculate_cvss<br/>(strix.tools.reporting.tool)"
    participant State as "ReportState<br/>(strix.report.state)"

    Agent->>Tool: "Invoke tool with structured payload"
    Tool->>Worker: "Pass arguments to _do_create(...)"
    rect rgb(240,240,240)
        Worker->>Validator: "Check _REQUIRED_FIELDS & Code Locations"
        Validator-->>Worker: "List of validation errors or empty"
        Worker->>CVSS: "Evaluate CVSS3 vector"
        CVSS-->>Worker: "Score, Severity, Normalized Vector"
    end
    Worker->>State: "add_vulnerability_report(...)"
    State->>State: "Append to vulnerability_reports & write markdown/JSON"
    State-->>Worker: "Return unique vuln ID"
    Worker-->>Tool: "Return success status and ID"
    Tool-->>Agent: "JSON result with finding ID"
```

Sources: [strix/tools/reporting/tool.py:1-6](), [tests/test_reporting_fields.py:17-23]()

---

## Required Fields, Validation Plumbing, and Code Locations

Before any finding is accepted into `ReportState`, strict validation routines inspect the payload [strix/tools/reporting/tool.py:152-198](). 

### Required Text Fields
The dictionary `_REQUIRED_FIELDS` mandates that essential penetration-testing categories cannot be empty or whitespace-only [strix/tools/reporting/tool.py:156-168](). These fields include:
- `title`: Short summary of the vulnerability [strix/tools/reporting/tool.py:158]()
- `description`: Detailed explanation of the flaw [strix/tools/reporting/tool.py:159]()
- `impact`: Security consequence if exploited [strix/tools/reporting/tool.py:160]()
- `target`: Target system or repository [strix/tools/reporting/tool.py:161]()
- `technical_analysis`: Root cause analysis [strix/tools/reporting/tool.py:162]()
- `poc_description`: Step-by-step reproduction instructions [strix/tools/reporting/tool.py:163]()
- `poc_script_code`: Actual exploit or payload script [strix/tools/reporting/tool.py:164]()
- `remediation_steps`: Concrete fix guidance [strix/tools/reporting/tool.py:165]()
- `evidence`: Concrete proof of the finding [strix/tools/reporting/tool.py:166]()
- `assumptions`: Prerequisites for exploitability [strix/tools/reporting/tool.py:167]()

The function `_validate_required_text` iterates over these keys and fails reporting if any value evaluates to empty after stripping [strix/tools/reporting/tool.py:176-180]().

### Code Locations and Path Validation
For white-box and source-aware scans, findings can specify affected source locations through `code_locations` [strix/tools/reporting/tool.py:42-50](). The helper `_validate_file_path` enforces that paths are relative and do not traverse outside the workspace using `..` [strix/tools/reporting/tool.py:53-61](). Furthermore, `_validate_code_locations` ensures positive integer line numbers where `end_line >= start_line` [strix/tools/reporting/tool.py:94-110]().

Sources: [strix/tools/reporting/tool.py:42-110](), [strix/tools/reporting/tool.py:152-180]()

---

## CVSS Breakdowns and Scoring Mechanics

Strix calculates standardized Common Vulnerability Scoring System (CVSS v3.1) metrics via `_calculate_cvss`, which relies on the upstream `cvss` library [strix/tools/reporting/tool.py:135-155]().

### CVSS Metric Validations
The dictionary `_CVSS_VALID` restricts the 8 vector parameters to their legitimate abbreviations [strix/tools/reporting/tool.py:30-39]():
- `attack_vector`: `N`, `A`, `L`, `P` [strix/tools/reporting/tool.py:31]()
- `attack_complexity`: `L`, `H` [strix/tools/reporting/tool.py:32]()
- `privileges_required`: `N`, `L`, `H` [strix/tools/reporting/tool.py:33]()
- `user_interaction`: `N`, `R` [strix/tools/reporting/tool.py:34]()
- `scope`: `U`, `C` [strix/tools/reporting/tool.py:35]()
- `confidentiality`: `N`, `L`, `H` [strix/tools/reporting/tool.py:36]()
- `integrity`: `N`, `L`, `H` [strix/tools/reporting/tool.py:37]()
- `availability`: `N`, `L`, `H` [strix/tools/reporting/tool.py:38]()

The `_validate_cve`/`_validate_cwe` helper functions verify format compliance, while `_calculate_cvss` maps an evaluated base severity of `"none"` to `"info"` and returns `(score, severity, vector)` [strix/tools/reporting/tool.py:113-132](), [strix/tools/reporting/tool.py:153-154]().

Sources: [strix/tools/reporting/tool.py:30-39](), [strix/tools/reporting/tool.py:113-132](), [strix/tools/reporting/tool.py:135-154]()

---

## Counterevidence, Confidence, and Fix-Verification Gates

To minimize false positives and ensure rigorous analysis, Strix reports incorporate advanced epistemic fields [tests/test_reporting_fields.py:96-130]():
- `counterevidence`: Documents what defensive measures or alternative interpretations were checked (e.g., checking for CSP headers or input sanitization filters) [tests/test_reporting_fields.py:108]()
- `confidence`: Bounded to `high`, `medium`, or `low` (`_VALID_CONFIDENCE`) [strix/tools/reporting/tool.py:171](), [tests/test_reporting_fields.py:109]()
- `severity_change_conditions`: States hypothetical conditions that would alter the severity rating [tests/test_reporting_fields.py:110]()
- `fix_effort`: Bounded to `trivial`, `low`, `medium`, or `high` (`_VALID_FIX_EFFORT`) [strix/tools/reporting/tool.py:170](), [tests/test_reporting_fields.py:111]()
- `fix_pr_body`: Generative pull-request text to fix the vulnerability [tests/test_reporting_fields.py:118]()
- `finding_class`: Differentiates between `"dynamic"` findings and `"dependency_cve"` findings [tests/test_reporting_fields.py:126]()

Sources: [strix/tools/reporting/tool.py:170-171](), [tests/test_reporting_fields.py:96-130]()

---

## Dependency Findings (SCA) and Reachability Integration

Supply-chain vulnerabilities identified via Software Composition Analysis (SCA) bypass the standard dynamic PoC requirement under specific conditions governed by the `dependency-cve-scanning` skill [strix/skills/custom/dependency_cve_scanning.md:15-23]().

### Dependency CVE Tool Mechanics
Agents invoke `create_dependency_report` to document vulnerable package pins discovered in lockfiles (e.g., `package-lock.json`, `poetry.lock`, `go.mod`) [strix/skills/custom/dependency_cve_scanning.md:57-60](). These reports include package metadata (`package_name`, `package_ecosystem`, `installed_version`, `fixed_version`) and reachability assessments [strix/skills/custom/dependency_cve_scanning.md:115-122]().

### Natural Language Space to Code Entity Space: SCA & Reachability Flow

Title: "Dependency CVE Reporting and Reachability Pipeline"
```mermaid
sequenceDiagram
    participant Skill as "DependencyCVEScanSkill<br/>(dependency_cve_scanning.md)"
    participant Tool as "create_dependency_report<br/>(strix.tools.reporting.tool)"
    participant Worker as "_do_create_dependency<br/>(strix.tools.reporting.tool)"
    participant State as "ReportState<br/>(strix.report.state)"

    Skill->>Tool: "Invoke create_dependency_report with SCA JSON & Reachability"
    Tool->>Worker: "Validate dependency metadata & severity"
    Worker->>State: "add_vulnerability_report(finding_class=dependency_cve)"
    State->>State: "Persist to vulnerabilities.json & markdown"
    State-->>Worker: "Return generated report ID"
    Worker-->>Tool: "Return success result"
    Tool-->>Skill: "Report filed successfully"
```

Sources: [strix/skills/custom/dependency_cve_scanning.md:1-24](), [strix/tools/reporting/tool.py:1-6]()

---

## Read-Only Querying and Artifact Persistence

Agents coordinate their scanning progress by querying existing reports [strix/tools/reporting/tool.py:3-5](). 

### Querying Tools
- `list_reports` executes `_do_list_reports`, returning summary metadata, pagination/filtering counts, and severity breakdowns without cluttering the context window with full exploit scripts.
- `get_report` executes `_do_get_report`, fetching the complete technical record of a single vulnerability.

### Persistence Safety (`csv_safe` and `safe_fence`)
When reports are flushed to disk via `write_vulnerabilities` (`strix/report/writer.py`), two critical security guards protect downstream consumers:
1. `csv_safe`: Neutralizes formula injection triggers (`=`, `+`, `-`, `@`, tab, carriage return) in CSV exports by prefixing cells with an apostrophe (CWE-1236).
2. `safe_fence`: Dynamically measures backtick runs inside LLM-authored PoC scripts and code snippets, generating markdown fences one backtick wider than the inner payload to prevent breakout attacks.

Sources: [strix/tools/reporting/tool.py:3-5]()

---

# Page: Report State and Artifact Writing

# Report State and Artifact Writing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strix/report/state.py](strix/report/state.py)
- [strix/report/usage.py](strix/report/usage.py)
- [strix/report/writer.py](strix/report/writer.py)
- [tests/test_cost_tracking.py](tests/test_cost_tracking.py)
- [tests/test_fenced_code.py](tests/test_fenced_code.py)
- [tests/test_list_reports.py](tests/test_list_reports.py)
- [tests/test_report_writer.py](tests/test_report_writer.py)

</details>



This page documents how Strix manages per-scan product artifact state and persists execution results via `ReportState`, `run.json`, individual vulnerability markdown files (`vulnerabilities/*.md`), the raw JSON index (`vulnerabilities.json`), and the CSV report index (`vulnerabilities.csv`). It also covers critical safety implementations including atomic file writes, CSV formula-injection mitigation, and CommonMark safe code fencing.

---

## 1. Overview of Report State and Persistence

The reporting and artifact persistence layer is split between live state tracking (`ReportState` in `strix/report/state.py`) and concrete artifact serializers (`strix/report/writer.py`). While the Agents SDK owns conversation history and tracing, `ReportState` maintains Strix-specific metadata, vulnerability findings, scan duration, and LLM usage ledgers.

### Data Flow: Report State to Serialized Artifacts

The following diagram bridges natural language concepts of scan execution and vulnerability reporting to the underlying code entities and output artifacts.

**Data Flow: Scan State to Persistent Artifacts**
```mermaid
flowchart TD
    subgraph "Natural Language Space"
        NLScan["\"Autonomous Penetration Test\""]
        NLVuln["\"Discovered Vulnerability Findings\""]
        NLRecord["\"Run Lifecycle & Metadata\""]
    end

    subgraph "Code Entity Space"
        RS["\"ReportState (strix/report/state.py)\""]
        RT["\"Reporting Tool (strix/tools/reporting/tool.py)\""]
        Writer["\"Artifact Writer (strix/report/writer.py)\""]
        Atomic["\"atomic_write_text()\""]
        CsvSafe["\"csv_safe()\""]
        SafeFence["\"safe_fence()\""]
    end

    subgraph "Output Artifacts"
        RunJson["\"run.json\""]
        VulnMd["\"vulnerabilities/*.md\""]
        VulnJson["\"vulnerabilities.json\""]
        VulnCsv["\"vulnerabilities.csv\""]
        ExecMd["\"penetration_test_report.md\""]
    end

    NLScan --> RS
    NLVuln --> RT
    RT --> RS
    NLRecord --> RS
    RS -- "Record Update" --> Writer
    Writer --> RunJson
    Writer --> ExecMd
    Writer --> VulnJson
    Writer --> VulnMd
    Writer --> VulnCsv
    CsvSafe --> VulnCsv
    SafeFence --> VulnMd
    Atomic --> RunJson
    Atomic --> VulnMd
    Atomic --> VulnJson
    Atomic --> VulnCsv
```

Sources: [strix/report/state.py:195-202](), [strix/report/writer.py:35-67](), [strix/report/writer.py:119-187]()

---

## 2. `ReportState` and `run.json`

The `ReportState` class (`strix/report/state.py`) is instantiated per scan session to track execution metrics, vulnerability lists, and scan configurations.

### Key Responsibilities of `ReportState`
- **Run Identification**: Manages run names, unique identifiers, timestamps, and package versions [strix/report/state.py:56-62]().
- **Finding Collection**: Stores raw vulnerability report dictionaries and handles hydration from disk when resuming prior runs [tests/test_list_reports.py:45-74]().
- **State Serialization**: Persists run metadata and records via `run.json` using `write_run_record` and `read_run_record` [strix/report/writer.py:119-136]().
- **Title Sanitization**: Automatically normalizes finding titles via `_clean_title` to replace control characters with spaces and prevent formatting corruption in markdown headings, CSV cells, and the TUI [strix/report/state.py:115-123](), [tests/test_list_reports.py:31-43]().

Sources: [strix/report/state.py:56-62](), [strix/report/state.py:115-123](), [strix/report/writer.py:119-136](), [tests/test_list_reports.py:31-74]()

---

## 3. Vulnerability Artifact Structure

When vulnerabilities are filed via reporting tools or stored in memory, Strix generates a structured suite of artifact files under the scan's run directory [strix/report/writer.py:148-187]().

### Artifact Types
1. **Individual Markdown Reports (`vulnerabilities/{id}.md`)**: Each vulnerability gets a dedicated markdown document generated by `write_vulnerabilities` [strix/report/writer.py:148-163](). It includes severity headers, target details, descriptions, impact analysis, technical root cause, proof of concept code, and remediation steps [tests/test_report_writer.py:65-116]().
2. **JSON Index (`vulnerabilities.json`)**: A complete, serialized JSON array containing every vulnerability finding recorded during the scan [strix/report/writer.py:186-187]().
3. **CSV Index (`vulnerabilities.csv`)**: A spreadsheet-compatible index sorting findings by severity order (`critical` to `info`) and timestamp [strix/report/writer.py:165-184]().

### Vulnerability Persistence Sequence

**Sequence: Writing Vulnerability Artifacts**
```mermaid
sequenceDiagram
    participant State as "ReportState (strix/report/state.py)"
    participant Writer as "strix/report/writer.py"
    participant FS as "Filesystem (run_dir)"

    State->>Writer: "write_vulnerabilities(run_dir, vulnerability_reports, saved_vuln_ids)"
    Writer->>FS: "Ensure vulnerabilities/ directory exists"
    loop For each unsaved report
        Writer->>Writer: "render_vulnerability_md(report)"
        Writer->>FS: "atomic_write_text(vulnerabilities/{id}.md)"
    end
    Writer->>Writer: "Sort reports by _SEVERITY_ORDER & timestamp"
    Writer->>Writer: "Generate CSV buffer with csv_safe() formatting"
    Writer->>FS: "atomic_write_text(vulnerabilities.csv)"
    Writer->>FS: "atomic_write_text(vulnerabilities.json)"
```

Sources: [strix/report/writer.py:27-28](), [strix/report/writer.py:148-187](), [tests/test_report_writer.py:141-166]()

---

## 4. Safety Mechanisms: Atomic Writes, CSV Injection, and Safe Fencing

Strix enforces strict safety guards when writing artifacts to protect against filesystem corruption, spreadsheet formula injection, and Markdown breakages caused by LLM- or target-authored output.

### Atomic Writes
To prevent partial or corrupted file writes during asynchronous agent execution, file persistence relies on atomic write utilities that write to a temporary file in the target directory and perform an atomic POSIX rename.

### CSV Formula-Injection Safety (`csv_safe`)
Vulnerability titles and metadata often quote text extracted directly from scanned targets. Attackers or vulnerable applications can supply strings beginning with spreadsheet formula triggers (`=`, `+`, `-`, `@`, tab, or carriage return) [strix/report/writer.py:29-32](). 
- The `csv_safe` function checks for these prefixes and prepends a single quotation mark (`'`) [strix/report/writer.py:35-54]().
- This forces spreadsheet software (Excel, LibreOffice Calc, Google Sheets) to treat the cell contents as literal text rather than executing embedded macros or malicious formula expressions (CWE-1236) [strix/report/writer.py:38-48]().

### Safe Fencing (`safe_fence`)
Agent-generated PoC scripts or code snippets may contain their own markdown code blocks (e.g., ``` runs) [strix/report/writer.py:31-33](). 
- The `safe_fence` function inspects content for existing backtick sequences and calculates the longest run [strix/report/writer.py:56-67]().
- It generates an opening and closing fence with **one more backtick** than the longest inner run (minimum 3), ensuring embedded backticks never break out of the markdown block [strix/report/writer.py:62-66](), [tests/test_fenced_code.py:74-78]().

### Safety Enforcement Architecture

**Architecture: Artifact Safety Guards**
```mermaid
flowchart TD
    subgraph "Input Data"
        Title["\"Attacker-Influenced Title (e.g. =HYPERLINK(...))\""]
        PoC["\"PoC Code containing ``` blocks\""]
        RawFile["\"Unsaved Run Data\""]
    end

    subgraph "Safety Enforcement (strix/report/writer.py)"
        CsvSafe["\"csv_safe()\""]
        SafeFence["\"safe_fence()\""]
        Atomic["\"atomic_write_text()\""]
    end

    subgraph "Safe Output Artifacts"
        SafeCsv["\"Neutralized CSV cell ('+value)\"""]
        SafeMd["\"Extended fence (```` ... ````)\"""]
        SafeDisk["\"Uncorrupted Disk State\""]
    end

    Title --> CsvSafe --> SafeCsv --> VulnCsv["\"vulnerabilities.csv\""]
    PoC --> SafeFence --> SafeMd --> VulnMd["\"vulnerabilities/*.md\""]
    RawFile --> Atomic --> SafeDisk --> RunJson["\"run.json / run files\""]
```

Sources: [strix/report/writer.py:29-67](), [tests/test_report_writer.py:117-140](), [tests/test_report_writer.py:178-188]()

---

# Page: Finding Deduplication

# Finding Deduplication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strix/config/loader.py](strix/config/loader.py)
- [strix/config/models.py](strix/config/models.py)
- [strix/config/settings.py](strix/config/settings.py)
- [strix/core/inputs.py](strix/core/inputs.py)
- [strix/report/dedupe.py](strix/report/dedupe.py)
- [tests/test_config_loader.py](tests/test_config_loader.py)
- [tests/test_dedupe_model.py](tests/test_dedupe_model.py)
- [tests/test_inputs.py](tests/test_inputs.py)
- [tests/test_models.py](tests/test_models.py)
- [tests/test_runner_rate_limit.py](tests/test_runner_rate_limit.py)
- [tests/test_unknown_tool_recovery.py](tests/test_unknown_tool_recovery.py)

</details>



## Purpose and Scope

This document describes Strix's LLM-based vulnerability deduplication system, which prevents duplicate vulnerability reports from being created during security scans [strix/report/dedupe.py:1-40](). The deduplication system analyzes candidate vulnerability reports against existing reports to determine if they describe the same underlying security issue [strix/report/dedupe.py:66-68]().

The deduplication logic is centralized in helper functions and evaluation routines within `strix/report/dedupe.py`, leveraging Large Language Models (LLMs) to perform semantic and technical analysis of findings [strix/report/dedupe.py:1-190](). Strix supports using a dedicated model specifically for deduplication tasks to optimize performance and cost [strix/report/dedupe.py:33-64]().

Sources: [strix/report/dedupe.py:1-190]()

---

## Overview

The vulnerability deduplication system is implemented in `strix/report/dedupe.py` [strix/report/dedupe.py:1-190](). It uses an LLM prompt configuration to perform intelligent comparison of vulnerability reports, considering deeper technical context including root cause, affected components, and exploitation methods [strix/report/dedupe.py:70-76]().

The system is invoked when an agent attempts to create a vulnerability report via reporting tools [strix/report/dedupe.py:1-190](). Before persisting a new report, the system checks existing reports maintained in the global report state via `get_global_report_state` [strix/report/state.py:19-20]().

Sources: [strix/report/dedupe.py:1-190](), [strix/report/state.py:19-20]()

---

## Deduplication Decision Flow

The following diagram bridges natural language comparison concepts to the concrete code entities in `strix/report/dedupe.py`.

**Vulnerability Comparison Workflow**
```mermaid
flowchart TD
    AgentAction["AgentAction"] --> ToolCall["create_vulnerability_report"]
    ToolCall --> CheckExisting{"AnyExistingReports?"}
    CheckExisting -->|No| ReturnNew["ReturnFalseDuplicate"]
    CheckExisting -->|Yes| DepCheck["_dependency_identity\nstrix/report/dedupe.py:162-177"]
    DepCheck -->|MatchFound| ReturnDep["ReturnIdentityMatch"]
    DepCheck -->|NoMatch| PrepareCandidate["_prepare_report_for_comparison\nstrix/report/dedupe.py:136-159"]
    PrepareCandidate --> ResolveLLM["resolve_dedupe_model\nstrix/report/dedupe.py:51-64"]
    ResolveLLM --> CallLLM["ModelGetResp\nDEDUPE_SYSTEM_PROMPT\nstrix/report/dedupe.py:66-133"]
    CallLLM --> ParseJSON["ParseDedupeResponseJSON"]
    ParseJSON --> ReturnResult["ReturnResultDict"]
    CallLLM -.->|Exception| CatchError["CatchErrorFallback"]
    CatchError --> ReturnErrorFallback["ReturnFalseDuplicate"]
    ReturnNew --> End([End])
    ReturnDep --> End
    ReturnResult --> End
    ReturnErrorFallback --> End
```

Sources: [strix/report/dedupe.py:51-177](), [strix/report/dedupe.py:66-133]()

---

## Dependency Identity Matching

Before invoking the LLM for general vulnerabilities, the system performs a deterministic check for dependency-related vulnerabilities (CVEs) via helper functions defined in `strix/report/dedupe.py` [strix/report/dedupe.py:162-177]().

### Identity Matching Rules
Dependency reports use package identity and manifest location to determine duplicates:
- **Exact Match:** Same CVE, same package name, and same ecosystem results in a duplicate [strix/report/dedupe.py:162-177]().
- **Manifest Isolation:** Same CVE/package observed in two different manifest files (e.g., separate lockfiles in a monorepo) are treated as distinct findings via `_distinct_manifest_paths` [strix/report/dedupe.py:187-190]().
- **Normalization:** The `_dependency_identity` function extracts normalized CVE, ecosystem, and package name for these comparisons [strix/report/dedupe.py:162-177]().

Sources: [strix/report/dedupe.py:162-190]()

---

## Dedicated Dedupe Model Configuration

Strix allows configuring a specific LLM for deduplication, separate from the main agent model, via `DedupeSettings` [strix/config/settings.py:98-118]().

### Configuration Isolation
To prevent configuration clobbering between the main model and the dedupe model, Strix binds credentials to the specific model client via `resolve_dedupe_model` [strix/report/dedupe.py:51-64]() and configures request attributes via `_dedupe_model_settings` [strix/report/dedupe.py:33-49]().

| Setting | Environment Variable | Description |
|---------|----------------------|-------------|
| Model | `STRIX_DEDUPE_MODEL` | The LLM to use for dedupe [strix/config/settings.py:101-101]() |
| Effort | `STRIX_DEDUPE_REASONING_EFFORT` | Reasoning effort for the dedupe model [strix/config/settings.py:102-105]() |
| API Key | `DEDUPE_LLM_API_KEY` | Dedicated API key for dedupe [strix/config/settings.py:106-106]() |
| API Base | `DEDUPE_LLM_API_BASE` | Dedicated endpoint for dedupe [strix/config/settings.py:107-107]() |
| Headers | `DEDUPE_LLM_EXTRA_HEADERS` | Custom headers for the dedupe request [strix/config/settings.py:108-112]() |

If no dedicated model is configured, the system falls back to the main LLM configuration via `llm.extra_headers` [strix/report/dedupe.py:46-46]().

Sources: [strix/config/settings.py:98-118](), [strix/report/dedupe.py:33-64]()

---

## Report Comparison Preparation & Data Flow

Before comparison, reports are cleaned and truncated via `_prepare_report_for_comparison` [strix/report/dedupe.py:136-159]().

**Data Preparation Pipeline**
```mermaid
flowchart LR
    FullReport["FullVulnerabilityReport"] --> FilterFields["_prepare_report_for_comparison\nrelevant_fields\nstrix/report/dedupe.py:136-149"]
    FilterFields --> CheckLength{"FieldLengthGT8000\nstrix/report/dedupe.py:155"}
    CheckLength -->|Yes| Truncate["TruncateString\nstrix/report/dedupe.py:156"]
    CheckLength -->|No| Keep["KeepOriginalValue"]
    Truncate --> CleanedReport["CleanedReportDict"]
    Keep --> CleanedReport
```

Sources: [strix/report/dedupe.py:136-159]()

---

## Deduplication Rules and System Prompt

The deduplication logic is driven by the criteria defined in `DEDUPE_SYSTEM_PROMPT` [strix/report/dedupe.py:66-133]().

### Critical Deduplication Rules

1. **SAME VULNERABILITY Criteria** [strix/report/dedupe.py:72-76]():
   - Same root cause.
   - Same affected component/endpoint/file.
   - Same exploitation method or attack vector.
   - Fixed by the same code patch.

2. **NOT DUPLICATES Criteria** [strix/report/dedupe.py:78-84]():
   - Different endpoints despite same vulnerability type.
   - Different parameters in the same endpoint.
   - Different root causes.
   - Different severity levels due to distinct impact.

3. **ARE DUPLICATES Despite** [strix/report/dedupe.py:85-91]():
   - Differently worded titles or descriptions.
   - Varying levels of detail.
   - Payloads differing while exploiting the same underlying flaw.

Sources: [strix/report/dedupe.py:66-133]()

---

## Error Handling and Fallback Behavior

The system implements a robust fallback strategy to ensure runtime errors or parsing failures do not block valid findings [strix/report/dedupe.py:1-190]():
- If no existing reports exist, it returns non-duplicate status [strix/report/dedupe.py:1-190]().
- If an identity match is found, the deterministic check bypasses the LLM call [strix/report/dedupe.py:162-177]().
- If an LLM API exception or parsing failure occurs, the system catches the error, logs it, and defaults to `is_duplicate=false` [strix/report/dedupe.py:1-190]().

Sources: [strix/report/dedupe.py:1-190]()

---

# Page: SARIF and PDF Export

# SARIF and PDF Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [strix/interface/tui/internal/app/vuln_report.go](strix/interface/tui/internal/app/vuln_report.go)
- [strix/interface/viewer/report_pdf.py](strix/interface/viewer/report_pdf.py)
- [strix/report/sarif.py](strix/report/sarif.py)
- [tests/test_report_pdf.py](tests/test_report_pdf.py)
- [tests/test_sarif.py](tests/test_sarif.py)
- [tests/test_sarif_stride.py](tests/test_sarif_stride.py)
- [tests/test_state_repo_context.py](tests/test_state_repo_context.py)

</details>



## Purpose and Scope
This page details the implementation of security export formats in Strix, focusing on two primary output pipelines:
1. **SARIF 2.1.0 Generation** (`strix/report/sarif.py`): Builds GitHub code-scanning compatible Static Analysis Results Interchange Format documents, mapping Strix vulnerabilities, code locations, suggested fixes, and STRIDE threat-model categories [strix/report/sarif.py:1-47]().
2. **Encrypted Branded PDF Reports** (`strix/interface/viewer/report_pdf.py`): Generates a professional, locally-rendered PDF document containing complete finding details, proof-of-concept scripts, and executive summaries, secured end-to-end with AES-256 encryption [strix/interface/viewer/report_pdf.py:1-12]().

Sources: `strix/report/sarif.py:1-47`, `strix/interface/viewer/report_pdf.py:1-12`

---

## SARIF 2.1.0 Architecture and Data Flow
The SARIF generation engine translates internal Strix vulnerability records into the OASIS SARIF 2.1.0 schema. It is invoked automatically during artifact saving to emit `findings.sarif` alongside markdown and JSON indexes [strix/report/sarif.py:10-15]().

Key architectural behaviors include:
- **Rule Keying and Normalization**: Rules are keyed on CWE identifiers (e.g., `CWE-NNN`), falling back to CVEs, finding IDs, or title slugs. Raw CWE string variants (e.g., `CWE-306`, `cwe: 306`, `306`) are normalized to the canonical `CWE-NNN` form [strix/report/sarif.py:16-20]().
- **Severity Collapse**: Strix's five-tier severity model (`critical`, `high`, `medium`, `low`, `info`) collapses into SARIF's three result levels (`error`, `warning`, `note`), preserving original labels and CVSS scores in `result.properties.strix` [strix/report/sarif.py:21-24](), [strix/report/sarif.py:79-88]().
- **Security-Severity Scoring**: GitHub code-scanning metric `rule.properties['security-severity']` is populated directly from CVSS scores or conservative fallback maps [strix/report/sarif.py:25-27](), [strix/report/sarif.py:90-100]().
- **Fix Generation**: Findings containing `code_locations[].fix_before` and `fix_after` emit SARIF `fixes` structures, allowing one-click remediation suggestions in code-scanning dashboards [strix/report/sarif.py:31-33]().
- **Synthetic Fallback Locations**: Locationless findings (such as pure DAST results) are anchored to `SECURITY.md` with `properties.synthetic_location: true` to prevent data loss [strix/report/sarif.py:34-42]().

Diagram: SARIF Export Pipeline (Natural Language to Code Entity Space)
```mermaid
graph TD
    ReportState_save_artifacts["ReportState._save_artifacts()"] -->|passing findings list| write_sarif["write_sarif()"]
    write_sarif --> build_sarif_report["build_sarif_report()"]
    build_sarif_report --> NormalizeRules["Rule & CWE Normalization"]
    NormalizeRules --> MapLocations["Physical & Logical Location Mapping"]
    MapLocations --> OutputSarif["findings.sarif JSON Output"]
```
Sources: `strix/report/sarif.py:1-47`, `tests/test_sarif.py:34-47`

---

## STRIDE Threat-Model Mapping
Strix maps CWE identifiers to STRIDE threat-model legs (Spoofing, Tampering, Repudiation, Information disclosure, Denial of service, Elevation of privilege) via `_CWE_TO_STRIDE` [strix/report/sarif.py:103-113](). 

Each rule carries one or more `stride:<leg>` tags in its properties, which results inherit automatically via `ruleId`:
- **Spoofing (S)**: Authentication and identity issues (e.g., `CWE-287`, `CWE-306`) [strix/report/sarif.py:114-128]().
- **Tampering (T)**: Integrity and injection issues (e.g., `CWE-20`, `CWE-89`) [strix/report/sarif.py:129-141]().
- **Repudiation (R)**: Logging and audit gaps (e.g., `CWE-778`) [strix/report/sarif.py:142-146]().
- **Information disclosure (I)**: Confidentiality leaks (e.g., `CWE-200`) [strix/report/sarif.py:147-149]().

Unmapped or missing CWEs fall back to `_DEFAULT_STRIDE_LEGS` (`T` and `I`) to eliminate coverage gaps [strix/report/sarif.py:110-113]().

Diagram: STRIDE Mapping Flow (Natural Language to Code Entity Space)
```mermaid
graph TD
    FindingRecord["Finding Record with CWE-306"] -->|evaluated by| stride_legs_func["_stride_legs_for_cwe()"]
    stride_legs_func -->|looks up dictionary| CWE_TO_STRIDE["_CWE_TO_STRIDE"]
    CWE_TO_STRIDE -->|attaches tags| RuleProps["Rule Properties Tags: stride:S, stride:E"]
    RuleProps -->|inherited via ruleId| SarifResult["SARIF Result Entity"]
```
Sources: `strix/report/sarif.py:103-149`, `tests/test_sarif_stride.py:41-48`

---

## Repository Context and Provenance
When scanning git repositories, `ReportState._sarif_repository_context()` inspects targets and local clone paths to inject `versionControlProvenance` and `automationDetails` into the SARIF run record [tests/test_state_repo_context.py:32-94](). 

This extracts repository full names, active commit hashes (`HEAD`), and branch references (`refs/heads/...`), enabling ASPM platforms and GitHub code-scanning to bind alerts directly to the exact source commit [tests/test_state_repo_context.py:53-94]().

Sources: `strix/report/sarif.py:37-39`, `tests/test_state_repo_context.py:53-95`

---

## Encrypted Branded PDF Report Pipeline
The PDF reporting pipeline located in `strix/interface/viewer/report_pdf.py` renders professional pentest reports locally without relying on external headless browsers or heavy layout engines [strix/interface/viewer/report_pdf.py:1-12]().

### Layout and Flowable Architecture
The PDF layout is constructed using ReportLab flowables:
- **`_NumberedCanvas`**: A custom two-pass canvas implementation that computes total page counts and overlays the `Page X of Y` footer on every page following the cover sheet [strix/interface/viewer/report_pdf.py:95-120]().
- **`_LogoMark`**: A vector-drawn rounded-square Strix brand mark rendered inline without external raster asset dependencies [strix/interface/viewer/report_pdf.py:121-139]().
- **Typography and Inline Markdown**: Markdown formatting inside findings and summaries is parsed using `markdown_it` under strict configurations (`_INLINE_MD`) and translated into ReportLab-compatible XML tags via `_inline_md()` and `_esc()` [strix/interface/viewer/report_pdf.py:78-93](), [strix/interface/viewer/report_pdf.py:140-200]().

### Encryption Pipeline
Because PDF reports include complete proof-of-concept exploit code and sensitive vulnerability details, they are encrypted end-to-end:
1. `generate_report_pdf()` compiles the document into raw bytes [strix/interface/viewer/report_pdf.py:1-6]().
2. `generate_password()` creates a cryptographically secure random password via `secrets` [strix/interface/viewer/report_pdf.py:18](), [strix/interface/viewer/report_pdf.py:80-85]().
3. `encrypt_pdf()` applies AES-256 encryption via `pypdf.PdfWriter` [strix/interface/viewer/report_pdf.py:24](), [strix/interface/viewer/report_pdf.py:87-95]().
4. The password is displayed exclusively to the local dashboard session and never transmitted externally [strix/interface/viewer/report_pdf.py:7-12]().

Diagram: PDF Generation and Encryption Pipeline (Natural Language to Code Entity Space)
```mermaid
graph TD
    generate_report_pdf["generate_report_pdf()"] -->|builds unencrypted stream| NumberedCanvas["_NumberedCanvas"]
    NumberedCanvas -->|renders layout and Flowables| RawBytes["Raw PDF Bytes"]
    RawBytes --> generate_password["generate_password()"]
    generate_password --> encrypt_pdf["encrypt_pdf()"]
    encrypt_pdf -->|applies AES-256 via pypdf| EncryptedPDF["Encrypted PDF Report Payload"]
```
Sources: `strix/interface/viewer/report_pdf.py:1-139`, `tests/test_report_pdf.py:73-117`

---

# Page: Usage, Cost and Pricing Tracking

# Usage, Cost and Pricing Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strix/report/pricing.py](strix/report/pricing.py)
- [strix/report/state.py](strix/report/state.py)
- [strix/report/usage.py](strix/report/usage.py)
- [tests/test_cost_tracking.py](tests/test_cost_tracking.py)
- [tests/test_pricing.py](tests/test_pricing.py)

</details>



## Purpose and Scope

This page documents the technical implementation of token usage accounting, model pricing tables, cost tracking per run, and subscription-run handling within Strix. Strix maintains comprehensive accounting of all Large Language Model (LLM) interactions across multi-agent penetration-testing sessions. This ensures precise visibility into operational expenditures, token consumption per agent specialist, and automated handling of flat-rate model subscriptions.

---

## 1. Token Usage Accounting

Token accounting is coordinated by the `LLMUsageLedger` class defined in `strix/report/usage.py` [strix/report/usage.py:33-50](), which ingests native `Usage` objects from the underlying Agents SDK. 

When agents execute reasoning turns or tool calls, token metrics (input tokens, output tokens, total tokens, and request counts) are recorded per agent identifier and aggregated globally via `LLMUsageLedger.record()` [strix/report/usage.py:51-77]().

Title: "Token Usage Accounting Flow"
```mermaid
graph TD
    subgraph "Execution Layer"
        A["AgentLoopExecution"] -->|RawSDKUsage| B["LLMUsageLedger.record()"]
    end
    subgraph "Aggregation Layer"
        B -->|UpdateTotals| C["self._total_usage"]
        B -->|UpdatePerAgent| D["self._agent_usage"]
        B -->|TrackMetadata| E["self._agent_metadata"]
    end
    subgraph "Serialization"
        C -->|ExportRecord| F["LLMUsageLedger.to_record()"]
        D -->|SerializeAgents| F
    end
```
Sources: [strix/report/usage.py:33-145]()

The `LLMUsageLedger` exposes key management functions:
* `record(agent_id, usage, agent_name, model)`: Accumulates token metrics for a specific agent and records associated model metadata [strix/report/usage.py:51-77]().
* `to_record()`: Serializes aggregate usage and per-agent token/cost breakdowns into a dictionary suitable for persistence in run artifacts (`run.json`) [strix/report/usage.py:119-145]().
* `hydrate(raw_usage)`: Reconstructs ledger state from persisted run metadata [strix/report/usage.py:147-186]().

Sources: [strix/report/usage.py:33-186]()

---

## 2. Model Pricing Tables and Resolution

To calculate local cost estimates when provider-reported costs are unavailable, Strix resolves model identifiers against LiteLLM's internal pricing database using `resolve_litellm_model()` in `strix/report/pricing.py` [strix/report/pricing.py:10-54]().

Title: "Model Name Resolution Pipeline"
```mermaid
graph TD
    subgraph "Resolution Layer"
        A["ModelIdentifierString"] -->|Input| B["resolve_litellm_model()"]
        B -->|StripPrefixes| C["NormalizeName"]
        C -->|Lookup| D["litellm.model_cost Registry"]
        D -->|MatchProviderPricing| E["QualifiedModelString"]
    end
```
Sources: [strix/report/pricing.py:10-54]()

The resolution pipeline handles bare model names, provider-prefixed names, and ambiguity resolution:
1. Strips prefixes such as `litellm/`, `any-llm/`, and `openai/` [strix/report/pricing.py:16-19]().
2. Checks exact matches against `litellm.model_cost` [strix/report/pricing.py:27]().
3. Resolves bare model names by inspecting associated `litellm_provider` attributes or matching unique pricing entries across competing providers [strix/report/pricing.py:28-52]().

Sources: [strix/report/pricing.py:10-54](), [tests/test_pricing.py:12-129]()

---

## 3. Cost Tracking per Run

Strix captures costs through two primary mechanisms: provider-reported costs via LiteLLM cost callbacks (`litellm_cost_callback`) and fallback estimations computed via token counts and pricing tables [strix/report/usage.py:72-76](), [tests/test_cost_tracking.py:41-167]().

### Observed vs. Estimated Cost Flow

Title: "Cost Capture Decision Flow"
```mermaid
graph TD
    subgraph "Cost Capture Mechanism"
        A["LLMResponseReceived"] --> B{ObservedCostPresent?}
        B -->|Yes| C["litellm_cost_callback"]
        C -->|RecordCost| D["LLMUsageLedger.record_observed_cost()"]
        B -->|No| E["_estimate_litellm_cost()"]
        E -->|LookupPricing| F["resolve_litellm_model()"]
        F -->|ComputeCost| D
    end
```
Sources: [strix/report/usage.py:72-84](), [tests/test_cost_tracking.py:51-167]()

### OpenRouter Streaming and BYOK Support
For providers like OpenRouter or Bring-Your-Own-Key (BYOK) setups, cost details may include upstream inference costs or streaming response identifiers. Strix hooks into LiteLLM callbacks to extract hidden cost parameters, sum upstream inference costs when applicable, and reconcile streamed responses using response IDs [tests/test_cost_tracking.py:41-189]().

Sources: [tests/test_cost_tracking.py:41-189]()

---

## 4. Subscription-Run Handling

When executing scans under flat-rate model subscriptions (e.g., ChatGPT subscription tokens via Codex integration), per-token metered costs do not apply. Strix accommodates this via the `zero_cost` flag on `LLMUsageLedger` [strix/report/usage.py:48-49]().

When `zero_cost` is enabled:
* Token usage metrics continue to be collected and broken down per agent for observability [strix/report/usage.py:59-71]().
* Observed cost ingestion via `record_observed_cost()` is ignored [strix/report/usage.py:79-84]().
* Local cost estimation calls are bypassed entirely [strix/report/usage.py:72]().
* Total cost reports explicitly evaluate to `$0.00` [strix/report/usage.py:114-117]().

Sources: [strix/report/usage.py:47-117](), [tests/test_pricing.py:78-93]()

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strix/interface/cli.py](strix/interface/cli.py)
- [strix/interface/main.py](strix/interface/main.py)
- [strix/interface/utils.py](strix/interface/utils.py)

</details>





## Purpose and Scope

This page provides a high-level overview of the user interfaces provided by Strix, spanning headless terminal execution, interactive terminal dashboards, local web viewing, and managed cloud control planes. Strix caters to different execution environments and workflows through dedicated interface modules.

For detailed documentation, refer to the child pages:
- [Entrypoint and CLI Arguments](#9.1)
- [Non-Interactive CLI Mode](#9.2)
- [Interactive TUI](#9.3)
- [Local Viewer Dashboard](#9.4)
- [Managed Cloud CLI](#9.5)

---

## Interface Architecture Overview

Strix initiates all local interactions through the central entrypoint function `main()` in `strix/interface/main.py`, which parses arguments using `parse_arguments()`, validates environment settings via `validate_environment()`, warms up model connections, and routes execution to the appropriate interface modality based on user commands [strix/interface/main.py:1-48]().

Title: "Strix Interface Dispatch Architecture"
```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Entrypoint["CLI Entrypoint"]
        EnvironmentValidation["Environment & Docker Validation"]
        DispatchEngine["Interface Dispatcher"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        main["main() strix/interface/main.py:1"] --> parse_args["parse_arguments() strix/interface/cli_args.py:1"]
        parse_args --> env_check["validate_environment() strix/interface/environment.py:22"]
        env_check --> warmup["warm_up_llm() strix/interface/main.py:138"]
        warmup --> dispatch{"Dispatch Mode"}
        dispatch -- "CLI" --> run_cli["run_cli() strix/interface/cli.py:41"]
        dispatch -- "TUI" --> run_tui["run_tui() strix/interface/interactive.py:24"]
        dispatch -- "View" --> run_view["run_view() strix/interface/viewer/cli.py:31"]
    end

    Entrypoint --> main
    EnvironmentValidation --> env_check
    DispatchEngine --> dispatch
```

**Sources:** [strix/interface/main.py:1-48](), [strix/interface/interactive.py:24-40](), [strix/interface/cli.py:41](), [strix/interface/viewer/cli.py:31-76]()

---

## 9.1 Entrypoint and CLI Arguments

The CLI command dispatcher `main()` parses options using `parse_arguments()`, validates environment dependencies and Docker configuration via `check_docker_installed()`, performs preflight checks, and handles background update checks before initializing scans [strix/interface/main.py:16-51]().

For deep technical details, see [Entrypoint and CLI Arguments](#9.1).

**Sources:** [strix/interface/main.py:16-51]()

---

## 9.2 Non-Interactive CLI Mode

Headless execution is managed by `run_cli()` in `strix/interface/cli.py`. It renders real-time status updates via `rich.live.Live`, executes vulnerability callbacks to format findings using `format_vulnerability_report()`, and registers signal handlers (`SIGINT`, `SIGTERM`) for safe exit and resource cleanup [strix/interface/cli.py:41-164]().

For deep technical details, see [Non-Interactive CLI Mode](#9.2).

**Sources:** [strix/interface/cli.py:41-164](), [strix/interface/utils.py:61-105]()

---

## 9.3 Interactive TUI

The interactive TUI provides a rich dashboard built on the Bubble Tea framework and supervised via `GoTuiRuntime` [strix/interface/tui/runtime.py:65](). It bridges the Python execution engine with a reactive UI controller, visualizing agent hierarchies, real-time tool execution, threat models, and vulnerability panels with resume history support [strix/interface/interactive.py:24]().

For deep technical details, see [Interactive TUI](#9.3).

**Sources:** [strix/interface/interactive.py:24-40](), [strix/interface/tui/runtime.py:65-115]()

---

## 9.4 Local Viewer Dashboard

The local viewer dashboard (`strix view`) serves run artifacts directly from disk via a lightweight `ThreadingHTTPServer` backed by `_ViewerState` and bundled React static assets [strix/interface/viewer/cli.py:31-76](), [strix/interface/viewer/server.py:1-39](). It enables post-hoc or live inspection of transcripts, agent graphs, and vulnerability reports, as well as encrypted PDF report generation.

Title: "Local Viewer Server and Transcript Architecture"
```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        ViewerCLI["Viewer CLI Request"]
        HTTPServer["HTTP Request Handler"]
        StateStore["On-Disk Run Artifacts"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        run_view["run_view() strix/interface/viewer/cli.py:31"] --> serve["serve() strix/interface/viewer/server.py:15"]
        serve --> viewerState["_ViewerState strix/interface/viewer/server.py:117"]
        viewerState --> makeHandler["_make_handler() strix/interface/viewer/server.py:147"]
        makeHandler --> transcript["build_run_state() strix/interface/viewer/transcript.py:17"]
        transcript --> diskReads["read_vulnerabilities() strix/interface/viewer/transcript.py:20"]
    end

    ViewerCLI --> run_view
    HTTPServer --> makeHandler
    StateStore --> diskReads
```

For deep technical details, see [Local Viewer Dashboard](#9.4).

**Sources:** [strix/interface/viewer/cli.py:31-76](), [strix/interface/viewer/server.py:1-146](), [strix/interface/viewer/transcript.py:17-21]()

---

## 9.5 Managed Cloud CLI

The `strix cloud` CLI subcommand group drives [app.strix.ai](https://app.strix.ai) remotely. It manages personal API tokens stored in configuration paths, workspace switching, scan orchestration, source archive uploads with SHA256 digest validation, idempotency checks, and billing/wallet management.

For deep technical details, see [Managed Cloud CLI](#9.5).

**Sources:** [strix/interface/main.py:62-70]()

---

## User Interface Ecosystem

Title: "Strix User Interface Ecosystem and Core Engine Integration"
```mermaid
flowchart TD
    subgraph InterfaceLayer["Interface Layer"]
        cli["run_cli() strix/interface/cli.py:41"]
        tui["run_tui() strix/interface/interactive.py:24"]
        viewer["serve() strix/interface/viewer/server.py:15"]
        cloud["strix cloud command"]
    end
    subgraph CoreEngine["Core Engine"]
        runner["run_strix_scan() strix/core/runner.py:17"]
        repState["ReportState strix/report/state.py:18"]
        sandbox["session_manager strix/runtime/session_manager.py:1"]
    end
    cli --> runner
    tui --> runner
    viewer -- "reads disk" --> repState
    cloud -- "HTTP API" --> cloudAPI["app.strix.ai"]
    runner --> repState
    runner --> sandbox
```

**Sources:** [strix/interface/cli.py:41](), [strix/interface/interactive.py:24-40](), [strix/interface/viewer/server.py:15](), [strix/core/runner.py:17](), [strix/report/state.py:18]()

---

# Page: Entrypoint and CLI Arguments

# Entrypoint and CLI Arguments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strix/interface/cli.py](strix/interface/cli.py)
- [strix/interface/cli_args.py](strix/interface/cli_args.py)
- [strix/interface/main.py](strix/interface/main.py)
- [strix/interface/resume_picker.py](strix/interface/resume_picker.py)
- [strix/interface/scan_setup.py](strix/interface/scan_setup.py)
- [strix/interface/update_check.py](strix/interface/update_check.py)
- [strix/interface/utils.py](strix/interface/utils.py)
- [strix/llm/warmup.py](strix/llm/warmup.py)
- [strix/report/__init__.py](strix/report/__init__.py)
- [strix/report/runs.py](strix/report/runs.py)
- [tests/test_cli_resume_picker.py](tests/test_cli_resume_picker.py)
- [tests/test_import_warmup.py](tests/test_import_warmup.py)
- [tests/test_install_script.py](tests/test_install_script.py)
- [tests/test_preflight_header_values.py](tests/test_preflight_header_values.py)
- [tests/test_preflight_timeout.py](tests/test_preflight_timeout.py)
- [tests/test_resume_picker.py](tests/test_resume_picker.py)
- [tests/test_run_summaries.py](tests/test_run_summaries.py)
- [tests/test_update_check.py](tests/test_update_check.py)

</details>



## Purpose and Scope

This document details the main entrypoint and command-line argument processing for Strix [strix/interface/main.py:1-68](), [strix/interface/cli_args.py:1-53](). It covers the `main()` dispatch mechanism handling subcommands (`scan`, `view`, `auth`, `completion`, `cloud`), command-line argument parsing and target inference (`parse_arguments`), interactive resume picking (`ResumePicker`), runtime environment and Docker validation (`validate_environment`, `check_docker_installed`, `check_header_safe_credentials`), background import warm-up (`start_import_warmup`), update checking (`start_background_check`), and LLM connection preflight (`warm_up_llm`, `preflight_model_connection`).

Sources: [strix/interface/main.py:1-68](), [strix/interface/cli_args.py:1-53](), [strix/interface/scan_setup.py:83-122](), [strix/llm/warmup.py:42-60]()

---

## Overall Initialization and Dispatch Flow

The Strix executable dispatches execution from `main()` in [strix/interface/main.py]() or through command routing defined in [strix/interface/cli_args.py](). To minimize cold-start latency from heavy dependencies, a background thread imports the scan engine graph concurrently with argument parsing [strix/llm/warmup.py:42-60]().

**Diagram: Initialization and Dispatch Sequence**
```mermaid
sequenceDiagram
    participant User as "User"
    participant Main as "strix/interface/main.py:main()"
    participant Warmup as "strix/llm/warmup:start_import_warmup()"
    participant ParseArgs as "strix/interface/cli_args:parse_arguments()"
    participant UpdateChk as "strix/interface/update_check:start_background_check()"
    participant EnvVal as "strix/interface/environment:validate_environment()"
    participant DockerChk as "strix/interface/environment:check_docker_installed()"
    participant LLMWarm as "strix/interface/main.py:warm_up_llm()"
    participant ScanRunner as "strix/interface/cli:run_cli()"

    User->>Main: "Execute strix CLI command"
    Main->>Warmup: "Spawn background thread for heavy modules"
    Main->>ParseArgs: "Parse CLI arguments and validate flags"
    ParseArgs-->>Main: "Return argparse.Namespace"
    Main->>UpdateChk: "Trigger background update check thread"
    Main->>EnvVal: "Validate environment settings and API keys"
    Main->>DockerChk: "Verify Docker daemon and sandbox image"
    Main->>LLMWarm: "Execute preflight model connection test"
    Main->>ScanRunner: "Delegate to run_cli() or run_tui()"
```
Sources: [strix/interface/main.py:1-58](), [strix/interface/cli_args.py:59-150](), [strix/llm/warmup.py:42-60]()

---

## CLI Argument Parsing, Target Resolution, and Resume Picker

Command-line argument parsing is implemented via Python's `argparse` module in `parse_arguments()` [strix/interface/cli_args.py:59-185](). It establishes validation rules for positive budgets (`_positive_budget`) [strix/interface/cli_args.py:37-46]() and turn counts (`_positive_int`) [strix/interface/cli_args.py:49-56](), while supporting multiple target sources (`--target`, `--target-list`) [strix/interface/cli_args.py:133-151](). 

When scanning history is requested or bare resume flags are passed without a specific run name, Strix invokes an inline interactive run picker implemented by `ResumePicker` [strix/interface/resume_picker.py:193-231]() backed by run summaries (`list_run_summaries`) [strix/report/runs.py:29-45]().

### Natural Language Space to Code Entity Space: Target Resolution

The CLI arguments map user-provided strings (URLs, local directories, git repositories, or Postman spec identifiers) into structured target dictionaries (`targets_info`) processed by the core execution engine.

**Diagram: Target Parsing and Inference Mapping**
```mermaid
flowchart TD
    UserInput["User CLI Target Input<br/>(--target / --target-list)"] --> ParseArg["strix/interface/cli_args:parse_arguments()"]
    ParseArg --> BuildTargets["strix/interface/scan_setup:build_targets_info()"]
    
    BuildTargets --> InferType["strix/interface/utils:infer_target_type()"]
    
    InferType -->|"Local Directory Path"| LocalCode["'type': 'local_code'<br/>'details': {'target_path': ...}"]
    InferType -->|"Git Repository URL"| GitRepo["'type': 'repository'<br/>'details': {'target_repo': ...}"]
    InferType -->|"Web Application URL"| WebApp["'type': 'web_application'<br/>'details': {'target_url': ...}"]
    InferType -->|"OpenAPI/Postman Spec"| ApiSpec["'type': 'api_spec'<br/>'details': {'source': ..., 'base_urls': ...}"]

    LocalCode --> ArgsNamespace["argparse.Namespace.targets_info"]
    GitRepo --> ArgsNamespace
    WebApp --> ArgsNamespace
    ApiSpec --> ArgsNamespace
```
Sources: [strix/interface/cli_args.py:133-151](), [strix/interface/scan_setup.py:172-199](), [strix/interface/utils.py:1-25](), [strix/interface/resume_picker.py:193-231](), [strix/report/runs.py:29-45]()

---

## Environment, Header Safety, and Docker Validation

Before launching a scan, Strix validates host prerequisites, container availability, and credential formatting.

### Credential and Header Safety Validation
- **Header Safety Checks:** `check_header_safe_credentials()` verifies that API keys and extra header strings do not contain non-ASCII control characters or invisible unicode characters (such as smart quotes or zero-width spaces) that would corrupt HTTP headers [strix/interface/scan_setup.py:83-101](), [tests/test_preflight_header_values.py:35-77]().
- **Docker Installation:** `check_docker_installed()` verifies that the `docker` executable is present and responsive [strix/interface/main.py:29]().
- **Sandbox Image Pulling:** `pull_docker_image()` ensures the sandbox image specified in settings is available locally, displaying download progress [strix/interface/main.py:30]().
- **Environment Settings:** `validate_environment()` checks for required environment variables and API credentials [strix/interface/main.py:31]().

### Natural Language Space to Code Entity Space: Environment & Sandbox Validation

**Diagram: Validation and Sandbox Provisioning Mapping**
```mermaid
flowchart TD
    Start["CLI Startup Validation"] --> ValEnv["strix/interface/environment:validate_environment()"]
    ValEnv --> CheckKey{"API Keys / Settings Valid?"}
    
    CheckKey -->|No| ExitErr["Exit 1 (Configuration Error Panel)"]
    CheckKey -->|Yes| CheckCreds["strix/interface/scan_setup:check_header_safe_credentials()"]
    
    CheckCreds -->|Invalid Chars| ExitCreds["Raise ValueError (Header Safety)"]
    CheckCreds -->|Valid| CheckDocker["strix/interface/environment:check_docker_installed()"]
    
    CheckDocker --> PullImage["strix/interface/environment:pull_docker_image()"]
    PullImage --> ResolveImage["strix/interface/cli:_resolve_sandbox_image()"]
    
    ResolveImage --> Ready["Sandbox Runtime Ready"]
```
Sources: [strix/interface/main.py:28-32](), [strix/interface/cli.py:32-38](), [strix/interface/scan_setup.py:83-101]()

---

## LLM Preflight, Warmup, and Error Handling

Strix performs robust model preflight validation and initializes provider error mapping to catch misconfigurations early.

### Model Warmup and Connection Testing
- **Model Warmup:** `warm_up_llm()` [strix/interface/main.py:111-184]() checks model configurations, verifies that bare models route correctly, and performs preflight requests with dedicated timeouts (`LLM_PREFLIGHT_TIMEOUT`, defaulting to 30s) [tests/test_preflight_timeout.py:39-52]().
- **Deduplication Model Validation:** If `settings.dedupe.model` is configured, `warm_up_llm()` validates the deduplication model route using its independent headers and base endpoints [strix/interface/main.py:160-176](), [tests/test_preflight_timeout.py:95-132]().
- **Background Import Warmup:** `start_import_warmup()` spawns a daemon thread importing heavy packages (`strix.core.runner`, `litellm`, `caido_sdk_client`) to overlap I/O overhead while `wait_for_import_warmup()` ensures synchronization before the main thread accesses the agent engine [strix/llm/warmup.py:34-60]().
- **Subscription Error Hints:** `_subscription_error_hint()` [strix/interface/main.py:88-108]() detects ChatGPT subscription authorization failures and provides guidance to re-authenticate via `strix auth login chatgpt`.

Sources: [strix/interface/main.py:88-184](), [strix/interface/scan_setup.py:103-170](), [strix/llm/warmup.py:34-60](), [tests/test_preflight_timeout.py:39-132]()

---

## Update Checks and Background Management

Strix performs non-blocking background checks for newer releases and manages installation-specific upgrade command strings.

### Update Notification System
- **Background Checks:** `start_background_check()` [strix/interface/update_check.py:178-189]() runs an asynchronous check against GitHub Releases or PyPI (throttled to once per 24 hours) in a daemon thread.
- **Install Detection:** `is_binary_install()` [strix/interface/update_check.py:45-57]() detects whether Strix was installed via standalone PyInstaller binary, `pipx`, `uv`, or standard `pip`.
- **Upgrade Commands:** `self_update()` executes in-place binary replacements or displays package manager upgrade strings.

Sources: [strix/interface/update_check.py:45-189](), [tests/test_update_check.py:23-107]()

---

# Page: Non-Interactive CLI Mode

# Non-Interactive CLI Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/integrations/ci-cd.mdx](docs/integrations/ci-cd.mdx)
- [docs/integrations/github-actions.mdx](docs/integrations/github-actions.mdx)
- [docs/usage/cli.mdx](docs/usage/cli.mdx)
- [skills/ci-security-scanning-with-strix/SKILL.md](skills/ci-security-scanning-with-strix/SKILL.md)
- [skills/penetration-testing-with-strix/SKILL.md](skills/penetration-testing-with-strix/SKILL.md)
- [strix/interface/cli.py](strix/interface/cli.py)
- [strix/interface/main.py](strix/interface/main.py)
- [strix/interface/utils.py](strix/interface/utils.py)
- [tests/test_cli_fail_on.py](tests/test_cli_fail_on.py)
- [tests/test_cli_target_list.py](tests/test_cli_target_list.py)

</details>



## Purpose and Scope

This page documents the non-interactive CLI mode (`run_cli` headless flow) of Strix, designed for automated execution in continuous integration (CI/CD) pipelines and scripted environments. It covers headless startup initialization, real-time status rendering via background threads, asynchronous vulnerability reporting callbacks, robust signal handling and cleanup, and structured exit codes used by automation pipelines.

Sources: [strix/interface/cli.py:41-217](), [strix/interface/main.py:499]()

---

## Activation and Dispatch

Non-interactive CLI mode is invoked when the user passes the `--non-interactive` (or `-n`) flag to the `strix` executable, or automatically when no terminal is attached. The main entry point parses command-line arguments and dispatches control to `run_cli` when this flag is active.

```python
if args.non_interactive:
    await run_cli(args)
```

Sources: [strix/interface/main.py:499](), [strix/interface/cli.py:41-41]()

---

## Execution Flow

The `run_cli` function initializes the `ReportState`, sets up callback bindings for discovered vulnerabilities, registers signal listeners for termination signals, and launches the scan via `run_strix_scan`.

**Sequence of run_cli Headless Execution**

```mermaid
sequenceDiagram
    participant main as "strix.interface.main:main"
    participant run_cli as "strix.interface.cli:run_cli"
    participant ReportState as "strix.report.state:ReportState"
    participant Live as "rich.live:Live"
    participant Runner as "strix.core.runner:run_strix_scan"
    participant display_vulnerability as "strix.interface.cli:display_vulnerability"

    main->>run_cli: "await run_cli(args)"
    run_cli->>run_cli: "print startup_panel"
    run_cli->>ReportState: "ReportState(args.run_name)"
    run_cli->>ReportState: "report_state.hydrate_from_run_dir()"
    run_cli->>ReportState: "report_state.set_scan_config(scan_config)"
    run_cli->>ReportState: "report_state.vulnerability_found_callback = display_vulnerability"
    run_cli->>run_cli: "register signal handlers (SIGINT, SIGTERM, SIGHUP)"
    run_cli->>ReportState: "set_global_report_state(report_state)"
    run_cli->>Live: "Live(create_live_status(), refresh_per_second=2)"
    run_cli->>run_cli: "start update_thread (daemon)"
    run_cli->>Runner: "run_strix_scan(scan_config, image, ...)"
    loop "Scan iterations"
        Runner-->>ReportState: "report_state.add_vulnerability_report(report)"
        ReportState-->>display_vulnerability: "callback(report)"
        display_vulnerability->>run_cli: "print vuln_panel to console"
    end
    Runner-->>run_cli: "scan complete"
    run_cli->>run_cli: "stop_updates.set()"
    run_cli->>run_cli: "print final report (if report_state.final_scan_result)"
    run_cli-->>main: "return"
```

Sources: [strix/interface/cli.py:41-217](), [strix/report/state.py:18-19](), [strix/interface/main.py:499]()

---

## Component Architecture and Code Entities

This diagram bridges natural language functional concepts to specific code entities within the Strix codebase for the headless CLI flow.

**Code entities involved in CLI mode**

```mermaid
graph TD
    subgraph "InterfaceLayer [strix/interface/cli.py]"
        run_cli["run_cli(args)"]
        create_live_status["create_live_status()"]
        display_vulnerability["display_vulnerability()"]
        signal_handler["signal_handler()"]
        cleanup_on_exit["cleanup_on_exit()"]
        update_thread["update_thread (daemon Thread)"]
    end

    subgraph "FormattingUtils [strix/interface/utils.py]"
        build_live_stats_text["build_live_stats_text(report_state)"]
        format_vulnerability_report["format_vulnerability_report(report)"]
    end

    subgraph "CoreRunner [strix/core/runner.py]"
        run_strix_scan["run_strix_scan(scan_config, ...)"]
    end

    subgraph "ReportState [strix/report/state.py]"
        ReportStateClass["ReportState(run_name)"]
        set_global_report_state["set_global_report_state(report_state)"]
        vulnerability_found_callback["report_state.vulnerability_found_callback"]
        report_cleanup["report_state.cleanup()"]
    end

    subgraph "RuntimeManager [strix/runtime/session_manager.py]"
        session_cleanup["session_manager.cleanup(run_name)"]
    end

    run_cli --> ReportStateClass
    run_cli --> set_global_report_state
    run_cli --> vulnerability_found_callback
    run_cli --> signal_handler
    run_cli --> cleanup_on_exit
    run_cli --> create_live_status
    create_live_status --> build_live_stats_text
    run_cli --> display_vulnerability
    display_vulnerability --> format_vulnerability_report
    run_cli --> run_strix_scan
    run_strix_scan -->|"callback"| display_vulnerability
    signal_handler --> report_cleanup
    cleanup_on_exit --> report_cleanup
    run_cli --> session_cleanup
```

Sources: [strix/interface/cli.py:41-217](), [strix/interface/utils.py:60-210](), [strix/report/state.py:18-19](), [strix/runtime/session_manager.py:19-19]()

---

## Startup Output and Scan Configuration

Upon entry into `run_cli`, a summary configuration dictionary is constructed and persisted via `ReportState`. A Rich panel is printed immediately to outline the target and run destination.

| Field | Content / Source Code Reference |
|---|---|
| Status | `Penetration test initiated` [strix/interface/cli.py:45-45]() |
| Target | Target details array or single target display string [strix/interface/cli.py:50-56]() |
| Output Directory | `strix_runs/{args.run_name}` [strix/interface/cli.py:61-61]() |
| Notification Note | `Vulnerabilities will be displayed in real-time.` [strix/interface/cli.py:65-65]() |

Sources: [strix/interface/cli.py:44-84]()

---

## Live Status Panel and Background Updates

To provide visibility without requiring an interactive terminal UI, `run_cli` instantiates a `rich.live.Live` context manager combined with a daemon background thread (`update_thread`) that updates status stats every 2 seconds.

```python
update_thread = threading.Thread(target=update_status, daemon=True)
update_thread.start()
```

The live metrics are queried from `ReportState` via `build_live_stats_text(report_state)` and rendered inside a live panel. When `run_strix_scan` finishes, `stop_updates.set()` signals the update loop to terminate.

Sources: [strix/interface/cli.py:143-206]()

---

## Real-Time Vulnerability Callbacks

When findings are validated and recorded by the core engine, `ReportState` triggers `vulnerability_found_callback` and `vulnerability_updated_callback`. In CLI mode, these are bound to `display_vulnerability`:

```python
report_state.vulnerability_found_callback = display_vulnerability
report_state.vulnerability_updated_callback = lambda report: display_vulnerability(
    report, updated=True
)
```

`display_vulnerability` formats the report via `format_vulnerability_report(report)` and prints an isolated panel to stdout. This decouples vulnerability alerts from the live status panel ticker.

Sources: [strix/interface/cli.py:108-128](), [strix/interface/utils.py:60-210]()

---

## Signal Handling and Cleanup

To prevent orphaned containers or corrupted run states when automated runs are canceled or timed out, signal handlers and exit hooks are registered.

**Signal and Cleanup Handler Registration**

```mermaid
graph LR
    SIGINT["SIGINT"] --> signal_handler["strix.interface.cli:signal_handler"]
    SIGTERM["SIGTERM"] --> signal_handler
    SIGHUP["SIGHUP (Unix only)"] --> signal_handler
    atexit_hook["atexit.register"] --> cleanup_on_exit["strix.interface.cli:cleanup_on_exit"]

    signal_handler --> report_cleanup["report_state.cleanup(status='interrupted')"]
    signal_handler --> sys_exit_1["sys.exit(1)"]

    cleanup_on_exit --> report_cleanup_default["report_state.cleanup()"]
```

- `signal_handler`: Catches `SIGINT`, `SIGTERM`, and `SIGHUP` (if available), marks the run as interrupted, and invokes `sys.exit(1)`.
- `cleanup_on_exit`: Registered via `atexit.register`, guaranteeing state cleanup upon process termination.
- `session_manager.cleanup(...)`: Executed after run completion to tear down Docker sandbox resources.

Sources: [strix/interface/cli.py:126-141](), [strix/interface/cli.py:207-208](), [strix/runtime/session_manager.py:19-19]()

---

## Exit Codes for CI/CD Integration

Headless CLI mode utilizes standard exit codes to integrate cleanly into automated build and deployment pipelines:

| Exit Code | Meaning | Condition |
|---|---|---|
| `0` | Success | Scan completed successfully with zero vulnerabilities discovered (or none matching `--fail-on` criteria) [docs/usage/cli.mdx:162-162](). |
| `1` | Fatal Error | An unhandled exception, configuration failure, or environment error occurred prior to or during execution [docs/usage/cli.mdx:163-163](), [strix/interface/cli.py:131](). |
| `2` | Vulnerabilities Found | The scan completed successfully, but one or more vulnerabilities were discovered at or above the `--fail-on` threshold (headless CI mode failure gate) [docs/usage/cli.mdx:164-164](), [tests/test_cli_fail_on.py:35-56](). |

<Note>
Hard budget stops (`--max-budget`) terminate scans cleanly with a `stopped` status rather than throwing an error exit code, allowing partial results to be inspected without failing the CI job [docs/usage/cli.mdx:72-75]().
</Note>

Sources: [strix/interface/cli.py:131](), [docs/usage/cli.mdx:72-75](), [docs/usage/cli.mdx:158-164](), [tests/test_cli_fail_on.py:35-56]()

---

# Page: Interactive TUI

# Interactive TUI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strix/core/paths.py](strix/core/paths.py)
- [strix/interface/interactive.py](strix/interface/interactive.py)
- [strix/interface/tui/backend/controller.py](strix/interface/tui/backend/controller.py)
- [strix/interface/tui/backend/live_view.py](strix/interface/tui/backend/live_view.py)
- [strix/interface/tui/backend/projection.py](strix/interface/tui/backend/projection.py)
- [strix/interface/tui/history.py](strix/interface/tui/history.py)
- [strix/interface/tui/internal/app/agents.go](strix/interface/tui/internal/app/agents.go)
- [strix/interface/tui/internal/app/mcp_test.go](strix/interface/tui/internal/app/mcp_test.go)
- [strix/interface/tui/internal/app/model.go](strix/interface/tui/internal/app/model.go)
- [strix/interface/tui/internal/app/model_test.go](strix/interface/tui/internal/app/model_test.go)
- [strix/interface/tui/internal/app/panels.go](strix/interface/tui/internal/app/panels.go)
- [strix/interface/tui/internal/app/panels_test.go](strix/interface/tui/internal/app/panels_test.go)
- [strix/interface/tui/internal/app/setup.go](strix/interface/tui/internal/app/setup.go)
- [strix/interface/tui/internal/app/setup_prompt_test.go](strix/interface/tui/internal/app/setup_prompt_test.go)
- [strix/interface/tui/internal/app/update.go](strix/interface/tui/internal/app/update.go)
- [strix/interface/tui/internal/app/view.go](strix/interface/tui/internal/app/view.go)
- [strix/interface/tui/internal/app/vulnerabilities.go](strix/interface/tui/internal/app/vulnerabilities.go)
- [strix/interface/tui/internal/app/wire.go](strix/interface/tui/internal/app/wire.go)
- [strix/interface/tui/internal/protocol/protocol.go](strix/interface/tui/internal/protocol/protocol.go)
- [strix/interface/tui/internal/render/agent_message.go](strix/interface/tui/internal/render/agent_message.go)
- [strix/interface/tui/internal/render/dependency.go](strix/interface/tui/internal/render/dependency.go)
- [strix/interface/tui/internal/render/markdown_test.go](strix/interface/tui/internal/render/markdown_test.go)
- [strix/interface/tui/internal/render/render_test.go](strix/interface/tui/internal/render/render_test.go)
- [strix/interface/tui/internal/render/report.go](strix/interface/tui/internal/render/report.go)
- [strix/interface/tui/internal/render/scan.go](strix/interface/tui/internal/render/scan.go)
- [strix/interface/tui/runtime.py](strix/interface/tui/runtime.py)
- [strix/interface/tui/sidecar.py](strix/interface/tui/sidecar.py)
- [tests/test_console_logging.py](tests/test_console_logging.py)
- [tests/test_go_tui_runtime.py](tests/test_go_tui_runtime.py)
- [tests/test_main_launch.py](tests/test_main_launch.py)
- [tests/test_tui_backend_controller.py](tests/test_tui_backend_controller.py)
- [tests/test_tui_backend_server.py](tests/test_tui_backend_server.py)
- [tests/test_utf8_streams.py](tests/test_utf8_streams.py)

</details>



## Purpose and Scope

The Interactive TUI provides a terminal-based user interface for Strix, built using the [Bubble Tea](https://github.com/charmbracelet/bubbletea) framework in Go (`strix-tui`). It acts as a client to a Python runtime bridge and backend controller (`[strix/interface/tui/runtime.py:1-43]`, `[strix/interface/tui/backend/controller.py:1-45]()`), offering real-time visualization of the multi-agent graph, an interactive chat interface, vulnerability management panels, MCP connection rosters, and session resume history.

Sources: `[strix/interface/tui/runtime.py:1-43]()`, `[strix/interface/tui/backend/controller.py:1-45]()`

---

## Python Runtime Bridge and Backend Controller

The TUI architecture splits presentation logic from agent execution. `GoTuiRuntime` in `[strix/interface/tui/runtime.py:65-88]()` supervises the Go executable process, establishes a secure Unix domain socket or TCP loopback bridge with authenticated connection handshakes, and routes events.

The backend state machine is managed by `TuiController` in `[strix/interface/tui/backend/controller.py:43-119]()`, which exposes serializable scan states, setup prompts, target lists, message queues, and agent hierarchies to any client.

### Diagram: Launch & Supervision Bridge

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserLaunch["UserTerminalCommand"] --> RuntimeStart["StartRuntime"]
    end

    subgraph "CodeEntitySpace"
        RuntimeStart --> GoTuiRuntime["GoTuiRuntime"]
        GoTuiRuntime --> TuiController["TuiController"]
        GoTuiRuntime --> TuiBackendServer["TuiBackendServer"]
        TuiBackendServer <== "JSON-RPC Socket" ==> BubbleTeaModel["Model"]
    end
```
*Figure 1: Launch and supervision bridge connecting user CLI invocation to the Go TUI via `GoTuiRuntime` and `TuiBackendServer`.*

Sources: `[strix/interface/tui/runtime.py:56-88]`, `[strix/interface/tui/backend/controller.py:43-119]`, `[strix/interface/tui/internal/app/model.go:89-137]()`

---

## Event Projection and Wire Protocol

To ensure UI performance and prevent buffer exhaustion over the socket connection, state snapshots and collections undergo bounded projection before transmission `[strix/interface/tui/backend/projection.py:1-184]()`.

- **Terminal Projection**: Sanitizes text against escape sequences and truncates excessively long strings or large image data URIs using `terminal_projection()` `[strix/interface/tui/backend/projection.py:30-89]()`.
- **Bounded State Projection**: Ensures mutable control states remain under 64 KiB via `bounded_state_projection()`, pruning target lists and chat logs `[strix/interface/tui/backend/projection.py:126-184]()`.
- **Collection Deltas & Bootstraps**: Large collections (events, agent records, vulnerabilities) are sent in chunks (`CollectionBootstrap`) and updated via incremental versions (`CollectionDelta`) `[strix/interface/tui/internal/app/model_test.go:94-176]()`.

Sources: `[strix/interface/tui/backend/projection.py:1-184]`, `[strix/interface/tui/internal/app/model_test.go:94-176]()`

---

## Model, Update, and View (Bubble Tea MVU)

The Go frontend organizes its state inside the `Model` struct defined in `[strix/interface/tui/internal/app/model.go:89-137]()`. It handles message routing via `Update()` and paints UI blocks via `View()` `[strix/interface/tui/internal/app/view.go:36-124]()`.

- **Setup Mode**: Managed via `submitSetupPrompt()`, parsing space-delimited arguments as targets or instructions (`looksLikeTarget()`) `[strix/interface/tui/internal/app/setup.go:33-112]()`.
- **View Rendering Cache**: Events are rendered into `renderedBlock` structures and cached by ID, version, and width to avoid redundant layout calculations `[strix/interface/tui/internal/app/view.go:27-65]()`.

### Diagram: Event Rendering & Projection Pipeline

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        AgentStream["AgentEventStream"] --> LiveViewProj["LiveViewProjection"]
    end

    subgraph "CodeEntitySpace"
        LiveViewProj --> TuiLiveView["TuiLiveView"]
        TuiLiveView --> RenderEvent["Model.renderEvent"]
        RenderEvent --> BlockCache["renderedBlock Cache"]
        BlockCache -- "Miss" --> WrapBlock["wrapBlock"]
        WrapBlock --> Viewport["viewport.Model"]
    end
```
*Figure 2: Pipeline mapping agent event streams through projection, rendering cache, line wrapping, and viewport presentation.*

Sources: `[strix/interface/tui/internal/app/model.go:89-137]`, `[strix/interface/tui/internal/app/view.go:27-165]`, `[strix/interface/tui/internal/app/setup.go:33-112]`, `[strix/interface/tui/backend/live_view.py:1-30]()`

---

## Tool Renderers and Vulnerability Panels

The TUI provides specialized sidebar panels and expandable renderers for tracking execution state:

- **Vulnerability Panel**: `vulnerabilityRows()` breaks multi-line vulnerability titles down into discrete renderable rows, mapping selections to severity colors (`panelSeverityColors`) `[strix/interface/tui/internal/app/vulnerabilities.go:27-61]()`.
- **Sidebar Layout and Zoom**: Panels (`panelAgents`, `panelFindings`, `panelMcp`, `panelStats`) support collapsing, expanding, and full-screen zooming via `togglePanelCollapsed()` and `togglePanelZoom()` in `[strix/interface/tui/internal/app/panels.go:226-252]()`.
- **MCP Connection Roster**: Receives connection summaries from the engine (`set_mcp_connections()`) to display tool counts and health status `[strix/interface/tui/backend/controller.py:137-155]()`.
- **Tool Expanders**: Tool execution outputs (e.g., `exec_command`, `apply_patch`, `create_vulnerability_report`) are handled through specialized dispatchers and rendered as collapsible blocks via `render.CollapseTool()` `[strix/interface/tui/internal/app/view.go:48-50]`, `[strix/interface/tui/internal/render/render_test.go:61-213]()`.

Sources: `[strix/interface/tui/internal/app/vulnerabilities.go:13-61]`, `[strix/interface/tui/internal/app/panels.go:10-252]`, `[strix/interface/tui/backend/controller.py:137-155]`, `[strix/interface/tui/internal/app/view.go:48-50]`, `[strix/interface/tui/internal/render/render_test.go:61-213]()`

---

## Resume History and State Hydration

When restarting a scan or initializing the run environment, `hydrate_from_run_dir` restores agent statuses and SQLite session history from the persistence directory (`[strix/interface/tui/runtime.py:106-111]()`). 

- **State Hydration**: Run configurations, active snapshots, and vulnerability reports are re-hydrated into `ReportState` and `TuiLiveView` during `init_run_state()` before launching the frontend controller loops `[strix/interface/tui/runtime.py:89-126]()`.

Sources: `[strix/interface/tui/runtime.py:89-126]`, `[strix/interface/tui/backend/controller.py:43-119]()`

---

# Page: Local Viewer Dashboard

# Local Viewer Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strix/interface/tui/internal/render/registry.go](strix/interface/tui/internal/render/registry.go)
- [strix/interface/tui/live_view.py](strix/interface/tui/live_view.py)
- [strix/interface/viewer/__init__.py](strix/interface/viewer/__init__.py)
- [strix/interface/viewer/auth.py](strix/interface/viewer/auth.py)
- [strix/interface/viewer/cli.py](strix/interface/viewer/cli.py)
- [strix/interface/viewer/frontend/index.html](strix/interface/viewer/frontend/index.html)
- [strix/interface/viewer/frontend/src/App.tsx](strix/interface/viewer/frontend/src/App.tsx)
- [strix/interface/viewer/frontend/src/components/ProCta.tsx](strix/interface/viewer/frontend/src/components/ProCta.tsx)
- [strix/interface/viewer/frontend/src/components/UpgradeModal.tsx](strix/interface/viewer/frontend/src/components/UpgradeModal.tsx)
- [strix/interface/viewer/frontend/src/components/live/tool-renderers/index.ts](strix/interface/viewer/frontend/src/components/live/tool-renderers/index.ts)
- [strix/interface/viewer/server.py](strix/interface/viewer/server.py)
- [strix/interface/viewer/static/index.html](strix/interface/viewer/static/index.html)
- [strix/utils/secret_files.py](strix/utils/secret_files.py)
- [tests/test_codex_auth.py](tests/test_codex_auth.py)
- [tests/test_secret_files.py](tests/test_secret_files.py)
- [tests/test_viewer.py](tests/test_viewer.py)

</details>



## Purpose and Scope

The local viewer dashboard, invoked via `strix view [<run>]`, provides an interactive web-based interface for inspecting both live and completed Strix security runs `[strix/interface/viewer/cli.py:1-35]()`. Implemented using Python's standard library `ThreadingHTTPServer` paired with a prebuilt React Single Page Application (SPA), it serves static assets and reads JSON run artifacts directly from disk `[strix/interface/viewer/server.py:1-13]()`. This page details the server architecture, CLI integration, token-based authorization, relay-backed authentication, the React frontend tool-rendering pipeline, and report exports.

---

## 1. Server Architecture and HTTP Handlers

The viewer backend is housed in `strix/interface/viewer/server.py`. To avoid heavy runtime dependencies, it relies entirely on Python's built-in `http.server` module `[strix/interface/viewer/server.py:4-13]()`. 

### Core Server Components
- **`ThreadingHTTPServer`**: Handles concurrent polling requests from the browser without blocking active scan execution `[strix/interface/viewer/server.py:24-24]()`.
- **`_ViewerState`**: Manages server state, including the target `run_dir`, `assets_dir`, optional `steer_handler` for live scans, and a secure cryptographic token (`secrets.token_urlsafe(32)`) used for request authorization `[strix/interface/viewer/server.py:117-146]()`.
- **`_ViewerHandler`**: Extends `BaseHTTPRequestHandler` to route requests to `/api/` JSON endpoints or static assets, catching `BrokenPipeError` and exceptions cleanly so worker threads never crash `[strix/interface/viewer/server.py:147-168]()`.

```mermaid
graph TB
    subgraph "Natural Language Space"
        BrowserSPA["Browser_SPA_Polling"]
        CLILauncher["CLI_Server_Launcher"]
    end

    subgraph "Code Entity Space"
        Server["ThreadingHTTPServer"]
        State["_ViewerState"]
        Handler["_ViewerHandler"]
        PayloadBuilder["build_runs_payload"]
        SummaryReader["read_run_summary"]
    end

    BrowserSPA -->|"HTTP GET /api/..."| Server
    Server -->|"Instantiates"| Handler
    Handler -->|"Reads State"| State
    Handler -->|"Invokes API endpoints"| PayloadBuilder
    PayloadBuilder -->|"Calls"| SummaryReader
```
Sources: `[strix/interface/viewer/server.py:24-146]`, `[strix/interface/viewer/server.py:147-168]`, `[strix/interface/viewer/server.py:81-92]`

---

## 2. CLI Entrypoint and Run Resolution

The command-line entrypoint for the viewer is defined in `strix/interface/viewer/cli.py` under `run_view` `[strix/interface/viewer/cli.py:31-58]()`.

### Resolution Workflow
1. **Bundle Verification**: Checks if the React frontend bundle is built using `bundle_is_built()`, exiting with instructions if static assets are missing `[strix/interface/viewer/cli.py:62-67]()`.
2. **Run Resolution**: Resolves the target run directory using `_resolve_run_dir()`. If no run name is provided as an argument, it queries `latest_run_dir()` from `strix.core.paths` `[strix/interface/viewer/cli.py:122-132]()`.
3. **Server Initialization**: Calls `serve()` to bind the HTTP server on the requested host and port (`--host`, `--port`), generating an authorized token-appended URL for secure local access `[strix/interface/viewer/cli.py:71-80]()`.

```mermaid
graph LR
    subgraph "Natural Language Space"
        CLICommand["strix_view_command"]
    end

    subgraph "Code Entity Space"
        RunView["run_view"]
        CheckBundle["bundle_is_built"]
        ResolveDir["_resolve_run_dir"]
        LatestRun["latest_run_dir"]
        StartServer["serve"]
    end

    CLICommand -->|"Invokes"| RunView
    RunView -->|"Validates"| CheckBundle
    RunView -->|"Finds run path"| ResolveDir
    ResolveDir -->|"Falls back to"| LatestRun
    RunView -->|"Spawns HTTP server"| StartServer
```
Sources: `[strix/interface/viewer/cli.py:31-76]`, `[strix/interface/viewer/cli.py:122-132]`, `[strix/interface/viewer/server.py:53-54]`

---

## 3. Viewer Authentication and Relay Integration

Email verification and relay communication are handled in `strix/interface/viewer/auth.py`. 

### State Management and Security
- **Local Storage**: Verification state (`{email, token, verified_at}`) is persisted in `~/.strix/viewer-auth.json` with strict `0600` file permissions backed by `write_secret_text` `[strix/interface/viewer/auth.py:30-30]`, `[strix/interface/viewer/auth.py:117-120]`, `[strix/utils/secret_files.py:12-35]()`.
- **Token Expiry**: `is_verified()` checks token expiration against aware UTC datetimes, failing closed if expiry timestamps are unparseable or expired `[strix/interface/viewer/auth.py:101-115]()`.
- **Relay Client**: Proxies One-Time Password (OTP) requests (`otp_start`, `otp_verify`) to the Strix cloud relay (`STRIX_APP_URL`) while keeping local report encryption passwords isolated from the cloud `[strix/interface/viewer/auth.py:1-10]`, `[strix/interface/viewer/auth.py:165-182]()`.

Sources: `[strix/interface/viewer/auth.py:30-120]`, `[strix/interface/viewer/auth.py:165-182]`, `[strix/utils/secret_files.py:12-35]`

---

## 4. Frontend Architecture and Tool Renderers

The React frontend (`strix/interface/viewer/frontend/`) communicates with the Python backend via periodic polling and structured JSON payloads.

### Polling and Live Updates
- **Polling Loop**: `App.tsx` maintains polling intervals (`POLL_MS = 500`) while a run is active (`finished: false`), switching to a single final fetch once execution concludes `[strix/interface/viewer/frontend/src/App.tsx:55-121]()`.
- **Tool Families**: Tool execution events are mapped to renderers via category mappings in `strix/interface/viewer/frontend/src/components/live/tool-renderers/index.ts` `[strix/interface/viewer/frontend/src/components/live/tool-renderers/index.ts:78-100]()`. Tools are grouped into families (`terminal`, `proxy`, `filesystem`, `notes`, `mcp`, etc.), ensuring graceful fallback rendering for unknown or new tool sub-types `[strix/interface/viewer/frontend/src/components/live/tool-renderers/index.ts:32-43]()`.

Sources: `[strix/interface/viewer/frontend/src/App.tsx:55-121]`, `[strix/interface/viewer/frontend/src/components/live/tool-renderers/index.ts:78-134]`

---

## 5. Report Download and Cloud Integration

The viewer exposes report artifacts and provides upgrade hooks for Strix Cloud capabilities when operators interact with enterprise features.

### Report and PDF Pipeline
- **Markdown & Vulnerabilities**: Run summaries compile vulnerability lists from `vulnerabilities.json` and markdown reports stored in run directories.
- **Cloud Callouts**: Components like `UpgradeModal.tsx` and `ProCta.tsx` surface enterprise features (e.g., scheduled scans, PR reviews) linking out to Strix Cloud signup flows `[strix/interface/viewer/frontend/src/components/UpgradeModal.tsx:1-40]`, `[strix/interface/viewer/frontend/src/components/ProCta.tsx:45-63]()`.

Sources: `[strix/interface/viewer/frontend/src/components/UpgradeModal.tsx:1-40]`, `[strix/interface/viewer/frontend/src/components/ProCta.tsx:45-63]`

---

# Page: Managed Cloud CLI

# Managed Cloud CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strix/interface/cloud/__init__.py](strix/interface/cloud/__init__.py)
- [strix/interface/cloud/billing.py](strix/interface/cloud/billing.py)
- [strix/interface/cloud/http.py](strix/interface/cloud/http.py)
- [strix/interface/cloud/payment_proxy.py](strix/interface/cloud/payment_proxy.py)
- [strix/interface/cloud/runner.py](strix/interface/cloud/runner.py)
- [strix/interface/cloud/source_upload.py](strix/interface/cloud/source_upload.py)
- [strix/interface/cloud/spec.py](strix/interface/cloud/spec.py)
- [tests/test_cloud_cli.py](tests/test_cloud_cli.py)
- [tests/test_cloud_cli_runtime.py](tests/test_cloud_cli_runtime.py)
- [tests/test_cloud_idempotency.py](tests/test_cloud_idempotency.py)
- [tests/test_cloud_payment_proxy.py](tests/test_cloud_payment_proxy.py)
- [tests/test_cloud_session.py](tests/test_cloud_session.py)
- [tests/test_cloud_source_upload.py](tests/test_cloud_source_upload.py)
- [tests/test_cloud_wallet.py](tests/test_cloud_wallet.py)

</details>



This page documents the implementation and architecture of the managed cloud extension for Strix, exposed via the `strix cloud` command-line interface. The managed cloud CLI provides authenticated interaction with the Strix platform API (`app.strix.ai`), handling session configuration, workspace context, remote scan execution, privacy-conscious source archive upload, idempotency, and automated billing/wallet payment proxying.

---

## Purpose and Scope

The `strix cloud` subsystem bridges local operator actions or CI environments with the remote Strix managed platform. It manages authentication tokens, validates token origin safety, routes workspace contexts, maps declarative specifications to HTTP requests, packages local source code securely while excluding sensitive materials, handles idempotency keys, and orchestrates automated wallet/billing top-up loops.

Sources: `strix/interface/cloud/http.py:1-409()`, `strix/interface/cloud/runner.py:1-1133()`, `strix/interface/cloud/source_upload.py:1-246()`, `strix/interface/cloud/billing.py:1-719()`, `strix/interface/cloud/payment_proxy.py:1-287()`

---

## 1. HTTP Client and Session Management

The foundation of the managed cloud CLI is an HTTP request layer that handles authentication headers, workspace routing, token-origin security bounds, and structured error handling [strix/interface/cloud/http.py:1-408]().

### Configuration and State Resolution
The client maintains module-level state for overrides, request timeouts, and token bindings. The `configure()` function initializes base URLs, request timeouts, and workspace selection [strix/interface/cloud/http.py:67-100](). 

Stored credentials are validated via `_validate_stored_token_origin()` to ensure that a bearer token saved for one platform origin is never accidentally leaked to a different target [strix/interface/cloud/http.py:140-163]().

### Request Dispatch
The core `request()` function constructs outgoing HTTP calls to `{app_url()}/api/v1{path}` with the required `Authorization` bearer token, workspace selector (`X-Strix-Workspace`), and optional `Idempotency-Key` headers [strix/interface/cloud/http.py:165-200]().

Diagram: Managed Cloud HTTP Request and Session Flow
```mermaid
graph TD
    CLIInvocation["CLIInvocation"] --> apiToken["strix/interface/cloud/http.py:api_token()"]
    apiToken --> configure["strix/interface/cloud/http.py:configure()"]
    configure --> httpRequest["strix/interface/cloud/http.py:request()"]
    httpRequest --> requestsRequest["requests.request()"]
    requestsRequest --> AppStrixAIAPIEndpoint["AppStrixAIAPIEndpoint"]
```
Sources: `strix/interface/cloud/http.py:1-409()`

---

## 2. Command Routing and Runner Architecture

Commands executed under `strix cloud` are dynamically parsed and dispatched using a specification table defined in `strix/interface/cloud/spec.py` and executed by `strix/interface/cloud/runner.py` [strix/interface/cloud/runner.py:1-1132]() [strix/interface/cloud/spec.py:1-120]().

### Command Resolution
The `resolve()` function maps verb tokens within a subcommand group to their respective command definition (`Cmd`), supporting both one-word and two-word composite verbs (such as `billing auto-topup`) [strix/interface/cloud/runner.py:150-164]().

### Idempotency Handling
Mutating API requests can be decorated with idempotency keys. The runner resolves or generates a valid RFC-compliant idempotency key through `_resolve_idempotency_key()` and injects it into request metadata [strix/interface/cloud/runner.py:84-95]().

Diagram: Command Resolution and Runner Execution
```mermaid
graph TD
    UserCommand["UserCommand"] --> resolve["strix/interface/cloud/runner.py:resolve()"]
    resolve --> runCmd["strix/interface/cloud/runner.py:run()"]
    runCmd --> resolveIdempotencyKey["strix/interface/cloud/runner.py:_resolve_idempotency_key()"]
    resolveIdempotencyKey --> httpRequest["strix/interface/cloud/http.py:request()"]
```
Sources: `strix/interface/cloud/runner.py:1-1133()`, `strix/interface/cloud/spec.py:1-120()`, `strix/interface/cloud/http.py:165-200()`

---

## 3. Privacy-Conscious Source Archive Uploads

Managed scans that analyze local source code use the source packaging module to bundle target directories securely before transmitting them to the platform API [strix/interface/cloud/source_upload.py:1-246]().

### File Selection and Exclusions
The `prepare_source()` function evaluates directory contents against explicit exclusions, sensitive file patterns (e.g., private keys, `.env` files, credentials), and standard ignore rules to construct a bounded temporary `ZIP` archive [strix/interface/cloud/source_upload.py:195-241](). Hard limits are enforced on file counts, individual file sizes (`MAX_FILE_BYTES`), and total uncompressed volume (`MAX_TOTAL_BYTES`) [strix/interface/cloud/source_upload.py:29-36]().

Sources: `strix/interface/cloud/source_upload.py:1-246()`

---

## 4. Workspaces and Scan Runner Execution

The scan runner coordinates managed scan lifecycle commands such as `strix cloud scans start`, polling scan execution status, and transmitting parameters or source archives [strix/interface/cloud/runner.py:1-1132]().

### Workspace Resolution and Isolation
Workspaces isolate teams and resources. The workspace ID is resolved from explicit CLI arguments, environment variables (`STRIX_WORKSPACE_ID`), or stored platform authentication records, and passed via the `X-Strix-Workspace` header on every platform request [strix/interface/cloud/http.py:79-91]() [strix/interface/cloud/http.py:179-181]().

Sources: `strix/interface/cloud/runner.py:1-1133()`, `strix/interface/cloud/http.py:67-100()`

---

## 5. Billing, Wallets, and Payment Proxy

When a managed cloud operation encounters an HTTP 402 Payment Required challenge, Strix interacts with billing endpoints and localized wallet clients (`mppx` or Stripe Link) [strix/interface/cloud/billing.py:1-207]().

### Wallet Payment Loopback Bridge
Because certain wallet clients transmit credentials strictly via command-line arguments, Strix shields the platform API token using a secure loopback proxy implemented in `strix/interface/cloud/payment_proxy.py` [strix/interface/cloud/payment_proxy.py:1-286](). The bridge bounds incoming requests, strips sensitive upstream headers, enforces request count restrictions (`_MAX_WALLET_REQUESTS`), and forwards approved payloads to the upstream billing endpoint [strix/interface/cloud/payment_proxy.py:44-192]().

Diagram: Wallet Payment Proxy and Code Entities
```mermaid
graph TD
    HTTP402Challenge["HTTP402Challenge"] --> runTopup["strix/interface/cloud/billing.py:run_topup()"]
    runTopup --> walletPaymentBridge["strix/interface/cloud/payment_proxy.py:wallet_payment_bridge()"]
    walletPaymentBridge --> makeHandler["strix/interface/cloud/payment_proxy.py:_make_handler()"]
    makeHandler --> forwardHeaders["strix/interface/cloud/payment_proxy.py:_forward_request_headers()"]
    forwardHeaders --> UpstreamBillingEndpoint["UpstreamBillingEndpoint"]
```
Sources: `strix/interface/cloud/billing.py:1-207()`, `strix/interface/cloud/payment_proxy.py:1-287()`, `tests/test_cloud_payment_proxy.py:1-143()`

---

# Page: Skills Library

# Skills Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strix/skills/README.md](strix/skills/README.md)
- [strix/skills/cloud/azure.md](strix/skills/cloud/azure.md)
- [strix/skills/custom/source_aware_sast.md](strix/skills/custom/source_aware_sast.md)
- [strix/skills/vulnerabilities/argument_injection.md](strix/skills/vulnerabilities/argument_injection.md)
- [strix/skills/vulnerabilities/rce.md](strix/skills/vulnerabilities/rce.md)

</details>



## Purpose and Scope

The Strix skills library provides specialized domain knowledge and structured workflows that enhance autonomous agents and guide consumer workflows. Strix employs a dual-tier skill architecture: internal agent knowledge packs located in `strix/skills/` [strix/skills/README.md:1-83]() that inject deep technical expertise into agent system prompts during execution, and consumer-facing coding-agent skills located in the top-level `skills/` directory [skills/api-security-testing/SKILL.md:1-15]() designed for integration via `npx skills add usestrix/strix`. This page provides a high-level overview of both systems; detailed coverage is available in the child pages [strix/skills/README.md:1-83]().

Sources: `strix/skills/README.md:1-84`, `skills/api-security-testing/SKILL.md:1-15`

---

## 10.1 Internal Skill Packs

Internal skill packs (`strix/skills/`) act as modular knowledge packages loaded dynamically when agents are instantiated for specific tasks via `create_agent` [strix/skills/README.md:1-25](). Each skill file contains YAML frontmatter defining its `name` and `description` [strix/skills/custom/source_aware_sast.md:1-4](), along with advanced techniques, command playbooks, and validation logic [strix/skills/README.md:60-72](). 

The internal directory structure organizes skills into distinct functional categories:
- **`vulnerabilities`**: Advanced testing techniques for specific classes like authentication bypasses, business logic flaws, and argument injection [strix/skills/README.md:32-51]().
- **`frameworks` & `technologies`**: Testing methods for popular web frameworks, third-party services, and desktop runtimes like Electron [strix/skills/README.md:33-34]().
- **`protocols` & `cloud`**: Protocol standards (GraphQL, WebSockets) and cloud provider environments (AWS, Azure, GCP, Kubernetes) [strix/skills/README.md:35-37]().
- **`tooling` & `reconnaissance`**: Command-line playbooks for sandbox binaries (`nmap`, `nuclei`, `ffuf`) and attack surface enumeration [strix/skills/README.md:36-38]().
- **`coordination` & `custom`**: Orchestration playbooks (such as `source_aware_sast` and `dependency_cve_scanning`) [strix/skills/README.md:41-45]().

For detailed breakdowns of directory layouts, YAML schemas, and dynamic loading mechanics, see [Internal Skill Packs](#10.1).

### Diagram: Internal Skill Injection Bridge

```mermaid
graph TD
    NaturalLanguageTask["NaturalLanguageTask"] --> AgentCoordinator["AgentCoordinator"]
    AgentCoordinator --> create_agent["create_agent()"]
    create_agent --> SkillRegistry["strix/skills Registry"]
    SkillRegistry --> FrontmatterParser["FrontmatterParser"]
    FrontmatterParser --> SystemPromptTemplate["system_prompt.jinja"]
    SystemPromptTemplate --> SandboxAgent["run_agent_loop()"]
```
Sources: Internal Skill Injection Bridge
Sources: `strix/skills/README.md:1-40`, `strix/skills/custom/source_aware_sast.md:1-10`

---

## 10.2 Coding Agent Skills

Consumer-facing coding-agent skills reside in the repository's root `skills/` directory [skills/api-security-testing/SKILL.md:1-8]() and are installed via package runners like `npx skills add usestrix/strix` [skills/api-security-testing/SKILL.md:1-15](). These markdown-based guides direct human users or coding assistants through end-to-end security operations.

Key consumer skill workflows include:
- **`penetration-testing-with-strix` & `web-app-penetration-testing`**: Core installation, LLM configuration, and black-box/staging URL assessments [skills/api-security-testing/SKILL.md:1-15]().
- **`owasp-top-10-testing` & `api-security-testing`**: Systematic category-by-category assessments mapped against OWASP Top 10 and API Security Top 10 [skills/api-security-testing/SKILL.md:1-15]().
- **`find-security-vulnerabilities-in-code` & `ci-security-scanning-with-strix`**: White-box code review and CI pipeline integration emitting SARIF 2.1.0 reports [skills/api-security-testing/SKILL.md:1-15]().
- **`fix-security-vulnerabilities-with-strix` & `managed-pentesting-with-strix`**: Root-cause remediation validation and managed cloud execution workflows [skills/api-security-testing/SKILL.md:1-15]().

For comprehensive operational guides, CLI arguments, and integration recipes, see [Coding Agent Skills](#10.2).

### Diagram: Consumer Skill Execution Pipeline

```mermaid
graph TD
    ConsumerUser["ConsumerUser / CLI Terminal"] --> MainDispatch["main()"]
    MainDispatch --> RunStrixScan["run_strix_scan()"]
    RunStrixScan --> SkillFile["skills/api-security-testing/SKILL.md"]
    RunStrixScan --> ReportState["ReportState"]
    ReportState --> SarifOutput["findings.sarif"]
```
Sources: Consumer Skill Execution Pipeline
Sources: `skills/api-security-testing/SKILL.md:1-15`

---

# Page: Internal Skill Packs

# Internal Skill Packs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/advanced/skills.mdx](docs/advanced/skills.mdx)
- [strix/skills/README.md](strix/skills/README.md)
- [strix/skills/cloud/aws.md](strix/skills/cloud/aws.md)
- [strix/skills/cloud/azure.md](strix/skills/cloud/azure.md)
- [strix/skills/cloud/gcp.md](strix/skills/cloud/gcp.md)
- [strix/skills/cloud/kubernetes.md](strix/skills/cloud/kubernetes.md)
- [strix/skills/custom/source_aware_sast.md](strix/skills/custom/source_aware_sast.md)
- [strix/skills/frameworks/django.md](strix/skills/frameworks/django.md)
- [strix/skills/frameworks/fastapi.md](strix/skills/frameworks/fastapi.md)
- [strix/skills/frameworks/nestjs.md](strix/skills/frameworks/nestjs.md)
- [strix/skills/frameworks/nextjs.md](strix/skills/frameworks/nextjs.md)
- [strix/skills/protocols/graphql.md](strix/skills/protocols/graphql.md)
- [strix/skills/protocols/oauth.md](strix/skills/protocols/oauth.md)
- [strix/skills/technologies/active_directory.md](strix/skills/technologies/active_directory.md)
- [strix/skills/technologies/auth0.md](strix/skills/technologies/auth0.md)
- [strix/skills/technologies/electron_desktop_apps.md](strix/skills/technologies/electron_desktop_apps.md)
- [strix/skills/technologies/firebase.md](strix/skills/technologies/firebase.md)
- [strix/skills/technologies/grafana_prometheus.md](strix/skills/technologies/grafana_prometheus.md)
- [strix/skills/technologies/supabase.md](strix/skills/technologies/supabase.md)
- [strix/skills/vulnerabilities/argument_injection.md](strix/skills/vulnerabilities/argument_injection.md)
- [strix/skills/vulnerabilities/authentication_jwt.md](strix/skills/vulnerabilities/authentication_jwt.md)
- [strix/skills/vulnerabilities/browser_security.md](strix/skills/vulnerabilities/browser_security.md)
- [strix/skills/vulnerabilities/header_injection.md](strix/skills/vulnerabilities/header_injection.md)
- [strix/skills/vulnerabilities/idor.md](strix/skills/vulnerabilities/idor.md)
- [strix/skills/vulnerabilities/insecure_deserialization.md](strix/skills/vulnerabilities/insecure_deserialization.md)
- [strix/skills/vulnerabilities/insecure_file_uploads.md](strix/skills/vulnerabilities/insecure_file_uploads.md)
- [strix/skills/vulnerabilities/path_traversal_lfi_rfi.md](strix/skills/vulnerabilities/path_traversal_lfi_rfi.md)
- [strix/skills/vulnerabilities/prototype_pollution.md](strix/skills/vulnerabilities/prototype_pollution.md)
- [strix/skills/vulnerabilities/rce.md](strix/skills/vulnerabilities/rce.md)
- [strix/skills/vulnerabilities/semantic_confusion.md](strix/skills/vulnerabilities/semantic_confusion.md)
- [strix/skills/vulnerabilities/ssrf.md](strix/skills/vulnerabilities/ssrf.md)
- [strix/skills/vulnerabilities/ssti.md](strix/skills/vulnerabilities/ssti.md)
- [strix/skills/vulnerabilities/xss.md](strix/skills/vulnerabilities/xss.md)
- [strix/skills/vulnerabilities/xxe.md](strix/skills/vulnerabilities/xxe.md)

</details>



## Purpose and Scope

Internal skill packs located under `strix/skills/` serve as modular, specialized knowledge packages that augment Strix penetration-testing agents with deep domain expertise, validation methods, tooling command playbooks, and structured exploitation techniques [strix/skills/README.md:1-5](). This page details the hierarchical directory layout, skill category organization, YAML frontmatter schemas, and the dynamic loading and prompt-injection mechanisms that allow agents to ingest up to five specialized skills per task context [strix/skills/README.md:11-24]().

Sources: [strix/skills/README.md:1-5]()

---

## Skill Directory Structure and Categories

The `strix/skills/` repository is partitioned into functional categories that align with specific security testing domains, analysis methodologies, and target architectures [strix/skills/README.md:28-40](). Each category encapsulates targeted guidance ranging from static analysis playbooks to protocol-specific inspection patterns.

```
strix/skills/
├── vulnerabilities/     # Core vulnerability classes (rce, prompt injection, argument injection, idor, ssrf, etc.)
├── frameworks/          # Framework-specific testing (Django, FastAPI, NestJS, etc.)
├── technologies/        # Third-party services, Electron apps, active directory, LLM applications
├── protocols/           # Communication standards (OAuth, GraphQL, etc.)
├── tooling/             # Sandbox CLI playbooks (nmap, nuclei, httpx, ffuf, hurl, hypothesis, etc.)
├── cloud/               # Cloud provider security (AWS, Azure, GCP, Kubernetes)
├── reconnaissance/      # Asset discovery, attack surface mapping, infrastructure lifecycle
├── analysis/            # Source-aware static analysis, SAST playbooks, and structural mapping
├── coordination/        # Multi-agent workflows, white-box orchestration, and leadership playbooks
├── custom/              # Community contributions, dependency CVE scanning, and runner confusion
└── scan_modes/          # Scan-mode specific execution directives and reasoning profiles
```

The primary skill categories and their operational purposes include:
- **`vulnerabilities/`**: Advanced testing patterns for core classes such as authentication bypasses, semantic confusion, argument injection, SSRF, IDOR, prototype pollution, prompt injection, and remote code execution [strix/skills/README.md:32](), [strix/skills/vulnerabilities/rce.md:1-9](), [strix/skills/vulnerabilities/argument_injection.md:1-10]().
- **`frameworks/`**: Framework-tailored methodology for popular web and service stacks [strix/skills/README.md:33]().
- **`technologies/`**: Specialized integration analysis for platforms like Supabase, Firebase, Auth0, Electron desktop applications, Active Directory, and LLM implementations [strix/skills/README.md:34,52,55]().
- **`protocols/`**: Protocol-specific parsing and state-machine testing standards [strix/skills/README.md:35]().
- **`tooling/`**: Command-line execution playbooks for core sandbox binaries and testing frameworks such as `nmap`, `nuclei`, `httpx`, `ffuf`, `hurl`, and `hypothesis` [strix/skills/README.md:36](), [strix/skills/tooling/hypothesis.md:1-10](), [strix/skills/tooling/hurl.md:1-10]().
- **`cloud/`**: Provider-specific control plane testing across AWS, Azure, GCP, and Kubernetes environments [strix/skills/README.md:37](), [strix/skills/cloud/azure.md:1-15]().
- **`reconnaissance/`**: Passive and active attack surface enumeration, certificate transparency, and infrastructure lifecycle tracking [strix/skills/README.md:38,50]().
- **`analysis/`** and **`custom/`**: Source-aware static triage (`source_aware_sast`), dependency CVE scanning (`dependency_cve_scanning`), and runner confusion workflows [strix/skills/README.md:41-45](), [strix/skills/custom/source_aware_sast.md:1-10]().
- **`coordination/`**: Multi-agent synchronization and white-box orchestration playbooks such as `source_aware_whitebox` [strix/skills/README.md:41]().

Sources: [strix/skills/README.md:28-58](), [strix/skills/custom/source_aware_sast.md:1-10]()

---

## Skill Frontmatter Format and Loading Schema

Every skill pack is authored as a Markdown document prefixed with a YAML frontmatter block that defines its metadata [strix/skills/README.md:70](), [strix/skills/custom/source_aware_sast.md:1-4](). The engine relies on this metadata to index available skills and match them against agent subtask descriptions.

```markdown
---
name: source-aware-sast
description: Practical source-aware SAST and AST playbook for semgrep, ast-grep, gitleaks, and trivy fs
---
```

The frontmatter schema consists of two mandatory fields:
1. **`name`**: A unique string identifier (e.g., `source-aware-sast`, `llm-prompt-injection`, `subdomain-takeover`) used by the skill registry and agent tool calls [strix/skills/README.md:70](), [strix/skills/custom/source_aware_sast.md:1-4]().
2. **`description`**: A concise natural-language summary of the skill's capabilities, helping the agent model evaluate when to invoke `load_skill` [strix/skills/README.md:70](), [strix/skills/custom/source_aware_sast.md:1-4]().

Sources: [strix/skills/README.md:60-73](), [strix/skills/custom/source_aware_sast.md:1-5]()

---

## Dynamic Loading and Agent Integration

Strix agents do not load the entire skills library into context by default. Instead, skills are dynamically resolved and injected on-demand during agent execution [strix/skills/README.md:11-24]().

An agent can load up to five specialized skill packs simultaneously during instantiation or via runtime tool invocation [strix/skills/README.md:13]():

```python
# Agent creation with specialized skills referencing strix/skills registry
create_agent(
    task="Test authentication mechanisms in API",
    name="Auth Specialist",
    skills="authentication_jwt,business_logic"
)
```

### Diagram: Skill Resolution and Registry Architecture
The following diagram bridges the natural-language tool interface to the internal code execution entities responsible for locating, parsing, and injecting skills into agent system prompts.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NLRequest[""Agent Subtask Request: Test JWT Auth""]
        SkillQuery[""Skill Selection via load_skill Tool""]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        AgentFactory[""create_agent() in agents_graph.py""]
        SkillLoader[""load_skill() skill registry loader""]
        MarkdownParser[""YAML Frontmatter & Markdown Parser""]
        PromptAssembler[""system_prompt.jinja Context Injection""]
    end

    NLRequest --> AgentFactory
    SkillQuery --> SkillLoader
    AgentFactory --> SkillLoader
    SkillLoader --> MarkdownParser
    MarkdownParser --> PromptAssembler
    PromptAssembler -->|"Injected Dynamic System Instructions"| AgentFactory
```
Sources: [strix/skills/README.md:11-25]()

### Diagram: Skill Execution Lifecycle Pipeline
This diagram details the sequence of steps taken when an agent requests and integrates a skill pack into its reasoning loop, mapping natural language intent directly to code symbols and execution paths.

```mermaid
sequenceDiagram
    participant Agent as "SandboxAgent"
    participant Tool as "load_skill()"
    participant Registry as "strix/skills/"
    participant Prompt as "SystemPromptContext"

    Agent->>Tool: "Request skill by name (e.g. source-aware-sast)"
    Tool->>Registry: "Locate markdown file in category subdirectories"
    Registry--->Tool: "Return raw file contents & YAML frontmatter"
    Tool->>Prompt: "Parse frontmatter (name, description) & body"
    Prompt--->Agent: "Inject specialized techniques and playbooks into active context"
```
Sources: [strix/skills/README.md:11-25](), [strix/skills/custom/source_aware_sast.md:1-64]()

---

# Page: Coding Agent Skills

# Coding Agent Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [docs/integrations/coding-agents.mdx](docs/integrations/coding-agents.mdx)
- [skills/api-security-testing/SKILL.md](skills/api-security-testing/SKILL.md)
- [skills/application-security-testing/SKILL.md](skills/application-security-testing/SKILL.md)
- [skills/find-security-vulnerabilities-in-code/SKILL.md](skills/find-security-vulnerabilities-in-code/SKILL.md)
- [skills/fix-security-vulnerabilities-with-strix/SKILL.md](skills/fix-security-vulnerabilities-with-strix/SKILL.md)
- [skills/managed-pentesting-with-strix/SKILL.md](skills/managed-pentesting-with-strix/SKILL.md)
- [skills/owasp-top-10-testing/SKILL.md](skills/owasp-top-10-testing/SKILL.md)
- [skills/web-app-penetration-testing/SKILL.md](skills/web-app-penetration-testing/SKILL.md)

</details>



## Purpose and Scope

This page documents the consumer-facing coding agent skills located in the top-level `skills/` directory of the Strix repository [docs/integrations/coding-agents.mdx:6-8](). These packages are installed via `npx skills add usestrix/strix` and allow AI coding assistants—such as Claude Code, Cursor, Codex, and Gemini CLI—to autonomously operate the Strix security testing system using the open `SKILL.md` standard [docs/integrations/coding-agents.mdx:10-13](). 

Unlike internal agent knowledge packs (`strix/skills/`), which are injected into Strix's own subagents during execution, consumer-facing coding agent skills instruct external developer assistants on how to execute local CLI scans, manage cloud deployments, parse finding reports, remediate vulnerabilities, and integrate security gates into CI/CD pipelines [docs/integrations/coding-agents.mdx:16-27](), [AGENTS.md:68-68]().

Sources: [docs/integrations/coding-agents.mdx:6-27](), [AGENTS.md:68-68]()

---

## Consumer-Facing Skills Catalog

The `skills/` directory contains modular playbooks covering distinct security assessment workflows. Each skill package defines frontmatter metadata and operational instructions parsed by coding assistants [skills/api-security-testing/SKILL.md:1-8](), [skills/owasp-top-10-testing/SKILL.md:1-8]().

| Skill Directory | Operational Scope | Core Focus |
| :--- | :--- | :--- |
| `penetration-testing-with-strix` | Headless CLI & Managed Cloud | End-to-end pentesting of URLs, IPs, repositories, and local code [docs/integrations/coding-agents.mdx:18-18]() |
| `managed-pentesting-with-strix` | `app.strix.ai` Platform | REST API interaction, scheduled scans, team dashboards, and credit top-ups [docs/integrations/coding-agents.mdx:19-19]() |
| `fix-security-vulnerabilities-with-strix` | Remediation & Re-testing | Triage findings, patch root causes, and verify fixes via re-scan [docs/integrations/coding-agents.mdx:20-20]() |
| `ci-security-scanning-with-strix` | CI/CD Integration | PR gating in GitHub Actions, GitLab CI, SARIF uploads [docs/integrations/coding-agents.mdx:21-21]() |
| `application-security-testing` | Product-Wide Assessment | Asset mapping, tool selection, and unified remediation planning [docs/integrations/coding-agents.mdx:22-22]() |
| `web-app-penetration-testing` | Staging & Production Web Apps | Black-box testing, multi-tenant access control, and credential handling [docs/integrations/coding-agents.mdx:23-23]() |
| `api-security-testing` | REST, GraphQL, & gRPC APIs | OpenAPI/Postman schema enumeration, BOLA/IDOR, OWASP API Top 10 [docs/integrations/coding-agents.mdx:24-24]() |
| `owasp-top-10-testing` | Systematic Risk Assessment | OWASP Top 10:2025 category validation and proof-of-concept generation [docs/integrations/coding-agents.mdx:25-25]() |
| `find-security-vulnerabilities-in-code` | White-Box Source Review | Data-flow analysis, authorization modeling, and exploit validation in source code [docs/integrations/coding-agents.mdx:26-26]() |

Title: Natural Language to Code Entity Space Mapping
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL1["penetration-testing-with-strix"]
        NL2["api-security-testing"]
        NL3["ci-security-scanning-with-strix"]
    end
    
    subgraph "CodeEntitySpace"
        CE1["strix.interface.main:main"]
        CE2["strix.interface.cli_args:parse_arguments"]
        CE3["strix.agents.runner:run_strix_scan"]
    end
    
    NL1 -->|"triggers headless CLI"| CE1
    NL2 -->|"passes schema target"| CE2
    NL3 -->|"configures scope-mode"| CE3
```

Sources: [docs/integrations/coding-agents.mdx:16-27](), [AGENTS.md:68-68]()

---

## Technical Workflows and Execution Models

External coding agents utilize these skill definitions to translate user natural language prompts into precise CLI invocations or REST calls against the Strix platform.

### Pentesting and OWASP Top 10 Execution

When tasked with a security assessment, the agent evaluates whether to run the self-hosted open-source CLI or drive the managed cloud platform [docs/integrations/coding-agents.mdx:34-40](). For self-hosted runs, the agent constructs headless commands (`strix -n`) handled by `strix.interface.main:main` and parsed via `strix.interface.cli_args:parse_arguments`, passing explicit budget caps (`--max-budget`) and scan modes (`--scan-mode quick|standard|deep`) [AGENTS.md:29-34](), [docs/integrations/coding-agents.mdx:45-49]().

When executing an **OWASP Top 10:2025** review or an **API Security** test, the agent feeds credentials, test accounts, and schema endpoints into the execution context so autonomous agents can validate authorization controls (A01), misconfigurations (A02), and injection vectors (A05) [skills/owasp-top-10-testing/SKILL.md:14-48](), [skills/api-security-testing/SKILL.md:36-42]().

Title: Natural Language to Code Entity Execution Sequence
```mermaid
sequenceDiagram
    participant Agent as ["CodingAgentClaudeCode"]
    participant Skill as ["skills/penetration-testing-with-strix"]
    participant CLI as ["strix.interface.main:main"]
    participant Parser as ["strix.interface.cli_args:parse_arguments"]
    participant Sandbox as ["strix.runtime.docker.StrixDockerSandboxClient"]
    
    Agent->>Skill: "Read skill instructions & flag specs"
    Skill->>Agent: "Determine execution parameters"
    Agent->>CLI: "strix -n -t ./ --scan-mode standard --max-budget 15"
    CLI->>Parser: "Parse arguments and validate settings"
    Parser->>Sandbox: "Provision StrixDockerSandboxClient container"
    Sandbox-->>CLI: "Return execution artifacts strix_runs/"
    CLI-->>Agent: "Exit code 0 (clean) or 2 (vulnerabilities found)"
```

Sources: [docs/integrations/coding-agents.mdx:42-50](), [AGENTS.md:29-34]()

### CI/CD Pipeline and Remediation Workflows

Coding assistants use `ci-security-scanning-with-strix` to configure GitHub Actions workflows, resolving base branches (`origin/${{ github.base_ref }}`) and enforcing diff-scoped quick scans (`--scope-mode diff`) [skills/ci-security-scanning-with-strix/SKILL.md:39-70](). 

For remediation, agents use `fix-security-vulnerabilities-with-strix` to read structured records from `strix_runs/<run>/vulnerabilities.json` or `strix cloud vulns list`, apply targeted patches to root causes rather than symptoms, and re-run scans or isolated proof-of-concept requests to verify that exploits are fully neutralized [skills/fix-security-vulnerabilities-with-strix/SKILL.md:16-62]().

Sources: [skills/fix-security-vulnerabilities-with-strix/SKILL.md:14-65]()

---

# Page: Observability

# Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strix/telemetry/README.md](strix/telemetry/README.md)
- [strix/telemetry/__init__.py](strix/telemetry/__init__.py)
- [strix/telemetry/_common.py](strix/telemetry/_common.py)
- [strix/telemetry/posthog.py](strix/telemetry/posthog.py)
- [strix/telemetry/scarf.py](strix/telemetry/scarf.py)
- [tests/test_telemetry_errors.py](tests/test_telemetry_errors.py)
- [tests/test_telemetry_resume.py](tests/test_telemetry_resume.py)

</details>



## Purpose and Scope

The Observability subsystem in Strix encompasses telemetry collection, remote analytics, run diagnostics, and failure reporting. It provides visibility into agent execution, tool calls, error categories, and lifecycle phases while protecting sensitive target data and user privacy [strix/telemetry/README.md:1-27](). 

This is a parent page offering a high-level overview of Strix telemetry and analytics architecture. For detailed breakdowns of specific sub-topics, refer to the child pages:
- [Telemetry and Analytics](#11.1) — PostHog and Scarf integrations, opt-out configuration, event payload sanitization and error resilience.
- [Logging and Run Artifacts](#11.2) — Scan logging setup, run directory paths, session persistence and file descriptors, and the artifacts produced per run.

Sources: [strix/telemetry/README.md:1-27]()

---

## Observability Architecture Overview

The observability architecture bridges high-level diagnostic concepts to specific runtime entities in the codebase, separating remote telemetry reporting from local error tracking and configuration utilities.

Title: Observability Architecture Mapping
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Telemetry["TelemetryAndAnalytics"]
        ErrorTracking["ErrorAndExceptionTracking"]
    end

    subgraph "CodeEntitySpace"
        PostHogModule["strix/telemetry/posthog.py"]
        ScarfModule["strix/telemetry/scarf.py"]
        TelemetryInit["strix/telemetry/__init__.py"]
        CommonModule["strix/telemetry/_common.py"]
    end

    Telemetry --> PostHogModule
    Telemetry --> ScarfModule
    ErrorTracking --> TelemetryInit
    ErrorTracking --> CommonModule
```
Sources: [strix/telemetry/posthog.py:29-56](), [strix/telemetry/scarf.py:31-56](), [strix/telemetry/__init__.py:5-11](), [strix/telemetry/_common.py:87-96]()

---

## Telemetry and Analytics

Strix integrates with PostHog and Scarf to capture anonymized usage telemetry, feature adoption, aggregate vulnerability counts, and failure categories [strix/telemetry/README.md:1-20](). Telemetry is fully optional and can be disabled globally by setting the environment variable `STRIX_TELEMETRY=0` [strix/telemetry/README.md:29-37]().

To protect user confidentiality, all payloads are strictly sanitized. Scan targets, file paths, full LLM prompts, responses, and exception messages or tracebacks are never transmitted; only exception class names, coarse run phases, and aggregate metrics are reported [strix/telemetry/README.md:22-27](), [strix/telemetry/_common.py:87-96]().

For details, see [Telemetry and Analytics](#11.1).

Title: Telemetry Event Dispatch Pipeline
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        BeaconDispatch["BeaconDispatch"]
        PayloadSanitization["PayloadSanitization"]
    end

    subgraph "CodeEntitySpace"
        ReportError["strix.telemetry.report_error()"]
        PostHogSend["strix.telemetry.posthog._send()"]
        ScarfSend["strix.telemetry.scarf._send()"]
        CommonProps["strix.telemetry._common.exception_props()"]
    end

    BeaconDispatch --> ReportError
    ReportError --> PostHogSend
    ReportError --> ScarfSend
    PostHogSend --> CommonProps
    ScarfSend --> CommonProps
```
Sources: [strix/telemetry/__init__.py:5-11](), [strix/telemetry/posthog.py:33-56](), [strix/telemetry/scarf.py:35-56](), [strix/telemetry/_common.py:87-96](), [strix/telemetry/README.md:1-37]()

---

## Logging and Run Artifacts

Local diagnostics, execution tracing, and session persistence ensure that run outcomes can be audited and resumed effectively. Run directories, file descriptors, and artifact generation capture the complete state of a scan.

For details, see [Logging and Run Artifacts](#11.2).

Sources: [strix/telemetry/README.md:1-20]()

---

# Page: Telemetry and Analytics

# Telemetry and Analytics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strix/telemetry/README.md](strix/telemetry/README.md)
- [strix/telemetry/__init__.py](strix/telemetry/__init__.py)
- [strix/telemetry/_common.py](strix/telemetry/_common.py)
- [strix/telemetry/posthog.py](strix/telemetry/posthog.py)
- [strix/telemetry/scarf.py](strix/telemetry/scarf.py)
- [tests/test_telemetry_errors.py](tests/test_telemetry_errors.py)
- [tests/test_telemetry_resume.py](tests/test_telemetry_resume.py)

</details>



## Purpose and Scope

This page details the telemetry, analytics, and error reporting subsystems built into Strix (`strix/telemetry/`) [strix/telemetry/__init__.py:1-19](). Strix incorporates dual telemetry tracks—**PostHog** for granular usage analytics and feature interaction tracking [strix/telemetry/posthog.py:25-191](), and **Scarf** for package distribution and lightweight event counts [strix/telemetry/scarf.py:28-149](). This documentation covers integration architecture, opt-out configurations, event payload sanitization (ensuring sensitive code, prompts, and scan targets never leave the host), and error resilience mechanics.

Sources: [strix/telemetry/__init__.py:1-19](), [strix/telemetry/posthog.py:25-191](), [strix/telemetry/scarf.py:28-149]()

---

## Overview and Architecture

Strix implements parallel telemetry tracks to help maintainers understand usage patterns and guide feature development. These systems are designed with a privacy-first approach, guaranteeing that sensitive scan data, target paths, vulnerability descriptions, and LLM conversations remain strictly local [strix/telemetry/README.md:1-28]().

| System | Purpose | Default Export Target | Data Granularity |
|---|---|---|---|
| **PostHog** | Anonymous usage & viewer analytics | Remote (`https://us.i.posthog.com`) [strix/telemetry/posthog.py:26]() | High-level lifecycle events, findings, viewer interactions [strix/telemetry/posthog.py:67-191]() |
| **Scarf** | Distribution and reach analytics | Remote (`https://strix.gateway.scarf.sh`) [strix/telemetry/scarf.py:28]() | Installation beacons, basic scan lifecycle events [strix/telemetry/scarf.py:59-137]() |

### Diagram: Telemetry Data Flow Architecture

```mermaid
graph TB
    subgraph Natural_Language_Space
        UserIntent["User executes penetration test or views report"]
    end

    subgraph Code_Entity_Space
        ReportState["ReportState\nstrix/report/state.py"]
        PostHogModule["posthog.py\nstrix/telemetry/posthog.py"]
        ScarfModule["scarf.py\nstrix/telemetry/scarf.py"]
        CommonModule["_common.py\nstrix/telemetry/_common.py"]
        InitModule["__init__.py\nstrix/telemetry/__init__.py"]
    end
    
    subgraph Remote_Endpoints
        PostHogCloud["PostHog API\nus.i.posthog.com"]
        ScarfGateway["Scarf Gateway\nstrix.gateway.scarf.sh"]
    end
    
    UserIntent --> ReportState
    ReportState --> PostHogModule
    ReportState --> ScarfModule
    InitModule --> PostHogModule
    InitModule --> ScarfModule
    
    PostHogModule --> PostHogCloud
    ScarfModule --> ScarfGateway
    CommonModule -.-> PostHogModule
    CommonModule -.-> ScarfModule
```

Sources: [strix/telemetry/posthog.py:25-27](), [strix/telemetry/scarf.py:28](), [strix/telemetry/_common.py:1-56](), [strix/telemetry/__init__.py:1-19](), [strix/telemetry/README.md:1-9]()

---

## Configuration and Opt-Out

Telemetry is entirely optional and enabled by default [strix/telemetry/README.md:31-37](). Both telemetry wrappers verify user preferences via `_is_enabled()` which checks `load_settings().telemetry.enabled` [strix/telemetry/posthog.py:29-30](), [strix/telemetry/scarf.py:31-32]().

*   **Environment Control**: Setting the environment variable `STRIX_TELEMETRY=0` overrides configuration settings and disables all telemetry transmissions [strix/telemetry/README.md:33-37]().
*   **Fail-Safe Execution**: Telemetry calls are wrapped in broad `try...except` blocks that catch all exceptions (`BLE001`), ensuring network partitions, blocked gateways (`SEND_TIMEOUT`), or serialization errors never interrupt the core agent execution loop [strix/telemetry/posthog.py:33-57](), [strix/telemetry/scarf.py:35-57]().

Sources: [strix/telemetry/posthog.py:29-37](), [strix/telemetry/scarf.py:31-38](), [strix/telemetry/README.md:29-37]()

---

## PostHog and Scarf Integration Details

The telemetry modules expose standardized functions invoked across the scan lifecycle: `start`, `finding`, `end`, and `error` [strix/telemetry/posthog.py:59-191](), [strix/telemetry/scarf.py:59-149]().

### Session Identification and Context
*   **Session ID**: Each run initializes a process-local ephemeral identifier `SESSION_ID` generated via `uuid4().hex[:16]` in `_common.py` [strix/telemetry/_common.py:14](). This ID is never persisted across executions.
*   **First Run Detection**: First-run status is checked using a marker file at `~/.strix/.seen` via `is_first_run()` [strix/telemetry/_common.py:33-47]().
*   **Base Properties**: Every event automatically attaches system context via `base_props()`, collecting `os`, `arch`, `python` version, and `strix_version` [strix/telemetry/_common.py:50-56]().

### Event Types
1.  **`scan_started`**: Emitted upon scan initialization, capturing model configuration, `auth_mode`, `scan_mode` (quick/standard/deep), `scan_type` (whitebox/blackbox), interactivity flags, and `first_run` status [strix/telemetry/posthog.py:59-79](), [strix/telemetry/scarf.py:59-80]().
2.  **`finding_reported`**: Emitted when a vulnerability report is registered, containing severity level, lowercase CWE string, and boolean CVE flag [strix/telemetry/posthog.py:82-91](), [strix/telemetry/scarf.py:83-93]().
3.  **`scan_ended`**: Emitted on completion or interruption, recording aggregate duration, vulnerability tallies by severity, LLM usage metrics (`llm_requests`, token counts, and cost), and loaded skills [strix/telemetry/posthog.py:94-134](), [strix/telemetry/scarf.py:96-137]().
4.  **`viewer_*`**: PostHog-exclusive events tracking dashboard usage (`viewer_opened`, `viewer_cta_clicked`, `viewer_email_event`, `viewer_feedback_submitted`, and `viewer_agent_steered`) [strix/telemetry/posthog.py:137-181]().

Sources: [strix/telemetry/posthog.py:59-191](), [strix/telemetry/scarf.py:59-149](), [strix/telemetry/_common.py:14-56]()

---

## Event Payload Sanitization and Exception Handling

Strix enforces strict data minimization. Error and exception reporting strictly transmit error categories, scan phases, and exception class names—never stack traces, raw error messages, or argument values [strix/telemetry/_common.py:74-96]().

### Diagram: Exception Sanitization Flow

```mermaid
graph TB
    subgraph Natural_Language_Space
        RawException["Raw Exception with sensitive path/target details"]
    end

    subgraph Code_Entity_Space
        UnwrapGroup["_unwrap_group\nstrix/telemetry/_common.py"]
        ExceptionName["_exception_name\nstrix/telemetry/_common.py"]
        ExceptionProps["exception_props\nstrix/telemetry/_common.py"]
        ReportError["report_error\nstrix/telemetry/__init__.py"]
        PostHogError["posthog.error\nstrix/telemetry/posthog.py"]
        ScarfError["scarf.error\nstrix/telemetry/scarf.py"]
    end
    
    subgraph Sanitized_Payload
        SafeJSON["{ exception_type: 'ValueError', phase: 'sandbox_init' }"]
    end
    
    RawException --> UnwrapGroup
    UnwrapGroup --> ExceptionName
    ExceptionName --> ExceptionProps
    ExceptionProps --> ReportError
    ReportError --> PostHogError
    ReportError --> ScarfError
    PostHogError --> SafeJSON
    ScarfError --> SafeJSON
```

Sources: [strix/telemetry/_common.py:74-96](), [strix/telemetry/__init__.py:5-12](), [strix/telemetry/posthog.py:183-191](), [strix/telemetry/scarf.py:140-149]()

### Key Sanitization Functions

*   `_unwrap_group(exc)`: Extracts the primary exception from `BaseExceptionGroup` instances to prevent nested traceback leakage [strix/telemetry/_common.py:80-84]().
*   `_exception_name(exc)`: Returns bare class names for built-ins (e.g., `ValueError`) or qualified package prefixes for third-party libraries (e.g., `requests.ConnectTimeout`) while stripping out all error messages and arguments [strix/telemetry/_common.py:74-77](), [tests/test_telemetry_errors.py:23-29]().
*   `exception_props(exc)`: Gathers primary and causal/contextual exception class names (`exception_type` and `exception_cause`), dropping any suppressed context [strix/telemetry/_common.py:87-96](), [tests/test_telemetry_errors.py:42-55]().
*   `report_error(error_type, exc)`: Public facade in `strix/telemetry/__init__.py` that fans out error telemetry simultaneously to both PostHog and Scarf backends [strix/telemetry/__init__.py:5-12](), [tests/test_telemetry_errors.py:100-110]().

Sources: [strix/telemetry/_common.py:74-96](), [strix/telemetry/__init__.py:5-12](), [tests/test_telemetry_errors.py:23-110]()

---

## Run Metrics and Resumed State Tracking

When scans are resumed from existing run artifacts (`agents.json` / run directories), `ReportState` tracks cumulative LLM usage and cost [tests/test_telemetry_resume.py:30-66](). Telemetry end events calculate metrics accurately:

*   For fresh runs, metrics are reported straight from the active session state [tests/test_telemetry_resume.py:69-89]().
*   For resumed sessions, delta calculations ensure that previously logged token counts and request totals are correctly accounted for without double-counting usage statistics upon completion [tests/test_telemetry_resume.py:30-66]().

Sources: [strix/telemetry/posthog.py:94-134](), [strix/telemetry/scarf.py:96-137](), [tests/test_telemetry_resume.py:1-89]()

---

# Page: Logging and Run Artifacts

# Logging and Run Artifacts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strix/config/codex.py](strix/config/codex.py)
- [strix/core/paths.py](strix/core/paths.py)
- [strix/core/sessions.py](strix/core/sessions.py)
- [strix/interface/tui/history.py](strix/interface/tui/history.py)
- [strix/llm/request_log.py](strix/llm/request_log.py)
- [strix/runtime/__init__.py](strix/runtime/__init__.py)
- [strix/runtime/docker_client.py](strix/runtime/docker_client.py)
- [strix/telemetry/logging.py](strix/telemetry/logging.py)
- [tests/test_disable_streaming.py](tests/test_disable_streaming.py)
- [tests/test_docker_client_delete.py](tests/test_docker_client_delete.py)
- [tests/test_execution_request_log.py](tests/test_execution_request_log.py)
- [tests/test_llm_request_log.py](tests/test_llm_request_log.py)
- [tests/test_pty_warning_filter.py](tests/test_pty_warning_filter.py)
- [tests/test_session_fd.py](tests/test_session_fd.py)
- [tests/test_stream_idle_timeout.py](tests/test_stream_idle_timeout.py)
- [tests/test_unraisable_hook.py](tests/test_unraisable_hook.py)

</details>



## Purpose and Scope
This page details the implementation of observability, logging telemetry, run directory topologies, session persistence, runtime file descriptor management, and structured LLM request logging within Strix. It covers how per-scan loggers isolate context across asynchronous tasks (`strix/telemetry/logging.py`), how run files and state directories are structured (`strix/core/paths.py`), how SQLite-backed agent sessions maintain WAL concurrency without leaking file descriptors (`strix/core/sessions.py` and `tests/test_session_fd.py`), how model provider requests are recorded (`strix/llm/request_log.py`), and how run artifacts and historical transcripts are preserved per execution (`strix/interface/tui/history.py`).

Sources: `strix/telemetry/logging.py:1-197`, `strix/core/sessions.py:1-46`, `strix/llm/request_log.py:1-128`

---

## 1. Scan Logging Setup and Context Isolation
Strix initializes scan-scoped logging through `setup_scan_logging()` in `strix/telemetry/logging.py`. This mechanism attaches file and stream handlers configured with a custom context filter (`_StrixContextFilter`) that dynamically injects active scan identifiers (`_SCAN_ID`) and agent identifiers (`_AGENT_ID`) into every log record [strix/telemetry/logging.py:20-44]().

Context variables (`ContextVar`) ensure that asynchronous tasks and child tasks spawned from an execution branch inherit the correct diagnostic context without global state contamination. Dependency logging from noisy libraries (such as `httpx`, `litellm`, and `openai`) is automatically suppressed or capped using `configure_dependency_logging()` and `_StdoutQuietFilter()` [strix/telemetry/logging.py:52-104]().

Title: Logging Setup and Context Routing
```mermaid
graph TD
    A["setup_scan_logging"] --> B["_StrixContextFilter"]
    B --> C["_SCAN_ID"]
    B --> D["_AGENT_ID"]
    A --> E["FileHandler"]
    A --> F["StreamHandler"]
    F --> G["_StdoutQuietFilter"]
```
*Diagram 1: Logging setup, context filtering, and handler routing in `strix/telemetry/logging.py`.*

Sources: `strix/telemetry/logging.py:19-197`

---

## 2. Run Directory Structure and Path Resolution
Every execution of Strix creates a dedicated run workspace under a base runs directory (`strix_runs/`). Path resolution is centralized in `strix/core/paths.py`, which defines naming conventions, runtime state subdirectories, and scan tracking metadata.

Run directories are organized as follows:
- `strix_runs/{run_name}/`: The root directory for a specific scan run, resolved via `run_dir_for()`.
- `strix_runs/{run_name}/strix.log`: The append-only text log file capturing all scan activity.
- `strix_runs/{run_name}/.state/`: The runtime state directory containing agent databases and ephemeral state files, accessed via `runtime_state_dir()`.
- `strix_runs/{run_name}/run.json`: The run record file (`run_record_path`) updated continuously to reflect scan status, timestamps, and metadata. Its modification time (`st_mtime`) is used by `latest_run_dir()` to reliably identify the most recently active run.

Title: Run Directory Path Hierarchy
```mermaid
graph TD
    Root["runs_base_dir"] --> RunDir["run_dir_for"]
    RunDir --> LogFile["strix.log"]
    RunDir --> RunJson["run_record_path"]
    RunDir --> StateDir["runtime_state_dir"]
    StateDir --> AgentsDb["agents.db"]
```
*Diagram 2: Run directory layout and path hierarchy mapped to code entities.*

Sources: `strix/core/paths.py:1-41`

---

## 3. Session Persistence, WAL, and File Descriptor Management
Agent conversational state and tool transcripts are persisted using SQLite through `open_agent_session()` in `strix/core/sessions.py`. To prevent file descriptor exhaustion during large-scale agent fan-out (where dozens or hundreds of subagents park or run concurrently), Strix implements `_PooledConnectionSession` [strix/core/sessions.py:27-45]().

Instead of holding a permanent database connection open for the lifetime of an agent session, `_PooledConnectionSession` opens a connection strictly within a locked context manager (`_locked_connection`) during active read/write operations and closes it immediately upon completion [strix/core/sessions.py:28-40](). Tests in `tests/test_session_fd.py` verify that parked or idle sessions hold zero open file descriptors on platforms supporting `/proc/self/fd` or `/dev/fd` [tests/test_session_fd.py:48-73]().

Title: Pooled Connection Lifecycle
```mermaid
sequenceDiagram
    participant Agent as "Agent Execution"
    participant Session as "_PooledConnectionSession"
    participant DB as "agents.db"

    Agent->>Session: "add_items() / get_items()"
    Note over Session: "Acquire session_write_lock()"
    Session->>DB: "sqlite3.connect()"
    DB-->>Session: "Return active connection"
    Session->>DB: "Execute transaction (WAL)"
    DB-->>Session: "Commit & Return results"
    Session->>DB: "connection.close()"
    Note over Session: "Release file descriptor immediately"
    Session-->>Agent: "Return items / status"
```
*Diagram 3: Pooled connection lifecycle and transient file descriptor usage across SDK sessions (`open_agent_session`, `_PooledConnectionSession`).*

Sources: `strix/core/sessions.py:27-46`, `tests/test_session_fd.py:48-73`

---

## 4. LLM Request Logging and Structured Event Sinks
Every attempt against a model provider is captured as an `LlmRequestEvent` by `strix/llm/request_log.py` [strix/llm/request_log.py:1-21](). These events record structured telemetry including provider identity, model name, input/output token usage, duration, cost, outcome, and upstream error types [strix/llm/request_log.py:79-117]().

Context binding via `bind_call_context()` attaches active agent IDs and names to every model request without requiring modification to inner SDK dispatch loops [strix/llm/request_log.py:132-140](). Events are dispatched to registered plain-callable sinks for real-time monitoring or auditing [strix/llm/request_log.py:118-127]().

Title: Model Request Event Capture
```mermaid
graph TD
    Client["Model Request"] --> Context["bind_call_context"]
    Context --> Event["LlmRequestEvent"]
    Event --> SinkRegistry["_sinks"]
    SinkRegistry --> DefaultSink["Default Log Sink"]
    SinkRegistry --> CustomSink["Registered Custom Sinks"]
```
*Diagram 4: Model request event capture and sink routing (`LlmRequestEvent`, `bind_call_context`).*

Sources: `strix/llm/request_log.py:70-128`

---

## 5. Run Artifacts and Transcript History
During and after a scan, execution transcripts and message histories are preserved inside `agents.db`. When user interfaces or diagnostic tools (such as the TUI or local viewer) inspect past runs, `load_session_history()` in `strix/interface/tui/history.py` queries the SQLite database in read-only WAL mode (`mode=ro`).

This read-only attachment ensures that historical viewing or live telemetry tails from secondary interfaces (like `strix view`) never block, lock, or corrupt the active database being written by the running scan process.

Title: Historical Session Hydration
```mermaid
graph TD
    UI["load_session_history"] --> DBConn["sqlite3.connect(agents.db?mode=ro)"]
    DBConn --> SQLQuery["select id, agent_id, message_data, created_at"]
    SQLQuery --> Parse["json.loads(message_data)"]
    Parse --> History["Hydrated Transcript Items"]
```
*Diagram 5: Historical session hydration via `load_session_history` and read-only WAL access.*

Sources: `strix/interface/tui/history.py:21-60`

---

# Page: Development and CI/CD

# Development and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [docs/contributing.mdx](docs/contributing.mdx)
- [docs/index.mdx](docs/index.mdx)
- [docs/llm-providers/anthropic.mdx](docs/llm-providers/anthropic.mdx)
- [docs/llm-providers/openrouter.mdx](docs/llm-providers/openrouter.mdx)
- [docs/llm-providers/overview.mdx](docs/llm-providers/overview.mdx)
- [docs/quickstart.mdx](docs/quickstart.mdx)

</details>



This parent wiki page provides a high-level overview of contributing, quality gates, packaging, and pipeline integration for Strix. Strix uses a modern Python development stack centered around **uv** for dependency management [CONTRIBUTING.md:12-12]() and Python 3.12+ [CONTRIBUTING.md:9-9](). 

For detailed technical guidance, see the child pages:
- [Development Environment Setup](#12.1) — uv-based setup, `Makefile` targets, pre-commit hooks, and contributor workflow.
- [Code Quality and Testing](#12.2) — Ruff, mypy, pyright, bandit configuration, pytest suite layout, and conftest fixtures.
- [Building and Packaging](#12.3) — Hatchling build hooks compiling the Go TUI, PyInstaller build, and release scripts.
- [CI/CD Integration](#12.4) — Using headless Strix in GitHub Actions and pipelines: secrets, exit code 2 semantics, and SARIF uploads.
- [Documentation and Repository Meta](#12.5) — `docs/` site structure, issue templates, and repository assets.

---

## Development Ecosystem and Tooling

The project configuration defines the core environment managed via `uv` [CONTRIBUTING.md:12-12]() and standard packaging tools [CONTRIBUTING.md:117-131]().

### Package Configuration Summary

| Configuration | Details | Source |
|--------------|---------|--------|
| **Python Version** | `>=3.12` | [CONTRIBUTING.md:9-9]() |
| **Dependency Manager** | `uv` | [CONTRIBUTING.md:12-12]() |
| **Main Entry Point** | `strix.interface.main:main` | [CONTRIBUTING.md:38-41]() |
| **Build Backend** | Hatchling (`scripts/tui_sidecar_hook.py`) | [CONTRIBUTING.md:117-131]() |

### Development Toolchain Mapping

The following diagram maps developer tools and build infrastructure to their corresponding code entities in the codebase, bridging natural language spaces to code entities.

Title: "Development toolchain and code entity mapping"

```mermaid
graph TB
    subgraph "Developer_Machine"
        UV["uv"]
        Python["Python3.12+"]
        PreCommit["pre-commit"]
        GoRuntime["Go1.24.x"]
    end

    subgraph "Quality_Tools"
        Mypy["mypy"]
        Ruff["ruff"]
        Pytest["pytest"]
        Bandit["bandit"]
    end

    subgraph "Code_Entity_Space"
        MainEntry["strix.interface.main:main"]
        BaseAgent["strix.agents.base:BaseAgent"]
        DockerRuntime["strix.runtime.docker:DockerRuntime"]
        SkillsDir["strix/skills/"]
        TUISidecar["strix/interface/tui"]
    end

    subgraph "Build_Artifacts"
        Hatchling["hatchling"]
        Wheel["dist/*.whl"]
        PyInstaller["pyinstaller"]
        BuildHook["scripts/tui_sidecar_hook.py"]
    end

    UV --> Python
    UV --> MainEntry
    PreCommit --> Mypy
    PreCommit --> Ruff
    GoRuntime --> BuildHook
    
    Mypy --> BaseAgent
    Ruff --> MainEntry
    Pytest --> BaseAgent
    Bandit --> DockerRuntime

    MainEntry --> Hatchling
    BuildHook --> Hatchling
    Hatchling --> Wheel
    Wheel --> PyInstaller
```

Sources: [CONTRIBUTING.md:5-31](), [Makefile:1-95]()

---

## 12.1 Development Environment Setup

Local development requires Python 3.12+, Docker, `uv`, and Go 1.24.x (for TUI development) [CONTRIBUTING.md:7-13](). Developers use `make setup-dev` to install dependencies and configure `pre-commit` hooks [CONTRIBUTING.md:25-30]().

For detailed instructions on environment setup, local iteration loops, and contributor workflows, see [Development Environment Setup](#12.1).

Sources: [CONTRIBUTING.md:5-42]()

---

## 12.2 Code Quality and Testing

Strix enforces strict automated checks. Linting and formatting are managed by `ruff`, type checking by `mypy` and `pyright`, and security audits by `bandit` [Makefile:38-58](). The test suite uses `pytest` for robust test execution.

For details on configuration flags, test suite layout, conftest fixtures, and regression tests, see [Code Quality and Testing](#12.2).

Sources: [Makefile:38-62](), [CONTRIBUTING.md:55-73]()

---

## 12.3 Building and Packaging

Releases and local distribution packages are compiled using build hooks (`scripts/tui_sidecar_hook.py`) that bundle the Go Bubble Tea TUI binary (`strix-tui`) into platform-specific wheels [CONTRIBUTING.md:117-131](). Standalone binaries are packaged using PyInstaller configuration specs [CONTRIBUTING.md:130-132]().

### Build Pipeline Flow

Title: "Build pipeline flow and sidecar embedding"

```mermaid
graph LR
    GoSource["strix/interface/tui"] --> Hook["scripts/tui_sidecar_hook.py"]
    PythonSource["strix/"] --> Hatch["hatchling"]
    Hook --> Hatch
    Hatch --> Wheel["dist/*.whl"]
    Wheel --> Spec["strix.spec"]
    Spec --> Binary["Standalone Binary"]
```

Sources: [CONTRIBUTING.md:117-131](), [Makefile:81-83]()

---

## 12.4 CI/CD Integration

Strix is designed to execute headlessly in continuous integration pipelines. Headless runs use diff-scope scanning against pull request commits and return exit code `2` when vulnerabilities are detected.

Title: "CI/CD execution flow and code entity mapping"

```mermaid
graph TB
    subgraph "Pipeline_Triggers"
        GitHubAction["github-actions.yml"]
        HeadlessCLI["strix.interface.main:main"]
    end

    subgraph "Execution_Engine"
        DiffScope["strix.core.scope"]
        ScanRunner["strix.agents.runner"]
        ExitHandler["strix.interface.cli"]
    end

    subgraph "Artifact_Outputs"
        SarifExport["findings.sarif"]
        ExitCode["Exit Code 2 (Findings)"]
    end

    GitHubAction --> HeadlessCLI
    HeadlessCLI --> DiffScope
    DiffScope --> ScanRunner
    ScanRunner --> ExitHandler
    ExitHandler --> SarifExport
    ExitHandler --> ExitCode
```

For configuration templates, secret management, exit code semantics, and SARIF upload procedures, see [CI/CD Integration](#12.4).

Sources: [CONTRIBUTING.md:1-147]()

---

## 12.5 Documentation and Repository Meta

Documentation source files reside in the `docs/` directory and follow structured configuration [docs/contributing.mdx:1-45](). Repository maintenance assets include issue templates, contribution guidelines [CONTRIBUTING.md:1-147](), and community resources [CONTRIBUTING.md:133-147]().

For details on documentation site structure, configuration assets, and repository metadata, see [Documentation and Repository Meta](#12.5).

Sources: [CONTRIBUTING.md:1-147](), [docs/contributing.mdx:1-113]()

---

# Page: Development Environment Setup

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [docs/contributing.mdx](docs/contributing.mdx)
- [docs/index.mdx](docs/index.mdx)
- [docs/llm-providers/anthropic.mdx](docs/llm-providers/anthropic.mdx)
- [docs/llm-providers/openrouter.mdx](docs/llm-providers/openrouter.mdx)
- [docs/llm-providers/overview.mdx](docs/llm-providers/overview.mdx)
- [docs/quickstart.mdx](docs/quickstart.mdx)
- [strix/config/tool_call_ids.py](strix/config/tool_call_ids.py)
- [strix/config/tool_call_limits.py](strix/config/tool_call_limits.py)
- [tests/test_tool_call_ids.py](tests/test_tool_call_ids.py)
- [tests/test_tool_call_ids_providers.py](tests/test_tool_call_ids_providers.py)
- [tests/test_tool_call_limits.py](tests/test_tool_call_limits.py)

</details>



This page covers the contributor workflow for Strix, detailing how to clone the repository, install Python dependencies via `uv`, configure `Makefile` targets, manage pre-commit hooks, set required LLM environment variables, and run tests or specialized subsystems locally.

---

## Prerequisites and Local Setup

Developing Strix locally requires specific runtime prerequisites. The environment relies heavily on `uv` for dependency resolution, Docker for the sandbox runtime environment, and Go for TUI development [CONTRIBUTING.md:7-13](), [docs/contributing.mdx:8-15]().

| Requirement | Minimum Version | Code / Config Reference | Purpose |
|---|---|---|---|
| Python | 3.12+ | [CONTRIBUTING.md:9](), [docs/contributing.mdx:10]() | Core language runtime and type-checking baseline |
| Docker | Recent stable | [CONTRIBUTING.md:11](), [docs/quickstart.mdx:8]() | Sandbox container execution engine |
| uv | Latest | [CONTRIBUTING.md:12](), [docs/contributing.mdx:13]() | Fast dependency sync and virtual environment management |
| Go | 1.24.x patch | [CONTRIBUTING.md:10](), [docs/contributing.mdx:11]() | Bubble Tea TUI development and sidecar binary compilation |
| Node.js | Latest LTS | [CONTRIBUTING.md:112]() | Building the local-viewer SPA frontend |

Sources: [CONTRIBUTING.md:7-13](), [docs/contributing.mdx:8-15](), [docs/quickstart.mdx:8]()

---

## Development Environment Setup Sequence

The initialization workflow links project synchronization with `uv`, pre-commit hooks configuration, and local execution via the `strix` CLI entry point [CONTRIBUTING.md:17-41](), [docs/contributing.mdx:18-45]().

**Diagram: Development setup pipeline bridging natural language to code entities**

```mermaid
flowchart TD
    CloneRepository["CloneRepository\n"git clone""] --> NavigateDirectory["NavigateDirectory\n"cd strix""]
    NavigateDirectory --> InstallDevDeps["InstallDevDeps\n"make setup-dev""]
    InstallDevDeps --> DependencySync["DependencySync\n"uv sync""]
    DependencySync --> InstallHooks["InstallHooks\n"uv run pre-commit install""]
    InstallHooks --> ConfigureEnvironment["ConfigureEnvironment\n"export STRIX_LLM""]
    ConfigureEnvironment --> RunScan["RunScan\n"uv run strix""]
    
    DependencySync -.-> PreCommitConfig[".pre-commit-config.yaml"]
    InstallHooks -.-> PreCommitConfig
    RunScan --> ValidateEnv["ValidateEnv\nstrix.interface.environment:validate_environment"]
```

Sources: [CONTRIBUTING.md:17-41](), [docs/contributing.mdx:18-45](), [strix/interface/environment.py:34-51](), [.pre-commit-config.yaml:1-67]()

---

## Pre-commit Hooks and Quality Gates

Code formatting, linting, and security audits are enforced locally via `pre-commit` hooks registered under [.pre-commit-config.yaml:4-55]().

**Diagram: Pre-commit hook validation pipeline mapping to code checks**

```mermaid
flowchart LR
    GitCommit["gitCommit"] --> RuffLint["RuffLint\nid: ruff"]
    RuffLint --> RuffFormat["RuffFormat\nid: ruff-format"]
    RuffFormat --> MyPyTypeCheck["MyPyTypeCheck\nid: mypy\nuv run mypy"]
    MyPyTypeCheck --> FileSanity["FileSanity\ntrailing-whitespace/check-toml"]
    FileSanity --> SecurityAudit["SecurityAudit\nid: bandit"]
    SecurityAudit --> SyntaxUpgrade["SyntaxUpgrade\nid: pyupgrade"]
    SyntaxUpgrade --> CommitSuccess["CommitSuccess"]
    
    RuffLint -.-> PreCommitConfig[".pre-commit-config.yaml"]
    MyPyTypeCheck -.-> PreCommitConfig
    SecurityAudit -.-> PreCommitConfig
```

Sources: [.pre-commit-config.yaml:1-55](), [CONTRIBUTING.md:29]()

---

## Environment Configuration and LLM Setup

To execute scans or run the agent locally during development, environment variables must point to a valid LLM provider via LiteLLM routing [CONTRIBUTING.md:32-36](), [docs/llm-providers/overview.mdx:6](), [strix/interface/environment.py:40-48]().

| Environment Variable | Description | Example Value |
|---|---|---|
| `STRIX_LLM` | Target model specification in `provider/model-name` format | `openrouter/z-ai/glm-5.3` [CONTRIBUTING.md:34](), [docs/llm-providers/overview.mdx:14]() |
| `LLM_API_KEY` | Provider API authentication secret | `sk-...` [CONTRIBUTING.md:35](), [docs/quickstart.mdx:32]() |
| `LLM_API_BASE` | Optional base URL for OpenAI-compatible or local servers | `http://localhost:11434` [docs/llm-providers/overview.mdx:32]() |
| `STRIX_REASONING_EFFORT` | Reasoning effort level for supported models | `high` [strix/interface/environment.py:114-119]() |

At startup, `validate_environment()` checks configuration validity, missing variables, or ChatGPT subscription authentication states [strix/interface/environment.py:34-51]().

Sources: [CONTRIBUTING.md:32-36](), [docs/llm-providers/overview.mdx:6-34](), [docs/quickstart.mdx:32](), [strix/interface/environment.py:34-51]()

---

## Subsystem Development Workflow

Contributors working on specific interfaces (such as the Go TUI or the React local viewer SPA) must follow specialized build steps.

### TUI Sidecar Development
The Textual User Interface (TUI) is implemented in Go using Bubble Tea. 
* **Editable Installs**: Editable python installs execute the TUI directly from source using `go run` [CONTRIBUTING.md:119]().
* **Sidecar Compilation**: Release wheels and standalone bundles use build hooks to compile and embed the binary as `strix/bin/strix-tui` [CONTRIBUTING.md:127-128](), [docs/contributing.mdx:89-92]().

### Local Viewer SPA Workflow
The web interface served via `strix view` relies on prebuilt frontend assets located in `strix/interface/viewer/frontend/` [CONTRIBUTING.md:105-106]().
* To rebuild static assets after modifying frontend code:
  ```bash
  make viewer
  ```
  *(or manually invoke `cd strix/interface/viewer/frontend && npm ci && npm run build`)* [CONTRIBUTING.md:112]().
* Built output is committed to `strix/interface/viewer/static/` and included in distribution packages [CONTRIBUTING.md:106-109]().

Sources: [CONTRIBUTING.md:103-131](), [docs/contributing.mdx:78-93]()

---

## Test Suite Isolation

To keep developer machine configurations from interfering with unit and integration tests, Strix configures automatic pytest fixtures in `tests/conftest.py`:
* **`_isolate_mcp_config`**: Points `STRIX_MCP_CONFIG` to a temporary non-existent path (`no-servers.json`), preventing accidental network I/O or unauthorized connection attempts to real MCP servers listed in `~/.strix/mcp-servers.json` [tests/conftest.py:8-26]().
* **`_plain_terminal`**: Forces `TERM` to `"dumb"` and clears color variables to guarantee consistent Rich terminal output formatting across test environments [tests/conftest.py:30-41]().
* **`_isolate_wallet_config`**: Clears cloud payment variables (`MPPX_ACCOUNT`, `MPPX_STRIPE_SECRET_KEY`, etc.) to isolate billing tests [tests/conftest.py:44-53]().

Sources: [tests/conftest.py:1-53]()

---

# Page: Code Quality and Testing

# Code Quality and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-python-env/action.yml](.github/actions/setup-python-env/action.yml)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/build-release.yml](.github/workflows/build-release.yml)
- [.github/workflows/ci-package.yml](.github/workflows/ci-package.yml)
- [.github/workflows/ci-python.yml](.github/workflows/ci-python.yml)
- [.github/workflows/ci-tui.yml](.github/workflows/ci-tui.yml)
- [.github/workflows/ci-viewer.yml](.github/workflows/ci-viewer.yml)
- [.github/workflows/ci-workflows.yml](.github/workflows/ci-workflows.yml)
- [docs/llm-providers/bedrock.mdx](docs/llm-providers/bedrock.mdx)
- [docs/llm-providers/vertex.mdx](docs/llm-providers/vertex.mdx)
- [pyproject.toml](pyproject.toml)
- [strix.spec](strix.spec)
- [tests/__init__.py](tests/__init__.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_provider_dependencies.py](tests/test_provider_dependencies.py)
- [uv.lock](uv.lock)

</details>



This page documents the code quality tooling, static analysis configuration, and testing infrastructure for Strix. It details the setup and enforcement mechanisms for type checking (`mypy`, `pyright`), linting and formatting (`ruff`), security analysis (`bandit`), and the `pytest` test suite layout with isolation fixtures, provider dependency checks, and regression tests.

---

## Overview

Strix enforces strict code quality and security standards through an automated toolchain managed via the `dev` dependency group in `pyproject.toml` [pyproject.toml:60-71](). Package management and virtual environment resolution are driven by `uv` [uv.lock:1-10](). Continuous integration workflows execute these checks across multiple Python versions (3.12, 3.13, 3.14) [.github/workflows/ci-python.yml:47-53]().

**Quality Tool Summary**

| Tool | Purpose | Configuration File / Reference |
|------|---------|--------------------------------|
| **ruff** | Fast linting & formatting | [pyproject.toml:150-227]() |
| **mypy** | Strict static type checking | [pyproject.toml:103-147]() |
| **pyright** | Alternative static type checker | [pyproject.toml:64]() |
| **bandit** | Security linting / AST security scan | [pyproject.toml:65](), [.github/workflows/ci-python.yml:38-46]() |
| **pytest** | Unit, async, and integration testing | [pyproject.toml:68-74]() |

Sources: [pyproject.toml:60-75](), [uv.lock:1-10](), [.github/workflows/ci-python.yml:1-61]()

---

## Static Analysis and Type Checking

Strix adopts a strict static typing and linting policy to ensure safety across multi-agent coordination graphs and async execution loops.

### Mypy Configuration
Type checking is configured under `[tool.mypy]` targeting Python 3.12 with strict settings enabled [pyproject.toml:103-123]():
- `strict = true` [pyproject.toml:105]()
- `disallow_untyped_defs = true` [pyproject.toml:111]()
- `disallow_any_generics = true` [pyproject.toml:112]()
- `check_untyped_defs = true` [pyproject.toml:116]()
- Module overrides ignore missing type stubs for third-party libraries such as `litellm`, `docker`, `caido_sdk_client`, `reportlab`, and `pypdf` [pyproject.toml:125-141]().
- Test modules under `tests.*` allow relaxed decorator typing to support fixtures and async markers [pyproject.toml:142-146]().

Title: "Static Analysis Tooling and Code Entity Mapping"
```mermaid
graph TB
    subgraph "Natural_Language_Space"
        NL_Quality["Developer Code Quality Gate"]
    end

    subgraph "Code_Entity_Space"
        MainEntry["strix.interface.main:main"]
        ReportPDF["strix.interface.viewer.report_pdf"]
        TestProvider["tests.test_provider_dependencies"]
        Conftest["tests.conftest"]
    end
    
    subgraph "Static_Analysis_Tools"
        MypyEngine["mypy [pyproject.toml:103]"]
        RuffEngine["ruff lint [pyproject.toml:150]"]
        BanditEngine["bandit [pyproject.toml:65]"]
    end

    NL_Quality --> MainEntry
    NL_Quality --> ReportPDF
    MainEntry --> MypyEngine
    ReportPDF --> MypyEngine
    TestProvider --> MypyEngine
    Conftest --> RuffEngine
    ReportPDF --> BanditEngine
```

Sources: [pyproject.toml:103-147](), [.github/workflows/ci-python.yml:1-61]()

### Ruff Linting and Formatting
Ruff is configured as the unified linter and formatter, targeting Python 3.12 with a line length of 100 characters [pyproject.toml:150-152](). 
- **Lint Rule Selectors**: Includes pycodestyle (`E`, `W`), Pyflakes (`F`), isort (`I`), pep8-naming (`N`), pyupgrade (`UP`), flake8-bandit (`S`), flake8-bugbear (`B`), flake8-comprehensions (`C4`), Pylint (`PL`), and Ruff-specific rules (`RUF`) [pyproject.toml:163-208]().
- **Per-File Ignores**: Specific architectural exceptions (such as test suite assert usage) are handled via `[tool.ruff.lint.per-file-ignores]` [pyproject.toml:227-228]().

Sources: [pyproject.toml:150-228]()

---

## Pytest Suite Layout and Conftest Fixtures

Strix utilizes `pytest` with `pytest-asyncio` running in `auto` mode for asynchronous execution testing [pyproject.toml:68-75](). 

### Test Isolation and Configuration
To prevent test runs from interacting with local developer environments, real configuration files, or external services, isolation fixtures are established in `tests/conftest.py` [tests/conftest.py:1-53]().

- `_isolate_mcp_config`: Points `STRIX_MCP_CONFIG` to a missing temporary file so tests do not perform real network I/O or read `~/.strix/mcp-servers.json` [tests/conftest.py:8-27]().
- `_plain_terminal`: Forces `TERM="dumb"` and clears color/TTY override environment variables so Rich output rendering is consistent across hosts [tests/conftest.py:29-42]().
- `_isolate_wallet_config`: Clears `MPPX_*` environment variables to prevent developer wallet states from altering cloud top-up test flows [tests/conftest.py:44-53]().

Title: "Pytest Fixture Isolation Architecture"
```mermaid
graph TB
    subgraph "Natural_Language_Space"
        TestExecution["Pytest Test Execution Runner"]
    end

    subgraph "Code_Entity_Space"
        Conftest["tests.conftest"]
        IsolateMCP["_isolate_mcp_config [tests/conftest.py:8]"]
        PlainTerm["_plain_terminal [tests/conftest.py:29]"]
        IsolateWallet["_isolate_wallet_config [tests/conftest.py:44]"]
        TestProviderDeps["tests.test_provider_dependencies"]
    end

    TestExecution --> Conftest
    Conftest --> IsolateMCP
    Conftest --> PlainTerm
    Conftest --> IsolateWallet
    IsolateMCP --> TestProviderDeps
    PlainTerm --> TestProviderDeps
    IsolateWallet --> TestProviderDeps
```

Sources: [tests/conftest.py:1-53]()

---

## Optional-Dependency and Regression Tests

The test suite validates provider packaging guarantees, core module imports, and PyInstaller bundling constraints.

### Provider Dependency Tests (`tests/test_provider_dependencies.py`)
Validates that LLM provider integrations (such as Vertex AI via `google-auth` and Bedrock via `boto3`) ship as regular dependencies rather than optional extras, ensuring they are always available at runtime [tests/test_provider_dependencies.py:1-46]().
- `test_provider_packages_are_regular_dependencies`: Verifies that `google-auth` and `boto3` are listed under project dependencies and that `optional-dependencies` is omitted [tests/test_provider_dependencies.py:20-25]().
- `test_provider_modules_import`: Asserts successful module import of `google.auth`, `google.auth.transport.requests`, `boto3`, and litellm provider base classes [tests/test_provider_dependencies.py:27-40]().
- `test_pyinstaller_spec_bundles_google_auth`: Confirms `strix.spec` collects submodules for `google.auth` correctly [tests/test_provider_dependencies.py:42-46]().

Sources: [tests/test_provider_dependencies.py:1-46]()

---

# Page: Building and Packaging

# Building and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-release.yml](.github/workflows/build-release.yml)
- [.github/workflows/ci-package.yml](.github/workflows/ci-package.yml)
- [docs/llm-providers/bedrock.mdx](docs/llm-providers/bedrock.mdx)
- [docs/llm-providers/vertex.mdx](docs/llm-providers/vertex.mdx)
- [pyproject.toml](pyproject.toml)
- [scripts/build.sh](scripts/build.sh)
- [scripts/docker.sh](scripts/docker.sh)
- [scripts/tui_sidecar_hook.py](scripts/tui_sidecar_hook.py)
- [strix.spec](strix.spec)
- [tests/test_provider_dependencies.py](tests/test_provider_dependencies.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This document details the build system, package configuration, dependency management, and distribution mechanics for Strix. It covers how the source tree is packaged into standard Python wheels using Hatchling build hooks and `scripts/tui_sidecar_hook.py`, how standalone multi-platform binaries are produced via PyInstaller using `strix.spec`, how local orchestration and container building are handled through `scripts/build.sh` and `scripts/docker.sh`, how CI packaging and validation are performed via GitHub Actions workflows (`.github/workflows/build-release.yml` and `.github/workflows/ci-package.yml`), and how provider dependencies are validated.

Sources: [pyproject.toml:76-98](), [scripts/tui_sidecar_hook.py:1-58](), [strix.spec:1-251](), [scripts/build.sh:1-112](), [scripts/docker.sh:1-16](), [.github/workflows/build-release.yml:1-126](), [.github/workflows/ci-package.yml:1-76](), [tests/test_provider_dependencies.py:1-46]()

---

## Hatchling Build Hook and Go TUI Compilation

Strix builds its interactive terminal user interface (TUI) using a compiled Go binary (Bubble Tea framework). For standard wheel distributions, `hatchling` acts as the build backend, and a custom build hook defined in `scripts/tui_sidecar_hook.py` compiles the Go sidecar during the wheel build stage [pyproject.toml:76-98](), [scripts/tui_sidecar_hook.py:1-58]().

The `CustomBuildHook` class inspects the build version (skipping compilation for editable installs) and resolves the `go` executable [scripts/tui_sidecar_hook.py:15-35](). It invokes `go build` with `CGO_ENABLED=0`, `-trimpath`, and `-ldflags="-s -w"` to produce a stripped static binary, placing it into `build/sidecar/strix-tui` (or `strix-tui.exe` on Windows) [scripts/tui_sidecar_hook.py:36-51](). The hook then registers the binary via `build_data["force_include"]` to be packaged inside `strix/bin/` within the wheel, marks the package as non-pure (`pure_python = False`), and configures the target platform wheel tag [scripts/tui_sidecar_hook.py:52-58]().

### Diagram: Build Hook and Compilation Flow

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        A["Wheel Package Generation"] --> B["Go Sidecar Compilation"]
    end

    subgraph "Code_Entity_Space"
        CBH["CustomBuildHook.initialize"] --> GW["shutil.which('go')"]
        GW --> SR["subprocess.run"]
        SR --> OUT["build/sidecar/strix-tui"]
        OUT --> FINC["build_data['force_include']"]
    end

    A -.-> CBH
    B -.-> SR

    style CBH fill:none,stroke:#000,stroke-width:1px
    style GW fill:none,stroke:#000,stroke-width:1px
    style SR fill:none,stroke:#000,stroke-width:1px
    style OUT fill:none,stroke:#000,stroke-width:1px
    style FINC fill:none,stroke:#000,stroke-width:1px
```
Sources: [scripts/tui_sidecar_hook.py:1-58]()

---

## PyInstaller Configuration (`strix.spec`)

Standalone executables for Strix are built using PyInstaller via `strix.spec`. The spec file verifies the existence of the Go TUI sidecar binary at `build/sidecar/strix-tui` (raising a `FileNotFoundError` if `make tui-build` has not been run) and packages it into `strix/bin` [strix.spec:10-16]().

### Asset Bundling, Hidden Imports, and Exclusions

`strix.spec` collects non-Python project artifacts into the PyInstaller virtual filesystem:
- **Skills**: All markdown files matching `strix/skills/**/*.md` [strix.spec:20-22]().
- **Agent Prompts**: Jinja templates matching `strix/agents/**/*.jinja` [strix.spec:24-26]().
- **Tool Definitions**: XML configuration files [strix.spec:28-30]().
- **Local Viewer**: Prebuilt Single Page Application assets located under `strix/interface/viewer/static/` [strix.spec:33-37]().
- **Third-Party Data**: Data files for `tiktoken`, `litellm`, `reportlab`, and agent packages [strix.spec:39-44](), [strix.spec:190]().

Because Strix dynamically loads modules and agent tools, `strix.spec` explicitly registers `hiddenimports` for providers (`litellm` and its llms submodules), CLI output renderers (`rich`), validation (`pydantic`), Docker API clients (`docker`), HTTP libraries (`httpx`, `requests`), and internal modules (`strix.agents`, `strix.core`, `strix.report`, `strix.tools`) [strix.spec:46-180](). Conversely, packages only needed inside the sandboxed container environment (such as `playwright` or `openhands_aci`), heavy numerical/scientific libraries (`numpy`, `pandas`, `matplotlib`), and testing frameworks (`pytest`, `mypy`, `ruff`) are explicitly excluded to minimize binary footprint [strix.spec:199-244]().

### Diagram: PyInstaller Packaging Pipeline

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        A["Standalone Binary Compilation"] --> B["Virtual Filesystem Asset Collection"]
    end

    subgraph "Code_Entity_Space"
        SPEC["strix.spec"] --> ANA["Analysis(strix/interface/main.py)"]
        ANA --> BIN["binaries: strix-tui -> strix/bin"]
        ANA --> DAT["datas: skills, templates, viewer/static"]
        ANA --> HID["hiddenimports: litellm, rich, pydantic, strix.*"]
        ANA --> EXC["excludes: playwright, numpy, pytest, mypy"]
    end

    A -.-> SPEC
    B -.-> ANA

    style SPEC fill:none,stroke:#000,stroke-width:1px
    style ANA fill:none,stroke:#000,stroke-width:1px
    style BIN fill:none,stroke:#000,stroke-width:1px
    style DAT fill:none,stroke:#000,stroke-width:1px
    style HID fill:none,stroke:#000,stroke-width:1px
    style EXC fill:none,stroke:#000,stroke-width:1px
```
Sources: [strix.spec:1-251]()

---

## Build Scripts and Container Packaging (`scripts/build.sh` and `scripts/docker.sh`)

### Cross-Platform Binary Build (`scripts/build.sh`)
Local release binaries are orchestrated through `scripts/build.sh`. The script detects the host operating system (`Linux`, `Darwin`, `MINGW`/`MSYS`/`CYGWIN`) and architecture (`x86_64`/`amd64`, `arm64`/`aarch64`), verifies the presence of `uv` and `go`, synchronizes Python dependencies (`uv sync --frozen`), compiles the Bubble Tea TUI sidecar, executes PyInstaller using `strix.spec`, and archives the resulting executable into `dist/release/` as a `.tar.gz` or `.zip` file [scripts/build.sh:1-112]().

### Container Sandbox Build (`scripts/docker.sh`)
The container image utilized by Strix for secure agent execution is built via `scripts/docker.sh`. It invokes `docker build` using `containers/Dockerfile` with the project root as the build context, tagging the image as `strix-sandbox:dev` (or a custom tag passed as an argument) [scripts/docker.sh:1-16]().

Sources: [scripts/build.sh:1-112](), [scripts/docker.sh:1-16]()

---

## CI/CD Release Workflow (`.github/workflows/build-release.yml` and `ci-package.yml`)

Automated multi-platform packaging and publishing are managed by `.github/workflows/build-release.yml`, triggered on tag pushes matching `v*` or manual workflow dispatches [.github/workflows/build-release.yml:1-8](). Package validation is also enforced in CI via `.github/workflows/ci-package.yml` [.github/workflows/ci-package.yml:1-76]().

### Build Matrix and Verification
The `build` job runs across a matrix of five runner and target combinations:
- `macos-latest` (`macos-arm64`, wheel tag `macosx_11_0_arm64`) [.github/workflows/build-release.yml:18-20]()
- `macos-15-intel` (`macos-x86_64`, wheel tag `macosx_11_0_x86_64`) [.github/workflows/build-release.yml:21-23]()
- `ubuntu-22.04` (`linux-x86_64`, wheel tag `manylinux_2_17_x86_64`) [.github/workflows/build-release.yml:24-26]()
- `ubuntu-22.04-arm` (`linux-arm64`, wheel tag `manylinux_2_17_aarch64`) [.github/workflows/build-release.yml:27-29]()
- `windows-latest` (`windows-x86_64`, wheel tag `win_amd64`) [.github/workflows/build-release.yml:30-32]()

For each matrix target, the workflow checks out the repository, sets up Python 3.12, `uv`, and Go 1.24.x, runs `uv sync --frozen`, builds the Python wheel (`uv build --wheel`), and validates wheel metadata (ensuring `Root-Is-Purelib: false` and the correct platform tag) [.github/workflows/build-release.yml:37-62](). It then runs `uv run pyinstaller strix.spec --noconfirm`, inspects the resulting PyInstaller archive viewer to verify the bundled TUI binary, compresses the release artifact into `.tar.gz` or `.zip` format, and uploads it [.github/workflows/build-release.yml:64-108](). 

The `release` job downloads all artifacts and creates a GitHub Release using `softprops/action-gh-release` [.github/workflows/build-release.yml:109-126]().

Sources: [.github/workflows/build-release.yml:1-126](), [.github/workflows/ci-package.yml:1-76]()

---

## Provider Dependencies and Packaging Tests

Strix bundles provider support (such as Google Vertex AI via `google-auth` and AWS Bedrock via `boto3`) as core regular dependencies rather than optional extras [tests/test_provider_dependencies.py:1-46](). Automated tests in `tests/test_provider_dependencies.py` verify that:
- `google-auth` and `boto3` are present in `pyproject.toml` dependencies [tests/test_provider_dependencies.py:19-25]().
- Provider modules can be successfully imported [tests/test_provider_dependencies.py:27-40]().
- PyInstaller spec correctly collects submodules for `google.auth` [tests/test_provider_dependencies.py:42-46]().

Sources: [tests/test_provider_dependencies.py:1-46]()

---

# Page: CI/CD Integration

# CI/CD Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/integrations/ci-cd.mdx](docs/integrations/ci-cd.mdx)
- [docs/integrations/github-actions.mdx](docs/integrations/github-actions.mdx)
- [docs/usage/cli.mdx](docs/usage/cli.mdx)
- [skills/ci-security-scanning-with-strix/SKILL.md](skills/ci-security-scanning-with-strix/SKILL.md)
- [skills/penetration-testing-with-strix/SKILL.md](skills/penetration-testing-with-strix/SKILL.md)
- [strix/interface/tui/internal/app/vuln_report.go](strix/interface/tui/internal/app/vuln_report.go)
- [strix/report/sarif.py](strix/report/sarif.py)
- [tests/test_cli_fail_on.py](tests/test_cli_fail_on.py)
- [tests/test_sarif.py](tests/test_sarif.py)
- [tests/test_sarif_stride.py](tests/test_sarif_stride.py)
- [tests/test_state_repo_context.py](tests/test_state_repo_context.py)

</details>



## Overview and Purpose

CI/CD integration allows teams to run automated, autonomous penetration tests on every pull request, push, or scheduled pipeline build [docs/integrations/github-actions.mdx:1-7](). By utilizing headless non-interactive mode (`-n`), Strix executes security agent loops within containerized sandboxes, evaluates code modifications or deployed endpoints, and reports results via structured artifacts and standard pipeline exit codes [docs/integrations/github-actions.mdx:10-32](), [docs/integrations/ci-cd.mdx:6-14]().

Sources: [docs/integrations/github-actions.mdx:1-7](), [docs/integrations/ci-cd.mdx:6-14]()

---

## Workflow File Structure and Configurations

Automating Strix requires invoking the CLI in headless mode (`-n`) with appropriate target specifications and resource caps (`--max-budget`) [skills/ci-security-scanning-with-strix/SKILL.md:47-51]().

### GitHub Actions Configuration

The canonical GitHub Actions workflow checks out the repository with full history (`fetch-depth: 0`) to support git diff-scope resolution, installs the package, and runs a quick scan [docs/integrations/github-actions.mdx:10-32]():

```yaml
name: Security Scan

on:
  pull_request:

jobs:
  strix-scan:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0 # Required for diff-scope resolution

      - name: Install Strix
        run: curl -sSL https://strix.ai/install | bash

      - name: Run Security Scan
        env:
          STRIX_LLM: ${{ secrets.STRIX_LLM }}
          LLM_API_KEY: ${{ secrets.LLM_API_KEY }}
        run: strix -n -t ./ --scan-mode quick --max-budget 10
```

### Execution Pipeline Architecture

The following diagram maps the execution flow from the CI pipeline runner to the internal Python entrypoints and container sandbox runtime, bridging natural language workflow configuration to codebase entity space.

**Diagram: CI/CD Execution Pipeline**
```mermaid
sequenceDiagram
    title "CI/CD Execution Pipeline"
    participant GHA as "GitHubActionsRunner"
    participant Main as "strix/interface/main.py:main()"
    participant CLI as "strix/interface/cli_args.py:parse_arguments()"
    participant Docker as "strix/runtime/docker.py:StrixDockerSandboxClient"
    participant Agent as "strix/agents/base_agent.py:run_agent_loop()"
    participant Exit as "ExitHandler"

    GHA->>Main: "Execute strix -n -t ./"
    Main->>CLI: "parse_arguments()"
    CLI->>Docker: "create_or_reuse()"
    Docker-->>CLI: "container ready"
    CLI->>Agent: "run_strix_scan()"
    Agent-->>CLI: "complete"
    CLI->>Exit: "sys.exit(exit_code)"
```

Sources: [docs/integrations/github-actions.mdx:10-32](), [strix/interface/main.py:1-50](), [strix/runtime/docker.py:1-80]()

---

## Exit Code Semantics and Severity Gates

Strix uses deterministic exit codes in non-interactive mode to communicate outcomes to automation runners [docs/integrations/github-actions.mdx:43-51](), [docs/integrations/ci-cd.mdx:22-29]():

| Exit Code | Meaning | Pipeline Status |
|-----------|---------|-----------------|
| `0` | Completed successfully; no validated vulnerabilities found (or none meeting the `--fail-on` threshold) | Pass [docs/integrations/github-actions.mdx:47-49]() |
| `1` | Fatal execution error (e.g., Docker daemon offline, invalid configuration, missing keys) | Fail [docs/integrations/ci-cd.mdx:27-27]() |
| `2` | Validated vulnerabilities discovered matching or exceeding the threshold | Fail [docs/integrations/github-actions.mdx:50-51]() |

### The `--fail-on` Threshold Gate

By default, any validated finding triggers an exit code of `2` [docs/usage/cli.mdx:65-71](). The `--fail-on` option allows fine-grained threshold gating (`critical`, `high`, `medium`, `low`, `info`) [docs/usage/cli.mdx:65-71](). Lower-severity findings are still persisted in report artifacts but do not break the build [docs/usage/cli.mdx:65-71](). As tested in `tests/test_cli_fail_on.py`, unrecognized severities fail closed to ensure security gates never bypass unknown metrics [tests/test_cli_fail_on.py:63-66]().

Sources: [docs/integrations/github-actions.mdx:43-51](), [docs/usage/cli.mdx:65-71](), [tests/test_cli_fail_on.py:63-66]()

---

## Secrets and Configuration Propagation

Pipeline security depends on securely injecting LLM provider credentials.

| Secret Name | Purpose | Code Reference |
|-------------|---------|----------------|
| `STRIX_LLM` | Specifies the LiteLLM model string (e.g., `openai/gpt-5.4`) | `strix/config.py` [docs/integrations/github-actions.mdx:34-42]() |
| `LLM_API_KEY` | Provides authentication credentials for the LLM provider API | `strix/llm/llm.py` [docs/integrations/github-actions.mdx:34-42]() |

### Secret Propagation Data Flow

**Diagram: Secret Propagation to LLM Client**
```mermaid
graph LR
    title "Secret Propagation to LLM Client"
    subgraph "Environment"
        GHS_LLM["STRIX_LLM"]
        GHS_KEY["LLM_API_KEY"]
    end
    subgraph "Config Space"
        Config["strix/config.py:load_settings()"]
        LLMClass["strix/llm/llm.py:StrixProvider"]
    end
    subgraph "External"
        LiteLLM["LiteLLM Library"]
    end
    GHS_LLM --> Config
    GHS_KEY --> Config
    Config --> LLMClass
    LLMClass --> LiteLLM
```

Sources: [strix/config.py:1-60](), [strix/llm/llm.py:1-100](), [docs/integrations/github-actions.mdx:34-42]()

---

## Diff-Scope Quick Scans and Git Integration

To optimize performance on pull requests, Strix supports diff-scoped analysis (`--scope-mode diff` or auto-resolved via `--scope-mode auto`) [docs/usage/cli.mdx:51-54](), [docs/integrations/github-actions.mdx:66-68](). This restricts agent inspection to files modified relative to a base branch [docs/integrations/github-actions.mdx:66-68]().

For non-GitHub pipelines (such as GitLab CI or Jenkins), the diff base must be resolved explicitly [skills/ci-security-scanning-with-strix/SKILL.md:95-108]():

```bash
BASE_BRANCH="${CI_MERGE_REQUEST_TARGET_BRANCH_NAME:-main}"
DIFF_BASE="origin/${BASE_BRANCH}"

if ! git rev-parse --verify --quiet "$DIFF_BASE" >/dev/null; then
  echo "Cannot resolve diff base '$DIFF_BASE'. Fetch the base branch or set --diff-base explicitly." >&2
  exit 1
fi

strix -n -t ./ --scan-mode quick --scope-mode diff --diff-base "$DIFF_BASE" --max-budget 10
```

Sources: [docs/usage/cli.mdx:51-54](), [skills/ci-security-scanning-with-strix/SKILL.md:95-108]()

---

## SARIF Reporting and Code Scanning Integration

Strix generates SARIF 2.1.0 compliant output at `strix_runs/<run>/findings.sarif` on every save [strix/report/sarif.py:1-15](). The report maps findings to CWE identifiers, STRIDE threat-model categories, and file locations [strix/report/sarif.py:1-120]().

To upload results to GitHub Code Scanning, add the official upload action [skills/ci-security-scanning-with-strix/SKILL.md:79-84]():

```yaml
      - name: Upload SARIF
        if: always()
        uses: github/codeql-action/upload-sarif@v3
        with:
          sarif_file: strix_runs
```

Sources: [skills/ci-security-scanning-with-strix/SKILL.md:79-84](), [strix/report/sarif.py:1-120]()

---

## Preventing Fail-Open Runs via Budget Checks

When configuring tight budgets (`--max-budget`) in CI to prevent runaway LLM costs, a run that exhausts its budget will exit with code `0` but record a `stopped` status in `run.json` rather than `completed`. To prevent pipelines from failing open on budget exhaustion, include an explicit completion check step in the workflow [skills/ci-security-scanning-with-strix/SKILL.md:52-64]():

```yaml
      - name: Fail unless the scan completed
        run: |
          run_json=$(ls -t strix_runs/*/run.json | head -1)
          status=$(jq -r .status "$run_json")
          if [ "$status" != "completed" ]; then
            echo "Strix run status is '$status' — scan did not complete (budget exhausted). Raise --max-budget." >&2
            exit 1
          fi
```

Sources: [skills/ci-security-scanning-with-strix/SKILL.md:52-64]()

---

# Page: Documentation and Repository Meta

# Documentation and Repository Meta

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/screenshot.png](.github/screenshot.png)
- [benchmarks/README.md](benchmarks/README.md)
- [docs/cloud/cli.mdx](docs/cloud/cli.mdx)
- [docs/cloud/overview.mdx](docs/cloud/overview.mdx)
- [docs/docs.json](docs/docs.json)
- [docs/images/screenshot.png](docs/images/screenshot.png)
- [docs/llm-providers/novita.mdx](docs/llm-providers/novita.mdx)
- [docs/llm-providers/vercel-ai-gateway.mdx](docs/llm-providers/vercel-ai-gateway.mdx)
- [docs/usage/viewer.mdx](docs/usage/viewer.mdx)
- [strix/interface/cloud/arguments.py](strix/interface/cloud/arguments.py)

</details>



## Purpose and Scope

This page covers the technical structure of Strix's documentation site configuration (`docs/docs.json`), managed cloud CLI argument parsing (`strix/interface/cloud/arguments.py`), repository metadata, and issue templates (`.github/ISSUE_TEMPLATE/`). It details how documentation navigation is laid out, how managed cloud commands parse inputs and translate usage errors into structured codes, and how repository issue trackers are initialized.

Sources: [docs/docs.json:1-134](), [strix/interface/cloud/arguments.py:1-18](), [.github/ISSUE_TEMPLATE/bug_report.md:1-33]()

---

## Documentation Site Architecture (`docs.json`)

The Strix documentation portal is structured via a Mintlify configuration file located at `docs/docs.json` [docs/docs.json:1-2]. The file defines the theme (`maple`), branding colors, favicon assets, global navigation anchors (GitHub, Discord), and top-level navigation tabs split between "Documentation" and "Cloud" [docs/docs.json:3-102].

### Navigation Groups and Tabs

The navigation schema organizes documentation into discrete groups across tabs:
- **Documentation Tab**: Getting Started (`index`, `quickstart`), Usage (`usage/cli`, `usage/scan-modes`, `usage/instructions`, `usage/viewer`), LLM Providers (`llm-providers/*`), Integrations (`integrations/*`), Tools (`tools/*`), and Advanced (`advanced/configuration`, `advanced/skills`, `contributing`) [docs/docs.json:12-72].
- **Cloud Tab**: Strix Cloud (`cloud/overview`, `cloud/cli`) [docs/docs.json:75-86].

```mermaid
title "Documentation Navigation Entity Mapping"
graph TD
    A["Mintlify Config docs/docs.json"] --> B["Tab: Documentation"]
    A --> C["Tab: Cloud"]
    B --> D["Group: Getting Started"]
    B --> E["Group: Usage"]
    B --> F["Group: LLM Providers"]
    B --> G["Group: Integrations"]
    B --> H["Group: Tools"]
    B --> I["Group: Advanced"]
    C --> J["Group: Strix Cloud"]
    E --> E1["usage/cli"]
    E --> E2["usage/viewer"]
    J --> J1["cloud/overview"]
    J --> J2["cloud/cli"]
```

Sources: [docs/docs.json:1-134]()

---

## Cloud CLI Argument Parsing

Managed cloud commands (`strix cloud`) are driven by argument parsers that inherit from `argparse.ArgumentParser` [strix/interface/cloud/arguments.py:11]. To unify error handling and return programmatic exit codes instead of raw terminal stderr printing, Strix implements `CloudArgumentParser` [strix/interface/cloud/arguments.py:11].

### `CloudArgumentParser` Implementation

When an invalid command or missing flag is encountered during `strix cloud` execution, `CloudArgumentParser.error()` intercepts the message and raises a typed `http.CloudError` with `exit_code=http.EXIT_USAGE` (`2`) [strix/interface/cloud/arguments.py:11-18].

```mermaid
title "Cloud Argument Parsing Data Flow"
graph TD
    A["CLI Invocation strix cloud"] --> B["CloudArgumentParser.error(message)"]
    B --> C["http.CloudError(message, exit_code=http.EXIT_USAGE)"]
    C --> D["Process Exit with Code 2"]
```

Sources: [strix/interface/cloud/arguments.py:1-18]()

---

## Repository Metadata and Issue Templates

Strix maintains standardized GitHub issue templates under `.github/ISSUE_TEMPLATE/` to structure bug reports and feature requests.

### Bug Report Template (`bug_report.md`)
The bug report template requires:
- Description of the bug [.github/ISSUE_TEMPLATE/bug_report.md:10-11]
- Steps to reproduce [.github/ISSUE_TEMPLATE/bug_report.md:13-18]
- Expected behavior [.github/ISSUE_TEMPLATE/bug_report.md:20-21]
- System information (OS, Strix Version/Commit, Python Version, LLM Used) [.github/ISSUE_TEMPLATE/bug_report.md:26-31]

### Feature Request Template (`feature_request.md`)
The feature request template captures:
- Problem statement [.github/ISSUE_TEMPLATE/feature_request.md:10-11]
- Proposed solution [.github/ISSUE_TEMPLATE/feature_request.md:13-14]
- Considered alternatives [.github/ISSUE_TEMPLATE/feature_request.md:16-17]

Sources: [.github/ISSUE_TEMPLATE/bug_report.md:1-33](), [.github/ISSUE_TEMPLATE/feature_request.md:1-20]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/usage/instructions.mdx](docs/usage/instructions.mdx)
- [strix/config/models.py](strix/config/models.py)
- [strix/config/settings.py](strix/config/settings.py)
- [strix/core/agents.py](strix/core/agents.py)
- [strix/core/execution.py](strix/core/execution.py)
- [strix/core/hooks.py](strix/core/hooks.py)
- [strix/core/inputs.py](strix/core/inputs.py)
- [strix/report/dedupe.py](strix/report/dedupe.py)
- [strix/runtime/deferred_session.py](strix/runtime/deferred_session.py)
- [strix/runtime/session_manager.py](strix/runtime/session_manager.py)
- [strix/skills/custom/dependency_cve_scanning.md](strix/skills/custom/dependency_cve_scanning.md)
- [strix/tools/agents_graph/tools.py](strix/tools/agents_graph/tools.py)
- [strix/tools/finish/tool.py](strix/tools/finish/tool.py)
- [strix/tools/reporting/tool.py](strix/tools/reporting/tool.py)
- [tests/test_agent_tool_registration.py](tests/test_agent_tool_registration.py)
- [tests/test_budget_pause_policy.py](tests/test_budget_pause_policy.py)
- [tests/test_deferred_session.py](tests/test_deferred_session.py)
- [tests/test_execution.py](tests/test_execution.py)
- [tests/test_execution_transient_retry.py](tests/test_execution_transient_retry.py)
- [tests/test_hooks.py](tests/test_hooks.py)
- [tests/test_inputs.py](tests/test_inputs.py)
- [tests/test_local_sources.py](tests/test_local_sources.py)
- [tests/test_models.py](tests/test_models.py)
- [tests/test_reporting_fields.py](tests/test_reporting_fields.py)
- [tests/test_runner_rate_limit.py](tests/test_runner_rate_limit.py)
- [tests/test_session_entries.py](tests/test_session_entries.py)
- [tests/test_unknown_tool_recovery.py](tests/test_unknown_tool_recovery.py)

</details>



This glossary defines technical terms, architectural components, and domain-specific jargon used within the Strix codebase. It serves as a comprehensive reference for engineers to understand how high-level security concepts map to specific code entities and data flows across the system.

## Purpose and Scope

Strix is an autonomous AI penetration testing platform built around a multi-agent graph, a containerized execution sandbox, and specialized security skill packs. This page provides definitive technical definitions, implementation details, and code pointers for core architectural primitives, runtime mechanics, analysis scopes, and reporting artifacts.

---

## Core Architecture & Coordination Terms

### Graph of Agents
The multi-agent collaboration model in Strix where a root orchestrator agent (`strix`) spawns and manages child specialist agents (e.g., reconnaissance, exploitation, analysis) to tackle large security assessments collaboratively [strix/core/agents.py:56-72]().
*   **Implementation**: Coordinated centrally via `AgentCoordinator` and driven by agent-to-agent communication tools [strix/core/agents.py:56-72](), [strix/tools/agents_graph/tools.py:117-176]().
*   **Sources**: [strix/core/agents.py:56-72](), [strix/tools/agents_graph/tools.py:117-176]()

### Agent Coordinator
The central state manager and registry for the agent graph. It maintains parent-child topologies, agent statuses, mailboxes, and synchronization locks.
*   **Implementation**: `AgentCoordinator` class in [strix/core/agents.py:56-72]().
*   **Key Responsibilities**: Tracking `statuses` (`running`, `waiting`, `completed`, `stopped`, `crashed`, `failed`, `budget_paused`), managing `wait_kinds`, delivering inter-agent messages, and persisting snapshot states to disk [strix/core/agents.py:56-72]().
*   **Sources**: [strix/core/agents.py:56-72]()

### WaitKind
An enumeration categorizing why an agent has parked or entered a waiting state, dictating how the scheduler resumes it.
*   **Definition**: `WaitKind = Literal["user", "agents", "stalled"]` in [strix/core/agents.py:38-38]().
*   **Usage**: Determines whether an agent is waiting on external user input (`user`), on peer subagents (`agents`), or has stalled (`stalled`).
*   **Sources**: [strix/core/agents.py:38-38]()

### Turn Guard & Agent Loop
The fundamental execution loop governing individual agent inference turns, tool execution, error recovery, and compaction.
*   **Implementation**: `run_agent_loop` in [strix/core/execution.py:1-42]().
*   **Turn Guard**: Mechanisms within the model wrapper and execution loop that protect against runaway tool calls, content guardrails, and model refusals [strix/core/execution.py:178-190]().
*   **Sources**: [strix/core/execution.py:1-42](), [strix/core/execution.py:178-190]()

---

## Sandbox & Runtime Environment Terms

### Sandbox Session & Docker Client
The isolated containerized execution environment where agents run shell commands, interact with browsers, and execute tools against targets.
*   **Implementation**: Managed via `open_agent_session` in [strix/core/sessions.py:32-39]() and `StrixDockerSandboxClient` in [strix/runtime/docker_client.py:1-10]().
*   **Capabilities**: Configured with raw socket capabilities (`NET_ADMIN`, `NET_RAW`) for tools like `nmap`, along with log rotation and resource limits.
*   **Sources**: [strix/core/sessions.py:32-39]()

### Caido Proxy Sidecar
An embedded HTTP/HTTPS proxy and interception engine running inside the sandbox container used for inspecting, modifying, and replaying web traffic during application tests.
*   **Implementation**: Bootstrapped via `caido_bootstrap` and handled within container sessions [strix/runtime/caido_bootstrap.py:1-10]().
*   **Sources**: [strix/runtime/caido_bootstrap.py:1-10]()

### MCP (Model Context Protocol)
The protocol integration layer allowing Strix agents to discover and invoke external Model Context Protocol servers and tools.
*   **Implementation**: Configured via `mcp-servers.json` and managed through client sessions that expose external tools directly to the agent tool catalog [tests/test_reporting_fields.py:77-85]().
*   **Sources**: [tests/test_reporting_fields.py:77-85]()

---

## Scope, Analysis & Intelligence Terms

### Diff-Scope
Target analysis scoping strategy that adjusts the assessment boundary based on git diffs or file selectors (`auto`, `diff`, `full`), optimizing agent focus on newly modified or relevant code paths.
*   **Implementation**: Integrated into target inference and workspace staging modules [strix/core/inputs.py:39-56]().
*   **Sources**: [strix/core/inputs.py:39-56]()

### Reachability
Static and dynamic usage analysis verifying whether a vulnerable dependency or code pattern is actually reachable via application call paths.
*   **Implementation**: Documented in dependency scanning playbooks [strix/skills/custom/dependency_cve_scanning.md:1-20]() and recorded via structured `reachability` fields in vulnerability reports [tests/test_reporting_fields.py:105-141]().
*   **Sources**: [strix/skills/custom/dependency_cve_scanning.md:1-20](), [tests/test_reporting_fields.py:105-141]()

### Contextual CVSS
CVSS v3.1 scoring adjusted or contextualized with specific environmental metrics, reachability assessments, and counterevidence fields.
*   **Implementation**: Calculated using the `cvss` library inside reporting tools [strix/tools/reporting/tool.py:135-154]() and tested in [tests/test_reporting_fields.py:105-141]().
*   **Sources**: [strix/tools/reporting/tool.py:135-154](), [tests/test_reporting_fields.py:105-141]()

### Dedupe Model
A specialized deduplication mechanism that compares newly discovered findings against existing reports using signature matching, dependency identity rules, and LLM-assisted judge prompts to prevent duplicate vulnerability reporting.
*   **Implementation**: `check_duplicate` and `_check_dependency_duplicate` in [strix/report/dedupe.py:1-20]() (referenced via [tests/test_reporting_fields.py:12-16]()).
*   **Sources**: [strix/report/dedupe.py:1-20](), [tests/test_reporting_fields.py:12-16]()

---

## Tooling & Output Terms

### Spill Writer (Output Store)
Mechanism for bounding large tool outputs, spilling excess content to workspace files, and returning truncated summaries to the agent context window to preserve token limits.
*   **Implementation**: Managed across tool execution modules and state writers [strix/tools/reporting/tool.py:1-10]().
*   **Sources**: [strix/tools/reporting/tool.py:1-10]()

### Run Artifacts
The structured bundle of files generated in `strix_runs/<run-name>/` during and after a scan execution.
*   **Contents**: Includes `penetration_test_report.md`, `vulnerabilities/*.md`, `vulnerabilities.json`, `vulnerabilities.csv`, `findings.sarif`, and `run.json`.
*   **Implementation**: Written via artifact writers in [strix/report/writer.py:1-20]().
*   **Sources**: [strix/report/writer.py:1-20]()

### SARIF (Static Analysis Results Interchange Format)
Standardized JSON-based interchange format (SARIF 2.1.0) used by Strix to export vulnerability findings mapped to STRIDE and security taxonomies for CI/CD pipeline integration.
*   **Implementation**: Generated during the reporting phase [strix/report/writer.py:1-20]().
*   **Sources**: [strix/report/writer.py:1-20]()

---

## System Mapping: Natural Language to Code Entities

### Scan Execution & Agent Loop Architecture
This diagram maps high-level scan execution concepts to their concrete Python implementations in the codebase.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NLScan["User Security Scan"]
        NLLoop["Agent Execution Turn"]
    end

    subgraph "CodeEntitySpace"
        CLI["strix.interface.main:main()"] --> Runner["strix.core.runner:run_strix_scan()"]
        Runner --> Loop["strix.core.execution:run_agent_loop()"]
        Loop --> Coord["strix.core.agents:AgentCoordinator"]
        Loop --> Compaction["strix.llm.compaction:maybe_compact()"]
    end

    NLScan --> CLI
    NLLoop --> Loop
```
**Sources**: [strix/core/execution.py:1-42](), [strix/core/agents.py:56-72]()

### Vulnerability Reporting & Deduplication Pipeline
This diagram bridges vulnerability discovery concepts to the underlying reporting and deduplication code modules.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NLPoc["Vulnerability Discovery & PoC"]
        NLDedupe["Duplicate Finding Check"]
        NLSarif["SARIF / Report Export"]
    end

    subgraph "CodeEntitySpace"
        Tool["strix.tools.reporting.tool:_do_create()"] --> State["strix.report.state:ReportState"]
        State --> Dedupe["strix.report.dedupe:check_duplicate()"]
        State --> Writer["strix.report.writer:write_run_record()"]
        Writer --> SarifExport["SARIF & Markdown Export"]
    end

    NLPoc --> Tool
    NLDedupe --> Dedupe
    NLSarif --> Writer
```
**Sources**: [strix/tools/reporting/tool.py:105-141](), [strix/report/writer.py:1-20](), [tests/test_reporting_fields.py:12-16]()

---

## Consolidated Terminology Reference

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Graph of Agents** | Collaborative multi-agent network with root and subagents. | [strix/core/agents.py:56-72]() |
| **AgentCoordinator** | Central registry managing graph state, mailboxes, and statuses. | [strix/core/agents.py:56-72]() |
| **WaitKind** | Reason why an agent is parked (`user`, `agents`, `stalled`). | [strix/core/agents.py:38-38]() |
| **Turn Guard** | Safeguards preventing runaway turns, guardrail errors, and tool misuse. | [strix/core/execution.py:178-190]() |
| **Sandbox Session** | Isolated container environment running target code and security tools. | [strix/core/sessions.py:32-39]() |
| **Caido Proxy** | Embedded HTTP proxy sidecar for traffic interception and replay. | [strix/runtime/caido_bootstrap.py:1-10]() |
| **MCP** | Model Context Protocol integration exposing external tool servers. | [tests/test_reporting_fields.py:77-85]() |
| **Diff-Scope** | Scoping strategy filtering analysis by git diffs or file subsets. | [strix/core/inputs.py:39-56]() |
| **Reachability** | Verification of whether vulnerable code paths are called by the app. | [strix/skills/custom/dependency_cve_scanning.md:1-20]() |
| **Contextual CVSS** | CVSS v3.1 base scoring combined with environmental metrics and evidence. | [strix/tools/reporting/tool.py:135-154]() |
| **Dedupe Model** | LLM-assisted and signature-based duplicate vulnerability suppression. | [strix/report/dedupe.py:1-20]() |
| **Run Artifacts** | Persistent output bundle in `strix_runs/` (`run.json`, reports, CSV). | [strix/report/writer.py:1-20]() |
| **SARIF** | Standardized JSON export format for static analysis and findings. | [strix/report/writer.py:1-20]() |

**Sources**: [strix/core/agents.py:38-72](), [strix/core/execution.py:178-190](), [strix/core/sessions.py:32-39](), [strix/runtime/caido_bootstrap.py:1-10](), [strix/tools/reporting/tool.py:135-154](), [strix/report/writer.py:1-20](), [strix/report/dedupe.py:1-20](), [tests/test_reporting_fields.py:12-16](), [tests/test_reporting_fields.py:77-85](), [strix/skills/custom/dependency_cve_scanning.md:1-20](), [strix/core/inputs.py:39-56]()