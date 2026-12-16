<!-- source: DeepWiki mcp.deepwiki.com · repo sstsimulator/sst-core · page 2 Core Architecture · fetched 2026-11-22 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sst/core/baseComponent.cc](src/sst/core/baseComponent.cc)
- [src/sst/core/baseComponent.h](src/sst/core/baseComponent.h)
- [src/sst/core/componentInfo.cc](src/sst/core/componentInfo.cc)
- [src/sst/core/componentInfo.h](src/sst/core/componentInfo.h)
- [src/sst/core/config.cc](src/sst/core/config.cc)
- [src/sst/core/config.h](src/sst/core/config.h)
- [src/sst/core/configBase.cc](src/sst/core/configBase.cc)
- [src/sst/core/configBase.h](src/sst/core/configBase.h)
- [src/sst/core/configGraph.h](src/sst/core/configGraph.h)
- [src/sst/core/configShared.cc](src/sst/core/configShared.cc)
- [src/sst/core/configShared.h](src/sst/core/configShared.h)
- [src/sst/core/link.cc](src/sst/core/link.cc)
- [src/sst/core/link.h](src/sst/core/link.h)
- [src/sst/core/main.cc](src/sst/core/main.cc)
- [src/sst/core/simulation.cc](src/sst/core/simulation.cc)
- [src/sst/core/simulation_impl.h](src/sst/core/simulation_impl.h)

</details>



## Purpose and Scope

This document provides an overview of the fundamental architectural components that form the foundation of SST-Core's discrete-event simulation capabilities. It describes the major subsystems and how they interact to support component-based discrete-event simulation with parallel execution support.

