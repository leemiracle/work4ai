<!-- source: DeepWiki mcp.deepwiki.com · repo open-mpi/ompi · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/README.md](.ci/README.md)
- [.ci/mellanox/README.md](.ci/mellanox/README.md)
- [.ci/mellanox/azure-pipelines.yml](.ci/mellanox/azure-pipelines.yml)
- [.clang-format](.clang-format)
- [HACKING.md](HACKING.md)
- [README.md](README.md)
- [VERSION](VERSION)
- [config/c_weak_symbols.m4](config/c_weak_symbols.m4)
- [config/ompi_configure_options.m4](config/ompi_configure_options.m4)
- [config/ompi_fortran_check_storage_size.m4](config/ompi_fortran_check_storage_size.m4)
- [config/ompi_fortran_check_warning.m4](config/ompi_fortran_check_warning.m4)
- [config/ompi_setup_cxx.m4](config/ompi_setup_cxx.m4)
- [config/ompi_setup_fc.m4](config/ompi_setup_fc.m4)
- [config/ompi_setup_mpi_fortran.m4](config/ompi_setup_mpi_fortran.m4)
- [config/opal_check_cflags.m4](config/opal_check_cflags.m4)
- [config/opal_set_lib_name.m4](config/opal_set_lib_name.m4)
- [config/opal_setup_cc.m4](config/opal_setup_cc.m4)
- [config/oshmem_config_files.m4](config/oshmem_config_files.m4)
- [config/oshmem_configure_options.m4](config/oshmem_configure_options.m4)
- [config/oshmem_setup_profiling.m4](config/oshmem_setup_profiling.m4)
- [configure.ac](configure.ac)
- [contrib/annual-maintenance/convert-to-git.txt](contrib/annual-maintenance/convert-to-git.txt)
- [contrib/build-mca-comps-outside-of-tree/README.md](contrib/build-mca-comps-outside-of-tree/README.md)
- [contrib/clang-format-ompi.sh](contrib/clang-format-ompi.sh)
- [docs/developers/gnu-autotools.rst](docs/developers/gnu-autotools.rst)
- [docs/developers/prerequisites.rst](docs/developers/prerequisites.rst)
- [docs/installing-open-mpi/supported-systems.rst](docs/installing-open-mpi/supported-systems.rst)
- [docs/man-openmpi/man3/MPI_Comm_rank.3.rst](docs/man-openmpi/man3/MPI_Comm_rank.3.rst)
- [docs/release-notes/changelog/v6.0.x.rst](docs/release-notes/changelog/v6.0.x.rst)
- [docs/requirements.txt](docs/requirements.txt)
- [ompi/include/mpif.h.in](ompi/include/mpif.h.in)
- [ompi/tools/wrappers/Makefile.am](ompi/tools/wrappers/Makefile.am)
- [opal/tools/wrappers/Makefile.am](opal/tools/wrappers/Makefile.am)
- [oshmem/Makefile.am](oshmem/Makefile.am)
- [oshmem/runtime/Makefile.am](oshmem/runtime/Makefile.am)
- [oshmem/shmem/Makefile.am](oshmem/shmem/Makefile.am)
- [oshmem/shmem/help-shmem-api.txt](oshmem/shmem/help-shmem-api.txt)
- [oshmem/tools/Makefile.am](oshmem/tools/Makefile.am)
- [oshmem/tools/wrappers/Makefile.am](oshmem/tools/wrappers/Makefile.am)
- [oshmem/tools/wrappers/oshmem-c.pc.in](oshmem/tools/wrappers/oshmem-c.pc.in)
- [oshmem/tools/wrappers/oshmem-cxx.pc.in](oshmem/tools/wrappers/oshmem-cxx.pc.in)
- [oshmem/tools/wrappers/oshmem-fort.pc.in](oshmem/tools/wrappers/oshmem-fort.pc.in)
- [oshmem/tools/wrappers/oshmem.pc.in](oshmem/tools/wrappers/oshmem.pc.in)

</details>



Open MPI is an open-source implementation of the Message Passing Interface (MPI) standard for high-performance computing. The repository contains a complete implementation of the MPI specification, along with an implementation of the OpenSHMEM parallel programming interface. This document introduces the high-level architecture, core components, and design philosophy of the Open MPI codebase.

## Purpose and Goals

