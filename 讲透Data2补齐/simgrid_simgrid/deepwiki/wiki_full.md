# Page: SimGrid Overview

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

# Page: Architecture and Core Components

# Architecture and Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [COPYING](COPYING)
- [ChangeLog](ChangeLog)
- [NEWS](NEWS)
- [doc/doxygen/inside_release.doc](doc/doxygen/inside_release.doc)
- [docs/source/Release_Notes.rst](docs/source/Release_Notes.rst)
- [docs/source/conf.py](docs/source/conf.py)
- [include/simgrid/actor.h](include/simgrid/actor.h)
- [include/simgrid/engine.h](include/simgrid/engine.h)
- [include/simgrid/host.h](include/simgrid/host.h)
- [include/simgrid/mailbox.h](include/simgrid/mailbox.h)
- [include/simgrid/s4u/Activity.hpp](include/simgrid/s4u/Activity.hpp)
- [include/simgrid/s4u/Actor.hpp](include/simgrid/s4u/Actor.hpp)
- [include/simgrid/s4u/Comm.hpp](include/simgrid/s4u/Comm.hpp)
- [include/simgrid/s4u/Engine.hpp](include/simgrid/s4u/Engine.hpp)
- [include/simgrid/s4u/Exec.hpp](include/simgrid/s4u/Exec.hpp)
- [include/simgrid/s4u/Io.hpp](include/simgrid/s4u/Io.hpp)
- [include/simgrid/s4u/Mailbox.hpp](include/simgrid/s4u/Mailbox.hpp)
- [include/simgrid/simix.hpp](include/simgrid/simix.hpp)
- [setup.py](setup.py)
- [sonar-project.properties](sonar-project.properties)
- [src/kernel/EngineImpl.cpp](src/kernel/EngineImpl.cpp)
- [src/kernel/EngineImpl.hpp](src/kernel/EngineImpl.hpp)
- [src/kernel/activity/ActivityImpl.cpp](src/kernel/activity/ActivityImpl.cpp)
- [src/kernel/activity/ActivityImpl.hpp](src/kernel/activity/ActivityImpl.hpp)
- [src/kernel/activity/CommImpl.cpp](src/kernel/activity/CommImpl.cpp)
- [src/kernel/activity/CommImpl.hpp](src/kernel/activity/CommImpl.hpp)
- [src/kernel/activity/ExecImpl.cpp](src/kernel/activity/ExecImpl.cpp)
- [src/kernel/activity/ExecImpl.hpp](src/kernel/activity/ExecImpl.hpp)
- [src/kernel/activity/IoImpl.cpp](src/kernel/activity/IoImpl.cpp)
- [src/kernel/activity/IoImpl.hpp](src/kernel/activity/IoImpl.hpp)
- [src/kernel/activity/MailboxImpl.cpp](src/kernel/activity/MailboxImpl.cpp)
- [src/kernel/activity/MailboxImpl.hpp](src/kernel/activity/MailboxImpl.hpp)
- [src/kernel/activity/SleepImpl.cpp](src/kernel/activity/SleepImpl.cpp)
- [src/kernel/activity/SleepImpl.hpp](src/kernel/activity/SleepImpl.hpp)
- [src/kernel/actor/ActorImpl.cpp](src/kernel/actor/ActorImpl.cpp)
- [src/kernel/actor/ActorImpl.hpp](src/kernel/actor/ActorImpl.hpp)
- [src/s4u/s4u_Activity.cpp](src/s4u/s4u_Activity.cpp)
- [src/s4u/s4u_Actor.cpp](src/s4u/s4u_Actor.cpp)
- [src/s4u/s4u_Comm.cpp](src/s4u/s4u_Comm.cpp)
- [src/s4u/s4u_Engine.cpp](src/s4u/s4u_Engine.cpp)
- [src/s4u/s4u_Exec.cpp](src/s4u/s4u_Exec.cpp)
- [src/s4u/s4u_Io.cpp](src/s4u/s4u_Io.cpp)
- [src/s4u/s4u_Mailbox.cpp](src/s4u/s4u_Mailbox.cpp)

</details>



This page provides an overview of the SimGrid architecture and core components, describing the main layers, classes, and interactions that form the foundation of the simulation framework. For information about specific APIs, see [Programming Interfaces](#7); for details on MPI simulation, see [MPI Simulation (SMPI)](#5).

## High-Level Architecture Overview

SimGrid follows a layered architecture with a clear separation between user-facing APIs and the kernel implementation:

```mermaid
graph TD
    subgraph "User-Facing APIs"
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
    
    subgraph "Infrastructure"
        BuildSystem["Build System"]
        Logging["Logging System"]
        Configuration["Configuration"]
        XBT["XBT Toolbox"]
    end
    
    S4U --> Kernel
    SMPI --> Kernel
    Python --> S4U
    Python --> SMPI
    Java --> S4U
    
    Kernel --> Activities
    Kernel --> Resources
    Resources --> Hosts
    Resources --> Links
    Resources --> Disks
    Resources --> CPU
    Resources --> Routing
    
    XBT --> Kernel
    Configuration --> Kernel
    Logging --> Kernel
```

Sources: `CMakeLists.txt`, `sonar-project.properties`, `ChangeLog`, `NEWS`

## Core Components

SimGrid's architecture follows a PIMPL (Pointer to Implementation) pattern, separating the user-facing API from the underlying implementation. This section covers the most important components in the system.

### Engine

The Engine is the central component of SimGrid, responsible for managing the simulation lifecycle. It follows the singleton pattern:

```mermaid
classDiagram
    class s4u_Engine {
        +static Engine* get_instance()
        +void run()
        +void run_until(double)
        +void load_platform(string)
        +ActorPtr add_actor(name, host, code)
        +double get_clock()
    }
    
    class kernel_EngineImpl {
        -static double now_
        -actor_list_
        -netzone_root_
        -mailboxes_
        +run_until(double)
        +register_actor()
        +add_timer()
    }
    
    s4u_Engine *-- kernel_EngineImpl : contains >
```

- **s4u::Engine**: User-facing interface [include/simgrid/s4u/Engine.hpp]()
  - `get_instance()`: Returns the singleton instance
  - `run()`: Runs the simulation until completion
  - `load_platform()`: Loads a platform description
  - `add_actor()`: Creates and schedules a new actor

- **kernel::EngineImpl**: Internal implementation [src/kernel/EngineImpl.hpp]()
  - Manages the simulation clock (`now_`)
  - Maintains lists of actors, hosts, and other resources
  - Handles the simulation main loop
  - Dispatches events to components

Sources: `src/s4u/s4u_Engine.cpp`, `include/simgrid/s4u/Engine.hpp`, `src/kernel/EngineImpl.cpp`, `src/kernel/EngineImpl.hpp`

### Actors

Actors are the active entities in the simulation, representing processes or threads that execute code:

```mermaid
classDiagram
    class s4u_Actor {
        +static Actor* self()
        +void suspend()
        +void resume()
        +void join()
        +Host* get_host()
        +void set_host(Host*)
        +void on_exit(function)
    }
    
    class kernel_ActorImpl {
        -aid_t pid_
        -Host* host_
        -context_
        -activities_
        +static ActorImpl* self()
        +void suspend()
        +void resume()
        +void exit()
    }
    
    class this_actor {
        +void sleep_for(double)
        +void execute(double)
        +void exit()
        +Host* get_host()
    }
    
    s4u_Actor *-- kernel_ActorImpl : contains >
    this_actor --> s4u_Actor : uses
```

- **s4u::Actor**: User-facing interface [include/simgrid/s4u/Actor.hpp]()
  - `self()`: Returns the current actor
  - `suspend()`, `resume()`: Controls execution state
  - `join()`: Waits for the actor to complete
  - `set_host()`: Migrates actor to another host

- **s4u::this_actor**: Namespace with functions for the current actor
  - `sleep_for()`: Sleeps for a specified duration
  - `execute()`: Executes a computation
  - `exit()`: Terminates the current actor

- **kernel::actor::ActorImpl**: Internal implementation [src/kernel/actor/ActorImpl.hpp]()
  - Manages the actor's state and execution context
  - Maintains a list of the actor's activities
  - Handles scheduling and synchronization

Sources: `src/s4u/s4u_Actor.cpp`, `include/simgrid/s4u/Actor.hpp`, `src/kernel/actor/ActorImpl.cpp`, `src/kernel/actor/ActorImpl.hpp`

### Activities

Activities represent the actions that actors can perform, such as computation, communication, and I/O:

```mermaid
classDiagram
    class Activity {
        <<abstract>>
        +start()
        +wait()
        +cancel()
        +get_remaining()
        +get_state()
    }
    
    class Comm {
        +static CommPtr sendto_init()
        +set_payload_size(double)
        +set_rate(double)
        +detach()
        +void* get_payload()
    }
    
    class Exec {
        +static ExecPtr init()
        +set_flops_amount(double)
        +set_priority(double)
        +set_thread_count(int)
    }
    
    class Io {
        +static IoPtr init()
        +set_size(double)
        +set_op_type(OpType)
    }
    
    Activity <|-- Comm
    Activity <|-- Exec
    Activity <|-- Io
```

- **s4u::Activity**: Base class for all activities [include/simgrid/s4u/Activity.hpp]()
  - `start()`: Starts the activity
  - `wait()`: Waits for completion
  - `cancel()`: Cancels the activity
  - `get_state()`: Returns the current state (INITED, STARTING, STARTED, etc.)

- **s4u::Comm**: Communication activities [include/simgrid/s4u/Comm.hpp]()
  - `sendto_init()`: Creates a point-to-point communication
  - `set_payload_size()`: Sets the amount of data
  - `detach()`: Makes the communication non-blocking

- **s4u::Exec**: Execution activities [include/simgrid/s4u/Exec.hpp]()
  - `set_flops_amount()`: Sets the amount of computation
  - `set_priority()`: Sets the priority
  - `set_thread_count()`: Sets the number of threads (for parallel execution)

- **kernel::activity::ActivityImpl**: Base implementation class [src/kernel/activity/ActivityImpl.hpp]()
  - Manages common activity properties (state, timing, resources)
  - Handles relationships with actors and resources

Sources: `include/simgrid/s4u/Activity.hpp`, `src/kernel/activity/ActivityImpl.cpp`, `src/s4u/s4u_Comm.cpp`, `src/kernel/activity/CommImpl.cpp`, `src/s4u/s4u_Exec.cpp`, `src/kernel/activity/ExecImpl.cpp`

## PIMPL Pattern Implementation

SimGrid uses the Pointer to Implementation (PIMPL) pattern to separate the user-facing interfaces from their implementations:

```mermaid
classDiagram
    class S4U_Interface {
        +public_method()
        -pimpl_
    }
    
    class Kernel_Implementation {
        -internal_state
        +implementation_details()
        +get_iface()
    }
    
    S4U_Interface *-- Kernel_Implementation : contains via pimpl_ >
```

Each user-facing class in the S4U API has a corresponding implementation class in the kernel:

| S4U Interface | Kernel Implementation |
|---------------|------------------------|
| s4u::Engine | kernel::EngineImpl |
| s4u::Actor | kernel::actor::ActorImpl |
| s4u::Comm | kernel::activity::CommImpl |
| s4u::Exec | kernel::activity::ExecImpl |
| s4u::Io | kernel::activity::IoImpl |

This separation provides several benefits:
- Hides implementation details from users
- Allows implementation changes without breaking the public API
- Provides a clear boundary between interface and implementation

For example, in [src/s4u/s4u_Actor.cpp:49-52]():
```cpp
ActorImpl* ActorImpl::self()
{
  const context::Context* self_context = context::Context::self();
  return (self_context != nullptr) ? self_context->get_actor() : nullptr;
}
```

The implementation classes typically store the reference to their interface counterpart, allowing two-way navigation:

```cpp
// In kernel classes
s4u::Actor* get_ciface() { return piface_; }

// In s4u classes
kernel::actor::ActorImpl* get_impl() { return pimpl_; }
```

Sources: `src/s4u/s4u_Actor.cpp`, `src/kernel/actor/ActorImpl.cpp`, `src/s4u/s4u_Engine.cpp`, `src/kernel/EngineImpl.cpp`

## Signal System

SimGrid uses a signal (callback) system to notify about events. These signals are implemented using the `xbt::signal` template class:

```mermaid
classDiagram
    class xbt_signal {
        +connect(callback)
        +operator()(args)
    }
    
    class Engine {
        +static signal<void()> on_simulation_start
        +static signal<void()> on_platform_created
        +static void on_simulation_start_cb(function)
    }
    
    class Actor {
        +static signal<void(Actor&)> on_creation
        +static signal<void(Actor&)> on_termination
        +signal<void(Actor&)> on_this_termination
        +static void on_creation_cb(function)
    }
    
    class Activity {
        +static signal<void(Activity&)> on_start
        +static signal<void(Activity&)> on_completion
        +signal<void(Activity&)> on_this_completion
    }
    
    xbt_signal <-- Engine : uses
    xbt_signal <-- Actor : uses
    xbt_signal <-- Activity : uses
```

Key signals include:

1. **Engine signals** [src/s4u/s4u_Engine.cpp:51-57]():
   - `on_platform_creation`: Called when a platform begins creation
   - `on_simulation_start`: Called when simulation starts
   - `on_simulation_end`: Called when simulation ends
   - `on_time_advance`: Called when simulation time advances
   - `on_deadlock`: Called when a deadlock is detected

2. **Actor signals** [src/s4u/s4u_Actor.cpp:35-42]():
   - `on_creation`: Called when an actor is created
   - `on_termination`: Called when an actor terminates
   - `on_suspend`, `on_resume`: Called on suspension/resumption
   - `on_host_change`: Called when an actor migrates

3. **Activity signals** (Comm example) [src/s4u/s4u_Comm.cpp:25-32]():
   - `on_start`: Called when an activity starts
   - `on_completion`: Called when an activity completes
   - `on_suspend`, `on_resume`: Called on suspension/resumption
   - `on_veto`: Called when the activity fails to start

The signal mechanism allows users to attach callbacks to various events in the simulation, enabling event-driven programming models and easy observation of simulation dynamics.

Sources: `src/s4u/s4u_Engine.cpp`, `src/s4u/s4u_Actor.cpp`, `src/s4u/s4u_Comm.cpp`, `include/simgrid/s4u/Activity.hpp`

## Communication Mechanisms

SimGrid provides several ways for actors to communicate with each other:

### Mailbox-based Communication

```mermaid
sequenceDiagram
    participant Sender as Actor1
    participant Mbox as Mailbox
    participant Receiver as Actor2
    
    Sender->>Mbox: put(data)
    Receiver->>Mbox: get()
    Mbox-->>Receiver: data
```

The mailbox system uses:
- **s4u::Mailbox**: Named rendez-vous point [include/simgrid/s4u/Mailbox.hpp]()
  - `put()`: Sends data (synchronous)
  - `put_async()`: Sends data (asynchronous)
  - `get()`: Receives data (synchronous)
  - `get_async()`: Receives data (asynchronous)

- **kernel::activity::MailboxImpl**: Internal implementation
  - Maintains queues of pending send/receive operations
  - Matches senders with receivers based on FIFO or custom matching

### Direct Host-to-Host Communication

```mermaid
sequenceDiagram
    participant Sender as Actor1
    participant SComm as s4u::Comm
    participant KComm as kernel::CommImpl
    participant Receiver as Actor2
    
    Sender->>SComm: sendto_init(host, data)
    SComm->>KComm: start()
    KComm->>KComm: set_source(host1)
    KComm->>KComm: set_destination(host2)
    KComm-->>Receiver: data (when complete)
```

Direct communication uses:
- **s4u::Comm**: Communication activity [include/simgrid/s4u/Comm.hpp]()
  - `sendto_init()`: Initializes a direct communication
  - `set_source()`, `set_destination()`: Sets endpoints
  - `start()`: Starts the communication
  - `wait()`: Waits for completion

- **kernel::activity::CommImpl**: Internal implementation [src/kernel/activity/CommImpl.hpp]()
  - Models the network transfer based on link properties
  - Computes the completion time based on bandwidth, latency
  - Handles data copying between actors

The communication system is highly flexible, allowing for both synchronous and asynchronous patterns, as well as custom matching functions for sophisticated communication protocols.

Sources: `src/s4u/s4u_Comm.cpp`, `src/kernel/activity/CommImpl.cpp`, `include/simgrid/s4u/Mailbox.hpp`

## Resource Models

SimGrid simulates various hardware resources and their performance characteristics:

```mermaid
graph TD
    subgraph "Platform Elements"
        Host["Host"]
        Link["Network Link"]
        Disk["Storage Disk"]
        NetZone["Network Zone"]
    end
    
    subgraph "NetZone Types"
        FullZone["Full Zone"]
        ClusterZone["Cluster Zone"]
        DijkstraZone["Dijkstra Zone"]
        FloydZone["Floyd Zone"]
        VivaldiZone["Vivaldi Zone"]
        WifiZone["WiFi Zone"]
        TorusZone["Torus Zone"]
        FatTreeZone["Fat Tree Zone"]
        DragonflyZone["Dragonfly Zone"]
    end
    
    Host --> Disk : contains
    NetZone --> Host : contains
    NetZone --> Link : contains
    NetZone --> NetZone : nests
    
    NetZone --> FullZone : types
    NetZone --> ClusterZone : types
    NetZone --> DijkstraZone : types
    NetZone --> FloydZone : types
    NetZone --> VivaldiZone : types
    NetZone --> WifiZone : types
    
    ClusterZone --> TorusZone : specializations
    ClusterZone --> FatTreeZone : specializations
    ClusterZone --> DragonflyZone : specializations
```

Key resource components:

1. **Hosts** [include/simgrid/host.h]():
   - Core computation resource that runs actors
   - Properties: CPU speed (FLOPS), on/off state
   - Contains: CPUs, disks, memory
   - Can be turned on and off during simulation

2. **Links** [include/simgrid/s4u/Link.hpp]():
   - Network connections between hosts
   - Properties: bandwidth, latency, sharing policy
   - Supported models: LV08 (default), CM02, NS-3, WiFi
   - Can be configured with bandwidth profiles

3. **Disks** [include/simgrid/s4u/Disk.hpp]():
   - Storage resources attached to hosts
   - Properties: read/write bandwidth, size
   - Used for I/O operations

4. **Network Zones** [include/simgrid/s4u/NetZone.hpp]():
   - Hierarchical containers for platform topology
   - Handle routing between hosts and zones
   - Types: Full, Cluster, Dijkstra, Floyd, Vivaldi, WiFi
   - Specialized topologies: Torus, Fat-tree, Dragonfly

The platform resources are typically defined in XML platform files, but can also be created programmatically through the S4U API. Each resource has both a user-facing interface in the s4u namespace and a kernel implementation.

Sources: `include/simgrid/host.h`, `src/kernel/resource/HostImpl.cpp`, `include/simgrid/s4u/Link.hpp`, `include/simgrid/s4u/NetZone.hpp`

## Execution Model

SimGrid uses a discrete-event simulation model where time advances in discrete jumps from one event to the next:

```mermaid
sequenceDiagram
    participant Engine
    participant Actor1
    participant Actor2
    participant Activities
    
    Engine->>Actor1: resume
    Actor1->>Activities: create Exec
    Actor1->>Engine: yield (blocked)
    Engine->>Actor2: resume
    Actor2->>Activities: create Comm
    Actor2->>Engine: yield (blocked)
    Engine->>Activities: advance time to next completion
    Activities->>Engine: activity completed
    Engine->>Actor1: resume
    Actor1->>Engine: yield (continue)
```

Key aspects of the execution model:

1. **Event-based simulation**:
   - Simulation clock advances in discrete jumps
   - Events are scheduled on a timeline
   - Activities generate events at their start and completion

2. **Actor scheduling**:
   - Actors yield control when blocked on activities
   - The engine schedules actors when their activities complete
   - Only one actor executes at a time

3. **Activity management** [src/kernel/activity/ActivityImpl.cpp]():
   - Activities track their state (INITED, RUNNING, FAILED, etc.)
   - The engine updates activities based on resource models
   - Activities signal completion to resume blocked actors

4. **Context switching** [src/kernel/actor/ActorImpl.cpp:258-266]():
   - Implemented via context libraries (raw, boost, thread)
   - Allows actors to suspend and resume
   - Preserves each actor's execution state

The execution model ensures deterministic simulation behavior while allowing the expression of complex concurrent and distributed algorithms.

Sources: `src/kernel/EngineImpl.cpp`, `src/kernel/actor/ActorImpl.cpp`, `src/kernel/activity/ActivityImpl.cpp`

## Configuration System

SimGrid provides a flexible configuration system for both build-time and runtime settings:

```mermaid
graph TD
    subgraph "Build Configuration"
        CMake["CMake Options"]
        DefinePackages["DefinePackages.cmake"]
        Option["Option.cmake"]
        Flags["Flags.cmake"]
    end
    
    subgraph "Runtime Configuration"
        Cmd["Command-line Arguments"]
        Env["Environment Variables"]
        API["Configuration API"]
        ConfigFile["Configuration Files"]
    end
    
    subgraph "Configuration Categories"
        Network["network/*"]
        Host["host/*"]
        Storage["storage/*"]
        MC["model-check/*"]
        SMPI["smpi/*"]
        Debug["debug/*"]
    end
    
    CMake --> DefinePackages
    CMake --> Option
    CMake --> Flags
    
    Cmd --> Network
    Cmd --> Host
    Cmd --> Storage
    Cmd --> MC
    Cmd --> SMPI
    Cmd --> Debug
    
    Env --> Network
    Env --> Host
    Env --> Storage
    
    API --> Network
    API --> Host
    API --> Storage
    
    ConfigFile --> Network
    ConfigFile --> Host
    ConfigFile --> Storage
```

Key configuration mechanisms:

1. **Build-time configuration** [CMakeLists.txt]():
   - `cmake -D<option>=<value>`: Sets build options
   - Examples: 
     - `-Denable_smpi=ON`: Enables SMPI support
     - `-Denable_model-checking=ON`: Enables model checking
     - `-Denable_java=ON`: Enables Java bindings

2. **Runtime configuration**:
   - `--cfg=<option>:<value>`: Command-line configuration
   - `<SIMGRID_OPTION>`: Environment variable
   - `simgrid::config::set_value()`: API configuration
   - Examples:
     - `--cfg=network/model:ns3`: Uses NS-3 network model
     - `--cfg=host/model:ptask_L07`: Uses parallel task model
     - `--cfg=smpi/host-speed:auto`: Auto-benchmarks SMPI performance

The configuration system allows for flexible customization of the simulation environment without recompilation, making it easy to experiment with different parameters and models.

Sources: `CMakeLists.txt`, `tools/cmake/Option.cmake`, `src/simgrid/sg_config.cpp`

## Summary

SimGrid's architecture follows a carefully designed layered approach that separates concerns:
1. User-facing APIs (S4U, SMPI, bindings) provide clean interfaces
2. Kernel implementation handles the complex simulation logic 
3. Resource models simulate various hardware components
4. Infrastructure components provide foundational services

This architecture enables:
- Accurate simulation of distributed and parallel systems
- Flexible customization of simulation parameters
- Extensibility through plugins and custom models
- Support for various analysis techniques (tracing, model checking)

The core components (Engine, Actor, Activities) work together to provide a powerful simulation framework that can model a wide range of distributed systems, from simple client-server applications to complex HPC platforms.

Sources: `CMakeLists.txt`, `ChangeLog`, `NEWS`, `sonar-project.properties`

---

# Page: Installation and Configuration

# Installation and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [COPYING](COPYING)
- [ChangeLog](ChangeLog)
- [NEWS](NEWS)
- [doc/doxygen/inside_release.doc](doc/doxygen/inside_release.doc)
- [docs/source/Release_Notes.rst](docs/source/Release_Notes.rst)
- [docs/source/conf.py](docs/source/conf.py)
- [include/xbt/config.h](include/xbt/config.h)
- [include/xbt/config.hpp](include/xbt/config.hpp)
- [include/xbt/functional.hpp](include/xbt/functional.hpp)
- [include/xbt/string.hpp](include/xbt/string.hpp)
- [setup.py](setup.py)
- [sonar-project.properties](sonar-project.properties)
- [src/simgrid/sg_config.cpp](src/simgrid/sg_config.cpp)
- [src/xbt/config.cpp](src/xbt/config.cpp)
- [src/xbt/config_test.cpp](src/xbt/config_test.cpp)
- [src/xbt/string.cpp](src/xbt/string.cpp)
- [tools/CMakeLists.txt](tools/CMakeLists.txt)
- [tools/address_sanitizer.supp](tools/address_sanitizer.supp)
- [tools/cmake/Option.cmake](tools/cmake/Option.cmake)
- [tools/jenkins/Coverage.sh](tools/jenkins/Coverage.sh)
- [tools/jenkins/DynamicAnalysis.sh](tools/jenkins/DynamicAnalysis.sh)
- [tools/jenkins/Flags.sh](tools/jenkins/Flags.sh)
- [tools/jenkins/Sanitizers.sh](tools/jenkins/Sanitizers.sh)
- [tools/jenkins/build.sh](tools/jenkins/build.sh)
- [tools/jenkins/project_description.sh](tools/jenkins/project_description.sh)
- [tools/tesh/catch-timeout-output.tesh](tools/tesh/catch-timeout-output.tesh)
- [tools/tesh/tesh.py](tools/tesh/tesh.py)
- [tools/thread_sanitizer.supp](tools/thread_sanitizer.supp)

</details>



This page provides comprehensive instructions for installing SimGrid and configuring it for your simulation needs. SimGrid is a simulation framework for studying distributed systems like Grids, Clouds, HPC, or P2P systems. For information about the architecture and components of SimGrid, see [Architecture and Core Components](#1.1).

## Installation

SimGrid can be installed on Linux, macOS, and FreeBSD. Windows is supported only through WSL2 (Windows Subsystem for Linux 2) as noted in the CMakeLists.txt file:

```
if(WIN32 OR MINGW)
  message(FATAL_ERROR "SimGrid does not build on native windows, nor with MinGW. Please use WSL2 instead.")
endif()
```

### Prerequisites

Before installing SimGrid, ensure you have the following:

**Required Dependencies:**
- A C++17 compatible compiler (GCC 7+, Clang 6+, or Intel Compiler)
- CMake 3.12 or higher
- Python 3
- Boost 1.48 or higher

**Optional Dependencies:**
- NS-3 (for network simulation)
- Eigen3 (for the BMF solver)
- nlohmann_json (for JSON support)
- PAPI (for hardware counter support in SMPI)

**Title: SimGrid Installation Process**
```mermaid
graph TD
    A["Prerequisites"] --> B["Get SimGrid Source"]
    B --> C["Configure with CMake"]
    C --> D["Build SimGrid"]
    D --> E["Install SimGrid"]
    
    F["C++17 Compiler"] --- A
    G["CMake 3.12+"] --- A
    H["Python 3"] --- A
    I["Boost 1.48+"] --- A
    J["Optional: NS-3"] --- A
    K["Optional: Eigen3"] --- A
    L["Optional: JSON Library"] --- A
    M["Optional: PAPI"] --- A
```

Sources: [CMakeLists.txt:42-62](), [CMakeLists.txt:242-260](), [CMakeLists.txt:279-355]()

### Installation Process

#### Step 1: Get SimGrid

You can obtain SimGrid through several methods:

1. **From Source Repository:**
   ```bash
   git clone https://framagit.org/simgrid/simgrid.git
   cd simgrid
   ```

2. **Download Release Archive:**
   Download from https://framagit.org/simgrid/simgrid/-/releases

3. **Using Package Managers:**
   - Debian/Ubuntu: `apt-get install libsimgrid-dev`
   - macOS (Homebrew): `brew install simgrid`

#### Step 2: Configure with CMake

Create a build directory and configure the project:

```bash
mkdir build
cd build
cmake ..
```

You can customize your build with various options:

```bash
cmake .. \
  -DCMAKE_INSTALL_PREFIX=/path/to/install \
  -Denable_smpi=ON \
  -Denable_java=ON \
  -Denable_python=ON \
  -Denable_ns3=OFF \
  -Denable_model-checking=ON
```

Common configuration options include:

| Option | Purpose | Default |
|--------|---------|---------|
| `-DCMAKE_INSTALL_PREFIX=<path>` | Installation location | `/usr/local/simgrid/` |
| `-Denable_smpi=ON\|OFF` | MPI simulation support | ON |
| `-Denable_java=ON\|OFF` | Java bindings | OFF |
| `-Denable_python=ON\|OFF` | Python bindings | OFF |
| `-Denable_ns3=ON\|OFF` | NS-3 network simulation | OFF |
| `-Denable_model-checking=ON\|OFF` | Model checking capabilities | OFF |
| `-Denable_documentation=ON\|OFF` | Build documentation | ON |
| `-Denable_compile_optimizations=ON\|OFF` | Enable compiler optimizations | ON |

Sources: [CMakeLists.txt:520-529](), [tools/cmake/Option.cmake:1-20](), [tools/jenkins/build.sh:218-232]()

#### Step 3: Build SimGrid

Build the project:

```bash
make -j$(nproc)
```

Run the tests to ensure everything works correctly:

```bash
ctest --output-on-failure
```

#### Step 4: Install SimGrid

Install to the specified prefix:

```bash
make install
```

If installing to a non-standard location, update your environment variables:

```bash
export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:/path/to/simgrid/lib
export PKG_CONFIG_PATH=$PKG_CONFIG_PATH:/path/to/simgrid/lib/pkgconfig
```

Sources: [tools/jenkins/build.sh:235-252]()

### Python Bindings Installation

SimGrid provides Python bindings that can be installed via pip:

```bash
pip install simgrid
```

Alternatively, build them from source:

```bash
# In your SimGrid build directory
cmake .. -Denable_python=ON
make -j$(nproc)
make install
```

Sources: [setup.py:1-50]()

### Java Bindings Installation

To use the Java bindings:

```bash
cmake .. -Denable_java=ON
make -j$(nproc)
make install
```

After installation, the Java bindings are available as `simgrid.jar` in the `lib` directory.

Sources: [CMakeLists.txt:362-407](), [NEWS:18]()

## Configuration

SimGrid offers a flexible configuration system allowing customization of various simulation aspects.

**Title: SimGrid Configuration System Architecture**
```mermaid
classDiagram
    class Config {
        -options: map~string, ConfigurationElement~
        -aliases: map~string, ConfigurationElement~
        +operator[](string name)
        +alias(string realname, string aliasname)
        +help()
        +show_aliases()
    }
    
    class ConfigurationElement {
        +string key
        +string desc
        +bool isdefault
        +get_string_value()
        +set_string_value(string value)
        +get_type_name()
    }
    
    class TypedConfigurationElement~T~ {
        +T content
        +function~void(T&)~ callback
        +get_value()
        +set_value(T value)
        +set_default_value(T value)
        +update()
    }
    
    Config "1" *-- "many" ConfigurationElement: contains
    ConfigurationElement <|-- TypedConfigurationElement: extends
```

Sources: [src/xbt/config.cpp:117-323](), [include/xbt/config.hpp:1-60]()

### Configuration Methods

There are three main ways to configure SimGrid:

**Title: SimGrid Configuration Flow**
```mermaid
graph TD
    A["Configuration Sources"] --> B["Command Line Arguments<br>--cfg=option:value"]
    A --> C["Programmatic API Calls<br>simgrid::config::set_value()"]
    
    B --> E["Configuration Registry"]
    C --> E
    
    E --> F["CPU Model"]
    E --> G["Network Model"]
    E --> H["Host Model"]
    E --> I["Disk Model"]
    E --> J["Plugins"]
    E --> K["Context Settings"]
    E --> L["Precision Settings"]
    
    F --> F1["Cas01 (default)"]
    F --> F2["Linear"]
    
    G --> G1["LV08 (default)"]
    G --> G2["CM02"]
    G --> G3["NS3"]
    G --> G4["IB"]
```

Sources: [src/simgrid/sg_config.cpp:29-115](), [src/simgrid/sg_config.cpp:142-202]()

#### 1. Command-Line Configuration

Configure SimGrid with command-line arguments using the `--cfg=option:value` syntax:

```bash
./my_simulator --cfg=network/model:LV08 --cfg=cpu/model:Cas01
```

To view all available configuration options:

```bash
./my_simulator --help
```

For detailed information about a specific option:

```bash
./my_simulator --cfg=plugin:help
```

Sources: [src/simgrid/sg_config.cpp:51-115]()

#### 2. Programmatic Configuration

Configure SimGrid using the C++ API:

```cpp
#include <simgrid/s4u.hpp>

int main(int argc, char* argv[]) {
    // Initialize SimGrid with command-line arguments
    sg_config_init(&argc, argv);
    
    // Set configuration options
    simgrid::config::set_value("network/model", "LV08");
    simgrid::config::set_value("cpu/model", "Cas01");
    
    // Load platform and run simulation
    simgrid::s4u::Engine e(&argc, argv);
    e.load_platform("platform.xml");
    // ...
    
    return 0;
}
```

Sources: [src/xbt/config.cpp:344-352](), [src/simgrid/sg_config.cpp:132-139]()

### Common Configuration Options

Here are the most frequently used configuration options:

| Option | Description | Default Value | Possible Values |
|--------|-------------|---------------|----------------|
| `network/model` | Network communication model | "LV08" | "LV08", "CM02", "NS3", "IB" |
| `cpu/model` | CPU computation model | "Cas01" | "Cas01", "Linear" |
| `host/model` | Host model | "default" | "default", "ptask_L07" |
| `disk/model` | Disk model | "S19" | "S19" |
| `precision/timing` | Timing numerical precision | 1e-9 (ns) | Any positive real number |
| `precision/work-amount` | Resource sharing precision | 1e-9 | Any positive real number |
| `plugin` | Enabled plugins | None | "host_load", "host_energy", etc. |
| `contexts/nthreads` | Number of parallel threads | 1 | Positive integer |
| `contexts/stack-size` | Stack size of contexts (KiB) | 8*1024 | Positive integer |

Sources: [src/simgrid/sg_config.cpp:142-217](), [tools/cmake/Option.cmake:1-70]()

### Model Configuration

#### CPU Models

- `Cas01` (default): Non-linear CPU model based on Amdahl's law
- `Linear`: Simple linear CPU model

#### Network Models

- `LV08` (default): Flow-level model accounting for TCP's RTT-aware congestion window
- `CM02`: Simpler flow-level model
- `NS3`: Uses NS-3 packet-level simulator (requires NS-3)
- `IB`: Model tailored for InfiniBand networks

#### Host Models

- `default`: Standard host model
- `ptask_L07`: Model for parallel tasks on multiple hosts

#### Disk Models

- `S19` (default): Disk I/O model

Sources: [src/simgrid/sg_config.cpp:143-146]()

### Configuration for SMPI (MPI Simulation)

When simulating MPI applications with SMPI, additional configurations are available:

| Option | Description | Default |
|--------|-------------|---------|
| `smpi/host-speed` | CPU speed for the hosts executing MPI processes | "1flop/s" or "auto" |
| `smpi/init` | Initialize MPI at simulation start | ON |
| `smpi/privatize-global-variables` | Privatize global variables between MPI processes | ON |
| `smpi/IB-penalty-factors` | Correction factors for InfiniBand model | "0.965;0.925;1.35" |

To use SMPI, compile your MPI application with the SMPI wrappers:

```bash
smpicc -o my_mpi_app my_app.c
```

And run it with:

```bash
smpirun -np 4 -platform platform.xml ./my_mpi_app
```

Sources: [src/simgrid/sg_config.cpp:220-224](), [CMakeLists.txt:69-107](), [CMakeLists.txt:517-569]()

### Advanced Configuration

#### Plugin Configuration

SimGrid offers various plugins to extend functionality:

```bash
# Enable host energy plugin
./my_simulator --cfg=plugin:host_energy

# See available plugins
./my_simulator --cfg=plugin:help
```

#### Context Configuration

SimGrid uses contexts for user-level threading:

```bash
# Set number of parallel threads
./my_simulator --cfg=contexts/nthreads:4

# Set stack size (in KiB)
./my_simulator --cfg=contexts/stack-size:16384

# Set synchronization mode
./my_simulator --cfg=contexts/synchro:futex
```

Sources: [src/simgrid/sg_config.cpp:189-217]()

#### Precision Configuration

Control numerical precision in simulations:

```bash
# Set timing precision (in seconds)
./my_simulator --cfg=precision/timing:1e-6

# Set work amount precision
./my_simulator --cfg=precision/work-amount:1e-6
```

Sources: [src/simgrid/sg_config.cpp:148-156]()

### Environment Variables

SimGrid respects several environment variables:

| Variable | Description |
|----------|-------------|
| `LD_LIBRARY_PATH` | Search path for shared libraries |
| `SIMGRID_PYTHON_LIBDIR` | Directory for Python bindings |
| `PATH` | Must include SimGrid's bin directory for SMPI tools |

Sources: [tools/jenkins/build.sh:524-558](), [CMakeLists.txt:174-183]()

## Troubleshooting Installation and Configuration

### Common Issues

1. **Missing Dependencies**:
   Check that all required dependencies are installed with compatible versions.

2. **Compilation Errors**:
   - Ensure your compiler supports C++17
   - Check for compiler version compatibility

3. **Configuration Errors**:
   - Option names are case-sensitive
   - Use `--help` to see all available options
   - Use `--cfg=option:help` to see possible values for an option

4. **Runtime Errors**:
   - Check library paths are correctly set
   - Verify platform description files

Sources: [CMakeLists.txt:42-62](), [CMakeLists.txt:242-260](), [src/simgrid/sg_config.cpp:51-115]()

## Next Steps

After installing and configuring SimGrid, you may want to explore:

- [S4U Programming Interface](#7) for writing simulations
- [Platform Modeling](#4) for creating simulation scenarios
- [SMPI for MPI Application Simulation](#5)
- [Plug-ins and Extensions](#9.1)

Sources: [NEWS:15-20](), [ChangeLog:1-15]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [docs/source/Doxyfile](docs/source/Doxyfile)
- [examples/cpp/CMakeLists.txt](examples/cpp/CMakeLists.txt)
- [examples/java/CMakeLists.txt](examples/java/CMakeLists.txt)
- [include/xbt/base.h](include/xbt/base.h)
- [src/bindings/java/org/simgrid/s4u/Activity.java](src/bindings/java/org/simgrid/s4u/Activity.java)
- [src/bindings/java/org/simgrid/s4u/Actor.java](src/bindings/java/org/simgrid/s4u/Actor.java)
- [src/bindings/java/org/simgrid/s4u/Comm.java](src/bindings/java/org/simgrid/s4u/Comm.java)
- [src/bindings/java/org/simgrid/s4u/Disk.java](src/bindings/java/org/simgrid/s4u/Disk.java)
- [src/bindings/java/org/simgrid/s4u/Engine.java](src/bindings/java/org/simgrid/s4u/Engine.java)
- [src/bindings/java/org/simgrid/s4u/Exec.java](src/bindings/java/org/simgrid/s4u/Exec.java)
- [src/bindings/java/org/simgrid/s4u/Host.java](src/bindings/java/org/simgrid/s4u/Host.java)
- [src/bindings/java/org/simgrid/s4u/Io.java](src/bindings/java/org/simgrid/s4u/Io.java)
- [src/bindings/java/org/simgrid/s4u/NetZone.java](src/bindings/java/org/simgrid/s4u/NetZone.java)
- [src/bindings/java/org/simgrid/s4u/simgridJNI.java](src/bindings/java/org/simgrid/s4u/simgridJNI.java)
- [src/bindings/java/simgrid-java.cpp](src/bindings/java/simgrid-java.cpp)
- [teshsuite/smpi/mpich3-test/f77/testlist](teshsuite/smpi/mpich3-test/f77/testlist)
- [teshsuite/smpi/mpich3-test/f90/testlist](teshsuite/smpi/mpich3-test/f90/testlist)
- [tools/CMakeLists.txt](tools/CMakeLists.txt)
- [tools/address_sanitizer.supp](tools/address_sanitizer.supp)
- [tools/cmake/DefinePackages.cmake](tools/cmake/DefinePackages.cmake)
- [tools/cmake/Option.cmake](tools/cmake/Option.cmake)
- [tools/cmake/Tests.cmake](tools/cmake/Tests.cmake)
- [tools/jenkins/Coverage.sh](tools/jenkins/Coverage.sh)
- [tools/jenkins/DynamicAnalysis.sh](tools/jenkins/DynamicAnalysis.sh)
- [tools/jenkins/Flags.sh](tools/jenkins/Flags.sh)
- [tools/jenkins/Sanitizers.sh](tools/jenkins/Sanitizers.sh)
- [tools/jenkins/build.sh](tools/jenkins/build.sh)
- [tools/jenkins/project_description.sh](tools/jenkins/project_description.sh)
- [tools/tesh/catch-timeout-output.tesh](tools/tesh/catch-timeout-output.tesh)
- [tools/tesh/tesh.py](tools/tesh/tesh.py)
- [tools/thread_sanitizer.supp](tools/thread_sanitizer.supp)

</details>



## Purpose and Scope
This document explains the build system architecture used by SimGrid, focusing on the CMake-based infrastructure, package organization, build options, and testing framework. It covers how the codebase is organized and built, but not the installation or configuration processes (see [Installation and Configuration](#1.2) for those details).

## Overview
SimGrid utilizes CMake as its build system generator, which enables cross-platform builds and configuration management. The build system handles:

1. Configuration and automatic detection of dependencies
2. Organization of source code into logical packages
3. Compilation of the SimGrid library with various optional features
4. Building examples and tests
5. Testing via CTest and the custom Tesh test runner
6. Generating documentation and distributable packages
7. Installation of the library, headers, and tools

### Build System Architecture

```mermaid
graph TD
    subgraph "User Inputs"
        SRC["Source Code"]
        OPT["Build Options"]
        DEP["External Dependencies"]
    end
    
    subgraph "Build System Core"
        CMAKE["CMake Configuration"]
        PKG["Package Definitions"]
        FLAGS["Compiler Flags"]
    end
    
    subgraph "Output Artifacts"
        LIB["SimGrid Library"]
        EXE["Examples & Tools"]
        TST["Test Suite"]
        DOC["Documentation"]
    end
    
    SRC --> CMAKE
    OPT --> CMAKE
    DEP --> CMAKE
    
    CMAKE --> PKG
    CMAKE --> FLAGS
    
    PKG --> LIB
    FLAGS --> LIB
    
    LIB --> EXE
    LIB --> TST
    CMAKE --> DOC
```

Sources:
- [tools/cmake/DefinePackages.cmake]()
- [tools/jenkins/build.sh]()
- [CMakeLists.txt]()

## CMake Configuration

The build system is organized around several key CMake files:

| File | Purpose |
|------|---------|
| `CMakeLists.txt` | Main configuration file |
| `tools/cmake/DefinePackages.cmake` | Defines source packages |
| `tools/cmake/Option.cmake` | Defines build options |
| `tools/cmake/Flags.cmake` | Sets up compiler flags |
| `tools/cmake/Tests.cmake` | Configures test infrastructure |
| `tools/cmake/MakeLib.cmake` | Library build helpers |

### Directory Structure

The build system follows a standard CMake out-of-source build approach:

```
simgrid/
├── CMakeLists.txt        # Main CMake file
├── include/              # Public headers
├── src/                  # Source code
├── examples/             # Example programs
├── teshsuite/            # Test suite
├── tools/
│   └── cmake/            # CMake modules and configuration
└── build/                # Build directory (created during build)
```

### Basic Build Process

```mermaid
flowchart TD
    A["mkdir build"] --> B["cd build"]
    B --> C["cmake .."]
    C --> D["make -j$(nproc)"]
    D --> E["make test"]
    E --> F["make install"]
```

Sources:
- [tools/jenkins/build.sh]()
- [tools/cmake/DefinePackages.cmake]()
- [tools/cmake/Option.cmake]()

## Package Organization

SimGrid's source code is organized into logical packages, defined in `tools/cmake/DefinePackages.cmake`. This organization helps manage the complex codebase and enables conditional compilation of features.

### Main Source Packages

```mermaid
graph TD
    subgraph "SimGrid Library Components"
        XBT["XBT: Core Toolbox"]
        KERNEL["Kernel: Simulation Engine"]
        S4U["S4U: User API"]
        SIMGRID["SimGrid: Core"]
        PLUGINS["Plugins: Optional Features"]
        SMPI["SMPI: MPI Simulation"]
        MC["MC: Model Checking"]
        TRACING["Tracing: Visualization"]
        DAG["DAG: Directed Acyclic Graphs"]
    end
    
    XBT --> KERNEL
    KERNEL --> S4U
    KERNEL --> SMPI
    KERNEL --> MC
    S4U --> SIMGRID
    TRACING --> SIMGRID
    DAG --> SIMGRID
    PLUGINS --> SIMGRID
```

### Package Definition Example

In `DefinePackages.cmake`, packages are defined as CMake lists of source files. For example:

```cmake
set(XBT_SRC
  src/xbt/OsSemaphore.hpp
  src/xbt/PropertyHolder.cpp
  src/xbt/backtrace.cpp
  # ... more files
)

set(KERNEL_SRC
  src/kernel/EngineImpl.cpp
  src/kernel/EngineImpl.hpp
  # ... more files
)
```

These package definitions are then combined to build the SimGrid library:

```cmake
set(simgrid_sources
  ${S4U_SRC}
  ${SIMGRID_SRC}
  ${MC_SRC_BASE}
  ${KERNEL_SRC}
  ${TRACING_SRC}
  ${XBT_SRC}
  ${PLUGINS_SRC}
  ${DAG_SRC}
)
```

Sources:
- [tools/cmake/DefinePackages.cmake:1-54]()
- [tools/cmake/DefinePackages.cmake:734-744]()

## Build Options

SimGrid provides many build options to customize the build process. These options can be specified using the `-D` flag with CMake.

### Core Options

| Option | Default | Description |
|--------|---------|-------------|
| `enable_compile_optimizations` | ON | Enable compiler optimizations |
| `enable_compile_warnings` | OFF | Treat warnings as errors |
| `enable_debug` | ON | Include debug symbols and messages |
| `enable_lto` | ON | Enable Link Time Optimization |
| `enable_mallocators` | ON | Enable memory allocation optimizations |

### Feature Options

| Option | Default | Description |
|--------|---------|-------------|
| `enable_model-checking` | ON | Build with model-checking support |
| `enable_smpi` | ON | Build SMPI for MPI application simulation |
| `enable_ns3` | OFF | Enable NS3 network simulator integration |
| `enable_java` | AUTO | Build Java bindings |
| `enable_python` | AUTO | Build Python bindings |
| `enable_documentation` | OFF | Build documentation |

### Example CMake Command

```bash
cmake -Denable_documentation=OFF \
      -Denable_compile_optimizations=ON \
      -Denable_compile_warnings=ON \
      -Denable_mallocators=ON \
      -Denable_smpi=ON \
      -Denable_ns3=OFF \
      -DCMAKE_INSTALL_PREFIX=/opt/simgrid \
      ..
```

Sources:
- [tools/cmake/Option.cmake]()
- [tools/jenkins/build.sh:217-232]()

## Conditional Compilation

The build system uses CMake's conditional logic to include or exclude features based on build options and available dependencies.

### Feature Detection and Integration

```mermaid
flowchart TD
    CMAKE["CMake Configuration"] --> CHECK["Check Dependencies"]
    CHECK --> JAVA{"Java Available?"}
    CHECK --> PYTHON{"Python Available?"}
    CHECK --> NS3{"NS3 Available?"}
    CHECK --> EIGEN{"Eigen3 Available?"}
    
    JAVA -->|Yes| JAVABIND["Enable Java Bindings"]
    JAVA -->|No| NOJAVABIND["Disable Java Bindings"]
    
    PYTHON -->|Yes| PYBIND["Enable Python Bindings"]
    PYTHON -->|No| NOPYBIND["Disable Python Bindings"]
    
    NS3 -->|Yes| NS3INT["Enable NS3 Integration"]
    NS3 -->|No| NONS3["Disable NS3 Integration"]
    
    EIGEN -->|Yes| EIGENLMM["Enable BMF LMM Solver"]
    EIGEN -->|No| NOEIGEN["Disable BMF LMM Solver"]
```

### Conditional Build Example

The build system conditionally includes components based on detected features:

```cmake
if(SIMGRID_HAVE_NS3)
  set(simgrid_sources ${simgrid_sources} ${NS3_SRC})
else()
  set(EXTRA_DIST ${EXTRA_DIST} include/simgrid/plugins/ns3.hpp)
endif()

if(Eigen3_FOUND)
  set(KERNEL_SRC
    ${KERNEL_SRC}
    src/kernel/lmm/bmf.cpp
    src/kernel/lmm/bmf.hpp)
else()
  set(EXTRA_DIST
    ${EXTRA_DIST}
    src/kernel/lmm/bmf.cpp
    src/kernel/lmm/bmf.hpp)
endif()
```

Sources:
- [tools/cmake/DefinePackages.cmake:754-760]()
- [tools/cmake/DefinePackages.cmake:393-403]()
- [tools/jenkins/build.sh:159-173]()

## Testing Infrastructure

SimGrid has a comprehensive testing infrastructure based on CTest (CMake's testing framework) and Tesh (a custom Testing Shell).

### Testing Architecture

```mermaid
graph TD
    subgraph "Testing Infrastructure"
        CTEST["CTest Framework"]
        TESH["Tesh Test Runner"]
        TESTS["Test Cases"]
    end
    
    subgraph "CI Integration"
        JENKINS["Jenkins CI"]
        VALGRIND["Valgrind Memory Checker"]
        SANITIZERS["Address/Thread Sanitizers"]
    end
    
    TESTS --> TESH
    TESH --> CTEST
    CTEST --> JENKINS
    JENKINS --> VALGRIND
    JENKINS --> SANITIZERS
```

### Tesh (Testing Shell)

Tesh is a custom testing shell that verifies program outputs against expected results. It handles complex test scenarios with input/output redirection, environment variables, and timeout management.

A typical `.tesh` file contains:

```
# Test description
! output sort
$ ./myprogram --some-args
> Expected output line 1
> Expected output line 2
```

### CTest Integration

SimGrid uses CMake's CTest to orchestrate test execution:

```cmake
ADD_TESH(test_name --setenv LD_LIBRARY_PATH=${CMAKE_BINARY_DIR}/lib test_file.tesh)
```

More complex test setup includes factory-specific testing:

```cmake
ADD_TESH_FACTORIES(test_name "thread;boost;raw" --setenv var=value test_file.tesh)
```

Sources:
- [tools/cmake/Tests.cmake]()
- [tools/tesh/tesh.py]()
- [tools/jenkins/build.sh:242-243]()

## Language Bindings

SimGrid supports bindings for Java and Python, which have special build considerations.

### Java Bindings

```mermaid
graph TD
    JNI["JNI Interface\n(simgrid-java.cpp)"] --> JAVACLASSES["Java Classes\n(s4u.*.java)"]
    SIMGRID["LibSimGrid\n(libsimgrid.so)"] --> JNI
    JAVACLASSES --> JAR["simgrid.jar"]
    JNI --> JNILIB["Java Native Library"]
```

The Java bindings use JNI to integrate with SimGrid. The build process:

1. Compiles the JNI interface code in `src/bindings/java/simgrid-java.cpp`
2. Compiles Java classes from `src/bindings/java/org/simgrid/s4u/*.java`
3. Creates a JAR file with all compiled classes
4. Optionally bundles native libraries in the JAR (`enable_lib_in_jar`)

### Python Bindings

The Python bindings use pybind11 to interface with SimGrid. The build system:

1. Detects Python and required dependencies
2. Compiles the binding code in `src/bindings/python/`
3. Creates a loadable Python module

Sources:
- [examples/java/CMakeLists.txt]()
- [src/bindings/java/simgrid-java.cpp:1-45]()
- [src/bindings/java/org/simgrid/s4u/simgridJNI.java]()

## Continuous Integration

SimGrid uses Jenkins for continuous integration, with several build configurations:

### CI Build Matrix

| Build Type | Description |
|------------|-------------|
| Debug | Debug build with assertions enabled |
| ModelChecker | Build with model-checking enabled |
| Release | Optimized build for performance |
| DynamicAnalysis | Build with memory checkers/sanitizers |

### CI Build Process

```mermaid
flowchart TD
    CHECKOUT["Checkout Code"] --> CONFIGURE["Configure with CMake"]
    CONFIGURE --> BUILD["Build SimGrid"]
    BUILD --> TESTS["Run Tests"]
    TESTS --> ANALYZE["Analyze Results"]
    
    subgraph "Analysis Tools"
        MEMCHECK["Memory Check"]
        COVERAGE["Code Coverage"]
        SANITIZERS["Sanitizers"]
    end
    
    TESTS --> MEMCHECK
    TESTS --> COVERAGE
    TESTS --> SANITIZERS
```

Sources:
- [tools/jenkins/build.sh]()
- [tools/jenkins/Coverage.sh]()
- [tools/jenkins/DynamicAnalysis.sh]()
- [tools/jenkins/Sanitizers.sh]()

## Cross-Platform Support

SimGrid's build system supports multiple platforms:

### Platform-Specific Adaptations

```mermaid
graph TD
    CMAKE["CMake"] --> DETECT["Detect Platform"]
    
    DETECT --> LINUX["Linux"]
    DETECT --> MACOS["macOS"]
    DETECT --> WINDOWS["Windows"]
    DETECT --> BSD["BSD"]
    
    LINUX --> LINUXADAPT["Linux Adaptations"]
    MACOS --> MACOSADAPT["macOS Adaptations"]
    WINDOWS --> WINDOWSADAPT["Windows Adaptations"]
    BSD --> BSDADAPT["BSD Adaptations"]
    
    subgraph "Platform Differences"
        LINUXADAPT --> LINUXENV["Set Linux Environment"]
        MACOSADAPT --> MACOSENV["DYLD_LIBRARY_PATH"]
        WINDOWSADAPT --> WINDOWSENV["MSVC Configuration"]
    end
```

The build system handles platform differences:

- Library naming conventions (.so, .dylib, .dll)
- Path separators
- Compiler flags
- Library path environment variables

Sources:
- [tools/jenkins/build.sh:50-101]()
- [examples/java/CMakeLists.txt:52-56]()

## Common Build Tasks

### Building SimGrid Library

```bash
mkdir -p build && cd build
cmake ..
make -j$(nproc)
```

### Building with Specific Options

```bash
cmake -Denable_documentation=OFF \
      -Denable_java=ON \
      -Denable_smpi=ON \
      ..
make -j$(nproc)
```

### Running Tests

```bash
make test       # Run all tests
ctest -R smpi   # Run only SMPI tests
```

### Installing SimGrid

```bash
make install
```

Sources:
- [tools/jenkins/build.sh]()

## Package Generation and Distribution

SimGrid can generate distributable packages through CMake. The process includes:

1. Setting version information
2. Defining install targets
3. Generating package configuration

For source distributions:

```bash
make dist       # Create source tarball
```

Sources:
- [tools/cmake/DefinePackages.cmake]()
- [MANIFEST.in]()

## Conclusion

SimGrid's build system provides a flexible and powerful framework for configuring, building, and testing the simulation framework. Its CMake-based approach ensures cross-platform compatibility while supporting a wide range of optional features and language bindings.

Key strengths of the build system include:
- Modular organization of source code into logical packages
- Extensive configuration options
- Comprehensive testing infrastructure
- Cross-platform support
- Continuous integration pipeline

For installation and configuration details, refer to [Installation and Configuration](#1.2).

---

# Page: CMake Configuration

# CMake Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [docs/source/Doxyfile](docs/source/Doxyfile)
- [examples/cpp/CMakeLists.txt](examples/cpp/CMakeLists.txt)
- [examples/java/CMakeLists.txt](examples/java/CMakeLists.txt)
- [include/xbt/base.h](include/xbt/base.h)
- [src/bindings/java/org/simgrid/s4u/Activity.java](src/bindings/java/org/simgrid/s4u/Activity.java)
- [src/bindings/java/org/simgrid/s4u/Actor.java](src/bindings/java/org/simgrid/s4u/Actor.java)
- [src/bindings/java/org/simgrid/s4u/Comm.java](src/bindings/java/org/simgrid/s4u/Comm.java)
- [src/bindings/java/org/simgrid/s4u/Disk.java](src/bindings/java/org/simgrid/s4u/Disk.java)
- [src/bindings/java/org/simgrid/s4u/Engine.java](src/bindings/java/org/simgrid/s4u/Engine.java)
- [src/bindings/java/org/simgrid/s4u/Exec.java](src/bindings/java/org/simgrid/s4u/Exec.java)
- [src/bindings/java/org/simgrid/s4u/Host.java](src/bindings/java/org/simgrid/s4u/Host.java)
- [src/bindings/java/org/simgrid/s4u/Io.java](src/bindings/java/org/simgrid/s4u/Io.java)
- [src/bindings/java/org/simgrid/s4u/NetZone.java](src/bindings/java/org/simgrid/s4u/NetZone.java)
- [src/bindings/java/org/simgrid/s4u/simgridJNI.java](src/bindings/java/org/simgrid/s4u/simgridJNI.java)
- [src/bindings/java/simgrid-java.cpp](src/bindings/java/simgrid-java.cpp)
- [teshsuite/smpi/mpich3-test/f77/testlist](teshsuite/smpi/mpich3-test/f77/testlist)
- [teshsuite/smpi/mpich3-test/f90/testlist](teshsuite/smpi/mpich3-test/f90/testlist)
- [tools/cmake/DefinePackages.cmake](tools/cmake/DefinePackages.cmake)
- [tools/cmake/Tests.cmake](tools/cmake/Tests.cmake)

</details>



This page documents the CMake build system used by SimGrid, explaining how to configure the project during the build process. It covers the structure of the build system, available configuration options, and package definitions. For information about installing SimGrid, see [Installation and Configuration](#1.2).

## Build System Overview

SimGrid uses CMake as its primary build system. The build configuration is split across multiple files that handle different aspects of the build process, from defining source packages to configuring tests and platform-specific options.

```mermaid
flowchart TD
    subgraph "CMake Configuration Process"
        Init["CMAKE_INIT"]
        Options["Configure Build Options"]
        Packages["Define Source Packages"]
        Flags["Set Compiler Flags"]
        Tests["Configure Tests"]
        Targets["Generate Build Targets"]
        
        Init --> Options
        Options --> Packages
        Packages --> Flags
        Flags --> Tests
        Tests --> Targets
    end
    
    subgraph "Main CMake Files"
        Main["CMakeLists.txt"]
        Define["DefinePackages.cmake"]
        MakeLib["MakeLib.cmake"]
        Option["Option.cmake"]
        Flag["Flags.cmake"]
        Test["Tests.cmake"]
        Doc["Documentation.cmake"]
        
        Main --> Define
        Main --> MakeLib
        Main --> Option
        Main --> Flag
        Main --> Test
        Main --> Doc
    end
    
    Options -.- Option
    Packages -.- Define
    Flags -.- Flag
    Tests -.- Test
```

Sources: [tools/cmake/DefinePackages.cmake:1-1064](), [tools/cmake/Tests.cmake:1-160]()

## Key Configuration Files

SimGrid's build system is organized into several specialized CMake files, each responsible for a different aspect of the build configuration:

| File | Purpose |
|------|---------|
| `CMakeLists.txt` | Main project configuration file |
| `tools/cmake/DefinePackages.cmake` | Defines source code packages (e.g., SMPI, kernel, plugins) |
| `tools/cmake/Flags.cmake` | Sets compiler and linker flags |
| `tools/cmake/Option.cmake` | Defines build options and their default values |
| `tools/cmake/MakeLib.cmake` | Rules for creating libraries |
| `tools/cmake/Tests.cmake` | Test framework configuration |
| `tools/cmake/Documentation.cmake` | Documentation generation setup |
| `tools/cmake/Java.cmake` | Java bindings configuration |

Sources: [tools/cmake/DefinePackages.cmake:1072-1084]()

## Source Package Organization

SimGrid's source code is organized into logical packages defined in `DefinePackages.cmake`. These packages group related source files for easier management and selective compilation:

```mermaid
graph TD
    subgraph "SimGrid Source Packages"
        SIMGRID["simgrid_sources"]
        
        S4U["S4U_SRC<br>(Service API)"]
        SIMGRID_BASE["SIMGRID_SRC<br>(Core)"]
        MC["MC_SRC_BASE<br>(Model Checking)"]
        KERNEL["KERNEL_SRC<br>(Simulation Kernel)"]
        TRACING["TRACING_SRC<br>(Tracing System)"]
        XBT["XBT_SRC<br>(Toolbox)"]
        PLUGINS["PLUGINS_SRC<br>(Plugins)"]
        DAG["DAG_SRC<br>(DAG Support)"]
        
        SMPI["SMPI_SRC<br>(MPI Implementation)"]
        MC_STATELESS["MC_SRC_STATELESS<br>(Stateless Model Checking)"]
        NS3["NS3_SRC<br>(NS3 Integration)"]
    end
    
    SIMGRID --> S4U
    SIMGRID --> SIMGRID_BASE
    SIMGRID --> MC
    SIMGRID --> KERNEL
    SIMGRID --> TRACING
    SIMGRID --> XBT
    SIMGRID --> PLUGINS
    SIMGRID --> DAG
    
    SIMGRID -.-> SMPI
    SIMGRID -.-> MC_STATELESS
    SIMGRID -.-> NS3
    
    classDef conditional fill:#f9f9f9,stroke-dasharray: 5 5
    class SMPI,MC_STATELESS,NS3 conditional
```

Sources: [tools/cmake/DefinePackages.cmake:55-277](), [tools/cmake/DefinePackages.cmake:733-760]()

## Build Options

SimGrid offers many build options to customize functionality. Here are the most important ones:

| Option | Default | Description |
|--------|---------|-------------|
| `enable_debug` | OFF | Enable debug symbols |
| `enable_documentation` | ON | Build documentation |
| `enable_java` | ON | Build Java bindings |
| `enable_smpi` | ON | Build SMPI support |
| `enable_model-checking` | OFF | Build model-checking support |
| `enable_ns3` | OFF | Enable NS3 network models |
| `enable_coverage` | OFF | Enable code coverage instrumentation |
| `enable_memcheck` | OFF | Enable memory checking with Valgrind |
| `enable_mallocators` | ON | Enable specialized allocators |
| `enable_maintainer_mode` | OFF | Enable maintainer mode with strict warnings |

To set these options when configuring SimGrid, use:

```
cmake -Denable_option=ON/OFF /path/to/simgrid
```

Sources: [tools/cmake/Tests.cmake:9-31](), [examples/cpp/CMakeLists.txt:1-60]()

## Conditional Feature Compilation

SimGrid conditionally includes features based on available libraries and user configuration:

```mermaid
flowchart LR
    subgraph "Feature Conditionals"
        direction TB
        Eigen["Eigen3_FOUND"] --> BMF["BMF Linear Algebra Support"]
        HAVE_BOOST_CONTEXTS --> Boost["Boost Context Support"]
        SIMGRID_HAVE_MC --> ModelChecking["Model Checking Modules"]
        SIMGRID_HAVE_NS3 --> NS3["NS3 Network Models"]
        HAVE_GRAPHVIZ --> Dot["DAG Support from DOT Files"]
        SIMGRID_HAVE_JSON --> JSON["DAG Support from JSON Files"]
    end
```

Sources: [tools/cmake/DefinePackages.cmake:393-415](), [tools/cmake/DefinePackages.cmake:745-760](), [examples/cpp/CMakeLists.txt:19-34](), [examples/cpp/CMakeLists.txt:62-68]()

## Platform-specific Configuration

SimGrid adapts its build configuration to different platforms:

| Platform | Specifics |
|----------|-----------|
| Linux | Uses LD_LIBRARY_PATH |
| macOS | Uses DYLD_LIBRARY_PATH |
| Windows | Limited support (through MinGW or WSL) |

For Java bindings, SimGrid adjusts the compilation based on the Java version:

```
if(SIMGRID_HAVE_JAVA)
  if(${Java_VERSION} VERSION_GREATER_EQUAL "24.0.0")
    set(javac_args "--enable-native-access=ALL-UNNAMED")
  else()
    message(STATUS "Java version is ${Java_VERSION}, no need to specifically enable the access to native libs.")
  endif()
endif()
```

Sources: [examples/java/CMakeLists.txt:1-7](), [examples/java/CMakeLists.txt:52-57]()

## Testing Framework

SimGrid's testing infrastructure is built with CTest and the custom Tesh framework:

```mermaid
graph TD
    subgraph "Testing Framework"
        CTest["CTest - Test Runner"]
        Tesh["Tesh - Testing Shell"]
        ValgrindWrapper["Valgrind Wrapper"]
        FactoriesList["Factories List<br>(Thread/Boost/Raw)"]
        
        CTest --> Tesh
        Tesh --> ValgrindWrapper
        Tesh --> FactoriesList
        
        ADD_TESH["ADD_TESH Macro"]
        ADD_TESH_FACTORIES["ADD_TESH_FACTORIES Macro"]
        
        Tesh --> ADD_TESH
        FactoriesList --> ADD_TESH_FACTORIES
    end
```

The testing system provides macros to add tests that run with different context factories:

```cmake
ADD_TESH(NAME [options] TESHFILE)
ADD_TESH_FACTORIES(NAME FACTORIES [options] TESHFILE)
```

The `FACTORIES` parameter can be:
- `*` for all factories
- A specific factory name
- `^factory` to exclude a factory

Sources: [tools/cmake/Tests.cmake:1-108]()

## Using Packages in CMake

SimGrid's packages defined in `DefinePackages.cmake` are used throughout the build system to organize how source files are compiled:

```cmake
set(simgrid_sources
  ${S4U_SRC}
  ${SIMGRID_SRC}
  ${MC_SRC_BASE}
  ${KERNEL_SRC}
  ${TRACING_SRC}
  ${XBT_SRC}
  ${PLUGINS_SRC}
  ${DAG_SRC}
  )

if(enable_smpi)
  set(simgrid_sources  ${simgrid_sources}  ${SMPI_SRC})
endif()

if(SIMGRID_HAVE_MC)
  set(simgrid_sources  ${simgrid_sources}  ${MC_SRC_STATELESS})
endif()
```

Sources: [tools/cmake/DefinePackages.cmake:733-751]()

## Example: Configuring and Building SimGrid

Here's a typical workflow for configuring and building SimGrid:

1. Configure with desired options:
   ```bash
   mkdir build && cd build
   cmake -Denable_documentation=OFF -Denable_smpi=ON ..
   ```

2. Build the project:
   ```bash
   make
   ```

3. Run the tests:
   ```bash
   ctest
   ```

4. Install (optional):
   ```bash
   make install
   ```

## Advanced Configuration

For advanced users and developers, SimGrid provides additional configuration options:

- Compiler selection:
  ```bash
  CC=clang CXX=clang++ cmake ..
  ```

- Conditional compilation for experimental features:
  ```bash
  cmake -DCMAKE_CXX_FLAGS="-DSOME_EXPERIMENTAL_FEATURE" ..
  ```

- Running specific test categories:
  ```bash
  ctest -R s4u        # Run only s4u tests
  ctest -E smpi       # Run all tests except smpi tests
  ```

This documentation covers the key aspects of SimGrid's CMake configuration system. For specific questions about building SimGrid for your use case, refer to the README.md file or ask on the SimGrid user forums.

---

# Page: Package Definitions

# Package Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [docs/source/Doxyfile](docs/source/Doxyfile)
- [examples/cpp/CMakeLists.txt](examples/cpp/CMakeLists.txt)
- [examples/java/CMakeLists.txt](examples/java/CMakeLists.txt)
- [include/xbt/base.h](include/xbt/base.h)
- [src/bindings/java/org/simgrid/s4u/Activity.java](src/bindings/java/org/simgrid/s4u/Activity.java)
- [src/bindings/java/org/simgrid/s4u/Actor.java](src/bindings/java/org/simgrid/s4u/Actor.java)
- [src/bindings/java/org/simgrid/s4u/Comm.java](src/bindings/java/org/simgrid/s4u/Comm.java)
- [src/bindings/java/org/simgrid/s4u/Disk.java](src/bindings/java/org/simgrid/s4u/Disk.java)
- [src/bindings/java/org/simgrid/s4u/Engine.java](src/bindings/java/org/simgrid/s4u/Engine.java)
- [src/bindings/java/org/simgrid/s4u/Exec.java](src/bindings/java/org/simgrid/s4u/Exec.java)
- [src/bindings/java/org/simgrid/s4u/Host.java](src/bindings/java/org/simgrid/s4u/Host.java)
- [src/bindings/java/org/simgrid/s4u/Io.java](src/bindings/java/org/simgrid/s4u/Io.java)
- [src/bindings/java/org/simgrid/s4u/NetZone.java](src/bindings/java/org/simgrid/s4u/NetZone.java)
- [src/bindings/java/org/simgrid/s4u/simgridJNI.java](src/bindings/java/org/simgrid/s4u/simgridJNI.java)
- [src/bindings/java/simgrid-java.cpp](src/bindings/java/simgrid-java.cpp)
- [teshsuite/smpi/mpich3-test/f77/testlist](teshsuite/smpi/mpich3-test/f77/testlist)
- [teshsuite/smpi/mpich3-test/f90/testlist](teshsuite/smpi/mpich3-test/f90/testlist)
- [tools/cmake/DefinePackages.cmake](tools/cmake/DefinePackages.cmake)
- [tools/cmake/Tests.cmake](tools/cmake/Tests.cmake)

</details>



The SimGrid package definition system organizes source code into modular components, enabling conditional compilation based on available features and dependencies. This core part of the build system helps manage the complexity of the codebase, ensuring that users get the functionality they need while maintaining a clean, organized structure for developers.

This page explains how source code is organized into packages in SimGrid, how these packages combine to form the library, and how conditional compilation is managed based on available features. For information about the overall build system configuration, see [CMake Configuration](#2.1).

## Package Organization Overview

The SimGrid source code is organized into logical packages defined primarily in the `tools/cmake/DefinePackages.cmake` file, which specifies the source files that belong to each package. These packages are then combined to build the SimGrid library.

```mermaid
graph TD
    subgraph "SimGrid Library"
        simgrid_sources["simgrid_sources (Final Library)"]
    end
    
    subgraph "User-Facing APIs"
        S4U["S4U_SRC (Simulation API)"]
        SMPI["SMPI_SRC (MPI Simulation)"]
        BINDINGS["Java/Python Bindings"]
    end
    
    subgraph "Core Engine"
        KERNEL["KERNEL_SRC (Simulation Kernel)"]
        SIMGRID["SIMGRID_SRC (Core Functions)"]
    end
    
    subgraph "Tooling and Infrastructure"
        XBT["XBT_SRC (Base Toolbox)"]
        TRACING["TRACING_SRC (Performance Analysis)"]
        MC["MC_SRC_BASE/STATELESS (Model Checking)"]
    end
    
    subgraph "Extensions"
        PLUGINS["PLUGINS_SRC"]
        NS3["NS3_SRC (Network Simulation)"]
        DAG["DAG_SRC (Task Scheduling)"]
    end
    
    S4U --> simgrid_sources
    SMPI --> simgrid_sources
    KERNEL --> simgrid_sources
    SIMGRID --> simgrid_sources
    XBT --> simgrid_sources
    TRACING --> simgrid_sources
    MC --> simgrid_sources
    PLUGINS --> simgrid_sources
    NS3 --> simgrid_sources
    DAG --> simgrid_sources
    BINDINGS -.-> simgrid_sources
```

Sources: [tools/cmake/DefinePackages.cmake:734-744]()

## Core Package Categories

Each package grouping in SimGrid represents a specific functional area:

### S4U API (`S4U_SRC`)

The S4U (Simulation for You) API is SimGrid's main user-facing API.

```cmake
set(S4U_SRC
  src/s4u/s4u_Activity.cpp
  src/s4u/s4u_ActivitySet.cpp
  src/s4u/s4u_Actor.cpp
  ...
)
```

Sources: [tools/cmake/DefinePackages.cmake:437-458]()

Key components include:
- Activity and ActivitySet implementations
- Actor system (Actor, Mailbox)
- Resource abstractions (Host, Link, Disk)
- Communication primitives (Comm)

### Kernel Sources (`KERNEL_SRC`)

The core simulation engine, providing the implementation behind the S4U API.

```cmake
set(KERNEL_SRC
  src/kernel/EngineImpl.cpp
  src/kernel/EngineImpl.hpp
  src/kernel/activity/ActivityImpl.cpp
  ...
)
```

Sources: [tools/cmake/DefinePackages.cmake:279-393]()

Key components include:
- Engine implementation
- Activity implementations (Comm, Exec, Io)
- Actor system internals
- Context switching mechanisms
- Linear Max-Min (LMM) solver
- Resource models (CPU, disk, network)
- Routing algorithms

### SMPI Sources (`SMPI_SRC`)

MPI simulation functionality, allowing unmodified MPI applications to run in simulation.

```cmake
set(SMPI_SRC
  src/smpi/bindings/smpi_f77.cpp
  src/smpi/bindings/smpi_f77_coll.cpp
  ...
)
```

Sources: [tools/cmake/DefinePackages.cmake:55-230]()

Key components include:
- MPI bindings (C, Fortran)
- Collective operation implementations
- Communication implementations
- SMPI runtime and internals

### Infrastructure (`XBT_SRC`)

Basic toolbox for core functionality used throughout SimGrid.

```cmake
set(XBT_SRC
  src/xbt/OsSemaphore.hpp
  src/xbt/PropertyHolder.cpp
  src/xbt/backtrace.cpp
  ...
)
```

Sources: [tools/cmake/DefinePackages.cmake:238-272]()

Key components include:
- Logging system
- Data structures (dynar, dict)
- Configuration management
- Exception handling
- Utility classes and functions

### Plugin System (`PLUGINS_SRC`)

Extensions that add specific functionality to SimGrid.

```cmake
set(PLUGINS_SRC
  src/plugins/ProducerConsumer.cpp
  src/plugins/chaos_monkey.cpp
  src/plugins/file_system/s4u_FileSystem.cpp
  ...
)
```

Sources: [tools/cmake/DefinePackages.cmake:417-434]()

Key components include:
- Energy modeling
- File system simulation
- Host and link load monitoring
- VM live migration
- Battery, chiller, and solar panel simulation

### Other Key Packages

- **`TRACING_SRC`**: Performance analysis tools
- **`MC_SRC_BASE` & `MC_SRC_STATELESS`**: Model checking functionality
- **`SIMGRID_SRC`**: Core SimGrid functionality
- **`NS3_SRC`**: Integration with the NS3 network simulator
- **`DAG_SRC`**: Directed Acyclic Graph functionality for task scheduling

## Package Definition Process and Conditional Compilation

The package definition process follows these steps:

1. Source files are grouped into package variables
2. Optional packages are conditionally included based on available features
3. All packages are combined into the `simgrid_sources` variable
4. The SimGrid library is built from these sources

```mermaid
flowchart TD
    CMake["CMake Build System"]
    
    subgraph "Feature Detection"
        EigenDetection["Eigen3 Detection"]
        BoostDetection["Boost Contexts Detection"]
        NS3Detection["NS3 Detection"]
        MCDetection["Model Checking Detection"]
        SMPIDetection["SMPI Detection"]
    end
    
    subgraph "Optional Packages"
        BMF["BMF Module (Eigen3)"]
        BoostContext["ContextBoost (Boost)"]
        NS3Package["NS3_SRC (NS3)"]
        MCPackage["MC_SRC_STATELESS (MC)"]
        SMPIPackage["SMPI_SRC (SMPI)"]
    end
    
    subgraph "Final Library"
        SimgridSources["simgrid_sources"]
        SimgridLib["libsimgrid.so/simgrid.dll"]
    end
    
    CMake --> EigenDetection
    CMake --> BoostDetection
    CMake --> NS3Detection
    CMake --> MCDetection
    CMake --> SMPIDetection
    
    EigenDetection -->|Found| BMF
    EigenDetection -->|Not Found| ExtraDistEigen["EXTRA_DIST"]
    BoostDetection -->|Found| BoostContext
    BoostDetection -->|Not Found| ExtraDistBoost["EXTRA_DIST"]
    NS3Detection -->|Found| NS3Package
    NS3Detection -->|Not Found| ExtraDistNS3["EXTRA_DIST"]
    MCDetection -->|Enabled| MCPackage
    MCDetection -->|Disabled| ExtraDistMC["EXTRA_DIST"]
    SMPIDetection -->|Enabled| SMPIPackage
    
    BMF --> SimgridSources
    BoostContext --> SimgridSources
    NS3Package --> SimgridSources
    MCPackage --> SimgridSources
    SMPIPackage --> SimgridSources
    
    SimgridSources --> SimgridLib
```

Sources: [tools/cmake/DefinePackages.cmake:393-753]()

The conditional compilation system adds or excludes features based on available dependencies:

| Feature | Package | Condition | Files |
|---------|---------|-----------|-------|
| Eigen3 | BMF in KERNEL_SRC | `Eigen3_FOUND` | `src/kernel/lmm/bmf.cpp`, `src/kernel/lmm/bmf.hpp` |
| Boost Contexts | ContextBoost in KERNEL_SRC | `HAVE_BOOST_CONTEXTS` | `src/kernel/context/ContextBoost.cpp`, `src/kernel/context/ContextBoost.hpp` |
| NS3 | NS3_SRC | `SIMGRID_HAVE_NS3` | Network simulation with NS3 |
| Model Checking | MC_SRC_STATELESS | `SIMGRID_HAVE_MC` | Verification components |
| SMPI | SMPI_SRC | `enable_smpi` | MPI simulation |

Sources: [tools/cmake/DefinePackages.cmake:393-760]()

### Example: Conditional Inclusion of Eigen3-dependent Code

```cmake
if (Eigen3_FOUND)
  set(KERNEL_SRC
    ${KERNEL_SRC}
    src/kernel/lmm/bmf.cpp
    src/kernel/lmm/bmf.hpp)
else()
  set(EXTRA_DIST
    ${EXTRA_DIST}
    src/kernel/lmm/bmf.cpp
    src/kernel/lmm/bmf.hpp)
endif()
```

Sources: [tools/cmake/DefinePackages.cmake:393-403]()

## Final Library Construction

All package components are combined to create the final SimGrid library:

```cmake
set(simgrid_sources
  ${S4U_SRC}
  ${SIMGRID_SRC}
  ${MC_SRC_BASE}
  ${KERNEL_SRC}
  ${TRACING_SRC}
  ${XBT_SRC}
  ${PLUGINS_SRC}
  ${DAG_SRC}
  )

if(enable_smpi)
  set(simgrid_sources  ${simgrid_sources}  ${SMPI_SRC})
endif()

if(SIMGRID_HAVE_MC)
  set(simgrid_sources  ${simgrid_sources}  ${MC_SRC_STATELESS})
endif()
```

Sources: [tools/cmake/DefinePackages.cmake:734-752]()

## Language Bindings and External Interfaces

SimGrid supports multiple programming languages through bindings. These are defined in the package system:

```cmake
set(SIMGRID_JAVA_C_SOURCES
    src/kernel/context/ContextJava.cpp
    src/kernel/context/ContextJava.hpp
    src/bindings/java/simgrid-java.cpp
    )
    
set(SIMGRID_JAVA_JAVA_SOURCES
    src/bindings/java/org/simgrid/s4u/NativeLib.java
    src/bindings/java/org/simgrid/s4u/Activity.java
    src/bindings/java/org/simgrid/s4u/ActivitySet.java
    ...
)
```

Sources: [tools/cmake/DefinePackages.cmake:762-810]()

The Java bindings include both C++ code (for JNI interfaces) and Java classes that wrap the native functionality. Similar mechanisms exist for Python bindings.

## Headers to Install

The package system also defines which headers should be installed for users of the SimGrid library:

```cmake
set(headers_to_install
  include/simgrid/actor.h
  include/simgrid/activity_set.h
  include/simgrid/barrier.h
  ...
)
```

Sources: [tools/cmake/DefinePackages.cmake:609-726]()

These headers provide the public API of SimGrid, organized into logical groupings that correspond to the package structure.

## Package Dependencies and Architectural Alignment

The package organization aligns with SimGrid's architectural layers:

```mermaid
graph TD
    subgraph "Package-to-Architecture Mapping"
        subgraph "Architecture Layers"
            UserAPIs["User-Facing APIs"]
            CoreEngine["Core Simulation Engine"]
            ResourceModels["Resource Models"]
            Infrastructure["Infrastructure"]
            Tools["Analysis Tools"]
        end
        
        subgraph "Package System"
            S4U_PKG["S4U_SRC"]
            SMPI_PKG["SMPI_SRC"]
            BINDINGS_PKG["Java/Python Sources"]
            KERNEL_PKG["KERNEL_SRC"]
            RESOURCE_PKG["Resource Models in KERNEL_SRC"]
            XBT_PKG["XBT_SRC"]
            MC_PKG["MC_SRC_*"]
            TRACING_PKG["TRACING_SRC"]
        end
        
        UserAPIs -.->|Implemented by| S4U_PKG
        UserAPIs -.->|Implemented by| SMPI_PKG
        UserAPIs -.->|Implemented by| BINDINGS_PKG
        
        CoreEngine -.->|Implemented by| KERNEL_PKG
        
        ResourceModels -.->|Implemented by| RESOURCE_PKG
        
        Infrastructure -.->|Implemented by| XBT_PKG
        
        Tools -.->|Implemented by| MC_PKG
        Tools -.->|Implemented by| TRACING_PKG
    end
```

Sources: [tools/cmake/DefinePackages.cmake:52-753]()

## Build System Integration

The package definitions integrate with the build system through the following mechanisms:

1. **CMakeLists.txt files**: The `CMAKEFILES_TXT` variable lists all the CMakeLists.txt files that are part of the build process.

```cmake
set(CMAKEFILES_TXT
  examples/c/CMakeLists.txt
  examples/cpp/CMakeLists.txt
  examples/java/CMakeLists.txt
  ...
)
```

Sources: [tools/cmake/DefinePackages.cmake:1001-1061]()

2. **Test Management**: The `tools/cmake/Tests.cmake` file sets up the testing environment and provides macros for adding tests that work with the package system.

```cmake
MACRO(ADD_TESH_FACTORIES NAME FACTORIES)
  SET(ARGR ${ARGV})
  LIST(REMOVE_AT ARGR 0) # remove name
  FOREACH(I ${FACTORIES}) # remove all factories
    LIST(REMOVE_AT ARGR 0)
  ENDFOREACH()
  SETUP_FACTORIES_LIST(${FACTORIES})
  FOREACH(FACTORY ${FACTORIES_LIST})
    ADD_TESH("${NAME}-${FACTORY}" "--cfg" "contexts/factory:${FACTORY}" ${ARGR})
  ENDFOREACH()
ENDMACRO()
```

Sources: [tools/cmake/Tests.cmake:86-96]()

3. **Example Integration**: Example projects use the package system to conditionally include features:

```cmake
if(SIMGRID_HAVE_JAVA)
  if(${Java_VERSION} VERSION_GREATER_EQUAL "24.0.0")
    set(javac_args "--enable-native-access=ALL-UNNAMED")
  else()
    message(STATUS "Java version is ${Java_VERSION}, no need to specifically enable the access to native libs.")
  endif()
endif()
```

Sources: [examples/java/CMakeLists.txt:1-7]()

## Conclusion

The package definition system in SimGrid provides a flexible way to organize source code into logical modules that can be conditionally compiled based on available features and dependencies. Understanding these package definitions is essential for:

1. Navigating the codebase effectively
2. Adding new features or extending existing ones
3. Managing dependencies between components
4. Building SimGrid with specific feature sets

By aligning closely with the architectural layers of SimGrid, the package system ensures that code organization reflects the logical structure of the system, making it easier for developers to understand and modify the codebase.

Sources: [tools/cmake/DefinePackages.cmake]()

---

# Page: Actor System

# Actor System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/simgrid/actor.h](include/simgrid/actor.h)
- [include/simgrid/engine.h](include/simgrid/engine.h)
- [include/simgrid/host.h](include/simgrid/host.h)
- [include/simgrid/s4u/Actor.hpp](include/simgrid/s4u/Actor.hpp)
- [include/simgrid/s4u/Engine.hpp](include/simgrid/s4u/Engine.hpp)
- [include/simgrid/simix.hpp](include/simgrid/simix.hpp)
- [include/xbt/system_error.hpp](include/xbt/system_error.hpp)
- [src/kernel/EngineImpl.cpp](src/kernel/EngineImpl.cpp)
- [src/kernel/EngineImpl.hpp](src/kernel/EngineImpl.hpp)
- [src/kernel/actor/ActorImpl.cpp](src/kernel/actor/ActorImpl.cpp)
- [src/kernel/actor/ActorImpl.hpp](src/kernel/actor/ActorImpl.hpp)
- [src/mc/mc_base.cpp](src/mc/mc_base.cpp)
- [src/mc/mc_forward.hpp](src/mc/mc_forward.hpp)
- [src/mc/mc_global.cpp](src/mc/mc_global.cpp)
- [src/mc/mc_record.cpp](src/mc/mc_record.cpp)
- [src/mc/xbt_intrusiveptr.hpp](src/mc/xbt_intrusiveptr.hpp)
- [src/s4u/s4u_Actor.cpp](src/s4u/s4u_Actor.cpp)
- [src/s4u/s4u_Engine.cpp](src/s4u/s4u_Engine.cpp)

</details>



The SimGrid Actor System provides the foundation for simulating independent execution units (processes or threads) in distributed applications. This system is responsible for creating, scheduling, and managing actor lifecycle, enabling realistic simulation of concurrent processes interacting with simulated resources. 

The Actor System bridges user code with SimGrid's simulation kernel, allowing programmers to implement distributed algorithms that run on the simulated platform. For information about activities that actors can perform (execution, communications, I/O), see [Actor Activities](#3.2).

## Architecture Overview

SimGrid's actor system follows a layered architecture that separates the user-facing API from the internal implementation details. This design enables clean separation of concerns while providing an intuitive interface for simulation developers.

```mermaid
classDiagram
    class Engine {
        +run()
        +create_actor()
        +load_platform()
    }
    
    class s4u_Actor {
        +suspend()
        +resume()
        +join()
        +kill()
        +set_host()
    }
    
    class ActorImpl {
        -context
        -simcall
        -waiting_synchros
        -activities
        +suspend()
        +resume()
        +simcall_handle()
    }
    
    class Context {
        <<interface>>
        +suspend()
        +resume()
        +stop()
    }
    
    class ContextFactory {
        <<interface>>
        +create_context()
        +attach()
        +run_all()
    }
    
    class this_actor {
        <<namespace>>
        +sleep_for()
        +yield()
        +execute()
        +exit()
    }
    
    s4u_Actor --> ActorImpl : references
    Engine --> ActorImpl : manages
    ActorImpl --> Context : uses
    ContextFactory --> Context : creates
    Engine --> ContextFactory : uses
    this_actor --> s4u_Actor : uses current
```

**Key Components:**

1. **s4u::Actor**: The user-facing API for interacting with actors, providing methods to create, control, and synchronize actors.

2. **kernel::actor::ActorImpl**: The internal implementation responsible for managing the execution context, processing simulation calls (simcalls), and handling activities.

3. **Context**: The execution context that represents an actor's control flow, enabling the simulation of concurrent execution.

4. **Engine**: The simulation engine that schedules actors, advances simulation time, and manages resources.

5. **this_actor namespace**: A set of functions that operate on the currently executing actor, similar to thread-local operations.

Sources: [include/simgrid/s4u/Actor.hpp:189-222](), [src/kernel/actor/ActorImpl.hpp:59-118](), [src/s4u/s4u_Actor.cpp:34-42]()

## Actor Lifecycle

Actors in SimGrid go through a well-defined lifecycle, from creation to termination, with various states and transitions in between.

```mermaid
stateDiagram-v2
    [*] --> Created: init()
    Created --> Running: start()
    Running --> Running: yield()
    Running --> Suspended: suspend()
    Suspended --> Running: resume()
    Running --> Sleeping: sleep_for()/sleep_until()
    Sleeping --> Running: wake up when time elapses
    Running --> Waiting: wait for activity completion
    Waiting --> Running: activity completes
    Running --> Terminated: exit()/kill()
    Suspended --> Terminated: kill()
    Sleeping --> Terminated: kill()
    Waiting --> Terminated: kill()
    Terminated --> [*]
    
    note right of Created
        Actor is created but not yet started
    end note
    
    note right of Running
        Actor is executing its code
    end note
    
    note right of Suspended
        Actor is explicitly suspended
    end note
    
    note right of Sleeping
        Actor is sleeping for a specified duration
    end note
    
    note right of Waiting
        Actor is waiting for activity completion
    end note
    
    note right of Terminated
        Actor has completed execution or been killed
    end note
```

### Creation and Initialization

Creating an actor involves several steps:

1. **Initialization**: Create an ActorImpl object with a name, host, and parent ID
2. **Context Creation**: Set up the execution context using the context factory
3. **Association with Host**: Add the actor to its host's actor list
4. **Registration with Engine**: Add the actor to the engine's actor list and run queue

```cpp
ActorPtr Engine::add_actor(const std::string& name, s4u::Host* host, const std::function<void()>& code)
{
    kernel::actor::ActorImpl* actor = kernel::actor::simcall_answered([&name, host, &code] {
        auto actor = kernel::actor::ActorImpl::self()->init(name, host);
        actor->start(code);
        return actor;
    });
    return actor->get_iface();
}
```

Sources: [src/s4u/s4u_Engine.cpp:256-269](), [src/kernel/actor/ActorImpl.cpp:429-465]()

### Execution and Scheduling

Actors in SimGrid are cooperatively scheduled, meaning they voluntarily yield control back to the simulator. The execution follows these principles:

1. The simulation engine maintains a list of actors to run
2. Actors are executed one by one (or in parallel if the context implementation supports it)
3. When an actor yields or blocks, control returns to the simulation engine
4. The engine handles any pending events, advances simulation time, and schedules the next actor to run

This cooperative approach allows SimGrid to simulate concurrent execution in a deterministic manner, which is crucial for reproducible simulations.

Sources: [src/kernel/EngineImpl.cpp:412-423](), [src/kernel/actor/ActorImpl.cpp:258-295]()

### Termination and Cleanup

When an actor completes its execution or is killed, several cleanup steps occur:

1. **Exit**: The actor sets the `wannadie` flag, cancels any pending activities, and throws a `ForcefulKillException`
2. **Cleanup from Self**: Called in the actor's context to handle termination callbacks and cancel activities
3. **Cleanup from Kernel**: Called in the maestro (simulation main thread) context to remove the actor from lists and trigger termination signals

Actors can be automatically restarted when their host reboots, and daemon actors are terminated when all non-daemon actors finish.

Sources: [src/kernel/actor/ActorImpl.cpp:145-188](), [src/kernel/actor/ActorImpl.cpp:190-212]()

## Actor Communication and Synchronization

Actors in SimGrid can communicate and synchronize using various mechanisms:

### Inter-Actor Communication

```mermaid
sequenceDiagram
    participant Actor1 as "Actor 1"
    participant Mailbox as "Mailbox"
    participant Actor2 as "Actor 2"
    
    Actor1->>Mailbox: put() 
    Note over Mailbox: Message pending
    Actor2->>Mailbox: get()
    Mailbox-->>Actor2: Message received
    
    Actor1->>Mailbox: async_put()
    Note over Actor1,Mailbox: Actor 1 continues execution
    Note over Mailbox: Message pending
    Actor2->>Mailbox: get()
    Mailbox-->>Actor2: Message received
```

Communication between actors is primarily achieved through mailboxes, which enable asynchronous message passing. This follows the SimGrid communication paradigm where actors exchange messages through named mailboxes.

### Synchronization Mechanisms

Actors can synchronize using:

1. **Join**: Wait for another actor to complete
2. **Mutex**: Mutually exclusive access to a resource
3. **Condition Variable**: Wait for a condition to be satisfied
4. **Barrier**: Synchronize a group of actors at a specific point
5. **Semaphore**: Control access to a limited number of resources

These synchronization primitives are built on top of the same activity system used for communication and execution, providing a consistent interface for all actor operations.

Sources: [src/s4u/s4u_Actor.cpp:113-135](), [include/simgrid/s4u/Actor.hpp:113-147]()

## Actor Implementation Details

### Context Management

The context represents the execution state of an actor and is responsible for saving and restoring the actor's execution environment when it is suspended or resumed. SimGrid provides several context implementations:

| Context Type | Description | Pros | Cons |
|--------------|-------------|------|------|
| Raw | Lightweight context implementation specific to SimGrid | High performance | Platform-specific |
| Boost | Implementation using Boost.Context | Good performance, portability | Dependency on Boost |
| Thread | Implementation using OS threads | Maximum compatibility | Lower performance |

The context factory creates the appropriate context based on configuration and platform capabilities. The actual implementation used can be set using the `--cfg=contexts/factory:` command-line parameter.

Sources: [src/kernel/EngineImpl.cpp:51-73](), [src/kernel/EngineImpl.cpp:219-267]()

### Simcall Mechanism

The simcall mechanism is at the heart of actor interaction with the simulation kernel. It allows actors to:

1. Request operations that involve simulation state changes
2. Block and be awakened by the kernel when operations complete
3. Maintain simulation state consistency and determinism

```mermaid
sequenceDiagram
    participant Actor
    participant ActorImpl
    participant Engine
    participant Resource
    
    Actor->>+ActorImpl: Request operation
    ActorImpl->>+Engine: Issue simcall
    Note over ActorImpl: Actor is suspended
    Engine->>Resource: Process operation
    Resource-->>Engine: Operation result/status
    Engine->>-ActorImpl: Answer simcall
    Note over ActorImpl: Actor is resumed
    ActorImpl-->>-Actor: Return result
```

When an actor issues a simcall, it is suspended and control returns to the simulation engine. The engine processes the simcall, potentially advancing simulation time, before resuming the actor with the operation result.

Sources: [src/kernel/actor/ActorImpl.cpp:521-539](), [src/s4u/s4u_Actor.cpp:221-237]()

### Reference Counting and Memory Management

SimGrid uses reference counting to manage actor memory. Key aspects include:

1. **Intrusive Reference Counting**: Actors maintain their own reference count
2. **Actor Pointers**: `ActorPtr` is a reference-counted pointer to an actor
3. **Ownership Semantics**: Various components can hold references to actors, and the actor is deleted when the last reference is released

This approach simplifies memory management and ensures actors are properly cleaned up when no longer needed, even in complex scenarios like actor migration or termination.

Sources: [src/s4u/s4u_Actor.cpp:98-109](), [src/kernel/actor/ActorImpl.hpp:119-147]()

## Integration with SimGrid Architecture

The Actor System is tightly integrated with other SimGrid components, forming the backbone of the simulation framework.

```mermaid
graph TD
    subgraph "User Code"
        UserCode["User Application Code"]
    end
    
    subgraph "S4U API"
        Actor["s4u::Actor"]
        Host["s4u::Host"]
        Engine["s4u::Engine"]
        Activity["s4u::Activity"]
    end
    
    subgraph "Kernel"
        ActorImpl["kernel::actor::ActorImpl"]
        Context["Context"]
        EngineImpl["kernel::EngineImpl"]
        ActivityImpl["kernel::activity::ActivityImpl"]
        ResourceModel["kernel::resource::Model"]
    end
    
    UserCode --> Actor
    UserCode --> Host
    UserCode --> Engine
    UserCode --> Activity
    
    Actor --> ActorImpl
    Host --> HostImpl["kernel::resource::HostImpl"]
    Engine --> EngineImpl
    Activity --> ActivityImpl
    
    ActorImpl --> Context
    ActorImpl --> ActivityImpl
    EngineImpl --> ActorImpl
    EngineImpl --> ResourceModel
    HostImpl --> ResourceModel
```

### Role in Simulation Loop

The Actor System plays a central role in the simulation loop:

1. The simulation engine schedules actors to run
2. Actors execute until they yield or block on a simcall
3. The engine processes any completed activities, potentially waking blocked actors
4. The engine advances simulation time to the next event
5. The process repeats until the simulation ends

This approach ensures that simulation time advances only when necessary, making the simulation efficient and accurate.

### Interaction with Resources

Actors interact with simulated resources through activities:

1. **Execution**: Uses CPU resources for computation
2. **Communication**: Uses network resources for data transfer
3. **I/O**: Uses disk resources for storage operations

These activities are scheduled and executed by the resource models based on resource availability and contention, affecting the timing of actor operations.

Sources: [src/kernel/EngineImpl.cpp:526-627](), [src/s4u/s4u_Actor.cpp:376-426]()

## Best Practices and Common Patterns

### Creating and Managing Actors

```cpp
// Create an actor with a lambda function
Engine::add_actor("worker", host, []() {
    // Actor code
    this_actor::execute(1e9); // Compute 1 Gflop
    this_actor::sleep_for(10); // Sleep for 10 seconds
});

// Create an actor with a class method
class Worker {
public:
    void operator()() {
        // Actor code
    }
};
Engine::add_actor("worker", host, Worker());

// Join an actor
actor->join(); // Wait indefinitely
actor->join(timeout); // Wait with timeout
```

### Actor Communication

```cpp
// Sender
auto mailbox = Mailbox::by_name("messages");
mailbox->put(data, size);

// Receiver
auto mailbox = Mailbox::by_name("messages");
void* data = mailbox->get();
```

### Error Handling

Actors can use standard C++ exception handling:

```cpp
try {
    // Actor code that might throw
    mailbox->get();
} catch (const TimeoutException& e) {
    // Handle timeout
} catch (const HostFailureException& e) {
    // Handle host failure
}
```

Sources: [include/simgrid/s4u/Actor.hpp:292-315](), [src/s4u/s4u_Actor.cpp:447-491]()

## Conclusion

The SimGrid Actor System provides a powerful and flexible framework for simulating concurrent processes in distributed systems. By separating the user-facing API from the implementation details, it offers an intuitive interface while maintaining simulation efficiency and accuracy.

Understanding the Actor System's architecture, lifecycle, and integration with other SimGrid components is essential for developing effective simulations and correctly interpreting simulation results.

---

# Page: Actor Implementation

# Actor Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/simgrid/actor.h](include/simgrid/actor.h)
- [include/simgrid/engine.h](include/simgrid/engine.h)
- [include/simgrid/host.h](include/simgrid/host.h)
- [include/simgrid/s4u/Actor.hpp](include/simgrid/s4u/Actor.hpp)
- [include/simgrid/s4u/Engine.hpp](include/simgrid/s4u/Engine.hpp)
- [include/simgrid/simix.hpp](include/simgrid/simix.hpp)
- [include/xbt/parmap.h](include/xbt/parmap.h)
- [src/kernel/EngineImpl.cpp](src/kernel/EngineImpl.cpp)
- [src/kernel/EngineImpl.hpp](src/kernel/EngineImpl.hpp)
- [src/kernel/actor/ActorImpl.cpp](src/kernel/actor/ActorImpl.cpp)
- [src/kernel/actor/ActorImpl.hpp](src/kernel/actor/ActorImpl.hpp)
- [src/s4u/s4u_Actor.cpp](src/s4u/s4u_Actor.cpp)
- [src/s4u/s4u_Engine.cpp](src/s4u/s4u_Engine.cpp)

</details>



This page documents the implementation of actors within the SimGrid framework. Actors are the primary computational entities in SimGrid that execute code, perform activities (like computations and communications), and interact with simulated resources. This page focuses on the internal implementation details of the actor system, including the actor lifecycle, execution model, and interactions with the simulation kernel.

## Architecture Overview

The actor system in SimGrid follows a layered architecture with a clear separation between the user-facing API and the internal implementation:

```mermaid
classDiagram
    class "s4u::Actor" {
        +self(): Actor*
        +get_host(): Host*
        +suspend()
        +resume()
        +join()
        +kill()
        +daemonize()
        -pimpl_: ActorImpl*
    }
    
    class "kernel::actor::ActorImpl" {
        +self(): ActorImpl*
        +start(): ActorImpl*
        +suspend()
        +resume()
        +exit()
        +yield()
        -context_: Context*
        -activities_: set<ActivityImplPtr>
        -waiting_synchros_: vector<ActivityImplPtr>
        -simcall_: Simcall
    }
    
    class "context::Context" {
        <<interface>>
        +suspend()
        +resume()
        +stop()
    }
    
    class "Engine" {
        +add_actor()
        +run()
        -actors_to_run_: vector<ActorImpl*>
    }
    
    "s4u::Actor" --> "kernel::actor::ActorImpl" : contains
    "kernel::actor::ActorImpl" --> "context::Context" : uses
    "Engine" --> "kernel::actor::ActorImpl" : manages
```

Sources: [include/simgrid/s4u/Actor.hpp:189-462](), [src/kernel/actor/ActorImpl.hpp:59-185]()

### Key Components

1. **s4u::Actor** - The public API class that users interact with
2. **kernel::actor::ActorImpl** - The internal implementation that manages actor state
3. **context::Context** - An abstraction for the execution context (stack, state)
4. **Engine** - The simulation engine that schedules and manages actors

## Actor Creation and Lifecycle

Actors in SimGrid follow a defined lifecycle from creation to termination:

```mermaid
stateDiagram-v2
    [*] --> Created: init()
    Created --> Running: start(code)
    Running --> Suspended: suspend()
    Suspended --> Running: resume()
    Running --> Sleeping: sleep_for()/sleep_until()
    Sleeping --> Running: wake up
    Running --> Terminated: exit()/kill()
    Suspended --> Terminated: kill()
    Sleeping --> Terminated: kill()
    Terminated --> [*]
```

Sources: [src/s4u/s4u_Actor.cpp:45-118](), [src/kernel/actor/ActorImpl.cpp:412-239]()

### Creation Process

The actor creation process involves several steps:

1. **Initialization**: Create an ActorImpl and associate it with a host
2. **Code Assignment**: Provide the function the actor will execute
3. **Context Creation**: Set up the execution context
4. **Registration**: Register with the simulation engine

```cpp
// Creation pattern
ActorPtr actor = Actor::init(name, host);   // Initialize actor structure
actor->set_stacksize(size);                // Optional: set stack size
actor->start(code);                        // Start actor with given code
```

Sources: [src/s4u/s4u_Actor.cpp:54-95](), [src/kernel/actor/ActorImpl.cpp:429-465]()

### Key Creation Methods

- `s4u::Actor::init()`: Creates a new actor without starting it
- `s4u::Actor::start()`: Starts a previously initialized actor
- `s4u::Engine::add_actor()`: Creates and starts an actor in one step

## Execution Model

SimGrid uses cooperative multitasking for actor execution:

```mermaid
sequenceDiagram
    participant Engine
    participant Maestro
    participant ActorA
    participant ActorB
    
    Engine->>Maestro: Start simulation
    
    loop Simulation Loop
        Maestro->>ActorA: Schedule
        ActorA->>ActorA: Execute
        ActorA->>Maestro: Yield (simcall)
        
        Maestro->>ActorB: Schedule
        ActorB->>ActorB: Execute
        ActorB->>Maestro: Yield (simcall)
        
        Maestro->>Engine: Advance simulation time
    end
```

Sources: [src/kernel/actor/ActorImpl.cpp:258-295](), [src/kernel/EngineImpl.cpp:401-424]()

### Context System

SimGrid supports multiple context implementations:

1. **Raw Contexts**: Custom stack management (high performance)
2. **Boost Contexts**: Uses Boost.Context library
3. **Thread Contexts**: Uses operating system threads

The context implementation is selected at compile-time or runtime (via configuration).

Sources: [src/kernel/EngineImpl.cpp:51-77]()

### Maestro

The "maestro" is a special actor that orchestrates the simulation:

- It's not a regular actor (doesn't execute user code)
- It schedules other actors and processes their simcalls
- It manages simulation time advancement

Sources: [src/kernel/actor/ActorImpl.cpp:505-519]()

## Actor State Management

Actors can be in various states throughout their lifetime:

### Running

The default state where an actor is actively executing its code.

### Suspended

An actor can be suspended, stopping its execution until explicitly resumed:

```cpp
// Suspending an actor
actor->suspend();

// Resuming a suspended actor
actor->resume();
```

When suspended:
- The actor remains in memory but doesn't execute
- All its activities (comms, execs) are also suspended

Sources: [src/kernel/actor/ActorImpl.cpp:330-364]()

### Sleeping

Actors can sleep for a specified duration or until a specific time:

```cpp
// Sleep for 10 seconds
this_actor::sleep_for(10);

// Sleep until simulation time reaches 100
this_actor::sleep_until(100);
```

While sleeping, the actor is blocked until the specified time elapses.

Sources: [src/s4u/s4u_Actor.cpp:324-374]()

### Terminated

An actor can terminate in several ways:

- Natural termination (code completes)
- Explicit exit call (`this_actor::exit()`)
- External termination (`actor->kill()`)
- Host failure (when the host powers off)

Upon termination, the actor:
- Executes its on_exit callbacks
- Cancels ongoing activities
- Gets removed from the simulation

Sources: [src/kernel/actor/ActorImpl.cpp:145-188](), [src/kernel/actor/ActorImpl.cpp:189-212]()

## Actor Implementation Internals

### Core Data Structures

The `ActorImpl` class contains several important fields:

```mermaid
classDiagram
    class "ActorImpl" {
        -name_: string
        -pid_: aid_t
        -host_: s4u::Host*
        -context_: Context*
        -activities_: set<ActivityImplPtr>
        -waiting_synchros_: vector<ActivityImplPtr>
        -simcall_: Simcall
        -on_exit: vector<function>
        -suspended_: bool
        -iwannadie_: bool
        -daemon_: bool
    }
```

Sources: [src/kernel/actor/ActorImpl.hpp:59-118]()

### Simcalls

Simcalls are the mechanism through which actors communicate with the simulation kernel:

1. Actor issues a simcall (e.g., execute, communicate)
2. Actor yields control to the maestro
3. Maestro processes the simcall and updates the simulation state
4. Actor regains control when the simcall is completed

This is how actors interact with simulated resources and other actors.

Sources: [src/kernel/actor/ActorImpl.cpp:521-539](), [src/kernel/EngineImpl.cpp:667-681]()

### Activities

Actors perform work through activities:

- **Execution**: CPU computations
- **Communication**: Message passing
- **I/O**: Disk operations
- **Sleep**: Time delays

Activities are tracked in two collections:
- `activities_`: All activities created by the actor
- `waiting_synchros_`: Activities the actor is currently blocked on

Sources: [src/kernel/actor/ActorImpl.hpp:107-110]()

## Engine Integration

The simulation engine manages actors through several key mechanisms:

### Actor Lists

The engine maintains several actor lists:
- `actor_list_`: All actors in the simulation
- `actors_to_run_`: Actors ready to execute
- `actors_that_ran_`: Actors that executed in the last round
- `daemons_`: Actors marked as daemons

Sources: [src/kernel/EngineImpl.hpp:43-50]()

### Scheduling Loop

The main simulation loop:

1. Execute all actors in `actors_to_run_`
2. Process simcalls from actors
3. Handle completed activities
4. Advance simulation time
5. Repeat until simulation completes

Sources: [src/kernel/EngineImpl.cpp:629-686]()

### Actor Registration and Management

The engine provides methods to manage actors:
- `add_actor()`: Register a new actor
- `add_actor_to_run_list()`: Schedule an actor to run
- `remove_actor()`: Remove an actor from the simulation

Sources: [src/kernel/EngineImpl.cpp:425-462]()

## Memory Management and Reference Counting

SimGrid uses reference counting for actor memory management:

```mermaid
flowchart TD
    A["Actor Creation\n(refcount=1)"] --> B["Actor Registered\nin Engine\n(refcount++)"]
    B --> C["Actor Referenced\nby Activities\n(refcount++)"]
    C --> D["Activity Completes\n(refcount--)"]
    D --> E["Actor Terminates\n(refcount--)"]
    E --> F["Engine Removes\nReference\n(refcount--)"]
    F --> G{"refcount == 0?"}
    G -->|Yes| H["Delete Actor"]
    G -->|No| I["Actor Still\nReferenced"]
```

Sources: [src/s4u/s4u_Actor.cpp:98-109](), [src/kernel/actor/ActorImpl.hpp:120-146]()

### Implementation

The reference counting is implemented using atomic operations for thread safety:

```cpp
friend void intrusive_ptr_add_ref(ActorImpl* actor) {
    actor->refcount_.fetch_add(1, std::memory_order_acq_rel);
}

friend void intrusive_ptr_release(ActorImpl* actor) {
    if (actor->refcount_.fetch_sub(1, std::memory_order_release) == 1) {
        std::atomic_thread_fence(std::memory_order_acquire);
        delete actor;
    }
}
```

Sources: [src/kernel/actor/ActorImpl.hpp:125-145]()

## Signals and Callbacks

SimGrid provides a comprehensive callback system for actor events:

### Actor Lifecycle Callbacks

```mermaid
flowchart LR
    A["on_creation"] --> B["on_suspend/\non_resume"]
    B --> C["on_sleep/\non_wake_up"]
    C --> D["on_host_change"]
    D --> E["on_termination"]
    E --> F["on_destruction"]
```

Sources: [include/simgrid/s4u/Actor.hpp:223-238](), [src/s4u/s4u_Actor.cpp:35-42]()

### On-Exit Callbacks

Actors can register callbacks to be executed when they terminate:

```cpp
void Actor::on_exit(const std::function<void(bool failed)>& fun) const
```

These callbacks are executed:
- When the actor terminates normally (failed = false)
- When the actor is killed or fails (failed = true)

Sources: [include/simgrid/s4u/Actor.hpp:383-399](), [src/s4u/s4u_Actor.cpp:156-160]()

## Special Actor Types

### Daemon Actors

Actors can be marked as daemons:

```cpp
actor->daemonize();
```

Daemon actors are automatically terminated when all non-daemon actors finish.

Sources: [src/kernel/actor/ActorImpl.cpp:297-305]()

### Auto-Restart Actors

Actors can be configured to automatically restart when their host reboots:

```cpp
actor->set_auto_restart(true);
```

The actor state is preserved across reboots, including properties and on_exit functions.

Sources: [src/s4u/s4u_Actor.cpp:137-155]()

## This Actor Namespace

The `this_actor` namespace provides functions that operate on the currently executing actor:

```mermaid
classDiagram
    class "this_actor" {
        +get_pid(): aid_t
        +get_name(): string
        +get_host(): Host*
        +sleep_for(duration)
        +sleep_until(time)
        +execute(flops)
        +yield()
        +exit()
        +on_exit(function)
    }
```

These functions allow an actor to manipulate its own state and perform activities.

Sources: [include/simgrid/s4u/Actor.hpp:27-170](), [src/s4u/s4u_Actor.cpp:308-492]()

## C Interface

SimGrid provides a C interface to the actor system via functions prefixed with `sg_actor_`:

```cpp
// Creating an actor in C
sg_actor_t actor = sg_actor_init("name", host);
sg_actor_start(actor, function, argc, argv);

// Actor operations
sg_actor_suspend(actor);
sg_actor_resume(actor);
sg_actor_kill(actor);
```

Sources: [include/simgrid/actor.h:15-111](), [src/s4u/s4u_Actor.cpp:498-871]()

This interface provides C programs access to the same functionality available in the C++ API.

---

# Page: Actor Activities

# Actor Activities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/simgrid/mailbox.h](include/simgrid/mailbox.h)
- [include/simgrid/s4u/Activity.hpp](include/simgrid/s4u/Activity.hpp)
- [include/simgrid/s4u/Comm.hpp](include/simgrid/s4u/Comm.hpp)
- [include/simgrid/s4u/Exec.hpp](include/simgrid/s4u/Exec.hpp)
- [include/simgrid/s4u/Io.hpp](include/simgrid/s4u/Io.hpp)
- [include/simgrid/s4u/Mailbox.hpp](include/simgrid/s4u/Mailbox.hpp)
- [include/xbt/parmap.h](include/xbt/parmap.h)
- [src/kernel/activity/ActivityImpl.cpp](src/kernel/activity/ActivityImpl.cpp)
- [src/kernel/activity/ActivityImpl.hpp](src/kernel/activity/ActivityImpl.hpp)
- [src/kernel/activity/CommImpl.cpp](src/kernel/activity/CommImpl.cpp)
- [src/kernel/activity/CommImpl.hpp](src/kernel/activity/CommImpl.hpp)
- [src/kernel/activity/ExecImpl.cpp](src/kernel/activity/ExecImpl.cpp)
- [src/kernel/activity/ExecImpl.hpp](src/kernel/activity/ExecImpl.hpp)
- [src/kernel/activity/IoImpl.cpp](src/kernel/activity/IoImpl.cpp)
- [src/kernel/activity/IoImpl.hpp](src/kernel/activity/IoImpl.hpp)
- [src/kernel/activity/MailboxImpl.cpp](src/kernel/activity/MailboxImpl.cpp)
- [src/kernel/activity/MailboxImpl.hpp](src/kernel/activity/MailboxImpl.hpp)
- [src/kernel/activity/SleepImpl.cpp](src/kernel/activity/SleepImpl.cpp)
- [src/kernel/activity/SleepImpl.hpp](src/kernel/activity/SleepImpl.hpp)
- [src/s4u/s4u_Activity.cpp](src/s4u/s4u_Activity.cpp)
- [src/s4u/s4u_Comm.cpp](src/s4u/s4u_Comm.cpp)
- [src/s4u/s4u_Exec.cpp](src/s4u/s4u_Exec.cpp)
- [src/s4u/s4u_Io.cpp](src/s4u/s4u_Io.cpp)
- [src/s4u/s4u_Mailbox.cpp](src/s4u/s4u_Mailbox.cpp)

</details>



This page documents the core activities that actors can perform in SimGrid simulations. Activities represent time-consuming operations that actors initiate in the simulated world, such as computations, communications, I/O operations, and sleep periods. This page focuses on the activity system implementation and API, not on how to use SimGrid as a simulator (for that, see page [SimGrid Overview](#1)).

## Activity System Architecture

The SimGrid activity system provides a unified way to represent and handle different types of time-consuming operations in simulations. Activities follow a common lifecycle pattern while providing specialized functionality for each activity type.

```mermaid
classDiagram
    class Activity {
        <<abstract>>
        +State state
        +start()
        +wait()
        +wait_for(timeout)
        +test()
        +cancel()
        +suspend()
        +resume()
        +is_assigned()
        +get_remaining()
    }
    
    class Comm {
        +set_source(host)
        +set_destination(host)
        +set_mailbox(mailbox)
        +set_payload_size(bytes)
        +set_rate(rate)
        +get_sender()
        +get_receiver()
    }
    
    class Exec {
        +set_host(host)
        +set_hosts(hosts)
        +set_flops_amount(flops)
        +set_priority(priority)
        +set_bound(bound)
        +set_thread_count(count)
        +is_parallel()
    }
    
    class Io {
        +set_disk(disk)
        +set_size(size)
        +set_op_type(type)
        +set_priority(priority)
        +set_source(host, disk)
        +set_destination(host, disk)
    }
    
    Activity <|-- Comm
    Activity <|-- Exec
    Activity <|-- Io
    
    class ActivityImpl {
        <<abstract>>
        +State state
        +start()
        +wait_for()
        +test()
        +cancel()
        +finish()
        +suspend()
        +resume()
        +get_remaining()
    }
    
    class CommImpl {
        +start()
        +wait_for()
        +suspend()
        +resume()
        +cancel()
        +finish()
    }
    
    class ExecImpl {
        +start()
        +finish()
        +migrate()
    }
    
    class IoImpl {
        +start()
        +finish()
    }
    
    ActivityImpl <|-- CommImpl
    ActivityImpl <|-- ExecImpl
    ActivityImpl <|-- IoImpl
    
    Activity --> ActivityImpl : uses
    Comm --> CommImpl : uses
    Exec --> ExecImpl : uses
    Io --> IoImpl : uses
```

Sources: [include/simgrid/s4u/Activity.hpp:32-240](), [include/simgrid/s4u/Comm.hpp:16-171](), [include/simgrid/s4u/Exec.hpp:31-95](), [include/simgrid/s4u/Io.hpp:20-58](), [src/kernel/activity/ActivityImpl.hpp:25-137](), [src/kernel/activity/CommImpl.hpp:17-90](), [src/kernel/activity/ExecImpl.hpp:17-52](), [src/kernel/activity/IoImpl.hpp:14-44]()

## Activity Lifecycle

All activities follow a common state machine, regardless of their specific type. The activity lifecycle is managed through the base `Activity` class and its kernel implementation counterpart `ActivityImpl`.

```mermaid
stateDiagram-v2
    [*] --> INITED: Creation
    INITED --> STARTING: start() called
    STARTING --> STARTED: resources assigned
    STARTING --> STARTING: veto if resources/dependencies not ready
    STARTED --> RUNNING: do_start() executed
    RUNNING --> FAILED: host/network failure
    RUNNING --> CANCELED: cancel() called
    RUNNING --> FINISHED: operation completed
    FINISHED --> [*]
    FAILED --> [*]
    CANCELED --> [*]
```

Sources: [include/simgrid/s4u/Activity.hpp:53-53](), [include/simgrid/s4u/Activity.hpp:123-136](), [src/kernel/activity/ActivityImpl.hpp:22-23](), [src/s4u/s4u_Activity.cpp:136-167]()

### State Management

Activities go through various states during their lifecycle:

- **INITED**: Initial state after creation
- **STARTING**: Start requested but dependencies or resources not yet ready
- **STARTED**: Activity has been started
- **RUNNING**: Activity is currently executing
- **FINISHED**: Activity completed successfully
- **FAILED**: Activity failed due to resource failure
- **CANCELED**: Activity was explicitly canceled

Activities can be explicitly requested to:
- **start()**: Begins the activity execution
- **wait()**: Blocks until the activity completes
- **wait_for(timeout)**: Blocks with a timeout
- **test()**: Non-blocking check if the activity is complete
- **cancel()**: Terminates the activity prematurely
- **suspend()**: Temporarily pauses the activity
- **resume()**: Continues a suspended activity

Sources: [include/simgrid/s4u/Activity.hpp:162-204](), [src/s4u/s4u_Activity.cpp:38-167]()

## Communication Activities (Comm)

Communications represent data exchanges between actors or hosts. They can be synchronous (blocking) or asynchronous.

```mermaid
graph TD
    subgraph "Communication Flow"
        Act1["Actor 1"] -- "send()" --> MB["Mailbox"]
        MB -- "receive()" --> Act2["Actor 2"]
    end
    
    subgraph "Communication Implementation"
        CommAPI["Comm (API)"] --> CommImpl["CommImpl (Kernel)"]
        CommImpl --> NetworkModel["Network Model"]
        NetworkModel --> Action["Resource Action"]
    end
    
    subgraph "Communication Types"
        SyncComm["Synchronous Communication"] --> |"put()"|Mailbox
        AsyncComm["Asynchronous Communication"] --> |"put_async()"|Mailbox
        DirectComm["Direct Host-to-Host"] --> |"sendto()"|Network
    end
```

Sources: [include/simgrid/s4u/Comm.hpp:16-171](), [src/s4u/s4u_Comm.cpp:24-531](), [src/kernel/activity/CommImpl.cpp:25-492]()

### Mailbox-based Communications

The most common way to communicate is through mailboxes, which are rendez-vous points identified by a unique name:

- **put/get**: Synchronous send/receive operations that block until completion
- **put_async/get_async**: Asynchronous operations that return a `Comm` object to track progress
- **put_init/get_init**: Create communications without starting them

```mermaid
sequenceDiagram
    participant Sender
    participant Mailbox
    participant Receiver
    
    Note over Sender,Receiver: Synchronous Communication
    Sender->>Mailbox: put(data, size)
    Receiver->>Mailbox: get()
    Mailbox->>Receiver: return data
    Mailbox->>Sender: unblock
    
    Note over Sender,Receiver: Asynchronous Communication
    Sender->>Mailbox: put_async(data, size)
    Sender->>Sender: continue execution
    Receiver->>Mailbox: get_async()
    Receiver->>Receiver: continue execution
    Receiver->>Receiver: comm.wait()
```

Sources: [include/simgrid/s4u/Mailbox.hpp:91-167](), [src/s4u/s4u_Mailbox.cpp:87-161](), [src/kernel/activity/MailboxImpl.cpp:24-163]()

### Direct Host-to-Host Communications

SimGrid also allows direct host-to-host communications without using mailboxes:

```cpp
// Direct communication between hosts
Comm::sendto_async(host1, host2, message_size);
Comm::sendto(host1, host2, message_size); // Blocking version
```

Sources: [include/simgrid/s4u/Comm.hpp:88-92](), [src/s4u/s4u_Comm.cpp:192-217]()

## Execution Activities (Exec)

Execution activities simulate CPU-bound computations on hosts.

```mermaid
graph TD
    subgraph "Execution Types"
        Sequential["Sequential Execution"] --> |"single host"|Host1["Host"]
        Parallel["Parallel Execution"] --> |"multiple hosts"|HostGroup["Host Group"]
    end
    
    subgraph "Execution Properties"
        FLOPS["Computation Size (FLOPS)"]
        Priority["Priority"]
        Bound["Speed Bound"]
        ThreadCount["Thread Count"]
    end
    
    subgraph "Execution Implementation"
        ExecAPI["Exec (API)"] --> ExecImpl["ExecImpl (Kernel)"]
        ExecImpl --> CPUModel["CPU Model"]
        CPUModel --> Action["Resource Action"]
    end
    
    FLOPS --> ExecAPI
    Priority --> ExecAPI
    Bound --> ExecAPI
    ThreadCount --> ExecAPI
```

Sources: [include/simgrid/s4u/Exec.hpp:31-95](), [src/s4u/s4u_Exec.cpp:66-345](), [src/kernel/activity/ExecImpl.cpp:22-228]()

### Sequential Execution

Sequential executions represent computations on a single host:

```cpp
// Create and start a sequential execution
Exec::init()->set_host(host)->set_flops_amount(1e9)->start();
```

Key properties:
- **Flops amount**: The computational size in floating-point operations
- **Priority**: Relative priority compared to other executions (default: 1.0)
- **Bound**: Maximum execution speed, regardless of the host's capacity
- **Thread count**: Number of threads for multithreaded execution on a single host

Sources: [src/s4u/s4u_Exec.cpp:102-171](), [src/kernel/activity/ExecImpl.cpp:69-104]()

### Parallel Execution

Parallel executions span multiple hosts, simulating distributed computations:

```cpp
// Create and start a parallel execution
Exec::init()
    ->set_hosts({host1, host2, host3})
    ->set_flops_amounts({1e9, 2e9, 3e9})
    ->set_bytes_amounts({/* communication matrix */})
    ->start();
```

Parallel executions include both computation and communication components.

Sources: [src/s4u/s4u_Exec.cpp:141-161](), [src/kernel/activity/ExecImpl.cpp:50-67]()

## I/O Activities (Io)

I/O activities simulate disk operations (reads and writes) and data streaming between hosts.

```mermaid
graph TD
    subgraph "I/O Types"
        LocalIO["Local I/O"] --> |"read/write"|Disk
        StreamIO["Streaming I/O"] --> |"transfer"|RemoteDisk["Remote Disk"]
    end
    
    subgraph "I/O Properties"
        Size["I/O Size (bytes)"]
        OpType["Operation Type (READ/WRITE)"]
        Priority["Priority"]
    end
    
    subgraph "I/O Implementation"
        IoAPI["Io (API)"] --> IoImpl["IoImpl (Kernel)"]
        IoImpl --> DiskModel["Disk Model"]
        DiskModel --> Action["Resource Action"]
    end
    
    Size --> IoAPI
    OpType --> IoAPI
    Priority --> IoAPI
```

Sources: [include/simgrid/s4u/Io.hpp:20-58](), [src/s4u/s4u_Io.cpp:64-235](), [src/kernel/activity/IoImpl.cpp:17-170]()

### Local I/O Operations

Local I/O operations simulate reads and writes on a disk:

```cpp
// Create and start a local I/O operation
Io::init()->set_disk(disk)->set_size(1e6)->set_op_type(Io::OpType::READ)->start();
```

Sources: [src/s4u/s4u_Io.cpp:132-204](), [src/kernel/activity/IoImpl.cpp:77-105]()

### Streaming I/O Operations

SimGrid also supports streaming I/O between hosts, simulating data transfers between disks on different hosts:

```cpp
// Create and start a streaming I/O operation
Io::streamto_async(host1, disk1, host2, disk2, 1e6);
```

Sources: [src/s4u/s4u_Io.cpp:75-94](), [src/kernel/activity/IoImpl.cpp:77-105]()

## Sleep Activity

Sleep activities represent an actor sleeping for a specified duration.

```mermaid
graph TD
    subgraph "Sleep Properties"
        Duration["Sleep Duration"]
        Host["Associated Host"]
    end
    
    subgraph "Sleep Implementation"
        SleepAPI["actor->sleep_for()"] --> SleepImpl["SleepImpl (Kernel)"]
        SleepImpl --> CPUModel["CPU Model"]
        CPUModel --> Action["Resource Action"]
    end
    
    Duration --> SleepAPI
    Host --> SleepAPI
```

Sources: [src/kernel/activity/SleepImpl.cpp:15-64](), [src/kernel/activity/SleepImpl.hpp:13-25]()

## Activity Implementation Architecture

Activities in SimGrid follow a two-layer architecture with a separation between the user-facing API and the kernel implementation.

```mermaid
graph TB
    subgraph "User Space (S4U API)"
        Activity["Activity"]
        Comm["Comm"]
        Exec["Exec"]
        Io["Io"]
    end
    
    subgraph "Kernel Space"
        ActivityImpl["ActivityImpl"]
        CommImpl["CommImpl"]
        ExecImpl["ExecImpl"]
        IoImpl["IoImpl"]
        SleepImpl["SleepImpl"]
    end
    
    subgraph "Resource Models"
        NetworkModel["Network Model"]
        CPUModel["CPU Model"]
        DiskModel["Disk Model"]
    end
    
    Activity --> ActivityImpl
    Comm --> CommImpl
    Exec --> ExecImpl
    Io --> IoImpl
    
    CommImpl --> NetworkModel
    ExecImpl --> CPUModel
    IoImpl --> DiskModel
    SleepImpl --> CPUModel
    
    NetworkModel --> Action1["Network Action"]
    CPUModel --> Action2["CPU Action"]
    DiskModel --> Action3["Disk Action"]
```

Sources: [include/simgrid/s4u/Activity.hpp:210-240](), [src/kernel/activity/ActivityImpl.cpp:24-262](), [src/kernel/activity/CommImpl.cpp:25-492](), [src/kernel/activity/ExecImpl.cpp:22-228](), [src/kernel/activity/IoImpl.cpp:17-170]()

### API to Kernel Binding

The user-facing API (S4U) provides a clean interface for users, while the kernel implementation handles the low-level details:

- **S4U API**: Provides high-level methods, type safety, and exception handling
- **Kernel Implementation**: Interacts with resource models, manages simulation events, and handles activity state transitions

Key interactions:
1. User creates an activity through the S4U API
2. API forwards the request to the kernel implementation
3. Kernel implementation schedules the activity with the appropriate resource model
4. Resource model creates an action that consumes the resource
5. Action completion triggers activity state update and unblocks waiting actors

Sources: [src/s4u/s4u_Comm.cpp:359-486](), [src/s4u/s4u_Exec.cpp:82-100](), [src/s4u/s4u_Io.cpp:132-148]()

## Activity Dependency System

Activities can have dependencies on other activities, creating a directed acyclic graph (DAG) of tasks.

```mermaid
graph LR
    A["Activity A"] --> B["Activity B"]
    A --> C["Activity C"]
    B --> D["Activity D"]
    C --> D
    
    subgraph "Dependency Management"
        direction TB
        Add["add_successor()"] --> Dep["dependencies_"]
        Dep --> IsSolved["dependencies_solved()"]
        IsSolved --> Start["start()"]
        Finish["completion"] --> Release["release_dependencies()"]
        Release --> StartSucc["successor->start()"]
    end
```

The activity dependency system enables:
- Creation of complex workflow patterns
- Automatic triggering of dependent activities when prerequisites complete
- Building task graphs for parallel and distributed applications

Sources: [include/simgrid/s4u/Activity.hpp:56-103](), [include/simgrid/s4u/Activity.hpp:294-303](), [src/s4u/s4u_Activity.cpp:138-148]()

## Activity Callbacks and Events

Activities support callbacks for various lifecycle events:

```mermaid
graph TB
    subgraph "Activity Events"
        Start["on_start"]
        Completion["on_completion"]
        Suspend["on_suspend"]
        Resume["on_resume"]
        Veto["on_veto"]
    end
    
    subgraph "Callback Types"
        Static["Static (all activities)"]
        Instance["Instance (specific activity)"]
    end
    
    Start --> Static
    Start --> Instance
    Completion --> Static
    Completion --> Instance
    Suspend --> Static
    Suspend --> Instance
    Resume --> Static
    Resume --> Instance
    Veto --> Static
    Veto --> Instance
    
    subgraph "Usage"
        RegisterCallback["on_*_cb()"]
        SignalFire["fire_on_*()"]
    end
    
    Static --> RegisterCallback
    Instance --> RegisterCallback
    RegisterCallback --> SignalFire
```

Special events for communication activities:
- **on_send**: Triggered when a message is sent
- **on_recv**: Triggered when a message is received

Sources: [include/simgrid/s4u/Activity.hpp:247-292](), [src/s4u/s4u_Comm.cpp:25-81](), [src/s4u/s4u_Exec.cpp:20-64](), [src/s4u/s4u_Io.cpp:18-62]()

## Activity Refcounting and Memory Management

Activities use reference counting for memory management:

```mermaid
graph TD
    subgraph "Reference Counting"
        Create["Create Activity (refcount=1)"]
        AddRef["add_ref() (refcount++)"]
        Unref["unref() (refcount--)"]
        Delete["Delete when refcount=0"]
    end
    
    subgraph "Activity Pointers"
        Ptr["ActivityPtr / CommPtr / ExecPtr / IoPtr"]
        Raw["Raw Activity Pointer"]
    end
    
    Create --> AddRef
    AddRef --> Unref
    Unref --> Delete
    
    Ptr --> AddRef
    Ptr --> Unref
    Raw --> AddRef
    Raw --> Unref
```

This allows for safe sharing of activity objects between different parts of the program and automatic cleanup when no longer needed.

Sources: [include/simgrid/s4u/Activity.hpp:212-227](), [include/simgrid/s4u/Activity.hpp:349-356]()

## Connection to Resource Models

Activities are connected to SimGrid's resource models to simulate resource consumption:

- **Communications**: Use the network model to simulate data transfers over links
- **Executions**: Use the CPU model to simulate computational work
- **I/O Operations**: Use the disk model to simulate storage operations

This connection happens through the creation of "actions" in the resource models, which represent the actual consumption of resources in the simulation.

Sources: [src/kernel/activity/CommImpl.cpp:111-129](), [src/kernel/activity/ExecImpl.cpp:69-104](), [src/kernel/activity/IoImpl.cpp:77-105]()

---

# Page: Network and Platform Modeling

# Network and Platform Modeling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cpp/clusters-multicpu/s4u-clusters-multicpu.cpp](examples/cpp/clusters-multicpu/s4u-clusters-multicpu.cpp)
- [examples/cpp/clusters-multicpu/s4u-clusters-multicpu.tesh](examples/cpp/clusters-multicpu/s4u-clusters-multicpu.tesh)
- [include/simgrid/disk.h](include/simgrid/disk.h)
- [include/simgrid/kernel/routing/ClusterZone.hpp](include/simgrid/kernel/routing/ClusterZone.hpp)
- [include/simgrid/kernel/routing/DijkstraZone.hpp](include/simgrid/kernel/routing/DijkstraZone.hpp)
- [include/simgrid/kernel/routing/DragonflyZone.hpp](include/simgrid/kernel/routing/DragonflyZone.hpp)
- [include/simgrid/kernel/routing/EmptyZone.hpp](include/simgrid/kernel/routing/EmptyZone.hpp)
- [include/simgrid/kernel/routing/FatTreeZone.hpp](include/simgrid/kernel/routing/FatTreeZone.hpp)
- [include/simgrid/kernel/routing/FloydZone.hpp](include/simgrid/kernel/routing/FloydZone.hpp)
- [include/simgrid/kernel/routing/FullZone.hpp](include/simgrid/kernel/routing/FullZone.hpp)
- [include/simgrid/kernel/routing/NetPoint.hpp](include/simgrid/kernel/routing/NetPoint.hpp)
- [include/simgrid/kernel/routing/NetZoneImpl.hpp](include/simgrid/kernel/routing/NetZoneImpl.hpp)
- [include/simgrid/kernel/routing/RoutedZone.hpp](include/simgrid/kernel/routing/RoutedZone.hpp)
- [include/simgrid/kernel/routing/TorusZone.hpp](include/simgrid/kernel/routing/TorusZone.hpp)
- [include/simgrid/kernel/routing/VivaldiZone.hpp](include/simgrid/kernel/routing/VivaldiZone.hpp)
- [include/simgrid/kernel/routing/WifiZone.hpp](include/simgrid/kernel/routing/WifiZone.hpp)
- [include/simgrid/s4u/Disk.hpp](include/simgrid/s4u/Disk.hpp)
- [include/simgrid/s4u/Host.hpp](include/simgrid/s4u/Host.hpp)
- [include/simgrid/s4u/Link.hpp](include/simgrid/s4u/Link.hpp)
- [include/simgrid/s4u/NetZone.hpp](include/simgrid/s4u/NetZone.hpp)
- [src/kernel/resource/DiskImpl.cpp](src/kernel/resource/DiskImpl.cpp)
- [src/kernel/resource/DiskImpl.hpp](src/kernel/resource/DiskImpl.hpp)
- [src/kernel/routing/ClusterZone.cpp](src/kernel/routing/ClusterZone.cpp)
- [src/kernel/routing/DijkstraZone.cpp](src/kernel/routing/DijkstraZone.cpp)
- [src/kernel/routing/DragonflyZone.cpp](src/kernel/routing/DragonflyZone.cpp)
- [src/kernel/routing/EmptyZone.cpp](src/kernel/routing/EmptyZone.cpp)
- [src/kernel/routing/FatTreeZone.cpp](src/kernel/routing/FatTreeZone.cpp)
- [src/kernel/routing/FloydZone.cpp](src/kernel/routing/FloydZone.cpp)
- [src/kernel/routing/FullZone.cpp](src/kernel/routing/FullZone.cpp)
- [src/kernel/routing/NetPoint.cpp](src/kernel/routing/NetPoint.cpp)
- [src/kernel/routing/NetZoneImpl.cpp](src/kernel/routing/NetZoneImpl.cpp)
- [src/kernel/routing/RoutedZone.cpp](src/kernel/routing/RoutedZone.cpp)
- [src/kernel/routing/TorusZone.cpp](src/kernel/routing/TorusZone.cpp)
- [src/kernel/routing/VivaldiZone.cpp](src/kernel/routing/VivaldiZone.cpp)
- [src/kernel/routing/WifiZone.cpp](src/kernel/routing/WifiZone.cpp)
- [src/kernel/xml/sg_platf.cpp](src/kernel/xml/sg_platf.cpp)
- [src/s4u/s4u_Disk.cpp](src/s4u/s4u_Disk.cpp)
- [src/s4u/s4u_Host.cpp](src/s4u/s4u_Host.cpp)
- [src/s4u/s4u_Link.cpp](src/s4u/s4u_Link.cpp)
- [src/s4u/s4u_Netzone.cpp](src/s4u/s4u_Netzone.cpp)

</details>



This page documents how SimGrid models networks and platforms, which forms the foundation for distributed systems simulations. It explains the key components for defining simulation topologies, including hosts, links, network zones, and routing mechanisms. For detailed information about using these constructs in simulations, see the [Actor System](#3) page. For implementation details of the MPI simulation components that build upon this network modeling, see [MPI Simulation (SMPI)](#5).

## Core Components

The SimGrid platform model is built around three fundamental abstractions:

1. **Hosts**: Computing resources with performance characteristics
2. **Links**: Network connections with bandwidth and latency properties 
3. **NetZones**: Containers that organize hosts and links into specific topologies

These components are composed hierarchically to represent complex platforms with various network topologies.

```mermaid
classDiagram
    class Host {
        +get_name()
        +get_speed()
        +get_pstate()
        +route_to(Host* dest)
        +execute(flops)
    }
    
    class Link {
        +get_name()
        +get_bandwidth()
        +get_latency()
        +set_sharing_policy()
        +is_on()
    }
    
    class NetZone {
        +get_name()
        +get_all_hosts()
        +get_all_links()
        +add_route()
        +add_host()
        +add_link()
        +add_router()
    }
    
    class NetPoint {
        +get_name()
        +is_host()
        +is_router()
        +is_netzone()
        +get_englobing_zone()
    }
    
    NetZone --> Host : contains
    NetZone --> Link : contains
    NetZone --> NetZone : contains
    Host --> NetPoint : has
    NetZone --> NetPoint : has
```

Sources: [include/simgrid/s4u/Host.hpp:22-300](), [include/simgrid/s4u/Link.hpp:29-204](), [include/simgrid/s4u/NetZone.hpp:98-146](), [include/simgrid/kernel/routing/NetPoint.hpp]()

## Host Definition and Organization

Hosts are computing entities in the simulated platform. Each host has resources like CPUs, disks, and network interfaces.

### Host Properties

```mermaid
classDiagram
    class Host {
        -pimpl_cpu_: kernel::resource::CpuImpl*
        -pimpl_netpoint_: kernel::routing::NetPoint*
        +get_name(): string
        +get_speed(): double
        +get_core_count(): int
        +get_pstate(): unsigned long
        +set_pstate(pstate_index)
        +route_to(dest): vector~Link*~
        +turn_on()/turn_off()
        +is_on(): bool
    }
    
    class NetPoint {
        -name: string
        -type: NetPointType
        -englobing_zone: NetZoneImpl*
        +is_host(): bool
        +is_router(): bool 
        +is_netzone(): bool
    }
    
    class NetZone {
        +get_hosts(): vector~Host*~
        +add_host(name, speed)
    }
    
    Host --> NetPoint : has
    NetZone --> Host : contains
```

Hosts have the following key properties:
- Computing power (in flops) controlled via power states (pstates)
- Core count for multi-core modeling
- On/off state (can be dynamically toggled)
- Direct access to routing information to other hosts

Sources: [src/s4u/s4u_Host.cpp:34-100](), [src/s4u/s4u_Host.cpp:160-236]()

### Creating Hosts

Hosts are created within NetZones using the `add_host` method:

```cpp
// Create a host with a single speed (flops)
s4u::Host* host = zone->add_host("my_host", 1e9);

// Create a host with multiple power states (pstates)
std::vector<double> speeds = {1e9, 5e8, 2e8};
s4u::Host* host = zone->add_host("multicore_host", speeds);
```

Sources: [src/s4u/s4u_Netzone.cpp:286-305]()

## Network Links

Links are the building blocks of the network topology. They connect hosts and/or routers and define the network performance characteristics.

### Link Properties

```mermaid
classDiagram
    class Link {
        -pimpl_: kernel::resource::LinkImpl*
        +get_bandwidth(): double
        +set_bandwidth(value)
        +get_latency(): double
        +set_latency(value)
        +is_on(): bool
        +turn_on()/turn_off()
        +get_sharing_policy(): SharingPolicy
        +set_sharing_policy(policy)
    }
    
    class SharingPolicy {
        <<enumeration>>
        NONLINEAR
        WIFI
        SPLITDUPLEX
        SHARED
        FATPIPE
    }
    
    class SplitDuplexLink {
        +get_link_up(): Link*
        +get_link_down(): Link*
    }
    
    Link <|-- SplitDuplexLink
    Link --> SharingPolicy
```

Links have these key properties:

- **Bandwidth**: Maximum data transfer rate (in bytes/second)
- **Latency**: Minimum time for data to traverse the link (in seconds)
- **Sharing Policy**: How bandwidth is shared between concurrent communications:
  - **SHARED**: Bandwidth is shared among all communications (default)
  - **FATPIPE**: Each communication can use the full bandwidth
  - **SPLITDUPLEX**: Separate UP and DOWN links with independent bandwidths
  - **WIFI**: Special sharing model for wireless networks 
  - **NONLINEAR**: Custom model where bandwidth depends on the number of flows

Sources: [include/simgrid/s4u/Link.hpp:50-165](), [src/s4u/s4u_Link.cpp:34-120]()

### Creating Links

Links are created within NetZones using the `add_link` method:

```cpp
// Create a simple link
s4u::Link* link = zone->add_link("link1", "1GBps");

// Create a split-duplex link (separate UP and DOWN bandwidths)
s4u::SplitDuplexLink* sdlink = zone->add_split_duplex_link("sdlink", "1GBps", "500MBps");
```

Sources: [src/s4u/s4u_Netzone.cpp:307-363]()

## Network Zones (NetZones)

NetZones are the primary organizational unit for network topology in SimGrid. They provide a hierarchical way to define complex network structures.

### NetZone Hierarchy

```mermaid
graph TD
    subgraph "NetZone Hierarchy"
        RootZone["Root NetZone"]
        Zone1["NetZone 1 (Full)"]
        Zone2["NetZone 2 (Cluster)"]
        Zone3["NetZone 3 (Star)"]
        
        RootZone --> Zone1
        RootZone --> Zone2
        RootZone --> Zone3
        
        Zone2 --> ClusterA["Torus Cluster"]
        Zone2 --> ClusterB["Fat Tree Cluster"]
        
        ClusterA --> HostA1["Host A1"]
        ClusterA --> HostA2["Host A2"]
        
        ClusterB --> HostB1["Host B1"]
        ClusterB --> HostB2["Host B2"]
        
        Zone1 --> Host1["Host 1"]
        Zone1 --> Host2["Host 2"]
        
        Zone3 --> Host3["Host 3"]
        Zone3 --> Host4["Host 4"]
    end
```

Each simulation has a single root NetZone, which can contain other NetZones in a tree structure. This hierarchy allows for modeling complex networks with different topologies at different levels.

Sources: [include/simgrid/s4u/NetZone.hpp:97-147](), [src/s4u/s4u_Netzone.cpp:48-75]()

### NetZone Types

SimGrid provides several built-in NetZone types for modeling different network topologies:

```mermaid
classDiagram
    class NetZone {
        <<interface>>
        +add_route()
        +add_host()
        +add_link()
    }
    
    class FullZone {
        "Full mesh topology"
    }
    
    class StarZone {
        "Central hub with spokes"
    }
    
    class DijkstraZone {
        "Shortest path routing"
    }
    
    class FloydZone {
        "All-pairs shortest paths"
    }
    
    class ClusterBase {
        <<abstract>>
    }
    
    class TorusZone {
        "N-dimensional grid with wraparound"
        +set_topology(dimensions)
    }
    
    class FatTreeZone {
        "Tree with fatter links near root"
        +set_topology(levels, links)
    }
    
    class DragonflyZone {
        "High-performance topology"
        +set_topology(groups, routers, nodes)
    }
    
    class VivaldiZone {
        "Coordinate-based topology"
    }
    
    class WifiZone {
        "Wireless network model"
    }
    
    NetZone <|-- FullZone
    NetZone <|-- StarZone
    NetZone <|-- DijkstraZone
    NetZone <|-- FloydZone
    NetZone <|-- VivaldiZone
    NetZone <|-- WifiZone
    NetZone <|-- ClusterBase
    ClusterBase <|-- TorusZone
    ClusterBase <|-- FatTreeZone
    ClusterBase <|-- DragonflyZone
```

The core types include:

1. **Routing-based zones**:
   - **FullZone**: Full connectivity mesh (every node connected to every other)
   - **StarZone**: Central hub with connections to all nodes
   - **DijkstraZone**: Routes computed using Dijkstra's algorithm
   - **FloydZone**: Routes computed using Floyd-Warshall algorithm
   - **VivaldiZone**: Coordinate-based routing for Internet-like latencies

2. **Specialized HPC topologies**:
   - **TorusZone**: N-dimensional grid with wraparound links (common in supercomputers)
   - **FatTreeZone**: Tree topology with increasing bandwidth toward the root
   - **DragonflyZone**: Modern high-performance interconnect topology

3. **Special-purpose zones**:
   - **WifiZone**: Models wireless networks with signal-based connectivity

Sources: [src/s4u/s4u_Netzone.cpp:248-284](), [src/kernel/routing/TorusZone.cpp](), [src/kernel/routing/FatTreeZone.cpp](), [src/kernel/routing/DragonflyZone.cpp]()

### Creating NetZones

NetZones can be created hierarchically, with specialized topologies:

```cpp
// Create the root zone
s4u::NetZone* root = simgrid::s4u::create_full_zone("Root");

// Add a Torus subzone
std::vector<unsigned long> dimensions = {3, 3, 3}; // 3D torus with 3×3×3 nodes
s4u::NetZone* torus = root->add_netzone_torus("Torus", dimensions, "1GBps", "10us", s4u::Link::SharingPolicy::SHARED);

// Add a Fat-Tree subzone
s4u::NetZone* fattree = root->add_netzone_fatTree("FatTree", 
    2,                          // levels
    {4, 2},                     // down links
    {1, 2},                     // up links
    {1, 1},                     // link counts
    "1GBps", "10us",            // bandwidth, latency
    s4u::Link::SharingPolicy::SHARED
);
```

Sources: [src/s4u/s4u_Netzone.cpp:394-438]()

## Routing System

The routing system in SimGrid determines how network packets travel between hosts through the network topology. It efficiently calculates the set of links that a communication must traverse.

### Routing Mechanisms

```mermaid
graph TD
    subgraph "Routing Process"
        Start["Communication Start"]
        RouteCalc["Route Calculation"]
        GlobalRoute["NetZoneImpl::get_global_route()"]
        LocalRoute["NetZoneImpl::get_local_route()"]
        ZoneCheck["Are Source and Destination<br>in the same NetZone?"]
        SameZone["Use Zone's Local Routing"]
        DiffZone["Find Common Ancestor<br>and Gateway Paths"]
        LinkList["Collect Links<br>and Calculate Latency"]
        End["Communication Setup<br>with Path and Latency"]
        
        Start --> RouteCalc
        RouteCalc --> GlobalRoute
        GlobalRoute --> ZoneCheck
        ZoneCheck -- "Yes" --> SameZone
        ZoneCheck -- "No" --> DiffZone
        SameZone --> LocalRoute
        DiffZone --> LocalRoute
        LocalRoute --> LinkList
        LinkList --> End
    end
```

The routing process follows these steps:

1. **Global Routing**: Find a path between any two hosts in the platform
2. **Local Routing**: Each NetZone implements its own routing algorithm
3. **Gateway Routing**: When communication crosses NetZone boundaries, gateways connect zones
4. **Bypass Routes**: Custom routes can override the standard routing

Sources: [src/kernel/routing/NetZoneImpl.cpp:442-568]()

### Route Representation

Routes in SimGrid are represented by:

- **Link List**: Sequence of links a communication must traverse
- **Gateways**: NetPoints that connect different NetZones
- **Latency**: Sum of all link latencies on the path

```cpp
// Finding the route between two hosts
std::vector<s4u::Link*> links;
double latency = 0;
host1->route_to(host2, links, &latency);

// Alternatively, get both in one call
auto route = host1->route_to(host2);
std::vector<s4u::Link*> links = route.first;
double latency = route.second;
```

Sources: [src/s4u/s4u_Host.cpp:164-192]()

## Specialized Network Topologies

SimGrid provides several specialized NetZone implementations for common network architectures found in high-performance computing systems.

### Torus Topology

A torus is an N-dimensional grid of nodes with wraparound connections. Each node is connected to two neighbors in each dimension.

```mermaid
graph TD
    subgraph "2D Torus (3×3) Example"
        N00["Node(0,0)"]
        N01["Node(0,1)"]
        N02["Node(0,2)"]
        N10["Node(1,0)"]
        N11["Node(1,1)"]
        N12["Node(1,2)"]
        N20["Node(2,0)"]
        N21["Node(2,1)"]
        N22["Node(2,2)"]
        
        %% Horizontal connections (with wraparound)
        N00 --- N01
        N01 --- N02
        N02 --- N00
        
        N10 --- N11
        N11 --- N12
        N12 --- N10
        
        N20 --- N21
        N21 --- N22
        N22 --- N20
        
        %% Vertical connections (with wraparound)
        N00 --- N10
        N10 --- N20
        N20 --- N00
        
        N01 --- N11
        N11 --- N21
        N21 --- N01
        
        N02 --- N12
        N12 --- N22
        N22 --- N02
    end
```

The torus implementation:
- Supports any number of dimensions
- Uses dimensional routing (routes through each dimension consecutively)
- Efficiently finds the shortest path considering the wraparound links

Sources: [src/kernel/routing/TorusZone.cpp:54-72](), [src/kernel/routing/TorusZone.cpp:94-166]()

### Fat Tree Topology

Fat trees are hierarchical networks with increasing bandwidth as you move toward the root. They're common in HPC systems for their good performance properties.

```mermaid
graph TD
    subgraph "Fat Tree Example"
        R["Root"]
        S1["Switch 1"]
        S2["Switch 2"]
        L1["Leaf 1"]
        L2["Leaf 2"]
        L3["Leaf 3"]
        L4["Leaf 4"]
        H1["Host 1"]
        H2["Host 2"]
        H3["Host 3"]
        H4["Host 4"]
        
        R --- S1
        R --- S2
        S1 --- L1
        S1 --- L2
        S2 --- L3
        S2 --- L4
        L1 --- H1
        L2 --- H2
        L3 --- H3
        L4 --- H4
    end
```

The fat tree implementation:
- Supports configurable number of levels
- Allows different numbers of up/down links at each level
- Implements a deterministic routing algorithm

Sources: [src/kernel/routing/FatTreeZone.cpp:125-174](), [src/kernel/routing/FatTreeZone.cpp:45-117]()

### Dragonfly Topology

Dragonfly is a high-performance network topology used in modern supercomputers, characterized by high-radix routers organized into groups.

```mermaid
graph TD
    subgraph "Dragonfly Topology (Simplified)"
        G1["Group 1"]
        G2["Group 2"]
        
        subgraph "Group 1"
            G1R1["Router 1"]
            G1R2["Router 2"]
            G1H1["Host 1"]
            G1H2["Host 2"]
            G1H3["Host 3"]
            G1H4["Host 4"]
            
            G1R1 --- G1R2
            G1R1 --- G1H1
            G1R1 --- G1H2
            G1R2 --- G1H3
            G1R2 --- G1H4
        end
        
        subgraph "Group 2"
            G2R1["Router 1"]
            G2R2["Router 2"]
            G2H1["Host 1"]
            G2H2["Host 2"]
            G2H3["Host 3"] 
            G2H4["Host 4"]
            
            G2R1 --- G2R2
            G2R1 --- G2H1
            G2R1 --- G2H2
            G2R2 --- G2H3
            G2R2 --- G2H4
        end
        
        %% Global links between groups
        G1R1 --- G2R1
    end
```

The dragonfly implementation:
- Models groups, chassis, and blades with routers
- Incorporates three types of connections:
  - Green links (intra-chassis)
  - Black links (intra-group)
  - Blue links (inter-group)
- Uses minimal routing by default

Sources: [src/kernel/routing/DragonflyZone.cpp:42-61](), [src/kernel/routing/DragonflyZone.cpp:118-197](), [src/kernel/routing/DragonflyZone.cpp:198-275]()

## Network Characteristics and Performance

SimGrid models various network performance characteristics that affect communication.

### Link Sharing Policies

Links use different sharing policies that determine how bandwidth is allocated among concurrent communications:

| Sharing Policy | Description | Use Case |
|----------------|-------------|----------|
| SHARED | Bandwidth divided equally among flows | Standard network links |
| FATPIPE | Each flow gets full bandwidth (up to max) | Backbone links |
| SPLITDUPLEX | Separate UP and DOWN links | Asymmetric connections |
| WIFI | Variable bandwidth based on signal strength | Wireless networks |
| NONLINEAR | Custom bandwidth function | Special network models |

Sources: [include/simgrid/s4u/Link.hpp:50-63](), [src/s4u/s4u_Link.cpp:101-113]()

### Bandwidth and Latency

Network performance is modeled with two primary characteristics:

1. **Bandwidth**: Maximum data throughput, affected by:
   - Link capacity
   - Number of concurrent flows
   - Sharing policy
   - External load (can be modeled with profiles)

2. **Latency**: Minimum time for data to traverse links, affected by:
   - Physical distance (base latency)
   - Network congestion (in some models)
   - Sum of all link latencies on a path

Sources: [src/s4u/s4u_Link.cpp:68-95]()

## Platform Creation API

SimGrid provides a flexible API for building network platforms programmatically.

### Creating Basic Platforms

```cpp
// Create the simulation engine
simgrid::s4u::Engine e(&argc, argv);

// Create a root zone
simgrid::s4u::NetZone* root = simgrid::s4u::create_full_zone("Root");

// Add hosts
simgrid::s4u::Host* host1 = root->add_host("Host1", "1Gf");
simgrid::s4u::Host* host2 = root->add_host("Host2", "2Gf");

// Add a link
simgrid::s4u::Link* link = root->add_link("Link1", "10Gbps");

// Add a route
root->add_route(host1, host2, {link});

// Seal the platform when done
root->seal();
```

Sources: [src/s4u/s4u_Netzone.cpp:285-394]()

### Creating Complex Topologies

```cpp
// Create a torus cluster
std::vector<unsigned long> dimensions = {4, 4, 4}; // 4×4×4 torus (64 nodes)
simgrid::s4u::NetZone* torus = root->add_netzone_torus("Torus",
                                                   dimensions,
                                                   "1GBps", "10us",
                                                   simgrid::s4u::Link::SharingPolicy::SHARED);

// Create a dragonfly cluster
simgrid::s4u::NetZone* dragonfly = root->add_netzone_dragonfly("Dragonfly",
                                                        {2, 1},  // groups: count, links
                                                        {3, 1},  // chassis: count, links
                                                        {4, 1},  // routers: count, links
                                                        2,       // nodes per router
                                                        "1GBps", "10us",
                                                        simgrid::s4u::Link::SharingPolicy::SHARED);
```

Sources: [src/s4u/s4u_Netzone.cpp:394-498]()

## Common Patterns and Best Practices

When modeling networks in SimGrid, consider these best practices:

1. **Match topology to workload**: Choose a network topology that reflects your target system
2. **Hierarchical modeling**: Use NetZone nesting to model complex networks efficiently
3. **Routing customization**: Add custom routes for specific communication patterns
4. **Performance tuning**: Adjust bandwidth and latency values based on real-world measurements
5. **Sharing policies**: Select appropriate sharing policies for your network model

Sources: [src/kernel/routing/NetZoneImpl.cpp:323-344](), [src/kernel/routing/NetZoneImpl.cpp:684-707]()

---

Through these abstractions and APIs, SimGrid provides a powerful and flexible system for modeling diverse network topologies and platform configurations for distributed system simulations.

---

# Page: Host and Link Resources

# Host and Link Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/simgrid/disk.h](include/simgrid/disk.h)
- [include/simgrid/s4u/Disk.hpp](include/simgrid/s4u/Disk.hpp)
- [include/simgrid/s4u/Host.hpp](include/simgrid/s4u/Host.hpp)
- [include/simgrid/s4u/Link.hpp](include/simgrid/s4u/Link.hpp)
- [include/simgrid/s4u/VirtualMachine.hpp](include/simgrid/s4u/VirtualMachine.hpp)
- [src/instr/instr_config.cpp](src/instr/instr_config.cpp)
- [src/instr/instr_interface.cpp](src/instr/instr_interface.cpp)
- [src/instr/instr_paje_containers.cpp](src/instr/instr_paje_containers.cpp)
- [src/instr/instr_paje_containers.hpp](src/instr/instr_paje_containers.hpp)
- [src/instr/instr_paje_events.cpp](src/instr/instr_paje_events.cpp)
- [src/instr/instr_paje_events.hpp](src/instr/instr_paje_events.hpp)
- [src/instr/instr_paje_header.cpp](src/instr/instr_paje_header.cpp)
- [src/instr/instr_paje_trace.cpp](src/instr/instr_paje_trace.cpp)
- [src/instr/instr_paje_types.cpp](src/instr/instr_paje_types.cpp)
- [src/instr/instr_paje_types.hpp](src/instr/instr_paje_types.hpp)
- [src/instr/instr_platform.cpp](src/instr/instr_platform.cpp)
- [src/instr/instr_private.hpp](src/instr/instr_private.hpp)
- [src/instr/instr_resource_utilization.cpp](src/instr/instr_resource_utilization.cpp)
- [src/instr/instr_smpi.hpp](src/instr/instr_smpi.hpp)
- [src/kernel/resource/DiskImpl.cpp](src/kernel/resource/DiskImpl.cpp)
- [src/kernel/resource/DiskImpl.hpp](src/kernel/resource/DiskImpl.hpp)
- [src/plugins/vm/VmLiveMigration.cpp](src/plugins/vm/VmLiveMigration.cpp)
- [src/s4u/s4u_Disk.cpp](src/s4u/s4u_Disk.cpp)
- [src/s4u/s4u_Host.cpp](src/s4u/s4u_Host.cpp)
- [src/s4u/s4u_Link.cpp](src/s4u/s4u_Link.cpp)
- [src/smpi/colls/smpi_automatic_selector.cpp](src/smpi/colls/smpi_automatic_selector.cpp)
- [src/smpi/internals/instr_smpi.cpp](src/smpi/internals/instr_smpi.cpp)

</details>



This page details the key resource abstractions in SimGrid: Hosts and Links. These classes model computational resources and network connections in distributed system simulations. For information about how these resources are organized into network topologies, see [NetZones and Routing](#4.2).

## Overview of Host and Link Resources

In SimGrid, Hosts and Links form the foundation of the platform model. Hosts represent computational resources where actors execute tasks, while Links represent network connections between hosts, controlling bandwidth and latency. Together, they define the infrastructure on which distributed applications run in the simulation.

```mermaid
classDiagram
    class Host {
        +get_speed()
        +get_core_count()
        +turn_on()
        +turn_off()
        +is_on()
        +execute()
        +route_to()
    }
    
    class Link {
        +get_bandwidth()
        +get_latency()
        +turn_on()
        +turn_off()
        +is_on()
        +is_shared()
    }
    
    class Disk {
        +get_read_bandwidth()
        +get_write_bandwidth()
        +read()
        +write()
    }
    
    class VirtualMachine {
        +get_pm()
        +set_pm()
        +start()
        +suspend()
        +resume()
    }
    
    Host --> Disk : contains
    Host --> VirtualMachine : creates
    Host -- Link : connects to
    VirtualMachine --|> Host : inherits from
```

Sources: [include/simgrid/s4u/Host.hpp:38-300](), [include/simgrid/s4u/Link.hpp:31-210](), [include/simgrid/s4u/Disk.hpp:33-185](), [include/simgrid/s4u/VirtualMachine.hpp:33-159]()

## Host Architecture

### Host Implementation

A Host in SimGrid follows a public interface/private implementation pattern:

```mermaid
classDiagram
    class Host {
        -HostImpl* pimpl_
        -CpuImpl* pimpl_cpu_
        -NetPoint* pimpl_netpoint_
        +get_name()
        +get_speed()
        +execute()
        +route_to()
    }
    
    class HostImpl {
        -std::string name_
        -std::vector~Disk*~ disks_
        -std::map~std::string, VM*~ vms_
        +get_disks()
        +create_vm()
    }
    
    class CpuImpl {
        -double speed_
        -int core_count_
        +get_speed()
        +set_pstate()
    }
    
    Host --> HostImpl : references
    Host --> CpuImpl : references
```

Sources: [include/simgrid/s4u/Host.hpp:47-52](), [src/s4u/s4u_Host.cpp:41-45](), [src/s4u/s4u_Host.cpp:123-135]()

### Host Properties and Methods

Hosts have various properties and capabilities:

| Property/Method | Description | Interface |
|-----------------|-------------|-----------|
| Name | Unique identifier | `get_name()`, `get_cname()` |
| Speed | Computational power | `get_speed()`, `get_pstate_speed()` |
| Cores | Number of CPU cores | `get_core_count()` |
| State | On/Off status | `is_on()`, `turn_on()`, `turn_off()` |
| Load | Current usage | `get_load()` |
| Storage | Attached disks | `get_disks()`, `add_disk()` |
| Virtualization | VMs management | `create_vm()`, `vm_by_name_or_null()` |
| Networking | Communication | `route_to()` |
| Execution | Computation | `execute()`, `exec_async()` |

Sources: [src/s4u/s4u_Host.cpp:90-98](), [src/s4u/s4u_Host.cpp:255-258](), [src/s4u/s4u_Host.cpp:100-130](), [src/s4u/s4u_Host.cpp:348-390](), [src/s4u/s4u_Host.cpp:164-192]()

### Events and Callbacks

Hosts emit events that can be observed through callbacks:

```cpp
// Register a callback for when any host changes speed
Host::on_speed_change_cb([](Host const& host) {
  std::cout << "Host " << host.get_name() << " changed speed\n";
});

// Register a callback for a specific host
my_host->on_this_speed_change_cb([](Host const& host) {
  std::cout << "My host changed speed\n";
});
```

Available signals include:
- `on_creation` - When a host is created
- `on_destruction` - When a host is destroyed
- `on_onoff` - When a host is turned on/off
- `on_speed_change` - When a host's speed changes
- `on_exec_state_change` - When a computation's state changes

Sources: [include/simgrid/s4u/Host.hpp:73-102](), [src/s4u/s4u_Host.cpp:33-38]()

## Link Architecture

### Link Implementation

Links follow the same public/private implementation pattern as Hosts:

```mermaid
classDiagram
    class Link {
        -LinkImpl* pimpl_
        +get_name()
        +get_bandwidth()
        +get_latency()
        +is_shared()
    }
    
    class LinkImpl {
        -std::string name_
        -double bandwidth_
        -double latency_
        -SharingPolicy policy_
        +get_bandwidth()
        +set_bandwidth()
    }
    
    class SplitDuplexLink {
        +get_link_up()
        +get_link_down()
    }
    
    Link --> LinkImpl : references
    SplitDuplexLink --|> Link : inherits from
```

Sources: [include/simgrid/s4u/Link.hpp:31-229](), [src/s4u/s4u_Link.cpp:30-60]()

### Link Properties and Methods

Links have the following key properties and capabilities:

| Property/Method | Description | Interface |
|-----------------|-------------|-----------|
| Name | Unique identifier | `get_name()`, `get_cname()` |
| Bandwidth | Transfer capacity | `get_bandwidth()`, `set_bandwidth()` |
| Latency | Communication delay | `get_latency()`, `set_latency()` |
| State | On/Off status | `is_on()`, `turn_on()`, `turn_off()` |
| Sharing Policy | How bandwidth is shared | `get_sharing_policy()`, `set_sharing_policy()` |
| Load | Current usage | `get_load()` |
| Usage | Whether being used | `is_used()` |

Sources: [src/s4u/s4u_Link.cpp:50-55](), [src/s4u/s4u_Link.cpp:68-71](), [src/s4u/s4u_Link.cpp:90-98](), [src/s4u/s4u_Link.cpp:110-114](), [src/s4u/s4u_Link.cpp:133-146]()

### Link Sharing Policies

Links can have different policies for how bandwidth is allocated:

```mermaid
graph TD
    subgraph "Link Sharing Policies"
        SHARED["SHARED - Bandwidth divided among flows"]
        FATPIPE["FATPIPE - Each flow gets full bandwidth"]
        SPLITDUPLEX["SPLITDUPLEX - Separate UP/DOWN links"]
        WIFI["WIFI - Wireless-specific sharing"]
        NONLINEAR["NONLINEAR - Custom sharing function"]
    end
```

Sources: [include/simgrid/s4u/Link.hpp:50-63](), [src/s4u/s4u_Link.cpp:101-109]()

## Disk Resources

Hosts can have disk resources attached to them, representing storage devices:

```mermaid
classDiagram
    class Host {
        +get_disks()
        +add_disk()
        +get_disk_by_name()
        +remove_disk()
    }
    
    class Disk {
        +get_read_bandwidth()
        +set_read_bandwidth()
        +get_write_bandwidth()
        +set_write_bandwidth()
        +read()
        +write()
        +is_on()
        +turn_on()
        +turn_off()
    }
    
    Host "1" --> "*" Disk : contains
```

Sources: [include/simgrid/s4u/Disk.hpp:33-185](), [src/s4u/s4u_Host.cpp:348-391]()

### Disk Operations

Disks support both synchronous and asynchronous I/O operations:

```cpp
// Synchronous operations
disk->read(1024);   // Read 1024 bytes
disk->write(2048);  // Write 2048 bytes

// Asynchronous operations
auto io = disk->read_async(1024);
io->wait();
```

Sources: [include/simgrid/s4u/Disk.hpp:109-115](), [src/s4u/s4u_Disk.cpp:174-227]()

## Virtual Machines

Hosts can create virtual machines (VMs), which are special hosts that run on top of a physical machine:

```mermaid
classDiagram
    class Host {
        +create_vm()
        +vm_by_name_or_null()
    }
    
    class VirtualMachine {
        +get_pm()
        +set_pm()
        +get_ramsize()
        +set_ramsize()
        +start()
        +suspend()
        +resume()
        +shutdown()
    }
    
    Host "1" --> "*" VirtualMachine : creates
    VirtualMachine --|> Host : inherits from
```

VMs have states that can be modified during simulation:

```mermaid
stateDiagram-v2
    [*] --> CREATED
    CREATED --> RUNNING: start()
    RUNNING --> SUSPENDED: suspend()
    SUSPENDED --> RUNNING: resume()
    RUNNING --> DESTROYED: shutdown()/destroy()
    SUSPENDED --> DESTROYED: shutdown()/destroy()
    DESTROYED --> [*]
```

Sources: [include/simgrid/s4u/VirtualMachine.hpp:33-159](), [src/s4u/s4u_Host.cpp:393-409]()

## Resource Routing

Hosts and Links are connected in a network topology. The `route_to()` method on a Host is used to discover the path to another Host:

```mermaid
graph LR
    subgraph "Routing Example"
        Host1["Host A"]
        Host2["Host B"]
        Link1["Link 1"]
        Link2["Link 2"]
        Link3["Link 3"]
        
        Host1 --- Link1
        Link1 --- Link2
        Link2 --- Link3
        Link3 --- Host2
    end
```

Example using `route_to()`:

```cpp
std::vector<Link*> links;
double latency = 0;
host_a->route_to(host_b, links, &latency);
// links now contains [Link1, Link2, Link3]
// latency contains the sum of latencies of these links
```

Sources: [src/s4u/s4u_Host.cpp:164-192]()

## Tracing and Instrumentation

Host and Link resources can be traced to monitor utilization:

```mermaid
graph TD
    subgraph "Tracing System"
        Host["Host"]
        Link["Link"]
        Tracing["Instrumentation System"]
        File["Trace File"]
        
        Host --> Tracing
        Link --> Tracing
        Tracing --> File
    end
```

The tracing system captures events related to resource utilization, such as:
- CPU usage on hosts
- Bandwidth usage on links
- State changes (on/off)
- Custom user-defined variables

Traces can be categorized or uncategorized, and they can be visualized using tools like Pajé.

Sources: [src/instr/instr_platform.cpp:336-347](), [src/instr/instr_platform.cpp:317-325](), [src/instr/instr_interface.cpp:78-106](), [src/instr/instr_interface.cpp:115-152]()

## Dynamic Behavior with Profiles

Both Hosts and Links can have dynamic behavior defined through profiles:

```mermaid
graph TD
    subgraph "Resource Profiles"
        StateProfile["State Profile (on/off)"]
        SpeedProfile["Speed Profile (CPU)"]
        BandwidthProfile["Bandwidth Profile"]
        LatencyProfile["Latency Profile"]
        
        Host --> StateProfile
        Host --> SpeedProfile
        Link --> StateProfile
        Link --> BandwidthProfile
        Link --> LatencyProfile
    end
```

Example:
```cpp
// Create a profile from a file
auto* profile = simgrid::kernel::profile::Profile::from_file("speed_profile.txt");
// Apply the profile to a host to change its speed over time
host->set_speed_profile(profile);
```

Sources: [src/s4u/s4u_Host.cpp:235-252](), [src/s4u/s4u_Link.cpp:157-177]()

## Common Operations

### Host Creation and Management

Hosts are typically created through platform files, but can be programmatically accessed:

```cpp
// Get a host by name
Host* host = Host::by_name("my_host");

// Check host state and turn it on if needed
if (!host->is_on())
    host->turn_on();

// Execute a task
host->execute(1e9); // Execute 1 Gflop

// Create a VM
VirtualMachine* vm = host->create_vm("my_vm", 4); // VM with 4 cores
vm->start();
```

Sources: [src/s4u/s4u_Host.cpp:74-81](), [src/s4u/s4u_Host.cpp:100-125](), [src/s4u/s4u_Host.cpp:393-409]()

### Link Management

```cpp
// Get a link by name
Link* link = Link::by_name("backbone");

// Check and set properties
if (link->is_on()) {
    double current_bw = link->get_bandwidth();
    link->set_bandwidth(current_bw * 1.5); // Increase bandwidth by 50%
}

// Get current load
double load = link->get_load();

// Set sharing policy
link->set_sharing_policy(Link::SharingPolicy::FATPIPE);
```

Sources: [src/s4u/s4u_Link.cpp:30-33](), [src/s4u/s4u_Link.cpp:90-98](), [src/s4u/s4u_Link.cpp:101-113](), [src/s4u/s4u_Link.cpp:133-136]()

## Implementation Details

Both Hosts and Links implement an extendable interface using `xbt::Extendable<T>`, allowing plugins to add data to these resources without modifying their core implementation. They also use a signal system for callbacks to notify about state changes.

The low-level resource management is handled by the kernel layer (`simgrid::kernel::resource` namespace), while the user-facing API is in the S4U layer (`simgrid::s4u` namespace).

Sources: [include/simgrid/s4u/Host.hpp:18-20](), [include/simgrid/s4u/Link.hpp:22-25](), [src/s4u/s4u_Host.cpp:27-38](), [src/s4u/s4u_Link.cpp:23-28]()

---

# Page: NetZones and Routing

# NetZones and Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [docs/source/Tutorial_Algorithms.rst](docs/source/Tutorial_Algorithms.rst)
- [docs/source/Tutorial_MPI_Applications.rst](docs/source/Tutorial_MPI_Applications.rst)
- [docs/source/Tutorial_Model-checking.rst](docs/source/Tutorial_Model-checking.rst)
- [docs/source/XML_reference.rst](docs/source/XML_reference.rst)
- [docs/source/app_smpi.rst](docs/source/app_smpi.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [examples/cpp/clusters-multicpu/s4u-clusters-multicpu.cpp](examples/cpp/clusters-multicpu/s4u-clusters-multicpu.cpp)
- [examples/cpp/clusters-multicpu/s4u-clusters-multicpu.tesh](examples/cpp/clusters-multicpu/s4u-clusters-multicpu.tesh)
- [examples/cpp/comm-host2host/s4u-comm-host2host.cpp](examples/cpp/comm-host2host/s4u-comm-host2host.cpp)
- [examples/cpp/comm-host2host/s4u-comm-host2host.tesh](examples/cpp/comm-host2host/s4u-comm-host2host.tesh)
- [include/simgrid/kernel/routing/ClusterZone.hpp](include/simgrid/kernel/routing/ClusterZone.hpp)
- [include/simgrid/kernel/routing/DijkstraZone.hpp](include/simgrid/kernel/routing/DijkstraZone.hpp)
- [include/simgrid/kernel/routing/DragonflyZone.hpp](include/simgrid/kernel/routing/DragonflyZone.hpp)
- [include/simgrid/kernel/routing/EmptyZone.hpp](include/simgrid/kernel/routing/EmptyZone.hpp)
- [include/simgrid/kernel/routing/FatTreeZone.hpp](include/simgrid/kernel/routing/FatTreeZone.hpp)
- [include/simgrid/kernel/routing/FloydZone.hpp](include/simgrid/kernel/routing/FloydZone.hpp)
- [include/simgrid/kernel/routing/FullZone.hpp](include/simgrid/kernel/routing/FullZone.hpp)
- [include/simgrid/kernel/routing/NetPoint.hpp](include/simgrid/kernel/routing/NetPoint.hpp)
- [include/simgrid/kernel/routing/NetZoneImpl.hpp](include/simgrid/kernel/routing/NetZoneImpl.hpp)
- [include/simgrid/kernel/routing/RoutedZone.hpp](include/simgrid/kernel/routing/RoutedZone.hpp)
- [include/simgrid/kernel/routing/TorusZone.hpp](include/simgrid/kernel/routing/TorusZone.hpp)
- [include/simgrid/kernel/routing/VivaldiZone.hpp](include/simgrid/kernel/routing/VivaldiZone.hpp)
- [include/simgrid/kernel/routing/WifiZone.hpp](include/simgrid/kernel/routing/WifiZone.hpp)
- [include/simgrid/s4u/NetZone.hpp](include/simgrid/s4u/NetZone.hpp)
- [src/kernel/routing/ClusterZone.cpp](src/kernel/routing/ClusterZone.cpp)
- [src/kernel/routing/DijkstraZone.cpp](src/kernel/routing/DijkstraZone.cpp)
- [src/kernel/routing/DragonflyZone.cpp](src/kernel/routing/DragonflyZone.cpp)
- [src/kernel/routing/EmptyZone.cpp](src/kernel/routing/EmptyZone.cpp)
- [src/kernel/routing/FatTreeZone.cpp](src/kernel/routing/FatTreeZone.cpp)
- [src/kernel/routing/FloydZone.cpp](src/kernel/routing/FloydZone.cpp)
- [src/kernel/routing/FullZone.cpp](src/kernel/routing/FullZone.cpp)
- [src/kernel/routing/NetPoint.cpp](src/kernel/routing/NetPoint.cpp)
- [src/kernel/routing/NetZoneImpl.cpp](src/kernel/routing/NetZoneImpl.cpp)
- [src/kernel/routing/RoutedZone.cpp](src/kernel/routing/RoutedZone.cpp)
- [src/kernel/routing/TorusZone.cpp](src/kernel/routing/TorusZone.cpp)
- [src/kernel/routing/VivaldiZone.cpp](src/kernel/routing/VivaldiZone.cpp)
- [src/kernel/routing/WifiZone.cpp](src/kernel/routing/WifiZone.cpp)
- [src/kernel/xml/sg_platf.cpp](src/kernel/xml/sg_platf.cpp)
- [src/s4u/s4u_Netzone.cpp](src/s4u/s4u_Netzone.cpp)

</details>



## Introduction

This document explains NetZones and Routing in SimGrid, which form the core of network topology representation and communications routing in the simulation framework. NetZones represent network containers responsible for routing information between hosts and other network components. The routing system determines how messages travel through the simulated network, including path selection and link usage.

For information about hosts and links, see [Host and Link Resources](#4.1).

## NetZone Hierarchy

NetZones in SimGrid are organized in a hierarchical structure. Each NetZone can contain hosts, links, routers, and other NetZones (sub-zones). The entire platform has a unique root NetZone.

```mermaid
graph TD
    subgraph "NetZone Hierarchy"
        Root["Root NetZone"] --> NZ1["NetZone 1"]
        Root --> NZ2["NetZone 2"]
        NZ1 --> NZ3["NetZone 3"]
        NZ1 --> NZ4["NetZone 4"]
        
        NZ1 --- H1["Host 1"]
        NZ1 --- H2["Host 2"]
        NZ3 --- H3["Host 3"]
        NZ3 --- H4["Host 4"]
        NZ4 --- H5["Host 5"]
        
        NZ1 --- R1["Router 1"]
        NZ2 --- R2["Router 2"]
        NZ3 --- R3["Router 3"]
        
        H1 --- L1["Link 1"]
        H2 --- L2["Link 2"]
        L1 --- R1
        L2 --- R1
    end
```

Each NetZone encapsulates its own routing logic, allowing different parts of a platform to use different routing algorithms or topologies. Communications between hosts in different NetZones are routed through gateways.

Sources: [src/kernel/routing/NetZoneImpl.cpp:38-47](), [src/kernel/routing/NetZoneImpl.cpp:571-649]()

## NetZone Types

SimGrid provides several types of NetZones, each implementing different routing algorithms or network topologies:

```mermaid
classDiagram
    class NetZoneImpl {
        +get_local_route()
        +get_global_route()
        +add_route()
        +seal()
    }
    
    NetZoneImpl <|-- FullZone
    NetZoneImpl <|-- DijkstraZone
    NetZoneImpl <|-- FloydZone
    NetZoneImpl <|-- VivaldiZone
    NetZoneImpl <|-- StarZone
    NetZoneImpl <|-- EmptyZone
    NetZoneImpl <|-- WifiZone
    NetZoneImpl <|-- ClusterBase
    
    ClusterBase <|-- TorusZone
    ClusterBase <|-- FatTreeZone
    ClusterBase <|-- DragonflyZone
    
    class FullZone {
        +get_local_route()
    }
    class DijkstraZone {
        +get_local_route()
        -route_graph
    }
    class FloydZone {
        +get_local_route()
        -cost_table
        -link_table
    }
    class VivaldiZone {
        +get_local_route()
        -use_coordinates
    }
    class ClusterBase {
        #set_topology()
        #has_loopback
        #has_limiter
    }
    class TorusZone {
        +get_local_route()
        -dimensions
    }
    class FatTreeZone {
        +get_local_route()
        -levels
    }
    class DragonflyZone {
        +get_local_route()
        -routers
    }
```

### Basic Routing Models

1. **FullZone**: Uses a full routing table (matrix) that explicitly stores routes between all pairs of hosts.
2. **DijkstraZone**: Uses Dijkstra's shortest path algorithm to compute routes on demand.
3. **FloydZone**: Implements the Floyd-Warshall algorithm to compute all shortest paths.
4. **VivaldiZone**: Uses coordinate-based routing without explicit links.
5. **StarZone**: Connects all hosts through a central router.
6. **EmptyZone**: Contains no routing capability.

### Specialized Topology Models

These extend `ClusterBase` and implement specific network topologies:

1. **TorusZone**: Implements an n-dimensional torus/mesh topology.
2. **FatTreeZone**: Implements a fat-tree topology common in data centers.
3. **DragonflyZone**: Implements the Dragonfly network topology used in high-performance computing.

Sources: [include/simgrid/kernel/routing/NetZoneImpl.hpp:76-297](), [src/kernel/routing/TorusZone.cpp:24-173](), [src/kernel/routing/DragonflyZone.cpp:19-327](), [src/kernel/routing/FatTreeZone.cpp:24-406]()

## Routing Process

The routing process in SimGrid determines how to get from one network point to another, calculating the path and accumulated latency.

```mermaid
sequenceDiagram
    participant Source as "Source Host"
    participant SrcNZ as "Source NetZone"
    participant ParentNZ as "Parent NetZone"
    participant DstNZ as "Destination NetZone"
    participant Destination as "Destination Host"
    
    Source->>SrcNZ: Request route to destination
    SrcNZ->>SrcNZ: Check if route exists locally
    
    alt Hosts in same NetZone
        SrcNZ->>SrcNZ: get_local_route()
        SrcNZ-->>Source: Return direct route
    else Hosts in different NetZones
        SrcNZ->>ParentNZ: Find common ancestor
        ParentNZ->>ParentNZ: Check for bypass routes
        
        alt Bypass route exists
            ParentNZ-->>Source: Return bypass route
        else No bypass
            ParentNZ->>SrcNZ: get_local_route to gateway
            ParentNZ->>ParentNZ: Route between gateways
            ParentNZ->>DstNZ: get_local_route from gateway
            ParentNZ-->>Source: Return complete route
        end
    end
```

### Global Routing vs. Local Routing

The routing process involves:

1. **Global Routing** (`get_global_route`): Handles routing between any two network points in the entire platform, potentially across multiple NetZones. It:
   - Finds the common ancestor NetZone
   - Checks for bypass routes
   - Assembles the complete route by combining local routes

2. **Local Routing** (`get_local_route`): Implemented by each NetZone type to handle routing within that zone.
   - `FullZone`: Looks up the route in its routing table
   - `DijkstraZone`: Computes the shortest path using Dijkstra's algorithm
   - `FloydZone`: Retrieves the pre-computed path from its tables
   - Specialized zones: Use topology-specific routing algorithms

### Bypass Routes

Bypass routes are shortcuts between network points that override the normal routing process. They can optimize routing by creating direct paths between distant nodes.

Sources: [src/kernel/routing/NetZoneImpl.cpp:442-447](), [src/kernel/routing/NetZoneImpl.cpp:571-649](), [src/kernel/routing/NetZoneImpl.cpp:329-356]()

## Specialized Network Topologies

SimGrid implements several specialized network topologies commonly used in high-performance computing and data centers.

### Torus Network

A Torus network connects processing elements in an n-dimensional grid with wrap-around connections. SimGrid supports multi-dimensional torus topologies.

```mermaid
graph TD
    subgraph "2D Torus Example (3x3)"
        N00["Node(0,0)"] --- N01["Node(0,1)"]
        N01 --- N02["Node(0,2)"]
        N02 --- N00
        
        N10["Node(1,0)"] --- N11["Node(1,1)"]
        N11 --- N12["Node(1,2)"]
        N12 --- N10
        
        N20["Node(2,0)"] --- N21["Node(2,1)"]
        N21 --- N22["Node(2,2)"]
        N22 --- N20
        
        N00 --- N10
        N10 --- N20
        N20 --- N00
        
        N01 --- N11
        N11 --- N21
        N21 --- N01
        
        N02 --- N12
        N12 --- N22
        N22 --- N02
    end
```

The `TorusZone` class implements dimension-based routing, where messages travel through each dimension consecutively until reaching the destination.

Sources: [src/kernel/routing/TorusZone.cpp:24-173]()

### Fat-Tree Network

Fat-Tree is a hierarchical network topology with increasing bandwidth toward the root. It's commonly used in data centers and HPC systems.

```mermaid
graph TD
    subgraph "Fat-Tree Example"
        Core1["Core Switch 1"] --- Core2["Core Switch 2"]
        
        Core1 --- Agg1["Aggregation Switch 1"]
        Core1 --- Agg2["Aggregation Switch 2"]
        Core2 --- Agg1
        Core2 --- Agg2
        
        Agg1 --- ToR1["ToR Switch 1"]
        Agg1 --- ToR2["ToR Switch 2"]
        Agg2 --- ToR1
        Agg2 --- ToR2
        
        ToR1 --- H1["Host 1"]
        ToR1 --- H2["Host 2"]
        ToR2 --- H3["Host 3"]
        ToR2 --- H4["Host 4"]
    end
```

The `FatTreeZone` class allows the creation of fat-trees with configurable levels, number of down/up links, and link counts.

Sources: [src/kernel/routing/FatTreeZone.cpp:24-406]()

### Dragonfly Network

The Dragonfly topology is designed for large-scale systems, organized in groups, chassis, and blades.

```mermaid
graph TD
    subgraph "Dragonfly Topology"
        subgraph "Group 0"
            G0C0["Chassis 0"] --- G0C1["Chassis 1"]
            G0C0 --- G0R0["Router 0,0"]
            G0C0 --- G0R1["Router 0,1"]
            G0C1 --- G0R2["Router 1,0"]
            G0C1 --- G0R3["Router 1,1"]
            
            G0R0 --- G0H0["Host 0"]
            G0R0 --- G0H1["Host 1"]
            G0R1 --- G0H2["Host 2"]
            G0R1 --- G0H3["Host 3"]
            G0R2 --- G0H4["Host 4"]
            G0R2 --- G0H5["Host 5"]
            G0R3 --- G0H6["Host 6"]
            G0R3 --- G0H7["Host 7"]
        end
        
        subgraph "Group 1"
            G1C0["Chassis 0"] --- G1C1["Chassis 1"]
            G1C0 --- G1R0["Router 0,0"]
            G1C0 --- G1R1["Router 0,1"]
            G1C1 --- G1R2["Router 1,0"]
            G1C1 --- G1R3["Router 1,1"]
            
            G1R0 --- G1H0["Host 0"]
            G1R0 --- G1H1["Host 1"]
            G1R1 --- G1H2["Host 2"]
            G1R1 --- G1H3["Host 3"]
            G1R2 --- G1H4["Host 4"]
            G1R2 --- G1H5["Host 5"]
            G1R3 --- G1H6["Host 6"]
            G1R3 --- G1H7["Host 7"]
        end
        
        G0R0 --- G1R0
        G0R1 --- G1R1
        G0R2 --- G1R2
        G0R3 --- G1R3
    end
```

The `DragonflyZone` class implements this topology with three levels of interconnects:
- Green links (intra-chassis)
- Black links (intra-group)
- Blue links (inter-group)

Sources: [src/kernel/routing/DragonflyZone.cpp:19-327]()

## Creating and Using NetZones

### Creating NetZones

To create NetZones, you can use the methods provided by the `s4u::NetZone` class:

```cpp
NetZone* add_netzone_full(const std::string& name);
NetZone* add_netzone_star(const std::string& name);
NetZone* add_netzone_dijkstra(const std::string& name, bool cache);
NetZone* add_netzone_floyd(const std::string& name);
NetZone* add_netzone_vivaldi(const std::string& name);
NetZone* add_netzone_torus(const std::string& name, const std::vector<unsigned long>& dimensions, 
                            double bandwidth, double latency, Link::SharingPolicy sharing_policy);
NetZone* add_netzone_fatTree(const std::string& name, unsigned int n_levels,
                             const std::vector<unsigned int>& down_links, 
                             const std::vector<unsigned int>& up_links,
                             const std::vector<unsigned int>& link_counts, 
                             double bandwidth, double latency,
                             Link::SharingPolicy sharing_policy);
NetZone* add_netzone_dragonfly(const std::string& name, 
                              const std::pair<unsigned int, unsigned int>& groups,
                              const std::pair<unsigned int, unsigned int>& chassis,
                              const std::pair<unsigned int, unsigned int>& routers,
                              unsigned int nodes, double bandwidth, double latency, 
                              Link::SharingPolicy sharing_policy);
```

Sources: [src/s4u/s4u_Netzone.cpp:249-284](), [src/s4u/s4u_Netzone.cpp:389-393]()

### Populating NetZones

After creating a NetZone, you can add hosts, links, and routers:

```cpp
Host* add_host(const std::string& name, double speed);
Link* add_link(const std::string& name, double bandwidth);
SplitDuplexLink* add_split_duplex_link(const std::string& name, double bw_up, double bw_down);
NetPoint* add_router(const std::string& name);
```

Sources: [src/s4u/s4u_Netzone.cpp:286-368]()

### Defining Routes

You can define routes between hosts or NetZones:

```cpp
void add_route(const Host* src, const Host* dst, const std::vector<LinkInRoute>& link_list, bool symmetrical = true);
void add_route(const NetZone* src, const NetZone* dst, const std::vector<LinkInRoute>& link_list, bool symmetrical = true);
```

Sources: [src/s4u/s4u_Netzone.cpp:98-146]()

### Sealing NetZones

NetZones need to be sealed before use:

```cpp
NetZone* seal();
```

Sealing a NetZone finalizes its configuration and prevents further modifications. The sealing process also seals all contained hosts, links, and sub-NetZones.

Sources: [src/kernel/routing/NetZoneImpl.cpp:723-748]()

## Configuration Options

NetZones can be configured using various options, including:

| Option | Default | Description |
|--------|---------|-------------|
| `network/model` | LV08 | Specify the network model (LV08, Constant, SMPI, IB, CM02, ns-3) |
| `network/crosstraffic` | 1 | Whether cross-traffic effects should be considered |
| `network/loopback-lat` | 0 | Latency of loopback links |
| `network/loopback-bw` | 10GBps | Bandwidth of loopback links |
| `network/bandwidth-factor` | Model-specific | Factor applied to link bandwidth |
| `network/latency-factor` | Model-specific | Factor applied to link latency |
| `network/weight-S` | Model-specific | Value used for RTT-unfairness in bottleneck sharing |

Sources: [docs/source/Configuring_SimGrid.rst:126-136](), [docs/source/Configuring_SimGrid.rst:382-437](), [docs/source/Configuring_SimGrid.rst:439-449]()

## Routing Algorithms

Each NetZone type implements its own routing algorithm:

### Full Routing

`FullZone` maintains a complete routing table with explicit routes between all pairs of network points. This is the simplest but most memory-intensive approach.

Sources: [src/kernel/routing/FullZone.cpp:16-40]()

### Shortest Path Routing

- `DijkstraZone` uses Dijkstra's algorithm to compute shortest paths on demand. It can optionally cache computed routes.
- `FloydZone` uses the Floyd-Warshall algorithm to pre-compute all shortest paths.

Sources: [src/kernel/routing/DijkstraZone.cpp:35-346](), [src/kernel/routing/FloydZone.cpp:19-224]()

### Coordinate-Based Routing

`VivaldiZone` uses virtual coordinates to calculate network distances without explicitly storing routing information. It's memory-efficient for large networks.

Sources: [src/kernel/routing/VivaldiZone.cpp:21-97]()

### Topology-Specific Routing

Specialized network topologies implement custom routing algorithms tailored to their structure:

- `TorusZone`: Uses dimension-ordered routing.
- `FatTreeZone`: Uses up-down routing typical in fat-tree networks.
- `DragonflyZone`: Uses minimal routing through the hierarchy of links (green, black, blue).

Sources: [src/kernel/routing/TorusZone.cpp:65-165](), [src/kernel/routing/FatTreeZone.cpp:45-116](), [src/kernel/routing/DragonflyZone.cpp:198-324]()

## Global vs. Local Routing

The routing system in SimGrid operates on two levels:

```mermaid
flowchart TB
    subgraph "Routing Process"
        Start["Route Request"] --> Global["get_global_route()"]
        Global --> CheckBypass["Check for Bypass Route"]
        
        CheckBypass -- "Bypass exists" --> UseBypass["Use Bypass Route"]
        CheckBypass -- "No bypass" --> FindAncestor["Find Common Ancestor NetZone"]
        
        FindAncestor --> SrcRoute["Source to Gateway Route"]
        SrcRoute --> AncestorRoute["Gateway to Gateway Route"]
        AncestorRoute --> DstRoute["Gateway to Destination Route"]
        
        SrcRoute --> LocalSrc["get_local_route() in Source NetZone"]
        AncestorRoute --> LocalAncestor["get_local_route() in Ancestor NetZone"]
        DstRoute --> LocalDst["get_local_route() in Destination NetZone"]
        
        UseBypass --> BuildRoute["Build Complete Route"]
        LocalSrc --> BuildRoute
        LocalAncestor --> BuildRoute
        LocalDst --> BuildRoute
        
        BuildRoute --> End["Return Route"]
    end
```

1. **Global Routing**: Managed by `get_global_route()` in the `NetZoneImpl` class, which:
   - Finds the common ancestor of source and destination
   - Checks for bypass routes
   - Assembles the complete route from local segments

2. **Local Routing**: Each NetZone implements `get_local_route()` to determine routes within its domain using its specific algorithm.

This two-level approach allows SimGrid to efficiently route between any two points in a complex simulated network.

Sources: [src/kernel/routing/NetZoneImpl.cpp:442-447](), [src/kernel/routing/NetZoneImpl.cpp:571-649]()

---

# Page: MPI Simulation (SMPI)

# MPI Simulation (SMPI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/smpi/smpi.h](include/smpi/smpi.h)
- [include/xbt/graph.h](include/xbt/graph.h)
- [src/smpi/bindings/smpi_mpi.cpp](src/smpi/bindings/smpi_mpi.cpp)
- [src/smpi/bindings/smpi_pmpi.cpp](src/smpi/bindings/smpi_pmpi.cpp)
- [src/smpi/bindings/smpi_pmpi_coll.cpp](src/smpi/bindings/smpi_pmpi_coll.cpp)
- [src/smpi/bindings/smpi_pmpi_comm.cpp](src/smpi/bindings/smpi_pmpi_comm.cpp)
- [src/smpi/bindings/smpi_pmpi_file.cpp](src/smpi/bindings/smpi_pmpi_file.cpp)
- [src/smpi/bindings/smpi_pmpi_group.cpp](src/smpi/bindings/smpi_pmpi_group.cpp)
- [src/smpi/bindings/smpi_pmpi_info.cpp](src/smpi/bindings/smpi_pmpi_info.cpp)
- [src/smpi/bindings/smpi_pmpi_op.cpp](src/smpi/bindings/smpi_pmpi_op.cpp)
- [src/smpi/bindings/smpi_pmpi_request.cpp](src/smpi/bindings/smpi_pmpi_request.cpp)
- [src/smpi/bindings/smpi_pmpi_type.cpp](src/smpi/bindings/smpi_pmpi_type.cpp)
- [src/smpi/bindings/smpi_pmpi_win.cpp](src/smpi/bindings/smpi_pmpi_win.cpp)
- [src/smpi/include/private.hpp](src/smpi/include/private.hpp)
- [src/smpi/include/smpi_actor.hpp](src/smpi/include/smpi_actor.hpp)
- [src/smpi/include/smpi_comm.hpp](src/smpi/include/smpi_comm.hpp)
- [src/smpi/include/smpi_datatype.hpp](src/smpi/include/smpi_datatype.hpp)
- [src/smpi/include/smpi_datatype_derived.hpp](src/smpi/include/smpi_datatype_derived.hpp)
- [src/smpi/include/smpi_f2c.hpp](src/smpi/include/smpi_f2c.hpp)
- [src/smpi/include/smpi_file.hpp](src/smpi/include/smpi_file.hpp)
- [src/smpi/include/smpi_group.hpp](src/smpi/include/smpi_group.hpp)
- [src/smpi/include/smpi_info.hpp](src/smpi/include/smpi_info.hpp)
- [src/smpi/include/smpi_op.hpp](src/smpi/include/smpi_op.hpp)
- [src/smpi/include/smpi_request.hpp](src/smpi/include/smpi_request.hpp)
- [src/smpi/include/smpi_topo.hpp](src/smpi/include/smpi_topo.hpp)
- [src/smpi/include/smpi_win.hpp](src/smpi/include/smpi_win.hpp)
- [src/smpi/internals/smpi_actor.cpp](src/smpi/internals/smpi_actor.cpp)
- [src/smpi/internals/smpi_bench.cpp](src/smpi/internals/smpi_bench.cpp)
- [src/smpi/internals/smpi_deployment.cpp](src/smpi/internals/smpi_deployment.cpp)
- [src/smpi/internals/smpi_global.cpp](src/smpi/internals/smpi_global.cpp)
- [src/smpi/internals/smpi_memory.cpp](src/smpi/internals/smpi_memory.cpp)
- [src/smpi/internals/smpi_replay.cpp](src/smpi/internals/smpi_replay.cpp)
- [src/smpi/internals/smpi_shared.cpp](src/smpi/internals/smpi_shared.cpp)
- [src/smpi/mpi/smpi_comm.cpp](src/smpi/mpi/smpi_comm.cpp)
- [src/smpi/mpi/smpi_datatype.cpp](src/smpi/mpi/smpi_datatype.cpp)
- [src/smpi/mpi/smpi_datatype_derived.cpp](src/smpi/mpi/smpi_datatype_derived.cpp)
- [src/smpi/mpi/smpi_errhandler.cpp](src/smpi/mpi/smpi_errhandler.cpp)
- [src/smpi/mpi/smpi_f2c.cpp](src/smpi/mpi/smpi_f2c.cpp)
- [src/smpi/mpi/smpi_file.cpp](src/smpi/mpi/smpi_file.cpp)
- [src/smpi/mpi/smpi_group.cpp](src/smpi/mpi/smpi_group.cpp)
- [src/smpi/mpi/smpi_info.cpp](src/smpi/mpi/smpi_info.cpp)
- [src/smpi/mpi/smpi_op.cpp](src/smpi/mpi/smpi_op.cpp)
- [src/smpi/mpi/smpi_request.cpp](src/smpi/mpi/smpi_request.cpp)
- [src/smpi/mpi/smpi_topo.cpp](src/smpi/mpi/smpi_topo.cpp)
- [src/smpi/mpi/smpi_win.cpp](src/smpi/mpi/smpi_win.cpp)
- [src/xbt/graph.c](src/xbt/graph.c)

</details>



SMPI (Simulated MPI) is the component of the SimGrid platform that enables the simulation of distributed MPI applications. It provides an implementation of the MPI standard that runs within SimGrid's simulation framework, allowing users to evaluate MPI applications under various network conditions without needing the physical hardware. SMPI enables accurate performance prediction, scalability analysis, and debugging of MPI programs, facilitating the development and optimization of parallel applications.

## Architecture Overview

SMPI implements most of the MPI 3.1 standard, allowing real-world MPI applications to be run in a simulated environment. The system has multiple layers that work together to provide this functionality.

```mermaid
graph TD
    subgraph "User Interface"
        smpirun["smpirun - Execution utility"]
        smpicc["smpicc - C Compiler wrapper"]
        smpicxx["smpicxx - C++ Compiler wrapper"]
        smpif90["smpif90 - Fortran Compiler wrapper"]
        smpi_replay["SMPI Replay - Trace replay tool"]
    end
    
    subgraph "MPI API Implementation"
        MPI_Interface["MPI Standard Interface"]
        PMPI_Interface["PMPI Profiling Interface"]
        subgraph "Communication Operations"
            Point2Point["Point-to-Point (Send/Recv)"]
            Collective["Collective Operations"]
            OneWay["One-sided Communication (RMA)"]
            IO["MPI I/O"]
        end
    end
    
    subgraph "SMPI Runtime"
        Privatization["Memory Privatization"]
        Benchmarking["Performance Benchmarking"]
        Simulation["Network Simulation"]
        ActorSystem["Process Simulation (Actors)"]
    end
    
    subgraph "Core SimGrid Components"
        S4U["S4U API"]
        SimulationKernel["Simulation Kernel"]
        NetworkModel["Network Model"]
    end
    
    User["MPI Application"] --> smpirun
    User --> smpicc
    User --> smpicxx
    User --> smpif90
    
    smpirun --> MPI_Interface
    smpicc --> MPI_Interface
    smpicxx --> MPI_Interface
    smpif90 --> MPI_Interface
    smpi_replay --> MPI_Interface
    
    MPI_Interface --> PMPI_Interface
    PMPI_Interface --> Point2Point
    PMPI_Interface --> Collective
    PMPI_Interface --> OneWay
    PMPI_Interface --> IO
    
    Point2Point --> Simulation
    Collective --> Simulation
    OneWay --> Simulation
    IO --> Simulation
    
    MPI_Interface --> Privatization
    MPI_Interface --> Benchmarking
    MPI_Interface --> ActorSystem
    
    Privatization --> S4U
    Benchmarking --> S4U
    Simulation --> S4U
    ActorSystem --> S4U
    
    S4U --> SimulationKernel
    SimulationKernel --> NetworkModel
```

Sources: [src/smpi/internals/smpi_global.cpp](), [include/smpi/smpi.h](), [src/smpi/bindings/smpi_pmpi.cpp]()

## Key Components and Concepts

### MPI Implementation

SMPI implements the core features of the MPI standard, providing the expected behavior of MPI functions in a simulation environment.

#### Process Management

In SMPI, MPI processes are simulated as SimGrid actors. Each actor executes the MPI program independently, communicating with other processes through the simulated network.

```mermaid
graph TD
    subgraph "SMPI Process System"
        MPI_Comm_World["MPI_COMM_WORLD"]
        Process1["MPI Process 1 (Actor)"]
        Process2["MPI Process 2 (Actor)"]
        Process3["MPI Process 3 (Actor)"]
        ProcessN["MPI Process N (Actor)"]
        
        MPI_Init["MPI_Init()"]
        SMPI_init["SMPI_init()"]
        ActorExt["ActorExt - Process Data"]
        MPI_Finalize["MPI_Finalize()"]
    end
    
    MPI_Init --> SMPI_init
    SMPI_init --> MPI_Comm_World
    
    MPI_Comm_World --> Process1
    MPI_Comm_World --> Process2
    MPI_Comm_World --> Process3
    MPI_Comm_World --> ProcessN
    
    Process1 --> ActorExt
    Process2 --> ActorExt
    Process3 --> ActorExt
    ProcessN --> ActorExt
    
    Process1 --> MPI_Finalize
    Process2 --> MPI_Finalize
    Process3 --> MPI_Finalize
    ProcessN --> MPI_Finalize
```

Sources: [src/smpi/internals/smpi_global.cpp:536-612](), [src/smpi/internals/smpi_actor.cpp]()

#### Communication Infrastructure

SMPI simulates the MPI communication patterns, including point-to-point and collective operations, using SimGrid's simulated network.

##### Point-to-Point Communication

The core of MPI's communication is handled through `MPI_Request` objects that manage both synchronous and asynchronous communications.

```mermaid
sequenceDiagram
    participant Sender as "Sender Process"
    participant Request as "MPI_Request"
    participant Mailbox as "Simulated Mailbox"
    participant Receiver as "Receiver Process"
    
    Sender->>Request: MPI_Isend(buf, count, type, dst, tag, comm, &request)
    Request->>Mailbox: Create comm request for (src, dst, tag)
    Sender->>Sender: Continue execution
    
    Receiver->>Request: MPI_Irecv(buf, count, type, src, tag, comm, &request)
    Request->>Mailbox: Check for matching send
    Mailbox-->>Request: Match found
    Request-->>Receiver: Set request status
    
    Receiver->>Request: MPI_Wait(request, status)
    Request->>Receiver: Blocking wait until completion
    
    Mailbox->>Request: Transfer data (simulated network time)
    Request-->>Receiver: Complete and return
```

Sources: [src/smpi/mpi/smpi_request.cpp:231-367](), [src/smpi/bindings/smpi_pmpi_request.cpp]()

##### Collective Operations

SMPI implements collective operations like broadcast, gather, and reduce with multiple algorithm variants.

```mermaid
graph TD
    subgraph "MPI Collective Operations"
        Barrier["MPI_Barrier"]
        Bcast["MPI_Bcast"]
        Gather["MPI_Gather"]
        Scatter["MPI_Scatter"]
        Allgather["MPI_Allgather"]
        Alltoall["MPI_Alltoall"]
        Reduce["MPI_Reduce"]
        Allreduce["MPI_Allreduce"]
    end
    
    subgraph "Collective Implementation"
        Algorithms["Multiple Algorithm Implementations"]
        PointToPoint["Point-to-Point Communications"]
        TreeBased["Tree-based Algorithms"]
        RingBased["Ring-based Algorithms"]
    end
    
    Barrier --> Algorithms
    Bcast --> Algorithms
    Gather --> Algorithms
    Scatter --> Algorithms
    Allgather --> Algorithms
    Alltoall --> Algorithms
    Reduce --> Algorithms
    Allreduce --> Algorithms
    
    Algorithms --> PointToPoint
    Algorithms --> TreeBased
    Algorithms --> RingBased
```

Sources: [src/smpi/bindings/smpi_pmpi_coll.cpp](), [src/smpi/colls/]()

### Memory Management

SMPI provides sophisticated memory management to enable the simulation of multiple MPI processes within a single OS process.

#### Privatization

SMPI can privatize global variables to avoid interference between simulated MPI processes. It offers several privatization strategies:

```mermaid
graph TD
    subgraph "Memory Privatization Techniques"
        MMAP["MMAP Strategy"]
        DLOPEN["DLOPEN Strategy (Default)"]
        SharedMalloc["Shared Memory Allocation"]
    end
    
    subgraph "Implementation"
        DataSegment["Process Data Segment"]
        PrivateCopy["Private Variable Copies"]
        SegmentSwitch["Segment Switching"]
    end
    
    MMAP --> DataSegment
    MMAP --> PrivateCopy
    MMAP --> SegmentSwitch
    
    DLOPEN --> PrivateCopy
    
    SharedMalloc --> SharedData["Shared Data Between Processes"]
    SharedMalloc --> PrivateData["Process-Private Data"]
```

Sources: [src/smpi/internals/smpi_memory.cpp](), [src/smpi/internals/smpi_shared.cpp]()

### SMPI Runtime

The SMPI runtime manages the execution of MPI applications, handling process creation, scheduling, and simulation coordination.

#### Initialization Process

When an MPI application starts, SMPI initializes the simulation environment and sets up the necessary data structures.

```mermaid
sequenceDiagram
    participant App as "MPI Application"
    participant SMPI as "SMPI Runtime"
    participant Engine as "SimGrid Engine"
    participant Actors as "SimGrid Actors"
    
    App->>SMPI: MPI_Init()
    SMPI->>Engine: Initialize simulation
    SMPI->>SMPI: Set up MPI_COMM_WORLD
    SMPI->>SMPI: Initialize process data
    SMPI->>Actors: Create actors for MPI processes
    
    loop For each MPI process
        Actors->>SMPI: Initialize privatization
        Actors->>SMPI: Register in communicator
    end
    
    SMPI-->>App: Return to application
    
    App->>SMPI: MPI_Finalize()
    SMPI->>SMPI: Clean up resources
    SMPI->>Engine: Finalize simulation
```

Sources: [src/smpi/internals/smpi_global.cpp:537-612](), [src/smpi/bindings/smpi_pmpi.cpp:37-81]()

## SMPI Tools and Utilities

SMPI provides several tools to compile, run, and analyze MPI applications in the simulation environment.

### Compilation Tools

SMPI provides compiler wrappers similar to those in standard MPI implementations:

- `smpicc`: C compiler wrapper
- `smpicxx`: C++ compiler wrapper
- `smpif90`/`smpiff`: Fortran compiler wrappers

These wrappers compile the application code with the necessary flags and link it against the SMPI library.

### Execution Tool: smpirun

The `smpirun` command is used to launch MPI applications in the SMPI simulation environment:

```
smpirun -np <num_processes> -platform <platform_file> <mpi_program> [program_args]
```

`smpirun` sets up the simulation environment, creates the simulated processes, and manages their execution.

### Trace Replay

SMPI includes a trace replay functionality that allows execution of MPI communication patterns from trace files without running the actual application code.

```mermaid
graph TD
    subgraph "SMPI Replay System"
        TraceFile["MPI Trace File"]
        ReplayTool["smpi_replay Tool"]
        ActionParser["Action Parsers"]
        ActionKernel["Action Kernels"]
    end
    
    subgraph "Simulated Actions"
        SendRecv["Send/Recv Actions"]
        Compute["Compute Actions"]
        Collective["Collective Actions"]
        Wait["Wait/Test Actions"]
    end
    
    TraceFile --> ReplayTool
    ReplayTool --> ActionParser
    ActionParser --> ActionKernel
    
    ActionKernel --> SendRecv
    ActionKernel --> Compute
    ActionKernel --> Collective
    ActionKernel --> Wait
    
    SendRecv --> SimulatedNetwork["Simulated Network"]
    Compute --> SimulatedCPU["Simulated CPU"]
    Collective --> SimulatedNetwork
    Wait --> RequestStorage["Request Storage"]
```

Sources: [src/smpi/internals/smpi_replay.cpp]()

## Advanced Features

### Performance Benchmarking

SMPI can measure and inject realistic computation times through benchmarking facilities.

```mermaid
graph TD
    subgraph "SMPI Benchmarking"
        smpi_bench_begin["smpi_bench_begin()"]
        smpi_bench_end["smpi_bench_end()"]
        Timer["OS Thread Timer"]
        PAPI["PAPI Performance Counters"]
    end
    
    subgraph "Computation Simulation"
        execute_flops["smpi_execute_flops()"]
        execute["smpi_execute()"]
        adjust_speed["smpi_adjust_comp_speed()"]
    end
    
    MPICode["MPI Application Code"] --> smpi_bench_begin
    smpi_bench_begin --> Timer
    Timer --> ComputationCode["Computation Code"]
    ComputationCode --> smpi_bench_end
    smpi_bench_end --> Timer
    
    Timer --> execute
    execute --> execute_flops
    adjust_speed --> execute_flops
    
    PAPI --> smpi_bench_end
```

Sources: [src/smpi/internals/smpi_bench.cpp]()

### RMA Operations

SMPI implements Remote Memory Access (RMA) operations that allow one-sided communications.

```mermaid
graph TD
    subgraph "RMA Operations"
        MPI_Win_create["MPI_Win_create()"]
        MPI_Win_allocate["MPI_Win_allocate()"]
        MPI_Put["MPI_Put()"]
        MPI_Get["MPI_Get()"]
        MPI_Accumulate["MPI_Accumulate()"]
    end
    
    subgraph "Synchronization"
        MPI_Win_fence["MPI_Win_fence()"]
        MPI_Win_lock["MPI_Win_lock()"]
        MPI_Win_unlock["MPI_Win_unlock()"]
        MPI_Win_flush["MPI_Win_flush()"]
    end
    
    MPI_Win_create --> WindowObj["Window Object"]
    MPI_Win_allocate --> WindowObj
    
    WindowObj --> MPI_Win_fence
    MPI_Win_fence --> MPI_Put
    MPI_Win_fence --> MPI_Get
    MPI_Win_fence --> MPI_Accumulate
    
    WindowObj --> MPI_Win_lock
    MPI_Win_lock --> MPI_Put
    MPI_Win_lock --> MPI_Get
    MPI_Win_lock --> MPI_Accumulate
    MPI_Put --> MPI_Win_unlock
    MPI_Get --> MPI_Win_unlock
    MPI_Accumulate --> MPI_Win_unlock
    
    MPI_Put --> MPI_Win_flush
    MPI_Get --> MPI_Win_flush
    MPI_Accumulate --> MPI_Win_flush
```

Sources: [src/smpi/mpi/smpi_win.cpp](), [src/smpi/bindings/smpi_pmpi_win.cpp]()

## Usage Example

Below is a basic example of how to use SMPI to run an MPI application:

1. Compile the MPI application using the SMPI compiler wrappers:
   ```
   smpicc -o mpi_app mpi_app.c
   ```

2. Create a platform file describing the simulated environment (e.g., platform.xml)

3. Run the application using smpirun:
   ```
   smpirun -np 4 -platform platform.xml -hostfile hostfile mpi_app
   ```

This will simulate the execution of `mpi_app` with 4 MPI processes on the platform described in platform.xml.

## Key Configuration Options

SMPI provides various configuration options to control its behavior:

| Option | Description | Default |
|--------|-------------|---------|
| smpi/host-speed | Speed of the host in flops/s | 1e9 |
| smpi/privatize | Strategy for privatizing global variables | dlopen |
| smpi/simulate-computation | Whether to simulate computation times | true |
| smpi/shared-malloc | Method for sharing memory between processes | global |
| smpi/display-alloc | Display allocations in SMPI_SHARED_MALLOC | false |
| smpi/keep-temps | Keep temporary files on exit | false |
| smpi/wtime | Minimum time to inject inside MPI_Wtime() | 10ns |

Sources: [src/smpi/internals/smpi_global.cpp:84-117](), [src/smpi/internals/smpi_bench.cpp:35-38]()

## Integration with SimGrid

SMPI is tightly integrated with SimGrid's simulation capabilities. It uses the S4U API for actor (process) management, the simulation kernel for event scheduling, and the network models for communication simulation.

```mermaid
graph TD
    subgraph "SMPI"
        MPI_Interface["MPI Interface"]
        Request["Request Management"]
        Comm["Communicator Management"]
        Datatype["Datatype Management"]
    end
    
    subgraph "SimGrid Core"
        S4U_Actor["S4U Actor API"]
        S4U_Comm["S4U Communication API"]
        S4U_Exec["S4U Execution API"]
        SimulationKernel["Simulation Kernel"]
    end
    
    subgraph "SimGrid Models"
        NetworkModel["Network Models"]
        CPUModel["CPU Models"]
        StorageModel["Storage Models"]
    end
    
    MPI_Interface --> Request
    MPI_Interface --> Comm
    MPI_Interface --> Datatype
    
    Request --> S4U_Comm
    Comm --> S4U_Actor
    
    S4U_Actor --> SimulationKernel
    S4U_Comm --> SimulationKernel
    S4U_Exec --> SimulationKernel
    
    SimulationKernel --> NetworkModel
    SimulationKernel --> CPUModel
    SimulationKernel --> StorageModel
```

Sources: [src/smpi/internals/smpi_global.cpp](), [src/smpi/mpi/smpi_comm.cpp](), [src/smpi/mpi/smpi_request.cpp]()

## Conclusion

SMPI provides a comprehensive implementation of the MPI standard for simulation purposes. It enables researchers and developers to study the behavior of MPI applications in various simulated environments without needing the actual hardware. By leveraging SimGrid's simulation capabilities, SMPI offers a powerful platform for performance prediction, optimization, and debugging of parallel applications.

---

# Page: SMPI Architecture

# SMPI Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/smpi/smpi.h](include/smpi/smpi.h)
- [include/xbt/graph.h](include/xbt/graph.h)
- [src/smpi/bindings/smpi_mpi.cpp](src/smpi/bindings/smpi_mpi.cpp)
- [src/smpi/bindings/smpi_pmpi.cpp](src/smpi/bindings/smpi_pmpi.cpp)
- [src/smpi/bindings/smpi_pmpi_coll.cpp](src/smpi/bindings/smpi_pmpi_coll.cpp)
- [src/smpi/bindings/smpi_pmpi_comm.cpp](src/smpi/bindings/smpi_pmpi_comm.cpp)
- [src/smpi/bindings/smpi_pmpi_file.cpp](src/smpi/bindings/smpi_pmpi_file.cpp)
- [src/smpi/bindings/smpi_pmpi_group.cpp](src/smpi/bindings/smpi_pmpi_group.cpp)
- [src/smpi/bindings/smpi_pmpi_info.cpp](src/smpi/bindings/smpi_pmpi_info.cpp)
- [src/smpi/bindings/smpi_pmpi_op.cpp](src/smpi/bindings/smpi_pmpi_op.cpp)
- [src/smpi/bindings/smpi_pmpi_request.cpp](src/smpi/bindings/smpi_pmpi_request.cpp)
- [src/smpi/bindings/smpi_pmpi_type.cpp](src/smpi/bindings/smpi_pmpi_type.cpp)
- [src/smpi/bindings/smpi_pmpi_win.cpp](src/smpi/bindings/smpi_pmpi_win.cpp)
- [src/smpi/include/private.hpp](src/smpi/include/private.hpp)
- [src/smpi/include/smpi_actor.hpp](src/smpi/include/smpi_actor.hpp)
- [src/smpi/include/smpi_comm.hpp](src/smpi/include/smpi_comm.hpp)
- [src/smpi/include/smpi_datatype.hpp](src/smpi/include/smpi_datatype.hpp)
- [src/smpi/include/smpi_datatype_derived.hpp](src/smpi/include/smpi_datatype_derived.hpp)
- [src/smpi/include/smpi_f2c.hpp](src/smpi/include/smpi_f2c.hpp)
- [src/smpi/include/smpi_file.hpp](src/smpi/include/smpi_file.hpp)
- [src/smpi/include/smpi_group.hpp](src/smpi/include/smpi_group.hpp)
- [src/smpi/include/smpi_info.hpp](src/smpi/include/smpi_info.hpp)
- [src/smpi/include/smpi_op.hpp](src/smpi/include/smpi_op.hpp)
- [src/smpi/include/smpi_request.hpp](src/smpi/include/smpi_request.hpp)
- [src/smpi/include/smpi_topo.hpp](src/smpi/include/smpi_topo.hpp)
- [src/smpi/include/smpi_win.hpp](src/smpi/include/smpi_win.hpp)
- [src/smpi/internals/smpi_actor.cpp](src/smpi/internals/smpi_actor.cpp)
- [src/smpi/internals/smpi_bench.cpp](src/smpi/internals/smpi_bench.cpp)
- [src/smpi/internals/smpi_deployment.cpp](src/smpi/internals/smpi_deployment.cpp)
- [src/smpi/internals/smpi_global.cpp](src/smpi/internals/smpi_global.cpp)
- [src/smpi/internals/smpi_memory.cpp](src/smpi/internals/smpi_memory.cpp)
- [src/smpi/internals/smpi_replay.cpp](src/smpi/internals/smpi_replay.cpp)
- [src/smpi/internals/smpi_shared.cpp](src/smpi/internals/smpi_shared.cpp)
- [src/smpi/mpi/smpi_comm.cpp](src/smpi/mpi/smpi_comm.cpp)
- [src/smpi/mpi/smpi_datatype.cpp](src/smpi/mpi/smpi_datatype.cpp)
- [src/smpi/mpi/smpi_datatype_derived.cpp](src/smpi/mpi/smpi_datatype_derived.cpp)
- [src/smpi/mpi/smpi_errhandler.cpp](src/smpi/mpi/smpi_errhandler.cpp)
- [src/smpi/mpi/smpi_f2c.cpp](src/smpi/mpi/smpi_f2c.cpp)
- [src/smpi/mpi/smpi_file.cpp](src/smpi/mpi/smpi_file.cpp)
- [src/smpi/mpi/smpi_group.cpp](src/smpi/mpi/smpi_group.cpp)
- [src/smpi/mpi/smpi_info.cpp](src/smpi/mpi/smpi_info.cpp)
- [src/smpi/mpi/smpi_op.cpp](src/smpi/mpi/smpi_op.cpp)
- [src/smpi/mpi/smpi_request.cpp](src/smpi/mpi/smpi_request.cpp)
- [src/smpi/mpi/smpi_topo.cpp](src/smpi/mpi/smpi_topo.cpp)
- [src/smpi/mpi/smpi_win.cpp](src/smpi/mpi/smpi_win.cpp)
- [src/xbt/graph.c](src/xbt/graph.c)

</details>



This document describes the architecture of SMPI (Simulated MPI) within the SimGrid framework. SMPI provides a full implementation of the Message Passing Interface (MPI) standard that runs within SimGrid's simulation environment, allowing users to test and evaluate MPI applications without requiring a physical cluster. For information about MPI simulation techniques and usage, see the SMPI User Guide.

## Overview

SMPI is a crucial component of SimGrid that enables the simulation of MPI applications. It implements the MPI standard while leveraging SimGrid's simulation kernel to model network and computational resources accurately. The architecture of SMPI consists of several interconnected layers and components that work together to provide a realistic simulation environment for MPI applications.

```mermaid
graph TD
    subgraph "User Interface"
        MPI_App["MPI Application"]
        SMPI_Tools["SMPI Tools (smpirun, smpicc)"]
    end
    
    subgraph "SMPI Runtime"
        MPI_Interface["MPI Interface"]
        PMPI_Layer["PMPI Implementation Layer"]
        Request_System["Request Management"]
        Comm_System["Communicator System"]
        Datatype_System["Datatype System"]
        Collective_Ops["Collective Operations"]
        Memory_Mgmt["Memory Management"]
    end
    
    subgraph "SimGrid Core"
        Actor_System["Actor System"]
        Resource_Models["Resource Models"]
        Network_Model["Network Simulation"]
    end
    
    MPI_App -->|"Uses"| MPI_Interface
    SMPI_Tools -->|"Launches"| MPI_App
    MPI_Interface -->|"Calls"| PMPI_Layer
    PMPI_Layer -->|"Uses"| Request_System
    PMPI_Layer -->|"Uses"| Comm_System
    PMPI_Layer -->|"Uses"| Datatype_System
    PMPI_Layer -->|"Uses"| Collective_Ops
    PMPI_Layer -->|"Uses"| Memory_Mgmt
    
    Request_System -->|"Creates Activities"| Actor_System
    Comm_System -->|"Uses"| Actor_System
    Collective_Ops -->|"Uses"| Network_Model
    Actor_System -->|"Uses"| Resource_Models
    Actor_System -->|"Uses"| Network_Model
```

Sources: [src/smpi/internals/smpi_global.cpp](), [include/smpi/smpi.h](), [src/smpi/include/private.hpp]()

## Core Components

SMPI consists of several core components that work together to provide a complete MPI implementation within SimGrid:

### Process Management

In SMPI, each MPI process is represented by a SimGrid actor. These actors execute the MPI application code and interact through simulated communications.

```mermaid
classDiagram
    class Actor {
        +get_pid()
        +sleep_for()
        +exec_init()
    }
    
    class ActorExt {
        -MPI_Comm comm_world
        -MPI_Comm comm_self
        -MPI_Info info_env
        -SmpiProcessState state
        -xbt_os_timer_t timer
        +mark_as_initialized()
        +mark_as_finalized()
    }
    
    class SmpiProcessState {
        <<enumeration>>
        UNINITIALIZED
        INITIALIZING
        INITIALIZED
        FINALIZING
        FINALIZED
    }
    
    Actor "1" *-- "1" ActorExt : extension
    ActorExt -- SmpiProcessState : uses
```

Sources: [src/smpi/include/smpi_actor.hpp](), [src/smpi/internals/smpi_actor.cpp](), [src/smpi/internals/smpi_global.cpp:99-115]()

### Request Handling

The `Request` class is central to SMPI's implementation of MPI communication. It manages point-to-point communications, asynchronous operations, request matching, and integration with SimGrid's activity system.

```mermaid
classDiagram
    class Request {
        -void* buf_
        -MPI_Datatype type_
        -size_t size_
        -aid_t src_
        -aid_t dst_
        -int tag_
        -MPI_Comm comm_
        -unsigned flags_
        -MPI_Op op_
        +static isend()
        +static irecv()
        +static wait()
        +static test()
        +static cancel()
        +static waitall()
    }
    
    class Activity {
        <<interface>>
        +get_state()
        +cancel()
        +wait()
    }
    
    class CommImpl {
        -void* src_buff_
        -void* dst_buff_
        -size_t size_
        -Actor* src_actor_
        -Actor* dst_actor_
    }
    
    Request ..> CommImpl : creates/uses
    CommImpl --|> Activity : implements
```

Sources: [src/smpi/include/smpi_request.hpp](), [src/smpi/mpi/smpi_request.cpp](), [src/smpi/bindings/smpi_pmpi_request.cpp]()

### Communicator System

The `Comm` class implements MPI communicators, which define the scope and context for communication operations:

```mermaid
classDiagram
    class Comm {
        -MPI_Group group_
        -MPI_Topology topo_
        -bool is_smp_comm_
        -int id_
        -std::string name_
        +rank()
        +size()
        +dup()
        +split()
        +group()
        +barrier()
        +init_smp()
    }
    
    class Group {
        -std::vector~int~ rank_to_pid_map_
        -std::vector~int~ pid_to_rank_map_
        -int refcount_
        +size()
        +rank()
        +actor()
        +compare()
        +union()
        +intersection()
    }
    
    Comm "1" --> "1" Group : uses
    Comm "1" --> "0..1" Topology : may have
```

Sources: [src/smpi/include/smpi_comm.hpp](), [src/smpi/mpi/smpi_comm.cpp](), [src/smpi/include/smpi_group.hpp](), [src/smpi/mpi/smpi_group.cpp]()

### Datatype System

SMPI's datatype system handles primitive and derived MPI datatypes for serialization and deserialization of data:

```mermaid
classDiagram
    class Datatype {
        -std::string name_
        -int id_
        -size_t size_
        -MPI_Aint lb_
        -MPI_Aint ub_
        -int flags_
        +size()
        +extent()
        +get_name()
        +is_valid()
        +serialize()
        +unserialize()
    }
    
    class DatatypeDerived {
        +serialize()
        +unserialize()
    }
    
    DatatypeDerived --|> Datatype : extends
```

Sources: [src/smpi/include/smpi_datatype.hpp](), [src/smpi/mpi/smpi_datatype.cpp]()

### Collective Operations

SMPI implements collective operations like broadcast, gather, and reduce through specific algorithms:

```mermaid
classDiagram
    class Colls {
        <<namespace>>
        +barrier()
        +bcast()
        +reduce()
        +allreduce()
        +alltoall()
        +gather()
        +scatter()
    }
    
    class CollectiveAlgorithm {
        <<interface>>
        +execute()
    }
    
    class Barrier_default {
        +barrier()
    }
    
    class Bcast_binomial_tree {
        +bcast()
    }
    
    class Bcast_flattree {
        +bcast()
    }
    
    Colls ..> CollectiveAlgorithm : uses
    Barrier_default ..|> CollectiveAlgorithm : implements
    Bcast_binomial_tree ..|> CollectiveAlgorithm : implements
    Bcast_flattree ..|> CollectiveAlgorithm : implements
```

Sources: [src/smpi/bindings/smpi_pmpi_coll.cpp](), [src/smpi/internals/smpi_coll.hpp]()

## Communication Flow

SMPI implements MPI communication operations using SimGrid's activity system. Here's how point-to-point communications work:

```mermaid
sequenceDiagram
    participant Sender as "Sender Process"
    participant Request as "SMPI Request System"
    participant Activity as "SimGrid Activity System"
    participant Mailbox as "SimGrid Mailbox"
    participant Receiver as "Receiver Process"

    Sender->>Request: MPI_Send/MPI_Isend
    Request->>Activity: Create CommImpl activity
    Activity->>Mailbox: Put comm request
    
    alt Synchronous (MPI_Send)
        Activity->>Sender: Block until matched
    else Asynchronous (MPI_Isend)
        Activity->>Sender: Return request handle
    end
    
    Receiver->>Request: MPI_Recv/MPI_Irecv
    Request->>Mailbox: Match with pending comm
    Mailbox-->>Activity: Match found
    Activity->>Activity: Transfer data
    Activity-->>Receiver: Complete communication
```

Sources: [src/smpi/mpi/smpi_request.cpp:182-406](), [src/smpi/bindings/smpi_pmpi_request.cpp]()

## Memory Management

SMPI uses several sophisticated memory management techniques to efficiently simulate MPI applications:

### Privatization Strategies

SMPI provides different privatization strategies to ensure each simulated MPI process has its own view of global variables:

```mermaid
graph TD
    subgraph "Global Variable Privatization"
        MMAP["MMAP Strategy"]
        DLOPEN["DLOPEN Strategy"]
        NONE["No Privatization"]
        
        MMAP --> map_segments["Map memory segments per process"]
        DLOPEN --> copy_executable["Copy executable per process"]
        NONE --> shared_globals["Share global variables"]
    end
    
    subgraph "SMPI Process"
        P1["Process 1"]
        P2["Process 2"]
        P3["Process 3"]
    end
    
    P1 --> proc1_segment["Private memory segment"]
    P2 --> proc2_segment["Private memory segment"]
    P3 --> proc3_segment["Private memory segment"]
```

Sources: [src/smpi/internals/smpi_memory.cpp](), [src/smpi/internals/smpi_global.cpp:397-535]()

### Shared Memory Optimizations

SMPI optimizes memory usage by sharing memory between simulated processes when possible:

```mermaid
graph TD
    subgraph "Shared Memory Optimizations"
        SMPI_SHARED_MALLOC["SMPI_SHARED_MALLOC"]
        SMPI_SHARED_CALL["SMPI_SHARED_CALL"]
    end
    
    SMPI_SHARED_MALLOC --> detect_identical["Detect identical allocations"]
    detect_identical --> share_memory["Share memory between processes"]
    
    SMPI_SHARED_CALL --> cache_results["Cache function results"]
    cache_results --> reuse_computation["Reuse computation results"]
```

Sources: [src/smpi/internals/smpi_shared.cpp](), [src/smpi/internals/smpi_bench.cpp]()

## Runtime Environment

### SMPI Execution Model

SMPI executes MPI applications within a simulated environment, where:

1. The application is compiled with special wrappers (`smpicc`, `smpicxx`, etc.)
2. The compiled application is run using `smpirun`, which sets up the simulation environment
3. Each MPI process is simulated as a SimGrid actor
4. MPI calls are intercepted and simulated using SimGrid's simulation capabilities

```mermaid
graph TD
    subgraph "Compilation Phase"
        source["MPI Source Code"]
        smpicc["smpicc/smpicxx/smpif90"]
        executable["SMPI Executable"]
        
        source --> smpicc
        smpicc --> executable
    end
    
    subgraph "Execution Phase"
        smpirun["smpirun"]
        simgrid["SimGrid Engine"]
        actors["SimGrid Actors"]
        
        smpirun --> simgrid
        simgrid --> actors
        executable --> actors
    end
    
    subgraph "MPI Simulation"
        MPI_Call["MPI Call (e.g., MPI_Send)"]
        PMPI_Implementation["PMPI Implementation"]
        SimGrid_Activity["SimGrid Activity"]
        
        MPI_Call --> PMPI_Implementation
        PMPI_Implementation --> SimGrid_Activity
    end
```

Sources: [src/smpi/internals/smpi_global.cpp:537-612](), [src/smpi/internals/smpi_deployment.cpp]()

### Trace Replay

SMPI can replay MPI application traces, allowing simulation without executing the actual application code:

```mermaid
graph TD
    subgraph "Trace Replay"
        trace_file["MPI Trace File"]
        smpi_replay["SMPI Replay Engine"]
        actions["Simulated MPI Actions"]
        
        trace_file --> smpi_replay
        smpi_replay --> actions
        actions --> results["Simulation Results"]
    end
    
    subgraph "Action Types"
        compute["Compute"]
        send["Send/Recv"]
        collective["Collective Operations"]
        
        actions --> compute
        actions --> send
        actions --> collective
    end
```

Sources: [src/smpi/internals/smpi_replay.cpp]()

## Advanced Features

### Performance Benchmarking and Time Control

SMPI can control the timing of MPI operations to accurately simulate performance characteristics:

```mermaid
graph TD
    subgraph "Benchmarking and Timing"
        bench_begin["smpi_bench_begin()"]
        bench_end["smpi_bench_end()"]
        execute["smpi_execute()"]
        wtime["MPI_Wtime()"]
    end
    
    bench_begin --> switch_context["Switch to process context"]
    bench_end --> compute_simulation["Simulate computation time"]
    execute --> inject_delay["Inject simulation delay"]
    wtime --> simulated_time["Return simulated time"]
```

Sources: [src/smpi/internals/smpi_bench.cpp]()

## Implementation Details

### Request Flags and States

SMPI uses various flags to track the state and type of requests:

```
MPI_REQ_PERSISTENT     = 0x1
MPI_REQ_NON_PERSISTENT = 0x2
MPI_REQ_SEND           = 0x4
MPI_REQ_RECV           = 0x8
MPI_REQ_PROBE          = 0x10
MPI_REQ_ISEND          = 0x20
MPI_REQ_SSEND          = 0x40
MPI_REQ_PREPARED       = 0x80
MPI_REQ_FINISHED       = 0x100
MPI_REQ_RMA            = 0x200
MPI_REQ_ACCUMULATE     = 0x400
MPI_REQ_GENERALIZED    = 0x800
MPI_REQ_COMPLETE       = 0x1000
MPI_REQ_BSEND          = 0x2000
MPI_REQ_MATCHED        = 0x4000
MPI_REQ_CANCELLED      = 0x8000
MPI_REQ_NBC            = 0x10000
```

Sources: [src/smpi/include/private.hpp:17-33]()

### Communicator Initialization and Topology

SMPI can optimize communications by detecting shared-memory processes within a node:

```mermaid
graph TD
    comm_world["MPI_COMM_WORLD"]
    init_smp["init_smp()"]
    find_leaders["find_leaders()"]
    create_intra["create intra_comm"]
    create_inter["create leaders_comm"]
    
    comm_world --> init_smp
    init_smp --> find_leaders
    find_leaders --> create_intra
    find_leaders --> create_inter
```

Sources: [src/smpi/mpi/smpi_comm.cpp:373-460]()

## Integration with SimGrid

SMPI is tightly integrated with SimGrid's simulation capabilities. It uses SimGrid's actor system to represent MPI processes, mailboxes for communication, and the simulation kernel for timing and resource modeling.

```mermaid
graph TD
    subgraph "SMPI"
        MPI_Interface["MPI Interface"]
        SMPI_Process["SMPI Process"]
        SMPI_Request["SMPI Request"]
    end
    
    subgraph "SimGrid"
        S4U_Actor["s4u::Actor"]
        S4U_Mailbox["s4u::Mailbox"]
        S4U_Exec["s4u::Exec"]
        S4U_Comm["s4u::Comm"]
        S4U_Engine["s4u::Engine"]
    end
    
    SMPI_Process -->|"extends"| S4U_Actor
    SMPI_Request -->|"uses"| S4U_Mailbox
    SMPI_Request -->|"creates"| S4U_Comm
    MPI_Interface -->|"calls"| S4U_Engine
    SMPI_Process -->|"creates"| S4U_Exec
```

Sources: [src/smpi/mpi/smpi_request.cpp](), [src/smpi/internals/smpi_global.cpp]()

## Summary

SMPI provides a complete MPI implementation in a simulated environment. It uses SimGrid's simulation capabilities to model network and computational resources, allowing accurate performance evaluation of MPI applications. The architecture consists of several components that manage processes, communication, memory, and collective operations, all working together to provide a realistic simulation environment for MPI applications.

Sources: [src/smpi/internals/smpi_global.cpp](), [include/smpi/smpi.h](), [src/smpi/include/private.hpp]()

---

# Page: SMPI Runtime and Compilation

# SMPI Runtime and Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/smpi/bindings/smpi_mpi.cpp](src/smpi/bindings/smpi_mpi.cpp)
- [src/smpi/bindings/smpi_pmpi.cpp](src/smpi/bindings/smpi_pmpi.cpp)
- [src/smpi/bindings/smpi_pmpi_coll.cpp](src/smpi/bindings/smpi_pmpi_coll.cpp)
- [src/smpi/bindings/smpi_pmpi_comm.cpp](src/smpi/bindings/smpi_pmpi_comm.cpp)
- [src/smpi/bindings/smpi_pmpi_file.cpp](src/smpi/bindings/smpi_pmpi_file.cpp)
- [src/smpi/bindings/smpi_pmpi_group.cpp](src/smpi/bindings/smpi_pmpi_group.cpp)
- [src/smpi/bindings/smpi_pmpi_info.cpp](src/smpi/bindings/smpi_pmpi_info.cpp)
- [src/smpi/bindings/smpi_pmpi_op.cpp](src/smpi/bindings/smpi_pmpi_op.cpp)
- [src/smpi/bindings/smpi_pmpi_request.cpp](src/smpi/bindings/smpi_pmpi_request.cpp)
- [src/smpi/bindings/smpi_pmpi_type.cpp](src/smpi/bindings/smpi_pmpi_type.cpp)
- [src/smpi/bindings/smpi_pmpi_win.cpp](src/smpi/bindings/smpi_pmpi_win.cpp)
- [src/smpi/include/private.hpp](src/smpi/include/private.hpp)
- [src/smpi/include/smpi_actor.hpp](src/smpi/include/smpi_actor.hpp)
- [src/smpi/include/smpi_comm.hpp](src/smpi/include/smpi_comm.hpp)
- [src/smpi/include/smpi_datatype.hpp](src/smpi/include/smpi_datatype.hpp)
- [src/smpi/include/smpi_datatype_derived.hpp](src/smpi/include/smpi_datatype_derived.hpp)
- [src/smpi/include/smpi_f2c.hpp](src/smpi/include/smpi_f2c.hpp)
- [src/smpi/include/smpi_file.hpp](src/smpi/include/smpi_file.hpp)
- [src/smpi/include/smpi_group.hpp](src/smpi/include/smpi_group.hpp)
- [src/smpi/include/smpi_info.hpp](src/smpi/include/smpi_info.hpp)
- [src/smpi/include/smpi_op.hpp](src/smpi/include/smpi_op.hpp)
- [src/smpi/include/smpi_request.hpp](src/smpi/include/smpi_request.hpp)
- [src/smpi/include/smpi_topo.hpp](src/smpi/include/smpi_topo.hpp)
- [src/smpi/include/smpi_win.hpp](src/smpi/include/smpi_win.hpp)
- [src/smpi/internals/smpi_actor.cpp](src/smpi/internals/smpi_actor.cpp)
- [src/smpi/internals/smpi_bench.cpp](src/smpi/internals/smpi_bench.cpp)
- [src/smpi/internals/smpi_deployment.cpp](src/smpi/internals/smpi_deployment.cpp)
- [src/smpi/internals/smpi_global.cpp](src/smpi/internals/smpi_global.cpp)
- [src/smpi/internals/smpi_memory.cpp](src/smpi/internals/smpi_memory.cpp)
- [src/smpi/internals/smpi_replay.cpp](src/smpi/internals/smpi_replay.cpp)
- [src/smpi/internals/smpi_shared.cpp](src/smpi/internals/smpi_shared.cpp)
- [src/smpi/mpi/smpi_comm.cpp](src/smpi/mpi/smpi_comm.cpp)
- [src/smpi/mpi/smpi_datatype.cpp](src/smpi/mpi/smpi_datatype.cpp)
- [src/smpi/mpi/smpi_datatype_derived.cpp](src/smpi/mpi/smpi_datatype_derived.cpp)
- [src/smpi/mpi/smpi_errhandler.cpp](src/smpi/mpi/smpi_errhandler.cpp)
- [src/smpi/mpi/smpi_f2c.cpp](src/smpi/mpi/smpi_f2c.cpp)
- [src/smpi/mpi/smpi_file.cpp](src/smpi/mpi/smpi_file.cpp)
- [src/smpi/mpi/smpi_group.cpp](src/smpi/mpi/smpi_group.cpp)
- [src/smpi/mpi/smpi_info.cpp](src/smpi/mpi/smpi_info.cpp)
- [src/smpi/mpi/smpi_op.cpp](src/smpi/mpi/smpi_op.cpp)
- [src/smpi/mpi/smpi_request.cpp](src/smpi/mpi/smpi_request.cpp)
- [src/smpi/mpi/smpi_topo.cpp](src/smpi/mpi/smpi_topo.cpp)
- [src/smpi/mpi/smpi_win.cpp](src/smpi/mpi/smpi_win.cpp)
- [src/smpi/smpicc.in](src/smpi/smpicc.in)
- [src/smpi/smpicxx.in](src/smpi/smpicxx.in)
- [src/smpi/smpif90.in](src/smpi/smpif90.in)
- [src/smpi/smpiff.in](src/smpi/smpiff.in)
- [src/smpi/smpirun.in](src/smpi/smpirun.in)
- [src/smpi/smpitools.sh](src/smpi/smpitools.sh)

</details>



This document describes the runtime environment and compilation tools of SMPI (SimGrid MPI), the MPI implementation within SimGrid. It covers how MPI applications are compiled for simulation, how the runtime environment is configured, and how execution happens within the SimGrid framework. For information about the general SMPI architecture, see [SMPI Architecture](#5.1).

## Overview of SMPI Runtime and Compilation

SMPI enables the simulation of MPI applications by providing both a compilation toolchain and a runtime environment. The compilation tools transform regular MPI applications into SimGrid-compatible executables, while the runtime environment manages their execution within the simulation.

### Key Components

```mermaid
graph TD
    subgraph "SMPI System"
        Compilers["Compiler Wrappers
        smpicc, smpicxx, smpiff, smpif90"]
        Runner["Runtime Launcher
        smpirun"]
        Privatization["Memory Privatization
        DLOPEN & MMAP strategies"]
        Bench["Benchmarking System"]
        Replay["Trace Replay System"]
    end
    
    MPI_App["MPI Application"]
    Platform["Platform Description"]
    Hostfile["Host File"]
    
    MPI_App --> Compilers
    Compilers --> SMPI_Exec["SMPI Executable"]
    
    SMPI_Exec --> Runner
    Platform --> Runner
    Hostfile --> Runner
    
    Runner --> Runtime["Simulation Runtime"]
    
    Runtime --> Privatization
    Runtime --> Bench
    Runtime --> Replay
    Runtime --> Result["Simulation Results"]
```

Sources: [src/smpi/smpirun.in:1-471](), [src/smpi/smpicc.in:1-164](), [src/smpi/smpicxx.in:1-164](), [src/smpi/smpiff.in:1-158](), [src/smpi/smpif90.in:1-158]()

## Compilation System

SMPI provides a set of compiler wrappers that handle the conversion of standard MPI code into SimGrid-compatible executables.

### Compiler Wrappers

| Wrapper | Purpose | Underlying Compiler |
|---------|---------|---------------------|
| smpicc  | Compile C programs | System C compiler |
| smpicxx | Compile C++ programs | System C++ compiler |
| smpiff  | Compile Fortran fixed-format | System Fortran compiler |
| smpif90 | Compile Fortran free-format | System Fortran compiler |

Sources: [src/smpi/smpicc.in:1-164](), [src/smpi/smpicxx.in:1-164](), [src/smpi/smpiff.in:1-158](), [src/smpi/smpif90.in:1-158]()

### How Compiler Wrappers Work

The compiler wrappers modify the compilation process by:

1. Adding SMPI-specific header includes
2. Setting compilation flags for privatization
3. Setting appropriate linking options
4. Applying source transformations for Fortran programs

For Fortran programs, the wrappers transform the main program into a subroutine called `user_main`, which is then called by the SMPI runtime:

```mermaid
graph TD
    Original["Original Fortran Program:
    program main
      ...
    end program"]
    
    Transformed["Transformed Code:
    subroutine user_main
      ...
    end subroutine"]
    
    Original --> |"Transformation by
    smpiff/smpif90"| Transformed
    
    Transformed --> |"Compiled and 
    linked with SMPI"| Executable["SMPI Executable"]
```

Sources: [src/smpi/smpiff.in:40-54](), [src/smpi/smpif90.in:55-69]()

### Common Compilation Options

| Option | Description |
|--------|-------------|
| -trace-call-location | Enable tracing of source locations |
| -g | Enable debugging information |
| -keep-temps | Keep temporary files generated during compilation |
| -compiler-version | Show version of the underlying compiler |
| -version | Show SimGrid version |
| -git-version | Show SimGrid git hash |

Sources: [src/smpi/smpicc.in:59-164](), [src/smpi/smpicxx.in:59-164](), [src/smpi/smpiff.in:70-158](), [src/smpi/smpif90.in:70-158]()

## Runtime System

The SMPI runtime system manages the execution of MPI applications within the SimGrid simulation framework.

### The smpirun Command

The `smpirun` command is the main entry point for running MPI applications with SMPI:

```
smpirun [OPTIONS] -platform <platform_file> -hostfile <host_file> program [program-options]
```

Sources: [src/smpi/smpirun.in:35-69]()

### Key Runtime Options

| Option | Description | Default |
|--------|-------------|---------|
| -platform | XML platform description or shared library | |
| -hostfile | File with host mapping | |
| -np | Number of MPI processes | All hosts in hostfile |
| -map | Display process-host mapping | Off |
| -trace | Enable Pajé tracing | Off |
| -trace-ti | Enable time-independent tracing | Off |
| -trace-file | Set trace filename | simgrid_smpi.trace |
| -replay | Replay a trace instead of running application | |
| -keep-temps | Keep temporary files | Off |
| -no-privatize | Disable privatization | Privatization enabled |
| -analyze | Show detailed performance analysis | Off |

Sources: [src/smpi/smpirun.in:76-255]()

### Runtime Process Flow

```mermaid
sequenceDiagram
    participant User as User
    participant smpirun as smpirun
    participant SimGrid as SimGrid Engine
    participant MPI_Process as MPI Process
    
    User->>smpirun: Launch application
    smpirun->>smpirun: Parse arguments
    smpirun->>smpirun: Generate platform (if needed)
    smpirun->>SimGrid: Initialize simulation
    SimGrid->>SimGrid: Load platform
    SimGrid->>SimGrid: Setup privatization
    SimGrid->>MPI_Process: Deploy processes
    MPI_Process->>MPI_Process: Initialize MPI
    MPI_Process->>MPI_Process: Execute application
    MPI_Process->>MPI_Process: Finalize MPI
    SimGrid->>smpirun: Simulation complete
    smpirun->>User: Return results
```

Sources: [src/smpi/smpirun.in:410-470](), [src/smpi/internals/smpi_global.cpp:537-612]()

## Memory Management and Privatization

SMPI provides mechanisms to handle memory privatization, which ensures that each MPI process has its own copy of global variables.

### Privatization Strategies

SMPI offers two main privatization strategies:

```mermaid
graph TD
    subgraph "Memory Privatization Strategies"
        DLOPEN["DLOPEN (Default)"]
        MMAP["MMAP"]
        
        DLOPEN --> |"Creates separate copies
        of executable"| DL_Process["One copy per process"]
        DL_Process --> |"Loaded with dlopen()"| DL_Private["Private global variables"]
        
        MMAP --> |"Uses memory mapping"| MM_Segment["Global memory segment"]
        MM_Segment --> |"Switches between
        process views"| MM_Private["Process-specific views"]
    end
```

Sources: [src/smpi/internals/smpi_global.cpp:397-535](), [src/smpi/internals/smpi_memory.cpp:1-200]()

1. **DLOPEN Strategy (Default)**:
   - Creates multiple copies of the executable, one per MPI rank
   - Each copy has its own global variables
   - Uses `dlopen()` to load each executable copy
   - More compatible with different systems

2. **MMAP Strategy**:
   - Uses memory mapping to switch the data segment
   - Creates a separate view of the data segment for each process
   - More efficient in some cases, but less compatible

Sources: [src/smpi/internals/smpi_global.cpp:57-66](), [src/smpi/internals/smpi_global.cpp:397-535]()

### Shared Memory Optimizations

SMPI provides shared memory optimizations to reduce memory usage:

- Shared malloc regions that are accessible by all processes
- Automatic detection of shared memory patterns
- Memory folding for identical memory regions

Sources: [src/smpi/internals/smpi_shared.cpp:1-266]()

## Runtime Initialization and Execution

### Initialization Process

The initialization of SMPI follows these steps:

1. The `smpirun` script sets up the environment
2. SimGrid loads the platform description
3. The privatization strategy is initialized
4. MPI processes are deployed on simulated hosts
5. Each process calls `MPI_Init()` to initialize its MPI environment
6. The main application code executes

Sources: [src/smpi/internals/smpi_global.cpp:614-636](), [src/smpi/bindings/smpi_pmpi.cpp:37-63]()

### Process Deployment

```mermaid
graph TD
    subgraph "SMPI Deployment"
        SimGrid["SimGrid Engine"]
        Platform["Platform Description"]
        Hostfile["Host Mapping File"]
        
        Platform --> SimGrid
        Hostfile --> Deployment["Deployment Phase"]
        SimGrid --> Deployment
        
        Deployment --> |"Creates actors"| Actors["SimGrid Actors"]
        Actors --> |"Run MPI processes"| MPI_Procs["MPI Processes"]
        
        MPI_Procs --> |"Form"| Comm["MPI_COMM_WORLD"]
    end
```

Sources: [src/smpi/internals/smpi_deployment.cpp:15-170]()

### Communication Handling

MPI communications in SMPI are:

1. Intercepted by the SMPI runtime
2. Translated into SimGrid communication primitives
3. Simulated according to the platform description
4. Results returned to the application

Sources: [src/smpi/mpi/smpi_comm.cpp:1-591](), [src/smpi/mpi/smpi_request.cpp:1-400]()

## Benchmarking and Performance Analysis

SMPI provides built-in benchmarking and performance analysis capabilities.

### Timing Control

The SMPI runtime handles timing in several ways:

- Process execution times are simulated based on platform characteristics
- MPI functions can inject controlled delays
- Benchmarking can be enabled to measure real computation times

Sources: [src/smpi/internals/smpi_bench.cpp:41-55](), [src/smpi/internals/smpi_bench.cpp:125-149]()

### Performance Analysis Options

SMPI can collect and report various performance metrics:

- Communication volumes and patterns
- Computation times
- Idle times
- Memory usage statistics

Enable detailed analysis with:
```
smpirun -analyze ...
```

Sources: [src/smpi/smpirun.in:237-240](), [src/smpi/internals/smpi_global.cpp:601-602]()

## Trace Replay Mode

SMPI provides a trace replay mode that allows replaying MPI traces without executing the actual application code.

```mermaid
graph LR
    TraceFile["Trace File"] --> |"Input to"| SMPI_Replay["SMPI Replay Engine"]
    SMPI_Replay --> |"Simulates"| MPI_Calls["MPI Calls"]
    MPI_Calls --> |"Produces"| Results["Performance Results"]
```

To use replay mode:
```
smpirun -replay <tracefile> -platform <platform> -hostfile <hostfile>
```

Sources: [src/smpi/internals/smpi_replay.cpp:1-150](), [src/smpi/smpirun.in:157-164]()

## Tracing and Visualization

SMPI can generate execution traces for visualization:

| Option | Description |
|--------|-------------|
| -trace | Generate Pajé trace |
| -trace-ti | Generate time-independent trace |
| -trace-comment | Add comment to trace file |
| -trace-file | Set trace filename |
| -trace-grouped | Group processes by location |
| -trace-resource | Trace resource utilization |

Sources: [src/smpi/smpirun.in:177-205](), [src/smpi/smpirun.in:389-419]()

## Common Issues and Troubleshooting

### Privatization Issues

If you encounter issues with privatization:

- Try the alternate privatization strategy (`-no-privatize` to disable)
- Check for global variables that might cause conflicts
- Look for third-party libraries that might need special handling

Sources: [src/smpi/internals/smpi_global.cpp:557-563]()

### Performance Issues

For performance problems:

- Use `-analyze` to get detailed performance information
- Check for imbalanced process distribution
- Look for inefficient collective operations

### Memory Issues

For memory-related problems:

- Check memory usage with `-analyze`
- Consider enabling shared memory optimizations
- Look for memory leaks in your application

Sources: [src/smpi/internals/smpi_global.cpp:643-657]()

## Conclusion

The SMPI runtime and compilation system provides a robust environment for simulating MPI applications within SimGrid. By understanding how the compiler wrappers, privatization strategies, and runtime options work, you can effectively compile, deploy, and analyze your MPI applications in a controlled simulated environment.

Sources: [src/smpi/internals/smpi_global.cpp:1-682](), [src/smpi/smpirun.in:1-471](), [src/smpi/smpicc.in:1-164](), [src/smpi/smpicxx.in:1-164](), [src/smpi/smpiff.in:1-158](), [src/smpi/smpif90.in:1-158]()

---

# Page: Model Checking

# Model Checking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mc/api/ActorState.hpp](src/mc/api/ActorState.hpp)
- [src/mc/api/ClockVector.cpp](src/mc/api/ClockVector.cpp)
- [src/mc/api/ClockVector.hpp](src/mc/api/ClockVector.hpp)
- [src/mc/api/RemoteApp.cpp](src/mc/api/RemoteApp.cpp)
- [src/mc/api/RemoteApp.hpp](src/mc/api/RemoteApp.hpp)
- [src/mc/api/states/SoftLockedState.hpp](src/mc/api/states/SoftLockedState.hpp)
- [src/mc/explo/CommunicationDeterminismChecker.cpp](src/mc/explo/CommunicationDeterminismChecker.cpp)
- [src/mc/explo/DFSExplorer.cpp](src/mc/explo/DFSExplorer.cpp)
- [src/mc/explo/DFSExplorer.hpp](src/mc/explo/DFSExplorer.hpp)
- [src/mc/explo/Exploration.cpp](src/mc/explo/Exploration.cpp)
- [src/mc/explo/Exploration.hpp](src/mc/explo/Exploration.hpp)
- [src/mc/explo/odpor/ClockVector_test.cpp](src/mc/explo/odpor/ClockVector_test.cpp)
- [src/mc/explo/odpor/Execution.cpp](src/mc/explo/odpor/Execution.cpp)
- [src/mc/explo/odpor/Execution.hpp](src/mc/explo/odpor/Execution.hpp)
- [src/mc/explo/odpor/Execution_test.cpp](src/mc/explo/odpor/Execution_test.cpp)
- [src/mc/explo/odpor/WakeupTree.cpp](src/mc/explo/odpor/WakeupTree.cpp)
- [src/mc/explo/odpor/WakeupTree.hpp](src/mc/explo/odpor/WakeupTree.hpp)
- [src/mc/explo/odpor/WakeupTree_test.cpp](src/mc/explo/odpor/WakeupTree_test.cpp)
- [src/mc/explo/odpor/odpor_forward.hpp](src/mc/explo/odpor/odpor_forward.hpp)
- [src/mc/explo/simgrid_mc.cpp](src/mc/explo/simgrid_mc.cpp)
- [src/mc/mc_config.cpp](src/mc/mc_config.cpp)
- [src/mc/mc_config.hpp](src/mc/mc_config.hpp)
- [src/mc/remote/AppSide.cpp](src/mc/remote/AppSide.cpp)
- [src/mc/remote/AppSide.hpp](src/mc/remote/AppSide.hpp)
- [src/mc/remote/Channel.cpp](src/mc/remote/Channel.cpp)
- [src/mc/remote/Channel.hpp](src/mc/remote/Channel.hpp)
- [src/mc/remote/CheckerSide.cpp](src/mc/remote/CheckerSide.cpp)
- [src/mc/remote/CheckerSide.hpp](src/mc/remote/CheckerSide.hpp)
- [src/mc/remote/mc_protocol.h](src/mc/remote/mc_protocol.h)

</details>



Model checking in SimGrid provides a powerful verification mechanism for distributed applications by systematically exploring all possible execution paths. Unlike traditional testing that verifies the behavior of a program for specific inputs, model checking exhaustively examines the entire state space to detect issues such as deadlocks, assertion violations, and non-deterministic behaviors. This page describes the architecture, components, and usage of SimGrid's model checking capabilities.

For information about running MPI simulations specifically, see [MPI Simulation (SMPI)](#5).

## Architecture Overview

SimGrid's model checking system follows a client-server architecture where the model checker (server) controls the execution of the application being verified (client). This separation enables the checker to manipulate and explore different execution paths of the application.

```mermaid
graph TD
    subgraph "Checker Side (Server)"
        Exploration["Exploration Algorithm<br>(DFS, BeFS)"]
        Reduction["Reduction Algorithms<br>(DPOR, ODPOR, etc.)"]
        RemoteApp["RemoteApp"]
        CheckerSide["CheckerSide"]
    end
    
    subgraph "Application Side (Client)"
        AppSide["AppSide"]
        Actors["Actors"]
        Simcalls["Simcalls"]
    end
    
    Channel["Communication Channel"]
    
    Exploration --> Reduction
    Exploration --> RemoteApp
    RemoteApp --> CheckerSide
    CheckerSide <--> Channel
    Channel <--> AppSide
    AppSide --> Actors
    Actors --> Simcalls
```

Sources: [src/mc/remote/CheckerSide.cpp](), [src/mc/remote/AppSide.cpp](), [src/mc/remote/Channel.cpp](), [src/mc/explo/Exploration.cpp]()

### Process Separation

The model checker operates as two separate processes:

1. **Checker Process**: Responsible for exploring the state space and making decisions about which paths to explore.
2. **Application Process**: The application being verified, which executes transitions as directed by the checker.

The checker process launches and controls the application process, communicating with it via a socket-based protocol to direct its execution and collect state information.

#### Communication Protocol

The checker and application communicate through a message-passing protocol defined in [src/mc/remote/mc_protocol.h](). Key message types include:

| Message Type | Direction | Purpose |
|--------------|-----------|---------|
| SIMCALL_EXECUTE | Checker → App | Instructs the application to execute a specific actor transition |
| SIMCALL_EXECUTE_REPLY | App → Checker | Informs the checker about the executed transition |
| DEADLOCK_CHECK | Checker → App | Asks the application to check for deadlock |
| ACTORS_STATUS | Checker → App | Requests the status of all actors |
| ASSERTION_FAILED | App → Checker | Notifies the checker of an assertion failure |
| FORK | Checker → App | Requests the application to fork a new process |
| WAITING | App → Checker | Indicates the application is waiting for instructions |

Sources: [src/mc/remote/mc_protocol.h](), [src/mc/remote/Channel.cpp:95-170](), [src/mc/remote/AppSide.cpp:81-169]()

### Key Components

```mermaid
classDiagram
    class Exploration {
        <<abstract>>
        +run()
        +get_record_trace()
        +log_state()
        +check_deadlock()
        +backtrack_to_state()
    }
    
    class DFSExplorer {
        -reduction_algo_
        -reduction_mode_
        +run()
        +explore()
        +step_exploration()
    }
    
    class RemoteApp {
        -checker_side_
        -application_factory_
        +get_actors_status()
        +check_deadlock()
        +handle_simcall()
        +replay_sequence()
    }
    
    class CheckerSide {
        -channel_
        -pid_
        +handle_simcall()
        +clone()
        +go_one_way()
    }
    
    class AppSide {
        -channel_
        +handle_messages()
        +main_loop()
    }
    
    class Channel {
        -socket_
        -buffer_in_
        -buffer_out_
        +send()
        +receive()
        +pack()
        +unpack()
    }
    
    class State {
        <<abstract>>
        -num_
        -parent_state_
        +get_actor_count()
        +execute_next()
    }
    
    class Reduction {
        <<abstract>>
        +state_create()
        +races_computation()
        +next_to_explore()
    }
    
    Exploration --> RemoteApp
    DFSExplorer --|> Exploration
    DFSExplorer --> Reduction
    RemoteApp --> CheckerSide
    CheckerSide --> Channel
    AppSide --> Channel
    Exploration ..> State
```

Sources: [src/mc/explo/Exploration.hpp](), [src/mc/explo/DFSExplorer.hpp](), [src/mc/api/RemoteApp.hpp](), [src/mc/remote/CheckerSide.hpp](), [src/mc/remote/AppSide.hpp](), [src/mc/remote/Channel.hpp]()

## Exploration Process

Model checking in SimGrid explores the state space of the application by systematically executing different transitions (actor operations) and checking for property violations. The exploration process consists of the following steps:

1. **Initialization**: The model checker launches the application in a separate process
2. **State Space Exploration**: The checker systematically explores possible execution paths
3. **Property Verification**: Checks for deadlocks, assertion violations, and other properties during exploration
4. **Results Reporting**: Reports violations and generates counter-examples when issues are found

```mermaid
sequenceDiagram
    participant Exploration as Exploration Algorithm
    participant RemoteApp as Remote App
    participant CheckerSide as Checker Side
    participant Channel as Channel
    participant AppSide as App Side
    
    Exploration->>RemoteApp: handle_simcall(aid, times_considered)
    RemoteApp->>CheckerSide: handle_simcall(aid, times_considered)
    CheckerSide->>Channel: send(SIMCALL_EXECUTE)
    Channel->>AppSide: receive(SIMCALL_EXECUTE)
    AppSide->>AppSide: actor->simcall_handle()
    AppSide->>Channel: send(WAITING)
    Channel->>CheckerSide: receive(WAITING)
    AppSide->>Channel: send(SIMCALL_EXECUTE_REPLY)
    Channel->>CheckerSide: receive(SIMCALL_EXECUTE_REPLY)
    CheckerSide-->>RemoteApp: Return Transition
    RemoteApp-->>Exploration: Return Transition
    
    Exploration->>Exploration: explore()
    Exploration->>RemoteApp: check_deadlock()
    RemoteApp->>CheckerSide: send(DEADLOCK_CHECK)
    CheckerSide->>Channel: send(DEADLOCK_CHECK)
    Channel->>AppSide: receive(DEADLOCK_CHECK)
    AppSide->>AppSide: check for deadlock
    AppSide->>Channel: send(DEADLOCK_CHECK_REPLY)
    Channel->>CheckerSide: receive(DEADLOCK_CHECK_REPLY)
    CheckerSide-->>RemoteApp: Return result
    RemoteApp-->>Exploration: Return result
```

Sources: [src/mc/explo/DFSExplorer.cpp:63-213](), [src/mc/remote/CheckerSide.cpp:222-250](), [src/mc/remote/AppSide.cpp:81-99]()

### State Space Management

The model checker represents the state space as a directed graph where:
- **Nodes** are application states (represented by the `State` class)
- **Edges** are transitions between states (changes in the application state due to actor operations)

To handle the potentially large state space, SimGrid uses various optimization techniques:

1. **State Caching**: Periodically saves complete application state snapshots to avoid repeatedly replaying long execution sequences
2. **Backtracking**: Ability to revert to previous states through checkpoints or replaying from the initial state
3. **Sleep Sets and Done Sets**: Used by reduction algorithms to avoid exploring redundant paths

Sources: [src/mc/explo/DFSExplorer.cpp:146-169](), [src/mc/explo/Exploration.cpp:94-304]()

## Reduction Techniques

Due to the state explosion problem, exhaustive exploration of all possible interleavings is often infeasible. SimGrid implements several state-space reduction techniques to address this challenge:

```mermaid
graph TD
    NoReduction["NoReduction"]
    DPOR["DPOR<br>(Dynamic Partial Order Reduction)"]
    SDPOR["SDPOR<br>(Source DPOR)"]
    ODPOR["ODPOR<br>(Optimal DPOR)"]
    BeFSODPOR["BeFSODPOR<br>(Best-First ODPOR)"]
    
    NoReduction --> DPOR
    DPOR --> SDPOR
    SDPOR --> ODPOR
    ODPOR --> BeFSODPOR
```

Sources: [src/mc/explo/DFSExplorer.cpp:239-270](), [src/mc/mc_config.cpp:53-59](), [src/mc/mc_config.cpp:160-176]()

### DPOR (Dynamic Partial Order Reduction)

DPOR reduces the state space by identifying transitions that can be safely reordered without affecting the final outcome. It leverages dependency analysis between operations to avoid exploring unnecessary interleavings.

Key DPOR components:
- **Clock Vectors**: Track happens-before relations between events
- **Race Detection**: Identifies conflicting transitions that could lead to different outcomes
- **Backtrack Sets**: Tracks which actors need to be explored from each state

Sources: [src/mc/explo/odpor/Execution.cpp:77-181](), [src/mc/api/ClockVector.hpp]()

### ODPOR (Optimal DPOR)

ODPOR improves upon DPOR by ensuring that each Mazurkiewicz trace (a unique interleaving class) is explored exactly once. It uses:

- **Wakeup Trees**: Data structure for tracking execution sequences that need to be explored
- **Reversible Races**: Identifies races that can be reversed to explore new behaviors
- **Source Sets**: Computes the minimal set of transitions needed to explore from a given state

ODPOR reduces redundancy by only exploring one interleaving from each equivalence class of interleavings.

```mermaid
classDiagram
    class Execution {
        -contents_
        -skip_list_
        +push_transition()
        +remove_last_event()
        +happens_before()
        +get_racing_events_of()
    }
    
    class Event {
        -contents_
        -race_considered_
        +get_transition()
        +get_clock_vector()
    }
    
    class ClockVector {
        -contents_
        +max()
        +operator[]()
    }
    
    class WakeupTree {
        -root_
        +insert()
        +get_min_single_process_actor()
    }
    
    class WakeupTreeNode {
        -parent_
        -children_
        -action_
        -sequence_
        +add_child()
        +is_leaf()
    }
    
    Execution --> Event
    Event --> ClockVector
    WakeupTree --> WakeupTreeNode
```

Sources: [src/mc/explo/odpor/Execution.hpp](), [src/mc/explo/odpor/WakeupTree.hpp](), [src/mc/explo/odpor/Execution.cpp:295-396](), [src/mc/explo/odpor/WakeupTree.cpp:129-197]()

## Exploration Algorithms

SimGrid supports different algorithms for exploring the state space:

### DFS (Depth-First Search)

The default exploration algorithm that traverses the state space in depth-first order. It explores each path to its maximum depth before backtracking to explore alternative paths.

Key characteristics:
- Memory-efficient as it only needs to store the current execution path
- Can find deep errors quickly
- Works well with partial order reduction techniques
- Implemented in the `DFSExplorer` class

Sources: [src/mc/explo/DFSExplorer.cpp:183-213](), [src/mc/explo/DFSExplorer.hpp]()

### BeFS (Best-First Search)

An alternative exploration algorithm that prioritizes states based on heuristics. It allows for guided exploration strategies that can focus on more "interesting" parts of the state space.

Key characteristics:
- More flexible than DFS for integrating search strategies
- Can be configured with different heuristics
- Supports exploration strategies via the `--cfg=model-check/strategy` option

Sources: [src/mc/mc_config.cpp:79-86](), [src/mc/explo/simgrid_mc.cpp:65-70]()

## Verification Capabilities

SimGrid's model checker can detect various types of issues in distributed applications:

### Deadlock Detection

The model checker automatically detects deadlocks by checking if there are any enabled actors in the system. When no actor can make progress but the application has not terminated, a deadlock is reported.

Sources: [src/mc/remote/AppSide.cpp:81-99](), [src/mc/explo/Exploration.cpp:217-239]()

### Assertion Violations

Applications can use the `MC_assert()` macro to specify properties that must hold. When an assertion fails, the model checker reports the violation and provides a counter-example execution trace.

Sources: [src/mc/remote/AppSide.cpp:519-524](), [src/mc/explo/Exploration.cpp:186-216]()

### Communication Determinism

SimGrid can verify communication determinism properties:
- **Send-determinism**: Checks if the same processes always send the same messages in the same order
- **Receive-determinism**: Checks if the same processes always receive the same messages in the same order

This is useful for verifying the correctness of parallel applications like MPI programs.

Sources: [src/mc/explo/CommunicationDeterminismChecker.cpp](), [src/mc/mc_config.cpp:96-105]()

## Configuration and Usage

SimGrid's model checking capabilities can be configured using command-line options:

### Basic Usage

To run the model checker on an application:

```
simgrid-mc ./my_application [application_args]
```

### Key Configuration Options

| Option | Description | Default |
|--------|-------------|---------|
| `--cfg=model-check/reduction:mode` | Reduction algorithm (none, dpor, sdpor, odpor) | dpor |
| `--cfg=model-check/exploration-algo:algo` | Exploration algorithm (DFS, BeFS) | DFS |
| `--cfg=model-check/max-depth:N` | Maximum exploration depth | 1000 |
| `--cfg=model-check/max-errors:N` | Maximum number of errors before stopping | 0 |
| `--cfg=model-check/replay:path` | Replay a specific execution path | (empty) |
| `--cfg=model-check/communications-determinism` | Enable communications determinism checking | false |
| `--cfg=model-check/send-determinism` | Enable send-determinism checking | false |
| `--cfg=model-check/timeout-soft:N` | Soft timeout in seconds | -1 |

Sources: [src/mc/mc_config.cpp:34-152](), [src/mc/mc_config.hpp:21-40]()

## Advanced Features

### Critical Transition Identification

When an error is detected, SimGrid can automatically identify the critical transition that leads to the error. This helps developers understand the root cause of issues.

Sources: [src/mc/explo/Exploration.cpp:135-169]()

### Execution Replay

The model checker can replay specific execution traces to reproduce issues:

```
./my_application --cfg=model-check/replay:"1;2;1;3"
```

This feature is useful for debugging issues found by the model checker without running the full exploration again.

Sources: [src/mc/remote/AppSide.cpp:136-169](), [src/mc/mc_config.cpp:34-46]()

### Parallel Exploration

SimGrid supports experimental parallel exploration of the state space, where multiple instances explore different parts concurrently.

Sources: [src/mc/explo/simgrid_mc.cpp:67-68]()

## Implementation Details

### State Representation

States in the model checker represent the complete state of the application at a specific point in time. They contain:

- The status of all actors (enabled/disabled)
- The set of transitions that have been explored
- References to the parent state and incoming transition

Sources: [src/mc/api/ActorState.hpp]()

### Transition System

Transitions represent actions taken by actors:

- **Type**: The kind of action (communication, execution, etc.)
- **Actor ID**: The actor performing the action
- **Times Considered**: How many times this transition has been explored with different outcomes

Sources: [src/mc/transition/Transition.hpp]()

### Clock Vectors

Clock vectors track happens-before relationships between events in the execution:

- Each actor has its own component in the vector
- Vector values are updated during execution based on dependencies between transitions
- Used to identify concurrent events and potential races

Sources: [src/mc/api/ClockVector.hpp](), [src/mc/api/ClockVector.cpp]()

## Limitations

- The model checker relies on process forking, which can be resource-intensive
- The state space can grow exponentially with the number of actors and transitions
- Some operations are not fully supported in model checking mode (e.g., some SimGrid configurations)

Sources: [src/mc/remote/CheckerSide.cpp:304-317](), [src/mc/mc_config.cpp:140-146]()

---

# Page: Model Checking Architecture

# Model Checking Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mc/api/ActorState.hpp](src/mc/api/ActorState.hpp)
- [src/mc/api/ClockVector.cpp](src/mc/api/ClockVector.cpp)
- [src/mc/api/ClockVector.hpp](src/mc/api/ClockVector.hpp)
- [src/mc/api/RemoteApp.cpp](src/mc/api/RemoteApp.cpp)
- [src/mc/api/RemoteApp.hpp](src/mc/api/RemoteApp.hpp)
- [src/mc/api/states/SoftLockedState.hpp](src/mc/api/states/SoftLockedState.hpp)
- [src/mc/explo/CommunicationDeterminismChecker.cpp](src/mc/explo/CommunicationDeterminismChecker.cpp)
- [src/mc/explo/DFSExplorer.cpp](src/mc/explo/DFSExplorer.cpp)
- [src/mc/explo/DFSExplorer.hpp](src/mc/explo/DFSExplorer.hpp)
- [src/mc/explo/Exploration.cpp](src/mc/explo/Exploration.cpp)
- [src/mc/explo/Exploration.hpp](src/mc/explo/Exploration.hpp)
- [src/mc/explo/odpor/ClockVector_test.cpp](src/mc/explo/odpor/ClockVector_test.cpp)
- [src/mc/explo/odpor/Execution.cpp](src/mc/explo/odpor/Execution.cpp)
- [src/mc/explo/odpor/Execution.hpp](src/mc/explo/odpor/Execution.hpp)
- [src/mc/explo/odpor/Execution_test.cpp](src/mc/explo/odpor/Execution_test.cpp)
- [src/mc/explo/odpor/WakeupTree.cpp](src/mc/explo/odpor/WakeupTree.cpp)
- [src/mc/explo/odpor/WakeupTree.hpp](src/mc/explo/odpor/WakeupTree.hpp)
- [src/mc/explo/odpor/WakeupTree_test.cpp](src/mc/explo/odpor/WakeupTree_test.cpp)
- [src/mc/explo/odpor/odpor_forward.hpp](src/mc/explo/odpor/odpor_forward.hpp)
- [src/mc/explo/simgrid_mc.cpp](src/mc/explo/simgrid_mc.cpp)
- [src/mc/mc_config.cpp](src/mc/mc_config.cpp)
- [src/mc/mc_config.hpp](src/mc/mc_config.hpp)
- [src/mc/remote/AppSide.cpp](src/mc/remote/AppSide.cpp)
- [src/mc/remote/AppSide.hpp](src/mc/remote/AppSide.hpp)
- [src/mc/remote/Channel.cpp](src/mc/remote/Channel.cpp)
- [src/mc/remote/Channel.hpp](src/mc/remote/Channel.hpp)
- [src/mc/remote/CheckerSide.cpp](src/mc/remote/CheckerSide.cpp)
- [src/mc/remote/CheckerSide.hpp](src/mc/remote/CheckerSide.hpp)
- [src/mc/remote/mc_protocol.h](src/mc/remote/mc_protocol.h)

</details>



This page describes the architecture of the model checking subsystem in SimGrid. The model checker verifies properties of distributed applications by systematically exploring their possible execution paths. For information about specific verification techniques like ODPOR or Communication Determinism, see [6.2](#6.2).

## Overview

SimGrid's model checker operates on two separate processes: the model-checking process (Checker) and the application process (App). This separation allows the model checker to control and observe the application's execution without interfering with its behavior.

```mermaid
graph TD
    subgraph "Model Checker Process"
        Exploration["Exploration"]
        DFSExplorer["DFSExplorer"]
        RemoteApp["RemoteApp"]
        CheckerSide["CheckerSide"]
        Channel1["Channel"]
    end
    
    subgraph "Application Process"
        AppSide["AppSide"]
        Channel2["Channel"]
        ActorImpl["kernel::actor::ActorImpl"]
    end
    
    Exploration --> DFSExplorer
    DFSExplorer --> RemoteApp
    RemoteApp --> CheckerSide
    CheckerSide --> Channel1
    
    Channel1 <--> Channel2
    
    Channel2 --> AppSide
    AppSide --> ActorImpl
```

Sources: [src/mc/explo/Exploration.hpp](), [src/mc/explo/DFSExplorer.hpp](), [src/mc/api/RemoteApp.hpp](), [src/mc/remote/CheckerSide.hpp](), [src/mc/remote/AppSide.hpp]()

## Process Structure and Communication

The model checker operates by forking the application process and then controlling its execution through inter-process communication.

```mermaid
sequenceDiagram
    participant MC as "Model Checker"
    participant App as "Application"
    
    MC->>+App: Fork application process
    MC->>App: Initialize socket communication
    
    loop Exploration
        MC->>App: Request actor status
        App-->>MC: Return enabled actors
        MC->>App: Execute transition (SIMCALL_EXECUTE)
        App->>App: Handle simcall
        App-->>MC: Return execution result
        
        alt Deadlock or assertion failure
            App-->>MC: Report failure
            MC->>MC: Generate counter-example
        end
    end
    
    MC->>App: Finalize application
```

Sources: [src/mc/remote/CheckerSide.cpp](), [src/mc/remote/AppSide.cpp]()

### Socket-Based Communication Protocol

The Checker and App communicate through a socket-based protocol defined in `mc_protocol.h`. The protocol includes various message types for controlling the application and reporting state information.

```mermaid
classDiagram
    class MessageType {
        <<enumeration>>
        NONE
        CONTINUE
        DEADLOCK_CHECK
        SIMCALL_EXECUTE
        ASSERTION_FAILED
        ACTORS_STATUS
        FORK
        REPLAY
        GO_ONE_WAY
        FINALIZE
    }
    
    class Channel {
        -int socket_
        -char buffer_in_[]
        -char buffer_out_[]
        +send(void* message, size_t size)
        +receive(size_t size)
        +pack(T data)
        +unpack~T~()
    }
    
    class s_mc_message_simcall_execute_t {
        +MessageType type
        +aid_t aid_
        +int times_considered_
    }
```

Sources: [src/mc/remote/mc_protocol.h](), [src/mc/remote/Channel.hpp](), [src/mc/remote/Channel.cpp]()

## Core Components

### Exploration Class Hierarchy

The `Exploration` class is the abstract base for all exploration algorithms. It manages the interaction with the application and defines the high-level model checking process.

```mermaid
classDiagram
    class Exploration {
        <<abstract>>
        -RemoteApp remote_app_
        #time_t starting_time_
        +virtual void run()
        +virtual RecordTrace get_record_trace()
        +backtrack_to_state(State* target_state)
        +report_assertion_failure()
        +report_crash(int status)
        +check_deadlock()
    }
    
    class DFSExplorer {
        -ReductionMode reduction_mode_
        -Reduction* reduction_algo_
        +void run()
        -void explore(odpor::Execution& S, stack_t& state_stack)
        -void step_exploration(odpor::Execution& S, aid_t next_actor, stack_t& state_stack)
    }
    
    class CommunicationDeterminismChecker {
        +void run()
    }
    
    Exploration <|-- DFSExplorer
    Exploration <|-- CommunicationDeterminismChecker
```

Sources: [src/mc/explo/Exploration.hpp](), [src/mc/explo/DFSExplorer.hpp](), [src/mc/explo/DFSExplorer.cpp]()

### Application Control Infrastructure

The `RemoteApp` class provides a high-level interface for controlling the application process, while `CheckerSide` and `AppSide` handle the low-level communication.

```mermaid
classDiagram
    class RemoteApp {
        -CheckerSide* checker_side_
        -CheckerSide* application_factory_
        +get_actors_status(map<aid_t, ActorState>& whereto)
        +check_deadlock(bool verbose)
        +handle_simcall(aid_t aid, int times_considered, bool new_transition)
        +replay_sequence(deque<pair<aid_t, int>> to_replay)
        +finalize_app(bool terminate_asap)
    }
    
    class CheckerSide {
        -Channel channel_
        -pid_t pid_
        +sync_with_app()
        +wait_for_requests()
        +handle_simcall(aid_t aid, int times_considered, bool new_transition)
        +handle_replay(deque<pair<aid_t, int>> to_replay)
        +clone(int master_socket, string& master_socket_name)
    }
    
    class AppSide {
        -Channel channel_
        +handle_messages()
        +main_loop()
        -handle_simcall_execute(s_mc_message_simcall_execute_t* message)
        -handle_deadlock_check(s_mc_message_int_t* msg)
        -handle_replay(s_mc_message_int_t* msg)
    }
    
    RemoteApp --> CheckerSide
```

Sources: [src/mc/api/RemoteApp.hpp](), [src/mc/api/RemoteApp.cpp](), [src/mc/remote/CheckerSide.hpp](), [src/mc/remote/CheckerSide.cpp](), [src/mc/remote/AppSide.hpp](), [src/mc/remote/AppSide.cpp]()

## State Management

The model checker represents the state of the application with a hierarchy of classes. The `State` class represents a global system state, while `ActorState` represents the state of individual actors.

```mermaid
classDiagram
    class State {
        <<abstract>>
        -std::shared_ptr<Transition> transition_in_
        -unsigned long num_
        +get_enabled_actors() 
        +execute_next(aid_t aid, RemoteApp& remote_app)
        +get_actors_list()
        +get_transition_in()
        +get_parent_state()
    }
    
    class SleepSetState {
        -std::unordered_map<aid_t,std::shared_ptr<Transition>> sleep_set_
        +get_sleep_set()
        +insert_in_sleep_set(aid_t aid, std::shared_ptr<Transition> transition)
    }
    
    class SoftLockedState {
        +get_enabled_actors()
    }
    
    class ActorState {
        -std::vector<std::shared_ptr<Transition>> pending_transitions_
        -short aid_
        -bool enabled_
        -unsigned char times_considered_
        -unsigned char max_consider_
        +is_enabled()
        +is_todo()
        +is_done()
        +mark_todo()
        +mark_done()
    }
    
    State <|-- SleepSetState
    State <|-- SoftLockedState
    State --> ActorState
```

Sources: [src/mc/api/ActorState.hpp](), [src/mc/api/states/SoftLockedState.hpp]()

## Model Checking Algorithms

SimGrid supports multiple exploration algorithms, each implemented as a subclass of `Exploration`:

| Algorithm | Description | Implementation |
|-----------|-------------|----------------|
| DFS | Depth-First Search exploration | `DFSExplorer` |
| BeFS | Best-First Search - allows better use of the strategy | Created via `create_befs_exploration()` |
| Parallel | Leverages BeFS to parallelize the search (WIP) | Created via `create_parallelized_exploration()` |
| Communication Determinism | Checks for communication determinism violations | `CommunicationDeterminismChecker` |

Sources: [src/mc/mc_config.cpp:67-77](), [src/mc/explo/simgrid_mc.cpp:59-70]()

## Partial Order Reduction Techniques

To combat state space explosion, SimGrid implements several reduction techniques:

```mermaid
graph TD
    subgraph "Reduction Techniques"
        None["No Reduction"]
        DPOR["Dynamic Partial Order Reduction"]
        SDPOR["Source-DPOR"]
        ODPOR["Optimal DPOR"]
        UDPOR["Unfolding-based DPOR"]
    end
    
    None --- DPOR
    DPOR --- SDPOR
    SDPOR --- ODPOR
    ODPOR --- UDPOR
```

Each reduction technique aims to explore fewer execution paths while still ensuring that all relevant behaviors are examined.

Sources: [src/mc/mc_config.cpp:160-175](), [src/mc/explo/DFSExplorer.cpp:237-253]()

## Optimal DPOR Implementation

A significant part of the model checker is dedicated to the ODPOR algorithm, which uses advanced techniques to minimize the state space:

```mermaid
classDiagram
    class Execution {
        -std::vector<Event> contents_
        +push_transition(std::shared_ptr<Transition>)
        +remove_last_event()
        +happens_before(EventHandle e1, EventHandle e2)
        +get_racing_events_of(EventHandle handle)
        +get_reversible_races_of(EventHandle handle, stack_t* S)
    }
    
    class Event {
        -std::pair<std::shared_ptr<Transition>, ClockVector> contents_
        +get_transition()
        +get_clock_vector()
    }
    
    class WakeupTree {
        -WakeupTreeNode* root_
        +insert(const PartialExecution& seq)
        +get_min_single_process_actor()
        +remove_subtree_at_aid(aid_t proc)
    }
    
    class ClockVector {
        -std::vector<long> contents_
        +operator[](aid_t i)
        +static max(const ClockVector& cv1, const ClockVector& cv2)
    }
    
    Execution --> Event
    Event --> ClockVector
    Execution --> WakeupTree
```

Sources: [src/mc/explo/odpor/Execution.hpp](), [src/mc/explo/odpor/Execution.cpp](), [src/mc/explo/odpor/WakeupTree.hpp](), [src/mc/api/ClockVector.hpp]()

## Configuration Options

The model checker behavior can be controlled through various configuration options:

| Option | Description | Default |
|--------|-------------|---------|
| `model-check/reduction` | Type of reduction (none, dpor, sdpor, odpor, udpor) | "dpor" |
| `model-check/exploration-algo` | Exploration algorithm (DFS, BeFS, parallel) | "DFS" |
| `model-check/max-depth` | Maximum exploration depth | 1000 |
| `model-check/cached-states-interval` | How often a state factory is created (for faster restore) | 1000 |
| `model-check/no-fork` | Whether to forbid using forks (for multithreaded apps) | false |
| `model-check/search-critical` | Whether to search for critical transitions | true |
| `model-check/timeout-soft` | Soft timeout in seconds | -1 (disabled) |

Sources: [src/mc/mc_config.cpp:53-158](), [src/mc/mc_config.hpp:22-40]()

## System Startup Flow

When the model checker is launched via `simgrid-mc`, the following sequence occurs:

```mermaid
sequenceDiagram
    participant Main as main()
    participant Exploration as Exploration
    participant DFS as DFSExplorer
    participant RemoteApp as RemoteApp
    participant CheckerSide as CheckerSide
    
    Main->>+RemoteApp: Create(args)
    RemoteApp->>+CheckerSide: Create(args)
    CheckerSide->>CheckerSide: Create socket
    CheckerSide->>CheckerSide: Fork application
    CheckerSide->>CheckerSide: Wait for application to initialize
    CheckerSide-->>-RemoteApp: Return
    RemoteApp-->>-Main: Return
    
    Main->>+Exploration: Create appropriate explorer
    alt Comm Determinism
        Main->>Exploration: create_communication_determinism_checker()
    else UDPOR
        Main->>Exploration: create_udpor_checker()
    else DFS
        Main->>Exploration: create_dfs_exploration()
    else Parallel
        Main->>Exploration: create_parallelized_exploration()
    else
        Main->>Exploration: create_befs_exploration()
    end
    
    Main->>+Exploration: run()
    
    alt DFS Explorer
        Exploration->>+DFS: run()
        DFS->>DFS: Create initial state
        DFS->>DFS: explore(empty_seq, state_stack)
        DFS-->>-Exploration: Return
    end
    
    Exploration-->>-Main: Return
```

Sources: [src/mc/explo/simgrid_mc.cpp:22-91](), [src/mc/explo/DFSExplorer.cpp:216-235](), [src/mc/api/RemoteApp.cpp:45-85](), [src/mc/remote/CheckerSide.cpp:131-157]()

## Handling Errors and Violations

When the model checker detects an error (deadlock, assertion failure, crash), it:

1. Reports the error with a detailed message
2. Provides a counter-example execution trace
3. Optionally searches for the critical transition that leads to the error
4. Returns an appropriate exit status

```mermaid
flowchart TD
    A["Error detected"]
    B["Report error message"]
    C{"Is critical transition search enabled?"}
    D["Run CriticalTransitionExplorer"]
    E["Return error exit status"]
    
    A --> B
    B --> C
    C -- Yes --> D
    D --> E
    C -- No --> E
```

Sources: [src/mc/explo/Exploration.cpp:146-247]()

## Summary

The SimGrid model checker is a powerful verification tool that implements state-of-the-art techniques for exploring the state space of distributed applications. Its architecture clearly separates the model checker from the application being verified, using a well-defined communication protocol. Various exploration algorithms and reduction techniques can be configured to optimize the verification process for different types of applications and properties.

---

# Page: Communication Determinism

# Communication Determinism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/xbt/system_error.hpp](include/xbt/system_error.hpp)
- [src/mc/api/ActorState.hpp](src/mc/api/ActorState.hpp)
- [src/mc/api/ClockVector.cpp](src/mc/api/ClockVector.cpp)
- [src/mc/api/ClockVector.hpp](src/mc/api/ClockVector.hpp)
- [src/mc/api/states/SoftLockedState.hpp](src/mc/api/states/SoftLockedState.hpp)
- [src/mc/explo/CommunicationDeterminismChecker.cpp](src/mc/explo/CommunicationDeterminismChecker.cpp)
- [src/mc/explo/DFSExplorer.cpp](src/mc/explo/DFSExplorer.cpp)
- [src/mc/explo/DFSExplorer.hpp](src/mc/explo/DFSExplorer.hpp)
- [src/mc/explo/Exploration.cpp](src/mc/explo/Exploration.cpp)
- [src/mc/explo/Exploration.hpp](src/mc/explo/Exploration.hpp)
- [src/mc/explo/odpor/ClockVector_test.cpp](src/mc/explo/odpor/ClockVector_test.cpp)
- [src/mc/explo/odpor/Execution.cpp](src/mc/explo/odpor/Execution.cpp)
- [src/mc/explo/odpor/Execution.hpp](src/mc/explo/odpor/Execution.hpp)
- [src/mc/explo/odpor/Execution_test.cpp](src/mc/explo/odpor/Execution_test.cpp)
- [src/mc/explo/odpor/WakeupTree.cpp](src/mc/explo/odpor/WakeupTree.cpp)
- [src/mc/explo/odpor/WakeupTree.hpp](src/mc/explo/odpor/WakeupTree.hpp)
- [src/mc/explo/odpor/WakeupTree_test.cpp](src/mc/explo/odpor/WakeupTree_test.cpp)
- [src/mc/explo/odpor/odpor_forward.hpp](src/mc/explo/odpor/odpor_forward.hpp)
- [src/mc/explo/simgrid_mc.cpp](src/mc/explo/simgrid_mc.cpp)
- [src/mc/mc_base.cpp](src/mc/mc_base.cpp)
- [src/mc/mc_config.cpp](src/mc/mc_config.cpp)
- [src/mc/mc_config.hpp](src/mc/mc_config.hpp)
- [src/mc/mc_forward.hpp](src/mc/mc_forward.hpp)
- [src/mc/mc_global.cpp](src/mc/mc_global.cpp)
- [src/mc/mc_record.cpp](src/mc/mc_record.cpp)
- [src/mc/xbt_intrusiveptr.hpp](src/mc/xbt_intrusiveptr.hpp)

</details>



Communication determinism is a property of distributed systems where the communication patterns between processes remain consistent across different executions. SimGrid's model checker provides functionality to verify whether applications exhibit communication determinism, which is crucial for ensuring reliable and predictable behavior in parallel and distributed applications. This feature allows users to detect when the ordering or content of messages might vary between different runs due to non-deterministic factors.

For information about the overall model checking architecture, see [Model Checking Architecture](#6.1).

## Overview of Communication Determinism

Communication determinism comes in two flavors in SimGrid:

1. **Send-determinism**: Only verifies that the sending operations (sources, destinations, and message contents) are consistent across executions.
2. **Full communication determinism**: Verifies both sending and receiving operations are consistent.

```mermaid
flowchart TD
    subgraph "Communication Determinism Types"
        SendDet["Send-determinism"]
        FullDet["Full communication determinism"]
    end
    
    subgraph "What's Checked"
        SendPatterns["Send patterns (sources, destinations, contents)"]
        RecvPatterns["Receive patterns (order, sources, contents)"]
    end
    
    SendDet --> SendPatterns
    FullDet --> SendPatterns
    FullDet --> RecvPatterns
```

Sources:
- [src/mc/mc_config.cpp:96-105]()
- [src/mc/explo/CommunicationDeterminismChecker.cpp:97-98]()

## Architecture and Integration

Communication determinism checking is implemented as an extension to the standard model checking exploration algorithm. It works by recording and comparing communication patterns across different execution paths.

```mermaid
graph TD
    subgraph "Model Checking Core"
        DFSExplorer["DFS Explorer"]
        ModelChecker["Model Checker Core"]
    end
    
    subgraph "Communication Determinism"
        CommDetExt["CommDetExtension"]
        StateCommDet["StateCommDet"]
        PatternComm["PatternCommunication"]
    end
    
    subgraph "Components"
        Hooks["Transition Hooks"]
        CompareAlgo["Compare Algorithm"]
        Patterns["Pattern Storage"]
    end
    
    ModelChecker --> DFSExplorer
    DFSExplorer --> CommDetExt
    CommDetExt --> StateCommDet
    CommDetExt --> PatternComm
    CommDetExt --> Hooks
    CommDetExt --> CompareAlgo
    CommDetExt --> Patterns
```

Sources:
- [src/mc/explo/CommunicationDeterminismChecker.cpp:65-95]()
- [src/mc/explo/CommunicationDeterminismChecker.cpp:133-150]()
- [src/mc/explo/simgrid_mc.cpp:60-62]()

## Key Components and Data Structures

### PatternCommunication

The core data structure used to track communications:

```mermaid
classDiagram
    class PatternCommunication {
        +int num
        +uintptr_t comm_addr
        +PatternCommunicationType type
        +unsigned long src_proc
        +unsigned long dst_proc
        +unsigned mbox
        +unsigned size
        +int tag
        +int index
        +dup()
    }
    
    class PatternCommunicationType {
        <<enumeration>>
        none
        send
        receive
    }
    
    class CommPatternDifference {
        <<enumeration>>
        NONE
        TYPE
        MBOX
        TAG
        SRC_PROC
        DST_PROC
        DATA_SIZE
    }
    
    PatternCommunication --> PatternCommunicationType
```

A `PatternCommunication` represents an individual communication operation, storing all relevant information such as the source process, destination process, mailbox, size, and tag.

Sources:
- [src/mc/explo/CommunicationDeterminismChecker.cpp:31-55]()
- [src/mc/explo/CommunicationDeterminismChecker.cpp:23-25]()

### Communication Patterns Storage

The system maintains two primary structures for storing communication patterns:

1. **Initial Communications Pattern**: Records the first execution's communication pattern to use as a reference
2. **Incomplete Communications Pattern**: Tracks communications that have been started but not yet completed

```mermaid
graph TD
    subgraph "State Extensions"
        CommDetExtension["CommDetExtension (per exploration)"]
        StateCommDet["StateCommDet (per state)"]
    end
    
    subgraph "Communication Tracking"
        InitialPattern["initial_communications_pattern"]
        IncompletePattern["incomplete_communications_pattern"]
        SendDet["send_deterministic"]
        RecvDet["recv_deterministic"]
    end
    
    CommDetExtension --> InitialPattern
    CommDetExtension --> IncompletePattern
    CommDetExtension --> SendDet
    CommDetExtension --> RecvDet
    StateCommDet --> IncompletePattern
    StateCommDet --> InitialPattern
```

The patterns are stored per process and indexed by the actor's process ID.

Sources:
- [src/mc/explo/CommunicationDeterminismChecker.cpp:65-94]()
- [src/mc/explo/CommunicationDeterminismChecker.cpp:97-131]()

## Algorithm

The communication determinism checker works by:

1. Recording all communication operations during the first explored execution path
2. Comparing subsequent execution paths against this reference pattern
3. Reporting non-determinism when divergences are detected

### Pattern Collection

The system collects patterns by:

1. Capturing async send and receive operations
2. Completing the patterns when wait operations occur
3. Storing the patterns for comparison

```mermaid
sequenceDiagram
    participant MC as "Model Checker"
    participant CDC as "CommDet Checker"
    participant App as "Application"
    
    MC->>CDC: exploration_start()
    Note over CDC: Initialize pattern storage
    
    App->>MC: execute_transition()
    MC->>CDC: handle_comm_pattern()
    
    alt Send or Receive operation
        CDC->>CDC: get_comm_pattern()
        Note over CDC: Store incomplete pattern
    else Wait operation
        CDC->>CDC: complete_comm_pattern()
        alt First execution
            CDC->>CDC: Store pattern
        else Subsequent execution
            CDC->>CDC: enforce_deterministic_pattern()
            Note over CDC: Compare with stored pattern
        end
    end
    
    MC->>CDC: on_backtracking()
    Note over CDC: Mark initial pattern as complete
```

Sources:
- [src/mc/explo/CommunicationDeterminismChecker.cpp:242-272]()
- [src/mc/explo/CommunicationDeterminismChecker.cpp:326-354]()

### Pattern Comparison

When comparing patterns, the system checks for differences in:

- Communication type (send vs receive)
- Mailbox
- Source process
- Destination process
- Tag
- Data size

Any differences trigger a non-determinism report, with different behaviors depending on the configuration:

- With `_sg_mc_send_determinism`, only send-pattern differences are reported
- With `_sg_mc_comms_determinism`, both send and receive differences are reported

Sources:
- [src/mc/explo/CommunicationDeterminismChecker.cpp:133-150]()
- [src/mc/explo/CommunicationDeterminismChecker.cpp:167-204]()
- [src/mc/explo/CommunicationDeterminismChecker.cpp:206-238]()

## Configuration and Usage

To enable communication determinism checking, use the following configuration options:

| Option | Description | Default |
|--------|-------------|---------|
| `--cfg=model-check/communications-determinism:1` | Enable full communication determinism checking | false |
| `--cfg=model-check/send-determinism:1` | Enable send-determinism checking only | false |

Example command:

```
simgrid-mc --cfg=model-check/communications-determinism:1 your_program
```

When a non-deterministic communication pattern is detected, the model checker outputs information about the type of non-determinism and the specific difference:

```
****************************************************
***** Non-deterministic communications pattern *****
****************************************************
The send communications pattern of the actor X is different! Different destination for communication #Y
```

Sources:
- [src/mc/mc_config.cpp:96-105]()
- [src/mc/explo/CommunicationDeterminismChecker.cpp:220-236]()
- [src/mc/explo/simgrid_mc.cpp:60-62]()

## Implementation Details

### Extension Mechanism

The implementation uses SimGrid's extension mechanism to attach additional data to both the exploration algorithm and individual states:

1. `CommDetExtension`: Extends the `Exploration` class to track communication patterns across the entire exploration
2. `StateCommDet`: Extends each `State` to store the communication pattern at that specific point in the exploration

This design allows the system to restore the communication pattern state when backtracking during exploration.

```mermaid
graph TD
    subgraph "Base Classes"
        Exploration["Exploration"]
        State["State"]
    end
    
    subgraph "Extensions"
        CommDetExtension["CommDetExtension"]
        StateCommDet["StateCommDet"]
    end
    
    Exploration --> CommDetExtension
    State --> StateCommDet
    CommDetExtension --> StateCommDet
```

Sources:
- [src/mc/explo/CommunicationDeterminismChecker.cpp:65-95]()
- [src/mc/explo/CommunicationDeterminismChecker.cpp:96-131]()

### Transition Hooks

The communication determinism checker hooks into the model checker's transition system to observe and track communications:

```mermaid
flowchart TD
    subgraph "Signal Handlers"
        exploration_start["on_exploration_start"]
        backtracking["on_backtracking"]
        state_creation["on_state_creation"]
        restore_state["on_restore_state"]
        transition_replay["on_transition_replay"]
        transition_execute["on_transition_execute"]
    end
    
    subgraph "Handler Functions"
        init["exploration_start()"]
        mark_complete["initial_communications_pattern_done = true"]
        create_state_ext["state->extension_set(new StateCommDet)"]
        restore_patterns["restore_communications_pattern()"]
        handle_pattern["handle_comm_pattern()"]
        handle_pattern2["handle_comm_pattern()"]
    end
    
    exploration_start --> init
    backtracking --> mark_complete
    state_creation --> create_state_ext
    restore_state --> restore_patterns
    transition_replay --> handle_pattern
    transition_execute --> handle_pattern2
```

Sources:
- [src/mc/explo/CommunicationDeterminismChecker.cpp:326-353]()

## Relationship with Model Checking

Communication determinism checking integrates with SimGrid's model checking system, leveraging the exploration of state spaces to verify deterministic behavior. It differs from traditional safety or liveness properties checked by the model checker:

| Property | Focus | Detection |
|----------|-------|-----------|
| Safety | System never reaches a bad state | Reports violations on detection |
| Liveness | Something good eventually happens | Requires cycle detection |
| Communication Determinism | Communication patterns are consistent | Compares patterns across executions |

This allows detecting subtle non-deterministic behaviors that might lead to inconsistent results across different runs of a distributed application.

Sources:
- [src/mc/explo/simgrid_mc.cpp:60-62]()
- [src/mc/mc_config.cpp:96-105]()

## Limitations and Considerations

- Communication determinism checking introduces additional overhead to the model checking process
- It is separate from actual deadlock or safety property verification
- It is particularly valuable for understanding the behavior of complex distributed applications
- Non-deterministic communications can indicate potential issues even if they don't cause immediately observable failures

Sources:
- [src/mc/explo/CommunicationDeterminismChecker.cpp:220-236]()

---

# Page: Programming Interfaces

# Programming Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [docs/Build.sh](docs/Build.sh)
- [docs/find-missing.ignore](docs/find-missing.ignore)
- [docs/find-missing.py](docs/find-missing.py)
- [docs/source/Plugins.rst](docs/source/Plugins.rst)
- [docs/source/app_s4u.rst](docs/source/app_s4u.rst)
- [examples/README.rst](examples/README.rst)
- [examples/cpp/CMakeLists.txt](examples/cpp/CMakeLists.txt)
- [examples/java/CMakeLists.txt](examples/java/CMakeLists.txt)
- [examples/python/CMakeLists.txt](examples/python/CMakeLists.txt)
- [examples/python/smpi_all2all/smpi_all2all.py](examples/python/smpi_all2all/smpi_all2all.py)
- [examples/python/smpi_all2all/smpi_all2all.tesh](examples/python/smpi_all2all/smpi_all2all.tesh)
- [examples/python/smpi_allgather/smpi_allgather.py](examples/python/smpi_allgather/smpi_allgather.py)
- [examples/python/smpi_allgather/smpi_allgather.tesh](examples/python/smpi_allgather/smpi_allgather.tesh)
- [examples/python/smpi_allreduce/smpi_allreduce.py](examples/python/smpi_allreduce/smpi_allreduce.py)
- [examples/python/smpi_allreduce/smpi_allreduce.tesh](examples/python/smpi_allreduce/smpi_allreduce.tesh)
- [examples/python/smpi_bcast/smpi_bcast.py](examples/python/smpi_bcast/smpi_bcast.py)
- [examples/python/smpi_bcast/smpi_bcast.tesh](examples/python/smpi_bcast/smpi_bcast.tesh)
- [examples/python/smpi_reduce/smpi_reduce.py](examples/python/smpi_reduce/smpi_reduce.py)
- [examples/python/smpi_reduce/smpi_reduce.tesh](examples/python/smpi_reduce/smpi_reduce.tesh)
- [examples/python/smpi_reducescatter/smpi_reducescatter.tesh](examples/python/smpi_reducescatter/smpi_reducescatter.tesh)
- [include/simgrid/forward.h](include/simgrid/forward.h)
- [src/bindings/java/org/simgrid/s4u/Activity.java](src/bindings/java/org/simgrid/s4u/Activity.java)
- [src/bindings/java/org/simgrid/s4u/Actor.java](src/bindings/java/org/simgrid/s4u/Actor.java)
- [src/bindings/java/org/simgrid/s4u/Comm.java](src/bindings/java/org/simgrid/s4u/Comm.java)
- [src/bindings/java/org/simgrid/s4u/Disk.java](src/bindings/java/org/simgrid/s4u/Disk.java)
- [src/bindings/java/org/simgrid/s4u/Engine.java](src/bindings/java/org/simgrid/s4u/Engine.java)
- [src/bindings/java/org/simgrid/s4u/Exec.java](src/bindings/java/org/simgrid/s4u/Exec.java)
- [src/bindings/java/org/simgrid/s4u/Host.java](src/bindings/java/org/simgrid/s4u/Host.java)
- [src/bindings/java/org/simgrid/s4u/Io.java](src/bindings/java/org/simgrid/s4u/Io.java)
- [src/bindings/java/org/simgrid/s4u/NetZone.java](src/bindings/java/org/simgrid/s4u/NetZone.java)
- [src/bindings/java/org/simgrid/s4u/simgridJNI.java](src/bindings/java/org/simgrid/s4u/simgridJNI.java)
- [src/bindings/java/simgrid-java.cpp](src/bindings/java/simgrid-java.cpp)
- [src/bindings/python/simgrid_python.cpp](src/bindings/python/simgrid_python.cpp)
- [src/bindings/python/smpi_python.cpp](src/bindings/python/smpi_python.cpp)
- [tools/cmake/DefinePackages.cmake](tools/cmake/DefinePackages.cmake)
- [tools/cmake/Tests.cmake](tools/cmake/Tests.cmake)

</details>



## Overview of SimGrid Programming Interfaces

This page provides a comprehensive overview of the various programming interfaces available in SimGrid. SimGrid offers multiple ways to interact with its simulation capabilities, allowing users to choose the programming language and paradigm that best suits their needs.

For documentation on specific topics like model checking or platform description, please refer to other wiki pages like [Model Checking](#6) or [Platform](#4).

## Core Programming Interfaces

SimGrid provides several primary programming interfaces:

1. **S4U (SimGrid for You)** - The main C++ API
2. **Python Bindings** - Python interface to SimGrid
3. **Java Bindings** - Java interface to SimGrid
4. **C Interface** - C language API for SimGrid
5. **SMPI (SimGrid MPI)** - MPI implementation for simulation

The following diagram shows the relationship between these interfaces:

```mermaid
graph TD
    subgraph "User Interfaces"
        S4U["S4U API (C++)"]
        C["C Interface"]
        Python["Python Bindings"]
        Java["Java Bindings"]
        SMPI["SMPI (MPI Implementation)"]
    end
    
    subgraph "SimGrid Core"
        Kernel["SimGrid Kernel"]
    end
    
    S4U --> Kernel
    C --> S4U
    Python --> S4U
    Java --> S4U
    SMPI --> Kernel
```

Sources: [docs/source/app_s4u.rst:1-64](), [tools/cmake/DefinePackages.cmake:55-229](), [src/bindings/python/simgrid_python.cpp:1-100](), [tools/cmake/DefinePackages.cmake:762-767]()

## S4U API - The Main C++ Interface

S4U (SimGrid for You) is the primary interface for SimGrid, designed to provide a modern C++ API for describing distributed algorithms. Since version 3.33 (Spring 2023), S4U is the main interface of SimGrid for algorithms and is feature complete, although it may evolve slightly in future releases.

### Key Concepts in S4U

The S4U API revolves around several core concepts:

1. **Actors**: Active entities that execute user-provided functions
2. **Resources**: Physical entities including Hosts, Links, and Disks
3. **Activities**: Actions performed by actors (Exec, Comm, Io)
4. **Synchronization Objects**: Barrier, ConditionVariable, Mutex, Semaphore
5. **Communication Abstractions**: Mailbox, MessageQueue

```mermaid
classDiagram
    class Engine {
        +run()
        +load_platform()
        +register_actor()
        +host_by_name()
    }
    
    class Actor {
        +execute()
        +sleep_for()
        +suspend()
        +join()
        +kill()
    }
    
    class Activity {
        +start()
        +wait()
        +cancel()
        +is_finished()
    }
    
    class Host {
        +get_speed()
        +is_on()
        +turn_on()
        +turn_off()
    }
    
    class Link {
        +get_bandwidth()
        +get_latency()
        +is_on()
    }
    
    class Mailbox {
        +put()
        +get()
        +put_async()
        +get_async()
    }
    
    class Comm
    class Exec
    class Io
    
    Activity <|-- Comm
    Activity <|-- Exec
    Activity <|-- Io
    
    Engine -- Actor : manages
    Actor -- Activity : creates
    Activity -- Host : uses
    Activity -- Link : uses
    Actor -- Mailbox : uses
```

Sources: [docs/source/app_s4u.rst:18-62](), [include/simgrid/forward.h:18-135]()

## Language Bindings

SimGrid provides language bindings for Python and Java, allowing users to write SimGrid simulations in these languages without needing to write C++ code.

### Binding Architecture

The binding mechanisms work as follows:

```mermaid
graph TD
    subgraph "Code"
        PyCode["Python Code"]
        JavaCode["Java Code"]
        CppCode["C++ Code"]
    end
    
    subgraph "Binding Layer"
        Pybind11["pybind11 Library"]
        JNI["Java Native Interface"]
    end
    
    subgraph "SimGrid Core"
        S4UAPI["S4U API"]
        SimgridKernel["SimGrid Kernel"]
    end
    
    PyCode --> Pybind11
    JavaCode --> JNI
    CppCode --> S4UAPI
    
    Pybind11 --> S4UAPI
    JNI --> S4UAPI
    S4UAPI --> SimgridKernel
```

Sources: [src/bindings/python/simgrid_python.cpp:1-175](), [src/bindings/java/simgrid-java.cpp:1-175]()

### Python Bindings

The Python bindings expose the SimGrid functionality to Python, making it easy to create simulations in Python. The bindings are implemented using pybind11, which provides a seamless integration between C++ and Python.

Key components exposed to Python:
- `simgrid.Engine` - Simulation engine
- `simgrid.Actor` - Active entities
- `simgrid.Host`, `simgrid.Link`, `simgrid.Disk` - Resources
- `simgrid.Comm`, `simgrid.Exec`, `simgrid.Io` - Activities
- `simgrid.Mailbox` - Communication points
- `simgrid.Barrier`, `simgrid.Mutex`, `simgrid.Semaphore` - Synchronization objects
- `simgrid.this_actor` namespace - Functions for the current actor

Sources: [src/bindings/python/simgrid_python.cpp:90-175](), [examples/python/CMakeLists.txt:12-44]()

### Java Bindings

The Java bindings provide Java classes that map to SimGrid's C++ classes. These bindings use JNI (Java Native Interface) to bridge between Java and C++.

Key Java classes in package `org.simgrid.s4u`:
- `Engine` - Simulation engine
- `Actor` - Active entities
- `Host`, `Link`, `Disk` - Resources
- `Activity`, `Comm`, `Exec`, `Io` - Activities
- `Mailbox` - Communication points
- `Barrier`, `Mutex`, `Semaphore`, `ConditionVariable` - Synchronization objects

Sources: [src/bindings/java/simgrid-java.cpp:1-175](), [src/bindings/java/org/simgrid/s4u/Actor.java:1-13](), [src/bindings/java/org/simgrid/s4u/Activity.java:1-17](), [examples/java/CMakeLists.txt:1-81]()

## C Interface

SimGrid provides a C interface for users who prefer or need to use C. This interface is a wrapper around the C++ S4U API and provides similar functionality.

The C interface defines the following types to represent SimGrid objects:
- `sg_actor_t` - Actor
- `sg_host_t` - Host
- `sg_link_t` - Link
- `sg_disk_t` - Disk
- `sg_mailbox_t` - Mailbox
- `sg_comm_t`, `sg_exec_t`, `sg_io_t` - Activities
- `sg_bar_t`, `sg_mutex_t`, `sg_sem_t`, `sg_cond_t` - Synchronization objects

Sources: [include/simgrid/forward.h:280-359]()

## SMPI (SimGrid MPI)

SMPI is SimGrid's implementation of the MPI (Message Passing Interface) standard. It allows users to run MPI applications in the SimGrid simulation environment without modifying the applications.

```mermaid
graph TD
    subgraph "MPI Code"
        MPIApp["MPI Application"]
        MPIFunctions["MPI Functions (MPI_Send, MPI_Recv, etc.)"]
    end
    
    subgraph "SMPI"
        SMPIWrappers["SMPI Compiler Wrappers (smpicc, smpif90)"]
        SMPIRuntime["SMPI Runtime (smpirun)"]
        SMPIImpl["SMPI Implementation"]
    end
    
    subgraph "SimGrid"
        S4U["S4U API"]
        SimgridKernel["SimGrid Kernel"]
    end
    
    MPIApp --> MPIFunctions
    MPIFunctions --> SMPIImpl
    SMPIWrappers --> MPIApp
    SMPIRuntime --> SMPIImpl
    SMPIImpl --> S4U
    S4U --> SimgridKernel
```

SMPI provides:
- Compiler wrappers (`smpicc`, `smpicxx`, `smpif90`) for C, C++, and Fortran
- Runtime system (`smpirun`) to launch MPI applications in the simulation
- Implementation of MPI functions mapped to SimGrid primitives
- Python bindings for MPI simulation

Sources: [tools/cmake/DefinePackages.cmake:55-229](), [src/bindings/python/smpi_python.cpp:1-42]()

## API Correspondence

The following table shows the correspondence between different interfaces:

| C++ API (S4U) | C API | Python API | Java API |
|---------------|-------|------------|----------|
| `simgrid::s4u::Actor` | `sg_actor_t` | `simgrid.Actor` | `org.simgrid.s4u.Actor` |
| `simgrid::s4u::Engine` | `simgrid_*` functions | `simgrid.Engine` | `org.simgrid.s4u.Engine` |
| `simgrid::s4u::Host` | `sg_host_t` | `simgrid.Host` | `org.simgrid.s4u.Host` |
| `simgrid::s4u::Link` | `sg_link_t` | `simgrid.Link` | `org.simgrid.s4u.Link` |
| `simgrid::s4u::Mailbox` | `sg_mailbox_t` | `simgrid.Mailbox` | `org.simgrid.s4u.Mailbox` |
| `simgrid::s4u::Comm` | `sg_comm_t` | `simgrid.Comm` | `org.simgrid.s4u.Comm` |
| `simgrid::s4u::Exec` | `sg_exec_t` | `simgrid.Exec` | `org.simgrid.s4u.Exec` |
| `simgrid::s4u::Io` | `sg_io_t` | `simgrid.Io` | `org.simgrid.s4u.Io` |

Sources: [include/simgrid/forward.h:256-359](), [src/bindings/python/simgrid_python.cpp:40-69](), [src/bindings/java/org/simgrid/s4u/simgridJNI.java:1-92]()

## Choosing the Right Interface

Here's a guide to help you choose which interface to use based on your needs:

| Interface | Best For |
|-----------|----------|
| S4U (C++) | New projects where performance and flexibility are important |
| Python Bindings | Rapid prototyping or if you prefer Python |
| Java Bindings | Integrating with Java applications or if you prefer Java |
| C Interface | Projects where C is required |
| SMPI | Running or developing MPI applications |

## Best Practices

1. **Use Deployment Files**: Define actors in XML files rather than creating them directly in code
2. **Use Platform Files**: Define platforms in XML for better separation of concerns
3. **Use Mailboxes for Communication**: Mailboxes provide a clean communication abstraction
4. **Use ActivitySet for Multiple Activities**: When dealing with multiple activities, use ActivitySet to wait for any or all of them
5. **Handle Exceptions**: Properly handle exceptions like NetworkFailureException and TimeoutException

Sources: [docs/source/app_s4u.rst:223-330](), [examples/README.rst:24-122]()

## Conclusion

SimGrid provides multiple programming interfaces to suit different needs and programming styles. The S4U API is the primary interface for C++ users, while language bindings for Python and Java, a C interface, and SMPI provide alternatives for other use cases. By choosing the appropriate interface and following best practices, users can effectively leverage SimGrid's simulation capabilities regardless of their preferred programming language.

Sources: [docs/source/app_s4u.rst:1-62](), [tools/cmake/DefinePackages.cmake:1-60](), [src/bindings/python/simgrid_python.cpp:1-40](), [src/bindings/java/simgrid-java.cpp:1-60]()

---

# Page: Python Bindings

# Python Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Build.sh](docs/Build.sh)
- [docs/find-missing.ignore](docs/find-missing.ignore)
- [docs/find-missing.py](docs/find-missing.py)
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
- [docs/source/Plugins.rst](docs/source/Plugins.rst)
- [docs/source/Tutorial_Algorithms.rst](docs/source/Tutorial_Algorithms.rst)
- [docs/source/Tutorial_MPI_Applications.rst](docs/source/Tutorial_MPI_Applications.rst)
- [docs/source/Tutorial_Model-checking.rst](docs/source/Tutorial_Model-checking.rst)
- [docs/source/XML_reference.rst](docs/source/XML_reference.rst)
- [docs/source/app_s4u.rst](docs/source/app_s4u.rst)
- [docs/source/app_smpi.rst](docs/source/app_smpi.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [examples/README.rst](examples/README.rst)
- [examples/cpp/comm-host2host/s4u-comm-host2host.cpp](examples/cpp/comm-host2host/s4u-comm-host2host.cpp)
- [examples/cpp/comm-host2host/s4u-comm-host2host.tesh](examples/cpp/comm-host2host/s4u-comm-host2host.tesh)
- [examples/python/CMakeLists.txt](examples/python/CMakeLists.txt)
- [examples/python/smpi_all2all/smpi_all2all.py](examples/python/smpi_all2all/smpi_all2all.py)
- [examples/python/smpi_all2all/smpi_all2all.tesh](examples/python/smpi_all2all/smpi_all2all.tesh)
- [examples/python/smpi_allgather/smpi_allgather.py](examples/python/smpi_allgather/smpi_allgather.py)
- [examples/python/smpi_allgather/smpi_allgather.tesh](examples/python/smpi_allgather/smpi_allgather.tesh)
- [examples/python/smpi_allreduce/smpi_allreduce.py](examples/python/smpi_allreduce/smpi_allreduce.py)
- [examples/python/smpi_allreduce/smpi_allreduce.tesh](examples/python/smpi_allreduce/smpi_allreduce.tesh)
- [examples/python/smpi_bcast/smpi_bcast.py](examples/python/smpi_bcast/smpi_bcast.py)
- [examples/python/smpi_bcast/smpi_bcast.tesh](examples/python/smpi_bcast/smpi_bcast.tesh)
- [examples/python/smpi_reduce/smpi_reduce.py](examples/python/smpi_reduce/smpi_reduce.py)
- [examples/python/smpi_reduce/smpi_reduce.tesh](examples/python/smpi_reduce/smpi_reduce.tesh)
- [examples/python/smpi_reducescatter/smpi_reducescatter.tesh](examples/python/smpi_reducescatter/smpi_reducescatter.tesh)
- [include/simgrid/forward.h](include/simgrid/forward.h)
- [src/bindings/python/simgrid_python.cpp](src/bindings/python/simgrid_python.cpp)
- [src/bindings/python/smpi_python.cpp](src/bindings/python/smpi_python.cpp)

</details>



This page documents the Python interface to SimGrid, which enables Python developers to use the SimGrid simulation framework for developing and testing distributed applications. For information about other language bindings, see [Java Bindings](#7.2).

## Introduction and Purpose

The SimGrid Python bindings provide a Pythonic interface to the SimGrid simulation kernel and S4U API, allowing developers to write simulation scripts in Python rather than C++. These bindings use pybind11 to expose SimGrid's C++ classes and functions to Python, providing access to the full power of SimGrid's simulation capabilities.

The Python bindings support all core SimGrid concepts including actors, hosts, networking, and synchronization primitives. Additionally, these bindings include optional support for SMPI (SimGrid MPI) to simulate MPI applications in Python.

Sources: [src/bindings/python/simgrid_python.cpp:1-113](), [docs/source/app_s4u.rst:18-64]()

## Architecture

The Python bindings serve as a bridge between Python applications and the SimGrid simulation engine. They expose the SimGrid S4U API to Python, allowing Python code to interact with the simulation kernel.

```mermaid
graph TD
    PyApp["Python Application"]
    PyBindings["simgrid Python Module<br>(simgrid_python.cpp)"]
    S4U["SimGrid S4U API"]
    SMPI["SMPI Interface"]
    Kernel["SimGrid Simulation Kernel"]
    
    PyApp --> PyBindings
    PyBindings --> S4U
    PyBindings -- "if SIMGRID_HAVE_PYTHON_SMPI" --> SMPI
    S4U --> Kernel
    SMPI --> Kernel
```

Sources: [src/bindings/python/simgrid_python.cpp:1-15](), [src/bindings/python/simgrid_python.cpp:72-74]()

## Core Components

The Python bindings expose the main components of SimGrid to Python applications:

```mermaid
graph TD
    PyBindings["simgrid Python Module"]
    
    subgraph "Exposed SimGrid Components"
        Engine["Engine<br>(simulation control)"]
        Actor["Actor<br>(execution units)"]
        ThisActor["this_actor<br>(current actor API)"]
        Resources["Resources<br>(Host, Link, Disk)"]
        Activities["Activities<br>(Comm, Exec, Io)"]
        Sync["Synchronization<br>(Mutex, Barrier, Semaphore)"]
        Mailbox["Mailbox<br>(communication rendezvous)"]
        NetZone["NetZone<br>(network topology)"]
    end
    
    PyBindings --> Engine
    PyBindings --> Actor
    PyBindings --> ThisActor
    PyBindings --> Resources
    PyBindings --> Activities
    PyBindings --> Sync
    PyBindings --> Mailbox
    PyBindings --> NetZone
```

Sources: [src/bindings/python/simgrid_python.cpp:40-173](), [src/bindings/python/simgrid_python.cpp:175-535]()

### Module Structure

The Python bindings are organized into a `simgrid` module with the following structure:

| Component | Description |
|-----------|-------------|
| `simgrid.Engine` | The simulation engine that controls the simulation |
| `simgrid.Actor` | Represents execution entities in the simulation |
| `simgrid.this_actor` | Namespace for the current actor's operations |
| `simgrid.Host` | Represents hosts (computing resources) |
| `simgrid.Link` | Represents network links |
| `simgrid.Disk` | Represents storage devices |
| `simgrid.Comm` | Communication activities |
| `simgrid.Exec` | Computation activities |
| `simgrid.Io` | I/O activities |
| `simgrid.Mailbox` | Communication rendezvous points |
| `simgrid.Mutex` | Mutual exclusion primitive |
| `simgrid.Barrier` | Synchronization barrier |
| `simgrid.Semaphore` | Counting semaphore |
| `simgrid.NetZone` | Network zone (topology container) |

Sources: [src/bindings/python/simgrid_python.cpp:90-535]()

## Implementation Details

The Python bindings are implemented using pybind11, which creates Python wrappers for C++ classes and functions. The main binding file is `simgrid_python.cpp`, which registers the SimGrid classes and functions with the Python interpreter.

### Bindings Implementation

The bindings follow these key implementation patterns:

1. **Module Definition**: The module is defined with `PYBIND11_MODULE(simgrid, m)` where `m` is the module object.
2. **Exception Registration**: SimGrid exceptions are registered with Python to provide proper error handling.
3. **Class and Function Registration**: Each SimGrid class and function is registered with pybind11, exposing it to Python.
4. **Smart Pointers**: The SimGrid object model uses intrusive_ptr for reference counting, which is supported by pybind11.
5. **GIL Management**: Python's Global Interpreter Lock (GIL) is released during long-running operations with `py::call_guard<py::gil_scoped_release>()`.

Sources: [src/bindings/python/simgrid_python.cpp:90-535](), [include/simgrid/forward.h:13-276]()

### Memory Management

SimGrid uses RAII (Resource Acquisition Is Initialization) with boost::intrusive_ptr for memory management. The Python bindings preserve this approach, ensuring that resources are properly managed.

```mermaid
graph TD
    PythonObject["Python Object"]
    IntrusivePtr["boost::intrusive_ptr<T>"]
    SimGridObject["SimGrid C++ Object"]
    
    PythonObject -- "References" --> IntrusivePtr
    IntrusivePtr -- "Manages Lifetime" --> SimGridObject
    
    SimGridObject -- "intrusive_ptr_add_ref()" --> SimGridObject
    SimGridObject -- "intrusive_ptr_release()" --> SimGridObject
```

Sources: [include/simgrid/forward.h:13-276](), [docs/source/app_s4u.rst:359-388]()

## SMPI Python Bindings

The Python bindings also include support for SMPI (SimGrid MPI), allowing Python applications to use MPI-like interfaces for communication. These bindings are conditionally compiled with the `SIMGRID_HAVE_PYTHON_SMPI` flag.

### SMPI Interface

The SMPI bindings include:

- MPI point-to-point communication (send, recv)
- MPI collective operations (bcast, reduce, alltoall, etc.)
- MPI data types and operators

Sources: [src/bindings/python/smpi_python.cpp:1-39](), [examples/python/CMakeLists.txt:6-10]()

### SMPI Examples

The Python SMPI bindings support various MPI operations including:

- `smpi_all2all`: All-to-all communication
- `smpi_allreduce`: Reduction and broadcast
- `smpi_allgather`: Gather from all to all
- `smpi_bcast`: Broadcast
- `smpi_reduce`: Reduction
- `smpi_reducescatter`: Reduce and scatter

Sources: [examples/python/CMakeLists.txt:22-24]()

## Using the Python Bindings

The Python bindings support the same simulation concepts as the C++ API, but with a more Pythonic interface.

### Basic Simulation Structure

A typical SimGrid Python simulation follows this pattern:

```python
import simgrid

# Initialize the simulation engine
engine = simgrid.Engine(sys.argv)

# Register actors
engine.register_actor("master", master)
engine.register_actor("worker", worker)

# Load platform and deployment
engine.load_platform("platform.xml")
engine.load_deployment("deployment.xml")

# Run the simulation
engine.run()
```

Sources: [docs/source/Tutorial_Algorithms.rst:186-199]()

### Actor Creation and Management

SimGrid's actor system can be accessed through `simgrid.Actor` for actor management and `simgrid.this_actor` for operations on the current actor.

#### Actor Examples:

- `actor-create`: Creating actors
- `actor-daemon`: Background actors
- `actor-join`: Synchronizing with actor completion
- `actor-kill`: Terminating actors
- `actor-migrate`: Moving actors between hosts
- `actor-suspend`: Pausing and resuming actors
- `actor-yield`: Cooperative multitasking

Sources: [examples/python/CMakeLists.txt:12-14](), [examples/README.rst:36-282]()

### Communication

Communication in SimGrid Python is primarily done through mailboxes, which serve as rendezvous points for actors.

#### Communication Examples:

- `comm-pingpong`: Basic message exchange
- `comm-wait`: Asynchronous communications
- `comm-waituntil`: Timeouts
- `comm-ready`: Checking for incoming messages
- `comm-suspend`: Pausing communications
- `comm-host2host`: Direct host-to-host communication

Sources: [examples/python/CMakeLists.txt:14-16](), [examples/README.rst:326-457]()

### Execution Control

The Python bindings provide control over simulated execution:

#### Execution Examples:

- `exec-basic`: Simple computations
- `exec-async`: Background computations
- `exec-remote`: Execution on other hosts
- `exec-ptask`: Parallel tasks

Sources: [examples/python/CMakeLists.txt:17-18](), [examples/README.rst:459-544]()

### Synchronization

Standard synchronization primitives are available:

- `synchro-barrier`: Barrier synchronization
- `synchro-mutex`: Mutual exclusion
- `synchro-semaphore`: Counting semaphores

Sources: [examples/python/CMakeLists.txt:22-23](), [examples/README.rst:1222-1299]()

## Installation and Usage Requirements

The Python bindings are an optional component of SimGrid that requires:

1. **Python 3**: The Python interpreter and development headers
2. **pybind11**: The C++ library for creating Python bindings
3. **SimGrid**: Built with Python support enabled

On Debian/Ubuntu systems, the Python bindings can be installed with:

```
apt install python3-simgrid
```

For custom builds, you need to ensure Python development files and pybind11 are installed:

```
apt install pybind11-dev python3-dev
```

Sources: [docs/source/Installing_SimGrid.rst:22-24](), [docs/source/Installing_SimGrid.rst:112-115]()

## Limitations and Considerations

When using the Python bindings, be aware of:

1. **GIL Management**: Long-running operations release the GIL, but be cautious with multithreaded Python code
2. **Thread Context**: SimGrid uses thread contexts by default with Python bindings (not swapped contexts)
3. **Exception Handling**: SimGrid exceptions are mapped to Python exceptions
4. **SMPI Support**: SMPI Python support is conditionally compiled

Sources: [src/bindings/python/simgrid_python.cpp:99-102](), [src/bindings/python/simgrid_python.cpp:104-112]()

## Conclusion

The SimGrid Python bindings provide a powerful way to develop distributed application simulations in Python. They expose the full functionality of SimGrid's simulation capabilities through a Pythonic interface, allowing developers to leverage Python's ease of use while benefiting from SimGrid's performance and accuracy.

These bindings are suitable for a wide range of use cases, from educational settings to research and development of complex distributed systems. While not as performance-oriented as the native C++ API, they provide a more accessible entry point to simulation for Python developers.

---

# Page: Java Bindings

# Java Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [examples/cpp/CMakeLists.txt](examples/cpp/CMakeLists.txt)
- [examples/java/CMakeLists.txt](examples/java/CMakeLists.txt)
- [include/xbt/log.h](include/xbt/log.h)
- [include/xbt/misc.h](include/xbt/misc.h)
- [include/xbt/sysdep.h](include/xbt/sysdep.h)
- [src/bindings/java/org/simgrid/s4u/Activity.java](src/bindings/java/org/simgrid/s4u/Activity.java)
- [src/bindings/java/org/simgrid/s4u/Actor.java](src/bindings/java/org/simgrid/s4u/Actor.java)
- [src/bindings/java/org/simgrid/s4u/Comm.java](src/bindings/java/org/simgrid/s4u/Comm.java)
- [src/bindings/java/org/simgrid/s4u/Disk.java](src/bindings/java/org/simgrid/s4u/Disk.java)
- [src/bindings/java/org/simgrid/s4u/Engine.java](src/bindings/java/org/simgrid/s4u/Engine.java)
- [src/bindings/java/org/simgrid/s4u/Exec.java](src/bindings/java/org/simgrid/s4u/Exec.java)
- [src/bindings/java/org/simgrid/s4u/Host.java](src/bindings/java/org/simgrid/s4u/Host.java)
- [src/bindings/java/org/simgrid/s4u/Io.java](src/bindings/java/org/simgrid/s4u/Io.java)
- [src/bindings/java/org/simgrid/s4u/NetZone.java](src/bindings/java/org/simgrid/s4u/NetZone.java)
- [src/bindings/java/org/simgrid/s4u/simgridJNI.java](src/bindings/java/org/simgrid/s4u/simgridJNI.java)
- [src/bindings/java/simgrid-java.cpp](src/bindings/java/simgrid-java.cpp)
- [src/xbt/log.cpp](src/xbt/log.cpp)
- [src/xbt/log_private.hpp](src/xbt/log_private.hpp)
- [src/xbt/snprintf.c](src/xbt/snprintf.c)
- [src/xbt/xbt_log_appender_file.cpp](src/xbt/xbt_log_appender_file.cpp)
- [src/xbt/xbt_log_layout_format.cpp](src/xbt/xbt_log_layout_format.cpp)
- [src/xbt/xbt_log_layout_simple.cpp](src/xbt/xbt_log_layout_simple.cpp)
- [tools/cmake/DefinePackages.cmake](tools/cmake/DefinePackages.cmake)
- [tools/cmake/Distrib.cmake](tools/cmake/Distrib.cmake)
- [tools/cmake/Java.cmake](tools/cmake/Java.cmake)
- [tools/cmake/MakeLib.cmake](tools/cmake/MakeLib.cmake)
- [tools/cmake/Tests.cmake](tools/cmake/Tests.cmake)

</details>



This page documents the Java bindings for SimGrid, which allow developers to create SimGrid simulations using Java instead of C/C++. The Java bindings provide a Java API that closely mirrors the S4U (SimGrid for You) C++ API, enabling users to leverage SimGrid's simulation capabilities while programming in Java.

## Introduction

The Java bindings consist of Java classes and interfaces that map to SimGrid's C++ entities via the Java Native Interface (JNI). These bindings enable Java applications to create and control simulations while the core simulation engine runs in native code for performance.

The bindings support most of SimGrid's functionality, including:
- Creating and managing simulations
- Defining actors and their behaviors
- Using hosts, links, and other resources
- Communication between actors
- Execution of computational activities

For Python bindings, see [Python Bindings](#7.1).

```mermaid
graph TD
    subgraph "Java Application Layer"
        JApp["Java Application"]
        JClasses["Java S4U Classes<br>(Actor, Host, etc.)"]
    end
    
    subgraph "Binding Layer"
        JNI["Java Native Interface (JNI)"]
        simgridJNI["simgridJNI Class"]
    end
    
    subgraph "SimGrid Native Layer"
        S4U["SimGrid S4U API"]
        SimCore["SimGrid Core"]
    end
    
    JApp --> JClasses
    JClasses --> simgridJNI
    simgridJNI --> JNI
    JNI --> S4U
    S4U --> SimCore
```

Sources: [src/bindings/java/simgrid-java.cpp:1-63](), [src/bindings/java/org/simgrid/s4u/simgridJNI.java:1-22]()

## Architecture

The Java bindings follow a thin wrapper design pattern where Java objects hold references to their C++ counterparts. The architecture consists of several key components:

```mermaid
classDiagram
    class Engine {
        +load_platform()
        +register_actor()
        +run()
    }
    
    class Actor {
        +run()
        +sleep_for()
        +execute()
    }
    
    class Activity {
        <<abstract>>
        +start()
        +wait()
        +cancel()
    }
    
    class Host {
        +is_on()
        +turn_on()
        +turn_off()
    }
    
    class Comm {
        +set_payload_size()
        +wait()
    }
    
    class Exec {
        +set_flops_amount()
        +wait()
    }
    
    class Io {
        +set_size()
        +wait()
    }
    
    class ActivitySet {
        +push()
        +wait_any()
        +wait_all()
    }
    
    Activity <|-- Comm
    Activity <|-- Exec
    Activity <|-- Io
    
    Engine -- Actor : manages
    Engine -- Host : contains
    Actor -- Activity : creates
    ActivitySet -- Activity : contains
```

Sources: [src/bindings/java/org/simgrid/s4u/Engine.java:1-16](), [src/bindings/java/org/simgrid/s4u/Activity.java:1-34](), [src/bindings/java/org/simgrid/s4u/Actor.java:1-28]()

### Native Interface

At the core of the Java bindings is the JNI layer that bridges Java and C++:

1. The `simgridJNI` class declares native methods corresponding to SimGrid functionality
2. The C++ implementation in `simgrid-java.cpp` implements these native methods
3. Java objects store pointers to C++ objects as opaque long values

```mermaid
sequenceDiagram
    participant User as "Java User Code"
    participant JClass as "Java S4U Class"
    participant JJNI as "simgridJNI"
    participant CPP as "C++ Implementation"
    participant S4U as "SimGrid S4U Core"
    
    User->>JClass: call method()
    JClass->>JJNI: call native method(ptr)
    JJNI->>CPP: JNI call
    CPP->>S4U: call equivalent C++ method
    S4U-->>CPP: return result
    CPP-->>JJNI: translate result to Java
    JJNI-->>JClass: return Java object
    JClass-->>User: return result
```

Sources: [src/bindings/java/simgrid-java.cpp:64-150](), [src/bindings/java/org/simgrid/s4u/simgridJNI.java:8-20]()

## Key Components

### Actor System

The Actor system is one of the core concepts in SimGrid. In the Java bindings:

1. Users extend the abstract `Actor` class and implement the `run()` method
2. The `Engine` creates and registers actors
3. Actors can perform computations, communications, and other activities

```java
public abstract class Actor {
    protected Actor() {}
    public abstract void run() throws SimgridException;
    
    // Internal method called by JNI
    public void do_run(long cPtr) {
        this.swigCPtr = cPtr;
        try {
            run();
        } catch (org.simgrid.s4u.ForcefulKillException e) {
            /* Actor killed, this is fine. */
        }
    }
}
```

Sources: [src/bindings/java/org/simgrid/s4u/Actor.java:1-28](), [src/bindings/java/simgrid-java.cpp:24-42]()

### Activity System

Activities represent tasks that actors can perform:

1. `Activity` is the base abstract class
2. `Comm` represents communication activities
3. `Exec` represents computation activities
4. `Io` represents I/O operations

Activities can be started, waited on, and canceled. They can also be grouped in `ActivitySet` objects for collective operations.

Sources: [src/bindings/java/org/simgrid/s4u/Activity.java:1-34](), [src/bindings/java/org/simgrid/s4u/Comm.java:1-63](), [src/bindings/java/org/simgrid/s4u/Exec.java:1-79](), [src/bindings/java/org/simgrid/s4u/Io.java:1-17]()

### Resource Models

Resource models represent simulation resources:

1. `Host` represents compute resources
2. `Link` represents network links
3. `Disk` represents storage resources
4. `NetZone` represents network topology zones

Sources: [src/bindings/java/org/simgrid/s4u/Host.java:1-47](), [src/bindings/java/org/simgrid/s4u/Disk.java:1-12](), [src/bindings/java/org/simgrid/s4u/NetZone.java:1-11]()

### Simulation Engine

The `Engine` class is the main entry point for Java simulations:

1. It initializes the simulation
2. Loads platform descriptions
3. Creates and registers actors
4. Runs the simulation

```java
Engine e = Engine.init(args);
e.load_platform("platform.xml");
e.register_actor("worker", () -> new MyWorkerActor());
e.run();
```

Sources: [src/bindings/java/org/simgrid/s4u/Engine.java:1-16]()

## Exception Handling

The Java bindings implement a sophisticated exception system to properly handle errors across the Java/C++ boundary:

1. C++ exceptions are translated to appropriate Java exceptions
2. Actor termination uses a special `ForcefulKillException`
3. All blocking calls are protected by try/catch blocks to handle actor termination

```mermaid
sequenceDiagram
    participant JActorRun as "Java Actor.run()"
    participant JNI as "Java→C++ Transition"
    participant CppCode as "C++ Code"
    participant KillerActor as "Another Actor (Killer)"
    
    JActorRun->>JNI: Blocking Call
    JNI->>CppCode: Execute Native Code
    
    KillerActor->>CppCode: kill_actor()
    
    CppCode-->>JNI: Throw ForcefulKillException
    
    Note over JNI: Catch exception, set Java exception
    
    JNI-->>JActorRun: Return + Java exception set
    Note over JActorRun: Exception caught in do_run()
```

Sources: [src/bindings/java/simgrid-java.cpp:14-42](), [src/bindings/java/simgrid-java.cpp:298-336]()

## Callback System

The Java bindings use a callback system to allow C++ code to call Java methods when events occur:

1. Java provides callback classes (e.g., `CallbackComm`, `CallbackExec`)
2. C++ code invokes these callbacks through JNI
3. This enables event-driven programming in Java simulations

```mermaid
graph TD
    subgraph "Java World"
        JCallback["Callback Objects<br>(CallbackComm, etc.)"]
        JHandle["Callback Handler<br>run() method"]
    end
    
    subgraph "C++ World"
        Signal["SimGrid Signal"]
        Handler["C++ Signal Handler"]
    end
    
    Signal --> Handler
    Handler --> |"JNI Upcall"| JCallback
    JCallback --> JHandle
```

Sources: [src/bindings/java/simgrid-java.cpp:44-63](), [src/bindings/java/simgrid-java.cpp:266-279]()

## Building and Using

### Building Java Bindings

SimGrid's Java bindings are built using CMake:

1. Ensure Java JDK is installed
2. Configure with `-Denable_java=ON`
3. Build SimGrid

```bash
cmake -Denable_java=ON .
make
```

Sources: [tools/cmake/Java.cmake:1-15](), [tools/cmake/MakeLib.cmake:19-22]()

### Using Java Bindings

To use the Java bindings in a project:

1. Include `simgrid.jar` in your classpath
2. Ensure native libraries (libsimgrid.so/dll) are available
3. Create a Java class that uses the SimGrid API

The build system can optionally package the native libraries inside the JAR file for easier deployment.

Sources: [tools/cmake/Java.cmake:33-140]()

## Memory Management

Memory management in the Java bindings involves:

1. Java objects holding pointers to C++ objects
2. C++ objects using reference counting (intrusive_ptr)
3. Java finalization to clean up native resources

```mermaid
graph TD
    subgraph "Java Heap"
        JObj["Java Object"]
        JPtrField["swigCPtr field"]
    end
    
    subgraph "C++ Heap"
        CppObj["C++ Object"]
        RefCount["Reference Counter"]
    end
    
    JObj --> JPtrField
    JPtrField -- "Points to" --> CppObj
    CppObj --> RefCount
```

Sources: [src/bindings/java/simgrid-java.cpp:1-13](), [src/bindings/java/org/simgrid/s4u/Activity.java:23-34]()

## Implementation Notes

### Extension Mechanism

The bindings use an extension mechanism to associate Java objects with C++ objects:

```cpp
struct ActorJavaExt {
  jobject jactor_;
  explicit ActorJavaExt(jobject jactor) : jactor_(jactor) {}
  static simgrid::xbt::Extension<simgrid::s4u::Actor, ActorJavaExt> EXTENSION_ID;
};
```

Sources: [src/bindings/java/simgrid-java.cpp:112-118]()

### JNI Performance Considerations

JNI calls have overhead, so the bindings are designed to minimize crossings between Java and C++:

1. Data is bundled to reduce the number of JNI calls
2. Strings and arrays are converted efficiently
3. Method IDs are cached at initialization

Sources: [src/bindings/java/simgrid-java.cpp:151-163](), [src/bindings/java/simgrid-java.cpp:370-400]()

## Examples

Below is a simple example of a Java actor:

```java
public class MyActor extends Actor {
    @Override
    public void run() throws SimgridException {
        Host host = Host.current();
        System.out.println("Hello from " + this.getName() + " on " + host.getName());
        
        // Sleep for 1 second of simulated time
        sleep_for(1);
        
        // Execute 1 million flops
        execute(1e6);
        
        // Send a message
        Mailbox.by_name("inbox").put("Message", 1000);
    }
}
```

And initializing the simulation:

```java
public class Main {
    public static void main(String[] args) {
        Engine e = Engine.init(args);
        e.load_platform("platform.xml");
        
        for (Host h : Engine.get_all_hosts()) {
            e.create_actor("worker", h, MyActor.class);
        }
        
        e.run();
    }
}
```

Sources: Examples based on API available in [src/bindings/java/org/simgrid/s4u/Actor.java](), [src/bindings/java/org/simgrid/s4u/Engine.java](), [src/bindings/java/org/simgrid/s4u/Host.java]()

## Conclusion

The Java bindings for SimGrid provide a comprehensive API that allows Java developers to utilize the full power of SimGrid's simulation capabilities. By using JNI to bridge between Java and C++, the bindings maintain the performance benefits of the C++ core while providing the ease of use and familiarity of Java.

The bindings are designed to be faithful to the S4U API, making it easy for users familiar with one to use the other. They handle complex issues like exception propagation and callbacks to provide a seamless experience for Java developers.

---

# Page: Instrumentation and Tracing

# Instrumentation and Tracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/simgrid/s4u/VirtualMachine.hpp](include/simgrid/s4u/VirtualMachine.hpp)
- [include/xbt/log.h](include/xbt/log.h)
- [include/xbt/misc.h](include/xbt/misc.h)
- [include/xbt/sysdep.h](include/xbt/sysdep.h)
- [src/instr/instr_config.cpp](src/instr/instr_config.cpp)
- [src/instr/instr_interface.cpp](src/instr/instr_interface.cpp)
- [src/instr/instr_paje_containers.cpp](src/instr/instr_paje_containers.cpp)
- [src/instr/instr_paje_containers.hpp](src/instr/instr_paje_containers.hpp)
- [src/instr/instr_paje_events.cpp](src/instr/instr_paje_events.cpp)
- [src/instr/instr_paje_events.hpp](src/instr/instr_paje_events.hpp)
- [src/instr/instr_paje_header.cpp](src/instr/instr_paje_header.cpp)
- [src/instr/instr_paje_trace.cpp](src/instr/instr_paje_trace.cpp)
- [src/instr/instr_paje_types.cpp](src/instr/instr_paje_types.cpp)
- [src/instr/instr_paje_types.hpp](src/instr/instr_paje_types.hpp)
- [src/instr/instr_platform.cpp](src/instr/instr_platform.cpp)
- [src/instr/instr_private.hpp](src/instr/instr_private.hpp)
- [src/instr/instr_resource_utilization.cpp](src/instr/instr_resource_utilization.cpp)
- [src/instr/instr_smpi.hpp](src/instr/instr_smpi.hpp)
- [src/plugins/vm/VmLiveMigration.cpp](src/plugins/vm/VmLiveMigration.cpp)
- [src/smpi/colls/smpi_automatic_selector.cpp](src/smpi/colls/smpi_automatic_selector.cpp)
- [src/smpi/internals/instr_smpi.cpp](src/smpi/internals/instr_smpi.cpp)
- [src/xbt/log.cpp](src/xbt/log.cpp)
- [src/xbt/log_private.hpp](src/xbt/log_private.hpp)
- [src/xbt/snprintf.c](src/xbt/snprintf.c)
- [src/xbt/xbt_log_appender_file.cpp](src/xbt/xbt_log_appender_file.cpp)
- [src/xbt/xbt_log_layout_format.cpp](src/xbt/xbt_log_layout_format.cpp)
- [src/xbt/xbt_log_layout_simple.cpp](src/xbt/xbt_log_layout_simple.cpp)
- [tools/cmake/Distrib.cmake](tools/cmake/Distrib.cmake)
- [tools/cmake/Java.cmake](tools/cmake/Java.cmake)
- [tools/cmake/MakeLib.cmake](tools/cmake/MakeLib.cmake)

</details>



The SimGrid instrumentation and tracing system provides powerful capabilities for monitoring, analyzing, and visualizing simulations. It allows users to capture events, state changes, and resource utilization during simulation and generate trace files that can be processed by external visualization tools or used for simulation replay.

For logging system information that appears in standard output during simulation, see the [Logging System](#8.1) page instead. This page focuses on the generation of structured trace files that can be used for post-mortem analysis.

## Key Concepts

### Trace Formats

SimGrid supports two primary trace formats:

1. **Paje**: The default format, supporting visualization of simulation events, states, and communication with tools like Vite or FrameSoc
2. **Time-Independent (TI)**: A format specifically designed for SMPI applications, enabling trace replay

### Components of the Tracing System

```mermaid
graph TD
    subgraph "User API"
        UserAPI["User API"]
        TraceAPI["Trace API"]
        SMPI_Trace["SMPI Trace API"]
    end
    
    subgraph "Core Components"
        TraceEngine["Trace Engine"]
        ConfigSystem["Configuration System"]
        EventSystem["Event System"]
        BufferSystem["Buffer System"]
        TypeSystem["Type System"]
        ContainerSystem["Container System"]
    end
    
    subgraph "Output Formats"
        PajeFormat["Paje Format"]
        TIFormat["Time-Independent Format"]
    end
    
    subgraph "Platform Integration"
        ActorInstr["Actor Instrumentation"]
        HostInstr["Host Instrumentation"]
        LinkInstr["Link Instrumentation"]
        VMInstr["VM Instrumentation"]
        SMPIInstr["SMPI Instrumentation"]
    end
    
    UserAPI --> TraceEngine
    TraceAPI --> TraceEngine
    SMPI_Trace --> TraceEngine
    
    TraceEngine --> ConfigSystem
    TraceEngine --> EventSystem
    TraceEngine --> BufferSystem
    TraceEngine --> TypeSystem
    TraceEngine --> ContainerSystem
    
    EventSystem --> BufferSystem
    BufferSystem --> PajeFormat
    BufferSystem --> TIFormat
    
    TraceEngine --> ActorInstr
    TraceEngine --> HostInstr
    TraceEngine --> LinkInstr
    TraceEngine --> VMInstr
    TraceEngine --> SMPIInstr
```

Sources: [src/instr/instr_private.hpp](), [src/instr/instr_config.cpp](), [src/instr/instr_paje_trace.cpp]()

## Enabling Tracing

Tracing is disabled by default and must be explicitly enabled through SimGrid's configuration system.

### Basic Configuration

To enable tracing with default settings:

```
--cfg=tracing:yes
```

To specify a custom trace file:

```
--cfg=tracing:yes --cfg=tracing/filename:mysimulation.trace
```

### Key Configuration Options

| Option | Description | Default |
|--------|-------------|---------|
| `tracing` | Enable the tracing system | `false` |
| `tracing/filename` | Trace file created by the instrumented SimGrid | `simgrid.trace` |
| `tracing/smpi/format` | Select trace output format: `Paje` or `TI` (Time-Independent) | `Paje` |
| `tracing/platform` | Register the platform in the trace as a hierarchy | `false` |
| `tracing/platform/topology` | Register the platform topology in the trace as a graph | `true` |
| `tracing/actor` | Trace the behavior of all categorized actors, grouping them by host | `false` |
| `tracing/vm` | Trace the behavior of all virtual machines | `false` |
| `tracing/categorized` | Trace categorized resource utilization of hosts and links | `false` |
| `tracing/uncategorized` | Trace uncategorized resource utilization of hosts and links | `false` |

Sources: [src/instr/instr_config.cpp:32-84]()

## Container Hierarchy in Traces

The tracing system organizes simulation components in a hierarchical structure:

```mermaid
graph TD
    Root["Root Container"]
    NetZone["NetZone Container"]
    Host["Host Container"]
    Link["Link Container"]
    Router["Router Container"]
    Actor["Actor Container"]
    VM["VM Container"]
    
    Root --> NetZone
    NetZone --> Host
    NetZone --> Link
    NetZone --> Router
    Host --> Actor
    Host --> VM
```

Sources: [src/instr/instr_paje_containers.hpp](), [src/instr/instr_paje_containers.cpp](), [src/instr/instr_platform.cpp]()

## Tracing Workflow

The following sequence diagram illustrates the typical workflow of the tracing system:

```mermaid
sequenceDiagram
    participant User
    participant SimGrid
    participant TracingSystem
    participant TraceFile
    
    User->>SimGrid: Configure Tracing Options
    SimGrid->>TracingSystem: Initialize Tracing
    
    SimGrid->>TracingSystem: Create Root Container
    TracingSystem->>TraceFile: Write Container Definition
    
    SimGrid->>TracingSystem: Create Platform Containers
    TracingSystem->>TraceFile: Write Container Definitions
    
    loop Simulation Execution
        SimGrid->>TracingSystem: Generate Events
        TracingSystem->>TracingSystem: Buffer Events
        
        alt Periodic Flush
            TracingSystem->>TraceFile: Flush Buffer
        end
    end
    
    SimGrid->>TracingSystem: Finalize Tracing
    TracingSystem->>TraceFile: Flush Remaining Buffer
    TracingSystem->>TraceFile: Close File
```

Sources: [src/instr/instr_config.cpp:354-429](), [src/instr/instr_paje_trace.cpp]()

## SMPI Tracing

SimGrid provides special support for tracing MPI applications using SMPI.

### SMPI-Specific Configuration

| Option | Description | Default |
|--------|-------------|---------|
| `tracing/smpi` | Tracing of the SMPI interface | `false` |
| `tracing/smpi/group` | Group MPI processes by host | `false` |
| `tracing/smpi/computing` | Generate Computing states for out-of-SMPI parts of the application | `false` |
| `tracing/smpi/sleeping` | Generate Sleeping states for application sleeps | `false` |
| `tracing/smpi/internals` | Generate events for point-to-point messages sent by SMPI collective operations | `false` |
| `tracing/smpi/display-sizes` | Add message size information to links and states | `false` |
| `tracing/smpi/format/ti-one-file` | Output to one file instead of separate files per process (TI format only) | `false` |

Sources: [src/instr/instr_config.cpp:48-60](), [src/smpi/internals/instr_smpi.cpp]()

### SMPI Events and Colors

SMPI operations are represented in the trace with distinctive colors for easy visualization:

```mermaid
graph TD
    subgraph "Point-to-Point Operations"
        Send["Send - Blue"]
        Recv["Recv - Red"]
        ISend["ISend - Light Blue"]
        IRecv["IRecv - Light Red"]
        Wait["Wait - Yellow"]
    end
    
    subgraph "Collective Operations"
        Barrier["Barrier - Blue"]
        Bcast["Broadcast - Green"]
        Reduce["Reduce - Green"]
        Allreduce["Allreduce - Purple"]
        Alltoall["Alltoall - Purple"]
    end
    
    subgraph "States"
        Computing["Computing - Cyan"]
        Sleeping["Sleeping - Light Cyan"]
    end
```

Sources: [src/smpi/internals/instr_smpi.cpp:22-77]()

## User Variables and States

The instrumentation system allows users to define custom variables and states for various entities in the simulation.

### Host Variables

```cpp
// Declare a host variable
simgrid::instr::declare_host_variable("load", "0.8 0.2 0.2");
// Set the variable value for a specific host
simgrid::instr::set_host_variable("host1", "load", 0.75, simgrid_get_clock());
// Add value to a host variable
simgrid::instr::add_host_variable("host1", "load", 0.1, simgrid_get_clock());
// Subtract value from a host variable
simgrid::instr::sub_host_variable("host1", "load", 0.1, simgrid_get_clock());
```

### Link Variables

```cpp
// Declare a link variable
simgrid::instr::declare_link_variable("traffic", "0.8 0.2 0.2");
// Set the variable value for a specific link
simgrid::instr::set_link_variable("link1", "traffic", 1000, simgrid_get_clock());
// Set link variable by source and destination
simgrid::instr::set_link_variable("host1", "host2", "traffic", 1000, simgrid_get_clock());
```

### VM Variables

```cpp
// Declare a VM variable
simgrid::instr::declare_vm_variable("memory", "0.8 0.2 0.2");
// Set the variable value for a specific VM
simgrid::instr::set_vm_variable("vm1", "memory", 512, simgrid_get_clock());
```

### Host States

```cpp
// Declare a host state
TRACE_host_state_declare("STATE");
// Declare values for the state
TRACE_host_state_declare_value("STATE", "computing", "0 1 0");
TRACE_host_state_declare_value("STATE", "idle", "1 0 0");
// Set a host state
TRACE_host_set_state("host1", "STATE", "computing");
// Push/pop states (for nested states)
TRACE_host_push_state("host1", "STATE", "computing");
TRACE_host_pop_state("host1", "STATE");
```

Sources: [src/instr/instr_interface.cpp:79-414]()

## Categories and Marks

Categories allow for classifying resource utilization, while marks are used to annotate specific events in the trace.

### Categories

```cpp
// Declare a category for resource utilization
simgrid::instr::declare_tracing_category("compute", "0 1 0");
// Set category for a task or activity
sg_exec_set_category(exec, "compute");
sg_comm_set_category(comm, "network");
```

### Marks

```cpp
// Declare a mark type
simgrid::instr::declare_mark("algorithm_phase");
// Declare values for the mark
simgrid::instr::declare_mark_value("algorithm_phase", "initialization", "0 0 1");
simgrid::instr::declare_mark_value("algorithm_phase", "computation", "0 1 0");
// Create a mark
simgrid::instr::mark("algorithm_phase", "initialization");
```

Sources: [src/instr/instr_interface.cpp:208-276]()

## Visualization

The generated trace files can be visualized using various tools:

1. **Paje Format**: Use tools like Vite, FrameSoc, or the original Paje Visualization Tool
2. **Time-Independent Format**: Can be converted to other formats or replayed using `smpi_replay`

For TI format conversion, SimGrid provides a tool:

```
simgrid_convert_TI_traces <ti_trace_file>
```

Sources: [tools/cmake/Distrib.cmake:36-42]()

## Advanced Topics

### Event Buffering

Events are buffered before being written to the trace file to improve performance:

```mermaid
graph TD
    CreateEvent["Create Event"] --> InsertBuffer["Insert into Buffer"]
    InsertBuffer --> CheckTimestamp["Timestamp <= last_timestamp_to_dump?"]
    CheckTimestamp -- "Yes" --> WriteBuffer["Write Buffer to File"]
    CheckTimestamp -- "No" --> KeepInBuffer["Keep in Buffer"]
    SimulationEnd["Simulation End"] --> FlushBuffer["Flush Remaining Buffer"]
```

Sources: [src/instr/instr_paje_trace.cpp:15-43]()

### Resource Utilization Tracing

The system can trace resource utilization with two approaches:

1. **Categorized**: Resource utilization is broken down by user-defined categories
2. **Uncategorized**: Overall resource utilization is traced without categorization

```cpp
// Enable categorized tracing
--cfg=tracing:yes --cfg=tracing/categorized:yes

// Enable uncategorized tracing
--cfg=tracing:yes --cfg=tracing/uncategorized:yes
```

Sources: [src/instr/instr_resource_utilization.cpp](), [src/instr/instr_platform.cpp:358-386]()

## Conclusion

The SimGrid instrumentation and tracing system provides comprehensive capabilities for monitoring, analyzing, and visualizing simulations. By properly configuring the system and using its APIs, users can gain valuable insights into their simulations and identify performance issues or bottlenecks.

For logging-specific functionality, see the [Logging System](#8.1) page.

Sources: [src/instr/instr_private.hpp](), [src/instr/instr_config.cpp](), [src/instr/instr_interface.cpp]()

---

# Page: Logging System

# Logging System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/xbt/config.h](include/xbt/config.h)
- [include/xbt/config.hpp](include/xbt/config.hpp)
- [include/xbt/functional.hpp](include/xbt/functional.hpp)
- [include/xbt/log.h](include/xbt/log.h)
- [include/xbt/misc.h](include/xbt/misc.h)
- [include/xbt/string.hpp](include/xbt/string.hpp)
- [include/xbt/sysdep.h](include/xbt/sysdep.h)
- [src/simgrid/sg_config.cpp](src/simgrid/sg_config.cpp)
- [src/xbt/config.cpp](src/xbt/config.cpp)
- [src/xbt/config_test.cpp](src/xbt/config_test.cpp)
- [src/xbt/log.cpp](src/xbt/log.cpp)
- [src/xbt/log_private.hpp](src/xbt/log_private.hpp)
- [src/xbt/snprintf.c](src/xbt/snprintf.c)
- [src/xbt/string.cpp](src/xbt/string.cpp)
- [src/xbt/xbt_log_appender_file.cpp](src/xbt/xbt_log_appender_file.cpp)
- [src/xbt/xbt_log_layout_format.cpp](src/xbt/xbt_log_layout_format.cpp)
- [src/xbt/xbt_log_layout_simple.cpp](src/xbt/xbt_log_layout_simple.cpp)
- [tools/cmake/Distrib.cmake](tools/cmake/Distrib.cmake)
- [tools/cmake/Java.cmake](tools/cmake/Java.cmake)
- [tools/cmake/MakeLib.cmake](tools/cmake/MakeLib.cmake)

</details>



The SimGrid Logging System provides a flexible and configurable logging facility for the entire SimGrid framework. It uses a hierarchical category system, multiple log levels, customizable output formatting, and various output destinations. This page documents the architecture and usage of the logging system in SimGrid, which is primarily implemented in the XBT (eXtended BuildTools) module.

## Architecture

The logging system consists of several key components that work together to provide flexible logging capabilities.

### Component Overview

```mermaid
classDiagram
    class LogCategory {
        name
        description
        threshold
        parent
        children
        appender
        layout
        additivity
    }
    
    class LogEvent {
        category
        priority
        fileName
        functionName
        lineNum
        message
        buffer
    }
    
    class LogAppender {
        <<interface>>
        do_append()
        free_()
    }
    
    class LogLayout {
        <<interface>>
        do_layout()
        free_()
    }
    
    class FileAppender {
        file
    }
    
    class StreamAppender {
        stream
    }
    
    class SimpleLayout {
    }
    
    class FormatLayout {
        format_string
    }
    
    LogCategory "1" -- "0..1" LogAppender: has
    LogCategory "1" -- "0..1" LogLayout: has
    LogCategory "1" -- "*" LogCategory: parent/child
    LogEvent -- LogCategory: belongs to
    LogAppender <|-- FileAppender
    LogAppender <|-- StreamAppender
    LogLayout <|-- SimpleLayout
    LogLayout <|-- FormatLayout
```

Sources: [include/xbt/log.h:232-244](), [src/xbt/log_private.hpp:12-22]()

### Log Categories Hierarchy

SimGrid organizes logs in a hierarchical structure of categories. Each category has a name, a parent (except for the root), and can have children. This allows for fine-grained control over which parts of the system generate logs.

```mermaid
graph TD
    Root["root"] --> XBT["xbt"]
    Root --> SMPI["smpi"]
    Root --> S4U["s4u"]
    Root --> Kernel["kernel"]
    XBT --> XBT_cfg["xbt_cfg"]
    XBT --> XBT_log["log"]
    Kernel --> Network["network"]
    Kernel --> Resource["resource"]
    Resource --> CPU["cpu"]
    Resource --> Link["link"]
```

Categories in this hierarchy can inherit properties from their parent, like the threshold level, but can also override them.

Sources: [include/xbt/log.h:232-244](), [src/xbt/log.cpp:51-55]()

### Log Event Flow

When a log message is generated, it flows through several components of the system before being displayed or stored.

```mermaid
sequenceDiagram
    participant Code as User Code
    participant Macro as Logging Macro (XBT_INFO)
    participant Event as Log Event
    participant Cat as Log Category
    participant Layout as Layout
    participant Appender as Appender
    participant Output as Output Destination
    
    Code->>Macro: Call with message
    Macro->>Macro: Check priority threshold
    Macro->>Event: Create event object
    Macro->>Cat: Pass event to category
    Cat->>Layout: Format event
    Layout->>Appender: Provide formatted string
    Appender->>Output: Write to destination
    
    Note over Cat,Appender: If additivity is true, also send to parent category
```

Sources: [include/xbt/log.h:362-377](), [src/xbt/log.cpp:134-179]()

## Log Priorities

The logging system defines several priority levels, allowing for fine-grained control over which messages are displayed.

| Priority  | Value | Description                                         |
|-----------|-------|-----------------------------------------------------|
| TRACE     | 1     | Enter and return of some functions                  |
| DEBUG     | 2     | Crufty output for debugging                         |
| VERBOSE   | 3     | Verbose output for the user wanting more details    |
| INFO      | 4     | Output about regular functioning (default)          |
| WARNING   | 5     | Minor issue encountered                             |
| ERROR     | 6     | Issue encountered                                   |
| CRITICAL  | 7     | Major issue encountered                             |
| INFINITE  | 8     | Special value to disable logging completely         |

Only messages with a priority greater than or equal to the configured threshold of a category will be logged. This mechanism allows developers to control the verbosity of logs.

Sources: [include/xbt/log.h:25-42](), [src/xbt/log.cpp:38-39]()

## Appenders and Layouts

Appenders determine where log messages are sent, while layouts determine how they are formatted.

### Appenders

```mermaid
graph LR
    Appender["Appender Interface"] --> Stream["Stream Appender"]
    Appender --> File["File Appender"]
    Appender --> RollFile["Rolling File Appender"]
    Appender --> SplitFile["Split File Appender"]
    
    Stream --> Stdout["Standard Output"]
    Stream --> Stderr["Standard Error"]
    File --> Disk["Disk File"]
    RollFile --> RollingDisk["Rolling Disk File"]
    SplitFile --> MultipleFiles["Multiple Files"]
```

Sources: [src/xbt/xbt_log_appender_file.cpp:26-131]()

SimGrid provides these appender types:
- Stream appender: Writes logs to stdout or stderr
- File appender: Writes logs to a file
- Rolling file appender: Writes logs to a file with a size limit, overwriting from the beginning when full
- Split file appender: Creates new files when a size limit is reached

### Layouts

```mermaid
graph LR
    Layout["Layout Interface"] --> Simple["Simple Layout"]
    Layout --> Format["Format Layout"]
    
    Format --> FormatSpecifiers["Format Specifiers"]
    FormatSpecifiers --> What["What (%m, %c, %p)"]
    FormatSpecifiers --> Where["Where (%F, %L, %M, %l)"]
    FormatSpecifiers --> Runtime["Runtime (%h, %a, %i, %I)"]
    FormatSpecifiers --> When["When (%d, %r)"]
    FormatSpecifiers --> Other["Other (%%, %n, %e)"]
```

Sources: [src/xbt/xbt_log_layout_format.cpp:18-26](), [src/xbt/xbt_log_layout_simple.cpp:27-71]()

- Simple layout: A basic layout with fixed format
- Format layout: A customizable layout using format specifiers

#### Format Specifiers

| Category | Specifier | Description |
|----------|-----------|-------------|
| What     | %m        | User-provided message |
|          | %c        | Category name |
|          | %p        | Priority name |
| Where    | %F        | File name |
|          | %L        | Line number |
|          | %M        | Function name |
|          | %l        | Location (file:line) |
| Runtime  | %h        | Hostname |
|          | %a        | Actor name |
|          | %i        | Process PID |
|          | %I        | System PID |
| When     | %d        | Date (epoch time) |
|          | %r        | Application age |
| Other    | %%        | Literal % |
|          | %n        | New line |
|          | %e        | Space |

Sources: [src/xbt/xbt_log_layout_format.cpp:18-26](), [src/xbt/xbt_log_layout_format.cpp:75-185]()

## Using the Logging System

SimGrid provides several macros for logging at different priorities. The most common are:

- `XBT_TRACE()`: Trace-level logging
- `XBT_DEBUG()`: Debug-level logging 
- `XBT_VERB()`: Verbose-level logging
- `XBT_INFO()`: Info-level logging
- `XBT_WARN()`: Warning-level logging
- `XBT_ERROR()`: Error-level logging
- `XBT_CRITICAL()`: Critical-level logging

These macros all use the default category. If you need to specify a category, use the corresponding `C` versions:

- `XBT_CTRACE(category, ...)`: Trace-level with specified category
- `XBT_CDEBUG(category, ...)`: Debug-level with specified category 
- And so on...

Sources: [include/xbt/log.h:386-478]()

### Creating Categories

To create a new log category, use one of these macros:

```c
// Create a new category that is a child of the root category
XBT_LOG_NEW_CATEGORY(name, description);

// Create a new category that is a child of another category
XBT_LOG_NEW_SUBCATEGORY(name, parent, description);

// Create a new default category (for use with XBT_DEBUG etc.)
XBT_LOG_NEW_DEFAULT_CATEGORY(name, description);

// Create a new default subcategory
XBT_LOG_NEW_DEFAULT_SUBCATEGORY(name, parent, description);
```

Example usage:
```c
// Define a category for network-related logs
XBT_LOG_NEW_SUBCATEGORY(network, kernel, "Network-related logs");

// Define a default category for this file
XBT_LOG_NEW_DEFAULT_CATEGORY(my_module, "Logs for my module");

// Now you can use the simple macros in this file
XBT_INFO("This is an info message");
XBT_DEBUG("This is a debug message");

// Or use the category-specific macros
XBT_CDEBUG(network, "This is a debug message in the network category");
```

Sources: [include/xbt/log.h:112-175]()

## Configuring the Logging System

The logging system can be configured through:

1. Command-line arguments
2. Programmatic API calls

### Command-Line Configuration

The logging system can be configured with the `--log=` command-line option, using the following syntax:

```
--log=CATEGORY_NAME.PROPERTY:VALUE
```

Where PROPERTY can be:
- `thres` or `threshold`: Set the priority threshold
- `fmt` or `format`: Set the format string
- `app` or `appender`: Set the appender
- `add` or `additivity`: Set whether logs should also be sent to parent

Examples:
```
--log=root.threshold:debug
--log=kernel.threshold:verbose
--log=my_module.fmt:%m
--log=root.app:file:output.log
--log=network.additivity:off
```

Multiple configurations can be chained:
```
--log=root.threshold:debug root.fmt:%m network.threshold:verbose
```

Sources: [src/simgrid/sg_config.cpp:62-84](), [src/xbt/log.cpp:430-461]()

### Programmatic Configuration

The logging system can also be configured programmatically:

```c
// Set a log category's threshold
xbt_log_threshold_set(category, xbt_log_priority_debug);

// Set a log category's appender
xbt_log_appender_set(category, xbt_log_appender_file_new("output.log"));

// Set a log category's layout
xbt_log_layout_set(category, xbt_log_layout_format_new("%m%n"));

// Set a log category's additivity
xbt_log_additivity_set(category, 0);

// Use the string-based control API
xbt_log_control_set("root.threshold:debug my_module.threshold:verbose");
```

Sources: [include/xbt/log.h:264-291](), [src/xbt/log.cpp:430-494]()

## Integration with Configuration System

The logging system integrates with the SimGrid configuration system, allowing for unified configuration:

```mermaid
graph TD
    CLI["Command Line Arguments"] --> ConfigSystem["Configuration System"]
    ConfigAPI["Config API"] --> ConfigSystem
    ConfigSystem --> LoggingSystem["Logging System"]
    LoggingSystem --> Categories["Log Categories"]
    LoggingSystem --> Appenders["Appenders"]
    LoggingSystem --> Layouts["Layouts"]
```

When initializing SimGrid, command-line arguments related to logging (`--log=*`) are processed by `xbt_log_init()` which is called as part of the general configuration initialization.

Sources: [src/simgrid/sg_config.cpp:52-115](), [src/xbt/log.cpp:61-99]()

## Helper Commands

SimGrid provides several helper commands for the logging system:

- `--help-logs`: Display help on the logging system
- `--help-log-categories`: Display all available log categories

These helpers provide detailed information about the logging system's capabilities and available categories.

Sources: [src/simgrid/sg_config.cpp:70-87](), [src/xbt/log.cpp:496-571]()

## Conclusion

The SimGrid Logging System provides a powerful and flexible way to control logging output. Its hierarchical category system allows for fine-grained control over which parts of the system generate logs, while its multiple appenders and layouts provide flexibility in how and where logs are displayed or stored.

This logging system is an essential tool for developers working with SimGrid, helping with debugging, understanding system behavior, and monitoring application performance.

---

# Page: Performance Visualization

# Performance Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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
- [docs/source/Tutorial_Algorithms.rst](docs/source/Tutorial_Algorithms.rst)
- [docs/source/Tutorial_MPI_Applications.rst](docs/source/Tutorial_MPI_Applications.rst)
- [docs/source/Tutorial_Model-checking.rst](docs/source/Tutorial_Model-checking.rst)
- [docs/source/XML_reference.rst](docs/source/XML_reference.rst)
- [docs/source/app_smpi.rst](docs/source/app_smpi.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [examples/cpp/comm-host2host/s4u-comm-host2host.cpp](examples/cpp/comm-host2host/s4u-comm-host2host.cpp)
- [examples/cpp/comm-host2host/s4u-comm-host2host.tesh](examples/cpp/comm-host2host/s4u-comm-host2host.tesh)
- [include/simgrid/s4u/VirtualMachine.hpp](include/simgrid/s4u/VirtualMachine.hpp)
- [src/instr/instr_config.cpp](src/instr/instr_config.cpp)
- [src/instr/instr_interface.cpp](src/instr/instr_interface.cpp)
- [src/instr/instr_paje_containers.cpp](src/instr/instr_paje_containers.cpp)
- [src/instr/instr_paje_containers.hpp](src/instr/instr_paje_containers.hpp)
- [src/instr/instr_paje_events.cpp](src/instr/instr_paje_events.cpp)
- [src/instr/instr_paje_events.hpp](src/instr/instr_paje_events.hpp)
- [src/instr/instr_paje_header.cpp](src/instr/instr_paje_header.cpp)
- [src/instr/instr_paje_trace.cpp](src/instr/instr_paje_trace.cpp)
- [src/instr/instr_paje_types.cpp](src/instr/instr_paje_types.cpp)
- [src/instr/instr_paje_types.hpp](src/instr/instr_paje_types.hpp)
- [src/instr/instr_platform.cpp](src/instr/instr_platform.cpp)
- [src/instr/instr_private.hpp](src/instr/instr_private.hpp)
- [src/instr/instr_resource_utilization.cpp](src/instr/instr_resource_utilization.cpp)
- [src/instr/instr_smpi.hpp](src/instr/instr_smpi.hpp)
- [src/plugins/vm/VmLiveMigration.cpp](src/plugins/vm/VmLiveMigration.cpp)
- [src/smpi/colls/smpi_automatic_selector.cpp](src/smpi/colls/smpi_automatic_selector.cpp)
- [src/smpi/internals/instr_smpi.cpp](src/smpi/internals/instr_smpi.cpp)

</details>



This page explains SimGrid's tracing and visualization capabilities, which allow you to collect detailed performance data during simulations and visualize it for analysis. The tracing system collects information about resource utilization, communication patterns, application states, and platform topology that can help identify bottlenecks, understand communication behaviors, and validate simulation models.

For information about logging and general output options, see [Logging System](#8.1). For information about configuring SimGrid in general, see [Configuring SimGrid](#9.1).

## Tracing Architecture

SimGrid's tracing system is primarily based on the Paje trace format, which organizes data into a hierarchical structure of containers, types, and events.

```mermaid
graph TD
    subgraph "Simulation"
        S4U["S4U API"]
        SMPI["SMPI Interface"]
        Engine["Simulation Engine"]
        Instr["Instrumentation Module"]
    end
    
    subgraph "Tracing"
        Config["Tracing Configuration"]
        Containers["Container Hierarchy"]
        Types["Type System"]
        Events["Event System"]
        Buffer["Event Buffer"]
        TraceFile["Trace File (Paje/TI)"]
    end
    
    subgraph "Visualization"
        PajeTools["Paje Visualization Tools"]
        GraphViz["Platform Topology Visualization"]
        CustomViz["Custom Visualizations"]
    end
    
    S4U --> Engine
    SMPI --> Engine
    Engine --> Instr
    
    Config --> Instr
    Instr --> Containers
    Instr --> Types
    Containers --> Events
    Types --> Events
    Events --> Buffer
    Buffer --> TraceFile
    
    TraceFile --> PajeTools
    TraceFile --> CustomViz
    Containers --> GraphViz
```

Sources: [src/instr/instr_private.hpp](), [src/instr/instr_paje_trace.cpp](), [src/instr/instr_config.cpp]()

### Container Hierarchy

Containers in SimGrid's tracing system represent the entities in the simulation:

```mermaid
graph TD
    Root["Root Container"] --> NetZone["Network Zone Container"]
    NetZone --> Host["Host Container"]
    NetZone --> Router["Router Container"]
    Host --> Actor["Actor Container"]
    Host --> VM["VM Container"]
    Actor --> MPI["MPI Container"]

    classDef container fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class Root,NetZone,Host,Router,Actor,VM,MPI container;
```

Each container has specific properties and events that can be traced:
- **Root Container**: Top-level container representing the entire simulation
- **Network Zone Container**: Representing network topology (clusters, zones, etc.)
- **Host Container**: Representing computing hosts with CPU, memory, etc.
- **Router Container**: Representing network routing nodes
- **Actor Container**: Representing simulation actors (processes)
- **VM Container**: Representing virtual machines
- **MPI Container**: Representing MPI ranks (when using SMPI)

Sources: [src/instr/instr_paje_containers.hpp](), [src/instr/instr_paje_containers.cpp](), [src/instr/instr_platform.cpp:18-579]()

### Type System

The type system defines what kind of data can be traced for each container:

```mermaid
graph TD
    Type["Type"] --> ContainerType["ContainerType"]
    Type --> ValueType["ValueType"]
    ValueType --> StateType["StateType"]
    ValueType --> EventType["EventType"]
    Type --> LinkType["LinkType"]
    Type --> VariableType["VariableType"]

    classDef type fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class Type,ContainerType,ValueType,StateType,EventType,LinkType,VariableType type;
```

- **Container Types**: Define container hierarchies
- **State Types**: Track discrete states (e.g., running, waiting)
- **Event Types**: Record discrete events
- **Link Types**: Trace communications between containers
- **Variable Types**: Track continuous numerical values (e.g., resource utilization)

Sources: [src/instr/instr_paje_types.hpp](), [src/instr/instr_paje_types.cpp]()

### Event System

Events represent the actual data collected during simulation:

```mermaid
graph TD
    PajeEvent["PajeEvent"] --> StateEvent["StateEvent"]
    PajeEvent --> VariableEvent["VariableEvent"]
    PajeEvent --> LinkEvent["LinkEvent"]
    PajeEvent --> NewEvent["NewEvent"]

    classDef event fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class PajeEvent,StateEvent,VariableEvent,LinkEvent,NewEvent event;
```

- **State Events**: Changes in container states
- **Variable Events**: Updates to continuous values
- **Link Events**: Communications between containers
- **New Events**: Discrete events (e.g., marks)

Events are inserted into a buffer and then written to the trace file.

Sources: [src/instr/instr_paje_events.hpp](), [src/instr/instr_paje_events.cpp](), [src/instr/instr_paje_trace.cpp]()

## Enabling Tracing

Tracing is disabled by default and must be explicitly enabled through configuration options.

### Basic Tracing Configuration

To enable basic tracing, use these configuration options:

```console
--cfg=tracing:yes               # Enable tracing
--cfg=tracing/filename:myfile   # Set output file name (default is simgrid.trace)
```

### Resource Utilization Tracing

To trace resource utilization:

```console
--cfg=tracing/uncategorized:yes  # Trace overall resource utilization
--cfg=tracing/categorized:yes    # Trace resource utilization per category
```

### Platform and Actor Tracing

To trace platform topology and actor behavior:

```console
--cfg=tracing/platform:yes      # Register platform in the trace
--cfg=tracing/platform/topology:yes  # Register platform topology as a graph
--cfg=tracing/actor:yes         # Trace actor behavior
--cfg=tracing/vm:yes            # Trace VM behavior
```

### SMPI Tracing

For SMPI applications:

```console
--cfg=tracing/smpi:yes          # Enable SMPI tracing
--cfg=tracing/smpi/group:yes    # Group MPI processes by host
--cfg=tracing/smpi/computing:yes  # Trace computing phases
--cfg=tracing/smpi/display-sizes:yes  # Show message sizes in trace
```

Sources: [docs/source/Configuring_SimGrid.rst:181-181](), [src/instr/instr_config.cpp]()

## Tracing API

In addition to configuration options, you can use the API to control tracing programmatically.

### User Categories

You can declare categories to track resource utilization by specific activities:

```cpp
// Declare a category with optional color
simgrid::instr::declare_tracing_category("MyCategory", "0.7 0.7 0.7");

// Use the category in activities
s4u::this_actor::exec_init(1e9)->set_tracing_category("MyCategory")->wait();
```

### User Variables

Track custom numerical values for hosts, links, and VMs:

```cpp
// Host variables
simgrid::instr::declare_host_variable("load", "0.8 0.2 0.2");
simgrid::instr::set_host_variable("host1", "load", 0.5, simgrid_get_clock());
simgrid::instr::add_host_variable("host1", "load", 0.2, simgrid_get_clock());

// Link variables
simgrid::instr::declare_link_variable("traffic", "0.2 0.8 0.2");
simgrid::instr::set_link_variable("link1", "traffic", 100, simgrid_get_clock());
```

### Marks

Add discrete annotations to the trace:

```cpp
// Declare a mark type
simgrid::instr::declare_mark("iteration");

// Declare a value for the mark type with color
simgrid::instr::declare_mark_value("iteration", "start", "0.3 0.3 0.9");

// Create a mark
simgrid::instr::mark("iteration", "start");
```

### Host States

Track the state of hosts:

```cpp
// Declare a host state
TRACE_host_state_declare("power_mode");

// Declare values for the state
TRACE_host_state_declare_value("power_mode", "high", "1 0 0");
TRACE_host_state_declare_value("power_mode", "low", "0 1 0");

// Set a host state
TRACE_host_set_state("host1", "power_mode", "high");

// Push and pop states (stack-based)
TRACE_host_push_state("host1", "power_mode", "high");
TRACE_host_pop_state("host1", "power_mode");
```

Sources: [src/instr/instr_interface.cpp](), [src/instr/instr_private.hpp]()

## Output Formats

SimGrid supports multiple trace output formats:

### Paje Format

The default format is Paje, which is a hierarchical trace format designed for visualization of parallel and distributed systems. The trace file contains events for container creation/destruction, state changes, variable updates, and communications.

Example Paje trace snippet:
```
1 0.000000 1 1 0 "0"
7 0.000000 1 1 2 1 "host1"
19 0.100000 3 7 4 "computing"
19 0.200000 5 7 4 "idle"
```

### Time-Independent Format

For SMPI applications, SimGrid can generate traces in Time-Independent (TI) format, which is useful for replay:

```console
--cfg=tracing/smpi/format:TI    # Use Time-Independent format for SMPI
```

Example TI trace snippet:
```
0 compute 1e9
0 send 1 1024 0 MPI_BYTE
1 recv 0 1024 0 MPI_BYTE
```

### Platform Topology Export

SimGrid can export the platform topology in GraphViz DOT and CSV formats:

```cpp
// Export to GraphViz format
simgrid::instr::platform_graph_export_graphviz("platform.dot");

// Export to CSV format
simgrid::instr::platform_graph_export_csv("platform.csv");
```

Sources: [src/instr/instr_platform.cpp:214-271]()

## Visualizing Trace Data

The trace files generated by SimGrid need to be processed by external visualization tools.

### Paje Visualization Tools

Several tools can visualize Paje traces:

- **Vite**: A lightweight trace explorer (http://vite.gforge.inria.fr/)
- **FrameSoc/Ocelotl**: A trace management and visualization infrastructure
- **PajeNG**: Paje Next Generation, trace visualization tool

These tools allow you to:
- View the hierarchical structure of containers
- See state changes over time
- Analyze resource utilization
- Visualize communications

### Platform Topology Visualization

GraphViz DOT files exported by SimGrid can be visualized with:
- **dot**: Generate a layout of the graph
- **neato**: Spring model layout
- **fdp**: Force-directed layout
- **Gephi**: Interactive visualization platform

Example command:
```console
dot -Tpng platform.dot -o platform.png
```

## SMPI Tracing

SMPI (SimGrid's MPI implementation) has specialized tracing capabilities.

### MPI Call Visualization

SMPI tracing captures:
- MPI call states (send, receive, wait, etc.)
- Point-to-point communications
- Collective operations
- Computing and sleeping phases

Each MPI function is visualized with a specific color:

| MPI Function | Default Color |
|--------------|---------------|
| MPI_Send     | blue |
| MPI_Recv     | red |
| MPI_Wait     | yellow |
| MPI_Bcast    | green/yellow |
| MPI_Reduce   | green |
| Computing    | cyan |

### Message Size Visualization

When enabled with `--cfg=tracing/smpi/display-sizes:yes`, message sizes are shown in the trace, allowing you to identify large transfers.

Sources: [src/smpi/internals/instr_smpi.cpp](), [src/instr/instr_smpi.hpp]()

## VM Migration Tracing

SimGrid can trace Virtual Machine operations, including migrations between hosts.

```mermaid
sequenceDiagram
    participant VM as "Virtual Machine"
    participant SrcHost as "Source Host"
    participant DstHost as "Destination Host"
    participant Trace as "Trace File"
    
    VM->>Trace: start_migration
    Note over VM,Trace: VM state = SUSPENDED
    VM->>SrcHost: detach
    VM->>DstHost: attach
    VM->>Trace: end_migration
    Note over VM,Trace: VM state = RUNNING
```

When a VM migration occurs, the following events are recorded in the trace:
1. Migration start event
2. VM container is moved in the container hierarchy
3. Migration end event

These events allow visualizing the impact of VM migrations on performance.

Sources: [src/plugins/vm/VmLiveMigration.cpp:72-72](), [include/simgrid/s4u/VirtualMachine.hpp]()

## Examples and Use Cases

### Analyzing Communication Patterns in MPI

Enable SMPI tracing to analyze communication patterns:

```console
--cfg=tracing:yes --cfg=tracing/smpi:yes --cfg=tracing/smpi/display-sizes:yes
```

In the visualization, look for:
- Communication hotspots
- Load imbalances
- Inefficient collective operations
- Serialization points

### Identifying Resource Bottlenecks

Enable resource utilization tracing:

```console
--cfg=tracing:yes --cfg=tracing/uncategorized:yes --cfg=tracing/platform:yes
```

In the visualization, analyze:
- CPU utilization patterns
- Network link saturation
- Contention for shared resources

### Studying VM Migration Impact

Enable VM tracing to study migration effects:

```console
--cfg=tracing:yes --cfg=tracing/vm:yes --cfg=plugin:vm_live_migration
```

The visualization will show:
- When migrations occur
- VM state changes during migrations
- Performance impact of migrations

## Performance and Limitations

Enabling tracing has a performance impact on simulations:
- Increases memory usage
- Slows down simulation execution
- Generates large trace files for complex simulations

To mitigate these issues:
- Be selective about what you trace
- For large simulations, trace only specific time periods
- Disable detailed tracing for initial testing

Sources: [docs/source/Configuring_SimGrid.rst](), [src/instr/instr_config.cpp]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/xbt/config.h](include/xbt/config.h)
- [include/xbt/config.hpp](include/xbt/config.hpp)
- [include/xbt/functional.hpp](include/xbt/functional.hpp)
- [include/xbt/log.h](include/xbt/log.h)
- [include/xbt/misc.h](include/xbt/misc.h)
- [include/xbt/string.hpp](include/xbt/string.hpp)
- [include/xbt/sysdep.h](include/xbt/sysdep.h)
- [src/simgrid/sg_config.cpp](src/simgrid/sg_config.cpp)
- [src/xbt/config.cpp](src/xbt/config.cpp)
- [src/xbt/config_test.cpp](src/xbt/config_test.cpp)
- [src/xbt/log.cpp](src/xbt/log.cpp)
- [src/xbt/log_private.hpp](src/xbt/log_private.hpp)
- [src/xbt/snprintf.c](src/xbt/snprintf.c)
- [src/xbt/string.cpp](src/xbt/string.cpp)
- [src/xbt/xbt_log_appender_file.cpp](src/xbt/xbt_log_appender_file.cpp)
- [src/xbt/xbt_log_layout_format.cpp](src/xbt/xbt_log_layout_format.cpp)
- [src/xbt/xbt_log_layout_simple.cpp](src/xbt/xbt_log_layout_simple.cpp)
- [tools/cmake/Distrib.cmake](tools/cmake/Distrib.cmake)
- [tools/cmake/Java.cmake](tools/cmake/Java.cmake)
- [tools/cmake/MakeLib.cmake](tools/cmake/MakeLib.cmake)

</details>



This page covers advanced features and configurations in SimGrid that allow you to fine-tune simulations, optimize performance, and extend the framework's capabilities. These topics are primarily intended for users who need to customize SimGrid beyond its default settings or who need to address specific performance concerns.

For basic usage of SimGrid, please refer to [SimGrid Overview](#1). For details on the build system, see [Build System](#2).

## Configuration System

SimGrid provides a comprehensive configuration system that allows controlling almost every aspect of the simulation environment through both command-line options and programmatic APIs.

### Configuration Architecture

The configuration system is based on a type-safe key-value store that supports different data types (integers, doubles, booleans, and strings) with callbacks for value changes.

```mermaid
classDiagram
    class Config {
        -options: map
        -aliases: map
        +operator[](): ConfigurationElement&
        +alias(): void
        +register_option(): void
        +help(): void
    }
    
    class ConfigurationElement {
        <<abstract>>
        -key: string
        -desc: string
        -isdefault: bool
        +get_string_value(): string
        +set_string_value(): void
        +get_type_name(): const char*
    }
    
    class TypedConfigurationElement~T~ {
        -content: T
        -callback: function
        +get_value(): T
        +set_value(): void
        +update(): void
    }
    
    class Flag~T~ {
        -value_: T
        -name_: string
        +get(): T
        +operator T(): T
    }
    
    Config --o "*" ConfigurationElement : contains
    ConfigurationElement <|-- TypedConfigurationElement
    Flag --> TypedConfigurationElement : uses
```

Sources: [include/xbt/config.hpp](), [src/xbt/config.cpp]()

### Accessing Configuration Options

SimGrid configuration options can be set in multiple ways:

#### Command Line Interface

You can set options via command line using the `--cfg` parameter:

```
./your_program --cfg=option_name:option_value
```

For example:
```
./your_program --cfg=contexts/nthreads:4 --cfg=network/model:LV08
```

#### Programmatic API

You can also set and retrieve configuration values programmatically:

```cpp
// Setting values
simgrid::config::set_value<int>("contexts/nthreads", 4);
simgrid::config::set_value<std::string>("network/model", "LV08");

// Getting values
int threads = simgrid::config::get_value<int>("contexts/nthreads");
std::string model = simgrid::config::get_value<std::string>("network/model");
```

#### Declaring Custom Flags

You can create your own configuration flags:

```cpp
// Simple declaration
simgrid::config::declare_flag<int>("my-option", "Description of my option", 42);

// With a callback when the value changes
simgrid::config::declare_flag<int>("my-option", "Description", 42, 
    [](const int& value) { /* Do something with value */ });

// Using the Flag class for easy access throughout your code
static simgrid::config::Flag<int> my_flag("my-option", "Description", 42);
// Later access with: int value = my_flag;
```

Sources: [include/xbt/config.hpp](), [src/xbt/config.cpp]()

### Common Configuration Options

Here are some of the most frequently used configuration options:

| Category | Option | Type | Default | Description |
|----------|--------|------|---------|-------------|
| Models | cpu/model | string | "Cas01" | CPU performance model |
| | network/model | string | "LV08" | Network communication model |
| | host/model | string | "default" | Host implementation model |
| | disk/model | string | "S19" | Disk model implementation |
| Performance | precision/timing | double | varies | Numerical precision for timing |
| | precision/work-amount | double | varies | Precision for resource sharing |
| | maxmin/concurrency-limit | int | -1 | Max parallel variables in system |
| Network | network/loopback-lat | double | 0.0 | Loopback link latency |
| | network/loopback-bw | double | 10e9 | Loopback link bandwidth |
| Contexts | contexts/stack-size | int | 8×1024 KB | Stack size for contexts |
| | contexts/guard-size | int | 0/1 (platform dep.) | Guard size for stacks (pages) |
| | contexts/nthreads | int | 1 | Number of worker threads |
| | contexts/synchro | string | platform dep. | Thread synchronization mode |

Sources: [src/simgrid/sg_config.cpp]()

### Help Commands

SimGrid provides several command-line options to get help about configuration:

| Option | Description |
|--------|-------------|
| --help | Show basic help |
| --help-aliases | Show config option aliases |
| --help-logs | Show logging options |
| --help-models | Show available models |
| --help-tracing | Show tracing options |
| --cfg=option:help | Show possible values for a specific option |

Sources: [src/simgrid/sg_config.cpp]()

## Logging System

SimGrid has a sophisticated logging system inspired by log4j, allowing fine-grained control over debug and trace information.

### Logging Architecture

The logging system is organized hierarchically with categories, appenders, and layouts:

```mermaid
classDiagram
    class LogCategory {
        -parent: LogCategory*
        -firstChild: LogCategory*
        -nextSibling: LogCategory*
        -name: const char*
        -threshold: int
        -appender: LogAppender*
        -layout: LogLayout*
        -additivity: int
    }
    
    class LogEvent {
        -cat: LogCategory*
        -priority: int
        -fileName: const char*
        -functionName: const char*
        -lineNum: int
        -buffer: char*
    }
    
    class LogAppender {
        -do_append: function
        -free_: function
        -data: void*
    }
    
    class LogLayout {
        -do_layout: function
        -free_: function
        -data: void*
    }
    
    LogCategory "1" --> "0..1" LogAppender : uses
    LogCategory "1" --> "0..1" LogLayout : uses
    LogCategory "1" --> "0..1" LogCategory : parent
    LogCategory "1" --> "*" LogCategory : children
    LogEvent --> LogCategory : belongs to
    LogAppender --> LogEvent : receives
    LogLayout --> LogEvent : formats
```

Sources: [include/xbt/log.h](), [src/xbt/log_private.hpp]()

### Log Priorities

SimGrid defines the following log priorities (from lowest to highest):

1. `xbt_log_priority_trace`: Function entry/exit traces
2. `xbt_log_priority_debug`: Detailed debugging information
3. `xbt_log_priority_verbose`: Verbose information for users
4. `xbt_log_priority_info`: Normal operational messages (default)
5. `xbt_log_priority_warning`: Warning messages
6. `xbt_log_priority_error`: Error messages
7. `xbt_log_priority_critical`: Critical failures

Sources: [include/xbt/log.h]()

### Configuring Logging

You can configure logging via command-line options:

```
# Set threshold for a category
--log=category_name.threshold:priority

# Set a format for a category
--log=category_name.fmt:format_string

# Set an appender for a category
--log=category_name.app:appender_type

# Control if messages propagate to parent categories
--log=category_name.add:0/1
```

Examples:
```
# Show verbose messages for the 'host' category
--log=host.threshold:verbose

# Use a custom format for the 'network' category
--log=network.fmt:%d [%c/%p] %F:%L: %m%n

# Send 'disk' logs to a file
--log=disk.app:file:disk_log.txt

# Don't propagate 'actor' logs to parent
--log=actor.add:0
```

Sources: [src/xbt/log.cpp]()

### Format Strings

The log layout format supports the following placeholders:

| Placeholder | Description |
|-------------|-------------|
| %m | User message |
| %c | Category name |
| %p | Priority name (INFO, ERROR, etc.) |
| %h | Hostname |
| %a | Actor name |
| %t | Thread name/id |
| %i | Process ID |
| %F | Source file name |
| %L | Source line number |
| %M | Function name |
| %d | Timestamp (simulation time) |
| %r | Application age (time elapsed) |
| %n | Platform-dependent newline |
| %% | Literal % character |

Sources: [src/xbt/xbt_log_layout_format.cpp]()

### Appenders

SimGrid provides several built-in appenders:

| Appender | Description |
|----------|-------------|
| stdout | Send logs to standard output |
| stderr | Send logs to standard error (default) |
| file:NAME | Append to a file |
| rollfile:SIZE:NAME | Rolling file with maximum size |
| splitfile:SIZE:NAME | Multiple files with maximum size per file |

Sources: [src/xbt/xbt_log_appender_file.cpp]()

## Parallel Execution

SimGrid can utilize multiple threads to improve simulation performance for large-scale scenarios.

### Threading Model Architecture

```mermaid
graph TD
    subgraph "Configuration"
        CFG["Configuration System"]
        NTHREADS["contexts/nthreads: Thread count"]
        STACKSIZE["contexts/stack-size: Stack size"]
        SYNCHRO["contexts/synchro: Sync mode"]
    end
    
    subgraph "Synchronization Modes"
        FUTEX["futex: Fast user-space mutex"]
        POSIX["posix: POSIX synchronization"]
        BUSY["busy_wait: Busy waiting"]
    end
    
    subgraph "Context System"
        KERNEL["Simulation Kernel"]
        CONTEXT["Context Implementation"]
        PARMAP["Parallel Processing"]
        THREADS["Worker Threads"]
        ACTORS["User Actors"]
    end
    
    CFG --> NTHREADS
    CFG --> STACKSIZE
    CFG --> SYNCHRO
    
    SYNCHRO --> FUTEX
    SYNCHRO --> POSIX
    SYNCHRO --> BUSY
    
    NTHREADS --> CONTEXT
    STACKSIZE --> CONTEXT
    SYNCHRO --> PARMAP
    
    KERNEL --> CONTEXT
    CONTEXT --> PARMAP
    PARMAP --> THREADS
    THREADS --> ACTORS
```

Sources: [src/simgrid/sg_config.cpp]()

### Configuring Parallel Execution

SimGrid provides several settings to control parallel execution:

#### Thread Count

The number of worker threads SimGrid will use to execute user contexts:

```
--cfg=contexts/nthreads:4
```

#### Synchronization Mode

The synchronization mechanism used between worker threads:

```
--cfg=contexts/synchro:futex
```

Available modes:
- `futex`: Fast user-space mutex (Linux only)
- `posix`: Standard POSIX synchronization primitives
- `busy_wait`: Busy waiting (high CPU usage but lower latency)

#### Stack Settings

Configure memory usage for context stacks:

```
--cfg=contexts/stack-size:4096  # Stack size in KiB
--cfg=contexts/guard-size:0    # Guard pages (0 to disable)
```

Sources: [src/simgrid/sg_config.cpp]()

### Performance Considerations

When using parallel execution:

1. **Thread Count**: Start with the number of physical CPU cores. Too many threads can cause contention.

2. **Synchronization Mode**:
   - `futex` typically provides the best performance on Linux
   - `busy_wait` has lower latency but higher CPU usage
   - `posix` offers better portability but may have higher overhead

3. **Stack Size**: Lower values reduce memory usage but risk stack overflow.

4. **Use Cases**: Parallel execution benefits simulations with:
   - Many simultaneous actors
   - Computationally intensive workloads
   - Limited inter-actor dependencies

## Java Bindings and Deployment

SimGrid supports Java simulations through native bindings that allow writing simulations in Java.

```mermaid
graph TD
    subgraph "Java Application"
        JApp["Java Application"]
        SAPI["SimGrid Java API"]
        JNI["JNI Layer"]
    end
    
    subgraph "Native Libraries"
        SG["libsimgrid"]
        SGJ["libsimgrid-java"]
    end
    
    JApp --> SAPI
    SAPI --> JNI
    JNI --> SGJ
    SGJ --> SG
```

Sources: [tools/cmake/Java.cmake]()

### Building Java Support

To enable Java support, build SimGrid with:

```
cmake -Denable_java=ON [other options] ..
```

Additional Java-specific options:

| Option | Description |
|--------|-------------|
| enable_lib_in_jar | Include native libraries in the JAR file |
| merge_java_in_libsimgrid | Merge Java bindings into main SimGrid library |

Sources: [tools/cmake/Java.cmake]()

### Packaging Options

SimGrid provides several options for distributing Java simulations:

1. **Standalone JAR**: With `enable_lib_in_jar=ON`, the JAR file contains native libraries for supported platforms.

2. **Documentation**: When built with documentation enabled, the JAR includes JavaDoc.

3. **Native Libraries**: Separate native libraries can be used for platform-specific deployments.

Sources: [tools/cmake/Java.cmake]()

## Build System Customization

SimGrid uses CMake for its build system, providing numerous customization options.

### Installation Options

Control where SimGrid is installed:

```
cmake -DCMAKE_INSTALL_PREFIX=/opt/simgrid ..
```

### Library Build Options

Configure how libraries are built:

```
cmake -DCMAKE_BUILD_TYPE=Release \
      -Denable_debug=OFF \
      -Denable_documentation=ON \
      -Denable_smpi=ON \
      ..
```

Common build options:

| Option | Description |
|--------|-------------|
| CMAKE_BUILD_TYPE | Build type (Release, Debug, RelWithDebInfo) |
| enable_debug | Enable debugging features |
| enable_documentation | Build documentation |
| enable_smpi | Enable MPI simulation support |
| enable_java | Enable Java bindings |
| enable_model-checking | Enable model checking capabilities |

Sources: [tools/cmake/MakeLib.cmake](), [tools/cmake/Distrib.cmake]()

### Platform-Specific Considerations

SimGrid handles platform-specific features and libraries:

1. **macOS**: Uses `CMAKE_MACOSX_RPATH` for library path resolution.

2. **Linux**: Builds additional libraries like `sthread` for certain features.

3. **FreeBSD**: Includes platform-specific libraries like `procstat`.

Sources: [tools/cmake/MakeLib.cmake]()

## Extension Points

SimGrid provides various extension points for customizing the framework to your needs.

### Plugin System

SimGrid supports plugins to extend functionality:

```
--cfg=plugin:plugin_name
```

Common plugins include:
- Energy monitoring
- Host lifecycle monitoring
- File system inspection

### Custom Models

You can select or implement custom models for various components:

| Component | Configuration | Example Models |
|-----------|---------------|----------------|
| CPU | cpu/model | Cas01 |
| Network | network/model | LV08, CM02 |
| Host | host/model | default |
| Disk | disk/model | S19 |

Sources: [src/simgrid/sg_config.cpp]()

## Conclusion

This page has covered the advanced features of SimGrid that allow for detailed customization and optimization. By leveraging these capabilities, you can tailor SimGrid to meet specific simulation requirements and performance goals.

For more detailed information on specific components, refer to:
- [Configuration System](#9.1)
- [Parallel Execution](#9.2)
- [Programming Interfaces](#7)

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [COPYING](COPYING)
- [ChangeLog](ChangeLog)
- [NEWS](NEWS)
- [doc/doxygen/inside_release.doc](doc/doxygen/inside_release.doc)
- [docs/source/Release_Notes.rst](docs/source/Release_Notes.rst)
- [docs/source/conf.py](docs/source/conf.py)
- [include/xbt/config.h](include/xbt/config.h)
- [include/xbt/config.hpp](include/xbt/config.hpp)
- [include/xbt/functional.hpp](include/xbt/functional.hpp)
- [include/xbt/string.hpp](include/xbt/string.hpp)
- [setup.py](setup.py)
- [sonar-project.properties](sonar-project.properties)
- [src/simgrid/sg_config.cpp](src/simgrid/sg_config.cpp)
- [src/xbt/config.cpp](src/xbt/config.cpp)
- [src/xbt/config_test.cpp](src/xbt/config_test.cpp)
- [src/xbt/string.cpp](src/xbt/string.cpp)

</details>



The SimGrid Configuration System provides a flexible way to customize the behavior of the simulation at runtime. It allows users to define and access configuration options through code, command line parameters, and environment variables. This document explains how the configuration system is structured, how to define new options, and how to use the system effectively in SimGrid.

For information about specific model configurations, see the relevant model documentation sections. For build-time configuration, see [Build System](#2).

## Architecture Overview

The SimGrid configuration system is built on a registry of typed key-value pairs with descriptions and optional callback functions. Each configuration option has a name, a type, a description, and a default value.

```mermaid
classDiagram
    class Config {
        -options: map<string, ConfigurationElement*>
        -aliases: map<string, ConfigurationElement*>
        +operator[](name): ConfigurationElement&
        +alias(realname, aliasname): void
        +register_option<T>(name, description, value): TypedConfigurationElement<T>*
        +help(): void
    }
    
    class ConfigurationElement {
        <<abstract>>
        -key: string
        -desc: string
        -isdefault: bool
        +get_string_value(): string
        +set_string_value(value): void
        +get_type_name(): char*
    }
    
    class TypedConfigurationElement~T~ {
        -content: T
        -callback: function<void(T&)>
        +get_value(): T const&
        +set_value(value): void
        +update(): void
    }
    
    class Flag~T~ {
        -value_: T
        -name_: string
        +operator T() const
        +operator=(value): Flag&
    }
    
    Config "1" o--> "*" ConfigurationElement: contains
    ConfigurationElement <|-- "TypedConfigurationElement~int~"
    ConfigurationElement <|-- "TypedConfigurationElement~double~"
    ConfigurationElement <|-- "TypedConfigurationElement~bool~"
    ConfigurationElement <|-- "TypedConfigurationElement~string~"
    Flag "1" --> "1" TypedConfigurationElement: references
```

Sources: [src/xbt/config.cpp:117-266](), [include/xbt/config.hpp:217-316]()

## Registration and Access Workflow

```mermaid
sequenceDiagram
    participant User
    participant Flag
    participant Config
    participant ConfigElement
    
    User->>Flag: Create Flag<T>(name, desc, default)
    Flag->>Config: bind_flag(value, name, desc)
    Config->>Config: register_option<T>(name, desc, value)
    Config->>ConfigElement: create TypedConfigurationElement<T>
    
    User->>Config: set_parse("name:value")
    Config->>ConfigElement: set_string_value(value)
    ConfigElement->>ConfigElement: parse and convert
    ConfigElement->>ConfigElement: invoke callback if any
    
    User->>Flag: Read value
    Flag->>ConfigElement: get_value()
    ConfigElement-->>Flag: current value
    Flag-->>User: return value
```

Sources: [src/xbt/config.cpp:240-266](), [src/xbt/config.cpp:357-390](), [include/xbt/config.hpp:92-158]()

## Defining Configuration Options

SimGrid provides multiple ways to define configuration options:

### 1. Using the Flag Class (Recommended)

The `Flag` class provides a convenient way to define configuration options. It automatically binds a variable to the configuration system and provides a way to access the value directly.

Example:
```cpp
// Define a configuration option with name, description, and default value
static simgrid::config::Flag<int> my_option("my-option", "Description of my option", 42);

// Access the value
int value = my_option;

// Set the value
my_option = 100;
```

Sources: [include/xbt/config.hpp:217-316]()

### 2. Using the declare_flag Function

For more control, you can use the `declare_flag` function directly:

```cpp
// Define a configuration option
simgrid::config::declare_flag<int>("my-option", "Description of my option", 42, 
    [](const int& val) {
        // Optional callback that is called when the value changes
        // This can be used to update internal state or validate the value
    }
);

// Access the value
int value = simgrid::config::get_value<int>("my-option");

// Set the value
simgrid::config::set_value<int>("my-option", 100);
```

Sources: [include/xbt/config.hpp:92-110](), [src/xbt/config.cpp:414-430]()

### 3. Using the bind_flag Function

For binding existing variables to the configuration system:

```cpp
// Define a variable
int my_value = 42;

// Bind it to the configuration system
simgrid::config::bind_flag(my_value, "my-option", "Description of my option");
```

Sources: [include/xbt/config.hpp:118-127](), [include/xbt/config.hpp:141-157]()

## Configuration Data Types

The configuration system supports the following basic types:

| Type | C++ Type | Description |
| ---- | -------- | ----------- |
| int | int | Integer values |
| double | double | Floating-point values |
| bool | bool | Boolean values ("yes"/"no", "on"/"off", "true"/"false", "1"/"0") |
| string | std::string | String values |

Sources: [src/xbt/config.cpp:38-113]()

## Setting Configuration Values

### From Command Line

SimGrid automatically parses command line arguments and looks for options in the form `--cfg=name:value`:

```bash
./my_simulator --cfg=my-option:100 --cfg=another-option:value
```

You can also use multiple options in a single argument:

```bash
./my_simulator --cfg="my-option:100 another-option:value"
```

To list all available options:

```bash
./my_simulator --help
```

Sources: [src/simgrid/sg_config.cpp:52-115]()

### From Code

You can set configuration values from code using:

```cpp
// Set a single value
simgrid::config::set_value<int>("my-option", 100);

// Parse multiple options
simgrid::config::set_parse("my-option:100 another-option:value");
```

Sources: [src/xbt/config.cpp:344-390]()

## Default Configuration Options

SimGrid comes with many predefined configuration options. Some key ones include:

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| plugin | string | "" | The plugins to activate |
| cpu/model | string | "Cas01" | The model to use for the CPU |
| network/model | string | "LV08" | The model to use for the network |
| host/model | string | "default" | The model to use for the host |
| disk/model | string | "S19" | The model to use for the disk |
| precision/timing | double | varies | Numerical precision for simulation times |
| precision/work-amount | double | varies | Numerical precision for resource sharing |
| path | string | "./" | Lookup path for inclusions in platform files |
| contexts/stack-size | int | 8 * 1024 | Stack size of contexts in KiB |
| contexts/guard-size | int | varies | Guard size for contexts stacks in memory pages |
| contexts/nthreads | int | 1 | Number of parallel threads for user contexts |

Sources: [src/simgrid/sg_config.cpp:142-217]()

## Advanced Features

### Aliases

You can define aliases for configuration options:

```cpp
// Define an option
simgrid::config::Flag<int> speed("speed", "Description", 0);

// Define aliases
simgrid::config::alias("speed", {"velocity", "rate"});
```

Now users can use any of these names:

```bash
./my_simulator --cfg=speed:100
./my_simulator --cfg=velocity:100
./my_simulator --cfg=rate:100
```

Sources: [src/xbt/config.cpp:301-307](), [include/xbt/config.hpp:81]()

### Callbacks

You can register callbacks that are called when a configuration value changes:

```cpp
simgrid::config::declare_flag<int>("my-option", "Description", 42,
    [](const int& val) {
        // This will be called whenever the value changes
        printf("my-option changed to %d\n", val);
    }
);
```

You can also use callbacks for validation:

```cpp
simgrid::config::Flag<int> port("port", "TCP port to use", 8080,
    [](const int& val) {
        if (val < 1 || val > 65535) {
            throw std::range_error("Port must be between 1 and 65535");
        }
    }
);
```

Sources: [include/xbt/config.hpp:141-207](), [src/xbt/config.cpp:184-201]()

### Value Constraints with Maps

For string options that should only accept certain values, you can provide a map of allowed values with descriptions:

```cpp
std::string log_level = "info";
std::map<std::string, std::string> valid_levels = {
    {"debug", "Show all debug messages"},
    {"info", "Show informational messages"},
    {"warn", "Show warnings only"},
    {"error", "Show errors only"}
};

simgrid::config::bind_flag(log_level, "log-level", "Logging level", valid_levels,
    [](const std::string& val) {
        // Optional callback
    }
);
```

If a user tries to set an invalid value, they'll get a helpful error message listing the valid options.

Sources: [include/xbt/config.hpp:159-188]()

## Implementation Details

The core of the configuration system is implemented in the `src/xbt/config.cpp` file. The `Config` class maintains a map of configuration options, each represented by a `ConfigurationElement` object. The `ConfigurationElement` class is an abstract base class with type-specific implementations provided by `TypedConfigurationElement<T>` for different types.

The `Flag<T>` class in `include/xbt/config.hpp` provides a user-friendly way to define and access configuration options. It automatically registers the option and provides implicit conversion operators to access the value.

Command line parsing is handled in `src/simgrid/sg_config.cpp` in the `sg_config_cmd_line` function. This function looks for arguments in the form `--cfg=name:value` and passes them to the configuration system.

Sources: [src/xbt/config.cpp](), [include/xbt/config.hpp](), [src/simgrid/sg_config.cpp]()

## Best Practices

1. **Define configuration options at global scope**: This ensures they are available throughout your code.

2. **Use the Flag class**: It provides the most convenient way to define and access configuration options.

3. **Provide detailed descriptions**: This helps users understand what each option does.

4. **Use callbacks for validation**: This ensures that users can't set invalid values.

5. **Group related options with prefixes**: For example, use `network/latency`, `network/bandwidth`, etc. for related options.

6. **Avoid changing configuration after initialization**: Many components read configuration values only during initialization.

7. **Use the --help command line option**: This lists all available configuration options.

Sources: [src/simgrid/sg_config.cpp](), [include/xbt/config.hpp]()

---

# Page: Parallel Execution

# Parallel Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/xbt/parmap.h](include/xbt/parmap.h)
- [include/xbt/system_error.hpp](include/xbt/system_error.hpp)
- [src/mc/mc_base.cpp](src/mc/mc_base.cpp)
- [src/mc/mc_forward.hpp](src/mc/mc_forward.hpp)
- [src/mc/mc_global.cpp](src/mc/mc_global.cpp)
- [src/mc/mc_record.cpp](src/mc/mc_record.cpp)
- [src/mc/xbt_intrusiveptr.hpp](src/mc/xbt_intrusiveptr.hpp)

</details>



This page documents how SimGrid handles parallel execution, including its thread pool implementation, actor execution model, and parallel aspects of model checking. For information about the general Actor system, see [Actor System](#3), and for details on model checking architecture, see [Model Checking](#6).

## Thread Pool Implementation

SimGrid provides a parallel map facility (parmap) that enables parallel execution of operations on collections of data. This implementation allows a function to be applied to all elements of a standard vector in parallel using a configurable number of worker threads.

```mermaid
graph TD
    subgraph "Parmap Architecture"
        App["Application"] --> Parmap["Thread Pool (Parmap)"]
        Parmap --> Worker1["Worker Thread 1"]
        Parmap --> Worker2["Worker Thread 2"]
        Parmap --> WorkerN["Worker Thread N"]
        Worker1 --> TaskQueue["Task Queue"]
        Worker2 --> TaskQueue
        WorkerN --> TaskQueue
        TaskQueue --> Results["Results Collection"]
    end
```

The parmap thread pool has several key characteristics:
- Worker threads persist until the destruction of the parmap
- If there are more elements than worker threads, workers can fetch additional work independently
- Multiple synchronization modes are available to suit different environments

### Synchronization Modes

The parmap implementation supports various synchronization mechanisms to coordinate worker threads:

```mermaid
graph TD
    subgraph "Synchronization Models"
        SyncMode["Synchronization Mode"] 
        POSIX["XBT_PARMAP_POSIX"] 
        FUTEX["XBT_PARMAP_FUTEX"]
        BUSY["XBT_PARMAP_BUSY_WAIT"]
        DEFAULT["XBT_PARMAP_DEFAULT"]

        SyncMode --> POSIX
        SyncMode --> FUTEX
        SyncMode --> BUSY
        SyncMode --> DEFAULT

        POSIX -->|"Uses"| Mutex["POSIX Mutex and Condition Variables"]
        FUTEX -->|"Uses"| Syscall["Linux Futex System Call"]
        BUSY -->|"Uses"| SpinLock["Busy Waiting (No System Calls)"]
        DEFAULT -->|"Selects"| AUTO["Futex if Available, POSIX Otherwise"]
    end
```

The available synchronization modes are:
- `XBT_PARMAP_POSIX`: Uses standard POSIX synchronization primitives (mutex, condition variables)
- `XBT_PARMAP_FUTEX`: Uses Linux futex system call for more efficient synchronization
- `XBT_PARMAP_BUSY_WAIT`: Uses busy waiting with no system calls (maximizes CPU usage)
- `XBT_PARMAP_DEFAULT`: Automatically selects futex if available, otherwise falls back to POSIX

Sources: [include/xbt/parmap.h:1-34]()

## Actor Execution Model

SimGrid's parallel execution is fundamentally built around the Actor model. When dealing with parallel execution, the system must manage actor scheduling, simcalls (simulation calls), and their interactions.

```mermaid
sequenceDiagram
    participant Engine as "EngineImpl"
    participant ActorList as "Actor List"
    participant Actors as "ActorImpl Instances"
    
    Engine->>Engine: execute_actors()
    loop while has_actors_to_run()
        Engine->>Engine: run_all_actors()
        Engine->>ActorList: get_actors_that_ran()
        loop for each actor
            Engine->>Actors: Check if simcall is visible
            Actors->>Actors: simcall_handle() if not visible
        end
    end
```

The parallel execution of actors is managed through the `execute_actors()` function which:
1. Gets the simulation engine instance
2. Runs all actors that are ready to run
3. Processes simcalls from actors that ran
4. Handles non-visible simcalls immediately

### Actor Enablement and Visibility

A critical aspect of parallel execution is determining which actors can execute (are enabled) and which simcalls are visible to the simulation engine versus those that can be handled immediately.

```mermaid
graph TD
    subgraph "Actor Execution Control"
        CheckEnabled["actor_is_enabled()"] -->|"Checks"| Observer["Simcall Observer"]
        Observer -->|"Reports"| IsEnabled{"is_enabled()"}
        
        CheckVisible["request_is_visible()"] -->|"Checks"| Observer2["Simcall Observer"]
        Observer2 -->|"Reports"| IsVisible{"is_visible()"}
        
        IsEnabled -->|"Yes"| CanRun["Actor Can Run"]
        IsEnabled -->|"No"| Blocked["Actor Blocked"]
        
        IsVisible -->|"Yes"| VisibleToEngine["Handled by Engine"]
        IsVisible -->|"No"| HandledImmediately["Handled Immediately"]
    end
```

The system determines:
- If an actor is enabled (`actor_is_enabled()`): Checks if the actor's current simcall can proceed in a finite amount of time
- If a request is visible (`request_is_visible()`): Identifies if the simcall should be visible to the main simulation engine or handled immediately

Sources: [src/mc/mc_base.cpp:21-77]()

## Parallel Execution in Model Checking

Model checking in SimGrid introduces additional complexity to parallel execution, as it needs to explore different execution paths in a controlled manner.

```mermaid
graph TD
    subgraph "Model Checking Execution"
        MC["Model Checker"] --> Execute["execute_actors()"]
        Execute --> HasActors{"has_actors_to_run()"}
        HasActors -->|"Yes"| RunActors["run_all_actors()"]
        RunActors --> ProcessSimcalls["Process non-visible simcalls"]
        ProcessSimcalls --> HasActors
        HasActors -->|"No"| Complete["Exploration Step Complete"]
    end
```

In the model checking context, parallel execution is carefully controlled to enable state space exploration. The `execute_actors()` function is a key component that:
1. Retrieves the kernel engine instance
2. Checks if there are actors ready to run
3. Executes all ready actors in a step
4. Processes non-visible simcalls immediately
5. Repeats until no more actors are ready

Sources: [src/mc/mc_base.cpp:21-35]()

### Record and Replay

SimGrid supports recording and replaying execution traces, which is particularly useful for debugging concurrent issues. The replay system allows for deterministic re-execution of a recorded scenario.

```mermaid
sequenceDiagram
    participant RT as "RecordTrace"
    participant EX as "execute_actors()"
    participant EN as "Engine"
    participant AC as "Actors"
    
    RT->>RT: replay()
    RT->>EX: Call execute_actors()
    
    loop for each transition
        RT->>EN: Get actor by PID
        RT->>AC: Check if simcall is visible
        RT->>AC: Check if actor is enabled
        RT->>AC: simcall_handle() with times_considered
        RT->>EX: Call execute_actors()
    end
```

The replay mechanism:
1. Initializes process time tracking
2. Creates a trace from a path string
3. Replays the trace by executing transitions in sequence
4. For each transition, finds the actor, verifies it's enabled, and executes its simcall
5. Cleans up the process time tracking when complete

Sources: [src/mc/mc_record.cpp:17-73]()

## Memory Management in Parallel Execution

Parallel execution requires careful memory management to avoid race conditions and ensure proper resource cleanup. SimGrid uses intrusive reference counting through its `intrusive_ptr` implementation to handle this.

```mermaid
graph TD
    subgraph "Memory Management"
        IPtr["intrusive_ptr<T>"] -->|"Calls"| AddRef["intrusive_ptr_add_ref()"]
        IPtr -->|"Calls"| Release["intrusive_ptr_release()"]
        
        IPtr -->|"Uses"| RefHolder["reference_holder<T>"]
        RefHolder -->|"Maintains"| RefMap["References Map"]
        
        AddRef -->|"Increases"| RefCount["Reference Count"]
        Release -->|"Decreases"| RefCount
        RefCount -->|"0"| Destroy["Destroy Object"]
    end
```

Key aspects of memory management for parallel execution:
- Intrusive pointers track references to shared objects
- Each reference is tracked with its creation backtrace for debugging
- When an object's reference count reaches zero, it is automatically destroyed
- The reference holder system provides additional debugging capabilities to track object ownership

Sources: [src/mc/xbt_intrusiveptr.hpp:39-391]()

## Process Time Tracking

SimGrid tracks execution time for processes during simulation, which is particularly important for performance evaluation and modeling time-dependent behavior in parallel executions.

```mermaid
graph TD
    subgraph "Process Time Tracking"
        ProcessClock["Process Clock"] -->|"Get"| Get["MC_process_clock_get()"]
        ProcessClock -->|"Add"| Add["MC_process_clock_add()"]
        
        Get -->|"Accesses"| TimeVec["processes_time vector"]
        Add -->|"Updates"| TimeVec
        
        TimeVec -->|"Stores"| ProcessTime["Time per Process"]
    end
```

The process time tracking system:
- Maintains a vector of time values indexed by process ID
- Provides functions to get the current time for a process
- Allows adding time to a process's clock
- Is initialized during replay and cleaned up afterward

Sources: [src/mc/mc_global.cpp:17-34]()

## Error Handling

Proper error handling is critical for parallel execution, as errors in one thread or process can affect the entire system. SimGrid provides a consistent approach to handling system errors.

| Error Category | Purpose | Implementation |
|----------------|---------|----------------|
| `errno_category()` | Provides the appropriate error category for errno values | Uses `std::generic_category()` |
| `errno_code()` | Creates an error_code from an errno value | Maps errno to the appropriate category |
| `errno_error()` | Creates a system_error from an errno value | Wraps the error code in a system_error exception |

This system ensures that errors in parallel operations are handled consistently and can be properly reported to the application.

Sources: [include/xbt/system_error.hpp:27-81]()

## Configuration Recommendations

When working with parallel execution in SimGrid, consider the following recommendations:

1. **Synchronization Mode Selection**:
   - Use `XBT_PARMAP_DEFAULT` for most cases
   - Choose `XBT_PARMAP_FUTEX` on Linux for better performance
   - Use `XBT_PARMAP_BUSY_WAIT` only when maximum CPU utilization is acceptable

2. **Thread Count Tuning**:
   - Match thread count to the number of available CPU cores
   - Consider reducing thread count when running memory-intensive simulations

3. **Model Checking Considerations**:
   - Model checking explores different interleavings of parallel execution
   - Use record/replay for debugging non-deterministic issues
   - Monitor process time to identify performance bottlenecks

By carefully configuring parallel execution parameters, you can achieve optimal performance while maintaining simulation accuracy.