For detailed information about specific subsystems, see:
- Simulation engine lifecycle phases: [Simulation Engine and Lifecycle](#2.1)
- Component and SubComponent creation and hierarchy: [Component System](#2.2)
- Link communication and event delivery: [Event Management and Link System](#2.3)
- Time representation and conversion: [Time Management](#2.4)
- Configuration parsing and options: [Configuration System](#3.1)
- Statistics collection mechanisms: [Statistics System](#3.2)

## Architectural Overview

SST-Core implements a parallel discrete-event simulation framework where **Components** communicate by sending **Events** over **Links**. The simulation progresses by executing events in time order from a priority queue called the **TimeVortex**. The architecture supports both shared-memory threading and distributed-memory parallelism through MPI.

### Major Subsystems

```mermaid
graph TB
    subgraph "Core Execution Engine"
        Simulation_impl["Simulation_impl<br/>Main simulation driver"]
        TimeVortex["TimeVortex<br/>Priority queue for events"]
        TimeLord["TimeLord<br/>Time conversion manager"]
    end
    
    subgraph "Component Infrastructure"
        BaseComponent["BaseComponent<br/>Base class for all components"]
        ComponentInfo["ComponentInfo<br/>Metadata and hierarchy"]
        ComponentInfoMap["ComponentInfoMap<br/>Component registry"]
    end
    
    subgraph "Communication System"
        Link["Link<br/>Point-to-point connection"]
        LinkMap["LinkMap<br/>Port-to-link mapping"]
        Event["Event<br/>Message base class"]
    end
    
    subgraph "Parallel Execution"
        SyncManager["SyncManager<br/>Synchronization coordinator"]
        RankInfo["RankInfo<br/>Rank and thread ID"]
    end
    
    subgraph "Configuration and Lifecycle"
        Config["Config<br/>Command-line options"]
        ConfigGraph["ConfigGraph<br/>SDL-generated graph"]
        Factory["Factory<br/>Element instantiation"]
    end
    
    Simulation_impl --> TimeVortex
    Simulation_impl --> TimeLord
    Simulation_impl --> ComponentInfoMap
    Simulation_impl --> SyncManager
    Simulation_impl --> Config
    
    BaseComponent --> ComponentInfo
    ComponentInfo --> LinkMap
    LinkMap --> Link
    Link --> Event
    Link --> TimeVortex
    
    ConfigGraph --> Factory
    Factory --> BaseComponent
    
    SyncManager --> RankInfo
```

**Diagram: Core Architectural Components and Dependencies**

Sources: [src/sst/core/simulation_impl.h:122-377](), [src/sst/core/baseComponent.h:64-65](), [src/sst/core/componentInfo.h:44-283](), [src/sst/core/link.h:56-57](), [src/sst/core/config.h:51-52]()

## Core Classes and Responsibilities

### Simulation Control Classes

| Class | File | Responsibility |
|-------|------|----------------|
| `Simulation_impl` | [src/sst/core/simulation_impl.h:122]() | Main simulation driver; manages execution lifecycle, thread coordination, and global state |
| `Config` | [src/sst/core/config.h:51]() | Parses command-line arguments and configuration files; stores simulation parameters |
| `Factory` | [src/sst/core/factory.h]() | Dynamically loads element libraries and instantiates components, subcomponents, and modules |
| `TimeLord` | [src/sst/core/timeLord.h]() | Manages time representation and provides `TimeConverter` objects for unit conversions |

Sources: [src/sst/core/simulation_impl.h:122-203](), [src/sst/core/config.h:42-88](), [src/sst/core/main.cc:1-100]()

### Component System Classes

| Class | File | Responsibility |
|-------|------|----------------|
| `BaseComponent` | [src/sst/core/baseComponent.h:64]() | Base class for `Component` and `SubComponent`; provides link configuration, clock registration, and statistics APIs |
| `Component` | [src/sst/core/component.h]() | Top-level simulation element; loaded from SDL files; can contain SubComponents |
| `SubComponent` | [src/sst/core/subcomponent.h]() | Modular element loaded into a Component or another SubComponent; enables composition |
| `ComponentInfo` | [src/sst/core/componentInfo.h:44]() | Metadata object storing name, type, parameters, statistics configuration, and SubComponent hierarchy |
| `ComponentInfoMap` | [src/sst/core/componentInfo.h:284]() | Registry mapping `ComponentId_t` to `ComponentInfo` objects |

Sources: [src/sst/core/baseComponent.h:42-115](), [src/sst/core/baseComponent.cc:42-62](), [src/sst/core/componentInfo.h:44-282](), [src/sst/core/componentInfo.cc:26-194]()

### Event Scheduling and Communication Classes

| Class | File | Responsibility |
|-------|------|----------------|
| `TimeVortex` | [src/sst/core/timeVortex.h]() | Priority queue that orders activities (events and actions) by delivery time |
| `Activity` | [src/sst/core/activity.h]() | Base class for schedulable items; includes `Event` and periodic `Action` objects |
| `Event` | [src/sst/core/event.h]() | Base class for messages sent between components over Links |
| `Link` | [src/sst/core/link.h:56]() | Unidirectional connection between components; delivers events with latency |
| `LinkPair` | [src/sst/core/linkPair.h]() | Creates bidirectional connection by pairing two `Link` objects |
| `LinkMap` | [src/sst/core/linkMap.h]() | Maps port names to `Link` objects for a component |

Sources: [src/sst/core/link.h:56-132](), [src/sst/core/link.cc:36-65](), [src/sst/core/simulation.cc:66-108]()

### Parallel Execution Classes

| Class | File | Responsibility |
|-------|------|----------------|
| `SyncManager` | [src/sst/core/sync/syncManager.h]() | Coordinates synchronization between threads and MPI ranks during parallel execution |
| `RankInfo` | [src/sst/core/rankInfo.h]() | Encodes rank (MPI process) and thread identifiers; used throughout for placement decisions |
| `SyncQueue` | [src/sst/core/sync/syncQueue.h]() | Buffers events crossing synchronization boundaries (between threads or ranks) |

Sources: [src/sst/core/simulation.cc:570-591](), [src/sst/core/main.cc:90-128]()

## Simulation Execution Model

The simulation progresses through distinct lifecycle phases coordinated by `Simulation_impl`:

```mermaid
graph LR
    Build["Build Phase<br/>Graph construction<br/>Component instantiation"]
    Init["Init Phase<br/>Component.init(phase)<br/>Untimed data exchange"]
    Setup["Setup Phase<br/>Component.setup()<br/>Finalize configuration"]
    Run["Run Phase<br/>Event-driven execution<br/>TimeVortex processing"]
    Complete["Complete Phase<br/>Component.complete(phase)<br/>Final data exchange"]
    Finish["Finish Phase<br/>Component.finish()<br/>Statistics output"]
    
    Build --> Init
    Init --> Setup
    Setup --> Run
    Run --> Complete
    Complete --> Finish
```

**Diagram: Simulation Lifecycle Phases**

Sources: [src/sst/core/main.cc:827-847](), [src/sst/core/simulation.cc:802-902]()

### Build Phase

During the build phase, the simulation graph is constructed and components are instantiated:

1. **Graph Creation**: An SDL file (Python or other format) is parsed to create a `ConfigGraph` containing component, link, and parameter specifications
2. **Partitioning**: Components are assigned to MPI ranks and threads by a `Partitioner`
3. **Link Preparation**: `Link` and `LinkPair` objects are created and inserted into each component's `LinkMap` ([src/sst/core/simulation.cc:602-754]())
4. **Component Instantiation**: The `Factory` creates component instances using ELI registration data ([src/sst/core/simulation.cc:758-793]())

Sources: [src/sst/core/main.cc:306-382](), [src/sst/core/main.cc:383-435](), [src/sst/core/simulation.cc:602-793]()

### Run Phase Event Loop

The core simulation loop processes events from the `TimeVortex`:

```mermaid
graph TB
    Start["Start Run Phase"]
    PopEvent["Pop next Activity<br/>from TimeVortex"]
    UpdateTime["Update currentSimCycle<br/>and currentPriority"]
    Execute["Execute Activity:<br/>Deliver Event or<br/>Fire Clock/Action"]
    ComponentCode["Component handler<br/>processes event"]
    SendEvents["Component sends<br/>new Events via Links"]
    InsertEvents["Links insert Events<br/>into TimeVortex"]
    CheckEnd{"EndSim or<br/>Queue Empty?"}
    End["End Run Phase"]
    
    Start --> PopEvent
    PopEvent --> UpdateTime
    UpdateTime --> Execute
    Execute --> ComponentCode
    ComponentCode --> SendEvents
    SendEvents --> InsertEvents
    InsertEvents --> CheckEnd
    CheckEnd -->|No| PopEvent
    CheckEnd -->|Yes| End
```

**Diagram: Event-Driven Execution Loop**

The simulation maintains two key time variables:
- `currentSimCycle`: Current simulation time in core timebase units (SimTime_t)
- `currentPriority`: Priority of the currently executing activity

Sources: [src/sst/core/simulation.cc:1008-1042](), [src/sst/core/simulation_impl.h:132-169]()

## Component and Link Organization

Components are organized hierarchically with metadata tracked by `ComponentInfo` objects:

```mermaid
graph TB
    Component1["Component<br/>ID: 0x0001000000000000<br/>Name: 'cpu0'<br/>Type: 'myLib.CPU'"]
    CompInfo1["ComponentInfo<br/>id_: 0x0001000000000000<br/>Stores params, stats, links"]
    LinkMap1["LinkMap<br/>Maps port names to Links"]
    Link1["Link: 'mem_link'<br/>latency: 100ns"]
    Link2["Link: 'cache_link'<br/>latency: 10ns"]
    
    SubComp1["SubComponent<br/>ID: 0x0001000000000001<br/>Name: 'cpu0:l1cache'"]
    SubCompInfo1["ComponentInfo<br/>id_: 0x0001000000000001<br/>parent_info -> CompInfo1"]
    
    Component1 --> CompInfo1
    CompInfo1 --> LinkMap1
    LinkMap1 --> Link1
    LinkMap1 --> Link2
    CompInfo1 --> SubCompInfo1
    SubComp1 --> SubCompInfo1
```

**Diagram: Component Hierarchy and Link Management**

The `ComponentId_t` is a 64-bit identifier where:
- Upper bits identify the parent Component
- Lower bits identify SubComponents within that Component
- Macros `COMPONENT_ID_MASK()` and `SUBCOMPONENT_ID_MASK()` extract these portions

Sources: [src/sst/core/componentInfo.h:68-104](), [src/sst/core/componentInfo.cc:84-155](), [src/sst/core/baseComponent.cc:116-127]()

## Thread and Rank Organization

SST-Core supports both shared-memory threading (within a rank) and distributed-memory parallelism (across MPI ranks):

```mermaid
graph TB
    subgraph "Rank 0"
        Sim0_0["Simulation_impl<br/>rank: 0, thread: 0"]
        Sim0_1["Simulation_impl<br/>rank: 0, thread: 1"]
        TV0_0["TimeVortex"]
        TV0_1["TimeVortex"]
        Sim0_0 --> TV0_0
        Sim0_1 --> TV0_1
    end
    
    subgraph "Rank 1"
        Sim1_0["Simulation_impl<br/>rank: 1, thread: 0"]
        TV1_0["TimeVortex"]
        Sim1_0 --> TV1_0
    end
    
    SyncMgr0["SyncManager<br/>Rank 0"]
    SyncMgr1["SyncManager<br/>Rank 1"]
    
    Sim0_0 --> SyncMgr0
    Sim0_1 --> SyncMgr0
    Sim1_0 --> SyncMgr1
    
    SyncMgr0 <-->|"MPI Exchange<br/>Cross-rank events"| SyncMgr1
    SyncMgr0 -->|"Thread Sync<br/>Inter-thread events"| SyncMgr0
```

**Diagram: Parallel Execution Structure with Thread and Rank Organization**

Key points:
- Each thread has its own `Simulation_impl` instance with independent `TimeVortex`
- Thread 0 creates the `SyncManager` that coordinates all threads in a rank ([src/sst/core/simulation.cc:322-324]())
- Components are assigned to specific `(rank, thread)` pairs during partitioning
- Links crossing thread/rank boundaries use `SyncQueue` for buffering

Sources: [src/sst/core/simulation.cc:243-261](), [src/sst/core/simulation.cc:506-591](), [src/sst/core/main.cc:437-795]()

## Configuration and Initialization Flow

The relationship between configuration, graph construction, and component instantiation:

```mermaid
graph TB
    SDL["SDL File<br/>Python configuration"]
    Config["Config object<br/>Parsed from command line"]
    ModelGen["SSTModelDescription<br/>SDL parser implementation"]
    ConfigGraph["ConfigGraph<br/>ConfigComponent nodes<br/>ConfigLink edges"]
    Partitioner["Partitioner<br/>Assigns components to ranks"]
    Factory["Factory<br/>Loads element libraries"]
    Components["Component instances<br/>Created with params"]
    ComponentInfo["ComponentInfo objects<br/>Metadata storage"]
    
    SDL --> ModelGen
    Config --> ModelGen
    ModelGen --> ConfigGraph
    ConfigGraph --> Partitioner
    Partitioner --> ConfigGraph
    ConfigGraph --> Factory
    Factory --> Components
    ConfigGraph --> ComponentInfo
    Components --> ComponentInfo
```

**Diagram: Configuration to Component Instantiation Pipeline**

The `ConfigGraph` contains:
- `ConfigComponent`: Component specifications with type, parameters, coordinates
- `ConfigLink`: Link specifications with endpoints, latencies
- `StatsConfig`: Statistics configuration
- Partitioning information (rank assignments)

During component creation:
1. `Factory::CreateComponent()` uses ELI data to instantiate the component class ([src/sst/core/simulation.cc:474-478]())
2. A `ComponentInfo` object is created to store metadata ([src/sst/core/simulation.cc:607-612]())
3. The component's constructor receives a `ComponentId_t` and retrieves its `ComponentInfo` ([src/sst/core/baseComponent.cc:42-62]())

Sources: [src/sst/core/main.cc:306-381](), [src/sst/core/simulation.cc:474-478](), [src/sst/core/simulation.cc:602-793](), [src/sst/core/baseComponent.cc:42-62]()

## Time Representation

SST-Core represents time using a 64-bit integer (`SimTime_t`) counting in core timebase units (default: 1 picosecond):

- **Core Timebase**: The atomic time unit for simulation, configurable via `--timebase` option
- **TimeConverter**: Converts between different time units and the core timebase
- **TimeLord**: Singleton that creates and manages `TimeConverter` objects ([src/sst/core/timeLord.h]())
- **UnitAlgebra**: Represents physical quantities with units (e.g., "1.5 GHz", "100 ns")

Time management is covered in detail in [Time Management](#2.4).

Sources: [src/sst/core/simulation_impl.h:132-145](), [src/sst/core/config.cc:82-99](), [src/sst/core/baseComponent.cc:523-632]()

## Summary

The core architecture of SST-Core revolves around these key concepts:

1. **Discrete-Event Simulation**: Events are scheduled in a `TimeVortex` priority queue and processed in time order
2. **Component-Based Modeling**: Simulation models are composed of reusable `Component` and `SubComponent` elements
3. **Link Communication**: Components communicate by sending `Event` objects over `Link` connections with configurable latencies
4. **Parallel Execution**: The architecture supports both threading and MPI with a `SyncManager` coordinating synchronization
5. **Flexible Time Representation**: The `TimeLord` and `TimeConverter` system supports arbitrary time units while maintaining a fixed core timebase
6. **Metadata-Driven**: `ComponentInfo` objects track component hierarchy, parameters, and configuration separately from component instances

The simulation progresses through well-defined lifecycle phases (init, setup, run, complete, finish) that coordinate all components across all threads and ranks, ensuring consistent state transitions and enabling complex initialization and finalization behaviors.

Sources: [src/sst/core/simulation_impl.h:119-377](), [src/sst/core/simulation.cc:1-270](), [src/sst/core/main.cc:798-1500](), [src/sst/core/baseComponent.h:64-750]()

---

