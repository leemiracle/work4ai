<!-- source: DeepWiki mcp.deepwiki.com · repo simgrid/simgrid · page 7 Programming Interfaces · fetched 2026-11-22 -->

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

