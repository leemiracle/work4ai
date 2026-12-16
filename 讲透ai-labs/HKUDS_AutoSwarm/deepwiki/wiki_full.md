# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/architecture.md](docs/architecture.md)
- [docs/architecture.zh-CN.md](docs/architecture.zh-CN.md)

</details>



AutoSwarm is a multi-agent orchestration layer designed to unify fragmented AI coding assistants (such as Codex, Claude Code, Cursor, OpenCode, GitHub Copilot CLI, Meta Muse Code, CodeBuddy, Hermes, Nanobot, DSH, Grok Build, and Kimi Code) and coordinate them as a cohesive swarm [README.md:65-81](), [docs/architecture.md:3-5](). Instead of forcing users to manually switch interfaces, copy-paste context, and combine subtasks, AutoSwarm delegates tasks into native CLI invocations and routes the results back to the main conversation that initiated them [docs/architecture.md:3-5]().

---

## High-Level Architecture and Repository Layout

AutoSwarm operates through a decoupled design consisting of a lightweight plugin core, a collection of native adapters, and an optional desktop GUI layer [docs/architecture.md:5-20](). The codebase is organized into distinct directories separating the core orchestration engine, the Electron desktop application, and legacy archives [CONTRIBUTING.md:3-5](), [docs/architecture.md:27-29]().

```mermaid
graph TD
    UserTask[""User Request / Natural Language Space""] --> HostEntry[""Host Entry: assets/skill-template.md & setup.py""]
    HostEntry --> UnifiedTool[""Unified Tool Layer: cli.py & engine.py""]
    UnifiedTool --> NativeAdapters[""Native Adapters: providers.py, native.py, acp.py""]
    NativeAdapters --> RunnerExecution[""Execution & Records: runner.py, records.py""]
    
    classDef default stroke:#333,fill:#fff;
```
*Diagram 1: Bridging natural language task dispatch to core code entities.*

Sources: [docs/architecture.md:11-19](), [assets/skill-template.md:1-1]()

The repository layout divides responsibilities across the core package, desktop interface, and historical implementations:

```mermaid
graph TD
    RepoRoot[""Repository Root: HKUDS/AutoSwarm""] --> CorePkg[""Core Package: src/autoswarm/""]
    RepoRoot --> DeskApp[""Electron Desktop: desktop/""]
    RepoRoot --> LegacyArch[""Legacy Archive: autoswarm-v1.0.0/""]
    
    CorePkg --> DeskBackend[""Desk Backend: src/autoswarm/desk/""]
    CorePkg --> EngineCore[""Core Engine: engine.py, runner.py, records.py""]
    
    classDef default stroke:#333,fill:#fff;
```
*Diagram 2: High-level repository structure mapping directories to architectural roles.*

Sources: [CONTRIBUTING.md:3-6](), [docs/architecture.md:27-29]()

---

## Child Pages Overview

As a parent page, this document provides a high-level summary of AutoSwarm's architecture. Detailed technical specifications, installation workflows, and localized assets are documented in the following child pages:

- **[Getting Started and Installation](#1.1)** — Covers environment setup using `uv`/`pip`, running `autoswarm setup --host <provider>`, skill installation, `config.json` layout, upgrade procedures, and running `autoswarm doctor` diagnostics.
- **[Localization and Documentation Assets](#1.2)** — Details bilingual documentation files (such as `README.zh-CN.md` and `docs/architecture.zh-CN.md`), capability maps, asset locations (`docs/assets/`), and repository governance files (`LICENSE`, `SECURITY`, `CODE_OF_CONDUCT`).
- **[Legacy v1.0.0 Archive (OpenOPC)](#1.3)** — Explains the frozen `autoswarm-v1.0.0/` source archive, its layered `opc/` architecture (`layer0` through `layer6`, plugins, channels, and skills), separate installation instructions, and its architectural isolation from the v2 codebase.

For deep dives into the plugin core, execution runners, provider integration layers, and the desktop workspace, refer to the subsequent core architecture sections and child pages.

---

# Page: Getting Started and Installation

# Getting Started and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [scripts/live_smoke.py](scripts/live_smoke.py)
- [src/autoswarm/assets/references/setup.md](src/autoswarm/assets/references/setup.md)
- [src/autoswarm/assets/skill-template.md](src/autoswarm/assets/skill-template.md)
- [src/autoswarm/doctor.py](src/autoswarm/doctor.py)

</details>



This page covers the installation, provider setup, configuration layout, upgrade procedures, and verification workflows for AutoSwarm. AutoSwarm is a multi-agent orchestration layer that unifies independent coding agents into a single swarm.

---

## 1. Installation via `uv` or `pip`

AutoSwarm is distributed as a standard Python package requiring Python `>=3.10`. It can be installed using modern package managers like `uv` or standard `pip`. 

The core package configuration, console script entry points, and build dependencies are defined in `pyproject.toml`. The package exposes the main CLI entry point `autoswarm = "autoswarm.cli:main"` [pyproject.toml:1-16]().

To install the package in editable mode or as a tool using `uv`:
```bash
uv tool install .
# or for standard pip installation
pip install .
```

Sources: `pyproject.toml:1-32`

---

## 2. Provider Setup and Skill Installation (`autoswarm setup`)

Once the package is installed, you must configure host providers so that they can load the AutoSwarm Skill and invoke local child agents. The setup procedure copies the required skill definition, references, and runtime bindings into the respective native agent directories.

### Setup and Skill Flow

```mermaid
graph TD
    A["User CLI Command: autoswarm setup --host <provider>"] --> B["autoswarm.cli:main"]
    B --> C["autoswarm.setup:configure_host"]
    C --> D["src/autoswarm/assets/skill-template.md"]
    C --> E["src/autoswarm/assets/references/setup.md"]
    D --> F["Native Agent Skill Directory: ~/.<provider>/skills/autoswarm"]
    E --> F
    
    subgraph NaturalLanguageSpace
        A
    end
    
    subgraph CodeEntitySpace
        B
        C
        D
        E
        F
    end
```
*Diagram 1: Setup and Skill Installation Pipeline mapping user intents to core module execution.*

Sources: `src/autoswarm/assets/skill-template.md:1-40`, `src/autoswarm/assets/references/setup.md:1-43`

The setup command configures the specific provider (e.g., `codex`, `claude-code`, `opencode`, `kimi`, `hermes`, `dsh`, `grok`) by placing the bundled skill template [src/autoswarm/assets/skill-template.md:1-4] into the host's native skill path (e.g., `~/.kimi-code/skills/autoswarm` or `~/.hermes/skills/autoswarm`) [src/autoswarm/assets/references/setup.md:23-38].

Sources: `src/autoswarm/assets/skill-template.md:1-40`, `src/autoswarm/assets/references/setup.md:1-43`

---

## 3. Configuration Layout (`config.json`)

AutoSwarm maintains its global settings, state records, and active task metadata under the AutoSwarm home directory (defaulting to `~/.autoswarm/` or specified via `--home`). 

The `config.json` file handles provider overrides, custom paths, and global behaviors:
- `providers.<provider>.command`: Allows manual overrides of absolute execution paths when a CLI tool is not located directly in the system `PATH` [src/autoswarm/assets/references/setup.md:8].
- Skill directories, plugin paths, and custom settings files can be adjusted via CLI flags during setup [src/autoswarm/assets/references/setup.md:20].

Sources: `src/autoswarm/assets/references/setup.md:1-43`, `src/autoswarm/doctor.py:1-28`

---

## 4. Upgrade Procedure

AutoSwarm does not include an automatic background update mechanism [src/autoswarm/assets/references/setup.md:13-15]. To upgrade an existing deployment:

1. **Retain Environment Settings**: Note the launcher arguments and AutoSwarm `--home` directory from the installed Skill [src/autoswarm/assets/references/setup.md:17].
2. **Update Code Checkout**: Pull the latest revisions from your repository (`git pull --ff-only`) while preserving local configuration edits [src/autoswarm/assets/references/setup.md:18].
3. **Reinstall Package**: Reinstall the package using your original installation method (e.g., `uv tool install --reinstall .` or `python -m pip install --force-reinstall .`) [src/autoswarm/assets/references/setup.md:19].
4. **Refresh Host Integrations**: Run `autoswarm --home <existing-home> setup --host <host>` for each active host provider to refresh the installed skills, runtime references, and hooks [src/autoswarm/assets/references/setup.md:20].

Sources: `src/autoswarm/assets/references/setup.md:13-22`

---

## 5. Verification via `autoswarm doctor`

To verify that a provider is properly configured, authenticated, and capable of executing workflows, AutoSwarm provides the `doctor` command, implemented via `autoswarm.doctor.probe` [src/autoswarm/doctor.py:10-27].

### Doctor Probe Execution Lifecycle

```mermaid
graph TD
    A["CLI Command: autoswarm doctor --agent <provider> --probe"] --> B["autoswarm.doctor:probe"]
    B --> C["autoswarm.engine:start_call"]
    C --> D["autoswarm.engine:wait"]
    D --> E["Token & Session Verification"]
    E --> F["autoswarm.engine:resume"]
    F --> G["autoswarm.engine:wait"]
    G --> H["Report Verification Success: verified = true"]
    
    subgraph NaturalLanguageSpace
        A
    end
    
    subgraph CodeEntitySpace
        B
        C
        D
        E
        F
        G
        H
    end
```
*Diagram 2: Doctor Probe Verification Lifecycle tracing the execution from command entry through engine calls and state validation.*

Sources: `src/autoswarm/doctor.py:1-28`, `scripts/live_smoke.py:1-35`

### Implementation Details of `probe`
The `probe` function in `autoswarm.doctor` performs the following automated validation sequence [src/autoswarm/doctor.py:10-27]:
1. Generates a unique check token (`AUTOSWARM_CHECK_<hex>`) [src/autoswarm/doctor.py:11].
2. Calls `autoswarm.engine.start_call` instructing the target agent to remember the phrase without invoking side-effecting tools [src/autoswarm/doctor.py:14].
3. Waits for task completion using `autoswarm.engine.wait` and validates the returned content against the token [src/autoswarm/doctor.py:16-18].
4. Invokes `autoswarm.engine.resume` to query the agent for the exact phrase in a persistent native session [src/autoswarm/doctor.py:20-22].
5. Asserts session continuity by checking that `native_session_id` matches across turns and the token is correctly echoed [src/autoswarm/doctor.py:24].

Sources: `src/autoswarm/doctor.py:1-28`, `scripts/live_smoke.py:1-35`

---

# Page: Localization and Documentation Assets

# Localization and Documentation Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [LICENSE](LICENSE)
- [README.zh-CN.md](README.zh-CN.md)
- [SECURITY.md](SECURITY.md)
- [docs/architecture.zh-CN.md](docs/architecture.zh-CN.md)
- [docs/assets/agents/NOTICE.md](docs/assets/agents/NOTICE.md)
- [docs/assets/agents/sources.json](docs/assets/agents/sources.json)
- [docs/assets/autoswarm/AutoSwarm-logo.png](docs/assets/autoswarm/AutoSwarm-logo.png)
- [src/autoswarm/assets/references/agent-capabilities.md](src/autoswarm/assets/references/agent-capabilities.md)

</details>



This page documents the localization files, bilingual guides, architectural specifications, visual asset registries, and repository governance policies maintained within the AutoSwarm codebase. These assets bridge natural language user entry points with internal code entities, manage agent brand icons, and establish community and security compliance standards.

---

## 1. Bilingual Documentation and Architectural Maps

AutoSwarm provides core documentation in both English and Chinese to support distributed developer environments and localized host installations. The primary localized entry points include `README.zh-CN.md` and `docs/architecture.zh-CN.md`, which map user-facing commands directly to execution layers.

The Chinese README (`[README.zh-CN.md:1-139]()`) defines the installation workflow via `uv tool install --force .` and `autoswarm setup --host <provider>` (`[README.zh-CN.md:112-113]()`), referencing agent icons (`[README.zh-CN.md:46-67]()`) and the AutoSwarm Desk desktop interface (`[README.zh-CN.md:71-73]()`). The architecture specification (`[docs/architecture.zh-CN.md:1-90]()`) outlines the implementation layers, distinguishing between the core plugin engine (`[docs/architecture.zh-CN.md:25-27]`) and the Desk backend (`[docs/architecture.zh-CN.md:28-30]()`).

```mermaid
graph TD
  sub5[""NaturalLanguageSpace'']
  sub5 -->|"User Prompt & Setup"| A[""README.zh-CN.md:1-139""]
  sub5 -->|"Architecture Spec"| B[""docs/architecture.zh-CN.md:1-90""]
  
  sub6[""CodeEntitySpace'']
  A -->|"CLI Setup & Dispatch"| C[""src/autoswarm/cli.py""]
  B -->|"Execution Engine"| D[""src/autoswarm/engine.py""]
  B -->|"Provider Adapters"| E[""src/autoswarm/providers.py""]
  B -->|"Native Transports"| F[""src/autoswarm/native.py""]

  style A fill:#none
  style B fill:#none
  style C fill:#none
  style D fill:#none
  style E fill:#none
  style F fill:#none
```
*Figure 1: Bridging Natural Language Documentation to Core Code Entities.*

**Sources:** `[README.zh-CN.md:1-139]`, `[docs/architecture.zh-CN.md:1-90]`

---

## 2. Visual Assets, Agent Logos, and Capability References

AutoSwarm stores visual branding and interface assets under `docs/assets/`. This directory contains agent icons, desktop screenshots (`[README.zh-CN.md:71-73]()`), and attribution metadata (`[docs/assets/agents/sources.json:1-50]`, `[docs/assets/agents/NOTICE.md:1-115]()`). 

### Agent Icons and Attribution Registry
Brand assets for supported collaborator agents (Codex, Claude Code, OpenCode, Cursor, Copilot, Muse, CodeBuddy, Hermes, Nanobot, DeepSeek Harness, Grok Build, and Kimi Code) are managed alongside `sources.json` (`[docs/assets/agents/sources.json:1-50]()`) and `NOTICE.md` (`[docs/assets/agents/NOTICE.md:1-115]()`). Each asset maintains explicit licensing and upstream repository provenance to preserve compliance under MIT terms.

```mermaid
graph TD
  sub7[""AssetManagementSpace'']
  sub7 --> A[""docs/assets/agents/sources.json:1-50""]
  sub7 --> B[""docs/assets/agents/NOTICE.md:1-116""]
  
  sub8[""RuntimeReferencesSpace'']
  A --> C[""docs/assets/agents/codex.svg""]
  A --> D[""docs/assets/agents/claude-code.svg""]
  A --> E[""docs/assets/agents/nanobot.png""]
  B --> F[""src/autoswarm/assets/references/agent-capabilities.md:1-53""]

  style A fill:#none
  style B fill:#none
  style C fill:#none
  style D fill:#none
  style E fill:#none
  style F fill:#none
```
*Figure 2: Asset Manifest and Capability Documentation Resolution.*

### Capability Reference Mapping
The capability map reference (`[src/autoswarm/assets/references/agent-capabilities.md:1-53]()`) codifies platform features, tool scopes, and model integration boundaries for each collaborator agent. During runtime task distribution, these references inform host selection logic without overriding native configuration files or explicit user flags (`[src/autoswarm/assets/references/agent-capabilities.md:1-55]()`).

**Sources:** `[README.zh-CN.md:46-67]`, `[docs/assets/agents/sources.json:1-50]`, `[docs/assets/agents/NOTICE.md:1-116]`, `[src/autoswarm/assets/references/agent-capabilities.md:1-53]`

---

## 3. Project Governance and Compliance Files

Repository governance is defined by three root-level files: `LICENSE`, `SECURITY.md`, and `CODE_OF_CONDUCT.md`. These files govern legal redistribution, vulnerability reporting protocols, and community interaction standards.

### License Terms
The repository is licensed under the MIT License (`[LICENSE:1-21]()`), granted by the OpenOPC Authors (`[LICENSE:3-3]()`). It permits free usage, modification, distribution, and sublicensing under the condition that copyright notices are preserved (`[LICENSE:5-13]()`).

### Security Policy
Security vulnerability disclosures are managed via GitHub's private reporting workflows (`[SECURITY.md:8-21]()`). The security policy specifies that older commits are unsupported (`[SECURITY.md:5-6]()`) and outlines the required elements for vulnerability reports:
* Affected commit and operating environment (`[SECURITY.md:14-14]()`).
* Impact assessment and prerequisites (`[SECURITY.md:15-15]()`).
* Minimal non-destructive reproduction steps (`[SECURITY.md:16-16]()`).
* Suggested mitigations or regression tests (`[SECURITY.md:17-17]()`).

### Code of Conduct
Community standards are enforced via the Contributor Covenant Code of Conduct v2.1 (`[CODE_OF_CONDUCT.md:1-133]()`). The policy establishes behavioral standards, community impact guidelines (Correction, Warning, Temporary Ban, and Permanent Ban) (`[CODE_OF_CONDUCT.md:75-114]()`), and reporting procedures through administrative channels (`[CODE_OF_CONDUCT.md:59-68]()`).

```mermaid
graph TD
  sub9[""GovernanceSpace'']
  sub9 --> A[""LICENSE:1-21""]
  sub9 --> B[""SECURITY.md:1-22""]
  sub9 --> C[""CODE_OF_CONDUCT.md:1-134""]
  
  sub10[""ComplianceEnforcementSpace'']
  A --> D[""MIT License Terms""]
  B --> E[""Private Vulnerability Reporting""]
  C --> F[""Impact Enforcement Guidelines""]

  style A fill:#none
  style B fill:#none
  style C fill:#none
  style D fill:#none
  style E fill:#none
  style F fill:#none
```
*Figure 3: Governance Asset Structure.*

**Sources:** `[LICENSE:1-21]`, `[SECURITY.md:1-22]`, `[CODE_OF_CONDUCT.md:1-134]`

---

# Page: Legacy v1.0.0 Archive (OpenOPC)

# Legacy v1.0.0 Archive (OpenOPC)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)

</details>



## Purpose and Scope

This page documents the frozen `autoswarm-v1.0.0/` source archive, historically known as **OpenOPC**, which represents the standalone daemon-based iteration of the AutoSwarm project [README.zh-CN.md:79-79](). It explains the architectural separation between the legacy v1.0.0 standalone system and the v2 lightweight host-plugin architecture, details the layered `opc/` implementation (`layer0` through `layer6`, plugins, channels, and skills), and outlines the separate installation procedures required for running the archive code.

Sources: [README.zh-CN.md:79-79]()

---

## Architectural Isolation from v2

The v2 AutoSwarm codebase transitions away from the standalone daemon/proxy model of v1.0.0 (OpenOPC) into a plug-in coordination layer that embeds directly into existing user-facing AI agents (such as Codex, Claude Code, and Cursor) [README.md:63-82](). 

In contrast, the frozen `autoswarm-v1.0.0/` archive operated as an independent orchestration proxy layer. The reasons for isolating and archiving this implementation include:
- **Execution Model Shift**: v1.0.0 relied on a heavy standalone service architecture with dedicated communication channels and daemon processes, whereas v2 adopts a zero-daemon, file-backed state storage model (`AUTOSWARM_HOME`).
- **Integration Surface**: v2 directly leverages host agent tool execution and native skills, whereas v1.0.0 implemented a custom multi-layer abstraction (`opc/`) for channel routing and plugin management.

Sources: [README.md:63-82](), [README.zh-CN.md:79-79]()

---

## Layered `opc/` Architecture (`layer0` to `layer6`)

The legacy OpenOPC core inside `autoswarm-v1.0.0/` is structured around a strict layered architecture (`layer0` to `layer6`), alongside dedicated modules for plugins, communication channels, and executable skills.

```mermaid
graph TD
    sub5["NaturalLanguageSpace"]
    sub5 -->|UserPrompt| L6["Layer6ApplicationWorkflow"]
    
    subgraph "CodeEntitySpace"
        L6 --> L5["Layer5AgentOrchestration"]
        L5 --> L4["Layer4SkillExecution"]
        L4 --> L3["Layer3PluginManager"]
        L3 --> L2["Layer2ChannelRouting"]
        L2 --> L1["Layer1ProtocolTransport"]
        L1 --> L0["Layer0CorePrimitives"]
    end

    L0 -->|"os.replace / FileIO"| Storage["StateStorageBackend"]
    L1 -->|"JSON-RPC / Sockets"| Wire["NativeTransport"]
```

### Architectural Breakdown
- **`layer0` (Core Primitives)**: Manages low-level system interactions, process execution control, file locking, and base serialization.
- **`layer1` (Protocol & Transport)**: Implements transport-level communication, wire protocols, and message framing across agent boundaries.
- **`layer2` (Channel Routing)**: Handles multi-channel message dispatch, peer-to-peer routing tables, and delivery receipts.
- **`layer3` (Plugin Manager)**: Dynamically loads, configures, and lifecycle-manages runtime plugins and extensions.
- **`layer4` (Skill Execution)**: Maps high-level agent tasks to concrete local skill scripts and tool invocations.
- **`layer5` (Agent Orchestration)**: Coordinates multi-agent collaboration sessions, turn steering, and subtask allocation.
- **`layer6` (Application Workflow)**: Exposes top-level user workflows, CLI command parsing, and session initialization.

Sources: [README.zh-CN.md:79-79]()

---

## Natural Language Space to Code Entity Space Mapping

To inspect or debug execution flows within the frozen v1.0.0 archive, natural language requests map directly to specific structural components and execution handlers within the `autoswarm-v1.0.0/opc/` tree.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL1["StartCollaborativeTask"]
        NL2["DispatchPluginMessage"]
        NL3["ExecuteSkillCommand"]
    end

    subgraph "CodeEntitySpace"
        NL1 -->|Invokes| C1["opc.layer6.workflow.start_workflow()"]
        NL2 -->|Routes| C2["opc.layer2.channels.dispatch_message()"]
        NL3 -->|Triggers| C3["opc.layer4.skills.execute_skill()"]
        C1 -->|Persists| C4["autoswarm-v1.0.0/opc/layer0/storage.py"]
        C2 -->|Transports| C5["autoswarm-v1.0.0/opc/layer1/transport.py"]
    end
```

Sources: [README.zh-CN.md:79-79]()

---

## Separate Installation Instructions

Because `autoswarm-v1.0.0/` represents a frozen legacy version, it cannot be co-installed directly with the v2 Python package under the same environment namespace without conflict. 

### Isolated Environment Setup
To build, test, or inspect the v1.0.0 archive independently:
1. Navigate into the archive directory:
   ```bash
   cd autoswarm-v1.0.0
   ```
2. Create and activate a dedicated virtual environment:
   ```bash
   python -m venv v1_env
   source v1_env/bin/activate
   ```
3. Install dependencies and run using the legacy configuration specified in `autoswarm-v1.0.0/ARCHIVE.md`.

Sources: [README.zh-CN.md:79-79]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/architecture.md](docs/architecture.md)
- [src/autoswarm/engine.py](src/autoswarm/engine.py)
- [src/autoswarm/runner.py](src/autoswarm/runner.py)

</details>



The core architecture of AutoSwarm (`src/autoswarm/`, excluding `src/autoswarm/desk/`) implements a decentralized, file-backed multi-agent orchestration layer [CONTRIBUTING.md:3-5](), [docs/architecture.md:27](). Rather than relying on a persistent background daemon or a centralized service, AutoSwarm relies on independent process execution, file-system records, and platform-level primitives [src/autoswarm/engine.py:1](), [docs/architecture.md:8-20](). 

The core data path flows from the user interface through command parsing to task orchestration, isolated execution processes, and back via native provider channels:

```mermaid
graph TD
    User[""Natural Language / CLI Entry""] --> CLI[""cli.py parser/dispatch""]
    CLI --> Engine[""engine.py start_call()""]
    Engine --> Records[""records.py Records""]
    Engine --> Runner[""runner.py execute()""]
    Runner --> Platform[""platform.py start_detached()""]
    Runner --> Native[""native.py Native & Adapters""]
    
    subgraph "File-Backed State"
        Records --> TaskJson[""task.json""]
        Records --> HandleJson[""handle.json""]
        Records --> ResultJson[""result.json""]
    end
```
*Sources: [src/autoswarm/cli.py:1](), [src/autoswarm/engine.py:55](), [src/autoswarm/runner.py:19](), [src/autoswarm/records.py:1]()*, [src/autoswarm/platform.py:1]()

---

## 2.1. CLI and Command Dispatch

The command-line interface acts as the primary entry point for both host agents and external invocation. Handled primarily through `cli.py`, it parses arguments and routes execution to core engine functions such as `run`, `resume`, `wait`, `receive`, `send`, `reply`, `cancel`, `inspect`, and `deliver`. Additionally, it exposes configuration management, approval deciders, and hidden runner hooks (`_runner`, `_message`, `_receipt`).

For technical details, see [CLI and Command Dispatch](#2.1).

*Sources: [docs/architecture.md:11](), [src/autoswarm/engine.py:55]()*, [CONTRIBUTING.md:1-14]()

---

## 2.2. Execution Engine and Runner

The execution engine (`engine.py`) and runner (`runner.py`) manage the lifecycle of an agent invocation. When a task is initiated via `start_call()`, the engine validates workspaces, allocates unique call identifiers, and spawns a detached subprocess running the `_runner` hook [src/autoswarm/engine.py:55-113](). The runner owns a single process, handles cancellation signals, tracks operational phases (`startup`, `execution`), and publishes final execution outcomes (`task.json`, `handle.json`, and `result.json`) [src/autoswarm/runner.py:1-30]().

The following diagram maps the logical call lifecycle to its implementing code components:

```mermaid
graph TD
    Start[""User Delegation Prompt""] -->|"calls"| StartCall[""engine.py: start_call()""]
    StartCall -->|"writes"| TaskFile[""records.py: task.json""]
    StartCall -->|"spawns"| RunnerProc[""platform.py: start_detached() → _runner""]
    
    RunnerProc -->|"initializes"| Exec[""runner.py: execute()""]
    Exec -->|"creates"| HandleFile[""records.py: handle.json""]
    Exec -->|"monitors process"| NativeLoop[""native.py: Native & Output""]
    
    NativeLoop -->|"completes/fails"| ResultFile[""records.py: write_json(result.json)""]
```
*Sources: [src/autoswarm/engine.py:55-113](), [src/autoswarm/runner.py:1-35](), [src/autoswarm/platform.py:1]()*, [src/autoswarm/records.py:1]()

For technical details, see [Execution Engine and Runner](#2.2).

*Sources: [src/autoswarm/engine.py:1](), [src/autoswarm/runner.py:1](), [docs/architecture.md:16]()

---

## 2.3. Records and State Storage

State and historical data are stored entirely on the local file system within an `AUTOSWARM_HOME` directory structure managed by the `Records` class (`records.py`) [docs/architecture.md:18](). Each call resides in an isolated directory containing immutable or atomically updated files (such as `task.json`, `handle.json`, and `result.json`) written via atomic `os.replace` patterns to avoid partial reads. Configuration persistence and error management via `SwarmError` are coordinated here.

For technical details, see [Records and State Storage](#2.3).

*Sources: [src/autoswarm/records.py:1](), [docs/architecture.md:18]()*, [src/autoswarm/engine.py:17]()

---

## 2.4. Platform Primitives and Process Control

Platform-level operations, concurrency controls, and safety guarantees are encapsulated in `platform.py`. This module handles cross-platform process locking using file locking (`flock`/byte-range locks), manages session leases (`session_lease` and `dispatch.lock`), tracks process trees to prevent orphaned children, and implements PID-reuse protection [docs/architecture.md:16](). On Windows, it incorporates `_winprocess` Toolhelp support for rigorous job object and process hierarchy control.

For technical details, see [Platform Primitives and Process Control](#2.4).

*Sources: [src/autoswarm/platform.py:1](), [docs/architecture.md:16](), [src/autoswarm/engine.py:79-87]()*, [src/autoswarm/runner.py:21]()

---

# Page: CLI and Command Dispatch

# CLI and Command Dispatch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/autoswarm/assets/references/setup.md](src/autoswarm/assets/references/setup.md)
- [src/autoswarm/assets/skill-template.md](src/autoswarm/assets/skill-template.md)
- [src/autoswarm/cli.py](src/autoswarm/cli.py)
- [tests/fixtures/conversation.py](tests/fixtures/conversation.py)
- [tests/test_returns.py](tests/test_returns.py)

</details>



## Purpose and Scope
The `autoswarm` command-line interface, defined in `src/autoswarm/cli.py`, serves as the primary entry point for human users, automated agent skills, detached background runners, and host integration hooks. It parses arguments via `argparse` and dispatches execution to core engine functions, record stores, messaging subsystems, and provider layers.

Sources: `[src/autoswarm/cli.py:1-15]()`

---

## Command Parser Architecture and Subparsers
The CLI uses a hierarchical `argparse` structure rooted at `autoswarm`, supporting global options like `--version`, `--home`, and `--controller` before defining a subcommand namespace via `add_subparsers`.

```mermaid
graph TD
    Root["argparse.ArgumentParser (autoswarm)"] --> Global["Global Flags: --home, --controller, --version"]
    Root --> Sub["add_subparsers(dest='command')"]
    Sub --> PRun["run / resume"]
    Sub --> PWait["wait / receive"]
    Sub --> PSend["send / reply"]
    Sub --> PControl["cancel / inspect / deliver"]
    Sub --> PConfig["config / approvals / answer"]
    Sub --> PBind["bind / setup / models"]

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
*Figure 1: Natural Language Space to Code Entity Space mapping command families to `src/autoswarm/cli.py` subparsers.*

Sources: `[src/autoswarm/cli.py:16-25]()`

---

## Execution and Lifecycle Commands: `run`, `resume`, `wait`, `receive`, `cancel`
The `run` and `resume` subparsers configure child agent tasks. They accept parameters specifying working directories, target agent binaries, communication rules, model selectors, and background execution flags.

- `run`: Requires `--agent`, accepts `--cwd` (or `--directory`, `-C`), `--name`, `--allow-peer`, `--communication-rules`, `--model`, `--effort`, `--provider-arg`, and parent binding constraints.
- `resume`: Takes a mandatory `call_id` positional argument to continue an existing task record.
- `wait` and `receive`: Accept positional `call_ids`, `--message`, and options like `--any`, `--peek`, and `--unseen`.
- `cancel`: Takes a `call_id` to abort a running task.

Sources: `[src/autoswarm/cli.py:31-60](), [src/autoswarm/assets/skill-template.md:33-39]()`

```mermaid
sequenceDiagram
    participant User as "User / Skill"
    participant CLI as "cli.py:parser()"
    participant Engine as "autoswarm.engine"
    participant Records as "autoswarm.records.Records"

    User->>CLI: "autoswarm run --agent codex --cwd /path"
    CLI->>Engine: "engine.start_call(...)"
    Engine->>Records: "Create task directory & task.json"
    Engine-->>CLI: "Return call_id"
    CLI-->>User: "Exit / Print call_id"
```
*Figure 2: Data Flow from CLI invocation to Engine execution and record creation.*

Sources: `[src/autoswarm/cli.py:31-51](), [src/autoswarm/assets/skill-template.md:33-35]()`

---

## Messaging and Interaction Commands: `send`, `reply`, `approvals`, `answer`, `deliver`, `inspect`
Communication and governance commands route operational messages and security approvals between parents, children, and peers.

- `send` & `reply`: Route directed messages between agents using target identifiers, file inputs via `--input`, and priority flags like `--interrupt`.
- `approvals` & `approve` / `deny`: Handle permission requests, supporting actors (`--user` vs `--parent`) and grant scopes (`--home`, `--session`).
- `answer`: Resolves native agent questions, confirmations, or forms with JSON payloads.
- `deliver` & `inspect`: Manage redelivery receipts and inspect pending or completed messages.

Sources: `[src/autoswarm/cli.py:61-93](), [src/autoswarm/assets/references/setup.md:27-28]()`

Sources: `[src/autoswarm/cli.py:61-93]()`

---

## Configuration, Binding, and Discovery: `config`, `bind`, `setup`, `models`, `doctor`
System-level configuration and environment verification commands prepare the AutoSwarm home directory and establish host integrations.

- `config`: Persists global settings such as default parent approval delegation and event capture modes.
- `bind`: Connects host sessions (`codex`, `claude-code`, `opencode`) using native or hook access modes.
- `setup`: Installs agent skills and bootstraps runtime links.
- `models`: Queries agents directly for supported models and reasoning efforts without spending model inference calls.
- `doctor`: Probes agent availability and executable paths.

Sources: `[src/autoswarm/cli.py:73-107](), [src/autoswarm/assets/references/setup.md:40-42]()`

Sources: `[src/autoswarm/cli.py:73-107]()`

---

# Page: Execution Engine and Runner

# Execution Engine and Runner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/autoswarm/engine.py](src/autoswarm/engine.py)
- [src/autoswarm/runner.py](src/autoswarm/runner.py)
- [tests/test_runtime.py](tests/test_runtime.py)

</details>



This leaf page details the AutoSwarm execution engine (`src/autoswarm/engine.py`) and background runner (`src/autoswarm/runner.py`), which together manage the full lifecycle of an agent call from invocation to result publication [src/autoswarm/engine.py:1-217](), [src/autoswarm/runner.py:1-214](). AutoSwarm adopts a file-backed, no-daemon architecture where each call is executed in its own isolated runner process, utilizing disk files (`task.json`, `handle.json`, `result.json`) for coordination.

---

## 1. Call Lifecycle and States

The state of any agent call is inspected dynamically via `engine.inspect_call` [src/autoswarm/engine.py:115-132] by examining the presence of record files (`task.json`, `handle.json`, `result.json`, `cancel.json`) and the process liveness check (`platform.running`) [src/autoswarm/platform.py]().

### Call State Machine
```mermaid
stateDiagram-v2
    direction S
    [*] --> pending: "engine.start_call()"
    pending --> running: "Runner spawns & writes handle.json"
    running --> running: "Phases: startup -> execution -> interaction / approval"
    running --> returned: "Output complete, result.json written"
    running --> cancelled: "cancel.json written, process stopped"
    returned --> [*]
    cancelled --> [*]
```
*Sources: `src/autoswarm/engine.py`, `src/autoswarm/runner.py`*

### Lifecycle Phases
- **`pending`**: The call directory is created, `task.json` is written [src/autoswarm/engine.py:100], and the detached background runner process is spawned via `autoswarm _runner` [src/autoswarm/engine.py:103].
- **`running`**: The runner picks up the task, acquires a `runner.lock`, spawns the native coding agent provider, and cycles through execution phases (`startup`, `execution`, `approval`, `interaction`, `cancelling`) [src/autoswarm/runner.py:21-75].
- **`returned`**: The native process finishes successfully or encounters a terminal error; `result.json` is published and final delivery notifications are broadcasted [src/autoswarm/runner.py:180-210].
- **`cancelled`**: A `cancel.json` marker is detected [src/autoswarm/runner.py:40], prompting the runner to interrupt or kill the subprocess and write an outcome of `cancelled`.

---

## 2. Core Functions and Execution Flow

### `engine.start_call`
Responsible for initializing a new agent call [src/autoswarm/engine.py:55-112]:
1. Resolves and validates the provider canonical name [src/autoswarm/providers.py] and workspace directory [src/autoswarm/engine.py:56-59].
2. Generates a unique `call_id` (`call_...`) and constructs the `task` payload containing prompt, workspace, model, effort, and parent context [src/autoswarm/engine.py:60-65].
3. Prepares mailbox/agent state (`messages.prepare`), configures access permissions, and validates account sandboxing rules (`_same_account`) [src/autoswarm/engine.py:68-75].
4. Acquires a session dispatch lock (`platform.session_lease`) to serialize rapid task submissions [src/autoswarm/engine.py:79-87].
5. Writes `task.json` and spawns the background runner process `autoswarm _runner <call_id>` with detached options [src/autoswarm/engine.py:100-103].
6. Waits until `handle.json` or `result.json` appears before returning the initial inspected call state [src/autoswarm/engine.py:107-112].

### `runner.execute`
The entrypoint for the background process (`autoswarm _runner`) [src/autoswarm/runner.py:19-23]:
1. Obtains an exclusive file lock on `runner.lock` to prevent concurrent runner instances on the same call [src/autoswarm/runner.py:21].
2. Initializes `handle.json` with process PID, account info, and phase=`startup` [src/autoswarm/runner.py:27].
3. Sets up safe environment variables, stripping parent tokens (`AUTOSWARM_PARENT`, `CLAUDE_SESSION_ID`, etc.) and applying provider-specific overrides [src/autoswarm/runner.py:47-57].
4. Spawns the native provider subprocess with pipes for `stdin`, `stdout`, and `stderr` [src/autoswarm/runner.py:62].
5. Instantiates the `Native` protocol adapter and `Mailbox` to handle bi-directional messaging, approvals, and interaction streaming [src/autoswarm/runner.py:77-79].
6. Monitors process termination, cancellation signals (`cancel.json`), and handles cleanup/result writing upon exit [src/autoswarm/runner.py:100-210].

```mermaid
sequenceDiagram
    participant CLI as "CLI / Engine"
    participant Engine as "autoswarm.engine"
    participant Runner as "autoswarm.runner"
    participant Provider as "Native Agent Process"

    CLI->>Engine: "start_call(provider, prompt)"
    Engine->>Engine: "Write task.json & acquire dispatch.lock"
    Engine->>Runner: "Spawn python -m autoswarm _runner call_id"
    Runner->>Runner: "Write handle.json (phase: startup)"
    Runner->>Provider: "subprocess.Popen(command)"
    Provider-->>Runner: "Stdout / Stderr / JSON-RPC"
    Note over Runner,Provider: "Execution phase & Mailbox polling"
    Provider-->>Runner: "Process exits"
    Runner->>Runner: "Write result.json (outcome: completed/failed)"
    Engine->>CLI: "inspect_call() -> returned"
```
*Sources: `src/autoswarm/engine.py`, `src/autoswarm/runner.py`*

---

## 3. File Publication Layout (`call_id` directory)

Each call resides in a dedicated directory within `AUTOSWARM_HOME/calls/<call_id>/`. The file artifacts are published incrementally during execution:

| File Name | Created By | Description |
| :--- | :--- | :--- |
| `task.json` | `engine.start_call()` [src/autoswarm/engine.py:100] | Immutable input configuration: provider, prompt, workspace, model, effort, parent metadata. |
| `handle.json` | `runner._execute()` [src/autoswarm/runner.py:28] | Live process handle: PID, `child_pid`, phase (`startup`, `execution`, etc.), native session ID, account. |
| `result.json` | `runner._execute()` [src/autoswarm/runner.py:200] | Final outcome record: outcome status, content, error codes, requested selections, artifacts. |
| `cancel.json` | `engine.cancel()` [src/autoswarm/engine.py] | Trigger marker signaling the runner to abort the ongoing turn and terminate the subprocess. |
| `runner.log` / `stderr.log` / `stdout.log` | `engine.py` / `runner.py` [src/autoswarm/engine.py:102], [src/autoswarm/runner.py:61] | Captured standard output, standard error, and runner diagnostics. |
| `events.jsonl` | `Capture` [src/autoswarm/runner.py:59] | Optional raw event stream capturing stdio and SSE frames when `events.capture` is enabled. |

---

## 4. Outcome and Error Codes

When a run completes, `result.json` records one of the following standard outcomes:

- **`completed`**: The native agent finished successfully and returned a final text response.
- **`failed`**: The native agent exited with a non-zero status code or encountered a protocol error.
- **`cancelled`**: The run was manually aborted via `engine.cancel()`.

### Common Error Codes
- **`runner_start_failed`**: The runner process failed to start or exited prematurely before creating `handle.json` [src/autoswarm/engine.py:108-109].
- **`session_busy`**: Conflict when trying to resume or dispatch to an agent that is currently executing or handling active messages [src/autoswarm/engine.py:93-94].
- **`sandbox_account`**: Safety violation where a child command executes under a different user account than the parent controller [src/autoswarm/engine.py:48-52].
- **`native_protocol_error`**: Unexpected termination or framing error from the underlying coding agent's transport or JSON-RPC bridge [src/autoswarm/runner.py:93].

---

## 5. Background Execution and Concurrency Control

To guarantee non-blocking multi-agent orchestration without requiring a central daemon process:
- **Process Decoupling**: Each runner runs as an independent detached subprocess (`platform.start_detached`), allowing the parent CLI or Desk backend to exit or monitor multiple concurrent swarms asynchronously [src/autoswarm/engine.py:103].
- **Session Locking**: Global or per-session locks (`session-locks/<hash>`) prevent multiple swarms from concurrently mutating the same native agent session [src/autoswarm/runner.py:44-46].
- **Dispatch Serialization**: Short dispatch and finish bookkeeping are serialized using `dispatch.lock` files managed via `platform.session_lease` [src/autoswarm/engine.py:79-87], [src/autoswarm/runner.py:21].

Sources:
- `src/autoswarm/engine.py`
- `src/autoswarm/runner.py`
- `src/autoswarm/platform.py`
- `tests/test_runtime.py`

---

# Page: Records and State Storage

# Records and State Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/autoswarm/records.py](src/autoswarm/records.py)
- [tests/test_records.py](tests/test_records.py)
- [tests/test_runtime.py](tests/test_runtime.py)

</details>



The records and state storage subsystem provides lightweight, file-backed persistence for AutoSwarm orchestrations. It manages configuration persistence, call metadata directories, and robust cross-platform atomic writes, ensuring that concurrent readers and writers never observe partial writes or file corruption, even under Windows file-locking constraints.

---

## State Home Layout and Path Resolution (`AUTOSWARM_HOME`)

AutoSwarm resolves its root storage directory using the `data_home()` function `[src/autoswarm/records.py:26-36]`. The path is determined by checking the following rules in order:
1. An explicitly provided `value` argument or the `AUTOSWARM_HOME` environment variable `[src/autoswarm/records.py:27-28]`.
2. On Windows: `LOCALAPPDATA` or `AppData/Local/autoswarm` `[src/autoswarm/records.py:29-30]`.
3. On macOS: `~/Library/Application Support/autoswarm` `[src/autoswarm/records.py:31-32]`.
4. On Linux/Other: `XDG_STATE_HOME` or `~/.local/state/autoswarm` `[src/autoswarm/records.py:33-35]`.

### Diagram: State Directory Layout to Code Mapping

```mermaid
graph TD
    UserEnvironment["Natural Language Space: User Environment"] -->|AUTOSWARM_HOME| DataHome["Code Space: data_home()"]
    DataHome -->|Global Config| ConfigFile["Code Space: config.json"]
    DataHome -->|Call Directories| CallsDir["Code Space: calls/call_*"]
    CallsDir -->|Task Definition| TaskJson["Code Space: task.json"]
    CallsDir -->|Execution Handle| HandleJson["Code Space: handle.json"]
    CallsDir -->|Final Result| ResultJson["Code Space: result.json"]

    subgraph "Natural Language Space"
        UserEnvironment
    end

    subgraph "Code Entity Space [src/autoswarm/records.py]"
        DataHome
        ConfigFile
        CallsDir
        TaskJson
        HandleJson
        ResultJson
    end
```

Sources: `src/autoswarm/records.py:26-36`

---

## The `Records` Class and Per-Call Directories

The `Records` class encapsulates directory structures under `AUTOSWARM_HOME` `[src/autoswarm/records.py:147-175]`. Each orchestrated interaction gets an isolated per-call directory formatted as `call_<hex>` `[src/autoswarm/records.py:151-154]`.

Key methods on `Records`:
- `__init__(home)`: Initializes the root storage handle `[src/autoswarm/records.py:148-149]`.
- `call(call_id)`: Validates `call_id` against the strict regex pattern `call_[a-f0-9]+` and returns the `Path` to the call directory `[src/autoswarm/records.py:151-155]`.
- `require(call_id)`: Resolves a call directory and reads its `task.json`, raising a `SwarmError` if missing `[src/autoswarm/records.py:156-161]`.
- `config()`: Loads global settings from `config.json` `[src/autoswarm/records.py:163-164]`.
- `calls(parent, skip_unreadable)`: Iterates through all valid call records, optionally filtering by parent or gracefully skipping unreadable paths in constrained security contexts `[src/autoswarm/records.py:166-175]`.

### Diagram: Record Management and Access API

```mermaid
graph TD
    Caller["Natural Language Space: Orchestrator / Engine"] -->|Query Call ID| RecordsCall["Code Space: Records.call()"]
    RecordsCall -->|Validate Regex| RegexCheck["Code Space: re.fullmatch()"]
    Caller -->|Require Task| RecordsRequire["Code Space: Records.require()"]
    RecordsRequire -->|Read Task File| ReadJson["Code Space: read_json()"]
    Caller -->|List Calls| RecordsCalls["Code Space: Records.calls()"]

    subgraph "Natural Language Space"
        Caller
    end

    subgraph "Code Entity Space [src/autoswarm/records.py]"
        RecordsCall
        RegexCheck
        RecordsRequire
        ReadJson
        RecordsCalls
    end
```

Sources: `src/autoswarm/records.py:147-175`

---

## Atomic File Persistence and Cross-Platform `os.replace`

To avoid race conditions where a reader reads a partially written JSON file, AutoSwarm implements an atomic write strategy using temporary files `[src/autoswarm/records.py:38-60]`. 

1. `write_json(path, value)` creates a temporary file in the destination's parent directory using `tempfile.mkstemp` `[src/autoswarm/records.py:39-40]`.
2. JSON content is written, flushed, and synchronized to disk via `os.fsync` `[src/autoswarm/records.py:41-46]`.
3. The temporary file is atomically renamed to the target path using `_replace_record()` `[src/autoswarm/records.py:47-50]`.
4. On Windows, where standard `os.replace` fails if a reader or antivirus holds a file open (sharing violations `winerror 32` or `33`), `_replace_record` utilizes `SetFileInformationByHandle` with `FILE_RENAME_FLAG_POSIX_SEMANTICS` and `FILE_RENAME_FLAG_REPLACE_IF_EXISTS` via `ctypes` `[src/autoswarm/records.py:76-108]`.
5. Readers use `_open_record()` which opens files with full read/write/delete sharing (`FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE`) on Windows to ensure active snapshots remain readable during atomic replacements `[src/autoswarm/records.py:110-132]`.

Sources: `src/autoswarm/records.py:38-145`, `tests/test_records.py:12-121`

---

## Error Handling via `SwarmError`

AutoSwarm defines a custom exception class, `SwarmError`, to categorize operational failures in state management and execution `[src/autoswarm/records.py:16-20]`. 

```python
class SwarmError(Exception):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
```

Common error codes thrown by the records and engine subsystem include:
- `invalid_call_id`: Raised when an malformed call identifier is passed to `Records.call()` `[src/autoswarm/records.py:152-153]`.
- `call_not_found`: Raised when `Records.require()` cannot locate a `task.json` for a given call ID `[src/autoswarm/records.py:159-160]`.
- `session_busy`: Raised during dispatch bookkeeping contention when parallel runners contend for workspace locks `[tests/test_runtime.py:112-128]`.

Sources: `src/autoswarm/records.py:16-20`, `tests/test_runtime.py:112-128`, `tests/test_records.py:12-31`

---

# Page: Platform Primitives and Process Control

# Platform Primitives and Process Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/check.py](scripts/check.py)
- [src/autoswarm/_winprocess.py](src/autoswarm/_winprocess.py)
- [src/autoswarm/nanobot.py](src/autoswarm/nanobot.py)
- [src/autoswarm/platform.py](src/autoswarm/platform.py)
- [tests/autoswarm_test_support.py](tests/autoswarm_test_support.py)
- [tests/test_platform.py](tests/test_platform.py)
- [tests/test_selection.py](tests/test_selection.py)

</details>



This page documents the operating-system mechanics implemented in `src/autoswarm/platform.py` [src/autoswarm/platform.py:1-162]() and `src/autoswarm/_winprocess.py` [src/autoswarm/_winprocess.py:1-135](). These modules provide cross-platform primitives for file locking, process lifecycle control, detached execution, process tree management, and PID-reuse protection without embedding task deadlines or resource quotas.

---

## 1. File Locking and Session Leases (`session_lease`)

AutoSwarm coordinates concurrent access to state files and session locks using filesystem-backed locks. The core primitive is `session_lease()`, which establishes an advisory OS-level lock on a file path that automatically releases when the owning process exits.

### Implementation Details

On POSIX systems, `session_lease` utilizes `fcntl.flock()`. On Windows (`os.name == "nt"`), it uses `msvcrt.locking()` [src/autoswarm/platform.py:146-155](). 

- **POSIX (`fcntl.flock`)**: Opens or creates the file specified by `path`, applies an exclusive advisory lock, and ensures that the lock is bound to the file descriptor lifecycle.
- **Windows (`msvcrt.locking`)**: Seeks to the end of the file, writes a null byte if empty, locks a single byte using `LK_NBLCK`, ensuring mutual exclusion [src/autoswarm/platform.py:146-153]().

```mermaid
graph TD
    A["Caller Request"] --> B["session_lease(path: Path)"_autoswarm_platform]
    B --> C{"os.name == nt?"_os_check}
    C -- "Yes" --> D["msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)"_windows_lock]
    C -- "No" --> E["fcntl.flock(stream.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)"_posix_lock]
    D --> F["Active OS File Lease Active"_lease_active]
    E --> F
    
    Sources: "src/autoswarm/platform.py:141-155"
```
Sources: `src/autoswarm/platform.py:141-155`

---

## 2. Process Lifecycle and Detached Execution

To support background runners and independent agent communication channels that outlive the CLI command that spawned them, AutoSwarm implements detached process management.

### Detached Options and Job Breakaway

- `detached_options()`: Returns appropriate process creation flags. On Windows, it sets `subprocess.CREATE_NEW_PROCESS_GROUP` and `subprocess.CREATE_NO_WINDOW`. On POSIX, it uses `start_new_session=True` [src/autoswarm/platform.py:15-19]().
- `start_detached(argv, **options)`: Handles Windows job object constraints. Some host agents execute shell commands inside a Windows job object that terminates all child processes when the command returns. `start_detached` attempts to pass `subprocess.CREATE_BREAKAWAY_FROM_JOB`. If access is denied (`ERROR_ACCESS_DENIED`, winerror 5), it falls back to standard creation flags [src/autoswarm/platform.py:33-51]().

```mermaid
graph TD
    A["start_detached(argv)"_autoswarm_platform] --> B{"os.name == 'nt'?"_windows_check}
    B -- "Yes" --> C["subprocess.Popen(..., creationflags = CREATE_BREAKAWAY_FROM_JOB)"_breakaway]
    C -- "WinError 5 (Access Denied)" --> D["Fallback: Standard Popen Flags"_fallback_popen]
    B -- "No" --> E["subprocess.Popen(..., start_new_session=True)"_posix_detached]
    
    Sources: "src/autoswarm/platform.py:33-51"
```
Sources: `src/autoswarm/platform.py:33-51`

---

## 3. PID-Reuse Protection and Identity Tracking

Operating systems recycle Process IDs (PIDs). A stale handle pointing to a PID could accidentally target an unrelated newly spawned process. AutoSwarm prevents false liveness detection using process identity verification.

### Identity Extraction (`identity`)

The `identity(pid: int)` function retrieves a unique process signature corresponding to its start time or state [src/autoswarm/platform.py:78-112]():
- **Linux**: Parses `/proc/{pid}/stat`, extracting the process state and start time field (field 22) [src/autoswarm/platform.py:80-84]().
- **Windows**: Uses `ctypes` to invoke `OpenProcess` and `GetProcessTimes`, returning the high/low creation timestamp filetime combined into a string [src/autoswarm/platform.py:85-107]().
- **macOS/Other POSIX**: Executes `ps -p {pid} -o lstart= -o stat=` to extract the launch timestamp [src/autoswarm/platform.py:108-109]().

### Liveness Checking (`running`)

`running(handle: dict)` combines shared OS lease checks with PID identity verification to ascertain if a runner is genuinely active [src/autoswarm/platform.py:114-127]().

```mermaid
graph TD
    A["running(handle: dict)"_autoswarm_platform] --> B{"handle has runner_lock?"_check_lock}
    B -- "Yes" --> C["Attempt session_lease() probe"_probe_lease]
    C -- "Locked / Busy" --> D["Return True (Process Active)"_return_true]
    C -- "Acquired Successfully" --> E["Check process identity"_check_identity]
    B -- "No" --> E
    E --> F{"identity(pid) == handle['identity']?"_match_identity}
    F -- "Yes" --> D
    F -- "No" --> G["Return False (Process Dead or Reused)"_return_false]

    Sources: "src/autoswarm/platform.py:114-127"
```
Sources: `src/autoswarm/platform.py:114-127`

---

## 4. Windows Process Tree Management (`_winprocess.py`)

On Windows, `stop_child()` delegates to `autoswarm._winprocess.stop_tree()` to terminate an entire process subtree recursively without invoking external utilities like `taskkill` [src/autoswarm/platform.py:130-133](), [src/autoswarm/_winprocess.py:1-135]().

### Toolhelp32 Snapshot Enumeration

The module relies on the Windows Toolhelp API via `ctypes` (`_api()`), defining the `ProcessEntry` structure and resolving functions such as `CreateToolhelp32Snapshot`, `Process32FirstW`, and `Process32NextW` [src/autoswarm/_winprocess.py:8-34]().

`_snapshot()` records a precise system timestamp using `GetSystemTimePreciseAsFileTime` and takes a snapshot of all active processes (`TH32CS_SNAPPROCESS`, `0x2`) [src/autoswarm/_winprocess.py:49-69]().

```mermaid
graph TD
    A["stop_tree(process)"_winprocess] --> B["Open root process handle and query creation time"_root_handle]
    B --> C["_snapshot(kernel, entry_type)"_snapshot_call]
    C --> D["Iterate pending process rows"_iterate_rows]
    D --> E{"Parent in owned set?"_parent_check}
    E -- "Yes" --> F["OpenProcess with terminate/query/synchronize rights"_open_child]
    F --> G{"born > cutoff or reused PID?"_born_check}
    G -- "Deferred / Invalid" --> H["Skip or defer"_skip]
    G -- "Valid Child" --> I["Add to owned dictionary"_add_owned]
    I --> J["Terminate parents first, then children"_terminate_sequence]
    J --> K["WaitForSingleObject synchronization"_wait_sync]

    Sources: "src/autoswarm/_winprocess.py:71-136"
```
Sources: `src/autoswarm/_winprocess.py:71-136`

---

# Page: Provider Integration Layer

# Provider Integration Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/autoswarm/native.py](src/autoswarm/native.py)
- [src/autoswarm/providers.py](src/autoswarm/providers.py)
- [src/autoswarm/setup.py](src/autoswarm/setup.py)
- [tests/fixtures/provider.py](tests/fixtures/provider.py)

</details>



The **Provider Integration Layer** is responsible for interfacing AutoSwarm with diverse external AI coding agents (such as Claude Code, Codex, Cursor, OpenCode, and others). It handles agent binary discovery, canonical name resolution, native transport configuration, protocol adapters (such as JSON-RPC, ACP, and HTTP APIs), capability selection, and skill installation. 

As a parent page, this document provides a high-level overview of the provider integration architecture. For deep technical details, consult the following child pages:
- [Provider Discovery and Setup](#3.1)
- [Native Transports and ACP](#3.2)
- [Nanobot Bridge](#3.3)
- [Model and Capability Selection](#3.4)

---

## 3.1. Provider Discovery and Setup

AutoSwarm resolves agent product names through canonical mappings and alias translations defined in `src/autoswarm/providers.py`. When an agent is invoked, `command_for()` checks the system `PATH` and official installation locations (such as `~/.local/bin` or platform-specific AppData folders) to locate executable binaries [src/autoswarm/providers.py:30-69]().

Skill and plugin installation is managed by `src/autoswarm/setup.py`, which packages relocatable skills, writes launcher scripts, and configures host-specific integrations (such as Claude Code hook bindings or OpenCode JS plugin assets) [src/autoswarm/setup.py:1-73](). Probe checks via `skills.py` and `doctor.py` verify that agents are correctly registered and responsive.

For details, see [Provider Discovery and Setup](#3.1).

```mermaid
graph TD
    A["CLI Command"] --> B["autoswarm.providers:canonical"]
    B --> C["autoswarm.providers:command_for"]
    C --> D["autoswarm.setup:install"]
    D --> E["Skill and Plugin Assets"]
```
Sources: `src/autoswarm/providers.py:30-69`, `src/autoswarm/setup.py:1-74`

---

## 3.2. Native Transports and ACP

The `Native` class in `src/autoswarm/native.py` manages bidirectional communication with agents, supporting JSON-RPC bridges, Agent Client Protocol (ACP) clients for agents like Kimi, Hermes, Dsh, and Grok, as well as specialized adapters for Muse and OpenCode [src/autoswarm/native.py:33-64](). Host bindings are coordinated through `wire.py` and `hosts.py`, handling process lifecycle, pipes, and asynchronous control messages.

For details, see [Native Transports and ACP](#3.2).

```mermaid
graph TD
    A["src/autoswarm/native.py:Native"] --> B["src/autoswarm/acp.py:ACP"]
    A --> C["src/autoswarm/muse.py:Muse"]
    A --> D["src/autoswarm/wire.py:WireBridge"]
    D --> E["src/autoswarm/hosts.py:HostBinding"]
```
Sources: `src/autoswarm/native.py:33-64`

---

## 3.3. Nanobot Bridge

The Nanobot integration bridges Python execution environments with agent processes. Handled via `nanobot.py` and `nanobot_bridge.py`, it resolves Python interpreter paths, manages shebang and Windows stub handling, constructs bridge command arguments, and provides SDK fixtures for seamless communication [tests/fixtures/provider.py:1-156]().

For details, see [Nanobot Bridge](#3.3).

```mermaid
graph TD
    A["autoswarm.nanobot"] --> B["autoswarm.nanobot_bridge"]
    B --> C["Interpreter Resolution & Windows Stubs"]
    C --> D["SDK Fixture Execution"]
```
Sources: `tests/fixtures/provider.py:1-156`

---

## 3.4. Model and Capability Selection

Model selection and capability discovery are handled by `models.py` and `selection.py`. Agents self-report their supported models, variants, and capabilities, allowing AutoSwarm to validate user choices, configure effort options, and pass appropriate flags during provider invocation [src/autoswarm/providers.py:108-144]().

For details, see [Model and Capability Selection](#3.4).

```mermaid
graph TD
    A["autoswarm.models"] --> B["autoswarm.selection"]
    B --> C["Model & Effort Resolution"]
    C --> D["autoswarm.providers:invocation"]
```
Sources: `src/autoswarm/providers.py:108-144`

---

# Page: Provider Discovery and Setup

# Provider Discovery and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/live_smoke.py](scripts/live_smoke.py)
- [src/autoswarm/doctor.py](src/autoswarm/doctor.py)
- [src/autoswarm/providers.py](src/autoswarm/providers.py)
- [src/autoswarm/setup.py](src/autoswarm/setup.py)
- [src/autoswarm/skills.py](src/autoswarm/skills.py)
- [tests/fixtures/provider.py](tests/fixtures/provider.py)
- [tests/test_skills.py](tests/test_skills.py)

</details>



## Purpose and Scope
This page details the provider integration subsystem of AutoSwarm, which handles agent discovery, normalization of aliases to canonical binaries, dynamic path resolution, skill/plugin installation, and live capability probing. It covers the core logic implemented in `src/autoswarm/providers.py`, `src/autoswarm/setup.py`, `src/autoswarm/skills.py`, and `src/autoswarm/doctor.py`.

---

## 1. Provider Canonicalization and Resolution (`providers.py`)

AutoSwarm interacts with a wide variety of underlying AI coding agents. To unify heterogeneous naming conventions, `src/autoswarm/providers.py` maps user-supplied strings and legacy aliases to strict canonical provider identifiers.

The mapping is defined via `ALIASES` and `BINARIES` dictionaries:
- `ALIASES`: Maps variations like `"claude"`, `"claude_code"`, `"cursor-agent"`, or `"kimi-cli"` to their canonical identifiers (`"claude-code"`, `"cursor"`, `"kimi"`) [src/autoswarm/providers.py:14-20]().
- `BINARIES`: Maps canonical names to their default command-line executable names (`"claude-code"` $\rightarrow$ `"claude"`, `"cursor"` $\rightarrow$ `"cursor-agent"`, etc.) [src/autoswarm/providers.py:21-25]().
- `ACP_PROVIDERS` and `OWNED_SERVERS`: Sets identifying agents that implement the Agent Client Protocol (ACP) or require lifecycle-managed local servers [src/autoswarm/providers.py:26-27]().

The `canonical(name: str)` function resolves any alias or raises a `SwarmError("unknown_provider")` if the provider is unrecognized [src/autoswarm/providers.py:30-34](). When binaries are not immediately present on `PATH`, `installed(binary: str)` inspects standard platform-specific installation directories (e.g., `~/.local/bin`, `%APPDATA%\npm`, Hermes/Grok/Muse home directories) [src/autoswarm/providers.py:37-56]().

`command_for(name: str, config: dict)` constructs the execution array by merging user configuration overrides, resolving executables via `shutil.which` or `installed()`, and returning the validated `argv` list [src/autoswarm/providers.py:59-69]().

```mermaid
graph TD
    UserString["User-Supplied Provider String"] --> Canonical{"providers.canonical()"}
    Canonical --> AliasesLookup["ALIASES Map src/autoswarm/providers.py:14-20"]
    AliasesLookup --> CanonicalName["Canonical Name src/autoswarm/providers.py:30-34"]
    CanonicalName --> BinariesMap["BINARIES Map src/autoswarm/providers.py:21-25"]
    BinariesMap --> WhichCheck["shutil.which()"]
    WhichCheck -->|Found| ReturnArgv["command_for() Result src/autoswarm/providers.py:59-69"]
    WhichCheck -->|Missing| InstalledCheck["providers.installed() src/autoswarm/providers.py:37-56"]
    InstalledCheck --> ReturnArgv
```
Sources: `src/autoswarm/providers.py:14-69`

---

## 2. Invocation Construction and Environment Adaptation

Once a provider is discovered, `invocation(task: dict, config: dict)` builds the precise command-line arguments and configuration mappings required to execute a turn [src/autoswarm/providers.py:108](). 

It performs validation on model and effort parameters [src/autoswarm/providers.py:110-112](), merges extra arguments from both global configuration (`config.providers[name].args`) and task-level overrides (`task.provider_args`) [src/autoswarm/providers.py:115-118](), and parses provider-specific flag mappings (e.g., Codex `--sandbox`, Claude-code/Copilot `--effort`) [src/autoswarm/providers.py:122-127]().

For OpenCode, AutoSwarm injects specialized environment adjustments via `opencode_environment()` to ensure local loopback addresses bypass system proxies (`HTTP_PROXY`, `HTTPS_PROXY`), preventing internal connection failures during session initialization [src/autoswarm/providers.py:75-88](). Furthermore, `opencode_transport()` decides whether to use HTTP or ACP based on the detected OpenCode binary version [src/autoswarm/providers.py:91-105]().

Sources: `src/autoswarm/providers.py:75-144`

---

## 3. Skill Installation and Host Integration (`setup.py` & `skills.py`)

AutoSwarm distributes capabilities to host agents via relocatable "Skills" placed in agent-specific configuration directories. 

### Installation Workflow (`src/autoswarm/setup.py`)
The `install()` function performs the following setup sequence [src/autoswarm/setup.py:14-73]():
1. Resolves the target skill directory using `skills.destination(host)` [src/autoswarm/setup.py:15-22]() or nanobot-specific workspace paths [src/autoswarm/setup.py:18-20]().
2. Copies AutoSwarm core assets into `scripts/runtime/autoswarm` within the destination directory [src/autoswarm/setup.py:23-33]().
3. Writes a relocatable launcher script at `scripts/launch.py` that configures `AUTOSWARM_HOME` and invokes `autoswarm.cli.main()` [src/autoswarm/setup.py:36]().
4. Populates `SKILL.md` using `assets/skill-template.md` appended with the serialized launcher `argv` JSON array [src/autoswarm/setup.py:38-40]().
5. Configures host-specific hooks:
   - **Claude Code**: Modifies `~/.claude/settings.json` to register `SessionStart`, `PostToolUse` (with `asyncRewake`), and `Stop` hooks executing the launcher [src/autoswarm/setup.py:42-60]().
   - **OpenCode**: Installs an `autoswarm.js` plugin under `XDG_CONFIG_HOME/opencode/plugins` [src/autoswarm/setup.py:61-66]().
   - **Codex / Others**: Binds environment expectations (`CODEX_THREAD_ID`) or defaults to `wait` return modes [src/autoswarm/setup.py:67-70]().

### Probing and Refreshing (`src/autoswarm/skills.py`)
`src/autoswarm/skills.py` manages read-only discovery of installed skills across all supported hosts (`HOSTS`) [src/autoswarm/skills.py:13]():
- `roots(host, config)` identifies search paths including shared folders (`~/.agents/skills`) and host-specific skill folders [src/autoswarm/skills.py:26-53]().
- `host_status(host, verify, config)` verifies the presence of `SKILL.md`, extracts launcher argv via regex matching (`LAUNCHER`), and optionally executes a `--version` test on the launcher to confirm operational status [src/autoswarm/skills.py:70-96]().
- `outdated(skill)` and `refresh(records, host)` compare internal package versions and file hashes to update old skill installations without destroying user-configured launcher parameters [src/autoswarm/skills.py:111-145]().

```mermaid
graph TD
    InstallCall["setup.install(records, host) src/autoswarm/setup.py:14"] --> ResolveDest["skills.destination(host) src/autoswarm/setup.py:22"]
    ResolveDest --> CopyRuntime["Copy Runtime Assets src/autoswarm/setup.py:33"]
    CopyRuntime --> WriteLauncher["Write scripts/launch.py src/autoswarm/setup.py:36"]
    WriteLauncher --> WriteSkillMd["Write SKILL.md with Serialized Argv src/autoswarm/setup.py:40"]
    WriteSkillMd --> HostHooks{"Host Type?"}
    HostHooks -->|claude-code| PatchClaude["Update ~/.claude/settings.json Hooks src/autoswarm/setup.py:42-60"]
    HostHooks -->|opencode| PatchOpenCode["Write autoswarm.js Plugin src/autoswarm/setup.py:61-66"]
    HostHooks -->|codex/others| BindNotes["Configure Session/Wait Bindings src/autoswarm/setup.py:67-70"]
```
Sources: `src/autoswarm/setup.py:1-74`, `src/autoswarm/skills.py:1-145`

---

## 4. Verification and Live Diagnostics (`doctor.py`)

To ensure that a provider is fully functional and capable of round-trip communication, `src/autoswarm/doctor.py` provides the `probe()` diagnostic function [src/autoswarm/doctor.py:10]().

The probe executes a rigorous multi-turn verification flow:
1. Generates a unique check token (`AUTOSWARM_CHECK_<uuid>`) [src/autoswarm/doctor.py:11]().
2. Initiates an initial engine call using `engine.start_call()` instructing the agent to memorize the token without calling tools [src/autoswarm/doctor.py:14]().
3. Blocks on `engine.wait()` until the call completes, verifying that the output contains the check token [src/autoswarm/doctor.py:16-18]().
4. Resumes the session using `engine.resume()` asking the agent to recall the exact phrase, testing session continuity and state preservation [src/autoswarm/doctor.py:20-22]().
5. Asserts that the resumed outcome succeeds, the token matches, and the `native_session_id` remains identical to the initial call [src/autoswarm/doctor.py:24]().

```mermaid
sequenceDiagram
    participant CLI as autoswarm doctor
    participant Doctor as autoswarm.doctor.probe()
    participant Engine as autoswarm.engine
    participant Provider as Target Agent Process

    CLI->>Doctor: probe(records, provider, workspace)
    Doctor->>Engine: start_call(records, provider, "Remember token...", workspace, return_mode="wait")
    Engine->>Provider: Spawn & Execute Turn 1
    Provider--Returned-->Engine: Outcome completed (Token Stored)
    Engine--Returned-->Doctor: Initial Result (native_session_id)
    Doctor->>Engine: resume(records, call_id, "What token?", inherit_parent=False)
    Engine->>Provider: Resume Session (same native_session_id)
    Provider--Returned-->Engine: Outcome completed (Token Recalled)
    Engine--Returned-->Doctor: Resumed Result
    Doctor->>CLI: Return verification status report (verified: true/false)
```
Sources: `src/autoswarm/doctor.py:1-28`

---

# Page: Native Transports and ACP

# Native Transports and ACP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/autoswarm/acp.py](src/autoswarm/acp.py)
- [src/autoswarm/assets/opencode.js](src/autoswarm/assets/opencode.js)
- [src/autoswarm/muse.py](src/autoswarm/muse.py)
- [src/autoswarm/native.py](src/autoswarm/native.py)
- [tests/test_opencode_plugin.mjs](tests/test_opencode_plugin.mjs)
- [tests/test_opencode_transport.py](tests/test_opencode_transport.py)

</details>



The purpose and scope of this section cover the low-level transport mechanisms, JSON-RPC wire bridges, the Agent Client Protocol (ACP) clients for agents like Kimi, Hermes, DSH, and Grok (`acp.py`), the Muse Session Protocol adapter (`muse.py`), the OpenCode JavaScript plugin asset (`opencode.js`), and underlying platform-specific host bindings (`wire.py` and `hosts.py`). These components decouple AutoSwarm's execution engine from the specific execution runtimes of external AI agents, handling standard input/output streams, asynchronous JSON-RPC framing, capability handshakes, permissions, and session resume logic.

Sources: `[src/autoswarm/native.py:1-64]`, `[src/autoswarm/acp.py:1-33]`, `[src/autoswarm/muse.py:1-26]`, `[src/autoswarm/assets/opencode.js:1-113]`

---

## 1. Native Transport Bridges (`native.py`)

The `Native` class manages subprocess communication using line-delimited JSON or JSON-RPC 2.0 payloads over standard input/output pipes. It maintains synchronization barriers, manages pending requests, handles broker interactions for child permissions, and implements grace periods for Claude-style follow-up turns (`src/autoswarm/native.py:33-64`).

```mermaid
graph TD
    sub5["NaturalLanguageSpace"]
    sub6["CodeEntitySpace"]
    sub5_label["High-Level Agent Run"] --> sub6_label["Native Class"]
    
    sub6_label --> NativeClass["Native(autoswarm.native.Native)"]
    NativeClass --> OutputData["Output(autoswarm.native.Output)"]
    NativeClass --> BrokerInst["Broker(autoswarm.approvals.Broker)"]
    NativeClass --> AdapterDispatcher{Adapter Selection}
    AdapterDispatcher -->|ACP Providers| ACPClient["ACP(autoswarm.acp.ACP)"]
    AdapterDispatcher -->|Muse| MuseClient["Muse(autoswarm.muse.Muse)"]
```
*Figure 1: Conceptual bridge from high-level agent runs to `Native` class instances and protocol-specific adapters.*

Sources: `[src/autoswarm/native.py:21-64]`

The `Output` dataclass captures execution state fields such as `session_id`, `content`, `error`, `error_code`, `terminal`, `permission_denials`, `finish_reason`, and `cancelled` (`[src/autoswarm/native.py:21-31]`). 

Key transaction methods on `Native`:
* `send(value)`: Injects `"jsonrpc": "2.0"` prefixes if an adapter is active, checks for pending replies via the broker, and writes serialized JSON to `process.stdin` (`[src/autoswarm/native.py:70-77]`).
* `end_input()`: Closes standard input gracefully, handling platform-specific error codes like `EINVAL` on Windows vs `BrokenPipeError` on POSIX systems (`[src/autoswarm/native.py:78-88]`).
* `request(method, params, callback, on_error)`: Allocates sequence numbers (`sequence`), registers pending callbacks, and dispatches JSON-RPC requests (`[src/autoswarm/native.py:89-97]`).
* `command(method, params)`: Synchronously awaits a native ACK on a background worker thread while keeping the reader free (`[src/autoswarm/native.py:99-118]`).

Sources: `[src/autoswarm/native.py:21-31]`, `[src/autoswarm/native.py:70-118]`

---

## 2. Agent Client Protocol Client (`acp.py`)

The `ACP` class provides a unified client implementation for agents utilizing the Agent Client Protocol (`[src/autoswarm/acp.py:14-30]`). It drives the initialization handshake, capability negotiation, session creation or resumption, and tool call permission tracking.

```mermaid
graph TD
    sub7["NaturalLanguageSpace"]
    sub8["CodeEntitySpace"]
    sub7_label["ACP Protocol Handshake"] --> sub8_label["ACP.start()"]
    
    sub8_label --> Start["ACP.start(autoswarm.acp.ACP)"]
    Start --> Init["initialize Request"]
    Init --> Initialized["ACP.initialized()"]
    Initialized --> SessionMethod{Session Method}
    SessionMethod -->|New| NewSession["session/new"]
    SessionMethod -->|Load| LoadSession["session/load"]
    SessionMethod -->|Resume| ResumeSession["session/resume"]
    NewSession --> Started["ACP.started()"]
    LoadSession --> Started
    ResumeSession --> Started
    Started --> Configured["ACP.configured()"]
```
*Figure 2: ACP lifecycle mapping from initialization to execution phase.*

Platform-specific adaptations include Windows keepalive threads for agents like Hermes, where standard input reading blocks unless periodic dummy frames are injected (`[src/autoswarm/acp.py:8-12]`, `[src/autoswarm/acp.py:62-74]`).

Methods in `ACP`:
* `start()`: Initializes capabilities (`fs`, `terminal`, `elicitation`) and sends the `initialize` JSON-RPC method (`[src/autoswarm/acp.py:31-39]`).
* `remember_tool(update)`: Caches tool call fields (`title`, `kind`, `rawInput`, `locations`, `content`) up to 500 records to provide context for downstream permission requests (`[src/autoswarm/acp.py:40-50]`).
* `described(params)`: Merges sparse permission request parameters with cached tool call metadata (`[src/autoswarm/acp.py:51-61]`).
* `initialized(result)`: Validates protocol version (`== 1`), extracts agent capabilities, and determines whether to invoke `session/new`, `session/load`, or `session/resume` (`[src/autoswarm/acp.py:75-93]`).

Sources: `[src/autoswarm/acp.py:1-115]`

---

## 3. Muse Protocol Adapter (`muse.py`)

The `Muse` class implements the Muse Session Protocol (MSP), interfacing with durable host sessions and handling command idempotency keys via UUIDv7 generation (`[src/autoswarm/muse.py:9-15]`, `[src/autoswarm/muse.py:17-22]`).

```table
| Method / Function | Purpose | Key Parameters / Actions |
|-------------------|---------|--------------------------|
| `command_id()` | Generates a UUIDv7 idempotency key | Time-based nanoseconds + UUIDv4 entropy (`[src/autoswarm/muse.py:9-15]`) |
| `Muse.start()` | Initiates MSP handshake | Sends `initialize` request with client info & capabilities (`[src/autoswarm/muse.py:23-26]`) |
| `Muse.approval()` | Manages tool execution approvals | Maps approval IDs, parses choices, delegates to broker (`[src/autoswarm/muse.py:69-96]`) |
| `Muse.user_input()` | Handles prompt/elicitation flows | Dispatches `userInput/engaged` and answers through `autoswarm.broker` (`[src/autoswarm/muse.py:97-114]`) |
```

Sources: `[src/autoswarm/muse.py:9-114]`

---

## 4. OpenCode Plugin Integration (`opencode.js`)

The OpenCode plugin (`[src/autoswarm/assets/opencode.js:1-113]`) exposes AutoSwarm capabilities to OpenCode sessions via JavaScript/TypeScript asset modules. It spawns the AutoSwarm CLI runtime, monitors call status asynchronously, and pushes background event notifications back to the parent session.

```mermaid
graph TD
    sub9["NaturalLanguageSpace"]
    sub10["CodeEntitySpace"]
    sub9_label["OpenCode Session Idle"] --> sub10_label["AutoSwarm Plugin Event"]
    
    sub10_label --> EventHook["AutoSwarm.event()"]
    EventHook --> CheckIdle["session.idle event"]
    CheckIdle --> FlushFunc["flush(sessionID)"]
    FlushFunc --> Invocation["invoke(['wait', ...])"]
    Invocation --> PromptClient["client.session.prompt()"]
    PromptClient --> Receipt["_receipt command execution"]
```
*Figure 3: Data flow for background event flushing inside the OpenCode host integration.*

Key routines in `opencode.js`:
* `invoke(args, parent)`: Spawns the AutoSwarm binary with CLI arguments, passing parent context via `AUTOSWARM_PARENT` environment variables (`[src/autoswarm/assets/opencode.js:16-29]`).
* `flush(sessionID)`: Aggregates pending asynchronous events and prompts the parent OpenCode session with summarized outcomes (`[src/autoswarm/assets/opencode.js:31-62]`).
* `watch(callID, sessionID)`: Polls call events using `autoswarm wait --peek --unseen` and orchestrates background stream flushing (`[src/autoswarm/assets/opencode.js:64-80]`).
* `recover()`: Restores watchers on session reload using workspace directory bindings (`[src/autoswarm/assets/opencode.js:81-91]`).

Sources: `[src/autoswarm/assets/opencode.js:1-113]`

---

## 5. Host Bindings and Environment Controls

AutoSwarm resolves host bindings through provider configuration helpers and environment sanitization functions. For instance, `opencode_environment()` adjusts proxy settings (`HTTPS_PROXY`, `NO_PROXY`) to guarantee that local server communication bypasses upstream corporate proxies when interacting with ACP endpoints (`[tests/test_opencode_transport.py:46-54]`).

Sources: `[tests/test_opencode_transport.py:46-54]`

---

# Page: Nanobot Bridge

# Nanobot Bridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/autoswarm/nanobot.py](src/autoswarm/nanobot.py)
- [src/autoswarm/nanobot_bridge.py](src/autoswarm/nanobot_bridge.py)
- [src/autoswarm/platform.py](src/autoswarm/platform.py)
- [tests/fixtures/nanobot_sdk/nanobot/__init__.py](tests/fixtures/nanobot_sdk/nanobot/__init__.py)
- [tests/test_platform.py](tests/test_platform.py)
- [tests/test_selection.py](tests/test_selection.py)

</details>



This page details the implementation of the Nanobot integration layer within AutoSwarm, handled via `src/autoswarm/nanobot.py` and `src/autoswarm/nanobot_bridge.py`. It covers Python interpreter resolution, shebang/Windows executable stub parsing, bridge command construction, and the local Agent Client Protocol (ACP) wire shim interacting with the native Nanobot SDK.

---

## 1. Python Interpreter Resolution and Launcher Handling

AutoSwarm interacts with Nanobot by invoking its installed Python runtime rather than bundling a separate environment. Because Nanobot can be installed via `pip`, `uv`, or `pipx` (each utilizing different entry-point script wrappers or executable stubs), AutoSwarm inspects the target CLI launcher to discover the correct backing Python interpreter.

The resolution logic resides in `src/autoswarm/nanobot.py` [src/autoswarm/nanobot.py:1-82]():
- `_shebang(line)` [src/autoswarm/nanobot.py:13-30](): Parses interpreter shebang lines, handling `env -S` constructions and cross-platform path quoting.
- `_launcher_python(cli)` [src/autoswarm/nanobot.py:33-50](): Scans Windows executable stubs (e.g., generated by `pip`, `distlib`, or `uv`) for embedded shebang metadata or trailing absolute paths to `python.exe` / `pythonw.exe`.

```mermaid
graph TD
    sub5[""CLI Launcher Input""] --> sub6[""shebang/stub inspection""]
    sub6 --> sub7[""_shebang()""]
    sub6 --> sub8[""_launcher_python()""]
    sub7 --> sub9[""Resolved Python argv""]
    sub8 --> sub9
    sub9 --> sub10[""bridge_command()""]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Natural language to code entity mapping for interpreter resolution.*

Sources: `[src/autoswarm/nanobot.py:13-51]()`, `[src/autoswarm/nanobot.py:53-81]()`

---

## 2. Bridge Command Construction and Configuration

The `bridge_command(command, config)` function [src/autoswarm/nanobot.py:53-81]() coordinates command generation. It first checks if `providers.nanobot.python` is explicitly specified as an argv array within `config.json` [src/autoswarm/nanobot.py:54-61](). If unspecified, it inspects the CLI launcher file using `_shebang` or `_launcher_python` [src/autoswarm/nanobot.py:63-72](), falling back to common virtual environment layout locations [src/autoswarm/nanobot.py:74-77]().

Once the runtime interpreter is resolved, it constructs the final subprocess execution array by injecting the unbuffered flag (`-u`), the path to `nanobot_bridge.py`, and forwarding any remaining argument parameters [src/autoswarm/nanobot.py:80]():

```python
[*runtime, "-u", str(Path(__file__).with_name("nanobot_bridge.py")), *command[1:]]
```

Sources: `[src/autoswarm/nanobot.py:53-81]()`

---

## 3. Local ACP Wire Shim (`nanobot_bridge.py`)

`src/autoswarm/nanobot_bridge.py` acts as a local wire shim executed directly inside the user's installed Nanobot Python environment [src/autoswarm/nanobot_bridge.py:1-5](). It maintains strict isolation by stripping sibling AutoSwarm modules from `sys.path` [src/autoswarm/nanobot_bridge.py:10-13](), allowing Nanobot to manage its own configuration, tool registry, memory, and permissions independently.

### Key Functions and Classes

- `load_native_config(args)` [src/autoswarm/nanobot_bridge.py:24-34](): Loads the native Nanobot configuration file, resolves environment variables, and applies workspace overrides.
- `autoswarm_commands(config)` [src/autoswarm/nanobot_bridge.py:40-58](): Ensures that environment variables controlling call identity (`AUTOSWARM_CALL_ID`, `AUTOSWARM_HOME`, `PYTHONPATH`) remain permitted within Nanobot's tool execution sandbox [src/autoswarm/nanobot_bridge.py:48-52](). On Windows, it adjusts job object limitations to allow breakaway execution (`JOB_OBJECT_LIMIT_BREAKAWAY_OK`) [src/autoswarm/nanobot_bridge.py:53-58]().
- `Bridge` [src/autoswarm/nanobot_bridge.py:60-134]() Class: Manages the local JSON-RPC communication loop over standard input/output, mapping ACP session events to Nanobot streaming runner outputs (`AgentLoop`, `Nanobot`, and `Stream`).

```mermaid
graph TD
    sub11[""JSON-RPC Stream Input""] --> sub12[""Bridge.prompt()""]
    sub12 --> sub13[""Nanobot.run_streamed()""]
    sub13 --> sub14[""Stream.stream_events()""]
    sub14 --> sub15[""Bridge.update()""]
    sub15 --> sub16[""JSON-RPC Session Update Output""]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Natural language to code entity mapping for ACP wire bridge execution.*

Sources: `[src/autoswarm/nanobot_bridge.py:24-58]`, `[src/autoswarm/nanobot_bridge.py:60-134]`

---

## 4. SDK Fixture and Testing Support

To verify Nanobot integration without depending on external binary packages during testing, AutoSwarm includes an isolated mock SDK fixture located at `tests/fixtures/nanobot_sdk/nanobot/__init__.py` [tests/fixtures/nanobot_sdk/nanobot/__init__.py:1-112]().

The fixture mimics the public interface of the native Nanobot library, providing stubbed implementations of:
- `Config` and configuration loaders (`load_config`, `set_config_path`) [tests/fixtures/nanobot_sdk/nanobot/__init__.py:10-27]()
- `AgentLoop` and `Nanobot` controllers [tests/fixtures/nanobot_sdk/nanobot/__init__.py:37-41], [tests/fixtures/nanobot_sdk/nanobot/__init__.py:88-96]()
- `Sessions` persistent state storage and `Stream` asynchronous event generators (`stream_events`, `wait`) [tests/fixtures/nanobot_sdk/nanobot/__init__.py:42-87]()

Sources: `[tests/fixtures/nanobot_sdk/nanobot/__init__.py:1-112]()`

---

# Page: Model and Capability Selection

# Model and Capability Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/assets/agents/NOTICE.md](docs/assets/agents/NOTICE.md)
- [docs/assets/agents/sources.json](docs/assets/agents/sources.json)
- [src/autoswarm/assets/references/agent-capabilities.md](src/autoswarm/assets/references/agent-capabilities.md)
- [src/autoswarm/models.py](src/autoswarm/models.py)
- [src/autoswarm/selection.py](src/autoswarm/selection.py)
- [tests/test_models.py](tests/test_models.py)

</details>



This page details how AutoSwarm queries, resolves, and configures models, reasoning effort levels, and native agent capabilities. It covers self-reported model discovery implemented in `src/autoswarm/models.py`, provider-specific configuration and environment management in `src/autoswarm/selection.py`, and the capability reference documentation stored in `src/autoswarm/assets/references/agent-capabilities.md`.

---

## 1. Model Catalog Discovery (`models.py`)

AutoSwarm discovers available models and reasoning effort configurations directly from the underlying agent implementations without issuing generative model calls. Each agent product responds with its available models based on active user authentication, local configuration files, or interactive initialization messages.

### Key Classes and Functions

- `_run(argv)`: Executes a synchronous subprocess command with a strict timeout (`TIMEOUT = 40`) and discards standard input to fetch catalog help text [src/autoswarm/models.py:39-45]().
- `_Lines`: A short-lived JSON-lines conversation manager communicating with agent processes via background reading and keepalive threads [src/autoswarm/models.py:47-127](). It scrubs identity environment variables (`IDENTITY`) to prevent nesting side-effects [src/autoswarm/models.py:51]().
- `_rpc(lines, request_id, method, params, ...)`: Sends a JSON-RPC request over `_Lines`, handling pagination and translating authorization errors into `"native_auth_required"` swarm errors [src/autoswarm/models.py:129-141]().

### Agent-Specific Discovery Routines

Different agent architectures require distinct discovery strategies:
- **Codex (`_codex`)**: Starts the app-server, sends an `initialize` notification, paginates through `model/list`, and reads user configurations via `config/read` [src/autoswarm/models.py:145-158]().
- **Claude Code (`_claude` / `_claude_help`)**: Parses initialization stream-JSON events or falls back to scraping command-line `--help` output for effort tiers and aliases [src/autoswarm/models.py:86-92]() (tested in `tests/test_models.py:86-92]`).
- **Cursor (`_cursor`)**: Invokes `--list-models` to aggregate effort variants (e.g., `grok-4.7-high`) into structured model metadata [tests/test_models.py:74-85]().
- **ACP Agents**: Queries session initialization options across Copilot, CodeBuddy, Hermes, Kimi, DSH, Grok, Nanobot, and OpenCode 2 [src/autoswarm/models.py:13-15]().

```mermaid
graph TD
    A["User Request"] --> B["models.py:_run or _Lines"]
    B --> C{Agent Type}
    C -->|Codex| D["Codex App-Server (_codex)"]
    C -->|Claude Code| E["Stream-JSON Init / Help (_claude)"]
    C -->|Cursor| F["CLI --list-models (_cursor)"]
    C -->|ACP Agent| G["JSON-RPC session/new (_rpc)"]
    D --> H["Structured Model Catalog & Effort Levels"]
    E --> H
    F --> H
    G --> H

    subkey[Natural Language to Code Entity Mapping]
    style subkey fill:none,stroke:none
```
*Diagram 1: Model catalog discovery workflows mapping natural language model requests to internal Python discovery routines.*

Sources: `src/autoswarm/models.py:38-158`, `tests/test_models.py:73-117`

---

## 2. Session Selection, Parameters, and Effort Control (`selection.py`)

Once models and parameters are selected, `src/autoswarm/selection.py` handles the translation of user options into ACP (Agent Client Protocol) configuration requests, process-local environment overrides, and model parameter parsing.

### Core Selection Utilities

- `choices(options)`: A generator that recursively flattens ACP select option structures, extracting nested grouping values [src/autoswarm/selection.py:13-20]().
- `native_environment(task, env)`: A context manager that isolates user configuration modifications. For Cursor, it creates a temporary directory copying JSON configuration settings while symlinking session transcripts to keep writes process-local [src/autoswarm/selection.py:22-48]().
- `cursor_parameters(model)`: Parses bracket-notation model strings (e.g., `model[param=value]`) into clean model identifiers and parameter dictionaries [src/autoswarm/selection.py:50-62]().
- `dsh_model_value(options, requested)`: Resolves opaque JSON route strings advertised by DeepSeek Harness (`DSH`) against requested aliases [src/autoswarm/selection.py:65-82]().

### ACP Configuration Flow (`configure_acp`)

The `configure_acp` function negotiates model selection and reasoning effort dynamically during session initialization:

```mermaid
sequenceDiagram
    participant R as Runner
    participant S as selection.py:configure_acp
    participant A as Agent ACP Transport

    R->>S: configure_acp(native, result, done)
    S->>A: session/set_config_option (model)
    A-->>S: Updated configOptions
    S->>A: session/set_config_option (effort)
    A-->>S: Confirmation
    S->>R: done()
```
*Diagram 2: ACP configuration sequence enforcing model and reasoning effort choices.*

```python
# Example snippet of configure_acp logic flow for effort validation
allowed = list(choices(control.get("options")))
if allowed and selected not in allowed:
    raise SwarmError("unsupported_effort", f"{provider} does not offer {control['id']}={selected!r}")
```
*(Reference: [src/autoswarm/selection.py:124-126]())*

Sources: `src/autoswarm/selection.py:1-151`

---

## 3. Agent Capabilities and Data Scope Reference (`agent-capabilities.md`)

AutoSwarm maintains a capability reference document (`src/autoswarm/assets/references/agent-capabilities.md`) describing documented routes, data scopes, and specialty tool integration for supported agent backends. 

### Summary Matrix of Agent Capabilities

| Agent | Native Tools & Capabilities | Documented Integrations & Connectors |
| :--- | :--- | :--- |
| **kimi** | Native coding/repo tools, project instructions, skills, MCP [src/autoswarm/assets/references/agent-capabilities.md:11]() | ACP entry preservation, third-party model backends |
| **codex** | Coding, image generation/editing [src/autoswarm/assets/references/agent-capabilities.md:16]() | GitHub, Gmail, Drive, Calendar, M365, Slack, Teams |
| **claude-code** | Coding, programmatic video with Opus 5.5+ (Remotion, HyperFrames) [src/autoswarm/assets/references/agent-capabilities.md:21]() | M365, SharePoint, OneDrive, Teams, Slack plugins |
| **opencode** | General coding/execution candidate [src/autoswarm/assets/references/agent-capabilities.md:27]() | GitHub Actions workflows and comment triggers |
| **cursor** | Native image generation, REST API [src/autoswarm/assets/references/agent-capabilities.md:32]() | X search, Google Docs/Sheets/Slides, Feishu/Lark, Linear |
| **copilot** | Built-in GitHub MCP [src/autoswarm/assets/references/agent-capabilities.md:37]() | Work IQ (M365 mail, meetings, document queries) |
| **muse** | Image generation/editing, `muse voice transcribe` [src/autoswarm/assets/references/agent-capabilities.md:42]() | Blender tools, MSP host integration |
| **codebuddy** | Built-in Kling V3 model-video generation [src/autoswarm/assets/references/agent-capabilities.md:47]() | Tencent Docs, CloudBase, bound WeChat/WeCom |
| **hermes** | X search, xurl posting, GitHub skill [src/autoswarm/assets/references/agent-capabilities.md:51]() | Google Workspace, IMAP/SMTP, himalaya email skill |

Sources: `src/autoswarm/assets/references/agent-capabilities.md:1-53`

---

# Page: Coordination: Messaging, Approvals, Interactions

# Coordination: Messaging, Approvals, Interactions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [src/autoswarm/assets/references/communication.md](src/autoswarm/assets/references/communication.md)
- [tests/test_approvals.py](tests/test_approvals.py)

</details>



## Purpose and Scope
This section provides a high-level overview of the host-child coordination surfaces in AutoSwarm. AutoSwarm manages communication, security permissions, and native interactive prompts across diverse AI coding agent processes without requiring a background daemon. 

For deep technical dives, implementation details, and edge cases, refer to the child pages:
- [Messaging and Delivery](#4.1)
- [Approvals and Permissions](#4.2)
- [Native Interactions and Elicitation](#4.3)

---

## 4.1 Messaging and Delivery

AutoSwarm enables bidirectional communication between parent hosts, child agents, and registered peers. Communication rules, contacts, and communication constraints are initialized during task delegation [src/autoswarm/assets/references/communication.md:3-10](). 

Messages support ordinary queueing or urgent interruption (`--interrupt`) via `src/autoswarm/messages.py` and `src/autoswarm/hosts.py`. Ordinary messages wait for native turn boundaries, whereas urgent messages interrupt the execution stream, await cancellation, and continue the conversation context [src/autoswarm/assets/references/communication.md:24-24](). Delivery tracking is maintained via file-backed receipts (`delivery.json`), recording states such as `queued`, `submitted`, `delivered`, and `needs_attention` [src/autoswarm/assets/references/communication.md:30-30]().

For detailed mechanics on peer messaging, thread continuation, delivery receipts, and turn steering, see [Messaging and Delivery](#4.1).

Sources: `src/autoswarm/assets/references/communication.md:1-33`

---

## 4.2 Approvals and Permissions

Agent tool executions that touch sensitive operations trigger interception rules managed by `src/autoswarm/approvals.py` and `src/autoswarm/permissions.py`. When a provider requests tool execution (e.g., executing shell commands or modifying files), AutoSwarm pauses the execution, generates an approval request, and evaluates the `delegate_to_parent` policy [tests/test_approvals.py:51-57]().

Users or parent hosts can inspect pending requests via `approvals.pending()` [tests/test_approvals.py:71-71] and resolve them using `approvals.decide()` (`allow` or `deny`) [tests/test_approvals.py:64-64, 88-88]. Resolutions are persisted in state records (`resolution.json`), and hook-based integrations (such as those for Claude Code) intercept native tool calls seamlessly.

For detailed configurations, permission levels, and cancellation semantics, see [Approvals and Permissions](#4.2).

Sources: `tests/test_approvals.py:1-133`

---

## 4.3 Native Interactions and Elicitation

Beyond binary tool approvals, agents frequently require structured human input, such as clarifying questions, multi-option plan confirmations, or filled forms. `src/autoswarm/interactions.py` normalizes these provider-specific elicitation requests into a unified schema.

The interaction flow validates schema compliance, blocks until an `answer` is supplied, and propagates provider-specific error codes or request shapes back to the coordination runner.

For full schema definitions and the `answer` flow mechanics, see [Native Interactions and Elicitation](#4.3).

Sources: `tests/test_approvals.py:1-133`, `src/autoswarm/assets/references/communication.md:1-33`

---

## Coordination Architecture Overview

The following diagram bridges the natural language coordination concepts to their concrete Python code entities and modules within the AutoSwarm core:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Msg["DirectedPeerMessaging"]
        NL_App["ToolApprovalRequest"]
        NL_Int["InteractiveElicitation"]
    end

    subgraph "CodeEntitySpace"
        CE_Host["autoswarm.hosts"]
        CE_Msg["autoswarm.messages"]
        CE_App["autoswarm.approvals"]
        CE_Perm["autoswarm.permissions"]
        CE_Int["autoswarm.interactions"]
        CE_Eng["autoswarm.engine"]
    end

    NL_Msg --> CE_Msg
    NL_Msg --> CE_Host
    NL_App --> CE_App
    NL_App --> CE_Perm
    NL_Int --> CE_Int
    
    CE_Msg --> CE_Eng
    CE_App --> CE_Eng
    CE_Int --> CE_Eng
```
Title: "Coordination Modules and Entity Mapping"

Sources: `tests/test_approvals.py:14-17`, `src/autoswarm/assets/references/communication.md:1-20`

---

# Page: Messaging and Delivery

# Messaging and Delivery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/autoswarm/assets/references/communication.md](src/autoswarm/assets/references/communication.md)
- [src/autoswarm/cli.py](src/autoswarm/cli.py)
- [src/autoswarm/hosts.py](src/autoswarm/hosts.py)
- [src/autoswarm/messages.py](src/autoswarm/messages.py)
- [tests/fixtures/conversation.py](tests/fixtures/conversation.py)
- [tests/fixtures/http_peer.py](tests/fixtures/http_peer.py)
- [tests/test_messages.py](tests/test_messages.py)
- [tests/test_returns.py](tests/test_returns.py)

</details>



This page details the implementation of peer-to-peer and parent-child communication within AutoSwarm, handled primarily by `src/autoswarm/messages.py` [src/autoswarm/messages.py:1-154]() and `src/autoswarm/hosts.py` [src/autoswarm/hosts.py:1-204](). It covers address resolution, atomic delivery receipts (`delivery.json`), asynchronous queueing, native interruption handling, thread continuation paths (`turn/steer` vs. `turn/start`), and host hook integrations.

---

## 1. Agent Identification and Address Resolution

AutoSwarm tracks communication targets through file-backed directories under `AUTOSWARM_HOME/agents/<agent_id>/`. The `messages.py` module defines functions to resolve human-readable peer names, returned call IDs, and system controllers into concrete file paths and identifiers [src/autoswarm/messages.py:17-131]().

### Identity Discovery

When a process initiates or responds, `autoswarm.messages.identity()` determines its context [src/autoswarm/messages.py:57-76](). It checks the environment variable `AUTOSWARM_CALL_ID`, explicit parameters, or detects the parent host session via `detect_parent()` [src/autoswarm/hosts.py:19-34](). If no native session exists, it hashes the parent metadata to generate a stable `main_<hex>` controller identifier [src/autoswarm/messages.py:70-75]().

### Resolution Logic

`autoswarm.messages.resolve()` maps symbolic targets (such as peer names assigned during `run --name`) to concrete agent IDs [src/autoswarm/messages.py:112-131](). 
- `"parent"` resolves to the calling process's `owner_id` [src/autoswarm/messages.py:114-115]().
- `call_<hex>` or `main_<hex>` strings are validated and returned directly [src/autoswarm/messages.py:116-121]().
- Scoped names are looked up by scanning `agent.json` files sharing the same owner ID [src/autoswarm/messages.py:123-130]().

```mermaid
autoswarmDiagram
    Title: "NaturalLanguageToCodeSpaceResolution"
    direction TB
    
    subgraph NaturalLanguageSpace ["Natural Language Space"]
      UserCommand["Send message to peer named 'review'"] --> TargetResolve["Resolve target name to agent ID"]
      ControllerContext["Determine current execution context"] --> IdentityLookup["Retrieve agent or controller identity"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
      TargetResolve --> ResolveFn["autoswarm.messages.resolve(records, target, sender)"]
      IdentityLookup --> IdentityFn["autoswarm.messages.identity(records, explicit, parent)"]
      ResolveFn --> AgentPathFn["autoswarm.messages.agent_path(records, agent_id)"]
      IdentityFn --> RunningAgentFn["autoswarm.messages.running_agent(records, parent)"]
    end
```

Sources: [src/autoswarm/messages.py:17-131](), [src/autoswarm/hosts.py:19-34]()

---

## 2. Delivery Receipts and State Machine (`delivery.json`)

Every message dispatched creates a message directory under the target agent (`AUTOSWARM_HOME/agents/<target_id>/messages/<message_id>/`). Delivery state is tracked in `delivery.json` and guarded by a file lock (`delivery.lock`) via `platform.session_lease()` [src/autoswarm/messages.py:142-154]().

### Delivery States

| State | Description |
| :--- | :--- |
| `queued` | Message written to local storage, awaiting pickup or polling. |
| `submitted` | Accepted by a native input mechanism (e.g., injected into active process). |
| `delivered` | Read and acknowledged through a tool or protocol bridge. |
| `needs_attention` | Encountered an error requiring parent/user intervention. |

```mermaid
autoswarmDiagram
    Title: "DeliveryReceiptStateTransitions"
    direction LR

    Queued["queued"] -->|Submit to native input| Submitted["submitted"]
    Submitted -->|Tool reads message| Delivered["delivered"]
    Submitted -->|Error encountered| NeedsAttention["needs_attention"]
    Queued -->|Direct inspection/poll| Delivered
```

Sources: [src/autoswarm/messages.py:142-154](), [src/autoswarm/assets/references/communication.md:30-31]()

---

## 3. Interrupts and Thread Continuation (`hosts.py`)

When child tasks complete, their results must be returned to the parent host. Depending on whether the parent host is idle or actively running a turn, `autoswarm.hosts` selects between starting a new turn or steering an ongoing turn.

### Return Paths: Turn Start vs. Turn Steer

In Codex and OpenCode hosts, returning results or sending urgent messages uses specific RPC/HTTP methods:
- **`turn/start`**: Used when the parent thread/session is idle (`status == "idle"`). A new turn is initiated with the message body [src/autoswarm/hosts.py:117-118]().
- **`turn/steer`**: Used when the parent thread has an active, in-progress turn (`status == "active"`). AutoSwarm locates the active turn ID via `thread/turns/list` and invokes `turn/steer` with `expectedTurnId` [src/autoswarm/hosts.py:107-114]().

```mermaid
autoswarmDiagram
    Title: "NaturalLanguageReturnDeliveryToCodeSpace"
    direction TB

    subgraph NaturalLanguageSpace ["Natural Language Space"]
      ChildCompletion["Child task finishes and returns result"] --> DetermineHostState["Check if parent host is busy or idle"]
      ParentBusy["Parent is currently running a turn"] --> Steering["Steer ongoing turn with result"]
      ParentIdle["Parent is waiting or idle"] --> Starting["Start a brand new turn"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
      DetermineHostState --> DetectParentFn["autoswarm.hosts.detect_parent()"]
      DetectParentFn --> CodexDeliver["autoswarm.hosts.deliver_codex(parent, result, directory)"]
      CodexDeliver --> RPCRead["RPC('thread/read')"]
      RPCRead --> CheckStatus{"status == 'active'?"}
      CheckStatus -- Yes --> TurnSteer["RPC('turn/steer', data)"]
      CheckStatus -- No --> TurnStart["RPC('turn/start', data)"]
    end
```

Sources: [src/autoswarm/hosts.py:19-34](), [src/autoswarm/hosts.py:92-124]()

---

## 4. Host Bindings and Hooks (`hooks.py`)

AutoSwarm integrates with host coding agents using either native protocols (JSON-RPC over sockets/pipes, ACP) or file-backed hooks. 

### Result Formatting

`autoswarm.hosts.result_message()` constructs structured prompts for parent consumption based on the return payload kind [src/autoswarm/hosts.py:37-60]():
- **`user_message`**: Returns raw user content [src/autoswarm/hosts.py:38-39]().
- **`approval_required` / `interaction_required`**: Delegates to `autoswarm.approvals.message()` [src/autoswarm/hosts.py:40-42]().
- **`agent_message`**: Formats collaboration input instructing the parent to reply using `autoswarm reply` with the corresponding `message_id` [src/autoswarm/hosts.py:46-51]().

Sources: [src/autoswarm/hosts.py:37-60]()

---

# Page: Approvals and Permissions

# Approvals and Permissions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [src/autoswarm/permissions.py](src/autoswarm/permissions.py)
- [tests/test_approvals.py](tests/test_approvals.py)

</details>



This page documents the runtime approval mechanism (`approvals.py`) and permission management subsystem (`src/autoswarm/permissions.py`) in AutoSwarm. It covers how native agent tool invocations are intercepted, gated via `delegate_to_parent` policies, recorded in state structures like `resolution.json`, and constrained by Desk permission modes and CLI flags.

---

## 1. Approval Engine and `autoswarm.approvals`

When native coding agents (such as Claude Code, Codex, Cursor, or Muse) attempt to execute restricted operations or tool calls, AutoSwarm intercepts these actions. The engine pauses the runner, exposes an approval request to the parent host or user, and waits for a resolution.

* `approvals.pending(records, call_id)`: Queries active calls for unanswered approval prompts stored in the call directory [tests/test_approvals.py:71]().
* `approvals.decide(records, call_id, request_id, decision, message, actor)`: Records the resolution (`allow` or `deny`), writes back to the runner state, and unblocks execution. If delegation is disabled, an explicit `actor="user"` is required [tests/test_approvals.py:113]().
* `approvals.configure(records, enabled)`: Toggles global or call-scoped parent delegation policies in `config.json` [tests/test_approvals.py:105]().

The `delegate_to_parent` flag indicates whether the native tool call should be routed automatically to the controlling parent agent or escalated directly to the interactive user.

```mermaid
graph TD
    subcode["Code Entity Space"]
        A["engine.wait"] --> B["autoswarm.approvals.pending"]
        B --> C["autoswarm.approvals.decide"]
        C --> D["resolution.json"]
        D --> E["engine.resume"]
    end
    
    subgraph "Approval Decision Flow"
        A -->|Intercepts Native Prompt| B
        B -->|Evaluates delegate_to_parent| C
        C -->|Writes Resolution| D
        D -->|Unblocks Agent| E
    end

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
```

*Sources: `tests/test_approvals.py:51-133`*

---

## 2. Permission Levels and Enforcement (`permissions.py`)

Permission modes govern what an agent is permitted to execute without manual intervention. AutoSwarm isolates permission settings per conversation and inherits them across sub-agent delegations.

### Permission Rank Mapping

Permission ranks scale from `0` (read-only) to `4` (unrestricted / full access). The `MODES` dictionary defines valid ranks for each provider [src/autoswarm/permissions.py:17-21]():

| Provider | Modes & Ranks |
| :--- | :--- |
| `claude-code` | `plan` (0), `default` (1), `acceptEdits` (2), `auto` (3), `bypassPermissions` (4) [src/autoswarm/permissions.py:18]() |
| `codex` | `read-only` (0), `ask` (2), `approve-for-me` (3), `full-access` (4) [src/autoswarm/permissions.py:19]() |
| `cursor` | `plan` (0), `allowlist` (2), `run-everything` (4) [src/autoswarm/permissions.py:20]() |

### Key Functions in `permissions.py`

* `check(provider, mode)`: Validates that a given mode exists within `MODES[provider]`, throwing a `SwarmError` with code `invalid_permission` if unsupported [src/autoswarm/permissions.py:37-40]().
* `table(value)`: Validates a dictionary mapping multiple providers to their respective modes [src/autoswarm/permissions.py:43-46]().
* `capped(provider, mode, limit)`: Returns the requested mode or the agent's highest permitted mode that does not exceed the parent task's `limit` [src/autoswarm/permissions.py:49-56]().
* `apply(records, task, conversation)`: Inherits or applies permission profiles from parent tasks or Desk conversations, ensuring child agents never exceed parent execution rights [src/autoswarm/permissions.py:58-81]().
* `launch(task)`: Translates abstract permission modes into provider-specific command-line flags and protocol parameters [src/autoswarm/permissions.py:83-93]().

```mermaid
graph TD
    subcode["Code Entity Space"]
        P1["permissions.apply"] --> P2["permissions.check"]
        P2 --> P3["permissions.capped"]
        P3 --> P4["permissions.launch"]
    end

    subgraph "Permission Resolution Logic"
        P1 -->|Inspects Conversation/Parent| P2
        P2 -->|Validates Provider Rank| P3
        P3 -->|Enforces Parent Limit| P4
        P4 -->|Generates CLI Flags/Options| CLI["Native Provider Process"]
    end

    style P1 fill:none,stroke:#000,stroke-width:1px
    style P2 fill:none,stroke:#000,stroke-width:1px
    style P3 fill:none,stroke:#000,stroke-width:1px
    style P4 fill:none,stroke:#000,stroke-width:1px
    style CLI fill:none,stroke:#000,stroke-width:1px
```

*Sources: `src/autoswarm/permissions.py:37-94`*

---

## 3. Hook-Based Interception and Cancellation Semantics

AutoSwarm relies on hook integration points (such as `autoswarm.hooks.handle_hook`) to intercept runtime output streams from providers like Claude Code and DSH [tests/test_approvals.py:15]().

### Tool Call Inspection and Payload Structure

When an agent requests a sensitive operation, native details such as `toolCallId`, `title`, `command`, and `description` are packaged into the approval request structure:

```json
{
  "kind": "approval_required",
  "request_id": "req_01hq...",
  "native_request": {
    "toolCall": {
      "toolCallId": "tool-1",
      "title": "pwsh",
      "rawInput": {
        "command": "test-command",
        "description": "Run the test"
      }
    }
  }
}
```
*Sources: `tests/test_approvals.py:73-82`*

### Denial and Cancellation Semantics

* **Rejections**: When `approvals.decide` is called with `"deny"`, the runner propagates a rejection message back to the native session without executing the underlying command [tests/test_approvals.py:83-93](). Providers that only support raw abort mechanisms (e.g., Muse in `abort-only` mode) correctly map rejections to safe abort sequences [tests/test_approvals.py:117-125]().
* **Cancellation**: Tasks can be cancelled via `engine.cancel(records, call_id)`, terminating child process trees and releasing session leases safely [tests/test_approvals.py:35-43]().

*Sources: `tests/test_approvals.py:83-125`*

---

# Page: Native Interactions and Elicitation

# Native Interactions and Elicitation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/autoswarm/assets/references/interactions.md](src/autoswarm/assets/references/interactions.md)
- [src/autoswarm/assets/references/models.md](src/autoswarm/assets/references/models.md)
- [src/autoswarm/interactions.py](src/autoswarm/interactions.py)
- [tests/test_interactions.py](tests/test_interactions.py)
- [tests/test_new_providers.py](tests/test_new_providers.py)

</details>



### Purpose and Scope

This page details the technical implementation of native interactions, prompt elicitation, structured forms, and schema validation within AutoSwarm. Centered around `src/autoswarm/interactions.py` [src/autoswarm/interactions.py:1-196] and its integration with the runtime approval and messaging loops (`tests/test_interactions.py` [tests/test_interactions.py:1-583]), this page covers how provider-specific questioning mechanisms, form acceptances, plan confirmations, and answer flows are normalized, validated, and dispatched back to child processes.

---

## 1. Interaction Validation Architecture

AutoSwarm intercepts native agent prompts that require user input or structured clarification using specialized response formats. Before any answer can consume a native request, it passes through strict validation logic defined in `src/autoswarm/interactions.py` [src/autoswarm/interactions.py:15-16].

The validation engine processes dictionaries against expected formats (`response_format`) and native payloads (`native_request`), raising a `SwarmError` with code `invalid_answer` via `fail()` if the payload violates structural or semantic contracts [src/autoswarm/interactions.py:7-128].

```mermaid
graph TD
    subcode ["Code Entity Space"]
        V["autoswarm.interactions.validate(request, response)"]
        F["autoswarm.interactions.fail(message)"]
        S["autoswarm.interactions.strings(value)"]
    end

    subsystem ["Interaction Processing"]
        R["Raw User Response JSON"] --> V
        V -->|Format Check| K{Response Format}
        K -->|acp-question| ACP["Check optionId / action:cancel"]
        K -->|elicitation| ELI["Check action accept/decline/cancel & check_schema"]
        K -->|cursor-question| CUR["Verify selectedOptionIds & bounds"]
        K -->|codex-question| COD["Verify answers map & ID presence"]
        K -->|muse-question| MUS["Verify selectedLabel/Labels or freeText"]
        
        ACP -->|Invalid| F
        ELI -->|Invalid| F
        CUR -->|Invalid| F
        COD -->|Invalid| F
        MUS -->|Invalid| F
        
        V -->|Valid| OK["Publish resolution.json"]
    end

    style V fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
    style S fill:none,stroke:#000,stroke-width:2px
    style R fill:none,stroke:#000,stroke-width:2px
    style OK fill:none,stroke:#000,stroke-width:2px
```

*Sources: [src/autoswarm/interactions.py:1-128](), [tests/test_interactions.py:1-152]()*

---

## 2. The Answer Flow and State Persistence

When an agent emits an interactive request (such as a multi-select questionnaire, a tool permission query with input prompts, or an elicitation form), `autoswarm` surfaces an `interaction_required` or `approval_required` state [src/autoswarm/assets/references/interactions.md:3()]. The interaction remains bound to the active native session and call ID.

The user or parent controller responds using the CLI `answer` command, which invokes validation and writes a durable `resolution.json` file inside the request's record directory.

```mermaid
sequenceDiagram
    participant Agent as "Child Agent Process"
    participant Native as "autoswarm.native.Native"
    participant Records as "autoswarm.records.Records"
    participant Interactor as "autoswarm.interactions"

    Agent->>Native: "JSON-RPC / Control Request (e.g. item/tool/requestUserInput)"
    Native->>Records: "Store pending request in call/requests directory"
    Note over Records: "Returns interaction_required state"
    
    User->>Records: "autoswarm answer <call-id> <request-id> --input answer.json"
    Records->>Interactor: "validate(request, response)"
    
    alt Validation Fails
        Interactor-->>Records: "Raise SwarmError(invalid_answer)"
        Records-->>User: "Error message & unconsumed request retained"
    else Validation Succeeds
        Interactor-->>Records: "Write resolution.json"
        Records->>Native: "Deliver result/response payload to child process stdin"
        Native->>Agent: "Resume native turn execution"
    end
```

*Sources: [src/autoswarm/interactions.py:15-128](), [tests/test_interactions.py:81-122](), [src/autoswarm/assets/references/interactions.md:1-15]*

---

## 3. Provider-Specific Request Shapes and Validation Rules

Different agent backends employ distinct JSON schemas and wire protocols for questions, forms, and plans. `src/autoswarm/interactions.py` handles these discrepancies across adapters:

| Provider / Format Key | Native Payload Structure | Validation & Response Contract |
| :--- | :--- | :--- |
| `acp-question` | `options: [{optionId, ...}]` | Must supply a single valid `optionId` or `{"action": "cancel"}` [src/autoswarm/interactions.py:21-25] |
| `elicitation` | `mode: "form"`, `requestedSchema: {...}` | Action must be `accept`, `decline`, or `cancel`. Accepted forms validate against the JSON schema [src/autoswarm/interactions.py:27-38] |
| `codex-question` | `questions: [{id, question, options}]` | `answers` dict keyed by question `id`, each containing `{"answers": ["text"]}` [src/autoswarm/interactions.py:80-88] |
| `claude-question` / `codebuddy-question` | `input: {questions: [{question, multiSelect}]}` | `answers` dict keyed by exact question text strings mapping to string or string array [src/autoswarm/interactions.py:69-79] |
| `cursor-question` | `questions: [{id, prompt, options, allowMultiple}]` | `outcome: "answered"`, with `answers` mapping question IDs to `selectedOptionIds` [src/autoswarm/interactions.py:47-63] |
| `cursor-plan` | Plan confirmation payload | `outcome` must be `accepted`, `rejected`, or `cancelled` [src/autoswarm/interactions.py:43-46] |
| `opencode-question` | `questions: [{multiple, custom, options}]` | `answers` array containing string arrays in native question order [src/autoswarm/interactions.py:89-98] |
| `muse-question` | `questions: [{id, selection}]` | Supports action `answer`, `cancel`, or `clarify`. Answers require exactly one of `selectedLabel`, `selectedLabels`, or `freeText` [src/autoswarm/interactions.py:99-128] |

*Sources: [src/autoswarm/interactions.py:21-128](), [tests/test_interactions.py:113-152]*

---

## 4. Error Codes, Rejection Semantics, and Recovery

When an interaction answer fails validation or communication breaks down, AutoSwarm enforces robust recovery workflows without losing state or silently fabricating user consent [src/autoswarm/assets/references/interactions.md:17-20].

### Key Error Codes and Handling
* `invalid_answer`: Raised by `autoswarm.interactions.fail()` when a response object fails schema validation, contains extra keys, lacks required options, or violates selection bounds (`multiSelect`, bounds checking) [src/autoswarm/interactions.py:7-128].
* `answer_required`: Raised when an agent control request (such as Claude Code's `AskUserQuestion`) is treated as a plain tool permission rather than an interactive question, enforcing an explicit answer collection flow [tests/test_interactions.py:129-131].
* `communication_issue` / `reply_error`: Triggered when delivery to the native subprocess fails. The original request file and retained attempts are preserved in the call record directory for inspection [src/autoswarm/assets/references/interactions.md:17()].

### Cancellation and Timeout Behavior
* Native cancellation, session settlement, or turn completion immediately invalidate outstanding interactive requests [src/autoswarm/assets/references/interactions.md:15()].
* Re-using an old request ID after interruption is prohibited; subsequent interaction events surface with new request IDs [src/autoswarm/assets/references/interactions.md:15()].
* Rejected answers leave the original request unresolved, enabling operators to submit an explicit correction via `answer --input <file>` [src/autoswarm/assets/references/interactions.md:17()].

*Sources: [src/autoswarm/interactions.py:7-128](), [tests/test_interactions.py:124-152](), [src/autoswarm/assets/references/interactions.md:1-20]*

---

# Page: AutoSwarm Desk

# AutoSwarm Desk

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [desktop/README.md](desktop/README.md)
- [docs/assets/desk/AutoSwarm_Desk.png](docs/assets/desk/AutoSwarm_Desk.png)
- [src/autoswarm/capture.py](src/autoswarm/capture.py)
- [src/autoswarm/desk/__init__.py](src/autoswarm/desk/__init__.py)
- [src/autoswarm/desk/cli.py](src/autoswarm/desk/cli.py)
- [src/autoswarm/desk/control.py](src/autoswarm/desk/control.py)
- [src/autoswarm/desk/environment.py](src/autoswarm/desk/environment.py)
- [src/autoswarm/desk/lens.py](src/autoswarm/desk/lens.py)
- [src/autoswarm/desk/native_calls.py](src/autoswarm/desk/native_calls.py)

</details>



## Purpose and Scope
AutoSwarm Desk provides the desktop interface layer for the AutoSwarm orchestration ecosystem. It combines an Electron-based desktop application residing in `desktop/` with a read-only Python backend located in `src/autoswarm/desk/`. The desktop product allows users to interact with a private assistant, monitor main and worker conversations, handle approvals and questions, and manage system notifications without mutating core execution engine behaviors [desktop/README.md:1-10] [src/autoswarm/desk/__init__.py:1-2]. 

This page serves as a parent overview of AutoSwarm Desk. For granular technical details, refer to the child pages:
- **Desk Backend ([Desk Backend (src/autoswarm/desk)](#5.1))**
- **Electron Main Process and Renderer ([Electron Main Process and Renderer](#5.2))**
- **Desk Packaging and Release ([Desk Packaging and Release](#5.3))**

---

## 5.1. Desk Backend Architecture (`src/autoswarm/desk`)

The Python backend acts as a read-only projection layer over AutoSwarm's file-backed records and execution engine. It defines dedicated CLI subcommands under `autoswarm desk` (`[src/autoswarm/desk/cli.py:11-49]()`) to initialize controller states, manage transcripts, stream messaging interactions, and control running background assistant loops (`[src/autoswarm/desk/cli.py:51-72]()`). 

Core modules include `control.py` for managing assistant conversation lifecycles (`[src/autoswarm/desk/control.py:23-46]()`), `watch.py` for monitoring active process states, and `lens.py` along with `streams.py` for stateless event parsing and normalization (`[src/autoswarm/desk/lens.py:1-42]`). Additionally, native integration modules like `native_calls.py` and `native_history.py` read underlying session histories directly from provider stores (Claude Code, Codex, and Cursor) while `capture.py` handles optional event teeing (`[src/autoswarm/capture.py:1-44]()`).

For full implementation details, see [Desk Backend (src/autoswarm/desk)](#5.1).

```mermaid
graph TD
    UserCLI[""User Invokes CLI (autoswarm desk ...)""] --> CLIModule[""src/autoswarm/desk/cli.py: register() & dispatch()""]
    CLIModule --> ControlModule[""src/autoswarm/desk/control.py: status() / assistant() / start()""]
    ControlModule --> WatchModule[""src/autoswarm/desk/watch.py: runner_alive()""]
    ControlModule --> RecordsStorage[""Records Class / File Storage State""]
```
Sources: `src/autoswarm/desk/cli.py:11-72`, `src/autoswarm/desk/control.py:23-125`, `src/autoswarm/capture.py:1-44`

---

## 5.2. Electron Main Process and Renderer

The `desktop/` directory contains the cross-platform Electron application for macOS and Windows. The main process (`main.cjs`) initializes application windows, establishes IPC bridges via `preload.cjs`, controls native shell integrations (`shell.cjs`), manages background update checks (`updates.cjs`), and injects user environment variables on Windows (`user-env.cjs`). 

The renderer application (`app.mjs`), styled with modular CSS assets and internationalization maps, renders real-time conversation views, worker trees, approval cards, and side-panel content tabs. Communication between the renderer and the Python desk backend occurs through secure IPC wrappers that execute bounded CLI calls.

For full implementation details, see [Electron Main Process and Renderer](#5.2).

```mermaid
graph TD
    ElectronMain[""desktop/electron main.cjs""] --> PreloadBridge[""desktop/preload.cjs IPC Bridge""]
    PreloadBridge --> RendererApp[""desktop/renderer/app.mjs UI Core""]
    ElectronMain --> UpdateManager[""desktop/updates.cjs Background Check""]
    ElectronMain --> EnvInjector[""desktop/user-env.cjs Win Environment""]
```
Sources: `desktop/README.md:13-57`

---

## 5.3. Desk Packaging and Release

Packaging and distribution scripts in `desktop/package.json` manage dependency installation, Python runtime bundling (`fetch-python.cjs`), and binary packaging across macOS (ARM64/x64 DMGs) and Windows (setup executables and portable zips). GitHub Actions workflow configurations (such as `desk-release.yml`) automate tag-based releases, artifact naming, and distribution validation.

For full implementation details, see [Desk Packaging and Release](#5.3).

```mermaid
graph TD
    PackageScripts[""desktop/package.json Build Scripts""] --> PythonFetcher[""desktop/fetch-python.cjs Runtime Bundler""]
    PythonFetcher --> OSBuilds[""Target Build: dist-mac / release-mac""]
    OSBuilds --> CIWorkflow[""GitHub Actions: desk-release.yml Workflow""]
```
Sources: `desktop/README.md:13-21`

---

## Big Picture: Desk Data and Execution Flow

The AutoSwarm Desk architecture separates agent execution from visual projection. Core agent processes write JSONL event logs and call records to `AUTOSWARM_HOME`, while the Desk backend reads these records asynchronously to update UI panes without interfering with agent execution paths.

```mermaid
graph TD
    AgentRunner[""Core Agent Execution (Runner / CLI)""] --> RecordFiles[""AUTOSWARM_HOME (JSONL / State Files)""]
    RecordFiles --> NativeReader[""src/autoswarm/desk/native_calls.py""]
    NativeReader --> LensParser[""src/autoswarm/desk/lens.py: normalize()""]
    LensParser --> ElectronUI[""Electron Renderer UI (desktop/renderer/app.mjs)""]
```
Sources: `src/autoswarm/capture.py:1-10`, `src/autoswarm/desk/native_calls.py:1-30`, `src/autoswarm/desk/lens.py:42-73`, `desktop/README.md:52-57`

---

# Page: Desk Backend (src/autoswarm/desk)

# Desk Backend (src/autoswarm/desk)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/autoswarm/capture.py](src/autoswarm/capture.py)
- [src/autoswarm/desk/__init__.py](src/autoswarm/desk/__init__.py)
- [src/autoswarm/desk/cli.py](src/autoswarm/desk/cli.py)
- [src/autoswarm/desk/control.py](src/autoswarm/desk/control.py)
- [src/autoswarm/desk/environment.py](src/autoswarm/desk/environment.py)
- [src/autoswarm/desk/lens.py](src/autoswarm/desk/lens.py)
- [src/autoswarm/desk/native_calls.py](src/autoswarm/desk/native_calls.py)
- [src/autoswarm/desk/native_history.py](src/autoswarm/desk/native_history.py)
- [src/autoswarm/desk/processes.py](src/autoswarm/desk/processes.py)
- [src/autoswarm/desk/streams.py](src/autoswarm/desk/streams.py)
- [src/autoswarm/desk/watch.py](src/autoswarm/desk/watch.py)

</details>



This page details the implementation, architecture, and component interactions of the Python backend for **AutoSwarm Desk**, located in `src/autoswarm/desk/`. The desktop backend acts as a read-only projection and control gateway over AutoSwarm’s file-backed core and agent native sessions. The runner and core CLI remain the sole writers of execution records `[src/autoswarm/desk/__init__.py:1]`, while the desk backend provides specialized subcommands, live polling, protocol normalization lenses, native session history readers, and process-management utilities for the Electron frontend.

---

## 1. CLI Subcommands and Control Gateway (`cli.py`, `control.py`)

The desk subsystem is exposed via the `autoswarm desk` command namespace `[src/autoswarm/desk/cli.py:1-2]`. The `register(commands)` function sets up subparser routing for initialization, status reporting, transcript inspection, message delivery, assistant lifecycle management, main conversation startup, permission modifications, and call cancellation `[src/autoswarm/desk/cli.py:11-49]`.

### Command Dispatch Architecture

When a subcommand is invoked, `dispatch(args, records, prompt_from)` delegates execution to functions within `control.py` `[src/autoswarm/desk/cli.py:51-72]`. 

```mermaid
graph TD
    subcol["CLI Command Input"]
    subcol -->|"autoswarm desk init"| init["control.initialize()"]
    subcol -->|"autoswarm desk status"| stat["control.status()"]
    subcol -->|"autoswarm desk message"| msg["control.message()"]
    subcol -->|"autoswarm desk start"| start["control.start()"]
    subcol -->|"autoswarm desk assistant"| asst["control.assistant()"]
    subcol -->|"autoswarm desk cancel"| canc["control.cancel()"]
    
    init --> rec["Records & State Storage"]
    stat --> rec
    msg --> eng["AutoSwarm Engine"]
    start --> eng
    asst --> eng
    canc --> eng

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [src/autoswarm/desk/cli.py:11-72](), [src/autoswarm/desk/control.py:113-135]()*

The desk identity controller is anchored around a deterministic UUIDv5 namespace scoped to the local `AUTOSWARM_HOME` path `[src/autoswarm/desk/control.py:29-35]`. The `_controller(records, controller)` helper validates that the designated agent record is marked with `desk_controller: true` and lacks parent-child ownership interference `[src/autoswarm/desk/control.py:38-46]`.

Sources: `[src/autoswarm/desk/cli.py:1-72]()`, `[src/autoswarm/desk/control.py:1-135]()`

---

## 2. Real-Time Monitoring and Watch Engine (`watch.py`, `streams.py`)

The `watch.py` module implements a read-only JSONL feed (`python -m autoswarm.desk.watch`) designed to emit full state snapshots of agents, calls, approval requests, and messages without persisting internal cursors `[src/autoswarm/desk/watch.py:1-18]`.

### Scanner and Runner Liveness Probing

The `Scanner` class inspects the data home directory (`agents/`, `calls/`), evaluates task parameters, and monitors active process leases via `runner_alive(directory, handle)` `[src/autoswarm/desk/watch.py:24-96]`.

```mermaid
graph TD
    Scanner["Scanner.scan()"] --> LoadConfig["Read config.json"]
    Scanner --> ScanAgents["Scan agents/*/agent.json"]
    Scanner --> ScanCalls["Scan calls/call_*"]
    ScanCalls --> ReadTask["Read task.json"]
    ScanCalls --> ReadHandle["Read handle.json"]
    ScanCalls --> CheckAlive["runner_alive() via File Lock"]
    CheckAlive --> ReadResult["Read result.json"]
    ScanCalls --> ReadEvents["streams.page() or live.jsonl"]
    ScanCalls --> ReadApprovals["Scan approvals/*/request.json"]
    Scanner --> NativeStreams["native_streams() & bound_conversations()"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [src/autoswarm/desk/watch.py:52-145]()*

To avoid interfering with the runner's exclusive execution locks, `runner_alive()` probes existing locks using non-blocking shared locks (`LOCK_SH | LOCK_NB` on POSIX, `msvcrt.LK_NBRLCK` on Windows) or falls back to PID-reuse protection via `platform.identity()` `[src/autoswarm/desk/watch.py:24-50]`.

### Bounded Backward Paging

The `streams.py` module handles high-performance reading of potentially massive `events.jsonl` or temporary `live.jsonl` files using bounded backward slicing (`page()`) `[src/autoswarm/desk/streams.py:1-12]`. It seeks to the end of the file, reads backward by chunks (`PAGE_BYTES = 512KB`), avoids splitting multi-byte UTF-8 or JSON lines, truncates outputs exceeding `PAGE_LINES` (400 lines), and normalizes incoming payloads using lenses `[src/autoswarm/desk/streams.py:13-45]`.

Sources: `[src/autoswarm/desk/watch.py:1-147]`, `[src/autoswarm/desk/streams.py:1-50]`

---

## 3. Protocol Event Parsing and Lenses (`lens.py`)

Native agent output streams vary widely across providers (Claude Code, Cursor, Codex, OpenCode, and generic ACP clients). The `lens.py` module provides stateless protocol lenses that parse raw JSON events into a unified event vocabulary (`thought`, `message`, `tool`, `plan`, `error`, `notice`) without executing or modifying underlying traffic `[src/autoswarm/desk/lens.py:1-12]`.

### Event Normalization Flow

```mermaid
graph TD
    RawEvent["Raw Native Event JSON"] --> Normalize["lens.normalize(provider, value)"]
    Normalize --> CheckTrunc["Check capture_truncated"]
    Normalize --> CheckACP["Check provider in ACP_PROVIDERS"]
    Normalize --> CheckCodex["Check provider in codex/muse"]
    Normalize --> MapVocab["Map to unified event vocabulary"]
    MapVocab --> EventThought["thought"]
    MapVocab --> EventMessage["message"]
    MapVocab --> EventTool["tool (read/search/edit/execute/fetch)"]
    MapVocab --> EventPlan["plan"]
    MapVocab --> EventNotice["notice / error"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```
*Sources: [src/autoswarm/desk/lens.py:42-73](), [src/autoswarm/desk/lens.py:95-124]()*

- **Tool Classification**: `tool_kind(name)` maps provider-specific actions (e.g., `readfile`, `grep`, `edit`, `bash`) into canonical categories (`read`, `search`, `edit`, `execute`, `fetch`, `think`, `other`) `[src/autoswarm/desk/lens.py:4-15]`.
- **ACP Mapping**: Handles ACP protocol notifications (`session/update`), translating chunk types (`agent_message_chunk`, `agent_thought_chunk`, `tool_call`, `plan`) into structured desk events while suppressing quiet traffic (`ACP_QUIET`) `[src/autoswarm/desk/lens.py:10-111]`.

Sources: `[src/autoswarm/desk/lens.py:1-195]`

---

## 4. Native Session History & Calls Inspection (`native_calls.py`, `native_history.py`, `capture.py`)

Rather than duplicating session logs, Desk directly queries the native session stores maintained by Claude Code, Codex, and Cursor (`NATIVE_RECORDS = ("claude-code", "codex", "cursor")`) `[src/autoswarm/desk/native_calls.py:1-25]`.

### Native Record Storage Locations

| Provider | Storage Mechanism | Path Resolution |
| :--- | :--- | :--- |
| **Claude Code** | Project JSONL files | `$CLAUDE_CONFIG_DIR` or `~/.claude/projects/<cwd-slug>/<session>.jsonl` `[src/autoswarm/desk/native_calls.py:7-13]` |
| **Codex** | Rollout JSONL & SQLite projections | `$CODEX_HOME` (`~/.codex`), `sessions/YYYY/MM/DD/rollout-*.jsonl`, `thread_history_N.sqlite` `[src/autoswarm/desk/native_calls.py:14-19]` |
| **Cursor** | Content-addressed blob store DBs | `$CURSOR_CONFIG_DIR` or `~/.cursor/acp-sessions/<id>/store.db`, `~/.cursor/chats/<hash>/<id>/store.db` `[src/autoswarm/desk/native_calls.py:20-25]` |

### Best-Effort Event Capture (`capture.py`)

For non-native agents, `capture.py` provides an optional, best-effort event tee `[src/autoswarm/capture.py:1-9]`.
- **`Capture` Class**: Appends output lines to `events.jsonl` (or temporary `live.jsonl` files during active runs) `[src/autoswarm/capture.py:80-104]`.
- **Size Capping**: Enforces `events.max_call_mb` (default 64MB, capped at 1024GB). When exceeded, it writes a `capture_truncated` marker and ceases further file writing to prevent disk exhaustion `[src/autoswarm/capture.py:20-31, 84-118]`.

Sources: `[src/autoswarm/desk/native_calls.py:1-591]`, `[src/autoswarm/desk/native_history.py:1-410]`, `[src/autoswarm/capture.py:1-148]`

---

## 5. Platform Helpers: Processes & Environment (`processes.py`, `environment.py`)

To support Desktop app self-updates and environment synchronization, specialized OS-level helpers are provided.

- **Process Inspection (`processes.py`)**: Utilizes Windows Win32 Toolhelp APIs (`CreateToolhelp32Snapshot`, `Process32FirstW`, `OpenProcess`, `QueryFullProcessImageNameW`) to discover running processes spawned from a target folder `[src/autoswarm/desk/processes.py:26-94]`. This allows the Electron updater (`desktop/electron/updates.cjs`) to wait until runners and CLI instances terminate before replacing binaries.
- **Environment Retrieval (`environment.py`)**: Queries Windows registry hives (`HKEY_LOCAL_MACHINE` and `HKEY_CURRENT_USER` under `Control\Session Manager\Environment` and `Environment`) to supply clean login environment variables to Desk `[src/autoswarm/desk/environment.py:1-35]`.

Sources: `[src/autoswarm/desk/processes.py:1-109]`, `[src/autoswarm/desk/environment.py:1-35]`

---

# Page: Electron Main Process and Renderer

# Electron Main Process and Renderer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [desktop/assets/tray/mac/trayTemplate.png](desktop/assets/tray/mac/trayTemplate.png)
- [desktop/electron/main.cjs](desktop/electron/main.cjs)
- [desktop/electron/preload.cjs](desktop/electron/preload.cjs)
- [desktop/electron/updates.cjs](desktop/electron/updates.cjs)
- [desktop/electron/user-env.cjs](desktop/electron/user-env.cjs)
- [desktop/renderer/app.mjs](desktop/renderer/app.mjs)
- [desktop/renderer/locale-en.json](desktop/renderer/locale-en.json)

</details>



## Purpose and Scope
This page details the implementation of AutoSwarm Desk's Electron-based desktop application architecture, spanning the main process (`desktop/electron/`), security bridge (`desktop/electron/preload.cjs`), environment resolution (`desktop/electron/user-env.cjs`), update workflows (`desktop/electron/updates.cjs`), and the renderer application layer (`desktop/renderer/app.mjs`). It outlines how the desktop interface communicates with Python desk backends, handles system integration, manages process lifecycle, and bridges user intent to underlying execution primitives.

---

## 1. Main Process Architecture and Lifecycle
The Electron main process (`desktop/electron/main.cjs`) initializes the desktop application, enforces single-instance execution per profile, configures window behaviors across operating systems (macOS, Windows), and coordinates event dispatching between the UI and the Python control runtime [desktop/electron/main.cjs:1-48]().

Key mechanisms implemented in the main process include:
- **Single-Instance Lock**: `app.requestSingleInstanceLock()` ensures that launching a second instance brings the existing tray-backed window forward [desktop/electron/main.cjs:12-15]().
- **Input Pump**: A background interval loop (`inputPump`) periodically evaluates queued user messages and flushes pending CLI inputs via `cli(['desk','flush'], ...)` [desktop/electron/main.cjs:39-48]().
- **State Publishing**: The `publish()` function aggregates control snapshots, assistant states, session defaults, available CLI tools, skill statuses, rules, and update states, broadcasting them via `win.webContents.send('desk:frame', frame)` [desktop/electron/main.cjs:68-95]().

```mermaid
graph TD
    subgraph "Main Process Entry"
        A["app.requestSingleInstanceLock()"] -->|Success| B["desktop/electron/main.cjs"]
        B --> C["app.on('ready')"]
        C --> D["createShell()"]
    end
    subgraph "Background Loops"
        B --> E["inputPump Interval"]
        E -->|Queued Messages| F["cli('desk', 'flush')"]
    end
    subgraph "State Synchronization"
        B --> G["publish(value)"]
        G -->|IPC Broadcast| H["win.webContents.send('desk:frame')"]
    end
    
    classDef default stroke:#000,fill:none;
```
*Figure 1: Main Process Initialization and State Publishing Flow.*

Sources: `desktop/electron/main.cjs`

---

## 2. Security Boundary and Preload API
To adhere to Electron security best practices, direct Node.js integration is disabled in renderer views. Instead, `desktop/electron/preload.cjs` utilizes `contextBridge.exposeInMainWorld()` to establish a secure IPC gateway under the `window.desk` global object [desktop/electron/preload.cjs:1-62]().

The exposed API maps renderer intents directly to main process IPC handlers:
- **Session & Navigation**: `initial()`, `chooseHome()`, `reconnect()`, `demo()` [desktop/electron/preload.cjs:4-7]()
- **Messaging & Interaction**: `message()`, `assistantSend()`, `answer()`, `decide()` [desktop/electron/preload.cjs:12-22]()
- **System & Preferences**: `reveal()`, `openExternal()`, `theme()`, `zoom()`, `preferences()` [desktop/electron/preload.cjs:9-32]()
- **Subscriptions**: `subscribe()`, `onCatalog()`, `onFullScreen()`, `onNavigate()` [desktop/electron/preload.cjs:39-61]()

```mermaid
graph TD
    subgraph "Renderer Space"
        A["app.mjs"] -->|Invoke API| B["window.desk API"]
    end
    subgraph "Preload Bridge"
        B --> C["desktop/electron/preload.cjs"]
        C -->|contextBridge.exposeInMainWorld| D["ipcRenderer.invoke()"]
    end
    subgraph "Main Process Handlers"
        D --> E["desktop/electron/main.cjs"]
        E --> F["Python Backend / Shell"]
    end
    
    classDef default stroke:#000,fill:none;
```
*Figure 2: Security Boundary and IPC Invocation Map.*

Sources: `desktop/electron/preload.cjs`

---

## 3. Environment Resolution and Inheritance
Because AutoSwarm Desk runs long-lived sessions (often starting at user login), newly installed tools or API keys added to the system path later would normally remain invisible to spawned child agents. `desktop/electron/user-env.cjs` resolves the user environment dynamically by querying OS-specific environment stores [desktop/electron/user-env.cjs:1-12].

Implementation highlights:
- **Windows Environment Merging**: `current()` executes `autoswarm.desk.environment` via `execFile` to retrieve machine and user registry settings [desktop/electron/user-env.cjs:109-118]. `merge()` combines registry variables and appends new `PATH` entries while filtering out transient or identity variables (`IDENTITY`, `SKIP`) [desktop/electron/user-env.cjs:18-49].
- **macOS Login Shell Resolution**: `loginShell()` spawns the user's login shell (`/bin/zsh` or `SHELL`) with `-ilc` to capture environment variables exported in profile scripts, parsing them between `__AUTOSWARM_DESK_ENV__` markers [desktop/electron/user-env.cjs:57-102]. `mergeShell()` merges shell environment values with existing process variables [desktop/electron/user-env.cjs:77-85].

```mermaid
graph TD
    subgraph "Environment Resolution"
        A["user-env.cjs: current()"] -->|Platform Check| B{Platform Type}
        B -->|Windows| C["execFile(python, autoswarm.desk.environment)"]
        B -->|macOS| D["loginShell(env) -> spawn(shell, -ilc)"]
        C --> E["merge(env, machineRows, userRows)"]
        D --> F["mergeShell(env, shellEnv)"]
    end
    subgraph "Variable Filtering"
        E --> G["Filter IDENTITY & SKIP Variables"]
        F --> G
        G --> H["Updated Child Process Environment"]
    end
    
    classDef default stroke:#000,fill:none;
```
*Figure 3: Environment Resolution and Merging Strategy.*

Sources: `desktop/electron/user-env.cjs`

---

## 4. Update Management Pipeline
Update checks and delivery are managed by `desktop/electron/updates.cjs`, interfacing with GitHub Releases (`desk-v<version>`) [desktop/electron/updates.cjs:1-16].

Key components include:
- **Version Comparison**: `compare()` splits semver strings and evaluates major, minor, and patch levels numerically [desktop/electron/updates.cjs:18-23].
- **Active Process Checks**: `othersRunning()` calls `autoswarm.desk.processes` to verify if agent runners or background AutoSwarm commands tied to the desktop runtime are still active before allowing an update installation [desktop/electron/updates.cjs:43-61].
- **Updater Engine**: `createUpdater()` configures `electron-updater` behavior, auto-download flags, and logs update decisions to file storage [desktop/electron/updates.cjs:77-106].

Sources: `desktop/electron/updates.cjs`

---

## 5. Renderer Application State and UI
The renderer entry point (`desktop/renderer/app.mjs`) initializes the user interface, binds markup templates via `marked` and `DOMPurify`, and manages reactive state changes [desktop/renderer/app.mjs:1-33].

Core renderer subsystems include:
- **Skill Management**: `wantSkill()` evaluates whether an agent has a valid AutoSwarm Skill installed, triggering `desk.skillInstall(provider)` asynchronously if missing or unverified [desktop/renderer/app.mjs:57-67].
- **Permission Chips**: `permissionChip()` renders interactive permission level menus corresponding to agent-specific authorization models (`PERMISSION_MODES`) [desktop/renderer/app.mjs:70-96].
- **Internationalization**: Integrates translation dictionaries (`desktop/renderer/locale-en.json`) via `i18n.mjs` to dynamically localize interface strings, timestamps, and notifications [desktop/renderer/app.mjs:11]().

Sources: `desktop/renderer/app.mjs`, `desktop/renderer/locale-en.json`

---

# Page: Desk Packaging and Release

# Desk Packaging and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/desk-release.yml](.github/workflows/desk-release.yml)
- [desktop/package.json](desktop/package.json)
- [desktop/packaging/icon.icns](desktop/packaging/icon.icns)
- [desktop/scripts/dist-mac.cjs](desktop/scripts/dist-mac.cjs)
- [desktop/scripts/fetch-python.cjs](desktop/scripts/fetch-python.cjs)
- [desktop/scripts/release-mac.cjs](desktop/scripts/release-mac.cjs)
- [tests/test_download_statistics.py](tests/test_download_statistics.py)

</details>



This page documents the packaging, runtime bundling, asset compilation, and release automation strategies for AutoSwarm Desk (`desktop/`). It covers configuration within `desktop/package.json`, runtime CPython bundling via `desktop/scripts/fetch-python.cjs`, macOS multi-architecture building (`desktop/scripts/dist-mac.cjs`), packaging icons, and the GitHub Actions release tagging workflow (`.github/workflows/desk-release.yml`).

---

## 1. Electron Package Configuration and Build Scripts

The desktop app build wrapper and packaging targets are orchestrated via npm scripts and metadata defined in `desktop/package.json`. 

### Key `package.json` Sections
* **Dependencies & DevDependencies**: Declares runtime dependencies like `dompurify`, `electron-updater`, and `marked`, alongside tooling such as `electron-builder`, `esbuild`, and `playwright` [desktop/package.json:48-58]().
* **`build.extraResources`**: Specifies how the Python source module (`src/autoswarm`) and the bundled CPython runtime (`build/python`) are packaged into Electron's resource directory [desktop/package.json:68-85](). It also pulls third-party agent icons and license documentation [desktop/package.json:86-104]().
* **Target Platforms (`win`, `mac`)**: Configures NSIS installers, ZIP bundles for Windows [desktop/package.json:106-113](), and DMG/ZIP packages for macOS [desktop/package.json:114-125]().

```mermaid
graph TD
    A["npm run release"] --> B["electron-builder --win"]
    B --> C["scripts/release.cjs"]
    D["npm run release:mac"] --> E["scripts/dist-mac.cjs"]
    E --> F["scripts/release-mac.cjs"]
    
    subgraph "Build Phase"
    G["npm run build"] --> H["scripts/fetch-python.cjs"]
    end
    
    H --> B
    H --> E

    Sources: [desktop/package.json:20-45]()
```

---

## 2. Bundled Runtime (`fetch-python.cjs`)

AutoSwarm Desk embeds a relocatable, pinned CPython runtime from `python-build-standalone` so that end-users do not need to install Python manually [desktop/scripts/fetch-python.cjs:1-3]().

### Implementation Details (`desktop/scripts/fetch-python.cjs`)
1. **Target Architecture Resolution**: Identifies the target platform and architecture combination (`win32-x64`, `darwin-arm64`, `darwin-x64`) and checks it against pinned SHA-256 hashes [desktop/scripts/fetch-python.cjs:6-13]().
2. **Caching & Verification**: Downloads the tarball from GitHub releases into `build/` if missing, verifying its cryptographic hash [desktop/scripts/fetch-python.cjs:24-31]().
3. **Trimming Unused Assets**: Unpacks the archive and purges bloat such as `Lib/test`, `Lib/idlelib`, `Lib/tkinter`, and localized `tcl` binaries to reduce bundle size [desktop/scripts/fetch-python.cjs:36-42]().
4. **`autoswarm-desk.pth` Generation**: Creates a `.pth` file inside `site-packages` pointing to the packaged `autoswarm` source folder. This ensures `python -m autoswarm` resolves correctly without relying on `PYTHONPATH`, which sandboxed agents might drop [desktop/scripts/fetch-python.cjs:15-22]().

```mermaid
sequenceDiagram
    participant Build as "fetch-python.cjs"
    participant Standalone as "python-build-standalone"
    participant BuildDir as "build/python"

    Build->>Standalone: "Download CPython tar.gz"
    Standalone-->>Build: "Archive stream"
    Build->>Build: "Verify SHA-256 checksum"
    Build->>BuildDir: "Unpack archive (strip test/tkinter/tcl)"
    Build->>BuildDir: "Inject autoswarm-desk.pth into site-packages"
    Build->>BuildDir: "Write .pinned stamp file"

    Sources: [desktop/scripts/fetch-python.cjs:11-44]()
```

---

## 3. macOS Multi-Architecture Distribution (`dist-mac.cjs`)

Because macOS requires architecture-specific binaries (`arm64` vs `x64`), bundling a single app requires building both architectures sequentially [desktop/scripts/dist-mac.cjs:1-5]().

### Script Workflow
* Runs exclusively on macOS hosts (`process.platform === 'darwin'`) [desktop/scripts/dist-mac.cjs:9]().
* Iterates through target architectures (`arm64`, `x64`), invoking `fetch-python.cjs` for each architecture's CPython release before executing `electron-builder` [desktop/scripts/dist-mac.cjs:20-23]().
* Signs packages ad hoc (`identity: "-"`) without needing an Apple Developer ID [desktop/scripts/dist-mac.cjs:4, 22]().

```mermaid
graph TD
    Start(["npm run dist:mac"]) --> Check{"process.platform === 'darwin'?"}
    Check -- No --> ExitErr["Exit 1 (Mac required)"]
    Check -- Yes --> Loop["For each arch: arm64, x64"]
    
    Loop --> FetchPython["node scripts/fetch-python.cjs <arch>"]
    FetchPython --> ElectronBuilder["electron-builder --mac --<arch>"]
    ElectronBuilder --> NextArch{More arches?}
    NextArch -- Yes --> Loop
    NextArch -- No --> Complete(["Artifacts Ready"])

    Sources: [desktop/scripts/dist-mac.cjs:9-23]()
```

---

## 4. Packaging Icons and Visual Assets

AutoSwarm Desk bundles platform-specific icons to ensure native integration across taskbars, docks, and installers.

* **Windows**: Uses an ICO file configured via `build.win.icon` (`desktop/assets/icon.ico`) [desktop/package.json:111]().
* **macOS**: Uses an ICNS bundle configured via `build.mac.icon` (`desktop/packaging/icon.icns`) [desktop/package.json:119]().
* **Generation**: Icons can be regenerated via `npm run icons`, which runs `electron scripts/make-icons.cjs` [desktop/package.json:43]().

```mermaid
graph LR
    SourceImage["Source Artwork"] --> MakeIcons["scripts/make-icons.cjs"]
    MakeIcons --> WinIcon["desktop/assets/icon.ico"]
    MakeIcons --> MacIcon["desktop/packaging/icon.icns"]
    
    WinIcon --> ElectronBuilderWin["electron-builder (NSIS/ZIP)"]
    MacIcon --> ElectronBuilderMac["electron-builder (DMG/ZIP)"]

    Sources: [desktop/package.json:43, 111, 119]()
```

---

## 5. Release Workflow and Artifact Naming (`desk-release.yml`)

Automated releases are handled by `.github/workflows/desk-release.yml`, which triggers whenever a tag matching `desk-v*` is pushed [mins: .github/workflows/desk-release.yml:1-9]().

### Workflow Steps
1. **Tag Version Matching**: Validates that the git tag reference (`$GITHUB_REF_NAME`) matches the version declared in `desktop/package.json` [mins: .github/workflows/desk-release.yml:33-39]().
2. **Test and Build**: Installs dependencies (`npm ci`), runs tests (`npm test`), and packages the installer, ZIP, and update manifests via `npm run release` [mins: .github/workflows/desk-release.yml:40-43]().
3. **Draft Release Generation**: Uses GitHub CLI (`gh release create`) to publish a draft release containing binaries under `dist/release/*`, complete with bilingual installation notes [mins: .github/workflows/desk-release.yml:44-58]().

### Artifact Naming Conventions
* **Windows Installer**: `AutoSwarm-Desk-Setup.exe` (NSIS installer configured for current user installation) [desktop/package.json:130-138]().
* **Windows Portable ZIP**: `AutoSwarm-Desk-${version}-win-${arch}.zip` [desktop/package.json:129]().
* **macOS DMG/ZIP**: `AutoSwarm-Desk-${version}-mac-${arch}.dmg` / `AutoSwarm-Desk-${version}-mac-${arch}.zip` [desktop/package.json:116-124]().
* **Automatic Update Files**: `AutoSwarm-Desk-Update.exe`, its `.blockmap`, and `latest.yml` [desktop/package.json:133]() [.github/workflows/desk-release.yml:56]().

```mermaid
sequenceDiagram
    autonumber
    participant Dev as "Developer"
    participant GH as "GitHub Actions (desk-release.yml)"
    participant Builder as "electron-builder"
    participant Rel as "GitHub Release"

    Dev->>GH: "Push tag desk-v0.1.0"
    GH->>GH: "Verify tag matches package.json version"
    GH->>GH: "npm ci & npm test"
    GH->>Builder: "npm run release (build + fetch-python + nsis/zip)"
    Builder-->>GH: "Generate dist/release/* files"
    GH->>Rel: "gh release create (Draft) with assets & release notes"

    Sources: [.github/workflows/desk-release.yml:33-58]()
```

---

## Sources
* `.github/workflows/desk-release.yml` [1-59]()
* `desktop/package.json` [1-147]()
* `desktop/scripts/dist-mac.cjs` [1-24]()
* `desktop/scripts/fetch-python.cjs` [1-46]()
* `desktop/scripts/release-mac.cjs` [1-23]()

---

# Page: Testing, Tooling, and CI

# Testing, Tooling, and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/check.py](scripts/check.py)
- [src/autoswarm/_winprocess.py](src/autoswarm/_winprocess.py)
- [tests/autoswarm_test_support.py](tests/autoswarm_test_support.py)
- [tests/test_runtime.py](tests/test_runtime.py)

</details>



AutoSwarm employs a multi-layered verification strategy to guarantee correctness, process isolation, and cross-platform compatibility. The testing and tooling architecture encompasses Python unit tests, fake provider harnesses, Node.js plugin tests, distribution checks, automated download statistics pipelines, and an aggregate gate (`scripts/check.py`) that coordinates execution both locally and via GitHub Actions [scripts/check.py:1-10, tests/test_runtime.py:31-50].

Sources: `scripts/check.py:1-10`, `tests/test_runtime.py:31-50`

---

## Verification Architecture Overview

The verification stack bridges local developer workflows with automated CI gates. Local checks run through an isolated virtual environment built by `scripts/check.py`, which validates wheel compilation, CLI entry points, Python unit tests, OpenCode Node.js tests, and distribution layout [scripts/check.py:89-124].

```mermaid
graph TD
    sub5["Local Developer / CI Trigger"] --> run_checks["scripts/check.py run_checks()"]
    run_checks --> build_wheel["pip wheel --no-deps ."]
    build_wheel --> install_wheel["pip install --no-index"]
    install_wheel --> py_tests["python -m unittest discover"]
    install_wheel --> node_tests["node --test tests/test_opencode_plugin.mjs"]
    install_wheel --> dist_check["check_distribution.py"]
    
    style run_checks fill:none,stroke:#000,stroke-width:2px
    style py_tests fill:none,stroke:#000,stroke-width:2px
    style node_tests fill:none,stroke:#000,stroke-width:2px
```
*Sources: [scripts/check.py:89-124]*

---

## 6.1 Python Test Suite and Fixtures

The Python test suite verifies core runtime behavior, engine lifecycles, provider integrations, approvals, and interaction flows under `tests/`. It relies on deterministic fake provider fixtures (`fixtures/provider.py`, `conversation.py`, `http_peer.py`, and desk-native jsonl streams) to simulate agent interactions without invoking remote LLM APIs [tests/test_runtime.py:28-69]. 

To handle resource release contention—particularly on Windows where process launchers can briefly lock `runner.log` files after workers exit—test support modules like `tests/autoswarm_test_support.py` supply robust cleanup loops with bounded timeouts [tests/autoswarm_test_support.py:1-19]. Platform-specific termination paths, such as `src/autoswarm/_winprocess.py`, ensure owned process trees are cleanly reaped using native Toolhelp snapshot APIs and process handles [src/autoswarm/_winprocess.py:49-136].

For complete details on test layouts, fake fixtures, and runtime suites, see [Python Test Suite and Fixtures](#6.1).

```mermaid
graph TD
    RuntimeTests["RuntimeTests (tests/test_runtime.py)"] --> start_call["engine.start_call()"]
    start_call --> fixture_py["fixtures/provider.py"]
    RuntimeTests --> cleanup["cleanup_temporary() (autoswarm_test_support.py)"]
    cleanup --> winprocess["stop_tree() (_winprocess.py)"]
    
    style RuntimeTests fill:none,stroke:#000,stroke-width:2px
    style fixture_py fill:none,stroke:#000,stroke-width:2px
    style winprocess fill:none,stroke:#000,stroke-width:2px
```
*Sources: [tests/test_runtime.py:28-52], [tests/autoswarm_test_support.py:1-19], [src/autoswarm/_winprocess.py:71-136]*

Sources: `tests/test_runtime.py:28-69`, `tests/autoswarm_test_support.py:1-19`, `src/autoswarm/_winprocess.py:49-136`

---

## 6.2 Build Checks and Distribution Validation

The package verification gate is encapsulated in `scripts/check.py`, which sets up an isolated temporary virtual environment, compiles a binary wheel, installs it locally, executes the CLI binary (`autoswarm`), runs `unittest` discovery, runs Node.js test scripts (`tests/test_opencode_plugin.mjs`), and invokes `scripts/check_distribution.py` to confirm entry points and script packaging [scripts/check.py:89-121]. 

Additionally, `scripts/check.py` supports repository hook installations (`--install-hook`) and pre-push validation (`--pre-push`) to ensure code pushed to remotes satisfies all local test conditions [scripts/check.py:34-77, 134-138]. Remote CI execution replicates this matrix across supported operating systems and Python versions via GitHub Actions workflow definitions (`ci.yml`).

For full documentation on build validation steps and CI matrix definitions, see [Build Checks and Distribution Validation](#6.2).

Sources: `scripts/check.py:34-138`

---

## 6.3 Download Statistics Pipeline

AutoSwarm tracks installation metrics and package usage through an automated pipeline centered around `scripts/collect_downloads.py`. This script handles metric fetching, data merging, output generation, baseline JSON structures, and badge generation, updating the dedicated `download-stats` branch schema securely via GitHub Actions workflows (`download-statistics` workflow).

For detailed information on metrics collection, merge logic, and branch schemas, see [Download Statistics Pipeline](#6.3).

Sources: `scripts/check.py:1-10`

---

# Page: Python Test Suite and Fixtures

# Python Test Suite and Fixtures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/autoswarm/providers.py](src/autoswarm/providers.py)
- [src/autoswarm/setup.py](src/autoswarm/setup.py)
- [tests/desk/test_desk.py](tests/desk/test_desk.py)
- [tests/fixtures/desk-native/codex.jsonl](tests/fixtures/desk-native/codex.jsonl)
- [tests/fixtures/provider.py](tests/fixtures/provider.py)
- [tests/test_interactions.py](tests/test_interactions.py)
- [tests/test_new_providers.py](tests/test_new_providers.py)
- [tests/test_runtime.py](tests/test_runtime.py)

</details>



## Purpose and Scope
This page details the Python test suite and fixtures layout for AutoSwarm. It covers the organization of the `tests/` directory, the controllable fake provider implementation (`tests/fixtures/provider.py`), JSON-RPC stream captures (`tests/fixtures/desk-native/codex.jsonl`), and key test suites including runtime execution, new provider discovery, interactions/approvals, and desk projection checks.

Sources: `[tests/test_runtime.py:1-501](), [tests/fixtures/provider.py:1-343](), [tests/desk/test_desk.py:1-102]()`

---

## 1. Test Suite Directory Layout and Organization
The verification architecture under `tests/` isolates unit logic, native protocol validation, and desk projections without invoking external LLM models. Fake binary subprocesses simulate agent behaviors deterministically.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
      A["Runtime Execution Suite"]
      B["Provider Launch & Bridge Suite"]
      C["Interactions & Approvals Suite"]
      D["Desk-Native Projection Suite"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
      E["tests/test_runtime.py::RuntimeTests"] -->|uses| F["tests/fixtures/provider.py"]
      G["tests/test_new_providers.py::ProviderLaunchTests"] -->|tests| H["autoswarm.nanobot::bridge_command"]
      I["tests/test_interactions.py::InteractionTests"] -->|uses| J["autoswarm.native::Native"]
      K["tests/desk/test_desk.py::DeskTests"] -->|parses| L["tests/fixtures/desk-native/codex.jsonl"]
    end

    A --> E
    B --> G
    C --> I
    D --> K
```
*Sources: `[tests/test_runtime.py:1-48](), [tests/test_new_providers.py:1-30](), [tests/test_interactions.py:24-55](), [tests/desk/test_desk.py:14-21]()`*

---

## 2. Fake Provider Fixtures (`fixtures/provider.py`)
To prevent network dependence and test cross-platform execution reliably, `tests/fixtures/provider.py` acts as a mock CLI peer for all supported binary adapters (`codex`, `claude-code`, `cursor`, `copilot`, `muse`, `codebuddy`, `hermes`, `nanobot`, `dsh`, `grok`, `kimi`, `opencode`).

```mermaid
graph TD
    subgraph CodeEntitySpace["Code Entity Space"]
      CLI["sys.argv[1:] parsing"] --> P["prepare() function"]
      P -->|prompt == hold:| H["Write start marker and sleep"]
      P -->|standard prompt| C["content() resolution"]
      C --> F["finished() emission"]
      F -->|codex| E1["emit item/completed JSON-RPC"]
      F -->|opencode| E2["BaseHTTPRequestHandler JSON/SSE server"]
    end
```
*Sources: `[tests/fixtures/provider.py:15-156]()`*

- **CLI Initialization**: `tests/fixtures/provider.py` inspects `sys.argv` to determine the active provider and processes selection traces `[tests/fixtures/provider.py:15-35]()`.
- **Prompt Gates & Holds**: `prepare(prompt)` supports gating execution on file existence (`gate:`) or holding processes open (`hold:`) for cancellation and timeout tests `[tests/fixtures/provider.py:44-60]()`.
- **OpenCode HTTP Server**: For `opencode`, the script embeds an HTTP server handling `/global/health`, `/doc`, `/provider`, `/config`, and Server-Sent Events (SSE) on `/event` `[tests/fixtures/provider.py:91-156]()`.

Sources: `[tests/fixtures/provider.py:1-156]()`

---

## 3. Runtime & New Provider Suites (`test_runtime.py`, `test_new_providers.py`)

### Runtime Tests (`RuntimeTests`)
`RuntimeTests` initializes a temporary `Records` workspace, populates `config.json` with fake provider paths pointing to `fixtures/provider.py`, and validates call lifecycles.
- **Unicode & Native Session Preservation**: `test_all_providers_preserve_unicode_and_native_session` confirms that non-ASCII prompts (`第一行... 🐝`) and session identifiers remain intact across turns and resumes `[tests/test_runtime.py:54-69]()`.
- **Optional Stdio/SSE Capture**: `test_optional_capture_covers_stdio_and_sse_without_changing_results` verifies that enabling `events.capture` writes `events.jsonl` traces without altering execution results `[tests/test_runtime.py:70-84]()`.
- **Contention Handling**: `test_resume_tolerates_dispatch_bookkeeping_contention` patches `autoswarm.platform.session_lease` to raise `SwarmError("session_busy", ...)` and asserts that resume operations recover correctly `[tests/test_runtime.py:112-128]()`.

Sources: `[tests/test_runtime.py:31-134]()`

### New Provider Launch Tests (`ProviderLaunchTests`)
`ProviderLaunchTests` verifies fallback discovery, skill directory path expansions, and nanobot Python override logic.
- **Skill Home Resolution**: `test_kimi_skill_respects_native_home_and_defaults` checks `KIMI_CODE_HOME` environment overrides and default `~/.kimi-code/skills/autoswarm` paths `[tests/test_new_providers.py:28-40]()`.
- **Isolated Nanobot Execution**: `test_nanobot_uses_its_native_python_and_never_resolves_venv_symlink` validates `bridge_command()` mapping for python interpreter resolution `[tests/test_new_providers.py:85-94]()`.

Sources: `[tests/test_new_providers.py:27-122]()`

---

## 4. Interactions and Approvals Suite (`test_interactions.py`)
`InteractionTests` exercises the bidirectional JSON-RPC wire protocol, permission handling, user question elicitation, and cancellation recovery.

```mermaid
graph TD
    subgraph CodeEntitySpace["Code Entity Space"]
      IT["InteractionTests.native()"] --> TS["Write task.json & handle.json"]
      TS --> N["autoswarm.native::Native"]
      N -->|feed JSON-RPC| F["Native.feed()"]
      F --> AP["autoswarm.approvals.pending()"]
      AP --> AW["autoswarm.approvals.answer()"]
      AW --> W["Native stdin pipe validation"]
    end
```
*Sources: `[tests/test_interactions.py:41-58](), [tests/test_interactions.py:81-123]()`*

- **Codex User Input Elicitation**: `test_codex_answers_preserve_native_ids_and_unicode` simulates `item/tool/requestUserInput` and verifies that responses containing Unicode characters are correctly serialized back to the native stdin pipe `[tests/test_interactions.py:113-123]()`.
- **Claude Code Permission Interception**: `test_claude_question_is_not_permission_and_keeps_original_input` ensures that `AskUserQuestion` control requests trigger an `answer_required` exception rather than a standard permission allow/deny decision `[tests/test_interactions.py:124-136]()`.

Sources: `[tests/test_interactions.py:24-152]()`

---

## 5. Desk Projection and JSONL Streams (`test_desk.py`)
`DeskTests` validates the read-only projection layer used by AutoSwarm Desk (`src/autoswarm/desk/watch.py`), ensuring that desk sca

---

# Page: Build Checks and Distribution Validation

# Build Checks and Distribution Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [scripts/check_distribution.py](scripts/check_distribution.py)
- [scripts/live_claude_return.py](scripts/live_claude_return.py)
- [tests/test_approvals.py](tests/test_approvals.py)
- [tests/test_checks.py](tests/test_checks.py)

</details>



## Purpose and Scope
This section details the verification strategy, build gating mechanisms, and distribution validation scripts used to ensure the reliability and correctness of AutoSwarm across different operating systems and Python runtimes. It covers the aggregate local check gate (`scripts/check.py`), post-install distribution validation (`scripts/check_distribution.py`), live streaming smoke tests, and the continuous integration workflow matrix (`.github/workflows/ci.yml`).

---

## 1. Aggregate Local Gate and Pre-Push Hooks (`scripts/check.py`)

The local verification pipeline is controlled by `scripts/check.py` (and tested via `tests/test_checks.py`), which acts as an aggregate gate for all code changes. Before any push or commit is finalized, the check script verifies git workspace cleanliness, runs unit test suites, and validates that hooks are installed correctly without interfering with custom configurations.

The gate protects against dirty checkouts, environmental pollution (ensuring internal testing flags like `CODEX_THREAD_ID` and `AUTOSWARM_PARENT` do not leak into the test harness), and out-of-sync code states.

```mermaid
graph TD
    sub0["Natural Language Space: Pre-Push Hook"] -->|Triggers| sub1["Code Entity Space: check.py"]
    sub1 -->|Calls| sub2["function: validate_push"]
    sub1 -->|Calls| sub3["function: run_checks"]
    sub3 -->|Executes| sub4["class: CheckTests"]
    
    style sub0 fill:none,stroke:#333,stroke-width:2px
    style sub1 fill:none,stroke:#333,stroke-width:2px
```
*Diagram 1: Bridging pre-push workflow validation to `scripts/check.py` and `tests/test_checks.py` functions.*

Sources: `scripts/check.py`, `tests/test_checks.py` [.github/workflows/ci.yml:25-26]()

---

## 2. Wheel and Entrypoint Validation (`scripts/check_distribution.py`)

To verify that AutoSwarm functions correctly when packaged and installed outside of the development source tree, `scripts/check_distribution.py` performs rigorous black-box testing against built distributions or CLI entrypoints. 

The script executes the following lifecycle validations in an isolated temporary directory:
1. Initializes an independent `AUTOSWARM_HOME` state directory with mocked provider configurations mapping to `tests/fixtures/provider.py` [scripts/check_distribution.py:24-30]().
2. Invokes CLI commands (`autoswarm run`, `autoswarm resume`, `autoswarm config`, `autoswarm approve`) via subprocesses to test end-to-end agent invocation and state transitions [scripts/check_distribution.py:33-62]().
3. Tests skill installation and validates generated reference assets (`SKILL.md`, `references/setup.md`, `references/models.md`, `references/interactions.md`, `references/agent-capabilities.md`) [scripts/check_distribution.py:63-68]().
4. Re-invokes tools using the installed Skill's own launcher and probes agent capability health via `autoswarm doctor` [scripts/check_distribution.py:70-75]().
5. Validates native question answering flows and interactive message routing with mock conversational fixtures [scripts/check_distribution.py:76-100]().

```mermaid
graph TD
    A["TemporaryDirSetup"] -->|WriteConfig| B["InitializeState"]
    B -->|InvokeCLI| C["autoswarm run / resume"]
    C -->|VerifyApprovals| D["autoswarm approve / wait"]
    D -->|TestSetup| E["autoswarm setup --skill-dir"]
    E -->|CheckReferences| F["Verify SKILL.md and references/"]
    F -->|ProbeDoctor| G["autoswarm doctor --probe"]

    style A fill:none,stroke:#333,stroke-width:2px
    style B fill:none,stroke:#333,stroke-width:2px
    style C fill:none,stroke:#333,stroke-width:2px
    style D fill:none,stroke:#333,stroke-width:2px
    style E fill:none,stroke:#333,stroke-width:2px
    style F fill:none,stroke:#333,stroke-width:2px
    style G fill:none,stroke:#333,stroke-width:2px
```
*Diagram 2: Distribution validation execution flow in `scripts/check_distribution.py`.*

Sources: `scripts/check_distribution.py`

---

## 3. Live Smoke Scripts and Integration Tests

In addition to static and unit verifications, AutoSwarm includes live smoke scripts such as `scripts/live_claude_return.py`. These scripts observe real asynchronous agent hooks (e.g., Claude's `asyncRewake` hook) within isolated streaming sessions. 

The live smoke script:
- Spawns an isolated `claude` subprocess with stream-json formatting enabled [scripts/live_claude_return.py:46]().
- Configures workspace settings and manages environment variables to prevent test leakage [scripts/live_claude_return.py:29-42]().
- Intercepts streaming assistant outputs and verifies asynchronous task re-awakening and completion return codes [scripts/live_claude_return.py:47-96]().

Sources: `scripts/live_claude_return.py`

---

## 4. Continuous Integration Matrix (`.github/workflows/ci.yml`)

The GitHub Actions workflow configuration defined in `.github/workflows/ci.yml` enforces automated build verification across multiple operating systems and Python runtimes on every pull request and push to `main` [.github/workflows/ci.yml:3-16]().

### Matrix Job Configuration
- **Operating Systems (`os`)**: `ubuntu-latest`, `macos-latest`, `windows-latest` [.github/workflows/ci.yml:15]()
- **Python Versions (`python`)**: `"3.10"`, `"3.12"` [.github/workflows/ci.yml:16]()
- **Node Environment**: Node version `20` (supporting Electron and Desk tooling tests) [.github/workflows/ci.yml:22-24]()
- **Execution Step**: Executes the shared local gate command `python scripts/check.py` [.github/workflows/ci.yml:25-26]()

Sources: `.github/workflows/ci.yml`

---

# Page: Download Statistics Pipeline

# Download Statistics Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/desk-release.yml](.github/workflows/desk-release.yml)
- [.github/workflows/download-statistics.yml](.github/workflows/download-statistics.yml)
- [docs/download-statistics-baseline.json](docs/download-statistics-baseline.json)
- [docs/download-statistics.md](docs/download-statistics.md)
- [scripts/collect_downloads.py](scripts/collect_downloads.py)
- [tests/test_download_statistics.py](tests/test_download_statistics.py)

</details>



## Purpose and Scope

The Download Statistics Pipeline is a self-contained acquisition metrics archival system for `HKUDS/AutoSwarm`. It tracks daily repository clone traffic and release asset downloads independently of the core agent runtime. The pipeline requires no external database or server, executing via Python standard library scripts (`scripts/collect_downloads.py`) orchestrated by a weekly GitHub Actions workflow (`.github/workflows/download-statistics.yml`). Captured data is persisted exclusively to a dedicated git branch (`download-stats`) as JSON history, badge assets, and a rendered summary report.

Sources: [docs/download-statistics.md:1-4](), [scripts/collect_downloads.py:1-3]()

---

## Pipeline Architecture and Data Flow

The collection pipeline queries the GitHub REST API for clone statistics and release asset counters, merges these metrics against durable historical state or a baseline snapshot, and computes aggregate metrics and badge payloads.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        S1["ScheduledWorkflowTrigger"] --> S2["FetchHistoricalState"]
        S2 --> S3["QueryGitHubTrafficAPI"]
        S3 --> S4["MergeAndDeduplicateMetrics"]
        S4 --> S5["PublishToStatisticsBranch"]
    end

    subgraph "CodeEntitySpace"
        C1[".github/workflows/download-statistics.yml"] --> C2["git_fetch_or_baseline"]
        C2 --> C3["scripts/collect_downloads.py::fetch_snapshot"]
        C3 --> C4["scripts/collect_downloads.py::merge_history"]
        C4 --> C5["scripts/collect_downloads.py::outputs"]
    end

    S1 --- C1
    S2 --- C2
    S3 --- C3
    S4 --- C4
    S5 --- C5
```
*Diagram 1: Natural Language to Code Entity Mapping for the Statistics Pipeline*

Sources: [docs/download-statistics.md:13-20](), [scripts/collect_downloads.py:64-117](), [.github/workflows/download-statistics.yml:1-61]()

---

## Collector Script Implementation (`scripts/collect_downloads.py`)

The core collection logic is implemented in `scripts/collect_downloads.py` using only Python standard library modules (`urllib.request`, `json`, `datetime`, etc.). 

### Key Functions and Data Handling

- **`timestamp(value)` & `count(value)`**: Ensure strict data validation, parsing ISO 8601 timestamps into UTC `datetime` objects [scripts/collect_downloads.py:20-31]() and validating that GitHub counters are non-negative integers [scripts/collect_downloads.py:27-30]().
- **`request_json(path, token)`**: Issues authenticated HTTP requests to `https://api.github.com` with the required `Accept: application/vnd.github+json` header and custom `User-Agent` [scripts/collect_downloads.py:33-50]().
- **`pages(path, token)`**: Handles GitHub REST API pagination (up to 100 items per page) to retrieve comprehensive lists of releases and release assets [scripts/collect_downloads.py:52-62]().
- **`fetch_snapshot(repository, token)`**: Gathers repository clone traffic (`/traffic/clones?per=day`) and filters out draft releases while paginating through release assets [scripts/collect_downloads.py:64-77]().
- **`merge_history(history, snapshot, since)`**: Merges incoming snapshot records with existing historical JSON data. It prevents duplicate counting across overlapping 14-day API windows, retains historical daily rows, and preserves baseline offsets for release assets [scripts/collect_downloads.py:79-117]().
- **`asset_kind(name)`**: Categorizes release assets into standard downloads, AutoSwarm Desk installers, automatic update binaries (`AutoSwarm-Desk-Update.exe`), and update metadata (`latest.yml`, `.blockmap`) to separate user-initiated downloads from background auto-update mechanisms [scripts/collect_downloads.py:120-128]().
- **`totals(history)` & `outputs(history)`**: Calculate aggregate clone metrics, identify missing date gaps in the rolling window [scripts/collect_downloads.py:134-151](), and format Shields.io compatible badge JSON payloads [scripts/collect_downloads.py:154-226]().

```mermaid
graph TD
    subgraph "CollectorExecutionFlow"
        F1["scripts/collect_downloads.py::fetch_snapshot"] --> F2["scripts/collect_downloads.py::request_json"]
        F1 --> F3["scripts/collect_downloads.py::pages"]
        F2 --> F4["GitHubRESTAPI"]
        F3 --> F4
        F4 --> F5["scripts/collect_downloads.py::merge_history"]
        F5 --> F6["scripts/collect_downloads.py::totals"]
        F6 --> F7["scripts/collect_downloads.py::outputs"]
    end
```
*Diagram 2: Collector Script Function Call Hierarchy*

Sources: [scripts/collect_downloads.py:1-226]()

---

## Schema and Baseline Storage (`download-stats` Branch)

The pipeline preserves its historical state across runs by committing output files to the `download-stats` branch. 

### Schema Version 1 Format (`history.json`)
The durable history format adheres to schema version 1, containing repository metadata, counting start date, collection timestamps, daily clone records, and tracked release assets:
- `schema_version`: Set to `1` [scripts/collect_downloads.py:84]()
- `repository`: Canonical owner/name format (`HKUDS/AutoSwarm`) [scripts/collect_downloads.py:81]()
- `since`: ISO date representing the start of data accumulation (`2026-10-10`) [docs/download-statistics.md:3](), [docs/download-statistics-baseline.json:64]()
- `clones`: Map of UTC ISO date strings to object entries containing `count` and `uniques` [scripts/collect_downloads.py:98-100]()
- `release_assets`: Map of asset IDs tracking file `name`, tag, creation timestamp, download `count`, `baseline` offset, and present status [scripts/collect_downloads.py:101-115]()

For the initial run where no `download-stats` branch exists, the pipeline loads `docs/download-statistics-baseline.json` as the foundational history record [docs/download-statistics-baseline.json:1-66](), [.github/workflows/download-statistics.yml:39]().

Sources: [docs/download-statistics.md:3-11](), [docs/download-statistics-baseline.json:1-66](), [scripts/collect_downloads.py:79-117]()

---

## GitHub Actions Workflow and Security (`download-statistics.yml`)

Automation is managed via `.github/workflows/download-statistics.yml` [,.github/workflows/download-statistics.yml:1-62]().

### Trigger and Concurrency
- **Schedule**: Executes automatically every Sunday at `03:17 UTC` (`cron: '17 3 * * 0'`) [,.github/workflows/download-statistics.yml:4-5]().
- **Manual Dispatch**: Supports `workflow_dispatch` for on-demand execution [,.github/workflows/download-statistics.yml:6]().
- **Repository Restriction**: Restricted strictly to the canonical repository (`github.repository == 'HKUDS/AutoSwarm'`) to prevent forks from inflating telemetry [,.github/workflows/download-statistics.yml:17]().
- **Concurrency Group**: Serialized under `group: download-statistics` with `cancel-in-progress: false` [,.github/workflows/download-statistics.yml:11-13]().

### Authentication and Secrets
Traffic statistics require elevated repository read permissions. The workflow reads a fine-grained GitHub token stored in the repository secret `AUTOSWARM_TRAFFIC_TOKEN` (falling back to legacy `TRAFFIC_TOKEN`) [,.github/workflows/download-statistics.yml:43-44](). The required scopes for the token are repository **Administration: read** and **Contents: read** [docs/download-statistics.md:15]().

Sources: [docs/download-statistics.md:13-22](), [.github/workflows/download-statistics.yml:1-61]()

---

## Badges and Reporting

Following successful collection and merging, the pipeline generates four primary artifacts published to the root of the `download-stats` branch:
1. `history.json`: The complete cumulative state database [docs/download-statistics.md:19]().
2. `README.md`: Rendered markdown summary of download metrics and data freshness [docs/download-statistics.md:19]().
3. `clones-badge.json`: Shields.io endpoint badge payload for repository clones [docs/download-statistics.md:35]().
4. `release-downloads-badge.json`: Shields.io endpoint badge payload for release asset downloads [docs/download-statistics.md:35]().

Badges use labels formatted as `clones since 2026-10-10` and `Release downloads since 2026-10-10` to clearly bound the metrics [docs/download-statistics.md:35]().

Sources: [docs/download-statistics.md:33-36](), [scripts/collect_downloads.py:154-226]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/architecture.md](docs/architecture.md)
- [src/autoswarm/assets/references/setup.md](src/autoswarm/assets/references/setup.md)
- [src/autoswarm/assets/skill-template.md](src/autoswarm/assets/skill-template.md)
- [tests/test_runtime.py](tests/test_runtime.py)

</details>



## Purpose and Scope

This page defines AutoSwarm-specific technical terms, bridging natural language concepts used in user guides and agent prompts to their exact implementations, classes, functions, and data paths in the codebase. It serves as a reference for developers working on the `autoswarm` core (`src/autoswarm/`) and AutoSwarm Desk (`src/autoswarm/desk/`).

Sources: [docs/architecture.md:1-43]()

---

## Core Architecture & Identity

### Host
The primary AI coding agent (e.g., Claude Code, Codex, Cursor, Kimi Code) that acts as the user's entry point, orchestrating subtasks, delegating to collaborators, and synthesizing results.
* **Code Implementation**: Represented dynamically via runtime invocation environments and bound through launcher configurations.
* **Sources**: [docs/architecture.md:1-5]()

### Collaborator / Provider
An individual AI agent product invoked by the host to perform parallel or specialized subtasks. AutoSwarm supports a wide range of providers managed through canonical names and aliases.
* **Code Implementation**: Defined in `src/autoswarm/providers.py` via `BINARIES` and `ACP_PROVIDERS`.
* **Sources**: [tests/test_runtime.py:17-21](), [docs/architecture.md:3-4]()

### Skill
The Markdown-based plug-in package (`assets/skill-template.md`) installed into a host's skill directory (e.g., `~/.claude/skills/autoswarm`) that teaches the host how to invoke the AutoSwarm CLI and coordinate subtasks.
* **Code Implementation**: `src/autoswarm/assets/skill-template.md`, installed via `src/autoswarm/setup.py`.
* **Sources**: [src/autoswarm/assets/skill-template.md:1-40](), [docs/architecture.md:9-11]()

### Call ID (`call_id`)
A unique string identifier generated for every independent execution task instance or turn. It isolates state across runs and resumes.
* **Code Implementation**: `engine.start_call()` and `Records.call()`.
* **Sources**: [tests/test_runtime.py:49-52](), [docs/architecture.md:44-52]()

### Records
The file-backed state storage class (`Records`) that manages task directories, configuration persistence, logs, and metadata under `AUTOSWARM_HOME` using atomic file writes (`os.replace`).
* **Code Implementation**: `src/autoswarm/records.py` (`Records` class).
* **Sources**: [tests/test_runtime.py:18-36](), [docs/architecture.md:18-18]()

---

## Execution, Concurrency & Transport

### Native Session (`native_session_id`)
The underlying provider's internal session or transcript identifier (e.g., fixture session ID, Claude session) preserved across resumed turns to maintain conversational context.
* **Code Implementation**: Returned in task result dictionaries and tracked in `engine.py`.
* **Sources**: [tests/test_runtime.py:54-69](), [docs/architecture.md:46-48]()

### ACP (Agent Client Protocol)
A JSON-RPC over wire protocol adapter layer enabling two-way communication, approvals, and question relays between AutoSwarm and supporting agents (such as Kimi, Hermes, DSH, and Grok).
* **Code Implementation**: `src/autoswarm/acp.py` and `src/autoswarm/native.py`.
* **Sources**: [docs/architecture.md:13-13](), [src/autoswarm/assets/references/setup.md:25-28]()

### Dispatch Lock
A concurrency control primitive using file locking (`flock` or byte-range locks) to prevent race conditions or duplicate execution during session lease acquisition and runner bookkeeping.
* **Code Implementation**: `src/autoswarm/platform.py` (`session_lease`, `dispatch.lock`).
* **Sources**: [tests/test_runtime.py:112-128](), [docs/architecture.md:18-18]()

### Baseline
The reference configuration or initial system state against which updates, model selections, and adapter verifications are evaluated.
* **Code Implementation**: Maintained in `home/config.json` via `Records.config()`.
* **Sources**: [tests/test_runtime.py:35-36](), [src/autoswarm/assets/references/setup.md:21-22]()

---

## Messaging, Coordination & Permissions

### Delivery Receipt (`delivery.json`)
A structured confirmation artifact stored within a call directory confirming that a directed peer message or interrupt was successfully delivered and acknowledged.
* **Code Implementation**: `src/autoswarm/messages.py` and `src/autoswarm/hosts.py`.
* **Sources**: [docs/architecture.md:15-17]()

### Turn Steering (`resume`)
The action of continuing an existing agent conversation turn with follow-up instructions without discarding the prior native session history.
* **Code Implementation**: `engine.resume()` in `src/autoswarm/engine.py`.
* **Sources**: [tests/test_runtime.py:62-68](), [docs/architecture.md:50-51]()

### Controller ID (`controller_id`)
An identifier representing the host control plane or session controller, passed globally via `--controller <id>` when the calling host lacks an independent session identity.
* **Code Implementation**: Handled in command-line argument parsing (`src/autoswarm/cli.py`) and message routing (`src/autoswarm/messages.py`).
* **Sources**: [src/autoswarm/assets/skill-template.md:37-37]()

### Access Mode
Permission and tool isolation levels restricting what actions or files an executing collaborator can access.
* **Code Implementation**: `src/autoswarm/permissions.py`.
* **Sources**: [docs/architecture.md:35-36]()

---

## Interactions, Approvals & Diagnostics

### Approval Required (`approval_required`)
A suspended workflow state where an agent operation or tool execution requires explicit user or parent permission before proceeding, recorded via `resolution.json`.
* **Code Implementation**: `src/autoswarm/approvals.py`.
* **Sources**: [docs/architecture.md:14-14](), [src/autoswarm/assets/references/setup.md:10-10]()

### Interaction Required (`interaction_required`) & Elicitation
A state where an agent prompts the user or host with questions, plan confirmations, or forms requiring schema validation and an `answer` flow.
* **Code Implementation**: `src/autoswarm/interactions.py`.
* **Sources**: [docs/architecture.md:14-15]()

### Probe
A diagnostic check performed to verify that a provider's CLI, model access, and native resume capabilities are fully functional.
* **Code Implementation**: `doctor.probe()` in `src/autoswarm/doctor.py`.
* **Sources**: [tests/test_runtime.py:20-21](), [src/autoswarm/assets/references/setup.md:10-10]()

### Doctor
A diagnostic subcommand and module that inspects system dependencies, skill installations, and provider health.
* **Code Implementation**: `src/autoswarm/doctor.py` (`autoswarm doctor`).
* **Sources**: [tests/test_runtime.py:20-21](), [src/autoswarm/assets/references/setup.md:40-41]()

### Desk Lens
A real-time stream and event parser in the AutoSwarm Desk backend that monitors process execution, stdout/stderr streams, and native session histories for UI rendering.
* **Code Implementation**: `src/autoswarm/desk/lens.py`, `src/autoswarm/desk/streams.py`, and `src/autoswarm/desk/watch.py`.
* **Sources**: [docs/architecture.md:28-28]()

---

## System Architecture Mapping (Natural Language Space to Code Entity Space)

The following diagrams bridge high-level natural language concepts to their precise implementation classes and functions across the codebase.

### Diagram 1: Core Execution & Storage Entities

```mermaid
graph TD
    UserPrompt["Natural Language Task"] --> CLI["cli.py (Command Parser)"]
    CLI --> Engine["engine.py (start_call / resume)"]
    Engine --> RecordsClass["records.py (Records Class)"]
    Engine --> Runner["runner.py (Independent Process)"]
    Runner --> ProviderAdapter["providers.py / native.py (ACP & Binaries)"]

    subCodeEntitySpace["Code Entity Space"]
    Engine --> RecordsClass
    RecordsClass --> StateDir["AUTOSWARM_HOME/state/"]
    Runner --> DispatchLock["platform.py (session_lease)"]
```
Sources: [docs/architecture.md:7-20](), [tests/test_runtime.py:35-52]()

### Diagram 2: Coordination, Approvals & Diagnostics Entities

```mermaid
graph TD
    AgentEvent["Agent Interruption / Question"] --> Interactions["interactions.py (Interaction Flow)"]
    AgentEvent --> Approvals["approvals.py (approval_required)"]
    AgentEvent --> Messages["messages.py (Delivery Receipts)"]
    
    Diagnostics["Health / Setup Check"] --> Doctor["doctor.py (probe)"]
    Diagnostics --> Skills["skills.py (Skill Verification)"]
    
    DeskUI["Desktop App UI"] --> DeskLens["desk/lens.py & desk/watch.py"]

    subcode["Code Entity Space"]
    Approvals --> ResJSON["resolution.json"]
    Messages --> DelJSON["delivery.json"]
    Doctor --> ProbeFunc["probe()"]
```
Sources: [docs/architecture.md:13-20](), [src/autoswarm/assets/references/setup.md:40-42]()