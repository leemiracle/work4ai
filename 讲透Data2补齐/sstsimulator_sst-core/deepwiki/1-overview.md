<!-- source: DeepWiki mcp.deepwiki.com · repo sstsimulator/sst-core · page 1 Overview · fetched 2026-11-22 -->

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

