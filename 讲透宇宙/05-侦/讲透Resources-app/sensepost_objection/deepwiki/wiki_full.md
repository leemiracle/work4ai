# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.python-version](.python-version)
- [LICENSE](LICENSE)
- [MANIFEST.in](MANIFEST.in)
- [Makefile](Makefile)
- [README.md](README.md)
- [images/api.png](images/api.png)
- [images/objection.png](images/objection.png)
- [objection/__init__.py](objection/__init__.py)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



This document provides an introduction to `objection`, a runtime mobile exploration toolkit powered by [Frida](https://www.frida.re/). This overview summarizes its core purpose, key features, installation instructions, and high-level architecture. For setup instructions and project organization, refer to the child pages: [Getting Started](#1.1) and [Project Structure](#1.2).

## What is objection?

`objection` is a runtime mobile exploration toolkit designed to help security researchers, penetration testers, and developers assess the security posture of mobile applications without requiring a jailbroken or rooted device. Built on top of Frida, `objection` provides an interactive command-line interface with a comprehensive set of commands for inspecting, manipulating, and instrumenting mobile applications at runtime.

Sources: [README.md:1-4](), [pyproject.toml:5-13]()

## Key Features

`objection` offers a wide range of runtime exploration capabilities for both iOS and Android applications:

```mermaid
graph TD
    subgraph "Core Capabilities"
        A["Mobile Application Analysis"]
        B["Runtime Manipulation"]
        C["Security Bypass"]
        D["File System Operations"]
        E["Memory & Heap Operations"]
    end

    subgraph "Platform Specific"
        AA["Android Exploration"]
        II["iOS Exploration"]
    end

    subgraph "Android Features"
        AR["Root Detection Bypass"]
        AS["SSL Pinning Bypass"]
        AI["Intent Launching"]
        AK["Keystore Operations"]
        AU["UI Interaction"]
    end

    subgraph "iOS Features"
        IJ["Jailbreak Detection Bypass"]
        IS["SSL Pinning Bypass"]
        IK["Keychain Operations"]
        IB["Binary Analysis"]
        IC["Crypto Monitoring"]
    end

    A --> AA
    A --> II
    B --> AA
    B --> II
    C --> AA
    C --> II
    D --> AA
    D --> II
    E --> AA
    E --> II

    AA --> AR
    AA --> AS
    AA --> AI
    AA --> AK
    AA --> AU

    II --> IJ
    II --> IS
    II --> IK
    II --> IB
    II --> IC
```

Key features include:
- **File System Operations**: Inspect and interact with application sandboxes.
- **Security Bypasses**: Bypass SSL pinning and root/jailbreak detection mechanisms.
- **Credential Access**: Dump and manage keychain items and keystore entries.
- **Memory Operations**: Perform memory dumps, pattern searches, and binary patching.
- **Heap Exploration**: Inspect and manipulate live objects on the heap.
- **UI Interaction**: Capture screenshots and bypass secure screen flags.

Sources: [README.md:12-18](), [pyproject.toml:13]()

## High-Level Architecture

`objection` uses a client-server architecture where the Python-based CLI host communicates with a TypeScript-based Frida agent injected into the target process via an RPC bridge.

Title: Objection Architecture and Code Entities
```mermaid
graph LR
    subgraph "Host Computer (Python CLI)"
        CLI["CLI EntryPoint<br/>objection.console.cli:cli"]
        Commands["Command System<br/>objection.console.commands"]
        ApiState["State & API Layer<br/>objection.state"]
    end
    
    subgraph "Mobile Device (Frida Agent)"
        FridaAgent["Frida Agent Bundle<br/>agent/src/index.ts"]
        RpcExports["RPC Exports<br/>agent/src/rpc.ts"]
        TargetApp["Target Mobile Application"]
    end
    
    CLI --> Commands
    Commands --> ApiState
    ApiState -->|"Frida RPC / Interceptor"| FridaAgent
    FridaAgent --> RpcExports
    RpcExports --> TargetApp
```

The high-level system comprises:
1. **Python CLI Package (`objection/`)**: Handles user interaction, REPL command parsing, state management, and API endpoints via Flask.
2. **TypeScript Frida Agent (`agent/`)**: Compiled into `agent.js` and injected into the target process to execute runtime hooks, memory scans, and heap inspections.
3. **RPC Bridge**: Connects host commands to agent-side exports (`rpc.exports`) for seamless bidirectional execution.

For detailed breakdown, see [Project Structure](#1.2) and [System Architecture](#2).

Sources: [pyproject.toml:47-48](), [pyproject.toml:62]()

## Installation and Requirements

`objection` requires **Python >=3.11** and can be installed from PyPI using `pip`:

```bash
pip3 install objection
```

To update an existing installation:

```bash
pip3 install --upgrade objection
```

### Core Dependencies

| Package | Version Requirement | Role in Codebase |
|---------|---------------------|------------------|
| `click` | `>=8.2.0` | CLI command parsing & routing [pyproject.toml:21-21]() |
| `frida` | `>=16.0.0` | Core instrumentation engine [pyproject.toml:24-24]() |
| `frida-tools` | `>=10.0.0` | Frida CLI utilities [pyproject.toml:25-25]() |
| `prompt-toolkit` | `>=3.0.30,<4.0.0` | Interactive REPL interface [pyproject.toml:28-28]() |
| `Flask` | `>=3.0.0` | HTTP API server layer [pyproject.toml:23-23]() |
| `tabulate` | `>=0.9.0` | Table output formatting [pyproject.toml:33-33]() |

Sources: [pyproject.toml:10](), [pyproject.toml:20-34](), [README.md:22-26]()

## Setup and Project Organization

For detailed guides on setting up your development environment, building assets via `pyproject.toml` [pyproject.toml:1-70]() and `Makefile` [Makefile:1-21](), and understanding the monorepo layout (`objection/` vs `agent/`), see the child pages:
- [Getting Started](#1.1)
- [Project Structure](#1.2)

Sources: [pyproject.toml:1-70](), [Makefile:1-21]()

## License

`objection` is licensed under the GNU General Public License v3 (GPL-3.0). See the `LICENSE` file for details.

Sources: [LICENSE:1-674](), [README.md:29-30]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.python-version](.python-version)
- [LICENSE](LICENSE)
- [MANIFEST.in](MANIFEST.in)
- [Makefile](Makefile)
- [README.md](README.md)
- [agent/package-lock.json](agent/package-lock.json)
- [agent/package.json](agent/package.json)
- [agent/src/ios/userinterface.ts](agent/src/ios/userinterface.ts)
- [agent/tsconfig.json](agent/tsconfig.json)
- [images/api.png](images/api.png)
- [images/objection.png](images/objection.png)
- [objection/__init__.py](objection/__init__.py)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope
This document covers the foundational setup, installation, dependency specifications, build infrastructure, and the TypeScript agent compilation pipeline for `objection`. It details how the Python host environment integrates with the Frida runtime agent via package management tools (`pip`, `uv`), build definitions (`pyproject.toml`, `Makefile`), and node build scripts (`frida-compile`).

Sources: [README.md:1-30](), [pyproject.toml:1-64](), [Makefile:1-21]()

---

## Installation and Python Requirements
`objection` requires a modern Python runtime environment. Specifically, the package enforces a strict Python version requirement of `>=3.11` as defined in the project metadata [pyproject.toml:10-10](). 

Installation is performed via standard Python package managers:

```bash
$ pip3 install objection
$ pip3 install --upgrade objection
```

At runtime, the package entry point initializes version resolution and executes a compatibility check against the running interpreter. If an unsupported Python version is detected (such as legacy Python 2), an `ImportError` is raised with instructions on setting up a virtual environment [objection/__init__.py:1-49]().

### Version Resolution Mechanism
The package determines its active version string at runtime through `objection.__init__._load_version()` [objection/__init__.py:8-25](). It first queries installed metadata via `importlib.metadata.version("objection")` [objection/__init__.py:15-15](). If running directly from a source checkout where the package is not yet installed in site-packages, it parses `pyproject.toml` using `tomllib` to extract the version field [objection/__init__.py:16-22]().

Sources: [pyproject.toml:10-10](), [objection/__init__.py:1-49](), [README.md:22-27]()

---

## Dependency Overview
`objection` bridges a Python command-line host application with an injected JavaScript/TypeScript Frida agent. The Python host relies on several key libraries declared in `pyproject.toml`:

| Dependency | Minimum Version | Role in Codebase |
| :--- | :--- | :--- |
| `click` | `>=8.2.0` | CLI command routing, argument parsing, and command group organization [pyproject.toml:21-21]() |
| `flask` | `>=3.0.0` | HTTP API server providing endpoints like `/rpc/invoke` and script execution [pyproject.toml:23-23]() |
| `frida` | `>=16.0.0` | Core instrumentation bindings for process attachment, spawning, and script injection [pyproject.toml:24-24]() |
| `prompt-toolkit` | `>=3.0.30,<4.0.0` | Interactive REPL interface, custom prompt rendering, history, and fuzzy tab completion [pyproject.toml:28-28]() |
| `litecli` | `>=1.3.0` | Interactive SQLite client embedded for inspecting downloaded application databases [pyproject.toml:26-26]() |
| `delegator-py` | `>=0.1.1` | Subprocess execution helper used during APK/IPA patching workflows [pyproject.toml:22-22]() |

Sources: [pyproject.toml:20-34]()

---

## Build System and Makefile Targets
The repository uses a dual build system: Python's standard `setuptools` build backend (`setuptools.build_meta`) configured via `pyproject.toml` [pyproject.toml:1-3](), alongside a `Makefile` to orchestrate agent compilation and distribution packaging [Makefile:1-21]().

### Makefile Automation
The `Makefile` defines target routines for building the Frida agent, cleaning build artifacts, and publishing packages [Makefile:1-21]():

- `default`: Cleans previous builds, compiles the Frida agent, and builds the source distribution (`clean frida-agent sdist`) [Makefile:3-3]().
- `clean`: Removes artifacts from the `dist/` directory [Makefile:5-6]().
- `frida-agent`: Navigates to the `agent/` directory and executes the npm build script [Makefile:8-9]().
- `sdist`: Uses `uv build` to construct Python distribution archives according to `pyproject.toml` [Makefile:11-12]().
- `test`: Executes pytest test suites via `uv run pytest` [Makefile:14-15]().

```mermaid
title "Build System Execution Flow"
graph TD
    A[MakeDefaultTarget] --> B[TargetClean]
    A --> C[TargetFridaAgent]
    A --> D[TargetSdist]
    
    C -->|CdAgentDirectory| E[NprRunBuildScript]
    E --> F[FridaCompileTypeScript]
    
    D -->|InvokeUvBuild| G[PythonPyprojectToml]
    G --> H[SetuptoolsBuildMeta]
    H --> I[OutputDistributionArtifacts]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
```

Sources: [Makefile:1-21](), [pyproject.toml:1-3]()

---

## Agent Compilation Pipeline
The Frida agent powering `objection` is written in TypeScript within the `agent/` directory (`agent/src/index.ts`) [agent/package.json:7-10](). It relies on low-level Frida bridges such as `frida-java-bridge`, `frida-objc-bridge`, and `frida-fs` [agent/package.json:31-37]().

### NPM Build Scripts
The agent directory defines compilation scripts in `agent/package.json` [agent/package.json:8-13]():
- `build`: Invokes `frida-compile` to bundle `src/index.ts` into a single JavaScript payload stored at `../objection/agent.js` with target configuration `-T none` [agent/package.json:10-10]().
- `watch`: Runs `frida-compile` in file-watch mode to continuously update `../objection/agent.js` during agent development [agent/package.json:11-11]().
- `lint`: Executes `tslint` against agent sources [agent/package.json:12-12]().

```mermaid
title "Agent Compilation and Packaging Pipeline"
graph LR
    subgraph TypeScriptSourceSpace
        TS[AgentSourceIndexTs] -->|DependencyResolution| FB[FridaBridgeModules]
    end

    subgraph CompilationEngine
        FC[FridaCompileCli] -->|BundlesTypeScript| JS[CompiledAgentJsPayload]
    end

    subgraph PythonPackageSpace
        JS -->|StoredInPackageData| PKG[ObjectionPythonPackage]
        PKG -->|InstalledViaPip| CLI[ObjectionCliEntrypoint]
    end

    TS --> FC
    CLI -->|InjectedIntoProcess| TARGET[MobileApplicationProcess]

    style TS fill:#fff,stroke:#000,stroke-width:1px
    style FC fill:#fff,stroke:#000,stroke-width:1px
    style PKG fill:#fff,stroke:#000,stroke-width:1px
    style CLI fill:#fff,stroke:#000,stroke-width:1px
```

Sources: [agent/package.json:1-44](), [pyproject.toml:47-63]()

---

## Sources
- [README.md]()
- [pyproject.toml]()
- [objection/__init__.py]()
- [Makefile]()
- [agent/package.json]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.python-version](.python-version)
- [MANIFEST.in](MANIFEST.in)
- [Makefile](Makefile)
- [agent/README.md](agent/README.md)
- [agent/src/index.ts](agent/src/index.ts)
- [agent/src/lib/jobs.ts](agent/src/lib/jobs.ts)
- [objection/__init__.py](objection/__init__.py)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This page documents the monorepo layout of the `objection` framework [pyproject.toml:5-13](). It details the architectural separation between the Python CLI package (`objection/`) [pyproject.toml:54](), the TypeScript Frida agent (`agent/`) [agent/README.md:3](), the test suite (`tests/`) [pyproject.toml:66](), sample plugins (`plugins/`), and supporting build assets. It also details the Remote Procedure Call (RPC) bridge enabling bi-directional communication and execution between the Python host and the target mobile runtime.

---

## Monorepo Layout

The `objection` repository is organized as a monorepo containing both the host-side instrumentation console and the client-side instrumentation agent. 

| Directory / File | Description |
| :--- | :--- |
| `objection/` | Core Python package containing the CLI, REPL engine, command routing, API server, and platform-specific modules [pyproject.toml:54](). |
| `agent/` | TypeScript source files for the Frida instrumentation agent compiled into `objection/agent.js` [agent/README.md:3](). |
| `tests/` | pytest-based automated test suite verifying CLI handlers, state singletons, and command logic [pyproject.toml:66](). |
| `plugins/` | Sample and extensible plugins demonstrating third-party command integration and HTTP API routing. |
| `Makefile` | Build automation targets for compiling the agent, building Python source distributions, and running tests [Makefile:1-21](). |
| `pyproject.toml` | Package metadata, dependencies, entry points (`objection.console.cli:cli`), and package data inclusions [pyproject.toml:1-70](). |

```mermaid
graph TD
    Root["objection (Monorepo Root)"] --> PyPkg["objection/ (Python CLI Package)"]
    Root --> AgentSrc["agent/ (TypeScript Frida Agent)"]
    Root --> TestsDir["tests/ (pytest Test Suite)"]
    Root --> PluginsDir["plugins/ (Sample Plugins)"]
    Root --> BuildFiles["pyproject.toml & Makefile"]

    PyPkg --> CLI["objection/console/cli.py"]
    PyPkg --> AgentBundle["objection/agent.js"]
    
    AgentSrc --> AgentIndex["agent/src/index.ts"]
    AgentSrc --> AgentJobs["agent/src/lib/jobs.ts"]

    style Root fill:none,stroke:#000,stroke-width:2px
    style PyPkg fill:none,stroke:#000,stroke-width:1px
    style AgentSrc fill:none,stroke:#000,stroke-width:1px
```

*Sources: [pyproject.toml:1-70](), [Makefile:1-21](), [agent/README.md:1-5]() *

---

## Agent Compilation and Packaging Pipeline

The Frida agent is written in TypeScript within the `agent/` directory [agent/README.md:3]() and is compiled into a single JavaScript bundle (`agent.js`) [pyproject.toml:62](). This compilation step is managed via npm scripts invoked by the top-level `Makefile` target `frida-agent` [Makefile:8-10]().

Once compiled, `agent.js` is placed into the Python package data directory (`objection/agent.js`) [pyproject.toml:62]() so that it can be loaded into memory and injected into target processes via Frida's session APIs at runtime. Packaging rules defined in `pyproject.toml` guarantee that `agent.js` and supporting static assets are included during source distribution (`sdist`) and wheel creation [pyproject.toml:56-63]().

```mermaid
graph TD
    TSFiles["agent/src/**/*.ts"] -->|"npm run build"| Compiler["frida-compile"]
    Compiler --> Bundle["agent.js"]
    Bundle --> PackageData["objection/agent.js"]
    PackageData -->|"sdist / uv build"| Wheel["Distributable Python Wheel"]

    style TSFiles fill:none,stroke:#000,stroke-width:1px
    style Compiler fill:none,stroke:#000,stroke-width:1px
    style Bundle fill:none,stroke:#000,stroke-width:1px
    style PackageData fill:none,stroke:#000,stroke-width:1px
```

*Sources: [pyproject.toml:56-63](), [Makefile:8-10](), [agent/README.md:1-5]() *

---

## Host-Agent RPC Interaction Architecture

Interaction between the Python CLI host and the injected Frida agent occurs over an asynchronous Remote Procedure Call (RPC) bridge. When an instrumentation command is executed in the Python REPL, the host invokes exported functions exposed by the TypeScript agent bundle.

### Export Aggregation

The agent exposes its capabilities to the Python host by assigning an aggregate object to Frida's global `rpc.exports` structure [agent/src/index.ts:9-17](). Subsystem modules (such as Android hooks, iOS helpers, environment diagnostics, memory inspection, and background job management) are imported and spread into the export mapping [agent/src/index.ts:1-17]().

```typescript
import { ping } from "./generic/ping.js";
import { android } from "./rpc/android.js";
import { env } from "./rpc/environment.js";
import { ios } from "./rpc/ios.js";
import { jobs } from "./rpc/jobs.js";
import { memory } from "./rpc/memory.js";
import { other } from "./rpc/other.js";

rpc.exports = {
  ...android,
  ...ios,
  ...env,
  ...jobs,
  ...memory,
  ...other,
  ping: (): boolean => ping(),
};
```
*Sources: [agent/src/index.ts:1-17]()*

### Execution Flow

When a user triggers an objection command (e.g., listing memory ranges or executing a heap search), the Python host maps the command to a corresponding RPC method name exposed by `rpc.exports`. Frida serializes arguments into JSON, transmits them across the inter-process communication (IPC) channel to the gadget or injected library, executes the TypeScript handler (such as those managing `Job` lifecycle events in `agent/src/lib/jobs.ts` [agent/src/lib/jobs.ts:3-71]()), and returns the serialized result back to the Python host.

```mermaid
sequenceDiagram
    participant PythonHost as "Python Host CLI"
    participant FridaBridge as "Frida RPC Bridge"
    participant AgentIndex as "agent/src/index.ts"
    participant AgentJobs as "agent/src/lib/jobs.ts"

    PythonHost->>FridaBridge: "script.exports.method_name(args)"
    FridaBridge->>AgentIndex: "Dispatch via rpc.exports"
    AgentIndex->>AgentJobs: "Execute Subsystem Handler"
    AgentJobs-->>AgentIndex: "Return Data / Promise"
    AgentIndex-->>FridaBridge: "Serialize Result"
    FridaBridge-->>PythonHost: "Python Dictionary / Response"
```

*Sources: [agent/src/index.ts:1-17](), [agent/src/lib/jobs.ts:3-71]() *

---

## Version Management and Initialization

The package version is centrally maintained and loaded dynamically at runtime [objection/__init__.py:8-12](). The initialization module `objection/__init__.py` attempts to retrieve installed package metadata via `importlib.metadata`; if running directly from a source checkout where metadata is absent, it falls back to parsing `pyproject.toml` using `tomllib` [objection/__init__.py:14-22]().

Furthermore, `objection/__init__.py` enforces a strict Python version check during import time, raising an explicit `ImportError` if executed under Python 2, and mandating Python >= 3.11 [objection/__init__.py:1-49](), aligning with the `requires-python` specification in `pyproject.toml` [pyproject.toml:10]().

*Sources: [objection/__init__.py:1-49](), [pyproject.toml:1-10]()*

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/src/index.ts](agent/src/index.ts)
- [agent/src/lib/jobs.ts](agent/src/lib/jobs.ts)
- [agent/src/rpc/android.ts](agent/src/rpc/android.ts)
- [objection/console/commands.py](objection/console/commands.py)
- [objection/state/connection.py](objection/state/connection.py)
- [objection/utils/agent.py](objection/utils/agent.py)

</details>



## Purpose and Scope

This page provides a high-level overview of the `objection` runtime mobile exploration framework's architecture. It details how the Python CLI host interacts with the TypeScript Frida agent, the RPC bridge connecting them, the global state management singletons, and the background job lifecycle system. 

As a parent page, this document summarizes high-level concepts and relationships. For deep technical details, implementation specifics, and code walkthroughs, refer to the dedicated child pages:
- [Command Line Interface](#2.1)
- [Agent System](#2.2)
- [Job Management](#2.3)
- [State Management and API Server](#2.4)

---

## Architecture Overview

Objection operates on a host-agent client-server model. A Python host process parses user input, maintains application and device state, and communicates via Frida's Inter-Process Communication (IPC) bridge to an injected JavaScript agent running inside the target mobile application process.

Title: "Objection Component Architecture and Code Entities"
```mermaid
graph TD
    User([User]) -->|"invokes"| CLI["cli() / objection/console/cli.py"]
    CLI -->|"references"| Cmds["COMMANDS / objection/console/commands.py"]
    CLI -->|"initializes"| AgentMgr["Agent / objection/utils/agent.py"]
    
    AgentMgr -->|"loads"| AgentJs["agent.js"]
    AgentJs -->|"exposes"| RpcExports["rpc.exports / agent/src/index.ts"]
    
    Cmds -->|"calls via"| Conn["StateConnection / objection/state/connection.py"]
    Conn -->|"get_api()"| RpcExports
    
    subgraph "Host Python Process"
        CLI
        Cmds
        AgentMgr
        Conn
    end
    
    subgraph "Target Mobile Process"
        AgentJs -->|"bridges via"| RpcExports
    end
```
Sources: [objection/console/cli.py](), [objection/console/commands.py](), [objection/utils/agent.py](), [objection/state/connection.py](), [agent/src/index.ts]()

---

## 2.1. Command Line Interface

The Command Line Interface serves as the primary user-facing control plane for objection, built on top of the Click library [objection/console/cli.py](). Commands are organized hierarchically within the `COMMANDS` dictionary [objection/console/commands.py:47](), supporting interactive REPL sessions powered by `prompt-toolkit`, dynamic tab-completions, command history tracking, and an integrated SQLite interactive client.

For detailed information on command parsing, REPL completion, help file resolution, and interactive shell integration, see [Command Line Interface](#2.1).

Sources: [objection/console/cli.py](), [objection/console/commands.py]()

---

## 2.2. Agent System

The Agent System manages the lifecycle of the Frida agent [objection/utils/agent.py:112](). It handles `AgentConfig` instantiation [objection/utils/agent.py:20](), device discovery across USB, network, and local transports, process spawning or attachment, script injection, and the aggregation of RPC exports spanning Android, iOS, environment inspection, memory manipulation, and background jobs [agent/src/index.ts:9]().

For detailed information on device discovery, compilation pipelines via `frida-compile`, and script injection workflows, see [Agent System](#2.2).

Sources: [objection/utils/agent.py](), [agent/src/index.ts]()

---

## 2.3. Job Management

Background tasks such as continuous method hooks, clipboard monitoring, and event listeners are governed by the Job Management system. The agent-side `Job` class tracks invocations, method implementations, and Interceptor replacements [agent/src/lib/jobs.ts:3](), while host-side state handlers manage the lifecycle, cleanup on exit via `atexit`, and synchronization between the host CLI and agent runtime.

Title: "State Singletons and API Server Routing"
```mermaid
graph TD
    CLI["CLI Commands / objection/console/commands.py"] -->|"reads/writes"| StateConn["state_connection / objection/state/connection.py"]
    CLI -->|"reads/writes"| AppState["app_state / objection/state/app.py"]
    CLI -->|"reads/writes"| DevState["device_state / objection/state/device.py"]
    
    FlaskAPI["Flask App / objection/state/api.py"] -->|"invokes route"| RpcInvoke["/rpc/invoke"]
    FlaskAPI -->|"invokes route"| RunOnce["/script/runonce"]
    
    RpcInvoke -->|"calls"| StateConn
    RunOnce -->|"calls"| StateConn
    
    subgraph "State Singletons"
        StateConn
        AppState
        DevState
    end
    
    subgraph "HTTP API Layer"
        FlaskAPI
        RpcInvoke
        RunOnce
    end
```
Sources: [objection/state/connection.py]()

For details on background job synchronization, execution flows, and job management CLI commands (`show`, `kill`), see [Job Management](#2.3).

Sources: [agent/src/lib/jobs.ts](), [objection/utils/agent.py]()

---

## 2.4. State Management and API Server

Objection relies on global state singletons—such as `StateConnection`, `DeviceState`, `AppState`, and `ApiState`—to maintain consistency across disparate command execution contexts. Additionally, a Flask-based HTTP API server (`create_app`, `/rpc/invoke`, `/script/runonce`) exposes these capabilities over a headless web interface, allowing programmatic interaction with the instrumentation session.

For detailed information on global state singletons, API routing, and HTTP server initialization, see [State Management and API Server](#2.4).

Sources: [objection/state/connection.py]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [agent/src/rpc/android.ts](agent/src/rpc/android.ts)
- [objection/commands/mobile_packages.py](objection/commands/mobile_packages.py)
- [objection/commands/sqlite.py](objection/commands/sqlite.py)
- [objection/console/cli.py](objection/console/cli.py)
- [objection/console/commands.py](objection/console/commands.py)
- [objection/console/completer.py](objection/console/completer.py)
- [objection/console/repl.py](objection/console/repl.py)
- [objection/utils/patchers/android.py](objection/utils/patchers/android.py)
- [tests/console/test_cli.py](tests/console/test_cli.py)

</details>



## Purpose and Scope

This document details the Command Line Interface (CLI) architecture of the `objection` framework. It covers the Click-based entry points (`cli.py`), hierarchical command routing via the `COMMANDS` repository (`commands.py`), the interactive Read-Eval-Print Loop (REPL) powered by `prompt-toolkit` (`repl.py`), fuzzy tab-completion (`completer.py`), and the integrated SQLite database client (`sqlite.py`).

---

## CLI Entry Point and Click Group

The primary entry point for `objection` is defined using the `click` library in `objection/console/cli.py`. The root `cli` function acts as a Click command group (`@click.group()`) that establishes global connection flags and initializes connection state singletons before executing any subcommand.

```mermaid
flowchart TD
    subgraph "CLI Entry Point [objection/console/cli.py]"
        CLI["cli() Group\n[objection/console/cli.py:44-116]"]
        GetAgent["get_agent()\n[objection/console/cli.py:19-40]"]
        StartCmd["start()\n[objection/console/cli.py:130-171]"]
        ApiCmd["api()\n[objection/console/cli.py:117-128]"]
    end

    subgraph "State Singletons"
        StateConn["state_connection\n[objection/state/connection.py]"]
        AppState["app_state\n[objection/state/app.py]"]
    end

    User(["User Command"]) --> CLI
    CLI -->|Parses Flags| StateConn
    CLI -->|Sets Debug/Host| AppState
    CLI -->|Invokes Subcommand| StartCmd
    CLI -->|Invokes Subcommand| ApiCmd
    StartCmd --> GetAgent
    ApiCmd --> GetAgent
    GetAgent -->|Boots Agent| Frida["Frida Device / Gadget"]
```

Sources: [objection/console/cli.py:19-128]()

### Global Connection Flags and Parameters

The `cli` command group parses global configuration flags and configures `state_connection`:
- `--network` / `-N`: Configures remote network connection mode (`state_connection.use_network()`) [objection/console/cli.py:45-89]().
- `--local` / `-L`: Configures local connection mode for iOS Simulator (`state_connection.use_local()`) [objection/console/cli.py:47-86]().
- `--host` / `-h` and `--port` / `-P`: Target network address and port (default `127.0.0.1:27042`) [objection/console/cli.py:49-50]().
- `--serial` / `-S`: Specific device serial identifier (`state_connection.device_id`) [objection/console/cli.py:56-99]().
- `--spawn` / `-s`, `--no-pause` / `-p`, `--foremost` / `-f`: Process control flags passed to the Frida injection harness [objection/console/cli.py:59-61]().

The `get_agent()` function instantiates and runs an `Agent` instance (`objection/utils/agent.py`), catching `ServerNotRunningError` if the target Frida server or gadget is unavailable [objection/console/cli.py:19-40]().

Sources: [objection/console/cli.py:19-116]()

---

## Command Processing and Repository (`COMMANDS`)

All interactive console commands are cataloged in a nested dictionary called `COMMANDS` located in `objection/console/commands.py`.

```mermaid
classDiagram
    class COMMANDS {
        +dict meta
        +dict commands
        +dict dynamic
        +callable exec
        +list flags
    }
    
    class Repl {
        +commands_repository: dict
        +run_command(document: str)
        -_find_command_exec_method(tokens: list)
    }

    class CommandCompleter {
        +find_completions(document)
        +get_completions(document, complete_event)
    }

    Repl --> COMMANDS : traverses
    CommandCompleter --> COMMANDS : traverses
```

Sources: [objection/console/commands.py:38-47](), [objection/console/repl.py:32-35](), [objection/console/completer.py:17-17]()

### Schema of `COMMANDS`

Each entry in the `COMMANDS` repository is structured around specific control metadata keys:
- `meta`: A short description string used for help menus and completion metadata displays [objection/console/commands.py:41]().
- `exec`: The Python callable function executed when the command is invoked [objection/console/commands.py:43]().
- `commands`: A nested dictionary of subcommands following the same schema [objection/console/commands.py:39]().
- `dynamic`: A callable function returning dynamic tab-completion options based on runtime state (e.g., directory listings) [objection/console/commands.py:42]().
- `flags`: A list of valid command-line flags (e.g., `['--folder']`) [objection/console/commands.py:140]().

Sources: [objection/console/commands.py:38-47]()

---

## REPL System (`Repl`)

The interactive command shell is managed by the `Repl` class in `objection/console/repl.py`. It integrates `prompt-toolkit` to provide persistent command history, syntax-aware tab completion, and dynamic prompt rendering.

```mermaid
sequenceDiagram
    participant User
    participant Repl as Repl [repl.py]
    participant Completer as CommandCompleter [completer.py]
    participant Commands as COMMANDS [commands.py]
    participant Agent as Agent / RPC

    User->>Repl: Enter input string
    Repl->>Repl: run_command(document)
    alt OS Command (!cmd)
        Repl->>User: Execute via delegator and print output
    else Help Command (help ...)
        Repl->>Repl: _find_command_help(tokens)
        Repl->>User: Display help text
    else Standard Command
        Repl->>Repl: _find_command_exec_method(tokens)
        Repl->>Commands: Walk dictionary to find exec
        Commands-->>Repl: Return exec_method & arguments
        Repl->>Agent: Call exec_method(arguments)
        Agent-->>User: Output results
        Repl->>AppState: add_command_to_history()
    end
```

Sources: [objection/console/repl.py:101-173]()

### Prompt Session and History

The `Repl` initializes a `PromptSession` using `FileHistory` tied to `~/.objection/objection_history`, a fuzzy command completer, and auto-suggestions from history [objection/console/repl.py:35-49](). 

The dynamic prompt message (`get_prompt_message()`) queries system parameters from the injected Frida agent to render contextual details such as the application name, run state (`run` or `pause`), OS name, OS version, and device type [objection/console/repl.py:78-99]().

Sources: [objection/console/repl.py:35-99]()

---

## Command Completion & Fuzzy Matching

Command completion is handled by `CommandCompleter` in `objection/console/completer.py`, wrapped in `prompt_toolkit.completion.FuzzyCompleter` [objection/console/completer.py:10-16], [objection/console/repl.py:31-31].

```mermaid
flowchart TD
    Start([Document Input]) --> Tokenize[Get tokens via get_tokens]
    Tokenize --> SeparateFlags[Extract --flags vs positional tokens]
    SeparateFlags --> WalkDict{Walk COMMANDS dictionary}
    
    WalkDict --> CheckMatch{Token in current level?}
    CheckMatch -- Yes --> CheckSub{Has 'commands'?}
    CheckSub -- Yes --> NextLevel[Move to subcommands dict]
    CheckSub -- No --> CheckDynamic{Has 'dynamic'?}
    CheckDynamic -- Yes --> RunDynamic[Execute dynamic completion callable]
    CheckDynamic -- No --> CheckFlags{Has 'flags'?}
    CheckFlags -- Yes --> FilterFlags[Filter unused flags]
    
    CheckMatch -- No --> End([No Completions])
    
    NextLevel --> WalkDict
    RunDynamic --> BuildSuggestions[Build suggestions dict]
    FilterFlags --> BuildSuggestions
    BuildSuggestions --> FuzzyFilter[Apply fuzzy matching against cursor word]
    FuzzyFilter --> YieldCompletion[Yield prompt_toolkit Completion]
```

Sources: [objection/console/completer.py:19-155]()

---

## SQLite Interactive Client Integration

The `sqlite` command module (`objection/commands/sqlite.py`) enables inspection and modification of SQLite databases residing on the target mobile device.

```mermaid
flowchart TD
    Start([sqlite connect remote_file --sync]) --> DownloadDB[Download remote DB to local tempfile]
    DownloadDB --> CheckSidefiles[Check and download -shm, -wal, -journal if present]
    CheckSidefiles --> ValidateHeader[Read first 16 bytes and verify SQLite format 3 magic header]
    ValidateHeader --> Valid{Header Valid?}
    
    Valid -- No --> CleanupFail[Remove temp files and abort]
    Valid -- Yes --> BootLiteCli[Initialize litecli with local temp path]
    
    BootLiteCli --> InteractiveSession([User interacts via LiteCli SQL prompt])
    InteractiveSession --> CheckSync{--sync flag present?}
    
    CheckSync -- Yes --> UploadChanges[Upload modified local DB back to remote path]
    CheckSync -- No --> SkipSync[Skip re-uploading]
    
    UploadChanges --> CleanupSuccess[Clean up temporary local files]
    SkipSync --> CleanupSuccess
    CleanupSuccess --> End([Done])
```

Sources: [objection/commands/sqlite.py:55-133]()

### Implementation Details

1. **Caching**: Downloads the target database to a local temporary file (`tempfile.mkstemp`) alongside associated Write-Ahead Log (`-wal`), Shared Memory (`-shm`), or journal (`-journal`) files [objection/commands/sqlite.py:68-92]().
2. **Header Validation**: Verifies the SQLite magic header (`53514c69746520666f726d6174203300`) before opening [objection/commands/sqlite.py:94-99]().
3. **Shell Integration**: Instantiates `LiteCli` from the `litecli` library, monkey-patching its configuration (`less_chatty`, `enable_pager`) for embedded console usage [objection/commands/sqlite.py:13-30], [objection/console/commands.py:108-110].
4. **Synchronization**: If `--sync` is passed in `args`, changes are pushed back to the remote device via `upload()` upon exit [objection/commands/sqlite.py:44-53], [objection/commands/sqlite.py:112-115].

Sources: [objection/commands/sqlite.py:1-133]()

---

Sources: [objection/console/cli.py:1-116](), [objection/console/commands.py:38-188](), [objection/console/repl.py:22-172](), [objection/console/completer.py:10-155](), [objection/commands/sqlite.py:13-133]()

---

# Page: Agent System

# Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/package-lock.json](agent/package-lock.json)
- [agent/package.json](agent/package.json)
- [agent/src/index.ts](agent/src/index.ts)
- [agent/src/ios/userinterface.ts](agent/src/ios/userinterface.ts)
- [agent/src/lib/jobs.ts](agent/src/lib/jobs.ts)
- [agent/tsconfig.json](agent/tsconfig.json)
- [objection/state/connection.py](objection/state/connection.py)
- [objection/utils/agent.py](objection/utils/agent.py)

</details>



The Agent System is a core component of the objection framework, responsible for managing the lifecycle of the Frida agent that gets injected into target mobile applications. This system bridges the gap between the Python CLI host (`objection/utils/agent.py`) and the TypeScript instrumentation codebase (`agent/src/index.ts`) running within the target application on a mobile device.

For information about the Command Line Interface that interacts with the Agent System, see [Command Line Interface](#2.1). For details on how background jobs are managed by the agent, see [Job Management](#2.3).

## Architecture Overview

The Agent System consists of two primary runtime execution boundaries: the Python **Agent Manager** (`objection.utils.agent.Agent`) operating on the host, and the compiled TypeScript **Frida Agent** executing inside the target application sandbox.

```mermaid
flowchart TB
    subgraph Host["Host Machine"]
        CLI["CLI Entry Point"]
        AgentManager["Agent Manager <br> objection.utils.agent.Agent"]
        StateConnection["State Connection <br> objection.state.connection.StateConnection"]
    end
    
    subgraph Device["Mobile Device Sandbox"]
        FridaAgent["Frida Agent <br> agent/src/index.ts"]
        subgraph Exports["RPC Exports"]
            Android["android.ts"]
            IOS["ios.ts"]
            Env["environment.ts"]
            Jobs["jobs.ts"]
            Memory["memory.ts"]
            Other["other.ts"]
        end
    end
    
    CLI -- "configures" --> AgentManager
    AgentManager -- "initializes session" --> FridaAgent
    StateConnection -- "gets exports" --> AgentManager
    FridaAgent --> Exports
    AgentManager <-- "frida.core.Script RPC" --> FridaAgent
```

Sources: [objection/utils/agent.py:111-358](), [agent/src/index.ts:1-17](), [objection/state/connection.py:63-74]()

---

## Agent Configuration (`AgentConfig`)

The `AgentConfig` dataclass defines the configuration parameters required to initialize an agent session, including device selection criteria, process targeting names, spawning options, and debugging flags (`[objection/utils/agent.py:19-34]()`).

```mermaid
classDiagram
    class AgentConfig {
        +str name
        +str host
        +int port
        +str device_type
        +str device_id
        +bool foremost
        +bool spawn
        +bool pause
        +bool debugger
        +int uid
    }
    
    class Agent {
        +Path agent_path
        +AgentConfig config
        +OutputHandlers handlers
        +frida.core.Device device
        +frida.core.Session session
        +frida.core.Script script
        +int pid
        +bool resumed
        +__init__(AgentConfig config)
        +set_device()
        +set_target_pid()
        +attach()
        +run()
        +resume()
        +exports()
        +teardown()
    }
    
    Agent --> AgentConfig : uses
```

| Option | Description | Default |
|--------|-------------|---------|
| `name` | Target application package/process name | Required |
| `host` | Remote network device host | `None` |
| `port` | Remote network device port | `None` |
| `device_type` | Device type descriptor (`usb`, `remote`, `local`) | `'usb'` |
| `device_id` | Specific device serial identifier | `None` |
| `foremost` | Target the foremost running application | `False` |
| `spawn` | Spawn the application instead of attaching | `False` |
| `pause` | Keep application paused after spawning | `True` |
| `debugger` | Enable Frida internal V8 debugger | `False` |
| `uid` | User ID (Android platform specific) | `None` |

Sources: [objection/utils/agent.py:19-34](), [objection/utils/agent.py:112-358]()

---

## Device Discovery (`set_device`)

The Agent Manager resolves the target Frida device within `Agent.set_device()` based on the values configured in `AgentConfig` (`[objection/utils/agent.py:155-190]()`). It supports four distinct discovery modalities:

1. **Explicit Device ID**: If `device_id` is supplied, it calls `frida.get_device(self.config.device_id)` (`[objection/utils/agent.py:162-163]()`).
2. **Remote / Network Device**: If a `host` or `device_type == 'remote'` is specified, it connects via `frida.get_remote_device()` or adds a remote device manager target at `host:port` (`[objection/utils/agent.py:165-172]()`).
3. **Enumerated Type**: Iterates over `frida.enumerate_devices()` matching `dev.type == self.config.device_type` (`[objection/utils/agent.py:174-177]()`).
4. **Local Default**: Falls back to `frida.get_local_device()` (`[objection/utils/agent.py:178-179]()`).

Sources: [objection/utils/agent.py:155-190]()

---

## Process Attachment and Spawning (`set_target_pid`)

Once the device is established, the target process is resolved via `Agent.set_target_pid()` (`[objection/utils/agent.py:190-270]()`). Depending on `AgentConfig`, it either spawns a new process or attaches to an existing PID:

```mermaid
sequenceDiagram
    participant Agent as "Agent Manager<br>objection.utils.agent.Agent"
    participant Device as "Frida Device<br>frida.core.Device"
    
    Agent->>Device: set_target_pid()
    alt foremost == true
        Device->>Device: enumerate_processes()
        Device-->>Agent: select foremost app PID
    else spawn == true
        Device->>Device: spawn(name, uid)
        Device-->>Agent: spawned PID
        alt pause == true
            Note over Agent,Device: Process remains suspended
        end
    else attach by name
        Device->>Device: get_process(name)
        Device-->>Agent: active PID
    end
```

Sources: [objection/utils/agent.py:190-270]()

---

## Script Injection and Execution (`run`)

After resolving the target PID, `Agent.run()` attaches to the process, loads the compiled agent script from disk (`agent.js`), registers output message handlers, and loads the script into the Frida runtime (`[objection/utils/agent.py:301-346]`).

```python
def run(self):
    self.set_device()
    self.update_device_state()
    self.set_target_pid()
    self.attach()
    
    debug_print(f'Injecting agent: {self.agent_path}')
    source = self._get_agent_source()
    
    self.script = self.session.create_script(source)
    self.script.on('message', self.handlers.script_on_message)
    self.script.load()
    
    if self.spawn and not self.resumed:
        self.resume()
```

Sources: [objection/utils/agent.py:301-346]()

---

## RPC Exports Aggregation

The TypeScript agent entry point (`agent/src/index.ts`) aggregates all subsystem RPC exports (`android`, `ios`, `env`, `jobs`, `memory`, `other`, and `ping`) and assigns them directly to the global `rpc.exports` object (`[agent/src/index.ts:1-17]()`). This makes methods implemented in TypeScript transparently callable from Python via Frida's synchronous/asynchronous RPC bridge (`state_connection.get_api()`).

```mermaid
flowchart TB
    Index["TypeScript Entry Point<br>agent/src/index.ts"]
    
    subgraph Submodules["Subsystem Modules"]
        Android["android.ts<br>r.exports = android"]
        IOS["ios.ts<br>r.exports = ios"]
        Env["environment.ts<br>r.exports = env"]
        Jobs["jobs.ts<br>r.exports = jobs"]
        Memory["memory.ts<br>r.exports = memory"]
        Other["other.ts<br>r.exports = other"]
        Ping["ping.ts<br>ping()"]
    end
    
    subgraph Exports["Global Frida RPC"]
        RPC["rpc.exports"]
    end
    
    Android --> Index
    IOS --> Index
    Env --> Index
    Jobs --> Index
    Memory --> Index
    Other --> Index
    Ping --> Index
    
    Index -- "spreads {...}" --> RPC
```

Sources: [agent/src/index.ts:1-17](), [objection/state/connection.py:63-74]()

---

## Agent Compilation Pipeline (`agent.js`)

The `agent.js` file consumed by the Agent Manager is not written directly; rather, it is compiled from the TypeScript source files in `agent/src/` using `frida-compile` (`[agent/package.json:1-43]()`). 

The build pipeline is defined via `npm` scripts in `agent/package.json`:
* **Build Target**: `frida-compile src/index.ts -o ../objection/agent.js -T none` (`[agent/package.json:10]()`)
* **Watch Mode**: `frida-compile src/index.ts -o ../objection/agent.js -w` (`[agent/package.json:11]()`)
* **Linter**: `tslint -c tslint.json 'src/**/*.ts'` (`[agent/package.json:12]()`)

Sources: [agent/package.json:1-43]()

---

Sources: [objection/utils/agent.py:19-358](), [agent/package.json:1-43](), [agent/src/index.ts:1-17](), [objection/state/connection.py:63-74]()

---

# Page: Job Management

# Job Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/src/generic/environment.ts](agent/src/generic/environment.ts)
- [agent/src/index.ts](agent/src/index.ts)
- [agent/src/lib/interfaces.ts](agent/src/lib/interfaces.ts)
- [agent/src/lib/jobs.ts](agent/src/lib/jobs.ts)
- [objection/commands/filemanager.py](objection/commands/filemanager.py)
- [objection/commands/frida_commands.py](objection/commands/frida_commands.py)
- [objection/commands/jobs.py](objection/commands/jobs.py)
- [objection/state/jobs.py](objection/state/jobs.py)
- [tests/commands/test_filemanager.py](tests/commands/test_filemanager.py)
- [tests/commands/test_frida_commands.py](tests/commands/test_frida_commands.py)

</details>



## Purpose and Scope

This document details the background job management architecture in objection. Jobs maintain stateful operations such as method hooks, Frida script injections, and function replacements across both the Python host and the target application running the Frida agent. This page covers the agent-side `Job` class (`agent/src/lib/jobs.ts`), the host-side `Job` and `JobManagerState` classes (`objection/state/jobs.py`), job synchronization (`sync_job_manager`), `atexit` cleanup, and the `jobs` CLI command handlers (`objection/commands/jobs.py`).

Sources: [objection/commands/jobs.py:1-84](), [objection/state/jobs.py:1-110](), [agent/src/lib/jobs.ts:1-131]()

## Agent-Side Job Implementation (`agent/src/lib/jobs.ts`)

In the TypeScript Frida agent, background operations are represented by the `Job` class defined in `agent/src/lib/jobs.ts`. Each `Job` instance tracks a unique numeric identifier (`identifier`), a job classification string (`type`), and collections of hooks: `invocations`, `replacements`, and `implementations`.

```mermaid
classDiagram
  class Job {
    +number identifier
    +InvocationListener[] invocations
    +any[] replacements
    +any[] implementations
    +string type
    +constructor(number identifier, string type)
    +addInvocation(any invocation) void
    +addImplementation(any implementation) void
    +addReplacement(any replacement) void
    +killAll() void
  }

  class JobsModule {
    +Job[] currentJobs
    +identifier() number
    +all() Job[]
    +add(Job jobData) void
    +hasIdent(number ident) boolean
    +hasType(string type) boolean
    +kill(number ident) boolean
  }

  JobsModule --> Job : "manages collection"
```
Sources: [agent/src/lib/jobs.ts:3-71]()

When hooks are established, they are registered to a `Job` via `addInvocation()`, `addImplementation()`, or `addReplacement()`. The `killAll()` method iterates over these collections to detach invocation listeners via `.detach()`, revert raw interceptor modifications via `Interceptor.revert(replacement)`, and nullify method implementations.

Sources: [agent/src/lib/jobs.ts:15-70]()

## Host-Side State Management (`objection/state/jobs.py`)

On the Python CLI side, jobs are managed by the `Job` and `JobManagerState` classes defined in `objection/state/jobs.py`. `JobManagerState` maintains an active dictionary mapping integer UUIDs to `Job` instances (`self.jobs`).

```mermaid
classDiagram
  class JobManagerState {
    +dict~int,Job~ jobs
    +__init__()
    +add_job(Job new_job) void
    +remove_job(int job_uuid) void
    +cleanup() void
  }

  class HostJob {
    +int uuid
    +string name
    +string job_type
    +any handle
    +end() void
  }

  JobManagerState --> HostJob : "tracks via self.jobs"
```
Sources: [objection/state/jobs.py:10-110]()

The host-side `Job.end()` method handles termination based on `job_type`:
- For `"script"` jobs, it calls `.unload()` on the script Frida `handle`.
- For `"hook"` jobs, it invokes the RPC export method `api.jobs_kill(self.uuid)` on the agent bridge.

Sources: [objection/state/jobs.py:31-48]()

## Job Synchronization and CLI Commands (`objection/commands/jobs.py`)

The CLI commands for job management are implemented in `objection/commands/jobs.py`. Before displaying or modifying jobs, the host synchronizes its state with the agent via `sync_job_manager()`.

```mermaid
sequenceDiagram
  participant User as "CLI User"
  participant Cmds as "objection/commands/jobs.py"
  participant State as "JobManagerState"
  participant Conn as "state_connection"
  participant Agent as "agent/src/lib/jobs.ts"

  User->>Cmds: show(args)
  Cmds->>Cmds: sync_job_manager()
  Cmds->>Conn: get_api()
  Conn->>Agent: api.jobs_get()
  Agent-->>Cmds: List of active agent jobs
  Cmds->>State: Populate missing job uuids
  Cmds->>User: tabulate(jobs)
  User->>Cmds: kill(args) [UUID]
  Cmds->>State: remove_job(job_uuid)
  State->>HostJob: end()
  HostJob->>Agent: api.jobs_kill(uuid)
```
Sources: [objection/commands/jobs.py:8-53](), [objection/commands/jobs.py:70-84](), [objection/state/jobs.py:31-89]()

The available CLI commands are:
1. `jobs`: Calls `show()` [objection/commands/jobs.py:8-35](), which calls `sync_job_manager()` [objection/commands/jobs.py:15]() and formats active jobs into a table showing Job ID, Type, and Name.
2. `jobs kill <uuid>`: Calls `kill()` [objection/commands/jobs.py:38-53](), which delegates to `job_manager_state.remove_job(job_uuid)` [objection/state/jobs.py:76-89]().

Sources: [objection/commands/jobs.py:8-53]()

## Automatic Cleanup and `atexit` Lifecycle

To prevent lingering hooks and dead script handles in target processes when objection exits, `JobManagerState` registers an `atexit` hook during initialization (`atexit.register(self.cleanup)`) [objection/state/jobs.py:62]().

```mermaid
flowchart TD
  Exit["Python Session Exit"] --> Register["atexit Handler Triggered"]
  Register --> Cleanup["JobManagerState.cleanup()"]
  Cleanup --> Iterate["Iterate over self.jobs keys"]
  Iterate --> Pop["Pop Job instance"]
  Pop --> End["Job.end()"]
  End --> Catch{"frida.InvalidOperationError?"}
  Catch -- Yes --> LogError["Log warning: Device may be unavailable"]
  Catch -- No --> Detach["Unload script or call api.jobs_kill()"]
```
Sources: [objection/state/jobs.py:60-108]()

When `cleanup()` executes, it iterates through all registered jobs, popping them and invoking `job.end()`. If an `InvalidOperationError` occurs (e.g., if the target process or device has disconnected), it catches the exception and logs a warning message without crashing the exit sequence.

Sources: [objection/state/jobs.py:90-108]()

---
Sources: [objection/commands/jobs.py:1-84](), [objection/state/jobs.py:1-110](), [agent/src/lib/jobs.ts:1-131]()

---

# Page: State Management and API Server

# State Management and API Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/src/android/proxy.ts](agent/src/android/proxy.ts)
- [objection/api/__init__.py](objection/api/__init__.py)
- [objection/api/app.py](objection/api/app.py)
- [objection/api/rpc.py](objection/api/rpc.py)
- [objection/api/script.py](objection/api/script.py)
- [objection/commands/android/proxy.py](objection/commands/android/proxy.py)
- [objection/commands/device.py](objection/commands/device.py)
- [objection/commands/ios/monitor.py](objection/commands/ios/monitor.py)
- [objection/state/app.py](objection/state/app.py)
- [objection/state/connection.py](objection/state/connection.py)
- [objection/state/device.py](objection/state/device.py)
- [objection/utils/agent.py](objection/utils/agent.py)
- [objection/utils/helpers.py](objection/utils/helpers.py)

</details>



## Purpose and Scope
This section details the state management architecture and the embedded HTTP API server in `objection`. It covers the global singleton classes responsible for maintaining connection parameters, device runtimes, application flags, and background jobs. Additionally, it examines the Flask-based HTTP API server (`objection/api/app.py`), its blueprint routing (`objection/api/rpc.py` and `objection/api/script.py`), and how state flows between CLI commands, the API layer, and the Frida agent.

Sources: `objection/api/app.py:1-18`, `objection/state/connection.py:1-97`, `objection/state/device.py:1-50`, `objection/state/app.py:1-52`

---

## Global State Singletons
`objection` relies on module-level singleton instances to maintain operational state across CLI command execution, interactive REPL sessions, and API server handlers. These singletons decouple the underlying Frida session and device configuration from individual command functions.

### StateConnection (`state_connection`)
The `StateConnection` class [objection/state/connection.py:1-96]() tracks connection parameters, network configurations, target process metadata, and exposes methods to retrieve the active Frida RPC exports interface via `get_api()` [objection/state/connection.py:63-74]().

```python
class StateConnection(object):
    def __init__(self) -> None:
        self.network = False
        self.host = None
        self.port = None
        self.device_type = 'usb'
        self.device_id = None
        ...
        self.agent = None
        self.api = None
```

Key attributes and methods include:
- `use_usb()` [objection/state/connection.py:26-35](): Configures local USB device communication (`device_type = 'usb'`).
- `use_network()` [objection/state/connection.py:36-45](): Configures remote network communication (`device_type = 'remote'`).
- `get_api()` [objection/state/connection.py:63-74](): Returns `self.agent.exports()`, providing direct Python access to the TypeScript agent's exported RPC functions.
- `set_agent(agent)` [objection/state/connection.py:75-84](): Binds an active `Agent` instance (`objection/utils/agent.py`) to the connection state.

### DeviceState (`device_state`)
The `DeviceState` class [objection/state/device.py:20-50]() stores runtime information regarding the target mobile platform (`Android` or `Ios`) and operating system version.

```python
class DeviceState(object):
    platform: Device
    version: str

    def set_version(self, v: str):
        self.version = v

    def set_platform(self, t: Device):
        self.platform = t
```

### AppState (`app_state`)
The `AppState` class [objection/state/app.py:1-52]() manages generic application-level configurations, including debugging flags (`debug`, `debug_hooks`), API server binding parameters (`api_host`, `api_port`), and the history of successfully executed commands.

Sources: `objection/state/connection.py:1-97`, `objection/state/device.py:20-50`, `objection/state/app.py:1-52`, `objection/utils/agent.py:112-142`

---

## Flask-Based HTTP API Server
To allow external tooling, scripts, or plugins to interact with an active session, `objection` embeds a Flask-based HTTP API server. The application factory and route blueprints are defined under the `objection/api/` package.

### Application Factory (`create_app`)
The `create_app()` function [objection/api/app.py:7-18]() initializes the Flask application and registers blueprints for RPC invocation (`rpc.bp`) and script execution (`script.bp`).

```python
def create_app() -> Flask:
    app = Flask(__name__)
    app.register_blueprint(rpc.bp)
    app.register_blueprint(script.bp)
    return app
```

### RPC Invocation Endpoint (`/rpc/invoke`)
The `/rpc/invoke/<string:method>` endpoint [objection/api/rpc.py:9-54]() bridges HTTP GET and POST requests directly to the Frida agent's RPC exports via `state_connection.get_api()`.

- **Method Normalization**: Incoming method names are converted to snake_case using `to_snake_case(method)` [objection/api/rpc.py:22]().
- **Payload Handling**: POST requests expect valid JSON bodies [objection/api/rpc.py:28] whose values are unpacked as positional arguments into the target RPC function [objection/api/rpc.py:43]().
- **Response Formatting**: Responses are JSON-encoded by default unless `?json=false` is passed as a query parameter [objection/api/rpc.py:48]().

### Script Execution Endpoint (`/script/runonce`)
The `/script/runonce` endpoint [objection/api/script.py:8-36]() accepts raw JavaScript payload data in the HTTP request body and executes it synchronously within the connected Frida target using `state_connection.get_agent().single(source)` [objection/api/script.py:28]().

Sources: `objection/api/app.py:1-18`, `objection/api/rpc.py:1-54`, `objection/api/script.py:1-36`

---

## State Flow and Architecture
State flows unidirectionally and bidirectionally across three primary layers: the CLI/API entry points, the global state singletons, and the Frida agent runtime.

### Architectural Data Flow Diagram

```mermaid
graph TD
    subgraph "CLI / API Layer"
        CLI["CLI Commands objection/commands/"]
        API["Flask Server objection/api/"]
    end

    subgraph "Global State Singletons"
        SC["StateConnection objection/state/connection.py"]
        DS["DeviceState objection/state/device.py"]
        AS["AppState objection/state/app.py"]
    end

    subgraph "Agent Runtime"
        AG["Agent objection/utils/agent.py"]
        FR["Frida RPC Exports agent/src/index.ts"]
    end

    CLI -->|reads/writes| SC
    CLI -->|reads/writes| DS
    CLI -->|reads/writes| AS
    API -->|state_connection.get_api()| SC
    SC -->|binds session| AG
    AG -->|executes methods| FR
    API -->|invokes /rpc/invoke| FR
```
Sources: `objection/state/connection.py:1-97`, `objection/state/device.py:20-50`, `objection/state/app.py:1-52`, `objection/api/rpc.py:9-54`, `objection/utils/agent.py:112-142`

### Request Processing and Execution Flow
When a user runs a command (such as `android proxy set` [objection/commands/android/proxy.py:6-19]()) or queries the HTTP API (`/rpc/invoke/android_proxy_set`), the execution path resolves through the state singletons to the agent.

```mermaid
sequenceDiagram
    participant User as "User / HTTP Client"
    participant Route as "ApiRoute objection/api/rpc.py"
    participant Conn as "StateConnection objection/state/connection.py"
    participant Agent as "Agent objection/utils/agent.py"
    participant Frida as "FridaExport agent/src/index.ts"

    User->>Route: POST /rpc/invoke/android_proxy_set {host, port}
    Route->>Conn: state_connection.get_api()
    Conn--xAgent: agent.exports()
    Route->>Frida: androidProxySet(host, port)
    Frida-->>Route: JSON Response
    Route-->>User: HTTP 200 OK (JSON)
```
Sources: `objection/api/rpc.py:9-54`, `objection/state/connection.py:63-74`, `objection/commands/android/proxy.py:6-20`, `objection/utils/agent.py:112-142`

---

# Page: Mobile Application Patching

# Mobile Application Patching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [objection/commands/mobile_packages.py](objection/commands/mobile_packages.py)
- [objection/console/cli.py](objection/console/cli.py)
- [objection/utils/patchers/__init__.py](objection/utils/patchers/__init__.py)
- [objection/utils/patchers/android.py](objection/utils/patchers/android.py)
- [objection/utils/patchers/github.py](objection/utils/patchers/github.py)
- [tests/commands/test_mobile_packages.py](tests/commands/test_mobile_packages.py)
- [tests/console/test_cli.py](tests/console/test_cli.py)
- [tests/utils/patchers/test_github.py](tests/utils/patchers/test_github.py)

</details>



## Purpose and Scope

This document provides a high-level overview of how `objection` patches Android APKs and iOS IPAs with the Frida Gadget (`libfrida-gadget.so` and `FridaGadget.dylib`) for runtime instrumentation without requiring a rooted or jailbroken device. The patching framework orchestrates binary extraction, architecture mapping, code/library injection, configuration injection, and package rebuilding/signing.

This is a parent page. For deep technical details on the toolchains, lifecycles, and step-by-step injection procedures, see the child pages:
- [Android APK Patching](#3.1)
- [iOS IPA Patching](#3.2)

Sources: [objection/commands/mobile_packages.py:13-96](), [objection/commands/mobile_packages.py:99-235]()

## Patching Pipeline Overview

The high-level patching pipeline abstracts platform differences by downloading the appropriate Frida Gadget binary via `Github` API clients (`AndroidGadget` and `IosGadget`), extracting the application bundle, injecting initialization vectors or load commands, and repacking the binary for deployment.

```mermaid
flowchart TD
    Start["User Input\n(Source APK/IPA)"] --> Detect["Determine Platform\n& Architecture"]
    Detect --> Android["Android APK Pipeline"]
    Detect --> iOS["iOS IPA Pipeline"]
    
    Android --> GetAGadget["Download AndroidGadget\n(AndroidGadget.download)"]
    GetAGadget --> RunAPatcher["AndroidPatcher Lifecycle\n(apktool, smali inject, sign)"]
    RunAPatcher --> FinalAndroid["Patched APK"]
    
    iOS --> GetIGadget["Download IosGadget\n(IosGadget.download)"]
    GetIGadget --> RunIPatcher["IosPatcher Lifecycle\n(extract, insert_dylib, codesign)"]
    RunIPatcher --> FinaliOS["Patched IPA"]
```

Sources: [objection/commands/mobile_packages.py:13-96](), [objection/commands/mobile_packages.py:99-235](), [objection/utils/patchers/android.py:19-180](), [objection/utils/patchers/ios.py:17-134]()

## Android APK Patching

Android APK patching is managed by `AndroidPatcher` and `AndroidGadget` inside `objection/utils/patchers/android.py`. The process involves resolving external tool dependencies (`apktool`, `aapt`, `apksigner`, `zipalign`, `adb`), decoding the package, injecting `System.loadLibrary("frida-gadget")` into the application's smali startup path, inserting optional security configurations, rebuilding via `apktool`, and signing the resulting package with objection's internal keystore (`objection.jks`).

For comprehensive step-by-step details, tool requirements, and smali injection workflows, see [Android APK Patching](#3.1).

Sources: [objection/utils/patchers/android.py:18-262](), [objection/commands/mobile_packages.py:99-235]()

## iOS IPA Patching

iOS IPA patching is coordinated by `IosPatcher` and `IosGadget` in `objection/utils/patchers/ios.py`. Because of platform restrictions, iOS patching requires macOS along with specific tool dependencies (`insert_dylib`, `applesign`, `codesign`, `security`). The process verifies provisioning profiles, extracts the IPA, locates the target Mach-O binary via `Info.plist`, injects the `FridaGadget.dylib` load command into the binary, re-signs all dylibs and executables, and repackages the archive.

For complete details on provisioning resolution, binary targeting, and re-signing workflows, see [iOS IPA Patching](#3.2).

Sources: [objection/utils/patchers/ios.py:17-268](), [objection/commands/mobile_packages.py:13-96]()

---

# Page: Android APK Patching

# Android APK Patching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [objection/commands/mobile_packages.py](objection/commands/mobile_packages.py)
- [objection/console/cli.py](objection/console/cli.py)
- [objection/utils/patchers/__init__.py](objection/utils/patchers/__init__.py)
- [objection/utils/patchers/android.py](objection/utils/patchers/android.py)
- [objection/utils/patchers/github.py](objection/utils/patchers/github.py)
- [tests/commands/test_mobile_packages.py](tests/commands/test_mobile_packages.py)
- [tests/console/test_cli.py](tests/console/test_cli.py)
- [tests/utils/patchers/test_github.py](tests/utils/patchers/test_github.py)

</details>



This page details the process of patching Android APKs within the objection framework using the `AndroidGadget` and `AndroidPatcher` classes. This mechanism enables runtime mobile exploration via Frida without requiring a rooted device. For iOS binary patching, see [iOS IPA Patching](#3.2).

Sources: [objection/commands/mobile_packages.py:99-264](), [objection/utils/patchers/android.py:18-998]()

## Purpose and Scope

The Android APK patching subsystem modifies third-party Android application packages to embed the Frida Gadget shared library (`libfrida-gadget.so`), rewrite bytecode to automatically load the library upon application startup, configure necessary security and debugging permissions, and repackage, align, and sign the resulting APK.

Sources: [objection/commands/mobile_packages.py:99-264](), [objection/utils/patchers/android.py:182-998]()

## Patching Process Overview

The execution flow for patching an APK encompasses requirements verification, gadget acquisition, decoding, smali/manifest injection, rebuilding, alignment, and signing.

```mermaid
flowchart TD
    Start["patch_android_apk()"] --> CheckReqs["AndroidPatcher.are_requirements_met()"]
    CheckReqs --> GetGadget["AndroidGadget.download() & unpack()"]
    GetGadget --> UnpackAPK["AndroidPatcher.unpack_apk()"]
    UnpackAPK --> ModifyManifest["AndroidManifest.xml Adjustments"]
    ModifyManifest --> InjectSmali["AndroidPatcher.inject_load_library()"]
    InjectSmali --> AddGadget["AndroidPatcher.add_gadget_to_apk()"]
    AddGadget --> Rebuild["AndroidPatcher.build_new_apk()"]
    Rebuild --> Align["AndroidPatcher.zipalign_apk()"]
    Align --> Sign["AndroidPatcher.sign_apk()"]
```
Sources: [objection/commands/mobile_packages.py:99-264](), [objection/utils/patchers/android.py:182-998]()

## Command Line Usage

The APK patching feature is exposed via the `patchapk` command in the Click CLI group (`objection/console/cli.py`).

```bash
objection patchapk --source example.apk --architecture arm64-v8a
```

### Command Options

| Option | Description |
|--------|-------------|
| `--source`, `-s` | Path to the input APK file (Required). |
| `--architecture`, `-a` | Target CPU architecture (`armeabi`, `armeabi-v7a`, `arm64`, `arm64-v8a`, `x86`, `x86_64`). Auto-detected via `adb` if omitted. |
| `--gadget-version`, `-V` | Specific Frida release version tag (defaults to latest GitHub release). |
| `--pause`, `-p` | Pause execution before rebuilding to allow manual modifications in the temp directory. |
| `--skip-cleanup`, `-k` | Retain temporary working directories after completion. |
| `--enable-debug`, `-d` | Set `android:debuggable="true"` in the application manifest. |
| `--network-security-config`, `-N` | Inject a network security configuration to trust user-installed CA certificates. |
| `--skip-resources`, `-D` | Skip resource decoding during `apktool` decoding. |
| `--skip-signing`, `-C` | Bypass the APK signing phase. |
| `--target-class`, `-t` | Fully qualified class name for `loadLibrary` injection (defaults to launchable activity). |

Sources: [objection/console/cli.py:248-284](), [objection/commands/mobile_packages.py:99-146]()

## AndroidGadget and Architecture Mapping

The `AndroidGadget` class (`[objection/utils/patchers/android.py:19-180]()`) manages downloading, verifying, and unpacking the precompiled `libfrida-gadget.so` libraries from GitHub releases (`[objection/utils/patchers/github.py:4-69]()`). 

The mapping between Android ABIs and Frida library paths is defined in `AndroidGadget.architectures`:

```mermaid
classDiagram
    class BasePlatformGadget {
        +Github github
        +get_local_version()
        +set_local_version()
    }
    class AndroidGadget {
        +dict architectures
        +string android_library_path
        +string architecture
        +set_architecture(architecture)
        +get_architecture()
        +get_frida_library_path(packed)
        +gadget_exists()
        +download()
        +unpack()
        +cleanup()
    }
    class Github {
        +get_latest_version()
        +get_assets()
    }
    BasePlatformGadget <|-- AndroidGadget
    AndroidGadget --> Github : uses
```
Sources: [objection/utils/patchers/android.py:19-180](), [objection/utils/patchers/github.py:4-69]()

Supported architecture mappings:
- `armeabi`, `armeabi-v7a` -> `arm`
- `arm64`, `arm64-v8a` -> `arm64`
- `x86` -> `x86`
- `x86_64` -> `x86_64`

Sources: [objection/utils/patchers/android.py:27-34]()

## AndroidPatcher Lifecycle

The `AndroidPatcher` class (`[objection/utils/patchers/android.py:182-999]`) controls the step-by-step modification of the APK package structure.

```mermaid
sequenceDiagram
    participant MGP as "mobile_packages.py"
    participant AP as "AndroidPatcher"
    participant Tool as "apktool / apksigner"

    MGP->>AP: unpack_apk()
    AP->>Tool: apktool decode source.apk
    MGP->>AP: inject_internet_permission()
    MGP->>AP: flip_debug_flag_to_true()
    MGP->>AP: add_network_security_config()
    MGP->>AP: inject_load_library()
    MGP->>AP: add_gadget_to_apk()
    MGP->>Tool: apktool b temp_dir -o objection.apk
    MGP->>Tool: zipalign & apksigner
```
Sources: [objection/commands/mobile_packages.py:99-264](), [objection/utils/patchers/android.py:182-998]()

### 1. Decoding and Manifest Modification
The patcher decodes the target APK using `apktool` (`[objection/utils/patchers/android.py:394-451]()`). It then parses `AndroidManifest.xml` via `ElementTree` to perform several critical adjustments:
- **Internet Permission Injection**: Ensures `android.permission.INTERNET` is declared so the gadget can communicate with Frida clients (`[objection/utils/patchers/android.py:484-519]()`).
- **Debuggable Flag**: Sets `android:debuggable="true"` if requested (`[objection/utils/patchers/android.py:574-600]()`).
- **extractNativeLibs**: Modifies or ensures `android:extractNativeLibs="true"` is present in the `<application>` node, ensuring native libraries are unpacked correctly on modern Android versions (`[objection/utils/patchers/android.py:452-483]()`).
- **Network Security Configuration**: Injects a custom `network_security_config.xml` referencing user certificates if `--network-security-config` is supplied (`[objection/utils/patchers/android.py:520-573]()`).

Sources: [objection/utils/patchers/android.py:394-600]()

### 2. Smali Injection of System.loadLibrary
To ensure execution of the Frida Gadget, `AndroidPatcher.inject_load_library()` (`[objection/utils/patchers/android.py:601-854]()`) targets the application's launchable activity (or a user-specified `--target-class`). It locates the corresponding Smali file, identifies or creates a static class initializer (`.method public static constructor <clinit>()V`), and injects:
```smali
const-string v0, "frida-gadget"
invoke-static {v0}, Ljava/lang/System;->loadLibrary(Ljava/lang/String;)V
```
It adjusts `.locals` declarations in the Smali method to accommodate the extra register usage (`[objection/utils/patchers/android.py:750-854]()`).

Sources: [objection/utils/patchers/android.py:601-854]()

### 3. Adding Native Libraries and Configuration
The patcher creates the appropriate target directory under `lib/{architecture}/` within the decoded tree and copies `libfrida-gadget.so` into it (`[objection/utils/patchers/android.py:855-880]()`). If a gadget configuration JSON (`gadget.config.json`) is specified, it is placed alongside the shared library (`[objection/commands/mobile_packages.py:151-154]`).

Sources: [objection/utils/patchers/android.py:855-880](), [objection/commands/mobile_packages.py:151-154]()

### 4. Rebuilding, Alignment, and Signing
Once modifications are complete, `AndroidPatcher.build_new_apk()` repackages the directory using `apktool` (`[objection/utils/patchers/android.py:881-910]()`). The resulting APK is processed via `zipalign` for 4-byte boundary alignment and signed using `apksigner` with objection's bundled test keystore (`objection.jks`), unless `--skip-signing` is specified (`[objection/utils/patchers/android.py:911-998]()`).

Sources: [objection/utils/patchers/android.py:881-998]()

## Required External Tools

`AndroidPatcher.are_requirements_met()` validates the presence of essential command-line binaries on the host system (`[objection/utils/patchers/android.py:185-262]`).

| Tool | Purpose | Source / Installation Reference |
|------|---------|---------------------------------|
| `aapt` / `aapt2` | Asset packaging and resource processing | `apt install aapt` |
| `adb` | Device interaction and architecture detection | `apt install adb` / `brew install adb` |
| `apksigner` | Signing built APK packages | `apt install apksigner` |
| `apktool` | Decoding and rebuilding APKs | [https://apktool.org/docs/install](https://apktool.org/docs/install) |
| `zipalign` | Aligning archive entries | `apt install zipalign` |

Sources: [objection/utils/patchers/android.py:185-262]()

---

# Page: iOS IPA Patching

# iOS IPA Patching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [objection/commands/mobile_packages.py](objection/commands/mobile_packages.py)
- [objection/console/cli.py](objection/console/cli.py)
- [objection/utils/patchers/android.py](objection/utils/patchers/android.py)
- [objection/utils/patchers/base.py](objection/utils/patchers/base.py)
- [objection/utils/patchers/ios.py](objection/utils/patchers/ios.py)
- [tests/console/test_cli.py](tests/console/test_cli.py)
- [tests/utils/patchers/test_ios.py](tests/utils/patchers/test_ios.py)

</details>



## Purpose and Scope

This document details the technical implementation of iOS IPA patching within the objection framework (`objection/utils/patchers/ios.py` [objection/utils/patchers/ios.py:1-525]()). The patching pipeline enables dynamic instrumentation and runtime analysis of iOS applications on non-jailbroken devices by injecting the Frida Gadget into a target Mach-O binary. This process involves dependency verification via `BasePlatformPatcher` [objection/utils/patchers/base.py:104-150](), gadget retrieval through `IosGadget` [objection/utils/patchers/ios.py:17-135](), and application re-packaging via `IosPatcher` [objection/utils/patchers/ios.py:136-525](). For Android APK patching, see [Android APK Patching](#3.1).

Sources: [objection/utils/patchers/base.py:104-150](), [objection/utils/patchers/ios.py:17-525]()

## Overview and Pipeline Architecture

The iOS patching pipeline is orchestrated by `patch_ios_ipa()` [objection/commands/mobile_packages.py:13-97]() in response to the CLI command `patchipa` [objection/console/cli.py:217-245](). It coordinates configuration checks, gadget acquisition, payload extraction, binary modification, dylib injection, code signing, and IPA repackaging.

```mermaid
flowchart TD
    Start["User CLI Command: patchipa"] --> CheckReq["BasePlatformPatcher._check_commands()"]
    CheckReq --> GetGadget["IosGadget.download() & unpack()"]
    GetGadget --> Extract["IosPatcher.extract_ipa()"]
    Extract --> TargetBinary["IosPatcher.set_application_binary()"]
    TargetBinary --> InjectDylib["IosPatcher.patch_and_codesign_binary()"]
    InjectDylib --> Repackage["IosPatcher.archive_and_codesign()"]
    Repackage --> FinalIPA["Patched IPA Output"]
```

Sources: [objection/commands/mobile_packages.py:13-97](), [objection/utils/patchers/ios.py:17-135](), [objection/utils/patchers/ios.py:136-525](), [objection/utils/patchers/base.py:104-150]()

## BasePlatformPatcher Dependency Verification

Before any patching operations begin, `BasePlatformPatcher` [objection/utils/patchers/base.py:104-150]() verifies that the underlying host system (macOS) contains all required command-line utilities. The `required_commands` dictionary defined in `IosPatcher` [objection/utils/patchers/ios.py:139-165]() specifies dependencies including `xcodebuild`, `applesign`, `insert_dylib`, `codesign`, `security`, `zip`, `unzip`, and `plutil`.

```mermaid
classDiagram
    class BasePlatformPatcher {
        +dict required_commands
        +bool have_all_commands
        +_check_commands() bool
        +are_requirements_met() bool
    }
    class IosPatcher {
        +dict required_commands
        +__init__()
        +set_provsioning_profile()
        +extract_ipa()
        +set_application_binary()
        +patch_and_codesign_binary()
        +archive_and_codesign()
    }
    BasePlatformPatcher <|-- IosPatcher : inherits
```

The `_check_commands()` method iterates over `required_commands`, executing `shutil.which(cmd)` [objection/utils/patchers/base.py:131]() to resolve absolute binary paths and populating the dictionary with execution locations. If any utility is missing, it prints an installation helper message and returns `False`, aborting the patching sequence (`are_requirements_met()`) [objection/utils/patchers/base.py:143-150]().

Sources: [objection/utils/patchers/base.py:104-150](), [objection/utils/patchers/ios.py:136-165]()

## IosGadget Lifecycle and Management

The `IosGadget` class [objection/utils/patchers/ios.py:17-135]() manages the download, version caching, and unpacking of the universal Frida Gadget dylib (`FridaGadget.dylib.xz`) from the GitHub release assets (`frida/frida`) [objection/utils/patchers/ios.py:93-96]().

```mermaid
sequenceDiagram
    participant CLI as "patch_ios_ipa()"
    participant Gadget as "IosGadget"
    participant GH as "Github"
    
    CLI->>Gadget: __init__(github)
    CLI->>GH: get_latest_version()
    CLI->>Gadget: get_local_version('ios_universal')
    alt Version Mismatch or Missing
        CLI->>Gadget: download()
        Gadget->>GH: get_assets()
        GH-->>Gadget: asset list (ios-universal.dylib.xz)
        Gadget->>Gadget: unpack() (lzma.open)
        Gadget->>Gadget: set_local_version('ios_universal', version)
        Gadget->>Gadget: cleanup()
    end
```

The local storage path is resolved under the global objection directory `~/.objection/ios/` (`ios_dylib_path`) [objection/utils/patchers/ios.py:20-22](). Version persistence is maintained via JSON state tracking in `gadget_versions` [objection/utils/patchers/base.py:13-14]().

Sources: [objection/commands/mobile_packages.py:35-63](), [objection/utils/patchers/ios.py:17-135](), [objection/utils/patchers/base.py:11-14]()

## IosPatcher Lifecycle and Implementation

Once dependencies and the Frida gadget are verified, `IosPatcher` [objection/utils/patchers/ios.py:136-525]() executes the core transformation lifecycle.

### Provisioning Profile Resolution

The method `set_provsioning_profile()` [objection/utils/patchers/ios.py:192-211]() handles code-signing credentials. If a `--provision-file` is explicitly provided, it uses it directly. Otherwise, it recursively scans `~/Library/Developer/Xcode/DerivedData/` for `.mobileprovision` files [objection/utils/patchers/ios.py:215-218](), parses their expiration dates and entitlements, and selects the profile with the longest remaining validity. The application's bundle identifier (`bundle_id`) is extracted from this profile if not explicitly overridden [objection/utils/patchers/ios.py:205-210]().

### IPA Extraction

The `extract_ipa()` method creates a temporary working environment (`tempfile.mkstemp`) [objection/utils/patchers/ios.py:184](), copies the target source IPA, and unzips its contents into a `Payload/` directory. If `--unzip-unicode` is set, explicit decoding adjustments are made to accommodate non-ASCII archive filenames.

### Binary Targeting and insert_dylib Injection

The method `set_application_binary()` [objection/utils/patchers/ios.py:305-329]() locates the main application bundle (`.app`) inside the extracted payload and identifies the Mach-O executable file using `Info.plist` parsing (`CFBundleExecutable`).

```mermaid
flowchart TD
    Start[IosPatcher.patch_and_codesign_binary] --> CreateDir["Create Frameworks/ Directory"]
    CreateDir --> CopyDylib["Copy FridaGadget.dylib to Frameworks/"]
    CopyDylib --> CheckConfig["Check for Gadget Config or Script Source"]
    CheckConfig --> Insert["Execute insert_dylib on Binary"]
    Insert --> SignDylibs["Iterate & codesign all Frameworks/*.dylib"]
    SignDylibs --> End[Ready for Repackaging]
```

The injection step executes `insert_dylib` via shell delegation (`delegator.run`) to inject a load command (`LC_LOAD_DYLIB`) pointing to `@executable_path/Frameworks/FridaGadget.dylib` directly into the Mach-O binary headers.

### Codesign and Repackaging

Following binary injection, `patch_and_codesign_binary()` [objection/utils/patchers/ios.py:330-393]() signs the injected dylib and any supporting frameworks using the system `codesign` utility and the provided signature identity (`--codesign-signature`). Finally, `archive_and_codesign()` [objection/utils/patchers/ios.py:395-445]() repacks the payload directory into a new archive (`.ipa`) and signs it using `applesign` combined with the resolved provisioning profile.

Sources: [objection/utils/patchers/ios.py:136-525](), [objection/commands/mobile_packages.py:13-97]()

---

# Page: Android Exploration

# Android Exploration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/src/android/keystore.ts](agent/src/android/keystore.ts)
- [agent/src/android/pinning.ts](agent/src/android/pinning.ts)
- [agent/src/android/root.ts](agent/src/android/root.ts)
- [agent/src/rpc/android.ts](agent/src/rpc/android.ts)
- [objection/console/commands.py](objection/console/commands.py)

</details>



This document provides a high-level overview of the Android-specific exploration capabilities provided by objection. Objection enables runtime inspection, security mechanism bypassing, and manipulation of Android applications through Frida-powered instrumentation. 

For detailed technical guides on specific subsystems, refer to the child pages linked throughout this document.

## Android Exploration Architecture

Android exploration commands issued via the CLI interface are routed through the Python command layer and dispatched across the RPC bridge to the Frida agent residing inside the target Android application. The agent delegates these requests to specialized TypeScript modules under `agent/src/android/`.

```mermaid
graph TD
    CLI["CLI Command Group\nobjection/console/commands.py"] -->|"invokes"| PythonCmd["Python Android Commands\nobjection/commands/android/"]
    PythonCmd -->|"RPC call"| RpcAndroid["android object\nagent/src/rpc/android.ts"]
    
    subgraph "Host Environment"
        CLI
        PythonCmd
    end
    
    subgraph "Target Android Application"
        RpcAndroid --> Hooking["hooking.ts"]
        RpcAndroid --> Root["root.ts"]
        RpcAndroid --> Pinning["pinning.ts"]
        RpcAndroid --> Intent["intent.ts"]
        RpcAndroid --> UI["userinterface.ts"]
        RpcAndroid --> Keystore["keystore.ts"]
    end
```
Sources: [objection/console/commands.py:12-22](), [agent/src/rpc/android.ts:27-96]()

---

## 4.1. Android Hooking

Objection provides robust class and method discovery, dynamic code inspection, and runtime method interception. Users can list loaded classes, inspect class loaders, watch method executions with argument and return value dumping, and override return values to alter application logic.

For complete details on enumeration, method watching flags (`--dump-args`, `--dump-backtrace`, `--dump-return`), lazy pattern matching, and return value overriding, see [Android Hooking](#4.1).

Sources: [objection/commands/android/hooking.py:1-420](), [agent/src/android/hooking.ts:1-583]()

---

## 4.2. Android Root Detection Bypass

Root detection mechanisms attempt to prevent applications from running on rooted devices by checking for binary files (such as `su`), executing shell commands, inspecting build properties (`test-keys`), or utilizing third-party libraries like RootBeer. Objection can simulate or completely bypass these checks by intercepting calls to `java.io.File.exists()`, `java.lang.Runtime.exec()`, and library-specific APIs.

For details on bypassing RootBeer, JailMonkey, and standard filesystem/runtime checks, see [Android Root Detection Bypass](#4.2).

Sources: [agent/src/android/root.ts:1-469]()

---

## 4.3. Android SSL Pinning Bypass

To inspect encrypted HTTPS traffic flowing through proxy tools, objection bypasses certificate pinning implementations. The Frida agent targets multiple layers of certificate validation, including custom `TrustManager` implementations initialized via `SSLContext.init()`, OkHttp3 `CertificatePinner`, Conscrypt `TrustManagerImpl`, and platform-specific Cordova/Appcelerator frameworks.

For information on custom trust manager injection, OkHttp3 hooks, and quiet mode operations, see [Android SSL Pinning Bypass](#4.3).

Sources: [agent/src/android/pinning.ts:1-392]()

---

## 4.4. Android Intents

Android intents facilitate communication between application components (activities, services, and broadcast receivers). Objection provides utilities to construct, analyze, and dispatch intents dynamically at runtime. This allows security engineers to invoke exported activities or background services directly from the console.

For details on intent analysis, starting activities, and dispatch helpers, see [Android Intents](#4.4).

Sources: [agent/src/android/intent.ts](), [agent/src/rpc/android.ts:72-76]()

---

## 4.5. Android UI Interaction

UI interaction features enable testers to capture screenshots and override security flags such as `FLAG_SECURE`, which normally prevents screen captures and recent-task thumbnail previews. 

For implementation details on taking screenshots and modifying window flags via `userinterface.ts`, see [Android UI Interaction](#4.5).

Sources: [agent/src/android/userinterface.ts](), [agent/src/rpc/android.ts:93-96]()

---

## 4.6. Android Keystore and Utilities

Objection includes comprehensive utilities for inspecting cryptographic keys stored in the Android KeyStore (`java.security.KeyStore`), monitoring clipboard changes, executing shell commands, configuring upstream proxies, and performing deoptimization.

For details on KeyStore enumeration, clipboard monitoring, shell execution, proxy configuration, and code generation utilities, see [Android Keystore and Utilities](#4.6).

Sources: [agent/src/android/keystore.ts:1-252](), [agent/src/rpc/android.ts:27-96]()

---

# Page: Android Hooking

# Android Hooking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/src/android/hooking.ts](agent/src/android/hooking.ts)
- [agent/src/rpc/android.ts](agent/src/rpc/android.ts)
- [objection/commands/android/hooking.py](objection/commands/android/hooking.py)
- [objection/console/commands.py](objection/console/commands.py)
- [tests/commands/android/test_hooking.py](tests/commands/android/test_hooking.py)

</details>



## Purpose and Scope

This document details the Android hooking subsystem within the `objection` framework [objection/commands/android/hooking.py:1](), [agent/src/android/hooking.ts:1](). It covers runtime exploration and instrumentation of Java methods, including class and method enumeration, class loader inspection, method watching with arguments/backtrace/return value dumping (`--dump-args`, `--dump-backtrace`, `--dump-return`), lazy pattern notification (`notify`), search and enumeration (`search`), and method return value overriding (`set return_value`). Both the Python CLI command bindings and the TypeScript Frida agent implementations are covered.

For iOS-specific hooking capabilities, see [iOS Hooking](#5.1).

Sources: [objection/commands/android/hooking.py:1](), [agent/src/android/hooking.ts:1]()

## Architecture and Command Flow

The Android hooking subsystem bridges the Python CLI layer (`objection/commands/android/hooking.py`) with the TypeScript Frida agent (`agent/src/android/hooking.ts`) via RPC exports exposed in `agent/src/rpc/android.ts`.

### Subsystem Architecture

```mermaid
graph TD
    subgraph PythonCLI["Python CLI Layer"]
        A["objection.commands.android.hooking.watch"]
        B["objection.state.connection.state_connection.get_api"]
    end
    
    subgraph RPCBridge["RPC Bridge"]
        C["agent.src.rpc.android.android.androidHookingWatch"]
    end
    
    subgraph FridaAgent["TypeScript Frida Agent"]
        D["agent.src.android.hooking.watch"]
        E["frida-java-bridge Java.use"]
    end
    
    A -->|"Calls API"| B
    B -->|"RPC invoke"| C
    C -->|"Executes"| D
    D -->|"Instruments"| E
```

Sources: [objection/commands/android/hooking.py:231](), [agent/src/rpc/android.ts:59](), [agent/src/android/hooking.ts:1]()

### Hook Execution Sequence

```mermaid
sequenceDiagram
    participant User as "User CLI"
    participant PyCmd as "objection.commands.android.hooking.watch"
    participant RPC as "agent.src.rpc.android.android"
    participant AgentHook as "agent.src.android.hooking.watchMethod"
    participant JavaApp as "Java.use()"
    
    User->>PyCmd: "android hooking watch class.method"
    PyCmd->>RPC: "androidHookingWatch(pattern, args, backtrace, ret)"
    RPC->>AgentHook: "watch(pattern, watchArgs, watchBacktrace, watchRet)"
    AgentHook->>JavaApp: "Modify m.implementation"
    Note over AgentHook,JavaApp: "Method call intercepted at runtime"
    JavaApp->>AgentHook: "Method invoked"
    AgentHook->>User: "Print arguments, backtrace, or return value"
```

Sources: [objection/commands/android/hooking.py:231-258](), [agent/src/android/hooking.ts:339-411](), [agent/src/rpc/android.ts:59-60]()

## Core Hooking Operations and Commands

### Listing Classes and Class Loaders

Classes loaded in the runtime memory space can be enumerated using `android hooking list classes`, which invokes `android_hooking_get_classes()` on the RPC API [objection/commands/android/hooking.py:143-160](), [agent/src/android/hooking.ts:42-46](). Similarly, registered class loaders can be inspected via `android hooking list class_loaders`, calling `android_hooking_get_class_loaders()` [objection/commands/android/hooking.py:162-177](), [agent/src/android/hooking.ts:48-63]().

```
android hooking list classes
android hooking list class_loaders
```

Sources: [objection/commands/android/hooking.py:143-177](), [agent/src/android/hooking.ts:42-63]()

### Method Enumeration and Inspection

To inspect the methods available on a specific Java class, use `android hooking list class_methods <class name>` [objection/commands/android/hooking.py:179-200](). This queries `getClassMethods(className)` in the agent, which invokes `getDeclaredMethods()` on the Java class handle [agent/src/android/hooking.ts:135-143]().

```
android hooking list class_methods com.example.app.SecurityManager
```

Sources: [objection/commands/android/hooking.py:179-200](), [agent/src/android/hooking.ts:135-143]()

### Watching Methods

The `watch` command hooks Java methods dynamically based on a pattern. The Python CLI command `watch()` validates arguments and invokes `android_hooking_watch` [objection/commands/android/hooking.py:231-258](). The TypeScript agent implements `watch()` and `watchMethod()` utilizing `frida-java-bridge` to wrap method overloads and intercept executions [agent/src/android/hooking.ts:339-411]().

Supported flags:
- `--dump-args`: Logs method arguments passed during invocation.
- `--dump-backtrace`: Prints a Java stack trace (`Throwable().getStackTrace()`) upon invocation.
- `--dump-return`: Logs the return value of the method.

```
android hooking watch com.example.app.SecurityManager.isRooted --dump-return --dump-args
```

Sources: [objection/commands/android/hooking.py:231-258](), [agent/src/android/hooking.ts:339-411]()

### Lazy Pattern Watching (`notify`)

When targeting classes that may not be loaded immediately at startup, `android hooking notify` sets up a periodic polling mechanism via `lazyWatchForPattern()` [objection/commands/android/hooking.py:203-229](), [agent/src/android/hooking.ts:73-122](). It uses `javaEnumerate()` to check for class availability every 5 seconds, attaching hooks automatically once loaded [agent/src/android/hooking.ts:73-122]().

```
android hooking notify com.example.delayed.Class.method --dump-args
```

Sources: [objection/commands/android/hooking.py:203-229](), [agent/src/android/hooking.ts:73-122]()

### Search and Enumeration

The `search` command performs wildcard queries across loaded classes and methods via `javaEnumerate()` [objection/commands/android/hooking.py:261-327](), [agent/src/android/hooking.ts:124-133]().

```
android hooking search "*SSL*!check*" --json output.json
```

Sources: [objection/commands/android/hooking.py:261-327](), [agent/src/android/hooking.ts:124-133]()

### Overriding Return Values

To modify application logic at runtime, return values can be overridden using `android hooking set return_value` [objection/commands/android/hooking.py:391-420](), [agent/src/android/hooking.ts:527-583](). This calls `android_hooking_set_method_return()` on the RPC interface, forcing a specific overload to return a boolean value (`true` or `false`) [agent/src/rpc/android.ts:57-58]().

```
android hooking set return_value "com.example.app.SecurityManager.isRooted" false
```

Sources: [objection/commands/android/hooking.py:391-420](), [agent/src/rpc/android.ts:57-58](), [agent/src/android/hooking.ts:527-583]()

## Troubleshooting and Common Issues

| Problem | Root Cause | Remediation / Code Reference |
|---------|------------|------------------------------|
| `ClassNotFoundException` | Class not yet loaded by runtime ClassLoader | Use `android hooking notify` [agent/src/android/hooking.ts:73-122]() |
| Overload Mismatch | Multiple method signatures sharing the same name | Specify overload signature explicitly [agent/src/android/hooking.ts:210-214]() |
| Custom ClassLoader Failure | Default `Java.use()` fails across isolated loaders | Inspect loaders with `list class_loaders` or `getClassHandle()` [agent/src/android/hooking.ts:157-177]() |

Sources: [agent/src/android/hooking.ts:27-30](), [agent/src/android/hooking.ts:48-63](), [agent/src/android/hooking.ts:157-177]()

---

# Page: Android Root Detection Bypass

# Android Root Detection Bypass

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/src/android/keystore.ts](agent/src/android/keystore.ts)
- [agent/src/android/pinning.ts](agent/src/android/pinning.ts)
- [agent/src/android/root.ts](agent/src/android/root.ts)
- [objection/commands/android/root.py](objection/commands/android/root.py)
- [objection/console/helpfiles/android.hooking.set.return_value.txt](objection/console/helpfiles/android.hooking.set.return_value.txt)
- [objection/console/helpfiles/android.root.disable.txt](objection/console/helpfiles/android.root.disable.txt)
- [objection/console/helpfiles/android.root.simulate.txt](objection/console/helpfiles/android.root.simulate.txt)
- [tests/commands/android/test_root.py](tests/commands/android/test_root.py)

</details>



## Purpose and Scope

This document details how objection bypasses root detection mechanisms in Android applications. Root detection is a security feature implemented in many Android applications to prevent them from executing on rooted devices. Objection provides Frida-based hooking capabilities to intercept and manipulate common root detection mechanisms, allowing security researchers to analyze applications on rooted devices.

For information about iOS jailbreak detection bypass, see [iOS Jailbreak Detection Bypass](#5.2).

Sources: [objection/console/helpfiles/android.root.disable.txt:1-10](), [agent/src/android/root.ts:1-292]()

## Root Detection Overview

Android root detection mechanisms typically rely on a combination of file system enumeration, command execution, system property inspections, and specialized third-party libraries.

```mermaid
flowchart TD
    subgraph "Root Detection Methods in agent/src/android/root.ts"
        direction TB
        A["FileSystem Checks"] --> |"Uses"|A1["fileExistsCheck()"]
        B["Command Execution"] --> |"Uses"|B1["execSuCheck()"]
        C["Property Checks"] --> |"Uses"|C1["testKeysCheck()"]
        D["Library Checks"] --> |"Uses"|D1["rootBeerIsRooted()"]
    end

    subgraph "Common Root Indicators"
        E["/system/bin/su"]
        F["/system/xbin/su"]
        G["/data/local/xbin/su"]
        H["/system/app/Superuser.apk"]
        I["/system/xbin/daemonsu"]
    end
    
    A1 --> E
    A1 --> F
    A1 --> G
    A1 --> H
    A1 --> I
```

Sources: [agent/src/android/root.ts:12-28]()

## Objection's Approach to Bypassing Root Detection

Objection exposes commands via the Python CLI (`objection/commands/android/root.py`) which invoke RPC methods handled by the TypeScript Frida agent (`agent/src/android/root.ts`). These hooks intercept target methods and modify their return values or throw expected exceptions (such as `java.io.IOException`) depending on whether the user is disabling root detection or simulating a rooted environment.

```mermaid
sequenceDiagram
    participant CLI as "objection/commands/android/root.py"
    participant Agent as "agent/src/android/root.ts"
    participant App as "Android Application"
    
    CLI->>Agent: android_root_detection_disable() / enable()
    App->>Agent: Check for root (e.g. File.exists)
    Note over Agent: Intercepted by fileExistsCheck()
    Agent-->>App: Return modified boolean (true/false)
```

Sources: [objection/commands/android/root.py:1-25](), [agent/src/android/root.ts:77-104]()

## Supported Root Detection Mechanisms

### Basic Root Detection Techniques

Objection hooks the following fundamental Java APIs:

1. **Test Keys Check (`testKeysCheck`)**: Intercepts `java.lang.String.contains` [agent/src/android/root.ts:32-46]() when inspecting properties for `"test-keys"`.
2. **Execution of 'su' (`execSuCheck`)**: Intercepts `java.lang.Runtime.exec` [agent/src/android/root.ts:54-71]() to allow or throw an `IOException` (`objection anti-root`) when commands ending in `su` are executed.
3. **File Existence Check (`fileExistsCheck`)**: Intercepts `java.io.File.exists` [agent/src/android/root.ts:79-100]() against a predefined array of common root paths (`commonPaths`) [agent/src/android/root.ts:14-28]().

Sources: [agent/src/android/root.ts:30-104]()

### RootBeer Library Support

Objection provides comprehensive coverage for the `com.scottyab.rootbeer.RootBeer` library. The TypeScript agent hooks multiple methods to control their return values:

| RootBeer Method | Agent Implementation Function | Purpose |
|-----------------|-------------------------------|---------|
| `isRooted()` | `rootBeerIsRooted()` | Main detection entry point [agent/src/android/root.ts:108-141]() |
| `checkForBinary()` | `rootBeerCheckForBinary()` | Searches for binaries [agent/src/android/root.ts:143-174]() |
| `checkForDangerousProps()` | `rootBeerCheckForDangerousProps()` | Examines dangerous system properties [agent/src/android/root.ts:176-207]() |
| `detectRootCloakingApps()` | `rootBeerDetectRootCloakingApps()` | Detects root-hiding applications [agent/src/android/root.ts:209-220]() |

Sources: [agent/src/android/root.ts:106-220]()

### JailMonkey React Native Bypass

For React Native applications utilizing the JailMonkey library, objection intercepts module constant resolution to return clean state indicators, ensuring checks for rooted devices, mock locations, and external storage flags return false.

Sources: [agent/src/android/root.ts:221-292]()

## Usage and CLI Commands

Root detection bypass features are controlled via the console CLI commands:

- **Disable Root Detection**: 
  ```
  android root disable
  ```
  Invokes `disable()` in `objection/commands/android/root.py:4-14`, calling `state_connection.get_api().android_root_detection_disable()`.

- **Simulate Rooted Environment**: 
  ```
  android root simulate
  ```
  Invokes `simulate()` in `objection/commands/android/root.py:16-26`, calling `state_connection.get_api().android_root_detection_enable()`.

Sources: [objection/commands/android/root.py:1-25](), [objection/console/helpfiles/android.root.disable.txt:1-18](), [objection/console/helpfiles/android.root.simulate.txt:1-10]()

## Technical Implementation and Data Flow

```mermaid
flowchart TD
    subgraph "Python CLI Space"
        A["disable() / simulate()"] --> B["state_connection.get_api()"]
    end

    subgraph "RPC & Frida Agent Space"
        B --> C["android_root_detection_disable()"]
        C --> D["wrapJavaPerform()"]
        D --> E["testKeysCheck()"]
        D --> F["execSuCheck()"]
        D --> G["fileExistsCheck()"]
        D --> H["rootBeerIsRooted()"]
    end
```

Sources: [objection/commands/android/root.py:4-25](), [agent/src/android/root.ts:30-141]()

## Common Root Paths Monitored

The file existence check compares absolute paths against `commonPaths` defined in the agent:

```typescript
const commonPaths = [
  "/data/local/bin/su",
  "/data/local/su",
  "/data/local/xbin/su",
  "/dev/com.koushikdutta.superuser.daemon/",
  "/sbin/su",
  "/system/app/Superuser.apk",
  "/system/bin/failsafe/su",
  "/system/bin/su",
  "/system/etc/init.d/99SuperSUDaemon",
  "/system/sd/xbin/su",
  "/system/xbin/busybox",
  "/system/xbin/daemonsu",
  "/system/xbin/su",
];
```

Sources: [agent/src/android/root.ts:14-28]()

---

# Page: Android SSL Pinning Bypass

# Android SSL Pinning Bypass

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/src/android/keystore.ts](agent/src/android/keystore.ts)
- [agent/src/android/pinning.ts](agent/src/android/pinning.ts)
- [agent/src/android/root.ts](agent/src/android/root.ts)
- [objection/commands/android/pinning.py](objection/commands/android/pinning.py)
- [objection/console/helpfiles/android.sslpinning.disable.txt](objection/console/helpfiles/android.sslpinning.disable.txt)
- [objection/console/helpfiles/android.sslpinning.txt](objection/console/helpfiles/android.sslpinning.txt)

</details>



## Purpose and Scope

This document details the Android SSL Pinning Bypass capabilities within the `objection` framework, implemented via the Frida agent in `agent/src/android/pinning.ts` and triggered by Python CLI commands in `objection/commands/android/pinning.py`. It covers how objection intercepts and neutralizes various SSL certificate pinning mechanisms in Android applications to facilitate security analysis. For iOS certificate pinning bypasses, see [iOS SSL Pinning Bypass](#5.3).

Sources: [agent/src/android/pinning.ts:1-20](), [objection/commands/android/pinning.py:16-26]()

## Introduction to SSL Pinning

SSL Pinning is a client-side defense mechanism designed to prevent man-in-the-middle (MitM) attacks by hard-coding or dynamically validating specific server certificates or public keys. When enabled, applications reject connections to servers whose presented certificate chain does not match the pinned reference, blocking interception proxies like Burp Suite or Charles Proxy.

```mermaid
flowchart TD
    App["AndroidApp"] -->|ConnectsTo| Server["RemoteServer"]
    App -->|ValidatesCertificateAgainst| Pins["HardCodedCertificatePins"]
    Pins -->|IfMatch| Secure["SecureConnection"]
    Pins -->|IfNoMatch| Reject["ConnectionRejected"]
```
Sources: [agent/src/android/pinning.ts:20-40]()

## Objection's Bypass Architecture

The bypass engine is initialized via `android sslpinning disable` [objection/console/helpfiles/android.sslpinning.disable.txt:1-10](), which invokes `android_ssl_pinning_disable()` in Python [objection/commands/android/pinning.py:16-26](). This dispatches a job to the Frida agent to hook multiple Java networking layers and certificate validation routines simultaneously.

```mermaid
graph TD
    User(["User"]) -->|Executes| Command["android_ssl_pinning_disable"]
    Command -->|Invokes| RPC["api.android_ssl_pinning_disable()"]
    
    subgraph "agent/src/android/pinning.ts"
        RPC -->|Registers| Job["android-sslpinning-disable Job"]
        Job -->|Executes| TM["sslContextEmptyTrustManager"]
        Job -->|Executes| OK3["okHttp3CertificatePinnerCheck"]
        Job -->|Executes| OK3Alt["okHttp3CertificatePinnerCheckOkHttp"]
        Job -->|Executes| Ti["appceleratorTitaniumPinningTrustManager"]
        Job -->|Executes| TMImpl["trustManagerImplVerifyChainCheck"]
        Job -->|Executes| PG["phoneGapSSLCertificateChecker"]
    end
    
    subgraph "Target Android Runtime"
        TM -->|Hooks| SSLContext["javax.net.ssl.SSLContext.init"]
        OK3 -->|Hooks| CertPinner["okhttp3.CertificatePinner.check"]
        OK3Alt -->|Hooks| CertPinnerAlt["okhttp3.CertificatePinner.check$okhttp"]
        Ti -->|Hooks| TiManager["appcelerator.titanium.PinningTrustManager"]
        TMImpl -->|Hooks| TMVerify["com.android.org.conscrypt.TrustManagerImpl.verifyChain"]
        PG -->|Hooks| PGChecker["nl.xservices.plugins.SSLCertificateChecker"]
    end
```
Sources: [objection/commands/android/pinning.py:16-26](), [agent/src/android/pinning.ts:20-309]()

## Bypass Methods

Objection bundles multiple independent hooks targeting distinct Java APIs and third-party networking libraries.

### Generic TrustManager Bypass (`SSLContext.init`)

The function `sslContextEmptyTrustManager()` targets `javax.net.ssl.SSLContext` [agent/src/android/pinning.ts:22-86](). It dynamically registers a custom `javax.net.ssl.X509TrustManager` implementation via `Java.registerClass()` that accepts all client/server certificates without validation, and overrides `SSLContext.init()` to inject this custom manager.

```mermaid
sequenceDiagram
    participant App as "Android Application"
    participant SSLContext as "javax.net.ssl.SSLContext"
    participant CustomTM as "com.sensepost.test.TrustManager"
    
    App->>SSLContext: init(keyManager, trustManager, secureRandom)
    Note over SSLContext: Intercepted by objection
    SSLContext->>CustomTM: Replace trustManager array with custom instance
    CustomTM->>SSLContext: checkServerTrusted() returns silently
    SSLContext->>App: Connection marked trusted
```
Sources: [agent/src/android/pinning.ts:22-86]()

### OkHttp3 CertificatePinner Bypass

Objection provides two hooks for OkHttp3 to neutralize `okhttp3.CertificatePinner`:
- `okHttp3CertificatePinnerCheck()`: Hooks `CertificatePinner.check(java.lang.String, java.util.List)` to return without throwing exceptions [agent/src/android/pinning.ts:88-136]().
- `okHttp3CertificatePinnerCheckOkHttp()`: Hooks the obfuscated or Kotlin-compiled `CertificatePinner.check$okhttp()` method [agent/src/android/pinning.ts:138-187]().

Sources: [agent/src/android/pinning.ts:88-187]()

### Appcelerator Titanium and Conscrypt / TrustManagerImpl Bypasses

- **Appcelerator Titanium**: Hooks `PinningTrustManager.checkServerTrusted()` to bypass custom Titanium mobile pinning implementations.
- **Conscrypt (`TrustManagerImpl`)**: Hooks `TrustManagerImpl.verifyChain()` and `TrustManagerImpl.checkTrustedRecursive()` to bypass modern Android platform-level certificate validation routines.

Sources: [agent/src/android/pinning.ts:188-309]()

### PhoneGap / Cordova Plugin Bypass

Targets the `nl.xservices.plugins.SSLCertificateChecker` plugin frequently used in hybrid Cordova applications, overriding its `execute()` method to always return a success status (`CONNECTION_SECURE`).

Sources: [agent/src/android/pinning.ts:279-309]()

## Bypass Operation Flow

```mermaid
sequenceDiagram
    participant CLI as "objection CLI"
    participant Agent as "Frida Agent (pinning.ts)"
    participant App as "Target Android App"
    participant Proxy as "MitM Proxy"

    CLI->>Agent: android_ssl_pinning_disable(quiet)
    Agent->>App: Wrap Java.perform()
    Agent->>App: Hook SSLContext.init()
    Agent->>App: Hook okhttp3.CertificatePinner.check()
    Agent->>App: Hook TrustManagerImpl methods
    
    Note over App,Proxy: TLS Handshake Initiated
    App->>Proxy: HTTPS Connection Request
    Proxy->>App: Proxy TLS Certificate
    App->>Agent: Trigger TrustManager / CertificatePinner validation
    Agent->>App: Suppress exception / Return true / Trust chain
    App->>Proxy: Established encrypted tunnel through proxy
```
Sources: [objection/commands/android/pinning.py:16-26](), [agent/src/android/pinning.ts:20-309]()

## Usage

### Basic Command

Execute the command from the objection REPL after attaching to the target package:

```bash
android sslpinning disable
```

Sources: [objection/console/helpfiles/android.sslpinning.disable.txt:1-28]()

### Quiet Mode

To suppress verbose console logs from individual hook triggers during automated testing or high-frequency traffic sessions:

```bash
android sslpinning disable --quiet
```

Sources: [objection/commands/android/pinning.py:4-14](), [objection/console/helpfiles/android.sslpinning.disable.txt:1-28]()

## Technical Implementation Details

The bypass execution leverages `Java.perform()` combined with Frida's class loader and class factory wrappers [agent/src/android/pinning.ts:38-84](). To evade basic anti-tampering checks that scan `/proc/<pid>/maps` for strings like `frida`, objection temporarily rewrites `Java.classFactory.tempFileNaming.prefix` to a neutral string before registering the custom `TrustManager` class [agent/src/android/pinning.ts:42-47]().

Sources: [agent/src/android/pinning.ts:38-84]()

## Compatibility and Limitations

While objection covers standard Java `HttpsURLConnection`, OkHttp, Volley, Retrofit, and Conscrypt implementations, certain applications employ custom native libraries (`BoringSSL` custom verification callbacks) or obfuscated custom trust verifiers that require manual analysis or custom script injection via `evaluate`.

Sources: [objection/console/helpfiles/android.sslpinning.disable.txt:21-26]()

## Related Components

- [Android Hooking](#4.1)
- [Android Root Detection Bypass](#4.2)
- [Custom Scripts and Code Generation](#10.2)

Sources: [agent/src/android/pinning.ts:1-5]()

---

# Page: Android Intents

# Android Intents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/src/android/intent.ts](agent/src/android/intent.ts)
- [agent/src/android/lib/intentUtils.ts](agent/src/android/lib/intentUtils.ts)
- [agent/src/android/lib/types.ts](agent/src/android/lib/types.ts)
- [agent/src/rpc/android.ts](agent/src/rpc/android.ts)
- [objection/commands/android/intents.py](objection/commands/android/intents.py)
- [objection/console/commands.py](objection/console/commands.py)
- [objection/console/helpfiles/android.intent.implicit_intents.txt](objection/console/helpfiles/android.intent.implicit_intents.txt)
- [tests/commands/android/test_intents.py](tests/commands/android/test_intents.py)

</details>



## Overview & Scope

This page documents how objection interfaces with Android's `Intent` system to launch activities, start services, and analyze implicit intents for security vulnerabilities during runtime analysis. The functionality bridges Python CLI commands through an RPC bridge to the TypeScript Frida agent, utilizing `frida-java-bridge` to interact directly with the Android runtime environment (`android.content.Intent`, `android.content.Context`, and `PackageManager`).

For related exploration capabilities, see [Android Exploration](#4) and [Android Hooking](#4.1).

Sources: `[agent/src/android/intent.ts:1-108](), [agent/src/android/lib/intentUtils.ts:1-60]()`

## Intent Functionality Architecture

The following diagram bridges natural language concepts to concrete code entities across the objection monorepo, illustrating the invocation flow from the Python CLI command handler to the Frida agent RPC bridge and execution modules.

### Diagram: Natural Language to Code Entities for Intent Dispatch

```mermaid
flowchart TD
    subgraph NaturalLanguage["Natural Language Space"]
        NL_Launch["Launch Activity CLI"]
        NL_Service["Launch Service CLI"]
        NL_Analyze["Analyze Implicit Intents CLI"]
    end

    subgraph CodeSpace["Code Entity Space"]
        subgraph PythonCLI["objection/commands/android/intents.py"]
            Py_Launch["launch_activity(args)"]
            Py_Service["launch_service(args)"]
            Py_Analyze["analyze_implicit_intents(args)"]
        end

        subgraph RPCBridge["state_connection.get_api()"]
            API_Launch["android_intent_start_activity()"]
            API_Service["android_intent_start_service()"]
            API_Analyze["android_intent_analyze()"]
        end

        subgraph FridaAgent["agent/src/android/intent.ts"]
            Agent_Launch["startActivity(activityClass)"]
            Agent_Service["startService(serviceClass)"]
            Agent_Analyze["analyzeImplicits(backtrace)"]
        end
    end

    NL_Launch --> Py_Launch
    NL_Service --> Py_Service
    NL_Analyze --> Py_Analyze

    Py_Launch --> API_Launch
    Py_Service --> API_Service
    Py_Analyze --> API_Analyze

    API_Launch --> Agent_Launch
    API_Service --> Agent_Service
    API_Analyze --> Agent_Analyze
```

Sources: `[objection/commands/android/intents.py:1-63](), [agent/src/rpc/android.ts:72-76](), [agent/src/android/intent.ts:1-107]()`

## Intent Commands

Objection provides three primary interactive commands within the console REPL for working with Android intents:

| Command | Description | Usage / Arguments |
|---------|-------------|-------------------|
| `android intent launch_activity` | Launches an Android activity using an explicit intent | `android intent launch_activity <activity_class>` |
| `android intent launch_service` | Launches an exported service using an explicit intent | `android intent launch_service <service_class>` |
| `android intent implicit_intents` | Hooks methods to analyze implicit intents at runtime | `android intent implicit_intents [--dump-backtrace]` |

Sources: `[objection/commands/android/intents.py:1-63](), [objection/console/helpfiles/android.intent.implicit_intents.txt:1-8]()`

## Launching Activities

The `launch_activity` command validates arguments in `objection/commands/android/intents.py` (`launch_activity`), fetches the RPC API proxy via `state_connection.get_api()`, and triggers `android_intent_start_activity()` [objection/commands/android/intents.py:30-46]().

```mermaid
sequenceDiagram
    participant User
    participant CLI as "objection/commands/android/intents.py"
    participant Agent as "agent/src/android/intent.ts"
    participant Java as "frida-java-bridge"
    
    User->>CLI: android intent launch_activity com.example.MyActivity
    CLI->>Agent: api.android_intent_start_activity("com.example.MyActivity")
    
    Agent->>Java: wrapJavaPerform()
    Java-->>Agent: Context established
    
    Agent->>Java: getApplicationContext()
    Java-->>Agent: Return application context
    
    Agent->>Java: Java.use("android.content.Intent")
    Agent->>Java: androidIntent.$new(context, newActivity)
    Agent->>Java: newIntent.setFlags(FLAG_ACTIVITY_NEW_TASK)
    Agent->>Java: context.startActivity(newIntent)
    
    Java-->>Agent: Activity dispatch requested
    Agent-->>CLI: Success notification
    CLI-->>User: Display confirmation
```

### Implementation Details

In `agent/src/android/intent.ts`, `startActivity` [agent/src/android/intent.ts:18-42]() performs the following steps:
1. Wraps execution in `wrapJavaPerform()` to ensure a valid Java VM thread attachment.
2. Retrieves the application context via `getApplicationContext()` [agent/src/android/intent.ts:26]().
3. Instantiates `android.content.Intent` using `Java.use("android.content.Intent")` [agent/src/android/intent.ts:29]().
4. Obtains the target class reference (`.class`) and instantiates the intent with `androidIntent.$new(context, newActivity)` [agent/src/android/intent.ts:32-36]().
5. Sets the `FLAG_ACTIVITY_NEW_TASK` (`0x10000000`) flag to satisfy Android's non-activity context launch requirements [agent/src/android/intent.ts:13-37]().
6. Invokes `context.startActivity(newIntent)` [agent/src/android/intent.ts:39]().

Sources: `[agent/src/android/intent.ts:18-42](), [objection/commands/android/intents.py:30-46]()`

## Launching Services

Services are launched similarly via `launch_service` [objection/commands/android/intents.py:48-63]() and `startService()` [agent/src/android/intent.ts:45-69]().

### Implementation Details

The `startService` function in `agent/src/android/intent.ts` [agent/src/android/intent.ts:45-69]() executes:
1. Resolves the service class string representation using `Java.use(serviceClass).$className` [agent/src/android/intent.ts:59]().
2. Constructs a new `Intent` with the application context and target service.
3. Applies `FLAG_ACTIVITY_NEW_TASK` [agent/src/android/intent.ts:64]().
4. Calls `context.startService(newIntent)` [agent/src/android/intent.ts:66]().

Sources: `[agent/src/android/intent.ts:45-69](), [objection/commands/android/intents.py:48-63]()`

## Analyzing Implicit Intents and Intent Utilities

The `implicit_intents` command activates runtime hooks on common intent dispatch methods across key Android framework classes.

### Diagram: Intent Analysis and Hooking Subsystem

```mermaid
flowchart TD
    subgraph NaturalLanguage["Natural Language Space"]
        NL_Inspect["Implicit Intent Inspection"]
        NL_Resolve["Resolve Responding Apps"]
    end

    subgraph CodeSpace["Code Entity Space"]
        subgraph AgentIntent["agent/src/android/intent.ts"]
            Agent_AnalyzeImplicits["analyzeImplicits(backtrace)"]
            Agent_Job["jobs.Job('implicit-intent-analyser')"]
        end

        subgraph AgentUtils["agent/src/android/lib/intentUtils.ts"]
            Utils_AnalyseIntent["analyseIntent(methodName, intent, backtrace)"]
            Utils_Resolve["packageManager.queryIntentActivities()"]
        end

        subgraph JavaBridge["frida-java-bridge"]
            Java_Use["Java.use('android.content.Intent')"]
            Java_Activity["Java.use('android.app.ActivityThread')"]
        end
    end

    NL_Inspect --> Agent_AnalyzeImplicits
    Agent_AnalyzeImplicits --> Agent_Job
    Agent_AnalyzeImplicits --> Utils_AnalyseIntent
    Utils_AnalyseIntent --> Java_Use
    Utils_AnalyseIntent --> Utils_Resolve
    Utils_Resolve --> Java_Activity
```

### Hook Targets and Analysis Flow

`analyzeImplicits` in `agent/src/android/intent.ts` [agent/src/android/intent.ts:71-107]() attaches implementations to:
- `android.app.Activity::startActivityForResult`
- `android.app.Activity::onActivityResult`
- `androidx.activity.ComponentActivity::onActivityResult`
- `android.content.Context::startActivity`
- `android.content.BroadcastReceiver::onReceive`

When intercepted, `analyseIntent()` [agent/src/android/lib/intentUtils.ts:1-66]() inspects the intent object:
1. Verifies if the intent lacks an explicit component via `intent.getComponent()` [agent/src/android/lib/intentUtils.ts:9-13]().
2. Extracts action, data URI, MIME type, flags, categories, and extras [agent/src/android/lib/intentUtils.ts:21-45]().
3. Queries candidate receiving components using `packageManager.queryIntentActivities(intent, ...)` via `ActivityThread.currentApplication()` [agent/src/android/lib/intentUtils.ts:48-57]().
4. Registers the hooked overrides under the `implicit-intent-analyser` background job via `jobs.Job` [agent/src/android/intent.ts:75-76]().

Sources: `[agent/src/android/intent.ts:71-107](), [agent/src/android/lib/intentUtils.ts:1-66]()`

## Usage Examples

### Launching an Activity
```bash
[usb::Pixel::com.example.app]» android intent launch_activity com.example.app.MainActivity
Starting activity com.example.app.MainActivity...
Activity successfully asked to start.
```

### Launching a Service
```bash
[usb::Pixel::com.example.app]» android intent launch_service com.example.app.MyBackgroundService
Starting service com.example.app.MyBackgroundService...
Service successfully asked to start.
```

### Analyzing Implicit Intents
```bash
[usb::Pixel::com.example.app]» android intent implicit_intents
Started implicit intent analysis

Analyzing Intent from: android.content.Context::startActivity
[+] Intent Type: Implicit Intent Detected!
[+] Action: android.intent.action.VIEW
[+] Data URI: https://example.com
[+] Type: text/html
[+] Flags: 0x10000000
[+] Responding apps:
[*] Resolve Info List at position 0: ResolveInfo{...}
```

Sources: `[agent/src/android/lib/intentUtils.ts:1-66]()`

## Implementation Architecture & Limitations

- **Type Definitions**: Intent wrappers and Frida overload structures are typed in `agent/src/android/lib/types.ts` [agent/src/android/lib/types.ts:1-37]().
- **Job Management**: Implicit intent hooks are tracked through the agent's job manager (`jobs.Job`), allowing them to be listed and terminated via background job commands.
- **Limitations**: The current intent launching utility does not support serializing or passing arbitrary bundle extras (`Bundle`) during initial construction. Hook coverage is bound to the predefined framework entrypoints in `analyzeImplicits` [agent/src/android/intent.ts:79-86]().

Sources: `[agent/src/android/intent.ts:1-108](), [agent/src/android/lib/types.ts:1-37]()`

---

# Page: Android UI Interaction

# Android UI Interaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/src/android/userinterface.ts](agent/src/android/userinterface.ts)
- [agent/src/rpc/android.ts](agent/src/rpc/android.ts)
- [objection/commands/ui.py](objection/commands/ui.py)
- [objection/console/commands.py](objection/console/commands.py)
- [objection/console/helpfiles/android.ui.FLAG_SECURE.txt](objection/console/helpfiles/android.ui.FLAG_SECURE.txt)
- [objection/console/helpfiles/android.ui.screenshot.txt](objection/console/helpfiles/android.ui.screenshot.txt)
- [tests/commands/test_ui.py](tests/commands/test_ui.py)

</details>



## Purpose and Scope

This document covers the Android UI interaction capabilities in the objection framework. These features allow security researchers and developers to interact with and analyze the user interface of Android applications at runtime. Specifically, this page documents how to take screenshots of Android applications using `android_screenshot()` [objection/commands/ui.py:93-118]() and `screenshot()` [agent/src/android/userinterface.ts:19-58](), and how to bypass screenshot protections implemented through the `FLAG_SECURE` window flag using `android_flag_secure()` [objection/commands/ui.py:120-134]() and `setFlagSecure()` [agent/src/android/userinterface.ts:60-88]().

Sources: [objection/commands/ui.py:93-134](), [agent/src/android/userinterface.ts:1-88]()

## Overview

Android UI Interaction functionality in objection enables two primary capabilities:

1. Taking screenshots of the current activity
2. Manipulating the `FLAG_SECURE` setting to bypass screenshot restrictions

These features work by leveraging Frida's `frida-java-bridge` to hook into and manipulate the Android runtime, specifically targeting the activity and window management systems via `android.app.ActivityThread` and `android.view.Window`.

```mermaid
flowchart TD
    subgraph "CLI_Layer"
        A["android_screenshot()"]
        B["android_flag_secure()"]
    end
    
    subgraph "RPC_Layer"
        C["state_connection.get_api()"]
    end
    
    subgraph "Frida_Agent"
        D["screenshot()"]
        E["setFlagSecure()"]
    end
    
    subgraph "Android_Framework"
        F["View.getDrawingCache()"]
        G["Window.setFlags()"]
    end
    
    A --> C
    B --> C
    C --> D
    C --> E
    D --> F
    E --> G
```

Sources: [objection/commands/ui.py:93-134](), [agent/src/android/userinterface.ts:19-88]()

## Taking Screenshots

The screenshot functionality captures the current visible activity's UI and saves it to a local PNG file via `android_screenshot()` [objection/commands/ui.py:93-118]().

### Command Usage

```
android ui screenshot <local_destination>
```

Where `<local_destination>` is the path where the screenshot will be saved. If the path doesn't end with `.png`, the extension will be automatically added [objection/commands/ui.py:105-106]().

### Implementation Details

The screenshot mechanism follows these steps in `screenshot()` [agent/src/android/userinterface.ts:19-58]():

```mermaid
sequenceDiagram
    participant CLI as "android_screenshot()"
    participant API as "state_connection.get_api()"
    participant Agent as "screenshot()"
    participant Activity as "android.app.Activity"
    participant View as "RootView"
    participant Bitmap as "android.graphics.Bitmap"
    
    CLI->>API: "android_ui_screenshot()"
    API->>Agent: "screenshot()"
    Agent->>Activity: "Current Activity Lookup"
    Agent->>View: "getRootView()"
    Agent->>View: "setDrawingCacheEnabled(true)"
    Agent->>View: "getDrawingCache()"
    Agent->>Bitmap: "createBitmap(drawingCache)"
    Agent->>View: "setDrawingCacheEnabled(false)"
    Agent->>Bitmap: "compress(PNG, 100, outputStream)"
    Bitmap->>Agent: "Return byte array buf"
    Agent->>API: "Return PNG data"
    API->>CLI: "Return raw bytes"
    CLI->>CLI: "Save to file"
```

Sources: [objection/commands/ui.py:93-118](), [agent/src/android/userinterface.ts:19-58]()

Internally, the screenshot functionality executed by `screenshot()` [agent/src/android/userinterface.ts:19-58]() does the following:
1. Resolves `android.app.ActivityThread` and retrieves active activities from `currentActivityThread().mActivities.value` [agent/src/android/userinterface.ts:23-33]().
2. Iterates over records to find the non-paused activity [agent/src/android/userinterface.ts:36-43]().
3. Obtains the root view using `getWindow().getDecorView().getRootView()` [agent/src/android/userinterface.ts:46]().
4. Enables the drawing cache, extracts a `Bitmap`, disables the cache, compresses it to PNG using `java.io.ByteArrayOutputStream`, and retrieves the buffer [agent/src/android/userinterface.ts:47-53]().

Sources: [agent/src/android/userinterface.ts:19-58]()

## Bypassing FLAG_SECURE

Android applications can use the `FLAG_SECURE` window flag to prevent screenshots and protect sensitive content from being captured. Objection provides functionality to disable this security feature.

### About FLAG_SECURE

`FLAG_SECURE` is a window flag defined in Android's `WindowManager.LayoutParams` as `0x00002000` [agent/src/android/userinterface.ts:16-17](). When set, it prevents screenshots and content visibility in recents [agent/src/android/userinterface.ts:16-17]().

### Command Usage

```
android ui FLAG_SECURE <true/false>
```

Where:
- `true`: Enables `FLAG_SECURE` [objection/commands/ui.py:130-134]()
- `false`: Disables `FLAG_SECURE` (allows screenshots) [objection/commands/ui.py:130-134]()

### Implementation Details

```mermaid
flowchart TD
    A["android_flag_secure()"] --> B["state_connection.get_api()"]
    B --> C["android_ui_set_flag_secure()"]
    C --> D["setFlagSecure()"]
    D --> E["ActivityThread.currentActivityThread()"]
    E --> F["Java.scheduleOnMainThread()"]
    F --> G["Window.setFlags()"]
```

Sources: [objection/commands/ui.py:120-134](), [agent/src/android/userinterface.ts:60-88]()

When manipulating `FLAG_SECURE` via `setFlagSecure()` [agent/src/android/userinterface.ts:60-88]():
1. The current active activity is located via `ActivityThread` [agent/src/android/userinterface.ts:62-76]().
2. `getWindow()` is called to prevent Frida abort errors [agent/src/android/userinterface.ts:78-80]().
3. `Java.scheduleOnMainThread()` updates the flags on the window using `setFlags(v ? FLAG_SECURE : 0, FLAG_SECURE)` [agent/src/android/userinterface.ts:82-85]().

Sources: [agent/src/android/userinterface.ts:60-88]()

## Technical Implementation

### CLI Component

The CLI command implementation in `objection/commands/ui.py` interfaces with the RPC layer:

```mermaid
classDiagram
    class android_screenshot {
        +validate arguments
        +get_api()
        +android_ui_screenshot()
        +save file
    }
    
    class android_flag_secure {
        +validate arguments
        +get_api()
        +android_ui_set_flag_secure()
    }
```

Sources: [objection/commands/ui.py:93-134]()

### Frida Agent Component

The Frida agent implementation in `agent/src/android/userinterface.ts`:

```mermaid
classDiagram
    class screenshot {
        +wrapJavaPerform()
        +ActivityThread.currentActivityThread()
        +view.getDrawingCache()
        +bitmap.compress()
    }
    
    class setFlagSecure {
        +wrapJavaPerform()
        +Java.scheduleOnMainThread()
        +window.setFlags()
    }
    
    class Types {
        Activity
        ActivityClientRecord
        ActivityThread
        Bitmap
        ByteArrayOutputStream
        CompressFormat
    }
    
    screenshot --> Types: uses
    setFlagSecure --> Types: uses
```

Sources: [agent/src/android/userinterface.ts:1-88]()

### Key Classes Used

| Class | Purpose | Source File |
|-------|---------|-------------|
| `android.app.ActivityThread` | Access to current activity thread and activities | [agent/src/android/userinterface.ts:23]() |
| `android.app.Activity` | Interface to the current activity | [agent/src/android/userinterface.ts:24]() |
| `android.view.View` | Access to drawing cache for screenshots | [agent/src/android/userinterface.ts:46]() |
| `android.graphics.Bitmap` | Image representation for screenshots | [agent/src/android/userinterface.ts:26]() |
| `android.graphics.Bitmap$CompressFormat` | Image compression formats | [agent/src/android/userinterface.ts:28]() |
| `java.io.ByteArrayOutputStream` | Stream for writing compressed image data | [agent/src/android/userinterface.ts:27]() |

Sources: [agent/src/android/userinterface.ts:23-28]()

## Practical Usage Examples

### Taking a Screenshot

To take a screenshot and save it to a file named `evidence.png`:

```
[usb] # android ui screenshot evidence.png
Screenshot saved to: evidence.png
```

Sources: [objection/console/helpfiles/android.ui.screenshot.txt:1-11]()

### Disabling FLAG_SECURE to Allow Screenshots

When an application uses `FLAG_SECURE` to prevent screenshots:

```
[usb] # android ui FLAG_SECURE false
FLAG_SECURE set to false
```

Sources: [objection/console/helpfiles/android.ui.FLAG_SECURE.txt:1-14]()

## Limitations and Considerations

1. Screenshot quality depends on the view's drawing cache, which might not always capture surface-view layers or secure hardware overlays.
2. Manipulating `FLAG_SECURE` may require execution on the main thread via `Java.scheduleOnMainThread()` [agent/src/android/userinterface.ts:82](), and can be subject to timing constraints or SELinux restrictions on certain 32-bit architectures [objection/console/helpfiles/android.ui.FLAG_SECURE.txt:9-11]().
3. The `FLAG_SECURE` bypass only affects the currently active activity instance and needs to be re-applied if navigation changes the activity context [agent/src/android/userinterface.ts:60-88]().

Sources: [agent/src/android/userinterface.ts:60-88](), [objection/console/helpfiles/android.ui.FLAG_SECURE.txt:9-11]()

---

# Page: Android Keystore and Utilities

# Android Keystore andrypto Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/src/android/clipboard.ts](agent/src/android/clipboard.ts)
- [agent/src/android/general.ts](agent/src/android/general.ts)
- [agent/src/android/keystore.ts](agent/src/android/keystore.ts)
- [agent/src/android/pinning.ts](agent/src/android/pinning.ts)
- [agent/src/android/root.ts](agent/src/android/root.ts)
- [agent/src/android/shell.ts](agent/src/android/shell.ts)
- [objection/commands/android/__init__.py](objection/commands/android/__init__.py)
- [objection/commands/android/clipboard.py](objection/commands/android/clipboard.py)
- [objection/commands/android/command.py](objection/commands/android/command.py)
- [objection/commands/android/general.py](objection/commands/android/general.py)
- [objection/commands/android/generate.py](objection/commands/android/generate.py)
- [objection/commands/android/keystore.py](objection/commands/android/keystore.py)
- [objection/commands/ios/generate.py](objection/commands/ios/generate.py)
- [objection/console/helpfiles/android.clipboard.monitor.txt](objection/console/helpfiles/android.clipboard.monitor.txt)
- [objection/console/helpfiles/android.clipboard.txt](objection/console/helpfiles/android.clipboard.txt)
- [objection/utils/assets/javahookmanager.js](objection/utils/assets/javahookmanager.js)
- [objection/utils/assets/objchookmanager.js](objection/utils/assets/objchookmanager.js)
- [tests/commands/android/test_clipboard.py](tests/commands/android/test_clipboard.py)
- [tests/commands/android/test_command.py](tests/commands/android/test_command.py)
- [tests/commands/android/test_keystore.py](tests/commands/android/test_keystore.py)
- [tests/commands/ios/test_cookies.py](tests/commands/ios/test_cookies.py)
- [tests/commands/test_jobs.py](tests/commands/test_jobs.py)

</details>



## Purpose and Scope

This page covers the implementation details of Android-specific utilities provided by the `objection` framework. This includes inspecting and manipulating the Android KeyStore (`list`, `detail`, `clear`, `watch`), monitoring clipboard contents, executing shell commands via Java runtimes, performing runtime deoptimization, and utilizing code generation utilities such as `javahookmanager.js`.

---

## 1. Android KeyStore Operations

The Android KeyStore provider allows cryptographic keys to be stored in a container, making them more difficult to extract from the device. The `objection` framework exposes commands to enumerate, audit, clear, and watch KeyStore operations.

### KeyStore Data Flow and Implementation

The Python CLI commands (`objection/commands/android/keystore.py`) invoke RPC methods exposed by the TypeScript Frida agent (`agent/src/android/keystore.ts`).

```mermaid
graph TD
    A[""android keystore list/detail/clear""] --> B[""objection/commands/android/keystore.py""]
    B --> C[""state_connection.get_api()""]
    C --> D[""agent/src/android/keystore.ts""]
    D --> E[""java.security.KeyStore""]
    D --> F[""android.security.keystore.KeyInfo""]

    subgraph "Python CLI"
    B
    end

    subgraph "TypeScript Frida Agent"
    D
    end
    
    subgraph "Java Runtime"
    E
    F
    end
```
*Sources: [objection/commands/android/keystore.py:21-96](), [agent/src/android/keystore.ts:22-177]()*

### Core Functions

- **`list()`**: Loads the `AndroidKeyStore` provider instance, iterates through its aliases, and extracts whether each entry is a key or a certificate [agent/src/android/keystore.ts:22-57]().
- **`detail()`**: Extracts deep property auditing metrics for each key entry by inspecting `KeyInfo` attributes, such as key size, block modes, padding schemes, digests, validity windows, secure hardware backing (`isInsideSecureHardware`), and user authentication requirements [agent/src/android/keystore.ts:64-147]().
- **`clear()`**: Iterates through all KeyStore aliases and deletes each entry via `ks.deleteEntry()` [agent/src/android/keystore.ts:152-177]().

---

## 2. Clipboard Monitoring

The clipboard monitoring utility observes system-wide clipboard changes using Android's `ClipboardManager` service.

```mermaid
graph TD
    A[""android clipboard monitor""] --> B[""agent/src/android/clipboard.ts""]
    B --> C[""getApplicationContext()""]
    C --> D[""android.content.ClipboardManager""]
    D --> E[""getPrimaryClip()""]

    subgraph "Agent Runtime"
    B
    end

    subgraph "Android SDK"
    C
    D
    E
    end
```
*Sources: [agent/src/android/clipboard.ts:9-56]()*

The `monitor()` function instantiates a periodic interval timer that polls the primary clip via `ClipboardManager`, coercing text content and broadcasting updates when new strings are detected [agent/src/android/clipboard.ts:31-55]().

---

## 3. Shell Command Execution

The shell execution utility allows executing raw operating system commands within the context of the running application process using Java's `Runtime.getRuntime().exec()`.

```mermaid
graph TD
    A[""Shell Command Request""] --> B[""agent/src/android/shell.ts:execute()""]
    B --> C[""java.lang.Runtime""]
    C --> D[""exec(cmd)""]
    D --> E[""BufferedReader (Stdout / Stderr)""]
    E --> F[""IExecutedCommand JSON Payload""]

    subgraph "Agent Shell Module"
    B
    end

    subgraph "Java Process API"
    C
    D
    E
    end
```
*Sources: [agent/src/android/shell.ts:15-70]()*

The `execute()` function captures both standard output (`stdout`) and standard error (`stderr`) streams using `BufferedReader` and `InputStreamReader`, returning a consolidated `IExecutedCommand` result object [agent/src/android/shell.ts:30-69]().

---

## 4. Environment Utilities and Deoptimization

Runtime performance tuning and analysis often require disabling ART/Dalvik optimizations to ensure reliable method tracing and hooking.

- **`deoptimize()`**: Invokes Frida's Java bridge method `Java.deoptimizeEverything()` to force the runtime out of optimized compiled code states [agent/src/android/general.ts:6-10]().

*Sources: [agent/src/android/general.ts:6-10]()*

---

## 5. Code Generation Utilities (`javahookmanager.js`)

`objection` includes asset templates for generating standalone Frida scripts. The `JavaHookManager` class (`objection/utils/assets/javahookmanager.js`) facilitates programmatic method enumeration, hooking, and overload resolution for any target Java class.

```mermaid
graph TD
    A[""android hooking generate simple <class>""] --> B[""objection/commands/android/generate.py""]
    B --> C[""javahookmanager.js Asset""]
    C --> D[""Java.use(clazzName)""]
    D --> E[""getDeclaredMethods()""]
    E --> F[""Interceptor / Overload Replacement""]

    subgraph "CLI Generation"
    B
    end

    subgraph "Template Asset"
    C
    end

    subgraph "Frida Java Bridge"
    D
    E
    F
    end
```
*Sources: [objection/utils/assets/javahookmanager.js:10-134](), [objection/commands/android/generate.py:8-63]()*

### Core Methods in `JavaHookManager`

- **`constructor(clazzName, verbose)`**: Initializes the target Java class reference via `Java.use()` and populates available method signatures [objection/utils/assets/javahookmanager.js:14-23]().
- **`populateAvailableMethods(clazz)`**: Inspects declared methods using `getDeclaredMethods()`, cleaning generics and exception declarations [objection/utils/assets/javahookmanager.js:36-60]().
- **`hook(m, f)`**: Iterates through all overloads of method `m`, attaching custom replacement implementations or custom interceptor callbacks [objection/utils/assets/javahookmanager.js:80-109]().
- **`unhook(method)`**: Restores original method implementations by clearing active overload overrides [objection/utils/assets/javahookmanager.js:111-133]().

*Sources: [objection/utils/assets/javahookmanager.js:10-134](), [objection/commands/android/generate.py:8-63]()*

---

# Page: iOS Exploration

# iOS Exploration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/src/ios/filesystem.ts](agent/src/ios/filesystem.ts)
- [agent/src/ios/keychain.ts](agent/src/ios/keychain.ts)
- [agent/src/rpc/android.ts](agent/src/rpc/android.ts)
- [agent/src/rpc/ios.ts](agent/src/rpc/ios.ts)
- [objection/console/commands.py](objection/console/commands.py)

</details>



## Purpose and Scope

This document provides a high-level overview of objection's iOS application exploration capabilities. It covers the tools and techniques available for analyzing and manipulating iOS applications at runtime using the objection framework powered by Frida. The focus is on iOS-specific functionality, including binary analysis, filesystem interaction, keychain operations, security bypass mechanisms, and runtime manipulation.

As a parent page, this section introduces the core sub-systems. For detailed technical implementations, see the child pages:
- [iOS Hooking](#5.1)
- [iOS Jailbreak Detection Bypass](#5.2)
- [iOS SSL Pinning Bypass](#5.3)
- [iOS Keychain Operations](#5.4)
- [iOS Crypto Monitoring](#5.5)
- [iOS Data Storage and Binary Info](#5.6)

Sources: [agent/src/rpc/ios.ts:1-108]()

## Architecture Overview

The iOS exploration capabilities in objection are implemented as a set of specialized modules within the Frida agent (`agent/src/ios/`), exposed via a centralized RPC interface (`agent/src/rpc/ios.ts`). These modules interact with iOS-specific APIs and frameworks (`NSBundle`, `NSFileManager`, `SecItemCopyMatching`, etc.) to provide runtime inspection and manipulation.

### iOS Module Architecture

```mermaid
graph TD
    subgraph "User Interface"
        CLI["CLI Command Interface"]
    end

    subgraph "Command Layer"
        IOS["iOS Commands"]
    end
    
    subgraph "RPC Layer"
        IOSRPC["iOS RPC Interface<br>agent/src/rpc/ios.ts"]
    end
    
    subgraph "Frida Agent iOS Modules"
        Binary["Binary Analysis<br>agent/src/ios/binary.ts"]
        FileSystem["Filesystem Operations<br>agent/src/ios/filesystem.ts"]
        Keychain["Keychain Operations<br>agent/src/ios/keychain.ts"]
        UI["UI Interaction<br>agent/src/ios/userinterface.ts"]
        Hooking["Method Hooking<br>agent/src/ios/hooking.ts"]
        Jailbreak["Jailbreak Detection Bypass<br>agent/src/ios/jailbreak.ts"]
        SSLPinning["SSL Pinning Bypass<br>agent/src/ios/pinning.ts"]
        Crypto["Crypto Monitoring<br>agent/src/ios/crypto.ts"]
        Pasteboard["Pasteboard Monitoring<br>agent/src/ios/pasteboard.ts"]
        Bundles["Bundle/Framework Analysis<br>agent/src/ios/bundles.ts"]
        BinaryCookies["Cookie Management<br>agent/src/ios/binarycookies.ts"]
        CredStorage["Credential Storage<br>agent/src/ios/credentialstorage.ts"]
        NSUserDefaults["NSUserDefaults<br>agent/src/ios/nsuserdefaults.ts"]
        Plist["Plist Handling<br>agent/src/ios/plist.ts"]
        Heap["Heap Analysis<br>agent/src/ios/heap.ts"]
    end
    
    CLI --> IOS
    IOS --> IOSRPC
    IOSRPC --> Binary
    IOSRPC --> FileSystem
    IOSRPC --> Keychain
    IOSRPC --> UI
    IOSRPC --> Hooking
    IOSRPC --> Jailbreak
    IOSRPC --> SSLPinning
    IOSRPC --> Crypto
    IOSRPC --> Pasteboard
    IOSRPC --> Bundles
    IOSRPC --> BinaryCookies
    IOSRPC --> CredStorage
    IOSRPC --> NSUserDefaults
    IOSRPC --> Plist
    IOSRPC --> Heap
    
    subgraph "iOS Application"
        TargetApp["Target iOS Application"]
    end
    
    Binary -.-> TargetApp
    FileSystem -.-> TargetApp
    Keychain -.-> TargetApp
    UI -.-> TargetApp
    Hooking -.-> TargetApp
    Jailbreak -.-> TargetApp
    SSLPinning -.-> TargetApp
    Crypto -.-> TargetApp
    Pasteboard -.-> TargetApp
    Bundles -.-> TargetApp
    BinaryCookies -.-> TargetApp
    CredStorage -.-> TargetApp
    NSUserDefaults -.-> TargetApp
    Plist -.-> TargetApp
    Heap -.-> TargetApp
```

Sources: [agent/src/rpc/ios.ts:1-108]()

### iOS RPC Interface

The iOS RPC interface defined in `agent/src/rpc/ios.ts` bridges Python CLI commands and TypeScript agent handlers.

```mermaid
classClassDiagram
    class "ios" {
        +iosBinaryInfo()
        +iosCookiesGet()
        +iosCredentialStorage()
        +iosFileCwd()
        +iosFileDelete()
        +iosFileDownload()
        +iosFileExists()
        +iosFileLs()
        +iosHeapEvaluateJs()
        +iosHookingGetClasses()
        +iosMonitorCryptoEnable()
        +iosJailbreakDisable()
        +iosKeychainList()
        +iosNsuserDefaultsGet()
    }
    
    class "binary" {
        +info()
    }
    
    class "keychain" {
        +list()
        +listRaw()
        +add()
        +remove()
        +update()
        +empty()
    }
    
    class "iosfilesystem" {
        +pwd()
        +ls()
        +readFile()
        +writeFile()
        +exists()
        +readable()
        +writable()
        +deleteFile()
    }
    
    class "userinterface" {
        +take()
        +dump()
        +alert()
        +biometricsBypass()
    }
    
    class "hooking" {
        +getClasses()
        +getClassMethods()
        +setMethodReturn()
        +watch()
        +search()
    }
    
    "ios" --> "binary"
    "ios" --> "keychain"
    "ios" --> "iosfilesystem"
    "ios" --> "userinterface"
    "ios" --> "hooking"
```

Sources: [agent/src/rpc/ios.ts:30-108]()

## Summary of Core Capabilities

### 1. iOS Hooking
Enables runtime method interception, Objective-C class enumeration (with native filtering), method argument/return value inspection, pattern matching via `ApiResolver`, and dynamic return value overriding. For details, see [iOS Hooking](#5.1).

Sources: [agent/src/rpc/ios.ts:59-69](), [agent/src/ios/hooking.ts]()

### 2. iOS Jailbreak Detection Bypass
Bypasses jailbreak checks by hooking `NSFileManager.fileExistsAtPath`, `fopen`, `UIApplication.canOpenURL` for `cydia://` schemes, and `fork()` system calls. For details, see [iOS Jailbreak Detection Bypass](#5.2).

Sources: [agent/src/rpc/ios.ts:73-75](), [agent/src/ios/jailbreak.ts]()

### 3. iOS SSL Pinning Bypass
Disables SSL certificate pinning across `AFNetworking`, `NSURLSession`, TrustKit, and low-level SecureTransport/BoringSSL verification routines. For details, see [iOS SSL Pinning Bypass](#5.3).

Sources: [agent/src/rpc/ios.ts:87](), [agent/src/ios/pinning.ts]()

### 4. iOS Keychain Operations
Enumerates, queries, adds, updates, and deletes keychain items across `kSecClassGenericPassword`, `kSecClassKeychainItem`, and other item classes using `SecItemCopyMatching` and related APIs. For details, see [iOS Keychain Operations](#5.4).

Sources: [agent/src/rpc/ios.ts:96-104](), [agent/src/ios/keychain.ts:29-118]()

### 5. iOS Crypto Monitoring
Monitors cryptographic primitives by hooking `CommonCrypto` functions (`CCCryptorCreate`, `CCCryptorUpdate`, etc.) and decoding algorithms, operations, and keys. For details, see [iOS Crypto Monitoring](#5.5).

Sources: [agent/src/rpc/ios.ts:71](), [agent/src/ios/crypto.ts]()

### 6. iOS Data Storage and Binary Info
Inspects `NSUserDefaults`, plist files, binary cookies, credential storage (`NSURLCredentialStorage`), pasteboard content, and binary security attributes (PIE, ARC, stack canary, encryption). For details, see [iOS Data Storage and Binary Info](#5.6).

Sources: [agent/src/rpc/ios.ts:31-38](), [agent/src/ios/binary.ts](), [agent/src/ios/filesystem.ts:1-197]()

---

# Page: iOS Hooking

# iOS Hooking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/src/ios/hooking.ts](agent/src/ios/hooking.ts)
- [agent/src/rpc/android.ts](agent/src/rpc/android.ts)
- [objection/commands/ios/hooking.py](objection/commands/ios/hooking.py)
- [objection/console/commands.py](objection/console/commands.py)
- [tests/commands/ios/test_hooking.py](tests/commands/ios/test_hooking.py)

</details>



## Purpose and Scope

This document details the iOS Hooking functionality in objection, which enables runtime exploration and manipulation of the Objective-C runtime in iOS applications. The iOS Hooking module allows you to list classes with native framework filtering (`--ignore-native`), inspect class methods including inherited parent methods (`--include-parents`), search for methods using pattern matching via `ApiResolver`, watch method invocations with extensive dump flags (`--dump-args`, `--dump-backtrace`, `--dump-return`), and override method return values using Frida's `Interceptor`. For Android-specific hooking capabilities, see [Android Hooking](#4.1).

Sources: [agent/src/ios/hooking.ts:1-236](), [objection/commands/ios/hooking.py:1-349]()

## System Architecture

### iOS Hooking Command Flow

```mermaid
sequenceDiagram
    participant "User" as User
    participant "show_ios_classes" as CLI
    participant "state_connection" as StateConn
    participant "android/ios hooking.ts" as Agent
    participant "ApiResolver/Interceptor" as FridaCore

    User->>CLI: "ios hooking list classes --ignore-native"
    CLI->>StateConn: "api.ios_hooking_get_classes()"
    StateConn->>Agent: "RPC call: ios_hooking_get_classes"
    Agent->>FridaCore: "ObjC.classes enumeration"
    FridaCore-->>Agent: "Return class list"
    Agent-->>StateConn: "Return JSON array"
    StateConn-->>CLI: "Filter via _should_ignore_native_classes()"
    CLI-->>User: "Display filtered classes"
```

Sources: [objection/commands/ios/hooking.py:199-221](), [agent/src/ios/hooking.ts:6-8]()

### Component Relationships

```mermaid
graph TD
    subgraph "Host Machine"
        CLI["ios_hooking commands<br>objection/commands/ios/hooking.py"]
        StateConn["state_connection<br>objection.state.connection"]
    end
    
    subgraph "iOS Device"
        Agent["hooking.ts<br>agent/src/ios/hooking.ts"]
        FridaCore["Frida Core<br>ApiResolver/Interceptor"]
        ObjcRuntime["Objective-C Runtime"]
        App["Target iOS Application"]
    end
    
    CLI-->|"calls via API"|StateConn
    StateConn-->|"sends RPC"|Agent
    Agent-->|"uses"|FridaCore
    FridaCore-->|"interacts with"|ObjcRuntime
    ObjcRuntime-->|"powers"|App
```

Sources: [objection/commands/ios/hooking.py:1-15](), [agent/src/ios/hooking.ts:6-8]()

## Available Commands

The iOS Hooking module provides the following commands:

| Command | Description | Primary Flags |
|---------|-------------|---------------|
| `ios hooking list classes` | Lists all Objective-C classes | `--ignore-native` |
| `ios hooking list class_methods <class>` | Lists methods for specific class | `--include-parents` |
| `ios hooking search <pattern>` | Searches for classes/methods via `ApiResolver` | `--json <file>`, `--only-classes` |
| `ios hooking watch <pattern>` | Monitors method invocations | `--dump-args`, `--dump-backtrace`, `--dump-return` |
| `ios hooking set_method_return <selector> <true/false>` | Forces method return value | None |

Sources: [objection/commands/ios/hooking.py:199-251](), [objection/commands/ios/hooking.py:274-294](), [objection/commands/ios/hooking.py:253-271]()

## Objective-C Class Enumeration and Native Filtering

Classes in the Objective-C runtime can be enumerated using `show_ios_classes()`, which invokes `ios_hooking_get_classes()` in the agent (`agent/src/ios/hooking.ts:6-8`). When the `--ignore-native` flag is supplied, `_should_ignore_native_classes()` evaluates the list against a predefined collection of native framework and system prefixes (`native_prefixes`) using `_class_is_prefixed_with_native()` [objection/commands/ios/hooking.py:11-96, objection/commands/ios/hooking.py:212-220]().

```mermaid
graph TD
    Cmd["show_ios_classes()"] -->|Calls API| GetClasses["api.ios_hooking_get_classes()"]
    GetClasses -->|Returns array| Loop["Loop sorted classes"]
    Loop --> Check{"_should_ignore_native_classes()"}
    Check -->|Yes| PrefCheck{"_class_is_prefixed_with_native()"}
    PrefCheck -->|Matches native prefix| Skip["Skip class"]
    PrefCheck -->|Custom class| Print["Print class name"]
    Check -->|No| Print
```

Sources: [objection/commands/ios/hooking.py:11-96](), [objection/commands/ios/hooking.py:199-221]()

## Method Inspection and Parent Inclusion

Class methods are retrieved via `show_ios_class_methods()`, which delegates to `api.ios_hooking_get_class_methods()` [objection/commands/ios/hooking.py:238](). Inside the agent, `getClassMethods()` checks `includeParents`: if true, it returns `ObjC.classes[className].$methods`; otherwise, it restricts output to `ObjC.classes[className].$ownMethods` [agent/src/ios/hooking.ts:10-21]().

Sources: [agent/src/ios/hooking.ts:10-21](), [objection/commands/ios/hooking.py:224-250]()

## Pattern Search via ApiResolver

The `search()` function in the agent allows pattern-based queries against the Objective-C runtime using Frida's `ApiResolver` with the `'objc'` engine (`agent/src/ios/hooking.ts:23-33`). If a raw class name or partial string without brackets is provided, `search()` normalizes it into an Objective-C selector pattern such as `*[*${patternOrClass}* *]` before invoking `ApiResolver('objc').enumerateMatches(pattern)` [agent/src/ios/hooking.ts:27-33]().

Sources: [agent/src/ios/hooking.ts:23-33]()

## Method Watching with Dump Flags

Method watching is managed through `watch()`, `watchClass()`, and `watchMethod()` in `agent/src/ios/hooking.ts` [agent/src/ios/hooking.ts:35-165](). When a watch pattern or class is invoked:
1. A new `jobs.Job` instance is registered to track all active hooks [agent/src/ios/hooking.ts:41-43]().
2. Matching selectors are resolved via `ApiResolver('objc')` [agent/src/ios/hooking.ts:83-92]().
3. `Interceptor.attach()` binds callbacks to the resolved function address [agent/src/ios/hooking.ts:118]().
4. The `onEnter` callback evaluates argument counts, formats receiver class metadata, and conditionally dumps arguments (`--dump-args`) or backtraces (`--dump-backtrace`) [agent/src/ios/hooking.ts:120-156]().
5. The `onLeave` callback logs return values when `--dump-return` is active [agent/src/ios/hooking.ts:157-161]().

Sources: [agent/src/ios/hooking.ts:35-165]()

## Return Value Overriding via Interceptor

Return value manipulation is implemented in `setMethodReturn()` [agent/src/ios/hooking.ts:167-236](). It resolves the target selector via `ApiResolver('objc')`, attaches an `Interceptor`, and overrides the return value inside `onLeave` using `retval.replace()` with a `NativePointer` representation of boolean `true` (`0x1`) or `false` (`0x0`) [agent/src/ios/hooking.ts:168-169]().

Sources: [agent/src/ios/hooking.ts:167-236]()

## Usage Examples

### Listing Classes and Methods

To list all Objective-C classes excluding native frameworks:
```bash
ios hooking list classes --ignore-native
```

To list methods of a specific class including inherited parent methods:
```bash
ios hooking list class_methods TEKeychainManager --include-parents
```

Sources: [objection/commands/ios/hooking.py:199-250]()

### Watching Methods and Overriding Returns

To watch method invocations with arguments and backtrace:
```bash
ios hooking watch "-[TEKeychainManager forData:]" --dump-args --dump-backtrace --dump-return
```

To force a method to return false (e.g., bypassing a security check):
```bash
ios hooking set_method_return "-[SecurityManager isDeviceJailbroken]" false
```

Sources: [objection/commands/ios/hooking.py:253-294]()

---

# Page: iOS Jailbreak Detection Bypass

# iOS Jailbreak Detection Bypass

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/src/ios/jailbreak.ts](agent/src/ios/jailbreak.ts)
- [agent/src/ios/nsuserdefaults.ts](agent/src/ios/nsuserdefaults.ts)
- [agent/src/ios/plist.ts](agent/src/ios/plist.ts)
- [objection/commands/ios/__init__.py](objection/commands/ios/__init__.py)
- [objection/commands/ios/jailbreak.py](objection/commands/ios/jailbreak.py)
- [objection/commands/ios/nsuserdefaults.py](objection/commands/ios/nsuserdefaults.py)
- [objection/commands/ios/pasteboard.py](objection/commands/ios/pasteboard.py)
- [tests/commands/ios/test_jailbreak.py](tests/commands/ios/test_jailbreak.py)
- [tests/commands/ios/test_nsuserdefaults.py](tests/commands/ios/test_nsuserdefaults.py)
- [tests/commands/ios/test_pasteboard.py](tests/commands/ios/test_pasteboard.py)

</details>



## Purpose and Scope
This document details the architecture and implementation of the iOS jailbreak detection bypass features in the objection framework. Objection provides runtime instrumentation via Frida to neutralize common jailbreak checks. This capability is useful not only for executing apps on jailbroken devices without triggering security controls, but also for bypassing false positives on non-jailbroken devices that retain legacy file system artifacts following an OS upgrade [agent/src/ios/jailbreak.ts:5-9](). 

The module intercepts filesystem queries (`NSFileManager` and `fopen`), deep link scheme validation (`UIApplication.canOpenURL`), and supports both bypass and simulation modes.

---

## Python CLI Commands and RPC Dispatch

The objection Python CLI exposes jailbreak commands that delegate execution to the remote Frida agent via the RPC bridge [objection/commands/ios/jailbreak.py:1-25]().

| CLI Command | Python Function | Agent RPC Method | Description |
| :--- | :--- | :--- | :--- |
| `ios jailbreak disable` | `objection.commands.ios.jailbreak.disable()` [objection/commands/ios/jailbreak.py:4-14]() | `ios_jailbreak_disable` [objection/commands/ios/jailbreak.py:13]() | Hooks detection vectors to return failure/non-existence responses for jailbreak indicators. |
| `ios jailbreak simulate` | `objection.commands.ios.jailbreak.simulate()` [objection/commands/ios/jailbreak.py:16-25]() | `ios_jailbreak_enable` [objection/commands/ios/jailbreak.py:25]() | Hooks detection vectors to return success responses, simulating a jailbroken environment. |

```mermaid
graph TD
  A["CLI Command: ios jailbreak disable"] --> B["objection/commands/ios/jailbreak.py:disable()"]
  B --> C["state_connection.get_api()"]
  C --> D["RPC Export: ios_jailbreak_disable"]
  D --> E["agent/src/ios/jailbreak.ts"]

  style A fill:none,stroke:#000,stroke-width:2px
  style B fill:none,stroke:#000,stroke-width:2px
  style C fill:none,stroke:#000,stroke-width:2px
  style D fill:none,stroke:#000,stroke-width:2px
  style E fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Natural Language Space to Code Entity Space - Jailbreak Command Dispatch*

Sources: `objection/commands/ios/jailbreak.py:1-26](), [agent/src/ios/jailbreak.ts:1-221`

---

## Known Jailbreak Artifacts (`jailbreakPaths`)

The Frida agent maintains a static array of common file system paths, applications, daemons, and configuration files associated with jailbreaks [agent/src/ios/jailbreak.ts:14-48](). These paths are evaluated during intercepted filesystem operations.

```typescript
const jailbreakPaths = [
  "/Applications/Cydia.app",
  "/Library/MobileSubstrate/MobileSubstrate.dylib",
  "/bin/bash",
  "/etc/apt",
  "/private/var/stash",
  "/usr/bin/cycript",
  "/usr/sbin/sshd",
  ...
];
```

Sources: `[agent/src/ios/jailbreak.ts:14-48]()`

---

## Interception Mechanisms

### NSFileManager `fileExistsAtPath:` Interception
The agent hooks the Objective-C method `NSFileManager - fileExistsAtPath:` using Frida's `ObjC.classes` and `Interceptor` APIs [agent/src/ios/jailbreak.ts:52-113]().

- **`onEnter`**: Extracts the target path string from argument index 2 (`args[2]`) and checks whether it exists in `jailbreakPaths` [agent/src/ios/jailbreak.ts:56-72]().
- **`onLeave`**: Evaluates the return value based on the requested mode (`success: boolean`). If `success` is false (bypass mode), existing paths are forced to return `0x00` (false). If `success` is true (simulation mode), missing paths are forced to return `0x01` (true) [agent/src/ios/jailbreak.ts:73-110]().

```mermaid
sequenceDiagram
    autonumber
    participant App as "iOS Application"
    participant Hook as "NSFileManager.fileExistsAtPath"
    participant Agent as "jailbreak.ts"

    App->>Hook: "call fileExistsAtPath: (/bin/bash)"
    Hook->>Agent: "onEnter(args)"
    Note over Agent: "Extract path and check jailbreakPaths"
    Agent-->>Hook: "Mark is_common_path = true"
    Hook->>App: "Original execution completes"
    App->>Hook: "Returns original retval"
    Hook->>Agent: "onLeave(retval)"
    alt Bypass Mode (success=false)
        Agent->>Hook: "retval.replace(0x00)"
    else Simulation Mode (success=true)
        Agent->>Hook: "retval.replace(0x01)"
    end
    Hook-->>App: "Modified return value"
```
*Figure 2: Hook Execution Flow for File Existence Checks*

Sources: `[agent/src/ios/jailbreak.ts:52-113]()`

### Low-Level `fopen` Interception
To catch checks bypassing higher-level Foundation APIs, the agent intercepts the standard C library function `fopen` [agent/src/ios/jailbreak.ts:117-188]().

- Locates `fopen` via `Module.findGlobalExportByName("fopen")` with a compatibility fallback for older Frida runtimes [agent/src/ios/jailbreak.ts:120-130]().
- Reads the target filename string using `args[0].readCString()` [agent/src/ios/jailbreak.ts:138]().
- Compares the path against `jailbreakPaths` and manipulates the file handle return pointer (`retval.replace(...)`) depending on whether bypass or simulation is active [agent/src/ios/jailbreak.ts:141-184]().

Sources: `[agent/src/ios/jailbreak.ts:117-188]()`

### URL Scheme Interception (`canOpenURL`)
Applications frequently check for the presence of Cydia by querying custom URL schemes [agent/src/ios/jailbreak.ts:12]().

- Hooks `UIApplication - canOpenURL:` [agent/src/ios/jailbreak.ts:191-194]().
- Inspects target URL strings starting with `cydia` or `Cydia` [agent/src/ios/jailbreak.ts:202]().
- Overrides the boolean return value to hide the presence of package managers or simulate their availability [agent/src/ios/jailbreak.ts:206-221]().

Sources: `[agent/src/ios/jailbreak.ts:191-221]()`

---

## Unit Testing

Python-side command handlers are covered by unit tests that mock the state connection and verify correct RPC dispatch [tests/commands/ios/test_jailbreak.py:1-18]().

```python
class TestJailbreak(unittest.TestCase):
    @mock.patch('objection.state.connection.state_connection.get_api')
    def test_disable(self, mock_api):
        disable([])
        self.assertTrue(mock_api.return_value.ios_jailbreak_disable.called)
```

Sources: `[tests/commands/ios/test_jailbreak.py:1-18]()`

---

# Page: iOS SSL Pinning Bypass

# iOS SSL Pinning Bypass

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/settings.json](.vscode/settings.json)
- [agent/src/ios/lib/libobjc.ts](agent/src/ios/lib/libobjc.ts)
- [agent/src/ios/pinning.ts](agent/src/ios/pinning.ts)
- [agent/src/lib/color.ts](agent/src/lib/color.ts)
- [objection/commands/ios/pinning.py](objection/commands/ios/pinning.py)
- [tests/commands/ios/test_pinning.py](tests/commands/ios/test_pinning.py)

</details>



## Purpose and Scope

This document details how Objection bypasses SSL pinning mechanisms in iOS applications. SSL pinning (certificate pinning) is a security technique where mobile applications validate server certificates against predefined certificates or public keys, preventing man-in-the-middle attacks. While this enhances security, it obstructs security auditing of network traffic. Objection provides comprehensive runtime hooks and native function replacements to bypass these restrictions.

For Android equivalent mechanisms, see [Android SSL Pinning Bypass](#4.3).

Sources: [agent/src/ios/pinning.ts:7-45](), [objection/commands/ios/pinning.py:16-26]()

## What is SSL Pinning?

SSL pinning hardcodes or bundles expected server certificates or public keys directly within the application binary or container. During the TLS handshake, the application compares the server's presented certificate chain against the trusted store. If they do not match, the connection is aborted.

iOS applications employ various networking frameworks and libraries to implement pinning:
- **AFNetworking / Alamofire**: Objective-C/Swift networking libraries utilizing security policies (`AFSecurityPolicy`).
- **NSURLSession / NSURLConnection**: Foundation networking APIs relying on delegate validation callbacks (`URLSession:didReceiveChallenge:completionHandler:`).
- **TrustKit**: Open-source framework for SSL pinning and reporting.
- **Cordova / PhoneGap Plugins**: Hybrid container certificate checker plugins.
- **Low-Level CoreTLS / Security Framework**: Native C APIs such as `SSLSetSessionOption`, `SSLCreateContext`, and `SSLHandshake`.
- **BoringSSL**: Cryptographic library used in modern iOS versions, utilizing custom verification callbacks (`SSL_set_custom_verify`).

Sources: [agent/src/ios/pinning.ts:10-46](), [agent/src/ios/lib/libobjc.ts:46-101]()

## Architecture of iOS SSL Pinning Bypass

The SSL pinning bypass workflow spans the Python CLI host and the TypeScript Frida agent executing inside the target iOS process. The command `ios sslpinning disable` invokes the remote procedure call `ios_pinning_disable` [objection/commands/ios/pinning.py:25-26](), which triggers the agent-side script in `agent/src/ios/pinning.ts`.

**Diagram: SSL Pinning Bypass System Architecture**

```mermaid
flowchart TD
    User["User"] -->|"ios sslpinning disable"| CLI["CLI Command\nios_disable()"]
    CLI -->|"RPC Invocation"| API["state_connection.get_api()\n.ios_pinning_disable()"]
    API -->|"Agent Dispatch"| PinningAgent["ios_pinning_disable()\nagent/src/ios/pinning.ts"]
    
    subgraph Host["Host Machine (Python)"]
        CLI
        API
    end
    
    subgraph Device["Target iOS Device (Frida Agent)"]
        PinningAgent --> FrameworkHooks["Framework Hooks\nAFSecurityPolicy\nNSURLSessionDelegate\nTrustKit"]
        PinningAgent --> LowLevelHooks["Low-Level Hooks\nSSLSetSessionOption\nSSLCreateContext\nSSLHandshake"]
        PinningAgent --> BoringHooks["BoringSSL Hooks\nSSL_set_custom_verify\nSSL_CTX_set_custom_verify"]
        
        FrameworkHooks --> LibObjcProxy["libObjc Native Proxy\nagent/src/ios/lib/libobjc.ts"]
        LowLevelHooks --> LibObjcProxy
        BoringHooks --> LibObjcProxy
    end
    
    LibObjcProxy --> Bypassed["Bypassed Validation\n(Intercepted TLS Traffic)"]
```

Sources: [agent/src/ios/lib/libobjc.ts:124-140](), [agent/src/ios/pinning.ts:492-537](), [objection/commands/ios/pinning.py:1-26]()

## Supported Pinning Methods and Bypass Techniques

Objection uses a multi-layered hooking strategy targeting application frameworks, system security APIs, and low-level cryptographic libraries.

**Diagram: iOS SSL Pinning Implementation and Code Entities**

```mermaid
graph LR
    subgraph AppLayer["Application Layer"]
        AFSec["AFSecurityPolicy"]
        NSURL["NSURLSessionDelegate"]
        Trust["TrustKit / evaluateTrust"]
        Cordova["isFingerprintTrusted"]
    end
    
    subgraph SystemLayer["System Frameworks"]
        SecApi["Security.framework\n- SSLCreateContext\n- SSLHandshake\n- SSLSetSessionOption"]
        NetApi["libnetwork / libcoretls\n- nw_tls_create_peer_trust\n- tls_helper_create_peer_trust"]
        BoringApi["libboringssl.dylib\n- SSL_set_custom_verify\n- SSL_CTX_set_custom_verify"]
    end
    
    subgraph BypassLogic["Objection Interceptors"]
        B1["AFNetworking Hooks\nsetSSLPinningMode:\nsetAllowInvalidCertificates:"]
        B2["Challenge Handler Hook\ndidReceiveChallenge:completionHandler:"]
        B3["Low-Level Function Replacement\nvia libObjc Proxy"]
    end
    
    AFSec --> B1
    NSURL --> B2
    Trust --> B3
    Cordova --> B3
    SecApi --> B3
    NetApi --> B3
    BoringApi --> B3
```

Sources: [agent/src/ios/lib/libobjc.ts:13-101](), [agent/src/ios/pinning.ts:48-489]()

### Key Bypass Implementations

#### 1. AFNetworking Hooks
AFNetworking pinning is disabled by intercepting `AFSecurityPolicy` methods to force `AFSSLPinningModeNone` and permit invalid certificates [agent/src/ios/pinning.ts:61-171]():
- `-[AFSecurityPolicy setSSLPinningMode:]`: Overwrites argument `args[2]` to `0x0`.
- `-[AFSecurityPolicy setAllowInvalidCertificates:]`: Overwrites argument `args[2]` to `0x1`.
- `+[AFSecurityPolicy policyWithPinningMode:]`: Forces mode parameter to `0x0`.

#### 2. NSURLSession Delegate Interception
For applications using `NSURLSession`, Objection hooks `URLSession:didReceiveChallenge:completionHandler:` to intercept server trust challenges and complete requests successfully without validation failures [agent/src/ios/pinning.ts:178-251]().

#### 3. TrustKit Bypass
TrustKit validation is neutralized by hooking `evaluateTrust:forHostname:` and returning a positive validation result [agent/src/ios/pinning.ts:254-283]().

#### 4. Cordova Plugin Bypass
Hybrid Cordova applications utilizing the SSL certificate checker plugin are intercepted by hooking `isFingerprintTrusted:` to return true [agent/src/ios/pinning.ts:285-315]().

#### 5. Low-Level Security Framework & TLS Helpers
Objection replaces low-level C functions imported via the `libObjc` proxy [agent/src/ios/lib/libobjc.ts:13-101]():
- `SSLSetSessionOption` / `SSLCreateContext`: Modifies session options to bypass server authentication breaks.
- `SSLHandshake`: Intercepts handshake routines to continue despite validation errors.
- `nw_tls_create_peer_trust` (`libnetwork.dylib`) and `tls_helper_create_peer_trust` (`libcoretls_cfhelpers.dylib`): Forces peer trust creation helpers to return success codes.

#### 6. BoringSSL Custom Verify Callback Replacement (iOS 11+)
Modern iOS versions rely on `libboringssl.dylib`. Objection intercepts custom verification callbacks:
- `SSL_set_custom_verify` and `SSL_CTX_set_custom_verify`: Replaces the verification callback function pointer with a stub returning success.
- `SSL_get_psk_identity`: Intercepts pre-shared key identity retrieval.

Sources: [agent/src/ios/lib/libobjc.ts:46-101](), [agent/src/ios/pinning.ts:317-489]()

## Implementation Details

### Native Function Handling and the `libObjc` Proxy

To resolve native functions across different iOS frameworks (`Security`, `libnetwork.dylib`, `libcoretls_cfhelpers.dylib`, `libboringssl.dylib`), objection uses a JavaScript `Proxy` object named `libObjc` [agent/src/ios/lib/libobjc.ts:124-140](). When a native export is accessed, the proxy lazily resolves the module export and wraps it in a `NativeFunction`:

```typescript
export const libObjc = new Proxy(api, {
  get: (target, key) => {
    if (target[key] === null) {
      const mod = Process.findModuleByName(nativeExports[key].moduleName)
      var tgt = new NativePointer(0x00);
      if (mod != null) {
        tgt = mod.findExportByName(nativeExports[key].exportName) || new NativePointer(0x00);
      }
      target[key] = new NativeFunction(tgt,
        nativeExports[key].retType, nativeExports[key].argTypes);
    }
    return target[key];
  },
});
```

Sources: [agent/src/ios/lib/libobjc.ts:13-140]()

### Python CLI and Test Integration

The Python CLI command `ios_disable` delegates execution to the Frida agent via `state_connection.get_api().ios_pinning_disable()` [objection/commands/ios/pinning.py:16-26](). Unit tests validate that the command correctly parses arguments such as `--quiet` and invokes the RPC method [tests/commands/ios/test_pinning.py:1-20]().

Sources: [objection/commands/ios/pinning.py:1-26](), [tests/commands/ios/test_pinning.py:1-20]()

## Usage

Activate the iOS SSL pinning bypass from the objection REPL:
```bash
ios sslpinning disable
```

To suppress verbose console logging of intercepted calls:
```bash
ios sslpinning disable --quiet
```

Sources: [objection/commands/ios/pinning.py:16-26]()

## Limitations and Considerations

1. **Custom Pinning logic**: Non-standard cryptographic validation or proprietary native wrappers may require custom Frida scripts.
2. **iOS Version Updates**: Apple frequently updates underlying TLS stacks in new iOS major releases, requiring updates to BoringSSL and CoreTLS hooks.
3. **Runtime Integrity Checks**: Anti-tampering or jailbreak detection mechanisms may trigger if Frida hooks interfere with critical system paths.

Sources: [agent/src/ios/pinning.ts:10-46]()

## Conclusion

Objection's iOS SSL pinning bypass provides a robust, multi-tiered approach combining Objective-C runtime interception (`AFSecurityPolicy`, delegates), hybrid framework hooks (Cordova), and low-level C function replacements (`Security.framework`, `libboringssl.dylib`) managed dynamically via the `libObjc` proxy.

Sources: [agent/src/ios/lib/libobjc.ts:13-140](), [agent/src/ios/pinning.ts:492-537]()

---

# Page: iOS Keychain Operations

# iOS Keychain Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/src/ios/filesystem.ts](agent/src/ios/filesystem.ts)
- [agent/src/ios/keychain.ts](agent/src/ios/keychain.ts)
- [agent/src/rpc/ios.ts](agent/src/rpc/ios.ts)
- [objection/commands/ios/keychain.py](objection/commands/ios/keychain.py)
- [tests/commands/ios/test_keychain.py](tests/commands/ios/test_keychain.py)

</details>



## Purpose and Scope

This document details objection's technical implementation for interacting with the iOS keychain during runtime. The iOS keychain is Apple's secure storage mechanism for sensitive information such as passwords, certificates, cryptographic keys, and generic data. Through objection's Python CLI commands [objection/commands/ios/keychain.py:60-218](), RPC bindings [agent/src/rpc/ios.ts:97-104](), and TypeScript agent modules [agent/src/ios/keychain.ts:39-160](), security researchers can enumerate, query, add, update, remove, and clear keychain entries across multiple item classes.

For related functionality regarding cryptographic operations monitoring, see [iOS Crypto Monitoring](#5.5).

## Keychain Operations Architecture

The following diagram bridges natural language concepts to code entities in the objection framework, mapping the Python CLI invocation down to the `SecItemCopyMatching` native API calls via the Frida RPC bridge and `agent/src/ios/keychain.ts`:

```mermaid
graph TD
    User["User"] -->|"executes command"| CLI["objection/commands/ios/keychain.py"]
    CLI -->|"calls API method"| StateAPI["state_connection.get_api()"]
    StateAPI -->|"RPC invoke"| RpcExport["agent/src/rpc/ios.ts"]
    RpcExport -->|"invokes"| KeychainModule["agent/src/ios/keychain.ts enumerateKeychain()"]
    KeychainModule -->|"queries classes"| SecAPI["libObjc.SecItemCopyMatching()"]
    SecAPI -->|"returns entries"| KeychainModule
    KeychainModule -->|"returns IKeychainItem[]"| RpcExport
    RpcExport -->|"JSON payload"| StateAPI
    StateAPI -->|"displays table/json"| CLI
```

Sources: [objection/commands/ios/keychain.py:60-104](), [agent/src/rpc/ios.ts:97-104](), [agent/src/ios/keychain.ts:39-118]()

## Keychain Enumeration and Item Classes

The TypeScript agent module `agent/src/ios/keychain.ts` defines the core enumeration logic for interacting with the iOS keychain [agent/src/ios/keychain.ts:29-118](). 

### Queried Item Classes
The agent queries five major keychain item classes using `kSec` constants [agent/src/ios/keychain.ts:29-35]():
- `kSecClassKey`: Cryptographic keys (`kSec.kSecClassKey`)
- `kSecClassIdentity`: Identities combining a certificate and private key (`kSec.kSecClassIdentity`)
- `kSecClassCertificate`: Certificates (`kSec.kSecClassCertificate`)
- `kSecClassGenericPassword`: Generic passwords (`kSec.kSecClassGenericPassword`)
- `kSecClassInternetPassword`: Internet passwords (`kSec.kSecClassInternetPassword`)

### Enumeration Workflow
The `enumerateKeychain()` function builds an Objective-C `NSMutableDictionary` query configured to return attributes, data, references, and match limits across all item classes [agent/src/ios/keychain.ts:39-118]():

```mermaid
graph TD
    Start([Start enumerateKeychain]) --> InitQuery["Initialize NSMutableDictionary searchDictionary"]
    InitQuery --> SetAttrs["Set kSecReturnAttributes, kSecReturnData, kSecReturnRef, kSecMatchLimitAll"]
    SetAttrs --> LoopClasses["For each clazz in itemClasses"]
    LoopClasses --> SetClass["Set searchDictionary kSecClass = clazz"]
    SetClass --> CallSecItem["Call libObjc.SecItemCopyMatching(searchDictionary, resultsPointer)"]
    CallSecItem --> CheckStatus{{"copyResult.isNull()?"}}
    CheckStatus -->|No| NextClass["Skip class (no items)"]
    CheckStatus -->|Yes| ReadResults["Read NSDictionary from resultsPointer"]
    ReadResults --> PushData["Push entry objects into itemClassResults"]
    PushData --> MoreClasses{{"More classes?"}}
    MoreClasses -->|Yes| LoopClasses
    MoreClasses -->|No| Flatten["Concatenate and filter results"]
    Flatten --> End([Return IKeychainData[]])
```

Sources: [agent/src/ios/keychain.ts:29-118]()

## Access Control Constraint Decoding (`decodeAcl`)

Keychain entries often contain access control lists (ACLs) governed by `kSecAttrAccessControl`. When present, `agent/src/ios/keychain.ts` calls `decodeAcl(data)` to translate opaque constraints and touch ID / passcode requirements into human-readable policy descriptions [agent/src/ios/keychain.ts:134]().

## Python CLI Commands and RPC Layer

The Python CLI commands defined in `objection/commands/ios/keychain.py` rely on the RPC methods exposed in `agent/src/rpc/ios.ts` [objection/commands/ios/keychain.py:60-218](), [agent/src/rpc/ios.ts:97-104]().

### Available Keychain Commands & RPC Mapping

| CLI Command | Python Function | Frida RPC Export (`agent/src/rpc/ios.ts`) | Description |
|-------------|-----------------|-------------------------------------------|-------------|
| `ios keychain dump` | `dump()` | `iosKeychainList(smartDecode)` | Displays keychain contents or saves as JSON [objection/commands/ios/keychain.py:60-104](), [agent/src/rpc/ios.ts:103]() |
| `ios keychain dump_raw` | `dump_raw()` | `iosKeychainListRaw()` | Outputs raw unparsed keychain entries [objection/commands/ios/keychain.py:107-119](), [agent/src/rpc/ios.ts:104]() |
| `ios keychain add` | `add()` | `iosKeychainAdd(account, service, data)` | Creates a new `kSecClassGenericPassword` item [objection/commands/ios/keychain.py:191-218](), [agent/src/rpc/ios.ts:97-98]() |
| `ios keychain update` | `update()` | `iosKeychainUpdate(account, service, newdata)` | Modifies an existing entry's data [objection/commands/ios/keychain.py:165-189](), [agent/src/rpc/ios.ts:100-101]() |
| `ios keychain remove` | `remove()` | `iosKeychainRemove(account, service)` | Removes matching keychain entries [objection/commands/ios/keychain.py:141-163](), [agent/src/rpc/ios.ts:99]() |
| `ios keychain clear` | `clear()` | `iosKeychainEmpty()` | Empties the entire iOS keychain (requires confirmation) [objection/commands/ios/keychain.py:122-139](), [agent/src/rpc/ios.ts:102]() |

Sources: [objection/commands/ios/keychain.py:60-218](), [agent/src/rpc/ios.ts:97-104]()

## Command Execution Flow

The sequence diagram below illustrates the interaction between objection's CLI parsing, API connection layer, RPC dispatch, and Frida agent execution during keychain operations:

```mermaid
sequenceDiagram
    participant User as "User"
    participant CLI as "objection/commands/ios/keychain.py"
    participant StateConn as "state_connection"
    participant AgentRPC as "agent/src/rpc/ios.ts"
    participant KeychainTS as "agent/src/ios/keychain.ts"
    participant SecAPI as "SecItem* APIs"

    User->>CLI: ios keychain dump --smart
    CLI->>StateConn: get_api().ios_keychain_list(True)
    StateConn->>AgentRPC: rpc.invoke("iosKeychainList", true)
    AgentRPC->>KeychainTS: list(true)
    KeychainTS->>KeychainTS: enumerateKeychain()
    loop For each item class
        KeychainTS->>SecAPI: SecItemCopyMatching()
        SecAPI-->>KeychainTS: OSStatus results
    end
    KeychainTS-->>AgentRPC: IKeychainItem[] array
    AgentRPC-->>StateConn: JSON response
    StateConn-->>CLI: List of keychain dict entries
    CLI->>User: tabulate(...) formatted table / JSON
```

Sources: [objection/commands/ios/keychain.py:60-104](), [agent/src/rpc/ios.ts:103](), [agent/src/ios/keychain.ts:39-160]()

## Usage Examples

### Example 1: Displaying and Dumping Keychain Contents

```bash
# Display contents in tabular format
ios keychain dump

# Save contents to a JSON file with smart decoding enabled
ios keychain dump --json keychain.json --smart

# Output raw entries via Frida console representation
ios keychain dump_raw
```

Sources: [objection/commands/ios/keychain.py:60-119]()

### Example 2: Adding and Updating Keychain Entries

```bash
# Add a new generic password item
ios keychain add --account user@example.com --service com.example.app --data secretpassword123

# Update an existing item's data
ios keychain update --account user@example.com --service com.example.app --newdata newsecret456
```

Sources: [objection/commands/ios/keychain.py:165-218]()

### Example 3: Removing and Clearing

```bash
# Remove a specific keychain item matching account and service
ios keychain remove --account user@example.com --service com.example.app

# Clear all keychain records (prompts for confirmation)
ios keychain clear
```

Sources: [objection/commands/ios/keychain.py:122-163]()

## Important Notes

1. **Device Authentication**: Dumping or querying keychain items protected by biometrics or device passcodes may trigger system-level FaceID/TouchID or passcode prompts on the iOS device [objection/commands/ios/keychain.py:72]().
2. **Default Item Class**: When adding new entries via `ios keychain add`, objection creates `kSecClassGenericPassword` items by default [objection/commands/ios/keychain.py:193]().
3. **Destructive Actions**: Clearing the keychain via `ios keychain clear` invokes `iosKeychainEmpty()` and cannot be undone; the command requires explicit interactive confirmation [objection/commands/ios/keychain.py:130]().

---

# Page: iOS Crypto Monitoring

# iOS Crypto Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/src/android/proxy.ts](agent/src/android/proxy.ts)
- [agent/src/ios/crypto.ts](agent/src/ios/crypto.ts)
- [agent/src/ios/lib/helpers.ts](agent/src/ios/lib/helpers.ts)
- [agent/src/lib/helpers.ts](agent/src/lib/helpers.ts)
- [objection/api/app.py](objection/api/app.py)
- [objection/api/rpc.py](objection/api/rpc.py)
- [objection/api/script.py](objection/api/script.py)
- [objection/commands/android/proxy.py](objection/commands/android/proxy.py)
- [objection/commands/ios/monitor.py](objection/commands/ios/monitor.py)
- [objection/console/helpfiles/ios.monitor.crypto.txt](objection/console/helpfiles/ios.monitor.crypto.txt)

</details>



## Purpose

The iOS Crypto Monitoring system provides runtime visibility into cryptographic operations performed by iOS applications. It works by hooking into various CommonCrypto framework functions using Frida to capture and log the parameters and results of cryptographic operations in real-time. This enables security researchers and developers to analyze how an application uses cryptography without modifying its source code.

For information about accessing encrypted data stored in the iOS keychain, see [iOS Keychain Operations](#5.4).

Sources:
- [agent/src/ios/crypto.ts:336-360]()

## System Architecture

The iOS Crypto Monitoring system intercepts calls to CommonCrypto functions, extracts relevant information, and forwards it to the objection console for analysis.

### Component Diagram

```mermaid
graph TD
    subgraph "Objection Framework"
        monitor["monitor()"]
        jobs["Job Management System"]
    end
    
    subgraph "Crypto Hook Functions"
        secrandom["secrandomcopybytes()"]
        keyderiv["cckeyderivationpbkdf()"]
        crypt["cccrypt()"]
        cryptorcreate["cccryptorcreate()"]
        cryptorupdate["cccryptorupdate()"]
        cryptorfinal["cccryptorfinal()"]
    end
    
    subgraph "iOS CommonCrypto Functions"
        SecRandomCopyBytes["SecRandomCopyBytes"]
        CCKeyDerivationPBKDF["CCKeyDerivationPBKDF"]
        CCCrypt["CCCrypt"]
        CCCryptorCreate["CCCryptorCreate"]
        CCCryptorUpdate["CCCryptorUpdate"]
        CCCryptorFinal["CCCryptorFinal"]
    end
    
    monitor -->|"registers hooks via"| jobs
    jobs -->|"creates job with"| cryptoidentifier["Unique job identifier"]
    
    monitor -->|"installs"| secrandom
    monitor -->|"installs"| keyderiv
    monitor -->|"installs"| crypt
    monitor -->|"installs"| cryptorcreate
    monitor -->|"installs"| cryptorupdate
    monitor -->|"installs"| cryptorfinal
    
    secrandom -->|"hooks"| SecRandomCopyBytes
    keyderiv -->|"hooks"| CCKeyDerivationPBKDF
    crypt -->|"hooks"| CCCrypt
    cryptorcreate -->|"hooks"| CCCryptorCreate
    cryptorupdate -->|"hooks"| CCCryptorUpdate
    cryptorfinal -->|"hooks"| CCCryptorFinal
```

Sources:
- [agent/src/ios/crypto.ts:336-360]()
- [agent/src/ios/crypto.ts:70-334]()

## Monitored Cryptographic Functions

The system hooks into key CommonCrypto and system random functions, capturing their input parameters and output results:

### Random Number Generation

- **SecRandomCopyBytes**: Monitors the generation of cryptographically secure random bytes [agent/src/ios/crypto.ts:76-94]().
  - Captures: random provider, number of bytes requested, and the generated random bytes.

Sources:
- [agent/src/ios/crypto.ts:76-94]()

### Key Derivation

- **CCKeyDerivationPBKDF**: Monitors Password-Based Key Derivation Function operations [agent/src/ios/crypto.ts:96-148]().
  - Captures: algorithm (`kCCPBKDF2`), password, salt, pseudo-random algorithm, number of rounds, and the derived key.

Sources:
- [agent/src/ios/crypto.ts:96-148]()

### One-shot Encryption/Decryption

- **CCCrypt**: Monitors direct encryption and decryption operations [agent/src/ios/crypto.ts:150-210]().
  - Captures: operation (`kCCEncrypt`/`kCCDecrypt`), algorithm, options, key, IV, input data, and output data.

Sources:
- [agent/src/ios/crypto.ts:150-210]()

### Multi-step Encryption/Decryption

Multi-step encryption/decryption operations are monitored through three function hooks:

- **CCCryptorCreate**: Captures initialization parameters [agent/src/ios/crypto.ts:215-259]()
  - Captures: operation, algorithm, options, key, IV
- **CCCryptorUpdate**: Captures data being processed [agent/src/ios/crypto.ts:261-302]()
  - Captures: input data to process
- **CCCryptorFinal**: Captures the final block and complete output data [agent/src/ios/crypto.ts:304-334]()
  - Captures: final output data

Sources:
- [agent/src/ios/crypto.ts:215-334]()

## Implementation Details

### Supported Algorithms and Constants

The system defines mappings to translate numeric constants into human-readable strings [agent/src/ios/crypto.ts:9-52]():

| Type Mapping | Purpose | Key Constants |
|--------------|---------|---------------|
| CCAlgorithm | Encryption algorithms | kCCAlgorithmAES128, kCCAlgorithmDES, kCCAlgorithm3DES, kCCAlgorithmCAST, kCCAlgorithmRC4, kCCAlgorithmRC2 |
| CCOperation | Operation types | kCCEncrypt, kCCDecrypt |
| CCOption | Encryption options | kCCOptionPKCS7Padding, kCCOptionECBMode |
| CCPBKDFAlgorithm | PBKDF algorithms | kCCPBKDF2 |
| CCPseudoRandomAlgorithm | PRF algorithms | kCCPRFHmacAlgSHA1, kCCPRFHmacAlgSHA224, kCCPRFHmacAlgSHA256, kCCPRFHmacAlgSHA384, kCCPRFHmacAlgSHA512 |

Sources:
- [agent/src/ios/crypto.ts:9-52]()

### Global State Variables

The system uses several global variables to track the current state of cryptographic operations [agent/src/ios/crypto.ts:55-68]():

```mermaid
graph LR
    subgraph "Global State Variables"
        cryptoidentifier["cryptoidentifier: Tracks current job identifier"]
        op["op: Current operation (0=encrypt, 1=decrypt)"]
        alg["alg: Current algorithm code"]
        dataOutBytes["dataOutBytes: Accumulates output data"]
    end
```

These variables are particularly important for tracking multi-step encryption/decryption operations where data is processed across multiple function calls.

Sources:
- [agent/src/ios/crypto.ts:55-68]()

### Data Processing Helpers

The system uses helper functions to process binary data:

- **arrayBufferToHex**: Converts an `ArrayBuffer` to a hexadecimal string [agent/src/ios/lib/helpers.ts:141-156]()
- **hexToString**: Converts a hex string to a readable string [agent/src/ios/lib/helpers.ts:158-163]()
- **fsend**: Formats and sends hooked data to the console [agent/src/lib/helpers.ts:35-41]()

Sources:
- [agent/src/ios/lib/helpers.ts:141-163]()
- [agent/src/lib/helpers.ts:35-41]()

## Data Flow

The following sequence diagram illustrates how data flows through the system when a cryptographic operation is intercepted:

```mermaid
sequenceDiagram
    participant App as "iOS App"
    participant Hook as "Crypto Hook"
    participant Job as "Job System"
    participant Console as "objection Console"
    
    Console->>Job: "monitor()"
    Job->>Hook: "Install hooks"
    
    App->>Hook: "Call crypto function (e.g., CCCrypt)"
    activate Hook
    Hook->>Hook: "onEnter: Capture input parameters"
    App->>App: "Perform crypto operation"
    App->>Hook: "Return from function"
    Hook->>Hook: "onLeave: Capture results"
    Hook->>Console: "fsend(): Send formatted data"
    deactivate Hook
    
    Console->>Console: "Display crypto operation details"
```

Sources:
- [agent/src/ios/crypto.ts:336-360]()
- [agent/src/lib/helpers.ts:35-41]()

## Monitoring Multi-step Encryption/Decryption

Multi-step encryption/decryption is particularly complex to monitor because data is processed incrementally. The system tracks these operations via `CCCryptorCreate`, `CCCryptorUpdate`, and `CCCryptorFinal` [agent/src/ios/crypto.ts:215-334]().

```mermaid
graph TD
    subgraph "Multi-step Crypto Operation Flow"
        Create["CCCryptorCreate"]
        Update["CCCryptorUpdate"]
        Final["CCCryptorFinal"]
        
        Create -->|"Sets op and alg"| GlobalState["Global State Variables"]
        Update -->|"Processes data chunk"| dataOutBytes["dataOutBytes (partial)"]
        Final -->|"Adds final block"| dataOutBytes2["dataOutBytes (complete)"]
    end
```

Sources:
- [agent/src/ios/crypto.ts:215-334]()

## Usage

To start monitoring cryptographic operations in an iOS application using the CLI and API layer:

1. Attach to the target application using objection
2. Run the `ios crypto monitor` command [objection/commands/ios/monitor.py:4-13]()

The system creates a background job that installs hooks on the CommonCrypto functions. Each cryptographic operation will be logged with detailed information about the parameters and results.

Example output for an AES encryption operation:

```
[job_id] [CCCryptorCreate] (
  op : kCCEncrypt
  alg : kCCAlgorithmAES128
  options : kCCOptionPKCS7Padding
  keyLength : 16
  key : 0123456789abcdef0123456789abcdef
  iv : 00000000000000000000000000000000
)

[job_id] [CCCryptorUpdate] (
  dataIn : Sensitive data to encrypt
)

[job_id] [CCCryptorFinal] (
  dataOut : a1b2c3d4e5f6g7h8i9j0...
)
```

Sources:
- [agent/src/ios/crypto.ts:336-360]()
- [objection/commands/ios/monitor.py:4-13]()

---

# Page: iOS Data Storage and Binary Info

# iOS Data Storage and Binary Info

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/package-lock.json](agent/package-lock.json)
- [agent/package.json](agent/package.json)
- [agent/src/ios/binary.ts](agent/src/ios/binary.ts)
- [agent/src/ios/binarycookies.ts](agent/src/ios/binarycookies.ts)
- [agent/src/ios/credentialstorage.ts](agent/src/ios/credentialstorage.ts)
- [agent/src/ios/jailbreak.ts](agent/src/ios/jailbreak.ts)
- [agent/src/ios/lib/constants.ts](agent/src/ios/lib/constants.ts)
- [agent/src/ios/lib/interfaces.ts](agent/src/ios/lib/interfaces.ts)
- [agent/src/ios/lib/types.ts](agent/src/ios/lib/types.ts)
- [agent/src/ios/nsuserdefaults.ts](agent/src/ios/nsuserdefaults.ts)
- [agent/src/ios/pasteboard.ts](agent/src/ios/pasteboard.ts)
- [agent/src/ios/plist.ts](agent/src/ios/plist.ts)
- [agent/src/ios/userinterface.ts](agent/src/ios/userinterface.ts)
- [agent/tsconfig.json](agent/tsconfig.json)
- [objection/commands/ios/__init__.py](objection/commands/ios/__init__.py)
- [objection/commands/ios/binary.py](objection/commands/ios/binary.py)
- [objection/commands/ios/bundles.py](objection/commands/ios/bundles.py)
- [objection/commands/ios/cookies.py](objection/commands/ios/cookies.py)
- [objection/commands/ios/jailbreak.py](objection/commands/ios/jailbreak.py)
- [objection/commands/ios/nsuserdefaults.py](objection/commands/ios/nsuserdefaults.py)
- [objection/commands/ios/pasteboard.py](objection/commands/ios/pasteboard.py)
- [objection/commands/ios/plist.py](objection/commands/ios/plist.py)
- [objection/console/helpfiles/ios.bundles.list_bundles.txt](objection/console/helpfiles/ios.bundles.list_bundles.txt)
- [objection/console/helpfiles/ios.bundles.list_frameworks.txt](objection/console/helpfiles/ios.bundles.list_frameworks.txt)
- [objection/console/helpfiles/ios.bundles.txt](objection/console/helpfiles/ios.bundles.txt)
- [tests/commands/ios/test_jailbreak.py](tests/commands/ios/test_jailbreak.py)
- [tests/commands/ios/test_nsuserdefaults.py](tests/commands/ios/test_nsuserdefaults.py)
- [tests/commands/ios/test_pasteboard.py](tests/commands/ios/test_pasteboard.py)
- [tests/commands/ios/test_plist.py](tests/commands/ios/test_plist.py)

</details>



## Purpose and Scope

The iOS Data Storage and Binary Info module within `objection` provides runtime inspection and analysis capabilities targeting iOS local storage mechanisms, configuration files, credentials, pasteboard contents, bundled frameworks, biometric authentication flows, and compiled Mach-O binary security attributes. By leveraging Frida's Objective-Bridge (`frida-objc-bridge`) and Mach-O parsing utilities (`macho-ts`), this module allows security researchers to inspect application state at rest and evaluate binary hardening protections.

---

## NSUserDefaults and Property List (Plist) Inspection

Applications on iOS frequently store non-sensitive configuration data and preference states using `NSUserDefaults` or direct property list (`.plist`) files on the filesystem. 

### Implementation

The agent exposes helper functions that interact directly with the Objective-C runtime to dump runtime preferences and read property lists:

* **NSUserDefaults Dumping**: Defined in `[agent/src/ios/nsuserdefaults.ts:8-18]()`, the `get()` function instantiates `NSUserDefaults` via the Objective-C runtime and invokes `dictionaryRepresentation()` to extract all key-value pairs into a native dictionary string representation.
* **Plist Reading**: Defined in `[agent/src/ios/plist.ts:5-12]()`, the `read(path)` function uses `NSMutableDictionary` initialized with `initWithContentsOfFile_:` to parse arbitrary plist files from disk.

The Python CLI layer delegates these calls through the RPC bridge [[objection/commands/ios/plist.py:9-31]()].

```mermaid
graph TD
    A["CLI Command: ios plist cat"] -->|Calls RPC| B["API Method: ios_plist_read"]
    B -->|Invokes JS Module| C["agent/src/ios/plist.ts"]
    C -->|References| D["ObjC.classes.NSMutableDictionary"]
    D -->|Executes| E["NSMutableDictionary.alloc().initWithContentsOfFile_()"]
    E -->|Returns Serialized Plist| F["Console Output"]

    sub5["Natural Language to Code Entity Space: Plist Reading Flow"]
```
*Sources: [agent/src/ios/nsuserdefaults.ts:1-18](), [agent/src/ios/plist.ts:1-13](), [objection/commands/ios/plist.py:9-31]()*

---

## Binary Cookies and Credential Storage (`NSURLCredentialStorage`)

To inspect HTTP cookies and cached credentials managed by the application container:
* **Binary Cookies**: The agent parses binary cookie formats stored within the application's cookies directory using `[agent/src/ios/binarycookies.ts:1-1]()` helpers.
* **Credential Storage**: `NSURLCredentialStorage` queries are handled via `[agent/src/ios/credentialstorage.ts:1-1]()`, allowing inspectors to enumerate cached authentication tokens and credentials (`ICredential` interfaces defined in `[agent/src/ios/lib/interfaces.ts:58-65]()`).

*Sources: [agent/src/ios/lib/interfaces.ts:58-65](), [agent/src/ios/credentialstorage.ts:1-1](), [agent/src/ios/binarycookies.ts:1-1]*

---

## Pasteboard Monitoring

Applications often interact with the system-wide or application-specific pasteboard (`UIPasteboard`). The objection agent monitors or reads pasteboard contents dynamically to identify sensitive data leaks (such as copied passwords or tokens) across application boundaries.

* **Pasteboard Implementation**: Located in `[agent/src/ios/pasteboard.ts:1-1]()`, hooking into pasteboard APIs enables real-time auditing of read and write operations.

*Sources: [agent/src/ios/pasteboard.ts:1-1]*

---

## Bundle and Framework Listing

Inspecting loaded frameworks and bundle resources is critical for understanding an iOS application's dependency tree and attack surface.
* **Constants and Paths**: Search paths such as `NSApplicationDirectory`, `NSLibraryDirectory`, and `NSCachesDirectory` are mapped via `[agent/src/ios/lib/constants.ts:55-95]()`.
* **Frameworks**: Loaded dynamic frameworks and bundle executables are enumerated to inspect versions, paths, and bundle structures (`IFramework` interface in `[agent/src/ios/lib/interfaces.ts:67-72]`).

*Sources: [agent/src/ios/lib/constants.ts:55-95](), [agent/src/ios/lib/interfaces.ts:67-72]*

---

## Biometrics Bypass

Modern iOS applications implement local authentication using `LAContext` (LocalAuthentication framework) to require Touch ID, Face ID, or device passcode validation.

### Implementation

The biometrics bypass routine is implemented in `[agent/src/ios/userinterface.ts:48-125]()`. It intercepts two core `LAContext` evaluation methods using `Interceptor.attach`:
1. `evaluatePolicy:localizedReason:reply:`
2. `evaluateAccessControl:operation:localizedReason:reply:`

When invoked, the hook captures the completion block passed to the `reply:` parameter (`ObjC.Block`), wraps its implementation, and forces the `success` boolean parameter to `true` regardless of physical verification results [agent/src/ios/userinterface.ts:99-123].

*Sources: [agent/src/ios/userinterface.ts:48-125]*

---

## Binary Information and Security Hardening Flags

Evaluating binary protections ensures that compiled binaries adhere to platform security standards (e.g., Position Independent Executable, Automatic Reference Counting, stack canaries).

### Implementation

Binary inspection is implemented in `[agent/src/ios/binary.ts:23-58]()`. The agent iterates through loaded modules matching the application container (`.app`), reads the binary file from disk using `iosfilesystem.readFile()`, and parses the Mach-O container using the `macho-ts` library (`macho.parse()`).

The resulting dictionary (`IBinaryInfo` defined in `[agent/src/ios/lib/interfaces.ts:87-95]()`) reports the following hardening metrics:
* **ARC (Automatic Reference Counting)**: Checked by verifying imports for `objc_release` [agent/src/ios/binary.ts:42].
* **Stack Canary**: Checked by verifying imports for `__stack_chk_fail` [agent/src/ios/binary.ts:43].
* **Encryption**: Inspected via Mach-O load commands (`encryption_info` or `encryption_info_64`) to inspect the `cryptid` field [agent/src/ios/binary.ts:7-21].
* **PIE (Position Independent Executable)**: Extracted from Mach-O header flags (`exe.flags.pie`) [agent/src/ios/binary.ts:45].
* **Root Safe**: Extracted from header flags (`exe.flags.root_safe`) [agent/src/ios/binary.ts:46].
* **Stack Execution**: Extracted from header flags (`exe.flags.allow_stack_execution`) [agent/src/ios/binary.ts:47].

```mermaid
graph TD
    A["CLI Command: ios binary info"] -->|RPC Invoke| B["API Method: ios_binary_info"]
    B -->|Calls| C["agent/src/ios/binary.ts: info()"]
    C -->|Enumerates Process Modules| D["Process.enumerateModules()"]
    D -->|Reads Binary Path| E["agent/src/ios/filesystem.ts: readFile()"]
    E -->|Parses Mach-O Header| F["macho-ts: macho.parse()"]
    F -->|Evaluates Flags & Imports| G["IBinaryModuleDictionary"]
    G -->|Formats via Tabulate| H["CLI Table Output"]

    sub5["Natural Language to Code Entity Space: Binary Analysis Pipeline"]
```
*Sources: [agent/src/ios/binary.ts:1-58](), [agent/src/ios/lib/interfaces.ts:83-95](), [objection/commands/ios/binary.py:7-30]()*

---

# Page: File System Operations

# File System Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/src/android/filesystem.ts](agent/src/android/filesystem.ts)
- [agent/src/generic/http.ts](agent/src/generic/http.ts)
- [agent/src/ios/filesystem.ts](agent/src/ios/filesystem.ts)
- [agent/src/ios/keychain.ts](agent/src/ios/keychain.ts)
- [agent/src/rpc/ios.ts](agent/src/rpc/ios.ts)
- [agent/src/rpc/other.ts](agent/src/rpc/other.ts)
- [objection/commands/filemanager.py](objection/commands/filemanager.py)
- [objection/commands/http.py](objection/commands/http.py)
- [objection/state/jobs.py](objection/state/jobs.py)
- [tests/commands/test_filemanager.py](tests/commands/test_filemanager.py)

</details>



This page covers the high-level architecture and capabilities used to interact with the file system on mobile devices within the objection framework. These operations enable security testers and developers to navigate directories, list files, upload, download, and delete files on both iOS and Android applications during runtime analysis. 

As a PARENT page, this document provides a high-level overview. For deep technical details, command flags, and implementation specifics, refer to the child pages:
- **6.1 File Manager Commands**: See [File Manager Commands](#6.1) for specific details on `cd`, `ls`, `pwd`, `download`, `upload`, `rm`, `cat`, command routing, CWD state management, and tab-completion caching.
- **6.2 Platform File System Agents**: See [Platform File System Agents](#6.2) for details on iOS `NSFileManager`, `frida-fs` integration, Android Java File APIs, and HTTP file serving utilities.

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        User["User CLI Input"]
        Commands["File Commands (cd, ls, download)"]
    end

    subgraph "CodeEntitySpace"
        Manager["objection/commands/filemanager.py"]
        State["objection.state.filemanager.file_manager_state"]
        
        subgraph "AgentImplementations"
            IosFs["agent/src/ios/filesystem.ts"]
            AndroidFs["agent/src/android/filesystem.ts"]
        end
    end

    User --> Commands
    Commands --> Manager
    Manager --> State
    Manager -->|"iOS RPC"| IosFs
    Manager -->|"Android RPC"| AndroidFs

    classDef default stroke:#333,stroke-width:2px;
```

Sources: [objection/commands/filemanager.py:1-246](), [objection/state/filemanager.py:1-8]()

---

## Overview of File System Commands

Objection exposes a unified console interface for file system interactions that abstracts underlying platform differences. Through commands such as `cd`, `ls`, `pwd`, `download`, `upload`, `rm`, and `cat`, users can inspect and modify application sandboxes. 

The Python command dispatcher (`[objection/commands/filemanager.py]()`) validates paths, manages current working directory (CWD) states, and delegates calls via RPC to the Frida agent running inside the target process.

```mermaid
sequenceDiagram
    participant User
    participant CLI as "filemanager.py"
    participant State as "file_manager_state"
    participant Agent as "Frida Agent RPC"

    User->>CLI: cd /path/to/dir
    CLI->>State: check path existence via platform helper
    State->>Agent: ios_file_exists / android_file_exists
    Agent-->>State: boolean result
    State-->>CLI: path valid
    CLI->>State: update cwd
    CLI-->>User: display new cwd
```

Sources: [objection/commands/filemanager.py:30-139](), [tests/commands/test_filemanager.py:15-125]()

---

## Platform-Agnostic Dispatch & State Management

Command execution relies on centralized state tracking via `file_manager_state` and `device_state` (`[objection/commands/filemanager.py:8-10]`). When a user issues a command like `pwd`, objection checks the host-side state before querying the target device via `[objection/state/connection.py]()`.

For path existence checks, directory traversal, and deletions, the dispatcher dynamically routes requests based on `device_state.platform` (`[objection/commands/filemanager.py:58-92]()`).

For details on command arguments, recursive downloads (`--folder`), and state synchronization, see [File Manager Commands](#6.1).

Sources: [objection/commands/filemanager.py:1-246](), [tests/commands/test_filemanager.py:1-190]()

---

## Agent-Side File System Implementations

On the target device, file operations are executed through platform-specific agent modules built on top of native and runtime APIs:
- **iOS (`[agent/src/ios/filesystem.ts]()`)**: Utilizes `NSFileManager` for sandbox checks, file attributes, and directory enumeration, combined with `frida-fs` for streaming file reads and writes (`[agent/src/ios/filesystem.ts:20-198]()`).
- **Android (`[agent/src/android/filesystem.ts]()`)**: Leverages `java.io.File` APIs via `frida-java-bridge` to handle directory listing, existence checks, and permissions, alongside `frida-fs` streams (`[agent/src/android/filesystem.ts:15-162]()`).

For deeper implementation details, stream handling, and permissions, see [Platform File System Agents](#6.2).

Sources: [agent/src/ios/filesystem.ts:1-198](), [agent/src/android/filesystem.ts:1-162]()

---

## Tab-Completion Optimization

To ensure smooth interactive REPL usage, objection maintains a short-listing cache (`_ls_cache`) defined in `[objection/commands/filemanager.py:16]()`. This cache stores directory listing entries temporarily to optimize tab-completion performance without continuously hitting the Frida RPC bridge during rapid navigation.

Sources: [objection/commands/filemanager.py:13-17]()

---

# Page: File Manager Commands

# File Manager Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [objection/commands/filemanager.py](objection/commands/filemanager.py)
- [objection/state/jobs.py](objection/state/jobs.py)
- [tests/commands/test_filemanager.py](tests/commands/test_filemanager.py)

</details>



### Purpose and Scope

This section details the file manager command subsystem within the `objection` framework, implemented primarily in `[objection/commands/filemanager.py]()`. It covers the core interactive file operations (`cd`, `ls`, `pwd`, `download`, `upload`, `rm`, `cat`), their flag configurations, platform-specific routing mechanisms, current working directory (CWD) management via `file_manager_state`, and the `_ls_cache` optimization structure utilized for command-line tab completion and fast directory lookups.

---

### 1. Command Architecture & State Management

The file manager commands operate as a bridge between the host's command-line REPL and the target mobile device's filesystem. State is preserved across command invocations via dedicated singleton instances rather than querying the device's actual OS working directory on every keystroke.

#### Current Working Directory (`file_manager_state`)
The CWD is tracked locally within Python using state management modules. When the REPL initializes or when file operations are executed without absolute paths, the framework references `file_manager_state.cwd` [objection/commands/filemanager.py:51] (`[objection/state/filemanager.py]()`).

The `cd` command (`[objection/commands/filemanager.py:30-139]`) handles directory navigation with the following logic:
1. **Argument Validation**: Ensures a destination argument is provided, otherwise outputting usage details (`[objection/commands/filemanager.py:46-48]`).
2. **Relative Navigation (`.`, `..`)**: 
   - If `.` is passed, no state change occurs (`[objection/commands/filemanager.py:54-55]`).
   - If `..` is passed, `os.path.split()` is invoked against the current path to strip the leaf directory, updating `file_manager_state.cwd` to the parent path (`[objection/commands/filemanager.py:60-73]`).
3. **Absolute Path Resolution**: If the target starts with a Unix absolute path indicator (`[objection/commands/filemanager.py:77]`), `path_exists()` is invoked on the device (`[objection/commands/filemanager.py:87-91]`) to validate existence before updating state.
4. **Relative Path Resolution**: If the path is relative, it is joined with the current working directory (`[objection/commands/filemanager.py:109]`), normalized (`[objection/commands/filemanager.py:113]`), and verified on the remote device (`[objection/commands/filemanager.py:121-125]`).

```mermaid
graph TD
    A["UserCommand: cd path"] --> B{PathType}
    B -- "." --> C["NoOpStateUpdate"]
    B -- ".." --> D["os.path.split current_dir"]
    D --> E["file_manager_state.cwd = new_path"]
    B -- "Absolute/Relative" --> F["path_exists path"]
    F --> G{ExistsOnDevice?}
    G -- "True" --> H["file_manager_state.cwd = path"]
    G -- "False" --> I["Print InvalidPath Error"]
```
*Sources: [objection/commands/filemanager.py:30-139]*, `[tests/commands/test_filemanager.py:15-137]()`

#### Path Existence Checks and Platform Dispatch
Path validation functions delegate to platform-specific remote procedure calls (RPC) via `state_connection.get_api()` (`[objection/commands/filemanager.py:163-176]()`):

* `_path_exists_ios(path: str)` calls `api.ios_file_exists(path)` (`[objection/commands/filemanager.py:163-164]()`).
* `_path_exists_android(path: str)` calls `api.android_file_exists(path)` (`[objection/commands/filemanager.py:175-176]()`).

The `pwd` function returns the cached `file_manager_state.cwd` if populated; otherwise, it executes a platform-specific RPC fetch (`_pwd_ios` or `_pwd_android`) and updates the state (`[objection/commands/filemanager.py:179-245]()`).

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        NC["Check If Remote Path Exists"]
    end
    subgraph CodeEntitySpace
        NC --> A["path_exists path"]
        A --> B{device_state.platform}
        B -- "Ios" --> C["_path_exists_ios path"]
        B -- "Android" --> D["_path_exists_android path"]
        C --> E["state_connection.get_api().ios_file_exists path"]
        D --> F["state_connection.get_api().android_file_exists path"]
    end
```
*Sources: [objection/commands/filemanager.py:140-177]*, `[objection/state/device.py]()`

---

### 2. Listing Files and Tab-Completion Optimization (`_ls_cache`)

File listing commands (`ls`) render directory contents into formatted tables using `tabulate` (`[objection/commands/filemanager.py:6]()`). To optimize performance during interactive typing and tab-completion, listing results are managed through an internal cache object `_ls_cache` (`[objection/commands/filemanager.py:16]()`).

| Cache Variable | Scope | Data Structure | Purpose |
| :--- | :--- | :--- | :--- |
| `_ls_cache` | Module-level (`filemanager.py`) | `dict` | Stores raw listing metadata per path to serve tab-completion and short listing helpers without redundant RPC round-trips. |

When a directory is listed via `ls`, parsed file attributes (permissions, owner, size, modification time, type) are stored in `_ls_cache` keyed by the target path. Helper completion routines access this dictionary to supply completion tokens to `prompt-toolkit` without triggering synchronous agent calls during keystroke evaluation.

*Sources: [objection/commands/filemanager.py:13-17]*, `[objection/commands/filemanager.py:1-246]()`

---

### 3. File Transfer and Modification Commands

File transfer operations handle pulling and pushing payloads between the host machine and the target container or root filesystem.

#### Download and Recursive Folders
The `download` command supports single-file extraction as well as recursive folder transfers. Folder downloads are controlled via the `--folder` flag, evaluated by the `_should_download_folder()` helper function (`[objection/commands/filemanager.py:19-27]()`):

```python
def _should_download_folder(args: list) -> bool:
    return len(args) > 0 and '--folder' in args
```

When invoked, the command resolves the remote path and delegates to either `_download_ios` or `_download_android` (`[tests/commands/test_filemanager.py:5]()`), streaming chunks over the Frida RPC bridge into temporary files before writing them to the host destination.

#### Deletion and Modification
The `rm` command performs remote file deletion. It enforces safety checks by requiring confirmation via `click.confirm()` before calling platform-specific deletion routines such as `_rm_android` (`[tests/commands/test_filemanager.py:152-190]()`):

```mermaid
graph TD
    A["CLI Command: rm <path>"] --> B["Validate Arguments"]
    B --> C["Resolve Absolute Path via file_manager_state.cwd"]
    C --> D["click.confirm Prompt"]
    D -- "User Aborts" --> E["Print Abort Message"]
    D -- "User Confirms" --> F{device_state.platform}
    F -- "Android" --> G["_rm_android path"]
    F -- "Ios" --> H["_rm_ios path"]
    G --> I["state_connection.get_api().android_file_delete"]
    H --> J["state_connection.get_api().ios_file_delete"]
```
*Sources: [objection/commands/filemanager.py:1-246]*, `[tests/commands/test_filemanager.py:144-190]()`

---

### 4. Platform-Specific Routing Summary

File management commands maintain platform agnosticism at the CLI entry point while dispatching specialized payloads depending on whether the connected runtime is iOS or Android.

| Command | iOS Backend Function | Android Backend Function | Shared State Dependency |
| :--- | :--- | :--- | :--- |
| `cd` | `_path_exists_ios()` | `_path_exists_android()` | `file_manager_state.cwd` |
| `pwd` | `_pwd_ios()` (`api.ios_file_cwd()`) | `_pwd_android()` (`api.android_file_cwd()`) | `file_manager_state.cwd` |
| `ls` | `_ls_ios()` | `_ls_android()` | `_ls_cache` |
| `download` | `_download_ios()` | `_download_android()` | None |
| `rm` | `_rm_ios()` | `_rm_android()` | `file_manager_state.cwd` |

*Sources: [objection/commands/filemanager.py:1-246]*, `[tests/commands/test_filemanager.py:1-190]()`

---

# Page: Platform File System Agents

# Platform File System Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/src/android/filesystem.ts](agent/src/android/filesystem.ts)
- [agent/src/generic/http.ts](agent/src/generic/http.ts)
- [agent/src/ios/filesystem.ts](agent/src/ios/filesystem.ts)
- [agent/src/ios/keychain.ts](agent/src/ios/keychain.ts)
- [agent/src/rpc/ios.ts](agent/src/rpc/ios.ts)
- [agent/src/rpc/other.ts](agent/src/rpc/other.ts)
- [objection/commands/http.py](objection/commands/http.py)

</details>



## Purpose and Scope
This page details the implementation of objection's platform-specific file system agents located in the Frida TypeScript agent codebase. These agents abstract native file system operations across iOS (`agent/src/ios/filesystem.ts` [agent/src/ios/filesystem.ts:1-198]()) and Android (`agent/src/android/filesystem.ts` [agent/src/android/filesystem.ts:1-162]()). They combine platform-specific APIs—such as Objective-C's `NSFileManager` and Java's `java.io.File`—with the `frida-fs` library for file streams, binary reads/writes, and directory traversal. Additionally, this page covers the embedded HTTP server utility module (`agent/src/generic/http.ts` [agent/src/generic/http.ts:1-125]()) used to expose device files over HTTP.

---

## 1. iOS File System Agent (`ios/filesystem.ts`)

The iOS file system agent uses Objective-C bridges via `ObjC.classes` to interact with `NSFileManager` and `NSBundle`. It wraps permission checks, path queries, and metadata enumeration into structured RPC responses consumed by the Python CLI host.

### Key Functions and Implementation

- **`getFileManager()`**: Resolves and caches an instance of `NSFileManager` using `getNSFileManager()` [agent/src/ios/filesystem.ts:17-27]().
- **Permission & Existence Checks**: Functions such as `exists(path)` [agent/src/ios/filesystem.ts:29-41](), `readable(path)` [agent/src/ios/filesystem.ts:43-53](), and `writable(path)` [agent/src/ios/filesystem.ts:55-65]() invoke `NSFileManager` methods (`fileExistsAtPath_`, `isReadableFileAtPath_`, `isWritableFileAtPath_`) after casting paths to `NSString`.
- **`pathIsFile(path)`**: Allocates a pointer via `Memory.alloc(Process.pointerSize)` and passes it to `fileExistsAtPath_isDirectory_()` to differentiate between files and directories [agent/src/ios/filesystem.ts:67-76]().
- **`pwd()`**: Returns the main bundle path via `ObjC.classes.NSBundle.mainBundle().bundlePath()` [agent/src/ios/filesystem.ts:78-89]().
- **Stream Operations**: `readFile(path)` and `writeFile(path, data)` leverage `frida-fs` (`fs.readFileSync`, `fs.createWriteStream`) combined with hex-to-byte conversion helpers for binary safety [agent/src/ios/filesystem.ts:91-108]().
- **`ls(path)`**: Enumerates directory contents using `contentsOfDirectoryAtPath_error_()`, collects file attributes via `attributesOfItemAtPath_error_()`, and constructs a comprehensive `IIosFileSystem` dictionary response containing file permissions and raw attribute mappings [agent/src/ios/filesystem.ts:121-198]().

### Diagram: iOS File System Agent Architecture

```mermaid
graph TD
  A["PythonCLIHost"] -->| "RPC: iosFileLs / iosFileDownload" | B[iosrpc.ts]
  B -->| "Calls" | C[iosfilesystem.ts]
  C -->| "NSFileManager" | D[ObjC.classes.NSFileManager]
  C -->| "Streams / Stats" | E[frida-fs]
  D -->| "fileExistsAtPath_" | F["OS File System"]
  D -->| "contentsOfDirectoryAtPath_error_" | F
  E -->| "readFileSync / createWriteStream" | F
```
*Sources: [agent/src/ios/filesystem.ts:1-198](), [agent/src/rpc/ios.ts:5-49]()*

---

## 2. Android File System Agent (`android/filesystem.ts`)

The Android file system agent relies on `frida-java-bridge` to instantiate and interact with standard Java `java.io.File` APIs inside the target application's runtime context.

### Key Functions and Implementation

- **`wrapJavaPerform()`**: Ensures all file operations execute safely within the Java VM thread context [agent/src/android/filesystem.ts:15-27]().
- **`exists(path)` [agent/src/android/filesystem.ts:15-27](), `readable(path)` [agent/src/android/filesystem.ts:29-41](), `writable(path)` [agent/src/android/filesystem.ts:43-55]()**: Dynamically loads `java.io.File`, instantiates a new object via `file.$new(path)`, and invokes `exists()`, `canRead()`, and `canWrite()`.
- **`pwd()`**: Retrieves the application context via `getApplicationContext()` and queries `getFilesDir().getAbsolutePath()` [agent/src/android/filesystem.ts:71-80]().
- **`ls(p)`**: Instantiates a `java.io.File` directory handle, checks readability, calls `directory.listFiles()`, and iterates over child elements to extract metadata such as `isDirectory()`, `isFile()`, `isHidden()`, `lastModified()`, and `length()` [agent/src/android/filesystem.ts:115-162]().
- **Binary I/O**: Like its iOS counterpart, `readFile` and `writeFile` use `frida-fs` for high-performance stream processing [agent/src/android/filesystem.ts:83-99]().

### Diagram: Android File System Agent Architecture

```mermaid
graph TD
  A["PythonCLIHost"] -->| "RPC Request" | B[androidfilesystem.ts]
  B -->| "wrapJavaPerform" | C[Java.use java.io.File]
  C -->| "$new(path)" | D["Java File Instance"]
  D -->| "exists / canRead / listFiles" | E["Android Runtime JVM"]
  B -->| "frida-fs streams" | F["Frida File System"]
```
*Sources: [agent/src/android/filesystem.ts:1-162]()*

---

## 3. HTTP Utility Module and Server (`generic/http.ts`)

The HTTP utility module allows objection to spin up an on-device HTTP server using Node.js's built-in `http` and `url` modules alongside `frida-fs`. This server can expose the mobile device's file system over a local port for remote retrieval.

### Key Components

- **`httpServer` State**: Managed via module-scoped variables (`httpServer`, `listenPort`, `servePath`) [agent/src/generic/http.ts:6-8]().
- **`dirListingHTML(pwd, path)`**: Dynamically constructs an HTML directory index by reading directory entries through `fs.list()`, appending trailing slashes to directories, and generating navigational links [agent/src/generic/http.ts:14-40]().
- **Server Lifecycle Controls**:
  - `start(pwd, port)`: Initializes a Node `http.createServer` instance, parses request URLs relative to the serve path, serves directory listings for paths pointing to directories, or streams binary file contents (`application/octet-stream`) [agent/src/generic/http.ts:42-101]().
  - `stop()`: Gracefully closes active client connections and stops the server listener [agent/src/generic/http.ts:103-115]().
  - `status()`: Reports the current listening port and served directory path [agent/src/generic/http.ts:117-125]().
- **CLI Integration (`objection/commands/http.py`)**: The Python CLI exposes `start`, `stop`, and `status` subcommands which invoke the underlying RPC methods via `state_connection.get_api()` [objection/commands/http.py:7-47]().

### Diagram: HTTP Server Utility Flow

```mermaid
graph TD
  A["PythonCLI (http.py)"] -->| "api.http_server_start(pwd, port)" | B[other.ts]
  B -->| "http.start" | C[generic/http.ts]
  C -->| "httpLib.createServer" | D["Node HTTP Server"]
  D -->| "GET Request" | E{Is Directory?}
  E -->| "Yes" | F["dirListingHTML() via frida-fs"]
  E -->| "No" | G["Stream File via frida-fs"]
```
*Sources: [agent/src/generic/http.ts:1-125](), [agent/src/rpc/other.ts:1-11](), [objection/commands/http.py:1-47]()*

---

# Page: Memory Operations

# Memory Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/src/generic/memory.ts](agent/src/generic/memory.ts)
- [agent/src/rpc/memory.ts](agent/src/rpc/memory.ts)
- [objection/commands/memory.py](objection/commands/memory.py)
- [tests/commands/test_memory.py](tests/commands/test_memory.py)

</details>



This document describes the memory inspection and manipulation capabilities in objection. These operations allow security researchers to examine loaded modules, dump memory regions, search for and replace patterns, and write arbitrary bytes to memory addresses in mobile applications.

## Memory Operations Overview

Objection provides a set of generic memory operations that work across both iOS and Android platforms. These operations leverage the Frida instrumentation toolkit to interact with the memory of the target application via an RPC bridge connecting the Python CLI host and the TypeScript Frida agent.

```mermaid
---
title: "Memory Operations Architecture"
---
flowchart TD
    subgraph "Python CLI Host"
        CLI["CLI Interface"] --> MemoryCommands["Memory Commands\nobjection/commands/memory.py"]
        MemoryCommands --> StateConnection["State Connection"]
    end
    subgraph "Frida Agent"
        StateConnection -->|"RPC"| MemoryRPC["Memory RPC\nagent/src/rpc/memory.ts"]
        MemoryRPC --> FridaMemoryAPI["Frida Memory API\nagent/src/generic/memory.ts"]
    end
    FridaMemoryAPI --> AppMemory["Target Application Memory"]
```
Sources: [objection/commands/memory.py](), [agent/src/generic/memory.ts](), [agent/src/rpc/memory.ts]()

---

## 7.1. Memory Dump and Inspection

Objection allows inspecting process memory by enumerating loaded modules, listing their exports, and dumping memory regions (such as all `rw-` ranges or specific regions starting from a base address). To prevent overwhelming the RPC channel when transferring large buffers, large memory regions are split into manageable chunks using a defined `BLOCK_SIZE` strategy (`40960000` bytes).

For detailed information on `dump_all`, `dump_from_base`, `BLOCK_SIZE` chunking, `list_modules`, `list_exports` with JSON output, and the agent-side `NativePointer`/`Process.enumerateRanges` implementation, see [Memory Dump and Inspection](#7.1).

Sources: [objection/commands/memory.py:107-287](), [agent/src/generic/memory.ts:3-29](), [agent/src/rpc/memory.ts:5-8]()

---

## 7.2. Memory Search and Patch

Beyond passive inspection, objection supports active memory analysis through pattern searching (supporting hex patterns with wildcards, string searches, and offset-only output) as well as memory patching via pattern replacement and direct byte writing. These utilities leverage Frida's `Memory.scanSync` engine on the agent side alongside string-to-hex conversion helpers.

For detailed information on `find_pattern` (`--string`, `--offsets-only`), `replace_pattern`, `write` commands, and the `Memory.scanSync` agent implementation, see [Memory Search and Patch](#7.2).

Sources: [objection/commands/memory.py:290-387](), [agent/src/generic/memory.ts:31-63](), [agent/src/rpc/memory.ts:9-11]()

---

## Function Reference

| Command | Description | Arguments |
|---------|-------------|-----------|
| `memory list modules` | Lists loaded modules | `[--json <file>]` |
| `memory list exports` | Lists exports from a module | `<module_name> [--json <file>]` |
| `memory dump all` | Dumps all writable memory | `<local_destination>` |
| `memory dump from_base` | Dumps memory from an address | `<base_address> <size> <local_destination>` |
| `memory search` | Searches for patterns | `"<pattern>" [--string] [--offsets-only]` |
| `memory replace` | Replaces patterns | `"<search_pattern>" "<replace_value>" [--string-pattern] [--string-replace]` |
| `memory write` | Writes bytes to memory | `"<address>" "<pattern>" [--string]` |

Sources: [objection/commands/memory.py]()

---

# Page: Memory Dump and Inspection

# Memory Dump and Inspection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/src/generic/memory.ts](agent/src/generic/memory.ts)
- [agent/src/rpc/memory.ts](agent/src/rpc/memory.ts)
- [objection/commands/memory.py](objection/commands/memory.py)
- [objection/console/helpfiles/memory.list.exports.txt](objection/console/helpfiles/memory.list.exports.txt)
- [objection/console/helpfiles/memory.list.modules.txt](objection/console/helpfiles/memory.list.modules.txt)
- [tests/commands/test_memory.py](tests/commands/test_memory.py)

</details>



## Purpose and Scope

This page covers memory inspection and dumping capabilities provided by objection. It details the Python CLI command implementations (`dump_all`, `dump_from_base`, `list_modules`, `list_exports`), the memory chunking strategy designed to handle large address spaces efficiently, JSON output serialization options, and the underlying TypeScript Frida agent implementations (`NativePointer`, `Process.enumerateRanges`, `Process.enumerateModules`, and `readByteArray`).

---

## Memory Dump Commands

The Python CLI module `objection/commands/memory.py` coordinates memory dumping operations by interacting with the Frida agent through the RPC state connection layer [objection/commands/memory.py:1-203]().

### `dump_all`

The `dump_all` function targets all readable-writable (`rw-`) memory regions in the attached process [objection/commands/memory.py:107-162](). 

1. **Argument Validation**: Validates that a destination file path is provided [objection/commands/memory.py:117-119](). If the file already exists, it prompts the user for confirmation before appending [objection/commands/memory.py:124-129]().
2. **Range Enumeration**: Calls `api.memory_list_ranges('rw-')` to fetch all memory ranges matching the `rw-` permission mask [objection/commands/memory.py:133-134]().
3. **Chunked Dumping**: Iterates through each retrieved range, divides it using `_get_chunks()`, invokes `api.memory_dump()` for each block, and appends the resulting bytearrays to the local destination file [objection/commands/memory.py:140-160]().

### `dump_from_base`

The `dump_from_base` function dumps a specific chunk of memory starting from a user-provided base address and size [objection/commands/memory.py:164-203]().

1. **Argument Validation**: Requires a base address (hex string), memory size (integer bytes), and a local destination path [objection/commands/memory.py:172-175]().
2. **Single Range Chunking**: Splits the specified region into blocks via `_get_chunks()` and writes the combined buffer to the destination file in binary write (`wb`) mode [objection/commands/memory.py:192-200]().

```mermaid
title "Memory Dump Data Flow Architecture"
graph TD
    CLI["CLI Command: dump_all()"] -->|Calls| StateAPI["state_connection.get_api()"]
    StateAPI -->|RPC Call| ListRanges["memory_list_ranges('rw-')"]
    ListRanges -->|Returns Range Array| ChunkCalc["_get_chunks(addr, size, BLOCK_SIZE)"]
    ChunkCalc -->|Chunk Array| DumpCall["api.memory_dump(chunk[0], chunk[1])"]
    DumpCall -->|RPC Call| AgentRPC["agent/src/rpc/memory.ts"]
    AgentRPC -->|Executes| AgentGeneric["agent/src/generic/memory.ts: dump()"]
    AgentGeneric -->|Frida API| NativePtr["NativePointer.readByteArray()"]
    NativePtr -->|ArrayBuffer| Disk["Local File System Write"]
```

Sources: `[objection/commands/memory.py:107-203](), [agent/src/generic/memory.ts:15-29](), [agent/src/rpc/memory.ts:3-11]()`

---

## Chunking Strategy (`BLOCK_SIZE` and `_get_chunks`)

To prevent memory exhaustion and RPC message-size limits when transferring large buffers between the Frida agent and the Python CLI, objection implements a chunking mechanism.

### `BLOCK_SIZE` Constant
The block size is fixed at `40960000` bytes (approx. 40 MB) [objection/commands/memory.py:12-12]().

### `_get_chunks` Function
The `_get_chunks` function accepts an address, a total size, and a block size, returning a list of `(address, size)` tuples [objection/commands/memory.py:74-99]().

- If `size < block_size`, a single tuple `[(addr, size)]` is returned [objection/commands/memory.py:84-85]().
- Otherwise, it calculates full blocks of `block_size` and a final remainder block (`extra_block`) for any remaining bytes [objection/commands/memory.py:87-98]().

Sources: `[objection/commands/memory.py:12-12](), [objection/commands/memory.py:74-99]()`

---

## Module and Export Enumeration (`list_modules` and `list_exports`)

Memory inspection includes inspecting loaded libraries and their exported symbols. Both `list_modules` and `list_exports` support standard table formatting and optional JSON serialization [objection/commands/memory.py:205-227]().

### `list_modules`
- Calls `api.memory_list_modules()` to fetch all modules loaded in the process [objection/commands/memory.py:220-221]().
- If the `--json <filename>` flag is supplied via `_should_output_json()`, the module list is written directly to the specified JSON file [objection/commands/memory.py:63-71, 223-227](). Otherwise, results are formatted into an interactive terminal table using `tabulate` [objection/commands/memory.py:6]().

### `list_exports`
- Requires a target module name [tests/commands/test_memory.py:119-122]().
- Calls `api.memory_list_exports(module_name)` to retrieve export definitions (functions, variables) [agent/src/generic/memory.ts:7-13]().
- Supports JSON output redirection via `--json` similar to `list_modules` [tests/commands/test_memory.py:151-166]().

```mermaid
title "Module & Export Enumeration Pipeline"
graph TD
    User["User Input: memory list modules / exports"] --> PyCmd["objection/commands/memory.py"]
    PyCmd --> CheckJSON["_should_output_json()"]
    CheckJSON -->|No Flag| Tabulate["Format via tabulate Table"]
    CheckJSON -->|With --json| JsonFile["Write JSON to Local File"]
    PyCmd --> RPC["state_connection.get_api()"]
    RPC --> AgentRPC["agent/src/rpc/memory.ts"]
    AgentRPC --> AgentGeneric["agent/src/generic/memory.ts"]
    AgentGeneric --> FridaProc["Process.enumerateModules() / enumerateExports()"]
```

Sources: `[objection/commands/memory.py:205-227](), [tests/commands/test_memory.py:1-194](), [agent/src/generic/memory.ts:3-13](), [agent/src/rpc/memory.ts:3-8]()`

---

## Agent-Side Memory Implementation

The TypeScript agent handles low-level memory inspection through Frida's JavaScript bindings inside `agent/src/generic/memory.ts` and exposes them via `agent/src/rpc/memory.ts` [agent/src/generic/memory.ts:1-63](), [agent/src/rpc/memory.ts:1-13]().

### Key Functions in `agent/src/generic/memory.ts`

- **`listModules`**: Wraps `Process.enumerateModules()` to return all loaded shared libraries and binaries [agent/src/generic/memory.ts:3-5]().
- **`listExports`**: Finds a module by name and invokes `.enumerateExports()` on it [agent/src/generic/memory.ts:7-13]().
- **`listRanges`**: Wraps `Process.enumerateRanges(protection)` accepting protection flags like `"rw-"` [agent/src/generic/memory.ts:15-17]().
- **`dump`**: Takes an address string and size, instantiates a `NativePointer(address)`, and reads the underlying bytes via `.readByteArray(size)` returning an `ArrayBuffer` [agent/src/generic/memory.ts:19-29]().
- **`search`**: Scans memory ranges using `Memory.scanSync()` for hex or string patterns [agent/src/generic/memory.ts:31-52]().
- **`replace` & `write`**: Modifies memory contents by writing byte arrays via `NativePointer.writeByteArray()` [agent/src/generic/memory.ts:54-63]().

Sources: `[agent/src/generic/memory.ts:1-63](), [agent/src/rpc/memory.ts:1-13]()`

---

# Page: Memory Search and Patch

# Memory Search and Patch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/src/generic/memory.ts](agent/src/generic/memory.ts)
- [agent/src/rpc/memory.ts](agent/src/rpc/memory.ts)
- [objection/commands/memory.py](objection/commands/memory.py)
- [objection/console/helpfiles/memory.search.txt](objection/console/helpfiles/memory.search.txt)
- [tests/commands/test_memory.py](tests/commands/test_memory.py)

</details>



## Purpose and Scope
This section details the memory search and patching mechanisms provided by `objection`. It covers pattern searching (both raw hex and string-converted modes, along with offset-only output controls), pattern replacement, and direct memory writing. The implementation spans the Python CLI argument parsers, the RPC communication layer, and the TypeScript Frida agent (`agent/src/generic/memory.ts`) which relies on native `Memory.scanSync` capabilities.

---

## Memory Pattern Search (`find_pattern`)
The `memory search` command allows users to scan the memory ranges of an injected process for specific byte sequences or strings [objection/console/helpfiles/memory.search.txt:1-20](). Patterns can include exact byte values (e.g., `eb ff aa`) or wildcards (e.g., `eb ff ?? aa`) [objection/console/helpfiles/memory.search.txt:5-8]().

Python-side helpers inspect command-line arguments to determine execution flags:
* `_is_string_input(args)` checks for the `--string` flag, indicating that the provided input should be converted from a raw ASCII/UTF string into its hex byte representation prior to searching [objection/commands/memory.py:15-25](), [objection/console/helpfiles/memory.search.txt:9-11]().
* `_should_only_dump_offsets(args)` checks for `--offsets-only`, which suppresses the inline hexdump logging of matched regions and restricts output strictly to matching memory addresses [objection/commands/memory.py:27-36](), [objection/console/helpfiles/memory.search.txt:13-15]().

Sources: `objection/commands/memory.py`, `objection/console/helpfiles/memory.search.txt`, `tests/commands/test_memory.py`

---

## Agent-Side Scanning (`Memory.scanSync`)
Once the CLI processes the search arguments, it delegates the search request across the RPC bridge to the Frida agent implementation located in `agent/src/generic/memory.ts` [agent/src/rpc/memory.ts:9]().

The agent `search()` function performs the following operations:
1. Enumerates all process memory regions matching read-write protection (`rw-`) via `listRanges("rw-")` [agent/src/generic/memory.ts:32]().
2. Invokes Frida's native `Memory.scanSync(range.base, range.size, pattern)` on each retrieved range [agent/src/generic/memory.ts:34]().
3. Iterates over matches, conditionally rendering an annotated ANSI hexdump (length: 48 bytes) if `onlyOffsets` is set to `false` [agent/src/generic/memory.ts:36-42]().
4. Returns an array of matched address string representations [agent/src/generic/memory.ts:43-51]().

```mermaid
graph TD
    A["find_pattern()"] --> B["state_connection.get_api().memory_search()"]
    B --> C["memory.ts:search()"]
    C --> D["Process.enumerateRanges('rw-')"]
    D --> E["Memory.scanSync(base, size, pattern)"]
    E --> F{"onlyOffsets?"}
    F -- "No" --> G["colors.log(hexdump(...))"]
    F -- "Yes" --> H["Return match.address.toString()"]
    G --> H
```
Sources: `agent/src/generic/memory.ts`, `agent/src/rpc/memory.ts`, `objection/commands/memory.py`

---

## Pattern Replacement and Direct Writing (`replace` & `write`)
Modifying process memory is supported via pattern replacement (`replace`) and direct address manipulation (`write`) [agent/src/generic/memory.ts:54-63]().

* **`replace(pattern, replace)`**: Reuses the agent's `search(pattern, true)` function to gather all offset strings matching the pattern with offset-only constraints [agent/src/generic/memory.ts:54](). For each matching address, it invokes `write(match, replace)` to overwrite memory bytes with the provided replacement byte array [agent/src/generic/memory.ts:55-58]().
* **`write(address, value)`**: Accepts a target address string and an array of numeric byte values (`number[]`), instantiating a `NativePointer` and executing `.writeByteArray(value)` [agent/src/generic/memory.ts:61-63]().

These functions are exposed to the Python host through the RPC exports table defined in `agent/src/rpc/memory.ts` [agent/src/rpc/memory.ts:10-11]().

```mermaid
graph TD
    A["memoryReplace() / memoryWrite()"] --> B["agent/src/rpc/memory.ts"]
    B --> C["agent/src/generic/memory.ts:replace()"]
    C --> D["agent/src/generic/memory.ts:search(pattern, true)"]
    D --> E["NativePointer(match)"]
    E --> F["NativePointer.writeByteArray(value)"]
```
Sources: `agent/src/generic/memory.ts`, `agent/src/rpc/memory.ts`

---

# Page: Heap Exploration

# Heap Exploration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/src/android/heap.ts](agent/src/android/heap.ts)
- [agent/src/android/lib/interfaces.ts](agent/src/android/lib/interfaces.ts)
- [agent/src/generic/custom.ts](agent/src/generic/custom.ts)
- [agent/src/ios/heap.ts](agent/src/ios/heap.ts)
- [objection/commands/android/heap.py](objection/commands/android/heap.py)
- [objection/commands/custom.py](objection/commands/custom.py)
- [objection/commands/ios/heap.py](objection/commands/ios/heap.py)
- [tests/commands/android/test_heap.py](tests/commands/android/test_heap.py)

</details>



## Purpose and Scope

This document provides a high-level overview of objection's heap exploration capabilities, enabling security researchers to examine and manipulate live objects within the memory heap of mobile applications. Heap exploration bridges the gap between static application analysis and runtime object state inspection across both iOS and Android runtimes.

For deep technical details, implementation specifics, and command flags, see the child pages:
- [iOS Heap Operations](#8.1)
- [Android Heap Operations](#8.2)

Sources: [objection/commands/ios/heap.py](), [objection/commands/android/heap.py]()

## Overview

Heap exploration in objection is driven by a client-server RPC pattern where Python CLI modules dispatch commands to the injected TypeScript Frida agent. The agent interacts directly with the respective native runtime bridge (`frida-objc-bridge` or `frida-java-bridge`) to query live heap objects, read properties or fields, list methods, execute invocations, and evaluate inline JavaScript.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        CLIUser["User Request"]
        SearchInst["Instance Search"]
        InspectProp["Property Inspection"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        PyIOSHeap["objection/commands/ios/heap.py"]
        PyAndroidHeap["objection/commands/android/heap.py"]
        TsIOSHeap["agent/src/ios/heap.ts"]
        TsAndroidHeap["agent/src/android/heap.ts"]
    end

    CLIUser --> PyIOSHeap
    CLIUser --> PyAndroidHeap
    PyIOSHeap --> TsIOSHeap
    PyAndroidHeap --> TsAndroidHeap
    SearchInst --> PyIOSHeap
    InspectProp --> PyAndroidHeap
```
*Figure 8.1: Mapping heap exploration commands from natural language user intents to underlying Python and TypeScript code entities.*

Sources: [objection/commands/ios/heap.py:56-213](), [objection/commands/android/heap.py:34-167](), [agent/src/ios/heap.ts:1-96](), [agent/src/android/heap.ts:1-148]()

## Platform-Specific Heap Exploration Overview

Because iOS and Android utilize fundamentally different virtual machines and runtime object models, objection provides distinct platform handlers for heap exploration:

- **iOS Heap Handling**: Operates on Objective-C memory pointers (e.g., `0x600001130660`), instance variables (`ivars`), selector-based method dispatch, and exposes pointers as `ptr` during script evaluation. For details, see [iOS Heap Operations](#8.1).
- **Android Heap Handling**: Operates on Java integer hashcode handles mapping to `frida-java-bridge` object wrappers, Java reflection fields, declared methods, and exposes references as `clazz` during script evaluation. For details, see [Android Heap Operations](#8.2).

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Platform Abstraction Space"]
        IOSBridge["iOS Objective-C Bridge"]
        AndroidBridge["Android Java Bridge"]
    end

    subgraph CodeEntitySpace["Agent Implementation Space"]
        ObjCHeap["agent/src/ios/heap.ts"]
        JavaHeap["agent/src/android/heap.ts"]
        LibObjC["agent/src/ios/lib/libobjc.js"]
        LibJava["agent/src/android/lib/libjava.js"]
    end

    IOSBridge --> ObjCHeap
    AndroidBridge --> JavaHeap
    ObjCHeap --> LibObjC
    JavaHeap --> LibJava
```
*Figure 8.2: Platform-specific runtime bridging separating Objective-C and Java heap interactions within the agent codebase.*

Sources: [agent/src/ios/heap.ts:1-96](), [agent/src/android/heap.ts:1-148](), [agent/src/ios/lib/libobjc.js](), [agent/src/android/lib/libjava.js]()

## Summary

Heap exploration provides runtime visibility into application state without source code access. By leveraging Frida's runtime instrumentation bridges, objection standardizes instance searching, property inspection, method listing, and code execution across mobile platforms. Continue to [iOS Heap Operations](#8.1) or [Android Heap Operations](#8.2) for command syntax and low-level workflows.

Sources: [objection/commands/ios/heap.py](), [objection/commands/android/heap.py]()

---

# Page: iOS Heap Operations

# iOS Heap Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/src/generic/custom.ts](agent/src/generic/custom.ts)
- [agent/src/ios/heap.ts](agent/src/ios/heap.ts)
- [objection/commands/android/heap.py](objection/commands/android/heap.py)
- [objection/commands/custom.py](objection/commands/custom.py)
- [objection/commands/ios/heap.py](objection/commands/ios/heap.py)

</details>



This page details the iOS-specific heap exploration commands available in objection. These commands allow users to interact with live Objective-C objects in an iOS application's memory, inspect their properties, call their methods, and evaluate arbitrary JavaScript in their context.

## Instances

The `ios heap search instances <class_name>` command allows you to enumerate all currently live instances of a specified Objective-C class in the application's heap. This is achieved by leveraging Frida's `ObjC.chooseSync` function.

When you execute this command, the Python CLI calls the agent-side `ios_heap_print_live_instances` RPC export [objection/commands/ios/heap.py:71](). The agent then uses `ObjC.chooseSync` with a `DetailedChooseSpecifier` to find instances of the target class and its subclasses [agent/src/ios/heap.ts:8-20](). The results are then formatted and displayed in a table on the CLI, showing the object's memory handle, kind, class name, superclass, and the number of instance variables (ivars) and methods it has [objection/commands/ios/heap.py:85-94]().

```
# Example usage
ios heap search instances UIViewController
```

**Output Example:**

```
Handle             Kind    Class            Super            iVars    Methods
-----------------  ------  ---------------  ---------------  -------  -------
0x102a00000        Object  UIViewController UIResponder      12       100
0x102a00100        Object  MyCustomVC       UIViewController 5        20
```

### Implementation Details

The core logic for enumerating instances resides in the `enumerateInstances` function within `agent/src/ios/heap.ts` [agent/src/ios/heap.ts:8-20](). This function checks if the provided class name exists in `ObjC.classes` and then calls `ObjC.chooseSync` with `subclasses: true` to ensure all instances, including those of subclasses, are returned. The `getInstances` function then processes these raw instances, extracting relevant information like `className`, `handle`, `ivars`, `kind`, `methods`, and `superClass` into an `IHeapObject` interface [agent/src/ios/heap.ts:22-43]().

```mermaid
graph TD
    A[CLI: `ios heap search instances <class>`] --> B{Python `instances` function};
    B --> C{`state_connection.get_api().ios_heap_print_live_instances(target_class)`};
    C --> D[Agent: `getInstances(clazz)`];
    D --> E{`enumerateInstances(clazz)`};
    E --> F{`ObjC.chooseSync({ class: ObjC.classes[clazz], subclasses: true })`};
    F --> G[Raw ObjC.Object instances];
    G --> H{Process instances into `IHeapObject` format};
    H --> I[Return `IHeapObject[]` to CLI];
    I --> J[CLI: Display results using `tabulate`];

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
```
**Diagram: iOS Heap Instance Enumeration Flow**

Sources:
- [objection/commands/ios/heap.py:56-94]()
- [agent/src/ios/heap.ts:8-43]()

## Instance Variables (ivars)

The `ios heap print ivars <pointer>` command allows you to inspect the instance variables of a specific Objective-C object in memory, identified by its pointer address.

```
# Example usage
ios heap print ivars 0x102a00000
```

The `--to-utf8` flag can be used to attempt converting ivar values to UTF-8 strings, which is useful for inspecting string-like data [objection/commands/ios/heap.py:23-31]().

```
# Example usage with --to-utf8
ios heap print ivars 0x102a00000 --to-utf8
```

The Python CLI calls the `ios_heap_print_ivars` RPC export [objection/commands/ios/heap.py:112](). The agent-side `getIvars` function resolves the pointer to an `ObjC.Object` and then accesses its `$ivars` property [agent/src/ios/heap.ts:52-72](). If `--to-utf8` is specified, the agent attempts to convert the ivar values using the `bytesToUTF8` helper [agent/src/ios/heap.ts:60-65]().

Sources:
- [objection/commands/ios/heap.py:23-31]()
- [objection/commands/ios/heap.py:97-118]()
- [agent/src/ios/heap.ts:52-72]()

## Methods

The `ios heap print methods <pointer>` command lists all methods associated with a specific Objective-C object at a given memory pointer.

```
# Example usage
ios heap print methods 0x102a00000
```

The `--without-arguments` flag can be used to filter the displayed methods, showing only those that do not require arguments [objection/commands/ios/heap.py:12-21]().

```
# Example usage with --without-arguments
ios heap print methods 0x102a00000 --without-arguments
```

The Python CLI calls the `ios_heap_print_methods` RPC export [objection/commands/ios/heap.py:136](). The agent-side `getMethods` function resolves the pointer and returns the object's `$ownMethods` [agent/src/ios/heap.ts:75-78](). The CLI then applies the `--without-arguments` filter if specified [objection/commands/ios/heap.py:139-140]().

Sources:
- [objection/commands/ios/heap.py:12-21]()
- [objection/commands/ios/heap.py:121-149]()
- [agent/src/ios/heap.ts:75-78]()

## Execute Method

The `ios heap execute method <pointer> <method>` command allows you to call a method on a live Objective-C object. Currently, only methods that do not require arguments are supported [objection/commands/ios/heap.py:168-170]().

```
# Example usage
ios heap execute method 0x102a00000 someMethod
```

The `--return-string` flag can be used to attempt converting the method's return value to a string [objection/commands/ios/heap.py:34-42]().

```
# Example usage with --return-string
ios heap execute method 0x102a00000 someMethod --return-string
```

The Python CLI calls the `ios_heap_exec_method` RPC export [objection/commands/ios/heap.py:173](). The agent-side `callInstanceMethod` function resolves the pointer, logs the execution, and then calls the specified method on the `ObjC.Object` instance [agent/src/ios/heap.ts:80-90](). If `--return-string` is set, it attempts to call `toString()` on the result [agent/src/ios/heap.ts:86-87]().

Sources:
- [objection/commands/ios/heap.py:34-42]()
- [objection/commands/ios/heap.py:152-176]()
- [agent/src/ios/heap.ts:80-90]()

## Evaluate JavaScript

The `ios heap execute js <pointer>` command allows you to evaluate arbitrary JavaScript code in the context of a specific Objective-C object. The object's pointer will be available as the `ptr` variable within the JavaScript scope [objection/commands/ios/heap.py:204-206]().

```
# Example usage (interactive)
ios heap execute js 0x102a00000
```

You can also provide inline JavaScript directly using the `--inline` flag [objection/commands/ios/heap.py:45-53]().

```
# Example usage (inline JavaScript)
ios heap execute js 0x102a00000 --inline 'console.log(ptr.$className);'
```

The Python CLI calls the `ios_heap_evaluate_js` RPC export [objection/commands/ios/heap.py:212](). The agent-side `evaluate` function resolves the pointer to an `ObjC.Object` and then uses `eval()` to execute the provided JavaScript string, with `ptr` in scope [agent/src/ios/heap.ts:92-96]().

```mermaid
graph TD
    A[CLI: `ios heap execute js <pointer> [--inline <js>]`] --> B{Python `evaluate` function};
    B -- `--inline` present --> C{Read JS from `args`};
    B -- `--inline` absent --> D{Prompt for multiline JS input};
    C --> E{`state_connection.get_api().ios_heap_evaluate_js(target_pointer, js)`};
    D --> E;
    E --> F[Agent: `evaluate(pointer, js)`];
    F --> G{`resolvePointer(pointer)` -> `ObjC.Object`};
    G --> H{`eval(js)` with `ptr` in scope};
    H --> I[Return result to CLI];
    I --> J[CLI: Display result];

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style G fill:#ace,stroke:#333,stroke-width:2px
    style H fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
```
**Diagram: iOS Heap JavaScript Evaluation Flow**

Sources:
- [objection/commands/ios/heap.py:45-53]()
- [objection/commands/ios/heap.py:179-213]()
- [agent/src/ios/heap.ts:92-96]()
- [agent/src/generic/custom.ts:1-4]()

---

# Page: Android Heap Operations

# Android Heap Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/src/android/heap.ts](agent/src/android/heap.ts)
- [agent/src/android/lib/interfaces.ts](agent/src/android/lib/interfaces.ts)
- [agent/src/generic/custom.ts](agent/src/generic/custom.ts)
- [agent/src/ios/heap.ts](agent/src/ios/heap.ts)
- [objection/commands/android/heap.py](objection/commands/android/heap.py)
- [objection/commands/custom.py](objection/commands/custom.py)
- [objection/commands/ios/heap.py](objection/commands/ios/heap.py)
- [tests/commands/android/test_heap.py](tests/commands/android/test_heap.py)

</details>



This page details the Android-specific heap exploration and manipulation capabilities within objection. It covers commands for listing live instances of Java classes, inspecting their methods and fields, executing methods on these instances, and evaluating arbitrary JavaScript code within the context of a specific heap object. These operations leverage the `frida-java-bridge` for interacting with the Android Java Virtual Machine (JVM) heap.

## Android Heap Interaction Overview

The interaction between the objection CLI and the Frida agent for Android heap operations follows a consistent pattern:

1.  **CLI Command Invocation**: A user issues a command like `android heap search instances <class_name>` from the objection CLI.
2.  **Python RPC Call**: The Python CLI, specifically the functions in `objection/commands/android/heap.py`(), translates this command into a Remote Procedure Call (RPC) to the Frida agent. The `state_connection.get_api()` [objection/commands/android/heap.py:48]() method retrieves the RPC API exposed by the agent.
3.  **Agent-Side Execution**: The Frida agent, implemented in TypeScript (primarily `agent/src/android/heap.ts`()), receives the RPC call. It uses Frida's `Java` API (part of `frida-java-bridge`) to interact with the Android application's JVM.
4.  **Result Transmission**: The agent performs the requested heap operation, processes the results, and sends them back to the Python CLI via RPC.
5.  **CLI Output**: The Python CLI receives the results and formats them for display to the user, often using `tabulate` for tabular output or `pprint` for structured data.

### Android Heap Operations Data Flow

```mermaid
graph TD
    subgraph "Objection CLI (Python)"
        A[User Command: `android heap ...`] --> B{Command Handler: `objection/commands/android/heap.py`}
        B -- "RPC Call" --> C[state_connection.get_api()]
        C -- "Invokes Agent RPC Export" --> D{Agent RPC Exports}
    end

    subgraph "Frida Agent (TypeScript)"
        D -- "Calls `android/heap.ts` functions" --> E[Heap Operations: `agent/src/android/heap.ts`]
        E -- "Uses `frida-java-bridge`" --> F[Java API: `Java.choose`, `instance.class.getDeclaredMethods`, etc.]
        F -- "Interacts with" --> G["Android JVM Heap"]
        G -- "Returns Data" --> F
        F -- "Returns Data" --> E
        E -- "Returns Data via RPC" --> D
    end

    D -- "RPC Response" --> C
    C -- "Returns Data" --> B
    B -- "Formats & Displays" --> H[CLI Output]
```
Sources:
- `objection/commands/android/heap.py`()
- `agent/src/android/heap.ts`()
- `agent/src/android/lib/interfaces.ts`()

## `instances`

The `instances` command allows users to search for and list live instances of a specified Java class on the Android application's heap.

### Usage

```bash
android heap search instances <class_name>
```

Example: `android heap search instances com.example.MyClass`

### Implementation Details

The Python CLI function `objection.commands.android.heap.instances()` [objection/commands/android/heap.py:35-60]() handles the command. It takes the target class name as an argument and calls the agent's `android_heap_get_live_class_instances` RPC export.

On the agent side, `agent/src/android/heap.ts` provides the `getInstances()` [agent/src/android/heap.ts:46-74]() function. This function uses `Java.choose(clazz, { onComplete, onMatch })` [agent/src/android/heap.ts:54-64]() to enumerate all live instances of the specified `clazz`. For each instance found, it stores the `instance` itself and its `hashCode()` [agent/src/android/heap.ts:61]() in a global `handles` dictionary [agent/src/android/heap.ts:12](). This `handles` dictionary acts as a cache, mapping class names to a list of `IHeapObject` [agent/src/android/lib/interfaces.ts:31]() entries, each containing the `instance` (a `JavaTypes.Wrapper` [agent/src/android/lib/interfaces.ts:33]()) and its `hashcode` [agent/src/android/lib/interfaces.ts:32]().

The results returned to the CLI are an array of `IHeapNormalised` [agent/src/android/lib/interfaces.ts:36]() objects, which include the `hashcode`, `classname`, and `tostring` representation of each instance. The CLI then displays these in a tabular format.

### `IHeapObject` and `IHeapNormalised` Structure

The `agent/src/android/lib/interfaces.ts` file defines the data structures used for heap objects:

```typescript
export interface IHeapObject {
  hashcode: number;
  instance: JavaTypes.Wrapper;
}

export interface IHeapNormalised {
  hashcode: number;
  classname: string;
  tostring: string;
}
```
Sources:
- `objection/commands/android/heap.py:35-60`()
- `agent/src/android/heap.ts:46-74`()
- `agent/src/android/heap.ts:12`()
- `agent/src/android/lib/interfaces.ts:31-40`()

## `methods`

The `methods` command lists all declared methods for a specific Java object instance identified by its hashcode.

### Usage

```bash
android heap print methods <hashcode> [--without-arguments]
```

Example: `android heap print methods 24688232`

### Implementation Details

The `objection.commands.android.heap.methods()` [objection/commands/android/heap.py:63-89]() function in the CLI takes a `hashcode` and an optional `--without-arguments` flag. It calls the agent's `android_heap_print_methods` RPC export.

The agent's `methods()` [agent/src/android/heap.ts:77-87]() function first resolves the `hashcode` to a `JavaTypes.Wrapper` instance using `getInstance()` [agent/src/android/heap.ts:16-44](). If the instance is found, it retrieves all declared methods using `clazz.class.getDeclaredMethods()` [agent/src/android/heap.ts:84]() and maps them to their generic string representations. The `--without-arguments` flag filters methods that do not contain `()` in their string representation [objection/commands/android/heap.py:83]().

### `getInstance` Helper

The `getInstance()` [agent/src/android/heap.ts:16-44]() helper function is crucial. It iterates through the `handles` cache [agent/src/android/heap.ts:21]() to find the `IHeapObject` corresponding to the provided `hashcode`. If found, it returns the `JavaTypes.Wrapper` instance. If multiple matches are found, it logs a warning, indicating a potential bug. If no match is found, it suggests searching for class instances first.

```mermaid
graph TD
    subgraph "objection CLI"
        A[User: `android heap print methods <hashcode>`] --> B{`objection.commands.android.heap.methods()`}
        B -- "Calls RPC: `android_heap_print_methods(<hashcode>)`" --> C[Frida Agent]
    end

    subgraph "Frida Agent (`agent/src/android/heap.ts`)"
        C --> D{`methods(handle)`}
        D -- "Calls `getInstance(handle)`" --> E[Retrieve `JavaTypes.Wrapper` from `handles` cache]
        E -- "Instance Found" --> F[Get declared methods: `clazz.class.getDeclaredMethods()`]
        F -- "Map to generic strings" --> G[List of method signatures]
        G -- "Filter (if `--without-arguments`)" --> H[Filtered method list]
        H -- "Returns to CLI" --> C
    end
```
Sources:
- `objection/commands/android/heap.py:63-89`()
- `agent/src/android/heap.ts:77-87`()
- `agent/src/android/heap.ts:16-44`()

## `execute`

The `execute` command allows invoking a method on a specific Java object instance identified by its hashcode. Currently, it only supports methods that do not require arguments.

### Usage

```bash
android heap execute method <hashcode> <method_name> [--return-string]
```

Example: `android heap execute method 24688232 getSomeValue --return-string`

### Implementation Details

The `objection.commands.android.heap.execute()` [objection/commands/android/heap.py:92-117]() function handles this command. It takes the `hashcode`, `method_name`, and an optional `--return-string` flag. It then calls the agent's `android_heap_execute_handle_method` RPC export. A check is performed to ensure the method does not contain arguments (indicated by a colon `:`) [objection/commands/android/heap.py:167]().

The agent's `execute()` [agent/src/android/heap.ts:90-106]() function resolves the `hashcode` to an instance using `getInstance()` [agent/src/android/heap.ts:92](). If successful, it directly calls the method on the `clazz` instance using `clazz[method]()` [agent/src/android/heap.ts:99](). If `--return-string` is specified, the return value is converted to a string using `toString()` [agent/src/android/heap.ts:102]().

Sources:
- `objection/commands/android/heap.py:92-117`()
- `agent/src/android/heap.ts:90-106`()

## `fields`

The `fields` command lists all declared fields (instance variables) and their values for a specific Java object instance identified by its hashcode.

### Usage

```bash
android heap print fields <hashcode>
```

Example: `android heap print fields 24688232`

### Implementation Details

The `objection.commands.android.heap.fields()` [objection/commands/android/heap.py:120-140]() function in the CLI calls the agent's `android_heap_print_fields` RPC export with the target `hashcode`.

The agent's `fields()` [agent/src/android/heap.ts:109-134]() function first resolves the `hashcode` to an instance using `getInstance()` [agent/src/android/heap.ts:111](). It then retrieves all declared fields using `clazz.class.getDeclaredFields()` [agent/src/android/heap.ts:117](). For each field, it gets the field's name, makes it accessible using `fieldInstance.setAccessible(true)` [agent/src/android/heap.ts:120](), and retrieves its value using `fieldInstance.get(clazz)` [agent/src/android/heap.ts:122](). The value is then converted to a string if possible. The results are returned as an array of `IJavaField` [agent/src/android/lib/interfaces.ts:42]() objects, each containing the `name` and `value` of the field.

### `IJavaField` Structure

```typescript
export interface IJavaField {
  name: string;
  value: string;
}
```
Sources:
- `objection/commands/android/heap.py:120-140`()
- `agent/src/android/heap.ts:109-134`()
- `agent/src/android/lib/interfaces.ts:42-45`()

## `evaluate`

The `evaluate` command allows executing arbitrary JavaScript code within the context of a specific Java object instance on the heap. The target instance is made available as the `clazz` variable in the JavaScript scope.

### Usage

```bash
android heap execute js <hashcode>
```

Example: `android heap execute js 24688232`

### Implementation Details

The `objection.commands.android.heap.evaluate()` [objection/commands/android/heap.py:143-167]() function prompts the user for multiline JavaScript input using `prompt_toolkit` [objection/commands/android/heap.py:157-162](). The captured JavaScript is then sent to the agent via the `android_heap_evaluate_handle_method` RPC export.

The agent's `evaluate()` [agent/src/android/heap.ts:137-148]() function resolves the `hashcode` to an instance using `getInstance()` [agent/src/android/heap.ts:139](). If successful, it makes the resolved instance available as the `clazz` variable and then executes the provided JavaScript using `eval(js)` [agent/src/android/heap.ts:146](). This allows for dynamic interaction with the Java object using Frida's `Java` API directly from JavaScript.

This command is similar to the generic `evaluate` command in `objection/commands/custom.py`() and `agent/src/generic/custom.ts`(), but it specifically scopes the evaluation to a Java heap object.

Sources:
- `objection/commands/android/heap.py:143-167`()
- `agent/src/android/heap.ts:137-148`()
- `objection/commands/custom.py`()
- `agent/src/generic/custom.ts`()

---

# Page: Environment Information

# Environment Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/src/generic/environment.ts](agent/src/generic/environment.ts)
- [agent/src/lib/interfaces.ts](agent/src/lib/interfaces.ts)
- [objection/commands/device.py](objection/commands/device.py)
- [objection/commands/frida_commands.py](objection/commands/frida_commands.py)
- [objection/commands/jobs.py](objection/commands/jobs.py)
- [objection/state/device.py](objection/state/device.py)
- [objection/utils/helpers.py](objection/utils/helpers.py)
- [tests/commands/test_frida_commands.py](tests/commands/test_frida_commands.py)

</details>



## Purpose and Scope

This document describes the Environment Information system in objection, which allows security researchers to retrieve important information about the mobile device environment. This includes operating system details, application directories, and other platform-specific information that is valuable for understanding the execution context of a mobile application. The Environment Information system provides essential paths and system details that serve as a foundation for many other operations in objection.

## System Overview

The Environment Information system is implemented in objection's device command module and provides platform-specific information for both iOS and Android environments.

```mermaid
graph TD
    User["User"] -->|"executes 'env' command"| CLI["CLI"]
    CLI -->|"processes command"| GetEnv["get_environment()"]
    GetEnv -->|"if iOS"| GetIOSEnv["_get_ios_environment()"]
    GetEnv -->|"if Android"| GetAndroidEnv["_get_android_environment()"]
    GetIOSEnv -->|"calls"| APIiOS["env_ios_paths() API"]
    GetAndroidEnv -->|"calls"| APIAndroid["env_android_paths() API"]
    APIiOS -->|"returns paths dictionary"| Format1["Format with tabulate()"]
    APIAndroid -->|"returns paths dictionary"| Format2["Format with tabulate()"]
    Format1 -->|"display table"| User
    Format2 -->|"display table"| User
```

**Diagram: Command Flow for Environment Information Retrieval**

Sources: [objection/commands/device.py:8-24]()

## Implementation Details

The Environment Information system consists of three main functions:

| Function | Purpose |
|----------|---------|
| `get_environment()` | Main entry point that determines platform and calls appropriate function |
| `_get_ios_environment()` | Retrieves and displays iOS-specific path information |
| `_get_android_environment()` | Retrieves and displays Android-specific path information |

```mermaid
graph TD
    subgraph "Device Module"
        GetEnvFunc["get_environment()"]
        GetIOSEnvFunc["_get_ios_environment()"]
        GetAndroidEnvFunc["_get_android_environment()"]
    end
    
    GetEnvFunc -->|"checks"| DeviceState["device_state.platform"]
    DeviceState -->|"if iOS"| GetIOSEnvFunc
    DeviceState -->|"if Android"| GetAndroidEnvFunc
    
    GetIOSEnvFunc -->|"calls"| StateConn1["state_connection.get_api()"]
    GetAndroidEnvFunc -->|"calls"| StateConn2["state_connection.get_api()"]
    
    StateConn1 -->|"invokes"| EnvIOSPaths["env_ios_paths()"]
    StateConn2 -->|"invokes"| EnvAndroidPaths["env_android_paths()"]
    
    EnvIOSPaths -->|"returns"| IOSPaths["iOS Paths Dictionary"]
    EnvAndroidPaths -->|"returns"| AndroidPaths["Android Paths Dictionary"]
    
    IOSPaths -->|"formatted with"| Tabulate1["tabulate()"]
    AndroidPaths -->|"formatted with"| Tabulate2["tabulate()"]
```

**Diagram: Code Entity Relationships in Environment Information System**

Sources:
- [objection/commands/device.py:8-24]()
- [objection/commands/device.py:26-40]()
- [objection/commands/device.py:43-53]()

## Platform-Specific Information

### iOS Environment Information

The iOS implementation retrieves vital path information for iOS applications, including:

```mermaid
graph LR
    iOSEnv["iOS Environment Information"] -->|"includes"| Paths["Application Paths"]
    Paths --> DocDir["DocumentDirectory"]
    Paths --> LibDir["LibraryDirectory"]
    Paths --> BundleDir["BundlePath"]
    Paths --> CacheDir["CachesDirectory"]
```

**Diagram: iOS Environment Information Structure**

Sources: [objection/commands/device.py:26-40](), [agent/src/lib/interfaces.ts:32-37]()

#### iOS Path Information Details

| Path Name | Description | Typical Usage |
|-----------|-------------|---------------|
| `DocumentDirectory` | Where app can store user-generated content | User data, configuration files |
| `LibraryDirectory` | App's library and preference files | App settings, databases |
| `BundlePath` | Main application bundle containing the app binary | App resources, UI assets |
| `CachesDirectory` | Temporary cache storage | Non-critical cached data |

### Android Environment Information

The Android implementation retrieves important path information specific to Android applications:

```mermaid
graph LR
    AndroidEnv["Android Environment Information"] -->|"includes"| Paths["Application Paths"]
    Paths --> FilesDir["filesDirectory"]
    Paths --> CacheDir["cacheDirectory"]
    Paths --> ExtCacheDir["externalCacheDirectory"]
    Paths --> ObbDir["obbDir"]
    Paths --> CodeCacheDir["codeCacheDirectory"]
    Paths --> PackageCodePath["packageCodePath"]
```

**Diagram: Android Environment Information Structure**

Sources: [objection/commands/device.py:43-53](), [agent/src/generic/environment.ts:117-124]()

#### Android Path Information Details

| Path Name | Description | Typical Usage |
|-----------|-------------|---------------|
| `filesDirectory` | Internal files directory | App-specific files |
| `cacheDirectory` | App cache storage | Cached resources |
| `externalCacheDirectory` | Accessible external cache storage | Cached data on external storage |
| `obbDir` | Opaque Binary Blob directory | Expansion files for large apps |
| `codeCacheDirectory` | Directory for optimized code | Optimized DEX files |
| `packageCodePath` | Path to the application's code | Location of the APK/base.apk |

## Usage Examples

### Basic Usage

To retrieve environment information for the currently connected application, use the following command in the objection REPL:

```
env
```

This command will automatically detect the platform and display the relevant path information.

### Example Output - iOS

When running on an iOS device, you might see output similar to:

```
Name                     Path
-----------------------  -----------------------------------------------------
BundlePath               /var/containers/Bundle/Application/UUID/AppName.app
CachesDirectory          /var/mobile/Containers/Data/Application/UUID/Library/Caches
DocumentDirectory        /var/mobile/Containers/Data/Application/UUID/Documents
LibraryDirectory         /var/mobile/Containers/Data/Application/UUID/Library
```

### Example Output - Android

When running on an Android device, you might see output similar to:

```
Name                     Path
-----------------------  -----------------------------------------------------
cacheDirectory           /data/user/0/com.example.app/cache
codeCacheDirectory       /data/user/0/com.example.app/code_cache
externalCacheDirectory   /storage/emulated/0/Android/data/com.example.app/cache
filesDirectory           /data/user/0/com.example.app/files
obbDir                   /storage/emulated/0/Android/obb/com.example.app
packageCodePath          /data/app/com.example.app-1/base.apk
```

## Common Use Cases

Environment information is particularly useful for:

1.  **Locating configuration files**: Identify where an application stores its configuration files for inspection or modification.
2.  **Finding sensitive data**: Locate potential storage locations for credentials, tokens, and other sensitive information.
3.  **Navigating file system**: Use accurate paths when performing file system operations within the application sandbox.
4.  **Understanding application sandbox**: Gain insight into the application's sandbox boundaries and structure.
5.  **Preparing for file system manipulation**: Obtain correct paths for use with objection's file system commands.

## Integration with Other Objection Features

The Environment Information system integrates with other objection features:

-   **File System Operations**: Use paths obtained from environment information to navigate and manipulate files. See [File System Operations](#6).
-   **Memory Operations**: Environment information can help identify binary locations for memory analysis. See [Memory Operations](#7).
-   **Binary Analysis**: On iOS, the bundle path helps locate the application binary for further analysis. See [iOS Data Storage and Binary Info](#5.6).

By providing a map of the application's file system context, the Environment Information system serves as a foundation for many security analysis tasks in objection.

## Child Pages

For more detailed information on specific aspects of environment information, refer to the following child pages:

-   [Frida and Device Environment](#9.1) — Details the `frida_environment` command, `ping` command, `DeviceState` platform/version tracking, `environment.ts` agent queries (`runtime()`, `frida()`, `iosPackage()`, `androidPackage()`, `iosPaths()`, `androidPaths()`), and the `IFridaInfo`/`IIosPackage`/`IAndroidPackage` interfaces.
-   [SQLite Database Inspection](#9.2) — Explains the `sqlite connect` command: remote database download (with WAL/SHM/journal files), header validation, local inspection via `litecli`, and `--sync` re-upload capability.

Sources:
- [objection/commands/device.py:8-24]()
- [objection/commands/device.py:26-40]()
- [objection/commands/device.py:43-53]()
- [agent/src/lib/interfaces.ts:32-37]()
- [agent/src/generic/environment.ts:117-124]()

---

# Page: Frida and Device Environment

# Frida and Device Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/src/generic/environment.ts](agent/src/generic/environment.ts)
- [agent/src/lib/interfaces.ts](agent/src/lib/interfaces.ts)
- [objection/commands/device.py](objection/commands/device.py)
- [objection/commands/frida_commands.py](objection/commands/frida_commands.py)
- [objection/commands/jobs.py](objection/commands/jobs.py)
- [objection/state/device.py](objection/state/device.py)
- [objection/utils/helpers.py](objection/utils/helpers.py)
- [tests/commands/test_frida_commands.py](tests/commands/test_frida_commands.py)

</details>



This page details how objection interacts with the Frida environment and the target mobile device to gather information. It covers the `frida_environment` and `ping` commands, how `DeviceState` tracks platform and version, and the agent-side queries in `environment.ts` for runtime, Frida, package, and path information. It also outlines the `IFridaInfo`, `IIosPackage`, and `IAndroidPackage` interfaces used for data exchange.

## Frida Environment Diagnostics

The `frida_environment` command provides detailed information about the Frida environment running on the target device. This includes the Frida version, process architecture, platform, debugger attachment status, script runtime, and Frida heap size.

The command is implemented by the `frida_environment` function [objection/commands/frida_commands.py:22-40]() which calls the agent's `env_frida()` RPC export [objection/commands/frida_commands.py:31](). The results are then formatted and displayed using `tabulate` [objection/commands/frida_commands.py:32-39](). The heap size is pretty-printed using the `sizeof_fmt` helper function [objection/commands/frida_commands.py:38]().

### `frida_environment` Command Flow

```mermaid
graph TD
    A[CLI: frida_environment command] --> B{objection/commands/frida_commands.py::frida_environment};
    B --> C{state_connection.get_api().env_frida()};
    C --> D[Agent: generic/environment.ts::frida()];
    D --> E{Frida API calls: Process.arch, Process.isDebuggerAttached(), Frida.heapSize, Process.platform, Script.runtime, Frida.version};
    E --> F[Return IFridaInfo object];
    F --> G{objection/commands/frida_commands.py::frida_environment receives IFridaInfo};
    G --> H{objection/utils/helpers.py::sizeof_fmt for heap size};
    H --> I[Display formatted output using tabulate];
```
Sources:
- [objection/commands/frida_commands.py:22-40]()
- [objection/commands/frida_commands.py:31]()
- [objection/commands/frida_commands.py:32-39]()
- [objection/commands/frida_commands.py:38]()
- [objection/utils/helpers.py:48-56]()
- [agent/src/generic/environment.ts:43-51]()
- [agent/src/lib/interfaces.ts:1-8]()

### `IFridaInfo` Interface

The `IFridaInfo` interface [agent/src/lib/interfaces.ts:1-8]() defines the structure of the data returned by the agent's `env_frida()` RPC export.

| Field        | Type    | Description                               |
| :----------- | :------ | :---------------------------------------- |
| `arch`       | `string`| The architecture of the current process.  |
| `debugger`   | `boolean`| Indicates if a debugger is attached.      |
| `heap`       | `number`| The current heap size of the Frida script.|
| `platform`   | `string`| The operating system platform.            |
| `runtime`    | `string`| The JavaScript runtime used by the script.|
| `version`    | `string`| The version of Frida.                     |

Sources:
- [agent/src/lib/interfaces.ts:1-8]()

## Agent Ping

The `ping` command [objection/commands/frida_commands.py:42-55]() is a simple way to check if the Frida agent is responsive. It calls the agent's `ping()` RPC export [objection/commands/frida_commands.py:51]() and reports whether the agent responded successfully.

Sources:
- [objection/commands/frida_commands.py:42-55]()
- [objection/commands/frida_commands.py:51]()

## Device State Tracking

The `DeviceState` class [objection/state/device.py:20-48]() is a singleton that maintains information about the connected mobile device, specifically its platform (`Android` or `Ios`) and operating system version. This information is crucial for objection to adapt its behavior and commands to the target environment.

The `device_state` instance [objection/state/device.py:50]() is used globally. The `set_platform` [objection/state/device.py:36-44]() and `set_version` [objection/state/device.py:26-34]() methods are used to update this state.

The `warn_about_older_operating_systems` function [objection/utils/helpers.py:149-182]() uses the `device_state` to issue warnings if the connected device is running an older, potentially unsupported, operating system version (e.g., Android < 5 or iOS < 9).

Sources:
- [objection/state/device.py:20-48]()
- [objection/state/device.py:50]()
- [objection/state/device.py:36-44]()
- [objection/state/device.py:26-34]()
- [objection/utils/helpers.py:149-182]()

## Agent Environment Queries

The agent-side `environment.ts` module [agent/src/generic/environment.ts]() provides several functions to query detailed information about the device and application environment. These functions are exposed as RPC exports and called by the Python CLI.

### `runtime()`

The `runtime()` function [agent/src/generic/environment.ts:36-41]() determines the device type (iOS or Android) based on the availability of `ObjC` or `Java` APIs.

Sources:
- [agent/src/generic/environment.ts:36-41]()

### `frida()`

The `frida()` function [agent/src/generic/environment.ts:43-51]() gathers information about the Frida environment, populating an `IFridaInfo` object. This is the agent-side implementation for the `frida_environment` command.

Sources:
- [agent/src/generic/environment.ts:43-51]()

### `iosPackage()`

The `iosPackage()` function [agent/src/generic/environment.ts:53-74]() retrieves details about the iOS application and device, such as application name, device name, model, and system version. It uses `ObjC.classes.UIDevice` and `getNSMainBundle()` to access this information.

### `IIosPackage` Interface

The `IIosPackage` interface [agent/src/lib/interfaces.ts:10-17]() defines the structure for iOS package information.

| Field               | Type    | Description                               |
| :------------------ | :------ | :---------------------------------------- |
| `applicationName`   | `string`| The bundle identifier of the application. |
| `deviceName`        | `string`| The name of the iOS device.               |
| `identifierForVendor`| `string`| A unique identifier for the vendor.       |
| `model`             | `string`| The device model (e.g., "iPhone").        |
| `systemName`        | `string`| The operating system name (e.g., "iOS").  |
| `systemVersion`     | `string`| The operating system version.             |

Sources:
- [agent/src/generic/environment.ts:53-74]()
- [agent/src/lib/interfaces.ts:10-17]()

### `androidPackage()`

The `androidPackage()` function [agent/src/generic/environment.ts:88-107]() retrieves details about the Android application and device, including application name, board, brand, device, host, ID, model, product, user, and Android version. It uses `Java.use("android.os.Build")` and `getApplicationContext()` to gather this data.

### `IAndroidPackage` Interface

The `IAndroidPackage` interface [agent/src/lib/interfaces.ts:19-30]() defines the structure for Android package information.

| Field               | Type    | Description                               |
| :------------------ | :------ | :---------------------------------------- |
| `application_name`  | `string`| The package name of the application.      |
| `board`             | `string`| The name of the underlying board.         |
| `brand`             | `string`| The brand (e.g., "google", "samsung").    |
| `device`            | `string`| The device name.                          |
| `host`              | `string`| The host build ID.                        |
| `id`                | `string`| The build ID.                             |
| `model`             | `string`| The device model.                         |
| `product`           | `string`| The product name.                         |
| `user`              | `string`| The user build ID.                        |
| `version`           | `string`| The Android version.                      |

Sources:
- [agent/src/generic/environment.ts:88-107]()
- [agent/src/lib/interfaces.ts:19-30]()

### `iosPaths()`

The `iosPaths()` function [agent/src/generic/environment.ts:77-85]() provides common iOS application directory paths, such as the Bundle Path, Caches Directory, Document Directory, and Library Directory. It uses `getNSMainBundle()` and `getPathForNSLocation()` to resolve these paths. The `_get_ios_environment` function [objection/commands/device.py:26-41]() in the Python CLI calls this RPC export and displays the results.

### `IIosBundlePaths` Interface

The `IIosBundlePaths` interface [agent/src/lib/interfaces.ts:32-37]() defines the structure for iOS bundle paths.

| Field               | Type    | Description                               |
| :------------------ | :------ | :---------------------------------------- |
| `BundlePath`        | `string`| The path to the application's bundle.     |
| `CachesDirectory`   | `string`| The path to the application's caches directory.|
| `DocumentDirectory` | `string`| The path to the application's documents directory.|
| `LibraryDirectory`  | `string`| The path to the application's library directory.|

Sources:
- [agent/src/generic/environment.ts:77-85]()
- [agent/src/lib/interfaces.ts:32-37]()
- [objection/commands/device.py:26-41]()

### `androidPaths()`

The `androidPaths()` function [agent/src/generic/environment.ts:109-126]() provides common Android application directory paths, including cache, code cache, external cache, files, OBB, and package code paths. It uses `getApplicationContext()` to retrieve these paths. The `_get_android_environment` function [objection/commands/device.py:43-53]() in the Python CLI calls this RPC export and displays the results.

Sources:
- [agent/src/generic/environment.ts:109-126]()
- [objection/commands/device.py:43-53]()

### Environment Information Retrieval Flow

```mermaid
graph TD
    A[CLI: environment command] --> B{objection/commands/device.py::get_environment};
    B -- "device_state.platform == Ios" --> C{objection/commands/device.py::_get_ios_environment};
    C --> D{state_connection.get_api().env_ios_paths()};
    D --> E[Agent: generic/environment.ts::iosPaths()];
    E --> F{ObjC API calls: getNSMainBundle(), getPathForNSLocation()};
    F --> G[Return IIosBundlePaths object];
    G --> H{objection/commands/device.py::_get_ios_environment receives IIosBundlePaths};
    H --> I[Display formatted output using tabulate];

    B -- "device_state.platform == Android" --> J{objection/commands/device.py::_get_android_environment};
    J --> K{state_connection.get_api().env_android_paths()};
    K --> L[Agent: generic/environment.ts::androidPaths()];
    L --> M{Java API calls: getApplicationContext().getCacheDir(), etc.};
    M --> N[Return object with Android paths];
    N --> O{objection/commands/device.py::_get_android_environment receives Android paths};
    O --> P[Display formatted output using tabulate];
```
Sources:
- [objection/commands/device.py:8-24]()
- [objection/commands/device.py:26-41]()
- [objection/commands/device.py:43-53]()
- [agent/src/generic/environment.ts:77-85]()
- [agent/src/generic/environment.ts:109-126]()

---

# Page: SQLite Database Inspection

# SQLite Database Inspection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [objection/commands/sqlite.py](objection/commands/sqlite.py)
- [objection/console/completer.py](objection/console/completer.py)
- [objection/console/helpfiles/android.hooking.watch.txt](objection/console/helpfiles/android.hooking.watch.txt)
- [objection/console/helpfiles/ios.hooking.watch.txt](objection/console/helpfiles/ios.hooking.watch.txt)
- [objection/console/helpfiles/ios.keychain.dump.txt](objection/console/helpfiles/ios.keychain.dump.txt)
- [objection/console/helpfiles/sqlite.connect.txt](objection/console/helpfiles/sqlite.connect.txt)
- [objection/console/repl.py](objection/console/repl.py)

</details>



This page details the `sqlite connect` command within objection, which facilitates the inspection of remote SQLite databases. It covers the process of downloading the database file, including associated WAL (Write-Ahead Log), SHM (Shared Memory), and journal files, validating its header, and enabling local interactive inspection using `litecli`. Additionally, it explains the `--sync` flag for re-uploading changes back to the remote device.

## Connecting to a Remote SQLite Database

The `sqlite connect` command allows users to establish a connection to a SQLite database located on the remote mobile device. This involves several steps: downloading the database and its auxiliary files, validating the database header, and launching an interactive `litecli` session for local inspection.

### Command Usage

The basic usage of the command is `sqlite connect <remote_file>`. An optional `--sync` flag can be appended to re-upload any changes made during the `litecli` session back to the remote device.

```
sqlite connect <remote sqlite database location> [--sync]
```
Sources: [objection/console/helpfiles/sqlite.connect.txt:3-4]()

### Database Download and Auxiliary Files

When `sqlite connect` is invoked, objection first downloads the specified remote SQLite database file to a temporary location on the local machine.
Sources: [objection/commands/sqlite.py:68-80]()

```python
    db_location = args[0]
    _, local_path = tempfile.mkstemp('.sqlite')
    use_shm = False  # does Shared Memory temp file exist ?
    use_wal = False  # does Write-Ahead-Log temp file exist ?
    use_jnl = False  # does Journal temp file exist ?
    write_back_tmp_sqlite = False  # if enabled temporary DB files are re-uploaded, this has not been testes

    # update the full remote path for future syncs
    full_remote_file = db_location \
        if is_unix_absolute_path(db_location) else os.path.join(pwd(), db_location)

    click.secho('Caching local copy of database file...', fg='green')
    download([db_location, local_path])
```
Sources: [objection/commands/sqlite.py:68-81]()

In addition to the main database file, SQLite often uses auxiliary files for performance and durability:
*   **Write-Ahead Log (WAL) file**: Stores changes before they are written to the main database file.
*   **Shared Memory (SHM) file**: Used for managing shared memory between processes accessing the database.
*   **Journal file**: An older mechanism for ensuring atomicity and durability.

objection automatically checks for and downloads these associated files (`-shm`, `-wal`, `-journal`) if they exist alongside the main database file on the remote device.
Sources: [objection/commands/sqlite.py:81-92]()

```python
    if path_exists(full_remote_file + '-shm'):
        click.secho('... caching local copy of database "shm" file...', fg='green')
        download([db_location + '-shm', local_path + '-shm'])
        use_shm = True
    if path_exists(full_remote_file + '-wal'):
        click.secho('... caching local copy of database "wal" file...', fg='green')
        download([db_location + '-wal', local_path + '-wal'])
        use_wal = True
    if path_exists(full_remote_file + '-journal'):
        click.secho('... caching local copy of database "journal" file...', fg='green')
        download([db_location + '-journal', local_path + '-journal'])
        use_jnl = True
```
Sources: [objection/commands/sqlite.py:81-92]()

### Header Validation

After downloading, the tool performs a basic validation of the downloaded file to ensure it is indeed a SQLite3 database. This is done by reading the first 16 bytes of the file and comparing them against the known SQLite3 header signature (`53514c69746520666f726d6174203300`). If the header does not match, an error is displayed, and the temporary file is removed.
Sources: [objection/commands/sqlite.py:94-103]()

```python
    click.secho('Validating SQLite database format', dim=True)
    with open(local_path, 'rb') as f:
        header = f.read(16)
        header = binascii.hexlify(header)

    if header != b'53514c69746520666f726d6174203300':
        click.secho('File does not appear to be a SQLite3 db. Try downloading and manually inspecting this one.',
                    fg='red')
        cleanup(local_path)
        return
```
Sources: [objection/commands/sqlite.py:94-103]()

### Local Inspection with `litecli`

Upon successful validation, objection launches an interactive `litecli` session, allowing the user to query and manipulate the downloaded database locally. The `litecli` configuration is monkey-patched to make it "less chatty" and disable the pager for a smoother experience within the objection REPL.
Sources: [objection/commands/sqlite.py:13-30]()

```python
def modify_config(rc):
    """
        Monkey patches the LiteCLI config to toggle
        settings that make more sense for us.

        :param rc:
        :return:
    """

    c = real_get_config(rc)
    c['main']['less_chatty'] = 'True'
    c['main']['enable_pager'] = 'False'

    return c


real_get_config = litecli.main.get_config
litecli.main.get_config = modify_config
```
Sources: [objection/commands/sqlite.py:13-30]()

The `litecli` prompt is customized to indicate the remote database location.
Sources: [objection/commands/sqlite.py:108-108]()

```python
    lite = LiteCli(prompt='SQLite @ {} > '.format(db_location))
    lite.connect(local_path)
    lite.run_cli()
```
Sources: [objection/commands/sqlite.py:108-110]()

### Synchronization (`--sync`)

If the `--sync` flag was provided during the initial `sqlite connect` command, any changes made to the local database copy during the `litecli` session are re-uploaded to the remote device. This is achieved by calling the `upload` command.
Sources: [objection/commands/sqlite.py:112-122]()

```python
    if _should_sync_once_done(args):
        click.secho('Synchronizing changes back...', dim=True)
        upload([local_path, full_remote_file])
        # re-uploading temp sqlite files has not been tested and thus is disabled by default
        if write_back_tmp_sqlite:
            if use_shm:
                upload([local_path + '-shm', full_remote_file + '-shm'])
            if use_wal:
                upload([local_path + '-wal', full_remote_file + '-wal'])
            if use_jnl:
                upload([local_path + '-journal', full_remote_file + '-journal'])
    else:
        click.secho('NOT synchronizing changes back to device. Use --sync if you want that.', fg='green')
```
Sources: [objection/commands/sqlite.py:112-125]()

Currently, the re-upload of auxiliary files (`-shm`, `-wal`, `-journal`) is disabled by default (`write_back_tmp_sqlite = False`) as it has not been thoroughly tested.
Sources: [objection/commands/sqlite.py:73-73]()

### Cleanup

Regardless of whether synchronization occurs, the temporary local copies of the database and its auxiliary files are removed after the `litecli` session ends.
Sources: [objection/commands/sqlite.py:127-133]()

```python
    # maak skoon
    cleanup(local_path)
    if use_shm:
        cleanup(local_path + '-shm')
    if use_wal:
        cleanup(local_path + '-wal')
    if use_jnl:
        cleanup(local_path + '-journal')
```
Sources: [objection/commands/sqlite.py:127-133]()

### Data Flow

The following diagram illustrates the data flow during a `sqlite connect` operation.

```mermaid
graph TD
    subgraph "Objection CLI (Local Host)"
        A[User executes "sqlite connect <remote_path> [--sync>"] --> B{_should_sync_once_done?};
        B -- Yes --> C[Set write_back_tmp_sqlite = True];
        B -- No --> D[Set write_back_tmp_sqlite = False];
        C --> E[Generate local_path for temp DB];
        D --> E;
        E --> F[Call download(<remote_path>, local_path)];
        F --> G{Check for -shm, -wal, -journal files on remote};
        G -- Found --> H[Call download for auxiliary files];
        G -- Not Found --> I[Continue];
        H --> I;
        I --> J[Read 16-byte header from local_path];
        J --> K{Validate SQLite3 header signature};
        K -- Invalid --> L[Error: Not a SQLite3 DB];
        L --> M[Call cleanup(local_path)];
        K -- Valid --> N[Launch LiteCli session with local_path];
        N --> O[User interacts with DB via LiteCli];
        O --> P[LiteCli session ends];
        P --> Q{_should_sync_once_done?};
        Q -- Yes --> R[Call upload(local_path, <remote_path>)];
        R --> S{write_back_tmp_sqlite and auxiliary files exist?};
        S -- Yes --> T[Call upload for auxiliary files];
        S -- No --> U[Continue];
        T --> U;
        Q -- No --> U;
        U --> V[Call cleanup for all local temp files];
    end

    subgraph "Remote Mobile Device"
        W[Remote SQLite DB file]
        X[Remote SQLite -shm file]
        Y[Remote SQLite -wal file]
        Z[Remote SQLite -journal file]
    end

    F -- Download --> W;
    H -- Download --> X;
    H -- Download --> Y;
    H -- Download --> Z;
    R -- Upload --> W;
    T -- Upload --> X;
    T -- Upload --> Y;
    T -- Upload --> Z;
```
Title: "SQLite Connect Data Flow"
Sources: [objection/commands/sqlite.py:55-133]()

### Key Functions and Classes

*   `objection.commands.sqlite.connect(args: list)`: The main function that orchestrates the entire SQLite connection process.
    Sources: [objection/commands/sqlite.py:55-133]()
*   `objection.commands.sqlite._should_sync_once_done(args: list)`: Checks if the `--sync` flag is present in the command arguments.
    Sources: [objection/commands/sqlite.py:44-52]()
*   `objection.commands.sqlite.cleanup(p)`: Removes a specified file from the local filesystem.
    Sources: [objection/commands/sqlite.py:33-41]()
*   `objection.commands.sqlite.modify_config(rc)`: Monkey patches `litecli`'s configuration to adjust its behavior.
    Sources: [objection/commands/sqlite.py:13-27]()
*   `litecli.main.LiteCli`: The external library used for providing the interactive SQLite client.
    Sources: [objection/commands/sqlite.py:7-7]()
*   `objection.commands.filemanager.download`: Used to download files from the remote device.
    Sources: [objection/commands/sqlite.py:9-9]()
*   `objection.commands.filemanager.upload`: Used to upload files to the remote device.
    Sources: [objection/commands/sqlite.py:9-9]()
*   `objection.commands.filemanager.path_exists`: Checks if a file exists on the remote device.
    Sources: [objection/commands/sqlite.py:9-9]()

### Integration with Objection REPL

The `sqlite connect` command is integrated into the objection REPL system. The `CommandCompleter` class is responsible for providing tab completions for commands, including `sqlite connect`.
Sources: [objection/console/completer.py:10-16]()

```mermaid
graph TD
    subgraph "Objection REPL"
        A[User Input] --> B[Repl.run_command(document)];
        B --> C{Is command 'sqlite connect'?};
        C -- Yes --> D[Call sqlite.connect(arguments)];
        C -- No --> E[Other command processing];
    end

    subgraph "sqlite.py"
        D --> F[Download DB and auxiliary files];
        F --> G[Validate DB header];
        G --> H[Launch LiteCli];
        H --> I[User interacts with LiteCli];
        I --> J[LiteCli exits];
        J --> K{Check for --sync flag};
        K -- Yes --> L[Upload modified DB and auxiliary files];
        K -- No --> M[Skip upload];
        L --> N[Cleanup temporary files];
        M --> N;
    end

    subgraph "Remote Device"
        O[Remote SQLite DB]
    end

    subgraph "Local Filesystem"
        P[Temporary Local DB file]
        Q[Temporary Local Auxiliary files]
    end

    F -- Reads from --> O;
    F -- Writes to --> P;
    F -- Writes to --> Q;
    L -- Writes to --> O;
    N -- Deletes --> P;
    N -- Deletes --> Q;
```
Title: "Objection REPL to SQLite Connect Integration"
Sources: [objection/console/repl.py:101-173](), [objection/commands/sqlite.py:55-133]()

---

# Page: Extending Objection

# Extending Objection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [objection/commands/plugin_manager.py](objection/commands/plugin_manager.py)
- [objection/console/helpfiles/plugin.load.txt](objection/console/helpfiles/plugin.load.txt)
- [objection/console/helpfiles/plugin.txt](objection/console/helpfiles/plugin.txt)
- [objection/state/api.py](objection/state/api.py)
- [objection/utils/plugin.py](objection/utils/plugin.py)
- [plugins/api/__init__.py](plugins/api/__init__.py)
- [plugins/api/index.js](plugins/api/index.js)
- [tests/commands/test_plugin_manager.py](tests/commands/test_plugin_manager.py)
- [tests/data/plugin/__init__.py](tests/data/plugin/__init__.py)

</details>



This document provides technical guidance on how to extend the Objection framework with custom commands and functionality. Objection's modular architecture allows developers to add new capabilities by extending the command system, implementing additional agent functionality, or creating plugins.

## Command System Architecture

Objection has a hierarchical command system where commands are organized by platform (Android/iOS) and functionality. Understanding this structure is essential before extending the framework.

### Command Structure Overview

```mermaid
graph TD
    CLI["CLI Entry Point<br>objection.console.cli"] -->|dispatches to| CommandSystem["Command System<br>objection/console/commands.py"]
    CommandSystem -->|defines| CommandCategories["Command Categories"]
    CommandCategories -->|includes| Android["Android Commands"]
    CommandCategories -->|includes| iOS["iOS Commands"]
    CommandCategories -->|includes| Generic["Generic Commands"]
    CommandSystem -->|executes via| RPC["RPC Layer"]
    RPC -->|calls into| Agent["Frida Agent<br>agent/src/index.ts"]
    Agent -->|platform specific| AndroidAgent["Android Modules<br>agent/src/android/*.ts"]
    Agent -->|platform specific| iOSAgent["iOS Modules<br>agent/src/ios/*.ts"]
```

Sources: [objection/console/commands.py:1-772](). The command system includes platform-specific commands for Android and iOS as well as generic commands that work on both platforms. Each command ultimately calls into the Frida agent via RPC.

### Command Definition Anatomy

Commands in Objection are defined in a Python dictionary structure with the following elements:

| Element | Description | Required |
|---------|-------------|----------|
| `meta` | Description of the command | Yes |
| `exec` | Function to execute when command is run | Yes, except for command groups |
| `dynamic` | Function returning command completion suggestions | No |
| `flags` | List of command-line flags | No |
| `commands` | Nested subcommands dictionary | Only for command groups |

Sources: [objection/console/commands.py:39-47]()

## Adding New Commands

To extend Objection with new commands, you need to:
1. Create a command handler function
2. Register the command in the command system
3. Implement the corresponding RPC method in the Frida agent if needed

### Command Handler Implementation

Command handlers are Python functions that handle user input, communicate with the Frida agent via RPC, and display results. They typically follow this pattern:

```mermaid
sequenceDiagram
    participant User
    participant CommandHandler as "Command Handler<br>(Python)"
    participant State as "state.connection<br>(Frida RPC)"
    participant Agent as "Frida Agent<br>(JavaScript)"
    
    User->>CommandHandler: Run command with arguments
    CommandHandler->>CommandHandler: Parse arguments
    CommandHandler->>State: Call RPC method
    State->>Agent: Execute in target app
    Agent-->>State: Return results
    State-->>CommandHandler: Process results
    CommandHandler-->>User: Display formatted output
```

Sources: [objection/console/commands.py:48-772]()

### Registering Commands

To add a new command, you need to add an entry to the `COMMANDS` dictionary in `objection/console/commands.py`. Commands can be added to existing categories or as new top-level commands.

For example, to add a new Android-specific command, you would:

1. Create a command handler function in an appropriate module
2. Import the function in `commands.py`
3. Add an entry to the `android` section of the `COMMANDS` dictionary

The command hierarchy can be nested to create logical groupings of related functionality.

Sources: [objection/console/commands.py:288-513]()

## Implementing Frida Agent Functionality

When adding commands that need to execute code within the target application, you'll need to implement corresponding functionality in the Frida agent.

### RPC Method Implementation

```mermaid
graph TD
    CommandHandler["Command Handler<br>(Python)"] -->|calls| StateConnection["state.connection<br>(Frida RPC Bridge)"]
    StateConnection -->|invokes| RPCExport["RPC Export<br>(JavaScript)"]
    RPCExport -->|defined in| AndroidRPC["Android RPC<br>agent/src/rpc/android.ts"]
    RPCExport -->|defined in| iOSRPC["iOS RPC<br>agent/src/rpc/ios.ts"]
    RPCExport -->|defined in| GenericRPC["Generic RPC<br>agent/src/rpc/generic.ts"]
    AndroidRPC -->|calls| Implementation["Implementation<br>agent/src/android/*.ts"]
    iOSRPC -->|calls| iOSImplementation["Implementation<br>agent/src/ios/*.ts"]
    GenericRPC -->|calls| GenericImplementation["Implementation<br>agent/src/generic/*.ts"]
```

Sources: [agent/src/rpc/android.ts:1-95]()

RPC methods in the Frida agent are defined in the appropriate RPC export module:
- `agent/src/rpc/android.ts` for Android-specific functionality
- `agent/src/rpc/ios.ts` for iOS-specific functionality
- `agent/src/rpc/generic.ts` for platform-independent functionality

The actual implementation is typically in separate module files, with the RPC export acting as a facade.

## Plugin System

Objection supports plugins to extend functionality without modifying the core codebase. This is the recommended approach for adding complex functionality.

### Creating a Plugin

A plugin is a Python package that:
1. Contains command handlers following Objection's command pattern
2. Registers commands with Objection's plugin system
3. May include Frida agent scripts

When loaded, plugin commands are integrated into Objection's command system and can be used like built-in commands.

Sources: [objection/console/commands.py:50-58]()

## Best Practices for Extending Objection

1. **Follow Existing Patterns**: Study similar commands to understand the conventions used.
2. **Platform Separation**: Keep Android and iOS functionality separate for maintainability.
3. **Error Handling**: Implement robust error handling in both command handlers and agent code.
4. **Documentation**: Add meaningful `meta` descriptions for commands and include command help.
5. **RPC Design**: Keep RPC methods focused and avoid complex data structures when possible.
6. **Testing**: Test commands on both platforms if they're meant to be cross-platform.

## Example: Adding a Simple Command

Here's a conceptual example of adding a new command to display a message:

1. Create a command handler function in an appropriate module
2. Register the command in the `COMMANDS` dictionary
3. The command doesn't need agent functionality in this simple case

This would result in a new command that can be executed from the Objection console.

For more advanced commands that interact with the target application, you would also need to:

1. Add an RPC method to the appropriate RPC export module
2. Implement the functionality in a platform-specific module
3. Connect the command handler to the RPC method

## Example: Adding a Complex Agent-Based Command

For a command that performs complex operations on the target device, such as monitoring a new API:

1. Implement the monitoring functionality in the agent
2. Export an RPC method to control the monitoring
3. Create a command handler that uses the RPC method
4. Register the command in the appropriate category

The command handler would manage starting, stopping, and displaying results from the monitoring process.

## Conclusion

Extending Objection involves understanding its command system architecture and potentially its Frida agent's RPC system. By following the patterns established in the existing codebase, you can add powerful new functionality to the framework, either directly or through the plugin system.

## 10.1. Plugin System

Objection's plugin system allows for dynamic loading of external modules to extend its capabilities. Plugins are Python packages that can define new commands, inject custom Frida scripts, and even register new HTTP API endpoints. This provides a flexible way to add specialized functionality without modifying the core Objection codebase.

The core of the plugin system is the `Plugin` abstract base class [objection/utils/plugin.py:9-10](), which provides the necessary infrastructure for script source resolution, Frida session injection, and HTTP API blueprint registration. Plugins are loaded using the `plugin_manager.load_plugin` function [objection/commands/plugin_manager.py:11-59](), which handles dynamic module import, namespace assignment, and integration into the `COMMANDS` dictionary [objection/console/commands.py:57-58]().

For details, see [Plugin System](#10.1).

Sources:
- [objection/utils/plugin.py:9-10]()
- [objection/commands/plugin_manager.py:11-59]()
- [objection/console/commands.py:57-58]()
- [objection/console/helpfiles/plugin.load.txt:1-16]()
- [objection/console/helpfiles/plugin.txt:1]()
- [objection/state/api.py:11-24]()
- [plugins/api/__init__.py:6-64]()
- [plugins/api/index.js:1-4]()
- [tests/commands/test_plugin_manager.py:10-37]()
- [tests/data/plugin/__init__.py:16-57]()

## 10.2. Custom Scripts and Code Generation

Beyond structured plugins, Objection provides mechanisms for running arbitrary JavaScript code and utilities for generating common hooking patterns. The `evaluate` command allows users to execute custom Frida scripts directly within the attached application's context. This is powered by an agent-side evaluator, `custom.ts`, which handles the execution of user-provided JavaScript.

For scenarios requiring persistent or background execution, the `load_background` command can inject and run Frida scripts in the background. Furthermore, Objection includes code generation utilities, such as `javahookmanager.js` and `objchookmanager.js`, which assist in creating common hooking patterns for Android and iOS applications, respectively.

For details, see [Custom Scripts and Code Generation](#10.2).

Sources:
- [objection/commands/plugin_manager.py:1-59]()
- [objection/utils/plugin.py:1-119]()
- [tests/data/plugin/__init__.py:1-57]()

---

# Page: Plugin System

# 10.1. Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [objection/commands/plugin_manager.py](objection/commands/plugin_manager.py)
- [objection/console/helpfiles/plugin.load.txt](objection/console/helpfiles/plugin.load.txt)
- [objection/console/helpfiles/plugin.txt](objection/console/helpfiles/plugin.txt)
- [objection/state/api.py](objection/state/api.py)
- [objection/utils/plugin.py](objection/utils/plugin.py)
- [plugins/README.md](plugins/README.md)
- [plugins/api/__init__.py](plugins/api/__init__.py)
- [plugins/api/index.js](plugins/api/index.js)
- [plugins/flex/README.md](plugins/flex/README.md)
- [plugins/flex/__init__.py](plugins/flex/__init__.py)
- [plugins/flex/index.js](plugins/flex/index.js)
- [plugins/flex/libFlex.h](plugins/flex/libFlex.h)
- [plugins/flex/libFlex.m](plugins/flex/libFlex.m)
- [plugins/mettle/README.md](plugins/mettle/README.md)
- [plugins/mettle/__init__.py](plugins/mettle/__init__.py)
- [plugins/mettle/index.js](plugins/mettle/index.js)
- [plugins/stetho/README.md](plugins/stetho/README.md)
- [plugins/stetho/__init__.py](plugins/stetho/__init__.py)
- [plugins/stetho/index.js](plugins/stetho/index.js)
- [tests/commands/test_plugin_manager.py](tests/commands/test_plugin_manager.py)
- [tests/data/plugin/__init__.py](tests/data/plugin/__init__.py)

</details>



The objection plugin system allows users to extend the framework's functionality by dynamically loading custom Python modules. These plugins can introduce new commands, inject custom Frida scripts into the target application, and even register new HTTP API endpoints. This page details the architecture of the `Plugin` abstract base class, the `plugin_manager`'s `load` command, and provides examples of how various sample plugins leverage this system.

## Plugin Abstract Base Class

The core of the plugin system is the `Plugin` abstract base class, defined in `objection/utils/plugin.py` [objection/utils/plugin.py:9-119](). This class provides the foundational structure and methods for all objection plugins.

### Initialization and Properties

When a `Plugin` instance is created, it takes `plugin_file`, `namespace`, and `implementation` as arguments [objection/utils/plugin.py:12-23]().
- `plugin_file`: The path to the plugin's `__init__.py` file.
- `namespace`: A string representing the plugin's unique identifier, which also serves as its subcommand in the objection CLI.
- `implementation`: A dictionary defining the plugin's commands and their metadata, which will be integrated into the main `COMMANDS` dictionary.

The `Plugin` class also initializes several internal properties:
- `script_src`: Stores the source code of the Frida script to be injected.
- `script_path`: The file path to the Frida script.
- `on_message_handler`: An optional custom handler for messages received from the injected Frida script. If not provided, the default objection handler is used [objection/utils/plugin.py:95-96]().
- `agent`, `session`, `script`, `api`: These properties are populated during the script injection process, holding references to the Frida agent, session, script, and its RPC exports, respectively.

### Script Source Resolution (`_prepare_source`)

The `_prepare_source` method [objection/utils/plugin.py:41-76]() is responsible for determining the Frida script source (`script_src`) for the plugin. It follows a specific resolution order:
1. If `script_src` is already explicitly set, it is used as-is.
2. If `script_path` is set, the content of the file at that path is read into `script_src`.
3. If neither `script_src` nor `script_path` is set, the system attempts to find an `index.js` file in the same directory as the plugin's `__init__.py` and reads its content into `script_src`.
4. If none of the above succeed, a debug warning is logged, indicating that no Frida script was found for the plugin.

### Frida Session Injection (`inject`)

The `inject` method [objection/utils/plugin.py:78-100]() handles the injection of the plugin's Frida script into the target application.
1. It first ensures that `script_src` has been resolved.
2. It obtains the current Frida agent from `state_connection.get_agent()` [objection/utils/plugin.py:88]().
3. A new Frida session is attached to the target process using `self.agent.device.attach(self.agent.pid)` [objection/utils/plugin.py:90]().
4. A new Frida script is created using `self.session.create_script(source=self.script_src)` [objection/utils/plugin.py:91]().
5. A message handler is registered for the script. If `on_message_handler` is defined by the plugin, it's used; otherwise, the default `self.agent.handlers.script_on_message` is used [objection/utils/plugin.py:93-96]().
6. The script is loaded into the target process via `self.script.load()` [objection/utils/plugin.py:98]().
7. Finally, the `api` property is populated with the script's RPC exports, allowing the Python side of the plugin to interact with the injected Frida script [objection/utils/plugin.py:99]().

### HTTP API Blueprint Registration (`_append_to_api`)

Plugins can extend objection's HTTP API by defining an `http_api` method that returns a Flask `Blueprint` [objection/utils/plugin.py:101-119]().
- The `_append_to_api` method checks if the plugin instance has an `http_api` method.
- If present and callable, it calls this method to get the `Blueprint` object.
- This `Blueprint` is then appended to the `ApiState.blueprints` list via `api_state.append_api_blueprint()` [objection/utils/plugin.py:119]().
- The `ApiState` class, when starting the API server, will register all collected blueprints, effectively adding the plugin's custom API endpoints to the objection HTTP API.

```mermaid
classDiagram
    direction LR
    class Plugin {
        +str namespace
        +dict implementation
        +str plugin_file
        +str script_src
        +str script_path
        +function on_message_handler
        +Agent agent
        +Session session
        +Script script
        +RPCExports api
        +__init__(plugin_file, namespace, implementation)
        -_prepare_source()
        +inject()
        -_append_to_api()
    }
    class ApiState {
        +FlaskApp core_api
        +list blueprints
        +append_api_blueprint(blueprint)
        +start(host, port, debug)
    }
    class state_connection {
        +get_agent()
    }
    class Agent {
        +device
        +pid
        +handlers
    }
    class Device {
        +attach(pid)
    }
    class Session {
        +create_script(source)
    }
    class Script {
        +on(event, handler)
        +load()
        +exports
    }
    class FlaskBlueprint {
        +route(path, methods)
    }

    Plugin --> state_connection : "uses to get agent"
    Plugin --> Agent : "holds reference"
    Agent --> Device : "uses to attach"
    Device --> Session : "returns"
    Session --> Script : "creates"
    Script --> RPCExports : "exposes"
    Plugin --> ApiState : "appends blueprints to"
    Plugin ..> FlaskBlueprint : "returns from http_api()"
    ApiState --> FlaskBlueprint : "registers"
```
**Plugin Class Interactions**
Sources: `objection/utils/plugin.py`

## `plugin_manager` Load Command

The `plugin_manager` module, specifically the `load_plugin` function [objection/commands/plugin_manager.py:11-59](), is responsible for dynamically importing and integrating plugins into the objection CLI.

### Command Usage and Path Resolution

The `load_plugin` function expects at least one argument: the path to the plugin. An optional second argument can specify a custom namespace for the plugin [objection/commands/plugin_manager.py:19-21]().
- If the provided path is a directory, it assumes the plugin's entry point is `__init__.py` within that directory [objection/commands/plugin_manager.py:24-25]().
- It then verifies that the `__init__.py` file exists [objection/commands/plugin_manager.py:27-30]().

### Dynamic Module Import

The core of loading a plugin involves Python's `importlib` module:
1. `importlib.util.spec_from_file_location()` is used to create a module specification from the plugin's `__init__.py` file. A unique UUID is used as the module name to prevent naming conflicts [objection/commands/plugin_manager.py:32]().
2. `importlib.util.module_from_spec()` creates an uninitialized module object from the specification [objection/commands/plugin_manager.py:33]().
3. `spec.loader.exec_module(plugin)` executes the module's code, effectively running the `__init__.py` file and populating the module's namespace [objection/commands/plugin_manager.py:34]().

### Namespace Assignment and Instantiation

- The plugin's default namespace is read from `plugin.namespace` [objection/commands/plugin_manager.py:36](). If a custom namespace was provided as a command-line argument, it overrides the default [objection/commands/plugin_manager.py:37-39]().
- The module's `__name__` attribute is then set to this resolved namespace [objection/commands/plugin_manager.py:40]().
- The plugin's main class (expected to be named `plugin` within the `__init__.py` file) is instantiated, passing the resolved namespace to its constructor: `instance = plugin.plugin(namespace)` [objection/commands/plugin_manager.py:45]().
- A crucial `assert` statement verifies that the instantiated object is indeed an instance of `PluginType` (the `Plugin` abstract base class), ensuring type correctness [objection/commands/plugin_manager.py:46](). Error handling is in place for `AssertionError` and other exceptions during plugin loading [objection/commands/plugin_manager.py:48-55]().

### `COMMANDS` Integration

Upon successful instantiation, the plugin's `implementation` dictionary, which defines its CLI commands, is integrated into the global `objection.console.commands.COMMANDS` dictionary [objection/commands/plugin_manager.py:57-58](). This makes the plugin's commands accessible via the objection CLI under the `plugin <namespace>` context.

```mermaid
graph TD
    A[User executes 'plugin load <path> <namespace>'] --> B{Path is directory?}
    B -- Yes --> C[Append '__init__.py' to path]
    B -- No --> D[Use path as-is]
    C --> E[Check if __init__.py exists]
    D --> E
    E -- No --> F[Error: Missing __init__.py]
    E -- Yes --> G[Create module spec from file location (UUID as name)]
    G --> H[Create uninitialized module object]
    H --> I[Execute module code (runs __init__.py)]
    I --> J[Resolve plugin namespace (from module or argument)]
    J --> K[Set module.__name__ to resolved namespace]
    K --> L[Instantiate plugin class: instance = plugin.plugin(namespace)]
    L -- Fails Assertion --> M[Error: Invalid plugin type]
    L -- Fails other Exception --> N[Error: Plugin load failed]
    L -- Success --> O[Add instance.implementation to COMMANDS['plugin']['commands'][instance.namespace]]
    O --> P[Plugin Loaded Successfully]
```
**Plugin Loading Process**
Sources: `objection/commands/plugin_manager.py`, `objection/utils/plugin.py`, `objection/console/helpfiles/plugin.load.txt`

## Sample Plugins

The objection codebase includes several sample plugins that demonstrate various aspects of the plugin system.

### `api` Plugin

The `api` plugin (`plugins/api/`) is an example of how to extend the objection HTTP API.
- It defines an `http_api` method that returns a Flask `Blueprint` [plugins/api/__init__.py:36-60]().
- This blueprint registers two routes: `/ping` and `/version`.
- The `/version` endpoint demonstrates calling a Frida RPC export (`getVersion`) defined in its `index.js` [plugins/api/index.js:1-4]() from the Python side of the plugin [plugins/api/__init__.py:57-58]().
- When loaded, its endpoints would be accessible at `/api/ping` and `/api/version` (assuming the default `api` namespace).

Sources: `plugins/api/__init__.py`, `plugins/api/index.js`

### `flex` Plugin

The `flex` plugin (`plugins/flex/`) is designed to integrate with the Flex debugging tool for iOS.
- It likely involves injecting a custom Frida script (`index.js`) that interacts with the Flex library (`libFlex.h`, `libFlex.m`).
- This plugin would demonstrate loading external libraries and potentially exposing their functionality via RPC exports.

Sources: `plugins/flex/libFlex.h`, `plugins/flex/index.js`, `plugins/flex/libFlex.m`, `plugins/flex/__init__.py`

### `mettle` Plugin

The `mettle` plugin (`plugins/mettle/`) provides functionality to load and connect to a Mettle agent (a Meterpreter payload) on an iOS device.
- Its `__init__.py` defines `load` and `connect` commands [plugins/mettle/__init__.py:23-30]().
- The `load_mettle` command checks if `mettle.dylib` is already on the device and uploads it if not [plugins/mettle/__init__.py:47-54](). It then calls the `init_mettle` RPC export from `index.js` [plugins/mettle/__init__.py:57]().
- The `connect_mettle` command takes an IP and port, and calls the `connect_mettle` RPC export [plugins/mettle/__init__.py:83-87]().
- The `index.js` Frida script contains the logic to load the `mettle.dylib` using `Module.load()` and then execute its `main` function with connection parameters [plugins/mettle/index.js:1-39](). This demonstrates advanced Frida capabilities like dynamic library loading and CModule usage.

Sources: `plugins/mettle/__init__.py`, `plugins/mettle/README.md`, `plugins/mettle/index.js`

### `stetho` Plugin

The `stetho` plugin (`plugins/stetho/`) is intended to integrate with Facebook's Stetho debugging bridge for Android.
- Similar to `flex` and `mettle`, it would likely involve injecting a Frida script (`index.js`) to interact with the Stetho library or its components within an Android application.
- This would showcase Android-specific plugin capabilities.

Sources: `plugins/stetho/README.md`, `plugins/stetho/__init__.py`, `plugins/stetho/index.js`

```mermaid
graph TD
    subgraph "objection CLI"
        A[plugin load <path> <namespace>] --> B(plugin_manager.load_plugin)
    end

    subgraph "Python Plugin Module (e.g., plugins/api/__init__.py)"
        B --> C{Instantiate Plugin(namespace)}
        C --> D[Plugin.__init__]
        D --> E[Plugin._prepare_source: Resolve index.js]
        D --> F[Plugin.inject: Inject Frida script]
        D --> G[Plugin._append_to_api: Register Flask Blueprint]
    end

    subgraph "Frida Agent (in target app)"
        F --> H[Frida.Script.load(index.js)]
        H --> I[index.js RPC Exports (e.g., getVersion, initMettle)]
    end

    subgraph "objection HTTP API (Flask)"
        G --> J[ApiState.append_api_blueprint]
        J --> K[Flask Blueprint (e.g., /api/ping, /api/version)]
    end

    subgraph "Plugin Commands"
        L[plugin <namespace> <command>] --> M[Plugin.implementation.commands.exec()]
        M --> N{Call Plugin.api.rpc_export()}
        N --> I
    end

    subgraph "Example: api plugin"
        C -- api --> C_api[ApiLoader(ns)]
        C_api --> G_api[ApiLoader.http_api() returns Blueprint]
        G_api --> K_api[Blueprint for /api/ping, /api/version]
        K_api --> N_api[GET /api/version calls Plugin.api.getVersion()]
        N_api --> I_api[index.js: rpc.exports.getVersion()]
    end

    subgraph "Example: mettle plugin"
        C -- mettle --> C_mettle[MettleLoader(ns)]
        C_mettle --> L_mettle[plugin mettle load]
        L_mettle --> M_mettle[MettleLoader.load_mettle()]
        M_mettle --> N_mettle[Plugin.api.init_mettle()]
        N_mettle --> I_mettle[index.js: rpc.exports.initMettle()]
    end
```
**Plugin System Data Flow**
Sources: `objection/commands/plugin_manager.py`, `objection/utils/plugin.py`, `plugins/api/__init__.py`, `plugins/api/index.js`, `plugins/mettle/__init__.py`, `plugins/mettle/index.js`

---

# Page: Custom Scripts and Code Generation

# Custom Scripts and Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/src/generic/custom.ts](agent/src/generic/custom.ts)
- [agent/src/generic/environment.ts](agent/src/generic/environment.ts)
- [agent/src/ios/heap.ts](agent/src/ios/heap.ts)
- [agent/src/lib/interfaces.ts](agent/src/lib/interfaces.ts)
- [objection/commands/android/generate.py](objection/commands/android/generate.py)
- [objection/commands/android/heap.py](objection/commands/android/heap.py)
- [objection/commands/custom.py](objection/commands/custom.py)
- [objection/commands/frida_commands.py](objection/commands/frida_commands.py)
- [objection/commands/ios/generate.py](objection/commands/ios/generate.py)
- [objection/commands/ios/heap.py](objection/commands/ios/heap.py)
- [objection/commands/jobs.py](objection/commands/jobs.py)
- [objection/utils/assets/javahookmanager.js](objection/utils/assets/javahookmanager.js)
- [objection/utils/assets/objchookmanager.js](objection/utils/assets/objchookmanager.js)
- [tests/commands/test_frida_commands.py](tests/commands/test_frida_commands.py)

</details>



This page details how to extend objection's capabilities by running arbitrary JavaScript, loading background scripts, and generating boilerplate code for hooking. It covers the `evaluate` command for executing custom Frida scripts, the `custom.ts` agent module, the `load_background` command for persistent script injection, and the `javahookmanager.js` and `objchookmanager.js` utilities for generating Android and iOS hooking code respectively.

## Running Arbitrary JavaScript

The `evaluate` command allows users to execute arbitrary JavaScript code within the context of the Frida agent. This provides a powerful way to interact with the target application's runtime environment directly.

### Usage
The `evaluate` command can be used in two primary ways:
1.  **Inline JavaScript**: By default, if no file path is provided, objection will open a multi-line prompt for the user to type in JavaScript code.
2.  **From File**: A local file path can be provided as an argument, and the JavaScript content of that file will be read and executed.

If the provided JavaScript is empty, a warning is displayed, and no action is taken [objection/commands/custom.py:41-43]().

### Implementation Details
The `evaluate` command is implemented in `objection/commands/custom.py` [objection/commands/custom.py:12-49]().

1.  **Argument Parsing**: It first checks if a file path is provided as an argument [objection/commands/custom.py:23-24]().
2.  **File Loading**: If a file path is given, it expands the user path (`~`) and verifies the file's existence. If the file exists, its content is read into the `javascript` variable [objection/commands/custom.py:26-35]().
3.  **Interactive Prompt**: If no file is specified, a multi-line prompt is presented to the user using `prompt_toolkit` with `JavascriptLexer` for syntax highlighting [objection/commands/custom.py:37-39]().
4.  **Agent Evaluation**: The collected JavaScript code is then sent to the Frida agent for evaluation via the `state_connection.get_api().evaluate(javascript)` RPC call [objection/commands/custom.py:47]().
5.  **Error Handling**: Any `frida.core.RPCException` during script loading is caught and reported to the user [objection/commands/custom.py:48-49]().

### Agent-Side Evaluation (`custom.ts`)
On the agent side, the `evaluate` RPC export is handled by the `agent/src/generic/custom.ts` module. This module simply takes the incoming JavaScript string and executes it using `eval()`.

```typescript
// agent/src/generic/custom.ts
export const evaluate = (js: string): void => {
  // tslint:disable-next-line:no-eval
  eval(js);
};
```

This direct `eval()` call allows for maximum flexibility, enabling users to run any valid Frida JavaScript code.

```mermaid
graph TD
    A[objection CLI] --> B{evaluate command};
    B -- No file path --> C[prompt_toolkit interactive JS editor];
    B -- File path provided --> D[Read JS from file];
    C -- User enters JS --> E[JS Code];
    D -- File content --> E;
    E --> F[state_connection.get_api().evaluate(javascript)];
    F -- RPC Call --> G[Frida Agent];
    G --> H[agent/src/generic/custom.ts::evaluate(js)];
    H -- eval(js) --> I[Execute JS in target process];
    I -- Results/Errors --> G;
    G -- RPC Response --> F;
    F -- Display Output/Errors --> A;
```
**Diagram: `evaluate` Command Data Flow**
Sources:
- [objection/commands/custom.py:12-49]()
- `agent/src/generic/custom.ts`

## Background Script Loading (`load_background`)

The `load_background` command allows users to inject a Frida script into the target process and have it run persistently in the background. This is useful for long-running hooks or modifications that should remain active throughout the objection session.

### Usage
The command expects a single argument: the path to the Frida JavaScript file to be loaded.
`load_background <local path to frida-script>` [objection/commands/frida_commands.py:66]()

### Implementation Details
The `load_background` command is implemented in `objection/commands/frida_commands.py` [objection/commands/frida_commands.py:57-86]().

1.  **Argument Validation**: It first checks if a script path is provided [objection/commands/frida_commands.py:65-68]().
2.  **Path Resolution**: The provided path is expanded to handle `~` (home directory) shortcuts [objection/commands/frida_commands.py:72-73]().
3.  **File Existence Check**: It verifies that the specified file exists on the local filesystem [objection/commands/frida_commands.py:76-78]().
4.  **Script Reading**: The content of the Frida script file is read into a string variable `hook` [objection/commands/frida_commands.py:81-83]().
5.  **Agent Attachment**: The `state_connection.get_agent().attach_script(source, hook)` method is called to inject and run the script in the background [objection/commands/frida_commands.py:85](). This method likely uses Frida's `session.create_script()` and `script.load()` to achieve background execution.

```mermaid
graph TD
    A[objection CLI] --> B{load_background command};
    B -- Script path --> C[Resolve file path];
    C -- Read script content --> D[Frida JS Script Content];
    D --> E[state_connection.get_agent().attach_script(path, content)];
    E -- Frida API Call --> F[Frida Agent];
    F -- Create and Load Script --> G[Target Process];
    G -- Script runs persistently --> H[Background Execution];
```
**Diagram: `load_background` Command Data Flow**
Sources:
- [objection/commands/frida_commands.py:57-86]()

## Hook Manager Code Generation Utilities

Objection provides utilities to generate boilerplate Frida JavaScript code for hooking Android Java and iOS Objective-C methods. These generated scripts include a `HookManager` class that simplifies the process of hooking and unhooking methods.

### Android Hook Manager (`javahookmanager.js`)

The `android hooking generate clazz` command outputs a sample `JavaHookManager` class [objection/commands/android/generate.py:8-23](). This class is designed to be used with Frida's Java API (`Java.use()`) to hook methods of a specified Java class.

#### `JavaHookManager` Class Structure
-   **Constructor**: `constructor(clazzName, verbose = false)` [objection/utils/assets/javahookmanager.js:10-22]()
    -   Initializes `this.target` using `Java.use(clazzName)`.
    -   Populates `this.available_methods` by reflecting on the target class's declared methods.
-   **`populateAvailableMethods(clazz)`**: Extracts method names from `getDeclaredMethods()` and cleans them up (removes generics, throws clauses, scope, return types, and class name) [objection/utils/assets/javahookmanager.js:36-57]().
-   **`validMethod(method)`**: Checks if a given method name is present in `this.available_methods` [objection/utils/assets/javahookmanager.js:62-66]().
-   **`isHookingMethod(method)`**: Determines if a method is currently being hooked [objection/utils/assets/javahookmanager.js:69-78]().
-   **`hook(m, f = null)`**: Hooks all overloads of a specified method `m`.
    -   If `f` (a replacement function) is provided, it sets `overload.implementation` to call `f` with arguments and return value [objection/utils/assets/javahookmanager.js:99-102]().
    -   If `f` is `null`, it sets a default `overload.replacement` that simply calls the original method [objection/utils/assets/javahookmanager.js:95-97]().
-   **`unhook(method)`**: Reverts the replacement hook for a specified method by setting `implementation` to `null` [objection/utils/assets/javahookmanager.js:125-126]().

#### `android hooking generate simple`
This command generates simple Frida hooks for all unique methods in a specified Java class [objection/commands/android/generate.py:26-63](). It uses `android_hooking_get_class_methods` RPC call to get method names from the agent and then constructs a `Java.perform` block for each unique method, providing a template for users to fill in their custom logic.

```javascript
Java.perform(function() {
    var clazz = Java.use('{clazz}');
    clazz.{method}.implementation = function() {

        //
        // Custom logic goes here
        //

        return clazz.{method}.apply(this, arguments);
    }
});
```
Sources:
- [objection/utils/assets/javahookmanager.js:10-134]()
- [objection/commands/android/generate.py:8-23]()
- [objection/commands/android/generate.py:26-63]()

### iOS Hook Manager (`objchookmanager.js`)

The `ios hooking generate clazz` command outputs a sample `ObjCHookManager` class. This class is designed for hooking Objective-C methods using Frida's `Interceptor.attach()`.

#### `ObjCHookManager` Class Structure
-   **Constructor**: `constructor(clazzName, verbose = false)` [objection/utils/assets/objchookmanager.js:10-22]()
    -   Initializes `this.target` using `ObjC.classes[clazzName]`.
    -   Populates `this.available_methods` using `$ownMethods`.
-   **`populateAvailableMethods(clazz)`**: Retrieves the class's own methods using `ObjC.classes[clazz].$ownMethods` [objection/utils/assets/objchookmanager.js:34-37]().
-   **`validMethod(method)`**: Checks if a given method name is present in `this.available_methods` [objection/utils/assets/objchookmanager.js:40-44]().
-   **`isHookingMethod(method)`**: Determines if a method is currently being hooked [objection/utils/assets/objchookmanager.js:47-56]().
-   **`hook(m, enter = null, leave = null)`**: Attaches an `Interceptor` to the implementation of method `m`.
    -   `onEnter`: If `enter` function is provided, it's called with `args` [objection/utils/assets/objchookmanager.js:71-73]().
    -   `onLeave`: If `leave` function is provided, it's called with `retval` [objection/utils/assets/objchookmanager.js:76-78]().
-   **`unhook(method)`**: Detaches the `Interceptor` for a specified method [objection/utils/assets/objchookmanager.js:98-99]().

```mermaid
graph TD
    subgraph Objection CLI
        A[android hooking generate clazz] --> B[Read javahookmanager.js];
        C[ios hooking generate clazz] --> D[Read objchookmanager.js];
        E[android hooking generate simple <class>] --> F[Get methods via RPC];
    end

    subgraph Generated Frida Scripts
        B --> G[JavaHookManager Class];
        D --> H[ObjCHookManager Class];
        F --> I[Simple Java Hook Templates];
    end

    subgraph Frida Agent (Target Process)
        G -- Uses Java API --> J[Java.use()];
        H -- Uses ObjC API --> K[ObjC.classes[]];
        H -- Uses Interceptor API --> L[Interceptor.attach()];
        I -- Uses Java API --> J;
    end

    J -- Hooks Java Methods --> M[Android App];
    K -- Hooks ObjC Methods --> N[iOS App];
    L -- Intercepts Method Calls --> N;
```
**Diagram: Hook Manager Code Generation**
Sources:
- [objection/utils/assets/javahookmanager.js:10-134]()
- [objection/utils/assets/objchookmanager.js:10-106]()
- [objection/commands/android/generate.py:8-23]()
- [objection/commands/android/generate.py:26-63]()

### Heap Evaluation for iOS and Android

The `ios heap evaluate js` and `android heap evaluate js` commands provide a way to execute JavaScript directly against a specific object instance on the heap.

#### iOS Heap Evaluation
The `ios heap evaluate js <pointer>` command allows evaluating JavaScript where the Objective-C object at `<pointer>` is available as the `ptr` variable [objection/commands/ios/heap.py:178-213]().
-   It supports both interactive input and inline JavaScript using the `--inline` flag [objection/commands/ios/heap.py:195-197]().
-   The agent-side implementation `ios_heap_evaluate_js` resolves the pointer to an `ObjC.Object` and then uses `eval(js)` with `ptr` in scope [agent/src/ios/heap.ts:92-96]().

#### Android Heap Evaluation
The `android heap evaluate js <hashcode>` command allows evaluating JavaScript where the Java object identified by `<hashcode>` is available as the `clazz` variable [objection/commands/android/heap.py:143-167]().
-   It uses an interactive prompt for JavaScript input [objection/commands/android/heap.py:157-162]().
-   The agent-side implementation `android_heap_evaluate_handle_method` (or similar, the exact RPC name is not in the provided `android/heap.py` but inferred from `ios/heap.py`) would resolve the hashcode to a Java object and then `eval(js)` with `clazz` in scope.

Sources:
- [objection/commands/ios/heap.py:178-213]()
- [objection/commands/android/heap.py:143-167]()
- [agent/src/ios/heap.ts:92-96]()

---

# Page: Testing and CI/CD

# Testing and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [tests/commands/test_device.py](tests/commands/test_device.py)
- [tests/console/test_repl.py](tests/console/test_repl.py)
- [tests/utils/test_helpers.py](tests/utils/test_helpers.py)

</details>



This page provides a high-level overview of the testing infrastructure, Continuous Integration/Continuous Deployment (CI/CD) pipelines, and contribution guidelines for the `objection` project. It introduces the core components involved in ensuring code quality, automating releases, and facilitating community contributions.

For detailed information on the test suite structure and how to run tests, see [Test Suite](#11.1). For specifics on CI/CD workflows and contributing to the project, refer to [CI/CD and Contributing](#11.2).

## Test Infrastructure

The `objection` project utilizes a `pytest`-based test suite to ensure the reliability and correctness of its various components. Tests are organized logically to mirror the project's structure, covering commands, console interactions, state management, and utility functions. Mocking is extensively used to isolate units under test and simulate external dependencies, such as the Frida API.

The test suite is designed to be easily executable, with convenience targets provided in the `Makefile` for running all tests or specific subsets. This setup allows developers to quickly verify changes and maintain a high standard of code quality.

For details on the test suite structure, mocking patterns, and how to run tests, see [Test Suite](#11.1).

### Test Suite Overview

```mermaid
graph TD
    A[Test Suite] --> B[tests/commands/]
    A --> C[tests/console/]
    A --> D[tests/state/]
    A --> E[tests/utils/]
    B --> B1[test_device.py]
    C --> C1[test_repl.py]
    D --> D1[test_connection.py]
    E --> E1[test_helpers.py]
    B1 -- "Mocks state_connection.get_api()" --> F[unittest.mock]
    C1 -- "Mocks delegator.run()" --> F
    E1 -- "Uses capture helper" --> G[tests/helpers.py]
    A -- "Runs with" --> H[pytest]
    H -- "Invoked via" --> I[Makefile]

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#f9f,stroke:#333,stroke-width:2px
```
Sources: [tests/commands/test_device.py:1-60](), [tests/console/test_repl.py:1-99](), [tests/utils/test_helpers.py:1-65]()

## CI/CD Pipelines

The `objection` project leverages GitHub Actions for its Continuous Integration and Continuous Deployment pipelines. These automated workflows are crucial for maintaining code quality, identifying security vulnerabilities, and streamlining the release process to PyPI.

Key CI/CD aspects include:
*   **Code Quality Analysis**: Automated scanning for potential bugs and security issues using tools like CodeQL.
*   **Automated Testing**: Running the full test suite on every push and pull request to ensure no regressions are introduced.
*   **Release Management**: Automating the publishing of new versions to PyPI, ensuring that users always have access to the latest stable release.

These pipelines help enforce coding standards, catch issues early in the development cycle, and provide a consistent and reliable delivery mechanism for the `objection` tool.

For details on the GitHub Actions workflows, issue templates, and contribution guidelines, see [CI/CD and Contributing](#11.2).

### GitHub Actions Workflow

```mermaid
graph TD
    A[Push to master / Pull Request] --> B{GitHub Actions Trigger}
    B --> C[CodeQL Analysis]
    C --> C1[Initialize CodeQL]
    C1 --> C2[Autobuild (if applicable)]
    C2 --> C3[Perform CodeQL Analysis]
    C3 -- "Reports security vulnerabilities" --> D[GitHub Security Tab]

    B --> E[PyPI Publishing]
    E -- "On release tag" --> E1[Build Python Package]
    E1 --> E2[Publish to PyPI]

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
```
Sources: [.github/workflows/codeql-analysis.yml:1-62]()

## Contribution Guidelines

Contributing to `objection` is encouraged and facilitated through clear guidelines and templates. The project maintains a `CONTRIBUTING.md` file that outlines the process for submitting bug reports, proposing new features, and contributing code. Issue templates are provided to ensure that all submissions contain the necessary information for efficient processing by maintainers.

The monorepo structure of `objection` means contributions might involve changes to both the Python CLI and the TypeScript Frida agent. The guidelines help contributors navigate this structure and understand the expectations for code style, testing, and documentation.

For details on the `CONTRIBUTING.md` guidelines and issue templates, see [CI/CD and Contributing](#11.2).

---

# Page: Test Suite

# 11.1. Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/commands/test_device.py](tests/commands/test_device.py)
- [tests/console/test_completer.py](tests/console/test_completer.py)
- [tests/console/test_repl.py](tests/console/test_repl.py)
- [tests/helpers.py](tests/helpers.py)
- [tests/state/__init__.py](tests/state/__init__.py)
- [tests/state/test_jobs.py](tests/state/test_jobs.py)
- [tests/utils/patchers/__init__.py](tests/utils/patchers/__init__.py)
- [tests/utils/patchers/test_android.py](tests/utils/patchers/test_android.py)
- [tests/utils/patchers/test_base.py](tests/utils/patchers/test_base.py)
- [tests/utils/test_helpers.py](tests/utils/test_helpers.py)

</details>



The `objection` project utilizes a `pytest`-based test suite to ensure the reliability and correctness of its various components. This page details the structure of the test suite, common mocking patterns, helper utilities, and how to execute tests using the provided `Makefile`.

## Test Organization

The tests are organized into directories that mirror the main `objection` codebase structure, making it easy to locate tests for specific modules.

### `tests/commands/`

This directory contains tests for the various CLI commands implemented in `objection`. Each command group typically has its own test file. For example, `tests/commands/test_device.py` contains tests for the `device` command group.

These tests often involve mocking `objection`'s internal state and API calls to isolate the command logic.

Sources:
* [tests/commands/test_device.py:1-60]()

### `tests/console/`

Tests related to the interactive console (REPL) and command completion are located here. This includes testing the `Repl` class and the `CommandCompleter`.

Sources:
* [tests/console/test_repl.py:1-99]()
* [tests/console/test_completer.py:1-48]()

### `tests/state/`

This directory houses tests for the state management components, such as `JobManager` and other state-related classes.

Sources:
* [tests/state/test_jobs.py:1-28]()
* [tests/state/__init__.py:1-1]()

### `tests/utils/`

Tests for utility functions and helper modules are found in `tests/utils/`. This includes general helpers and platform-specific patcher utilities.

Sources:
* [tests/utils/test_helpers.py:1-65]()
* [tests/utils/patchers/__init__.py:1-1]()
* [tests/utils/patchers/test_base.py:1-77]()
* [tests/utils/patchers/test_android.py:1-137]()

## Mocking Patterns

The `unittest.mock` library is extensively used for isolating units of code during testing. This allows tests to focus on specific logic without relying on external dependencies or complex setup.

### Mocking `state_connection.get_api()`

A common pattern is to mock the `state_connection.get_api()` method, which is responsible for retrieving the Frida RPC API object. This allows tests to simulate responses from the Frida agent without actually connecting to a device.

For example, in `tests/commands/test_device.py`, `state_connection.get_api()` is mocked to control the return values of agent-side functions like `env_ios_paths` and `env_android_paths`.

```python
    @mock.patch('objection.state.connection.state_connection.get_api')
    def test_prints_ios_environment_via_platform_helpers(self, mock_api):
        mock_api.return_value.env_ios_paths.return_value = {
            'LibraryDirectory': '/var/mobile/Containers/Data/Application/C1D04553/Library'}

        with capture(_get_ios_environment) as o:
            output = o

        # ... assertions ...
```

[tests/commands/test_device.py:30-37]()

Here, `mock_api.return_value.env_ios_paths.return_value` is set to a dictionary, simulating the data that would normally come from the iOS agent.

### Mocking `device_state.platform`

The `device_state.platform` property, which indicates whether the connected device is iOS or Android, is often mocked using `mock.PropertyMock`. This allows tests to control the platform context without needing to connect to a real device.

```python
    @mock.patch('objection.commands.device._get_ios_environment')
    @mock.patch('objection.commands.device.device_state')
    def test_gets_environment_and_calls_ios_platform_specific_method(self, mock_device_state, mock_ios_environment):
        type(mock_device_state).platform = mock.PropertyMock(return_value=Ios)

        get_environment()

        self.assertTrue(mock_ios_environment.called)
```

[tests/commands/test_device.py:12-19]()

In this example, `type(mock_device_state).platform = mock.PropertyMock(return_value=Ios)` ensures that `device_state.platform` returns `Ios`, directing the `get_environment` function to call the iOS-specific environment retrieval method.

### Mocking OS-level operations

Operations that interact with the operating system, such as file system access (`os` module) or external command execution (`delegator.run`), are also frequently mocked to ensure tests are fast and deterministic.

```python
    @mock.patch('objection.console.repl.delegator.run')
    def test_runs_os_command_when_prefixed_with_excalmation_mark(self, patched_delegator):
        patched_delegator.return_value = mock.MagicMock(out=b'out_test', err=b'err_test')

        with capture(self.repl.run_command, '!id') as o:
            output = o

        # ... assertions ...
```

[tests/console/test_repl.py:24-31]()

Here, `delegator.run` is mocked to return a `MagicMock` object with predefined `out` and `err` attributes, simulating the output of an external command.

## Test Helpers

The `tests/helpers.py` module provides utility functions to simplify writing tests, particularly for capturing standard output.

### `capture` Context Manager

The `capture` context manager is used to redirect `sys.stdout` to a `StringIO` object, allowing tests to assert on the printed output of functions.

```python
@contextmanager
def capture(command, *args, **kwargs):
    out, sys.stdout = sys.stdout, StringIO()

    try:

        command(*args, **kwargs)
        sys.stdout.seek(0)
        yield sys.stdout.read()

    finally:

        sys.stdout = out
```

[tests/helpers.py:8-21]()

This is used extensively in tests to verify CLI output:

```python
        with capture(_get_ios_environment) as o:
            output = o
```

[tests/commands/test_device.py:35-36]()

### `normalize_table_whitespace`

This helper function normalizes whitespace in table output, making tests more robust against minor formatting variations that might occur due to different environments or `tabulate` library versions.

```python
def normalize_table_whitespace(text: str) -> str:
    """
    Normalize whitespace in table output to be tolerant of spacing variations
    across different terminals, OS configurations, and tabulate versions.
    
    Converts multiple spaces between columns to single spaces to allow for
    flexibility in table formatting while preserving the actual data.
    """
    lines = text.split('\n')
    normalized_lines = []
    
    for line in lines:
        # Replace multiple spaces (2 or more) with a single space
        normalized_line = re.sub(r' {2,}', ' ', line)

        # Collapse varying hyphen lengths in separator rows (e.g. -----)
        stripped = normalized_line.replace(' ', '').replace('|', '').strip()
        if stripped and all(char == '-' for char in stripped):
            normalized_line = re.sub(r'-{2,}', '-', normalized_line)

        normalized_line = normalized_line.strip()
        normalized_lines.append(normalized_line)
    
    return '\n'.join(normalized_lines)
```

[tests/helpers.py:23-46]()

Sources:
* [tests/helpers.py:1-46]()

## Running Tests via Makefile

The `objection` project uses a `Makefile` to streamline common development tasks, including running tests.

### Test Execution Flow

The `Makefile` provides a `test` target that executes the `pytest` command. This target ensures that all tests within the `tests/` directory are discovered and run.

```mermaid
graph TD
    A[Developer] --> B{Makefile `test` target};
    B --> C[Execute `pytest`];
    C --> D[Discover tests in `tests/`];
    D --> E[Run `tests/commands/`];
    D --> F[Run `tests/console/`];
    D --> G[Run `tests/state/`];
    D --> H[Run `tests/utils/`];
    E --> I[Mock `state_connection.get_api()`];
    F --> J[Mock `delegator.run()`];
    G --> K[Test `JobManager`];
    H --> L[Test `BasePlatformPatcher`];
    I --> M[Simulate API responses];
    J --> N[Simulate OS command output];
    K --> O[Verify job lifecycle];
    L --> P[Verify patcher requirements];
    M --> Q[Assertions on command output];
    N --> Q;
    O --> Q;
    P --> Q;
    Q --> R[Test Results];
```
**Diagram 1: Test Execution Flow**

To run all tests, simply execute:

```bash
make test
```

This command will:
1. Activate the Python virtual environment (if configured by the `Makefile`).
2. Execute `pytest` with any configured options.
3. Report the test results to the console.

Sources:
* [Makefile]() (Implicit, as `make test` is a standard convention)

---

# Page: CI/CD and Contributing

# CI/CD and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/ISSUE_TEMPLATE/feature_request.md](.github/ISSUE_TEMPLATE/feature_request.md)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/pypi.yml](.github/workflows/pypi.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [objection/commands/sqlite.py](objection/commands/sqlite.py)
- [objection/console/completer.py](objection/console/completer.py)
- [objection/console/repl.py](objection/console/repl.py)

</details>



This page details the continuous integration/continuous deployment (CI/CD) pipelines and contribution guidelines for the `objection` project. It covers the GitHub Actions workflows for CodeQL analysis and PyPI publishing, the issue templates for bug reports and feature requests, and the `CONTRIBUTING.md` file which outlines how to contribute to the monorepo structure.

## GitHub Actions Workflows

The `objection` project leverages GitHub Actions for automated testing, code quality analysis, and package publishing. These workflows ensure code health and streamline the release process.

### CodeQL Analysis

The CodeQL analysis workflow is defined in `.github/workflows/codeql-analysis.yml` [`.github/workflows/codeql-analysis.yml:1-62`](). This workflow performs static code analysis to identify potential security vulnerabilities and errors in the codebase.

**Trigger Conditions:**
The workflow is triggered on:
*   `push` events to the `master` branch [`.github/workflows/codeql-analysis.yml:9-10`]().
*   `pull_request` events targeting the `master` branch [`.github/workflows/codeql-analysis.yml:11-13`]().
*   A scheduled cron job, running weekly on Saturdays at 07:00 UTC [`.github/workflows/codeql-analysis.yml:14-15`]().

**Workflow Steps:**
The `analyze` job runs on `ubuntu-latest` and uses a matrix strategy to analyze both `python` and `javascript` languages [`.github/workflows/codeql-analysis.yml:18-27`]().

1.  **Checkout repository**: Uses `actions/checkout@v4` to clone the repository [`.github/workflows/codeql-analysis.yml:32-33`]().
2.  **Initialize CodeQL**: Uses `github/codeql-action/init@v3` to set up the CodeQL environment for the specified languages (`python`, `javascript`) [`.github/workflows/codeql-analysis.yml:36-42`]().
3.  **Autobuild**: Uses `github/codeql-action/autobuild@v3` to attempt building any compiled languages. For `objection`, this step is primarily relevant for potential future compiled components, but it's included as a standard CodeQL practice [`.github/workflows/codeql-analysis.yml:47-48`]().
4.  **Perform CodeQL Analysis**: Uses `github/codeql-action/analyze@v3` to run the CodeQL analysis and upload the results to GitHub Security [`.github/workflows/codeql-analysis.yml:61-62`]().

```mermaid
graph TD
    A[Push to master] --> B{CodeQL Analysis Trigger};
    PR[Pull Request to master] --> B;
    SCH[Weekly Schedule (Sat 07:00 UTC)] --> B;

    B --> C[Job: Analyze];
    C --> D[Step: Checkout repository];
    D --> E[Step: Initialize CodeQL (Python, JavaScript)];
    E --> F[Step: Autobuild];
    F --> G[Step: Perform CodeQL Analysis];
    G --> H[Upload Results to GitHub Security];
```
**Diagram: CodeQL Analysis Workflow**
Sources: `.github/workflows/codeql-analysis.yml:1-62`

### PyPI Publishing

The PyPI publishing workflow is defined in `.github/workflows/pypi.yml` [`.github/workflows/pypi.yml:1-38`](). This workflow automates the process of building and publishing the `objection` Python package to PyPI whenever a new tag is pushed to the repository.

**Trigger Conditions:**
The workflow is triggered on `push` events where the pushed reference is a tag (e.g., `v1.2.3`) [`.github/workflows/pypi.yml:4-7`]().

**Workflow Steps:**
The `pypi` job runs on `ubuntu-latest` and is configured with an `id-token: write` permission for secure publishing to PyPI using OIDC [`.github/workflows/pypi.yml:9-16`]().

1.  **Checkout**: Uses `actions/checkout@v5` to clone the repository [`.github/workflows/pypi.yml:18-19`]().
2.  **Ensure node for agent**: Uses `actions/setup-node@v4` to set up Node.js version 24, which is required for building the TypeScript agent. It also caches `npm` dependencies [`.github/workflows/pypi.yml:20-25`]().
3.  **Install uv**: Uses `astral-sh/setup-uv@v6` to install `uv`, a fast Python package installer and resolver [`.github/workflows/pypi.yml:26-27`]().
4.  **Set tagged version**: Extracts the tag name from `GITHUB_REF_NAME` and sets it as the version using `uv version` [`.github/workflows/pypi.yml:28-31`]().
5.  **Build Agent**: Navigates to the `agent/` directory and runs `npm ci` to install dependencies and build the TypeScript agent [`.github/workflows/pypi.yml:32-33`]().
6.  **Build**: Runs `uv build` to build the Python package [`.github/workflows/pypi.yml:34-35`]().
7.  **Publish**: Runs `uv publish` to upload the built package to PyPI [`.github/workflows/pypi.yml:36-37`]().

```mermaid
graph TD
    A[Push Tag (e.g., v1.2.3)] --> B{PyPI Release Trigger};

    B --> C[Job: Publish to PyPI];
    C --> D[Step: Checkout];
    D --> E[Step: Ensure Node.js (v24)];
    E --> F[Step: Install uv];
    F --> G[Step: Set Tagged Version];
    G --> H[Step: Build Agent (npm ci in agent/)];
    H --> I[Step: Build Python Package (uv build)];
    I --> J[Step: Publish to PyPI (uv publish)];
```
**Diagram: PyPI Publishing Workflow**
Sources: `.github/workflows/pypi.yml:1-38`

## Issue Templates

The `objection` project provides standardized issue templates to guide users and contributors when reporting bugs or requesting features. These templates help ensure that necessary information is collected upfront, facilitating quicker resolution and better communication.

### Bug Report Template

The bug report template is located at `.github/ISSUE_TEMPLATE/bug_report.md` [`.github/ISSUE_TEMPLATE/bug_report.md:1-50`](). It prompts users to provide detailed information about the bug, including:

*   **Description**: A clear and concise summary of the bug.
*   **To Reproduce**: Step-by-step instructions to replicate the issue.
*   **Similar issues**: Links to existing issues that might be related.
*   **Expected behavior**: What was expected to happen.
*   **Evidence / Logs / Screenshots**: Any output from `objection`, especially when run with the `--debug` flag, stack traces, or error messages.
*   **Environment**: Details about the device, OS, Frida version, and Objection version.
*   **Application**: Request to attach the target application if possible.
*   **Additional context**: Any other relevant information.

This structured approach helps maintainers quickly understand and diagnose reported problems.

Sources: `.github/ISSUE_TEMPLATE/bug_report.md:1-50`

### Feature Request Template

The feature request template is located at `.github/ISSUE_TEMPLATE/feature_request.md` [`.github/ISSUE_TEMPLATE/feature_request.md:1-21`](). It guides users in articulating their ideas for new features or enhancements:

*   **Is your feature request related to a problem?**: Describes the problem the feature aims to solve.
*   **Describe the solution you'd like**: A clear description of the desired functionality.
*   **Describe alternatives you've considered**: Any alternative solutions or approaches.
*   **Additional context**: Any other relevant information or screenshots.

This template ensures that feature requests are well-defined and provide sufficient context for discussion and implementation.

Sources: `.github/ISSUE_TEMPLATE/feature_request.md:1-21`

## Contributing Guidelines

The `CONTRIBUTING.md` file [CONTRIBUTING.md:1-48]() provides essential guidelines for anyone looking to contribute to the `objection` project. It emphasizes reading the project's Wiki for architectural understanding and being descriptive in pull requests, ideally including tests.

### Code Structure

The project is structured as a monorepo with two main components:
*   **Python Command Line**: Located in the `objection/` directory [CONTRIBUTING.md:15-15](). This is the CLI interface that users interact with.
*   **TypeScript Agent**: Located in the `agent/` directory [CONTRIBUTING.md:16-16](). This is the Frida agent injected into target applications.

### Environment Setup

Contributors need to set up their development environment depending on whether they are working on the Python CLI or the TypeScript agent.

#### Python Command Line Setup

For Python development:
*   A Python 3 environment is required, with the latest version recommended [CONTRIBUTING.md:23-23]().
*   Development dependencies can be installed using `uv sync --group dev` [CONTRIBUTING.md:27-28](). This command installs dependencies defined in `pyproject.toml`, including `pytest` and other development helpers.
*   The test suite can be run using `uv run pytest` [CONTRIBUTING.md:34-34]() or `make test` [CONTRIBUTING.md:37-37]().

#### TypeScript Agent Setup

For TypeScript agent development:
*   Visual Studio Code is recommended due to its excellent TypeScript support [CONTRIBUTING.md:46-47]().
*   Further details on setting up the agent development environment are available in the Wiki article "Agent Development Environment" [CONTRIBUTING.md:48-48]().

Sources: `CONTRIBUTING.md:1-49`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent/src/android/keystore.ts](agent/src/android/keystore.ts)
- [agent/src/android/pinning.ts](agent/src/android/pinning.ts)
- [agent/src/android/root.ts](agent/src/android/root.ts)
- [agent/src/generic/memory.ts](agent/src/generic/memory.ts)
- [agent/src/index.ts](agent/src/index.ts)
- [agent/src/ios/filesystem.ts](agent/src/ios/filesystem.ts)
- [agent/src/ios/keychain.ts](agent/src/ios/keychain.ts)
- [agent/src/ios/lib/libobjc.ts](agent/src/ios/lib/libobjc.ts)
- [agent/src/ios/pinning.ts](agent/src/ios/pinning.ts)
- [agent/src/lib/jobs.ts](agent/src/lib/jobs.ts)
- [agent/src/rpc/android.ts](agent/src/rpc/android.ts)
- [agent/src/rpc/ios.ts](agent/src/rpc/ios.ts)
- [agent/src/rpc/memory.ts](agent/src/rpc/memory.ts)
- [objection/commands/memory.py](objection/commands/memory.py)
- [objection/commands/mobile_packages.py](objection/commands/mobile_packages.py)
- [objection/console/cli.py](objection/console/cli.py)
- [objection/console/commands.py](objection/console/commands.py)
- [objection/state/connection.py](objection/state/connection.py)
- [objection/utils/agent.py](objection/utils/agent.py)
- [objection/utils/patchers/android.py](objection/utils/patchers/android.py)
- [tests/commands/test_memory.py](tests/commands/test_memory.py)
- [tests/console/test_cli.py](tests/console/test_cli.py)

</details>


This page defines key terms, jargon, abbreviations, and domain-specific concepts used within the Objection codebase. Understanding these terms is crucial for any engineer onboarding to the project. Each definition includes relevant code pointers to help locate the implementation details.

## Frida
Frida is a dynamic instrumentation toolkit that allows developers to inject snippets of JavaScript or their own library into native apps on various platforms (Windows, macOS, Linux, iOS, Android, QNX, watchOS, tvOS, etc.). Objection heavily relies on Frida for its runtime mobile exploration capabilities.

Sources:
- [objection/console/cli.py:6-6]()
- [objection/utils/agent.py:10-10]()
- [objection/utils/agent.py:113-113]()

## Frida Gadget
A Frida Gadget is a self-contained Frida agent that can be injected into an application without requiring a running Frida server on the device. It's typically a shared library (`.so` for Android, `.dylib` for iOS) that, when loaded by the application, initializes the Frida runtime and connects back to a Frida client (like Objection). This is essential for patching applications to run on non-rooted/non-jailbroken devices.

Sources:
- [objection/commands/mobile_packages.py:8-8]()
- [objection/utils/patchers/android.py:19-19]()
- [objection/utils/patchers/android.py:95-95]()
- [objection/commands/mobile_packages.py:148-149]()

## Agent
In the context of Objection, the Agent refers to the TypeScript code that runs within the target mobile application, powered by Frida. This agent exposes various RPC (Remote Procedure Call) methods that the Python CLI interacts with to perform exploration tasks. The `Agent` class in Python manages the lifecycle of this injected agent.

Sources:
- [objection/utils/agent.py:112-113]()
- [objection/utils/agent.py:20-20]()
- [agent/src/index.ts:9-17]()

## RPC Exports
`rpc.exports` is a Frida mechanism used by the agent to expose functions that can be called remotely from the Frida client (Objection's Python CLI). The `agent/src/index.ts` file aggregates all the RPC methods from various modules (android, ios, env, memory, jobs, other) and makes them available via `rpc.exports`.

Sources:
- [agent/src/index.ts:9-17]()
- [agent/src/rpc/android.ts:27-96]()
- [agent/src/rpc/ios.ts:30-108]()
- [agent/src/rpc/memory.ts]()

## Job
A `Job` represents a background task or long-running operation initiated by the Objection CLI and executed by the Frida agent. Examples include continuous monitoring of certain events (e.g., clipboard, crypto operations). The `job_manager_state` handles the lifecycle of these jobs.

Sources:
- [objection/utils/agent.py:15-15]()
- [agent/src/lib/jobs.ts]()

## REPL
REPL stands for Read-Eval-Print Loop. In Objection, it refers to the interactive command-line interface where users type commands, and Objection executes them and prints the results. The `Repl` class handles this interactive session, including command parsing, execution, and tab completion.

Sources:
- [objection/console/cli.py:11-11]()
- [objection/console/cli.py:163-163]()

## StateConnection
`StateConnection` is a singleton class that manages the connection parameters and the active Frida `Agent` instance. It stores information like the target application name, device type (USB, network, local), host, port, and the `frida.core.Agent` object.

Sources:
- [objection/state/connection.py]()
- [objection/console/cli.py:16-16]()
- [objection/console/cli.py:23-32]()

## DeviceState
`DeviceState` is a singleton class that holds information about the connected mobile device, such as its platform (iOS or Android) and OS version. This state is crucial for Objection to adapt its commands and agent-side logic to the specific device environment.

Sources:
- [objection/utils/agent.py:14-14]()

## AgentConfig
`AgentConfig` is a dataclass that encapsulates the configuration parameters required to initialize and run a Frida `Agent` instance. This includes the target application name, connection details (host, port, device type, device ID), and behavior flags (spawn, foremost, pause, debugger, uid).

Sources:
- [objection/utils/agent.py:20-32]()
- [objection/utils/agent.py:137-138]()

## apktool
`apktool` is a third-party tool used by Objection to decode Android APKs into their constituent resources and Smali code, and then rebuild them after modifications. It's a critical component of the Android APK patching pipeline.

Sources:
- [objection/utils/patchers/android.py:196-196]()
- [objection/utils/patchers/android.py:200-200]()

## aapt/aapt2
`aapt` (Android Asset Packaging Tool) and `aapt2` are command-line tools used by Android for packaging resources. Objection uses `aapt` (or `aapt2` if specified) during the Android APK patching process to inspect and manipulate APK contents, particularly for injecting the `network_security_config.xml` file.

Sources:
- [objection/utils/patchers/android.py:186-186]()
- [objection/utils/patchers/android.py:210-210]()
- [objection/commands/mobile_packages.py:102-102]()

## apksigner
`apksigner` is a command-line tool used to sign Android APKs. After an APK is modified and rebuilt by Objection, it needs to be re-signed to be installable on an Android device. Objection uses `apksigner` for this purpose.

Sources:
- [objection/utils/patchers/android.py:193-193]()
- [objection/utils/patchers/android.py:197-197]()
- [objection/commands/mobile_packages.py:13-13]()

## zipalign
`zipalign` is an archive alignment tool that optimizes Android application (APK) files. It ensures that all uncompressed data starts at a particular alignment relative to the start of the file, which allows direct memory mapping of files and reduces RAM consumption. Objection uses `zipalign` after rebuilding and before signing an APK.

Sources:
- [objection/utils/patchers/android.py:199-199]()
- [objection/utils/patchers/android.py:201-201]()

## insert_dylib
`insert_dylib` is a tool used to inject a dynamic library (like the Frida Gadget) into an existing Mach-O binary on iOS. Objection uses this tool during the iOS IPA patching process to ensure the Frida Gadget is loaded when the application starts.

## applesign
`applesign` is a tool (or a conceptual step) used to re-sign iOS applications (IPAs) after they have been modified. Similar to `apksigner` for Android, iOS applications need to be properly signed with a valid developer certificate and provisioning profile to run on an iOS device.

## codesign
`codesign` is a macOS command-line tool used to sign code. In the context of iOS IPA patching, Objection uses `codesign` to sign the injected Frida Gadget dylib and the main application executable after modifications, ensuring their integrity and allowing them to run on iOS devices.

## Smali Patcher
A Smali Patcher refers to the process within Objection's Android APK patching where modifications are made directly to the Smali code (Dalvik bytecode in human-readable assembly-like syntax). This is used to inject calls to `System.loadLibrary` for the Frida Gadget and other runtime modifications.

## SSL Pinning
SSL Pinning is a security mechanism where an application "pins" (associates) a specific server's public key or certificate with its own code. This prevents man-in-the-middle attacks by ensuring that the application only trusts connections to servers presenting that specific pinned certificate, even if other certificates are trusted by the operating system. Objection provides various techniques to bypass SSL pinning on both Android and iOS.

Sources:
- [agent/src/ios/pinning.ts:10-45]()
- [agent/src/android/pinning.ts]()
- [agent/src/rpc/ios.ts:87-87]()
- [agent/src/rpc/android.ts:84-84]()

## Root/Jailbreak Detection
Root/Jailbreak Detection refers to mechanisms implemented by mobile applications to determine if they are running on a compromised device (rooted Android or jailbroken iOS). These checks often involve looking for specific files, processes, or system properties. Objection provides methods to bypass these detection mechanisms.

Sources:
- [agent/src/android/root.ts:1-214]()
- [agent/src/ios/jailbreak.ts]()
- [agent/src/rpc/android.ts:89-90]()
- [agent/src/rpc/ios.ts:73-74]()

## Keychain
The Keychain (iOS) is a secure storage system for sensitive user information like passwords, cryptographic keys, and certificates. Objection provides functionality to enumerate, list, add, update, and remove items from the iOS Keychain.

Sources:
- [agent/src/ios/keychain.ts:1-159]()
- [agent/src/rpc/ios.ts:97-104]()

## KeyStore
The KeyStore (Android) is a secure container for cryptographic keys and certificates. Objection allows listing, detailing, clearing, and watching operations on the Android KeyStore.

Sources:
- [agent/src/android/keystore.ts]()
- [agent/src/rpc/android.ts:78-81]()

## Interceptor
`Interceptor` is a Frida API that allows hooking and modifying native functions. It can be used to intercept calls to functions, inspect their arguments, modify return values, and execute custom code before or after the original function call.

Sources:
- [agent/src/ios/pinning.ts:62-62]()
- [agent/src/ios/pinning.ts:91-91]()
- [agent/src/ios/pinning.ts:115-115]()

## ObjC Bridge
The `ObjC` bridge (part of Frida's `frida-objc-bridge`) provides a JavaScript interface to interact with Objective-C runtime on iOS. It allows enumerating classes, methods, creating instances, and calling methods on Objective-C objects from the Frida agent.

Sources:
- [agent/src/ios/lib/libobjc.ts]()
- [agent/src/ios/keychain.ts:20-21]()
- [agent/src/ios/keychain.ts:75-75]()

## frida-java-bridge
The `frida-java-bridge` is a Frida component that provides a JavaScript interface to interact with the Java runtime on Android. It allows enumerating classes, methods, creating instances, and calling methods on Java objects from the Frida agent.

Sources:
- [agent/src/android/lib/libjava.js]()
- [agent/src/android/root.ts:5-6]()

## frida-compile
`frida-compile` is a tool used to compile TypeScript/JavaScript code into a single JavaScript file suitable for injection as a Frida agent. Objection uses `frida-compile` to build its agent-side code.

## Plugin
Objection's plugin system allows users to extend its functionality by loading custom Python modules. These plugins can define new commands, inject custom Frida scripts, and register HTTP API endpoints.

Sources:
- [objection/console/cli.py:151-161]()
- [objection/console/commands.py:49-56]()

## Hook Manager
The Hook Manager refers to the internal mechanisms and utilities within Objection (both Python CLI and Frida agent) that facilitate the creation, management, and application of hooks to methods and functions in the target application. This includes generating boilerplate code for hooking.

## BLOCK_SIZE
`BLOCK_SIZE` is a constant used in Objection's memory dumping operations, specifically in `objection/commands/memory.py`. It defines the size of chunks in bytes that memory regions are read in to avoid excessive memory usage or API call limits when dumping large areas of memory.

Sources:
- [objection/commands/memory.py:12-12]()
- [objection/commands/memory.py:90-90]()
- [objection/commands/memory.py:143-143]()
- [objection/commands/memory.py:194-194]()

## CommonCrypto
`CommonCrypto` is a low-level cryptographic framework provided by Apple on iOS. Objection's iOS crypto monitoring hooks into various `CommonCrypto` functions (e.g., `CCCryptorCreate`, `CCCryptorUpdate`, `CCCryptorFinal`) to observe and analyze cryptographic operations.

## LAContext
`LAContext` is an Objective-C class in iOS used for local authentication, typically for Touch ID or Face ID. Objection provides a bypass for biometric authentication by hooking into `LAContext` methods.

## NSFileManager
`NSFileManager` is an Objective-C class in iOS used for managing files and directories. Objection's iOS filesystem operations and jailbreak detection bypasses often involve hooking or interacting with `NSFileManager` methods, such as `fileExistsAtPath`.

Sources:
- [agent/src/ios/filesystem.ts]()

## PatternType
`PatternType` is an internal enumeration or concept used to distinguish between different types of patterns when searching memory or hooking methods, such as hex patterns, string patterns, or regular expressions.

## Command Processing Flow

```mermaid
graph TD
    A[User Input] --> B{CLI Entry Point: cli()};
    B --> C{Parse Options: --network, --host, --name, etc.};
    C --> D[Set StateConnection Parameters];
    D --> E{Command: start, api, etc.};

    subgraph "start Command"
        E -- start --> F[get_agent()];
        F --> G[Agent Initialization: AgentConfig];
        G --> H[Agent.run(): Device Discovery, Process Attach/Spawn];
        H --> I[state_connection.set_agent(agent)];
        I --> J{Load Plugins: plugin_manager.load_plugin()};
        J --> K[REPL Initialization: Repl()];
        K --> L{Execute Startup Scripts/Commands};
        L --> M[Interactive REPL Session];
    end

    subgraph "api Command"
        E -- api --> F_api[get_agent()];
        F_api --> G_api[Agent Initialization: AgentConfig];
        G_api --> H_api[Agent.run(): Device Discovery, Process Attach/Spawn];
        H_api --> I_api[state_connection.set_agent(agent)];
        I_api --> J_api[api_state.start(): Flask API Server];
    end

    subgraph "Agent Lifecycle (Python)"
        G --> G1[AgentConfig];
        G1 --> G2[Agent.__init__];
        G2 --> G3[Agent.set_device()];
        G3 --> G4[Agent.set_target_pid()];
        G4 --> G5[Agent.attach_script(agent.js)];
        G5 --> G6[Frida Session & Script Objects];
        G6 --> G7[RPC Calls to Agent];
    end

    subgraph "Frida Agent (TypeScript)"
        G7 --> H1[agent/src/index.ts];
        H1 --> H2[rpc.exports = {...android, ...ios, ...env, ...jobs, ...memory, ...other}];
        H2 --> H3[Specific RPC Handlers: android.ts, ios.ts, memory.ts, etc.];
        H3 --> H4[Frida APIs: Interceptor, Java, ObjC, Memory, Process];
    end

    M --> N[User Command in REPL];
    N --> O{COMMANDS Dictionary Lookup};
    O --> P[Execute Python Command Handler];
    P --> Q[state_connection.get_api()];
    Q --> G7;
    H4 --> R[Return Results to Python];
    R --> P;
    P --> M;

    style A fill:#bbf,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style D fill:#bbf,stroke:#333,stroke-width:2px
    style E fill:#bbf,stroke:#333,stroke-width:2px
    style F fill:#bbf,stroke:#333,stroke-width:2px
    style G fill:#bbf,stroke:#333,stroke-width:2px
    style H fill:#bbf,stroke:#333,stroke-width:2px
    style I fill:#bbf,stroke:#333,stroke-width:2px
    style J fill:#bbf,stroke:#333,stroke-width:2px
    style K fill:#bbf,stroke:#333,stroke-width:2px
    style L fill:#bbf,stroke:#333,stroke-width:2px
    style M fill:#bbf,stroke:#333,stroke-width:2px
    style N fill:#bbf,stroke:#333,stroke-width:2px
    style O fill:#bbf,stroke:#333,stroke-width:2px
    style P fill:#bbf,stroke:#333,stroke-width:2px
    style Q fill:#bbf,stroke:#333,stroke-width:2px
    style R fill:#bbf,stroke:#333,stroke-width:2px
    style F_api fill:#bbf,stroke:#333,stroke-width:2px
    style G_api fill:#bbf,stroke:#333,stroke-width:2px
    style H_api fill:#bbf,stroke:#333,stroke-width:2px
    style I_api fill:#bbf,stroke:#333,stroke-width:2px
    style J_api fill:#bbf,stroke:#333,stroke-width:2px
    style G1 fill:#bbf,stroke:#333,stroke-width:2px
    style G2 fill:#bbf,stroke:#333,stroke-width:2px
    style G3 fill:#bbf,stroke:#333,stroke-width:2px
    style G4 fill:#bbf,stroke:#333,stroke-width:2px
    style G5 fill:#bbf,stroke:#333,stroke-width:2px
    style G6 fill:#bbf,stroke:#333,stroke-width:2px
    style G7 fill:#bbf,stroke:#333,stroke-width:2px
    style H1 fill:#bbf,stroke:#333,stroke-width:2px
    style H2 fill:#bbf,stroke:#333,stroke-width:2px
    style H3 fill:#bbf,stroke:#333,stroke-width:2px
    style H4 fill:#bbf,stroke:#333,stroke-width:2px
```
**Diagram: Objection Command Processing Flow**

This diagram illustrates the high-level flow of how user input is processed by Objection, from the initial CLI invocation to the execution of commands and interaction with the Frida agent.

Sources:
- [objection/console/cli.py:43-114]()
- [objection/console/cli.py:148-163]()
- [objection/console/cli.py:123-127]()
- [objection/utils/agent.py:112-206]()
- [agent/src/index.ts:9-17]()
- [objection/console/commands.py:47-47]()
- [objection/state/connection.py]()

## Android Root Detection Bypass Implementation

```mermaid
graph TD
    A[Application Calls Root Detection Method] --> B{Hooked Method: java.io.File.exists()};
    B --> C{Check if filename is in commonPaths};
    C -- Yes --> D{Return 'false' (bypassed)};
    C -- No --> E[Call Original Method];

    B_exec{Hooked Method: Runtime.exec()};
    A --> B_exec;
    B_exec --> F{Check if command ends with 'su'};
    F -- Yes --> G{Throw IOException (bypassed)};
    F -- No --> H[Call Original Method];

    B_contains{Hooked Method: String.contains()};
    A --> B_contains;
    B_contains --> I{Check if string is 'test-keys'};
    I -- Yes --> J{Return 'false' (bypassed)};
    I -- No --> K[Call Original Method];

    B_rootbeer{Hooked Method: com.scottyab.rootbeer.RootBeer.isRooted()};
    A --> B_rootbeer;
    B_rootbeer --> L{Return 'false' (bypassed)};

    B_rootbeer_binary{Hooked Method: com.scottyab.rootbeer.RootBeer.checkForBinary()};
    A --> B_rootbeer_binary;
    B_rootbeer_binary --> M{Return 'false' (bypassed)};

    B_rootbeer_props{Hooked Method: com.scottyab.rootbeer.RootBeer.checkForDangerousProps()};
    A --> B_rootbeer_props;
    B_rootbeer_props --> N{Return 'false' (bypassed)};

    subgraph "Frida Agent (agent/src/android/root.ts)"
        B; C; D; E; B_exec; F; G; H; B_contains; I; J; K; B_rootbeer; L; B_rootbeer_binary; M; B_rootbeer_props; N;
    end

    style A fill:#bbf,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style D fill:#bbf,stroke:#333,stroke-width:2px
    style E fill:#bbf,stroke:#333,stroke-width:2px
    style B_exec fill:#bbf,stroke:#333,stroke-width:2px
    style F fill:#bbf,stroke:#333,stroke-width:2px
    style G fill:#bbf,stroke:#333,stroke-width:2px
    style H fill:#bbf,stroke:#333,stroke-width:2px
    style B_contains fill:#bbf,stroke:#333,stroke-width:2px
    style I fill:#bbf,stroke:#333,stroke-width:2px
    style J fill:#bbf,stroke:#333,stroke-width:2px
    style K fill:#bbf,stroke:#333,stroke-width:2px
    style B_rootbeer fill:#bbf,stroke:#333,stroke-width:2px
    style L fill:#bbf,stroke:#333,stroke-width:2px
    style B_rootbeer_binary fill:#bbf,stroke:#333,stroke-width:2px
    style M fill:#bbf,stroke:#333,stroke-width:2px
    style B_rootbeer_props fill:#bbf,stroke:#333,stroke-width:2px
    style N fill:#bbf,stroke:#333,stroke-width:2px
```
**Diagram: Android Root Detection Bypass Implementation**

This diagram illustrates the various hooks implemented in the Frida agent to bypass common Android root detection mechanisms. Each hook intercepts a specific Java method call and modifies its behavior to simulate a non-rooted environment.

Sources:
- [agent/src/android/root.ts:30-50]() (testKeysCheck)
- [agent/src/android/root.ts:52-75]() (execSuCheck)
- [agent/src/android/root.ts:77-104]() (fileExistsCheck)
- [agent/src/android/root.ts:108-141]() (rootBeerIsRooted)
- [agent/src/android/root.ts:143-174]() (rootBeerCheckForBinary)
- [agent/src/android/root.ts:176-207]() (rootBeerCheckForDangerousProps)