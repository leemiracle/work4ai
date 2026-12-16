<!-- source: DeepWiki mcp.deepwiki.com · repo simgrid/simgrid · page 1 SimGrid Overview · fetched 2026-11-22 -->

# SimGrid Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [COPYING](COPYING)
- [ChangeLog](ChangeLog)
- [NEWS](NEWS)
- [doc/doxygen/inside_release.doc](doc/doxygen/inside_release.doc)
- [docs/source/Configuring_SimGrid.rst](docs/source/Configuring_SimGrid.rst)
- [docs/source/Deploying_your_application.rst](docs/source/Deploying_your_application.rst)
- [docs/source/Experimental_setup.rst](docs/source/Experimental_setup.rst)
- [docs/source/Installing_SimGrid.rst](docs/source/Installing_SimGrid.rst)
- [docs/source/Models.rst](docs/source/Models.rst)
- [docs/source/Outcomes.rst](docs/source/Outcomes.rst)
- [docs/source/Platform.rst](docs/source/Platform.rst)
- [docs/source/Platform_cpp.rst](docs/source/Platform_cpp.rst)
- [docs/source/Platform_examples.rst](docs/source/Platform_examples.rst)
- [docs/source/Platform_routing.rst](docs/source/Platform_routing.rst)
- [docs/source/Release_Notes.rst](docs/source/Release_Notes.rst)
- [docs/source/Tutorial_Algorithms.rst](docs/source/Tutorial_Algorithms.rst)
- [docs/source/Tutorial_MPI_Applications.rst](docs/source/Tutorial_MPI_Applications.rst)
- [docs/source/Tutorial_Model-checking.rst](docs/source/Tutorial_Model-checking.rst)
- [docs/source/XML_reference.rst](docs/source/XML_reference.rst)
- [docs/source/app_smpi.rst](docs/source/app_smpi.rst)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/index.rst](docs/source/index.rst)
- [examples/cpp/comm-host2host/s4u-comm-host2host.cpp](examples/cpp/comm-host2host/s4u-comm-host2host.cpp)
- [examples/cpp/comm-host2host/s4u-comm-host2host.tesh](examples/cpp/comm-host2host/s4u-comm-host2host.tesh)
- [setup.py](setup.py)
- [sonar-project.properties](sonar-project.properties)

</details>



SimGrid is a framework for the simulation of distributed computer systems, enabling researchers and developers to study the performance, behavior, and correctness of algorithms and applications running on distributed infrastructures such as clusters, grids, clouds, HPC systems, and peer-to-peer networks.

