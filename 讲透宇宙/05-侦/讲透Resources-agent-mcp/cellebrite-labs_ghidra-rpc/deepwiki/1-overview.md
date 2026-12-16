<!-- source: DeepWiki mcp.deepwiki.com · repo cellebrite-labs/ghidra-rpc · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)

</details>



`ghidra-rpc` is a CLI-driven reverse engineering skill and background daemon developed at **Cellebrite Labs** `[README.md:1-13]`. It wraps the [Ghidra](https://ghidra-sre.org/) software reverse engineering suite, enabling automated, programmatic binary analysis via structured JSON-RPC over local IPC transports `[README.md:8-11], [AGENTS.md:5-9]`. By keeping an embedded Ghidra JVM warm in a background process, `ghidra-rpc` avoids the heavy startup latency of launching Ghidra repeatedly while preserving all project annotations, renames, and type definitions across sessions `[README.md:73-78]`.

## High-Level Architecture

The system operates across a client-daemon-JVM boundary `[README.md:66-71]`. A command-line client invoked by an LLM agent or human operator communicates via newline-delimited JSON messages `[README.md:67-71]`. On POSIX systems, transport is handled via Unix domain sockets `[AGENTS.md:40-47]`. On Windows, where `AF_UNIX` is unavailable in standard CPython, communication relies on a token-authenticated loopback TCP descriptor `[AGENTS.md:47-51]`. The daemon hosts an in-process Java Virtual Machine running PyGhidra `[AGENTS.md:53-63]`, executing requests against a persistent Ghidra project and database `[README.md:73-78]`.

```mermaid
graph TD
    Client["ghidra_rpc/cli.py"] -->|"JSON / Newline"| Transport["ghidra_rpc/transport.py"]
    Transport -->|"Unix Socket / TCP"| Daemon["ghidra_rpc/daemon.py"]
    Daemon -->|"PyGhidra JVM"| Server["ghidra_rpc/server/main.py"]
    Server -->|"Context & Tools"| GhidraEngine["ghidra_rpc/server/context.py"]
```
Sources: `[AGENTS.md:32-63]`, `[README.md:64-78]`

Repository layout partitions functionality into client-side CLI orchestration, session routing, and an embedded server component containing tool modules `[AGENTS.md:10-109]`.

```mermaid
graph TD
    Repo["ghidra-rpc"] --> ClientPkg["ghidra_rpc/"]
    ClientPkg --> CLI["cli.py"]
    ClientPkg --> Client["client.py"]
    ClientPkg --> Daemon["daemon.py"]
    ClientPkg --> Session["session.py"]
    ClientPkg --> Transport["transport.py"]
    ClientPkg --> ServerPkg["server/"]
    ServerPkg --> ServerMain["main.py"]
    ServerPkg --> Launcher["launcher.py"]
    ServerPkg --> Context["context.py"]
    ServerPkg --> Tools["tools/"]
```
Sources: `[AGENTS.md:32-109]`

## 1.1. Installation & Setup

Setting up `ghidra-rpc` requires matching runtime prerequisites, configuring environment variables, and installing the package `[README.md:29-32]`. The system depends on Ghidra 11+, Java 17+, and Python 3.11+ `[README.md:29]`. The installation environment must define `GHIDRA_INSTALL_DIR` to point to the root directory of the Ghidra installation `[README.md:30]`. The package provides two main entrypoints, `ghidra-rpc` for client commands and `ghidra-rpcd` for daemon execution, managed via project metadata in `pyproject.toml` `[AGENTS.md:16]`.

For detailed prerequisites, `GHIDRA_INSTALL_DIR` configuration, `uv` installation steps, and packaging notes, see [Installation & Setup](#1.1).

Sources: `[README.md:29-32]`, `[AGENTS.md:16-21]`

## 1.2. Quickstart & Workflows

Typical usage sessions start with initializing a daemon against a Ghidra project `[README.md:41-49]`. Operators or automated agents can load binaries, decompile functions, search memory, resolve cross-references, and perform modifications that persist back to project databases `[README.md:15-25, 41-49]`. Structured workflows are documented for specialised reverse engineering scenarios, including analyzing Android APKs and DEX bytecode, executing vulnerability research passes, conducting binary audits, and performing patch analyses `[AGENTS.md:26-30]`.

For step-by-step walkthroughs and domain-specific workflow flows, see [Quickstart & Workflows](#1.2).

Sources: `[README.md:15-49]`, `[AGENTS.md:22-30]`

## 1.3. Troubleshooting

Interacting with an embedded JVM and local IPC layer can occasionally introduce failures such as Java heap exhaustion, orphaned stale sockets, GUI timeouts, display server issues under Wayland, or visibility discrepancies between headless and GUI program analysis states `[AGENTS.md:23]`. Understanding the lifecycle of daemon instances and session lock files helps diagnose and recover from abrupt terminations or environment mismatches.

For common failure modes, JVM heap adjustments, stale socket cleanup, and GUI headless visibility solutions, see [Troubleshooting](#1.3).

Sources: `[AGENTS.md:23]`

---

