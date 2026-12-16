<!-- source: DeepWiki mcp.deepwiki.com · repo gazebosim/gz-sim · page 3 Server Architecture · fetched 2026-11-19 -->

# Server Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Barrier.cc](src/Barrier.cc)
- [src/Barrier.hh](src/Barrier.hh)
- [src/Barrier_TEST.cc](src/Barrier_TEST.cc)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/Server.cc](src/Server.cc)
- [src/ServerConfig.cc](src/ServerConfig.cc)
- [src/ServerPrivate.cc](src/ServerPrivate.cc)
- [src/ServerPrivate.hh](src/ServerPrivate.hh)
- [src/Server_TEST.cc](src/Server_TEST.cc)
- [src/SimulationRunner.cc](src/SimulationRunner.cc)
- [src/SimulationRunner.hh](src/SimulationRunner.hh)
- [src/SimulationRunner_TEST.cc](src/SimulationRunner_TEST.cc)
- [src/SystemInternal.hh](src/SystemInternal.hh)
- [src/SystemManager.cc](src/SystemManager.cc)
- [src/SystemManager.hh](src/SystemManager.hh)
- [src/SystemManager_TEST.cc](src/SystemManager_TEST.cc)
- [tutorials/server_config.md](tutorials/server_config.md)

</details>



This page documents the server-side architecture of gz-sim: specifically the `Server`, `ServerConfig`, `ServerPrivate`, `SimulationRunner`, and `SystemManager` classes, and how they coordinate the simulation lifecycle. It covers startup, SDF loading, asset download, transport setup, the main run loop, and system execution ordering.

