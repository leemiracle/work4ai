<!-- source: DeepWiki mcp.deepwiki.com · repo reversenseorg/dexcalibur · page 2 Core Engine Architecture · fetched 2026-11-16 -->

# Core Engine Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/DexcaliburEngine.ts](src/DexcaliburEngine.ts)
- [src/DexcaliburProject.ts](src/DexcaliburProject.ts)
- [src/IDexcaliburEngine.ts](src/IDexcaliburEngine.ts)
- [src/WebServer.ts](src/WebServer.ts)
- [src/database/EngineDatabase.ts](src/database/EngineDatabase.ts)
- [src/remote/DexcaliburRemoteInstance.ts](src/remote/DexcaliburRemoteInstance.ts)

</details>



## Purpose and Scope
This page provides a high-level architectural overview of the core engine underlying Dexcalibur. The core engine coordinates project lifecycles, state management, device bridges, workflow orchestration, event propagation, and distributed node communication. 

The primary entry point for the engine is `DexcaliburEngine` (`[src/DexcaliburEngine.ts:1-167]()`), which implements the `IDexcaliburEngine` interface (`[src/IDexcaliburEngine.ts:42-74]()`). Distributed capabilities, remote instances (`[src/remote/DexcaliburRemoteInstance.ts:43-161]()`), database integration via `EngineDatabase` (`[src/database/EngineDatabase.ts:126-180]()`), and auxiliary subsystems are orchestrated around this central hub.

As this is a parent page, detailed mechanics are delegated to its child pages:
- [Engine & Project Lifecycle](#2.1)
- [Distributed Engine Nodes & Project Management](#2.2)
- [Event Bus, Logging & Error Handling](#2.3)

```mermaid
graph TD
    sub:Engine["Core Engine Space"]
        DE["DexcaliburEngine\n[src/DexcaliburEngine.ts]"] --> DP["DexcaliburProject\n[src/DexcaliburProject.ts]"]
        DE --> ID["IDexcaliburEngine\n[src/IDexcaliburEngine.ts]"]
        DE --> ED["EngineDatabase\n[src/database/EngineDatabase.ts]"]
        DE --> DRI["DexcaliburRemoteInstance\n[src/remote/DexcaliburRemoteInstance.ts]"]
    end
```
*Sources: [src/DexcaliburEngine.ts:1-167](), [src/DexcaliburProject.ts:1-100](), [src/IDexcaliburEngine.ts:42-74](), [src/database/EngineDatabase.ts:126-180](), [src/remote/DexcaliburRemoteInstance.ts:43-161]()*

---

## Engine & Project Lifecycle

The engine lifecycle encompasses initialization, workspace configuration, registry booting, and server startup. Concurrently, `DexcaliburProject` instances manage individual target applications, handling deep static parsing, analyzer pipelines, and runtime attachments. 

For full technical details on boot sequences, project states, and workspace management, see [Engine & Project Lifecycle](#2.1).

```mermaid
graph LR
    sub:Lifecycle["Lifecycle Flow"]
        Boot["DexcaliburEngine.constructor"] --> LoadWorkspace["DexcaliburWorkspace.load"]
        LoadWorkspace --> InitDB["EngineDatabase.init"]
        InitDB --> OpenProj["DexcaliburProject.load"]
    end
```
*Sources: [src/DexcaliburEngine.ts:1-167](), [src/DexcaliburProject.ts:1-100](), [src/database/EngineDatabase.ts:126-180]()*

---

## Distributed Engine Nodes & Project Management

Dexcalibur supports a distributed architecture where multiple engine nodes operate in master, slave, or controller configurations. The `EngineNodeManager` coordinates node states and communication channels, while project schedulers distribute workload and remote scan tasks.

For full technical details on node enrollment, remote instances, and scan scheduling, see [Distributed Engine Nodes & Project Management](#2.2).

*Sources: [src/DexcaliburEngine.ts:60-95](), [src/remote/DexcaliburRemoteInstance.ts:43-161]()*

---

## Event Bus, Logging & Error Handling

To decouple subsystems, Dexcalibur relies on a centralized publication-subscription event bus (`Bus` and `BusEvent`), structured loggers (`Logger`), and a robust exception hierarchy anchored around `MonitoredError` and specific domain exceptions (`EngineNodeException`, `UserServiceException`, etc.).

For full technical details on event pub-sub patterns, log writers, and error handling strategies, see [Event Bus, Logging & Error Handling](#2.3).

*Sources: [src/DexcaliburEngine.ts:32-78](), [src/DexcaliburProject.ts:31-36]()*(

---