Open MPI aims to provide:
- A full-featured implementation of the MPI standard
- High performance on a wide variety of platforms
- Scalability from small clusters to large supercomputers
- Extensibility through a modular component architecture
- Support for heterogeneous environments and diverse network hardware
- Fault tolerance and runtime configurability

Sources: [ompi/tools/ompi_info/param.c:26-98](). [config/opal_configure_options.m4:34-108]()

## High-Level Architecture

Open MPI is built using a layered architecture that separates functionality into distinct subsystems. This modular design allows for flexibility, extensibility, and clear separation of concerns.

```mermaid
graph TB
    subgraph "User Applications"
        MPI_Apps["MPI Applications"]
        SHMEM_Apps["OpenSHMEM Applications"]
    end
    
    subgraph "Upper Layers"
        OSHMEM["OSHMEM API Implementation"]
        OMPI["Open MPI API Implementation"]
        
        subgraph "MPI Object Management"
            Comm["Communicators"]
            Win["Windows"]
            Info["Info Objects"]
            File["Files"]
        end
    end
    
    subgraph "Middle Layers"
        PML["Point-to-Point Messaging Layer"]
        OSC["One-Sided Communications"]
        SPML["SHMEM Put/Get Layer"]
        COLL["Collective Operations"]
        IO["I/O Operations"]
    end
    
    subgraph "Lower Layers"
        OPAL["Open Portable Access Layer (OPAL)"]
        
        subgraph "OPAL Components"
            BML["BTL Management Layer"]
            BTL["Byte Transfer Layer"]
            MTL["Messaging Transfer Layer"]
            COMMON["Common Services"]
        end
    end
    
    subgraph "System Interface"
        RTE["Runtime Environment"]
        PRRTE["Process RunTime Environment"]
        PMIX["Process Management Interface (PMIx)"]
        HWLOC["Hardware Locality"]
    end
    
    MPI_Apps --> OMPI
    SHMEM_Apps --> OSHMEM
    
    OMPI --> Comm
    OMPI --> Win
    OMPI --> Info
    OMPI --> File
    
    OMPI --> PML
    OMPI --> OSC
    OMPI --> COLL
    OMPI --> IO
    
    OSHMEM --> SPML
    
    PML --> BML
    BML --> BTL
    PML --> MTL
    
    OPAL --> RTE
    OPAL --> HWLOC
    
    RTE --> PRRTE
    RTE --> PMIX
```

Sources: [autogen.pl:427-613](), [ompi/tools/ompi_info/param.c:82-127](), [oshmem/tools/oshmem_info/param.c:45-76]()

## Core Components

### 1. OMPI (Open MPI Implementation)

The OMPI layer implements the MPI standard API and manages MPI objects such as communicators, windows, and files. It provides:

- Full MPI API implementation (MPI-3.x standard)
- Support for multiple languages (C, C++, Fortran)
- MPI object creation and management
- Interface to communication subsystems

Sources: [ompi/tools/ompi_info/ompi_info.c:111-112](), [ompi/include/Makefile.am:35-60](), [ompi/configure_options.m4:30-45]()

### 2. OSHMEM (OpenSHMEM Implementation)

The OSHMEM layer implements the OpenSHMEM specification, providing a partitioned global address space (PGAS) programming model:

- OpenSHMEM API implementation 
- Leverages the same underlying transport mechanisms as MPI
- Optional component that can be disabled at build time

Sources: [oshmem/Makefile.am:47-59](), [config/oshmem_configure_options.m4:18-55]()

### 3. OPAL (Open Portable Access Layer)

OPAL serves as the foundation layer providing portability abstractions and common services:

- Memory management
- Thread and process support
- Hardware detection and resource management 
- Common utilities (strings, arguments, etc.)
- Platform abstraction

Sources: [opal/util/Makefile.am:42-97](), [opal/include/opal_config_bottom.h:27-34](), [opal/runtime/opal_info_support.c:60-87]()

### 4. Runtime Environment and Process Management

The runtime environment manages process lifecycle and provides:

- Process creation and termination
- Process placement and binding
- Inter-process communication setup
- Integration with resource managers and job schedulers
- Integration with PMIx for process management

