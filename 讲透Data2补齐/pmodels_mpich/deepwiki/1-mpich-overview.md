<!-- source: DeepWiki mcp.deepwiki.com · repo pmodels/mpich · page 1 MPICH Overview · fetched 2026-11-22 -->

# MPICH Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGES](CHANGES)
- [README.vin](README.vin)
- [doc/installguide/install.tex.vin](doc/installguide/install.tex.vin)
- [doc/refman/mpiman.tex](doc/refman/mpiman.tex)
- [doc/userguide/user.tex.vin](doc/userguide/user.tex.vin)
- [doc/wiki/source_code/Creating_A_Release.md](doc/wiki/source_code/Creating_A_Release.md)
- [maint/docnotes](maint/docnotes)
- [maint/version.m4](maint/version.m4)
- [src/mpi/romio/README](src/mpi/romio/README)
- [src/mpi/romio/doc/Makefile](src/mpi/romio/doc/Makefile)
- [src/mpi/romio/doc/source-guide.tex](src/mpi/romio/doc/source-guide.tex)
- [src/mpi/romio/doc/users-guide.tex](src/mpi/romio/doc/users-guide.tex)

</details>



MPICH is a high-performance, widely portable implementation of the Message Passing Interface (MPI) standard developed by Argonne National Laboratory. This page provides a technical overview of MPICH's architecture, key components, and how they interrelate.

## Purpose and Scope

