<!-- source: DeepWiki mcp.deepwiki.com · repo shadow/shadow · page 2 Core Simulation Architecture · fetched 2026-11-19 -->

# Core Simulation Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/shadow_config_spec.md](docs/shadow_config_spec.md)
- [src/main/build.rs](src/main/build.rs)
- [src/main/core/controller.rs](src/main/core/controller.rs)
- [src/main/core/manager.rs](src/main/core/manager.rs)
- [src/main/core/sim_config.rs](src/main/core/sim_config.rs)
- [src/main/core/work/event_queue.rs](src/main/core/work/event_queue.rs)
- [src/main/core/work/mod.rs](src/main/core/work/mod.rs)
- [src/main/core/worker.h](src/main/core/worker.h)
- [src/main/core/worker.rs](src/main/core/worker.rs)
- [src/main/host/host.rs](src/main/host/host.rs)
- [src/main/host/process.c](src/main/host/process.c)
- [src/main/host/process.h](src/main/host/process.h)
- [src/main/host/process.rs](src/main/host/process.rs)
- [src/main/utility/status_bar.rs](src/main/utility/status_bar.rs)

</details>



## Purpose and Scope

This document describes Shadow's core simulation execution architecture, focusing on the hierarchical control flow from the top-level `Controller` down through `Manager`, `Worker` threads, `Host` instances, and finally to the `Process` and `Thread` abstractions. It covers how the simulation executes in discrete time rounds, how events are scheduled and processed, and how multiple hosts are distributed across worker threads for parallel execution.

