<!-- source: DeepWiki mcp.deepwiki.com · repo sensepost/objection · page 1 Overview · fetched 2026-11-16 -->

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