For the Entity-Component-System concepts that these classes operate on, see page [Core Concepts](#1.2). For the detailed per-step simulation loop and system priority ordering, see [Simulation Loop and Systems](#3.3). For the `SystemManager` and `SystemLoader` plugin internals, see [System Plugin Loading](#3.4). For the physics integration and level loading, see [Physics System](#4).

---

## Class Ownership

The server side of gz-sim is structured around three major ownership layers. The public-facing `Server` class owns a `ServerPrivate` (via PIMPL), which owns a vector of `SimulationRunner` objects—one per SDF world. Each `SimulationRunner` directly owns the `EntityComponentManager`, `EventManager`, `SystemManager`, and `LevelManager` for its world.

**Server object ownership diagram**

```mermaid
graph TD
    Server["Server\n(src/Server.cc)"]
    ServerPrivate["ServerPrivate\n(src/ServerPrivate.hh)"]
    SystemLoader["SystemLoader\n(shared_ptr)"]
    SimRunner1["SimulationRunner\n(world 0)"]
    SimRunnerN["SimulationRunner\n(world N)"]
    ECM["EntityComponentManager"]
    InitECM["initialEntityCompMgr\n(snapshot for reset)"]
    EventMgr["EventManager"]
    SystemMgr["SystemManager"]
    LevelMgr["LevelManager"]
    NetworkMgr["NetworkManager\n(optional)"]
    ParamsReg["ParametersRegistry"]
    TransportNode["transport::Node\n(namespaced /world/W)"]

    Server -->|"unique_ptr (PIMPL)"| ServerPrivate
    ServerPrivate -->|"shared_ptr"| SystemLoader
    ServerPrivate -->|"unique_ptr vector"| SimRunner1
    ServerPrivate -->|"unique_ptr vector"| SimRunnerN

    SimRunner1 --> ECM
    SimRunner1 --> InitECM
    SimRunner1 --> EventMgr
    SimRunner1 -->|"unique_ptr"| SystemMgr
    SimRunner1 -->|"unique_ptr"| LevelMgr
    SimRunner1 -->|"unique_ptr"| NetworkMgr
    SimRunner1 -->|"unique_ptr"| ParamsReg
    SimRunner1 -->|"unique_ptr"| TransportNode

    SystemMgr -->|"borrows ptr"| ECM
    SystemMgr -->|"borrows ptr"| EventMgr
    LevelMgr -->|"borrows ptr"| SimRunner1
```

Sources: [src/SimulationRunner.hh:73-597](), [src/ServerPrivate.hh:63-260](), [src/Server.cc:43-141]()

---

## ServerConfig

`ServerConfig` ([src/ServerConfig.cc]()) is a plain configuration value object passed to the `Server` constructor. It has no behavior of its own; it just holds settings that drive startup.

| Setting | Method | Default | Purpose |
|---|---|---|---|
| SDF file path | `SetSdfFile` / `SdfFile` | `""` | Load world from `.sdf` file |
| SDF string | `SetSdfString` / `SdfString` | `""` | Load world from inline SDF |
| SDF root object | `SetSdfRoot` / `SdfRoot` | `nullopt` | Load from pre-parsed `sdf::Root` |
| Update rate (Hz) | `SetUpdateRate` / `UpdateRate` | unset | Override physics RTF-based period |
| Initial sim time | `SetInitialSimTime` | `0` | Epoch offset in seconds |
| Use levels | `SetUseLevels` | `false` | Enable dynamic level loading |
| Log record | `SetUseLogRecord` | `false` | Enable state recording |
| Log record path | `SetLogRecordPath` | `~/.gz/sim/log/<timestamp>` | Record output directory |
| Log playback path | `SetLogPlaybackPath` | `""` | Playback from directory |
| Log record compress | `SetLogRecordCompressPath` | `""` | Compress output to `.zip` |
| Physics engine | `SetPhysicsEngine` | `""` (DART) | Plugin filename override |
| Render engine server | `SetRenderEngineServer` | `""` (OGRE2) | Plugin filename override |
| Network role | `SetNetworkRole` | `""` | `primary` or `secondary` for distributed sim |
| Network secondaries | `SetNetworkSecondaries` | `0` | Expected secondary count |
| Resource cache | `SetResourceCache` | `""` | Local Fuel cache directory |
| Plugins | `AddPlugin` | `{}` | Extra plugins to attach to named entities |
| Seed | `SetSeed` | `0` | Random seed |
| Wait for assets | `SetWaitForAssets` | `true` | Block until Fuel downloads complete |
| SDF error behavior | `SetBehaviorOnSdfErrors` | `EXIT_IMMEDIATELY` | `EXIT_IMMEDIATELY` or `CONTINUE_LOADING` |

`ServerConfig::PluginInfo` stores `(entityName, entityType, sdf::Plugin)`. It is used by `SimulationRunner::LoadServerPlugins` to match loaded entities by name/type and attach extra system plugins defined outside the SDF.

Sources: [src/ServerConfig.cc:161-309](), [src/Server_TEST.cc:63-97]()

---

## Server Startup Sequence

**Server construction sequence**

```mermaid
sequenceDiagram
    participant Caller
    participant Server as "Server\n(Server.cc)"
    participant SP as "ServerPrivate\n(ServerPrivate.cc)"
    participant SDF as "sdf::Root"
    participant SR as "SimulationRunner"

    Caller->>Server: "Server(ServerConfig)"
    Server->>SP: "construct ServerPrivate"
    Server->>SP: "LoadSdfRootHelper(cfg, sdfRoot)"
    Note over SP: "Parses kSdfFile, kSdfString,\nkSdfRoot, or kNone (empty world)"
    SP-->>Server: "sdf::Root"

    Server->>SP: "AddRecordPlugin (if UseLogRecord)"
    Note over SP: "Removes any existing log plugin\nfrom SDF, re-adds from config"

    Server->>SP: "Clear models/actors/lights from sdfRoot\n(so initial runners are empty)"
    Server->>SP: "CreateSimulationRunners(sdfRoot)"
    Note over SP: "One SimulationRunner per world\n_createEntities=false"

    SP->>SR: "SimulationRunner(world, systemLoader, config, false)"
    Note over SR: "Sets up transport, SystemManager,\nLevelManager. No entities yet."

    Server->>SP: "SetupTransport()"
    Note over SP: "Advertises /gazebo/worlds,\nresource_paths services,\n/server_control"

    Server->>SP: "DownloadAssets(config)"
    Note over SP: "Background thread re-parses SDF\nwith Fuel downloads enabled.\nCalls runner->SetWorldSdf() and\nrunner->SetCreateEntities()"
    Note over SP: "If WaitForAssets=true, blocks here\nand calls runner->CreateEntities()"
```

Sources: [src/Server.cc:43-141](), [src/ServerPrivate.cc:324-348](), [src/ServerPrivate.cc:351-433](), [src/ServerPrivate.cc:769-858]()

### SDF Source Resolution

`ServerPrivate::LoadSdfRootHelper` handles four source types from `ServerConfig::SourceType`:

- `kSdfRoot` — clones the pre-built `sdf::Root` directly.
- `kSdfString` — calls `sdf::Root::LoadSdfString`.
- `kSdfFile` — calls `sdf::Root::Load`. If the file contains only a model (not a world), it wraps it in a default `"default"` world.
- `kNone` — creates an empty `"default"` world.

In all cases, `sdf::Root::ResolveAutoInertials` is called after load, and a custom `MeshInertiaCalculator` is registered for mesh-based inertia computation.

Sources: [src/ServerPrivate.cc:639-766]()

---

## SimulationRunner Construction

Each `SimulationRunner` is constructed with an `sdf::World`, a shared `SystemLoaderPtr`, and a `ServerConfig`. The constructor performs the following setup in order:

1.  **World name validation** — converts the world name to a valid transport topic string. [src/SimulationRunner.cc:154-160]()
2.  **Physics parameters** — reads `MaxStepSize` and `RealTimeFactor` from the first `sdf::Physics` profile to set `stepSize` and `updatePeriod`. [src/SimulationRunner.cc:168-216]()
3.  **ParametersRegistry** — creates a `gz::transport::parameters::ParametersRegistry` namespaced under `world/<worldName>`. [src/SimulationRunner.cc:163-166]()
4.  **Transport node** — creates a `transport::Node` with namespace `/world/<worldName>` (or prefixed by `networkMgr->Namespace()` in distributed mode). [src/SimulationRunner.cc:264-274]()
5.  **SystemManager** — instantiated with the shared `SystemLoader`, pointers to `entityCompMgr` and `eventMgr`, the namespace, and the parameters registry. [src/SimulationRunner.cc:218-225]()
6.  **Event connections** — connects `events::Pause`, `events::Stop`, and `events::LoadSdfPlugins` to member callbacks. [src/SimulationRunner.cc:329-349]()
7.  **NetworkManager** — if `ServerConfig::UseDistributedSimulation()` is true, calls `NetworkManager::Create(...)`. [src/SimulationRunner.cc:227-262]()
8.  **LevelManager** — created with `ServerConfig::UseLevels()`. [src/SimulationRunner.cc:321-327]()
9.  **Entity creation** — if `_createEntities=true`, calls `SetWorldSdf`, `SetCreateEntities`, and `CreateEntities`. When called from `ServerPrivate::CreateSimulationRunners`, `_createEntities=false` to defer entity creation until after asset download. [src/SimulationRunner.cc:351-360]()
10. **Transport advertisement** — advertises `control`, `control/state`, `playback/control`, `gui/info`, and `generate_world_sdf` services. [src/SimulationRunner.cc:276-319]()

For more details, see [Server and SimulationRunner](#3.1).

Sources: [src/SimulationRunner.cc:108-320]()

### RTF and Update Period Calculation

The update period is derived as `period = stepSize / desiredRtf`. This wall-clock period governs how frequently `Run` ticks the simulation. If `desiredRtf < 1e-9`, `updatePeriod` is set to `0ms` (run as fast as possible).

```
RTF = sim_time / real_time
    = (step_size * sim_iterations) / (period * iterations)
    = step_size / period    (when not paused)
→ period = step_size / RTF
```

Sources: [src/SimulationRunner.cc:136-177]()

---

## Transport Services and Topics

### Server-Level (ServerPrivate)

| Topic / Service | Direction | Handler | Message Type |
|---|---|---|---|
| `/gazebo/worlds` | service | `WorldsService` | `msgs::StringMsg_V` |
| `/gazebo/resource_paths/add` | service | `AddResourcePathsService` | `msgs::StringMsg_V` |
| `/gazebo/resource_paths/get` | service | `ResourcePathsService` | `msgs::StringMsg_V` |
| `/gazebo/resource_paths/resolve` | service | `ResourcePathsResolveService` | `msgs::StringMsg → msgs::StringMsg` |
| `/gazebo/resource_paths` | publisher | (path notifications) | `msgs::StringMsg_V` |
| `/server_control` | service | `ServerControlService` | `msgs::ServerControl → msgs::Boolean` |

Sources: [src/ServerPrivate.cc:351-433]()

### World-Level (SimulationRunner)

All topics are under the namespace `/world/<worldName>/` unless prefixed by a network namespace.

| Topic / Service | Direction | Handler | Message Type |
|---|---|---|---|
| `control` | service | `OnWorldControl` | `msgs::WorldControl → msgs::Boolean` |
| `control/state` | service | `OnWorldControlState` | `msgs::WorldControlState → msgs::Boolean` |
| `playback/control` | service | `OnPlaybackControl` | `msgs::LogPlaybackControl → msgs::Boolean` |
| `gui/info` | service | `GuiInfoService` | `msgs::GUI` |
| `generate_world_sdf` | service | `GenerateWorldSdf` | `msgs::SdfGeneratorConfig → msgs::StringMsg` |
| `stats` | publisher (10 Hz) | `PublishStats` | `msgs::WorldStatistics` |
| `/stats` | publisher (fallback) | `PublishStats` | `msgs::WorldStatistics` |
| `clock` | publisher | `PublishStats` | `msgs::Clock` |
| `/clock` | publisher (fallback) | `PublishStats` | `msgs::Clock` |

Sources: [src/SimulationRunner.cc:276-319]()

### SystemManager-Level

| Topic / Service | Direction | Handler | Message Type |
|---|---|---|---|
| `entity/system/add` | service | `EntitySystemAddService` | dynamic plugin load |
| `system/info` | service | `EntitySystemInfoService` | plugin info query |

Sources: [src/SystemManager.cc:37-60]()

---

## The Run Loop

`Server::Run(blocking, iterations, paused)` sets the initial pause state on all runners, then calls `ServerPrivate::Run`. For a single-world simulation, it calls `runner->Run(iterations)` directly. For multiple worlds, it uses a `common::WorkerPool` to run each `SimulationRunner::Run` in parallel.

**SimulationRunner::Run main loop**

```mermaid
flowchart TD
    A["Run(iterations)"]
    B["Initialize NetworkManager\n(if distributed)"]
    C["Secondary? → sleep until stop"]
    D["Start realTimeWatch"]
    E["Advertise stats, clock publishers"]
    F["Wait for entity creation\n(if iterations > 0)"]
    G["Loop: running && iterations not reached"]
    H["CreateEntities()\n(if createEntities flag set)"]
    I["UpdatePhysicsParams()\n(apply PhysicsCmd component)"]
    J["UpdateCurrentInfo()\n(advance simTime, compute RTF)"]
    K["ResetTo(initialEntityCompMgr)\n(if resetInitiated)"]
    L["Step(currentInfo)"]
    M["Sleep / busy-wait\nto meet updatePeriod"]
    N["running = false"]

    A --> B
    B -->|"IsSecondary"| C
    B -->|"IsPrimary or no network"| D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    K --> L
    L --> M
    M --> G
    G -->|"done"| N
```

For more details, see [Server and SimulationRunner](#3.1).

Sources: [src/SimulationRunner.cc:704-958]()

### Timing Strategy

The run loop uses a hybrid sleep/busy-wait strategy. For each iteration when not paused:

1.  A `sleepTarget = nextUpdateTime - 200µs` threshold is computed.
2.  `std::this_thread::sleep_until(sleepTarget)` covers the bulk of the wait.
3.  A spin loop handles the final 200µs for precision, avoiding CPU C-state wake-up latency.
4.  `nextUpdateTime` is advanced by `updatePeriod`; if it falls behind `now`, it resets to `now + updatePeriod`.

When paused, the loop sleeps for 1ms per iteration and reschedules `nextUpdateTime` to the near future to avoid RTF spike on unpause.

Sources: [src/SimulationRunner.cc:904-952]()

---

## The Step Function

`SimulationRunner::Step(UpdateInfo)` is the single-step entry point called each iteration. It sequences all per-step operations in a fixed order.

**Step sequence**

```mermaid
sequenceDiagram
    participant SR as "SimulationRunner::Step"
    participant SR2 as "SimulationRunner"
    participant LM as "LevelManager"
    participant SM as "SystemManager"
    participant ECM as "EntityComponentManager"

    SR->>SR2: "ProcessNewWorldControlState()"
    SR->>SR2: "PublishStats()"
    SR->>LM: "UpdateLevelsState()"
    SR->>SR2: "ProcessSystemQueue()\n(ActivatePendingSystems + rebuild worker threads)"
    SR->>SR2: "ProcessRecreateEntitiesRemove()"
    SR->>SM: "ProcessPendingEntitySystems()"
    SR->>SR2: "UpdateSystems()"
    Note over SR2: "PreUpdate → Update → PostUpdate\n(see below)"
    SR->>SR2: "Check run-to-time / pendingSimIterations\n→ SetPaused if needed"
    SR->>SR2: "ProcessMessages()\n(apply buffered WorldControl msgs)"
    SR->>ECM: "ClearNewlyCreatedEntities()"
    SR->>SR2: "ProcessRecreateEntitiesCreate()"
    SR->>SM: "ProcessRemovedEntities(ecm, threadsNeedCleanUp)"
    SR->>ECM: "ProcessRemoveEntityRequests()"
    SR->>ECM: "ClearRemovedComponents()"
    SR->>ECM: "SetAllComponentsUnchanged()\n(if no networkMgr)"
```

For more details, see [Simulation Loop and Systems](#3.3).

Sources: [src/SimulationRunner.cc:961-1043]()

### System Execution and PostUpdate Threading

`SimulationRunner::UpdateSystems` runs the three system phases. If `resetInitiated` is true, it delegates entirely to `SystemManager::Reset`.

**System phases in UpdateSystems**

```mermaid
flowchart TD
    US["UpdateSystems()"]
    R["SystemManager::Reset(info, ecm)\n(if resetInitiated)"]
    PRE["PreUpdate phase\nfor each priority in systemsPreupdate\n  for each system: PreUpdate(info, ecm)"]
    UPD["Update phase\nfor each priority in systemsUpdate\n  for each system: Update(info, ecm)"]
    LOCK["entityCompMgr.LockAddingEntitiesToViews(true)"]
    POST["PostUpdate (parallel)\npostUpdateStartBarrier->Wait()\npostUpdateStopBarrier->Wait()"]
    UNLOCK["entityCompMgr.LockAddingEntitiesToViews(false)"]

    US -->|"resetInitiated"| R
    US -->|"normal"| PRE
    PRE --> UPD
    UPD --> LOCK
    LOCK --> POST
    POST --> UNLOCK
```

### PostUpdate Worker Threads

Each system implementing `ISystemPostUpdate` gets a dedicated worker thread, created in `SimulationRunner::ProcessSystemQueue`. The main thread and all worker threads synchronize on two `Barrier` objects:

-   `postUpdateStartBarrier` — released after PreUpdate+Update finishes; unblocks workers.
-   `postUpdateStopBarrier` — blocks the main thread until all PostUpdate threads complete.

This allows all `PostUpdate` calls to execute in parallel. The main thread releases the Python GIL (if pybind11 is active) before waiting on the start barrier.

When pending systems are added (or systems are removed), `ProcessSystemQueue` tears down existing worker threads, calls `ActivatePendingSystems()`, then rebuilds the thread pool. The thread count is `SystemsPostUpdate().size() + 1` (the +1 accounts for the main thread participating in the barriers).

Sources: [src/SimulationRunner.cc:562-612](), [src/SimulationRunner.cc:615-669]()

### System Priority

`PreUpdate` and `Update` systems are stored in `PrioritizedSystems` — a `std::map<PriorityType, std::vector<S>>` keyed by priority. Systems are iterated in ascending map order (lower priority value = earlier execution). `PostUpdate` is not priority-ordered; all PostUpdate systems run concurrently.

Priority is determined at `ActivatePendingSystems` time in order of preference:

1.  The `<gz:system_priority>` SDF element inside the plugin tag.
2.  The return value of `ISystemConfigurePriority::ConfigurePriority()`.
3.  `System::kDefaultPriority` (0).

Predefined priority constants from [include/gz/sim/System.hh]():

| Constant | Value | Used By |
|---|---|---|
| `kUserCommandsPriority` | -16384 | UserCommands system |
| `kPrePhysicsPriority` | -128 | Controllers before physics |
| `kPhysicsPriority` | -64 | Physics system |
| `kPostPhysicsSensorPriority` | -32 | Sensor systems after physics |
| `kDefaultPriority` | 0 | Most systems |

Sources: [src/SystemManager.cc:105-162](), [include/gz/sim/System.hh:84-130]()

---

## SystemManager

`SystemManager` ([src/SystemManager.hh](), [src/SystemManager.cc]()) manages the lifecycle of all systems attached to a world. It is owned by `SimulationRunner`.

**SystemManager internal state**

```mermaid
graph TD
    SM["SystemManager"]
    pending["pendingSystems\n(list of SystemInternal)\nprotected by pendingSystemsMutex"]
    active["systems\n(vector of SystemInternal)"]
    configure["systemsConfigure\n(vector of ISystemConfigure*)"]
    preupdate["systemsPreupdate\n(map priority→vector ISystemPreUpdate*)"]
    update["systemsUpdate\n(map priority→vector ISystemUpdate*)"]
    postupdate["systemsPostupdate\n(vector of ISystemPostUpdate*)"]
    reset["systemsReset\n(vector of ISystemReset*)"]
    configparam["systemsConfigureParameters\n(vector of ISystemConfigureParameters*)"]

    SM --> pending
    SM --> active
    active --> configure
    active --> preupdate
    active --> update
    active --> postupdate
    active --> reset
    active --> configparam
```

The `AddSystem` methods place a new `SystemInternal` into `pendingSystems`. `ActivatePendingSystems` moves them to `systems` and populates the per-interface vectors. This two-stage design allows new systems to be queued thread-safely between steps.

`SystemInternal` ([src/SystemInternal.hh]()) wraps either a `SystemPluginPtr` (plugin-loaded) or a `shared_ptr<System>` (programmatically added). It caches raw interface pointers (`configure`, `preupdate`, `update`, `postupdate`, `reset`, `configurePriority`, `configureParameters`) obtained via `QueryInterface` or `dynamic_cast`.

For more details, see [System Plugin Loading](#3.4).

Sources: [src/SystemManager.hh:49-270](), [src/SystemInternal.hh:39-145](), [src/SystemManager.cc:244-340]()

### System Configure Call

When `AddSystemImpl` is called and `entityCompMgr` and `eventMgr` are available, the system's `ISystemConfigure::Configure(entity, sdf, ecm, eventMgr)` is called immediately (before the system moves to the pending queue). `ISystemConfigureParameters::ConfigureParameters(registry, ecm)` is also called at that point if implemented.

Sources: [src/SystemManager.cc:261-340]()

---

## Multi-World Support

`ServerPrivate` creates one `SimulationRunner` per world found in the `sdf::Root`. For a single runner, `ServerPrivate::Run` calls `runner->Run()` directly on the calling thread. For multiple runners, it uses a `common::WorkerPool` initialized with 2 threads, submitting each runner as a work item and blocking until all complete.

Each runner advertises its own namespaced transport services under `/world/<worldName>/…`, so multiple worlds coexist without topic collision. The `/gazebo/worlds` service returns all world names.

Sources: [src/ServerPrivate.cc:155-230](), [src/ServerPrivate.cc:324-348]()

---

## Reset

`SimulationRunner::Reset` triggers a simulation reset in two ways depending on depth:

1.  **ECM reset** — `currentInfo` is rewound and `resetInitiated` is set to `true`. On the next call to `UpdateSystems`, `SystemManager::Reset(info, ecm)` is called instead of the normal phase sequence. The ECM is restored to `initialEntityCompMgr` (the snapshot captured right after the first `CreateEntities()`). [src/SimulationRunner.cc:329-349](), [src/SimulationRunner.cc:869-874]()

2.  **System reset** — For each system in `SystemManager`:
    -   If it implements `ISystemReset`, its `Reset(info, ecm)` method is called and the system is re-added to `pendingSystems`.
    -   Otherwise, if it was loaded from a plugin, the plugin is reloaded fresh.
    -   In-memory systems (not from a plugin) without `ISystemReset` are left unchanged and a warning is emitted.

Sources: [src/SystemManager.cc:177-241]()

---

## Distributed Simulation

When `ServerConfig::UseDistributedSimulation()` returns true (i.e., `networkRole` is non-empty), `SimulationRunner` creates a `NetworkManager` via `NetworkManager::Create(...)`.

-   A **primary** runner drives simulation steps by calling `NetworkManagerPrimary::Step(currentInfo)` instead of `this->Step(currentInfo)` directly.
-   **Secondary** runners call `networkMgr->Handshake()`, then sleep in a `while(!stopReceived)` loop; the primary drives them via transport messages.

The `namespace` prefix for all transport topics on a secondary is prepended with `networkMgr->Namespace()` to avoid collision with the primary.

For full details see page [Distributed Simulation](#3.5).

Sources: [src/SimulationRunner.cc:227-262](), [src/SimulationRunner.cc:720-738](), [src/SimulationRunner.cc:879-889]()

---