This document provides an introduction to SimGrid, covering its purpose, architecture, and main components. For specific usage scenarios, see [Simulating Distributed Algorithms](#1.1), [Simulating MPI Applications](#5), or [Model-checking Algorithms](#6).

## Purpose and Scope

SimGrid serves several key purposes:

1. **Performance prediction**: Simulate the execution of distributed applications to predict their performance on various platforms
2. **Algorithm design and validation**: Test and refine distributed algorithms in a controlled environment
3. **Application debugging**: Identify and fix issues in distributed applications by reproducing them in simulation
4. **Formal verification**: Verify the correctness of distributed algorithms using model checking

The framework balances simulation accuracy with performance, enabling the modeling of large-scale systems with thousands of nodes while maintaining reasonable execution times.

Sources: [docs/source/index.rst:5-37](), [docs/source/Configuring_SimGrid.rst:18-25]()

## Architecture Overview

SimGrid is organized as a layered architecture with well-defined interfaces between components:

```mermaid
graph TD
    subgraph "User-Facing Interfaces"
        S4U["S4U API"]
        SMPI["SMPI Interface"]
        Python["Python Bindings"]
        Java["Java Bindings"]
    end
    
    subgraph "Core Simulation Engine"
        Kernel["Simulation Kernel"]
        Activities["Activities System"]
        Resources["Resource Management"]
        Routing["Network Routing"]
    end
    
    subgraph "Resource Models"
        Hosts["Host Model"]
        Links["Link Model"]
        Disks["Disk Model"]
        CPU["CPU Model"]
    end
    
    subgraph "Analysis Tools"
        ModelChecker["Model Checker"]
        Tracing["Tracing System"]
    end
    
    S4U --> Kernel
    SMPI --> Kernel
    Python --> S4U
    Java --> S4U
    
    Kernel --> Activities
    Kernel --> Resources
    Resources --> Hosts
    Resources --> Links
    Resources --> Disks
    Resources --> CPU
    Resources --> Routing
    
    ModelChecker --> Kernel
    Tracing --> Kernel
```

The architecture consists of:

- **User-Facing Interfaces**: APIs for interacting with SimGrid, including S4U (C++), SMPI (MPI simulation), and language bindings
- **Core Simulation Engine**: The kernel that coordinates the simulation, manages resources, and handles activities
- **Resource Models**: Abstractions for computing, networking, and storage resources
- **Analysis Tools**: Components for verification (model checker) and performance analysis (tracing)

Sources: [CMakeLists.txt:2-30](), [sonar-project.properties:1-15](), [docs/source/index.rst:5-37]()

## Core Components

### Simulation Kernel

The simulation kernel is the heart of SimGrid, responsible for:
- Managing simulation time progression
- Scheduling and executing activities
- Coordinating resource usage
- Handling events and synchronization

### Actor System

Actors are the basic execution units in SimGrid, similar to processes in a real system:

```mermaid
classDiagram
    class Engine {
        +run()
        +load_platform()
        +create_actor()
        +get_all_hosts()
        +get_clock()
    }
    
    class Actor {
        +execute()
        +sleep_for()
        +suspend()
        +resume()
        +join()
        +kill()
    }
    
    class Mailbox {
        +put()
        +get()
        +ready()
    }
    
    class Activity {
        <<abstract>>
        +start()
        +wait()
        +cancel()
        +get_state()
    }
    
    class Comm {
        +detached_send()
        +wait_any()
        +set_payload_size()
    }
    
    class Exec {
        +set_flops_amount()
        +set_priority()
    }
    
    class Io {
        +set_size()
        +set_op_type()
    }
    
    Activity <|-- Comm
    Activity <|-- Exec
    Activity <|-- Io
    
    Engine -- Actor : manages
    Actor -- Activity : creates
    Actor -- Mailbox : communicates via
```

- **Engine**: Manages the simulation as a whole
- **Actor**: Represents a process in the simulation
- **Activity**: Abstract representation of operations performed by actors
  - **Comm**: Communication activities (message exchanges)
  - **Exec**: Execution activities (CPU computations)
  - **Io**: I/O activities (disk operations)
- **Mailbox**: Message exchange point for communication between actors

Sources: [docs/source/Tutorial_Algorithms.rst:10-70](), [examples/cpp/comm-host2host/s4u-comm-host2host.cpp:1-14]()

### Resource Models

SimGrid simulates three main types of resources:

1. **Hosts**: Computing entities with CPUs, where actors execute
2. **Links**: Network connections between hosts
3. **Disks**: Storage devices for I/O operations

Each resource type has different models that can be selected at runtime:

| Resource Type | Available Models | Description |
|---------------|------------------|-------------|
| Network | LV08 (default) | Realistic network model with TCP behavior |
| Network | Constant | Simplistic model with constant transfer times |
| Network | SMPI | Model tailored for HPC settings |
| Network | IB | InfiniBand network model |
| Network | ns-3 | Packet-level network simulator (optional) |
| CPU | Cas01 | Simple CPU model (time = size/speed) |
| Host | default | Uses the configured CPU/network/disk models |
| Host | ptask_L07 | Required for parallel tasks |

Sources: [docs/source/Configuring_SimGrid.rst:206-247](), [docs/source/Models.rst:15-50]()

### Network Routing

SimGrid models network topology through a hierarchical zone system:

```mermaid
graph TD
    subgraph "Platform Resources"
        Host["Host"]
        NetZone["Network Zone"]
        Link["Link"]
        Disk["Disk"]
    end
    
    subgraph "Network Topology Types"
        FullZone["Full Zone (explicit routes)"]
        ClusterZone["Cluster Zone"]
        DijkstraZone["Dijkstra Zone"]
        FloydZone["Floyd Zone"]
        VivaldiZone["Vivaldi Zone (P2P)"]
        TorusZone["Torus Zone"]
        FatTreeZone["Fat Tree Zone"]
        DragonflyZone["Dragonfly Zone"]
        WifiZone["WiFi Zone"]
    end
    
    Host --> Disk : contains
    NetZone --> Host : contains
    NetZone --> Link : contains
    NetZone --> NetZone : contains
    
    NetZone --> FullZone : types
    NetZone --> ClusterZone : types
    NetZone --> DijkstraZone : types
    NetZone --> FloydZone : types
    NetZone --> VivaldiZone : types
    
    ClusterZone --> TorusZone : specializations
    ClusterZone --> FatTreeZone : specializations
    ClusterZone --> DragonflyZone : specializations
    
    NetZone --> WifiZone : types
```

- **Network Zones**: Containers for hosts, links, and other zones
- **Routing Algorithms**: Different zones can use different routing schemes
  - **Full Routing**: Explicit routes between all hosts (flat)
  - **Cluster Routing**: Optimized for cluster topologies
  - **Dijkstra/Floyd**: Algorithmic routing
  - **Vivaldi**: For peer-to-peer systems
- **Special Topologies**: Support for HPC networks (Fat Tree, Torus, Dragonfly)

Sources: [docs/source/Platform_routing.rst:14-37](), [docs/source/Platform_examples.rst:14-43](), [docs/source/Platform.rst:14-23]()

## User Interfaces

### S4U API

S4U (SimGrid for You) is the modern C++ API for SimGrid, designed for simulating distributed algorithms. Key features include:

- Actor-based concurrency model
- Activity-based operations (execution, communication, I/O)
- Resource manipulation (hosts, links, disks)
- Synchronization primitives (mutex, condition variables, semaphores)

S4U is the recommended API for new projects using SimGrid.

### SMPI Interface

SMPI allows simulating unmodified MPI applications within SimGrid:

```mermaid
graph TD
    subgraph "SMPI System"
        SMPI_Interface["SMPI Interface"]
        SMPI_Internal["SMPI Internals"]
        MPI_Comm["MPI Communicator"]
        MPI_Request["MPI Request"]
        MPI_Datatype["MPI Datatype"]
        MPI_Collective["Collective Operations"]
        MPI_Point2Point["Point-to-Point Comm"]
        MPI_RMA["Remote Memory Access"]
        MPI_IO["MPI I/O"]
    end
    
    subgraph "SMPI Tools"
        smpirun["smpirun"]
        smpicc["smpicc"]
        smpicxx["smpicxx"]
        smpiff["smpiff"]
        smpi_replay["SMPI Replay"]
    end
    
    SMPI_Interface --> SMPI_Internal
    SMPI_Internal --> MPI_Comm
    SMPI_Internal --> MPI_Request
    SMPI_Internal --> MPI_Datatype
    SMPI_Internal --> MPI_Collective
    SMPI_Internal --> MPI_Point2Point
    SMPI_Internal --> MPI_RMA
    SMPI_Internal --> MPI_IO
    
    smpirun --> SMPI_Interface
    smpicc --> SMPI_Interface
    smpicxx --> SMPI_Interface
    smpiff --> SMPI_Interface
    smpi_replay --> SMPI_Interface
```

Key SMPI features:
- Simulation of MPI applications without modification
- Support for most of MPI 2.2 standard (over 160 primitives)
- Tools for compiling (smpicc, smpicxx) and running (smpirun) MPI applications
- Replay mechanism for trace-based simulation
- Performance prediction capabilities

Sources: [docs/source/app_smpi.rst:20-84](), [docs/source/Tutorial_MPI_Applications.rst:3-66]()

### Language Bindings

SimGrid provides bindings for multiple programming languages:

- **Python Bindings**: Full access to the S4U API from Python
- **Java Bindings**: Java interface to SimGrid (reintroduced in version 4.0)

## Simulation Models

SimGrid offers multiple performance models that can be selected at runtime:

### Network Models

- **LV08 (default)**: Analytical model for TCP networks with realistic congestion behavior
- **SMPI**: Optimized for HPC communications
- **IB**: InfiniBand network model
- **ns-3**: Packet-level simulation (if compiled with ns-3 support)

### CPU and Host Models

- **Cas01**: Simple CPU model (execution time = work amount / host speed)
- **ptask_L07**: For parallel tasks spanning multiple hosts

### Storage Models

- **Default**: Simple disk model with read/write operations

Sources: [docs/source/Models.rst:14-50](), [docs/source/Configuring_SimGrid.rst:189-246]()

## Advanced Features

### Model Checking

SimGrid includes a model checker for verifying properties of distributed algorithms:

```mermaid
graph TD
    subgraph "Model Checking"
        MC_Core["Model Checker Core"]
        Safety["Safety Checker"]
        Liveness["Liveness Checker"]
        CommDet["Communication Determinism"]
    end
    
    subgraph "Communication"
        AppSide["Application Side"]
        CheckerSide["Checker Side"]
        Channel["Communication Channel"]
    end
    
    subgraph "Algorithms"
        DFS["Depth First Search"]
        ODPOR["Optimal DPOR"]
        StateReduction["State Reduction"]
    end
    
    MC_Core --> Safety
    MC_Core --> Liveness
    MC_Core --> CommDet
    
    MC_Core --> AppSide
    MC_Core --> CheckerSide
    AppSide <--> Channel
    Channel <--> CheckerSide
    
    MC_Core --> DFS
    MC_Core --> ODPOR
    MC_Core --> StateReduction
```

The model checker:
- Verifies safety properties in distributed algorithms
- Explores possible execution paths systematically
- Identifies concurrency issues and deadlocks
- Supports verification of MPI applications

Sources: [docs/source/Tutorial_Model-checking.rst:1-30](), [docs/source/Configuring_SimGrid.rst:110-124]()

### Tracing and Visualization

SimGrid provides tools for tracing and visualizing simulation results:
- Paje trace format for detailed execution traces
- Visualization of resource usage and communication patterns
- Custom instrumentation points

## Version and History

SimGrid has a long development history, dating back to 1998. The current version is 4.0.1 (as of March 2025), which represents a major milestone in the project's evolution. The framework continues to evolve with new features and improvements, guided by the needs of the research community.

Sources: [NEWS:1-13](), [ChangeLog:1-20](), [docs/source/Release_Notes.rst:1-17]()

## Conclusion

SimGrid provides a comprehensive framework for simulating distributed systems and applications. Its modular architecture, multiple user interfaces, and accurate performance models make it suitable for a wide range of use cases, from algorithm design to application debugging and performance prediction.

For more detailed information on specific aspects of SimGrid, refer to the other sections of this documentation or visit the official website.

---