```mermaid
sequenceDiagram
    participant User as "User"
    participant mpirun as "mpirun"
    participant PRRTE as "PRRTE"
    participant PMIx as "PMIx"
    participant HWLOC as "HWLOC"
    participant MPI_Process as "MPI Process"
    
    User->>mpirun: mpirun application
    mpirun->>PRRTE: Launch via prterun
    PRRTE->>PMIx: Initialize PMIx
    PRRTE->>HWLOC: Query hardware topology
    PRRTE->>PRRTE: Map processes to resources
    PRRTE->>MPI_Process: Start MPI processes
    
    MPI_Process->>PMIx: PMIx_Init()
    MPI_Process->>MPI_Process: ompi_mpi_init()
    
    MPI_Process->>HWLOC: Get local topology
    MPI_Process->>PMIx: Exchange endpoint info
    
    MPI_Process->>MPI_Process: Set up communicators
    MPI_Process->>MPI_Process: Select PML, BTL components
    MPI_Process->>MPI_Process: Initialize MPI objects
    
    MPI_Process->>MPI_Process: Application code runs
    
    MPI_Process->>MPI_Process: ompi_mpi_finalize()
    MPI_Process->>PMIx: PMIx_Finalize()
    MPI_Process->>PRRTE: Process exit
    PRRTE->>mpirun: All processes complete
    mpirun->>User: Return control to user
```

Sources: [ompi/runtime/ompi_info_support.c:22-34](), [opal/runtime/opal_info_support.c:121-140]()

## Communication Subsystems

Open MPI includes several communication subsystems that implement different message passing mechanisms:

```mermaid
graph TB
    subgraph "MPI API Layer"
        MPI_Send["MPI_Send/Recv"]
        MPI_RMA["MPI RMA Operations"]
        MPI_Coll["MPI Collectives"]
    end
    
    subgraph "Message Transport Layer"
        PML["Point-to-Point Messaging Layer"]
        OSC["One-Sided Communications"]
        COLL["Collective Algorithms"]
        
        subgraph "PML Components"
            OB1["PML/OB1"]
            UCX_PML["PML/UCX"]
        end
        
        subgraph "OSC Components"
            RDMA_OSC["OSC/RDMA"]
            UCX_OSC["OSC/UCX"]
        end
    end
    
    subgraph "Low-Level Transport"
        BML["BTL Management Layer"]
        
        subgraph "Transport Selection"
            BTL["Byte Transfer Layer"]
            MTL["Messaging Transfer Layer"]
        end
        
        subgraph "BTL Components"
            TCP["BTL/TCP"]
            SM["BTL/Shared Memory"]
            OFI["BTL/OFI"]
        end
        
        subgraph "MTL Components"
            OFI_MTL["MTL/OFI (Libfabric)"]
            UCX_MTL["MTL/UCX"]
        end
    end
    
    subgraph "Hardware Interface"
        ATOMIC["Atomic Operations"]
        OFI_HW["OFI/Libfabric"]
        UCX_HW["UCX Framework"]
        HWLOC["Hardware Locality"]
    end
    
    MPI_Send --> PML
    MPI_RMA --> OSC
    MPI_Coll --> COLL
    
    PML --> OB1
    PML --> UCX_PML
    
    OSC --> RDMA_OSC
    OSC --> UCX_OSC
    
    OB1 --> BML
    BML --> BTL
    
    PML --> MTL
    
    BTL --> TCP
    BTL --> SM
    BTL --> OFI
    
    MTL --> OFI_MTL
    MTL --> UCX_MTL
    
    TCP --> ATOMIC
    SM --> ATOMIC
    OFI --> OFI_HW
    OFI_MTL --> OFI_HW
    
    UCX_PML --> UCX_HW
    UCX_OSC --> UCX_HW
    UCX_MTL --> UCX_HW
    
    ATOMIC --> HWLOC
    OFI_HW --> HWLOC
    UCX_HW --> HWLOC
```

### 1. PML (Point-to-Point Messaging Layer)

The PML handles point-to-point message passing operations:

- Implements MPI_Send, MPI_Recv, and other point-to-point operations
- Multiple implementation components available (OB1, UCX)
- Selects appropriate transport based on hardware and configuration

Sources: [autogen.pl:283-282]()

### 2. OSC (One-Sided Communications)

The OSC layer implements Remote Memory Access (RMA) operations:

- Provides MPI_Put, MPI_Get, MPI_Accumulate functionality
- Supports both active and passive target synchronization
- Multiple implementation components (RDMA, UCX)

Sources: [autogen.pl:283-282]()

### 3. BTL (Byte Transfer Layer)

The BTL provides low-level data transfer mechanisms:

- Transports bytes between processes
- Multiple components for different network types (TCP, shared memory, etc.)
- Works in conjunction with BML (BTL Management Layer)

Sources: [autogen.pl:283-282]()

### 4. MTL (Messaging Transfer Layer)

The MTL provides an alternative messaging transport:

- Higher-level interface than BTL
- Used with high-performance networks (OFI/Libfabric, UCX)
- Can bypass BTL layer for efficient communication

Sources: [autogen.pl:283-282]()

## Modular Component Architecture (MCA)

The core of Open MPI's design philosophy is the Modular Component Architecture (MCA), which provides a plugin system for extending functionality:

- Frameworks define interfaces for a specific type of functionality
- Components implement these interfaces for specific hardware or use cases
- Runtime selection based on available hardware and configuration
- Dynamic loading of components as needed

```mermaid
graph TD
    MCA["MCA (Modular Component Architecture)"]
    
    Framework1["Framework: PML"]
    Framework2["Framework: BTL"]
    Framework3["Framework: COLL"]
    
    Comp1_1["Component: OB1"]
    Comp1_2["Component: UCX"]
    
    Comp2_1["Component: TCP"]
    Comp2_2["Component: SM"]
    Comp2_3["Component: OFI"]
    
    Comp3_1["Component: Basic"]
    Comp3_2["Component: Tuned"]
    
    MCA --> Framework1
    MCA --> Framework2
    MCA --> Framework3
    
    Framework1 --> Comp1_1
    Framework1 --> Comp1_2
    
    Framework2 --> Comp2_1
    Framework2 --> Comp2_2
    Framework2 --> Comp2_3
    
    Framework3 --> Comp3_1
    Framework3 --> Comp3_2
```

Sources: [autogen.pl:400-491](), [opal/runtime/opal_info_support.c:279-299]()

## Configuration and Build System

Open MPI uses a sophisticated build system that enables:

- Configuration for different architectures and platforms
- Selectable features at build time
- Integration with autotools
- Generation of compiler wrappers for easy application building
- Support for various language bindings (C, C++, Fortran)

Key configuration options include:

| Category | Options |
|----------|---------|
| Build Options | Debug, optimizations, code coverage |
| Language Support | C, C++, Fortran bindings |
| Feature Selection | Heterogeneous support, IPv6, memory debugging |
| Component Selection | MCA component inclusion/exclusion |
| Runtime Options | Parameter checking, progress threads |

Sources: [config/opal_configure_options.m4:33-547](), [config/ompi_configure_options.m4:30-263](), [config/oshmem_configure_options.m4:18-55]()

## Language Bindings

Open MPI provides bindings for multiple programming languages:

### C Bindings
- Standard MPI C API
- Thread safety options
- Parameter checking options

### Fortran Bindings
Three interfaces with increasing capabilities:
1. mpif.h - Legacy Fortran 77 interface
2. use mpi - Fortran 90 module interface
3. use mpi_f08 - Modern Fortran 2008 interface with enhanced type safety

Sources: [config/ompi_setup_mpi_fortran.m4:31-567](), [ompi/tools/ompi_info/param.c:87-201]()

### OpenSHMEM Bindings
- C and Fortran bindings for the OpenSHMEM specification
- Optional compatibility mode for legacy code

Sources: [config/oshmem_configure_options.m4:60-70](), [oshmem/tools/oshmem_info/param.c:62-115]()

## Utility and Support Tools

Open MPI includes several support tools:

- ompi_info: Provides detailed information about the installation, components, and parameters
- mpirun/mpiexec: Launches MPI applications
- Compiler wrappers (mpicc, mpif90, etc.): Simplifies building MPI applications
- Debug and performance tools

Sources: [ompi/tools/ompi_info/ompi_info.c:60-198](), [oshmem/tools/oshmem_info/oshmem_info.c](), [oshmem/tools/wrappers/shmemcc-wrapper-data.txt.in:1-25]()

This overview provides a foundation for understanding the Open MPI architecture. For more detailed information about specific subsystems, refer to the corresponding wiki pages.

---

