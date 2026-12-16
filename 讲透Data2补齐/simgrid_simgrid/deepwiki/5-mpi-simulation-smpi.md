<!-- source: DeepWiki mcp.deepwiki.com · repo simgrid/simgrid · page 5 MPI Simulation (SMPI) · fetched 2026-11-22 -->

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