For details on process and thread management, see [Process, Host, and Worker Management](#2.1). For event scheduling specifics, see [Event Scheduling and Time Management](#2.3). For configuration processing, see [Configuration and Initialization](#2.4).

## Architectural Overview

Shadow's simulation architecture is organized as a hierarchy of execution contexts, from the single `Controller` at the top down to individual `Thread` instances at the bottom.

### Simulation Hierarchy

```mermaid
graph TB
    Controller["Controller<br/>(src/main/core/controller.rs)<br/>Top-level orchestrator"]
    Manager["Manager<br/>(src/main/core/manager.rs)<br/>Initializes and runs simulation"]
    Scheduler["Scheduler<br/>(ThreadPerHost or ThreadPerCore)<br/>Assigns hosts to workers"]
    
    Controller -->|"creates and runs"| Manager
    Manager -->|"creates"| Scheduler
    
    WorkerShared["WorkerShared<br/>(static global in worker.rs)<br/>DNS, routing, event queues"]
    Manager -->|"initializes"| WorkerShared
    
    W1["Worker Thread 1<br/>Thread-local context"]
    W2["Worker Thread 2<br/>Thread-local context"]
    WN["Worker Thread N<br/>Thread-local context"]
    
    Scheduler -->|"spawns"| W1
    Scheduler -->|"spawns"| W2
    Scheduler -->|"spawns"| WN
    
    H1["Host 1<br/>(Box&lt;Host&gt;)<br/>EventQueue, processes"]
    H2["Host 2<br/>(Box&lt;Host&gt;)<br/>EventQueue, processes"]
    HN["Host N<br/>(Box&lt;Host&gt;)<br/>EventQueue, processes"]
    
    W1 -->|"executes"| H1
    W2 -->|"executes"| H2
    WN -->|"executes"| HN
    
    P1["Process<br/>(RunnableProcess or ZombieProcess)"]
    P2["Process"]
    
    H1 --> P1
    H1 --> P2
    
    T1["Thread<br/>(wraps ManagedThread)"]
    T2["Thread"]
    
    P1 --> T1
    P1 --> T2
    
    style Controller fill:#f9f9f9
    style Manager fill:#f9f9f9
    style WorkerShared fill:#e8e8e8
    style W1 fill:#f0f0f0
    style H1 fill:#e8f4f8
    style P1 fill:#fff5e8
    style T1 fill:#ffe8f5
```

**Sources:** [src/main/core/controller.rs:18-113](), [src/main/core/manager.rs:42-264](), [src/main/core/worker.rs:46-82](), [src/main/host/host.rs:99-196](), [src/main/host/process.rs:874-878]()

## Controller: Top-Level Orchestration

The `Controller` is the top-level orchestrator for a Shadow simulation. It is created with a `SimConfig` and `ConfigOptions`, and its `run()` method drives the entire simulation to completion.

The `Controller` implements the `SimController` trait, which defines the interface for round-based coordination:

```mermaid
graph LR
    Controller["Controller::run()"]
    Manager["Manager::new()"]
    ManagerRun["Manager::run()"]
    Round["Execute round"]
    FinishedRound["manager_finished_current_round()"]
    NextWindow["Calculate next time window"]
    
    Controller -->|"1. creates"| Manager
    Controller -->|"2. calls"| ManagerRun
    ManagerRun -->|"3. loop"| Round
    Round -->|"4. after all workers finish"| FinishedRound
    FinishedRound -->|"5. returns"| NextWindow
    NextWindow -->|"6. if not done"| Round
```

The `manager_finished_current_round()` method calculates the next execution window based on the current runahead value:

- `new_start`: The minimum next event time across all hosts
- `new_end`: `new_start + runahead`, capped at the simulation end time
- Returns `Some((new_start, new_end))` if `new_start < new_end`, otherwise `None` to end the simulation

**Sources:** [src/main/core/controller.rs:18-113](), [src/main/core/controller.rs:80-113]()

## Manager: Initialization and Round Execution

The `Manager` handles simulation initialization and coordinates the execution of simulation rounds. It is created by the `Controller` and runs on the main thread.

### Manager Responsibilities

**Initialization Phase** ([src/main/core/manager.rs:63-264]()):

1. **CPU frequency detection**: Detects native TSC frequency for rdtsc emulation
2. **Preload library setup**: Collects paths for `LD_PRELOAD` (shim, libc, openssl libraries)
3. **Directory creation**: Creates data directory and host subdirectories
4. **Network graph loading**: Loads and parses the network topology graph
5. **Host construction**: Builds `Host` instances with assigned IPs and bandwidths
6. **DNS initialization**: Registers all hosts in the global DNS system
7. **Worker state setup**: Initializes the global `WORKER_SHARED` state
8. **Scheduler creation**: Creates either `ThreadPerHostSched` or `ThreadPerCoreSched`

**Execution Phase** ([src/main/core/manager.rs:424-576]()):

The `Manager::run()` method executes the main simulation loop:

```mermaid
graph TB
    Start["Start simulation"]
    InitRound["Initialize round<br/>window_start, window_end"]
    Schedule["scheduler.run_with_hosts()"]
    WorkerLoop["Each worker executes<br/>assigned hosts"]
    HostExecute["host.execute(window_end)"]
    Barrier["All workers wait at barrier"]
    MinEventTime["Collect min_next_event_time<br/>from all workers"]
    Controller["controller.manager_finished_current_round()"]
    NextWindow{"Continue?"}
    End["End simulation"]
    
    Start --> InitRound
    InitRound --> Schedule
    Schedule --> WorkerLoop
    WorkerLoop --> HostExecute
    HostExecute --> Barrier
    Barrier --> MinEventTime
    MinEventTime --> Controller
    Controller --> NextWindow
    NextWindow -->|"Some((start, end))"| InitRound
    NextWindow -->|"None"| End
```

The round-based execution ensures:
- **Causality preservation**: No host can process events beyond the current window end time
- **Synchronization**: All hosts must finish a round before the next begins
- **Runahead calculation**: The window size adapts based on network latency

**Sources:** [src/main/core/manager.rs:63-264](), [src/main/core/manager.rs:424-576]()

## Worker Thread Execution Model

Each worker thread has its own `Worker` context, stored in a thread-local variable. The `Worker` provides access to the currently-active `Host`, `Process`, and `Thread`, as well as simulation timing information.

### Worker Structure

```mermaid
graph TB
    subgraph "Thread-Local Storage"
        Worker["Worker<br/>(RefCell in thread_local)"]
        WorkerId["worker_id: WorkerThreadID"]
        SharedRef["shared: AtomicRef&lt;'static, WorkerShared&gt;"]
        ActiveHost["active_host: RefCell&lt;Option&lt;Box&lt;Host&gt;&gt;&gt;"]
        ActiveProcess["active_process: RefCell&lt;Option&lt;RootedRc&lt;Process&gt;&gt;&gt;"]
        ActiveThread["active_thread: RefCell&lt;Option&lt;RootedRc&lt;Thread&gt;&gt;&gt;"]
        Clock["clock: RefCell&lt;Clock&gt;<br/>now: Option&lt;EmulatedTime&gt;<br/>barrier: Option&lt;EmulatedTime&gt;"]
        
        Worker --> WorkerId
        Worker --> SharedRef
        Worker --> ActiveHost
        Worker --> ActiveProcess
        Worker --> ActiveThread
        Worker --> Clock
    end
    
    subgraph "Global Static State"
        WorkerSharedGlobal["WORKER_SHARED<br/>(AtomicRefCell&lt;Option&lt;WorkerShared&gt;&gt;)"]
        DNS["dns: Dns"]
        Routing["routing_info: RoutingInfo"]
        IPAssign["ip_assignment: IpAssignment"]
        Queues["event_queues: HashMap&lt;HostId, EventQueue&gt;"]
        Runahead["runahead: Runahead"]
        
        WorkerSharedGlobal --> DNS
        WorkerSharedGlobal --> Routing
        WorkerSharedGlobal --> IPAssign
        WorkerSharedGlobal --> Queues
        WorkerSharedGlobal --> Runahead
    end
    
    SharedRef -.->|"references"| WorkerSharedGlobal
```

### Worker Execution Flow

When a worker thread processes a host:

1. **Set active host**: `Worker::set_active_host(host)` stores the `Host` in thread-local storage
2. **Execute host**: `host.execute(window_end)` processes events until the window end time
3. **Clear active host**: `Worker::take_active_host()` removes the `Host` from thread-local storage

The active host/process/thread can be accessed from anywhere in the simulation code via static methods like `Worker::with_active_host()`, enabling components deep in the call stack to access simulation context without explicit parameter passing.

**Sources:** [src/main/core/worker.rs:56-100](), [src/main/core/worker.rs:182-213](), [src/main/core/manager.rs:461-517]()

## Host Execution and Event Processing

Each `Host` represents a simulated machine with its own event queue, network interfaces, and processes. The host's `execute()` method processes events in time order until the specified end time.

### Host Event Loop

```mermaid
graph TB
    Execute["host.execute(until)"]
    Lock["lock event_queue"]
    CheckTime{"next_event_time < until?"}
    Pop["event_queue.pop()"]
    CPUDelay{"cpu.delay() > 0?"}
    Reschedule["Reschedule event<br/>at time + cpu_delay"]
    SetTime["Worker::set_current_time(event.time())"]
    EventType{"event.data()"}
    PacketEvent["EventData::Packet<br/>router.route_incoming_packet()"]
    LocalEvent["EventData::Local<br/>task.execute(host)"]
    ClearTime["Worker::clear_current_time()"]
    NextLoop["Continue loop"]
    Done["Return"]
    
    Execute --> Lock
    Lock --> CheckTime
    CheckTime -->|"No"| Done
    CheckTime -->|"Yes"| Pop
    Pop --> CPUDelay
    CPUDelay -->|"Yes"| Reschedule
    Reschedule --> NextLoop
    CPUDelay -->|"No"| SetTime
    SetTime --> EventType
    EventType -->|"Packet"| PacketEvent
    EventType -->|"Local"| LocalEvent
    PacketEvent --> ClearTime
    LocalEvent --> ClearTime
    ClearTime --> NextLoop
    NextLoop --> Lock
```

The `execute()` method implements several key behaviors:

1. **Event ordering**: Events are popped from `EventQueue` (a `BinaryHeap`) in time order
2. **CPU delay modeling**: Events can be delayed by simulated CPU usage ([src/main/host/host.rs:760-774]())
3. **Time advancement**: The simulation clock (`Worker::current_time`) advances to each event's time
4. **Event dispatch**: Packet events go to the router; local events execute their task callbacks

**Sources:** [src/main/host/host.rs:749-790](), [src/main/core/work/event_queue.rs:1-106]()

## Process and Thread Execution

A `Host` contains multiple `Process` instances, each representing an emulated Linux process. Each `Process` contains one or more `Thread` instances.

### Process States

The `Process` type uses interior mutability to allow state transitions:

```mermaid
graph LR
    Process["Process<br/>(state: RefCell&lt;ProcessState&gt;)"]
    Runnable["ProcessState::Runnable<br/>(RunnableProcess)"]
    Zombie["ProcessState::Zombie<br/>(ZombieProcess)"]
    
    Process -->|"initial state"| Runnable
    Runnable -->|"process exits"| Zombie
    
    subgraph "RunnableProcess Contents"
        Threads["threads: BTreeMap&lt;ThreadId, Thread&gt;"]
        MemMgr["memory_manager: MemoryManager"]
        DescTable["descriptor_table: DescriptorTable"]
        ShmemBlock["shim_shared_mem_block: ProcessShmem"]
    end
    
    Runnable --> Threads
    Runnable --> MemMgr
    Runnable --> DescTable
    Runnable --> ShmemBlock
    
    subgraph "ZombieProcess Contents"
        ExitStatus["exit_status: ExitStatus"]
        Common["common: Common<br/>(pid, parent_pid, etc)"]
    end
    
    Zombie --> ExitStatus
    Zombie --> Common
```

### Thread Execution Flow

The `Host::resume()` method is called to run a specific thread:

1. **Fetch process**: Look up the `Process` by process ID
2. **Set active process**: Store process in `Worker` thread-local
3. **Call process.resume()**: The process resumes the specified thread
4. **Thread execution**: The thread runs via its `ManagedThread` wrapper
5. **Check exit**: If the thread exits and it was the last thread, transition to `ZombieProcess`
6. **Cleanup**: Clear active process from `Worker`

When a process becomes a zombie, it notifies its parent by sending a signal and triggering child event listeners.

**Sources:** [src/main/host/host.rs:446-517](), [src/main/host/process.rs:814-871](), [src/main/host/process.rs:691-702]()

## Event Scheduling and Time Management

Shadow uses a discrete-event simulation model where events are scheduled at specific emulated times and processed in chronological order.

### EventQueue Implementation

The `EventQueue` uses Rust's `BinaryHeap` to maintain events in time order:

```mermaid
graph TB
    EQ["EventQueue"]
    Heap["queue: BinaryHeap&lt;Reverse&lt;PanickingOrd&lt;Event&gt;&gt;&gt;"]
    LastTime["last_popped_event_time: EmulatedTime"]
    
    EQ --> Heap
    EQ --> LastTime
    
    Push["push(event)"]
    Pop["pop() → Option&lt;Event&gt;"]
    NextTime["next_event_time() → Option&lt;EmulatedTime&gt;"]
    
    Push -->|"inserts into"| Heap
    Pop -->|"removes minimum from"| Heap
    NextTime -->|"peeks at"| Heap
    
    Invariant1["Invariant: Events must be pushed<br/>with time >= last_popped_event_time"]
    Invariant2["Invariant: Popped events must have<br/>time >= last_popped_event_time"]
    
    Push -.->|"enforces"| Invariant1
    Pop -.->|"enforces"| Invariant2
```

The `EventQueue` enforces strict time ordering: it panics if an event is pushed or popped with a time earlier than the last popped event. This ensures time never moves backward within a host.

### Event Types

Events come in two types ([src/main/core/work/event.rs](), inferred):

1. **Packet Events**: Represent network packets arriving at a host's router
2. **Local Events**: Represent scheduled tasks (callbacks) to be executed on a host

**Sources:** [src/main/core/work/event_queue.rs:1-106](), [src/main/host/host.rs:690-709]()

## Parallel Execution and Synchronization

Shadow executes multiple hosts in parallel across worker threads while maintaining causality and determinism.

### Scheduling Strategies

The `Manager` supports two scheduling strategies ([src/main/core/manager.rs:402-421]()):

```mermaid
graph TB
    Scheduler["Scheduler enum"]
    TPH["ThreadPerHost<br/>Each worker executes one host<br/>at a time, switching between hosts"]
    TPC["ThreadPerCore<br/>Each worker can execute multiple<br/>hosts, dynamically scheduled"]
    
    Scheduler -->|"variant"| TPH
    Scheduler -->|"variant"| TPC
    
    TPHStorage["Requires thread-local storage<br/>SCHED_HOST_STORAGE"]
    TPCQueue["Uses work-stealing queue<br/>for load balancing"]
    
    TPH --> TPHStorage
    TPC --> TPCQueue
```

Both strategies ensure:
- Each host is only executed by one worker at a time
- Hosts don't interfere with each other's memory
- All workers synchronize at round boundaries

### Runahead and Round Windows

The simulation uses "runahead" to determine how far ahead in simulation time each round can progress:

- **Minimum latency**: The smallest network latency in the graph
- **Runahead value**: Initially set to minimum latency, can adapt dynamically
- **Round window**: `[window_start, window_end)` where `window_end = window_start + runahead`

This ensures that even if hosts process events at different rates, no host can violate causality by processing an event that depends on a packet not yet sent by another host.

**Sources:** [src/main/core/manager.rs:402-421](), [src/main/core/controller.rs:88-111](), [src/main/core/worker.rs:494-510]()

## Time Representation and Advancement

Shadow uses several time-related types to track different aspects of simulation time:

### Time Types

| Type | Purpose | Example Usage |
|------|---------|---------------|
| `EmulatedTime` | Absolute simulated time since epoch | Current simulation time, event times |
| `SimulationTime` | Relative time duration | Network latency, time deltas, runahead |
| `Duration` | Rust standard duration | Config file values, real-time intervals |

Time advancement follows this flow:

1. **Event time**: Each event has an `EmulatedTime` representing when it should execute
2. **Worker clock**: `Worker::set_current_time(event.time())` sets the current simulation time
3. **Host clock**: The host's shared memory (`HostShmem::sim_time`) is updated with the current time
4. **CPU time**: CPU delays can cause events to be rescheduled at a later time
5. **Round boundary**: At the end of a round, the next round starts at the minimum next event time

**Sources:** [src/main/host/host.rs:777-778](), [src/main/core/worker.rs:279-289](), [src/main/core/controller.rs:95-108]()

## Configuration Flow

The simulation configuration flows from YAML input through several processing stages:

```mermaid
graph LR
    YAML["shadow.yaml<br/>(user input)"]
    ConfigOptions["ConfigOptions<br/>(parsed config)"]
    SimConfig["SimConfig<br/>(processed config)"]
    ManagerConfig["ManagerConfig<br/>(runtime config)"]
    HostParams["HostParameters<br/>(per-host config)"]
    
    YAML -->|"serde_yaml"| ConfigOptions
    ConfigOptions -->|"SimConfig::new()"| SimConfig
    SimConfig -->|"split"| ManagerConfig
    ManagerConfig -->|"Manager::build_host()"| HostParams
    
    NetworkGraph["Network graph<br/>loading & parsing"]
    IPAssign["IP assignment<br/>to hosts & nodes"]
    Routing["Routing info<br/>calculation"]
    
    ConfigOptions --> NetworkGraph
    NetworkGraph --> IPAssign
    IPAssign --> Routing
    Routing --> SimConfig
```

The configuration processing involves:

1. **YAML parsing**: Configuration options are deserialized from YAML
2. **Graph processing**: Network graph is loaded, parsed, and validated
3. **IP assignment**: Hosts are assigned IP addresses based on graph topology
4. **Routing calculation**: Shortest paths between nodes are computed
5. **Host building**: Each host's parameters are assembled from multiple sources
6. **Manager initialization**: Runtime configuration is prepared for the Manager

**Sources:** [src/main/core/sim_config.rs:29-165](), [src/main/core/manager.rs:265-343]()

---

