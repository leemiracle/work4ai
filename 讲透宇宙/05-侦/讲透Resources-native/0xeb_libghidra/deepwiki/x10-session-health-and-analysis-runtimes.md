<!-- source: DeepWiki mcp.deepwiki.com · repo 0xeb/libghidra · extra page Session, Health and Analysis Runtimes · fetched 2026-11-16 -->

# Session, Health and Analysis Runtimes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ghidra-extension/src/main/java/libghidra/host/runtime/HealthRuntime.java](ghidra-extension/src/main/java/libghidra/host/runtime/HealthRuntime.java)
- [ghidra-extension/src/main/java/libghidra/host/runtime/HostState.java](ghidra-extension/src/main/java/libghidra/host/runtime/HostState.java)
- [ghidra-extension/src/main/java/libghidra/host/runtime/SessionRuntime.java](ghidra-extension/src/main/java/libghidra/host/runtime/SessionRuntime.java)

</details>



The **Session, Health and Analysis Runtimes** form the core execution and lifecycle control plane within the Ghidra Java host extension (`ghidra-extension`). They coordinate project initialization, program binding, concurrent thread access via readers-writer locks, health reporting, capability discovery, and exclusive background analysis execution. 

---

## 1. Host State & Single Active Program Model (`HostState.java`)

The `HostState` class manages the lifecycle of the single active `Program` instance hosted by the extension [ghidra-extension/src/main/java/libghidra/host/runtime/HostState.java:20-27](). Because multiple remote or local clients can connect to a single host instance, all client RPCs interact with a shared active program model.

Concurrency is controlled using a non-fair `ReentrantReadWriteLock` (`stateLock`) [ghidra-extension/src/main/java/libghidra/host/runtime/HostState.java:22-22]() combined with polling acquisition guards (`acquireGated`) [ghidra-extension/src/main/java/libghidra/host/runtime/HostState.java:62-85](). 
* **Read locks** are acquired for concurrent query operations (such as memory reads, function enumeration, and decompiler queries).
* **Write locks** are acquired exclusively for state-mutating operations (such as memory writes, symbol/type updates, or program binding changes).
* **Analysis exclusive locks** are held by background analysis workers, causing incoming request threads to fail fast with an `analysis_running` error rather than blocking indefinitely [ghidra-extension/src/main/java/libghidra/host/runtime/HostState.java:38-41]().

```mermaid
graph TD
    ClientReq[""Client RPC Request""] --> HostStateCheck[""HostState.acquireGated()""]
    HostStateCheck --> IsClosing{""isClosing?""}
    IsClosing -- Yes --> FailClose[""Throw Closing Exception""]
    IsClosing -- No --> IsAnalysis{""isAnalysisRunning?""}
    IsAnalysis -- Yes --> FailAnalysis[""Throw analysis_running Error""]
    IsAnalysis -- No --> AcquireLock[""Acquire stateLock Read/Write""]
    AcquireLock --> ExecuteHandler[""Dispatch to Runtime Handler""]

    classDef default stroke:#000,fill:#fff;
```
*Sources: `ghidra-extension/src/main/java/libghidra/host/runtime/HostState.java:52-85`*

---

## 2. Session Management and Lifecycle (`SessionRuntime.java`)

`SessionRuntime` implements `SessionOperations` [ghidra-extension/src/main/java/libghidra/host/runtime/SessionRuntime.java:40-40]() and manages project-level configuration, program binding, and transactional session boundaries. It operates under one of three `ControlMode` states:
1. `ATTACHED_GUI`: Running inside an interactive Ghidra GUI instance via the host plugin.
2. `FIXED_HEADLESS`: Bound to a pre-loaded program instance passed via command-line arguments.
3. `MANAGED_HEADLESS`: Capable of dynamically opening Ghidra projects and program domain files on demand [ghidra-extension/src/main/java/libghidra/host/runtime/SessionRuntime.java:42-46]().

When a client requests project opening via `openProject()`, `SessionRuntime` validates project parameters, ensures no conflicting program is currently active, and instantiates or loads the requested `ProjectLocator` [ghidra-extension/src/main/java/libghidra/host/runtime/SessionRuntime.java:145-185]().

```mermaid
graph TD
    SessionOp[""SessionRuntime.openProject()""] --> WriteLock[""writeLock()""]
    WriteLock --> CheckManaged[""requireManagedProjectLifecycle()""]
    CheckManaged --> CheckActive[""currentProgram() != null?""]
    CheckActive -- Yes --> ErrConflict[""Throw ACCESS_CONFLICT""]
    CheckActive -- No --> LocateProj[""ProjectLocator(projectPath, projectName)""]
    LocateProj --> OpenSuccess[""Open ProjectData & Bind Session""]

    classDef default stroke:#000,fill:#fff;
```
*Sources: `ghidra-extension/src/main/java/libghidra/host/runtime/SessionRuntime.java:145-185`*

---

## 3. Health Monitoring and Capabilities (`HealthRuntime.java`)

`HealthRuntime` implements `HealthOperations` [ghidra-extension/src/main/java/libghidra/host/runtime/HealthRuntime.java:15-15]() and exposes two primary diagnostics contracts:
* `getHealthStatus()`: Inspects host liveness, shutdown flags, analysis ownership states, and active program bindings to return a structured `HealthStatusResponse` complete with warning flags [ghidra-extension/src/main/java/libghidra/host/runtime/HealthRuntime.java:21-47]().
* `getCapabilities()`: Evaluates current endpoint readiness and enumerates supported RPC service capabilities (such as `program.open`, `memory.read_bytes`, `decompiler.function`, and `types.authoring`) [ghidra-extension/src/main/java/libghidra/host/runtime/HealthRuntime.java:49-186]().

Capability discovery is designed to be lock-free, reading volatile program binding markers directly so that clients can query supported features even while background analysis jobs occupy the program [ghidra-extension/src/main/java/libghidra/host/runtime/HealthRuntime.java:50-54]().

*Sources: `ghidra-extension/src/main/java/libghidra/host/runtime/HealthRuntime.java:15-186`*

---

## 4. Analysis Job Execution and Concurrency Control

To prevent long-running Ghidra auto-analysis tasks from starving client RPC connections, `HostState` enforces exclusive ownership semantics:
* **Job Claiming**: Background analysis workers attempt to claim the program using `HostState.claimAnalysis(Thread worker, long jobId, TaskMonitor monitor)` [ghidra-extension/src/main/java/libghidra/host/runtime/HostState.java:92-99]().
* **Fail-Fast Semantics**: While an analysis worker holds the analysis thread reference, any incoming thread attempting to acquire `readLock()` or `writeLock()` fails immediately with an `analysis_running` error rather than queueing [ghidra-extension/src/main/java/libghidra/host/runtime/HostState.java:38-41]().
* **Job Cancellation**: Clients can cancel running analysis tasks asynchronously via `cancelAnalysis(long jobId)`, which signals the associated `TaskMonitor` and requests cooperative worker termination [ghidra-extension/src/main/java/libghidra/host/runtime/HostState.java:118-128](). Before program switches or host shutdown, `cancelAnalysisAndWait()` ensures that workers finish or abort safely [ghidra-extension/src/main/java/libghidra/host/runtime/HostState.java:134-146]().

*Sources: `ghidra-extension/src/main/java/libghidra/host/runtime/HostState.java:38-146`*

---

