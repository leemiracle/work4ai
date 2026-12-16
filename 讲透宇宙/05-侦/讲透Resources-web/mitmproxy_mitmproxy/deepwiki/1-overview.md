<!-- source: DeepWiki mcp.deepwiki.com · repo mitmproxy/mitmproxy · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [mitmproxy/__init__.py](mitmproxy/__init__.py)
- [mitmproxy/io/compat.py](mitmproxy/io/compat.py)
- [mitmproxy/tools/web/index.html](mitmproxy/tools/web/index.html)
- [mitmproxy/version.py](mitmproxy/version.py)

</details>



mitmproxy is a suite of interactive, SSL/TLS-capable intercepting proxies for HTTP/1, HTTP/2, HTTP/3, and WebSockets [README.md:9-10](). It provides a set of tools to inspect, modify, and replay web traffic, serving as a versatile platform for web debugging, penetration testing, and privacy analysis.

## Purpose and Scope

This page introduces the high-level architecture of mitmproxy, its core features, and the relationship between its three primary interfaces: `mitmproxy` (console), `mitmweb` (web), and `mitmdump` (command-line) [README.md:9-14](). It serves as the entry point for technical documentation, bridging natural language concepts to the underlying code entities.

The project version and release configuration are managed centrally in `mitmproxy/version.py` [mitmproxy/version.py:5-10]().

Sources: [README.md:9-14](), [mitmproxy/version.py:5-10]()

## Core Architecture

mitmproxy is built on a modular, event-driven architecture. The system's heart is the central orchestrator and event loop management, coordinating various specialized tool implementations and addons.

### System Orchestration Diagram
The following diagram illustrates how central orchestration classes coordinate interface implementations and managers.

```mermaid
graph TD
    subgraph "Core Orchestration"
        Master["Master (mitmproxy.master.Master)"]
        AddonManager["AddonManager (mitmproxy.addons.AddonManager)"]
        OptManager["OptManager (mitmproxy.optmanager.OptManager)"]
        CommandManager["CommandManager (mitmproxy.command.CommandManager)"]
    end

    subgraph "Interface Implementations"
        ConsoleMaster["ConsoleMaster (mitmproxy.tools.console.master.ConsoleMaster)"]
        WebMaster["WebMaster (mitmproxy.tools.web.master.WebMaster)"]
        DumpMaster["DumpMaster (mitmproxy.tools.dump.DumpMaster)"]
    end

    Master --> AddonManager
    Master --> OptManager
    Master --> CommandManager

    ConsoleMaster -- "extends" --> Master
    WebMaster -- "extends" --> Master
    DumpMaster -- "extends" --> Master
    
    Main["Main Entry (mitmproxy.version)"] --> ConsoleMaster
    MainWeb["Main Entry (mitmproxy.version)"] --> WebMaster
    MainDump["Main Entry (mitmproxy.version)"] --> DumpMaster
```
Sources: [mitmproxy/version.py:5-11]()

### Key Components

*   **Master**: The central controller that manages the `asyncio` event loop and coordinates subsystems.
*   **Flows**: The internal representation of network traffic supporting HTTP, TCP, UDP, and DNS.
*   **Addon System**: The primary extensibility mechanism managed by the `AddonManager`. Most core features are implemented as addons that react to event hooks.
*   **Options**: A reactive configuration system managed by `OptManager`. It supports dynamic updates and type validation.

Sources: [mitmproxy/version.py:5-11]()

## Protocol Support and Proxy Modes

mitmproxy supports a wide array of proxy modes and protocols, allowing it to be deployed in various network environments. It handles HTTP/1, HTTP/2, WebSockets [README.md:9-10](), and raw traffic.

### Proxy Handling Architecture
This diagram maps the version representation and compatibility utilities provided across package modules.

```mermaid
graph TD
    subgraph "Version and Compatibility (mitmproxy)"
        VersionModule["version (mitmproxy.version)"]
        CompatModule["compat (mitmproxy.io.compat)"]
    end

    subgraph "Interfaces"
        MitmproxyTool["mitmproxy (README.md)"]
        MitmdumpTool["mitmdump (README.md)"]
        MitmwebTool["mitmweb (README.md)"]
    end

    VersionModule --> MitmproxyTool
    VersionModule --> MitmdumpTool
    VersionModule --> MitmwebTool
    CompatModule --> VersionModule
```
Sources: [README.md:9-15](), [mitmproxy/version.py:5-10](), [mitmproxy/io/compat.py:1-15]()

### Key Features
*   **Interception**: Modify requests and responses on the fly.
*   **SSL/TLS Interception**: Dynamic certificate generation and inspection [README.md:9-10]().
*   **Scripting**: Write Python scripts to automate traffic transformation.

Sources: [README.md:9-15](), [mitmproxy/version.py:5-11]()

## Next Steps and Child Pages

As a parent page, this section links to detailed child pages covering specific aspects of the project:

*   **[Installation and Setup](#1.1)** — Guide users through installing mitmproxy from various sources (pip, binaries, package managers) and initial configuration, including certificate installation and first-run setup. For details, see [Installation and Setup](#1.1).
*   **[Documentation Site and Project Resources](#1.2)** — Describe the docs/ Hugo site, API docs generation scripts (pdoc templates, api-events/api-render), CLI recordings, and contribution guidelines. For details, see [Documentation Site and Project Resources](#1.2).

Sources: [README.md:16-41]()

---

