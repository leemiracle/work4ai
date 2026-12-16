# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile.am](Makefile.am)
- [autogen.sh](autogen.sh)
- [configure.ac](configure.ac)
- [doc/Doxyfile.in](doc/Doxyfile.in)
- [doc/Makefile.am](doc/Makefile.am)
- [scripts/sst-snippets.py](scripts/sst-snippets.py)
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



This document provides an introduction to the SST (Structural Simulation Toolkit) Core repository, its purpose, and a high-level overview of the architecture. SST-Core serves as the foundation for building modular, parallel discrete-event simulations focused on computer architecture and systems research.

For detailed information about specific subsystems, please refer to the corresponding wiki pages: [Core Architecture](#2), [Component System](#2.2), [Event Management](#2.3), [Time Management](#2.4), or other specialized topics like [Statistics System](#3.2) and [Factory and Element Loading](#3.3).

Sources: [README.md:9-11](), [src/sst/core/Makefile.am:18-155]()

## What is SST-Core?

SST-Core is the central simulation engine that provides the fundamental capabilities required to build and execute discrete-event simulations in the Structural Simulation Toolkit. It provides:

1. A fully modular design that enables extensive exploration of system parameters without intrusive changes to the simulator
2. A parallel simulation environment based on MPI that provides high performance and the ability to simulate large systems
3. A component-based architecture where system elements communicate through links with well-defined interfaces
4. Support for concurrent execution across multiple ranks and threads
5. Comprehensive timing, statistics, and configuration management facilities

SST-Core itself does not contain specific computer architecture models. Instead, it provides the framework and infrastructure necessary for element libraries (which contain the actual component models) to be loaded and connected together to form a complete simulation.

Sources: [README.md:9-11](), [CONTRIBUTING.md:15-35]()

## High-Level Architecture

The architecture of SST-Core consists of several key subsystems that work together to enable simulation.

```mermaid
graph TD
    subgraph "Core Engine"
        SimCore["Simulation Core"]
        TimeVortex["Event Scheduler<br>(TimeVortex)"]
        Factory["Factory System"]
        SyncMgr["Synchronization<br>Manager"]
        TimeLord["Time Lord"]
    end
    
    subgraph "Component Framework"
        BaseComp["BaseComponent"]
        Component["Component"]
        SubComp["SubComponent"]
        Link["Link System"]
        Stats["Statistics System"]
    end
    
    subgraph "Configuration"
        ConfigGraph["Configuration Graph"]
        ConfigOutput["Config Output"]
        Params["Parameter System"]
    end
    
    subgraph "Input/Model Specification"
        PythonModel["Python Model"]
        ModelDesc["Model Description"]
    end
    
    SimCore --> TimeVortex
    SimCore --> Factory
    SimCore --> SyncMgr
    SimCore --> TimeLord
    
    Factory --> BaseComp
    BaseComp --> Component
    BaseComp --> SubComp
    BaseComp --- Link
    BaseComp --- Stats
    
    PythonModel --> ModelDesc
    ModelDesc --> ConfigGraph
    ConfigGraph --> SimCore
    ConfigGraph --> ConfigOutput
    
    BaseComp --> Params
```

The diagram above shows the primary systems in SST-Core and their relationships. At the center is the Simulation Core, which coordinates the simulation process through several key systems:

- **TimeVortex**: Manages the event queue and ensures events are processed in the correct order
- **Factory**: Creates components, links, and other simulation objects
- **Synchronization Manager**: Coordinates execution across MPI ranks and threads
- **TimeLord**: Manages time conversions and the simulation timebase

The Component Framework is built around BaseComponent, which provides the foundation for both Components and SubComponents. These entities can communicate via Links, collect statistics, and access configuration parameters.

Sources: [src/sst/core/simulation.cc:62-94](), [src/sst/core/baseComponent.h:61-119](), [src/sst/core/main.cc:426-481]()

## Simulation Lifecycle

The simulation in SST follows a well-defined lifecycle, consisting of distinct phases:

```mermaid
flowchart TD
    Start([Start]) --> LoadModel["Load Model"]
    LoadModel --> BuildGraph["Build Configuration Graph"]
    BuildGraph --> Partition["Partition Graph"]
    Partition --> WireUp["Wire Up Components"]
    
    WireUp --> Init["Initialize Phase"]
    Init --> Setup["Setup Phase"]
    Setup --> Run["Run Phase"]
    Run --> Complete["Complete Phase"]
    Complete --> Finish["Finish Phase"]
    Finish --> End([End])
    
    subgraph "Initialization"
        Init --> |"For each component"| CompInit["Call init() on component"]
        CompInit --> UntExchange["Exchange untimed data"]
        UntExchange --> |"Repeat until no messages"| CompInit
    end
    
    subgraph "Simulation Loop"
        Run --> GetEvent["Get next event from TimeVortex"]
        GetEvent --> DeliverEvent["Deliver event to component"]
        DeliverEvent --> |"More events"| GetEvent
        DeliverEvent --> |"No more events"| SyncRanks["Synchronize ranks"]
        SyncRanks --> |"Continue"| GetEvent
        SyncRanks --> |"End condition met"| ExitLoop["Exit simulation loop"]
    end
```

The simulation process consists of these major phases:

1. **Model Loading**: The model is loaded from Python or other input formats into a ConfigGraph
2. **Graph Building and Partitioning**: Components are created and distributed across MPI ranks and threads
3. **Initialization Phase**: Components initialize and exchange untimed data
4. **Setup Phase**: Components prepare for simulation
5. **Run Phase**: The main simulation loop runs, processing events in timestamp order
6. **Complete Phase**: Similar to init, allows untimed data exchange after simulation
7. **Finish Phase**: Final cleanup and statistics output

Each phase calls specific methods on all components in the simulation, allowing components to properly initialize, run, and clean up.

Sources: [src/sst/core/simulation.cc:248-372](), [src/sst/core/simulation.cc:686-766](), [src/sst/core/baseComponent.h:94-118]()

## Components and Links

The component system is the foundation of SST simulations. Components represent the functional units of a simulation and communicate with each other through links.

```mermaid
classDiagram
    class BaseComponent {
        +getId(): ComponentId_t
        +getName(): string
        +configureLink(): Link*
        +registerClock(): TimeConverter*
        +registerStatistic(): Statistic<T>*
        +init(phase: unsigned)
        +setup()
        +complete(phase: unsigned)
        +finish()
    }
    
    class Component {
        +setPrimaryComponent()
        +primaryComponentDoNotEndSim()
        +primaryComponentOKToEndSim()
    }
    
    class SubComponent {
        +SubComponent(id: ComponentId_t)
    }
    
    class Link {
        +send(event: Event*)
        +recv(): Event*
        +setFunctor(handler: Event::HandlerBase*)
        +setLatency(latency: SimTime_t)
    }
    
    class TimeConverter {
        +convertToCoreTime(time: SimTime_t): SimTime_t
        +convertFromCoreTime(time: SimTime_t): SimTime_t
    }
    
    class Event {
        +getDeliveryTime(): SimTime_t
        +setDeliveryTime(time: SimTime_t)
    }
    
    BaseComponent <|-- Component
    BaseComponent <|-- SubComponent
    BaseComponent --> Link : configures
    BaseComponent --> TimeConverter : uses
    Link --> Event : sends/receives
```

### Component Hierarchy

- **BaseComponent**: The abstract base class providing common functionality for all components
- **Component**: Primary simulation entity that can be directly instantiated from the configuration
- **SubComponent**: A component that exists within the context of another component (parent)

Components communicate through links configured with specific latencies and handle events through registered handler functions. The simulation engine ensures events are delivered at the correct simulation time.

Sources: [src/sst/core/baseComponent.h:61-149](), [src/sst/core/componentInfo.h:41-110](), [src/sst/core/baseComponent.cc:39-101]()

## Configuration System

SST uses a flexible configuration system to define simulation models and parameters.

```mermaid
flowchart TD
    subgraph "Model Definition"
        PyModel["Python Model"]
        ModelDesc["SST Model Description"]
    end
    
    subgraph "Configuration Objects"
        ConfigGraph["ConfigGraph"]
        ConfigComp["ConfigComponent"]
        ConfigLink["ConfigLink"]
        ConfigSubComp["ConfigSubComponent"]
        Params["Params"]
    end
    
    subgraph "Runtime Objects"
        Component["Component"]
        Link["Link"]
        SubComp["SubComponent"]
    end
    
    PyModel --> ModelDesc
    ModelDesc --> ConfigGraph
    
    ConfigGraph --> |contains| ConfigComp
    ConfigGraph --> |contains| ConfigLink
    ConfigComp --> |contains| ConfigSubComp
    ConfigComp --> |has| Params
    
    ConfigGraph --> Factory["Factory System"]
    Factory --> Component
    Factory --> SubComp
    ConfigLink --> Link
    Params --> Component
```

The configuration process starts with a Python script that defines the simulation model. This model is parsed and converted into a ConfigGraph containing ConfigComponent and ConfigLink objects. The Factory system then uses this graph to create the actual simulation components.

The ConfigGraph represents the entire simulation and contains information about:
- Components and their parameters
- Links between components and their latencies
- Statistics configuration
- Rank and thread assignments for parallel simulation

Sources: [src/sst/core/configGraph.h:49-131](), [src/sst/core/configGraph.h:261-333](), [src/sst/core/config.h:97-114](), [src/sst/core/cfgoutput/pythonConfigOutput.cc:254-255]()

## Time Management

SST uses discrete events scheduled at specific simulation times to advance the simulation. The time system consists of:

```mermaid
graph TD
    TimeLord["TimeLord<br>(Global Time Manager)"]
    TimeConverter["TimeConverter<br>(Time Unit Converter)"]
    TimeVortex["TimeVortex<br>(Event Queue)"]
    Event["Event<br>(Timestamped Activity)"]
    Clock["Clock<br>(Periodic Events)"]
    Link["Link<br>(Event Transport)"]
    
    TimeLord --> |creates| TimeConverter
    TimeVortex --> |stores| Event
    Event --> |scheduled at| TimeConverter
    Link --> |latency in| TimeConverter
    Clock --> |period in| TimeConverter
    Component --> |registers| Clock
    Component --> |configures| Link
```

- **TimeLord**: Manages the global time base and creates TimeConverter objects
- **TimeConverter**: Converts between different time units and the core's internal time representation
- **TimeVortex**: Priority queue that stores events ordered by their delivery time
- **Clock**: A special type of periodic event that calls registered handlers at regular intervals

The simulation processes events in strict timestamp order, ensuring causality is preserved. Time in SST is represented by a 64-bit integer where each tick represents a configurable time base (default is 1 picosecond).

Sources: [src/sst/core/simulation.cc:66-86](), [src/sst/core/baseComponent.cc:487-612](), [src/sst/core/config.cc:313-336]()

## Event Management and Links

SST components communicate by sending events through links. Events are delivered to the receiving component at the simulation time determined by the event timestamp plus the link latency.

```mermaid
sequenceDiagram
    participant ComponentA
    participant LinkAB as "Link A->B"
    participant TimeVortex
    participant LinkBA as "Link B->A"
    participant ComponentB
    
    ComponentA->>LinkAB: send(event)
    LinkAB->>TimeVortex: insert(event with latency)
    TimeVortex->>LinkBA: deliver next event
    LinkBA->>ComponentB: receive handler(event)
    ComponentB->>LinkBA: send(response)
    LinkBA->>TimeVortex: insert(response with latency)
    TimeVortex->>LinkAB: deliver next event
    LinkAB->>ComponentA: receive handler(response)
```

The process involves:
1. Component A creates an event and sends it through a link to Component B
2. The link adds its configured latency to the event's timestamp and schedules it in the TimeVortex
3. When simulation time reaches the event's delivery time, the TimeVortex extracts the event
4. The event is delivered to Component B through the appropriate link
5. Component B processes the event using a registered handler function

Links can be configured with different latencies in each direction and can use either handler functions or polling to process received events.

Sources: [src/sst/core/baseComponent.h:263-299](), [src/sst/core/baseComponent.cc:298-394](), [src/sst/core/simulation.cc:510-636]()

## Parallel Simulation Capabilities

SST provides robust parallel simulation capabilities using both MPI for distributed memory parallelism and threads for shared memory parallelism.

```mermaid
graph TD
    subgraph "SST Simulation"
        Rank0["MPI Rank 0"]
        Rank1["MPI Rank 1"]
        RankN["MPI Rank N..."]
    end
    
    subgraph "Rank 0 Details"
        direction TB
        Thread0_0["Thread 0"]
        Thread0_1["Thread 1"]
        Thread0_M["Thread M..."]
        Sync0["Sync Manager"]
        
        Thread0_0 --- Thread0_1
        Thread0_1 --- Thread0_M
        Sync0 --- Thread0_0
        Sync0 --- Thread0_1
        Sync0 --- Thread0_M
    end
    
    subgraph "Rank 1 Details"
        direction TB
        Thread1_0["Thread 0"]
        Thread1_1["Thread 1"]
        Thread1_M["Thread M..."]
        Sync1["Sync Manager"]
        
        Thread1_0 --- Thread1_1
        Thread1_1 --- Thread1_M
        Sync1 --- Thread1_0
        Sync1 --- Thread1_1
        Sync1 --- Thread1_M
    end
    
    Rank0 <--> Rank1
    Rank1 <--> RankN
    Rank0 <--> RankN
    
    Sync0 <--> Sync1
```

Key aspects of parallel simulation in SST:

1. **Partitioning**: The simulation graph is partitioned across MPI ranks and threads to balance computational load
2. **Synchronization**: The SyncManager ensures causality is maintained across ranks and threads
3. **Conservative Synchronization**: SST uses a conservative synchronization approach to ensure events are processed in timestamp order
4. **Look-ahead**: The minimum latency of cross-partition links determines the look-ahead window for optimizing parallel performance

The partitioning process can use different strategies (simple, linear, self-contained, zoltan) to distribute components across the available computational resources.

Sources: [src/sst/core/main.cc:416-434](), [src/sst/core/simulation.cc:415-483](), [src/sst/core/config.cc:124-131]()

## Statistics Collection

SST provides a comprehensive statistics collection framework for gathering performance metrics during simulation.

```mermaid
classDiagram
    class StatisticBase {
        +enable()
        +disable()
        +addData()
        +registerOutputFields()
        +outputStatisticFields()
    }
    
    class StatisticProcessingEngine {
        +registerStatisticWithEngine()
        +performStatisticOutput()
        +performGlobalStatisticOutput()
    }
    
    class StatisticOutput {
        +registerField()
        +outputField()
        +startOfSimulation()
        +endOfSimulation()
    }
    
    class Statistic~T~ {
        +addData(data: T)
    }
    
    class AccumulatorStatistic~T~ {
        +getSum(): T
        +getMin(): T
        +getMax(): T
    }
    
    class HistogramStatistic~T~ {
        +getBinCount(): uint64_t
        +getBinStart(): T
        +getBinWidth(): T
    }
    
    StatisticBase <|-- Statistic~T~
    Statistic~T~ <|-- AccumulatorStatistic~T~
    Statistic~T~ <|-- HistogramStatistic~T~
    
    StatisticProcessingEngine --> StatisticBase : manages
    StatisticProcessingEngine --> StatisticOutput : uses
    BaseComponent --> StatisticBase : creates/manages
```

The statistics system allows:

1. Components to register statistics of different types (count, accumulator, histogram)
2. Statistics to be enabled selectively via the configuration
3. Multiple output formats (text, CSV, HDF5, JSON)
4. Periodic or end-of-simulation output
5. Statistic groups for organizing related statistics

Statistics can be registered and used in Components or SubComponents, and their data collection and output behavior can be controlled through parameters in the simulation configuration.

Sources: [src/sst/core/baseComponent.h:539-576](), [src/sst/core/configGraph.cc:103-171](), [src/sst/core/simulation.cc:487-491]()

## Factory and Element Loading

The Factory system in SST is responsible for loading element libraries and creating simulation components.

```mermaid
graph TD
    Factory["Factory System"]
    ELI["Element Library Interface<br>(ELI)"]
    LibraryLoader["Library Loader"]
    ComponentInfo["Component Info"]
    ElementInfo["Element Info"]
    
    Factory --> ELI
    Factory --> LibraryLoader
    ELI --> ElementInfo
    ElementInfo --> ComponentInfo
    
    LibraryLoader --> |loads| DynamicLibraries["Dynamic Libraries<br>(*.so files)"]
    DynamicLibraries --> |register with| ELI
    
    Factory --> |creates| SimComponents["Simulation Components"]
    Factory --> |creates| SimSubcomponents["Simulation SubComponents"]
    
    ConfigGraph --> Factory
    Factory --> SimComponents
    Factory --> SimSubcomponents
```

The Factory system:

1. Discovers and loads element libraries at runtime
2. Uses the Element Library Interface (ELI) to register element implementations
3. Creates components and subcomponents as specified in the ConfigGraph
4. Provides introspection capabilities for available element types and their parameters

Element libraries use ELI macros to register their components, which allows SST-Core to discover what elements are available without requiring changes to the core code.

Sources: [src/sst/core/factory.h](), [src/sst/core/baseComponent.cc:117-120](), [src/sst/core/main.cc:538-572](), [CONTRIBUTING.md:26-30]()

## Summary

SST-Core provides a powerful, flexible framework for discrete-event simulation with several key features:

1. A component-based architecture where elements communicate through links
2. A parallel simulation environment using MPI and threads
3. Comprehensive time management and event scheduling
4. Flexible configuration through Python scripting
5. Detailed statistics collection and output
6. Dynamic loading of element libraries

This overview provides the foundation for understanding how SST simulations are structured and executed. For more detailed information about specific subsystems, please refer to the dedicated pages on those topics.

Sources: [README.md:9-11](), [CONTRIBUTING.md:15-35]()

---

# Page: Core Architecture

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

# Page: Simulation Engine and Lifecycle

# Simulation Engine and Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sst/core/config.cc](src/sst/core/config.cc)
- [src/sst/core/config.h](src/sst/core/config.h)
- [src/sst/core/configBase.cc](src/sst/core/configBase.cc)
- [src/sst/core/configBase.h](src/sst/core/configBase.h)
- [src/sst/core/configShared.cc](src/sst/core/configShared.cc)
- [src/sst/core/configShared.h](src/sst/core/configShared.h)
- [src/sst/core/main.cc](src/sst/core/main.cc)
- [src/sst/core/simulation.cc](src/sst/core/simulation.cc)
- [src/sst/core/simulation_impl.h](src/sst/core/simulation_impl.h)

</details>



## Purpose and Scope

This document describes the core simulation engine implementation in SST-Core, focusing on the `Simulation_impl` class and the discrete-event simulation lifecycle. It covers:

- The `Simulation_impl` class architecture and responsibilities
- Simulation lifecycle phases (initialization, setup, run, complete, finish)
- Event scheduling through the TimeVortex
- Parallel execution model with MPI ranks and threads
- Configuration parsing and simulation setup

For information about individual components and their behavior, see [Component System](#2.2). For details on how events are passed between components, see [Event Management and Link System](#2.3). For time management and conversion utilities, see [Time Management](#2.4).

## Core Simulation Engine Architecture

The `Simulation_impl` class is the central orchestrator of the SST discrete-event simulation. Each thread of execution has its own `Simulation_impl` instance, stored in a thread-local map. The class manages the event queue (TimeVortex), component lifecycle, synchronization, and overall simulation progression.

```mermaid
graph TB
    main["main()"]
    Config["Config<br/>(command line parsing)"]
    SimImpl["Simulation_impl<br/>(per-thread instance)"]
    TimeVortex["TimeVortex<br/>(event queue)"]
    SyncMgr["SyncManager<br/>(rank/thread sync)"]
    CompInfoMap["ComponentInfoMap<br/>(component registry)"]
    StatEngine["StatisticProcessingEngine"]
    TimeLord["TimeLord<br/>(time conversions)"]
    RealTime["RealTimeManager<br/>(signal handling)"]
    
    main --> Config
    Config --> SimImpl
    SimImpl --> TimeVortex
    SimImpl --> SyncMgr
    SimImpl --> CompInfoMap
    SimImpl --> StatEngine
    SimImpl --> TimeLord
    SimImpl --> RealTime
    
    TimeVortex -.executes.-> Activity["Activity<br/>(Event/Action)"]
    CompInfoMap -.contains.-> ComponentInfo["ComponentInfo<br/>(component metadata)"]
```

**Sources:** [src/sst/core/simulation_impl.h:122-180](), [src/sst/core/simulation.cc:271-350]()

### Key Data Members

| Member | Type | Purpose |
|--------|------|---------|
| `timeVortex` | `TimeVortex*` | Priority queue for scheduled events and actions |
| `currentSimCycle` | `SimTime_t` | Current simulation time in core timebase units |
| `currentPriority` | `int` | Priority of currently executing activity |
| `endSimCycle` | `SimTime_t` | Time when simulation should end |
| `my_rank` | `RankInfo` | This instance's MPI rank and thread number |
| `num_ranks` | `RankInfo` | Total number of ranks and threads |
| `syncManager` | `SyncManager*` | Manages synchronization between ranks/threads |
| `compInfoMap` | `ComponentInfoMap` | Registry of all components on this partition |
| `clockMap` | `clockMap_t` | Registered clocks and their handlers |
| `independent` | `bool` | True if no synchronization needed with other threads/ranks |

**Sources:** [src/sst/core/simulation_impl.h:493-522]()

## Simulation Lifecycle Phases

The simulation progresses through distinct phases, each with specific purposes and barriers to ensure all threads/ranks progress together.

```mermaid
stateDiagram-v2
    [*] --> Config: main() starts
    Config --> Build: parseCmdLine()
    
    state Build {
        [*] --> GraphLoad: Model generation
        GraphLoad --> Partition: Partitioning
        Partition --> CreateSim: createSimulation()
        CreateSim --> LinkPrep: prepareLinks()
        LinkPrep --> WireUp: performWireUp()
        WireUp --> [*]
    }
    
    Build --> Init: initialize()
    
    state Init {
        [*] --> InitPhase0
        InitPhase0 --> InitPhaseN: Untimed message exchange
        InitPhaseN --> [*]: No messages sent
    }
    
    Init --> Setup: setup()
    Setup --> Run: prepare_for_run() + run()
    
    state Run {
        [*] --> PopEvent: timeVortex->pop()
        PopEvent --> Execute: activity->execute()
        Execute --> CheckEnd: Check endSim flag
        CheckEnd --> PopEvent: Continue
        CheckEnd --> [*]: endSim == true
    }
    
    Run --> Complete: Simulation ended
    
    state Complete {
        [*] --> CompletePhase0
        CompletePhase0 --> CompletePhaseN: Untimed message exchange
        CompletePhaseN --> [*]: No messages sent
    }
    
    Complete --> Finish: finish()
    Finish --> [*]: Simulation complete
```

**Sources:** [src/sst/core/main.cc:827-847](), [src/sst/core/simulation.cc:802-902](), [src/sst/core/simulation.cc:941-1076]()

### Phase Descriptions

#### 1. Configuration Phase

The simulation begins by parsing the command line and configuration files. The `Config` class manages all runtime options.

- **Entry Point:** `Config::parseCmdLine()` at [src/sst/core/config.cc:415-554]()
- **Key Activities:**
  - Parse command line arguments using `getopt_long`
  - Load SDL (Simulation Description Language) file
  - Set simulation parameters (threads, stop time, timebase, etc.)
  - Initialize environment variables and library paths

**Sources:** [src/sst/core/config.cc:415-554](), [src/sst/core/main.cc:856-870]()

#### 2. Build Phase

Creates the simulation infrastructure, including graph loading, partitioning, and component instantiation.

**Key Functions:**
- `start_graph_creation()` - Loads the configuration graph at [src/sst/core/main.cc:306-381]()
- `start_partitioning()` - Distributes components across ranks at [src/sst/core/main.cc:383-435]()
- `Simulation_impl::createSimulation()` - Creates per-thread instances at [src/sst/core/simulation.cc:242-261]()
- `Simulation_impl::prepareLinks()` - Creates Link objects at [src/sst/core/simulation.cc:602-754]()
- `Simulation_impl::performWireUp()` - Instantiates components at [src/sst/core/simulation.cc:758-793]()

The build phase is tracked with the `basicPerf` performance tracker:
```cpp
Simulation_impl::basicPerf.beginRegion("build");
// ... build operations ...
Simulation_impl::basicPerf.endRegion("build");
```

**Sources:** [src/sst/core/main.cc:306-435](), [src/sst/core/simulation.cc:602-793]()

#### 3. Init Phase

The `initialize()` method allows components to exchange untimed data before simulation begins. This phase repeats until no component sends any messages.

```cpp
void Simulation_impl::initialize() {
    init_phase_start_time_ = sst_get_cpu_time();
    bool done = false;
    initBarrier.wait();
    
    do {
        initBarrier.wait();
        if (my_rank.thread == 0) untimed_msg_count = 0;
        initBarrier.wait();
        
        for (auto iter = compInfoMap.begin(); iter != compInfoMap.end(); ++iter) {
            (*iter)->getComponent()->init(untimed_phase);
        }
        
        initBarrier.wait();
        syncManager->exchangeLinkUntimedData(untimed_msg_count);
        initBarrier.wait();
        
        if (untimed_msg_count == 0) done = true;
        untimed_phase++;
    } while (!done);
    
    init_phase_total_time_ = sst_get_cpu_time() - init_phase_start_time_;
}
```

**Sources:** [src/sst/core/simulation.cc:802-847]()

#### 4. Setup Phase

The `setup()` method finalizes component configuration before the timed simulation begins.

```cpp
void Simulation_impl::setup() {
    setupBarrier.wait();
    
    /* Enforce finalization of SharedObjects */
    if (my_rank.thread == 0) {
        SharedObject::manager.updateState(true);
    }
    
    setupBarrier.wait();
    
    for (auto iter = compInfoMap.begin(); iter != compInfoMap.end(); ++iter) {
        (*iter)->getComponent()->setup();
    }
    
    setupBarrier.wait();
}
```

**Sources:** [src/sst/core/simulation.cc:885-902]()

#### 5. Run Phase

The main simulation loop executes events from the TimeVortex in timestamp order.

```cpp
void Simulation_impl::run() {
    bool time_fault = false;
    while (LIKELY(!endSim && !time_fault)) {
        current_activity = timeVortex->pop();
        SimTime_t event_time = current_activity->getDeliveryTime();
        
        time_fault = event_time < currentSimCycle;
        currentSimCycle = event_time;
        currentPriority = current_activity->getPriority();
        
        current_activity->execute();
        
        // Handle signals if needed
        if (UNLIKELY(0 != signal_arrived_ || enter_interactive_)) {
            // ... signal handling code ...
        }
    }
}
```

The loop continues until:
- The `endSim` flag is set (by a StopAction or Exit mechanism)
- A time fault is detected (time going backwards, indicating an error)

**Sources:** [src/sst/core/simulation.cc:941-1076]()

#### 6. Complete Phase

Similar to the init phase, `complete()` allows components to exchange untimed data after simulation ends.

```cpp
void Simulation_impl::complete() {
    complete_phase_start_time_ = sst_get_cpu_time();
    completeBarrier.wait();
    untimed_phase = 0;
    
    // Prepare links for complete phase
    for (auto& i : compInfoMap) {
        i->prepareForComplete();
    }
    syncManager->prepareForComplete();
    
    bool done = false;
    completeBarrier.wait();
    
    do {
        completeBarrier.wait();
        if (my_rank.thread == 0) untimed_msg_count = 0;
        completeBarrier.wait();
        
        for (auto iter = compInfoMap.begin(); iter != compInfoMap.end(); ++iter) {
            (*iter)->getComponent()->complete(untimed_phase);
        }
        
        completeBarrier.wait();
        syncManager->exchangeLinkUntimedData(untimed_msg_count);
        completeBarrier.wait();
        
        if (untimed_msg_count == 0) done = true;
        untimed_phase++;
    } while (!done);
    
    complete_phase_total_time_ = sst_get_cpu_time() - complete_phase_start_time_;
}
```

**Sources:** [src/sst/core/simulation.cc:850-882]()

#### 7. Finish Phase

The `finish()` method allows components to perform final cleanup and output generation. This is implemented in the main simulation loop control flow.

**Sources:** [src/sst/core/main.cc:714-721]()

## Event Scheduling with TimeVortex

The TimeVortex is the core event queue that orders all activities (events and actions) by their scheduled execution time.

```mermaid
graph TB
    Component["Component"]
    Link["Link"]
    Clock["Clock"]
    TimeVortex["TimeVortex<br/>(Priority Queue)"]
    SimImpl["Simulation_impl"]
    Activity["Activity<br/>(base class)"]
    Event["Event<br/>(inter-component)"]
    Action["Action<br/>(clock, exit, etc)"]
    
    Component -->|"send(event)"| Link
    Link -->|"insert()"| TimeVortex
    Clock -->|"schedule tick"| TimeVortex
    
    TimeVortex -.contains.-> Activity
    Activity -.is_a.-> Event
    Activity -.is_a.-> Action
    
    SimImpl -->|"pop()"| TimeVortex
    TimeVortex -->|"returns next"| Activity
    SimImpl -->|"execute()"| Activity
```

**Sources:** [src/sst/core/simulation.cc:1010-1020]()

### TimeVortex Operations

| Operation | Description | Location |
|-----------|-------------|----------|
| `insert(Activity*)` | Add an activity to the queue with delivery time | Called from Link::send() |
| `pop()` | Remove and return the next activity to execute | [src/sst/core/simulation.cc:1010]() |
| `front()` | View next activity without removing | [src/sst/core/simulation.cc:489]() |
| `empty()` | Check if queue is empty | Used in stop conditions |

The TimeVortex type is configurable via `--timeVortex` option. Default is `sst.timevortex.priority_queue`. For multi-threaded simulations with direct inter-thread links, `.ts` is appended to make it thread-safe.

**Configuration:**
```cpp
timeVortexType = config.timeVortex();
if (!restart) {
    direct_interthread = config.interthread_links();
    if (direct_interthread && num_ranks.thread > 1) 
        timeVortexType = timeVortexType + ".ts";
}
timeVortex = factory->Create<TimeVortex>(timeVortexType, p);
```

**Sources:** [src/sst/core/simulation.cc:302-314]()

### Activity Types

Activities in the TimeVortex are sorted by:
1. Delivery time (primary)
2. Priority (secondary)
3. Queue order (tertiary, for determinism)

**Events** are used for inter-component communication and include handler information for efficient routing. They are sorted specially to group by handler.

**Actions** include:
- `Clock` - Periodic callbacks to components
- `StopAction` - Signals simulation end
- `Exit` - Synchronization point for parallel execution
- `CheckpointAction` - Triggers checkpoint creation
- `SimulatorHeartbeat` - Progress reporting

**Sources:** [src/sst/core/simulation.cc:76-108]()

## Parallel Execution Model

SST-Core supports two-level parallelism: MPI ranks for distributed memory and threads within each rank for shared memory.

```mermaid
graph TB
    subgraph "MPI Rank 0"
        T00["Simulation_impl<br/>thread=0"]
        T01["Simulation_impl<br/>thread=1"]
        Sync0["SyncManager<br/>(shared)"]
        T00 -.sync.-> Sync0
        T01 -.sync.-> Sync0
    end
    
    subgraph "MPI Rank 1"
        T10["Simulation_impl<br/>thread=0"]
        T11["Simulation_impl<br/>thread=1"]
        Sync1["SyncManager<br/>(shared)"]
        T10 -.sync.-> Sync1
        T11 -.sync.-> Sync1
    end
    
    Sync0 <==>|"MPI Communication"| Sync1
    
    T00 -.barrier.-> Barrier["Thread Barriers<br/>(initBarrier, setupBarrier, etc)"]
    T01 -.barrier.-> Barrier
    T10 -.barrier.-> Barrier2["Thread Barriers"]
    T11 -.barrier.-> Barrier2
```

**Sources:** [src/sst/core/simulation_impl.h:449-455](), [src/sst/core/simulation.cc:271-280]()

### RankInfo Structure

The `RankInfo` class encapsulates the two-level hierarchy:

```cpp
struct RankInfo {
    uint32_t rank;   // MPI rank (0 to num_ranks-1)
    uint32_t thread; // Thread within rank (0 to num_threads-1)
};
```

Each `Simulation_impl` instance has:
- `my_rank` - This instance's rank and thread
- `num_ranks` - Total number of ranks and threads

**Sources:** [src/sst/core/simulation_impl.h:147-151]()

### Thread Synchronization

SST-Core uses barriers to synchronize threads within each rank at phase boundaries:

| Barrier | Purpose |
|---------|---------|
| `initBarrier` | Synchronizes during initialization phase |
| `setupBarrier` | Synchronizes during setup phase |
| `runBarrier` | Synchronizes before/after run phase (unused during run loop) |
| `completeBarrier` | Synchronizes during complete phase |
| `finishBarrier` | Synchronizes during finish phase |
| `exitBarrier` | Final synchronization before exit |

Barriers are static members shared by all `Simulation_impl` instances on a rank:
```cpp
static Core::ThreadSafe::Barrier initBarrier;
static Core::ThreadSafe::Barrier completeBarrier;
static Core::ThreadSafe::Barrier setupBarrier;
// ... etc
```

**Sources:** [src/sst/core/simulation_impl.h:449-454](), [src/sst/core/simulation.cc:806-829]()

### Rank Synchronization

The `SyncManager` handles synchronization between MPI ranks and threads. It manages:

- **Minimum lookahead time:** Determines how far ahead events can be sent without synchronization
- **Synchronization barriers:** Periodic synchronization points in parallel simulation
- **Link communication:** Exchange of events between ranks
- **Exit coordination:** Ensures all ranks exit together

For **independent threads** (no cross-thread/rank links), synchronization is skipped:
```cpp
if (min_part == MAX_SIMTIME_T && num_cross_thread_links == 0) {
    independent = true;
}
else {
    independent = false;
}
```

**Sources:** [src/sst/core/simulation.cc:506-591](), [src/sst/core/simulation.cc:585-590]()

### Inter-thread Latencies

The simulation tracks minimum latencies between threads to optimize synchronization:

```cpp
std::vector<SimTime_t> interThreadLatencies;  // Per-thread minimum latencies
SimTime_t interThreadMinLatency;              // Overall minimum
```

These are computed during `processGraphInfo()` by examining all links that cross thread boundaries:
```cpp
for (auto iter = links.begin(); iter != links.end(); ++iter) {
    ConfigLink* clink = *iter;
    // ... check if link crosses thread boundary ...
    if (clink->getMinLatency() < interThreadMinLatency) {
        interThreadMinLatency = clink->getMinLatency();
    }
}
```

**Sources:** [src/sst/core/simulation.cc:513-567]()

## Main Entry Point and Execution Flow

The `main()` function in [src/sst/core/main.cc]() orchestrates the entire simulation lifecycle.

```mermaid
sequenceDiagram
    participant main
    participant Config
    participant Graph as ConfigGraph
    participant Factory
    participant Thread0
    participant ThreadN
    
    main->>Config: parseCmdLine(argc, argv)
    main->>Graph: Load SDL file
    main->>Graph: Partition components
    
    par Thread Creation
        main->>Thread0: start_simulation(tid=0)
        main->>ThreadN: start_simulation(tid=n)
    end
    
    Note over Thread0,ThreadN: Build Phase (barriers synchronize)
    Thread0->>Thread0: processGraphInfo()
    ThreadN->>ThreadN: processGraphInfo()
    Thread0->>Thread0: prepareLinks()
    ThreadN->>ThreadN: prepareLinks()
    Thread0->>Thread0: performWireUp()
    ThreadN->>ThreadN: performWireUp()
    
    Note over Thread0,ThreadN: Execution Phase
    Thread0->>Thread0: initialize()
    ThreadN->>ThreadN: initialize()
    Thread0->>Thread0: setup()
    ThreadN->>ThreadN: setup()
    Thread0->>Thread0: run()
    ThreadN->>ThreadN: run()
    Thread0->>Thread0: complete()
    ThreadN->>ThreadN: complete()
    Thread0->>Thread0: finish()
    ThreadN->>ThreadN: finish()
    
    Thread0-->>main: Thread complete
    ThreadN-->>main: Thread complete
    main->>main: Print statistics & cleanup
```

**Sources:** [src/sst/core/main.cc:798-1179]()

### Thread Creation and Simulation Start

For multi-threaded execution, `main()` spawns worker threads:

```cpp
std::vector<std::thread> threads(num_threads);
for (uint32_t i = 0; i < num_threads; i++) {
    threads[i] = std::thread(start_simulation, i, std::ref(threadInfo[i]), 
                            std::ref(barrier), 0, 0);
}
```

Each thread calls `start_simulation()` which:
1. Creates thread-local `Simulation_impl` instance
2. Initializes mempools and local data structures
3. Processes graph info and creates components
4. Executes all lifecycle phases
5. Collects performance metrics

**Sources:** [src/sst/core/main.cc:454-795](), [src/sst/core/main.cc:890-934]()

### Sequential Startup Mode

For debugging, SST can serialize rank initialization using `--rank-seq-startup`:

```cpp
force_rank_sequential_start(cfg.rank_seq_startup(), myRank, world_size);
// ... initialization code ...
force_rank_sequential_stop(cfg.rank_seq_startup(), myRank, world_size);
```

This uses MPI point-to-point communication to create a "token passing" pattern where each rank waits for the previous rank to complete its initialization.

**Sources:** [src/sst/core/main.cc:89-128](), [src/sst/core/main.cc:325-368]()

### Performance Tracking

The `BasicPerfTracker` records timing information for each phase:

```cpp
Simulation_impl::basicPerf.beginRegion("build");
// ... build phase ...
Simulation_impl::basicPerf.endRegion("build");

Simulation_impl::basicPerf.beginRegion("execute");
Simulation_impl::basicPerf.beginRegion("init");
// ... init phase ...
Simulation_impl::basicPerf.endRegion("init");
```

Timing data can be output in multiple formats using `--print-timing-info` and `--timing-info-json` options.

**Sources:** [src/sst/core/main.cc:637-692](), [src/sst/core/simulation_impl.h:457]()

## Shutdown and Exit

The simulation can end through several mechanisms:

### Normal Exit
- `StopAction` triggered at configured stop time
- `Exit` action coordinating parallel exit
- Empty TimeVortex (no more events to process)

### Signal-based Exit
- SIGINT/SIGTERM - Emergency shutdown
- SIGUSR1/SIGUSR2 - Configurable actions via `--sigusr1` and `--sigusr2`

### Exit Coordination

The `Exit` class (one per rank) coordinates shutdown:

```cpp
class Exit {
    // Counts how many threads have indicated end
    unsigned int m_refCount;
    // True when all ranks agree simulation should end
    bool m_exit;
};
```

Each thread calls `Exit::check()` which:
1. Increments reference count
2. When all threads on rank have checked, performs MPI_Allreduce
3. Sets `m_exit` if all ranks agree
4. Resets counter for next check

**Sources:** [src/sst/core/exit.h](), [src/sst/core/simulation.cc:322-324]()

### Shutdown Mode

The simulation tracks shutdown mode to handle cleanup appropriately:

```cpp
enum ShutdownMode_t {
    SHUTDOWN_CLEAN,     /* Normal shutdown */
    SHUTDOWN_SIGNAL,    /* SIGINT or SIGTERM received */
    SHUTDOWN_EMERGENCY, /* emergencyShutdown() called */
};
```

**Sources:** [src/sst/core/simulation_impl.h:485-489]()

---

# Page: Component System

# Component System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sst/core/baseComponent.cc](src/sst/core/baseComponent.cc)
- [src/sst/core/baseComponent.h](src/sst/core/baseComponent.h)
- [src/sst/core/component.cc](src/sst/core/component.cc)
- [src/sst/core/component.h](src/sst/core/component.h)
- [src/sst/core/componentInfo.cc](src/sst/core/componentInfo.cc)
- [src/sst/core/componentInfo.h](src/sst/core/componentInfo.h)
- [src/sst/core/configGraph.h](src/sst/core/configGraph.h)
- [src/sst/core/link.cc](src/sst/core/link.cc)
- [src/sst/core/link.h](src/sst/core/link.h)
- [src/sst/core/subcomponent.cc](src/sst/core/subcomponent.cc)
- [src/sst/core/subcomponent.h](src/sst/core/subcomponent.h)

</details>



The Component System provides the building blocks for SST simulations. Components are instantiated by the Factory, managed by Simulation_impl, and communicate through Links. This system consists of three main elements:

1. **BaseComponent** - Abstract base class providing common functionality
2. **Component** - Top-level simulation entities that can be instantiated from configuration
3. **SubComponent** - Composable functionality that extends Components

Components interact with the simulation engine through ComponentInfo metadata objects, which track parent-child relationships, link mappings, and lifecycle state.

For information about the Simulation Engine that creates and executes components, see page 2.1. For details on how components communicate, see page 2.3.

## Component Class Hierarchy

The component system is built on a three-tier inheritance hierarchy with BaseComponent as the foundation:

**Component Class Hierarchy**

```mermaid
classDiagram
    class serializable_base {
        <<interface>>
        +serialize_order()
    }
    
    class BaseComponent {
        #ComponentInfo* my_info_
        #Simulation_impl* sim_
        #vector~Clock::HandlerBase*~ clock_handlers_
        #set~SimTime_t~ registered_clocks_
        +BaseComponent(ComponentId_t id)
        +getId() ComponentId_t
        +getName() string
        +getType() string
        +configureLink(name, handler) Link*
        +configureSelfLink(name, handler) Link*
        +registerClock(freq, handler) TimeConverter*
        +registerStatistic(name) Statistic*
        +init(phase)
        +setup()
        +finish()
        +complete(phase)
        #loadModule(type, params) T*
        #loadUserSubComponent(slot, params) T*
        #loadAnonymousSubComponent(type, slot, params) T*
    }
    
    class Component {
        +Component(ComponentId_t id, Params& params)
        +registerAsPrimaryComponent()
        +primaryComponentDoNotEndSim()
        +primaryComponentOKToEndSim()
    }
    
    class SubComponent {
        +SubComponent(ComponentId_t id)
    }
    
    serializable_base <|-- BaseComponent
    BaseComponent <|-- Component
    BaseComponent <|-- SubComponent
    Component "1" *-- "0..*" SubComponent : contains
```

Sources: [src/sst/core/baseComponent.h:64-84](), [src/sst/core/component.h:30-56](), [src/sst/core/subcomponent.h:28-49]()

## BaseComponent Class

BaseComponent (defined in [src/sst/core/baseComponent.h:64-1334]()) is the abstract base class for all simulation entities. It inherits from `SST::Core::Serialization::serializable_base` to support checkpointing.

### Core Member Variables

| Member | Type | Purpose |
|--------|------|---------|
| `my_info_` | `ComponentInfo*` | Pointer to metadata object tracking component state |
| `sim_` | `Simulation_impl*` | Pointer to simulation engine |
| `clock_handlers_` | `vector<Clock::HandlerBase*>` | Registered clock callback handlers |
| `registered_clocks_` | `set<SimTime_t>` | Clock frequencies this component uses |

The constructor [src/sst/core/baseComponent.cc:42-62]() retrieves the ComponentInfo object from Simulation_impl and sets up statistics.

### Link Configuration

BaseComponent provides multiple overloads for configuring links:

- `configureLink(name, time_base, handler)` - Connect to an external component [src/sst/core/baseComponent.cc:425-463]()
- `configureSelfLink(name, time_base, handler)` - Create a loopback link [src/sst/core/baseComponent.cc:481-514]()

Link configuration uses the internal `configureLink_impl()` [src/sst/core/baseComponent.cc:322-423]() which:
1. Retrieves the Link from the LinkMap
2. Checks parent components if port sharing is enabled
3. Sets the event handler or polling mode
4. Attaches profiling tools if configured
5. Configures PortModules if defined

### Clock Registration

Clock registration [src/sst/core/baseComponent.cc:169-199]() registers handlers with Simulation_impl's clock system:

```cpp
TimeConverter* registerClock(const std::string& freq, Clock::HandlerBase* handler, bool regAll)
```

The `regAll` parameter determines if the clock's timebase should be set as the default for all links connected to this component.

### SubComponent Loading

BaseComponent provides three methods for loading subcomponents:

1. **User SubComponents** - Loaded from configuration [src/sst/core/baseComponent.h:705-792]()
2. **Anonymous SubComponents** - Dynamically created during runtime [src/sst/core/baseComponent.h:794-893]()
3. **Module Loading** - Load Module objects [src/sst/core/baseComponent.h:643-653]()

Sources: [src/sst/core/baseComponent.h:64-1334](), [src/sst/core/baseComponent.cc:42-114]()

## Component Class

Component (defined in [src/sst/core/component.h:30-61]()) extends BaseComponent to represent top-level simulation entities. Components are instantiated directly from ConfigComponent objects by the Factory.

### Primary Component Functionality

Components can designate themselves as "primary" components to participate in simulation termination control:

- `registerAsPrimaryComponent()` [src/sst/core/baseComponent.cc:1047-1064]() - Mark this component as primary
- `primaryComponentDoNotEndSim()` [src/sst/core/baseComponent.cc:1067-1084]() - Indicate this component has work to do
- `primaryComponentOKToEndSim()` [src/sst/core/baseComponent.cc:1087-1104]() - Indicate this component is finished

Primary components increment/decrement a reference counter in Simulation_impl's Exit object. The simulation ends when all primary components signal they are OK to end.

### Constructor

The Component constructor [src/sst/core/component.cc:27-32]() simply calls the BaseComponent constructor with the ComponentId_t. The actual component state is initialized by ComponentInfo which is created before the component itself.

Sources: [src/sst/core/component.h:30-61](), [src/sst/core/component.cc:27-32](), [src/sst/core/baseComponent.cc:1047-1104]()

## SubComponent Class

SubComponent (defined in [src/sst/core/subcomponent.h:28-67]()) extends BaseComponent but cannot exist independently. SubComponents must be loaded by a parent Component or another SubComponent.

### SubComponent Types

There are two types of SubComponents:

| Type | Creation | Usage |
|------|----------|-------|
| **User SubComponents** | Defined in ConfigGraph from Python/JSON | Pre-configured functionality known at configuration time |
| **Anonymous SubComponents** | Created via `loadAnonymousSubComponent()` | Dynamically loaded functionality chosen at runtime |

### Share Flags

When loading SubComponents, the parent specifies share flags [src/sst/core/componentInfo.h:51-54]():

| Flag | Value | Purpose |
|------|-------|---------|
| `SHARE_PORTS` | 0x1 | SubComponent can access parent's ports |
| `SHARE_STATS` | 0x2 | SubComponent shares parent's statistics |
| `INSERT_STATS` | 0x4 | SubComponent can add statistics to parent |
| `SHARE_NONE` | 0x0 | No sharing (default) |

These flags are checked by ComponentInfo methods `sharesPorts()`, `sharesStatistics()`, and `canInsertStatistics()` [src/sst/core/componentInfo.h:151-155]().

Sources: [src/sst/core/subcomponent.h:28-67](), [src/sst/core/subcomponent.cc:23-32](), [src/sst/core/componentInfo.h:51-155]()

## ComponentInfo Metadata Management

ComponentInfo (defined in [src/sst/core/componentInfo.h:44-282]()) stores runtime metadata about components and manages the component hierarchy. Each BaseComponent instance has a pointer to its ComponentInfo object stored in the `my_info_` member variable.

**ComponentInfo Data Structure**

```mermaid
classDiagram
    class ComponentInfo {
        -ComponentId_t id_
        -ComponentInfo* parent_info
        -string name
        -string type
        -LinkMap* link_map
        -BaseComponent* component
        -map~ComponentId_t, ComponentInfo~ subComponents
        -Params* params
        -TimeConverter defaultTimeBase
        -uint64_t share_flags
        -string slot_name
        -int slot_num
        +ComponentInfo(ConfigComponent* ccomp, name, parent, link_map)
        +getID() ComponentId_t
        +getName() string
        +getType() string
        +getLinkMap() LinkMap*
        +getSubComponents() map
        +findSubComponent(id) ComponentInfo*
        +sharesPorts() bool
        +sharesStatistics() bool
        +canInsertStatistics() bool
    }
    
    class ComponentInfoMap {
        -unordered_set~ComponentInfo*~ dataByID
        +insert(ComponentInfo*)
        +getByID(ComponentId_t) ComponentInfo*
    }
    
    class Simulation_impl {
        -ComponentInfoMap compInfoMap
        +getComponentInfo(id) ComponentInfo*
    }
    
    ComponentInfo "1" *-- "0..*" ComponentInfo : parent_info
    ComponentInfoMap o-- ComponentInfo
    Simulation_impl --> ComponentInfoMap
```

### ComponentInfo Hierarchy

ComponentInfo objects form a tree structure:
- Each ComponentInfo has a `parent_info` pointer to its parent (nullptr for top-level Components)
- The `subComponents` map holds child ComponentInfo objects indexed by ComponentId_t
- The hierarchy mirrors the Component/SubComponent containment structure

The constructor [src/sst/core/componentInfo.cc:107-155]() builds this hierarchy by:
1. Creating ComponentInfo from ConfigComponent
2. Iterating through ConfigComponent's subComponents
3. Recursively creating child ComponentInfo objects
4. Setting up parent_info pointers

### ComponentId_t Structure

ComponentId_t is a 64-bit identifier with bitfield structure [src/sst/core/sst_types.h]():
- Upper bits: Component ID
- Lower bits: SubComponent ID

Macros for manipulating ComponentId_t:
- `COMPONENT_ID_MASK(id)` - Extract component portion
- `SUBCOMPONENT_ID_MASK(id)` - Extract subcomponent portion  
- `COMPDEFINED_SUBCOMPONENT_ID_CREATE(comp_id, sub_id)` - Create subcomponent ID

### Link and Statistics Management

ComponentInfo manages per-component state:

| Field | Type | Purpose |
|-------|------|---------|
| `link_map` | `LinkMap*` | Maps port names to Link objects |
| `port_modules_` | `map<string, vector<ConfigPortModule>>*` | PortModules attached to links |
| `stat_configs_` | `map<StatisticId_t, ConfigStatistic>*` | Statistic configuration |
| `enabled_stat_names_` | `map<string, StatisticId_t>*` | Explicitly enabled statistics |
| `enabled_all_stats_` | `bool` | Whether all stats are enabled |

Sources: [src/sst/core/componentInfo.h:44-282](), [src/sst/core/componentInfo.cc:107-155](), [src/sst/core/componentInfo.cc:196-293]()

## Component Lifecycle Phases

Components execute through five distinct phases managed by Simulation_impl. Each phase is represented by virtual methods that components can override.

**Component Lifecycle Sequence**

```mermaid
sequenceDiagram
    participant Simulation_impl
    participant ComponentInfo
    participant Component
    participant Link
    participant SubComponent
    
    Note over Simulation_impl,SubComponent: 1. Construction Phase
    Simulation_impl->>ComponentInfo: Create from ConfigComponent
    Simulation_impl->>Component: Factory::Create(id, params)
    Component->>ComponentInfo: Set component pointer
    Component->>SubComponent: loadUserSubComponent()
    
    Note over Simulation_impl,SubComponent: 2. Init Phase (untimed, multi-phase)
    loop Until no init data exchanged
        Simulation_impl->>Component: init(phase)
        Component->>SubComponent: init(phase)
        Component->>Link: sendUntimedData()
        Link->>SubComponent: recvUntimedData()
    end
    
    Note over Simulation_impl,SubComponent: 3. Setup Phase
    Simulation_impl->>ComponentInfo: finalizeLinkConfiguration()
    ComponentInfo->>Link: finalizeConfiguration()
    Simulation_impl->>Component: setup()
    Component->>SubComponent: setup()
    
    Note over Simulation_impl,SubComponent: 4. Run Phase (timed simulation)
    loop Simulation time
        Simulation_impl->>Component: Clock handlers execute
        Simulation_impl->>Component: Event handlers execute
        Component->>Link: send(event)
    end
    
    Note over Simulation_impl,SubComponent: 5. Complete Phase (untimed, multi-phase)
    Simulation_impl->>ComponentInfo: prepareForComplete()
    loop Until no complete data exchanged
        Simulation_impl->>Component: complete(phase)
        Component->>SubComponent: complete(phase)
    end
    
    Note over Simulation_impl,SubComponent: 6. Finish Phase
    Simulation_impl->>Component: finish()
    Component->>SubComponent: finish()
    Simulation_impl->>Component: Destructor
```

### Phase Descriptions

| Phase | Method | Purpose | Communication |
|-------|--------|---------|---------------|
| **Construction** | Constructor | Create component, load subcomponents | Not allowed |
| **Init** | `init(unsigned phase)` | Exchange initialization data, build internal state | `sendUntimedData()` / `recvUntimedData()` |
| **Setup** | `setup()` | Final configuration before simulation | Not allowed |
| **Run** | Clock/Event handlers | Execute simulation logic | `Link::send()` with latency |
| **Complete** | `complete(unsigned phase)` | Post-simulation data collection | `sendUntimedData()` / `recvUntimedData()` |
| **Finish** | `finish()` | Output statistics, cleanup | Not allowed |

Virtual methods are defined in [src/sst/core/baseComponent.h:110-121]() with default empty implementations. Components override only the phases they need.

### Init and Complete Phases

Both init and complete use a multi-phase protocol:
1. Simulation_impl calls the phase method on all components
2. Components exchange untimed data via Links
3. If any component sent data, simulation continues to next phase
4. Process repeats until no component sends data

This ensures all components can fully initialize regardless of dependency ordering.

Sources: [src/sst/core/baseComponent.h:110-121](), [src/sst/core/componentInfo.cc:325-348](), [src/sst/core/link.cc:522-570]()

## Component Instantiation Process

Component creation follows a multi-step process coordinated by Simulation_impl. The process transforms ConfigGraph data into executable Component instances.

**Component Creation Flow**

```mermaid
flowchart TB
    SDL["SDL Model (Python/JSON)"]
    
    subgraph ConfigGraph["Configuration Graph"]
        CC["ConfigComponent<br/>- id: ComponentId_t<br/>- type: string<br/>- params: Params<br/>- subComponents: vector"]
        CL["ConfigLink<br/>- latency<br/>- endpoints"]
    end
    
    subgraph Simulation_impl["Simulation_impl"]
        CIM["compInfoMap:<br/>ComponentInfoMap"]
        Factory["Factory"]
    end
    
    subgraph Runtime["Runtime Objects"]
        CI["ComponentInfo<br/>- component: BaseComponent*<br/>- link_map: LinkMap*<br/>- subComponents: map"]
        Comp["Component/SubComponent<br/>- my_info_: ComponentInfo*<br/>- sim_: Simulation_impl*"]
        LM["LinkMap<br/>- map&lt;string, Link*&gt;"]
        L["Link objects"]
    end
    
    SDL --> CC
    SDL --> CL
    CC --> CIM
    CL --> LM
    CIM --> CI
    CI --> Factory
    Factory --> Comp
    Comp -.uses.-> CI
    CI --> LM
    LM --> L
```

### Creation Steps

The component instantiation process in Simulation_impl (see page 2.1 for Simulation_impl details):

1. **Parse Configuration** - ConfigGraph is built from SDL (Python/JSON)
2. **Create ComponentInfo** - For each ConfigComponent, create a ComponentInfo object [src/sst/core/componentInfo.cc:107-155]()
   - Constructs hierarchy by recursively creating child ComponentInfo for subcomponents
   - Initializes LinkMap from ConfigLink data
   - Stores in ComponentInfoMap indexed by ComponentId_t
3. **Instantiate Components** - Factory creates Component/SubComponent instances
   - Retrieves ComponentInfo by ID
   - Calls component constructor with ComponentId_t and Params
   - Component constructor [src/sst/core/baseComponent.cc:42-62]() stores my_info_ pointer
4. **Wire Links** - Connect Link pairs between components
5. **Finalize** - Call finalizeLinkConfiguration() on all ComponentInfo objects

### Anonymous SubComponent Creation

Components can dynamically create SubComponents at runtime using `loadAnonymousSubComponent()` [src/sst/core/baseComponent.h:794-893]():

```cpp
template <class T>
T* loadAnonymousSubComponent(const std::string& type, const std::string& slot_name,
                              int slot_num, uint64_t share_flags, Params& params)
```

This process:
1. Calls ComponentInfo::addAnonymousSubComponent() [src/sst/core/componentInfo.cc:303-322]()
2. Generates new ComponentId_t by incrementing subIDIndex
3. Creates ComponentInfo with parent_info pointer set
4. Factory instantiates the SubComponent
5. SubComponent's my_info_ points to the new ComponentInfo

Anonymous SubComponents have empty names and are tracked only by slot_name and slot_num.

Sources: [src/sst/core/componentInfo.cc:107-155](), [src/sst/core/componentInfo.cc:303-322](), [src/sst/core/baseComponent.cc:42-62]()

## Component Hierarchy and Parent-Child Relationships

The component system supports nested hierarchies where SubComponents can contain other SubComponents. This hierarchy is managed through ComponentInfo parent/child pointers.

**Component Tree Structure Example**

```mermaid
graph TB
    subgraph Simulation_impl
        CIM["ComponentInfoMap<br/>Top-level registry"]
    end
    
    subgraph "Component: CPU (id=1)"
        CPU_CI["ComponentInfo<br/>id=1<br/>parent_info=nullptr"]
        CPU["CPU Component<br/>my_info_=CPU_CI"]
        
        subgraph "SubComponent: L1Cache (id=1:1)"
            L1_CI["ComponentInfo<br/>id=1:1<br/>parent_info=CPU_CI<br/>slot_name='cache'<br/>slot_num=0"]
            L1["L1Cache SubComponent<br/>my_info_=L1_CI"]
        end
        
        subgraph "SubComponent: ALU (id=1:2)"
            ALU_CI["ComponentInfo<br/>id=1:2<br/>parent_info=CPU_CI<br/>slot_name='alu'<br/>slot_num=0"]
            ALU["ALU SubComponent<br/>my_info_=ALU_CI"]
            
            subgraph "SubComponent: Multiplier (id=1:3)"
                MUL_CI["ComponentInfo<br/>id=1:3<br/>parent_info=ALU_CI<br/>slot_name='mul'<br/>slot_num=0"]
                MUL["Multiplier SubComponent<br/>my_info_=MUL_CI"]
            end
        end
    end
    
    CIM --> CPU_CI
    CPU_CI --> CPU
    CPU_CI --> L1_CI
    CPU_CI --> ALU_CI
    L1_CI --> L1
    ALU_CI --> ALU
    ALU_CI --> MUL_CI
    MUL_CI --> MUL
```

### Navigating the Hierarchy

ComponentInfo provides methods for traversing the hierarchy:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `findSubComponent(ComponentId_t id)` | Find descendant by ID | Recursively searches subComponents map [src/sst/core/componentInfo.cc:350-364]() |
| `findSubComponent(slot, slot_num)` | Find direct child by slot | Searches immediate children only [src/sst/core/componentInfo.cc:366-374]() |
| `getParentComponentName()` | Get top-level component name | Walks parent_info chain to root [src/sst/core/componentInfo.h:204-212]() |

### Resource Sharing via Share Flags

SubComponents can share resources from their parent based on share_flags [src/sst/core/componentInfo.h:51-60]():

**Port Sharing** (`SHARE_PORTS`): When enabled, `configureLink()` calls `getLinkFromParentSharedPort()` [src/sst/core/baseComponent.cc:274-316]() to search parent's LinkMap if port not found locally.

**Statistics Sharing** (`SHARE_STATS`): SubComponent searches parent's enabled statistics [src/sst/core/baseComponent.h:418-431]().

**Statistics Insertion** (`INSERT_STATS`): SubComponent can register new statistics that appear in parent's statistics output [src/sst/core/componentInfo.h:155]().

### Component Destruction

BaseComponent destructor [src/sst/core/baseComponent.cc:64-114]() handles hierarchy cleanup:
1. Recursively deletes all child SubComponents in subComponents map
2. Removes self from parent's subComponents map
3. Deletes clock_handlers_ and port_modules_
4. Sets my_info_->component to nullptr

The ComponentInfo objects are deleted separately when the ComponentInfoMap is cleared by Simulation_impl.

Sources: [src/sst/core/componentInfo.h:151-212](), [src/sst/core/componentInfo.cc:350-374](), [src/sst/core/baseComponent.cc:64-114](), [src/sst/core/baseComponent.cc:274-316]()

## Relationship with Simulation_impl

Components are tightly integrated with Simulation_impl (see page 2.1), which manages their lifecycle and execution. Each BaseComponent stores a pointer to Simulation_impl in the `sim_` member variable [src/sst/core/baseComponent.h:1254]().

**Component-Simulation Interaction Points**

```mermaid
flowchart TB
    subgraph Simulation_impl["Simulation_impl"]
        CIM["compInfoMap<br/>ComponentInfoMap"]
        TV["timeVortex<br/>TimeVortex"]
        TL["timeLord<br/>TimeLord"]
        SE["stat_engine<br/>StatisticProcessingEngine"]
        Exit["exit<br/>Exit"]
    end
    
    subgraph Component["BaseComponent"]
        my_info["my_info_<br/>ComponentInfo*"]
        sim["sim_<br/>Simulation_impl*"]
        handlers["clock_handlers_<br/>Event handlers"]
    end
    
    Component -->|"getComponentInfo(id)"| CIM
    CIM -.->|ComponentInfo*| my_info
    Component -->|"sim_ pointer"| Simulation_impl
    
    Component -->|"registerClock()"| TV
    Component -->|"getTimeConverter()"| TL
    Component -->|"registerStatistic()"| SE
    Component -->|"primaryComponent*Sim()"| Exit
    
    TV -.->|"execute handler"| handlers
```

### Simulation_impl API Used by Components

Components interact with Simulation_impl through these key APIs:

| Method | Purpose | BaseComponent Wrapper |
|--------|---------|----------------------|
| `getComponentInfo(id)` | Retrieve ComponentInfo | Called in constructor [src/sst/core/baseComponent.cc:44]() |
| `registerClock(freq, handler)` | Register clock callback | `registerClock()` [src/sst/core/baseComponent.cc:172]() |
| `getTimeLord()` | Access time conversion | `getTimeConverter()` [src/sst/core/baseComponent.cc:252-261]() |
| `getCurrentSimCycle()` | Get current time | `getCurrentSimCycle()` [src/sst/core/baseComponent.cc:530-533]() |
| `getStatisticsProcessingEngine()` | Access statistics | `getStatEngine()` [src/sst/core/baseComponent.cc:706-710]() |
| `getTimeVortex()` | Get event queue | Used internally by Links |

### Component State Management

The component's lifecycle state is managed by Simulation_impl but tracked partially in the component itself through a state bitfield:

**Component State Bits** (internal to BaseComponent):
- Primary component flag - Set by `registerAsPrimaryComponent()`
- Do not end sim flag - Set by `primaryComponentDoNotEndSim()`

These state bits are checked during serialization [src/sst/core/baseComponent.cc:892-951]() and affect Exit reference counting.

### Component Registration Flow

When a component registers as primary:
1. Component calls `registerAsPrimaryComponent()` [src/sst/core/baseComponent.cc:1048-1064]()
2. State bit is set to mark as primary
3. Component later calls `primaryComponentDoNotEndSim()` [src/sst/core/baseComponent.cc:1067-1084]()
4. Exit::refInc() is called on simulation's Exit object
5. When work completes, `primaryComponentOKToEndSim()` [src/sst/core/baseComponent.cc:1087-1104]()
6. Exit::refDec() is called

When all primary components call refDec(), simulation ends.

Sources: [src/sst/core/baseComponent.h:1254-1256](), [src/sst/core/baseComponent.cc:44](), [src/sst/core/baseComponent.cc:172](), [src/sst/core/baseComponent.cc:1048-1104]()

## Component Configuration in Python

Components are typically configured using Python scripts. Here's a simplified example:

```python
# Create a component
comp = sst.Component("cpu", "example.CPU")

# Set parameters
comp.addParams({
    "frequency": "2GHz",
    "cores": "4"
})

# Add a subcomponent
cache = comp.setSubComponent("cache", "example.Cache", 0)
cache.addParams({
    "size": "64KB",
    "associativity": "8"
})

# Connect components
mem = sst.Component("memory", "example.Memory")
link = sst.Link("cpu_mem_link")
link.connect((comp, "mem_port", "100ps"), (mem, "cpu_port", "100ps"))
```

The Python configuration is translated into a ConfigGraph, which is then used to create the actual components.

Sources: [src/sst/core/cfgoutput/pythonConfigOutput.cc:192-207](). [src/sst/core/cfgoutput/pythonConfigOutput.cc:173-189]().

## Summary

The SST Component System provides a flexible architecture for building simulations:

- BaseComponent provides common functionality for both Components and SubComponents
- Components are the primary entities in a simulation
- SubComponents extend component functionality
- Links enable communication between components
- Factory creates components based on configuration
- ComponentInfo maintains component metadata
- ConfigGraph and ConfigComponent define the simulation structure

This layered approach allows for complex simulations to be built from reusable components while maintaining a clear separation of concerns between different parts of the system.

Sources: [src/sst/core/baseComponent.h:58-119](). [src/sst/core/configGraph.h:262-396](). [src/sst/core/factory.h:47-536]().

---

# Page: Event Management and Link System

# Event Management and Link System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sst/core/action.h](src/sst/core/action.h)
- [src/sst/core/activity.h](src/sst/core/activity.h)
- [src/sst/core/baseComponent.cc](src/sst/core/baseComponent.cc)
- [src/sst/core/baseComponent.h](src/sst/core/baseComponent.h)
- [src/sst/core/clock.h](src/sst/core/clock.h)
- [src/sst/core/componentInfo.cc](src/sst/core/componentInfo.cc)
- [src/sst/core/componentInfo.h](src/sst/core/componentInfo.h)
- [src/sst/core/configGraph.h](src/sst/core/configGraph.h)
- [src/sst/core/event.h](src/sst/core/event.h)
- [src/sst/core/interfaces/simpleNetwork.h](src/sst/core/interfaces/simpleNetwork.h)
- [src/sst/core/interfaces/stdMem.cc](src/sst/core/interfaces/stdMem.cc)
- [src/sst/core/interfaces/stdMem.h](src/sst/core/interfaces/stdMem.h)
- [src/sst/core/link.cc](src/sst/core/link.cc)
- [src/sst/core/link.h](src/sst/core/link.h)
- [src/sst/core/oneshot.h](src/sst/core/oneshot.h)
- [src/sst/core/ssthandler.h](src/sst/core/ssthandler.h)
- [src/sst/core/stringize.h](src/sst/core/stringize.h)
- [src/sst/core/testElements/coreTest_Module.cc](src/sst/core/testElements/coreTest_Module.cc)

</details>



This document explains how events are created, managed, and passed between components through the link system in SST Core. This is one of the most fundamental subsystems in SST as it enables inter-component communication within simulations.

For information about time management, which is closely related to event scheduling, see [Time Management](#2.4).

## Overview

In SST, components communicate with each other by sending events through links. The event management and link system ensures that these events are:

- Created correctly by source components
- Scheduled for delivery according to proper timing constraints
- Delivered to the appropriate destination components 
- Properly synchronized in parallel simulations

The system provides a flexible way for components to interact while maintaining the discrete event simulation paradigm.

```mermaid
graph TD
    subgraph "Event Management & Link System"
        Event["Event Classes"]
        Link["Link System"]
        EventMgmt["Event Processing"]
        Sync["Synchronization"]
    end

    Component1["Source Component"] -->|"creates"| Event
    Component1 -->|"sends via"| Link
    Link -->|"schedules"| EventMgmt
    EventMgmt -->|"delivers to"| Component2["Destination Component"]
    Sync -->|"coordinates"| Link
    Sync -->|"coordinates"| EventMgmt
```

Sources: [src/sst/core/event.h:34-217](), [src/sst/core/link.h:54-227]()

## Event Classes

Events in SST are represented by the `Event` class and its derivatives. All event types in SST derive from a common class hierarchy:

```mermaid
classDiagram
    Activity <|-- Event
    Event <|-- EmptyEvent
    Event <|-- StandardMem::Request
    Event <|-- SimpleNetwork::Request
    
    class Activity {
        +SimTime_t delivery_time
        +int priority_order
        +uint64_t queue_order
        +execute()
    }
    
    class Event {
        +uintptr_t delivery_info
        +clone()
        +execute()
        +setDeliveryInfo(LinkId_t, uintptr_t)
    }
    
    class EmptyEvent {
        "Empty event (does nothing)"
    }
    
    class "StandardMem::Request" {
        +makeResponse()
        +needsResponse()
        +convert()
        +handle()
    }
    
    class "SimpleNetwork::Request" {
        +nid_t dest
        +nid_t src
        +size_t size_in_bits
        +takePayload()
    }
```

Key points about the event classes:

- **Activity**: Base class for all schedulable activities in the simulation
- **Event**: Base class for all communications between components
- **Interface-specific Event Types**: Specific interfaces like StandardMem and SimpleNetwork define their own event types
- **Custom Component Events**: Components typically define their own event types for specialized communication

The Event class encapsulates all the metadata needed for correct event delivery and handling, including timing information and delivery details.

Sources: [src/sst/core/activity.h:45-253](), [src/sst/core/event.h:34-217](), [src/sst/core/interfaces/stdMem.h:137-566](), [src/sst/core/interfaces/simpleNetwork.h:52-169]()

## Link System

Links provide the logical connection between components. A Link object manages the sending and receiving of events between components:

```mermaid
classDiagram
    Link "1" --> "1" Link : pair_link
    Link --> ActivityQueue : send_queue
    Link --> Event::HandlerBase : delivery_functor
    
    class Link {
        +enum Type_t {POLL, HANDLER, SYNC, UNINITIALIZED}
        +send(Event* event)
        +send(SimTime_t delay, Event* event)
        +recv()
        +setFunctor(Event::HandlerBase* functor)
        +addSendLatency(SimTime_t cycles, TimeConverter timebase)
        +addRecvLatency(SimTime_t cycles, TimeConverter timebase)
    }
    
    class ActivityQueue {
        +insert(Activity* activity)
        +pop()
    }
    
    class "Event::HandlerBase" {
        +operator()(Event*)
    }
```

### Link Types

SST supports different types of links based on how events are handled:

```mermaid
graph TD
    Link["Link Types"] --> POLL["POLL Links: Components poll for events"]
    Link --> HANDLER["HANDLER Links: Events trigger callback functions"]
    Link --> SYNC["SYNC Links: Events need synchronization across ranks/threads"]
    Link --> UNINIT["UNINITIALIZED: Links not yet configured"]
```

- **POLL Links**: Used when components actively poll for new events
- **HANDLER Links**: Events trigger callback functions in the receiving component
- **SYNC Links**: Used for events that cross thread or rank boundaries and require synchronization
- **UNINITIALIZED**: State of links before they're properly configured

### Link Configuration

Links can be customized to model different communication behaviors:

| Configuration Method | Description |
|----------------------|-------------|
| `addSendLatency()` | Adds additional latency to events being sent out of the link |
| `addRecvLatency()` | Adds additional latency to events being received on the link |
| `setFunctor()` | Sets a callback function to be called when an event is delivered |

Sources: [src/sst/core/link.h:54-573](), [src/sst/core/link.cc:36-588]()

## Event Flow and Processing

Events flow through the system following this path:

```mermaid
sequenceDiagram
    participant SrcComp as "Source Component"
    participant SrcLink as "Source Link"
    participant TimeVortex as "TimeVortex"
    participant DstLink as "Destination Link"
    participant DstComp as "Destination Component"
    
    SrcComp->>SrcLink: send(Event*)
    SrcLink->>SrcLink: add latency
    SrcLink->>TimeVortex: insert(Event*)
    Note over TimeVortex: Event waits until delivery time
    TimeVortex-->>Event: execute()
    Event->>DstLink: deliver
    DstLink->>DstComp: call handler(Event*)
```

This process involves these key steps:

1. **Event Creation**: The source component creates an event
2. **Event Sending**: The event is sent through a link with optional delay
3. **Latency Addition**: The link adds configured latency to the event
4. **Scheduling**: The event is inserted into the TimeVortex (simulation's event queue)
5. **Delivery**: When simulation time reaches the event's delivery time, it's delivered
6. **Handling**: The event is processed by the destination component

### Example Event Transmission

When a component sends an event, it might look like this:

```
// Create an event
MyEvent* event = new MyEvent(data);

// Send it with a 5 ns delay
link->send(5, timeConverter, event);
```

At the receiving end, the component either:
- Polls for incoming events using `link->recv()`
- Or has registered a handler function that's called automatically

Sources: [src/sst/core/link.h:54-573](), [src/sst/core/link.cc:36-588](), [src/sst/core/simulation.cc:884-935]()

## Synchronization in Parallel Simulations

For parallel simulations, events that cross thread or rank boundaries require synchronization:

```mermaid
flowchart TD
    SendEvent["Source Component\nsends event"] --> CheckDest{"Destination\nin same thread?"}
    CheckDest -->|"Yes"| LocalDelivery["Deliver directly\nto destination"]
    CheckDest -->|"No"| CheckRank{"Destination\nin same rank?"}
    CheckRank -->|"Yes"| ThreadSync["Send through\nThreadSync"]
    CheckRank -->|"No"| RankSync["Send through\nRankSync"]
    ThreadSync --> ThreadSyncQueue["ThreadSyncQueue"]
    RankSync --> SyncQueue["SyncQueue"]
    ThreadSyncQueue --> Destination["Destination Component"]
    SyncQueue --> Destination
```

The synchronization system involves these key components:

```mermaid
classDiagram
    SyncManager --> RankSync
    SyncManager --> ThreadSync
    RankSync --> SyncQueue
    ThreadSync --> ThreadSyncQueue
    
    class SyncManager {
        +registerLink(RankInfo to_rank, RankInfo from_rank, std::string name, Link* link)
        +exchangeLinkUntimedData(int thread, std::atomic<int>& msg_count)
        +execute(int thread)
    }
    
    class RankSync {
        +registerLink(RankInfo to_rank, RankInfo from_rank, std::string name, Link* link)
        +execute(int thread)
        +exchangeLinkUntimedData(int thread, std::atomic<int>& msg_count)
    }
    
    class ThreadSync {
        +registerLink(RankInfo to_rank, RankInfo from_rank, std::string name, Link* link)
        +execute(int thread)
        +exchangeLinkUntimedData(int thread, std::atomic<int>& msg_count)
    }
```

### Synchronization Process

1. **Link Registration**: Links that cross thread or rank boundaries are registered with the SyncManager
2. **Synchronization Queues**: Events are placed in specialized queues for synchronization
3. **Periodic Synchronization**: The SyncManager periodically exchanges events between threads and ranks
4. **Proper Delivery**: Events are delivered to the destination according to proper simulation time order

The synchronization system ensures that the parallel simulation produces the same results as a sequential simulation would.

Sources: [src/sst/core/sync/syncManager.h:12-70](), [src/sst/core/sync/syncManager.cc:32-188](), [src/sst/core/simulation.cc:453-636]()

## Advanced Features

### Handler Callbacks

Links support different ways of handling event delivery:

```mermaid
classDiagram
    class "Event::HandlerBase" {
        +operator()(Event*)
    }
    
    class "Component::EventHandler" {
        "Handles events for components"
    }
    
    "Event::HandlerBase" <|-- "Component::EventHandler"
```

Components can register callback functions with links that are automatically called when events arrive:

```
// Register a handler function
link->setFunctor(new Event::Handler<MyComponent>(this, &MyComponent::handleEvent));
```

### Event Attachment Points

Links provide attachment points for tools to inspect, modify, or drop events:

```mermaid
graph TD
    Link --> AttachPoint["Link::AttachPoint"]
    AttachPoint --> ProfileTool["Profile Tool"]
    AttachPoint --> DebugTool["Debug Tool"]
    AttachPoint --> TraceCollector["Trace Collector"]
```

These attachment points enable advanced functionality like:
- Event tracing and profiling
- Debugging event communication
- Monitoring communication patterns

Sources: [src/sst/core/link.h:72-120](), [src/sst/core/event.h:37-70](), [src/sst/core/ssthandler.h:116-151]()

## Common Interfaces Using Events

Several standard interfaces in SST Core utilize the event system:

| Interface | Purpose | Key Event Types |
|-----------|---------|----------------|
| StandardMem | Memory system communications | Request, ReadResp, WriteResp |
| SimpleNetwork | Network communications | Request |
| TestEvent | Simple events for testing | TestEvent |

These interfaces provide standardized communication patterns between components, ensuring interoperability across different simulation models.

Sources: [src/sst/core/interfaces/stdMem.h:72-566](), [src/sst/core/interfaces/simpleNetwork.h:38-360]()

## Summary

The Event Management and Link System is the foundation of component-to-component communication in SST. It provides:

1. A flexible mechanism for inter-component communication
2. Support for different communication patterns (polling, callback-based)
3. Timing control through configurable latencies
4. Proper synchronization for parallel simulations
5. Extension points for monitoring and debugging communications

Understanding this system is essential for developing SST components that correctly interact with other parts of a simulation.

Sources: [src/sst/core/simulation.cc:454-636](), [src/sst/core/event.h:34-217](), [src/sst/core/link.h:54-573]()

---

# Page: Time Management

# Time Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sst/core/config.cc](src/sst/core/config.cc)
- [src/sst/core/config.h](src/sst/core/config.h)
- [src/sst/core/configBase.cc](src/sst/core/configBase.cc)
- [src/sst/core/configBase.h](src/sst/core/configBase.h)
- [src/sst/core/configShared.cc](src/sst/core/configShared.cc)
- [src/sst/core/configShared.h](src/sst/core/configShared.h)
- [src/sst/core/main.cc](src/sst/core/main.cc)
- [src/sst/core/serialization/impl/get_array_size.h](src/sst/core/serialization/impl/get_array_size.h)
- [src/sst/core/serialization/impl/mapper.h](src/sst/core/serialization/impl/mapper.h)
- [src/sst/core/serialization/impl/serialize_optional.h](src/sst/core/serialization/impl/serialize_optional.h)
- [src/sst/core/serialization/impl/serialize_string.h](src/sst/core/serialization/impl/serialize_string.h)
- [src/sst/core/serialization/impl/serialize_variant.h](src/sst/core/serialization/impl/serialize_variant.h)
- [src/sst/core/serialization/objectMap.cc](src/sst/core/serialization/objectMap.cc)
- [src/sst/core/serialization/objectMap.h](src/sst/core/serialization/objectMap.h)
- [src/sst/core/serialization/objectMapDeferred.h](src/sst/core/serialization/objectMapDeferred.h)
- [src/sst/core/simulation.cc](src/sst/core/simulation.cc)
- [src/sst/core/simulation_impl.h](src/sst/core/simulation_impl.h)
- [src/sst/core/timeLord.cc](src/sst/core/timeLord.cc)
- [src/sst/core/unitAlgebra.cc](src/sst/core/unitAlgebra.cc)
- [src/sst/core/unitAlgebra.h](src/sst/core/unitAlgebra.h)
- [tests/refFiles/test_UnitAlgebra.out](tests/refFiles/test_UnitAlgebra.out)
- [tests/test_UnitAlgebra.py](tests/test_UnitAlgebra.py)

</details>



This document describes the time management system in SST Core, focusing on the `TimeLord`, `TimeConverter`, and `UnitAlgebra` classes. These classes provide the foundation for representing time values with units, converting between different time scales, and managing the simulation timebase. For information about event scheduling that uses this time system, see [Event Management and Link System](#2.3). For synchronization between parallel simulation partitions, see [Simulation Engine and Lifecycle](#2.1).

## 1. Overview of Time Representation

SST represents simulation time using a 64-bit unsigned integer (`SimTime_t`) that counts discrete time steps called "cycles" or "ticks". The granularity of these ticks is determined by a configurable core timebase (default: 1 picosecond). Components specify time values using human-readable units (e.g., "10ns", "2.5GHz") which are converted to simulation cycles.

### 1.1 Core Time Management Classes

Diagram: Time Management Class Relationships
```mermaid
classDiagram
    class TimeLord {
        -UnitAlgebra timeBase
        -TimeConverterMap_t tcMap
        -std::map parseCache
        -bool initialized
        +init(timeBaseString)
        +getTimeConverter(string)
        +getTimeConverter(SimTime_t)
        +getTimeConverter(UnitAlgebra)
        +getSimCycles(string)
        +getTimeBase()
    }

    class TimeConverter {
        -SimTime_t factor
        +getFactor()
        +getPeriod()
    }

    class UnitAlgebra {
        -sst_big_num value
        -Units unit
        +UnitAlgebra(string)
        +toString(precision)
        +toStringBestSI(precision)
        +hasUnits(string)
        +getRoundedValue()
        +getDoubleValue()
        +operator+=(UnitAlgebra)
        +operator*=(UnitAlgebra)
    }

    class Units {
        -vector~unit_id_t~ numerator
        -vector~unit_id_t~ denominator
        +registerBaseUnit(string)
        +registerCompoundUnit(string)
        +toString()
    }

    class Simulation_impl {
        +getCurrentSimCycle()
        +getElapsedSimTime()
        +getEndSimTime()
    }

    TimeLord "1" --> "*" TimeConverter : manages
    TimeLord --> UnitAlgebra : uses
    UnitAlgebra --> Units : contains
    TimeConverter ..> UnitAlgebra : getPeriod()
    Simulation_impl ..> TimeLord : getTimeLord()
```

**Key Classes:**

- **`TimeLord`**: Singleton that manages the simulation timebase and creates/caches `TimeConverter` instances. Located at [src/sst/core/timeLord.h]() and [src/sst/core/timeLord.cc]().

- **`TimeConverter`**: Immutable object representing a specific time period as a multiple of the core timebase. Contains a `factor` (SimTime_t) indicating how many core time units the period represents. Located at [src/sst/core/timeConverter.h]().

- **`UnitAlgebra`**: Represents a numeric value with associated physical units (e.g., time, frequency, bytes). Supports arithmetic operations while maintaining unit correctness. Located at [src/sst/core/unitAlgebra.h]() and [src/sst/core/unitAlgebra.cc]().

- **`Units`**: Helper class that manages unit registration and conversion. Tracks numerator and denominator units separately to handle compound units. Located within [src/sst/core/unitAlgebra.h:41-98]().

Sources: [src/sst/core/timeLord.cc:33-116](), [src/sst/core/timeConverter.h:27-117](), [src/sst/core/unitAlgebra.h:106-308](), [src/sst/core/unitAlgebra.cc:57-98]()

### 1.2 Supported Units and SI Prefixes

SST supports standard time units with SI prefixes for representing time values:

**Base Time Units:**
- `s` - seconds
- `Hz` - Hertz (frequency, inverse of seconds)

**SI Prefixes:**

| Prefix | Multiplier | Example | Simulation Cycles (1ps timebase) |
|--------|-----------|---------|-----------------------------------|
| `a`    | 10^-18    | 1as     | Not representable |
| `f`    | 10^-15    | 1fs     | Not representable |
| `p`    | 10^-12    | 1ps     | 1 |
| `n`    | 10^-9     | 1ns     | 1,000 |
| `u`    | 10^-6     | 1us     | 1,000,000 |
| `m`    | 10^-3     | 1ms     | 1,000,000,000 |
| `k`, `K` | 10^3    | 1kHz    | 1,000,000,000 cycles/second |
| `M`    | 10^6      | 1MHz    | 1,000 cycles/second |
| `G`    | 10^9      | 1GHz    | 1 cycle/second |

**Binary Prefixes** (for byte-related units):
- `Ki`, `Mi`, `Gi`, `Ti`, `Pi`, `Ei` - Powers of 1024

**Compound Units:**

SST also registers compound units for convenience:
- `Hz`, `hz` = "1/s"  
- `Bps` = "B/s" (bytes per second)
- `bps` = "b/s" (bits per second)

These are registered in [src/sst/core/main.cc:130-144]() via `initialize_unitalgebra()`.

Sources: [src/sst/core/unitAlgebra.cc:44-56](), [src/sst/core/unitAlgebra.cc:166-184](), [src/sst/core/main.cc:130-144]()

## 2. The Core Timebase

The core timebase defines the atomic unit of simulation time. All time values are represented internally as integer multiples of this timebase.

### 2.1 Timebase Configuration

The timebase is configured via the `--timebase` command-line option (default: "1ps"). It must be specified with time units:

```
sst --timebase=1ps myconfig.py     # Default
sst --timebase=1ns myconfig.py     # Coarser granularity
sst --timebase=100fs myconfig.py   # Finer granularity
```

**Tradeoffs in Timebase Selection:**

| Timebase | Max Simulation Time | Min Representable Period | Best For |
|----------|--------------------|-----------------------------|----------|
| 1fs      | ~213 days          | 1fs                         | Very high-frequency circuits |
| 1ps      | ~213 days          | 1ps                         | Default, good for most systems |
| 1ns      | ~584 years         | 1ns                         | Long-running simulations |
| 1us      | ~584,000 years     | 1us                         | Very coarse-grained models |

The timebase is stored in the `Config` class and accessed via `config.timeBase()`. See [src/sst/core/config.h:312-318]().

Diagram: Timebase Initialization Flow
```mermaid
sequenceDiagram
    participant main
    participant Config
    participant TimeLord
    participant Simulation_impl
    
    main->>Config: parseCmdLine(argc, argv)
    Config->>Config: parse --timebase option
    
    main->>TimeLord: init(config.timeBase())
    TimeLord->>TimeLord: timeBase = UnitAlgebra(timeBaseString)
    TimeLord->>TimeLord: initialized = true
    
    Note over TimeLord: Create common TimeConverters
    TimeLord->>TimeLord: nano = getTimeConverter("1ns")
    TimeLord->>TimeLord: micro = getTimeConverter("1us")
    TimeLord->>TimeLord: milli = getTimeConverter("1ms")
    
    main->>Simulation_impl: createSimulation(...)
    Simulation_impl->>Simulation_impl: currentSimCycle = 0
```

Sources: [src/sst/core/config.h:312-318](), [src/sst/core/timeLord.cc:119-151](), [src/sst/core/main.cc:856-859]()

### 2.2 SimTime_t: The Core Time Type

Simulation time is represented by `SimTime_t`, a 64-bit unsigned integer typedef:

```cpp
typedef uint64_t SimTime_t;
```

This represents the number of core timebase units that have elapsed. For example, with a 1ps timebase:
- `SimTime_t` value of 1 = 1 picosecond
- `SimTime_t` value of 1000 = 1 nanosecond
- `SimTime_t` value of 1000000 = 1 microsecond

The maximum representable time is `0xFFFFFFFFFFFFFFFF` core time units, approximately 584 years with a 1ps timebase.

**Current Simulation Time:**

The `Simulation_impl` class tracks the current simulation time:
- `currentSimCycle` (SimTime_t) - current simulation time in core time units
- `endSimCycle` (SimTime_t) - time when simulation will end
- `getCurrentSimCycle()` - returns current cycle
- `getElapsedSimTime()` - returns current time as UnitAlgebra
- `getEndSimTime()` - returns end time as UnitAlgebra

Sources: [src/sst/core/sst_types.h:33-35](), [src/sst/core/simulation_impl.h:133-145](), [src/sst/core/simulation.cc:154-182]()

## 3. TimeLord: The Time Authority

The `TimeLord` class is the central authority for time management in SST. It maintains the simulation timebase and creates/manages `TimeConverter` objects.

### 3.1 TimeLord Responsibilities

Diagram: TimeLord Architecture
```mermaid
graph TD
    TimeLord["TimeLord (Singleton)"]
    
    TimeLord --> timeBase["timeBase: UnitAlgebra<br/>(e.g., '1ps')"]
    TimeLord --> tcMap["tcMap: map&lt;SimTime_t, TimeConverter*&gt;<br/>(Cached TimeConverters)"]
    TimeLord --> parseCache["parseCache: map&lt;string, TimeConverter*&gt;<br/>(String to TimeConverter cache)"]
    
    TimeLord --> nano["nano: TimeConverter*<br/>(1ns converter)"]
    TimeLord --> micro["micro: TimeConverter*<br/>(1us converter)"]
    TimeLord --> milli["milli: TimeConverter*<br/>(1ms converter)"]
    
    subgraph "Public Interface"
        getTC1["getTimeConverter(string)"]
        getTC2["getTimeConverter(SimTime_t)"]
        getTC3["getTimeConverter(UnitAlgebra)"]
        getSC["getSimCycles(string)"]
        getTB["getTimeBase()"]
    end
    
    TimeLord -.implements.-> getTC1
    TimeLord -.implements.-> getTC2
    TimeLord -.implements.-> getTC3
    TimeLord -.implements.-> getSC
    TimeLord -.implements.-> getTB
```

**Key Data Members:**
- `timeBase` (UnitAlgebra) - the core timebase (e.g., "1ps")
- `tcMap` - maps SimTime_t factors to cached TimeConverter objects
- `parseCache` - maps time strings to cached TimeConverter objects for fast lookup
- `nano`, `micro`, `milli` - pre-created converters for common time units

**Key Methods:**
- `init(timeBaseString)` - initializes the TimeLord with the specified timebase
- `getTimeConverter(...)` - creates or retrieves a TimeConverter (3 overloads)
- `getSimCycles(string, where)` - converts a time string to SimTime_t cycles
- `getTimeBase()` - returns the core timebase as a UnitAlgebra

Sources: [src/sst/core/timeLord.h:31-110](), [src/sst/core/timeLord.cc:33-164]()

### 3.2 TimeConverter Creation

The `TimeLord::getTimeConverter()` method has three overloads for different input types:

**1. From String:**
```cpp
TimeConverter* getTimeConverter(const std::string& ts)
```
Parses a string like "10ns" or "2.5GHz" and returns a `TimeConverter`. Results are cached in `parseCache` for efficiency.

**2. From SimTime_t:**
```cpp
TimeConverter* getTimeConverter(SimTime_t simCycles)
```
Creates a `TimeConverter` for a specific cycle count. Results are cached in `tcMap`.

**3. From UnitAlgebra:**
```cpp
TimeConverter* getTimeConverter(const UnitAlgebra& ts)
```
Converts a UnitAlgebra time value to a TimeConverter. This is the core conversion method used by the string overload.

Diagram: TimeConverter Creation and Caching
```mermaid
flowchart TD
    A["Component calls<br/>getTimeConverter('10ns')"] --> B["Check parseCache"]
    B -->|"Hit"| C["Return cached TimeConverter"]
    B -->|"Miss"| D["Create UnitAlgebra('10ns')"]
    D --> E["Call getTimeConverter(UnitAlgebra)"]
    E --> F["Convert to SimTime_t factor"]
    F --> G["Check tcMap"]
    G -->|"Hit"| H["Return cached TimeConverter"]
    G -->|"Miss"| I["new TimeConverter(factor)"]
    I --> J["Store in tcMap"]
    J --> K["Store in parseCache"]
    K --> L["Return new TimeConverter"]
```

**Conversion Algorithm:**

When converting a `UnitAlgebra` to a `TimeConverter`, the TimeLord:

1. Checks if the unit is in seconds ("s") or Hertz ("Hz")
2. For seconds: `factor = (period / timeBase).getRoundedValue()`
3. For Hertz: `factor = (timeBase.invert() / period).getRoundedValue()`
4. Validates that the factor is within valid range (0 < factor ≤ MAX_SIMTIME_T)
5. Creates or retrieves a `TimeConverter` with that factor

Sources: [src/sst/core/timeLord.cc:33-116](), [src/sst/core/timeLord.h:56-91]()

### 3.3 Example: Time Conversion

**Example 1: Period to Cycles (1ps timebase)**
```
Input:  "10ns"
Parse:  UnitAlgebra(value=10, unit=ns)
        = UnitAlgebra(value=10e-9, unit=s)
Math:   10e-9 s / 1e-12 s = 10000
Result: TimeConverter(factor=10000)
```

**Example 2: Frequency to Cycles (1ps timebase)**
```
Input:  "1GHz"  
Parse:  UnitAlgebra(value=1e9, unit=Hz)
        = UnitAlgebra(value=1e9, unit=1/s)
Math:   (1/1e-12) / 1e9 = 1e12 / 1e9 = 1000
Result: TimeConverter(factor=1000)
```

**Example 3: Invalid Period**
```
Input:  "0.1ps" (with 1ps timebase)
Parse:  UnitAlgebra(value=0.1e-12, unit=s)
Math:   0.1e-12 s / 1e-12 s = 0.1
Error:  Factor < 1 (too small for timebase)
Throws: std::underflow_error
```

Sources: [src/sst/core/timeLord.cc:60-116]()

## 4. TimeConverter: Time Period Representation

A `TimeConverter` represents a specific time period as a multiple of the core timebase. It is an immutable object used throughout SST for time calculations.

### 4.1 TimeConverter Structure

The `TimeConverter` class is simple but crucial:

```cpp
class TimeConverter {
    SimTime_t factor;  // Number of core time units
    
public:
    SimTime_t getFactor() const;
    UnitAlgebra getPeriod() const;
};
```

**Key Members:**
- `factor` - the number of core timebase units in this time period

**Key Methods:**
- `getFactor()` - returns the factor (number of cycles)
- `getPeriod()` - returns the period as a UnitAlgebra (e.g., "10ns")

Sources: [src/sst/core/timeConverter.h:27-117]()

### 4.2 Using TimeConverters

Components typically use TimeConverters when:
- Registering clocks with specific frequencies
- Sending events with time delays through links
- Converting between simulation cycles and real-world time

**Clock Registration Example:**
```cpp
// Component registers a 1GHz clock
TimeConverter* tc = registerClock("1GHz", 
    new Clock::Handler<MyComponent>(this, &MyComponent::clockTick));
```

The `registerClock()` method internally:
1. Calls `TimeLord::getTimeConverter("1GHz")`
2. Gets a TimeConverter with factor=1000 (for 1ps timebase)
3. Creates a Clock that fires every 1000 cycles

**Link Send Example:**
```cpp
// Send event with 10ns delay
TimeConverter* tc = getTimeConverter("10ns");  // factor = 10000
link->send(tc, event);  
// Schedules event at currentSimCycle + 10000
```

Sources: [src/sst/core/simulation_impl.h:347-356](), [src/sst/core/link.h:186-217]()

### 4.3 Pre-created Common Converters

The `TimeLord` pre-creates converters for common time units during initialization:

```cpp
nano  = getTimeConverter("1ns");   // nullptr if timebase too coarse
micro = getTimeConverter("1us");   // nullptr if timebase too coarse  
milli = getTimeConverter("1ms");   // nullptr if timebase too coarse
```

These are accessible via public methods:
- `TimeLord::getNano()`
- `TimeLord::getMicro()`
- `TimeLord::getMilli()`

If the timebase is too coarse to represent these periods, the pointers are set to `nullptr`.

Sources: [src/sst/core/timeLord.cc:125-150](), [src/sst/core/timeLord.h:92-110]()

## 5. UnitAlgebra: Physical Quantities with Units

`UnitAlgebra` represents numeric values with associated physical units, enabling type-safe arithmetic while maintaining unit correctness.

### 5.1 UnitAlgebra Structure

Diagram: UnitAlgebra Components
```mermaid
classDiagram
    class UnitAlgebra {
        -sst_big_num value
        -Units unit
        +UnitAlgebra(string)
        +operator+=(UnitAlgebra)
        +operator-=(UnitAlgebra)
        +operator*=(UnitAlgebra)
        +operator/=(UnitAlgebra)
        +hasUnits(string)
        +getRoundedValue()
        +getDoubleValue()
        +isValueZero()
        +toString(precision)
        +toStringBestSI(precision)
        +invert()
    }

    class Units {
        -vector~unit_id_t~ numerator
        -vector~unit_id_t~ denominator
        +operator*=(Units)
        +operator/=(Units)
        +invert()
        +toString()
    }

    class sst_big_num {
        <<typedef decimal_fixedpoint>>
        +operator+=(sst_big_num)
        +operator*=(sst_big_num)
        +toString(precision)
    }

    UnitAlgebra --> Units
    UnitAlgebra --> sst_big_num
```

**Key Data Members:**
- `value` (sst_big_num) - numeric value with high precision
- `unit` (Units) - the associated units

`sst_big_num` is a typedef for `decimal_fixedpoint<3,3>`, providing high-precision decimal arithmetic. See [src/sst/core/unitAlgebra.h:34]().

Sources: [src/sst/core/unitAlgebra.h:106-308](), [src/sst/core/decimal_fixedpoint.h]()

### 5.2 Arithmetic Operations

UnitAlgebra supports arithmetic operations with automatic unit handling:

**Addition/Subtraction:** Units must match
```cpp
UnitAlgebra a("10ns");
UnitAlgebra b("5ns");
UnitAlgebra c = a + b;  // c = "15ns"

UnitAlgebra d("10ns");
UnitAlgebra e("5us");
// d + e throws NonMatchingUnits exception
```

**Multiplication/Division:** Units are combined
```cpp
UnitAlgebra a("10ns");
UnitAlgebra b("2");
UnitAlgebra c = a * b;  // c = "20ns"

UnitAlgebra d("100ns");
UnitAlgebra e("10ns");
UnitAlgebra f = d / e;  // f = "10" (unitless)
```

**Comparison:** Only valid for matching units
```cpp
UnitAlgebra a("10ns");
UnitAlgebra b("5ns");
bool result = (a > b);  // true

UnitAlgebra c("10ns");
UnitAlgebra d("1us");
// c > d throws NonMatchingUnits exception
```

Sources: [src/sst/core/unitAlgebra.h:160-215](), [src/sst/core/unitAlgebra.cc:306-402]()

### 5.3 Unit Validation and Conversion

**Checking for Specific Units:**
```cpp
UnitAlgebra time("10ns");
if (time.hasUnits("s")) {
    // time has time units (seconds)
}
```

**Getting Values:**
```cpp
UnitAlgebra time("10.5ns");
int64_t rounded = time.getRoundedValue();  // 10 or 11
double exact = time.getDoubleValue();      // 10.5
```

**String Conversion:**
```cpp
UnitAlgebra time("10000ps");
time.toString();        // "10000ps"
time.toStringBestSI();  // "10ns" (automatically picks best SI prefix)
```

Sources: [src/sst/core/unitAlgebra.h:220-227](), [src/sst/core/unitAlgebra.cc:438-523]()

### 5.4 Exception Handling

UnitAlgebra throws specific exceptions for error conditions:

- `UnitAlgebra::InvalidUnitType` - unknown unit type
- `UnitAlgebra::InvalidNumberString` - malformed number
- `UnitAlgebra::NonMatchingUnits` - incompatible units for operation

All inherit from `UnitAlgebra::UnitAlgebraException`, which inherits from `std::logic_error`.

Sources: [src/sst/core/unitAlgebra.h:259-307](), [src/sst/core/unitAlgebra.cc:525-561]()

## 6. Time Queries in Components

Components can query simulation time through the `Simulation` interface:

### 6.1 Time Query Methods

**Getting Current Simulation Time:**

```cpp
// Get current time as cycles
SimTime_t cycles = getCurrentSimCycle();

// Get current time as UnitAlgebra  
UnitAlgebra time = getElapsedSimTime();
// Returns: timeBase * getCurrentSimCycle()
```

**Getting End Simulation Time:**

```cpp
// Get end time as cycles
SimTime_t endCycles = getEndSimCycle();

// Get end time as UnitAlgebra
UnitAlgebra endTime = getEndSimTime();
```

The end simulation time is set via the `--stop-at` command-line option:
```
sst --stop-at=1ms myconfig.py
```

This is parsed into `SimTime_t` cycles by `TimeLord::getSimCycles()`.

Sources: [src/sst/core/simulation_impl.h:133-145](), [src/sst/core/simulation.cc:154-182](), [src/sst/core/config.h:196-199]()

### 6.2 Getting TimeConverters in Components

Components obtain TimeConverters through the `getTimeConverter()` methods:

```cpp
// From Component base class
TimeConverter* tc1 = getTimeConverter("10ns");
TimeConverter* tc2 = getTimeConverter(UnitAlgebra("1GHz"));

// Alternatively, through Simulation singleton
TimeConverter* tc3 = Simulation::getSimulation()->getTimeLord()->getTimeConverter("10ns");
```

These methods ultimately call through to `TimeLord::getTimeConverter()`.

Sources: [src/sst/core/baseComponent.h](), [src/sst/core/simulation_impl.h:186-187]()

## 7. Integration with Configuration

Time-related configuration options are handled through the `Config` class:

### 7.1 Time Configuration Options

**Timebase:**
- Option: `--timebase=<TIME>`
- Default: "1ps"
- Stored in: `Config::timeBase_`
- Extended help: `Config::ext_help_timebase()`

**Stop Time:**
- Option: `--stop-at=<TIME>`
- Default: "0ns" (run forever)
- Stored in: `Config::stop_at_`
- Converted to cycles via `TimeLord::getSimCycles()`

**Heartbeat Period:**
- Option: `--heartbeat-sim-period=<TIME>`
- Periodic simulation progress messages
- Must have time units (s or Hz)

Sources: [src/sst/core/config.h:312-318](), [src/sst/core/config.cc:82-99](), [src/sst/core/config.h:196-221]()

## 8. Serialization and Checkpointing

Time-related objects support serialization for checkpointing:

### 8.1 TimeConverter Serialization

`TimeConverter` objects are serialized by storing only their `factor`:

```cpp
void serialize_impl<TimeConverter>::operator()(
    TimeConverter& s, serializer& ser, ser_opt_t options)
{
    switch (ser.mode()) {
    case PACK:
    case UNPACK:
        SST_SER(s.factor);
        break;
    case MAP:
        // Create read-only ObjectMap for introspection
        ObjectMap* obj_map = new ObjectMapFundamental<TimeConverter>(&s);
        ser.mapper().map_object(ser.getMapName(), obj_map);
        break;
    }
}
```

On restoration, the `TimeLord` re-creates the appropriate `TimeConverter` from the stored factor.

Sources: [src/sst/core/timeLord.cc:271-320](), [src/sst/core/serialization/objectMap.h:188-268]()

### 8.2 UnitAlgebra Serialization

`UnitAlgebra` serializes both value and units:

```cpp
void UnitAlgebra::serialize_order(serializer& ser) {
    SST_SER(unit.numerator);
    SST_SER(unit.denominator);
    
    // Convert value to/from string for portability
    switch (ser.mode()) {
    case PACK:
        std::string s = value.toString(0);
        SST_SER(s);
        break;
    case UNPACK:
        std::string s;
        SST_SER(s);
        value = sst_big_num(s);
        break;
    }
}
```

This ensures time values are preserved correctly across checkpoint/restart cycles.

Sources: [src/sst/core/unitAlgebra.h:228-256]()

## Summary

SST's time management system provides a flexible framework for representing and manipulating time in simulations. The key components include:

1. **Time Representation** - Using UnitAlgebra and TimeConverter to handle time units consistently
2. **Time Advancement** - Activity-based discrete event simulation with priority handling
3. **Synchronization** - Conservative time window approach with skip-ahead optimization
4. **Link Communication** - Configurable latencies and delays for accurate event delivery
5. **Clocks** - Support for periodic event triggering with specified frequencies

This system enables SST to efficiently simulate complex systems with varying time scales and communication patterns, while maintaining causality in parallel simulations.

---

# Page: Key Subsystems

# Key Subsystems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sst/core/config.cc](src/sst/core/config.cc)
- [src/sst/core/config.h](src/sst/core/config.h)
- [src/sst/core/configBase.cc](src/sst/core/configBase.cc)
- [src/sst/core/configBase.h](src/sst/core/configBase.h)
- [src/sst/core/configShared.cc](src/sst/core/configShared.cc)
- [src/sst/core/configShared.h](src/sst/core/configShared.h)
- [src/sst/core/elemLoader.cc](src/sst/core/elemLoader.cc)
- [src/sst/core/elemLoader.h](src/sst/core/elemLoader.h)
- [src/sst/core/factory.cc](src/sst/core/factory.cc)
- [src/sst/core/factory.h](src/sst/core/factory.h)
- [src/sst/core/main.cc](src/sst/core/main.cc)
- [src/sst/core/simulation.cc](src/sst/core/simulation.cc)
- [src/sst/core/simulation_impl.h](src/sst/core/simulation_impl.h)
- [src/sst/core/sstinfo.cc](src/sst/core/sstinfo.cc)
- [src/sst/core/sstinfo.h](src/sst/core/sstinfo.h)
- [src/sst/core/statapi/stataccumulator.h](src/sst/core/statapi/stataccumulator.h)
- [src/sst/core/statapi/statbase.cc](src/sst/core/statapi/statbase.cc)
- [src/sst/core/statapi/statbase.h](src/sst/core/statapi/statbase.h)
- [src/sst/core/statapi/statengine.cc](src/sst/core/statapi/statengine.cc)
- [src/sst/core/statapi/statengine.h](src/sst/core/statapi/statengine.h)
- [src/sst/core/statapi/statfieldinfo.cc](src/sst/core/statapi/statfieldinfo.cc)
- [src/sst/core/statapi/statfieldinfo.h](src/sst/core/statapi/statfieldinfo.h)
- [src/sst/core/statapi/stathistogram.h](src/sst/core/statapi/stathistogram.h)
- [src/sst/core/statapi/statnull.h](src/sst/core/statapi/statnull.h)
- [src/sst/core/statapi/statuniquecount.h](src/sst/core/statapi/statuniquecount.h)
- [src/sst/core/warnmacros.h](src/sst/core/warnmacros.h)

</details>



## Overview

This document provides a detailed overview of the core subsystems that comprise the Structural Simulation Toolkit (SST) Core. These subsystems form the foundation upon which simulation models are built, providing essential services including parameter handling, component creation, statistics collection, and more. Understanding these subsystems is critical for both users creating simulation models and developers extending SST's capabilities.

This page focuses on the internal architecture of the major subsystems rather than their usage patterns. For information about developing components, see the Component System documentation [2.2](#2.2). For information about the overall simulation engine, see [2.1](#2.1).

## Parameter Management System

The Parameter Management System provides infrastructure for defining, storing, and retrieving configuration values used by components and subcomponents. It supports various data types, parameter validation, and shared parameter sets.

```mermaid
classDiagram
    class Params {
        +find<T>(string key, T defaultValue)
        +find<T>(string key, bool& found)
        +find_array<T>(string key, vector<T>& vec)
        +find_set<T>(string key, set<T>& set)
        +find_map<keyT, valT>(string key, map<keyT, valT>& map)
        +insert(string key, string value)
        +contains(string key)
        +verifyKey(string key)
        -std::map<uint32_t, string> my_data
        -vector<KeySet_t> allowedKeys
    }
    
    class Component {
        -Params params
        +getParams()
    }
    
    class SubComponent {
        -Params params
        +getParams()
    }
    
    Component --> Params : uses
    SubComponent --> Params : uses
    
    class ConfigGraph {
        +addComponent()
        +addLink()
    }
    
    ConfigGraph --> Params : creates and populates
```

The `Params` class is a key-value store that handles parameter management with the following capabilities:

- **Type Conversion**: Automatically converts string values to appropriate types (ints, floats, booleans, etc.) when retrieving values
- **Parameter Validation**: Verifies parameters against allowed parameter lists
- **Default Values**: Supports default values when parameters aren't found
- **Shared Parameters**: Allows parameter sets to be shared between components
- **Nested Data Structures**: Supports arrays, sets, and maps through string parsing of formatted inputs
- **Scoped Parameters**: Provides access to subsets of parameters using a scoped prefix

Parameter values can come from various sources:
- Python/JSON model definition files
- Command line options
- Shared parameter sets

Example of basic parameter retrieval:

```cpp
// Get a parameter as int32_t, with default value 0
int32_t value = params.find<int32_t>("my_param", 0);

// Get a parameter as string, checking if it exists
bool found = false;
std::string value = params.find<std::string>("my_param", found);
if (found) {
    // Use value
}
```

Example of complex parameter types:
```cpp
// Retrieve an array parameter
std::vector<int> array_values;
params.find_array<int>("array_param", array_values);

// Retrieve a map parameter
std::map<std::string, int> map_values;
params.find_map<std::string, int>("map_param", map_values);
```

Sources: [src/sst/core/params.h:45-956](), [src/sst/core/params.cc:27-492](), [tests/test_ParamComponent.py:1-109](), [tests/refFiles/test_ParamComponent.out:1-37]()

## Factory System

The Factory System is responsible for discovering, loading, and instantiating components, subcomponents, statistics, and other SST elements. It implements a factory pattern to dynamically create objects based on their type identifiers.

```mermaid
classDiagram
    class Factory {
        +CreateComponent(ComponentId_t id, string type, Params& params)
        +Create<BaseT>(string type, ARGS... args)
        +CreateWithParams<BaseT>(string type, Params& params, ARGS... args)
        +requireLibrary(string lib)
        +doesSubComponentExist(string type)
        +findLibrary(string name)
        +getParamNames(string type)
        -loadLibrary(string name)
        -static Factory* instance
        -searchPaths
        -ElemLoader* loader
    }
    
    class ElemLoader {
        +loadLibrary(string name)
    }
    
    class ELI {
        <<Element Library Interface>>
        +InfoDatabase
        +BuilderDatabase
    }
    
    class Component {
    }
    
    class SubComponent {
    }
    
    class Statistic {
    }
    
    Factory --> ElemLoader : uses
    Factory --> ELI : queries
    Factory ..> Component : creates
    Factory ..> SubComponent : creates
    Factory ..> Statistic : creates
    ElemLoader --> "dyn libs" : loads
```

The Factory provides methods to:

1. **Create Components**: Instantiates simulation components by name
2. **Create SubComponents**: Creates subcomponents attached to components
3. **Create Statistics**: Instantiates statistics collection objects
4. **Load Libraries**: Dynamically loads element libraries containing components
5. **Validate Interfaces**: Checks ports, parameters, statistics for compatibility

The Factory uses Element Library Interface (ELI) metadata to discover available elements and their interfaces, parameters, ports, and other characteristics.

Key operations:

```cpp
// Create a component of specific type with parameters
Component* comp = Factory::getFactory()->CreateComponent(id, "library.componentname", params);

// Create a statistic with specific type and component
Statistic<T>* stat = Factory::getFactory()->CreateStatistic<T>(type, comp, statName, statSubId, params);

// Create a generic module with parameters
Module* mod = Factory::getFactory()->CreateWithParams<Module>(type, params);
```

The Factory serves as the central access point for all element creation in SST. During simulation initialization, it:

1. Parses simulation model to identify required components
2. Loads required libraries using `ElemLoader`
3. Instantiates components and connects them
4. Creates statistics and other supporting objects

Sources: [src/sst/core/factory.h:31-352](), [src/sst/core/factory.cc:46-655]()

## Statistics System

The Statistics System provides a framework for collecting, processing, and outputting statistical data from simulation components. It supports different statistic types, collection methods, and output formats.

```mermaid
classDiagram
    class StatisticBase {
        +enable()
        +disable()
        +clearStatisticData()
        +getCompName()
        +getStatName()
        +incrementCollectionCount()
        #registerOutputFields()
        #outputStatisticFields()
        -StatisticInfo* info_
    }
    
    class Statistic~T~ {
        +addData(T data)
        +addDataNTimes(uint64_t N, T data)
        #addData_impl(T data)
    }
    
    class StatisticOutput {
        +output(StatisticBase* stat)
        +startOfSimulation()
        +endOfSimulation()
        +registerStatistic(StatisticBase* stat)
    }
    
    class StatisticOutputCSV {
    }
    
    class StatisticOutputJSON {
    }
    
    class StatisticOutputTXT {
    }
    
    class StatisticProcessingEngine {
        +performStatisticOutput(StatisticBase* stat)
        +performGlobalStatisticOutput()
        +registerStatisticWithEngine(StatisticBase* stat)
        -handleStatisticEngineClockEvent()
        -m_EventStatisticArray
        -m_PeriodicStatisticMap
    }
    
    class AccumulatorStatistic {
        +getSum()
        +getMax()
        +getMin()
        +getArithmeticMean()
    }
    
    class HistogramStatistic {
        +getBinCount()
        +getBinStart()
        +getBinWidth()
        +getCountForBin(int bin)
    }
    
    StatisticBase <|-- Statistic~T~
    Statistic~T~ <|-- AccumulatorStatistic
    Statistic~T~ <|-- HistogramStatistic
    
    StatisticOutput <|-- StatisticOutputCSV
    StatisticOutput <|-- StatisticOutputJSON
    StatisticOutput <|-- StatisticOutputTXT
    
    StatisticProcessingEngine --> StatisticBase : manages
    StatisticProcessingEngine --> StatisticOutput : uses
    Component --> StatisticBase : owns
```

Key components of the Statistics System include:

1. **StatisticBase**: Base class for all statistics
2. **Statistic<T>**: Template class for type-specific statistics
3. **Statistics Implementations**: Specialized statistics types:
   - **AccumulatorStatistic**: Collects sum, min, max, mean
   - **HistogramStatistic**: Collects data distribution in bins
   - **UniqueCountStatistic**: Counts unique values
4. **StatisticProcessingEngine**: Central manager of statistics collection and output
5. **StatisticOutput**: Base class for output formats (CSV, JSON, TXT, HDF5)

Statistics collection modes:

- **Periodic**: Statistics output at regular time intervals
- **Count**: Statistics output after a specific number of data points
- **End-of-Simulation**: Statistics output at simulation end

The Statistics System workflow is:

1. Components register statistics during initialization
2. During simulation, components add data to statistics
3. Based on collection mode, the StatisticProcessingEngine triggers output
4. StatisticOutput implementations format and write the data

Example statistics usage:

```cpp
// Register an accumulator statistic in a component
Statistic<uint64_t>* myStat = registerStatistic<uint64_t>("stat_name");

// Add data to the statistic during simulation
myStat->addData(value);

// Add the same value multiple times
myStat->addDataNTimes(10, value);
```

Statistics can be configured via simulation parameters:
- Collection frequency
- Output format
- Start/stop times
- Reset behavior

Sources: [src/sst/core/statapi/statbase.h:47-495](), [src/sst/core/statapi/statbase.cc:37-296](), [src/sst/core/statapi/statengine.h:56-167](), [src/sst/core/statapi/statengine.cc:31-604](), [src/sst/core/statapi/stataccumulator.h:44-309]()

## Component System

The Component System defines the hierarchical structure of simulation elements. It consists of Components (top-level simulation entities) and SubComponents (modular parts that extend component functionality).

```mermaid
classDiagram
    class BaseComponent {
        +registerClock(string freq, ClockHandler* handler)
        +registerStatistic<T>(string name)
        +configureSelfLink(string name, TimeConverter* tc)
        +configureLink(string name, TimeConverter* tc)
        #getId() ComponentId_t
        #getName() string
        #init(phase)
        #setup()
        #finish()
    }
    
    class Component {
        +setPrimaryComponent()
        +primaryComponentDoNotEndSim()
        +primaryComponentOKToEndSim()
    }
    
    class SubComponent {
        +SubComponent(ComponentId_t id)
    }
    
    class Link {
        +send(Event* ev)
        +recv()
        +setFunctor(HandlerBase* functor)
    }
    
    class Module {
        <<Interface>>
    }
    
    BaseComponent <|-- Component
    BaseComponent <|-- SubComponent
    Module <|-- BaseComponent
    BaseComponent --> Link : uses
    Component o-- SubComponent : contains
```

The core classes in the Component System are:

1. **BaseComponent**: Abstract base class providing core functionality:
   - Link configuration and event handling
   - Clock registration
   - Statistics registration
   - Parameter access
   - Lifecycle hooks (init, setup, finish)

2. **Component**: Represents a top-level simulation entity
   - Created directly by the simulation engine
   - Can serve as a primary component (controls simulation end)
   - Contains and manages SubComponents

3. **SubComponent**: Modular, reusable components
   - Extends Component functionality
   - Created by parent Component or other SubComponents
   - Shares same API as Component
   - Can be dynamically loaded and configured

The Component lifecycle consists of:

1. **Construction**: Component objects created by Factory
2. **Initialization**: `init()` called in phases until no more data is exchanged
3. **Setup**: `setup()` called after initialization but before simulation starts
4. **Run**: Simulation executes, components process events
5. **Finish**: `finish()` called after simulation ends
6. **Destruction**: Component objects destroyed

Components communicate with each other through:
- **Links**: For exchanging events with other components
- **SubComponents**: For internal structure and modularity
- **Shared Parameters**: For common configuration values

SubComponents provide a way to:
- Create reusable, modular component pieces
- Support plug-in architectures within components
- Implement complex component behaviors without monolithic classes

Sources: [src/sst/core/component.h:29-85](), [src/sst/core/component.cc:26-41](), [src/sst/core/subcomponent.h:28-86](), [src/sst/core/subcomponent.cc:20-33]()

## Configuration and Model Definition

SST Core supports multiple ways to define simulation models, with Python being the primary approach and JSON as an alternative format. The Configuration System manages the creation and representation of the simulation graph.

```mermaid
flowchart TD
    subgraph "Model Definition"
        PythonModel["Python Model\n.py files"]
        JSONModel["JSON Model\n.json files"]
    end
    
    subgraph "Configuration"
        ConfigGraph["ConfigGraph"]
        ConfigComponent["ConfigComponent"]
        ConfigLink["ConfigLink"]
        Params["Params"]
    end
    
    subgraph "Runtime"
        Factory["Factory"]
        Component["Components"]
        Links["Links"]
    end
    
    PythonModel --> ConfigGraph
    JSONModel --> ConfigGraph
    
    ConfigGraph --> ConfigComponent
    ConfigGraph --> ConfigLink
    ConfigComponent --> Params
    
    ConfigGraph --> Factory
    Factory --> Component
    Factory --> Links
```

The key elements of the Configuration System are:

1. **ConfigGraph**: Represents the complete simulation model
   - Contains components, links, and statistics
   - Serves as the intermediate representation between model definition and runtime objects

2. **ConfigComponent**: Configuration data for a component
   - Type, name, parameters
   - Links and statistics
   - Rank/thread assignments for parallel simulations

3. **ConfigLink**: Configuration data for links between components
   - Connected components and ports
   - Latency settings
   - Name and properties

4. **Model Serialization**: Models can be saved and loaded in JSON format
   - Supports checkpointing and saving model state
   - Enables model inspection and visualization
   - Facilitates model distribution and reuse

SST supports multiple model definition approaches:

**Python Model Definition**:
- Primary method for defining simulations
- Uses Python API to create components and links
- Full programming language capabilities (loops, conditionals, etc.)
- Interactive debugging and development

**JSON Model Definition**:
- Alternative representation for simulations
- Human and machine-readable format
- Supports all the same configuration options as Python
- Easier to generate programmatically or by tools

The JSON model format includes:
- Component definitions (type, parameters, statistics)
- Link configuration
- Simulation options
- Statistics configuration
- Shared parameter sets

The model configuration process:
1. Model file is parsed (Python or JSON)
2. ConfigGraph is constructed with components and links
3. Factory creates actual Component objects from ConfigGraph
4. Components are initialized and connected
5. Simulation begins

Sources: [src/sst/core/model/json/jsonmodel.h:14-81](), [src/sst/core/model/json/jsonmodel.cc:15-657](), [src/sst/core/cfgoutput/jsonConfigOutput.h:14-35](), [src/sst/core/cfgoutput/jsonConfigOutput.cc:15-305]()

## Factory and Element Library Interface (ELI)

The Element Library Interface (ELI) provides a mechanism for components, subcomponents, and other SST elements to register themselves with the Factory system. It enables dynamic discovery of available elements and their capabilities.

```mermaid
classDiagram
    class Factory {
        +CreateComponent()
        +Create~T~()
        +requireLibrary()
    }
    
    class ELI {
        +ElementInfo
        +ComponentInfo
        +InfoLibrary
        +BuilderLibrary
    }
    
    class InfoDatabase {
        +getLibrary~T~(string name)
        +getInfo(string name)
    }
    
    class BuilderDatabase {
        +getFactory(string name)
        +create(args...)
    }
    
    class Component {
        +SST_ELI_REGISTER_COMPONENT()
    }
    
    class SubComponent {
        +SST_ELI_REGISTER_SUBCOMPONENT()
    }
    
    Factory --> ELI : uses
    ELI --> InfoDatabase : contains
    ELI --> BuilderDatabase : contains
    Component ..> ELI : registers with
    SubComponent ..> ELI : registers with
```

The ELI system provides:

1. **Element Registration**: Macros for registering component types with metadata
2. **Information Database**: Stores metadata about elements (parameters, ports, etc.)
3. **Builder Database**: Stores factory functions to create element instances
4. **Interface Discovery**: Allows querying of element capabilities

Key ELI registration macros include:

```cpp
// Register a component
SST_ELI_REGISTER_COMPONENT(
    MyComponent,         // Class name
    "mylib",             // Library name
    "MyComponent",       // Component name
    SST_ELI_ELEMENT_VERSION(1,0,0),  // Version
    "My component description",       // Description
    COMPONENT_CATEGORY_PROCESSOR      // Category
)

// Register a subcomponent
SST_ELI_REGISTER_SUBCOMPONENT(
    MySubComponent,      // Class name
    "mylib",             // Library name
    "MySubComponent",    // SubComponent name
    SST_ELI_ELEMENT_VERSION(1,0,0),  // Version
    "My subcomponent description",    // Description
    SubComponentInterface           // Interface type
)
```

Elements can register:
- **Parameters**: Input parameters with descriptions and default values
- **Ports**: Communication ports with supported event types
- **Statistics**: Available statistics with data types and descriptions
- **SubComponent Slots**: Slots where subcomponents can be attached
- **Interfaces**: APIs implemented by the element

The registration information is used by:
- **Factory**: To create component instances
- **Validation**: To check parameter and port names
- **Documentation**: To generate component documentation
- **Tools**: For discovery of available components

The Factory uses ELI to:
1. Discover available libraries and components
2. Validate component configurations
3. Create component instances
4. Check interface compatibility

Sources: [src/sst/core/factory.h:45-167](), [src/sst/core/factory.cc:198-556]()

## Standard Interfaces

SST Core provides several standard interfaces that components can implement or use to interact with the simulation system and other components.

```mermaid
classDiagram
    class Module {
        <<Interface>>
    }
    
    class BaseComponent {
        +registerClock()
        +registerStatistic()
        +configureLink()
    }
    
    class Link {
        +send()
        +recv()
        +setFunctor()
    }
    
    class Clock {
        +registerHandler()
        +unregisterHandler()
    }
    
    class TimeConverter {
        +getFactor()
        +convertFromCoreTime()
        +convertToCoreTime()
    }
    
    class OneShot {
        +registerHandler()
    }
    
    class Event {
        <<Interface>>
        +serialize_order()
    }
    
    class StatisticBase {
        +enable()
        +disable()
        +getStatName()
    }
    
    class Output {
        +fatal()
        +verbose()
        +debug()
    }
    
    Module <|-- BaseComponent
    BaseComponent --> Link : uses
    BaseComponent --> Clock : uses
    BaseComponent --> OneShot : uses
    BaseComponent --> StatisticBase : uses
    BaseComponent --> Output : uses
    Link ..> Event : sends/receives
    Clock --> TimeConverter : uses
    OneShot --> TimeConverter : uses
```

Key interfaces include:

1. **Module Interface**:
   - Base for all loadable elements
   - Provides common functionality
   - Used for generic element handling

2. **Link Interface**:
   - Connects components together
   - Passes Events between components
   - Supports latency and bandwidth modeling
   - Can use handler functors for event processing

3. **Clock Interface**:
   - Registers clock handlers for periodic functions
   - Manages simulation timing
   - Supports different clock domains
   - Calls handlers at specified frequencies

4. **Statistics Interface**:
   - Collects numerical data from components
   - Supports different statistic types (counters, histograms, etc.)
   - Provides data processing and output options
   - Can be enabled/disabled dynamically

5. **Parameter Interface**:
   - Retrieves configuration values
   - Handles type conversion
   - Supports default values
   - Validates parameter names

6. **Event Interface**:
   - Base for all events passed between components
   - Supports serialization for parallel simulation
   - Can carry payload data
   - Used to model communication and synchronization

7. **Output Interface**:
   - Provides structured message output
   - Supports different verbosity levels
   - Controls debug and error messaging
   - Formats output consistently

8. **Time Management**:
   - TimeConverter for converting between time units
   - UnitAlgebra for manipulating time values
   - SimTime_t for representing simulation time
   - Cycle_t for representing clock cycles

These interfaces provide a standardized way for components to interact with the simulation system and each other, promoting modularity and reusability.

Sources: [src/sst/core/component.h:29-85](), [src/sst/core/subcomponent.h:28-86](), [src/sst/core/params.h:56-175](), [src/sst/core/factory.h:95-227]()

## Python Integration

SST Core provides Python integration for model definition and configuration. This allows users to create simulations using Python's powerful language features while leveraging SST's simulation capabilities.

```mermaid
flowchart TD
    subgraph "Python Script"
        PythonModel["Python Script\n.py file"]
        ImportSST["import sst"]
        CreateComponents["Create Components\nsst.Component()"]
        ConnectLinks["Connect Links\ncomp.addLink()"]
        SetParams["Set Parameters\ncomp.addParam()"]
    end
    
    subgraph "SST Core"
        PythonModule["SSTElementPythonModule"]
        ConfigGraph["ConfigGraph"]
        Factory["Factory"]
        SimulationEngine["Simulation Engine"]
    end
    
    PythonModel --> ImportSST
    ImportSST --> CreateComponents
    CreateComponents --> ConnectLinks
    CreateComponents --> SetParams
    
    PythonModule <--> ImportSST
    CreateComponents --> ConfigGraph
    ConnectLinks --> ConfigGraph
    SetParams --> ConfigGraph
    
    ConfigGraph --> Factory
    Factory --> SimulationEngine
```

Key aspects of the Python integration include:

1. **Python API**:
   - Import SST module (`import sst`)
   - Create components (`sst.Component()`)
   - Connect components (`comp.addLink()`)
   - Set parameters (`comp.addParam()`)
   - Configure statistics (`comp.enableStatistics()`)

2. **Python Module System**:
   - Each element library can provide Python modules
   - Modules expose component creation functions
   - Component configuration and customization
   - Support for complex model generation

3. **Model Generation**:
   - Full programming language capabilities (loops, conditionals, functions)
   - Dynamic model creation based on parameters
   - Support for model reuse and composition
   - Integration with other Python libraries for configuration

4. **Parameter Handling**:
   - Native Python data types converted to SST parameters
   - Lists, dictionaries, and sets supported
   - Complex parameter structures (nested collections)
   - Type conversion handled automatically

Example Python model:

```python
import sst

# Create components
comp1 = sst.Component("component1", "library.ComponentType")
comp2 = sst.Component("component2", "library.ComponentType")

# Set parameters
comp1.addParam("param1", 100)
comp1.addParam("param2", "string value")
comp1.addParam("array_param", [1, 2, 3, 4])

# Connect components
link = sst.Link("link1")
link.connect((comp1, "port1", "1ns"), (comp2, "port2", "1ns"))

# Enable statistics
comp1.enableStatistics(["stat1", "stat2"], {"rate": "10ns"})
```

The Python integration process:
1. SST runs the Python script
2. The script creates a ConfigGraph through the SST Python API
3. SST Core converts the ConfigGraph to simulation components
4. The simulation runs

Sources: [src/sst/core/factory.cc:530-554](), [tests/test_ParamComponent.py:1-109]()

## JSON Model Support

SST Core supports JSON as an alternative format for defining simulation models. This provides a structured, human-readable format that can be generated by tools or created manually.

```mermaid
flowchart TD
    subgraph "JSON Model"
        JSONFile["JSON File\n.json"]
        Components["Components Section"]
        Links["Links Section"]
        Params["Params Section"]
        SharedParams["Shared Params Section"]
        Statistics["Statistics Section"]
    end
    
    subgraph "SST Core"
        JSONModel["SSTJSONModelDefinition"]
        ConfigGraph["ConfigGraph"]
        Factory["Factory"]
        SimulationEngine["Simulation Engine"]
    end
    
    JSONFile --> JSONModel
    Components --> JSONModel
    Links --> JSONModel
    Params --> JSONModel
    SharedParams --> JSONModel
    Statistics --> JSONModel
    
    JSONModel --> ConfigGraph
    ConfigGraph --> Factory
    Factory --> SimulationEngine
```

The JSON model format includes several key sections:

1. **Components**: Defines simulation components
   - Type, name, and parameters
   - SubComponents and their configuration
   - Statistics configuration
   - Partition information for parallel simulation

2. **Links**: Defines connections between components
   - Connected components and ports
   - Latency settings
   - Special properties (no_cut for parallel simulation)

3. **Shared Parameters**: Defines parameter sets shared by multiple components
   - Named parameter collections
   - Reusable configuration

4. **Statistics**: Configures statistics collection
   - Output formats and settings
   - Collection frequencies
   - Statistic groups

5. **Program Options**: Simulation configuration settings
   - Timing information
   - Debug settings
   - Output preferences

Example JSON model structure:

```json
{
  "components": [
    {
      "name": "component1",
      "type": "library.ComponentType",
      "params": {
        "param1": "value1",
        "param2": 123
      },
      "statistics": [
        {
          "name": "stat1",
          "params": { "rate": "10ns" }
        }
      ],
      "subcomponents": [
        {
          "slot_name": "slot1",
          "slot_number": 0,
          "type": "library.SubComponentType",
          "params": { "subparam1": "value" }
        }
      ]
    }
  ],
  "links": [
    {
      "name": "link1",
      "left": {
        "component": "component1",
        "port": "port1",
        "latency": "1ns"
      },
      "right": {
        "component": "component2",
        "port": "port2",
        "latency": "1ns"
      }
    }
  ],
  "shared_params": {
    "common_set": {
      "param1": "shared_value",
      "param2": 456
    }
  }
}
```

The `SSTJSONModelDefinition` class parses JSON models and converts them to a ConfigGraph that the simulation can use. It supports:

- Component and subcomponent creation
- Link configuration
- Parameter handling
- Statistics setup
- Model validation

The JSON model support allows:
- Tool-generated simulation configurations
- Human-readable model representations
- Serialization of simulation models
- Interchange with other systems

Sources: [src/sst/core/model/json/jsonmodel.h:14-81](), [src/sst/core/model/json/jsonmodel.cc:15-657](), [src/sst/core/cfgoutput/jsonConfigOutput.h:14-35](), [src/sst/core/cfgoutput/jsonConfigOutput.cc:15-305]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sst/core/config.cc](src/sst/core/config.cc)
- [src/sst/core/config.h](src/sst/core/config.h)
- [src/sst/core/configBase.cc](src/sst/core/configBase.cc)
- [src/sst/core/configBase.h](src/sst/core/configBase.h)
- [src/sst/core/configGraphOutput.h](src/sst/core/configGraphOutput.h)
- [src/sst/core/configShared.cc](src/sst/core/configShared.cc)
- [src/sst/core/configShared.h](src/sst/core/configShared.h)
- [src/sst/core/main.cc](src/sst/core/main.cc)
- [src/sst/core/model/json/jsonmodel.cc](src/sst/core/model/json/jsonmodel.cc)
- [src/sst/core/model/json/jsonmodel.h](src/sst/core/model/json/jsonmodel.h)
- [src/sst/core/model/sstmodel.cc](src/sst/core/model/sstmodel.cc)
- [src/sst/core/simulation.cc](src/sst/core/simulation.cc)
- [src/sst/core/simulation_impl.h](src/sst/core/simulation_impl.h)

</details>



## Purpose and Scope

The Configuration System manages all runtime parameters and options for SST-Core simulations. It provides command-line parsing, configuration file handling, parameter validation, and checkpoint/restart support. This system handles how users specify simulation behavior through command-line arguments, SDL/JSON configuration files, environment variables, and configuration files.

For information about the SDL configuration file format and model definition, see [Element Library Interface (ELI)](#5.2). For statistics-specific configuration, see [Statistics System](#3.2).

## System Overview

The Configuration System consists of a hierarchy of classes that manage different aspects of configuration:

```mermaid
graph TB
    User["User: Command Line + Config Files"]
    
    subgraph "Configuration Classes"
        ConfigBase["ConfigBase<br/>Command-line parsing infrastructure"]
        ConfigShared["ConfigShared<br/>Shared options (libpath, verbose)"]
        Config["Config<br/>Full simulation configuration"]
    end
    
    subgraph "Option Definitions"
        OptionDef["OptionDefinition (abstract)<br/>Base for all options"]
        OptionImpl["OptionDefinitionImpl&lt;T&gt;<br/>Single value options"]
        OptionPair["OptionDefinitionPair&lt;T,U&gt;<br/>Two value options"]
        OptionNoVar["OptionDefinitionNoVar<br/>Action-only options"]
    end
    
    subgraph "Configuration Sources"
        CmdLine["Command Line Arguments"]
        EnvVars["Environment Variables<br/>SST_LIB_PATH, etc."]
        SSTConfig["sstsimulator.conf<br/>System configuration"]
        SDLFile["SDL/JSON Files<br/>Model configuration"]
        Checkpoint["Checkpoint Files<br/>Restart configuration"]
    end
    
    subgraph "Core Simulation"
        SimImpl["Simulation_impl<br/>static Config config"]
        Main["main()<br/>Config initialization"]
    end
    
    User --> CmdLine
    User --> SDLFile
    
    ConfigBase --> ConfigShared
    ConfigShared --> Config
    
    OptionDef --> OptionImpl
    OptionDef --> OptionPair
    OptionDef --> OptionNoVar
    
    ConfigBase -.contains.-> OptionDef
    
    CmdLine --> ConfigBase
    EnvVars --> ConfigShared
    SSTConfig --> ConfigShared
    SDLFile -.can set options.-> Config
    Checkpoint --> Config
    
    Main --> Config
    Config --> SimImpl
    
    style Config fill:#ffcccc
    style ConfigBase fill:#ccffcc
    style SimImpl fill:#ccccff
```

**Sources:** [src/sst/core/config.h:42-667](), [src/sst/core/configBase.h:40-668](), [src/sst/core/configShared.h:27-102]()

## Core Classes

### ConfigBase

`ConfigBase` provides the foundational command-line parsing infrastructure used by all configuration classes.

```mermaid
classDiagram
    class ConfigBase {
        +parseCmdLine(argc, argv, ignore_unknown) int
        +printUsage() int
        +printExtHelp(option) int
        +addAnnotation(AnnotationInfo) void
        #addOption(opt, argname, desc, annotations, def) void
        #addHeading(desc) void
        -options vector~LongOption~
        -short_options map
        -short_options_string string
        -num_options int
        -longest_option size_t
    }
    
    class OptionDefinition {
        <<abstract>>
        +parse(arg) int*
        +transfer(def) void*
        +serialize(ser) void*
        +to_string(out) void*
        +ext_help function
        +set_cmdline bool
    }
    
    class OptionDefinitionImpl~T~ {
        +value T
        +name string
        +parser function~int(T&, string)~
        +parse(arg) int
    }
    
    class OptionDefinitionPair~T,U~ {
        +value1 T
        +value2 U
        +name1 string
        +name2 string
        +parser function~int(T&, U&, string)~
    }
    
    class OptionDefinitionNoVar {
        +operate function~int(string)~
        +parse(arg) int
    }
    
    ConfigBase o-- OptionDefinition
    OptionDefinition <|-- OptionDefinitionImpl
    OptionDefinition <|-- OptionDefinitionPair
    OptionDefinition <|-- OptionDefinitionNoVar
```

Key responsibilities:
- Parse command-line arguments using `getopt_long`
- Manage option definitions and their parsers
- Generate usage/help text with annotations
- Support extended help for complex options
- Enable positional arguments and `--` handling

**Sources:** [src/sst/core/configBase.h:66-668](), [src/sst/core/configBase.cc:36-598]()

### ConfigShared

`ConfigShared` extends `ConfigBase` with options shared across multiple SST executables (sst, sst-info, sstsim.x):

```mermaid
graph LR
    subgraph "ConfigShared Options"
        LibPath["libpath_<br/>Override library search path"]
        AddLibPath["addLibPath_<br/>Add to library search path"]
        PrintEnv["print_env_<br/>Print environment variables"]
        NoEnvConfig["no_env_config_<br/>Disable env configuration"]
        Verbose["verbose_<br/>Verbosity level"]
    end
    
    subgraph "Library Path Resolution"
        CmdLineLib["Command Line<br/>--lib-path, --add-lib-path"]
        EnvVar["Environment<br/>SST_LIB_PATH"]
        ConfFile["sstsimulator.conf<br/>*_LIBDIR entries"]
        LDPath["LD_LIBRARY_PATH<br/>(wrapper only)"]
    end
    
    CmdLineLib -->|1. highest priority| LibPath
    CmdLineLib -->|prepends to path| AddLibPath
    EnvVar -->|2. if libpath empty| LibPath
    ConfFile -->|3. if libpath empty| LibPath
    LDPath -->|4. lowest priority| LibPath
    
    LibPath --> FinalPath["getLibPath() returns<br/>complete search path"]
    AddLibPath --> FinalPath
```

The `getLibPath()` method implements a priority-based search path construction algorithm.

**Sources:** [src/sst/core/configShared.h:36-102](), [src/sst/core/configShared.cc:22-154]()

### Config

`Config` is the main configuration class containing all simulation parameters:

```mermaid
graph TB
    subgraph "Config Class Structure"
        Config["Config"]
        
        subgraph "Information Options"
            Usage["usage_ / parseUsage()"]
            Help["help_ / parseHelp()"]
            Version["version_ / parseVersion()"]
        end
        
        subgraph "Basic Options"
            NumThreads["num_threads_<br/>Threads per rank"]
            ConfigFile["configFile_<br/>SDL file path"]
            ModelOpts["model_options_<br/>Options for SDL"]
            StopAt["stop_at_<br/>End simulation time"]
            ExitAfter["exit_after_<br/>Wall time limit"]
            Partitioner["partitioner_<br/>Graph partitioner"]
            TimeBase["timeBase_<br/>Core time unit"]
        end
        
        subgraph "Output Options"
            OutputDir["output_directory_<br/>Output file location"]
            OutputConfig["output_config_graph_<br/>Python config output"]
            OutputJSON["output_json_<br/>JSON config output"]
            OutputDot["output_dot_<br/>GraphViz output"]
            ParallelOutput["parallel_output_<br/>Per-rank output"]
        end
        
        subgraph "Advanced Options"
            TimeVortex["timeVortex_<br/>Event queue type"]
            InterthreadLinks["interthread_links_<br/>Direct thread links"]
            Profiling["enabled_profiling_<br/>Profiling points"]
            RunMode["runMode_<br/>INIT/RUN/BOTH"]
        end
        
        subgraph "Checkpoint Options"
            CheckpointEnable["checkpoint_enable_"]
            CheckpointWall["checkpoint_wall_period_"]
            CheckpointSim["checkpoint_sim_period_"]
            CheckpointPrefix["checkpoint_prefix_"]
            LoadCheckpoint["load_from_checkpoint_"]
        end
    end
    
    Config --> Usage
    Config --> NumThreads
    Config --> OutputDir
    Config --> TimeVortex
    Config --> CheckpointEnable
```

**Sources:** [src/sst/core/config.h:51-667](), [src/sst/core/config.cc:336-936]()

## Configuration Sources and Precedence

Configuration values can come from multiple sources with specific precedence rules:

```mermaid
sequenceDiagram
    participant User
    participant main
    participant Config
    participant CmdLine as Command Line
    participant SDL as SDL File
    participant Env as Environment
    participant Conf as sstsimulator.conf
    participant Ckpt as Checkpoint
    
    Note over User,Ckpt: Configuration Loading Order
    
    User->>main: Execute sst command
    main->>Config: initialize(num_ranks, first_rank)
    main->>Config: parseCmdLine(argc, argv)
    
    Config->>CmdLine: Parse arguments
    CmdLine-->>Config: Set options (highest priority)
    
    alt Normal Run
        Config->>SDL: Load SDL/JSON file
        SDL->>Config: setOptionFromModel() calls
        Note over Config: SDL can set options not<br/>specified on command line
    else Restart Run
        Config->>Ckpt: Load checkpoint
        Ckpt->>Config: Deserialize saved config
        Config->>Config: merge_checkpoint_options()
        Note over Config: Checkpoint options override<br/>unless marked with 'X' annotation
    end
    
    Config->>Env: Check environment variables
    Env-->>Config: SST_LIB_PATH, etc.
    
    Config->>Conf: Read sstsimulator.conf
    Conf-->>Config: Library paths, etc.
    
    Config-->>main: Configuration ready
```

**Precedence Rules:**
1. Command-line arguments (highest priority)
2. SDL file options (via `setOptionFromModel()`)
3. Environment variables
4. Configuration file (sstsimulator.conf)
5. Default values (lowest priority)

For checkpoint/restart:
- Options marked with 'R' annotation carry through checkpoint
- Options marked with 'X' annotation cannot be overridden on restart
- Command-line options override checkpoint options (unless marked 'X')

**Sources:** [src/sst/core/config.cc:336-398](), [src/sst/core/config.cc:311-333](), [src/sst/core/main.cc:856-870]()

## Option Definition System

Options are defined using a macro-based system that creates both the storage variable and accessor methods:

```mermaid
graph TB
    subgraph "Option Definition Macros"
        DECLARE["SST_CONFIG_DECLARE_OPTION<br/>Creates variable and getter"]
        DECLARE_PAIR["SST_CONFIG_DECLARE_OPTION_PAIR<br/>Creates two variables and getters"]
        DECLARE_NOVAR["SST_CONFIG_DECLARE_OPTION_NOVAR<br/>No variable, just function"]
    end
    
    subgraph "Helper Macros in insertOptions()"
        DEF_ARG["DEF_ARG<br/>Define required argument option"]
        DEF_ARG_OPTVAL["DEF_ARG_OPTVAL<br/>Define optional argument option"]
        DEF_FLAG["DEF_FLAG<br/>Define boolean flag"]
        DEF_FLAG_OPTVAL["DEF_FLAG_OPTVAL<br/>Define flag with optional value"]
        DEF_SECTION["DEF_SECTION_HEADING<br/>Add section header"]
    end
    
    subgraph "Standard Parsers"
        FromString["from_string&lt;T&gt;<br/>Parse basic types"]
        FlagSetTrue["flag_set_true<br/>Set bool to true"]
        FlagDefaultTrue["flag_default_true<br/>Default true if no arg"]
        WallTime["wall_time_to_seconds<br/>Parse time strings"]
        ElementName["element_name<br/>Add 'sst.' prefix"]
        CheckUnitAlgebra["check_unitalgebra_store_string<br/>Validate units"]
    end
    
    DECLARE --> DEF_ARG
    DECLARE --> DEF_ARG_OPTVAL
    DECLARE --> DEF_FLAG
    DECLARE --> DEF_FLAG_OPTVAL
    
    DEF_ARG --> FromString
    DEF_FLAG --> FlagSetTrue
    DEF_ARG_OPTVAL --> WallTime
    DEF_ARG --> ElementName
    DEF_ARG --> CheckUnitAlgebra
```

Example option definition:

```cpp
// In Config class:
SST_CONFIG_DECLARE_OPTION(uint32_t, num_threads, 1, &StandardConfigParsers::from_string<uint32_t>);
// Creates: num_threads_ (variable) and num_threads() (getter)

// In Config::insertOptions():
DEF_ARG("num-threads", 'n', "NUM", "Number of parallel threads to use per rank", num_threads_, true);
// Registers: --num-threads=NUM or -n NUM
```

**Sources:** [src/sst/core/configBase.h:160-320](), [src/sst/core/config.cc:402-536]()

## Configuration Lifecycle

The configuration system follows this lifecycle through simulation execution:

```mermaid
stateDiagram-v2
    [*] --> Creation: main() starts
    
    Creation --> Initialization: Config()
    state Initialization {
        [*] --> AddOptions: insertOptions()
        AddOptions --> SetDefaults: Set default values
        SetDefaults --> [*]
    }
    
    Initialization --> Parsing: initialize() + parseCmdLine()
    state Parsing {
        [*] --> ParseArgs: getopt_long()
        ParseArgs --> CallParsers: Call option parsers
        CallParsers --> Validate: checkArgsAfterParsing()
        Validate --> [*]
    }
    
    Parsing --> SDLProcessing: If normal run
    state SDLProcessing {
        [*] --> LoadSDL: SSTModelDescription
        LoadSDL --> SetOptions: setOptionFromModel()
        SetOptions --> [*]
    }
    
    Parsing --> CheckpointLoad: If restart
    state CheckpointLoad {
        [*] --> Deserialize: Load checkpoint config
        Deserialize --> Merge: merge_checkpoint_options()
        Merge --> [*]
    }
    
    SDLProcessing --> SimulationUse
    CheckpointLoad --> SimulationUse
    
    state SimulationUse {
        [*] --> BuildPhase: Simulation_impl uses config
        BuildPhase --> ExecutePhase
        ExecutePhase --> CheckpointWrite: If checkpointing
        CheckpointWrite --> [*]
    }
    
    SimulationUse --> [*]: Simulation complete
```

Key lifecycle points:

1. **Creation** - `Config` object created in `main()` before MPI init
2. **Initialization** - Options registered, defaults set
3. **Parsing** - Command line parsed, options validated
4. **SDL Processing** - Model file can set additional options
5. **Checkpoint Load** - Merge checkpoint config for restart
6. **Simulation Use** - Config accessed throughout simulation
7. **Checkpoint Write** - Config serialized for restart

**Sources:** [src/sst/core/main.cc:856-870](), [src/sst/core/config.cc:363-398](), [src/sst/core/simulation.cc:148-350]()

## Configuration Access Pattern

The `Config` object is stored as a static member in `Simulation_impl` and accessed throughout the codebase:

```mermaid
graph TB
    subgraph "Static Storage"
        SimImpl["Simulation_impl"]
        StaticConfig["static Config config"]
    end
    
    subgraph "Access Points"
        Main["main()"]
        CreateSim["Simulation_impl::createSimulation()"]
        Constructor["Simulation_impl constructor"]
        Components["Components via getSimulation()"]
    end
    
    subgraph "Configuration Usage"
        TimeVortexType["config.timeVortex()<br/>Event queue selection"]
        NumThreads["config.num_threads()<br/>Thread count"]
        Verbose["config.verbose()<br/>Debug output level"]
        StopAt["config.stop_at()<br/>End time"]
        Partitioner["config.partitioner()<br/>Graph partitioning"]
        Heartbeat["config.heartbeat_sim_period()<br/>Progress updates"]
        Checkpoint["config.checkpoint_*()<br/>Checkpoint settings"]
    end
    
    SimImpl --> StaticConfig
    
    Main --> StaticConfig
    CreateSim --> StaticConfig
    Constructor --> StaticConfig
    Components --> StaticConfig
    
    StaticConfig --> TimeVortexType
    StaticConfig --> NumThreads
    StaticConfig --> Verbose
    StaticConfig --> StopAt
    StaticConfig --> Partitioner
    StaticConfig --> Heartbeat
    StaticConfig --> Checkpoint
```

Access pattern:
```cpp
// Simulation_impl.h:148
static Config config;

// Simulation_impl.cc:314
timeVortex = factory->Create<TimeVortex>(config.timeVortex(), p);

// Simulation_impl.cc:272
runMode(config.runMode())
```

**Sources:** [src/sst/core/simulation_impl.h:148](), [src/sst/core/simulation.cc:271-350]()

## Option Annotations

Options can be annotated to control their behavior across different contexts:

| Annotation | Character | Meaning | Example Use Cases |
|------------|-----------|---------|-------------------|
| Extended Help | 'H' | Option has extended help | Complex options like `--timebase`, `--enable-profiling` |
| SDL Settable | 'S' | Can be set from SDL file | Model-specific options |
| Restart | 'R' | Carries through checkpoint | Core simulation parameters |
| Restart Ignore | 'X' | Ignored on restart command line | Mutually exclusive with restart |

Annotations are defined and checked in multiple places:

```mermaid
graph LR
    subgraph "Annotation Registration"
        AddAnnotation["Config::Config()<br/>addAnnotation()"]
        AnnotationInfo["AnnotationInfo<br/>{char, help}"]
    end
    
    subgraph "Option Registration"
        InsertOptions["insertOptions()"]
        AddOption["addOption(opt, desc,<br/>annotations, def)"]
    end
    
    subgraph "Annotation Usage"
        PrintUsage["printUsage()<br/>Display annotations"]
        MergeCheckpoint["merge_checkpoint_options()<br/>Check 'R' and 'X'"]
        SetFromModel["setOptionFromModel()<br/>Check 'S'"]
    end
    
    AddAnnotation --> AnnotationInfo
    AnnotationInfo --> AddOption
    InsertOptions --> AddOption
    
    AddOption --> PrintUsage
    AddOption --> MergeCheckpoint
    AddOption --> SetFromModel
```

**Sources:** [src/sst/core/config.cc:352-360](), [src/sst/core/config.cc:311-333](), [src/sst/core/configBase.cc:193-239]()

## Key Configuration Categories

### Basic Simulation Options

These control fundamental simulation behavior:

```mermaid
graph TB
    subgraph "Basic Options"
        SDL["configFile_<br/>SDL/JSON model file"]
        Threads["num_threads_<br/>Threads per MPI rank"]
        StopAt["stop_at_<br/>Simulation end time"]
        ExitAfter["exit_after_<br/>Wall time limit"]
        OutputDir["output_directory_<br/>Output file location"]
        Verbose["verbose_<br/>Debug output level"]
    end
    
    subgraph "Model Loading"
        SDL --> ModelGen["SSTModelDescription"]
        ModelGen --> ConfigGraph["ConfigGraph creation"]
    end
    
    subgraph "Thread/Rank Setup"
        Threads --> RankInfo["RankInfo(rank, thread)"]
        RankInfo --> ThreadBarriers["Thread barriers"]
    end
    
    subgraph "Simulation Control"
        StopAt --> StopAction["StopAction inserted<br/>at stop time"]
        ExitAfter --> RealTimeAction["RealTimeAction<br/>wall time check"]
    end
```

**Sources:** [src/sst/core/config.cc:410-456](), [src/sst/core/simulation.cc:352-418]()

### Output and Graph Options

Control how simulation configuration is saved and visualized:

```mermaid
graph LR
    subgraph "Output Formats"
        PythonOut["output_config_graph_<br/>.py format"]
        JSONOut["output_json_<br/>.json format"]
        DotOut["output_dot_<br/>.dot GraphViz format"]
    end
    
    subgraph "Output Modes"
        SerialOut["Serial: Single file"]
        ParallelOut["parallel_output_<br/>Per-rank files"]
    end
    
    subgraph "Output Generators"
        PythonGen["PythonConfigGraphOutput"]
        JSONGen["JSONConfigGraphOutput"]
        DotGen["DotConfigGraphOutput"]
    end
    
    PythonOut --> SerialOut
    PythonOut --> ParallelOut
    JSONOut --> SerialOut
    JSONOut --> ParallelOut
    DotOut --> SerialOut
    
    SerialOut --> PythonGen
    ParallelOut --> PythonGen
    SerialOut --> JSONGen
    ParallelOut --> JSONGen
    SerialOut --> DotGen
```

**Sources:** [src/sst/core/config.cc:458-482](), [src/sst/core/main.cc:257-303]()

### Advanced Options

Control advanced simulation features:

```mermaid
graph TB
    subgraph "Time Management"
        TimeBase["timeBase_<br/>Core time unit<br/>default: 1ps"]
        TimeVortex["timeVortex_<br/>Event queue impl<br/>default: priority_queue"]
    end
    
    subgraph "Parallel Execution"
        Partitioner["partitioner_<br/>Graph partitioning<br/>default: sst.linear"]
        ParallelLoad["parallel_load_<br/>NONE/SINGLE/MULTI"]
        InterthreadLinks["interthread_links_<br/>Direct thread links"]
    end
    
    subgraph "Profiling"
        EnableProfiling["enabled_profiling_<br/>Profiling points"]
        ProfilingOutput["profiling_output_<br/>Profile data file"]
    end
    
    subgraph "Debug"
        RunMode["runMode_<br/>INIT/RUN/BOTH"]
        DebugFile["debugFile_<br/>Debug output file"]
        Interactive["interactive_console_<br/>Interactive mode"]
    end
    
    TimeBase --> TimeLord["TimeLord"]
    TimeVortex --> Factory["Factory::Create<br/>TimeVortex"]
    
    Partitioner --> SSTPartitioner["SSTPartitioner"]
    ParallelLoad --> ModelGen["Model generation"]
    
    EnableProfiling --> ProfileTools["Profile tools"]
    RunMode --> SimPhases["Simulation phases"]
```

**Sources:** [src/sst/core/config.cc:485-537](), [src/sst/core/simulation.cc:302-314]()

### Checkpoint Options

Control simulation checkpointing and restart:

```mermaid
graph TB
    subgraph "Checkpoint Trigger Options"
        WallPeriod["checkpoint_wall_period_<br/>Wall time interval"]
        SimPeriod["checkpoint_sim_period_<br/>Sim time interval"]
        Manual["checkpoint_enable_<br/>Manual checkpoint"]
    end
    
    subgraph "Checkpoint Naming"
        Prefix["checkpoint_prefix_<br/>Base name"]
        NameFormat["checkpoint_name_format_<br/>%p_%n_%t pattern"]
    end
    
    subgraph "Restart"
        LoadCheckpoint["load_from_checkpoint_<br/>Start from checkpoint"]
    end
    
    subgraph "Checkpoint Actions"
        WallPeriod --> RealTimeInterval["RealTimeManager::registerInterval()"]
        SimPeriod --> CheckpointAction["CheckpointAction inserted"]
        Manual --> InteractiveCheckpoint["Interactive checkpoint"]
    end
    
    subgraph "File Structure"
        Prefix --> Directory["<prefix>/<br/>checkpoint directory"]
        NameFormat --> Files["<prefix>_<id>_<time>/<br/>checkpoint files"]
        Directory --> Registry[".sstcpt registry file"]
        Directory --> Globals["_globals.bin"]
        Directory --> Partition["_<rank>_<thread>.bin"]
    end
    
    LoadCheckpoint --> DeserializeConfig["Deserialize Config"]
    DeserializeConfig --> MergeConfig["merge_checkpoint_options()"]
```

The checkpoint system uses format strings with placeholders:
- `%p` - checkpoint prefix
- `%n` - checkpoint number (0, 1, 2, ...)
- `%t` - simulation time in cycles

**Sources:** [src/sst/core/config.cc:584-623](), [src/sst/core/simulation.cc:326-343]()

## Configuration in SDL Files

SDL files (Python or JSON) can set configuration options programmatically:

```mermaid
sequenceDiagram
    participant SDL as SDL File
    participant Model as SSTModelDescription
    participant Config as Config
    participant Graph as ConfigGraph
    
    SDL->>Model: Execute Python/Parse JSON
    Model->>Config: setOptionFromModel(name, value)
    Config->>Config: Check 'S' annotation
    
    alt Option is SDL-settable
        Config->>Config: Parse value with option parser
        Config-->>Model: Success
    else Option not SDL-settable
        Config-->>Model: False (silently ignored)
    end
    
    Model->>Model: insertGlobalParameter(set, key, value)
    Note over Model: Shared parameters for components
    
    Model->>Graph: createConfigGraph()
    Model->>Model: setModelOptions(options)
    Graph-->>Model: ConfigGraph*
```

Python SDL example:
```python
# Python can set options
sst.setProgramOption("timebase", "1ns")
sst.setProgramOption("stopAtCycle", "1000us")

# Access model options
model_opts = sst.getModelOptions()
```

JSON SDL example:
```json
{
  "program_options": {
    "timebase": "1ns",
    "stopAtCycle": "1000us"
  }
}
```

**Sources:** [src/sst/core/model/sstmodel.cc:28-32](), [src/sst/core/model/json/jsonmodel.cc:69-82]()

## Configuration Validation

The configuration system validates options at multiple stages:

```mermaid
graph TB
    subgraph "Parsing Validation"
        GetOpt["getopt_long()<br/>Validates option exists"]
        Parser["Option parser function<br/>Validates value format"]
        CheckArgs["checkArgsAfterParsing()<br/>Cross-option validation"]
    end
    
    subgraph "Usage Validation"
        CheckFile["checkConfigFile()<br/>SDL file exists & readable"]
        CheckParallel["parallel_load check<br/>Validates mode"]
        CheckPartitioner["Partitioner check<br/>Validates element exists"]
    end
    
    subgraph "Value Validation Examples"
        UnitAlgebra["UnitAlgebra validation<br/>Time units: s, Hz<br/>check_unitalgebra_store_string()"]
        WallTime["Wall time validation<br/>Formats: HH:MM:SS, MM:SS, etc.<br/>parseWallTimeToSeconds()"]
        ElementName["Element name validation<br/>Adds 'sst.' prefix if needed<br/>element_name()"]
    end
    
    GetOpt --> Parser
    Parser --> CheckArgs
    CheckArgs --> CheckFile
    CheckFile --> CheckParallel
    CheckParallel --> CheckPartitioner
    
    Parser --> UnitAlgebra
    Parser --> WallTime
    Parser --> ElementName
```

**Sources:** [src/sst/core/config.cc:372-398](), [src/sst/core/configBase.cc:143-190](), [src/sst/core/config.cc:36-73]()

## Extended Help System

Complex options can provide extended help through function callbacks:

```mermaid
graph LR
    subgraph "Option Definition"
        OptDef["OptionDefinition"]
        ExtHelpFunc["ext_help function<br/>Returns help string"]
    end
    
    subgraph "Extended Help Functions"
        TimebaseHelp["ext_help_timebase()<br/>Explains core timebase"]
        ProfilingHelp["ext_help_enable_profiling()<br/>Lists profiling points"]
        SignalsHelp["ext_help_signals()<br/>Signal handler info"]
        CheckpointHelp["ext_help_checkpoint_prefix()<br/>Checkpoint file structure"]
    end
    
    subgraph "User Access"
        HelpOption["--help=OPTION"]
        PrintExtHelp["printExtHelp(option)"]
        SmartFormatter["SmartTextFormatter<br/>Format output"]
    end
    
    OptDef --> ExtHelpFunc
    
    ExtHelpFunc --> TimebaseHelp
    ExtHelpFunc --> ProfilingHelp
    ExtHelpFunc --> SignalsHelp
    ExtHelpFunc --> CheckpointHelp
    
    HelpOption --> PrintExtHelp
    PrintExtHelp --> ExtHelpFunc
    ExtHelpFunc --> SmartFormatter
    SmartFormatter --> User["Formatted help text"]
```

Example usage:
```bash
$ sst --help=timebase
Timebase:

Time in SST core is represented by a 64-bit unsigned integer...
```

**Sources:** [src/sst/core/config.cc:80-281](), [src/sst/core/configBase.cc:387-405]()

---

# Page: Statistics System

# Statistics System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sst/core/statapi/stataccumulator.h](src/sst/core/statapi/stataccumulator.h)
- [src/sst/core/statapi/statbase.cc](src/sst/core/statapi/statbase.cc)
- [src/sst/core/statapi/statbase.h](src/sst/core/statapi/statbase.h)
- [src/sst/core/statapi/statengine.cc](src/sst/core/statapi/statengine.cc)
- [src/sst/core/statapi/statengine.h](src/sst/core/statapi/statengine.h)
- [src/sst/core/statapi/statfieldinfo.cc](src/sst/core/statapi/statfieldinfo.cc)
- [src/sst/core/statapi/statfieldinfo.h](src/sst/core/statapi/statfieldinfo.h)
- [src/sst/core/statapi/stathistogram.h](src/sst/core/statapi/stathistogram.h)
- [src/sst/core/statapi/statnull.h](src/sst/core/statapi/statnull.h)
- [src/sst/core/statapi/statoutput.cc](src/sst/core/statapi/statoutput.cc)
- [src/sst/core/statapi/statoutput.h](src/sst/core/statapi/statoutput.h)
- [src/sst/core/statapi/statoutputcsv.cc](src/sst/core/statapi/statoutputcsv.cc)
- [src/sst/core/statapi/statoutputcsv.h](src/sst/core/statapi/statoutputcsv.h)
- [src/sst/core/statapi/statoutputhdf5.cc](src/sst/core/statapi/statoutputhdf5.cc)
- [src/sst/core/statapi/statoutputhdf5.h](src/sst/core/statapi/statoutputhdf5.h)
- [src/sst/core/statapi/statoutputjson.cc](src/sst/core/statapi/statoutputjson.cc)
- [src/sst/core/statapi/statoutputjson.h](src/sst/core/statapi/statoutputjson.h)
- [src/sst/core/statapi/statoutputtxt.cc](src/sst/core/statapi/statoutputtxt.cc)
- [src/sst/core/statapi/statoutputtxt.h](src/sst/core/statapi/statoutputtxt.h)
- [src/sst/core/statapi/statuniquecount.h](src/sst/core/statapi/statuniquecount.h)

</details>



The Statistics System provides infrastructure for gathering, processing, and outputting statistical data during simulation execution. This system enables components to collect performance metrics, track distributions, and export data in multiple formats with minimal runtime overhead.

## Overview

The Statistics System consists of the `StatisticProcessingEngine` which manages statistic registration, collection timing, and output routing. Components instantiate `Statistic<T>` objects that collect typed data and output through `StatisticOutput` implementations.

**System Data Flow**

```mermaid
flowchart TD
    Component["BaseComponent"]
    Factory["Factory::CreateWithParams"]
    StatEngine["StatisticProcessingEngine"]
    
    Component -->|"registerStatistic(name, params)"| StatEngine
    StatEngine -->|"createStatistic()"| Factory
    Factory -->|"instantiates"| StatisticT["Statistic&lt;T&gt;<br/>(AccumulatorStatistic,<br/>HistogramStatistic, etc.)"]
    
    StatisticT -->|"addData(value)"| StatisticT
    StatisticT -->|"outputStatisticFields()"| StatFieldsOutput["StatisticFieldsOutput"]
    
    StatEngine -->|"manages timing"| ClockHandler["Clock::Handler"]
    StatEngine -->|"routes output"| StatFieldsOutput
    
    StatFieldsOutput -->|"writes to"| OutputImpl["StatisticOutputCSV<br/>StatisticOutputHDF5<br/>StatisticOutputJSON<br/>StatisticOutputTxt"]
    
    ClockHandler -->|"triggers"| StatEngine
```

Sources: [src/sst/core/statapi/statengine.h:54-220](), [src/sst/core/statapi/statbase.h:49-297](), [src/sst/core/statapi/statoutput.h:52-168]()

## Core Architecture

**Class Hierarchy**

```mermaid
classDiagram
    class StatisticBase {
        <<abstract>>
        +enable() disable()
        +resetCollectionCount()
        +incrementCollectionCount()
        +getFullStatName() string
        +isOutputPeriodic() bool
        +getFlagResetCountOnOutput() bool
        #registerOutputFields()*
        #outputStatisticFields()*
        -current_collection_count_
        -collection_count_limit_
        -stat_enabled_
        -registered_collection_mode_
    }
    
    class Statistic~T~ {
        <<template>>
        +addData(T)
        +addDataNTimes(N, T)
        #addData_impl(T)*
        #addData_impl_Ntimes(N, T)*
    }
    
    class AccumulatorStatistic~T~ {
        -m_sum
        -m_sum_sq
        -m_min
        -m_max
        +getSum() getArithmeticMean()
        +getVariance() getStandardDeviation()
    }
    
    class HistogramStatistic~T~ {
        -m_binsMap
        -m_minValue
        -m_binWidth
        -m_numBins
        +getBinCountByBinStart()
    }
    
    class UniqueCountStatistic~T~ {
        -unique_set_
        +getUniqueCount()
    }
    
    class NullStatistic~T~ {
        +addData_impl()
        +isNullStatistic() true
    }
    
    StatisticBase <|-- Statistic~T~
    Statistic~T~ <|-- AccumulatorStatistic~T~
    Statistic~T~ <|-- HistogramStatistic~T~
    Statistic~T~ <|-- UniqueCountStatistic~T~
    Statistic~T~ <|-- NullStatistic~T~
```

Sources: [src/sst/core/statapi/statbase.h:49-297](), [src/sst/core/statapi/stataccumulator.h:44-210](), [src/sst/core/statapi/stathistogram.h:39-373](), [src/sst/core/statapi/statuniquecount.h:31-87](), [src/sst/core/statapi/statnull.h:39-141]()

### StatisticBase

`StatisticBase` [src/sst/core/statapi/statbase.h:49-297]() provides the non-templated base for all statistics. Key responsibilities:

- **Collection control**: `enable()`, `disable()`, collection count management
- **Lifecycle hooks**: `clearStatisticData()`, `resetCollectionCount()`
- **Output interface**: Pure virtual `registerOutputFields()` and `outputStatisticFields()`
- **Mode flags**: Tracks whether statistic is periodic (`registered_collection_mode_`) or event-based
- **Timing metadata**: Stores start/stop times via `getStartAtFactor()`, `getStopAtFactor()`

### Statistic<T>

`Statistic<T>` [src/sst/core/statapi/statbase.h:366-441]() is the templated wrapper that provides type-safe data collection:

```cpp
template <typename T>
void addData(T data) {
    if (isEnabled()) {
        addData_impl(data);  // Call derived implementation
        incrementCollectionCount(1);
    }
}
```

Derived classes override `addData_impl()` to define collection behavior.

### StatisticProcessingEngine

`StatisticProcessingEngine` [src/sst/core/statapi/statengine.h:54-220]() is the central coordinator with these core functions:

| Method | Purpose |
|--------|---------|
| `registerStatisticWithEngine()` | Registers a new statistic, sets up collection timing |
| `addPeriodicBasedStatistic()` | Registers clock handlers for periodic output |
| `addEventBasedStatistic()` | Configures count-based output triggers |
| `handleStatisticEngineClockEvent()` | Clock callback that triggers periodic output |
| `performStatisticOutput()` | Routes statistic data to output objects |
| `getGroupForStatistic()` | Determines which `StatisticGroup` owns a statistic |

The engine maintains:
- `stat_default_groups_`: Map of `SimTime_t` to `StatisticGroup` for different periodic rates
- `stat_groups_`: Vector of user-defined `StatisticGroup` objects
- `start_time_map_`, `stop_time_map_`: Maps for deferred enable/disable
- `stat_outputs_`: Static vector of `StatisticOutput` objects (one per MPI rank)

Sources: [src/sst/core/statapi/statengine.h:54-220](), [src/sst/core/statapi/statengine.cc:37-604]()

### StatisticOutput Hierarchy

```mermaid
classDiagram
    class StatisticOutput {
        <<abstract>>
        +output(stat, endOfSimFlag)*
        +registerStatistic(stat)*
        +acceptsGroups() bool
        #checkOutputParameters()*
        #startOfSimulation()*
        #endOfSimulation()*
        -m_outputParameters
    }
    
    class StatisticFieldsOutput {
        +registerField~T~(fieldName) handle
        +outputField(handle, data)*
        #implStartOutputEntries()*
        #implStopOutputEntries()*
        -m_outputFieldInfoArray
        -m_outputFieldNameMap
        -m_highestFieldHandle
    }
    
    class StatisticOutputHDF5 {
        -m_hFile H5::H5File*
        -m_statistics map
        -m_statGroups map
        +acceptsGroups() true
    }
    
    class StatisticOutputCSV {
        -m_hFile FILE*
        -m_OutputBufferArray
        -m_Separator
    }
    
    class StatisticOutputTxt {
        -m_hFile FILE*
        -m_outputBuffer
    }
    
    class StatisticOutputJSON {
        -m_hFile FILE*
        -m_curIndentLevel
    }
    
    StatisticOutput <|-- StatisticFieldsOutput
    StatisticFieldsOutput <|-- StatisticOutputHDF5
    StatisticFieldsOutput <|-- StatisticOutputCSV
    StatisticFieldsOutput <|-- StatisticOutputTxt
    StatisticFieldsOutput <|-- StatisticOutputJSON
```

`StatisticFieldsOutput` [src/sst/core/statapi/statoutput.h:170-317]() implements field-based output where statistics register named fields that are individually output. The field registration system assigns each field a `fieldHandle_t` (int32_t) used for efficient lookups during output.

Sources: [src/sst/core/statapi/statoutput.h:52-322](), [src/sst/core/statapi/statoutputhdf5.h:36-264](), [src/sst/core/statapi/statoutputcsv.h:33-136](), [src/sst/core/statapi/statoutputtxt.h:27-281](), [src/sst/core/statapi/statoutputjson.h:28-130]()

## Registration and Collection

### Registration Flow

**Component Registration Sequence**

```mermaid
sequenceDiagram
    participant Comp as "BaseComponent"
    participant Engine as "StatisticProcessingEngine"
    participant Factory as "Factory"
    participant Stat as "Statistic&lt;T&gt;"
    participant Output as "StatisticFieldsOutput"
    
    Comp->>Engine: registerStatistic&lt;T&gt;(name, subId, params)
    Engine->>Engine: createStatistic&lt;T&gt;()
    Engine->>Factory: CreateWithParams&lt;Statistic&lt;T&gt;&gt;(type, params)
    Factory-->>Engine: stat instance
    
    Engine->>Engine: registerStatisticWithEngine(stat, params)
    
    alt Periodic mode (rate="100ns")
        Engine->>Engine: addPeriodicBasedStatistic(factor, stat)
        Engine->>Engine: registerClock(factor, handler)
    else Event mode (rate="1000")
        Engine->>Engine: addEventBasedStatistic(count, stat)
        Engine->>Stat: setCollectionCountLimit(count)
    end
    
    Engine->>Output: registerStatistic(stat)
    Output->>Output: startRegisterFields(stat)
    Output->>Stat: registerOutputFields(statOutput)
    Stat->>Output: registerField&lt;T&gt;(fieldName)
    Output-->>Stat: fieldHandle
    Output->>Output: stopRegisterFields()
```

Sources: [src/sst/core/statapi/statengine.cc:107-206](), [src/sst/core/statapi/statengine.cc:346-391]()

### Collection Modes

Statistics operate in two collection modes determined by the `rate` parameter:

| Mode | Rate Parameter | Behavior | Implementation |
|------|---------------|----------|----------------|
| **Periodic** | `"Xns"`, `"Xus"`, `"Xms"`, `"Xs"`, `"Xhz"` | Output at regular simulation time intervals | `addPeriodicBasedStatistic()` registers `Clock::Handler2` callback |
| **Event-based** | `"X"` (integer), `"Xevent"` | Output after X calls to `addData()` | `checkEventForOutput()` called in `incrementCollectionCount()` |

The mode is stored in `StatisticBase::registered_collection_mode_` (true = periodic, false = event).

**Periodic Mode Clock Registration** [src/sst/core/statapi/statengine.cc:346-375]():
```
stat_default_groups_[factor] created if not exists
Clock::Handler registered with priority STATISTICCLOCKPRIORITY
Handler calls handleStatisticEngineClockEvent(cycle, factor)
```

**Event Mode Counting** [src/sst/core/statapi/statbase.cc:84-110]():
```
incrementCollectionCount() increments counters
checkEventForOutput() checks output_collection_count_ >= collection_count_limit_
If threshold met, calls StatEngine::performStatisticOutput(this)
```

Sources: [src/sst/core/statapi/statengine.cc:136-169](), [src/sst/core/statapi/statbase.cc:133-141]()

### Built-in Statistic Types

**AccumulatorStatistic<T>**

Maintains running statistics: sum, sum squared, min, max, count.

Output fields [src/sst/core/statapi/stataccumulator.h:172-195]():
- `Sum`: Total sum of values
- `SumSQ`: Sum of squared values  
- `Count`: Number of data points
- `Min`: Minimum value seen
- `Max`: Maximum value seen

Derived metrics: `getArithmeticMean()`, `getVariance()`, `getStandardDeviation()`

**HistogramStatistic<T>**

Bins data into buckets of fixed width.

Parameters [src/sst/core/statapi/stathistogram.h:52-57]():
- `minvalue`: Minimum bin start value (default: 0)
- `binwidth`: Width of each bin (default: 5000)
- `numbins`: Number of bins (default: 100)
- `includeoutofbounds`: Track values outside range (default: true)
- `dumpbinsonoutput`: Output bin ranges with counts (default: true)

Storage: `std::map<BinDataType, CountType> m_binsMap`

**UniqueCountStatistic<T>**

Counts distinct values using `std::set<T>`.

Output field [src/sst/core/statapi/statuniquecount.h:74-81]():
- `UniqueItems`: Size of the unique set

**NullStatistic<T>**

No-op implementation returned when statistics are disabled. All methods are empty stubs.

**CustomStatistic (Statistic<void>)**

Base for user-defined statistics that don't use the standard `addData()` interface. Must override `registerOutputFields()` and `outputStatisticFields()` directly.

Sources: [src/sst/core/statapi/stataccumulator.h:44-210](), [src/sst/core/statapi/stathistogram.h:39-373](), [src/sst/core/statapi/statuniquecount.h:31-87](), [src/sst/core/statapi/statnull.h:39-141](), [src/sst/core/statapi/statbase.h:447-482]()

## Processing Engine Operation

### Engine Lifecycle

**Initialization and Execution Phases**

```mermaid
flowchart TD
    Setup["static_setup(stats_config)<br/>Create StatisticOutput objects"]
    Setup --> EngineSetup["setup(stats_config)<br/>Per-thread engine setup"]
    EngineSetup --> CompInit["Component initialization<br/>registerStatistic() calls"]
    CompInit --> Finalize["finalizeInitialization()<br/>Register group clocks"]
    
    Finalize --> StartSim["stat_outputs_simulation_start()<br/>Open output files"]
    StartSim --> SimLoop["Simulation Loop"]
    
    subgraph "Runtime Collection"
        SimLoop --> ClockTick["Clock tick at factor F"]
        ClockTick --> HandleClock["handleStatisticEngineClockEvent(cycle, F)"]
        HandleClock --> OutputLoop["For each stat in stat_default_groups_[F]"]
        OutputLoop --> PerformOutput["performStatisticOutputImpl(stat, false)"]
        
        SimLoop --> AddData["Component calls stat->addData(value)"]
        AddData --> CheckEvent["checkEventForOutput()"]
        CheckEvent -->|"count >= limit"| PerformOutput
    end
    
    PerformOutput --> SimLoop
    
    SimLoop --> EndSim["endOfSimulation()"]
    EndSim --> FinalOutput["Output all stats with endOfSimFlag=true"]
    FinalOutput --> CloseOutputs["stat_outputs_simulation_end()"]
```

Sources: [src/sst/core/statapi/statengine.cc:46-104](), [src/sst/core/statapi/statengine.cc:249-284]()

### Clock-Based Processing

For periodic statistics, the engine registers clock handlers that fire at specified intervals:

[src/sst/core/statapi/statengine.cc:346-375]():
```
If stat_default_groups_[factor] doesn't exist:
    Create new StatisticGroup with output_freq = factor
    Create Clock::Handler2 callback
    Register with simulation at priority STATISTICCLOCKPRIORITY
    
Add statistic to stat_default_groups_[factor].stats
Set stat->setOutputRateFlag()
```

When the clock fires [src/sst/core/statapi/statengine.cc:549-559]():
```
handleStatisticEngineClockEvent(cycle, time_factor):
    For each stat in stat_default_groups_[time_factor].stats:
        performStatisticOutputImpl(stat, false)
    return false  // Keep clock running
```

### Output Processing

**Output Execution Path**

```mermaid
sequenceDiagram
    participant Engine as "StatisticProcessingEngine"
    participant Stat as "StatisticBase"
    participant Output as "StatisticFieldsOutput"
    
    Engine->>Engine: performStatisticOutputImpl(stat, endOfSim)
    Engine->>Output: output(stat, endOfSim)
    Output->>Output: lock()
    Output->>Output: startOutputEntries(stat)
    Output->>Output: implStartOutputEntries(stat)
    
    Output->>Stat: outputStatisticFields(output, endOfSim)
    
    loop For each field
        Stat->>Output: outputField(fieldHandle, data)
        Output->>Output: Store/write data
    end
    
    Output->>Output: implStopOutputEntries()
    Output->>Output: stopOutputEntries()
    Output->>Output: unlock()
    
    alt !endOfSim && getFlagResetCountOnOutput()
        Engine->>Stat: resetCollectionCount()
    end
    
    alt !endOfSim && getFlagClearDataOnOutput()
        Engine->>Stat: clearStatisticData()
    end
```

Sources: [src/sst/core/statapi/statengine.cc:485-505](), [src/sst/core/statapi/statoutput.cc:213-220]()

### Start/Stop Time Management

Statistics can be deferred or halted using OneShot handlers:

**Start Time** [src/sst/core/statapi/statengine.cc:394-422]():
- If `startat` parameter set and time > current cycle:
  - Register OneShot handler via `one_shot_manager_.registerAbsoluteHandler()`
  - Add stat to `start_time_map_[factor]`
  - Call `stat->disable()` and `stat->setStartAtFlag()`
  - When OneShot fires: call `stat->enable()` and `stat->unsetStartAtFlag()`

**Stop Time** [src/sst/core/statapi/statengine.cc:436-462]():
- If `stopat` parameter set:
  - Register OneShot handler
  - Add stat to `stop_time_map_[factor]`
  - Call `stat->setStopAtFlag()`
  - When OneShot fires: call `stat->disable()` and `stat->unsetStopAtFlag()`

Sources: [src/sst/core/statapi/statengine.cc:394-462](), [src/sst/core/statapi/statengine.cc:569-592]()

## Output Format Implementations

### StatisticOutput Base Classes

**StatisticOutput** [src/sst/core/statapi/statoutput.h:52-168]() defines the abstract interface:
- `checkOutputParameters()`: Validate configuration
- `startOfSimulation()`, `endOfSimulation()`: Lifecycle hooks
- `output(StatisticBase*, endOfSimFlag)`: Pure virtual output method
- `acceptsGroups()`: Returns true if supports `StatisticGroup` output

**StatisticFieldsOutput** [src/sst/core/statapi/statoutput.h:170-317]() extends with field-based interface:
- `registerField<T>(fieldName)`: Returns `fieldHandle_t` for subsequent use
- `outputField(fieldHandle, data)`: Type-overloaded for int32, uint32, int64, uint64, float, double
- `implStartOutputEntries()`, `implStopOutputEntries()`: Derived class hooks
- Maintains `m_outputFieldInfoArray` (vector) and `m_outputFieldNameMap` (map) for field tracking

### CSV Output (StatisticOutputCSV)

**Configuration** [src/sst/core/statapi/statoutputcsv.h:45-51]():
```
separator: Field delimiter (default: ", ")
filepath: Output file path (default: "StatisticOutput.csv")
outputtopheader: Print column headers (default: true)
outputsimtime: Include simulation cycle (default: true)
outputrank: Include MPI rank (default: true)
compressed: Use gzip compression if HAVE_LIBZ defined (default: false)
```

**Output Format**:
```
ComponentName, StatisticName, StatisticSubId, StatisticType, SimTime, Rank, Field1, Field2, ...
comp0, latency, , Accumulator, 1000, 0, 5, 25, 1, 1, 5
```

**Implementation Details** [src/sst/core/statapi/statoutputcsv.cc:136-189]():
- Uses `m_OutputBufferArray` to accumulate field values
- Writes entire row in `implStopOutputEntries()`
- Supports rank-specific filenames: `filepath_RANK.csv`

### TXT Output (StatisticOutputTxt, StatisticOutputConsole)

**Inline Format** (outputinlineheader=true):
```
component0.stat0 : Accumulator : SimTime = 1000; Rank = 0; Sum.u64 = 500; Count.u64 = 10;
```

**Configuration** [src/sst/core/statapi/statoutputtxt.h:159-166]():
```
outputtopheader: Header at file start (default: false for TXT, false for Console)
outputinlineheader: Field names with each entry (default: true)
outputsimtime: Include cycle time (default: true for TXT, false for Console)
outputrank: Include MPI rank (default: true for TXT, false for Console)
compressed: Use gzip (default: false)
```

Console output writes to stdout; TXT writes to file.

### JSON Output (StatisticOutputJSON)

**Hierarchical Format** [src/sst/core/statapi/statoutputjson.cc:56-96]():
```json
{
  "rank": 0,
  "components": [
    {
      "name": "component0",
      "simtime": 1000,
      "statistics": [
        { "stat": "latency", "values": [5, 25, 1, 1, 5] },
        { "stat": "bandwidth", "values": [1000, 1000000, ...] }
      ]
    }
  ]
}
```

Groups statistics by component for structured access.

### HDF5 Output (StatisticOutputHDF5)

**Configuration** [src/sst/core/statapi/statoutputhdf5.h:47-49]():
```
filepath: HDF5 file path (default: "./StatisticOutput.h5")
```

**HDF5 Structure** [src/sst/core/statapi/statoutputhdf5.cc:283-321]():
```
/ComponentName/StatName[/StatSubId] -> Dataset with fields as columns
/ComponentName/StatName[/StatSubId] -> Compound type with registered fields

For groups:
/GroupName/components/ids          -> Component IDs
/GroupName/components/names        -> Component names  
/GroupName/components/coord_x/y/z  -> Coordinates
/GroupName/timestamps              -> Cycle times
/GroupName/StatName[/StatSubId]    -> 2D dataset [components x time]
```

**StatisticInfo Class** [src/sst/core/statapi/statoutputhdf5.h:157-192]():
- Manages per-statistic HDF5 dataset
- Uses `H5::CompType` for compound field types
- Stores `indexMap` for field handle to index mapping
- Extends dataset with `dataset->extend()` for each entry

**GroupInfo Class** [src/sst/core/statapi/statoutputhdf5.h:194-251]():
- Manages statistics within a `StatisticGroup`
- Creates 2D datasets with component dimension
- Stores component metadata arrays separately

Supports dynamic registration if data is appended during runtime.

Sources: [src/sst/core/statapi/statoutputcsv.h:33-136](), [src/sst/core/statapi/statoutputtxt.h:27-281](), [src/sst/core/statapi/statoutputjson.h:28-130](), [src/sst/core/statapi/statoutputhdf5.h:36-264]()

## Field Type System

### Field Type Registration

The field type system uses static registration to map C++ types to type identifiers.

**Type Registration Mechanism**

```mermaid
classDiagram
    class StatisticFieldTypeBase {
        <<abstract>>
        +fieldName() string
        +shortName() string
        +getField(fieldType_t) StatisticFieldTypeBase*
        +getField(shortName) fieldType_t
        #addField(id, base)
        -fields_ map~fieldType_t, base~
        -enum_counter_ fieldType_t
    }
    
    class StatisticFieldType~T~ {
        -field_enum_ fieldType_t
        -field_name_ string
        -short_name_ string
        +id() fieldType_t
        +getFieldName() string
        +getShortName() string
    }
    
    class StatisticFieldInfo {
        -stat_name_ string
        -field_name_ string
        -field_type_ fieldType_t
        -field_handle_ fieldHandle_t
        +getFieldUniqueName() string
        +getFieldHandle() fieldHandle_t
    }
    
    StatisticFieldTypeBase <|-- StatisticFieldType~T~
    StatisticFieldInfo --> StatisticFieldTypeBase : "queries"
```

Sources: [src/sst/core/statapi/statfieldinfo.h:31-96](), [src/sst/core/statapi/statfieldinfo.h:98-162]()

**Built-in Type Registration** [src/sst/core/statapi/statfieldinfo.cc:99-105]():
```cpp
static StatisticFieldType<int32_t>  int32_register("int32_t", "i32");
static StatisticFieldType<int64_t>  int64_register("int64_t", "i64");
static StatisticFieldType<uint32_t> uint32_register("uint32_t", "u32");
static StatisticFieldType<uint64_t> uint64_register("uint64_t", "u64");
static StatisticFieldType<float>    float_register("float", "f32");
static StatisticFieldType<double>   double_register("double", "f64");
```

Each static object:
1. Allocates a unique `field_enum_` via `allocateFieldEnum()` (increments `enum_counter_`)
2. Registers itself with `addField(field_enum_, this)` into static `fields_` map

### Field Registration Flow

**Field Handle Assignment**

```mermaid
sequenceDiagram
    participant Stat as "Statistic&lt;T&gt;"
    participant Output as "StatisticFieldsOutput"
    participant FieldInfo as "StatisticFieldInfo"
    
    Stat->>Output: registerField&lt;uint64_t&gt;("Count")
    Output->>Output: getFieldTypeFromTemplate&lt;uint64_t&gt;()
    Output->>Output: addFieldToLists("Count", fieldType)
    Output->>FieldInfo: new StatisticFieldInfo(statName, "Count", fieldType)
    
    alt Field already registered
        Output->>Output: Find in m_outputFieldNameMap
        Output-->>Stat: Return existing fieldHandle
    else New field
        Output->>Output: m_outputFieldInfoArray.push_back(fieldInfo)
        Output->>Output: m_outputFieldNameMap[uniqueName] = index
        Output->>Output: generateFieldHandle(fieldInfo)
        Output->>FieldInfo: setFieldHandle(m_highestFieldHandle++)
        Output-->>Stat: Return new fieldHandle
    end
```

Sources: [src/sst/core/statapi/statoutput.cc:122-157]()

**StatisticFieldInfo** [src/sst/core/statapi/statfieldinfo.h:98-162]() tracks:
- `stat_name_`: Name of owning statistic
- `field_name_`: Field name (e.g., "Sum", "Count")
- `field_type_`: Type ID from `StatisticFieldType<T>::id()`
- `field_handle_`: Unique handle assigned by output system

**getFieldUniqueName()** [src/sst/core/statapi/statfieldinfo.cc:42-48]() creates composite key:
```
fieldName + "." + std::to_string(fieldType)
```

This allows the same field name to be reused with different types across statistics.

### Type Utilities

**Template Helpers** [src/sst/core/statapi/statfieldinfo.h:148-152]():
```cpp
template <typename T>
static fieldType_t getFieldTypeFromTemplate() {
    return StatisticFieldType<T>::id();
}
```

Used in `registerField<T>()` to get type ID from template parameter.

**Type Name Accessors** [src/sst/core/statapi/statfieldinfo.h:138-146]():
```cpp
static const char* getFieldTypeShortName(fieldType_t type) {
    return StatisticFieldTypeBase::getField(type)->shortName();
}

static const char* getFieldTypeFullName(fieldType_t type) {
    return StatisticFieldTypeBase::getField(type)->fieldName();
}
```

Used by output implementations to format field identifiers.

Sources: [src/sst/core/statapi/statfieldinfo.h:31-162](), [src/sst/core/statapi/statfieldinfo.cc:23-106]()

## StatisticGroup System

`StatisticGroup` [src/sst/core/statapi/statgroup.h:25-103]() enables batch processing of statistics from multiple components.

**StatisticGroup Structure**

```mermaid
classDiagram
    class StatisticGroup {
        +name string
        +output_freq SimTime_t
        +output StatisticOutput*
        +components vector~ComponentId_t~
        +stats vector~StatisticBase*~
        +is_default bool
        +addStatistic(stat)
        +claimsStatistic(stat) bool
    }
    
    class ConfigStatGroup {
        +name string
        +output string
        +frequency UnitAlgebra
        +components set~ComponentId_t~
        +statMap map~string, Params~
    }
    
    class StatisticProcessingEngine {
        -stat_default_groups_ map~SimTime_t, StatisticGroup~
        -stat_groups_ vector~StatisticGroup~
        +getGroupForStatistic(stat) StatisticGroup&
        +handleGroupClockEvent(cycle, group)
    }
    
    ConfigStatGroup --> StatisticGroup : "constructs from"
    StatisticProcessingEngine --> StatisticGroup : "manages"
    StatisticGroup --> "1..*" StatisticBase : "contains"
```

Sources: [src/sst/core/statapi/statgroup.h:25-103](), [src/sst/core/statapi/statengine.h:214-216]()

### Default vs. User-Defined Groups

**Default Groups** (`is_default = true`):
- Created automatically by engine
- Keyed by `output_freq` (SimTime_t) in `stat_default_groups_` map
- Used for statistics not assigned to a named group
- Group at factor 0 holds event-based and end-of-sim statistics

**User-Defined Groups** (`is_default = false`):
- Created from `ConfigStatGroup` during setup [src/sst/core/statapi/statengine.cc:73-85]()
- Stored in `stat_groups_` vector
- Have explicit component membership and statistic mappings
- Support custom output frequencies and output objects

### Group Assignment

**Group Selection Logic** [src/sst/core/statapi/statengine.cc:334-343]():
```cpp
StatisticGroup& getGroupForStatistic(const StatisticBase* stat) const {
    // Check user-defined groups first
    for (auto& group : stat_groups_) {
        if (group.claimsStatistic(stat)) {
            return const_cast<StatisticGroup&>(group);
        }
    }
    // Fall back to default group for factor 0
    return const_cast<StatisticGroup&>(stat_default_groups_.at(0));
}
```

**claimsStatistic() Logic** [src/sst/core/statapi/statgroup.cc:30-47]():
- Check if stat's component is in `components` list
- Check if stat's name matches entry in `statMap`
- Both conditions must be true

### Group Output Processing

**Group Registration** [src/sst/core/statapi/statengine.cc:249-262]():
```
For each StatisticGroup in stat_groups_:
    Call group.output->registerGroup(group)
    If group.output_freq != 0:
        Register Clock::Handler for handleGroupClockEvent(cycle, group*)
```

**Group Clock Handler** [src/sst/core/statapi/statengine.cc:561-566]():
```cpp
bool handleGroupClockEvent(Cycle_t cycle, StatisticGroup* group) {
    performStatisticGroupOutputImpl(*group, false);
    return false;  // Continue clock
}
```

**Group Output** [src/sst/core/statapi/statengine.cc:508-531]():
```
performStatisticGroupOutputImpl(group, endOfSimFlag):
    Call group.output->outputGroup(group, endOfSimFlag)
    For each stat in group:
        If getFlagResetCountOnOutput(): resetCollectionCount()
        If getFlagClearDataOnOutput(): clearStatisticData()
```

The output object's `outputGroup()` [src/sst/core/statapi/statoutput.cc:46-65]() calls:
1. `startOutputGroup(group)`
2. For each stat: `output(stat, endOfSimFlag)`
3. `stopOutputGroup()`

### HDF5 Group Support

`StatisticOutputHDF5` [src/sst/core/statapi/statoutputhdf5.cc:92-107]() has special group handling:

**Group Directory Structure**:
```
/GroupName/components/       -> Component metadata
/GroupName/timestamps        -> Array of cycle times
/GroupName/StatName[/SubId]  -> 2D dataset [components × time]
```

All statistics in the group share the same timestamp array, enabling efficient time-series analysis.

Sources: [src/sst/core/statapi/statgroup.h:25-103](), [src/sst/core/statapi/statgroup.cc:20-130](), [src/sst/core/statapi/statengine.cc:73-85](), [src/sst/core/statapi/statoutputhdf5.cc:92-107]()

## Advanced Features

### Start and Stop Times

Statistics can be configured to automatically start and stop collection at specific simulation times, using the `startat` and `stopat` parameters.

Sources: [src/sst/core/statapi/statbase.cc:56-86](), [src/sst/core/statapi/statengine.cc:350-416]()

### Collection Count Limits

For count-based statistics, the system supports setting collection count limits that trigger output after a certain number of data points have been collected.

Sources: [src/sst/core/statapi/statbase.cc:155-160](), [src/sst/core/statapi/statengine.cc:333-346]()

### Reset on Output

Statistics can be configured to reset their data after output, enabling the analysis of data changes between output intervals.

Sources: [src/sst/core/statapi/statbase.h:86-86](), [src/sst/core/statapi/statengine.cc:441-451]()

## Conclusion

The SST Statistics System provides a flexible and powerful framework for collecting, analyzing, and outputting statistical data during simulations. Its modular design supports various collection modes, statistic types, and output formats, allowing users to customize the system to their specific needs.

By understanding the architecture and components of the Statistics System, users can effectively configure and utilize statistics in their simulations to gain valuable insights into component behavior and performance.

---

# Page: Factory and Element Loading

# Factory and Element Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sst/core/elemLoader.cc](src/sst/core/elemLoader.cc)
- [src/sst/core/elemLoader.h](src/sst/core/elemLoader.h)
- [src/sst/core/factory.cc](src/sst/core/factory.cc)
- [src/sst/core/factory.h](src/sst/core/factory.h)
- [src/sst/core/sstinfo.cc](src/sst/core/sstinfo.cc)
- [src/sst/core/sstinfo.h](src/sst/core/sstinfo.h)
- [src/sst/core/warnmacros.h](src/sst/core/warnmacros.h)

</details>



## Purpose and Scope

The Factory and Element Loading system provides the infrastructure for dynamically loading and instantiating simulation elements from shared libraries at runtime. This system enables SST-Core to discover, load, and create instances of Components, SubComponents, Modules, Partitioners, and other element types without requiring compile-time knowledge of all available elements.

This page covers the `Factory` singleton, the `ElemLoader` library loading mechanism, and the ELI (Element Library Interface) system consisting of `InfoDatabase` and `BuilderDatabase`. For information on how elements register themselves using ELI macros, see [Element Library Interface (ELI)](#5.2). For component instantiation and lifecycle, see [Component System](#2.2).

Sources: [src/sst/core/factory.h:50-362](), [src/sst/core/elemLoader.h:22-59]()

## System Architecture

The Factory and Element Loading system consists of three main subsystems that work together to enable dynamic element instantiation:

```mermaid
graph TB
    subgraph "Client Code"
        SimImpl["Simulation_impl<br/>Component Creation"]
        ConfigGraph["ConfigGraph<br/>Model Definition"]
    end
    
    subgraph "Factory Singleton"
        FactoryAPI["Factory<br/>Creation API"]
        LoadedLibs["loaded_libraries<br/>set&lt;string&gt;"]
        ParseName["parseLoadName()<br/>Split lib.element"]
    end
    
    subgraph "Library Loading"
        ElemLoader["ElemLoader<br/>Shared Library Loader"]
        SearchPaths["searchPaths<br/>Colon-separated dirs"]
        dlopen["dlopen()<br/>RTLD_LAZY | RTLD_GLOBAL"]
    end
    
    subgraph "ELI Database System"
        InfoDB["ELI::InfoDatabase<br/>Element Metadata"]
        BuilderDB["ELI::BuilderDatabase<br/>Factory Functions"]
        LoadedLibsELI["ELI::LoadedLibraries<br/>Registration Tracking"]
    end
    
    subgraph "Element Libraries"
        LibSO["libElementName.so<br/>Shared Library"]
        StaticInit["Static Initializers<br/>ELI Registration"]
    end
    
    SimImpl --> FactoryAPI
    ConfigGraph --> FactoryAPI
    
    FactoryAPI --> ParseName
    FactoryAPI --> ElemLoader
    FactoryAPI --> InfoDB
    FactoryAPI --> BuilderDB
    FactoryAPI --> LoadedLibs
    
    ElemLoader --> SearchPaths
    ElemLoader --> dlopen
    ElemLoader --> LibSO
    
    dlopen --> LibSO
    LibSO --> StaticInit
    StaticInit --> InfoDB
    StaticInit --> BuilderDB
    StaticInit --> LoadedLibsELI
    
    FactoryAPI -.query.-> LoadedLibsELI
```

**Architecture Overview**: The `Factory` singleton provides the public API for creating elements. When a library is needed, `Factory` delegates to `ElemLoader` which searches configured paths and uses `dlopen()` to load the shared library. The library's static initializers register element metadata and factory functions into the ELI database. `Factory` then queries the ELI system to validate types and invoke the appropriate builder functions.

Sources: [src/sst/core/factory.h:54-362](), [src/sst/core/factory.cc:50-726](), [src/sst/core/elemLoader.h:23-59]()

## Factory Singleton

### Factory Initialization

The `Factory` class is a singleton created during SST initialization with configured library search paths:

```mermaid
graph LR
    main["main()"] --> createFactory["Factory::createFactory(searchPaths)"]
    createFactory --> Constructor["Factory(searchPaths)"]
    Constructor --> NewLoader["new ElemLoader(searchPaths)"]
    Constructor --> InitSet["loaded_libraries.insert('sst')"]
    createFactory --> SetInstance["Factory::instance = factory"]
    
    GetFactory["Factory::getFactory()"] --> ReturnInstance["return Factory::instance"]
```

**Factory Creation Flow**: The singleton is created once with search paths. The `sst` library is pre-registered as it's built into the executable.

Sources: [src/sst/core/factory.cc:53-68](), [src/sst/core/factory.h:57-59]()

### Element Name Parsing

Element types are specified as `library.elementname` strings that must be parsed before loading:

| Method | Purpose | Return Value |
|--------|---------|--------------|
| `parseLoadName(wholename)` | Splits "lib.element" string | `pair<string, string>` (library, element) |
| `requireLibrary(elemlib)` | Ensures library is loaded | void (throws on failure) |
| `findLibrary(elemlib)` | Searches and loads library | `bool` (success/failure) |
| `loadLibrary(name)` | Low-level library loading | `bool` (success/failure) |

Sources: [src/sst/core/factory.cc:656-693](), [src/sst/core/factory.h:356]()

### Creation Methods

The `Factory` provides multiple template-based creation methods for different element types:

```mermaid
graph TB
    subgraph "Type-Specific Methods"
        CreateComponent["CreateComponent(id, type, params)<br/>→ Component*"]
        CreatePartitioner["CreatePartitioner(name, ranks...)<br/>→ SSTPartitioner*"]
    end
    
    subgraph "Generic Creation Templates"
        Create["Create&lt;Base&gt;(type, args...)<br/>→ Base*"]
        CreateWithParams["CreateWithParams&lt;Base&gt;(type, params, args...)<br/>→ Base*"]
        CreateStatistic["CreateStatistic&lt;T&gt;(type, comp, name...)<br/>→ Statistic&lt;T&gt;*"]
    end
    
    subgraph "Internal Flow"
        ParseName["parseLoadName(type)"]
        RequireLib["requireLibrary(elemlib)"]
        QueryInfo["InfoDB::getLibrary&lt;Base&gt;(elemlib)"]
        QueryBuilder["BuilderDB::getBuilder(elem)"]
        Invoke["fact→create(args...)"]
    end
    
    CreateComponent --> ParseName
    Create --> ParseName
    CreateWithParams --> ParseName
    CreateStatistic --> ParseName
    CreatePartitioner --> ParseName
    
    ParseName --> RequireLib
    RequireLib --> QueryInfo
    QueryInfo --> QueryBuilder
    QueryBuilder --> Invoke
```

**Creation Method Hierarchy**: Type-specific methods provide convenience wrappers, while generic templates support any element type. All paths converge on the same internal flow: parse name, ensure library loaded, query ELI databases, invoke builder.

Sources: [src/sst/core/factory.cc:214-270](), [src/sst/core/factory.h:80-270]()

### Component Creation Example

The component creation flow demonstrates parameter validation and allowed-key management:

```mermaid
sequenceDiagram
    participant Client
    participant Factory
    participant ElemLoader
    participant InfoDB
    participant BuilderDB
    participant Component
    
    Client->>Factory: CreateComponent(id, "lib.comp", params)
    Factory->>Factory: parseLoadName("lib.comp")
    Factory->>Factory: requireLibrary("lib")
    Factory->>ElemLoader: loadLibrary("lib", err_os)
    ElemLoader-->>Factory: library loaded
    
    Factory->>InfoDB: getLibrary<Component>("lib")
    InfoDB-->>Factory: lib info
    Factory->>InfoDB: getInfo("comp")
    InfoDB-->>Factory: component info
    
    Factory->>Factory: params.pushAllowedKeys(info→getParamNames())
    
    Factory->>BuilderDB: getBuilderLibrary("lib")
    BuilderDB-->>Factory: builder lib
    Factory->>BuilderDB: getBuilder("comp")
    BuilderDB-->>Factory: factory function
    
    Factory->>Component: fact→create(id, params)
    Component-->>Factory: component instance
    
    Factory->>Factory: params.popAllowedKeys()
    Factory-->>Client: component*
```

**Component Creation Sequence**: The Factory validates the component type exists in the ELI `InfoDatabase`, pushes allowed parameter keys onto the `Params` object for validation, retrieves the builder from `BuilderDatabase`, and invokes it to create the component instance.

Sources: [src/sst/core/factory.cc:214-250](), [src/sst/core/factory.h:80-86]()

## Element Library Loading

### ElemLoader Class

The `ElemLoader` class encapsulates cross-platform shared library loading with sophisticated search path handling:

```mermaid
graph TB
    subgraph "ElemLoader State"
        SearchPaths["searchPaths<br/>string"]
        Verbose["verbose<br/>bool from SST_CORE_DL_VERBOSE"]
        BindPolicy["bindPolicy<br/>int from SST_CORE_DL_BIND_POLICY"]
    end
    
    subgraph "Loading Process"
        LoadLibrary["loadLibrary(elemlib, err_os)"]
        SplitPath["splitPath(searchPaths)<br/>→ vector&lt;string&gt;"]
        TryPaths["For each path"]
        BuildPath["snprintf(path/lib%s.so)"]
        DLOpen["dlopen(full_path, bindPolicy)"]
        CheckELI["ELI::LoadedLibraries::isLoaded(lib)"]
        ValidateNames["checkForValidParamNames()<br/>checkForValidPortNames()<br/>checkForValidSlotNames()"]
    end
    
    LoadLibrary --> SplitPath
    SplitPath --> TryPaths
    TryPaths --> BuildPath
    BuildPath --> DLOpen
    DLOpen --> CheckELI
    CheckELI --> ValidateNames
```

**ElemLoader Loading Flow**: Search paths are split and each directory is tried sequentially. The library name is prefixed with "lib" and suffixed with ".so" (or ".dylib" on macOS). After successful loading, the loader validates parameter, port, and slot names.

Sources: [src/sst/core/elemLoader.cc:125-294](), [src/sst/core/elemLoader.h:23-59]()

### Search Path Configuration

Library search paths are specified as colon-separated directory lists:

| Configuration Method | Priority | Source |
|---------------------|----------|--------|
| Command-line `--add-lib-path` | Highest | Runtime argument |
| Environment `SST_LIB_PATH` | Medium | Shell environment |
| Config file `sstsimulator.conf` | Low | Installation config |
| Default install path | Lowest | Compiled-in default |

The paths are concatenated and passed to `Factory` and `ElemLoader` during initialization.

Sources: [src/sst/core/elemLoader.cc:109-123](), [src/sst/core/factory.cc:75-80]()

### Platform-Specific Loading

The loader handles platform differences in shared library loading:

```mermaid
graph TB
    LoadAttempt["loadLibrary(elemlib)"]
    TryPath["Try path"]
    
    subgraph "Linux/Unix"
        TrySO["Try lib%s.so"]
        DLOpenSO["dlopen(path, RTLD_LAZY|RTLD_GLOBAL)"]
    end
    
    subgraph "macOS"
        TrySOmac["Try lib%s.so"]
        DLOpenSOmac["dlopen(path, bindPolicy)"]
        CheckFail["if handle == NULL"]
        TryDylib["Try lib%s.dylib"]
        DLOpenDylib["dlopen(path, bindPolicy)"]
    end
    
    LoadAttempt --> TryPath
    
    TryPath --> TrySO
    TrySO --> DLOpenSO
    
    TryPath --> TrySOmac
    TrySOmac --> DLOpenSOmac
    DLOpenSOmac --> CheckFail
    CheckFail --> TryDylib
    TryDylib --> DLOpenDylib
```

**Platform Loading Differences**: On macOS, if loading ".so" fails, the loader attempts ".dylib" as well. The bind policy defaults to `RTLD_LAZY | RTLD_GLOBAL` but can be overridden with `SST_CORE_DL_BIND_POLICY=now`.

Sources: [src/sst/core/elemLoader.cc:164-258]()

### Error Handling and Diagnostics

The loader provides detailed error reporting with verbose mode control:

```mermaid
graph TB
    VerboseCheck["if verbose"]
    LoadFail["dlopen() returns NULL"]
    GetError["dlerror()"]
    
    VerboseCheck -->|true| PrintImmediate["Print to stdout immediately"]
    VerboseCheck -->|false| CheckFile["stat(full_path)"]
    
    CheckFile -->|file exists| StoreError["error_msgs.push_back(msg)"]
    CheckFile -->|no file| SkipError["Skip (expected)"]
    
    LoadFail --> GetError
    GetError --> VerboseCheck
    
    StoreError --> AllPathsFail["All paths exhausted"]
    AllPathsFail --> PrintStored["Print all stored errors to err_os"]
```

**Error Handling Strategy**: In verbose mode (`SST_CORE_DL_VERBOSE=1`), errors are printed immediately. Otherwise, errors are stored only if the file exists, preventing spurious warnings for paths that simply don't contain the library. All stored errors are printed if the library completely fails to load.

Sources: [src/sst/core/elemLoader.cc:162-282]()

## ELI System

### ELI Database Structure

The Element Library Interface (ELI) system maintains two parallel databases for each element type:

```mermaid
graph TB
    subgraph "InfoDatabase Structure"
        InfoDB["ELI::InfoDatabase"]
        InfoLibrary["InfoLibrary&lt;Component&gt;"]
        InfoMap["map&lt;string, BaseInfo*&gt;"]
        BaseInfo["BaseInfo<br/>Metadata Container"]
        
        InfoDB --> InfoLibrary
        InfoLibrary --> InfoMap
        InfoMap --> BaseInfo
    end
    
    subgraph "BuilderDatabase Structure"
        BuilderDB["ELI::BuilderDatabase"]
        BuilderLib["BuilderLibrary&lt;Component&gt;"]
        BuilderMap["map&lt;string, Builder*&gt;"]
        Builder["Builder<br/>Factory Function"]
        
        BuilderDB --> BuilderLib
        BuilderLib --> BuilderMap
        BuilderMap --> Builder
    end
    
    subgraph "Element Registration"
        StaticInit["Static Initializer"]
        RegisterInfo["Register to InfoDB"]
        RegisterBuilder["Register to BuilderDB"]
        LoadedLibs["ELI::LoadedLibraries"]
        
        StaticInit --> RegisterInfo
        StaticInit --> RegisterBuilder
        StaticInit --> LoadedLibs
    end
    
    RegisterInfo --> InfoDB
    RegisterBuilder --> BuilderDB
```

**ELI Database Architecture**: `InfoDatabase` stores element metadata (parameters, ports, statistics, etc.) while `BuilderDatabase` stores factory functions for instantiation. Both are organized by library name and element name. Static initializers in element libraries populate both databases when the shared library is loaded.

Sources: [src/sst/core/eli/elementinfo.h]() (referenced in factory.cc)

### Element Type Support

The Factory and ELI system support multiple element types through template instantiation:

| Element Type | Base Class | Used For |
|--------------|-----------|----------|
| `Component` | `SST::Component` | Top-level simulation components |
| `SubComponent` | `SST::SubComponent` | Pluggable component extensions |
| `Module` | `SST::Module` | Utility/helper classes |
| `PortModule` | `SST::PortModule` | Port interface implementations |
| `SSTPartitioner` | `SST::Partition::SSTPartitioner` | Rank assignment strategies |
| `ProfileTool` | `SST::Profile::ProfileTool` | Performance profiling |
| `StatisticOutput` | `SST::Statistics::StatisticOutput` | Statistic output formats |
| `SSTModelDescription` | `SST::SSTModelDescription` | SDL model parsers |

Each type has its own `InfoLibrary` and `BuilderLibrary` instantiation within the ELI system.

Sources: [src/sst/core/factory.cc:214-723](), [src/sst/core/sstinfo.cc:1034-1040]()

### Library Registration and Tracking

The `ELI::LoadedLibraries` class tracks which libraries have been successfully loaded:

```mermaid
sequenceDiagram
    participant ElemLoader
    participant dlopen
    participant StaticInit
    participant LoadedLibs as ELI::LoadedLibraries
    participant InfoDB as ELI::InfoDatabase
    participant BuilderDB as ELI::BuilderDatabase
    participant Factory
    
    ElemLoader->>dlopen: dlopen("lib.so", flags)
    dlopen->>StaticInit: Execute static initializers
    
    loop For each element in library
        StaticInit->>InfoDB: Register element metadata
        StaticInit->>BuilderDB: Register builder function
        StaticInit->>LoadedLibs: Mark library as loaded
    end
    
    StaticInit-->>dlopen: Initialization complete
    dlopen-->>ElemLoader: handle
    
    ElemLoader->>LoadedLibs: isLoaded("lib")
    LoadedLibs-->>ElemLoader: true
    
    ElemLoader->>LoadedLibs: getLoaders()
    loop For each loader
        LoadedLibs-->>ElemLoader: loader→load()
    end
    
    ElemLoader-->>Factory: Library loaded
    Factory->>Factory: loaded_libraries.insert("lib")
```

**Library Registration Flow**: When `dlopen()` loads a library, C++ static initializers execute and register elements into the ELI databases. `LoadedLibraries` tracks this registration, and `ElemLoader` queries it to verify successful loading before calling deferred loaders.

Sources: [src/sst/core/elemLoader.cc:246-254](), [src/sst/core/factory.cc:686-692]()

### Metadata Query Interface

The Factory provides methods to query element metadata from the ELI `InfoDatabase`:

```mermaid
graph TB
    subgraph "Query Methods"
        GetParamNames["getParamNames(type)<br/>→ vector&lt;string&gt;"]
        IsPortValid["isPortNameValid(type, port)<br/>→ bool"]
        DoesSlotExist["DoesSubComponentSlotExist(type, slot)<br/>→ bool"]
        DoesStatExist["DoesComponentInfoStatisticNameExist(type, stat)<br/>→ bool"]
        GetStatUnits["GetComponentInfoStatisticUnits(type, stat)<br/>→ string"]
        IsProfileValid["isProfilePointValid(type, point)<br/>→ bool"]
    end
    
    subgraph "Internal Process"
        Parse["parseLoadName(type)"]
        Require["requireLibrary(lib)"]
        GetLib["InfoDB::getLibrary&lt;Type&gt;(lib)"]
        GetInfo["lib→getInfo(elem)"]
        QueryData["info→getXXX()"]
    end
    
    GetParamNames --> Parse
    IsPortValid --> Parse
    DoesSlotExist --> Parse
    DoesStatExist --> Parse
    GetStatUnits --> Parse
    IsProfileValid --> Parse
    
    Parse --> Require
    Require --> GetLib
    GetLib --> GetInfo
    GetInfo --> QueryData
```

**Metadata Query Methods**: The Factory provides type-safe query methods that abstract the ELI database access. These methods parse the element name, ensure the library is loaded, navigate to the appropriate `InfoLibrary`, and extract the requested metadata.

Sources: [src/sst/core/factory.cc:116-501](), [src/sst/core/factory.h:68-324]()

## Library Discovery and Introspection

### sst-info Tool

The `sst-info` utility provides command-line introspection of available elements without requiring instantiation:

```mermaid
graph TB
    subgraph "sst-info Main Flow"
        ParseArgs["SSTInfoConfig::parseCmdLine()"]
        GetPaths["getLibPath(true)"]
        ProcessFiles["processSSTElementFiles()"]
    end
    
    subgraph "Element Discovery"
        GetPotential["loader.getPotentialElements()"]
        ProcessLibs["processLibs set"]
        AddELI["addELI(loader, lib)"]
    end
    
    subgraph "Library Loading"
        LoadLib["loader.loadLibrary(lib)"]
        CheckLoaded["ELI::LoadedLibraries::isLoaded(lib)"]
        CreateInfo["SSTLibraryInfo(lib)"]
        StoreInfo["g_libInfoArray.push_back(info)"]
    end
    
    subgraph "Output Generation"
        HumanReadable["outputHumanReadable()"]
        XMLOutput["outputXML()"]
        Interactive["Interactive Mode"]
    end
    
    ParseArgs --> GetPaths
    GetPaths --> ProcessFiles
    ProcessFiles --> GetPotential
    GetPotential --> ProcessLibs
    ProcessLibs --> AddELI
    
    AddELI --> LoadLib
    LoadLib --> CheckLoaded
    CheckLoaded --> CreateInfo
    CreateInfo --> StoreInfo
    
    StoreInfo --> HumanReadable
    StoreInfo --> XMLOutput
    StoreInfo --> Interactive
```

**sst-info Architecture**: The tool parses command-line options, discovers potential element libraries from search paths, loads requested libraries, and generates output in various formats (human-readable, XML, or interactive).

Sources: [src/sst/core/sstinfo.cc:144-187](), [src/sst/core/sstinfo.cc:615-650]()

### Library Information Extraction

The `SSTLibraryInfo` class extracts and formats element information from the ELI databases:

```mermaid
graph TB
    subgraph "Information Extraction"
        SetAllInfo["setAllLibraryInfo()"]
        
        SetCompInfo["setAllLibraryInfo&lt;Component&gt;()"]
        SetSubCompInfo["setAllLibraryInfo&lt;SubComponent&gt;()"]
        SetModInfo["setAllLibraryInfo&lt;Module&gt;()"]
        SetPartInfo["setAllLibraryInfo&lt;SSTPartitioner&gt;()"]
        SetProfInfo["setAllLibraryInfo&lt;ProfileTool&gt;()"]
    end
    
    subgraph "Per-Type Processing"
        GetLib["InfoDB::getLibrary&lt;Type&gt;(libName)"]
        GetMap["lib→getMap()"]
        ToString["info→toString(stream)"]
        SetLibInfo["setLibraryInfo(baseName, elemName, info)"]
    end
    
    SetAllInfo --> SetCompInfo
    SetAllInfo --> SetSubCompInfo
    SetAllInfo --> SetModInfo
    SetAllInfo --> SetPartInfo
    SetAllInfo --> SetProfInfo
    
    SetCompInfo --> GetLib
    GetLib --> GetMap
    GetMap --> ToString
    ToString --> SetLibInfo
```

**Information Extraction Flow**: For each element type, the library queries the appropriate `InfoLibrary`, iterates through all elements, and calls `toString()` on each element's `BaseInfo` to generate formatted documentation strings.

Sources: [src/sst/core/sstinfo.cc:1002-1040]()

### Output Formats

The sst-info tool supports multiple output formats for different use cases:

| Format | Use Case | Entry Point | Structure |
|--------|----------|-------------|-----------|
| Human-readable | Command-line viewing | `outputHumanReadable()` | Indented text with sections |
| XML | Tool integration | `outputXML()` | Structured XML with TinyXML |
| Interactive | Exploration | `InteractiveWindow::start()` | ncurses-based TUI |

The human-readable format includes component counts, parameter lists, port definitions, statistics, and other ELI metadata. The XML format provides machine-parsable element information for build systems and IDE integrations.

Sources: [src/sst/core/sstinfo.cc:652-738](), [src/sst/core/sstinfo.h:31-311]()

### Interactive Mode

The optional interactive mode (when compiled with ncurses) provides a command-based interface:

| Command | Purpose | Syntax |
|---------|---------|--------|
| `help` | Display help message | `help` |
| `list` | Display element libraries | `list [all\|libraries\|lib.element]` |
| `find` | Search element metadata | `find {field} {search term}` |
| `quit` | Exit program | `quit` |

The interactive mode supports searching through component descriptions, parameters, ports, and other metadata fields using case-sensitive search terms.

Sources: [src/sst/core/sstinfo.cc:189-579](), [src/sst/core/sstinfo.h:268-310]()

## Thread Safety and Locking

### Factory Mutex Protection

The Factory uses a recursive mutex to protect concurrent access to ELI databases:

```mermaid
graph TB
    PublicMethod["Public Factory Method"]
    AcquireLock["std::lock_guard&lt;std::recursive_mutex&gt; lock(factoryMutex)"]
    QueryELI["Query InfoDB/BuilderDB"]
    InvokeBuilder["Invoke builder→create()"]
    ReleaseLock["lock destroyed (RAII)"]
    
    PublicMethod --> AcquireLock
    AcquireLock --> QueryELI
    QueryELI --> InvokeBuilder
    InvokeBuilder --> ReleaseLock
```

**Thread Safety Strategy**: A recursive mutex (`factoryMutex`) protects all Factory methods that access the ELI databases. The mutex is acquired using RAII `std::lock_guard` to ensure proper release even in exception cases. The recursive nature allows factory methods to call other factory methods safely.

Sources: [src/sst/core/factory.h:358](), [src/sst/core/factory.cc:225]()

### Library Loading Race Conditions

The `loaded_libraries` set tracks which libraries have been loaded to prevent duplicate loading:

```mermaid
sequenceDiagram
    participant Thread1
    participant Thread2
    participant Factory
    participant LoadedLibs as loaded_libraries
    participant ElemLoader
    
    Thread1->>Factory: requireLibrary("mylib")
    Factory->>Factory: lock(factoryMutex)
    Factory->>LoadedLibs: count("mylib") == 0
    LoadedLibs-->>Factory: true (not loaded)
    
    Thread2->>Factory: requireLibrary("mylib")
    Note over Factory: Blocked on factoryMutex
    
    Factory->>ElemLoader: loadLibrary("mylib")
    ElemLoader-->>Factory: success
    Factory->>LoadedLibs: insert("mylib")
    Factory->>Factory: unlock(factoryMutex)
    
    Factory->>Factory: lock(factoryMutex)
    Factory->>LoadedLibs: count("mylib") == 1
    LoadedLibs-->>Factory: true (already loaded)
    Factory->>Factory: unlock(factoryMutex)
    Factory-->>Thread2: return (no loading)
```

**Race Condition Prevention**: The `loaded_libraries` set is checked under mutex protection before attempting to load a library. This ensures that only one thread loads each library, even if multiple threads request it simultaneously.

Sources: [src/sst/core/factory.cc:646-654](), [src/sst/core/factory.h:349]()

## Name Validation

### Valid Name Checking

The element loader validates parameter, port, and slot names after loading each library:

```mermaid
graph TB
    LoadSuccess["Library loaded successfully"]
    
    CheckParams["checkForValidParamNames&lt;Component&gt;(lib)"]
    CheckPorts["checkForValidPortNames&lt;Component&gt;(lib)"]
    CheckSlots["checkForValidSlotNames&lt;Component&gt;(lib)"]
    
    CheckParamsSub["checkForValidParamNames&lt;SubComponent&gt;(lib)"]
    CheckPortsSub["checkForValidPortNames&lt;SubComponent&gt;(lib)"]
    CheckSlotsSub["checkForValidSlotNames&lt;SubComponent&gt;(lib)"]
    
    subgraph "Name Validation"
        GetInfo["InfoDB→getLibrary&lt;Type&gt;(lib)"]
        GetMap["lib→getMap()"]
        Iterate["For each element"]
        CheckName["NameCheck::isXXXNameValid(name)"]
        WarnInvalid["printf WARNING message"]
    end
    
    LoadSuccess --> CheckParams
    LoadSuccess --> CheckPorts
    LoadSuccess --> CheckSlots
    LoadSuccess --> CheckParamsSub
    LoadSuccess --> CheckPortsSub
    LoadSuccess --> CheckSlotsSub
    
    CheckParams --> GetInfo
    GetInfo --> GetMap
    GetMap --> Iterate
    Iterate --> CheckName
    CheckName -->|invalid| WarnInvalid
```

**Name Validation Process**: After successful library loading, validation functions iterate through all registered elements and check parameter, port, and slot names against naming rules. Invalid names generate warning messages but do not prevent library loading.

Sources: [src/sst/core/elemLoader.cc:286-291](), [src/sst/core/elemLoader.cc:44-102]()

### Port Name Patterns

Port names support pattern matching for indexed ports using format strings:

```mermaid
graph TB
    PortPattern["Port pattern: 'port%d' or 'port%(idx)d'"]
    PortActual["Actual port name: 'port5'"]
    
    CheckPort["checkPort(pattern, actual)"]
    
    ParsePattern["Parse pattern"]
    WildCard["'*' matches anything"]
    PercentD["'%d' matches digits"]
    PercentVar["'%(var)d' matches digits"]
    
    CompareChars["Character-by-character comparison"]
    ConsumeDigits["Consume digits for %d patterns"]
    
    PortPattern --> CheckPort
    PortActual --> CheckPort
    CheckPort --> ParsePattern
    
    ParsePattern --> WildCard
    ParsePattern --> PercentD
    ParsePattern --> PercentVar
    
    PercentD --> CompareChars
    PercentVar --> CompareChars
    CompareChars --> ConsumeDigits
```

**Port Pattern Matching**: The `checkPort()` function supports wildcard (`*`), simple digit patterns (`%d`), and named digit patterns (`%(variable)d`) in port names. This allows components to declare patterns like `"data_port%d"` which match `"data_port0"`, `"data_port1"`, etc.

Sources: [src/sst/core/factory.cc:82-114]()

---

# Page: Standard Interfaces

# Standard Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sst/core/action.h](src/sst/core/action.h)
- [src/sst/core/activity.h](src/sst/core/activity.h)
- [src/sst/core/clock.h](src/sst/core/clock.h)
- [src/sst/core/event.h](src/sst/core/event.h)
- [src/sst/core/interfaces/simpleNetwork.h](src/sst/core/interfaces/simpleNetwork.h)
- [src/sst/core/interfaces/stdMem.cc](src/sst/core/interfaces/stdMem.cc)
- [src/sst/core/interfaces/stdMem.h](src/sst/core/interfaces/stdMem.h)
- [src/sst/core/oneshot.h](src/sst/core/oneshot.h)
- [src/sst/core/ssthandler.h](src/sst/core/ssthandler.h)
- [src/sst/core/stringize.h](src/sst/core/stringize.h)
- [src/sst/core/testElements/coreTest_Module.cc](src/sst/core/testElements/coreTest_Module.cc)

</details>



Standard Interfaces in SST-Core provide common communication mechanisms that enable components to interact with each other consistently and reliably. These interfaces define standardized protocols and data structures for common operations like memory accesses and network communications. By using these standard interfaces, component developers can create modular, reusable components that work with a variety of other components without needing to understand their internal implementations.

## Overview

SST-Core provides several standard interfaces that component developers can use:

1. **StandardMem** - A generic interface for memory operations between compute components and memory systems
2. **SimpleNetwork** - A standardized way to communicate between networked components 
3. **Events and Handlers** - The underlying infrastructure that supports these interfaces

These interfaces are implemented as subcomponents, which means they can be loaded dynamically and configured via the simulation parameters.

## Standard Memory Interface (StandardMem)

The StandardMem interface provides a uniform way for components to interact with memory systems. This interface can be used by compute hosts (e.g., CPUs) and memory-mapped I/O devices (e.g., accelerators) to perform memory operations.

### Architecture

```mermaid
classDiagram
    class StandardMem {
        +Request* makeRequest()
        +registerHandler(HandlerBase* handler)
    }
    
    class Request {
        +id_t getID()
        +Request* makeResponse()
        +bool needsResponse()
        +setFlag(Flag flag)
        +getFlag(Flag flag)
    }
    
    class Read {
        +Addr pAddr
        +uint64_t size
        +makeResponse()
    }
    
    class Write {
        +Addr pAddr
        +uint64_t size
        +vector~uint8_t~ data
        +bool posted
    }
    
    class ReadResp {
        +Addr pAddr
        +uint64_t size
        +vector~uint8_t~ data
    }
    
    class WriteResp {
        +Addr pAddr
        +uint64_t size
    }
    
    StandardMem --> Request : "creates/processes"
    Request <|-- Read
    Request <|-- Write
    Request <|-- ReadResp
    Request <|-- WriteResp
    Request <|-- FlushAddr
    Request <|-- FlushCache
    Request <|-- ReadLock
    Request <|-- WriteUnlock
    Request <|-- LoadLink
    Request <|-- StoreConditional
    Request <|-- MoveData
    Request <|-- CustomReq
    Request <|-- CustomResp
    Request <|-- InvNotify
```

Sources: [src/sst/core/interfaces/stdMem.h:72-1600]()

### Request Types

The StandardMem interface defines several types of requests to support various memory operations:

| Request Type | Purpose | Response Type |
|-------------|---------|---------------|
| Read | Read data from memory | ReadResp |
| Write | Write data to memory | WriteResp (if not posted) |
| FlushAddr | Flush a specific address from cache | FlushResp |
| FlushCache | Flush entire cache | FlushResp |
| ReadLock | Read and lock an address (atomic) | ReadResp |
| WriteUnlock | Write to a locked address (atomic) | WriteResp (if not posted) |
| LoadLink | First part of LL/SC, read and track access atomicity | ReadResp |
| StoreConditional | Second part of LL/SC, check atomicity and write if atomic | WriteResp |
| MoveData | Copy data from one memory location to another | Custom |
| CustomReq | User-extended request type | CustomResp |
| InvNotify | Notification that data has been invalidated | None |

Sources: [src/sst/core/interfaces/stdMem.h:267-282]()

### Request Flags

Requests can be modified with flags that alter their behavior:

```cpp
enum class Flag {
    F_NONCACHEABLE = 1 << 1, /* Bypass caches for this event */
    F_FAIL         = 1 << 2, /* For events that can fail, this indicates failure. */
    F_TRACE        = 1 << 3, /* This flag requests that debug/trace output be generated for this event if possible. */
    F_RESERVED     = 1 << 16, /* Flags <= F_RESERVED are reserved for future expansion */
};
```

Sources: [src/sst/core/interfaces/stdMem.h:143-153]()

### Request Flow

```mermaid
sequenceDiagram
    participant Comp as "Component (e.g., CPU)"
    participant StdMem as "StandardMem Interface"
    participant MemSys as "Memory System"
    
    Comp->>Comp: Create Request (e.g., Read)
    Comp->>StdMem: Send Request
    StdMem->>MemSys: Deliver Request
    MemSys->>MemSys: Process Request
    MemSys->>StdMem: Create and Send Response
    StdMem->>Comp: Deliver Response
    Comp->>Comp: Process Response
```

Sources: [src/sst/core/interfaces/stdMem.h:37-71](), [src/sst/core/interfaces/stdMem.h:125-127]()

### Usage Example

To handle memory requests, components register handlers with the StandardMem interface:

```cpp
// Component code registering a handler to receive memory responses
stdMem->setHandler(new StandardMem::Handler<MyComponent, void>(
    this, &MyComponent::handleMemResponse));

// Creating and sending a read request
StandardMem::Read* readReq = new StandardMem::Read(addr, size);
stdMem->send(readReq);
```

Sources: [src/sst/core/interfaces/stdMem.h:98-123]()

## Simple Network Interface

The SimpleNetwork interface provides a standardized way for components to communicate through a network infrastructure. It allows components to send and receive data packets over virtual networks.

### Architecture

```mermaid
classDiagram
    class SimpleNetwork {
        +bool send(Request* req, int vn)
        +Request* recv(int vn)
        +void sendUntimedData(Request* req)
        +Request* recvUntimedData()
        +bool spaceToSend(int vn, int num_bits)
        +bool requestToReceive(int vn)
        +setNotifyOnReceive(HandlerBase*)
        +setNotifyOnSend(HandlerBase*)
    }
    
    class Request {
        +nid_t dest
        +nid_t src
        +int vn
        +size_t size_in_bits
        +bool head
        +bool tail
        +bool allow_adaptive
        +givePayload(Event* event)
        +Event* takePayload()
    }
    
    class NetworkInspector {
        +inspectNetworkData(Request* req)
    }
    
    class HandlerBase {
    }
    
    class Handler2~classT, funcT, dataT~ {
    }
    
    SimpleNetwork --> Request : "creates/processes"
    SimpleNetwork --> NetworkInspector : "uses"
    SimpleNetwork --> HandlerBase : "registers callbacks"
    HandlerBase <|-- Handler2
```

Sources: [src/sst/core/interfaces/simpleNetwork.h:38-360]()

### Request Properties

The SimpleNetwork interface uses Request objects to encapsulate network communications:

| Property | Description |
|----------|-------------|
| dest | Node ID of destination |
| src | Node ID of source |
| vn | Virtual network of packet |
| size_in_bits | Size of packet in bits |
| head | True if this is the head of a stream |
| tail | True if this is the tail of a stream |
| allow_adaptive | Indicates whether adaptive routing is allowed |
| payload | The Event object being transmitted |

Sources: [src/sst/core/interfaces/simpleNetwork.h:52-127]()

### Network Functions

The SimpleNetwork interface provides functions for sending and receiving data:

| Function | Description |
|----------|-------------|
| send | Send a request to the network on specified virtual network |
| recv | Receive a request from the network on specified virtual network |
| sendUntimedData | Send data during untimed simulation phases |
| recvUntimedData | Receive data during untimed simulation phases |
| spaceToSend | Check if there is space to send on a virtual network |
| requestToReceive | Check if there is data waiting to be received |
| setNotifyOnReceive | Register a handler for receive notifications |
| setNotifyOnSend | Register a handler for send notifications |

Sources: [src/sst/core/interfaces/simpleNetwork.h:264-349]()

### Network Communication Flow

```mermaid
sequenceDiagram
    participant SrcComp as "Source Component"
    participant SrcNet as "SimpleNetwork Interface"
    participant NetInf as "Network Infrastructure"
    participant DstNet as "SimpleNetwork Interface"
    participant DstComp as "Destination Component"
    
    SrcComp->>SrcComp: Create Request and Payload
    SrcComp->>SrcNet: send(request, vn)
    SrcNet->>NetInf: Transport Packet
    NetInf->>DstNet: Deliver Packet
    DstNet->>DstComp: Notification via Handler
    DstComp->>DstNet: recv(vn)
    DstNet->>DstComp: Return Request
    DstComp->>DstComp: Extract Payload and Process
```

Sources: [src/sst/core/interfaces/simpleNetwork.h:279-283](), [src/sst/core/interfaces/simpleNetwork.h:291-292]()

## Handler System

Both StandardMem and SimpleNetwork interfaces use handlers to process events and requests. The handler system is a key part of SST's event-driven architecture.

### Handler Types

```mermaid
classDiagram
    class SSTHandlerBase {
        +operator()
        +attachTool()
        +detachTool()
    }
    
    class SSTHandler {
        +operator_impl()
    }
    
    class SSTHandler2 {
        +operator_impl()
    }
    
    class Event {
        +HandlerBase
        +Handler
        +Handler2
    }
    
    class StandardMem {
        +HandlerBase
        +Handler
        +Handler2
    }
    
    class SimpleNetwork {
        +HandlerBase
        +Handler
        +Handler2
    }
    
    SSTHandlerBase <|-- SSTHandler
    SSTHandlerBase <|-- SSTHandler2
    Event --> SSTHandlerBase : "uses"
    StandardMem --> SSTHandlerBase : "uses"
    SimpleNetwork --> SSTHandlerBase : "uses"
```

Sources: [src/sst/core/ssthandler.h:32-90](), [src/sst/core/event.h:40-70](), [src/sst/core/interfaces/stdMem.h:79-123](), [src/sst/core/interfaces/simpleNetwork.h:191-246]()

### Handler Evolution

SST-Core provides two handler implementation styles:

1. **Legacy Handlers** (`Handler`) - The original implementation that doesn't support checkpointing.
2. **Modern Handlers** (`Handler2`) - A newer implementation that supports checkpointing, which is important for fault tolerance and simulation restart.

Components should use the newer `Handler2` style when possible, as the legacy handlers will be removed in future versions.

Sources: [src/sst/core/ssthandler.h:45-47](), [src/sst/core/event.h:61-62](), [src/sst/core/interfaces/stdMem.h:100-102](), [src/sst/core/interfaces/simpleNetwork.h:217-219]()

### Handler Registration Example

```cpp
// Component registering a handler for network events
network->setNotifyOnReceive(new SimpleNetwork::Handler2<MyComponent, 
    &MyComponent::handleNetworkEvent>(this));

// Component registering a handler for memory events
memoryInterface->setHandler(new StandardMem::Handler2<MyComponent, 
    &MyComponent::handleMemoryRequest>(this));
```

Sources: [src/sst/core/interfaces/simpleNetwork.h:225-239](), [src/sst/core/interfaces/stdMem.h:112-121]()

## Interface Implementation

Components that want to interact with these interfaces need to implement the appropriate handlers. Let's look at how components typically interact with these interfaces:

```mermaid
flowchart TD
    subgraph "Component Implementation"
        Init["1. Initialize Interface"]
        RegHandler["2. Register Handlers"]
        SendReq["3. Send Requests"]
        ProcResp["4. Process Responses"]
    end
    
    subgraph "StandardMem Interface"
        StdMemIf["StandardMem Class"]
        ReqObj["Request Objects"]
        HandlerSys["Handler System"]
    end
    
    subgraph "SimpleNetwork Interface"
        SimNetIf["SimpleNetwork Class"]
        NetReqObj["Network Request Objects"]
        NetHandlerSys["Network Handler System"]
    end
    
    Init -->|"loadUserSubComponent"| StdMemIf
    Init -->|"loadUserSubComponent"| SimNetIf
    RegHandler -->|"setHandler"| HandlerSys
    RegHandler -->|"setNotifyOnReceive"| NetHandlerSys
    SendReq -->|"send()"| ReqObj
    SendReq -->|"send()"| NetReqObj
    StdMemIf -->|"deliver response"| ProcResp
    SimNetIf -->|"deliver message"| ProcResp
```

Sources: [src/sst/core/interfaces/stdMem.h:128-130](), [src/sst/core/interfaces/simpleNetwork.h:325-333]()

## Relationship with Event System

The standard interfaces rely on SST's Event system for passing messages between components. The Event class is the base class for all data that can be transferred through links in SST.

```mermaid
classDiagram
    class Event {
        +clone()
        +isEvent()
        +execute()
    }
    
    class StandardMem_Request {
        +convert()
        +handle()
        +getString()
    }
    
    class SimpleNetwork_Request {
        +givePayload(Event*)
        +Event* takePayload()
        +inspectPayload()
    }
    
    Event <|-- CustomEvent
    StandardMem_Request --> CustomEvent : "may contain"
    SimpleNetwork_Request --> Event : "contains as payload"
```

Sources: [src/sst/core/event.h:34-90](), [src/sst/core/interfaces/stdMem.h:137-174](), [src/sst/core/interfaces/simpleNetwork.h:52-94]()

## Serialization Support

The standard interfaces include serialization support, which enables:

1. Checkpointing and restart of simulations
2. Parallel simulation across multiple processes or nodes
3. Efficient memory management

All interface classes implement the appropriate serialization methods through the `serializable` interface.

Sources: [src/sst/core/serialization/objectMap.h:37-60](), [src/sst/core/interfaces/stdMem.h:250-256](), [src/sst/core/interfaces/simpleNetwork.h:149-161]()

## Clock and Timing Support

The standard interfaces can be integrated with SST's timing mechanisms through Clock and OneShot components:

```mermaid
flowchart TD
    subgraph "Timing Infrastructure"
        Clock["Clock"]
        OneShot["OneShot"]
        Action["Action"]
    end
    
    subgraph "Component"
        ClockHandler["Clock Handler"]
        OneShotHandler["OneShot Handler"]
    end
    
    subgraph "Interfaces"
        StdMem["StandardMem"]
        SimpleNet["SimpleNetwork"]
    end
    
    Clock -->|"trigger"| ClockHandler
    OneShot -->|"trigger"| OneShotHandler
    ClockHandler -->|"schedule requests"| StdMem
    ClockHandler -->|"schedule messages"| SimpleNet
    OneShotHandler -->|"one-time operations"| StdMem
    OneShotHandler -->|"one-time operations"| SimpleNet
    Clock --|"inherits from"| Action
    OneShot --|"inherits from"| Action
```

Sources: [src/sst/core/clock.h:33-98](), [src/sst/core/oneshot.h:35-87](), [src/sst/core/action.h:25-47]()

## Conclusion

The Standard Interfaces in SST-Core provide a consistent, powerful way for components to communicate with each other. By using these interfaces, component developers can create modular, reusable components that work with a variety of other components without having to understand their internal implementation details.

The StandardMem interface provides a uniform way to perform memory operations, while the SimpleNetwork interface enables standardized network communication. Both interfaces are built on top of SST's event system and leverage the handler infrastructure for callback processing. The newer Handler2 implementation supports checkpointing for improved simulation capabilities.

By following the patterns established by these interfaces, SST users can create complex, interoperable simulation components that effectively model a wide range of computing systems.

---

# Page: Build and Configuration

# Build and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile.am](Makefile.am)
- [autogen.sh](autogen.sh)
- [configure.ac](configure.ac)
- [doc/Doxyfile.in](doc/Doxyfile.in)
- [doc/Makefile.am](doc/Makefile.am)
- [scripts/sst-snippets.py](scripts/sst-snippets.py)
- [src/sst/core/config.cc](src/sst/core/config.cc)
- [src/sst/core/config.h](src/sst/core/config.h)
- [src/sst/core/configBase.cc](src/sst/core/configBase.cc)
- [src/sst/core/configBase.h](src/sst/core/configBase.h)
- [src/sst/core/configShared.cc](src/sst/core/configShared.cc)
- [src/sst/core/configShared.h](src/sst/core/configShared.h)
- [src/sst/core/main.cc](src/sst/core/main.cc)
- [src/sst/core/simulation.cc](src/sst/core/simulation.cc)
- [src/sst/core/simulation_impl.h](src/sst/core/simulation_impl.h)

</details>



## Purpose and Scope

This page provides an overview of SST-Core's build and configuration infrastructure, covering both build-time setup (compilation, dependency detection) and runtime configuration (command-line options, configuration files). This material bridges the gap between obtaining SST-Core source code and running simulations with the desired parameters.

For detailed information about specific subsystems:
- Build system mechanics and GNU Autotools details: see [Build System (Autotools)](#4.1)
- Runtime configuration options and command-line arguments: see [Runtime Configuration](#4.2)
- Configuration files used during simulation: see [Configuration System](#3.1)

---

## Architecture Overview

SST-Core employs a two-phase configuration approach: build-time configuration determines what capabilities are compiled into the binary, while runtime configuration controls simulation behavior. The following diagram illustrates how these phases interact:

```mermaid
graph TB
    subgraph "Build-Time Configuration"
        configure["configure.ac<br/>AC_INIT, AC_PROG_CXX"]
        autogen["autogen.sh<br/>Bootstrap Script"]
        makefiles["Makefile.am<br/>Build Rules"]
        
        deps["Dependency Detection<br/>SST_CHECK_MPI, SST_CHECK_PYTHON"]
        flags["Compiler Flags<br/>CXXFLAGS, CPPFLAGS"]
        
        autogen --> configure
        configure --> deps
        configure --> flags
        configure --> makefiles
    end
    
    subgraph "Build Artifacts"
        sstconfig["sst_config.h<br/>Compile-Time Defines"]
        buildinfo["build_info.h<br/>Version, Compiler Info"]
        sstconf["sstsimulator.conf<br/>Library Paths"]
        libsstcore["libsst-core.so<br/>Core Library"]
        sstsim["sstsim.x<br/>Main Executable"]
    end
    
    subgraph "Runtime Configuration"
        config["Config class<br/>config.h, config.cc"]
        configbase["ConfigBase<br/>Option Parsing"]
        configshared["ConfigShared<br/>Shared Options"]
        
        cmdline["Command-Line Args<br/>argc, argv"]
        envvars["Environment Variables<br/>SST_LIB_PATH"]
        
        config --> configbase
        config --> configshared
        cmdline --> config
        envvars --> config
    end
    
    configure --> sstconfig
    configure --> buildinfo
    configure --> sstconf
    makefiles --> libsstcore
    makefiles --> sstsim
    
    sstconfig --> libsstcore
    sstconf --> config
    sstsim --> config
    
    style configure fill:#f9f9f9
    style config fill:#f9f9f9
```

**Sources:** [configure.ac:1-274](), [autogen.sh:1-27](), [src/sst/core/config.h:1-621](), [src/sst/core/configBase.h:1-600]()

---

## Build-Time Configuration Flow

The build process follows the standard GNU Autotools chain, detecting system capabilities and dependencies before generating build files. The sequence proceeds as follows:

```mermaid
sequenceDiagram
    participant User
    participant autogen as autogen.sh
    participant configure as configure.ac
    participant checks as Dependency Checks
    participant output as Output Generation
    participant make as make
    
    User->>autogen: ./autogen.sh
    autogen->>autogen: Run libtoolize
    autogen->>autogen: Run aclocal
    autogen->>autogen: Run autoconf
    autogen->>autogen: Run automake
    autogen-->>User: Generate configure script
    
    User->>configure: ./configure [options]
    configure->>checks: Check for C/C++ compilers
    configure->>checks: SST_CHECK_MPI()
    configure->>checks: SST_CHECK_PYTHON()
    configure->>checks: SST_CHECK_HDF5()
    configure->>checks: SST_CHECK_LIBZ()
    
    checks-->>configure: Dependency results
    
    configure->>output: Generate sst_config.h
    configure->>output: Generate build_info.h
    configure->>output: Generate sstsimulator.conf
    configure->>output: Generate Makefile
    
    configure-->>User: Configuration complete
    
    User->>make: make
    make->>make: Compile sources
    make->>make: Link libsst-core.so
    make->>make: Link sstsim.x
    make-->>User: Build complete
```

**Sources:** [autogen.sh:1-27](), [configure.ac:1-274](), [Makefile.am:1-37]()

### Key Build-Time Components

| Component | Purpose | Output Files |
|-----------|---------|--------------|
| **configure.ac** | Main autoconf script defining build configuration | configure script |
| **autogen.sh** | Bootstrap script initializing autotools | Generated autotools files |
| **Makefile.am** | Automake template for build rules | Makefile |
| **config/** | M4 macros for SST-specific checks | Included in configure |
| **sst_config.h** | Compile-time feature defines | `#define SST_CONFIG_HAVE_MPI` |
| **build_info.h** | Version and compiler information | Git SHA, compiler version |
| **sstsimulator.conf** | Runtime library search paths | Element library locations |

**Sources:** [configure.ac:2-190](), [autogen.sh:1-27](), [Makefile.am:1-37]()

---

## Configuration Class Hierarchy

The runtime configuration system uses an inheritance hierarchy to separate concerns between the bootstrap wrapper (`sst`), info tools (`sst-info`), and the main simulation executable (`sstsim.x`):

```mermaid
classDiagram
    class ConfigBase {
        +parseCmdLine(argc, argv)
        +printUsage()
        +addOption()
        #options: vector~LongOption~
        #short_options_string: string
    }
    
    class ConfigShared {
        +getLibPath()
        #libpath_: string
        #addLibPath_: string
        #verbose_: int32_t
        #print_env_: bool
    }
    
    class Config {
        +checkConfigFile()
        +initialize(num_ranks)
        +serialize_order(ser)
        -num_threads_: uint32_t
        -configFile_: string
        -stop_at_: string
        -timeBase_: string
        -partitioner_: string
        -runMode_: SimulationRunMode
    }
    
    class OptionDefinition {
        <<interface>>
        +parse(arg): int
        +serialize(ser)
        +transfer(def)
    }
    
    class OptionDefinitionImpl~T~ {
        +value: T
        +parser: function
    }
    
    class OptionDefinitionPair~T,U~ {
        +value1: T
        +value2: U
    }
    
    ConfigBase <|-- ConfigShared
    ConfigShared <|-- Config
    ConfigBase o-- OptionDefinition
    OptionDefinition <|-- OptionDefinitionImpl
    OptionDefinition <|-- OptionDefinitionPair
```

**Sources:** [src/sst/core/configBase.h:36-600](), [src/sst/core/configShared.h:26-104](), [src/sst/core/config.h:42-621]()

### Option Definition Architecture

Configuration options are declared using macros that generate both the storage variable and accessor methods. The system supports multiple types of options:

| Option Type | Use Case | Example |
|-------------|----------|---------|
| **OptionDefinitionNoVar** | Information-only (--help, --version) | Version printing |
| **OptionDefinitionImpl\<T\>** | Single value storage | `num_threads_`, `stop_at_` |
| **OptionDefinitionPair\<T,U\>** | Dual value storage | `parallel_load_` and mode |

**Sources:** [src/sst/core/configBase.h:67-277](), [src/sst/core/config.h:106-621]()

---

## Configuration Sources and Precedence

SST-Core accepts configuration from multiple sources with a defined precedence order:

```mermaid
graph TB
    subgraph "Configuration Source Precedence"
        cmdline["1. Command-Line Arguments<br/>Highest Priority"]
        envvars["2. Environment Variables<br/>SST_LIB_PATH, etc."]
        sdlfile["3. SDL File Options<br/>Python/JSON config"]
        conffile["4. sstsimulator.conf<br/>System Configuration"]
        defaults["5. Default Values<br/>Lowest Priority"]
    end
    
    subgraph "Config Class Processing"
        parse["parseCmdLine()<br/>Parse argc/argv"]
        merge["Merge Sources<br/>Apply Precedence"]
        validate["Validate Options<br/>checkArgsAfterParsing()"]
        initialize["Initialize Simulation<br/>Simulation_impl::config"]
    end
    
    cmdline --> parse
    envvars --> merge
    sdlfile --> merge
    conffile --> merge
    defaults --> merge
    
    parse --> merge
    merge --> validate
    validate --> initialize
    
    style cmdline fill:#f9f9f9
    style merge fill:#f9f9f9
```

**Sources:** [src/sst/core/config.cc:286-309](), [src/sst/core/configShared.cc:73-152](), [src/sst/core/main.cc:798-1150]()

### Configuration Processing in main()

The main executable initializes configuration early in the startup sequence:

**Configuration Steps:**
1. **Command-line parsing** - [src/sst/core/main.cc:800-850]() calls `Config::parseCmdLine()`
2. **Environment processing** - [src/sst/core/configShared.cc:73-152]() resolves library paths
3. **Config validation** - [src/sst/core/config.cc:372-398]() checks file existence
4. **Serialization/broadcast** - [src/sst/core/main.cc:370-380]() for MPI parallel jobs
5. **Simulation initialization** - [src/sst/core/simulation.cc:242-261]() creates `Simulation_impl`

**Sources:** [src/sst/core/main.cc:798-1150](), [src/sst/core/config.cc:286-398]()

---

## Key Configuration Options

The `Config` class manages numerous configuration options organized by category. Here are the most frequently used:

### Basic Simulation Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--num-threads` | uint32_t | 1 | Threads per MPI rank |
| `--stop-at` | string | "0ns" | Simulation end time |
| `--timebase` | string | "1ps" | Core time unit |
| `--partitioner` | string | "sst.linear" | Graph partitioner |

**Sources:** [src/sst/core/config.h:166-232]()

### Advanced Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--parallel-load` | bool | false | Parallel graph construction |
| `--interthread-links` | bool | false | Direct thread-to-thread links |
| `--run-mode` | enum | BOTH | init/run/both phases |
| `--enable-profiling` | string | "" | Profile tools to enable |

**Sources:** [src/sst/core/config.h:319-455]()

### Checkpointing Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--checkpoint-enable` | bool | false | Enable checkpointing |
| `--checkpoint-prefix` | string | "checkpoint" | Checkpoint file prefix |
| `--checkpoint-sim-period` | string | "" | Checkpoint interval (sim time) |
| `--load-from-checkpoint` | bool | false | Restart from checkpoint |

**Sources:** [src/sst/core/config.h:582-621]()

---

## Build Configuration Detection

The configure script performs extensive system capability detection. The following diagram shows the major dependency checks:

```mermaid
graph TB
    subgraph "Compiler Detection"
        cxx["AC_PROG_CXX<br/>Find C++ compiler"]
        cxx17["AX_CXX_COMPILE_STDCXX_17<br/>Check C++17 support"]
        vendor["AX_COMPILER_VENDOR<br/>Detect compiler type"]
        
        cxx --> cxx17
        cxx17 --> vendor
    end
    
    subgraph "Required Dependencies"
        mpi["SST_CHECK_MPI<br/>MPI implementation"]
        python["SST_CHECK_PYTHON<br/>Python interpreter"]
        
        mpi --> mpiresult["AC_DEFINE SST_CONFIG_HAVE_MPI"]
        python --> pyresult["Set PYTHON_CPPFLAGS<br/>PYTHON_LDFLAGS"]
    end
    
    subgraph "Optional Dependencies"
        hdf5["SST_CHECK_HDF5<br/>HDF5 library"]
        libz["SST_CHECK_LIBZ<br/>zlib compression"]
        curses["SST_CHECK_CURSES<br/>Terminal library"]
        
        hdf5 --> hdf5result["sst_check_hdf5_happy"]
        libz --> libzresult["sst_check_libz_happy"]
        curses --> cursesresult["CURSES_LIBS"]
    end
    
    subgraph "Feature Options"
        mempool["SST_CHECK_MEM_POOL<br/>Memory pool support"]
        debug["SST_ENABLE_DEBUG_OUTPUT<br/>Debug logging"]
        profile["SST_ENABLE_CORE_PROFILE<br/>Profiling support"]
    end
    
    vendor --> flags["Set CXXFLAGS<br/>Compiler-specific"]
    
    style mpi fill:#f9f9f9
    style python fill:#f9f9f9
```

**Sources:** [configure.ac:25-162]()

### Generated Configuration Headers

The build process generates two key header files with configuration information:

**sst_config.h** (generated from configure):
- `SST_CONFIG_HAVE_MPI` - MPI support enabled
- `SST_CONFIG_HAVE_PYTHON` - Python bindings available
- `SST_CXXFLAGS` - Compiler flags used
- Feature macros for optional dependencies

**build_info.h** (generated from template):
- `SSTCORE_GIT_BRANCH` - Git branch name
- `SSTCORE_GIT_HEADSHA` - Git commit hash
- `PACKAGE_VERSION` - SST version string
- Compiler version information

**Sources:** [configure.ac:23-189](), [src/sst/core/config.h:12-24]()

---

## Runtime Configuration Usage

The configuration object is used throughout the simulation lifecycle. The following shows how `main()` initializes and uses the configuration:

```mermaid
sequenceDiagram
    participant main as main()
    participant Config as Config class
    participant Simulation as Simulation_impl
    participant Factory as Factory
    
    main->>Config: parseCmdLine(argc, argv)
    Config->>Config: Parse options
    Config->>Config: Validate arguments
    Config-->>main: Return status
    
    main->>Config: checkConfigFile()
    Config->>Config: Verify SDL file exists
    
    main->>Config: initialize(num_ranks)
    Config->>Config: Set up for MPI
    
    main->>Factory: Load element libraries
    Note over Factory: Uses libpath from Config
    
    main->>Simulation: createSimulation(config)
    Simulation->>Simulation: Store static config reference
    Simulation->>Config: Access runMode()
    Simulation->>Config: Access num_threads()
    Simulation->>Config: Access timeBase()
    
    Note over Simulation: Throughout lifecycle,<br/>accesses Config for parameters
```

**Sources:** [src/sst/core/main.cc:798-850](), [src/sst/core/simulation.cc:148-351]()

### Static Configuration Access

The `Config` object is stored as a static member in `Simulation_impl` and accessed throughout the simulation:

```cpp
// Static member in Simulation_impl
static Config config;

// Accessed in various subsystems
std::string output_dir = Simulation_impl::config.output_directory();
int num_threads = Simulation_impl::config.num_threads();
SimulationRunMode mode = Simulation_impl::config.runMode();
```

**Sources:** [src/sst/core/simulation_impl.h:126-175](), [src/sst/core/simulation.cc:148-150]()

---

## Configuration Serialization

For checkpoint/restart functionality, the `Config` object is serialized and transmitted across MPI ranks. The serialization process uses the `OptionDefinition` infrastructure:

```mermaid
graph LR
    subgraph "Serialization Process"
        ser_order["serialize_order()<br/>Loop over options"]
        opt_ser["OptionDefinition::serialize()<br/>For each option"]
        impl_ser["option_serialize_data~T~<br/>Type-specific"]
    end
    
    subgraph "Operations"
        checkpoint["Checkpoint Write<br/>PACK mode"]
        restart["Restart Read<br/>UNPACK mode"]
        broadcast["MPI Broadcast<br/>Comms::broadcast()"]
    end
    
    ser_order --> opt_ser
    opt_ser --> impl_ser
    
    impl_ser --> checkpoint
    impl_ser --> restart
    impl_ser --> broadcast
    
    style ser_order fill:#f9f9f9
```

**Sources:** [src/sst/core/config.cc:300-308](), [src/sst/core/config.cc:311-333](), [src/sst/core/main.cc:370-380]()

### Checkpoint-Aware Options

Options are annotated to control their behavior during checkpoint/restart:

- **'R' annotation** - Option carries through checkpoint to restart
- **'X' annotation** - Option cannot be overridden on restart command line
- **Merge logic** - [src/sst/core/config.cc:311-333]() handles option precedence

**Sources:** [src/sst/core/config.h:351-358](), [src/sst/core/config.cc:311-333]()

---

## Library Path Resolution

The library path determines where SST searches for element libraries. Resolution follows a specific precedence:

```mermaid
graph TB
    cmdline["--lib-path<br/>(overwrites all)"]
    addpath["--add-lib-path<br/>(prepends to path)"]
    envvar["SST_LIB_PATH<br/>environment variable"]
    conffile["sstsimulator.conf<br/>*_LIBDIR entries"]
    ldpath["LD_LIBRARY_PATH<br/>(for initial load only)"]
    
    decision{"--lib-path set?"}
    
    cmdline --> decision
    decision -->|Yes| use_cmdline["Use --lib-path<br/>as base"]
    decision -->|No| collect["Collect paths:<br/>1. SST_LIB_PATH<br/>2. conf LIBDIRs"]
    
    collect --> prepend{"--add-lib-path?"}
    use_cmdline --> prepend
    
    prepend -->|Yes| addpath
    addpath --> finalpath["Final library path"]
    prepend -->|No| finalpath
    
    style decision fill:#f9f9f9
    style finalpath fill:#f9f9f9
```

**Sources:** [src/sst/core/configShared.cc:73-152]()

### sstsimulator.conf Format

The system configuration file contains library paths and other settings:

```ini
[SSTCore]
LIBDIR=/usr/local/lib/sstcore
VERBOSE=0

[Elements]
ELEMENT_LIBDIR=/usr/local/lib/sst-elements
```

**Sources:** [src/sst/core/configShared.cc:98-130]()

---

## Summary

SST-Core's build and configuration system provides flexibility through:

1. **Build-time configuration** via GNU Autotools detects system capabilities and dependencies
2. **Compile-time defines** in `sst_config.h` control feature availability
3. **Runtime configuration** via the `Config` class hierarchy manages simulation parameters
4. **Multiple configuration sources** with defined precedence (command-line > environment > config file > defaults)
5. **Serialization support** enables checkpoint/restart and MPI broadcast of configuration
6. **Extensible option system** using `OptionDefinition` templates for type-safe parsing

The system balances ease-of-use for common cases with flexibility for advanced scenarios, while maintaining clear separation between build-time capabilities and runtime behavior.

**Sources:** [configure.ac:1-274](), [src/sst/core/config.h:1-621](), [src/sst/core/configBase.h:1-600](), [src/sst/core/simulation.cc:1-1650](), [src/sst/core/main.cc:1-1500]()

---

# Page: Build System (Autotools)

# Build System (Autotools)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile.am](Makefile.am)
- [autogen.sh](autogen.sh)
- [configure.ac](configure.ac)
- [doc/Doxyfile.in](doc/Doxyfile.in)
- [doc/Makefile.am](doc/Makefile.am)
- [scripts/sst-snippets.py](scripts/sst-snippets.py)

</details>



SST-Core uses GNU Autotools as its primary build system for cross-platform configuration, compilation, and installation. The Autotools suite (autoconf, automake, libtool) provides portable build configuration through shell scripts and makefiles that adapt to different platforms, compilers, and dependency configurations.

## Autotools Components Overview

The SST-Core Autotools build system consists of four primary components that work together to generate platform-specific build configurations.

**Autotools File Structure**

```mermaid
graph TB
    subgraph "Source Files"
        configure_ac["configure.ac<br/>Project configuration"]
        makefile_am["Makefile.am<br/>Top-level build rules"]
        submakefiles["src/sst/Makefile.am<br/>src/sst/core/Makefile.am<br/>doc/Makefile.am"]
        autogen["autogen.sh<br/>Bootstrap script"]
        m4_macros["config/*.m4<br/>Custom macros"]
    end
    
    subgraph "Generated Files"
        configure["configure<br/>Configuration script"]
        makefile_in["Makefile.in<br/>Makefile templates"]
        makefile["Makefile<br/>Platform-specific"]
        config_h["src/sst/core/sst_config.h<br/>Build configuration"]
    end
    
    autogen --> configure_ac
    autogen --> makefile_am
    configure_ac --> configure
    makefile_am --> makefile_in
    m4_macros --> configure
    configure --> makefile
    configure --> config_h
    makefile_in --> makefile
```

Sources: [configure.ac:1-191](), [Makefile.am:1-37](), [autogen.sh:1-27]()
</thinking>

## Bootstrap Process (autogen.sh)

The [autogen.sh:1-27]() script bootstraps the Autotools build system by generating the `configure` script and associated files from the source templates. This must be run once after cloning the repository or when build files are modified.

**Bootstrap Execution Flow**

```mermaid
sequenceDiagram
    participant User
    participant autogen["autogen.sh"]
    participant libtoolize
    participant aclocal
    participant autoheader
    participant autoconf
    participant automake
    participant autoreconf
    
    User->>autogen: ./autogen.sh
    autogen->>autogen: Detect libtool/glibtool
    autogen->>libtoolize: --automake --copy
    Note over libtoolize: Install libtool support files
    autogen->>aclocal: -I config
    Note over aclocal: Generate aclocal.m4 from m4 macros
    autogen->>autoheader: 
    Note over autoheader: Generate config.h.in template
    autogen->>autoconf: 
    Note over autoconf: Generate configure script
    autogen->>automake: --foreign --add-missing --include-deps
    Note over automake: Generate Makefile.in templates
    autogen->>autoreconf: --force --install
    Note over autoreconf: Regenerate all autotools files
    autoreconf-->>User: Build system ready
```

The script performs libtool detection across platforms ([autogen.sh:3-16]()), handling both `libtoolize` (Linux) and `glibtoolize` (macOS). After verification, it invokes the Autotools chain in the correct order ([autogen.sh:18-26]()).

Sources: [autogen.sh:1-27]()

## Configuration System (configure.ac)

The [configure.ac:1-191]() file defines the project configuration, dependency checks, and build options. It is processed by `autoconf` to generate the `configure` script.

### Project Initialization

The configuration begins with project metadata and prerequisites:

**Project Setup**
| Macro | Value | Purpose |
|-------|-------|---------|
| `AC_INIT` | SSTCore, -dev, wg-sst@sandia.gov | Project name, version, contact ([configure.ac:2]()) |
| `AC_PREREQ` | 2.59 | Minimum autoconf version ([configure.ac:4]()) |
| `AC_PREFIX_DEFAULT` | /usr/local | Default installation prefix ([configure.ac:9]()) |
| `AM_INIT_AUTOMAKE` | 1.9.6 foreign dist-bzip2 | Automake version and options ([configure.ac:10]()) |

The configuration header is generated at [src/sst/core/sst_config.h]() ([configure.ac:23]()), which contains all `AC_DEFINE` macros set during configuration.

Sources: [configure.ac:1-24]()

### Compiler Detection and Configuration

The build system detects and configures C and C++ compilers with specific standards and flags.

**Compiler Detection Flow**

```mermaid
graph TB
    AC_PROG_CC["AC_PROG_CC<br/>Detect C compiler"]
    AC_PROG_CXX["AC_PROG_CXX<br/>Detect C++ compiler"]
    AC_PROG_CPP["AC_PROG_CPP<br/>Detect preprocessor"]
    LT_INIT["LT_INIT<br/>Initialize libtool"]
    
    CXX17["AX_CXX_COMPILE_STDCXX_17<br/>Check C++17 support"]
    CompilerVendor["AX_COMPILER_VENDOR<br/>Identify compiler"]
    
    FPFlags["Floating point flags<br/>-ffp-contract=off (Clang)<br/>-fexcess-precision=fast (GCC)"]
    WarnFlags["Warning flags<br/>-Wall -Wextra -Wvla<br/>-Wnon-virtual-dtor<br/>-Wsuggest-override"]
    
    AC_PROG_CC --> AC_PROG_CXX
    AC_PROG_CXX --> AC_PROG_CPP
    AC_PROG_CPP --> LT_INIT
    LT_INIT --> CXX17
    CXX17 --> CompilerVendor
    CompilerVendor --> FPFlags
    CompilerVendor --> WarnFlags
```

The build enforces C++17 ([configure.ac:43-45]()) and applies compiler-specific floating-point flags to ensure consistent behavior across Clang and GCC versions ([configure.ac:50-64]()). When the `SST_CHECK_PICKY` macro enables strict checking ([configure.ac:66]()), comprehensive warning flags are added ([configure.ac:68-71]()).

Compiler and flag information is embedded in the configuration header for runtime access ([configure.ac:108-121]()).

Sources: [configure.ac:25-121]()

### Dependency Detection

SST-Core uses custom m4 macros located in `config/*.m4` to detect required and optional dependencies.

**Dependency Check Sequence**

```mermaid
graph TB
    SST_CHECK_OSX["SST_CHECK_OSX<br/>macOS-specific configuration"]
    SST_CHECK_MPI["SST_CHECK_MPI<br/>Required: MPI library"]
    SST_CHECK_PYTHON["SST_CHECK_PYTHON<br/>Required: Python interpreter"]
    SST_CHECK_LIBZ["SST_CHECK_LIBZ<br/>Optional: zlib compression"]
    SST_CHECK_CURSES["SST_CHECK_CURSES<br/>Optional: curses UI library"]
    SST_CHECK_HDF5["SST_CHECK_HDF5<br/>Optional: HDF5 statistics"]
    SST_CHECK_MEM_POOL["SST_CHECK_MEM_POOL<br/>Optional: memory pooling"]
    SST_CHECK_FILESYSTEM["SST_CHECK_FILESYSTEM<br/>Check std::filesystem"]
    
    SST_CHECK_OSX --> SST_CHECK_MPI
    SST_CHECK_MPI --> SST_CHECK_PYTHON
    SST_CHECK_PYTHON --> SST_CHECK_LIBZ
    SST_CHECK_LIBZ --> SST_CHECK_CURSES
    SST_CHECK_CURSES --> SST_CHECK_HDF5
    SST_CHECK_HDF5 --> SST_CHECK_MEM_POOL
    SST_CHECK_MEM_POOL --> SST_CHECK_FILESYSTEM
```

**Required Dependencies:**
- **MPI**: Message Passing Interface for parallel execution ([configure.ac:86]())
- **Python**: Required for model configuration and SDL parsing ([configure.ac:88]())

**Optional Dependencies:**
- **libz**: Compression library for checkpoint files ([configure.ac:89]())
- **curses**: Terminal UI library for interactive debugging ([configure.ac:90]())
- **HDF5**: Hierarchical Data Format for statistics output ([configure.ac:92]())
- **Memory Pools**: Custom memory allocator for performance ([configure.ac:93]())

Each dependency check sets configuration variables (e.g., `sst_check_hdf5_happy`, `have_zlib`) that control conditional compilation and are displayed in the configuration summary ([configure.ac:225-272]()).

Sources: [configure.ac:85-93](), [configure.ac:225-272]()

### Build Options

The configuration system provides several feature flags that modify SST-Core behavior.

**Feature Configuration Options**

| Option | Macro | Purpose | Default |
|--------|-------|---------|---------|
| `--enable-debug` | `SST_ENABLE_DEBUG_OUTPUT` | Enable debug messages via `Output::debug()` | Disabled |
| `--enable-debug-event-tracking` | `SST_ENABLE_DEBUG_EVENT_TRACKING` | Track event creation/deletion for leak detection | Disabled |
| `--enable-perf-tracking` | `SST_ENABLE_PERF_TRACKING` | Collect performance counters | Disabled |
| `--enable-core-profile` | `SST_ENABLE_CORE_PROFILE` | Enable simulation profiling | Disabled |
| `--disable-mem-pool` | `SST_CHECK_MEM_POOL` | Disable memory pooling (reduce memory, slower) | Enabled |
| `--enable-preview-build` | `SST_CHECK_PREVIEW_BUILD` | Enable preview/experimental features | Disabled |

Event tracking has a dependency constraint enforced at configure time: it requires memory pools to be enabled ([configure.ac:99-100]()).

Sources: [configure.ac:95-103]()

### Git Version Tracking

The build system captures Git repository information for version tracking and debugging.

**Version Information Capture**

```mermaid
graph LR
    GitCheck["Check .git directory"]
    BranchCmd["git rev-parse --abbrev-ref HEAD"]
    HeadCmd["git rev-parse HEAD"]
    CountCmd["git rev-list HEAD | wc -l"]
    
    Branch["SSTCORE_GIT_BRANCH"]
    HeadSHA["SSTCORE_GIT_HEADSHA"]
    CommitCount["SSTCORE_GIT_COMMITCOUNT"]
    
    ConfigHeader["AC_DEFINE in sst_config.h"]
    
    GitCheck --> BranchCmd
    GitCheck --> HeadCmd
    GitCheck --> CountCmd
    
    BranchCmd --> Branch
    HeadCmd --> HeadSHA
    CountCmd --> CommitCount
    
    Branch --> ConfigHeader
    HeadSHA --> ConfigHeader
    CommitCount --> ConfigHeader
```

If the `.git` directory exists, the build captures the current branch, HEAD SHA, and commit count ([configure.ac:129-144]()). These values are embedded as C preprocessor macros (`SSTCORE_GIT_BRANCH`, `SSTCORE_GIT_HEADSHA`, `SSTCORE_GIT_COMMITCOUNT`) and displayed at simulation startup. For release tarballs without Git metadata, fallback values are used.

Sources: [configure.ac:129-154]()

### Output File Generation

The configuration script generates multiple output files from templates using `AC_CONFIG_FILES`:

**Generated Configuration Files**

| Template | Output | Purpose |
|----------|--------|---------|
| N/A | `Makefile` | Top-level build rules |
| N/A | `doc/Makefile` | Documentation build rules |
| `doc/Doxyfile.in` | `doc/Doxyfile` | Doxygen configuration |
| N/A | `share/Makefile` | CMake export files |
| `share/SSTConfig.cmake.in` | `share/SSTConfig.cmake` | CMake package config |
| `share/SSTConfigVersion.cmake.in` | `share/SSTConfigVersion.cmake` | CMake version info |
| `src/sst/sst.conf` | `src/sst/sstsimulator.conf` | Runtime configuration |
| N/A | `src/Makefile` | Source build rules |
| N/A | `src/sst/Makefile` | SST namespace build |
| `src/sst/sst.pc.in` | `src/sst/SST-${PACKAGE_VERSION}.pc` | pkg-config metadata |
| N/A | `src/sst/core/Makefile` | Core library build |
| `src/sst/core/build_info.h.in` | `src/sst/core/build_info.h` | Build metadata |

Template files use `@VARIABLE@` substitution to insert configuration values. The configuration script processes these at the end ([configure.ac:176-189]()).

Sources: [configure.ac:176-190]()

## Makefile System

The Makefile system consists of a hierarchy of `Makefile.am` files that define build rules, dependencies, and installation targets.

### Top-Level Makefile.am

The [Makefile.am:1-37]() file defines the top-level build structure.

**Makefile.am Structure**

```mermaid
graph TB
    TopLevel["Makefile.am<br/>Top-level"]
    
    SUBDIRS["SUBDIRS = share src doc<br/>Subdirectories to build"]
    EXTRA_DIST["EXTRA_DIST<br/>Files to include in tarball"]
    sstconf["sstconf_DATA<br/>Runtime config file"]
    dist_bin["dist_bin_SCRIPTS<br/>Installed scripts"]
    tests["tests/Makefile.inc<br/>Test definitions"]
    
    TopLevel --> SUBDIRS
    TopLevel --> EXTRA_DIST
    TopLevel --> sstconf
    TopLevel --> dist_bin
    TopLevel --> tests
    
    SUBDIRS --> ShareMake["share/Makefile.am"]
    SUBDIRS --> SrcMake["src/Makefile.am"]
    SUBDIRS --> DocMake["doc/Makefile.am"]
```

Key directives:
- **SUBDIRS**: Defines build order as `share`, `src`, `doc` ([Makefile.am:14-17]())
- **sstconf_DATA**: Installs `sstsimulator.conf` to `${sysconfdir}/sst` ([Makefile.am:19-20]())
- **EXTRA_DIST**: Includes documentation and scripts in distribution tarball ([Makefile.am:22-32]())
- **dist_bin_SCRIPTS**: Installs helper scripts like `sst-snippets.py` ([Makefile.am:36]())
- **tests/Makefile.inc**: Includes test framework definitions ([Makefile.am:34]())

Sources: [Makefile.am:1-37]()

### Documentation Makefile

The [doc/Makefile.am:1-32]() file controls API documentation generation.

**Documentation Build Targets**

```mermaid
graph LR
    doxygen_html["doxygen-html<br/>Target"]
    Doxyfile["Doxyfile<br/>Generated config"]
    DOXYGEN["@DOXYGEN@<br/>Doxygen executable"]
    html["html/<br/>Generated docs"]
    
    HaveDoxygen{"HAVE_DOXYGEN<br/>conditional"}
    
    doxygen_html --> HaveDoxygen
    HaveDoxygen -->|Yes| Doxyfile
    Doxyfile --> DOXYGEN
    DOXYGEN --> html
    HaveDoxygen -->|No| Error["Error: Doxygen not installed"]
```

The makefile defines conditional targets based on whether Doxygen was detected during configuration ([doc/Makefile.am:17-31]()). If available, `make html-local` or `make doxygen-html` generates API documentation by invoking Doxygen with the generated `Doxyfile`.

Sources: [doc/Makefile.am:1-32]()

## Build Process Flow

The complete Autotools build process consists of bootstrap, configuration, compilation, and installation phases.

**Complete Build Workflow**

```mermaid
sequenceDiagram
    participant User
    participant autogen["autogen.sh"]
    participant configure["./configure"]
    participant make
    participant install["make install"]
    
    Note over User,install: Bootstrap Phase
    User->>autogen: ./autogen.sh
    autogen->>autogen: Run libtoolize, aclocal, autoconf, automake
    autogen-->>User: configure script generated
    
    Note over User,install: Configuration Phase
    User->>configure: ./configure [options]
    configure->>configure: Detect compilers
    configure->>configure: Check dependencies
    configure->>configure: Process build options
    configure->>configure: Generate Makefiles and config.h
    configure-->>User: Build configured
    
    Note over User,install: Compilation Phase
    User->>make: make
    make->>make: Compile libsst-core.so
    make->>make: Build sstsim.x, sstinfo.x
    make->>make: Build test elements
    make-->>User: Binaries built
    
    Note over User,install: Installation Phase
    User->>install: make install
    install->>install: Install libraries to ${prefix}/lib
    install->>install: Install executables to ${prefix}/bin
    install->>install: Install headers to ${prefix}/include
    install->>install: Install config to ${sysconfdir}/sst
    install-->>User: Installation complete
```

Sources: [autogen.sh:1-27](), [configure.ac:1-191](), [Makefile.am:1-37]()

## Compiler and Linker Flag Management

The build system carefully manages compiler and linker flags for different purposes.

**Flag Propagation**

```mermaid
graph TB
    UserCFLAGS["User-specified<br/>CFLAGS/CXXFLAGS"]
    DetectedFlags["Auto-detected flags<br/>C++17, warnings, FP mode"]
    SST_CPPFLAGS["SST_CPPFLAGS<br/>-I$(top_srcdir)/src"]
    
    InternalBuild["Internal SST-Core build<br/>Full flags"]
    ExportedFlags["SST_EXPORT_CXXFLAGS<br/>Flags for element libraries"]
    
    ConfigHeader["sst_config.h<br/>SST_CXXFLAGS define"]
    PkgConfig["SST-*.pc file<br/>pkg-config data"]
    
    UserCFLAGS --> InternalBuild
    DetectedFlags --> InternalBuild
    SST_CPPFLAGS --> InternalBuild
    
    UserCFLAGS --> ExportedFlags
    DetectedFlags --> ExportedFlags
    
    ExportedFlags --> ConfigHeader
    ExportedFlags --> PkgConfig
```

The build system distinguishes between flags for compiling SST-Core itself and flags that external element libraries should use. The `export_flag_cleanup` shell function removes debug and optimization flags (`-g`, `-O*`, `-W*`) that are not needed by element libraries ([configure.ac:168-174]()). These cleaned flags are exported as `SST_EXPORT_CXXFLAGS` and embedded in the configuration header and pkg-config file.

Sources: [configure.ac:73](), [configure.ac:108-111](), [configure.ac:168-174]()

## Generated Artifacts

The Autotools build system produces several categories of artifacts.

**Build Artifacts**

| Category | Files | Location | Purpose |
|----------|-------|----------|---------|
| Configuration | `configure`, `config.status`, `sst_config.h` | Root, `src/sst/core/` | Platform-specific configuration |
| Libraries | `libsst-core.so`, `libcoreTestElement.so` | `src/sst/core/.libs/` | Core simulation library, test elements |
| Executables | `sstsim.x`, `sstinfo.x` | `src/sst/core/` | Main simulator, element discovery tool |
| Frontend Scripts | `sst`, `sst-info`, `sst-config`, `sst-register` | `src/sst/` | User-facing wrapper scripts |
| Metadata | `SST-*.pc`, `sstsimulator.conf` | `src/sst/`, `src/sst/` | pkg-config, runtime configuration |
| Documentation | `html/*` | `doc/` | Doxygen API documentation |

Sources: [configure.ac:176-189](), [Makefile.am:19-20]()

## Configuration Summary Output

After successful configuration, the script displays a detailed summary of the build configuration.

**Configuration Summary Sections**

The summary output ([configure.ac:192-273]()) includes:

1. **Build Environment**: Version, Git info, prefix, compilers, compiler versions, flags
2. **Options**: MPI enabled, mempool enabled, debug output, event tracking, profiling
3. **Dependencies**: Python version, HDF5 support, zlib support, curses library

This information helps developers verify the build configuration before compilation and troubleshoot configuration issues.

Sources: [configure.ac:192-273]()

## CMake Build System

The CMake build system is an experimental alternative to Autotools that provides similar functionality with a different toolchain.

### Key Files and Components

1. **experimental/CMakeLists.txt**: Top-level CMake configuration file
2. **src/sst/core/CMakeLists.txt**: Main library configuration
3. **experimental/cmake/*.cmake**: Custom CMake modules and functions
4. **experimental/cmake_configure_files/*.in**: Configuration templates

### CMake File Structure and Relationships

```mermaid
flowchart TD
    root["experimental/CMakeLists.txt"]
    sst_cmake["experimental/cmake/sst.cmake"]
    prevent_in_source["experimental/cmake/PreventInSourceBuilds.cmake"]
    config_h["experimental/cmake_configure_files/sst_config.h.in"]
    
    core["src/sst/core/CMakeLists.txt"]
    testelement["src/sst/core/testElements/CMakeLists.txt"]
    serialization["src/sst/core/serialization/CMakeLists.txt"]
    sync["src/sst/core/sync/CMakeLists.txt"]
    model_json["src/sst/core/model/json/CMakeLists.txt"]
    profile["src/sst/core/profile/CMakeLists.txt"]
    
    root --> sst_cmake
    root --> prevent_in_source
    root --> config_h
    
    root --> core
    core --> testelement
    core --> serialization
    core --> sync
    core --> model_json
    core --> profile
    
    sst_cmake --> config_h
```

Sources: [experimental/CMakeLists.txt:1-177](), [src/sst/core/CMakeLists.txt:1-276](), [experimental/cmake/sst.cmake:1-175](), [experimental/cmake/PreventInSourceBuilds.cmake:1-29](), [experimental/cmake_configure_files/sst_config.h.in:1-299]()

### CMake Build Process

Building with CMake requires an out-of-source build:

```mermaid
flowchart LR
    mkdir["mkdir build"]
    cd["cd build"]
    cmake["cmake .. [options]"]
    make["make"]
    install["make install"]
    
    mkdir --> cd
    cd --> cmake
    cmake --> make
    make --> install
```

Sources: [experimental/cmake/PreventInSourceBuilds.cmake:6-28]()

### CMake Configuration Options

The CMake build system supports options similar to the Autotools build:

| Option | Description | Default |
|--------|-------------|---------|
| `CMAKE_INSTALL_PREFIX` | Installation prefix | /usr/local |
| `SST_DISABLE_MPI` | Compile without MPI | OFF |
| `SST_ENABLE_HDF5` | Use HDF5 library | OFF |
| `SST_DISABLE_ZLIB` | Disable ZLIB compression | OFF |
| `SST_DISABLE_CURSES` | Disable curses library | OFF |
| `SST_DISABLE_MEM_POOLS` | Compile without using memory pools | OFF |
| `SST_ENABLE_EVENT_TRACKING` | Enable event tracking | OFF |
| `SST_ENABLE_DEBUG_OUTPUT` | Enable debug output | OFF |

Sources: [experimental/CMakeLists.txt:50-111]()

## Build Targets and Components

The build system produces several key targets:

### Executables

```mermaid
flowchart TB
    subgraph "Main Executables"
        sstsim["sstsim.x\n(Core simulator)"]
        sstinfo["sstinfo.x\n(Component discovery)"]
    end
    
    subgraph "Frontend Tools"
        sst["sst\n(Front-end launcher)"]
        sstinfo_tool["sst-info\n(Info tool wrapper)"]
        sstconfig["sst-config\n(Configuration tool)"]
        sstregister["sst-register\n(Component registration)"]
    end
    
    sstsim <-- "invokes" --> sst
    sstinfo <-- "invokes" --> sstinfo_tool
```

Sources: [src/sst/core/CMakeLists.txt:204-265]()

### Libraries

The build system compiles several libraries:

1. **sst-core-lib**: Main core functionality
2. **sst-config-lib**: Configuration utilities
3. **sst-boot-lib**: Boot-time utilities
4. **sst-env-lib**: Environment handling
5. **coreTestElement**: Core test elements

Sources: [src/sst/core/CMakeLists.txt:39-108](), [src/sst/core/CMakeLists.txt:192-202](), [src/sst/core/testElements/CMakeLists.txt:17-40]()

## Documentation Generation

Both build systems support generating documentation using Doxygen if available:

```mermaid
flowchart LR
    doxygen["Doxygen"]
    doxyfile["doc/Doxyfile"]
    makefile["doc/Makefile.am"]
    html["HTML Documentation"]
    
    doxygen --> doxyfile
    doxyfile --> html
    makefile --> |"make html-local"| html
```

Sources: [doc/Doxyfile.in:1-772](), [doc/Makefile.am:1-32](), [configure.ac:76-77]()

## Common Build Configurations

### Debug Build

For development and debugging:

```bash
# Autotools
./configure --enable-debug --enable-debug-event-tracking
make

# CMake
cmake -DSST_ENABLE_DEBUG_OUTPUT=ON -DSST_ENABLE_EVENT_TRACKING=ON ..
make
```

### Performance Build

For performance testing:

```bash
# Autotools
./configure --enable-profile
make

# CMake
cmake -DCMAKE_BUILD_TYPE=Release ..
make
```

Sources: [configure.ac:92-97](), [experimental/CMakeLists.txt:97-111]()

## Build Environment and Platform Support

The build system captures information about the build environment, including compiler versions, flags, and platform details:

```mermaid
flowchart LR
    subgraph "Build Environment Capture"
        git_info["Git branch/commit info"]
        compiler_info["Compiler identification"]
        flags["Compiler/linker flags"]
        config_h["sst_config.h"]
    end
    
    git_info --> config_h
    compiler_info --> config_h
    flags --> config_h
    
    config_h --> |"#include"| components["SST Components"]
```

Sources: [configure.ac:126-150](), [configure.ac:189-269](), [experimental/cmake_configure_files/sst_config.h.in:1-299]()

## Integration with Testing Framework

The build system includes targets for building and running tests:

```bash
# Run tests after building
make check
```

Sources: [Makefile.am:33](), [experimental/CMakeLists.txt:123]()

## Conclusion

The SST Core build system provides a flexible and powerful way to configure, compile, and install the SST Core framework. The primary Autotools-based system offers stability and comprehensive functionality, while the experimental CMake-based system provides an alternative for platforms where CMake is preferred.

For more information on configuration options and tools, see [Configuration Tools and Options](#4.2).

---

# Page: Runtime Configuration

# Runtime Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sst/core/config.cc](src/sst/core/config.cc)
- [src/sst/core/config.h](src/sst/core/config.h)
- [src/sst/core/configBase.cc](src/sst/core/configBase.cc)
- [src/sst/core/configBase.h](src/sst/core/configBase.h)
- [src/sst/core/configShared.cc](src/sst/core/configShared.cc)
- [src/sst/core/configShared.h](src/sst/core/configShared.h)
- [src/sst/core/main.cc](src/sst/core/main.cc)
- [src/sst/core/simulation.cc](src/sst/core/simulation.cc)
- [src/sst/core/simulation_impl.h](src/sst/core/simulation_impl.h)

</details>



This page documents the runtime configuration options available when executing SST simulations. It covers command-line arguments, environment variables, and configuration files that control simulation behavior at runtime. For information about the internal configuration system architecture and `Config`/`ConfigBase` class design, see [Configuration System](#3.1). For build-time configuration options, see [Build System (Autotools)](#4.1).

## Overview

SST-Core's runtime configuration is controlled through three primary sources that are processed in a specific precedence order:

1. **Command-line arguments** - options passed directly to the `sst` executable
2. **Environment variables** - system environment settings (e.g., `SST_LIB_PATH`)
3. **Configuration file** - settings from `sstsimulator.conf`

The configuration system is implemented through a hierarchy of classes (`ConfigBase`, `ConfigShared`, `Config`) that provide parsing, validation, and access to configuration options throughout the simulation lifecycle.

Sources: [src/sst/core/config.h](), [src/sst/core/configBase.h](), [src/sst/core/configShared.h]()

## Configuration Sources and Precedence

The following diagram illustrates how configuration options are processed from multiple sources and their precedence order:

```mermaid
graph TB
    CLI["Command-Line Arguments<br/>(argc, argv)"]
    ENV["Environment Variables<br/>(SST_LIB_PATH, etc.)"]
    FILE["Configuration File<br/>(sstsimulator.conf)"]
    SDL["SDL Model File<br/>(Python/JSON)"]
    
    CLI --> ConfigParse["Config::parseCmdLine()"]
    ENV --> EnvQuery["EnvironmentConfiguration"]
    FILE --> EnvQuery
    
    ConfigParse --> ConfigObj["Config Object<br/>(options vector)"]
    EnvQuery --> ConfigObj
    SDL --> ModelOptions["Model Options<br/>(--model-options)"]
    ModelOptions --> ConfigObj
    
    ConfigObj --> Precedence["Precedence Resolution"]
    
    Precedence --> FinalConfig["Final Configuration<br/>Used by Simulation"]
    
    Note1["1. Command-line overrides all"]
    Note2["2. SDL options override defaults"]
    Note3["3. Environment variables"]
    Note4["4. Config file defaults"]
    
    Precedence -.-> Note1
    Precedence -.-> Note2
    Precedence -.-> Note3
    Precedence -.-> Note4
```

**Precedence Order (Highest to Lowest):**
1. Command-line arguments (always highest priority)
2. Options set in SDL model files via `setOptionFromModel()`
3. Environment variables (e.g., `SST_LIB_PATH`)
4. Options from `sstsimulator.conf` configuration file

Sources: [src/sst/core/config.cc:415-554](), [src/sst/core/configShared.cc:73-152]()

## Command-Line Argument Processing

### Option Definition Architecture

Command-line options are defined using a macro-based system with three key classes:

```mermaid
graph TB
    subgraph "Option Definition Classes"
        OptDef["OptionDefinition<br/>(base class)"]
        OptDefImpl["OptionDefinitionImpl&lt;T&gt;<br/>(single value)"]
        OptDefPair["OptionDefinitionPair&lt;T,U&gt;<br/>(two values)"]
        OptDefNoVar["OptionDefinitionNoVar<br/>(no storage)"]
    end
    
    subgraph "Macros"
        DECLARE["SST_CONFIG_DECLARE_OPTION"]
        DECLARE_PAIR["SST_CONFIG_DECLARE_OPTION_PAIR"]
        DECLARE_NOVAR["SST_CONFIG_DECLARE_OPTION_NOVAR"]
    end
    
    subgraph "Storage"
        VarStorage["Member variable<br/>(name_)"]
        AccessorFunc["Accessor function<br/>(name())"]
    end
    
    DECLARE --> OptDefImpl
    DECLARE_PAIR --> OptDefPair
    DECLARE_NOVAR --> OptDefNoVar
    
    OptDefImpl -.inherits.-> OptDef
    OptDefPair -.inherits.-> OptDef
    OptDefNoVar -.inherits.-> OptDef
    
    OptDefImpl --> VarStorage
    OptDefImpl --> AccessorFunc
    OptDefPair --> VarStorage
```

Each option has:
- A long name (e.g., `--num-threads`)
- An optional short name (e.g., `-n`)
- A parsing function (validates and converts argument string)
- Optional extended help function
- Annotations (e.g., 'S' for SDL-settable, 'R' for restart-preserved)

Sources: [src/sst/core/configBase.h:66-497](), [src/sst/core/config.h:408-479]()

### Parsing Flow

```mermaid
sequenceDiagram
    participant Main as main()
    participant Config as Config
    participant GetOpt as getopt_long()
    participant Parser as Option Parser
    participant OptDef as OptionDefinition
    
    Main->>Config: parseCmdLine(argc, argv)
    Config->>Config: Build long_options array
    
    loop For each argument
        Config->>GetOpt: Parse next option
        GetOpt-->>Config: option_index, optarg
        
        alt Long option
            Config->>Config: Lookup in options vector
            Config->>OptDef: parse(optarg)
            OptDef->>Parser: Custom parsing function
            Parser-->>OptDef: Success/Error
            OptDef-->>Config: Status
        else Short option
            Config->>Config: Lookup in short_options map
            Config->>OptDef: parse(optarg)
            OptDef->>Parser: Custom parsing function
            Parser-->>OptDef: Success/Error
            OptDef-->>Config: Status
        else Unknown option
            Config->>Config: printUsage()
        end
    end
    
    Config->>Config: checkArgsAfterParsing()
    Config-->>Main: Status code
```

The parsing process uses GNU `getopt_long()` to process arguments, then dispatches to custom parsing functions for each option. Parsing functions are defined in the `StandardConfigParsers` namespace or as custom member functions.

Sources: [src/sst/core/configBase.cc:414-554](), [src/sst/core/config.cc:36-76]()

## Major Configuration Option Categories

### Basic Simulation Control Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--num-threads` `-n` | `uint32_t` | 1 | Number of parallel threads per rank |
| `--sdl-file` | `std::string` | "NONE" | Input SDL configuration file |
| `--stop-at` | `std::string` | "0ns" | Simulation time to stop execution |
| `--exit-after` | `uint32_t` | 0 | Wall-clock time (seconds) to stop |
| `--timebase` | `std::string` | "1ps" | Core atomic timebase unit |
| `--partitioner` | `std::string` | "sst.linear" | Partitioner for parallel runs |

Sources: [src/sst/core/config.cc:410-456]()

### Output and Verbosity Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--verbose` `-v` | `int32_t` | 0 | Verbosity level (incremental or explicit) |
| `--output-directory` | `std::string` | (cwd) | Directory for output files |
| `--output-prefix-core` | `std::string` | "@x SST Core: " | Prefix for core output messages |
| `--print-timing-info` | `int` | 0 | Print performance timing information |
| `--timing-info-json` | `std::string` | "" | JSON file for timing data |

Sources: [src/sst/core/config.cc:410-429](), [src/sst/core/configShared.cc:51-59]()

### Checkpointing Options

```mermaid
graph LR
    subgraph "Checkpoint Options"
        Enable["--checkpoint-enable"]
        Prefix["--checkpoint-prefix"]
        Format["--checkpoint-name-format"]
        WallPeriod["--checkpoint-wall-period"]
        SimPeriod["--checkpoint-sim-period"]
        Load["--load-from-checkpoint"]
    end
    
    subgraph "Generated Files"
        Dir["checkpoint_dir/"]
        Registry[".sstcpt registry file"]
        Globals["_globals.bin"]
        ThreadData["_rank_thread.bin files"]
    end
    
    Enable --> Dir
    Prefix --> Dir
    Format --> Dir
    WallPeriod --> Registry
    SimPeriod --> Registry
    
    Dir --> Registry
    Dir --> Globals
    Dir --> ThreadData
    
    Load -.reads.-> Registry
```

**Key Checkpoint Options:**
- `--checkpoint-enable`: Enables checkpointing
- `--checkpoint-prefix`: Base name for checkpoint directories/files (default: "checkpoint")
- `--checkpoint-wall-period`: Wall-clock interval for checkpoints (format: `HH:MM:SS`, `MM:SS`, or `Ss`)
- `--checkpoint-sim-period`: Simulated time interval for checkpoints (must include units: `s` or `Hz`)
- `--checkpoint-name-format`: Format string for checkpoint filenames (uses `%p`, `%n`, `%t` placeholders)
- `--load-from-checkpoint`: Start from a checkpoint file (specify `.sstcpt` registry file)

Sources: [src/sst/core/config.cc:584-624](), [src/sst/core/config.cc:196-281]()

### Profiling and Debug Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--enable-profiling` | `std::string` | "" | Enable profiling points (semicolon-separated) |
| `--profiling-output` | `std::string` | "stdout" | Output file for profiling data |
| `--run-mode` | `SimulationRunMode` | BOTH | Run mode: `init`, `run`, or `both` |
| `--interactive-console` | `std::string` | "" | Interactive console type |
| `--rank-seq-startup` | `bool` | false | Serialize initialization by rank |
| `--debug-file` | `std::string` | "/dev/null" | File for core debug output |

**Profiling Point Format:**
```
name:type(params)[point]
```
Where:
- `name`: Tool name shown in output
- `type`: ELI-format type (e.g., `sst.profile.handler.clock.count`)
- `params`: Optional key=value parameters
- `point`: Profiling point (`clock`, `event`, or `sync`)

Sources: [src/sst/core/config.cc:516-536](), [src/sst/core/config.cc:132-162]()

### Signal Handling and Real-Time Actions

```mermaid
graph TB
    subgraph "Signal Configuration"
        SigUSR1["--sigusr1"]
        SigUSR2["--sigusr2"]
        SigALRM["--sigalrm"]
        DisableSig["--disable-signal-handlers"]
    end
    
    subgraph "Real-Time Actions"
        ExitClean["sst.rt.exit.clean"]
        ExitEmerg["sst.rt.exit.emergency"]
        Status["sst.rt.status.core"]
        StatusAll["sst.rt.status.all"]
        Checkpoint["sst.rt.checkpoint"]
        Heartbeat["sst.rt.heartbeat"]
        Interactive["sst.rt.interactive"]
    end
    
    SigUSR1 --> Status
    SigUSR2 --> StatusAll
    SigALRM --> Checkpoint
    SigALRM --> Heartbeat
    
    DisableSig -.disables.-> SigUSR1
    DisableSig -.disables.-> SigUSR2
    DisableSig -.disables.-> SigALRM
```

**Default Signal Bindings:**
- `SIGUSR1`: `sst.rt.status.core` (brief status report)
- `SIGUSR2`: `sst.rt.status.all` (detailed status with components)
- `SIGINT/SIGTERM`: `sst.rt.exit.emergency` (emergency shutdown)

**SIGALRM Format:**
```
--sigalrm="action(interval=TIME);action2(interval=TIME2)"
```

Sources: [src/sst/core/config.cc:164-193](), [src/sst/core/simulation.cc:365-417]()

## Environment Variables

The following environment variables affect SST-Core runtime behavior:

### Library Path Configuration

**`SST_LIB_PATH`**
- Purpose: Specifies paths to search for element libraries
- Priority: Overrides paths from `sstsimulator.conf` but can be overridden by `--lib-path`
- Format: Colon-separated list of directory paths
- Example: `SST_LIB_PATH=/usr/local/lib/sst:/opt/sst/lib`

**Search Order for Element Libraries:**
1. `--lib-path` (command-line, if specified - replaces all)
2. `--add-lib-path` (command-line, prepended to path)
3. `SST_LIB_PATH` environment variable
4. Paths from `sstsimulator.conf` with `*_LIBDIR` keys
5. `LD_LIBRARY_PATH` (for bootstrap only, not Factory)

Sources: [src/sst/core/configShared.cc:73-152]()

### Other Environment Variables

**`SST_CONFIG_PYTHON_COVERAGE`**
- Purpose: Enable Python coverage tracking (requires Python 3.9+)
- Values: `1`, `yes`, `on`, `true`, `t` (case-insensitive)
- Alternative: Use `--enable-python-coverage` command-line flag

**`COLUMNS`**
- Purpose: Override terminal width for help text formatting
- Used by: `printUsage()` when displaying command-line help

Sources: [src/sst/core/config.cc:508-514](), [src/sst/core/configBase.cc:287-291]()

## Configuration File (sstsimulator.conf)

The `sstsimulator.conf` file is an INI-style configuration file that provides default settings for SST installations. It is typically located in system or user configuration directories.

### File Structure

```ini
[SectionName]
KEY=value
ANOTHER_KEY=value

[ElementLibrary]
ELEMENT_LIBDIR=/path/to/element/lib
ELEMENT_EXT_LIBDIR=/path/to/external/lib
```

### Key Patterns

**Library Directory Keys:**
- Keys ending in `LIBDIR` are automatically added to the element search path
- Keys containing `_EXT_` can be excluded with `getLibPath(exclude_ext_paths=true)`
- Example: `MERCURY_LIBDIR=/opt/mercury/lib`

**Processing:**
The configuration file is parsed by `EnvironmentConfiguration` class and merged with command-line and environment variable settings:

```mermaid
graph TB
    ConfFile["sstsimulator.conf"]
    EnvConfig["EnvironmentConfiguration"]
    Groups["Configuration Groups"]
    Keys["Key-Value Pairs"]
    LibPath["Library Path Assembly"]
    
    ConfFile --> EnvConfig
    EnvConfig --> Groups
    Groups --> Keys
    Keys --> LibPath
    
    LibPath --> FilterLIBDIR["Filter keys ending<br/>in 'LIBDIR'"]
    FilterLIBDIR --> CheckExt["Check for '_EXT_'<br/>pattern"]
    CheckExt --> BuildPath["Build colon-separated<br/>path string"]
```

Sources: [src/sst/core/configShared.cc:96-132]()

## Configuration Processing in Simulation Lifecycle

The following diagram shows how configuration is used throughout simulation initialization:

```mermaid
sequenceDiagram
    participant Main as main()
    participant Config as Config
    participant SimImpl as Simulation_impl
    participant Factory as Factory
    participant Model as Model Generator
    
    Main->>Config: initialize(num_ranks, first_rank)
    Main->>Config: parseCmdLine(argc, argv)
    Config->>Config: Parse options into variables
    
    Main->>Model: createConfigGraph()
    Note over Model: Uses Config options<br/>(verbose, parallel_load, etc.)
    Model-->>Main: ConfigGraph
    
    Main->>Factory: requireLibrary()
    Factory->>Config: getLibPath()
    Config-->>Factory: Library search paths
    
    Main->>SimImpl: createSimulation(rank, num_ranks)
    SimImpl->>Config: Access runtime options
    Note over SimImpl: runMode, timebase,<br/>timeVortex type, etc.
    
    SimImpl->>SimImpl: setupSimActions()
    Note over SimImpl: Configure heartbeats,<br/>checkpoints, signals
    
    SimImpl->>SimImpl: initialize(), setup(), run()
    Note over SimImpl: Use Config throughout<br/>execution
```

**Key Access Points:**
- `Simulation_impl::config` - static Config object accessible throughout core
- `Config::verbose()` - accessed for output control
- `Config::timeBase()` - used by TimeLord for time conversion setup
- `Config::runMode()` - controls which simulation phases execute
- `Config::heartbeat_*` - configures heartbeat actions
- `Config::checkpoint_*` - configures checkpoint behavior

Sources: [src/sst/core/main.cc:856-870](), [src/sst/core/simulation.cc:271-350]()

## Checkpoint and Restart Configuration

### Checkpoint File Naming

The checkpoint filename format is controlled by `--checkpoint-name-format` with these placeholders:

| Placeholder | Replacement |
|-------------|-------------|
| `%p` | Checkpoint prefix (from `--checkpoint-prefix`) |
| `%n` | Checkpoint index (starts at 1, increments) |
| `%t` | Current simulated time in cycles |

**Default Format:** `%p_%n_%t/%p_%n_%t` (same for directory and filename)

**Example:**
With prefix="checkpoint", index=2, time=5000:
```
checkpoint_2_5000/checkpoint_2_5000.sstcpt
checkpoint_2_5000/checkpoint_2_5000_globals.bin
checkpoint_2_5000/checkpoint_2_5000_0_0.bin
checkpoint_2_5000/checkpoint_2_5000_1_0.bin
```

### Configuration Preservation Through Restart

Options annotated with 'R' are preserved through checkpoint/restart:

```mermaid
graph LR
    subgraph "Original Run"
        OrigConfig["Config Object<br/>(all options)"]
        Checkpoint["Checkpoint Files"]
    end
    
    subgraph "Restart Run"
        NewCmdLine["New Command Line<br/>(may override)"]
        RestoredConfig["Restored Config"]
        FinalConfig["Final Config"]
    end
    
    OrigConfig --> Checkpoint
    Checkpoint --> RestoredConfig
    NewCmdLine --> FinalConfig
    RestoredConfig --> FinalConfig
    
    Note["Options with 'R' annotation<br/>carry over unless 'X' annotated<br/>or set on command line"]
    FinalConfig -.-> Note
```

The `merge_checkpoint_options()` method copies options from the checkpointed config, unless they were set on the command line for the restart run or are marked with 'X' (restart-excluded).

Sources: [src/sst/core/config.cc:311-333](), [src/sst/core/config.h:355-358]()

## Configuration Object Serialization

For checkpoint/restart support, the `Config` object is serialized:

```mermaid
graph TB
    subgraph "Serialization Process"
        ConfigObj["Config Object"]
        SerLoop["For each option in<br/>options vector"]
        OptDefSer["OptionDefinition::serialize()"]
        Serializer["serializer object"]
    end
    
    ConfigObj --> SerLoop
    SerLoop --> OptDefSer
    OptDefSer --> Serializer
    
    Serializer --> BinData["Binary checkpoint data"]
    
    BinData -.restart.-> Deserialize["Deserialize"]
    Deserialize --> NewConfig["Restored Config"]
```

**Implementation Details:**
- `Config::serialize_order()` iterates through all option definitions
- Each `OptionDefinition` calls `Impl::option_serialize_data()` for its value(s)
- Type-specific serialization is implemented in `configBaseSer.cc` (for sstsim.x) or empty stubs in `configBaseSerEmpty.cc` (for bootstrap executables)

Sources: [src/sst/core/config.cc:301-308](), [src/sst/core/configBase.h:105-107]()

## Common Runtime Configuration Patterns

### Running a Basic Simulation

```bash
sst --num-threads=4 --verbose --stop-at="1ms" model.py
```

### Enabling Profiling

```bash
sst --enable-profiling="events:sst.profile.handler.event.time.high_resolution[event]" \
    --profiling-output=profile.txt \
    model.py
```

### Checkpoint Every Simulated Second

```bash
sst --checkpoint-enable \
    --checkpoint-prefix=my_sim \
    --checkpoint-sim-period="1s" \
    --checkpoint-name-format="%p_%t/%p_%t" \
    model.py
```

### Restart from Checkpoint

```bash
sst --num-threads=4 \
    my_sim/my_sim_1000000.sstcpt
```

### Signal Handlers for Long Runs

```bash
sst --sigusr1=sst.rt.status.core \
    --sigalrm="sst.rt.checkpoint(interval=1h);sst.rt.heartbeat(interval=15m)" \
    --exit-after=8:00:00 \
    model.py
```

Sources: [src/sst/core/config.cc:400-624](), [src/sst/core/main.cc:798-1050]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/format-diff](scripts/format-diff)
- [src/sst/core/elemLoader.cc](src/sst/core/elemLoader.cc)
- [src/sst/core/elemLoader.h](src/sst/core/elemLoader.h)
- [src/sst/core/factory.cc](src/sst/core/factory.cc)
- [src/sst/core/factory.h](src/sst/core/factory.h)
- [src/sst/core/model/xmlToPython.py](src/sst/core/model/xmlToPython.py)
- [src/sst/core/sstinfo.cc](src/sst/core/sstinfo.cc)
- [src/sst/core/sstinfo.h](src/sst/core/sstinfo.h)
- [src/sst/core/testingframework/readme.md](src/sst/core/testingframework/readme.md)
- [src/sst/core/testingframework/sst_test_engine_loader.py](src/sst/core/testingframework/sst_test_engine_loader.py)
- [src/sst/core/testingframework/sst_unittest.py](src/sst/core/testingframework/sst_unittest.py)
- [src/sst/core/testingframework/sst_unittest_parameterized.py](src/sst/core/testingframework/sst_unittest_parameterized.py)
- [src/sst/core/testingframework/sst_unittest_support.py](src/sst/core/testingframework/sst_unittest_support.py)
- [src/sst/core/testingframework/test_engine.py](src/sst/core/testingframework/test_engine.py)
- [src/sst/core/testingframework/test_engine_globals.py](src/sst/core/testingframework/test_engine_globals.py)
- [src/sst/core/testingframework/test_engine_junit.py](src/sst/core/testingframework/test_engine_junit.py)
- [src/sst/core/testingframework/test_engine_support.py](src/sst/core/testingframework/test_engine_support.py)
- [src/sst/core/testingframework/test_engine_unittest.py](src/sst/core/testingframework/test_engine_unittest.py)
- [src/sst/core/warnmacros.h](src/sst/core/warnmacros.h)
- [tests/testsuite_default_sstinfo.py](tests/testsuite_default_sstinfo.py)
- [tests/testsuite_testengine_testing.py](tests/testsuite_testengine_testing.py)

</details>



This page provides a comprehensive overview of the development process and testing framework for the SST-Core project. It covers how to write tests, run the test suite, and contribute code to the project. For information about the actual Element Library Interface (ELI) that enables component development, see [Element Library Interface (ELI)](#5.3).

## Testing Framework Architecture

SST-Core includes a robust testing framework built on Python's unittest module with custom extensions to support SST-specific testing requirements. The framework enables both unit testing and integration testing of simulation components and core functionality.

```mermaid
flowchart TB
    subgraph "Test Execution Framework"
        TestEngine["TestEngine"]
        SSTTestCase["SSTTestCase"]
        TestRunner["SSTTextTestRunner"]
        TestResult["SSTTextTestResult"]
        TestSuite["SSTTestSuite"]
        JUnitReport["JUnitTestSuite"]
    end
    
    subgraph "Support Systems"
        SSTUnitTestSupport["Support Functions"]
        ConfigAccess["Configuration Access"]
        SkipLogic["Test Skipping Logic"]
        Logging["Logging System"]
        Parameterized["Parameterized Tests"]
    end
    
    subgraph "Command Line Interface"
        CLI["sst-test-core / sst-test-elements"]
        Loader["sst_test_engine_loader.py"]
    end
    
    CLI --> Loader
    Loader --> TestEngine
    TestEngine --> TestSuite
    TestSuite --> SSTTestCase
    TestEngine --> TestRunner
    TestRunner --> TestResult
    TestResult --> JUnitReport
    
    SSTTestCase --> SSTUnitTestSupport
    SSTUnitTestSupport --> ConfigAccess
    SSTUnitTestSupport --> SkipLogic
    SSTUnitTestSupport --> Logging
    SSTTestCase --> Parameterized
```

Sources: [src/sst/core/testingframework/test_engine.py:102-169](), [src/sst/core/testingframework/sst_unittest.py:43-226](), [src/sst/core/testingframework/test_engine_unittest.py:110-257]()

## Writing Tests

SST tests are Python classes that extend the `SSTTestCase` base class. This class provides specialized methods for running SST simulations and verifying their results.

### SSTTestCase

The core of the testing framework is the `SSTTestCase` class which extends Python's `unittest.TestCase`. 

```mermaid
classDiagram
    class unittest.TestCase {
        +setUp()
        +tearDown()
        +setUpClass()
        +tearDownClass()
        +assert methods...
    }
    
    class SSTTestCase {
        +initializeClass(testname)
        +setUp()
        +tearDown()
        +setUpClass()
        +tearDownClass()
        +get_testsuite_name()
        +get_testcase_name()
        +get_testsuite_dir()
        +get_test_output_run_dir()
        +get_test_output_tmp_dir()
        +get_test_runtime_sec()
        +run_sst(sdl_file, out_file, ...)
    }
    
    unittest.TestCase <|-- SSTTestCase
```

Sources: [src/sst/core/testingframework/sst_unittest.py:43-226]()

### Creating a Test

Here's an example of how to create a basic test case:

1. Create a Python file with a name matching the pattern `testsuite_<type>_<name>.py`
2. Import the necessary modules
3. Create a class that extends `SSTTestCase`
4. Implement test methods that start with `test_`

```python
# Example test case
import sst
from sst_unittest import SSTTestCase

class MyTestCase(SSTTestCase):
    def test_simple_simulation(self):
        # Run an SST simulation
        out_file = self.get_test_output_run_dir() + "/test_output.txt"
        self.run_sst(
            sdl_file="path/to/model.py",
            out_file=out_file,
            timeout_sec=60
        )
        
        # Verify the results
        with open(out_file, 'r') as f:
            output = f.read()
        self.assertIn("Simulation completed successfully", output)
```

### Running SST Simulations

The most important method provided by `SSTTestCase` is `run_sst()`, which launches an SST simulation and monitors its execution. This method handles both serial and parallel (MPI) runs.

Key parameters for `run_sst()`:

- `sdl_file`: The Python model file to simulate
- `out_file`: Where to save simulation output
- `num_ranks`: Number of MPI ranks (default from command line)
- `num_threads`: Number of threads (default from command line)
- `timeout_sec`: Maximum allowed runtime in seconds (default 120)
- `expected_rc`: Expected return code (default 0)

Sources: [src/sst/core/testingframework/sst_unittest.py:232-382]()

### Support Functions

The testing framework provides numerous support functions for file operations, configuration access, platform detection, and more:

- **Configuration access**: Functions to access SST configuration files and build settings
- **Platform detection**: Functions to detect OS type, version, and capabilities
- **Logging utilities**: Various logging functions with different severity levels
- **Test skipping**: Skip tests based on system capabilities or test scenarios

Sources: [src/sst/core/testingframework/sst_unittest_support.py:76-388](), [src/sst/core/testingframework/sst_unittest_support.py:389-468]()

### Parameterized Tests

For testing with multiple input combinations, the framework supports parameterized tests through the `parameterized` decorator:

```python
from sst_unittest import SSTTestCase
from sst_unittest_parameterized import parameterized

class ParameterizedTestCase(SSTTestCase):
    @parameterized([
        ("small", 10),
        ("medium", 100),
        ("large", 1000),
    ])
    def test_simulation_scaling(self, name, size):
        # Run a simulation with the given size parameter
        sdl_file = f"models/test_{name}.py"
        out_file = self.get_test_output_run_dir() + f"/test_{name}.txt"
        self.run_sst(
            sdl_file=sdl_file,
            out_file=out_file,
            other_args=f"--size={size}"
        )
        # Assert results here
```

Sources: [src/sst/core/testingframework/sst_unittest_parameterized.py:312-383]()

## Running Tests

SST-Core provides built-in commands for running the test suite:

- `sst-test-core`: Runs the SST-Core test suite
- `sst-test-elements`: Runs tests for registered SST Elements

### Command-Line Options

The test engine accepts numerous command-line options:

```
# Basic usage
sst-test-core [-v|--verbose] [-d|--debug] [-c|--concurrent[=N]]

# Test selection
sst-test-core [-y|--testsuite_types TYPE] [-p|--list_of_paths PATH] [-e|--test_names NAME]

# Test execution
sst-test-core [-r|--ranks N] [-t|--threads N] [-a|--sst_run_args "ARGS"]

# Output control
sst-test-core [-o|--out_dir DIR] [-z|--logfailmode] [-l|--list_testsuites]
```

Sources: [src/sst/core/testingframework/test_engine.py:214-298]()

### Test Discovery Process

```mermaid
flowchart TD
    Start["Start Test Engine"] --> ParseArgs["Parse Command-Line Arguments"]
    ParseArgs --> CreateDirs["Create Output Directories"]
    CreateDirs --> LoadConf["Load Configuration Files"]
    LoadConf --> FindTests["Find Test Suites"]
    
    FindTests --> TestPaths{Paths Specified?}
    TestPaths -->|Yes| CheckPath["Check Each Path"]
    TestPaths -->|No| GetFromConf["Get Paths from Config"]
    
    GetFromConf --> CheckPath
    CheckPath --> IsDir{Is Directory?}
    IsDir -->|Yes| FindPattern["Find Files Matching Pattern"]
    IsDir -->|No| AddFile["Add File Directly"]
    
    FindPattern --> WildcardSpec{Using Wildcards?}
    WildcardSpec -->|Yes| MatchWild["testsuite_<wildcard>.py"]
    WildcardSpec -->|No| MatchType["testsuite_<type>_*.py"]
    
    MatchWild --> AddSuites["Add Matching Suites"]
    MatchType --> TypeAll{Type='all'?}
    TypeAll -->|Yes| MatchAll["testsuite_*.py"]
    TypeAll -->|No| MatchSpecific["testsuite_<type>_*.py"]
    
    MatchAll --> AddSuites
    MatchSpecific --> AddSuites
    AddFile --> AddSuites
    
    AddSuites --> NameFilter{Test Names Specified?}
    NameFilter -->|Yes| PruneTests["Keep Only Named Tests"]
    NameFilter -->|No| AllTests["Keep All Tests"]
    
    PruneTests --> RunTests["Run Tests"]
    AllTests --> RunTests
```

Sources: [src/sst/core/testingframework/test_engine.py:462-498]()

### Test Execution

Tests can be run in two modes:

1. **Sequential mode**: Tests run one after another (default)
2. **Concurrent mode**: Tests run in parallel with multiple threads using the `-c` option

The execution process includes:

1. Setup phase: Initializing test environment and preparing output directories
2. Discovery phase: Finding test suites based on patterns and paths
3. Execution phase: Running the tests and collecting results
4. Reporting phase: Generating console output and JUnit XML reports

Sources: [src/sst/core/testingframework/test_engine_unittest.py:546-744](), [src/sst/core/testingframework/test_engine.py:142-193]()

## Development Process

### Contributing Code

The SST-Core project follows a structured development process managed through GitHub. The general workflow for contributing code is:

```mermaid
flowchart TD
    Fork["Fork SST-Core Repository"] --> Clone["Clone Fork Locally"]
    Clone --> SetupRemote["Setup Official Remote"]
    SetupRemote --> CreateBranch["Create Feature Branch"]
    CreateBranch --> Develop["Make Code Changes"]
    Develop --> FormatCheck["Run Formatting Check"]
    FormatCheck --> Test["Run Tests Locally"]
    Test --> Push["Push to Fork"]
    Push --> PR["Create Pull Request to devel"]
    PR --> AutoTest["AutoTester Runs"]
    AutoTest --> Review["SST Team Reviews"]
    Review --> |"Approved"| Merge["Merged to devel"]
    Merge --> Nightly["Nightly Testing"]
    Nightly --> |"Pass"| MasterMerge["Merged to master"]
```

Sources: [CONTRIBUTING.md:1-188]()

### Code Formatting Standards

SST-Core uses a strict code formatting standard, enforced by clang-format:

- Code must adhere to the style specified in the `.clang-format` file
- PRs are automatically checked for formatting compliance
- A script `clang-format-test.sh` is provided to check and fix formatting
- PRs will not proceed with testing until formatting checks pass

Sources: [CONTRIBUTING.md:28-30](), [scripts/format-diff:1-74]()

### Testing Requirements

When submitting code changes:

1. **Bug fixes**:
   - Create a "Bug Report" issue describing the bug
   - Create a branch from `devel` with the fix
   - Submit a PR targeting the `devel` branch

2. **New features**:
   - Open a "Feature Request" issue at least two weeks before PR submission
   - Apply the "In Process" label when development starts
   - Implement the feature with proper testing
   - Submit a PR targeting the `devel` branch with reference to the issue

3. **Testing requirements**:
   - All PRs must include tests for new functionality
   - Tests must pass in both serial and parallel configurations
   - Tests should be comprehensive and validate the feature's behavior

Sources: [CONTRIBUTING.md:138-169](), [CONTRIBUTING.md:29-33]()

### Automated Testing

SST uses a multi-stage testing approach:

1. **PR Testing**: The AutoTester automatically runs tests when a PR is approved
2. **Nightly Testing**: Full regression testing across all supported platforms
3. **Continuous Integration**: Tests run on various OS configurations

Pull requests follow a rigorous testing process before being merged:

1. PR marked with "AT: PRE-TEST INSPECTED" tag
2. AutoTester builds and tests across multiple platforms
3. If tests pass, PR is manually merged by SST-Core team
4. Nightly testing validates the `devel` branch
5. Successful nightly tests trigger automatic merge to `master`

Sources: [CONTRIBUTING.md:173-188]()

## Advanced Testing Features

### Test Scenarios

The testing framework supports "scenarios" that can be used to conditionally skip tests:

```python
from sst_unittest import SSTTestCase
from sst_unittest_support import skip_on_scenario

class ScenarioTestCase(SSTTestCase):
    @skip_on_scenario("fast_test", "Skipped in fast test mode")
    def test_long_simulation(self):
        # A long-running test that will be skipped when the "fast_test" scenario is active
        pass
```

To activate scenarios, use the `-s` or `--scenarios` option:

```
sst-test-core -s fast_test
```

Sources: [src/sst/core/testingframework/sst_unittest_support.py:380-391]()

### Configuration-Aware Testing

Tests can query the build configuration to adapt their behavior:

```python
from sst_unittest import SSTTestCase
from sst_unittest_support import sst_core_config_include_file_get_value

class ConfigAwareTest(SSTTestCase):
    def test_feature(self):
        # Check if a feature was enabled in the build
        have_feature = sst_core_config_include_file_get_value("HAVE_FEATURE", bool, False)
        if not have_feature:
            self.skipTest("Feature not enabled in build")
        
        # Test the feature
        # ...
```

Sources: [src/sst/core/testingframework/sst_unittest_support.py:483-507]()

### Output Handling

The testing framework handles different types of output:

- Console output with different verbosity levels
- JUnit XML reports for CI integration
- Failure logs for debugging
- Per-rank output merging for parallel tests

JUnit reports are automatically generated in the XML output directory and can be integrated with CI systems:

```
<testsuites name="SST TESTING FRAMEWORKS" disabled="0" errors="0" failures="0" tests="42" time="123.45">
  <testsuite name="test_core_basic" tests="10" failures="0" errors="0" skipped="0" time="45.67">
    <testcase classname="test_core_basic.BasicTest" name="test_simulation" time="12.34"/>
    <!-- More test cases -->
  </testsuite>
  <!-- More test suites -->
</testsuites>
```

Sources: [src/sst/core/testingframework/test_engine_junit.py:55-101](), [src/sst/core/testingframework/test_engine_unittest.py:258-437]()

## Conclusion

The SST testing framework provides a robust environment for developing and testing SST-Core components. By following the established development process and utilizing the testing tools, contributors can ensure high-quality contributions that maintain the stability and reliability of the SST simulation environment.

For more details on specific testing subsystems, refer to:
- [Testing Framework](#5.1) for detailed information on the testing framework
- [Contributing to SST-Core](#5.2) for more information on the contribution process
- [Element Library Interface (ELI)](#5.3) for guides on developing components

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/format-diff](scripts/format-diff)
- [src/sst/core/model/xmlToPython.py](src/sst/core/model/xmlToPython.py)
- [src/sst/core/testingframework/readme.md](src/sst/core/testingframework/readme.md)
- [src/sst/core/testingframework/sst_test_engine_loader.py](src/sst/core/testingframework/sst_test_engine_loader.py)
- [src/sst/core/testingframework/sst_unittest.py](src/sst/core/testingframework/sst_unittest.py)
- [src/sst/core/testingframework/sst_unittest_parameterized.py](src/sst/core/testingframework/sst_unittest_parameterized.py)
- [src/sst/core/testingframework/sst_unittest_support.py](src/sst/core/testingframework/sst_unittest_support.py)
- [src/sst/core/testingframework/test_engine.py](src/sst/core/testingframework/test_engine.py)
- [src/sst/core/testingframework/test_engine_globals.py](src/sst/core/testingframework/test_engine_globals.py)
- [src/sst/core/testingframework/test_engine_junit.py](src/sst/core/testingframework/test_engine_junit.py)
- [src/sst/core/testingframework/test_engine_support.py](src/sst/core/testingframework/test_engine_support.py)
- [src/sst/core/testingframework/test_engine_unittest.py](src/sst/core/testingframework/test_engine_unittest.py)
- [tests/testsuite_default_sstinfo.py](tests/testsuite_default_sstinfo.py)
- [tests/testsuite_testengine_testing.py](tests/testsuite_testengine_testing.py)

</details>



The SST Testing Framework provides infrastructure for discovering, executing, and reporting on tests for SST-Core and registered element libraries. Built on Python's `unittest` module, it extends standard testing capabilities with SST-specific functionality for running simulations, validating outputs, and generating CI/CD-compatible reports.

## Architecture Overview

```mermaid
graph TB
    subgraph "Entry Points"
        sstTestCore["sst-test-core<br/>(bin executable)"]
        sstTestElements["sst-test-elements<br/>(bin executable)"]
    end
    
    subgraph "Test Engine Infrastructure"
        loader["sst_test_engine_loader.py<br/>startup_and_run()"]
        engine["TestEngine class<br/>test_engine.py"]
        globals["test_engine_globals.py<br/>Global State"]
    end
    
    subgraph "Test Execution"
        runner["SSTTextTestRunner<br/>test_engine_unittest.py"]
        result["SSTTextTestResult<br/>test_engine_unittest.py"]
        suite["SSTTestSuite<br/>test_engine_unittest.py"]
    end
    
    subgraph "Test Cases"
        base["SSTTestCase<br/>sst_unittest.py"]
        support["sst_unittest_support.py<br/>Helper Functions"]
        userTests["User Test Suites<br/>testsuite_*.py"]
    end
    
    subgraph "Output Generation"
        junit["JUnitTestCase/TestSuite<br/>test_engine_junit.py"]
        xmlOut["XML Report Files"]
    end
    
    sstTestCore --> loader
    sstTestElements --> loader
    loader --> engine
    engine --> globals
    engine --> runner
    runner --> suite
    suite --> base
    base --> userTests
    base --> support
    runner --> result
    result --> junit
    junit --> xmlOut
```

Sources: [src/sst/core/testingframework/sst_test_engine_loader.py:38-79](), [src/sst/core/testingframework/test_engine.py:108-193](), [src/sst/core/testingframework/test_engine_unittest.py:111-256](), [src/sst/core/testingframework/sst_unittest.py:43-219]()

The framework operates in two test modes (defined in `sst_test_engine_loader.py`):
- `TEST_SST_CORE = 1`: Tests SST-Core functionality using testElements
- `TEST_ELEMENTS = 0`: Tests registered element libraries

## Core Classes and Their Responsibilities

```mermaid
classDiagram
    class TestEngine {
        -_sst_core_bin_dir: str
        -_test_mode: int
        -_sst_full_test_suite: TestSuite
        -_list_of_searchable_testsuite_paths: List
        +discover_and_run_tests() int
        -_parse_arguments()
        -_decode_parsed_arguments()
        -_discover_testsuites()
        -_add_testsuites_from_identifed_paths()
        -_create_core_config_parser()
        -_build_list_of_testsuite_dirs()
    }
    
    class SSTTestCase {
        #_testsuite_dirpath: str
        #_start_test_time: float
        #_stop_test_time: float
        +setUp()
        +tearDown()
        +get_testsuite_name() str
        +get_testcase_name() str
        +get_testsuite_dir() str
        +get_test_output_run_dir() str
        +get_test_output_tmp_dir() str
        +get_test_runtime_sec() float
        +run_sst(sdl_file, out_file, ...) str
    }
    
    class SSTTextTestRunner {
        +colours: dict
        +run(test) TestResult
        +did_tests_pass(run_results) bool
        -_get_and_display_test_results()
    }
    
    class SSTTextTestResult {
        +testsuitesresultsdict: SSTTestSuitesResultsDict
        -_junit_test_case: JUnitTestCase
        +startTest(test)
        +stopTest(test)
        +addSuccess(test)
        +addError(test, err)
        +addFailure(test, err)
        +addSkip(test, reason)
        +printResult(test, short, extended, ...)
        +get_testsuites_results_dict()
    }
    
    class SSTTestSuite {
        +run(result) SSTTextTestResult
        -_run_serial_tests()
        -_run_concurrent_tests()
    }
    
    TestEngine ..> SSTTextTestRunner : creates
    SSTTextTestRunner ..> SSTTestSuite : runs
    SSTTextTestRunner ..> SSTTextTestResult : creates
    SSTTestSuite o-- SSTTestCase : contains
    SSTTextTestResult ..> JUnitTestCase : generates
```

Sources: [src/sst/core/testingframework/test_engine.py:108-193](), [src/sst/core/testingframework/sst_unittest.py:43-219](), [src/sst/core/testingframework/test_engine_unittest.py:111-256](), [src/sst/core/testingframework/test_engine_unittest.py:259-540](), [src/sst/core/testingframework/test_engine_unittest.py:546-703]()

### Component Descriptions

| Class | Location | Primary Responsibilities |
|-------|----------|-------------------------|
| `TestEngine` | `test_engine.py:108` | Argument parsing, test discovery, test suite execution, configuration file parsing |
| `SSTTestCase` | `sst_unittest.py:43` | Base class for user test cases; provides `run_sst()`, directory access, timing utilities |
| `SSTTextTestRunner` | `test_engine_unittest.py:111` | Test execution orchestration, result formatting, colorized output support |
| `SSTTextTestResult` | `test_engine_unittest.py:259` | Result tracking (pass/fail/skip/error), JUnit XML generation, per-test timing |
| `SSTTestSuite` | `test_engine_unittest.py:546` | Wrapper around `unittest.TestSuite` supporting both serial and concurrent execution |

The framework uses global state managed through `test_engine_globals.py` for cross-module communication of configuration settings, output paths, and test execution modes.

## Test Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant loader["sst_test_engine_loader<br/>startup_and_run()"]
    participant engine["TestEngine<br/>discover_and_run_tests()"]
    participant runner["SSTTextTestRunner<br/>run()"]
    participant suite["SSTTestSuite<br/>run()"]
    participant testcase["SSTTestCase<br/>test method"]
    participant sst["SST Binary<br/>(via os_command)"]
    
    User->>loader: Execute sst-test-core/elements
    activate loader
    loader->>loader: Verify frameworks files exist
    loader->>engine: Initialize TestEngine(bin_dir, mode)
    activate engine
    
    engine->>engine: _parse_arguments()
    engine->>engine: _create_all_output_directories()
    engine->>engine: _create_core_config_parser()
    engine->>engine: _discover_testsuites()
    
    engine->>runner: Create SSTTextTestRunner(verbosity, failfast)
    engine->>runner: run(sst_full_test_suite)
    activate runner
    
    runner->>suite: run(result)
    activate suite
    
    loop For each test in suite
        suite->>testcase: Call test method
        activate testcase
        
        testcase->>testcase: setUp()
        Note over testcase: TESTRUN_TESTRUNNINGFLAG = True
        
        alt Test calls run_sst()
            testcase->>testcase: Build sst command with mpirun/args
            testcase->>sst: os_command(cmd).run(timeout_sec)
            activate sst
            sst-->>testcase: Return OSCommand result object
            deactivate sst
            testcase->>testcase: Check timeout(), result() == expected_rc
            testcase->>testcase: Optional: Compare output files
        end
        
        testcase->>testcase: tearDown()
        Note over testcase: TESTRUN_TESTRUNNINGFLAG = False
        testcase-->>suite: Result (pass/fail/skip/error)
        deactivate testcase
        
        suite->>runner: Update SSTTextTestResult
    end
    
    deactivate suite
    
    runner->>runner: printErrors()
    runner->>runner: _get_and_display_test_results()
    runner-->>engine: Return test results
    deactivate runner
    
    engine->>engine: Generate JUnit XML files
    engine-->>loader: Return exit code (0=pass, 1=fail, 2=interrupt)
    deactivate engine
    
    loader-->>User: sys.exit(code)
    deactivate loader
```

Sources: [src/sst/core/testingframework/sst_test_engine_loader.py:38-79](), [src/sst/core/testingframework/test_engine.py:143-193](), [src/sst/core/testingframework/test_engine_unittest.py:153-160](), [src/sst/core/testingframework/sst_unittest.py:89-127](), [src/sst/core/testingframework/sst_unittest.py:225-375]()

## Writing Test Suites

Test suites follow the naming convention `testsuite_<type>_<name>.py` and contain classes derived from `SSTTestCase`.

### Test Suite Structure

```mermaid
graph TB
    subgraph "Test Suite File: testsuite_default_sstinfo.py"
        imports["from sst_unittest import *<br/>from sst_unittest_support import *"]
        testclass["class testcase_sstinfo(SSTTestCase)"]
        setup["setUp() / tearDown()"]
        tests["test_sstinfo_coretestelement()<br/>test_sstinfo_interactive()"]
    end
    
    subgraph "SSTTestCase Base Methods"
        getdirs["get_testsuite_dir()<br/>get_test_output_run_dir()"]
        runsst["run_sst(sdl_file, out_file, ...)"]
        timing["get_test_runtime_sec()"]
    end
    
    subgraph "Support Functions"
        oscommand["os_command(cmd).run(timeout)"]
        compare["testing_compare_sorted_diff()<br/>testing_compare_filtered_diff()"]
        config["sstsimulator_conf_get_value()<br/>sst_core_config_include_file_get_value()"]
    end
    
    imports --> testclass
    testclass --> setup
    setup --> tests
    tests --> getdirs
    tests --> runsst
    tests --> compare
    runsst --> oscommand
    tests --> config
```

Sources: [tests/testsuite_default_sstinfo.py:20-72](), [src/sst/core/testingframework/sst_unittest.py:43-219](), [src/sst/core/testingframework/sst_unittest_support.py:1-200]()

### Example Test Case Implementation

The following demonstrates key patterns from an actual test suite:

```python
from sst_unittest import *
from sst_unittest_support import *

class testcase_sstinfo(SSTTestCase):

    def setUp(self):
        super(type(self), self).setUp()
        # Called before each test method

    def tearDown(self):
        super(type(self), self).tearDown()
        # Called after each test method

    def test_sstinfo_coretestelement(self):
        testsuitedir = self.get_testsuite_dir()
        outdir = test_output_get_run_dir()

        outfile = "{0}/test_sstinfo_coretestelement.out".format(outdir)
        errfile = "{0}/test_sstinfo_coretestelement.err".format(outdir)

        # Get sst-info binary path from sstsimulator.conf
        sst_app_path = sstsimulator_conf_get_value(
            section='SSTCore', key='bindir', type=str, default="UNDEFINED")
        
        self.assertTrue(os.path.isdir(sst_app_path), 
                       "Path to SST-INFO does not exist")

        # Run sst-info command directly (not SST simulation)
        cmd = '{0}/sst-info coreTestElement -q'.format(sst_app_path)
        rtn = os_command(cmd, output_file_path=outfile, 
                        error_file_path=errfile).run(timeout_sec=5)

        self.assertEqual(rtn.result(), 0, 
                        "sst-info Test failed - return = {0}".format(rtn.result()))
```

Sources: [tests/testsuite_default_sstinfo.py:20-72]()

### The `run_sst()` Method

The `run_sst()` method in `SSTTestCase` executes SST simulations and validates results:

```python
def run_sst(self, sdl_file, out_file, err_file=None, set_cwd=None,
            mpi_out_files="", other_args="", num_ranks=None, 
            num_threads=None, global_args=None, timeout_sec=120,
            expected_rc=0, check_sdl_file=True, send_signal=signal.NSIG,
            signal_sec=3) -> str
```

**Parameter Details:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `sdl_file` | str | required | Path to SDL (Python) simulation file |
| `out_file` | str | required | Path for simulation stdout |
| `err_file` | str | `None` | Path for simulation stderr (defaults to `out_file`) |
| `num_ranks` | int | `TESTENGINE_SSTRUN_NUMRANKS` | Number of MPI ranks (uses `mpirun -np`) |
| `num_threads` | int | `TESTENGINE_SSTRUN_NUMTHREADS` | Number of threads per rank (uses `sst -n`) |
| `other_args` | str | `""` | Additional SST command-line arguments |
| `timeout_sec` | int | `120` | Maximum execution time before timeout assertion |
| `expected_rc` | int | `0` | Expected return code (assertion fails if different) |

**Execution Flow:**

1. Constructs SST command: `sst -n <threads> <global_args> <other_args> <sdl_file>`
2. If `num_ranks > 1`, wraps with: `mpirun -np <ranks> <numa_param> --output-filename <mpi_out_files> <sst_cmd>`
3. Executes via `os_command(cmd).run(timeout_sec)`
4. Merges per-rank MPI output files into single `out_file`
5. Asserts timeout and return code match expectations

Sources: [src/sst/core/testingframework/sst_unittest.py:225-375]()

### Output Comparison and Validation Functions

The `sst_unittest_support.py` module provides functions for comparing test output to reference files:

| Function | Signature | Behavior |
|----------|-----------|----------|
| `testing_compare_diff()` | `(testname, outfile, reffile, ignore_ws=False)` | Line-by-line diff; optionally ignore whitespace |
| `testing_compare_sorted_diff()` | `(testname, outfile, reffile, sort_type='alpha')` | Sort lines before comparison (alpha or numeric) |
| `testing_compare_filtered_diff()` | `(testname, outfile, reffile, filters, sort=False)` | Apply regex filters to both files before comparison |
| `testing_compare_filtered_count()` | `(testname, outfile, reffile, regex, count)` | Assert regex pattern appears exactly `count` times |
| `testing_parse_stat()` | `(line)` | Parse SST Accumulator statistic line into list |

**Filter Application Example:**

```python
# Define filters to remove timestamps and memory addresses
filters = [
    (re.compile(r"Simulation is complete"), "SIM_COMPLETE"),
    (re.compile(r"0x[0-9a-fA-F]+"), "ADDR"),
]

cmp_result = testing_compare_filtered_diff(
    "test_component", outfile, reffile, filters)
self.assertTrue(cmp_result, "Output does not match reference")
```

Sources: [src/sst/core/testingframework/sst_unittest_support.py:3249-3405](), [src/sst/core/testingframework/sst_unittest_support.py:1069-1095]()

## Test Skipping and Conditional Execution

### Decorator-based Skipping

The framework provides decorators for conditional test execution:

```python
# Skip based on scenario filter (set via -s command line argument)
@skip_on_scenario("autotester", "Test too slow for autotester")
def test_long_simulation(self):
    # Only runs when "autotester" NOT in TESTENGINE_SCENARIOSLIST
    pass

# Skip if sstsimulator.conf has empty value
@skip_on_sstsimulator_conf_empty_str("SSTCore", "mpi_launcher", 
                                     "MPI not configured")
def test_parallel_execution(self):
    pass

# Standard unittest skip decorators also work
@unittest.skipIf(not have_curses, "Curses library not loaded")
def test_interactive_feature(self):
    pass
```

**Scenario Filtering Logic:**

The `skip_on_scenario(scenario_name, reason)` decorator checks if `scenario_name` is in the global `TESTENGINE_SCENARIOSLIST` (populated from `-s/--scenarios` command-line arguments). If present, the test is skipped with the given `reason`.

Sources: [src/sst/core/testingframework/sst_unittest_support.py:368-417](), [tests/testsuite_default_sstinfo.py:35-37]()

### Multi-Rank Output Handling

When testing with `num_ranks > 1`, `run_sst()` automatically handles per-rank output files:

```python
def test_multirank_simulation(self):
    testsuitedir = self.get_testsuite_dir()
    outdir = test_output_get_run_dir()
    
    sdlfile = "{0}/test_parallel.py".format(testsuitedir)
    outfile = "{0}/test_parallel.out".format(outdir)
    
    # Run with 4 MPI ranks - creates test_parallel.out.0, .1, .2, .3
    self.run_sst(sdlfile, outfile, num_ranks=4)
    
    # Use helper to combine per-rank files manually if needed
    # (run_sst() already does this automatically)
    combine_per_rank_files(outfile, header_lines_to_remove=2)
    
    # Now compare merged output to reference
    reffile = "{0}/refFiles/test_parallel.out".format(testsuitedir)
    cmp_result = testing_compare_sorted_diff("test_parallel", 
                                             outfile, reffile)
    self.assertTrue(cmp_result, "Parallel output mismatch")
```

The `combine_per_rank_files()` function:
- Takes base filename (e.g., `file.out`)
- Reads per-rank files (`file_0.out`, `file_1.out`, ...)
- Optionally removes header lines from each file
- Concatenates in rank order
- Writes merged output to base filename

Sources: [src/sst/core/testingframework/sst_unittest_support.py:1000-1067](), [src/sst/core/testingframework/sst_unittest.py:363-364]()

## Command-Line Interface

Tests are executed via `sst-test-core` or `sst-test-elements` binaries, which invoke `TestEngine._parse_arguments()` to process command-line options.

### Argument Categories and Options

**Output Mode Arguments** (mutually exclusive):
```
-v, --verbose    Verbose output (default): shows each test as it runs
-n, --normal     Normal output: dots for pass, letters for fail/skip/error
-q, --quiet      Quiet output: minimal information
-d, --debug      Debug output: includes test-specific debug messages
```

**SST Run Options:**
```
-r XX, --ranks XX           Number of MPI ranks per SST run [default: 1]
-t YY, --threads YY         Number of threads per rank [default: 1]
-a "args", --sst_run_args   Global SST arguments applied to all runs
-z, --logfailmode           Enable failure logging (test-dependent)
-i, --ignoreskips           Suppress skipped test messages
-s name, --scenarios        Scenario filter names (space-separated)
```

**Test Discovery Arguments:**
```
-p path, --list_of_paths     Paths to test suite files or directories
-e name, --test_names        Run only tests matching these names
-y type, --testsuite_types   Run testsuites of type (e.g., "default", "all")
-w name, --testsuite_wildcards  Wildcard patterns for testsuite files
```

**Execution Control:**
```
-f, --fail_fast              Stop testing on first failure
-c [TT], --concurrent [TT]   Run tests concurrently with TT threads [default: 8]
-l, --list_testsuites        List discovered testsuites without running
```

**Output Configuration:**
```
-o dir, --out_dir            Test output directory [default: ./sst_test_outputs]
-k, --keep_output            Preserve output directory at startup
```

### Global State Variables

Command-line arguments populate global variables in `test_engine_globals.py`:

| Global Variable | Set By | Usage |
|----------------|--------|-------|
| `TESTENGINE_SSTRUN_NUMRANKS` | `-r/--ranks` | Default `num_ranks` for `run_sst()` |
| `TESTENGINE_SSTRUN_NUMTHREADS` | `-t/--threads` | Default `num_threads` for `run_sst()` |
| `TESTENGINE_SSTRUN_GLOBALARGS` | `-a/--sst_run_args` | Global SST arguments |
| `TESTENGINE_SCENARIOSLIST` | `-s/--scenarios` | Scenario filter names |
| `TESTENGINE_CONCURRENTMODE` | `-c/--concurrent` | Enable concurrent testing |
| `TESTOUTPUT_RUNDIRPATH` | `-o/--out_dir` | Output directory for run data |

Sources: [src/sst/core/testingframework/test_engine.py:214-358](), [src/sst/core/testingframework/test_engine_globals.py:25-109]()

## Test Discovery Mechanism

The `TestEngine` class discovers test suites through the `_discover_testsuites()` method, which delegates to `_add_testsuites_from_identifed_paths()`.

### Discovery Flow

```mermaid
graph TB
    start["TestEngine._discover_testsuites()"]
    buildpaths["_build_list_of_testsuite_dirs()"]
    conffile["sstsimulator.conf<br/>[SSTCore] testframeworksdir<br/>[element] testframeworksdir"]
    cmdline["-p/--list_of_paths<br/>Command-line override"]
    
    start --> pathcheck{"_list_of_searchable_<br/>testsuite_paths empty?"}
    pathcheck -->|Yes| buildpaths
    pathcheck -->|No| discover
    buildpaths --> conffile
    conffile --> discover["_add_testsuites_from_identifed_paths()"]
    cmdline -.overrides.-> pathcheck
    
    discover --> foreachpath{"For each path"}
    
    foreachpath -->|"os.path.isdir(path)"| dirdisc["unittest.TestLoader().discover()"]
    foreachpath -->|"os.path.isfile(path)"| filedisc["unittest.TestLoader().discover()<br/>on specific file"]
    
    dirdisc --> pattern{"Pattern Selection"}
    
    pattern -->|"-y all"| pat1["testsuite_*.py"]
    pattern -->|"-y type"| pat2["testsuite_&lt;type&gt;_*.py"]
    pattern -->|"-w wildcard"| pat3["testsuite_&lt;wildcard&gt;.py"]
    pattern -->|"default"| pat4["testsuite_default_*.py"]
    
    pat1 --> add["addTests(discovered_suites)"]
    pat2 --> add
    pat3 --> add
    pat4 --> add
    filedisc --> add
    
    add --> prune{"-e/--test_names<br/>specified?"}
    prune -->|Yes| prunemethod["_prune_unwanted_tests()"]
    prune -->|No| final["_sst_full_test_suite"]
    prunemethod --> final
```

Sources: [src/sst/core/testingframework/test_engine.py:462-536](), [src/sst/core/testingframework/test_engine.py:566-640]()

### Discovery Configuration

**Path Resolution:**
1. If `-p/--list_of_paths` is empty, search paths are read from `sstsimulator.conf`
2. Paths are retrieved via `_build_list_of_testsuite_dirs()` which calls `_get_sstsimulator_conf_value()`
3. Paths contain `tests/` directories of registered elements

**Pattern Matching:**
- `-y all` or `--testsuite_types all`: Discovers `testsuite_*.py`
- `-y <type>`: Discovers `testsuite_<type>_*.py`
- `-w <wildcard>`: Discovers `testsuite_<wildcard>.py` (shell wildcards like `*`, `?`)
- Default (no `-y` or `-w`): Discovers `testsuite_default_*.py`

**Test Name Filtering:**
If `-e/--test_names` is provided, `_prune_unwanted_tests()` iterates through discovered tests and removes those whose names don't match the specified list.

## Test Output and Reporting

### Output Directory Structure

The framework creates three output directories, managed by `TestEngine._create_all_output_directories()`:

```
<TESTOUTPUT_TOPDIRPATH>/          # Default: ./sst_test_outputs
├── run_data/                      # TESTOUTPUT_RUNDIRPATH - final test outputs
├── tmp_data/                      # TESTOUTPUT_TMPDIRPATH - temporary scratch files
└── xml_data/                      # TESTOUTPUT_XMLDIRPATH - JUnit XML reports
```

**Usage Pattern:**
```python
def test_component(self):
    outdir = test_output_get_run_dir()  # Returns TESTOUTPUT_RUNDIRPATH
    tmpdir = test_output_get_tmp_dir()  # Returns TESTOUTPUT_TMPDIRPATH
    
    outfile = "{0}/test_component.out".format(outdir)
    tmpfile = "{0}/component_temp.txt".format(tmpdir)
```

Sources: [src/sst/core/testingframework/test_engine.py:442-459](), [src/sst/core/testingframework/test_engine_globals.py:36-39](), [src/sst/core/testingframework/sst_unittest_support.py:979-995]()

### JUnit XML Report Generation

The framework generates JUnit XML files for CI/CD integration using classes in `test_engine_junit.py`.

**XML Generation Flow:**

```mermaid
graph LR
    result["SSTTextTestResult"]
    junitcase["JUnitTestCase"]
    junitsuite["JUnitTestSuite"]
    xml["XML File in xml_data/"]
    
    result -->|"For each test"| junitcase
    junitcase -->|"Grouped by suite"| junitsuite
    junitsuite -->|"junit_build_xml_doc()"| xml
```

**Key Classes:**

| Class | Responsibility | Key Methods |
|-------|---------------|-------------|
| `JUnitTestCase` | Represents single test result | `junit_add_error_info()`, `junit_add_failure_info()`, `junit_add_skipped_info()`, `junit_add_elapsed_sec()` |
| `JUnitTestSuite` | Container for test cases from same suite | `junit_build_xml_doc()` generates `<testsuite>` element |
| `junit_to_xml_report_string()` | Top-level function | Wraps multiple test suites in `<testsuites>` element |

**Report Writing:**

In single-threaded mode, `tearDownModule()` writes XML:
```python
# From sst_unittest.py:421-429
def tearDownModule():
    t_s = JUnitTestSuite(
        test_engine_globals.TESTRUN_SINGTHREAD_TESTSUITE_NAME,
        test_engine_globals.TESTRUN_JUNIT_TESTCASE_DICTLISTS['singlethread'])
    
    xml_out_filepath = "{0}/{1}.xml".format(
        test_engine_globals.TESTOUTPUT_XMLDIRPATH,
        test_engine_globals.TESTRUN_SINGTHREAD_TESTSUITE_NAME)
    
    with open(xml_out_filepath, 'w') as file_out:
        junit_to_xml_report_file(file_out, [t_s])
```

In concurrent mode, `tearDownModuleConcurrent()` performs similar per-suite XML generation.

Sources: [src/sst/core/testingframework/test_engine_junit.py:93-277](), [src/sst/core/testingframework/test_engine_junit.py:405-452](), [src/sst/core/testingframework/sst_unittest.py:403-429](), [src/sst/core/testingframework/sst_unittest.py:458-486]()

## Integration with Build System

The testing framework is integrated with the SST build system, with test suites being installed alongside the codebase:

```
make check      # Run the default set of tests
make installcheck # Run installed tests
```

Source: [tests/Makefile.inc:1-141]()

## Best Practices for Writing Tests

1. **Organize tests by functionality**: Create separate test suites for different aspects of your component
2. **Provide clear test names**: Use descriptive method names that indicate what is being tested
3. **Create reference files**: Store expected output in reference files for comparison
4. **Use filters when necessary**: Apply filters to ignore irrelevant or non-deterministic output
5. **Test both successful and error cases**: Ensure your component handles errors correctly
6. **Keep tests independent**: Each test should be able to run independently of others
7. **Check for configuration dependencies**: Skip tests that require unavailable features

---

# Page: Element Library Interface (ELI)

# Element Library Interface (ELI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sst/core/component.cc](src/sst/core/component.cc)
- [src/sst/core/component.h](src/sst/core/component.h)
- [src/sst/core/elemLoader.cc](src/sst/core/elemLoader.cc)
- [src/sst/core/elemLoader.h](src/sst/core/elemLoader.h)
- [src/sst/core/factory.cc](src/sst/core/factory.cc)
- [src/sst/core/factory.h](src/sst/core/factory.h)
- [src/sst/core/sstinfo.cc](src/sst/core/sstinfo.cc)
- [src/sst/core/sstinfo.h](src/sst/core/sstinfo.h)
- [src/sst/core/subcomponent.cc](src/sst/core/subcomponent.cc)
- [src/sst/core/subcomponent.h](src/sst/core/subcomponent.h)
- [src/sst/core/warnmacros.h](src/sst/core/warnmacros.h)

</details>



## Purpose and Scope

The Element Library Interface (ELI) is the registration and introspection system that allows SST element libraries to declare their components, subcomponents, modules, partitioners, and other element types to SST-Core. ELI provides a macro-based API for elements to:

1. Register themselves with SST-Core's factory system for dynamic instantiation
2. Document their parameters, ports, statistics, and other interfaces
3. Provide metadata for introspection tools like `sst-info`

ELI operates through static initialization when element libraries are loaded, populating internal databases that the Factory and introspection tools query at runtime. This page covers the registration macros, documentation macros, and the database architecture. For information about the Factory system that uses ELI for instantiation, see [Factory and Element Loading](#3.3). For details on the `sst-info` command-line tool, see [SST Info Tool](#6.3).

## Registration System Overview

The ELI system consists of two parallel database hierarchies that work together:

**InfoDatabase**: Stores metadata about elements (parameters, ports, statistics, etc.) used for validation and introspection.

**BuilderDatabase**: Stores factory functions for creating element instances.

When an element library (`.so` file) is loaded via `dlopen`, static initializers execute that populate both databases. The Factory then queries these databases to validate configurations and instantiate elements.

```mermaid
graph TB
    subgraph "Element Library (.so)"
        RegMacros["Registration Macros<br/>SST_ELI_REGISTER_COMPONENT"]
        StaticInit["Static Initializers<br/>(C++ static initialization)"]
    end
    
    subgraph "ELI Database System"
        InfoDB["InfoDatabase<br/>ELI::InfoDatabase"]
        BuilderDB["BuilderDatabase<br/>ELI::BuilderDatabase"]
        LoadedLibs["LoadedLibraries<br/>ELI::LoadedLibraries"]
    end
    
    subgraph "Query Consumers"
        Factory["Factory<br/>Component instantiation"]
        SSTInfo["sst-info<br/>Introspection tool"]
        Validation["Parameter/Port<br/>Validation"]
    end
    
    RegMacros --> StaticInit
    StaticInit --> InfoDB
    StaticInit --> BuilderDB
    StaticInit --> LoadedLibs
    
    Factory --> InfoDB
    Factory --> BuilderDB
    SSTInfo --> InfoDB
    Validation --> InfoDB
    
    LoadedLibs -.tracks.-> InfoDB
    LoadedLibs -.tracks.-> BuilderDB
```

**Sources**: [src/sst/core/factory.cc:229-250](), [src/sst/core/elemLoader.cc:246-254](), [src/sst/core/sstinfo.cc:592-606]()

## Element Types and Base Classes

SST-Core defines several base types that elements can register:

| Base Type | Purpose | Constructor Signature |
|-----------|---------|----------------------|
| `Component` | Top-level simulation components | `ComponentId_t, SST::Params&` |
| `SubComponent` | Pluggable sub-functionality | `ComponentId_t, SST::Params&, ...` |
| `Module` | Non-component helper objects | Varies |
| `PortModule` | Port implementation modules | Varies |
| `SSTPartitioner` | Graph partitioning algorithms | `RankInfo, RankInfo, int` |
| `ProfileTool` | Performance profiling tools | Varies |
| `StatisticOutput` | Statistics output formatters | Varies |

Each base type declares its ELI interface using the `SST_ELI_DECLARE_BASE` macro, which establishes the element type in the ELI system:

```mermaid
classDiagram
    class Component {
        <<Base Type>>
        +SST_ELI_DECLARE_BASE()
        +SST_ELI_DECLARE_CTOR_EXTERN()
        +SST_ELI_DECLARE_INFO_EXTERN()
    }
    
    class SubComponent {
        <<Base Type>>
        +SST_ELI_DECLARE_BASE()
        +SST_ELI_DECLARE_CTOR_EXTERN()
        +SST_ELI_DECLARE_INFO_EXTERN()
    }
    
    class Module {
        <<Base Type>>
        +SST_ELI_DECLARE_BASE()
    }
    
    class UserComponent {
        <<Element Implementation>>
        +SST_ELI_REGISTER_COMPONENT()
        +SST_ELI_DOCUMENT_PARAMS()
        +SST_ELI_DOCUMENT_PORTS()
    }
    
    class UserSubComponent {
        <<Element Implementation>>
        +SST_ELI_REGISTER_SUBCOMPONENT()
        +SST_ELI_DOCUMENT_PARAMS()
    }
    
    Component <|-- UserComponent
    SubComponent <|-- UserSubComponent
```

**Sources**: [src/sst/core/component.h:30-46](), [src/sst/core/subcomponent.h:28-45]()

## Component Registration

### Basic Component Registration

Components register themselves using the `SST_ELI_REGISTER_COMPONENT` macro:

```cpp
SST_ELI_REGISTER_COMPONENT(
    MyComponent,           // Class name
    "mylib",              // Element library name
    "MyComponent",        // Component name
    SST_ELI_ELEMENT_VERSION(1,0,0),  // Version
    "Description of component",       // Description
    COMPONENT_CATEGORY_UNCATEGORIZED  // Category
)
```

The macro expands to register both the component's metadata in `InfoDatabase` and its factory function in `BuilderDatabase`. The Factory uses this information when `CreateComponent` is called.

**Sources**: [src/sst/core/component.h:82-84](), [src/sst/core/factory.cc:214-250]()

### Component Categories

Components can specify a category for organizational purposes in `sst-info`:

- `COMPONENT_CATEGORY_UNCATEGORIZED`
- `COMPONENT_CATEGORY_PROCESSOR`
- `COMPONENT_CATEGORY_MEMORY`
- `COMPONENT_CATEGORY_NETWORK`
- `COMPONENT_CATEGORY_SYSTEM`

**Sources**: [src/sst/core/component.h:82-84]()

### Base Class Registration

For component hierarchies with shared ELI information, use base class registration:

```cpp
// Define base class with shared ELI
SST_ELI_REGISTER_COMPONENT_BASE(MyBaseComponent)

// Derived classes inherit ELI from base
SST_ELI_REGISTER_COMPONENT(
    MyDerivedComponent,
    "mylib",
    "DerivedComponent",
    SST_ELI_ELEMENT_VERSION(1,0,0),
    "Derived component",
    COMPONENT_CATEGORY_PROCESSOR,
    MyBaseComponent  // Base class argument
)
```

**Sources**: [src/sst/core/component.h:69-75]()

## SubComponent Registration

### API Registration

SubComponents operate under an interface/implementation pattern. First, register the API (interface):

```cpp
// Define the SubComponent API
class MySubComponentAPI : public SST::SubComponent {
public:
    SST_ELI_REGISTER_SUBCOMPONENT_API(MySubComponentAPI)
    
    virtual void doWork() = 0;  // Pure virtual interface
};
```

The `SST_ELI_REGISTER_SUBCOMPONENT_API` macro declares this class as a new base type that implementations can register against.

**Sources**: [src/sst/core/subcomponent.h:74-76]()

### Implementation Registration

Implementations register against the API:

```cpp
class MySubComponentImpl : public MySubComponentAPI {
public:
    SST_ELI_REGISTER_SUBCOMPONENT(
        MySubComponentImpl,    // Implementation class
        "mylib",              // Library name
        "MyImpl",            // Implementation name
        SST_ELI_ELEMENT_VERSION(1,0,0),
        "Implementation description",
        MySubComponentAPI    // API interface
    )
    
    void doWork() override { /* implementation */ }
};
```

**Sources**: [src/sst/core/subcomponent.h:82-84](), [src/sst/core/factory.cc:505-524]()

### Derived API Registration

SubComponent APIs can inherit from other APIs:

```cpp
SST_ELI_REGISTER_SUBCOMPONENT_DERIVED_API(
    MyDerivedAPI,     // Derived API class
    MyBaseAPI,        // Parent API class
    /* additional constructor args */
)
```

**Sources**: [src/sst/core/subcomponent.h:78-80]()

## Documentation Macros

### Parameter Documentation

Document parameters using `SST_ELI_DOCUMENT_PARAMS`:

```cpp
SST_ELI_DOCUMENT_PARAMS(
    { "param_name", "Description of parameter", "default_value" },
    { "clock_freq", "Clock frequency", "1GHz" },
    { "buffer_size", "Size of buffer in bytes", "1024" }
)
```

Each parameter entry is a tuple of (name, description, default). The Factory uses this to:
- Validate parameter names in configuration files
- Provide parameter information to `sst-info`
- Populate allowed keys for the `Params` object

**Sources**: [src/sst/core/factory.cc:174-212](), [src/sst/core/elemLoader.cc:44-62]()

### Port Documentation

Document ports using `SST_ELI_DOCUMENT_PORTS`:

```cpp
SST_ELI_DOCUMENT_PORTS(
    { "port_name", "Description", { "event_type", "" } },
    { "mem_port", "Memory port", { "SST::Interfaces::StandardMem::Request", "" } },
    { "network_%(port)d", "Network ports (indexed)", { "SimpleNetwork::Request", "" } }
)
```

Port names can include format specifiers like `%(port)d` for indexed ports. The Factory's `isPortNameValid` method uses this to validate port connections.

**Sources**: [src/sst/core/factory.cc:116-171](), [src/sst/core/elemLoader.cc:64-82]()

### Statistics Documentation

Document statistics using `SST_ELI_DOCUMENT_STATISTICS`:

```cpp
SST_ELI_DOCUMENT_STATISTICS(
    { "stat_name", "Description", "units", enable_level },
    { "read_requests", "Number of read requests", "requests", 1 },
    { "write_latency", "Average write latency", "ns", 2 }
)
```

The enable level controls when statistics are collected. The Factory's `DoesComponentInfoStatisticNameExist` and `GetComponentInfoStatisticUnits` methods query this information.

**Sources**: [src/sst/core/factory.cc:296-357](), [src/sst/core/factory.cc:408-455]()

### SubComponent Slot Documentation

Document SubComponent slots using `SST_ELI_DOCUMENT_SUBCOMPONENT_SLOTS`:

```cpp
SST_ELI_DOCUMENT_SUBCOMPONENT_SLOTS(
    { "slot_name", "Description", "API_class" },
    { "memory", "Memory subsystem slot", "SST::Interfaces::SimpleMem" },
    { "cpu_%(core)d", "CPU core slots (indexed)", "MyCPU_API" }
)
```

The Factory's `DoesSubComponentSlotExist` method validates slot names during configuration.

**Sources**: [src/sst/core/factory.cc:252-293](), [src/sst/core/elemLoader.cc:84-102]()

### Additional Documentation

Other documentation macros include:

- `SST_ELI_DOCUMENT_ATTRIBUTES`: Document component attributes
- `SST_ELI_DOCUMENT_PROFILE_POINTS`: Document profiling points
- `SST_ELI_CATEGORY_INFO`: Set component category

**Sources**: [src/sst/core/subcomponent.h:37-45](), [src/sst/core/component.h:38-46]()

## ELI Database Architecture

### InfoDatabase Structure

The `InfoDatabase` stores element metadata organized by library and element name:

```mermaid
graph TB
    subgraph "ELI::InfoDatabase"
        GetLibrary["getLibrary&lt;BaseType&gt;(libname)"]
        InfoLibrary["InfoLibrary<br/>Per-library database"]
        GetInfo["getInfo(elemname)"]
        BuilderInfo["BuilderInfo<br/>Element metadata"]
    end
    
    subgraph "Element Metadata"
        ParamNames["getParamNames()"]
        PortNames["getPortnames()"]
        ValidStats["getValidStats()"]
        SubCompSlots["getSubComponentSlots()"]
        ProfilePoints["getProfilePoints()"]
    end
    
    GetLibrary --> InfoLibrary
    InfoLibrary --> GetInfo
    GetInfo --> BuilderInfo
    
    BuilderInfo --> ParamNames
    BuilderInfo --> PortNames
    BuilderInfo --> ValidStats
    BuilderInfo --> SubCompSlots
    BuilderInfo --> ProfilePoints
```

**Sources**: [src/sst/core/factory.cc:189-207](), [src/sst/core/factory.cc:229-246](), [src/sst/core/sstinfo.cc:1007-1028]()

### BuilderDatabase Structure

The `BuilderDatabase` stores factory functions for element instantiation:

```mermaid
graph TB
    subgraph "ELI::BuilderDatabase"
        GetBuilderLib["BaseType::getBuilderLibrary(libname)"]
        BuilderLib["BuilderLibrary<br/>Per-library factory"]
        GetBuilder["getBuilder(elemname)"]
        Factory["Factory Function"]
    end
    
    subgraph "Instantiation"
        Create["create(args...)"]
        Instance["Element Instance"]
    end
    
    GetBuilderLib --> BuilderLib
    BuilderLib --> GetBuilder
    GetBuilder --> Factory
    Factory --> Create
    Create --> Instance
```

**Sources**: [src/sst/core/factory.cc:233-244](), [src/sst/core/factory.cc:180-187]()

### Library Loading Flow

When an element library is loaded, the following sequence occurs:

```mermaid
sequenceDiagram
    participant Loader as ElemLoader
    participant DL as dlopen
    participant Static as Static Initializers
    participant Loaders as LoadedLibraries
    participant InfoDB as InfoDatabase
    participant BuilderDB as BuilderDatabase
    
    Loader->>DL: dlopen("libmylib.so", RTLD_LAZY)
    DL->>Static: Execute static initializers
    
    Static->>Loaders: Register element loaders
    Note over Loaders: getLoaders() returns map
    
    Loader->>Loaders: Loop over getLoaders()
    loop For each element
        Loaders->>InfoDB: Populate metadata
        Loaders->>BuilderDB: Register factory functions
    end
    
    Note over Loader: Validate names
    Loader->>Loader: checkForValidParamNames()
    Loader->>Loader: checkForValidPortNames()
    Loader->>Loader: checkForValidSlotNames()
```

**Sources**: [src/sst/core/elemLoader.cc:151-294](), [src/sst/core/factory.cc:682-693]()

## Factory Integration

The Factory uses ELI databases for validation and instantiation:

### Parameter Validation

```mermaid
graph LR
    Params["Params Object"]
    GetParamNames["Factory::getParamNames(type)"]
    InfoDB["InfoDatabase"]
    PushKeys["params.pushAllowedKeys()"]
    Validation["Parameter validation<br/>on get() calls"]
    
    Params --> GetParamNames
    GetParamNames --> InfoDB
    InfoDB --> PushKeys
    PushKeys --> Validation
```

The Factory retrieves allowed parameter names from the `InfoDatabase` and pushes them onto the `Params` object stack. The `Params` class then validates that configuration files only reference documented parameters.

**Sources**: [src/sst/core/factory.cc:174-212](), [src/sst/core/factory.cc:238-240]()

### Port Validation

```mermaid
graph LR
    Link["Link Connection"]
    IsPortValid["Factory::isPortNameValid(type, port)"]
    InfoDB["InfoDatabase"]
    CheckPort["checkPort(pattern, offered)"]
    Result["Boolean result"]
    
    Link --> IsPortValid
    IsPortValid --> InfoDB
    InfoDB --> CheckPort
    CheckPort --> Result
```

The Factory's `isPortNameValid` method retrieves port patterns from the `InfoDatabase` and performs pattern matching to handle indexed ports like `port_%d`.

**Sources**: [src/sst/core/factory.cc:117-171](), [src/sst/core/factory.cc:82-114]()

### Component Creation

```mermaid
sequenceDiagram
    participant Factory
    participant InfoDB as InfoDatabase
    participant BuilderDB as BuilderDatabase
    participant Params
    participant Instance as Component Instance
    
    Factory->>InfoDB: getLibrary<Component>(lib)
    InfoDB-->>Factory: InfoLibrary
    Factory->>InfoDB: getInfo(elem)
    InfoDB-->>Factory: BuilderInfo
    
    Factory->>BuilderDB: getBuilderLibrary(lib)
    BuilderDB-->>Factory: BuilderLibrary
    Factory->>BuilderDB: getBuilder(elem)
    BuilderDB-->>Factory: Factory function
    
    Factory->>Params: pushAllowedKeys(paramNames)
    Factory->>BuilderDB: fact->create(id, params)
    BuilderDB-->>Instance: Construct
    Factory->>Params: popAllowedKeys()
    Factory-->>Factory: Return instance
```

**Sources**: [src/sst/core/factory.cc:214-250]()

## sst-info Integration

The `sst-info` tool queries ELI databases to display element information:

### Library Enumeration

```cpp
// Iterate over all loaded libraries
for (auto& libname : loaded_libraries) {
    auto* lib = ELI::InfoDatabase::getLibrary<Component>(libname);
    if (lib) {
        auto& map = lib->getMap();  // Get all elements in library
        for (auto& pair : map) {
            // pair.first = element name
            // pair.second = BuilderInfo pointer
            pair.second->toString(output_stream);
        }
    }
}
```

**Sources**: [src/sst/core/sstinfo.cc:1042-1075](), [src/sst/core/sstinfo.cc:1006-1028]()

### Element Information Display

The `sst-info` tool can display information about specific elements or all elements in a library:

```mermaid
graph TB
    User["User: sst-info mylib.MyComponent"]
    Config["SSTInfoConfig"]
    Loader["ElemLoader"]
    InfoDB["InfoDatabase"]
    Output["Formatted Output"]
    
    User --> Config
    Config --> Loader
    Loader --> InfoDB
    InfoDB --> Output
    
    Output --> Params["Parameters"]
    Output --> Ports["Ports"]
    Output --> Stats["Statistics"]
    Output --> Slots["SubComponent Slots"]
    Output --> Profile["Profile Points"]
```

**Sources**: [src/sst/core/sstinfo.cc:615-650](), [src/sst/core/sstinfo.cc:1042-1075]()

## Name Validation

ELI performs validation of parameter, port, and slot names to ensure they follow SST naming conventions:

### Validation Rules

The `NameCheck` class validates that names:
- Contain only alphanumeric characters, underscores, and specific patterns
- Do not contain invalid characters that could cause parsing issues
- Follow conventions for indexed names (e.g., `port_%d`)

Validation occurs when libraries are loaded:

```cpp
checkForValidParamNames<Component>(elemlib);
checkForValidPortNames<Component>(elemlib);
checkForValidSlotNames<Component>(elemlib);
checkForValidParamNames<SubComponent>(elemlib);
checkForValidPortNames<SubComponent>(elemlib);
checkForValidSlotNames<SubComponent>(elemlib);
```

**Sources**: [src/sst/core/elemLoader.cc:286-291](), [src/sst/core/elemLoader.cc:44-102]()

## Complete Registration Example

Here is a complete example showing all ELI registration for a component:

```cpp
class MyProcessor : public SST::Component {
public:
    // Register the component
    SST_ELI_REGISTER_COMPONENT(
        MyProcessor,
        "mylib",
        "processor",
        SST_ELI_ELEMENT_VERSION(1,0,0),
        "Simple processor model",
        COMPONENT_CATEGORY_PROCESSOR
    )

    // Document parameters
    SST_ELI_DOCUMENT_PARAMS(
        { "clock", "Clock frequency", "1GHz" },
        { "cores", "Number of cores", "1" },
        { "cache_size", "L1 cache size in KB", "32" }
    )

    // Document ports
    SST_ELI_DOCUMENT_PORTS(
        { "mem_link", "Connection to memory", { "MemEvent", "" } },
        { "network", "Network connection", { "NetworkEvent", "" } }
    )

    // Document statistics
    SST_ELI_DOCUMENT_STATISTICS(
        { "instructions", "Instructions executed", "instructions", 1 },
        { "cycles", "Cycles elapsed", "cycles", 1 },
        { "cache_misses", "L1 cache misses", "misses", 2 }
    )

    // Document SubComponent slots
    SST_ELI_DOCUMENT_SUBCOMPONENT_SLOTS(
        { "memory", "Memory subsystem", "SST::Interfaces::SimpleMem" },
        { "core_%(id)d", "Processor cores", "ProcessorCore_API" }
    )

    // Constructor
    MyProcessor(ComponentId_t id, SST::Params& params);
};
```

This registration enables the Factory to instantiate `MyProcessor`, validate its configuration, and allows `sst-info` to display its documentation.

**Sources**: [src/sst/core/component.h:30-86](), [src/sst/core/subcomponent.h:28-86]()

---

# Page: Data Management and Utilities

# Data Management and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sst/core/Makefile.am](src/sst/core/Makefile.am)
- [src/sst/core/elemLoader.cc](src/sst/core/elemLoader.cc)
- [src/sst/core/elemLoader.h](src/sst/core/elemLoader.h)
- [src/sst/core/factory.cc](src/sst/core/factory.cc)
- [src/sst/core/factory.h](src/sst/core/factory.h)
- [src/sst/core/serialization/impl/get_array_size.h](src/sst/core/serialization/impl/get_array_size.h)
- [src/sst/core/serialization/impl/mapper.h](src/sst/core/serialization/impl/mapper.h)
- [src/sst/core/serialization/impl/serialize_optional.h](src/sst/core/serialization/impl/serialize_optional.h)
- [src/sst/core/serialization/impl/serialize_string.h](src/sst/core/serialization/impl/serialize_string.h)
- [src/sst/core/serialization/impl/serialize_unique_ptr.h](src/sst/core/serialization/impl/serialize_unique_ptr.h)
- [src/sst/core/serialization/impl/serialize_variant.h](src/sst/core/serialization/impl/serialize_variant.h)
- [src/sst/core/serialization/objectMap.cc](src/sst/core/serialization/objectMap.cc)
- [src/sst/core/serialization/objectMap.h](src/sst/core/serialization/objectMap.h)
- [src/sst/core/serialization/objectMapDeferred.h](src/sst/core/serialization/objectMapDeferred.h)
- [src/sst/core/serialization/serialize.h](src/sst/core/serialization/serialize.h)
- [src/sst/core/sstinfo.cc](src/sst/core/sstinfo.cc)
- [src/sst/core/sstinfo.h](src/sst/core/sstinfo.h)
- [src/sst/core/testElements/coreTest_Serialization.cc](src/sst/core/testElements/coreTest_Serialization.cc)
- [src/sst/core/timeLord.cc](src/sst/core/timeLord.cc)
- [src/sst/core/unitAlgebra.cc](src/sst/core/unitAlgebra.cc)
- [src/sst/core/unitAlgebra.h](src/sst/core/unitAlgebra.h)
- [src/sst/core/warnmacros.h](src/sst/core/warnmacros.h)
- [tests/refFiles/test_UnitAlgebra.out](tests/refFiles/test_UnitAlgebra.out)
- [tests/test_UnitAlgebra.py](tests/test_UnitAlgebra.py)
- [tests/testsuite_default_Serialization.py](tests/testsuite_default_Serialization.py)

</details>



SST-Core provides essential utilities for managing simulation data, including serialization for checkpointing and cross-rank communication, runtime object introspection, element library discovery, and physical unit handling. These systems support simulation state persistence, debugging, and proper handling of time and memory quantities with units.

The key data management systems include:
- **Serialization System**: Multi-mode serialization framework supporting checkpoint/restart, MPI communication, and object mapping
- **ObjectMap**: Runtime introspection system for navigating and modifying simulation object state
- **SST Info Tool**: Command-line utility for discovering and documenting element libraries
- **UnitAlgebra**: Type-safe arithmetic on physical quantities with automatic unit conversion

This page provides an overview of these utilities and how they integrate within SST-Core. For detailed information on specific subsystems, see sections 6.1-6.4.

## Serialization and Checkpointing Overview

The serialization system provides a multi-mode framework for converting C++ objects to/from binary format, supporting checkpoint/restart, MPI synchronization, and runtime introspection. The `serializer` class operates in four distinct modes, each serving a different purpose in the simulation lifecycle.

**Serialization Modes**

Diagram: Serialization System Modes and Flow
```mermaid
flowchart LR
    Object["C++ Object"] --> Serializer["serializer"]
    
    Serializer --> SIZER["SIZER Mode"]
    Serializer --> PACK["PACK Mode"]
    Serializer --> UNPACK["UNPACK Mode"]
    Serializer --> MAP["MAP Mode"]
    
    SIZER --> SizeCalc["Calculate buffer size"]
    PACK --> PackBuf["Write to buffer"]
    UNPACK --> UnpackBuf["Restore from buffer"]
    MAP --> ObjMap["Create ObjectMap tree"]
    
    SizeCalc --> SizeInfo["size_t bufferSize"]
    PackBuf --> Buffer["char* buffer"]
    UnpackBuf --> NewObj["Restored Object"]
    ObjMap --> Introspect["Runtime Inspection"]
```

Sources: [src/sst/core/serialization/serializer.h:65-115](), [src/sst/core/serialization/serialize.h:86-108]()

**Core Serialization Classes**

Diagram: Key Serialization Classes
```mermaid
classDiagram
    class serializer {
        +SERIALIZE_MODE mode_
        +ser_sizer sizer_
        +ser_packer packer_
        +ser_unpacker unpacker_
        +ser_mapper mapper_
        +start_sizing()
        +start_packing(char*, size_t)
        +start_unpacking(char*, size_t)
        +start_mapping(ObjectMap*)
        +enable_pointer_tracking()
    }
    
    class serialize_impl~T~ {
        +operator()(T&, serializer&, ser_opt_t)
    }
    
    class serializable {
        +serialize_order(serializer&)
    }
    
    class pvt_sst_ser_object {
        <<function>>
    }
    
    serializer --> "ser_sizer" : sizing
    serializer --> "ser_packer" : packing
    serializer --> "ser_unpacker" : unpacking
    serializer --> "ser_mapper" : mapping
    
    pvt_sst_ser_object --> serialize_impl : invokes
    serialize_impl --> serializable : calls serialize_order
```

Sources: [src/sst/core/serialization/serializer.h:118-299](), [src/sst/core/serialization/serialize.h:130-170](), [src/sst/core/serialization/serialize.h:172-246]()

The serialization process uses the `SST_SER` macro to serialize member variables, with optional flags controlling behavior:

| SerOption Flag | Purpose |
|----------------|---------|
| `SerOption::none` | Default serialization |
| `SerOption::as_ptr` | Track non-pointer objects like pointers |
| `SerOption::as_ptr_elem` | Pass as_ptr to container elements |
| `SerOption::map_read_only` | Mark variable read-only in MAP mode |
| `SerOption::no_map` | Exclude from MAP mode |

Sources: [src/sst/core/serialization/serialize.h:53-84](), [src/sst/core/serialization/serialize.h:414-421]()

**Specialized Type Support**

The system provides specialized `serialize_impl` templates for:
- Primitive types via [src/sst/core/serialization/impl/serialize_trivial.h]()
- STL containers via [src/sst/core/serialization/impl/serialize_insertable.h]()
- Arrays via [src/sst/core/serialization/impl/serialize_array.h]()
- Smart pointers via [src/sst/core/serialization/impl/serialize_shared_ptr.h](), [src/sst/core/serialization/impl/serialize_unique_ptr.h]()
- Optional types via [src/sst/core/serialization/impl/serialize_optional.h]()
- Variants via [src/sst/core/serialization/impl/serialize_variant.h]()
- Strings via [src/sst/core/serialization/impl/serialize_string.h]()

Sources: [src/sst/core/serialization/serialize.h:453-467]()

## ObjectMap Introspection System

The `ObjectMap` class hierarchy provides runtime introspection of serialized objects, enabling debugging tools to navigate object hierarchies, inspect values, and modify state. This system is created when `serializer::start_mapping()` is called, generating a navigable tree structure representing the object graph.

**ObjectMap Class Hierarchy**

Diagram: ObjectMap Class Structure
```mermaid
classDiagram
    class ObjectMap {
        #ObjectMapMetaData* mdata_
        #bool read_only_
        +getVariables() ObjectMultimap&
        +getAddr() void*
        +getType() string
        +getName() string
        +getFullName() string
        +selectParent() ObjectMap*
        +selectVariable(string, bool&) ObjectMap*
        +get() string
        +set(string)
        +isFundamental() bool
        +isContainer() bool
    }
    
    class ObjectMapFundamental~T~ {
        #T* addr_
        +get() string
        +set_impl(string)
        +isFundamental() bool
        +getAddr() void*
    }
    
    class ObjectMapClass {
        #void* addr_
        #ObjectMultimap variables_
        +getVariables() ObjectMultimap&
        +addVariable(string, ObjectMap*)
        +removeVariable(string)
    }
    
    class ObjectMapContainer~T~ {
        #T* addr_
        #ObjectMultimap variables_
        +isContainer() bool
        +getVariables() ObjectMultimap&
    }
    
    class ObjectMapDeferred~T~ {
        #T* addr_
        #ObjectMap* obj_
        +activate_callback()
        +deactivate_callback()
    }
    
    ObjectMap <|-- ObjectMapFundamental : specializes
    ObjectMap <|-- ObjectMapClass : specializes
    ObjectMap <|-- ObjectMapContainer : specializes
    ObjectMap <|-- ObjectMapDeferred : specializes
```

Sources: [src/sst/core/serialization/objectMap.h:185-557](), [src/sst/core/serialization/objectMap.h:610-730](), [src/sst/core/serialization/objectMapDeferred.h:28-124]()

**Navigating Object Hierarchies**

Each `ObjectMap` maintains a `ObjectMapMetaData*` pointer that tracks the traversal path through the object graph. This enables:
- `selectVariable(name, loop_detected)` - Navigate to child object
- `selectParent()` - Navigate to parent object
- `getFullName()` - Get full hierarchical path
- Loop detection when circular references exist

The `ObjectMultimap` container stores child variables using `ObjectMultimapCmp` for smart key comparison (numeric keys are compared numerically, not lexicographically).

Sources: [src/sst/core/serialization/objectMap.h:79-102](), [src/sst/core/serialization/objectMap.h:44-63](), [src/sst/core/serialization/objectMap.cc:22-186]()

**Watch Points and Comparisons**

The `ObjectMapComparison` class enables setting watch points on variables:

Diagram: ObjectMapComparison Watch Point System
```mermaid
classDiagram
    class ObjectMapComparison {
        #string name_
        #ObjectMap* obj_
        +compare() bool
        +getCurrentValue() string
        +getVar() void*
        +print(ostream&)
    }
    
    class ObjectMapComparisonFundamental~T~ {
        #T* var1_
        #T* var2_
        #Op op_
        #T value_
        #vector~T~ history_
        +compare() bool
        +getCurrentValue() string
    }
    
    class Op {
        <<enumeration>>
        LT
        LTE
        GT
        GTE
        EQ
        NEQ
        CHANGED
        INVALID
    }
    
    ObjectMapComparison <|-- ObjectMapComparisonFundamental : implements
    ObjectMapComparison --> Op : uses
```

Sources: [src/sst/core/serialization/objectMap.h:114-176](), [src/sst/core/serialization/objectMap.h:747-938]()

**ObjectBuffer for Memory Inspection**

The `ObjectBuffer` class provides direct memory access for advanced debugging:

```cpp
// Defined in objectMap.h
class ObjectBuffer {
    void* addr_;
    size_t size_;
public:
    void* getBuffer() const { return addr_; }
    size_t getSize() const { return size_; }
};
```

Sources: [src/sst/core/serialization/objectMap.h:1062-1096]()

## SST Info Tool Architecture

The `sst-info` utility queries element libraries to display component metadata, parameters, ports, and statistics. It uses the `ElemLoader` to dynamically load libraries and the `ELI::InfoDatabase` to retrieve element information.

**SST Info Execution Flow**

Diagram: SST Info Tool Architecture
```mermaid
flowchart TD
    CLI["sst-info command"] --> SSTInfoConfig["SSTInfoConfig::parseCmdLine()"]
    SSTInfoConfig --> ElemLoader["ElemLoader"]
    
    ElemLoader --> SearchPaths["searchPaths string"]
    ElemLoader --> LoadLib["loadLibrary(elemlib, err_os)"]
    LoadLib --> dlopen["dlopen(libname.so)"]
    dlopen --> ELI["ELI::LoadedLibraries"]
    
    ELI --> InfoDB["ELI::InfoDatabase"]
    InfoDB --> CompLib["getLibrary~Component~(elemlib)"]
    InfoDB --> SubLib["getLibrary~SubComponent~(elemlib)"]
    InfoDB --> ModLib["getLibrary~Module~(elemlib)"]
    
    CompLib --> SSTLibInfo["SSTLibraryInfo"]
    SubLib --> SSTLibInfo
    ModLib --> SSTLibInfo
    
    SSTLibInfo --> Output{"Output Format"}
    Output -->|"Human"| HumanOut["outputHumanReadable()"]
    Output -->|"XML"| XMLOut["outputXML()"]
    Output -->|"Interactive"| IntOut["InteractiveWindow"]
```

Sources: [src/sst/core/sstinfo.cc:143-187](), [src/sst/core/sstinfo.cc:615-650](), [src/sst/core/elemLoader.cc:145-294]()

**Key Classes**

| Class | File | Purpose |
|-------|------|---------|
| `SSTInfoConfig` | [src/sst/core/sstinfo.h:42-156]() | Command-line parsing and configuration |
| `SSTLibraryInfo` | [src/sst/core/sstinfo.h:164-316]() | Per-library information container |
| `ElemLoader` | [src/sst/core/elemLoader.h:23-53]() | Dynamic library loading |
| `Factory` | [src/sst/core/factory.h:54-387]() | Element instantiation and validation |

**Interactive Mode Commands**

When invoked with `-i`, SST Info provides an ncurses-based interface (if available):

| Command | Syntax | Purpose |
|---------|--------|---------|
| `list` | `list [all\|libraries\|lib[.comp]]` | Display library/component information |
| `find` | `find <field> <search>` | Search components by field content |
| `help` | `help [command]` | Display help information |
| `quit` | `quit` | Exit interactive mode |

The search fields include: `description`, `version`, `compiledate`, `category`, `interface`, `parameters`, `ports`, `subcomponents`, `statistics`, `profile`, `attributes`.

Sources: [src/sst/core/sstinfo.cc:189-306](), [src/sst/core/sstinfo.cc:326-426]()

**Library Information Storage**

Diagram: SSTLibraryInfo Structure
```mermaid
classDiagram
    class SSTLibraryInfo {
        -string m_name
        -map~string,vector~ComponentInfo~~ m_components
        -bool m_libraryFilter
        -vector~string~ m_componentFilters
        -vector~string~ m_componentNames
        +setAllLibraryInfo()
        +setLibraryInfo(baseName, compName, info)
        +outputText(stringstream&)
        +filterSearch(stringstream&, tag, searchTerm)
    }
    
    class ComponentInfo {
        +string componentName
        +vector~string~ stringIndexer
        +map~string,string~ infoMap
    }
    
    SSTLibraryInfo --> ComponentInfo : contains
    
    class ELI_InfoDatabase {
        <<template>>
        +getLibrary~BaseType~(libname) InfoLibrary*
    }
    
    SSTLibraryInfo ..> ELI_InfoDatabase : queries
```

Sources: [src/sst/core/sstinfo.h:164-316](), [src/sst/core/sstinfo.cc:843-1041]()

## UnitAlgebra for Physical Quantities

The `UnitAlgebra` class provides type-safe arithmetic on physical quantities with automatic unit checking and conversion. It uses the `Units` class to track numerator/denominator units and `sst_big_num` (a `decimal_fixedpoint<3,3>` type) for high-precision values.

**UnitAlgebra Architecture**

Diagram: UnitAlgebra Class Structure
```mermaid
classDiagram
    class UnitAlgebra {
        -Units unit
        -sst_big_num value
        +UnitAlgebra(string)
        +operator+=(UnitAlgebra&)
        +operator-=(UnitAlgebra&)
        +operator*=(UnitAlgebra&)
        +operator/=(UnitAlgebra&)
        +operator==(UnitAlgebra&) bool
        +operator~(UnitAlgebra&) bool
        +toString(precision) string
        +toStringBestSI(precision) string
        +hasUnits(string) bool
        +getValue() sst_big_num
        +getRoundedValue() int64_t
        +invert() UnitAlgebra&
    }
    
    class Units {
        -vector~unit_id_t~ numerator
        -vector~unit_id_t~ denominator
        +Units(string, sst_big_num&)
        +operator*=(Units&)
        +operator/=(Units&)
        +operator==(Units&) bool
        +invert() Units&
        +toString() string
        +static registerBaseUnit(string)
        +static registerCompoundUnit(string, string)
    }
    
    class sst_big_num {
        <<typedef decimal_fixedpoint~3,3~>>
        +operator+=(sst_big_num&)
        +operator-=(sst_big_num&)
        +operator*=(sst_big_num&)
        +operator/=(sst_big_num&)
        +toString(precision) string
    }
    
    UnitAlgebra --> Units : contains
    UnitAlgebra --> sst_big_num : contains
```

Sources: [src/sst/core/unitAlgebra.h:106-308](), [src/sst/core/unitAlgebra.h:41-98](), [src/sst/core/decimal_fixedpoint.h:34-1276]()

**Unit System**

Base units are registered in static maps:

| Map | Type | Purpose |
|-----|------|---------|
| `valid_base_units` | `map<string, unit_id_t>` | Base units (s, B, b, events) |
| `valid_compound_units` | `map<string, pair<Units, sst_big_num>>` | Compound units (Hz, Bps, bps) |
| `unit_strings` | `map<unit_id_t, string>` | ID to name mapping |

SI prefixes (a, f, p, n, u, m, k, K, M, G, T, P, E) and binary prefixes (Ki, Mi, Gi, Ti, Pi, Ei) are handled in `si_unit_map()`.

Sources: [src/sst/core/unitAlgebra.cc:44-56](), [src/sst/core/unitAlgebra.h:41-63](), [src/sst/core/unitAlgebra.cc:165-213]()

**Parsing and Arithmetic**

The `UnitAlgebra(const string&)` constructor parses strings like `"10ns"`, `"2GHz"`, `"4MiB"`. The `Units::addUnit()` method handles SI prefix extraction and unit lookup:

```
Format: NUMBER UNITS
  UNITS = NUMERATOR [/ DENOMINATOR]
  NUMERATOR|DENOMINATOR = UNIT[-UNIT]*
  UNIT = [SI_PREFIX] BASE|COMPOUND_UNIT
```

Arithmetic operations check unit compatibility:
- Addition/subtraction: Units must match
- Multiplication: Units are combined (numerators concatenated)
- Division: Units are inverted and combined
- Comparison: Units must match

Sources: [src/sst/core/unitAlgebra.cc:251-437](), [src/sst/core/unitAlgebra.cc:92-163]()

**Integration with TimeLord**

The `TimeLord` class uses `UnitAlgebra` to convert between time strings and simulation cycles:

```cpp
// In TimeLord
TimeConverter* getTimeConverter(const UnitAlgebra& ts) {
    UnitAlgebra period = ts;
    UnitAlgebra uaFactor = period / timeBase;  // Convert to cycles
    SimTime_t simCycles = uaFactor.getRoundedValue();
    return getTimeConverter(simCycles);
}
```

Sources: [src/sst/core/timeLord.cc:59-116]()

**ObjectMap Integration**

`UnitAlgebra` provides specialized `ObjectMapFundamental<UnitAlgebra>` for runtime inspection, displaying values in SI format via `toStringBestSI()`.

Sources: [src/sst/core/unitAlgebra.h:409-462](), [src/sst/core/timeLord.cc:185-261]()



## Thread Safety Utilities

SST-Core provides several thread-safe data structures and synchronization primitives in the `ThreadSafe` namespace to assist with parallel simulation. These utilities help manage concurrent access to data and synchronization between threads.

### Key Components

```mermaid
classDiagram
    class Barrier {
        -size_t origCount
        -atomic<bool> enabled
        -atomic<size_t> count
        -atomic<size_t> generation
        +Barrier(size_t)
        +wait()
        +resize()
        +disable()
    }
    
    class Spinlock {
        -atomic_flag latch
        +lock()
        +unlock()
    }
    
    class EmptySpinlock {
        +lock()
        +unlock()
    }
    
    class BoundedQueue~T~ {
        -cell_t* data
        -atomic<size_t> rPtr
        -atomic<size_t> wPtr
        +initialize(size_t)
        +size()
        +empty()
        +try_insert(T)
        +try_remove(T&)
        +remove()
    }
    
    class UnboundedQueue~T~ {
        -Node* first
        -Node* last
        -Spinlock consumerLock
        -Spinlock producerLock
        +insert(T)
        +try_remove(T&)
        +remove()
    }
    
    Spinlock <|-- EmptySpinlock : specialization
```

### Thread Synchronization

The `Barrier` class provides thread synchronization functionality similar to pthreads barriers. It allows multiple threads to wait until all threads have reached a certain point in code execution.

Usage example:
```cpp
SST::Core::ThreadSafe::Barrier barrier(numThreads);

// In each thread:
barrier.wait();  // Wait for all threads to reach this point
```

### Thread-Safe Containers

The thread-safe containers provide concurrent access to queue data structures:

1. **BoundedQueue**: A fixed-size lock-free queue using atomic operations
2. **UnboundedQueue**: A dynamically-sized queue using spinlocks

Usage example:
```cpp
// Create a bounded queue
SST::Core::ThreadSafe::BoundedQueue<Event*> eventQueue(1024);

// Producer thread
eventQueue.try_insert(newEvent);

// Consumer thread
Event* event = eventQueue.remove();
```

### Locking Primitives

1. **Spinlock**: A lightweight spin-based mutex implementation
2. **EmptySpinlock**: A no-op spinlock for when locking is conditionally needed

Additionally, helper functions for atomic operations include:
- `atomic_fetch_max`: Atomically updates a value to the maximum of current and new value
- `atomic_fetch_min`: Atomically updates a value to the minimum of current and new value

Sources: [src/sst/core/threadsafe.h:1-359]().

## Memory Management

SST-Core provides memory management utilities to optimize allocation for frequently created and destroyed objects, particularly events and activities during simulation.

### Memory Pool System

The `MemPoolItem` base class serves as the foundation for classes that use memory pools, providing efficient allocation and deallocation of objects that are created and destroyed frequently.

```mermaid
classDiagram
    class MemPoolItem {
        +void* operator new(size_t)
        +void operator delete(void*)
        +toString()
        +print()
    }
    
    class serializable {
        +serialize_order()
    }
    
    MemPoolItem --|> serializable : inherits
    
    class Activity {
        +execute()
        +getDeliveryTime()
    }
    
    class Event {
        +serialize_order()
        +getDeliveryTime()
    }
    
    Activity --|> MemPoolItem : inherits
    Event --|> Activity : inherits
```

Key features:
1. Custom memory allocation for pool-managed objects
2. Reduced allocation overhead for frequently created objects
3. Integration with the serialization system for checkpoint/restart capability
4. String representation for debugging and logging

### Usage

Classes that need to benefit from memory pooling should inherit from `MemPoolItem`:

```cpp
class MyEvent : public SST::Core::MemPoolItem {
public:
    // Custom constructors and methods
    
    // Override if custom string representation is needed
    std::string toString() const override {
        return "MyEvent: " + std::to_string(someValue);
    }
    
private:
    int someValue;
};

// Objects will now use memory pooling
MyEvent* event = new MyEvent();
// When done
delete event;  // Returns to memory pool instead of free()
```

Sources: [src/sst/core/mempool.h:1-61]().

## Interactive Debugging

SST-Core provides tools for interactive debugging during simulation runs, allowing inspection and manipulation of simulation state.

### SimpleDebugger

The `SimpleDebugger` class provides an interactive command-line interface that can be launched during simulation, allowing users to:

1. Examine component state
2. Inspect variable values
3. Navigate component hierarchy
4. Set watch points
5. Control simulation execution

```mermaid
flowchart TD
    A["Simulation"] --> B["Interactive Console"]
    B --> C["SimpleDebugger"]
    
    C --> D["Command Interpreter"]
    D --> E["pwd command"]
    D --> F["ls command"]
    D --> G["cd command"]
    D --> H["print command"]
    D --> I["set command"]
    D --> J["time command"]
    D --> K["run command"]
    D --> L["watch command"]
    D --> M["unwatch command"]
    
    E --> N["ObjectMap System"]
    F --> N
    G --> N
    H --> N
    I --> N
    
    L --> O["WatchPoint System"]
    M --> O
    
    J --> P["Simulation Control"]
    K --> P
```

### Command Reference

| Command | Description |
|---------|-------------|
| pwd | Print current component path |
| ls | List subcomponents and variables |
| cd [component] | Change to another component |
| print [variable] | Display variable value |
| set [variable] [value] | Set variable value |
| time | Show current simulation time |
| run [cycles] | Run simulation for specified cycles |
| watch [component.variable] | Set a watchpoint |
| unwatch [id] | Remove a watchpoint |

### ObjectMap System

The debugging interface uses the `ObjectMap` system from the serialization infrastructure to access and modify component state during runtime. This provides a unified view of the simulation object hierarchy and their state.

Sources: [src/sst/core/impl/interactive/simpleDebug.h:1-84](). [src/sst/core/impl/interactive/simpleDebug.cc:1-125](). [src/sst/core/serialization/objectMapDeferred.h]().

## Profiling Tools

SST-Core includes profiling tools to help measure and analyze simulation performance, particularly focusing on event and clock handler execution times.

### Core Profiling Infrastructure

The core profiling system provides timing functions to measure execution time of code segments:

```cpp
// Get the current time
SST::Core::Profile::ProfData_t start = SST::Core::Profile::now();

// Code to measure
// ...

// Calculate elapsed time
double elapsed = SST::Core::Profile::getElapsed(start);
```

### Handler Profiling Tools

SST provides specialized tools for profiling different handler types:

1. **EventHandlerProfileTool**: Profiles event handler execution
2. **ClockHandlerProfileTool**: Profiles clock handler execution

```mermaid
classDiagram
    class ProfileTool {
        <<abstract>>
        +registerProfilePoint()
        +output()
    }
    
    class EventHandlerProfileTool {
        -Profile_Level profile_level_
        -bool track_ports_
        -bool profile_sends_
        -bool profile_receives_
        +beforeHandler()
        +afterHandler()
        +eventSent()
    }
    
    class ClockHandlerProfileTool {
        -Profile_Level profile_level_
        +beforeHandler()
        +afterHandler()
    }
    
    ProfileTool <|-- EventHandlerProfileTool : extends
    ProfileTool <|-- ClockHandlerProfileTool : extends
    
    class EventHandlerProfileToolCount {
        -map~string,event_data_t~ data_
        +beforeHandler()
        +afterHandler()
        +eventSent()
        +output()
    }
    
    class EventHandlerProfileToolTime {
        -map~string,timing_data_t~ data_
        +beforeHandler()
        +afterHandler()
        +output()
    }
    
    EventHandlerProfileTool <|-- EventHandlerProfileToolCount : extends
    EventHandlerProfileTool <|-- EventHandlerProfileToolTime : extends
```

### Using Profiling Tools

Profiling tools can be configured in the SST input file:

```python
# In your SST Python configuration
sst.setProfileInfo({
    "handler": {
        "module": "sst.profile.handler.event.time",
        "params": {
            "level": "component",
            "track_ports": "true",
            "profile_sends": "false",
            "profile_receives": "true"
        }
    }
})
```

The profiling system can generate reports showing:
- Call counts for handlers
- Total time spent in handlers
- Average execution time
- Statistics by component type, individual component, or globally

Sources: [src/sst/core/profile.h:1-67](). [src/sst/core/profile/eventHandlerProfileTool.h:1-295](). [src/sst/core/profile/clockHandlerProfileTool.h:1-167]().

## Warning Macros

SST-Core provides a set of warning macros to help manage compiler warnings across different compiler versions and platforms. These macros standardize the way warnings are suppressed, making the codebase more portable.

### Key Macros

```mermaid
flowchart TD
    A["SST Warning Macros"] --> B["Compiler Detection"]
    B --> C["GCC Macros"]
    B --> D["Clang Macros"]
    B --> E["Other Compiler Macros"]
    
    C --> F["GCC Warning Controls"]
    D --> G["Clang Warning Controls"]
    E --> H["No-op Macros"]
    
    F --> I["DISABLE_WARN_..."]
    G --> I
    H --> I
    
    I --> J["REENABLE_WARNING"]
```

Common warning control macros include:

| Macro | Purpose |
|-------|---------|
| DISABLE_WARN_DEPRECATED_REGISTER | Suppress warnings about deprecated 'register' keyword |
| DISABLE_WARN_FORMAT_SECURITY | Suppress format security warnings |
| DISABLE_WARN_MAYBE_UNINITIALIZED | Suppress potentially uninitialized variable warnings |
| DISABLE_WARN_STRICT_ALIASING | Suppress strict aliasing warnings |
| DISABLE_WARN_MISSING_OVERRIDE | Suppress missing override/virtual warnings |
| DISABLE_WARN_DEPRECATED_DECLARATION | Suppress deprecated declaration warnings |
| REENABLE_WARNING | Re-enable warnings previously disabled |

### Usage Example

```cpp
// Disable a specific warning for a section of code
DISABLE_WARN_DEPRECATED_DECLARATION
someDeprecatedFunction();
REENABLE_WARNING
```

The system automatically detects the compiler being used (GCC, Clang, or other) and applies appropriate pragmas to control warnings.

Sources: [src/sst/core/warnmacros.h:1-95]().

## Element Library Interface (ELI)

While the Element Library Interface (ELI) system is covered in detail in [Element Library Interface](#5.3), it's worth noting some utility functions for categorizing components.

### Category Information Utilities

The ELI system provides a mechanism for categorizing elements:

```cpp
// In component class definition
SST_ELI_CATEGORY_INFO(COMPONENT_CATEGORY_PROCESSOR)
```

Predefined categories include:
- COMPONENT_CATEGORY_PROCESSOR
- COMPONENT_CATEGORY_MEMORY
- COMPONENT_CATEGORY_NETWORK
- COMPONENT_CATEGORY_SYSTEM
- COMPONENT_CATEGORY_UNCATEGORIZED

This categorization helps with organization in the SST Info Tool and documentation.

Sources: [src/sst/core/eli/categoryInfo.h:1-69](). [src/sst/core/eli/interfaceInfo.h:1-70]().

## Miscellaneous Utilities

SST-Core provides several additional utility classes and functions:

### Serialization Utility Functions

The serialization system includes utility helper functions for template type matching and comparison:

- `is_same_template_v`: Determines if two template types are the same
- `is_same_type_template_v`: Checks if a type matches a specific template

```cpp
// Example usage in serialization code
template <typename T>
constexpr bool is_adapter_v = is_same_type_template_v<T, std::stack> || 
                             is_same_type_template_v<T, std::queue>;
```

Sources: [src/sst/core/serialization/impl/serialize_utility.h:1-40]().

### Additional Resources

For complete details about specific utilities, refer to the source code in the SST-Core repository. The utilities and tools described here are designed to make simulation development, debugging, and analysis more efficient within the SST framework.

---

# Page: Serialization and Checkpointing

# Serialization and Checkpointing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sst/core/Makefile.am](src/sst/core/Makefile.am)
- [src/sst/core/from_string.h](src/sst/core/from_string.h)
- [src/sst/core/linkMap.h](src/sst/core/linkMap.h)
- [src/sst/core/serialization/impl/serialize_adapter.h](src/sst/core/serialization/impl/serialize_adapter.h)
- [src/sst/core/serialization/impl/serialize_array.h](src/sst/core/serialization/impl/serialize_array.h)
- [src/sst/core/serialization/impl/serialize_insertable.h](src/sst/core/serialization/impl/serialize_insertable.h)
- [src/sst/core/serialization/impl/serialize_trivial.h](src/sst/core/serialization/impl/serialize_trivial.h)
- [src/sst/core/serialization/impl/serialize_tuple.h](src/sst/core/serialization/impl/serialize_tuple.h)
- [src/sst/core/serialization/impl/serialize_unique_ptr.h](src/sst/core/serialization/impl/serialize_unique_ptr.h)
- [src/sst/core/serialization/impl/serialize_utility.h](src/sst/core/serialization/impl/serialize_utility.h)
- [src/sst/core/serialization/impl/serialize_valarray.h](src/sst/core/serialization/impl/serialize_valarray.h)
- [src/sst/core/serialization/serialize.h](src/sst/core/serialization/serialize.h)
- [src/sst/core/testElements/coreTest_Serialization.cc](src/sst/core/testElements/coreTest_Serialization.cc)
- [tests/testsuite_default_Serialization.py](tests/testsuite_default_Serialization.py)

</details>



## Purpose and Scope

This page documents the serialization framework in SST-Core, which provides the ability to convert simulation state to and from binary representations. The system supports three primary use cases:

1. **Event Serialization**: Fast serialization for inter-rank communication during parallel simulations
2. **Checkpoint/Restart**: Saving and restoring complete simulation state
3. **Runtime Introspection**: Creating navigable object maps for debugging and analysis

For information about the ObjectMap introspection system, see [Object Introspection (ObjectMap)](#6.2). For general data management utilities, see the overview at [Data Management and Utilities](#6).

Sources: [src/sst/core/serialization/serialize.h:1-471](), [Diagram 6 from architecture overview]()

---

## Architecture Overview

The serialization system centers on the `serializer` class, which operates in four distinct modes. Each mode serves a specific purpose in the serialization workflow:

```mermaid
graph TB
    subgraph "User Code"
        Component["Component<br/>serialize_order()"]
        Event["Event/Handler<br/>serialize_order()"]
    end
    
    subgraph "Serialization API"
        SST_SER["SST_SER macro<br/>Entry point"]
        serialize["pvt::serialize<T><br/>Gateway"]
        serialize_impl["serialize_impl<T><br/>Type specializations"]
    end
    
    subgraph "serializer Core"
        Serializer["serializer class"]
        SIZER["sizer<br/>Calculate size"]
        PACKER["packer<br/>Write buffer"]
        UNPACKER["unpacker<br/>Read buffer"]
        MAPPER["mapper<br/>Create ObjectMap"]
    end
    
    subgraph "Use Cases"
        EventComms["Event Communication<br/>MPI/Thread Sync"]
        Checkpoint["Checkpoint Files<br/>Save/Restore"]
        Debug["ObjectMap<br/>Introspection"]
    end
    
    Component --> SST_SER
    Event --> SST_SER
    SST_SER --> serialize
    serialize --> serialize_impl
    serialize_impl --> Serializer
    
    Serializer --> SIZER
    Serializer --> PACKER
    Serializer --> UNPACKER
    Serializer --> MAPPER
    
    SIZER --> EventComms
    PACKER --> EventComms
    UNPACKER --> EventComms
    
    SIZER --> Checkpoint
    PACKER --> Checkpoint
    UNPACKER --> Checkpoint
    
    MAPPER --> Debug
```

**Serialization System Architecture**: The `serializer` class provides four operational modes accessed through a common API. User code calls `SST_SER` macros, which route through `pvt::serialize<T>` gateway functions to type-specific `serialize_impl<T>` specializations.

Sources: [src/sst/core/serialization/serialize.h:86-448](), [src/sst/core/serialization/serializer.h]()

---

## Serializer Modes

The `serializer` class operates in four modes, selected via the `mode()` method. Each mode performs a distinct operation on the same serialization code:

| Mode | Purpose | Operation | Pointer Tracking |
|------|---------|-----------|------------------|
| `SIZER` | Size calculation | Compute required buffer size | Optional |
| `PACK` | Binary writing | Write data to buffer | Optional |
| `UNPACK` | Binary reading | Read data from buffer, allocate objects | Optional |
| `MAP` | Introspection | Build ObjectMap hierarchy | Always enabled |

### Mode Workflow

```mermaid
sequenceDiagram
    participant User
    participant serializer
    participant Buffer
    participant Object

    Note over User,Object: SIZER Mode
    User->>serializer: start_sizing()
    User->>serializer: SST_SER(data)
    serializer->>serializer: Accumulate size
    User->>serializer: size()
    serializer-->>User: total_bytes
    
    Note over User,Object: PACK Mode
    User->>Buffer: Allocate buffer
    User->>serializer: start_packing(buffer, size)
    User->>serializer: SST_SER(data)
    serializer->>Buffer: Write bytes
    
    Note over User,Object: UNPACK Mode
    User->>serializer: start_unpacking(buffer, size)
    User->>serializer: SST_SER(data)
    serializer->>Buffer: Read bytes
    serializer->>Object: Allocate if pointer
    
    Note over User,Object: MAP Mode
    User->>serializer: start_mapping(root)
    User->>serializer: SST_SER(data)
    serializer->>Object: Create ObjectMap nodes
    User->>Object: Navigate hierarchy
```

**Serializer Mode Sequence**: A complete serialization typically uses SIZER followed by PACK. UNPACK is used during deserialization. MAP mode is independent and creates runtime introspection data.

Sources: [src/sst/core/serialization/serializer.h](), [src/sst/core/testElements/coreTest_Serialization.cc:53-105]()

---

## Serialization API

### SST_SER Macro

The primary interface for serialization is the `SST_SER` macro, which provides compile-time variable name capture and runtime options:

```cpp
// Basic serialization
SST_SER(my_variable);

// With options
SST_SER(my_ptr, SerOption::as_ptr);
SST_SER(container_data, SerOption::as_ptr_elem);
SST_SER(debug_only, SerOption::no_map);
SST_SER(constant_value, SerOption::map_read_only);

// Custom name for ObjectMap
SST_SER_NAME(data, "custom_name", SerOption::none);
```

### SerOption Flags

The `SerOption` enum controls serialization behavior:

| Option | Purpose | Usage |
|--------|---------|-------|
| `none` | Default behavior | No special handling |
| `as_ptr` | Track non-pointer as pointer | For objects referenced by multiple pointers |
| `as_ptr_elem` | Track container elements as pointers | Propagates `as_ptr` to container contents |
| `map_read_only` | Mark ObjectMap as read-only | For constants or derived values |
| `no_map` | Skip in MAP mode | Exclude from introspection |

Sources: [src/sst/core/serialization/serialize.h:48-84](), [src/sst/core/serialization/serialize.h:413-429]()

### Component Integration

Components and Events implement serialization by defining a `serialize_order()` method:

```cpp
class MyComponent : public SST::Component {
    int counter;
    std::vector<double> data;
    SubComponent* sub_comp;
    
    void serialize_order(SST::Core::Serialization::serializer& ser) override {
        SST_SER(counter);
        SST_SER(data);
        SST_SER(sub_comp);
    }
};
```

Sources: [src/sst/core/serialization/serialize.h:130-170](), [src/sst/core/linkMap.h:36-40]()

---

## Type Support System

The serialization framework uses template specialization to handle different C++ types. The system automatically selects the appropriate `serialize_impl<T>` specialization based on type traits:

```mermaid
graph TD
    T["Type T"]
    
    T --> Polymorphic{"Polymorphic?"}
    Polymorphic -->|Yes| Serializable["serializable base<br/>Virtual dispatch"]
    Polymorphic -->|No| NonPoly["Non-polymorphic"]
    
    NonPoly --> Trivial{"Trivially<br/>serializable?"}
    Trivial -->|Yes| TrivialImpl["serialize_impl<br/>trivial types"]
    Trivial -->|No| NonTrivial["Non-trivial"]
    
    NonTrivial --> Array{"Array?"}
    Array -->|Fixed| FixedArray["serialize_impl<br/>T[N], array<T,N>"]
    Array -->|Dynamic| DynArray["serialize_impl<br/>array_wrapper"]
    Array -->|No| Container{"Container?"}
    
    Container -->|insertable| Insertable["serialize_impl<br/>vector, map, set"]
    Container -->|adapter| Adapter["serialize_impl<br/>stack, queue"]
    Container -->|No| Special{"Special?"}
    
    Special -->|tuple/pair| Tuple["serialize_impl<br/>tuple, pair"]
    Special -->|unique_ptr| UniquePtr["serialize_impl<br/>unique_ptr"]
    Special -->|shared_ptr| SharedPtr["serialize_impl<br/>shared_ptr"]
    Special -->|optional| Optional["serialize_impl<br/>optional"]
    Special -->|No| Default["Default serialize_impl<br/>Calls serialize_order()"]
```

**Type Dispatch System**: The serialization framework selects specialized handlers based on compile-time type properties. Types not handled by specializations must provide a `serialize_order()` method.

Sources: [src/sst/core/serialization/serialize.h:130-170](), [src/sst/core/serialization/impl/serialize_utility.h:188-248]()

### Trivially Serializable Types

Types that can be copied as raw bytes without special handling are optimized using `is_trivially_serializable_v`:

**Trivially Serializable Types**:
- Arithmetic types (int, float, double, etc.)
- Enumerations
- Member object pointers (not function pointers)
- `std::complex<T>`, C99 `_Complex`
- `std::bitset<N>`
- Trivially copyable, standard layout aggregates with all trivially serializable members

**Not Trivially Serializable**:
- Pointers (require tracking and allocation)
- Types with `serialize_order()` method
- Types with non-trivial copy semantics
- Containers (require size serialization)

Sources: [src/sst/core/serialization/impl/serialize_utility.h:156-248](), [src/sst/core/serialization/impl/serialize_trivial.h:52-119]()

### Container Support

The framework provides specialized handlers for STL containers:

| Container Category | Types | Specialization |
|-------------------|-------|----------------|
| Insertable | `vector`, `deque`, `list`, `forward_list` | [serialize_insertable.h:135-263]() |
| Associative | `map`, `multimap`, `set`, `multiset` | [serialize_insertable.h:135-263]() |
| Unordered | `unordered_map`, `unordered_set`, etc. | [serialize_insertable.h:135-263]() |
| Adapters | `stack`, `queue`, `priority_queue` | [serialize_adapter.h:33-75]() |
| Arrays | `array<T,N>`, `T[N]`, dynamic arrays | [serialize_array.h:172-236]() |
| Special | `tuple`, `pair`, `valarray`, `bitset` | Multiple files |

Sources: [src/sst/core/serialization/impl/serialize_insertable.h:102-263](), [src/sst/core/serialization/impl/serialize_adapter.h:27-75]()

---

## Pointer Tracking System

Pointer tracking enables correct handling of shared pointers, circular references, and aliasing. It is **disabled by default** for performance during event communication, and **enabled** for checkpointing and mapping.

### Enabling Pointer Tracking

```cpp
serializer ser;
ser.enable_pointer_tracking();

// Now pointers are tracked across serialization
std::shared_ptr<Data> ptr1;
std::shared_ptr<Data> ptr2 = ptr1; // Will maintain sharing
SST_SER(ptr1);
SST_SER(ptr2);
```

### Tracking Behavior

```mermaid
graph LR
    subgraph "PACK Mode with Tracking"
        P1["Serialize ptr1"]
        P2["Check: seen before?"]
        P3["No: Write address + data"]
        P4["Yes: Write address only"]
        
        P1 --> P2
        P2 -->|No| P3
        P2 -->|Yes| P4
    end
    
    subgraph "UNPACK Mode with Tracking"
        U1["Deserialize ptr1"]
        U2["Check: seen before?"]
        U3["No: Allocate + read data"]
        U4["Yes: Reuse existing"]
        
        U1 --> U2
        U2 -->|No| U3
        U2 -->|Yes| U4
    end
```

**Pointer Tracking Flow**: During PACK, each unique address is serialized once. During UNPACK, shared pointers are reconstructed to point to the same object.

### as_ptr Option

The `as_ptr` option treats non-pointer objects as if they were pointers, enabling tracking:

```cpp
struct Container {
    Data actual_object;      // Not a pointer
    Data* pointer_to_it;     // Points to actual_object
    
    void serialize_order(serializer& ser) {
        SST_SER(actual_object, SerOption::as_ptr);  // Track this object
        SST_SER(pointer_to_it);                      // Will reference above
    }
};
```

Sources: [src/sst/core/serialization/serialize.h:196-245](), [src/sst/core/testElements/coreTest_Serialization.cc:163-197]()

---

## Smart Pointer Support

### std::unique_ptr

Unique pointers require special handling to transfer ownership:

```cpp
// Basic unique_ptr
std::unique_ptr<Data> ptr = std::make_unique<Data>();
SST_SER(ptr);  // Transfers ownership during deserialize

// Unbounded array with runtime size
std::unique_ptr<int[]> array(new int[100]);
size_t size = 100;
SST_SER(SST::Core::Serialization::unique_ptr(array, size));

// Custom deleter
auto deleter = [](Data* p) { custom_delete(p); };
std::unique_ptr<Data, decltype(deleter)> ptr(new Data(), deleter);
SST_SER(SST::Core::Serialization::unique_ptr(ptr, deleter));
```

Sources: [src/sst/core/serialization/impl/serialize_unique_ptr.h:52-202](), [src/sst/core/testElements/coreTest_Serialization.cc:216-256]()

### std::shared_ptr

Shared pointers maintain reference counting and aliasing relationships:

```cpp
// Shared ownership
std::shared_ptr<Data> ptr1 = std::make_shared<Data>();
std::shared_ptr<Data> ptr2 = ptr1;
SST_SER(ptr1);
SST_SER(ptr2);
// After deserialize: ptr1 and ptr2 point to same object

// Unbounded array with runtime size
std::shared_ptr<int[]> array(new int[100]);
size_t size = 100;
SST_SER(SST::Core::Serialization::shared_ptr(array, size));

// Aliasing constructor (shared_ptr points to member of another shared_ptr)
struct S { double d; int i; };
std::shared_ptr<S> s = std::make_shared<S>();
std::shared_ptr<int> alias{s, &s->i};
SST_SER(SST::Core::Serialization::shared_ptr(alias, s));
```

The framework correctly handles:
- Reference count preservation
- Weak pointer deserialization
- Aliasing relationships
- Circular references
- Tree structures with shared nodes

Sources: [src/sst/core/serialization/impl/serialize_shared_ptr.h](), [src/sst/core/testElements/coreTest_Serialization.cc:804-962]()

---

## Array Serialization

Arrays have multiple forms with different serialization approaches:

### Fixed-Size Arrays

Arrays with compile-time known size are handled automatically:

```cpp
// C-style array
int fixed_array[100];
SST_SER(fixed_array);

// std::array
std::array<double, 50> std_array;
SST_SER(std_array);

// Pointer to fixed array
int (*ptr_array)[100] = new int[100];
SST_SER(ptr_array);  // Allocates during UNPACK
```

### Dynamic Arrays

Arrays with runtime size use wrapper functions:

```cpp
// Dynamic array with size
int* dynamic_array = new int[count];
size_t count = 100;
SST_SER(SST::Core::Serialization::array(dynamic_array, count));

// Raw buffer (void*)
void* buffer = malloc(size);
size_t size = 1024;
SST_SER(SST::Core::Serialization::buffer(buffer, size));
```

### Optimization for Trivial Types

Arrays of trivially serializable types use `memcpy` for efficiency:

```cpp
// Fast path: single memcpy
double data[1000];
SST_SER(data);  // Copies sizeof(double)*1000 bytes

// Slow path: element-by-element
CustomClass objects[100];
SST_SER(objects);  // Calls serialize_impl<CustomClass> for each
```

Sources: [src/sst/core/serialization/impl/serialize_array.h:28-253](), [src/sst/core/testElements/coreTest_Serialization.cc:382-401]()

---

## Checkpoint/Restart Workflow

Checkpoint/restart enables saving and restoring complete simulation state. The typical workflow involves both `serializer` modes and file I/O:

```mermaid
sequenceDiagram
    participant Sim as Simulation_impl
    participant Chk as checkpointAction
    participant Ser as serializer
    participant Comp as Components
    participant File as Checkpoint Files
    
    Note over Sim,File: Checkpoint Creation
    Sim->>Chk: Trigger checkpoint
    Chk->>Ser: enable_pointer_tracking()
    
    Chk->>Ser: start_sizing()
    loop Each Component
        Chk->>Comp: serialize_order(ser)
        Comp->>Ser: SST_SER(members)
    end
    Chk->>Ser: size = size()
    
    Chk->>File: Allocate buffers
    Chk->>Ser: start_packing(buffer, size)
    loop Each Component
        Chk->>Comp: serialize_order(ser)
        Comp->>Ser: SST_SER(members)
    end
    Chk->>File: Write buffers to disk
    
    Note over Sim,File: Restart from Checkpoint
    Sim->>File: Load checkpoint files
    Sim->>Ser: enable_pointer_tracking()
    Sim->>Ser: start_unpacking(buffer, size)
    loop Each Component
        Ser->>Comp: Allocate if needed
        Sim->>Comp: serialize_order(ser)
        Comp->>Ser: SST_SER(members)
    end
```

**Checkpoint/Restart Flow**: Checkpointing performs a complete SIZER+PACK serialization with pointer tracking enabled. Restart performs UNPACK to reconstruct state.

### Checkpoint Files

Checkpoints produce per-thread binary files plus a manifest:

| File | Content |
|------|---------|
| `.sstcpt` | Registry manifest with metadata |
| `thread_N.bin` | Binary data for thread N |

Sources: [src/sst/core/checkpointAction.h](), [src/sst/core/simulation_impl.h]()

---

## Aggregate Type Serialization

C++17/20 aggregates (structs with all-public members, no constructors) can be serialized automatically if all members are trivially serializable:

```cpp
// Automatically trivially serializable
struct Point {
    double x, y, z;
};
Point p{1.0, 2.0, 3.0};
SST_SER(p);  // Uses fast memcpy path

// Not trivially serializable (has serialize_order)
struct Node {
    int value;
    Node* next;
    
    void serialize_order(serializer& ser) {
        SST_SER(value);
        SST_SER(next);
    }
};
```

The system uses structured binding introspection at compile-time to determine if all aggregate members are trivially serializable:

```cpp
// Compile-time field counting and checking
template <class C>
constexpr size_t nfields = pvt_nfields::nfields<C>;

template <class C>
constexpr bool is_trivially_serializable_v = 
    /* all fields trivially serializable */;
```

Sources: [src/sst/core/serialization/impl/serialize_utility.h:99-154](), [src/sst/core/serialization/impl/serialize_aggregate.h]()

---

## Handler Serialization

SST handlers (callbacks) are serializable to support checkpoint/restart of registered callbacks:

```cpp
class MyComponent : public Component {
    void handleEvent(Event* ev) { /* ... */ }
    
    void setup() override {
        // Create handler - automatically serializable
        auto handler = new Event::Handler<MyComponent>(this, &MyComponent::handleEvent);
        link->setDefaultTimeBase(handler);
        
        // Handler serialization preserves:
        // - Object pointer (tracked with pointer tracking)
        // - Member function pointer (ABI-specific handling)
        // - Metadata/bound arguments
    }
};
```

Handlers with metadata are also supported:

```cpp
void handleWithMetadata(Event* ev, float metadata) { /* ... */ }

auto handler = new Event::Handler<MyComponent, float>(
    this, &MyComponent::handleWithMetadata, 3.14f);
// Metadata (3.14f) is serialized along with handler
```

Sources: [src/sst/core/testElements/coreTest_Serialization.cc:602-698](), [src/sst/core/ssthandler.h]()

---

## Type Trait System

The serialization framework relies on compile-time type inspection to dispatch to appropriate handlers:

### Key Type Traits

| Trait | Purpose | Implementation |
|-------|---------|----------------|
| `is_trivially_serializable_v<T>` | Can use memcpy? | [serialize_utility.h:188-248]() |
| `has_serialize_order_v<T>` | Has serialize_order() method? | [serialize_utility.h:78-97]() |
| `is_insertable_v<T>` | Is STL container with insert()? | [serialize_insertable.h:118-132]() |
| `is_adapter_v<T>` | Is stack/queue/priority_queue? | [serialize_adapter.h:28-30]() |
| `is_unbounded_array_v<T>` | Is T[]? | [serialize_utility.h:58-74]() |
| `nfields<T>` | Number of aggregate fields | [serialize_utility.h:102-154]() |

### Type Selection Example

```cpp
// For int: is_trivially_serializable_v = true
// Uses: serialize_impl<T, enable_if_t<is_trivially_serializable_v<T>>>

// For std::vector<int>: is_insertable_v = true  
// Uses: serialize_impl<T, enable_if_t<is_insertable_v<T>>>

// For MyClass with serialize_order(): none of above
// Uses: Default serialize_impl<T> which calls serialize_order()
```

Sources: [src/sst/core/serialization/impl/serialize_utility.h:29-248](), [src/sst/core/serialization/serialize.h:130-170]()

---

## ObjectMap Integration

When the `serializer` operates in MAP mode, it generates an `ObjectMap` hierarchy representing the object structure. This enables runtime introspection and debugging:

```cpp
// Create ObjectMap from any object
MyComponent comp;
ObjectMap* map = SST::Core::Serialization::ObjectMapSerialization(comp);

// Navigate hierarchy
ObjectMap* member = map->findVariable("counter");
std::string value = member->getValue();  // "42"

// Update values
member->setValue("100");  // Writes through to comp.counter
```

The MAP mode respects serialization options:
- `SerOption::no_map`: Variable excluded from ObjectMap
- `SerOption::map_read_only`: Variable appears but marked read-only

For complete details on the ObjectMap system, see [Object Introspection (ObjectMap)](#6.2).

Sources: [src/sst/core/serialization/serialize.h:363-371](), [src/sst/core/serialization/serialize.h:432-445](), [src/sst/core/serialization/objectMap.h]()

---

## Best Practices

### Performance Optimization

1. **Disable pointer tracking for events**: Event communication doesn't need tracking
```cpp
// Fast event serialization (default)
Event* ev = new MyEvent();
auto buffer = SST::Comms::serialize(ev);  // No pointer tracking
```

2. **Use trivially serializable types**: Avoid custom serialize_order() when possible
```cpp
// Preferred: trivially serializable
struct Vector3 { double x, y, z; };

// Avoid if possible: requires serialize_order()
struct Vector3 { 
    double x, y, z;
    void serialize_order(serializer& ser) {
        SST_SER(x); SST_SER(y); SST_SER(z);
    }
};
```

3. **Reserve vector capacity**: Pre-allocate during UNPACK
```cpp
// Framework automatically reserves vector capacity
std::vector<int> data(1000);
SST_SER(data);  // UNPACK will reserve(1000) before inserting
```

### Debugging

1. **Enable verbose output**: Set verbose level >= 2 to see warnings about non-mapped types
2. **Use MAP mode**: Generate ObjectMap for runtime inspection
3. **Test serialization roundtrips**: Serialize and deserialize to verify correctness

### Common Patterns

```cpp
// Serialize with pointer tracking
ser.enable_pointer_tracking();
SST_SER(shared_data, SerOption::as_ptr);

// Exclude from ObjectMap (internal implementation detail)
SST_SER(temp_variable, SerOption::no_map);

// Mark constant in ObjectMap
SST_SER(configuration, SerOption::map_read_only);

// Propagate as_ptr to container elements
SST_SER(pointers_container, SerOption::as_ptr_elem);
```

Sources: [src/sst/core/serialization/serialize.h:48-84](), [src/sst/core/testElements/coreTest_Serialization.cc:53-76]()

---

## Testing Framework

The test suite validates serialization correctness across all supported types:

| Test Category | File Reference |
|---------------|----------------|
| POD types | [testsuite_default_Serialization.py:33-35]() |
| Pointers to POD | [testsuite_default_Serialization.py:36-38]() |
| Arrays | [testsuite_default_Serialization.py:39-41]() |
| Containers | [testsuite_default_Serialization.py:42-49]() |
| Pointer tracking | [testsuite_default_Serialization.py:54-56]() |
| Smart pointers | [testsuite_default_Serialization.py:69-77]() |
| Handlers | [testsuite_default_Serialization.py:57-59]() |

Test pattern for serialization roundtrip:

```cpp
template <typename T>
void serializeDeserialize(T&& input, T&& output, bool with_tracking = false) {
    serializer ser;
    if (with_tracking) {
        ser.enable_pointer_tracking();
    }
    
    ser.start_sizing();
    SST_SER(input);
    size_t size = ser.size();
    
    auto buffer = std::make_unique<char[]>(size);
    
    ser.start_packing(buffer.get(), size);
    SST_SER(input);
    
    ser.start_unpacking(buffer.get(), size);
    SST_SER(output);
    
    ser.finalize();
    
    // Verify input == output
}
```

Sources: [src/sst/core/testElements/coreTest_Serialization.cc:51-105](), [tests/testsuite_default_Serialization.py:20-106]()

---

## Implementation Files

The serialization system is organized across multiple header files:

| File | Purpose |
|------|---------|
| [serialization/serialize.h]() | Main API, SST_SER macros, serialize_impl base |
| [serialization/serializer.h]() | serializer class with 4 modes |
| [serialization/impl/serialize_trivial.h]() | Primitive and trivially copyable types |
| [serialization/impl/serialize_array.h]() | Fixed and dynamic arrays |
| [serialization/impl/serialize_insertable.h]() | STL containers (vector, map, set, etc.) |
| [serialization/impl/serialize_tuple.h]() | std::tuple and std::pair |
| [serialization/impl/serialize_unique_ptr.h]() | std::unique_ptr with custom deleters |
| [serialization/impl/serialize_shared_ptr.h]() | std::shared_ptr and std::weak_ptr |
| [serialization/impl/serialize_optional.h]() | std::optional |
| [serialization/impl/serialize_variant.h]() | std::variant |
| [serialization/impl/serialize_adapter.h]() | std::stack, std::queue, std::priority_queue |
| [serialization/impl/serialize_utility.h]() | Type traits and compile-time helpers |
| [serialization/objectMap.h]() | Runtime introspection (see page [6.2](#6.2)) |

Sources: [src/sst/core/Makefile.am:93-122]()

---

# Page: Object Introspection (ObjectMap)

# Object Introspection (ObjectMap)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sst/core/serialization/impl/get_array_size.h](src/sst/core/serialization/impl/get_array_size.h)
- [src/sst/core/serialization/impl/mapper.h](src/sst/core/serialization/impl/mapper.h)
- [src/sst/core/serialization/impl/serialize_optional.h](src/sst/core/serialization/impl/serialize_optional.h)
- [src/sst/core/serialization/impl/serialize_string.h](src/sst/core/serialization/impl/serialize_string.h)
- [src/sst/core/serialization/impl/serialize_variant.h](src/sst/core/serialization/impl/serialize_variant.h)
- [src/sst/core/serialization/objectMap.cc](src/sst/core/serialization/objectMap.cc)
- [src/sst/core/serialization/objectMap.h](src/sst/core/serialization/objectMap.h)
- [src/sst/core/serialization/objectMapDeferred.h](src/sst/core/serialization/objectMapDeferred.h)
- [src/sst/core/timeLord.cc](src/sst/core/timeLord.cc)
- [src/sst/core/unitAlgebra.cc](src/sst/core/unitAlgebra.cc)
- [src/sst/core/unitAlgebra.h](src/sst/core/unitAlgebra.h)
- [tests/refFiles/test_UnitAlgebra.out](tests/refFiles/test_UnitAlgebra.out)
- [tests/test_UnitAlgebra.py](tests/test_UnitAlgebra.py)

</details>



The ObjectMap system provides runtime introspection capabilities for C++ objects in SST-Core, enabling navigation of object hierarchies, reading and writing variable values through string-based interfaces, type information queries, and debugging features such as watchpoints and trace buffers. This system is primarily used through the serialization framework's MAP mode to create navigable representations of simulation state for debugging and analysis.

For information about the underlying serialization system, see [Serialization and Checkpointing](#6.1). For tools that use ObjectMap for element discovery, see [SST Info Tool](#6.3).

## Overview

The ObjectMap system constructs a hierarchical, type-aware representation of C++ objects that can be navigated at runtime. When the serializer operates in MAP mode, it builds an ObjectMap tree representing the structure of serialized objects. This tree can then be traversed, queried, and modified through a uniform interface that abstracts away C++ type information.

**Key Capabilities:**
- Navigate object hierarchies using named paths
- Read and write variable values as strings
- Query type information for any mapped object
- Detect circular references in object graphs
- Support for both fundamental and composite types
- Integration with standard library containers
- Watchpoint and trace buffer functionality for debugging

Sources: [src/sst/core/serialization/objectMap.h:1-600]()

## Core Architecture

### ObjectMap Base Class

The `ObjectMap` class is the abstract base for all object representations. It provides the common interface for navigation, value access, and metadata management.

```mermaid
classDiagram
    class ObjectMap {
        -ObjectMapMetaData* mdata_
        -bool read_only_
        -size_t refCount_
        +getName() string
        +getFullName() string
        +getType()* string
        +getAddr()* void*
        +getVariables() ObjectMultimap
        +selectVariable(name) ObjectMap*
        +selectParent() ObjectMap*
        +get() string
        +set(value) void
        +isFundamental() bool
        +isContainer() bool
        +incRefCount() void
        +decRefCount() void
    }
    
    class ObjectMapMetaData {
        +ObjectMap* parent
        +string name
    }
    
    class ObjectMapWithChildren {
        -ObjectMultimap variables_
        +addVariable(name, obj) void
        +removeVariable(name) void
        +getVariables() ObjectMultimap
    }
    
    class ObjectMapFundamental~T~ {
        -T* addr_
        +get() string
        +set_impl(value) void
        +isFundamental() bool
    }
    
    class ObjectMapClass {
        -string type_
        -void* addr_
        +getType() string
        +getAddr() void*
    }
    
    class ObjectMapHierarchyOnly {
        +getType() string
        +getAddr() void*
    }
    
    class ObjectMapContainer~T~ {
        -T* addr_
        +isContainer() bool
    }
    
    ObjectMap <|-- ObjectMapWithChildren
    ObjectMap <|-- ObjectMapFundamental
    ObjectMapWithChildren <|-- ObjectMapClass
    ObjectMapWithChildren <|-- ObjectMapHierarchyOnly
    ObjectMapWithChildren <|-- ObjectMapContainer
    ObjectMap --> ObjectMapMetaData : uses
```

Sources: [src/sst/core/serialization/objectMap.h:185-600](), [src/sst/core/serialization/objectMap.h:617-791]()

### Hierarchy Navigation

ObjectMap maintains a parent-child hierarchy using metadata objects. Each ObjectMap can have a `ObjectMapMetaData` that tracks its position in the current navigation path. This design allows the same object to be accessed through different paths while detecting loops.

```mermaid
graph TB
    Root["ObjectMap (Root)"]
    CompA["ObjectMapClass<br/>'component_a'"]
    VarX["ObjectMapFundamental<br/>'var_x'"]
    VarY["ObjectMapFundamental<br/>'var_y'"]
    CompB["ObjectMapClass<br/>'component_b'"]
    
    Root -->|child| CompA
    Root -->|child| CompB
    CompA -->|child| VarX
    CompA -->|child| VarY
    CompB -.->|reference| CompA
    
    MetaA["ObjectMapMetaData<br/>parent=Root<br/>name='component_a'"]
    MetaX["ObjectMapMetaData<br/>parent=CompA<br/>name='var_x'"]
    
    CompA -.->|mdata_| MetaA
    VarX -.->|mdata_| MetaX
    
    Note1["Navigation:<br/>1. selectVariable('component_a')<br/>2. selectVariable('var_x')<br/>3. selectParent() returns component_a<br/>4. selectParent() returns Root"]
```

Sources: [src/sst/core/serialization/objectMap.h:79-102](), [src/sst/core/serialization/objectMap.cc:37-114]()

### Reference Counting

ObjectMap uses reference counting for memory management. Objects should never be deleted directly; instead, call `decRefCount()` when done. When the reference count reaches zero, the object deletes itself.

| Method | Purpose |
|--------|---------|
| `incRefCount()` | Increment reference counter when keeping a pointer |
| `decRefCount()` | Decrement counter; deletes object if count reaches 0 |
| `getRefCount()` | Query current reference count |

Sources: [src/sst/core/serialization/objectMap.h:329-348]()

## ObjectMap Type Hierarchy

### Fundamental Types

`ObjectMapFundamental<T>` represents C++ fundamental types and types that can be treated as fundamentals (serializable as a single value). The template parameter `T` is the actual C++ type.

```mermaid
graph LR
    subgraph "Fundamental ObjectMaps"
        IntMap["ObjectMapFundamental<int>"]
        DoubleMap["ObjectMapFundamental<double>"]
        BoolMap["ObjectMapFundamental<bool>"]
        StringMap["ObjectMapString"]
        UAMap["ObjectMapFundamental<UnitAlgebra>"]
        TCMap["ObjectMapFundamental<TimeConverter*>"]
    end
    
    Base["ObjectMap"]
    
    Base --> IntMap
    Base --> DoubleMap
    Base --> BoolMap
    Base --> StringMap
    Base --> UAMap
    Base --> TCMap
    
    IntMap -->|get/set| IntValue["String representation<br/>of integer value"]
    StringMap -->|get/set| StringValue["String value<br/>direct access"]
    UAMap -->|get/set| UAValue["UnitAlgebra<br/>best SI format"]
```

**Key Implementations:**

- **Numeric types**: Built-in serialization converts to/from strings using `SST::Core::to_string()` and `SST::Core::from_string()`
- **`std::string`**: Direct string access via `ObjectMapString` [src/sst/core/serialization/impl/serialize_string.h:28-66]()
- **`UnitAlgebra`**: Custom formatting using `toStringBestSI()` [src/sst/core/unitAlgebra.h:410-438]()
- **`TimeConverter*`**: Displays as period in best SI units [src/sst/core/timeLord.cc:188-227]()

Sources: [src/sst/core/serialization/objectMap.h:1175-1264](), [src/sst/core/serialization/impl/serialize_string.h:28-66](), [src/sst/core/unitAlgebra.h:410-438]()

### Composite Types

`ObjectMapWithChildren` serves as the base for objects with child variables. It maintains a `ObjectMultimap` (multimap with custom comparison) that stores child ObjectMaps.

```mermaid
classDiagram
    class ObjectMapWithChildren {
        -ObjectMultimap variables_
        +addVariable(name, obj)
        +removeVariable(name)
        +getVariables() ObjectMultimap
        +refresh()
    }
    
    class ObjectMapClass {
        -string type_
        -void* addr_
        +getType() string
        +getAddr() void*
    }
    
    class ObjectMapHierarchyOnly {
        +getType() ""
        +getAddr() nullptr
    }
    
    class ObjectMapContainer~T~ {
        -T* addr_
        +isContainer() bool
        +getType() string
    }
    
    ObjectMapWithChildren <|-- ObjectMapClass
    ObjectMapWithChildren <|-- ObjectMapHierarchyOnly
    ObjectMapWithChildren <|-- ObjectMapContainer
    
    note for ObjectMapClass "Represents actual C++ class instances<br/>with type name and memory address"
    note for ObjectMapHierarchyOnly "Logical grouping without backing object<br/>Used to organize views"
    note for ObjectMapContainer "STL containers (vector, map, etc.)<br/>with indexed/keyed children"
```

Sources: [src/sst/core/serialization/objectMap.h:617-685](), [src/sst/core/serialization/objectMap.h:730-791]()

### Container Types

The `ObjectMapContainer<T>` template represents STL containers. Child elements are added with integer or string keys depending on the container type.

**Container Key Types:**

| Container Type | Key Format | Example |
|----------------|------------|---------|
| `std::vector<T>` | Integer index | "0", "1", "2", ... |
| `std::map<K,V>` | String representation of key | "key1", "key2", ... |
| `std::array<T,N>` | Integer index | "0", "1", ..., "N-1" |
| `std::optional<T>` | "has_value", "value" | Boolean flag + optional value |
| `std::variant<T...>` | "index", "value" | Active type index + value |

The key comparison uses `ObjectMultimapCmp` which intelligently compares numeric keys numerically and string keys lexicographically [src/sst/core/serialization/objectMap.h:44-63]().

Sources: [src/sst/core/serialization/objectMap.h:1410-1492](), [src/sst/core/serialization/objectMap.h:44-63]()

### Deferred Construction

`ObjectMapDeferred<T>` delays building the internal ObjectMap structure until the object is actively selected. This optimization reduces memory usage for large object graphs.

```mermaid
sequenceDiagram
    participant User
    participant Deferred as ObjectMapDeferred
    participant Serializer
    participant RealMap as ObjectMapClass
    
    Note over Deferred: Initial state: obj_ = nullptr
    
    User->>Deferred: selectVariable() activates
    Deferred->>Deferred: activate_callback()
    Deferred->>Serializer: start_mapping(this)
    Serializer->>Serializer: Serialize object in MAP mode
    Serializer->>Deferred: addVariable("!proxy!", real_map)
    Deferred->>Deferred: obj_ = real_map
    Deferred-->>User: Return to user navigation
    
    Note over User,RealMap: User navigates real ObjectMap structure
    
    User->>Deferred: selectParent() deactivates
    Deferred->>Deferred: deactivate_callback()
    Deferred->>RealMap: decRefCount()
    Note over Deferred: obj_ = nullptr again
```

Sources: [src/sst/core/serialization/objectMapDeferred.h:1-128]()

## Navigation and Access Operations

### Path-Based Navigation

The `selectVariable()` and `selectParent()` methods enable hierarchical navigation. Navigation maintains metadata about the current path, enabling full path queries and parent traversal.

```mermaid
graph TD
    Start["Current: Root ObjectMap"]
    Select1["selectVariable('sim_state')"]
    Node1["Current: sim_state ObjectMap"]
    Select2["selectVariable('current_cycle')"]
    Node2["Current: current_cycle ObjectMap"]
    GetVal["get() returns '12345'"]
    Parent1["selectParent()"]
    Node3["Current: sim_state ObjectMap"]
    Parent2["selectParent()"]
    End["Current: Root ObjectMap"]
    
    Start --> Select1
    Select1 --> Node1
    Node1 --> Select2
    Select2 --> Node2
    Node2 --> GetVal
    GetVal --> Parent1
    Parent1 --> Node3
    Node3 --> Parent2
    Parent2 --> End
    
    Note1["Full path:<br/>'sim_state/current_cycle'"]
    Node2 -.-> Note1
```

**Important Behavior:**
- If `selectVariable()` doesn't find the name, it returns `this` (not `nullptr`)
- Selecting an already-selected object creates a loop; metadata is adjusted to the shallower path
- Loop detection uses the `mdata_` pointer; non-null means object is already in the path

Sources: [src/sst/core/serialization/objectMap.cc:49-114](), [src/sst/core/serialization/objectMap.h:377-389]()

### Value Access

For fundamental types, `get()` returns the string representation and `set()` writes from string.

```mermaid
graph LR
    subgraph "Read Path"
        ObjMap1["ObjectMapFundamental<T>"]
        AddrR["T* addr_"]
        ValueR["*addr_ (C++ value)"]
        StringR["to_string(*addr_)"]
        GetR["get() returns string"]
        
        ObjMap1 --> AddrR
        AddrR --> ValueR
        ValueR --> StringR
        StringR --> GetR
    end
    
    subgraph "Write Path"
        SetW["set(string value)"]
        CheckRO["Check read_only_"]
        SetImpl["set_impl(value)"]
        FromStr["from_string<T>(value)"]
        AddrW["T* addr_"]
        ValueW["*addr_ = result"]
        
        SetW --> CheckRO
        CheckRO -->|!read_only_| SetImpl
        SetImpl --> FromStr
        FromStr --> AddrW
        AddrW --> ValueW
    end
```

For composite types, `get(const string& var)` and `set(const string& var, const string& value)` provide child access without explicit navigation.

Sources: [src/sst/core/serialization/objectMap.h:413-471](), [src/sst/core/serialization/objectMap.cc:117-148]()

### Listing Object Structure

The `list()` and `listVariable()` methods generate hierarchical text representations:

```cpp
// Example output from list(recurse=1):
// component_a (SimulationObject)
//  clock (TimeConverter*) = 1 GHz
//  state (int) = 5
//  config (ComponentConfig)
//  stats (std::vector<Statistic*>)
```

**Recursion Depth:**
- `recurse=0`: Only the current level
- `recurse=1`: Current level + immediate children
- `recurse=N`: N levels deep

Sources: [src/sst/core/serialization/objectMap.h:514-541](), [src/sst/core/serialization/objectMap.cc:167-225]()

## Type System

### Type Representation

Each ObjectMap provides type information via `getType()`, which returns the demangled C++ type name using `abi::__cxa_demangle()`.

| ObjectMap Type | getType() Returns |
|----------------|-------------------|
| `ObjectMapFundamental<int>` | "int" |
| `ObjectMapFundamental<double>` | "double" |
| `ObjectMapString` | "std::string" (hardcoded for readability) |
| `ObjectMapClass` | Demangled class name from `typeid(T).name()` |
| `ObjectMapContainer<std::vector<int>>` | "std::vector<int, ...>" (full template) |
| `ObjectMapHierarchyOnly` | "" (empty string) |

The `getAddr()` method returns the memory address of the underlying C++ object (or `nullptr` for logical hierarchy nodes).

Sources: [src/sst/core/serialization/objectMap.h:290-303](), [src/sst/core/serialization/objectMap.cc:152-165]()

### STL Type Specializations

The serialization system provides ObjectMap implementations for common STL types:

```mermaid
graph TB
    subgraph "String Types"
        String["ObjectMapString<br/>std::string"]
    end
    
    subgraph "Optional/Variant"
        Optional["ObjectMapContainer<br/>std::optional<T>"]
        OptChildren["- has_value (bool)<br/>- value (T, if present)"]
        Variant["ObjectMapContainer<br/>std::variant<T...>"]
        VarChildren["- index (size_t)<br/>- value (active type)"]
        
        Optional --> OptChildren
        Variant --> VarChildren
    end
    
    subgraph "Containers"
        Vector["ObjectMapContainer<br/>std::vector<T>"]
        Map["ObjectMapContainer<br/>std::map<K,V>"]
        Array["ObjectMapContainer<br/>std::array<T,N>"]
        Pair["ObjectMapClass<br/>std::pair<T1,T2>"]
        
        VecChildren["- 0 (T)<br/>- 1 (T)<br/>- ..."]
        MapChildren["- key1 (V)<br/>- key2 (V)<br/>- ..."]
        PairChildren["- first (T1)<br/>- second (T2)"]
        
        Vector --> VecChildren
        Map --> MapChildren
        Pair --> PairChildren
    end
```

Sources: [src/sst/core/serialization/impl/serialize_string.h:28-66](), [src/sst/core/serialization/impl/serialize_optional.h:28-100](), [src/sst/core/serialization/impl/serialize_variant.h:28-158]()

## Integration with Serialization

### MAP Mode Operation

The serializer's MAP mode constructs ObjectMap trees. When `serialize_impl<T>::operator()` is invoked with `mode == MAP`, it creates appropriate ObjectMap objects and registers them with the `ser_mapper`.

```mermaid
sequenceDiagram
    participant User
    participant Serializer as serializer
    participant Mapper as ser_mapper
    participant SerImpl as serialize_impl<T>
    participant ObjMap as ObjectMap
    
    User->>Serializer: start_mapping(root)
    Serializer->>Mapper: Construct with root ObjectMap
    
    User->>Serializer: SST_SER(object)
    Serializer->>SerImpl: operator()(object, ser, options)
    
    alt Fundamental Type
        SerImpl->>ObjMap: new ObjectMapFundamental<T>(&object)
        SerImpl->>Mapper: map_object(name, obj_map)
    else Class Type
        SerImpl->>ObjMap: new ObjectMapClass(addr, type)
        SerImpl->>Mapper: map_hierarchy_start(name, obj_map)
        loop For each member
            SerImpl->>SerImpl: Recursive SST_SER calls
        end
        SerImpl->>Mapper: map_hierarchy_end()
    end
    
    Mapper->>ObjMap: addVariable(name, child_map)
```

Sources: [src/sst/core/serialization/impl/mapper.h:1-73](), [src/sst/core/serialization/serializer.h:300-350]()

### Creating ObjectMaps

ObjectMap creation typically happens through serialization specializations. For custom types, implement `serialize_impl<T>` with MAP mode support:

```cpp
// Example pattern for custom types
template <>
class serialize_impl<MyClass>
{
    void operator()(MyClass& obj, serializer& ser, ser_opt_t options)
    {
        switch (ser.mode()) {
        case serializer::MAP:
        {
            ObjectMap* obj_map = new ObjectMapClass(&obj, typeid(MyClass).name());
            if (SerOption::is_set(options, SerOption::map_read_only))
                obj_map->setReadOnly();
            ser.mapper().map_hierarchy_start(ser.getMapName(), obj_map);
            
            // Map member variables
            SST_SER_NAMED(obj.member1_, "member1");
            SST_SER_NAMED(obj.member2_, "member2");
            
            ser.mapper().map_hierarchy_end();
            break;
        }
        // ... SIZER, PACK, UNPACK modes ...
        }
    }
};
```

Sources: [src/sst/core/unitAlgebra.h:441-462](), [src/sst/core/timeLord.cc:270-288]()

### Pointer Tracking

The `ser_mapper` maintains a pointer map to handle shared objects and avoid duplicate ObjectMap creation:

```mermaid
graph LR
    Serializer["serializer"]
    Mapper["ser_mapper"]
    PtrMap["pointer_map_<br/>uintptr_t → ObjectMap*"]
    
    Serializer --> Mapper
    Mapper --> PtrMap
    
    Check1["Object A<br/>serialize in MAP mode"]
    Check2["Object B references A<br/>serialize in MAP mode"]
    
    Check1 -->|"1. report_object_map(A_addr, A_objmap)"| PtrMap
    Check2 -->|"2. check_pointer_map(A_addr)"| PtrMap
    PtrMap -->|"Found: use existing A_objmap"| Result["map_existing_object()"]
```

Sources: [src/sst/core/serialization/impl/mapper.h:29-68]()

## Advanced Features

### Comparison and Watchpoints

`ObjectMapComparison` provides watchpoint functionality for debugging. It can compare variable values against constants or other variables, and detect changes.

```mermaid
classDiagram
    class ObjectMapComparison {
        <<abstract>>
        +enum Op
        +compare()* bool
        +getCurrentValue()* string
        +print(stream)* void
        +getVar()* void*
    }
    
    class ObjectMapComparison_impl~T~ {
        -T* var_
        -Op op_
        -T comp_value_
        +compare() bool
        +getCurrentValue() string
    }
    
    class ObjectMapComparison_var~T1,T2~ {
        -T1* var1_
        -Op op_
        -T2* var2_
        +compare() bool
        +getCurrentValue() string
    }
    
    ObjectMapComparison <|-- ObjectMapComparison_impl
    ObjectMapComparison <|-- ObjectMapComparison_var
    
    note for ObjectMapComparison "Operations:<br/>LT, LTE, GT, GTE<br/>EQ, NEQ, CHANGED"
```

**Supported Operations:**

| Operation | Symbol | Description |
|-----------|--------|-------------|
| `LT` | `<` | Less than |
| `LTE` | `<=` | Less than or equal |
| `GT` | `>` | Greater than |
| `GTE` | `>=` | Greater than or equal |
| `EQ` | `==` | Equal to |
| `NEQ` | `!=` | Not equal to |
| `CHANGED` | special | Value changed since last check |

The comparison uses template metaprogramming to determine if types are comparable via `have_common_type_v` and `is_ordered_v` traits [src/sst/core/serialization/objectMap.h:793-856]().

Sources: [src/sst/core/serialization/objectMap.h:114-176](), [src/sst/core/serialization/objectMap.h:860-953]()

### Trace Buffers

`TraceBuffer` provides circular buffering of variable values with trigger-based capture. When a trigger condition is met, it captures pre-trigger and post-trigger samples.

```mermaid
stateDiagram-v2
    [*] --> CLEAR
    CLEAR --> TRIGGER : Trigger condition met
    TRIGGER --> POSTTRIGGER : Continue sampling
    POSTTRIGGER --> POSTTRIGGER : Sample (count < postDelay)
    POSTTRIGGER --> OVERRUN : Buffer full, overwriting trigger
    POSTTRIGGER --> [*] : postDelay reached, invoke action
    OVERRUN --> OVERRUN : Continue sampling
    
    note right of CLEAR
        Pre-trigger state
        Circular buffer wraps
    end note
    
    note right of TRIGGER
        Trigger recorded
        Begin post-trigger counting
    end note
    
    note right of POSTTRIGGER
        Capturing post-trigger samples
        Count towards postDelay_
    end note
```

**TraceBuffer Components:**

- **`ObjectBuffer_impl<T>`**: Stores samples of a single variable [src/sst/core/serialization/objectMap.h:977-1002]()
- **`TraceBuffer`**: Manages multiple ObjectBuffers with trigger logic [src/sst/core/serialization/objectMap.h:1004-1195]()
- **Circular buffering**: Pre-allocated `bufSize_` samples with wraparound
- **Trigger state machine**: CLEAR → TRIGGER → POSTTRIGGER → (optional) OVERRUN

Sources: [src/sst/core/serialization/objectMap.h:955-1195]()

### Read-Only Objects

ObjectMaps can be marked read-only to prevent modification. This is typically set via `SerOption::map_read_only` during MAP mode serialization.

```cpp
// Setting read-only during ObjectMap creation
ObjectMap* obj_map = new ObjectMapClass(&obj, typeid(T).name());
if (SerOption::is_set(options, SerOption::map_read_only))
    obj_map->setReadOnly();
```

When `set()` is called on a read-only ObjectMap, the operation is silently ignored [src/sst/core/serialization/objectMap.h:435-438]().

Sources: [src/sst/core/serialization/objectMap.h:241-261](), [src/sst/core/serialization/objectMap.h:435-438]()

## Practical Usage Patterns

### Refreshing ObjectMaps

The `refresh()` method allows ObjectMaps to reconstruct their children. This is useful when the underlying data structure changes:

```mermaid
sequenceDiagram
    participant User
    participant Parent as ObjectMapWithChildren
    participant Child1 as Child ObjectMap 1
    participant Child2 as Child ObjectMap 2
    
    User->>Parent: refresh()
    Parent->>Child1: refresh()
    Child1->>Child1: Reconstruct internal state
    Parent->>Child2: refresh()
    Child2->>Child2: Reconstruct internal state
    
    Note over Parent,Child2: Recursive refresh through hierarchy
```

Sources: [src/sst/core/serialization/objectMap.h:560-562](), [src/sst/core/serialization/objectMap.h:679-683]()

### Finding Variables

The `findVariable()` method searches for a child by name without changing navigation state:

```cpp
// Query without navigation
ObjectMap* var = root->findVariable("some_variable");
if (var != nullptr) {
    std::string value = var->get();
}
```

This is useful for existence checks and one-off queries without affecting the current navigation path.

Sources: [src/sst/core/serialization/objectMap.h:551-557]()

### Debugging Output

The streaming operator provides formatted output for ObjectMap trees:

```cpp
std::cout << *root_object_map << std::endl;

// Or use the function directly
dumpObjectMap(std::cout, *root_object_map, indent_level);
```

Output format shows hierarchy with indentation, names, values (for fundamentals), and types in parentheses.

Sources: [src/sst/core/serialization/objectMap.h:604-611](), [src/sst/core/serialization/objectMap.cc:227-240]()

## Summary

The ObjectMap system provides a powerful runtime introspection layer over SST-Core's serialization framework. Key takeaways:

1. **Unified Interface**: All C++ types are represented through a common ObjectMap base class
2. **Navigation**: Hierarchical traversal with parent tracking and loop detection
3. **String-Based Access**: Type-agnostic reading and writing through string conversion
4. **Memory Safety**: Reference counting prevents premature deletion
5. **Extensibility**: New types integrate by implementing serialize_impl with MAP mode
6. **Debugging Support**: Watchpoints, trace buffers, and formatted output aid development

The system's design balances flexibility (supporting arbitrary C++ types) with usability (string-based interface) while maintaining type information for introspection and debugging purposes.

Sources: [src/sst/core/serialization/objectMap.h:1-1888](), [src/sst/core/serialization/objectMap.cc:1-243]()

---

# Page: SST Info Tool

# SST Info Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sst/core/elemLoader.cc](src/sst/core/elemLoader.cc)
- [src/sst/core/elemLoader.h](src/sst/core/elemLoader.h)
- [src/sst/core/factory.cc](src/sst/core/factory.cc)
- [src/sst/core/factory.h](src/sst/core/factory.h)
- [src/sst/core/sstinfo.cc](src/sst/core/sstinfo.cc)
- [src/sst/core/sstinfo.h](src/sst/core/sstinfo.h)
- [src/sst/core/warnmacros.h](src/sst/core/warnmacros.h)

</details>



The SST Info Tool is a utility within the SST Core framework that provides discovery and detailed information about SST Elements. It allows users to explore available components, subcomponents, modules, partitioners, and their associated metadata such as parameters, ports, statistics, and more. This documentation covers how to use the tool, its output formats, and the underlying element discovery process.

## Purpose and Overview

The SST Info Tool serves as a vital resource for SST users by providing:

- Discovery of available element libraries and their components
- Detailed information about component parameters, ports, and statistics
- Searchable access to component metadata
- Output in both human-readable and XML formats
- An interactive mode for exploring element information

```mermaid
flowchart TD
    classDef primary fill:#ddd,stroke:#333
    classDef component fill:#ddd,stroke:#333
    
    SST["SST Core Framework"] --> ELI["Element Library Interface (ELI)"]
    SST --> SSTInfo["SST Info Tool"]
    ELI --> ElementLibs["Element Libraries"]
    SSTInfo --> SearchPaths["Library Search Paths"]
    SSTInfo --> OutputFormats["Output Formats"]
    SSTInfo --> InteractiveMode["Interactive Mode"]
    
    SearchPaths --> LibLoader["Element Loader"]
    LibLoader --> ElementLibs
    ElementLibs --> InfoExtract["Information Extraction"]
    InfoExtract --> OutputFormats
    
    OutputFormats --> HumanReadable["Human Readable Output"]
    OutputFormats --> XMLOutput["XML Output"]
    
    InteractiveMode --> ListCommand["List Command"]
    InteractiveMode --> FindCommand["Find Command"]
    
    class SST,ELI,SSTInfo,ElementLibs primary
    class SearchPaths,OutputFormats,InteractiveMode,LibLoader,InfoExtract component
```

Sources: [src/sst/core/sstinfo.cc:44-112](), [src/sst/core/sstinfo.h:35-155]()

## Command-Line Usage

### Basic Usage

```
sst-info [options] [<element[.component|subcomponent]>]
```

### Command-Line Options

| Option | Short | Description |
|--------|-------|-------------|
| `--help` | `-h` | Print help message |
| `--version` | `-V` | Print SST release version |
| `--debug` | `-d` | Enable debugging messages |
| `--nodisplay` | `-n` | Do not display output (default: off) |
| `--xml` | `-x` | Generate XML data (default: off) |
| `--outputxml=FILE` | `-o` | Filepath to XML file (default: SSTInfo.xml) |
| `--libs=LIBS` | `-l` | Element libraries to process (all, <element>) |
| `--quiet` | `-q` | Quiet/print summary only |
| `--interactive` | `-i` | Enable interactive command line mode (EXPERIMENTAL) |

Sources: [src/sst/core/sstinfo.cc:734-771](), [src/sst/core/sstinfo.h:41-155]()

### Examples

1. Display information about all available elements:
```
sst-info
```

2. Display information about a specific element library:
```
sst-info -l memHierarchy
```

3. Display information about a specific component in a library:
```
sst-info memHierarchy.Cache
```

4. Generate XML output:
```
sst-info -x -o element_info.xml
```

5. Run in interactive mode:
```
sst-info -i
```

Sources: [src/sst/core/sstinfo.cc:136-181]()

## Element Discovery Process

The SST Info Tool discovers and loads element libraries dynamically through a series of steps as illustrated below:

```mermaid
flowchart TD
    Start["Start SST-Info"] --> ParseCmdLine["Parse Command Line Options"]
    ParseCmdLine --> GetSearchPath["Determine Search Paths"]
    GetSearchPath --> ScanDirs["Scan Directories for Libraries"]
    ScanDirs --> FilterLibs["Filter Libraries Based on Options"]
    FilterLibs --> LoadLibs["Load Selected Libraries"]
    LoadLibs --> ExtractInfo["Extract Element Information through ELI"]
    ExtractInfo --> CheckInteractive{"Interactive Mode?"}
    
    CheckInteractive -->|"Yes"| StartInteractive["Start Interactive Session"]
    CheckInteractive -->|"No"| CheckOutput{"Check Output Options"}
    
    CheckOutput -->|"Human Readable"| OutputHuman["Generate Human-Readable Output"]
    CheckOutput -->|"XML"| OutputXML["Generate XML Output"]
    
    class Start,ParseCmdLine,GetSearchPath,ScanDirs,FilterLibs,LoadLibs,ExtractInfo primary
```

Sources: [src/sst/core/sstinfo.cc:575-643](), [src/sst/core/elemLoader.cc:144-287]()

### Library Search and Loading

1. The tool first determines the search paths for element libraries by:
   - Using paths specified via command-line options
   - Using environment variables like `SST_ELEMENT_PATH`
   - Including system-wide installation paths

2. It then scans these directories for potential element libraries:
   - Files with a `lib` prefix and `.so` extension (or `.dylib` on macOS)
   - The built-in `sst` library is always included

3. Libraries are loaded using dynamic loading facilities:
   - The tool attempts to load each library with `dlopen()`
   - Libraries are loaded with either `RTLD_LAZY` or `RTLD_NOW` based on environment settings
   - Appropriate error handling occurs if libraries cannot be loaded

4. Once loaded, the Element Library Interface (ELI) information is extracted:
   - Components, SubComponents, Modules, Partitioners, and more
   - Their parameters, ports, statistics, and other metadata

Sources: [src/sst/core/elemLoader.cc:123-328](), [src/sst/core/sstinfo.cc:575-606]()

### Integration with ELI

The Element Library Interface is a framework that allows element developers to register their components and metadata with SST Core. The SST Info Tool leverages this interface to discover and extract information about elements.

```mermaid
classDiagram
    class SSTInfoConfig {
        +parseCmdLine()
        +getElementsToProcessArray()
        +getOptionBits()
        +getXMLFilePath()
        +doVerbose()
    }
    
    class ElemLoader {
        +loadLibrary()
        +getPotentialElements()
    }
    
    class SSTLibraryInfo {
        +getLibraryName()
        +outputHumanReadable()
        +outputXML()
        +setAllLibraryInfo()
        +outputText()
        +filterSearch()
    }
    
    class ELI_InfoDatabase {
        +getLibrary()
        +getMap()
    }
    
    class OverallOutputter {
        +outputHumanReadable()
        +outputXML()
    }
    
    SSTInfoConfig --> ElemLoader: uses
    ElemLoader --> ELI_InfoDatabase: queries
    SSTLibraryInfo --> ELI_InfoDatabase: extracts from
    OverallOutputter --> SSTLibraryInfo: formats
```

Sources: [src/sst/core/sstinfo.cc:997-1070](), [src/sst/core/sstinfo.h:156-266]()

## Output Formats

The SST Info Tool can output element information in two formats: human-readable text and XML.

### Human-Readable Output

The human-readable output is designed for direct consumption by users and follows this general structure:

```
ELEMENT LIBRARY: [Library Name]
   Components ([count] total)
      Component [index]: [Component Name]
         Description: [Description]
         ELI version: [Version]
         Compiled on: [Compilation Date]
         Category: [Category]
         Parameters ([count] total)
            [Parameter Name] ([Type]) : [Description]
            ...
         Ports ([count] total)
            [Port Name] : [Description]
            ...
         SubComponent Slots ([count] total)
            [Slot Name] : [Interface] : [Description]
            ...
         Statistics ([count] total)
            [Statistic Name] : [Description]
            ...
   SubComponents ([count] total)
      ...
   Modules ([count] total)
      ...
   Partitioners ([count] total)
      ...
```

Sources: [src/sst/core/sstinfo.cc:660-676](), [src/sst/core/sstinfo.cc:1037-1070]()

### XML Output

The XML output provides the same information in a structured format for programmatic processing:

```xml
<SSTInfoXML>
    <FileInfo SSTInfoVersion="..." FileFormat="..." TimeStamp="..." FilesProcessed="..." SearchPath="..."/>
    <Element Index="0" Name="[Library Name]">
        <Component Index="0" Name="[Component Name]">
            <Description>[Description]</Description>
            <Version>[Version]</Version>
            <CompileDate>[Date]</CompileDate>
            <Category>[Category]</Category>
            <Parameters>
                <Parameter Name="[Name]" Type="[Type]" Default="[Default]">[Description]</Parameter>
                ...
            </Parameters>
            <Ports>
                <Port Name="[Name]">[Description]</Port>
                ...
            </Ports>
            ...
        </Component>
        ...
    </Element>
    ...
</SSTInfoXML>
```

Sources: [src/sst/core/sstinfo.cc:678-732]()

## Interactive Mode

The SST Info Tool includes an experimental interactive mode that allows users to explore element information through a command-line interface. This mode is activated with the `-i` flag.

```mermaid
flowchart TD
    Start["Start Interactive Mode"] --> CommandLoop["Command Input Loop"]
    CommandLoop --> ParseCommand["Parse Command"]
    ParseCommand --> Command{"Command Type"}
    
    Command -->|"help"| ShowHelp["Display Help Information"]
    Command -->|"list"| ListCommand["List Libraries/Components"]
    Command -->|"find"| FindCommand["Search Component Fields"]
    Command -->|"quit"| ExitMode["Exit Interactive Mode"]
    
    ListCommand --> ProcessList["Process Library Filter"]
    ProcessList --> DisplayLibs["Display Filtered Libraries"]
    
    FindCommand --> ValidateSearch["Validate Search Field"]
    ValidateSearch --> SearchTerm["Process Search Term"]
    SearchTerm --> PerformSearch["Perform Search in Libraries"]
    PerformSearch --> HighlightResults["Highlight Search Results"]
    HighlightResults --> DisplayResults["Display Search Results"]
    
    ShowHelp --> CommandLoop
    DisplayLibs --> CommandLoop
    DisplayResults --> CommandLoop
    ExitMode --> End["End Interactive Mode"]
```

Sources: [src/sst/core/sstinfo.cc:183-573]()

### Interactive Commands

| Command | Description | Examples |
|---------|-------------|----------|
| `help` | Display help information | `help` |
| `list` | List libraries and components | `list all`<br>`list libraries`<br>`list coreTestElement`<br>`list ariel.CacheTracer` |
| `find` | Search component fields | `find description cache`<br>`find parameters latency`<br>`find statistics hits` |
| `quit` | Exit the interactive mode | `quit` |

Sources: [src/sst/core/sstinfo.cc:207-238]()

### Searchable Fields

The `find` command can search within these component fields:

| Field | Description |
|-------|-------------|
| `description` | Component description |
| `version` | ELI version |
| `compiledate` | Compilation date |
| `category` | Component category |
| `interface` | Component interface |
| `parameters` | Component parameters |
| `ports` | Component ports |
| `subcomponents` | SubComponent slots |
| `statistics` | Component statistics |
| `profile` | Profile points |
| `attributes` | Component attributes |

Sources: [src/sst/core/sstinfo.cc:115-121](), [src/sst/core/sstinfo.cc:390-420]()

## Technical Implementation

The SST Info Tool implementation consists of several key classes:

1. **SSTInfoConfig**: Handles command-line parsing and configuration
2. **ElemLoader**: Manages element library discovery and loading
3. **SSTLibraryInfo**: Stores and formats element information
4. **OverallOutputter**: Directs output generation in different formats

The tool interacts closely with the Element Library Interface (ELI) system to extract component information using templated methods for different component types:

```
setAllLibraryInfo<Component>();
setAllLibraryInfo<SubComponent>();
setAllLibraryInfo<Module>();
setAllLibraryInfo<SST::Partition::SSTPartitioner>();
setAllLibraryInfo<SST::Profile::ProfileTool>();
```

Sources: [src/sst/core/sstinfo.cc:1029-1035](), [src/sst/core/sstinfo.h:163-257]()

### Error Handling

The tool includes robust error handling for:
- Libraries that can't be found
- Invalid component names
- Misspelled commands in interactive mode (with suggestions)
- Invalid parameters or search terms

It provides helpful error messages and suggestions to guide users, especially in interactive mode where it uses Levenshtein distance to find close matches for misspelled commands or libraries.

Sources: [src/sst/core/sstinfo.cc:422-554](), [src/sst/core/elemLoader.cc:256-275]()

## Related Tools and Interfaces

For information about the Element Library Interface that enables component discovery, see [Element Library Interface (ELI)](#5.3).

For details about how to develop components that can be discovered by SST Info, see [Contributing to SST-Core](#5.2).

---

# Page: Unit Algebra

# Unit Algebra

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sst/core/serialization/impl/get_array_size.h](src/sst/core/serialization/impl/get_array_size.h)
- [src/sst/core/serialization/impl/mapper.h](src/sst/core/serialization/impl/mapper.h)
- [src/sst/core/serialization/impl/serialize_optional.h](src/sst/core/serialization/impl/serialize_optional.h)
- [src/sst/core/serialization/impl/serialize_string.h](src/sst/core/serialization/impl/serialize_string.h)
- [src/sst/core/serialization/impl/serialize_variant.h](src/sst/core/serialization/impl/serialize_variant.h)
- [src/sst/core/serialization/objectMap.cc](src/sst/core/serialization/objectMap.cc)
- [src/sst/core/serialization/objectMap.h](src/sst/core/serialization/objectMap.h)
- [src/sst/core/serialization/objectMapDeferred.h](src/sst/core/serialization/objectMapDeferred.h)
- [src/sst/core/timeLord.cc](src/sst/core/timeLord.cc)
- [src/sst/core/unitAlgebra.cc](src/sst/core/unitAlgebra.cc)
- [src/sst/core/unitAlgebra.h](src/sst/core/unitAlgebra.h)
- [tests/refFiles/test_UnitAlgebra.out](tests/refFiles/test_UnitAlgebra.out)
- [tests/test_UnitAlgebra.py](tests/test_UnitAlgebra.py)

</details>



## Purpose and Scope

The Unit Algebra system provides a type-safe representation of physical quantities with units in SST-Core. The `UnitAlgebra` class represents numeric values with associated units (time, frequency, bandwidth, etc.) and performs dimensional analysis during arithmetic operations to ensure unit correctness. This system is fundamental to time management in SST-Core, working closely with the TimeLord (see [Time Management](#2.4)) to convert between simulation cycles and real-world time units.

The Unit Algebra system:
- Parses string representations like `"15ns"`, `"1GHz"`, `"1024MiB"`
- Performs arithmetic with automatic unit conversion and validation
- Supports SI prefixes (metric and binary) 
- Maintains full precision using fixed-point decimal arithmetic
- Integrates with the serialization system for checkpointing and introspection

Sources: [src/sst/core/unitAlgebra.h:100-308](), [src/sst/core/unitAlgebra.cc:302-556]()

---

## Core Classes

### Class Structure

```mermaid
classDiagram
    class UnitAlgebra {
        -Units unit
        -sst_big_num value
        +UnitAlgebra(string val)
        +operator+=(UnitAlgebra v)
        +operator*=(UnitAlgebra v)
        +operator/(UnitAlgebra v)
        +hasUnits(string u) bool
        +getRoundedValue() int64_t
        +getDoubleValue() double
        +toString(int32_t precision) string
        +toStringBestSI(int32_t precision) string
        +invert() UnitAlgebra
    }
    
    class Units {
        -vector~unit_id_t~ numerator
        -vector~unit_id_t~ denominator
        +Units(string units, sst_big_num multiplier)
        +operator*=(Units v)
        +operator/=(Units v)
        +operator==(Units lhs) bool
        +invert() Units
        +toString() string
        +registerBaseUnit(string u)$
        +registerCompoundUnit(string u, string v)$
    }
    
    class sst_big_num {
        <<decimal_fixedpoint~3,3~>>
        +toString(int32_t precision) string
        +toLong() int64_t
        +toDouble() double
        +isZero() bool
    }
    
    UnitAlgebra *-- Units : contains
    UnitAlgebra *-- sst_big_num : contains
    
    class UnitAlgebraException {
        <<exception>>
    }
    
    class InvalidUnitType {
        <<exception>>
    }
    
    class InvalidNumberString {
        <<exception>>
    }
    
    class NonMatchingUnits {
        <<exception>>
    }
    
    UnitAlgebraException <|-- InvalidUnitType
    UnitAlgebraException <|-- InvalidNumberString
    UnitAlgebraException <|-- NonMatchingUnits
```

**UnitAlgebra** is the primary class users interact with, combining a numeric value with dimensional units. It uses `sst_big_num` (a typedef for `decimal_fixedpoint<3,3>`) to maintain high precision during calculations.

**Units** is a helper class that tracks the dimensional analysis, maintaining separate lists of unit types in the numerator and denominator.

Sources: [src/sst/core/unitAlgebra.h:41-98](), [src/sst/core/unitAlgebra.h:106-308]()

---

## String Format and Parsing

### String Format Specification

UnitAlgebra accepts strings in the following format:

| Component | Format | Example |
|-----------|--------|---------|
| Full Format | `NUMBER UNITS` | `"15 ns"`, `"1.5GHz"` |
| NUMBER | `(-)?[0-9]+(.[0-9]+)?` | `15`, `-3.14`, `1.5` |
| UNITS | `UNITGROUP(/UNITGROUP)?` | `ns`, `Hz`, `B/s` |
| UNITGROUP | `UNIT(-UNIT)*` | `s`, `B-s` |
| UNIT | `(SIPREFIX)?(BASEUNIT\|COMPUNIT)` | `ns`, `MHz`, `GiB` |
| SIPREFIX | `{a,f,p,n,u,m,[kKMGTPE]i?}` | `n`, `G`, `Ki` |
| BASEUNIT | `{s,B,b,events}` | `s`, `B` |
| COMPUNIT | `{Hz,hz,Bps,bps,event}` | `Hz`, `Bps` |

### Parsing Flow

```mermaid
flowchart TD
    Input["Input String: '15ns'"]
    Trim["trim():<br/>Remove whitespace"]
    Split["Split at last digit"]
    Number["Number: '15'"]
    UnitStr["Unit String: 'ns'"]
    ParseNumber["Parse to sst_big_num"]
    ParseUnit["Units(units, multiplier)"]
    
    SIPrefix["Extract SI Prefix:<br/>'n' → 1e-9"]
    BaseUnit["Extract Base Unit:<br/>'s' → seconds"]
    Numerator["Add to numerator"]
    ApplyMultiplier["Apply multiplier:<br/>15 * 1e-9"]
    Result["UnitAlgebra value"]
    
    Input --> Trim
    Trim --> Split
    Split --> Number
    Split --> UnitStr
    Number --> ParseNumber
    UnitStr --> ParseUnit
    ParseUnit --> SIPrefix
    SIPrefix --> BaseUnit
    BaseUnit --> Numerator
    ParseNumber --> ApplyMultiplier
    SIPrefix --> ApplyMultiplier
    ApplyMultiplier --> Result
```

The parsing process implemented in `init()`:
1. Trims whitespace from input string
2. Scans from end to find last digit, splitting into number and unit parts
3. Parses numeric part to `sst_big_num`
4. Parses unit part via `Units` constructor, which extracts SI prefixes and multiplies the value accordingly
5. Combines value and units into final `UnitAlgebra` object

Sources: [src/sst/core/unitAlgebra.cc:304-357](), [src/sst/core/unitAlgebra.cc:187-216]()

---

## Unit Registration System

### Base and Compound Units

Units are managed through static registration:

```mermaid
graph LR
    subgraph "Static Unit Registry"
        BaseUnits["valid_base_units<br/>map&lt;string, unit_id_t&gt;"]
        CompoundUnits["valid_compound_units<br/>map&lt;string, pair&lt;Units, multiplier&gt;&gt;"]
        UnitStrings["unit_strings<br/>map&lt;unit_id_t, string&gt;"]
    end
    
    subgraph "Registered Base Units"
        s["'s' (seconds)"]
        B["'B' (bytes)"]
        b["'b' (bits)"]
        events["'events'"]
    end
    
    subgraph "Registered Compound Units"
        Hz["'Hz' → '1/s'"]
        Bps["'Bps' → 'B/s'"]
        bps["'bps' → 'b/s'"]
        event["'event' → 'events'"]
    end
    
    BaseUnits --- s
    BaseUnits --- B
    BaseUnits --- b
    BaseUnits --- events
    
    CompoundUnits --- Hz
    CompoundUnits --- Bps
    CompoundUnits --- bps
    CompoundUnits --- event
```

**Base Units** are fundamental dimensional units. Each is assigned a unique `unit_id_t` identifier.

**Compound Units** are defined in terms of base units. For example, `Hz` is registered as `1/s` (reciprocal of seconds).

The registration functions are static methods:
- `Units::registerBaseUnit(string)` - Adds a new base unit type
- `Units::registerCompoundUnit(string, string)` - Defines a compound unit in terms of existing units

Sources: [src/sst/core/unitAlgebra.h:50-69](), [src/sst/core/unitAlgebra.cc:165-185]()

### SI Prefix Handling

| Prefix | Multiplier | Type | Prefix | Multiplier | Type |
|--------|-----------|------|--------|-----------|------|
| a | 10^-18 | Metric | E | 10^18 | Metric |
| f | 10^-15 | Metric | Ei | 2^60 | Binary |
| p | 10^-12 | Metric | P | 10^15 | Metric |
| n | 10^-9 | Metric | Pi | 2^50 | Binary |
| u | 10^-6 | Metric | T | 10^12 | Metric |
| m | 10^-3 | Metric | Ti | 2^40 | Binary |
| k/K | 10^3 | Metric | G | 10^9 | Metric |
| ki/Ki | 2^10 | Binary | Gi | 2^30 | Binary |
| M | 10^6 | Metric | Mi | 2^20 | Binary |

SI prefixes are stored in the `si_unit_map()` function which returns a static map. During parsing, prefixes are extracted and multiplied into the value.

Sources: [src/sst/core/unitAlgebra.cc:44-56](), [src/sst/core/unitAlgebra.cc:92-163]()

---

## Mathematical Operations

### Unit Arithmetic Rules

```mermaid
flowchart TD
    Multiply["Multiply: ua1 * ua2"]
    MulValue["value = v1 * v2"]
    MulUnits["units = u1 * u2<br/>(combine numerators/denominators)"]
    MulReduce["reduce()<br/>(cancel matching units)"]
    
    Divide["Divide: ua1 / ua2"]
    DivValue["value = v1 / v2"]
    DivUnits["units = u1 / u2<br/>(swap u2's num/denom)"]
    DivReduce["reduce()"]
    
    Add["Add: ua1 + ua2"]
    AddCheck{"units match?"}
    AddThrow["throw NonMatchingUnits"]
    AddValue["value = v1 + v2<br/>units unchanged"]
    
    Subtract["Subtract: ua1 - ua2"]
    SubCheck{"units match?"}
    SubThrow["throw NonMatchingUnits"]
    SubValue["value = v1 - v2<br/>units unchanged"]
    
    Multiply --> MulValue
    MulValue --> MulUnits
    MulUnits --> MulReduce
    
    Divide --> DivValue
    DivValue --> DivUnits
    DivUnits --> DivReduce
    
    Add --> AddCheck
    AddCheck -->|No| AddThrow
    AddCheck -->|Yes| AddValue
    
    Subtract --> SubCheck
    SubCheck -->|No| SubThrow
    SubCheck -->|Yes| SubValue
```

### Operation Implementation

**Multiplication and Division** combine or invert units:
- `operator*=()`: Multiplies values, concatenates numerators/denominators, reduces
- `operator/=()`: Divides values, inverts second operand's units, reduces

**Addition and Subtraction** require matching units:
- `operator+=()`: Checks unit equality, adds values if units match
- `operator-=()`: Checks unit equality, subtracts values if units match
- Throws `NonMatchingUnits` exception if units don't match

**Comparison operators** (`<`, `<=`, `>`, `>=`, `==`, `!=`) also require matching units (except `==` and `!=` which can return false for mismatched units).

Sources: [src/sst/core/unitAlgebra.cc:410-504](), [src/sst/core/unitAlgebra.h:162-215]()

### Unit Reduction

The `Units::reduce()` method simplifies dimensional units:

```mermaid
flowchart LR
    Before["numerator: [s, m, s]<br/>denominator: [s, m]"]
    Sort["Sort both vectors"]
    Sorted["numerator: [m, s, s]<br/>denominator: [m, s]"]
    Cancel["Cancel matching pairs"]
    After["numerator: [s]<br/>denominator: []"]
    
    Before --> Sort
    Sort --> Sorted
    Sorted --> Cancel
    Cancel --> After
```

The algorithm sorts both numerator and denominator vectors, then walks through them simultaneously, erasing matching pairs. This ensures units like `m*s/s` reduce to just `m`.

Sources: [src/sst/core/unitAlgebra.cc:65-89]()

---

## Serialization Integration

### ObjectMap Support

UnitAlgebra integrates with SST's serialization system through specialized ObjectMap implementations:

```mermaid
graph TD
    subgraph "Serialization Modes"
        SIZER["SIZER:<br/>Calculate size"]
        PACK["PACK:<br/>Write to buffer"]
        UNPACK["UNPACK:<br/>Read from buffer"]
        MAP["MAP:<br/>Create ObjectMap"]
    end
    
    subgraph "serialize_impl&lt;UnitAlgebra&gt;"
        SerImpl["operator()(UnitAlgebra& ua,<br/>serializer& ser, ser_opt_t options)"]
    end
    
    subgraph "ObjectMapFundamental&lt;UnitAlgebra&gt;"
        ObjMap["get() → toStringBestSI()"]
        ObjSet["set_impl(string) → init(string)"]
        ObjAddr["getAddr() → addr_"]
        ObjType["getType() → 'UnitAlgebra'"]
    end
    
    SerImpl --> SIZER
    SerImpl --> PACK
    SerImpl --> UNPACK
    SerImpl --> MAP
    
    MAP --> ObjMap
    MAP --> ObjSet
    MAP --> ObjAddr
    MAP --> ObjType
```

The serialization implementation:
- **SIZER/PACK/UNPACK**: Serializes numerator, denominator vectors and value as string
- **MAP**: Creates `ObjectMapFundamental<UnitAlgebra>` for runtime introspection
  - `get()` returns formatted string via `toStringBestSI()`
  - `set_impl()` parses new string via `init()`
  - Acts as fundamental type for ObjectMap hierarchy

This allows UnitAlgebra values to be inspected and modified at runtime through the ObjectMap system (see [Object Introspection](#6.2)).

Sources: [src/sst/core/unitAlgebra.h:407-465](), [src/sst/core/unitAlgebra.h:228-256]()

---

## Integration with TimeLord

### Time Conversion Flow

```mermaid
sequenceDiagram
    participant User
    participant TimeLord
    participant UnitAlgebra
    participant TimeConverter
    
    User->>TimeLord: getTimeConverter("15ns")
    TimeLord->>UnitAlgebra: UnitAlgebra("15ns")
    UnitAlgebra-->>TimeLord: ua object
    
    alt Period in seconds
        TimeLord->>UnitAlgebra: period / timeBase
        UnitAlgebra-->>TimeLord: factor
    else Frequency in Hz
        TimeLord->>UnitAlgebra: timeBase.invert() / period
        UnitAlgebra-->>TimeLord: factor
    end
    
    TimeLord->>TimeLord: Check factor range<br/>(MAX_SIMTIME_T, >= 1)
    
    alt Factor valid
        TimeLord->>UnitAlgebra: getRoundedValue()
        UnitAlgebra-->>TimeLord: simCycles
        TimeLord->>TimeConverter: new TimeConverter(simCycles)
        TimeConverter-->>User: tc
    else Factor too large
        TimeLord-->>User: throw overflow_error
    else Factor too small
        TimeLord-->>User: throw underflow_error
    end
```

The TimeLord uses UnitAlgebra to convert between real-world time units and simulation cycles:

1. **Parse Time String**: Creates `UnitAlgebra` from string like `"15ns"` or `"1GHz"`
2. **Compute Factor**: 
   - For periods (seconds): `factor = period / timeBase`
   - For frequencies (Hz): `factor = (1/timeBase) / period`
3. **Validate Range**: Ensures factor fits in `SimTime_t` and is >= 1 cycle
4. **Create TimeConverter**: Converts factor to integer cycles

The `TimeConverter` also provides `getPeriod()` which returns `timeBase * factor` as a `UnitAlgebra`.

Sources: [src/sst/core/timeLord.cc:59-116](), [src/sst/core/timeLord.cc:179-183]()

### TimeConverter Serialization

```mermaid
graph LR
    subgraph "ObjectMapFundamental&lt;TimeConverter*&gt;"
        TCMap["get():<br/>base = timelord.getTimeBase()<br/>base *= factor<br/>return base.toStringBestSI()"]
        TCSet["set_impl(): read-only"]
        TCAddr["getAddr() → &TimeConverter*"]
    end
    
    TCMap --> Display["Display: '15 ns'"]
    TCSet --> ReadOnly["Cannot modify"]
```

TimeConverter objects are serialized as read-only UnitAlgebra values representing their period. When mapped, they display as human-readable time strings (e.g., `"15 ns"`).

Sources: [src/sst/core/timeLord.cc:188-228](), [src/sst/core/timeLord.cc:290-328]()

---

## Exception Handling

### Exception Hierarchy

```mermaid
classDiagram
    class logic_error {
        <<std::logic_error>>
    }
    
    class UnitAlgebraException {
        +UnitAlgebraException(string msg)
    }
    
    class InvalidUnitType {
        +InvalidUnitType(string type)
        +message: "Invalid unit type: {type}"
    }
    
    class InvalidNumberString {
        +InvalidNumberString(string number)
        +message: "Invalid number string: {number}"
    }
    
    class NonMatchingUnits {
        +NonMatchingUnits(string lhs, string rhs, string op)
        +message: "Attempting to {op} UnitAlgebra values<br/>with non-matching units: {lhs}, {rhs}"
    }
    
    logic_error <|-- UnitAlgebraException
    UnitAlgebraException <|-- InvalidUnitType
    UnitAlgebraException <|-- InvalidNumberString
    UnitAlgebraException <|-- NonMatchingUnits
```

All UnitAlgebra exceptions inherit from `std::logic_error` because they represent configuration errors that should be caught before simulation begins, not runtime errors.

### Exception Scenarios

| Exception | Triggered By | Example |
|-----------|-------------|---------|
| `InvalidUnitType` | Unknown unit in string | `UnitAlgebra("1 xyz")` |
| `InvalidNumberString` | Cannot parse number | `UnitAlgebra("abc ns")` |
| `NonMatchingUnits` | Add/subtract different units | `UnitAlgebra("1s") + UnitAlgebra("1Hz")` |
| `NonMatchingUnits` | Compare different units | `UnitAlgebra("1s") < UnitAlgebra("1Hz")` |
| `std::overflow_error` | Value too large for timebase | TimeLord conversion error |
| `std::underflow_error` | Period too small for timebase | TimeLord conversion error |

Sources: [src/sst/core/unitAlgebra.h:259-308](), [src/sst/core/unitAlgebra.cc:539-555]()

---

## Output Formatting

### String Conversion Methods

UnitAlgebra provides multiple methods for converting to strings:

```mermaid
graph TD
    UA["UnitAlgebra value:<br/>1073741824 B"]
    
    ToString["toString(precision)"]
    ToSI["toStringBestSI(precision)"]
    
    UA --> ToString
    UA --> ToSI
    
    ToString --> Raw["'1073741824 B'<br/>(precision=6)"]
    ToString --> RawFull["'1073741824 B'<br/>(precision=0 → full)"]
    
    ToSI --> SI["'1.07374 GB'<br/>(precision=6)"]
    ToSI --> SICustom["'1.1 GB'<br/>(precision=2)"]
    ToSI --> SIFull["'1.073741824 GB'<br/>(precision=0 → full)"]
```

**Methods:**
- `toString(precision)`: Formats with raw value and units
  - `precision > 0`: Number of significant digits
  - `precision <= 0`: Full precision
- `toStringBestSI(precision)`: Finds best SI prefix for readability
  - Selects prefix that results in value between 1 and 1000
  - Skips binary prefixes (Ki, Mi, Gi, etc.) for this selection
- `print()` and `printWithBestSI()`: Output to stream versions

Sources: [src/sst/core/unitAlgebra.cc:359-401](), [src/sst/core/unitAlgebra.h:143-158]()

---

## Usage Examples

### Python API Usage

The test file demonstrates common usage patterns:

```python
# Creation from strings
ua1 = UnitAlgebra("15ns")
ua2 = UnitAlgebra("10ns")

# Arithmetic operations
ua3 = ua1 + ua2        # 25 ns
ua3 = ua1 - ua2        # 5 ns
ua3 = ua1 * ua2        # 150 as-s (attosecond-squared)
ua3 = ua1 / ua2        # 1.5 (dimensionless)

# In-place operations
ua3 = ua1
ua3 += ua2             # ua3 becomes new object: 25 ns

# Comparison operations
result = ua1 > ua2     # False (10ns not > 10ns)
result = ua1 == ua3    # True if values and units match

# Conversion to numeric types
freq = UnitAlgebra("1GHz")
int_val = int(freq)              # 1000000000
float_val = float(freq)          # 1e9
int_val = freq.getRoundedValue() # 1000000000
float_val = freq.getFloatValue() # 1e9

# Boolean conversion (zero check)
zero = UnitAlgebra("0ns")
bool(zero)             # False
bool(ua1)              # True

# Unit checking
ua1.hasUnits("ns")     # True
ua1.hasUnits("s")      # True (ns is a type of s)
ua1.hasUnits("Hz")     # False

# String formatting
ua = UnitAlgebra("1024MiB")
str(ua)                # Default format
ua.bestSI()            # Best SI prefix: "1.024 GB"
ua.precision(4)        # 4 significant digits
```

Sources: [tests/test_UnitAlgebra.py:14-311](), [tests/refFiles/test_UnitAlgebra.out:1-92]()

### C++ API Usage

```cpp
// Create from string
UnitAlgebra period("15ns");
UnitAlgebra freq("1GHz");

// Mathematical operations
UnitAlgebra sum = period + UnitAlgebra("10ns"); // 25ns
UnitAlgebra product = period * 2;                // 30ns

// Get numeric values
int64_t cycles = period.getRoundedValue();
double dval = period.getDoubleValue();
bool is_zero = period.isValueZero();

// String output
std::string str = period.toString(6);           // 6 digit precision
std::string si = period.toStringBestSI(2);      // Best SI, 2 digits

// Unit checking
if (period.hasUnits("s")) { /* ... */ }

// Comparison (requires matching units)
if (period < UnitAlgebra("20ns")) { /* ... */ }
```

Sources: [src/sst/core/unitAlgebra.h:118-227]()

---

## Key Implementation Details

### High-Precision Arithmetic

UnitAlgebra uses `sst_big_num` (typedef for `decimal_fixedpoint<3,3>`) to maintain precision:
- Fixed-point decimal representation avoids floating-point rounding errors
- Template parameters `<3,3>` indicate precision requirements
- Critical for time calculations where small errors compound over long simulations

Sources: [src/sst/core/unitAlgebra.h:34](), [src/sst/core/unitAlgebra.h:110]()

### Thread Safety

The `Units` class uses a `std::recursive_mutex` (`unit_lock`) to protect:
- `valid_base_units` map
- `valid_compound_units` map  
- `unit_strings` map

This allows thread-safe registration and lookup of unit types during initialization.

Sources: [src/sst/core/unitAlgebra.h:50](), [src/sst/core/unitAlgebra.cc:59]()

### Memory Management

UnitAlgebra objects have value semantics and manage their own memory. The `Units` class stores only vectors of unit IDs (integers), keeping memory footprint small.

Sources: [src/sst/core/unitAlgebra.h:57-58]()