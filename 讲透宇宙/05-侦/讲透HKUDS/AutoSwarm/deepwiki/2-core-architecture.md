<!-- source: DeepWiki mcp.deepwiki.com · repo HKUDS/AutoSwarm · page 2 Core Architecture · fetched 2026-11-24 -->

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

