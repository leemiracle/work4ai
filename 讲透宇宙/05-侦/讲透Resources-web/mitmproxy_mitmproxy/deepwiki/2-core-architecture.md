<!-- source: DeepWiki mcp.deepwiki.com · repo mitmproxy/mitmproxy · page 2 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mitmproxy/addonmanager.py](mitmproxy/addonmanager.py)
- [mitmproxy/addons/script.py](mitmproxy/addons/script.py)
- [mitmproxy/ctx.py](mitmproxy/ctx.py)
- [mitmproxy/master.py](mitmproxy/master.py)
- [mitmproxy/test/taddons.py](mitmproxy/test/taddons.py)
- [test/mitmproxy/addons/test_script.py](test/mitmproxy/addons/test_script.py)
- [test/mitmproxy/proxy/test_server.py](test/mitmproxy/proxy/test_server.py)
- [test/mitmproxy/test_addonmanager.py](test/mitmproxy/test_addonmanager.py)

</details>



The Core Architecture of mitmproxy defines the fundamental components and their relationships that enable the interception, inspection, and modification of network traffic. This document explains the central design principles and components that form the foundation upon which all mitmproxy functionality is built.

For detailed deep-dives into specific subsystems, see:
- [The Master Class and Event Loop](#2.1) — Detail the Master class as the central orchestrator, its event loop, and how it coordinates all subsystems including the AddonManager.
- [Flows and Data Model](#2.2) — Explain the Flow abstraction, including HTTPFlow, TCPFlow, DNSFlow, and how network traffic is represented and stored.
- [Options and Configuration](#2.3) — Document the options system, OptManager, how configuration is loaded from files/CLI, and type validation.
- [Command System](#2.4) — Explain the command system architecture, including CommandManager, type system, and how commands are registered and executed.

## Overview

Mitmproxy employs a modular, event-driven architecture that cleanly separates core functionality, proxy behavior, and user interfaces. At its heart is a system of components designed to be flexible enough to handle various protocols while remaining extensible through addons.

### High-Level Component Relationship
The following diagram bridges the "Natural Language Space" of system components to the "Code Entity Space" by showing how specific classes interact.

```mermaid
graph TD
    subgraph "Orchestration (Code Entity Space)"
        Master["Master (mitmproxy/master.py)"]
        AddonManager["AddonManager (mitmproxy/addonmanager.py)"]
        CommandManager["CommandManager (mitmproxy/command.py)"]
        Options["Options (mitmproxy/options.py)"]
    end

    subgraph "Data Model"
        Flow["Flow (mitmproxy/flow.py)"]
        HTTPFlow["HTTPFlow (mitmproxy/http.py)"]
    end

    Master --> AddonManager
    Master --> CommandManager
    Master --> Options
    
    AddonManager --"dispatches lifecycle events for"--> Flow
```

Sources:
- [mitmproxy/master.py:19-53]()
- [mitmproxy/addonmanager.py:131-205]()
- [mitmproxy/command.py:23-45]()

## The Master Class and Event Loop

The `Master` class is the central coordinator of mitmproxy ([mitmproxy/master.py:19-22]()). It manages the `asyncio` event loop, maintains references to the `AddonManager`, `Options`, and `CommandManager`, and coordinates the overall operation of the system ([mitmproxy/master.py:27-36]()). It is responsible for triggering global lifecycle hooks such as `RunningHook` and `DoneHook` ([mitmproxy/master.py:103-107]()).

The `Master` also handles the startup of proxy servers via the `proxyserver` addon and monitors for exit signals via `should_exit` ([mitmproxy/master.py:64-90]()).

For details, see [The Master Class and Event Loop](#2.1).

Sources:
- [mitmproxy/master.py:19-53]()
- [mitmproxy/master.py:64-90]()
- [mitmproxy/master.py:103-107]()

## Flows and Data Model

The `Flow` is the fundamental unit of data in mitmproxy, representing a complete network transaction. The `Master` loads these flows and iterates through their event sequences to trigger addon hooks via `eventsequence.iterate(f)` ([mitmproxy/master.py:125-145]()). Flows are serializable objects that track client and server connection attributes.

| Class | Protocol / Type | Reference |
| :--- | :--- | :--- |
| `Flow` | Base Flow Class | [mitmproxy/flow.py:44-44]() |
| `HTTPFlow` | HTTP/1.x, H2, H3 | [mitmproxy/http.py:20-20]() |
| `Context` | Proxy Layer Context | [mitmproxy/proxy/context.py:10-32]() |

For details, see [Flows and Data Model](#2.2).

Sources:
- [mitmproxy/master.py:125-145]()
- [mitmproxy/proxy/context.py:10-32]()

## Options and Configuration

The configuration system is reactive and type-safe. The `Master` initializes with an `Options` object ([mitmproxy/master.py:33]()). Addons can declare options using the `Loader` API during load hooks ([mitmproxy/addonmanager.py:62-100]()).

- **OptManager / Options**: Handles option storage, defaults, and validation.
- **Reactivity**: When options change, the addon manager or options manager notifies subscribers via configured hooks like `ConfigureHook` ([mitmproxy/addonmanager.py:138-140]()).
- **Rollback**: Configurations can support rollbacks during failed updates ([mitmproxy/test/taddons.py:64-66]()).

For details, see [Options and Configuration](#2.3).

Sources:
- [mitmproxy/master.py:33]()
- [mitmproxy/addonmanager.py:62-100]()
- [mitmproxy/addonmanager.py:138-140]()
- [mitmproxy/test/taddons.py:64-66]()

## Command System

Mitmproxy features a robust command system managed by the `CommandManager` ([mitmproxy/master.py:34]()). Commands allow for structured interaction with the proxy state, letting users and addons invoke functions via strings.

### Command Execution Path
```mermaid
sequenceDiagram
    participant CM as "CommandManager (mitmproxy/command.py)"
    participant C as "Command (mitmproxy/command.py)"
    participant A as "Addon (mitmproxy/addonmanager.py)"
    
    CM->>C: "call(args)"
    C->>C: "prepare_args(args)"
    C->>A: "Invoke decorated function"
    A-->>C: "Return Result"
    C-->>CM: "Return Result"
```

Sources:
- [mitmproxy/master.py:34]()
- [mitmproxy/addonmanager.py:101-107]()

Addons register commands by having methods decorated with `@command.command` ([mitmproxy/addonmanager.py:101-107]()).

For details, see [Command System](#2.4).

Sources:
- [mitmproxy/master.py:34]()
- [mitmproxy/addonmanager.py:101-107]()

---