This document gives a high-level overview of the MPICH implementation, focusing on its layered architecture, core subsystems, and integration points. For more detailed information about installation, please see the Installation and Usage guide [1.2](#1.2), and for specific device implementations, refer to the Device Layer documentation [3](#3).

## What is MPICH?

MPICH is an open-source MPI implementation that provides:

- Full implementation of the MPI-4.1 standard
- High performance for various network architectures and computing platforms
- Portability across many different computing environments
- Support for multiple programming languages (C, C++, Fortran)
- A modular architecture allowing for different network and device implementations

The current version is 5.0, which fully supports the MPI-4.1 standard.

Sources: [src/include/mpi.h.in:38-40](), [maint/version.m4:17](), [README.vin:3-7]()

## MPICH Layered Architecture

```mermaid
flowchart TD
    subgraph "Application Layer"
        App["User Applications"]
    end

    subgraph "API Layer"
        MPIAPI["MPI Standard API"]
        PMPI["PMPI Profiling Interface"]
    end

    subgraph "MPICH Core Implementation"
        MPIRImpl["MPIR Implementation"]
        Types["Datatypes"]
        Comm["Communicators"]
        Coll["Collectives"]
        Req["Requests"]
        Error["Error Handling"]
        PT2PT["Point-to-Point"]
    end

    subgraph "Abstract Device Interface"
        ADI["ADI Interface"]
    end

    subgraph "Device Layer"
        CH4["CH4 Device (Current)"]
        CH3["CH3 Device (Legacy)"]
    end

    subgraph "Network Modules"
        OFI["OFI/libfabric"]
        UCX["UCX"]
        IPC["GPU IPC"]
    end

    subgraph "Process Management"
        PMI["PMI Interface"]
        Hydra["Hydra Process Manager"]
    end

    App --> MPIAPI
    MPIAPI --> MPIRImpl
    PMPI --> MPIRImpl
    MPIRImpl --> Types
    MPIRImpl --> Comm
    MPIRImpl --> Coll
    MPIRImpl --> Req
    MPIRImpl --> Error
    MPIRImpl --> PT2PT
    
    Types --> ADI
    Comm --> ADI
    Coll --> ADI
    Req --> ADI
    Error --> ADI
    PT2PT --> ADI
    
    ADI --> CH4
    ADI --> CH3
    
    CH4 --> OFI
    CH4 --> UCX
    CH4 --> IPC
    
    CH4 --> PMI
    CH3 --> PMI
    
    PMI --> Hydra
```

Sources: [src/include/mpiimpl.h:126-147](), [src/include/mpiimpl.h:157-179](), [src/include/mpiimpl.h:195-224](), [CHANGES:269-284](), [CHANGES:363-368](), [README.vin:393-405]()

## Core Subsystems

### Error Handling

MPICH provides a comprehensive error handling system that allows different error handlers to be attached to MPI objects (communicators, windows, files). Error handlers can be built-in (like `MPI_ERRORS_ARE_FATAL` and `MPI_ERRORS_RETURN`) or user-defined.

The error handling subsystem creates and propagates error codes with detailed error messages and supports error classes for categorizing errors.

Sources: [src/mpi/errhan/errutil.c:107-132](), [src/include/mpir_err.h:45-51](), [src/include/mpir_err.h:110-143]()

### Request Management

Requests in MPICH track the progress of non-blocking operations. The request system handles:

- Non-blocking point-to-point communication
- Non-blocking collective communication
- One-sided communication
- I/O operations
- Generalized requests

Sources: [src/include/mpiimpl.h:127-128](), [src/include/mpiimpl.h:327-331]()

### Communicator Management

Communicators in MPICH represent groups of processes that can communicate with each other. They provide context for communication operations and can be intra-communicators (processes in a single group) or inter-communicators (processes in multiple groups).

Sources: [src/include/mpiimpl.h:130-131](), [src/include/mpiimpl.h:266-269]()

### Datatype Handling

MPICH supports all MPI datatypes, both predefined and derived. The datatype system in MPICH handles:

- Data representation and conversion
- Non-contiguous memory layouts
- Derived datatypes (vectors, structures, etc.)
- Pack/unpack operations

Sources: [src/include/mpiimpl.h:133-134](), [src/include/mpi.h.in:164-264]()

## Device Layer Architecture

```mermaid
flowchart TD
    subgraph "ADI Layer"
        ADI["Abstract Device Interface"]
    end

    subgraph "Device Implementations"
        CH4["CH4 Device (Default)"]
        CH3["CH3 Device (Legacy)"]
    end

    subgraph "CH4 Components"
        MPIDIG["MPIDIG Active Message Layer"]
        NM["Network Module Interface"]
        SHM["Shared Memory Interface"]
        VCI["Virtual Communication Interfaces"]
    end

    subgraph "Network Modules"
        OFI["OFI (libfabric)"]
        UCX["UCX"]
        POSIX["POSIX Shared Memory"]
    end

    subgraph "Thread Support"
        ThSup["Thread Support Models"]
        MTMA["Multi-threaded, Multi-VCI Architecture"]
    end
    
    ADI --> CH4
    ADI --> CH3
    
    CH4 --> MPIDIG
    MPIDIG --> NM
    MPIDIG --> SHM
    
    NM --> OFI
    NM --> UCX
    SHM --> POSIX
    
    CH4 --> VCI
    VCI --> ThSup
    ThSup --> MTMA
```

MPICH has two main device implementations:

1. **CH4 Device (Current)**: The modern device implementation with better performance and thread safety
   - Supports multiple network modules (OFI/libfabric, UCX)
   - Uses Virtual Communication Interfaces (VCIs) for improved thread safety
   - MPIDIG Active Message Layer for communication abstraction

2. **CH3 Device (Legacy)**: The older device implementation that's still supported
   - Nemesis channel for shared memory and network communication
   - Limited thread safety compared to CH4

Sources: [CHANGES:275-290](), [CHANGES:365-378](), [README.vin:401-432]()

## Communication Flow

```mermaid
sequenceDiagram
    participant App as "User Application"
    participant MPI as "MPI API Layer"
    participant MPIR as "MPIR Implementation"
    participant ADI as "ADI Layer"
    participant Device as "Device Layer (CH4)"
    participant NetMod as "Network Module"
    
    App->>MPI: MPI_Isend(...)
    MPI->>MPIR: MPIR_Isend_impl(...)
    MPIR->>+ADI: MPID_Isend(...)
    ADI->>+Device: CH4 Implementation
    
    alt Direct Communication
        Device->>+NetMod: Network Send
        NetMod-->>-Device: Return request
    else Shared Memory
        Device->>Device: Shared Memory Transfer
    end
    
    Device-->>-ADI: Return request
    ADI-->>-MPIR: Return request
    MPIR-->>MPI: Return MPI_Request
    MPI-->>App: Return request handle
    
    Note over App,NetMod: Later...
    
    App->>MPI: MPI_Wait(request, ...)
    MPI->>MPIR: MPIR_Wait_impl(...)
    MPIR->>ADI: MPID_Wait(...)
    ADI->>Device: Progress Engine
    
    loop Until complete
        Device->>NetMod: Progress Network
        NetMod-->>Device: Update completion
    end
    
    Device-->>ADI: Operation complete
    ADI-->>MPIR: Return status
    MPIR-->>MPI: Return status
    MPI-->>App: Operation complete
```

The communication flow in MPICH follows these key steps:

1. User applications call MPI API functions
2. The MPI API layer invokes MPIR implementation functions
3. MPIR functions call into the ADI layer
4. The ADI layer delegates to the appropriate device implementation
5. The device implementation uses network modules for actual communication
6. Progress engines track the completion of operations
7. Results/statuses are returned back up through the layers

Sources: [src/include/mpiimpl.h:7-236](), [src/include/mpir_err.h:254-333]()

## Key Features and Capabilities

### Thread Safety

MPICH supports all MPI thread safety levels:
- `MPI_THREAD_SINGLE`: Only one thread will execute
- `MPI_THREAD_FUNNELED`: Only main thread makes MPI calls
- `MPI_THREAD_SERIALIZED`: Multiple threads, but only one makes MPI calls at a time
- `MPI_THREAD_MULTIPLE`: Multiple threads may call MPI functions concurrently

The CH4 device offers improved thread safety through Virtual Communication Interfaces (VCIs).

Sources: [src/include/mpi.h.in:634-638](), [CHANGES:289-290](), [RELEASE_NOTES:29-31]()

### GPU Support

MPICH provides integration with GPU programming models:
- Support for GPU buffers (CUDA, Level Zero)
- GPU IPC for direct GPU-GPU communication
- Support for AMD GPUs using HIP

Sources: [CHANGES:283-285](), [CHANGES:293-294](), [CHANGES:263-264]()

### Process Management

MPICH uses the Hydra process manager for starting and managing MPI applications:
- Support for various launchers (mpiexec)
- Process binding and placement
- Support for various job schedulers (SLURM, PBS, etc.)

Sources: [README.vin:197-232](), [CHANGES:377-404]()

### ABI Compatibility

MPICH supports ABI (Application Binary Interface) compatibility, enabling applications compiled against one MPI implementation to run with another ABI-compatible implementation.

Sources: [CHANGES:592-594](), [src/binding/abi/mpi_abi.h:10-16]()

## Current Status and Development

MPICH is under active development with ongoing improvements to performance, scalability, and standards compliance. The project follows a regular release cycle with semantic versioning.

Some known limitations include:
- Lack of support for communication across heterogeneous platforms
- Some limitations in CH3 with threading and dynamic processes
- Limited support for dynamic processes in some network modules

Sources: [RELEASE_NOTES:6-52]()

## Summary

MPICH is a mature, feature-rich implementation of the MPI standard with a modular design that enables portability across various platforms and network architectures. Its layered architecture separates high-level MPI semantics from low-level communication mechanisms, allowing for multiple device implementations and network modules.

The current default device is CH4, which provides improved performance and thread safety compared to the legacy CH3 device. MPICH continues to evolve with new features and optimizations to meet the demands of high-performance computing applications.

---

