# Page: Overview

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

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/README.md](.ci/README.md)
- [.ci/mellanox/README.md](.ci/mellanox/README.md)
- [.ci/mellanox/azure-pipelines.yml](.ci/mellanox/azure-pipelines.yml)
- [.clang-format](.clang-format)
- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [3rd-party/Makefile.am](3rd-party/Makefile.am)
- [HACKING.md](HACKING.md)
- [README.md](README.md)
- [config/aclocal_subcfg.m4](config/aclocal_subcfg.m4)
- [config/ompi_configure_options.m4](config/ompi_configure_options.m4)
- [config/ompi_fortran_check_storage_size.m4](config/ompi_fortran_check_storage_size.m4)
- [config/ompi_fortran_check_warning.m4](config/ompi_fortran_check_warning.m4)
- [config/ompi_setup_cxx.m4](config/ompi_setup_cxx.m4)
- [config/ompi_setup_fc.m4](config/ompi_setup_fc.m4)
- [config/ompi_setup_mpi_fortran.m4](config/ompi_setup_mpi_fortran.m4)
- [config/ompi_setup_prrte.m4](config/ompi_setup_prrte.m4)
- [config/opal_check_cflags.m4](config/opal_check_cflags.m4)
- [config/opal_config_3rdparty.m4](config/opal_config_3rdparty.m4)
- [config/opal_config_hwloc.m4](config/opal_config_hwloc.m4)
- [config/opal_config_libevent.m4](config/opal_config_libevent.m4)
- [config/opal_config_pmix.m4](config/opal_config_pmix.m4)
- [config/opal_expand_tarball.m4](config/opal_expand_tarball.m4)
- [config/opal_setup_cc.m4](config/opal_setup_cc.m4)
- [config/opal_subdir_env.m4](config/opal_subdir_env.m4)
- [contrib/annual-maintenance/convert-to-git.txt](contrib/annual-maintenance/convert-to-git.txt)
- [contrib/build-mca-comps-outside-of-tree/README.md](contrib/build-mca-comps-outside-of-tree/README.md)
- [contrib/clang-format-ompi.sh](contrib/clang-format-ompi.sh)
- [docs/Makefile.am](docs/Makefile.am)
- [docs/developers/gnu-autotools.rst](docs/developers/gnu-autotools.rst)
- [docs/developers/prerequisites.rst](docs/developers/prerequisites.rst)
- [docs/installing-open-mpi/supported-systems.rst](docs/installing-open-mpi/supported-systems.rst)
- [docs/man-openmpi/man3/MPI_Comm_rank.3.rst](docs/man-openmpi/man3/MPI_Comm_rank.3.rst)
- [docs/man-openmpi/man3/MPI_Get_hw_resource_info.3.rst](docs/man-openmpi/man3/MPI_Get_hw_resource_info.3.rst)
- [docs/man-openmpi/man3/index.rst](docs/man-openmpi/man3/index.rst)
- [docs/release-notes/changelog/v6.0.x.rst](docs/release-notes/changelog/v6.0.x.rst)
- [ompi/dpm/dpm.c](ompi/dpm/dpm.c)
- [ompi/include/Makefile.am](ompi/include/Makefile.am)
- [ompi/include/mpi.h.in](ompi/include/mpi.h.in)
- [ompi/include/mpif.h.in](ompi/include/mpif.h.in)
- [ompi/mpi/c/Makefile.am](ompi/mpi/c/Makefile.am)
- [ompi/mpi/c/get_hw_resource_info.c.in](ompi/mpi/c/get_hw_resource_info.c.in)
- [ompi/mpi/fortran/mpif-h/Makefile.am](ompi/mpi/fortran/mpif-h/Makefile.am)
- [ompi/mpi/fortran/mpif-h/get_hw_resource_info_f.c](ompi/mpi/fortran/mpif-h/get_hw_resource_info_f.c)
- [ompi/mpi/fortran/mpif-h/profile/Makefile.am](ompi/mpi/fortran/mpif-h/profile/Makefile.am)
- [ompi/mpi/fortran/mpif-h/prototypes_mpi.h](ompi/mpi/fortran/mpif-h/prototypes_mpi.h)
- [ompi/mpi/fortran/use-mpi-f08/Makefile.am](ompi/mpi/fortran/use-mpi-f08/Makefile.am)
- [ompi/mpi/fortran/use-mpi-f08/Makefile.prototype_files](ompi/mpi/fortran/use-mpi-f08/Makefile.prototype_files)
- [ompi/mpi/fortran/use-mpi-ignore-tkr/Makefile.am](ompi/mpi/fortran/use-mpi-ignore-tkr/Makefile.am)
- [ompi/mpi/fortran/use-mpi-ignore-tkr/Makefile.prototype_files](ompi/mpi/fortran/use-mpi-ignore-tkr/Makefile.prototype_files)
- [ompi/mpi/fortran/use-mpi-ignore-tkr/mpi-ignore-tkr-interfaces.h.in](ompi/mpi/fortran/use-mpi-ignore-tkr/mpi-ignore-tkr-interfaces.h.in)
- [ompi/mpi/fortran/use-mpi-ignore-tkr/mpi-ignore-tkr.F90](ompi/mpi/fortran/use-mpi-ignore-tkr/mpi-ignore-tkr.F90)
- [ompi/runtime/ompi_rte.c](ompi/runtime/ompi_rte.c)
- [ompi/runtime/ompi_rte.h](ompi/runtime/ompi_rte.h)
- [ompi/tools/mpirun/Makefile.am](ompi/tools/mpirun/Makefile.am)
- [ompi/tools/mpirun/help-mpirun.txt](ompi/tools/mpirun/help-mpirun.txt)
- [ompi/tools/mpirun/main.c](ompi/tools/mpirun/main.c)
- [opal/mca/pmix/pmix-internal.h](opal/mca/pmix/pmix-internal.h)
- [opal/util/proc.c](opal/util/proc.c)
- [opal/util/proc.h](opal/util/proc.h)

</details>



This document provides a high-level architectural overview of Open MPI, describing the relationship between MPI APIs, transport layers, process management, and the modular component system. It focuses on the major subsystems and how they interact to provide MPI functionality.

For detailed information about specific runtime initialization procedures, see [Runtime Initialization](#4.3). For communication subsystem details, see [Communication Systems](#5). For information about the build configuration system, see [Configuration and Build System](#2).

## Overall System Architecture

Open MPI follows a layered architecture that separates user-facing APIs from low-level transport mechanisms through well-defined interfaces.

**Open MPI Layered Architecture**

```mermaid
graph TB
    subgraph "User Applications"
        App["MPI Applications"]
        SHMEM["OpenSHMEM Applications"]
    end
    
    subgraph "API Layer"
        MPI_API["MPI API<br/>mpi.h, Fortran bindings"]
        SHMEM_API["OpenSHMEM API<br/>shmem.h"]
    end
    
    subgraph "Core MPI Runtime" 
        Init["ompi_mpi_init<br/>ompi_mpi_finalize"]
        Comm["ompi_communicator_t<br/>ompi_group_t"]
        PML["Point-to-Point Layer<br/>mca_pml_ob1"]
        OSC["One-Sided Comms<br/>mca_osc_rdma"]
        IO["MPI-IO<br/>mca_io_ompio"]
        Coll["mca_coll_*"]
    end
    
    subgraph "OpenSHMEM Runtime"
        SPML["mca_spml_ucx"]
        MemHeap["mca_memheap"]
        Atomic["shmem_atomic_*"]
    end
    
    subgraph "Transport Layer"
        MTL["mca_mtl_ofi"]
        BTL["mca_btl_tcp<br/>mca_btl_ofi<br/>mca_btl_usnic"]
        UCX["mca_pml_ucx<br/>mca_osc_ucx"]
    end
    
    subgraph "System Services"
        PRRTE["PRRTE/PMIx<br/>ompi_rte_*"]
        HWLOC["hwloc integration<br/>opal_hwloc_*"]
        OPAL["OPAL Layer<br/>opal_*"]
    end
    
    App --> MPI_API
    SHMEM --> SHMEM_API
    MPI_API --> Init
    MPI_API --> Comm
    MPI_API --> PML
    MPI_API --> OSC
    MPI_API --> IO
    MPI_API --> Coll
    
    SHMEM_API --> SPML
    SPML --> MemHeap
    SPML --> Atomic
    
    PML --> MTL
    PML --> BTL
    OSC --> UCX
    SPML --> UCX
    
    MTL --> OPAL
    BTL --> OPAL
    UCX --> OPAL
    
    Init --> PRRTE
    Comm --> PRRTE
    OPAL --> HWLOC
```

Sources: [ompi/include/mpi.h.in:1-500](), [ompi/runtime/ompi_rte.c:55-80](), [ompi/dpm/dpm.c:1-100]()

## MPI API and Type System

The MPI API layer provides standardized interfaces through C and Fortran bindings. The core MPI types and constants are defined in the main header files.

**MPI Type System Architecture**

```mermaid
graph TB
    subgraph "C API Layer"
        mpi_h["mpi.h"]
        types["MPI_Comm<br/>MPI_Datatype<br/>MPI_Request<br/>MPI_Status"]
        constants["MPI_SUCCESS<br/>MPI_ANY_SOURCE<br/>MPI_COMM_WORLD"]
    end
    
    subgraph "Fortran API Layers"
        mpif_h["mpif.h bindings"]
        use_mpi["use mpi module"]
        use_mpi_f08["use mpi_f08 module"]
        fortran_types["ompi_fortran_*_t<br/>MPI_Fint"]
    end
    
    subgraph "Internal Object System"
        comm_obj["ompi_communicator_t"]
        dt_obj["ompi_datatype_t"] 
        req_obj["ompi_request_t"]
        status_obj["ompi_status_public_t"]
    end
    
    mpi_h --> types
    mpi_h --> constants
    types --> comm_obj
    types --> dt_obj
    types --> req_obj
    types --> status_obj
    
    mpif_h --> fortran_types
    use_mpi --> fortran_types
    use_mpi_f08 --> fortran_types
    fortran_types --> comm_obj
```

The main MPI header [ompi/include/mpi.h.in:444-466]() defines the core MPI handle types:

- `MPI_Comm` → `struct ompi_communicator_t *`
- `MPI_Datatype` → `struct ompi_datatype_t *` 
- `MPI_Request` → `struct ompi_request_t *`
- `MPI_Status` → `struct ompi_status_public_t`

Constants and error codes are defined in [ompi/include/mpi.h.in:552-767]().

Sources: [ompi/include/mpi.h.in:444-500](), [ompi/include/mpi.h.in:552-767](), [config/ompi_setup_mpi_fortran.m4:32-100]()

## Modular Component Architecture (MCA)

Open MPI uses the Modular Component Architecture (MCA) to provide runtime selection and configuration of different implementations for each major subsystem.

**MCA Framework Structure**

```mermaid
graph TB
    subgraph "MCA Frameworks"
        pml_fw["PML Framework<br/>mca_pml_base"]
        btl_fw["BTL Framework<br/>mca_btl_base"]  
        mtl_fw["MTL Framework<br/>mca_mtl_base"]
        coll_fw["COLL Framework<br/>mca_coll_base"]
        osc_fw["OSC Framework<br/>mca_osc_base"]
    end
    
    subgraph "PML Components"
        pml_ob1["mca_pml_ob1<br/>default PML"]
        pml_ucx["mca_pml_ucx<br/>UCX-based PML"]
    end
    
    subgraph "BTL Components"
        btl_tcp["mca_btl_tcp<br/>TCP sockets"]
        btl_ofi["mca_btl_ofi<br/>OFI/libfabric"]
        btl_usnic["mca_btl_usnic<br/>Cisco usNIC"]
    end
    
    subgraph "MTL Components"
        mtl_ofi["mca_mtl_ofi<br/>OFI direct"]
    end
    
    pml_fw --> pml_ob1
    pml_fw --> pml_ucx
    btl_fw --> btl_tcp
    btl_fw --> btl_ofi
    btl_fw --> btl_usnic
    mtl_fw --> mtl_ofi
    
    pml_ob1 --> btl_fw
    pml_ucx -.-> btl_fw
    pml_ob1 -.-> mtl_fw
```

Each framework provides a standardized interface while allowing multiple competing implementations. Component selection happens at runtime based on available hardware and user preferences.

Sources: [ompi/dpm/dpm.c:700-750]() (MCA framework usage), Build system integration in various `Makefile.am` files

## Communication Layer Architecture  

The communication system provides multiple pathways for message passing, with automatic selection based on message size, network capabilities, and performance characteristics.

**Communication Pathways**

```mermaid
graph TB
    subgraph "User Message Calls"
        send["MPI_Send"]
        isend["MPI_Isend"] 
        put["MPI_Put"]
        get["MPI_Get"]
    end
    
    subgraph "PML Layer"
        pml_send["pml_send"]
        pml_isend["pml_isend"]
        pml_recv["pml_recv"]
    end
    
    subgraph "OSC Layer"
        osc_put["osc_put"]
        osc_get["osc_get"]
        osc_fence["osc_fence"]
    end
    
    subgraph "Transport Selection"
        eager["Eager Protocol<br/>< eager_limit"]
        rndv["Rendezvous Protocol<br/>> eager_limit"]
        rdma["RDMA Operations"]
    end
    
    subgraph "Network Transports"
        btl_send["BTL send/recv"]
        mtl_send["MTL isend/irecv"]
        ucx_send["UCX ucp_tag_send"]
    end
    
    send --> pml_send
    isend --> pml_isend
    put --> osc_put
    get --> osc_get
    
    pml_send --> eager
    pml_send --> rndv
    pml_isend --> eager
    pml_isend --> rndv
    
    osc_put --> rdma
    osc_get --> rdma
    
    eager --> btl_send
    rndv --> btl_send
    eager --> mtl_send
    rndv --> mtl_send
    rdma --> ucx_send
```

The PML (Point-to-Point Messaging Layer) handles message protocol decisions, while BTL (Byte Transfer Layer) and MTL (Message Transport Layer) provide different network abstraction approaches.

Sources: [ompi/dpm/dpm.c:475-485]() (PML usage), Communication layer details inferred from MCA framework structure

## Process Management Integration

Open MPI integrates with PRRTE (PMIx Reference RTE) for process launch, management, and coordination.

**Process Management Architecture**

```mermaid
graph TB
    subgraph "Application Launch"
        mpirun["mpirun command"]
        prrte["PRRTE prte daemon"]
        orted["orted daemons"]
    end
    
    subgraph "MPI Runtime"
        ompi_init["ompi_mpi_init"]
        ompi_rte["ompi_rte_* functions"]
        pmix_client["PMIx client"]
    end
    
    subgraph "Process Coordination"
        pmix_fence["PMIx_Fence"]
        pmix_publish["PMIx_Publish/Lookup"]
        pmix_connect["PMIx_Connect"]
        modex["Modex exchange"]
    end
    
    subgraph "MPI Operations"
        comm_create["ompi_comm_* functions"]
        proc_table["ompi_proc_t objects"]
        dpm["ompi_dpm_* functions"]
    end
    
    mpirun --> prrte
    prrte --> orted
    orted --> ompi_init
    
    ompi_init --> ompi_rte
    ompi_rte --> pmix_client
    
    pmix_client --> pmix_fence
    pmix_client --> pmix_publish
    pmix_client --> pmix_connect
    pmix_fence --> modex
    
    modex --> comm_create
    comm_create --> proc_table
    ompi_rte --> dpm
```

Key integration points include [ompi/runtime/ompi_rte.c:287-350]() for process name handling and [ompi/dpm/dpm.c:103-250]() for dynamic process management operations like `MPI_Comm_connect`.

Sources: [ompi/runtime/ompi_rte.c:55-100](), [ompi/dpm/dpm.c:103-250](), [config/ompi_setup_prrte.m4:1-50]()

## Fortran Bindings Architecture

Open MPI supports three levels of Fortran bindings with increasing functionality and type safety.

**Fortran Binding Layers**

```mermaid
graph TB
    subgraph "Fortran Standards Support"
        mpif_h_std["mpif.h<br/>Fortran 77/90"]
        use_mpi_std["use mpi<br/>Fortran 90+"]
        use_f08_std["use mpi_f08<br/>Fortran 2008+"]
    end
    
    subgraph "Generated Interfaces"
        mpif_h_gen["mpif-*.h files"]
        ignore_tkr["mpi-ignore-tkr-interfaces.h"]
        f08_gen["mpi-f08-interfaces.h"]
    end
    
    subgraph "C Wrapper Functions"
        mpif_wrappers["*_f.c functions"]
        f08_wrappers["*_f08.F90 functions"]
        sizeof_support["MPI_SIZEOF support"]
    end
    
    subgraph "Build Configuration"
        fortran_setup["ompi_setup_mpi_fortran"]
        compiler_check["FC compiler detection"]
        feature_check["Fortran feature tests"]
    end
    
    mpif_h_std --> mpif_h_gen
    use_mpi_std --> ignore_tkr
    use_f08_std --> f08_gen
    
    mpif_h_gen --> mpif_wrappers
    ignore_tkr --> mpif_wrappers
    f08_gen --> f08_wrappers
    
    mpif_wrappers --> sizeof_support
    f08_wrappers --> sizeof_support
    
    fortran_setup --> compiler_check
    compiler_check --> feature_check
    feature_check --> mpif_h_gen
    feature_check --> ignore_tkr
    feature_check --> f08_gen
```

The configuration system [config/ompi_setup_mpi_fortran.m4:32-200]() detects Fortran compiler capabilities and determines which binding levels to build. The actual interfaces are generated during the build process using Python scripts like [ompi/mpi/fortran/base/gen-mpi-sizeof.py]().

Sources: [config/ompi_setup_mpi_fortran.m4:32-200](), [ompi/mpi/fortran/use-mpi-f08/Makefile.am:52-100](), [ompi/mpi/fortran/mpif-h/Makefile.am:67-150]()

## Build System Architecture

Open MPI uses an Autotools-based build system with extensive M4 macros for feature detection and configuration.

**Build Configuration Flow**

```mermaid
graph TB
    subgraph "Configuration Sources"
        configure_ac["configure.ac"]
        m4_macros["config/*.m4 files"]
        version_file["VERSION"]
    end
    
    subgraph "Compiler Detection"
        cc_setup["opal_setup_cc.m4"]
        cxx_setup["ompi_setup_cxx.m4"] 
        fc_setup["ompi_setup_fc.m4"]
        fortran_setup["ompi_setup_mpi_fortran.m4"]
    end
    
    subgraph "Component Configuration"
        mca_config["MCA framework config"]
        prrte_config["ompi_setup_prrte.m4"]
        pmix_config["opal_config_pmix.m4"]
        hwloc_config["opal_config_hwloc.m4"]
    end
    
    subgraph "Generated Outputs"
        config_h["ompi_config.h"]
        makefiles["Makefile.am → Makefile"]
        wrappers["mpicc, mpifort scripts"]
        headers["mpi.h, mpif.h"]
    end
    
    configure_ac --> m4_macros
    m4_macros --> cc_setup
    m4_macros --> cxx_setup
    m4_macros --> fc_setup
    m4_macros --> fortran_setup
    
    m4_macros --> mca_config
    m4_macros --> prrte_config
    m4_macros --> pmix_config
    m4_macros --> hwloc_config
    
    cc_setup --> config_h
    fortran_setup --> config_h
    mca_config --> makefiles
    prrte_config --> wrappers
    pmix_config --> headers
```

The configuration system handles complex interdependencies between compilers, external libraries, and optional features. Key configuration files include [config/ompi_configure_options.m4:30-100]() for MPI-specific options and [config/opal_setup_cc.m4:160-200]() for C compiler setup.

Sources: [config/ompi_configure_options.m4:30-100](), [config/opal_setup_cc.m4:160-200](), [config/ompi_setup_prrte.m4:40-100](), [ompi/include/Makefile.am:25-100]()

---

# Page: Build System Overview

# Build System Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VERSION](VERSION)
- [config/c_weak_symbols.m4](config/c_weak_symbols.m4)
- [config/ompi_ext.m4](config/ompi_ext.m4)
- [config/opal_config_subdir.m4](config/opal_config_subdir.m4)
- [config/opal_config_subdir_args.m4](config/opal_config_subdir_args.m4)
- [config/opal_configure_options.m4](config/opal_configure_options.m4)
- [config/opal_functions.m4](config/opal_functions.m4)
- [config/opal_mca.m4](config/opal_mca.m4)
- [config/opal_set_lib_name.m4](config/opal_set_lib_name.m4)
- [config/opal_setup_wrappers.m4](config/opal_setup_wrappers.m4)
- [config/oshmem_config_files.m4](config/oshmem_config_files.m4)
- [config/oshmem_configure_options.m4](config/oshmem_configure_options.m4)
- [config/oshmem_setup_profiling.m4](config/oshmem_setup_profiling.m4)
- [configure.ac](configure.ac)
- [contrib/dist/linux/openmpi-switcher-modulefile.spec](contrib/dist/linux/openmpi-switcher-modulefile.spec)
- [contrib/dist/make_dist_tarball](contrib/dist/make_dist_tarball)
- [docs/requirements.txt](docs/requirements.txt)
- [ompi/mpiext/Makefile.am](ompi/mpiext/Makefile.am)
- [ompi/mpiext/affinity/configure.m4](ompi/mpiext/affinity/configure.m4)
- [ompi/mpiext/example/Makefile.am](ompi/mpiext/example/Makefile.am)
- [ompi/mpiext/example/c/progress.c](ompi/mpiext/example/c/progress.c)
- [ompi/mpiext/example/configure.m4](ompi/mpiext/example/configure.m4)
- [ompi/mpiext/mpiext.h](ompi/mpiext/mpiext.h)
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



## Purpose and Scope

This document provides an overview of Open MPI's autotools-based build system and its major components. The build system is responsible for configuring the software for different platforms, detecting dependencies, generating wrapper compilers, and managing the complex modular component architecture.

For detailed information about the Modular Component Architecture (MCA) framework configuration, see [Modular Component Architecture](#8.1). For specifics about compiler detection and Fortran bindings, see [Compiler Detection and Fortran Bindings](#2.2). For wrapper compiler implementation details, see [Wrapper Compilers](#2.3).

## Autotools Foundation

Open MPI uses the GNU Autotools suite as its build system foundation, consisting of Autoconf for configuration script generation, Automake for Makefile generation, and Libtool for portable library building.

### Build Tool Requirements

The build system requires specific minimum versions of build tools, as defined in the VERSION file:

```
automake_min_version=1.13.4
autoconf_min_version=2.69.0
libtool_min_version=2.4.2
flex_min_version=2.5.4
python_min_version=3.6
```

These requirements are enforced during the distribution tarball creation process by `contrib/dist/make_dist_tarball`, which validates tool versions before proceeding with the build.

**Build System Architecture**

```mermaid
graph TB
    subgraph "Source Files"
        VERSION["VERSION"]
        ConfigureAC["configure.ac"]
        M4Macros["config/*.m4"]
        MakefileAM["*/Makefile.am"]
    end
    
    subgraph "Autotools Processing"
        AutogenPL["autogen.pl"]
        Autoconf["autoconf"]
        Automake["automake"]
        Libtool["libtool"]
    end
    
    subgraph "Generated Files"
        Configure["configure"]
        Makefiles["Makefile.in"]
        ConfigHeaders["*_config.h.in"]
    end
    
    subgraph "Build Artifacts"
        Libraries["libopen-pal.la<br/>libmpi.la<br/>liboshmem.la"]
        Wrappers["mpicc, mpifort<br/>shmemcc, oshcc"]
        PkgConfig["*.pc files"]
    end
    
    VERSION --> AutogenPL
    ConfigureAC --> Autoconf
    M4Macros --> Autoconf
    MakefileAM --> Automake
    
    AutogenPL --> Configure
    Autoconf --> Configure
    Automake --> Makefiles
    Libtool --> Makefiles
    
    Configure --> ConfigHeaders
    Makefiles --> Libraries
    Makefiles --> Wrappers
    Makefiles --> PkgConfig
```

Sources: [configure.ac:1-200](), [contrib/dist/make_dist_tarball:1-100](), [VERSION:26-36]()

## Main Configuration Structure

The primary configuration logic resides in `configure.ac`, a substantial script exceeding 15,000 lines that orchestrates the entire build process.

### Configuration Phases

The configuration process follows a structured sequence:

1. **Initialization and Setup** - Version detection, platform identification, and basic environment setup
2. **Compiler Detection** - C, C++, and Fortran compiler identification and feature testing  
3. **Project Configuration** - Individual project setup for OPAL, OMPI, and OSHMEM
4. **Component Discovery** - MCA framework and component configuration
5. **Wrapper Generation** - Compiler wrapper and pkg-config file creation
6. **Final Assembly** - Library configuration and installation setup

**Configuration Flow**

```mermaid
graph TD
    Start["configure script start"]
    
    subgraph "Phase 1: Initialization"
        VersionSetup["OPAL_GET_VERSION<br/>VERSION file processing"]
        PlatformDetect["AC_CANONICAL_HOST<br/>Platform detection"]
        BasicSetup["OPAL_BASIC_SETUP<br/>Environment setup"]
    end
    
    subgraph "Phase 2: Compiler Detection"
        CompilerSetup["OPAL_SETUP_CC<br/>OMPI_SETUP_CXX<br/>OMPI_SETUP_MPI_FORTRAN"]
        FeatureTest["Type checking<br/>Function detection"]
    end
    
    subgraph "Phase 3: Project Configuration"
        OPALConfig["OPAL_CONFIGURE_OPTIONS"]
        OMPIConfig["OMPI_CONFIGURE_OPTIONS"]
        OSHMEMConfig["OSHMEM_CONFIGURE_OPTIONS"]
    end
    
    subgraph "Phase 4: Component System"
        MCASetup["OPAL_MCA<br/>Component discovery"]
        ExtSetup["OMPI_EXT<br/>Extension configuration"]
    end
    
    subgraph "Phase 5: Wrapper Generation"
        WrapperSetup["OPAL_SETUP_WRAPPER_INIT<br/>OPAL_SETUP_WRAPPER_FINAL"]
    end
    
    Start --> VersionSetup
    VersionSetup --> PlatformDetect
    PlatformDetect --> BasicSetup
    BasicSetup --> CompilerSetup
    CompilerSetup --> FeatureTest
    FeatureTest --> OPALConfig
    OPALConfig --> OMPIConfig
    OMPIConfig --> OSHMEMConfig
    OSHMEMConfig --> MCASetup
    MCASetup --> ExtSetup
    ExtSetup --> WrapperSetup
```

Sources: [configure.ac:42-100](), [configure.ac:360-400](), [configure.ac:275-330]()

## Project Configuration System

Open MPI supports three distinct but interrelated projects: OPAL (Open Portable Access Layer), OMPI (Open MPI), and OSHMEM (OpenSHMEM). Each project has its own configuration options and can be enabled or disabled independently.

### Project Hierarchy

The projects have a dependency hierarchy where OMPI depends on OPAL, and OSHMEM depends on both OMPI and OPAL. This relationship is reflected in the configuration order and library linking.

**Project Configuration Architecture**

```mermaid
graph TB
    subgraph "Configuration Files"
        OPALOpts["config/opal_configure_options.m4<br/>OPAL_CONFIGURE_OPTIONS"]
        OMPIOpts["OMPI_CONFIGURE_OPTIONS<br/>(in configure.ac)"]
        OSHMEMOpts["config/oshmem_configure_options.m4<br/>OSHMEM_CONFIGURE_OPTIONS"]
    end
    
    subgraph "Project Controls"
        OPALProj["project_opal<br/>(always enabled)"]
        OMPIProj["project_ompi<br/>--enable-mpi"]
        OSHMEMProj["project_oshmem<br/>--enable-oshmem"]
    end
    
    subgraph "Generated Libraries"
        OPALLib["libopen-pal.la<br/>OPAL_LIB_NAME"]
        OMPILib["libmpi.la<br/>OMPI_LIBMPI_NAME"]
        OSHMEMLib["liboshmem.la"]
    end
    
    subgraph "Configuration Conditionals"
        OPALCond["m4_ifdef project_opal"]
        OMPICond["m4_ifdef project_ompi"]
        OSHMEMCond["m4_ifdef project_oshmem"]
    end
    
    OPALOpts --> OPALProj
    OMPIOpts --> OMPIProj
    OSHMEMOpts --> OSHMEMProj
    
    OPALProj --> OPALLib
    OMPIProj --> OMPILib
    OSHMEMProj --> OSHMEMLib
    
    OPALCond --> OPALLib
    OMPICond --> OMPILib
    OSHMEMCond --> OSHMEMLib
    
    OMPILib --> OPALLib
    OSHMEMLib --> OMPILib
    OSHMEMLib --> OPALLib
```

### Project-Specific Features

Each project provides specific configuration options:

- **OPAL**: Core functionality, memory debugging, developer options, IPv6 support
- **OMPI**: MPI-specific features, Fortran bindings, Java bindings, profiling interface
- **OSHMEM**: OpenSHMEM implementation, compatibility modes, parameter checking

Sources: [config/opal_configure_options.m4:34-100](), [configure.ac:280-330](), [config/oshmem_configure_options.m4:18-80]()

## Wrapper Compiler Generation

The build system generates wrapper compilers (`mpicc`, `mpifort`, `shmemcc`, etc.) that simplify compilation and linking of MPI and OpenSHMEM applications by automatically including the correct flags and libraries.

### Wrapper Configuration Process

The wrapper compiler configuration occurs in two phases managed by `OPAL_SETUP_WRAPPER_INIT` and `OPAL_SETUP_WRAPPER_FINAL` macros:

1. **Initialization Phase**: Collects user-specified flags and validates wrapper options
2. **Finalization Phase**: Assembles final wrapper configurations after all component information is available

**Wrapper Compiler Generation**

```mermaid
graph TD
    subgraph "Configuration Input"
        UserFlags["--with-wrapper-cflags<br/>--with-wrapper-ldflags<br/>--with-wrapper-libs"]
        CompilerVars["WRAPPER_CC<br/>wrapper_extra_*"]
        ComponentFlags["*_mca_wrapper_extra_*<br/>from MCA components"]
    end
    
    subgraph "Processing"
        WrapperInit["OPAL_SETUP_WRAPPER_INIT<br/>Collect and validate options"]
        WrapperFinal["OPAL_SETUP_WRAPPER_FINAL<br/>Assemble final configuration"]
        RPATHSetup["OPAL_SETUP_RPATH<br/>Runtime library path setup"]
    end
    
    subgraph "Generated Files"
        WrapperData["*-wrapper-data.txt<br/>Configuration data files"]
        PkgConfigFiles["*.pc<br/>pkg-config files"]
        WrapperBinary["opal_wrapper<br/>Generic wrapper executable"]
    end
    
    subgraph "Installed Wrappers"
        MPIWrappers["mpicc -> opal_wrapper<br/>mpifort -> opal_wrapper"]
        OSHMEMWrappers["shmemcc -> opal_wrapper<br/>oshcc -> opal_wrapper"]
    end
    
    UserFlags --> WrapperInit
    CompilerVars --> WrapperInit
    ComponentFlags --> WrapperFinal
    
    WrapperInit --> WrapperFinal
    WrapperFinal --> RPATHSetup
    
    RPATHSetup --> WrapperData
    WrapperFinal --> PkgConfigFiles
    WrapperData --> WrapperBinary
    
    WrapperBinary --> MPIWrappers
    WrapperBinary --> OSHMEMWrappers
```

### Wrapper Data Files

Each wrapper compiler has an associated data file containing its configuration:

| Wrapper | Data File | Purpose |
|---------|-----------|---------|
| `mpicc` | `mpicc-wrapper-data.txt` | C compiler wrapper configuration |
| `mpifort` | `mpifort-wrapper-data.txt` | Fortran compiler wrapper configuration |
| `shmemcc` | `shmemcc-wrapper-data.txt` | OpenSHMEM C wrapper configuration |

Sources: [config/opal_setup_wrappers.m4:54-180](), [config/opal_setup_wrappers.m4:386-600](), [ompi/tools/wrappers/Makefile.am:92-100]()

## Component and Extension Integration

The build system integrates with Open MPI's Modular Component Architecture (MCA) and extension system through specialized M4 macros that discover, configure, and integrate components and extensions.

### MCA Integration

The `OPAL_MCA` macro orchestrates component discovery and configuration across all MCA frameworks. It processes component lists generated by `autogen.pl` and configures each component based on user selections and system capabilities.

### Extension System

The `OMPI_EXT` macro manages MPI extensions, which provide additional functionality beyond the core MPI standard. Extensions can provide C, Fortran, and module bindings.

**Component and Extension Configuration**

```mermaid
graph LR
    subgraph "Discovery Phase"
        AutogenPL["autogen.pl<br/>Generate component lists"]
        ComponentLists["mca_*_framework_list<br/>mca_*_*_component_list"]
    end
    
    subgraph "Configuration Phase"
        MCAMacro["OPAL_MCA<br/>Component configuration"]
        ExtMacro["OMPI_EXT<br/>Extension configuration"]
        ComponentConfig["Individual component<br/>configure.m4 files"]
    end
    
    subgraph "Integration Phase"
        StaticLibs["Static component libraries"]
        DSOLibs["Dynamic component libraries"]
        ExtHeaders["Extension header files<br/>mpi-ext.h, mpif-ext.h"]
    end
    
    AutogenPL --> ComponentLists
    ComponentLists --> MCAMacro
    ComponentLists --> ExtMacro
    
    MCAMacro --> ComponentConfig
    ExtMacro --> ComponentConfig
    
    ComponentConfig --> StaticLibs
    ComponentConfig --> DSOLibs
    ComponentConfig --> ExtHeaders
```

Sources: [config/opal_mca.m4:42-252](), [config/ompi_ext.m4:33-82](), [ompi/mpiext/example/configure.m4:14-32]()

## Version and Distribution Management

The build system manages version information and distribution creation through centralized version control and automated distribution building.

### Version Management

All version information is centralized in the `VERSION` file, which contains:
- Major, minor, and release version numbers
- Dependency version requirements
- Shared library version numbers
- Release metadata

### Distribution Building

The `make_dist_tarball` script automates the creation of distribution tarballs with version validation, tool checking, and automated tarball generation with proper version tagging.

**Version and Distribution Flow**

```mermaid
graph TD
    subgraph "Version Sources"
        VersionFile["VERSION file<br/>Central version definitions"]
        GitTags["Git repository<br/>git describe --tags"]
        ConfigureArgs["Configure-time options<br/>--with-package-string"]
    end
    
    subgraph "Version Processing"
        GetVersion["config/opal_get_version.m4<br/>OPAL_GET_VERSION"]
        SaveVersion["OPAL_SAVE_VERSION<br/>Version header generation"]
    end
    
    subgraph "Distribution Tools"
        MakeDistTarball["contrib/dist/make_dist_tarball<br/>Distribution automation"]
        ToolValidation["check_gnu_version<br/>Tool version validation"]
    end
    
    subgraph "Generated Artifacts"
        VersionHeaders["*/include/*/version.h<br/>Version definitions"]
        ConfigureScript["configure<br/>Version-aware configuration"]
        DistTarballs["openmpi-*.tar.*<br/>Distribution packages"]
    end
    
    VersionFile --> GetVersion
    GitTags --> GetVersion
    ConfigureArgs --> GetVersion
    
    GetVersion --> SaveVersion
    SaveVersion --> VersionHeaders
    
    MakeDistTarball --> ToolValidation
    ToolValidation --> ConfigureScript
    ConfigureScript --> DistTarballs
```

Sources: [VERSION:1-67](), [contrib/dist/make_dist_tarball:319-450](), [config/opal_get_version.m4]()

---

# Page: Configuration and Build System

# Configuration and Build System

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



## Purpose and Scope

This document covers Open MPI's configuration and build system, which is responsible for detecting system capabilities, configuring components, and generating the necessary build files. The system is based on the GNU Autotools (Autoconf, Automake, Libtool) and uses an extensive collection of M4 macros to handle the complexity of supporting multiple programming languages, network transports, and system architectures.

For information about the runtime initialization and component loading, see the Runtime Environment documentation. For details about the Modular Component Architecture (MCA) framework discovery and selection, see the Low-Level Systems documentation.

## Overview

Open MPI's build system serves as the foundation that enables the entire project to be portable across diverse HPC environments. The configuration process detects system capabilities, external dependencies, and user preferences to generate appropriate build configurations for the MPI library, OpenSHMEM implementation, and associated tools.

## Configuration Flow and Architecture

### Main Configuration Entry Point

The configuration process begins with `configure.ac`, which orchestrates the entire build system setup through a series of M4 macro invocations.

```mermaid
graph TD
    Start["./configure"] --> ConfigureAC["configure.ac"]
    ConfigureAC --> LoadVersion["Load VERSION file"]
    ConfigureAC --> AutogenItems["Load autogen_found_items.m4"]
    ConfigureAC --> BasicSetup["OPAL_BASIC_SETUP"]
    
    BasicSetup --> CompilerSetup["Compiler Detection"]
    BasicSetup --> ProjectOptions["Project Configuration"]
    BasicSetup --> MCASetup["MCA Framework Setup"]
    BasicSetup --> WrapperSetup["Wrapper Compiler Setup"]
    
    CompilerSetup --> GenerateFiles["Generate Build Files"]
    ProjectOptions --> GenerateFiles
    MCASetup --> GenerateFiles
    WrapperSetup --> GenerateFiles
    
    GenerateFiles --> Headers["mpi.h, shmem.h"]
    GenerateFiles --> Makefiles["Makefile generation"]
    GenerateFiles --> WrapperData["Wrapper data files"]
```

**Sources:** [configure.ac:1-100](), [configure.ac:40-50](), [VERSION:1-122]()

### Project Structure and Dependencies

The build system manages three main projects with hierarchical dependencies:

```mermaid
graph TB
    subgraph "Project Layer Dependencies"
        OMPI["OMPI (MPI Implementation)"]
        OSHMEM["OSHMEM (OpenSHMEM)"]
        OPAL["OPAL (Portable Access Layer)"]
    end
    
    subgraph "External Dependencies"
        PRRTE["PRRTE Process Management"]
        PMIx["PMIx Process Management Interface"]
        HWLOC["HWLOC Hardware Locality"]
        UCX["UCX Unified Communication X"]
        OFI["OFI/Libfabric"]
    end
    
    OMPI --> OPAL
    OSHMEM --> OPAL
    OPAL --> PRRTE
    OPAL --> PMIx
    OPAL --> HWLOC
    
    OMPI -.-> UCX
    OMPI -.-> OFI
    OSHMEM -.-> UCX
```

**Sources:** [configure.ac:313-317](), [configure.ac:320-327](), [VERSION:26-31]()

## Compiler Detection and Language Support

### C Compiler Requirements

Open MPI requires a C11-compliant compiler and performs extensive feature detection to ensure compatibility:

```mermaid
graph LR
    subgraph "C Compiler Setup"
        CCDetect["AC_PROG_CC"] --> FeatureTest["C11 Feature Testing"]
        FeatureTest --> ThreadLocal["_Thread_local support"]
        FeatureTest --> Atomics["C11 atomics support"]
        FeatureTest --> Generic["_Generic keyword"]
        FeatureTest --> StaticAssert["_Static_assert"]
    end
    
    subgraph "Compiler Flags"
        FeatureTest --> PickyFlags["Warning flags (-Wall, -Wundef)"]
        FeatureTest --> OptimFlags["Optimization flags (-O3)"]
        FeatureTest --> CoverageFlags["Coverage flags (--coverage)"]
    end
    
    ThreadLocal --> CompilerReady["Compiler Ready"]
    Atomics --> CompilerReady
    Generic --> CompilerReady
    StaticAssert --> CompilerReady
```

**Sources:** [config/opal_setup_cc.m4:160-398](), [configure.ac:375-376](), [config/opal_setup_cc.m4:45-122]()

### Fortran Compiler Configuration

The Fortran compiler setup is particularly complex, supporting multiple binding levels from `mpif.h` to modern `mpi_f08` modules:

```mermaid
graph TD
    subgraph "Fortran Binding Levels"
        NoFortran["OMPI_FORTRAN_NO_BINDINGS=0"]
        MPIFHLevel["OMPI_FORTRAN_MPIFH_BINDINGS=1"]
        USEMPILevel["OMPI_FORTRAN_USEMPI_BINDINGS=2"]
        USEMPIF08Level["OMPI_FORTRAN_USEMPIF08_BINDINGS=3"]
    end
    
    subgraph "Feature Requirements"
        IgnoreTKR["Ignore TKR support"]
        BindC["BIND(C) support"]
        ISOBinding["ISO_C_BINDING"]
        OptionalArgs["Optional arguments"]
        Procedures["PROCEDURE support"]
    end
    
    MPIFHLevel --> IgnoreTKR
    USEMPILevel --> IgnoreTKR
    USEMPILevel --> ISOBinding
    USEMPIF08Level --> BindC
    USEMPIF08Level --> OptionalArgs
    USEMPIF08Level --> Procedures
```

**Sources:** [config/ompi_setup_mpi_fortran.m4:110-124](), [config/ompi_setup_mpi_fortran.m4:400-437](), [config/ompi_setup_mpi_fortran.m4:454-551]()

### C++ Compiler Support

C++ support is optional and primarily used for the wrapper compilers rather than internal Open MPI code:

**Sources:** [config/ompi_setup_cxx.m4:63-95](), [configure.ac:593-594]()

## Project Configuration Options

### MPI Layer Configuration

The MPI layer provides numerous configuration options to control functionality and compatibility:

```mermaid
graph TB
    subgraph "MPI Configuration Options"
        MPIEnable["--enable-mpi/--disable-mpi"]
        MPIWarnings["--enable-mpi-interface-warning"]
        SparseGroups["--enable-sparse-groups"]
        Peruse["--enable-peruse"]
        ParamCheck["--with-mpi-param-check"]
        OMPIO["--enable-io-ompio"]
    end
    
    subgraph "Fortran Options"
        FortranLevel["--enable-mpi-fortran=level"]
        FortranModuleDir["--with-mpi-moduledir"]
        DeprecateMPIFH["--enable-deprecate-mpif-h"]
    end
    
    subgraph "Compatibility"
        MPI1Compat["--enable-mpi1-compatibility"]
        GrequestExt["--enable-grequest-extensions"]
    end
```

**Sources:** [config/ompi_configure_options.m4:30-261](), [config/ompi_configure_options.m4:104-167](), [config/ompi_configure_options.m4:179-208]()

### OpenSHMEM Configuration

OpenSHMEM configuration handles platform restrictions and compatibility modes:

```mermaid
graph LR
    subgraph "OSHMEM Options"
        OSHMEMEnable["--enable-oshmem (Linux only)"]
        OSHMEMCompat["--enable-oshmem-compat"]
        OSHMEMParam["--with-oshmem-param-check"]
        OSHMEMProfile["--enable-oshmem-profile"]
        OSHMEMFortran["--enable-oshmem-fortran"]
    end
    
    OSHMEMEnable --> PlatformCheck["Linux platform check"]
    OSHMEMFortran --> FortranDep["Depends on OMPI Fortran"]
    OSHMEMProfile --> WeakSymbols["Requires weak symbol support"]
```

**Sources:** [config/oshmem_configure_options.m4:18-154](), [config/oshmem_configure_options.m4:27-55](), [config/oshmem_configure_options.m4:126-147]()

## Wrapper Compiler System

Open MPI generates wrapper compilers (`mpicc`, `mpifort`, `oshcc`, etc.) that simplify building MPI applications by automatically including the correct flags and libraries.

### Wrapper Architecture

```mermaid
graph TB
    subgraph "Wrapper Generation"
        ConfigData["Wrapper configuration data"]
        OPALWrapper["opal_wrapper executable"]
        Symlinks["Symbolic links (mpicc, mpifort, etc.)"]
    end
    
    subgraph "Data Files"
        MPICCData["mpicc-wrapper-data.txt"]
        MPIFortData["mpifort-wrapper-data.txt"] 
        MPICXXData["mpic++-wrapper-data.txt"]
        OSHCCData["shmemcc-wrapper-data.txt"]
    end
    
    subgraph "PKG-Config Files"
        OMPIPC["ompi.pc, ompi-c.pc"]
        OMPIFortPC["ompi-fort.pc"]
        OSHPC["oshmem.pc, oshmem-c.pc"]
    end
    
    ConfigData --> MPICCData
    ConfigData --> MPIFortData
    ConfigData --> MPICXXData
    ConfigData --> OSHCCData
    
    OPALWrapper --> Symlinks
    MPICCData --> Symlinks
```

**Sources:** [ompi/tools/wrappers/Makefile.am:86-166](), [oshmem/tools/wrappers/Makefile.am:15-100](), [opal/tools/wrappers/Makefile.am:27-49]()

### Wrapper Implementation Details

The wrapper system uses `opal_wrapper` as the common backend that reads configuration data files to determine the appropriate flags and libraries for each compiler type:

**Sources:** [ompi/tools/wrappers/Makefile.am:92-100](), [oshmem/tools/wrappers/Makefile.am:20-24](), [opal/tools/wrappers/Makefile.am:48-49]()

## External Dependency Detection

The build system includes sophisticated detection mechanisms for various external libraries and frameworks that Open MPI can leverage:

```mermaid
graph TB
    subgraph "Process Management"
        PRRTEDetect["ompi_setup_prrte.m4"]
        PMIxDetect["opal_config_pmix.m4"] 
    end
    
    subgraph "Network Transports"
        UCXDetect["ompi_check_ucx.m4"]
        OFIDetect["opal_check_ofi.m4"]
    end
    
    subgraph "System Services"
        HWLOCDetect["opal_config_hwloc.m4"]
        EventDetect["Event library detection"]
    end
    
    subgraph "Version Requirements"
        VersionFile["VERSION file constraints"]
    end
    
    VersionFile --> PRRTEDetect
    VersionFile --> PMIxDetect
    VersionFile --> UCXDetect
    VersionFile --> HWLOCDetect
```

**Sources:** [configure.ac:1160-1170](), [VERSION:26-36]()

## Build System Output Generation

The configuration process culminates in generating various output files that drive the actual compilation:

### Generated Headers

Key header files are generated from templates with configuration-specific values:

```mermaid
graph LR
    subgraph "Header Generation"
        MPIHIn["ompi/include/mpi.h.in"] --> MPIH["mpi.h"]
        SHMEMHIn["oshmem/include/shmem.h.in"] --> SHMEMH["shmem.h"]
        OPALConfig["opal_config.h"] --> ConfigDefs["Configuration definitions"]
    end
    
    subgraph "Fortran Interface"
        MPIFHIn["mpif.h.in"] --> MPIFH["mpif.h"]
        USEMPIGen["USE MPI module generation"]
        USEMPIF08Gen["USE MPI_F08 module generation"]
    end
```

**Sources:** [configure.ac:192-196](), [ompi/include/mpif.h.in:1-66](), [configure.ac:228-259]()

### Configuration File Generation

The build system produces numerous configuration files that capture the build environment and user selections:

**Sources:** [config/oshmem_config_files.m4:17-35](), [ompi/tools/wrappers/Makefile.am:26-35](), [oshmem/tools/wrappers/Makefile.am:17-34]()

---

# Page: Autotools Configuration

# Autotools Configuration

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



## Purpose and Scope

This document covers Open MPI's autotools-based build configuration system, which is responsible for detecting the build environment, configuring components, and generating the necessary build files. The system uses GNU Autoconf, Automake, and Libtool to create a portable build system that can adapt to different platforms, compilers, and available libraries.

For information about the runtime environment setup after compilation, see the Runtime Environment section. For details about the wrapper compilers that are generated by this configuration process, see [Wrapper Compilers](#2.3).

## Configuration System Architecture

Open MPI's autotools configuration system is built around a hierarchical structure of M4 macros and configuration files that handle different aspects of the build process.

### Main Configuration Flow

```mermaid
graph TB
    autogen["autogen.pl"]
    configure_ac["configure.ac"]
    version["VERSION"]
    m4_macros["M4 Macros<br/>(config/*.m4)"]
    
    subgraph "Core Configuration"
        init["Initialization<br/>OPAL_CONFIGURE_SETUP"]
        compilers["Compiler Detection<br/>OPAL_SETUP_CC<br/>OMPI_SETUP_CXX<br/>OMPI_SETUP_FC"]
        options["Configure Options<br/>OMPI_CONFIGURE_OPTIONS<br/>OSHMEM_CONFIGURE_OPTIONS"]
        mca["MCA Discovery<br/>OPAL_MCA"]
        deps["Dependencies<br/>PMIx, PRRTE, hwloc"]
    end
    
    subgraph "Generated Outputs"
        config_h["opal_config.h<br/>mpi.h<br/>shmem.h"]
        makefiles["Makefiles"]
        wrappers["Wrapper Data Files<br/>mpicc-wrapper-data.txt"]
        pkgconfig["pkg-config Files<br/>ompi.pc"]
    end
    
    autogen --> configure_ac
    version --> configure_ac
    m4_macros --> configure_ac
    configure_ac --> init
    init --> compilers
    compilers --> options
    options --> mca
    mca --> deps
    deps --> config_h
    deps --> makefiles
    deps --> wrappers
    deps --> pkgconfig
```

Sources: [configure.ac:1-2000](), [config/opal_setup_cc.m4:1-430](), [config/ompi_configure_options.m4:1-261]()

### M4 Macro Organization

The configuration system is organized into several categories of M4 macros, each handling specific aspects of the build:

```mermaid
graph TB
    subgraph "Compiler Setup Macros"
        opal_setup_cc["OPAL_SETUP_CC<br/>opal_setup_cc.m4"]
        ompi_setup_cxx["OMPI_SETUP_CXX<br/>ompi_setup_cxx.m4"]
        ompi_setup_fc["OMPI_SETUP_FC<br/>ompi_setup_fc.m4"]
        ompi_setup_fortran["OMPI_SETUP_MPI_FORTRAN<br/>ompi_setup_mpi_fortran.m4"]
    end
    
    subgraph "Project Configuration"
        ompi_options["OMPI_CONFIGURE_OPTIONS<br/>ompi_configure_options.m4"]
        oshmem_options["OSHMEM_CONFIGURE_OPTIONS<br/>oshmem_configure_options.m4"]
        opal_options["OPAL_CONFIGURE_OPTIONS<br/>opal_configure_options.m4"]
    end
    
    subgraph "Feature Detection"
        c_weak["OPAL_C_WEAK_SYMBOLS<br/>c_weak_symbols.m4"]
        storage_size["OMPI_FORTRAN_CHECK_STORAGE_SIZE<br/>ompi_fortran_check_storage_size.m4"]
        warning_check["OMPI_FORTRAN_CHECK_WARNING<br/>ompi_fortran_check_warning.m4"]
    end
    
    subgraph "Library Management"
        lib_name["OPAL_SET_LIB_NAME<br/>opal_set_lib_name.m4"]
        cflags_check["_OPAL_CHECK_SPECIFIC_CFLAGS<br/>opal_check_cflags.m4"]
    end
    
    configure_ac --> opal_setup_cc
    configure_ac --> ompi_setup_cxx
    configure_ac --> ompi_setup_fc
    configure_ac --> ompi_options
    configure_ac --> oshmem_options
```

Sources: [config/opal_setup_cc.m4:160-429](), [config/ompi_setup_cxx.m4:69-96](), [config/ompi_setup_fc.m4:229-400](), [config/ompi_configure_options.m4:30-260]()

## Key Configuration Components

### Version and Dependency Management

The [VERSION:1-122]() file serves as the central registry for version information and minimum dependency requirements:

| Component | Purpose | Example Values |
|-----------|---------|----------------|
| `major`, `minor`, `release` | Core version numbers | `5`, `1`, `0` |
| `pmix_min_version` | Minimum PMIx version | `4.2.0` |
| `prte_min_version` | Minimum PRRTE version | `3.0.0` |
| `hwloc_min_version` | Minimum hwloc version | `2.1.0` |
| `python_min_version` | Minimum Python version | `3.6` |

Sources: [VERSION:18-36]()

### Compiler Detection System

The compiler detection system in Open MPI follows a three-stage process:

```mermaid
graph LR
    subgraph "C Compiler Detection"
        ac_prog_cc["AC_PROG_CC"]
        opal_setup_cc["OPAL_SETUP_CC"]
        c11_check["OPAL_PROG_CC_C11"]
        cc_features["Compiler Features<br/>__builtin_expect<br/>__builtin_prefetch"]
    end
    
    subgraph "C++ Compiler Detection"
        ac_prog_cxx["AC_PROG_CXX"]
        ompi_setup_cxx["OMPI_SETUP_CXX"]
        link_compat["C/C++ Link Compatibility"]
    end
    
    subgraph "Fortran Compiler Detection"
        ac_prog_fc["AC_PROG_FC"]
        ompi_setup_fc["OMPI_SETUP_FC"]
        fortran_features["Fortran Features<br/>ISO_FORTRAN_ENV<br/>STORAGE_SIZE<br/>BIND(C)"]
    end
    
    ac_prog_cc --> opal_setup_cc
    opal_setup_cc --> c11_check
    c11_check --> cc_features
    
    ac_prog_cxx --> ompi_setup_cxx
    ompi_setup_cxx --> link_compat
    
    ac_prog_fc --> ompi_setup_fc
    ompi_setup_fc --> fortran_features
```

Sources: [config/opal_setup_cc.m4:164-398](), [config/ompi_setup_cxx.m4:69-95](), [config/ompi_setup_fc.m4:229-398]()

### Fortran Binding Configuration

The Fortran MPI bindings configuration is one of the most complex parts of the system, handling multiple binding levels:

```mermaid
graph TB
    fortran_setup["OMPI_SETUP_MPI_FORTRAN"]
    
    subgraph "Binding Levels"
        no_bindings["OMPI_FORTRAN_NO_BINDINGS<br/>Value: 0"]
        mpifh["OMPI_FORTRAN_MPIFH_BINDINGS<br/>Value: 1<br/>mpif.h support"]
        usempi["OMPI_FORTRAN_USEMPI_BINDINGS<br/>Value: 2<br/>use mpi module"]
        usempif08["OMPI_FORTRAN_USEMPIF08_BINDINGS<br/>Value: 3<br/>use mpi_f08 module"]
    end
    
    subgraph "Feature Detection"
        interface_check["OMPI_FORTRAN_CHECK_INTERFACE"]
        iso_fortran_env["OMPI_FORTRAN_CHECK_ISO_FORTRAN_ENV"]
        storage_size["OMPI_FORTRAN_CHECK_STORAGE_SIZE"]
        bind_c["OMPI_FORTRAN_CHECK_BIND_C"]
    end
    
    fortran_setup --> no_bindings
    fortran_setup --> mpifh
    fortran_setup --> usempi
    fortran_setup --> usempif08
    
    fortran_setup --> interface_check
    fortran_setup --> iso_fortran_env
    fortran_setup --> storage_size
    fortran_setup --> bind_c
```

Sources: [config/ompi_setup_mpi_fortran.m4:32-650](), [config/ompi_fortran_check_storage_size.m4:28-118]()

### Configure Options Processing

The system processes different categories of configuration options:

```mermaid
graph LR
    subgraph "MPI Options"
        mpi_disable["--disable-mpi"]
        mpi_fortran["--enable-mpi-fortran"]
        mpi_param_check["--with-mpi-param-check"]
        mpi_interface_warning["--enable-mpi-interface-warning"]
        sparse_groups["--enable-sparse-groups"]
        ompio["--disable-io-ompio"]
    end
    
    subgraph "OpenSHMEM Options"
        oshmem_enable["--enable-oshmem"]
        oshmem_compat["--enable-oshmem-compat"]
        oshmem_param_check["--with-oshmem-param-check"]
        oshmem_profile["--enable-oshmem-profile"]
        oshmem_fortran["--enable-oshmem-fortran"]
    end
    
    subgraph "Generated Variables"
        ompi_configure_options["OMPI_CONFIGURE_OPTIONS"]
        oshmem_configure_options["OSHMEM_CONFIGURE_OPTIONS"]
        am_conditionals["AM_CONDITIONAL Macros"]
        ac_defines["AC_DEFINE Values"]
    end
    
    mpi_disable --> ompi_configure_options
    mpi_fortran --> ompi_configure_options
    oshmem_enable --> oshmem_configure_options
    oshmem_fortran --> oshmem_configure_options
    
    ompi_configure_options --> am_conditionals
    oshmem_configure_options --> am_conditionals
    ompi_configure_options --> ac_defines
    oshmem_configure_options --> ac_defines
```

Sources: [config/ompi_configure_options.m4:30-260](), [config/oshmem_configure_options.m4:18-154]()

## Generated Outputs

### Configuration Headers

The configuration process generates several header files that define the build configuration:

| Header File | Purpose | Key Defines |
|-------------|---------|-------------|
| `opal/include/opal_config.h` | OPAL layer configuration | `OPAL_C_HAVE_BUILTIN_EXPECT`, `OPAL_HAVE_WEAK_SYMBOLS` |
| `ompi/include/mpi.h` | MPI API header | `MPI_VERSION`, `MPI_SUBVERSION` |
| `oshmem/include/shmem.h` | OpenSHMEM API header | `OSHMEM_MAJOR_VERSION`, `OSHMEM_SPEC_COMPAT` |

Sources: [configure.ac:192-196](), [configure.ac:228-259]()

### Wrapper Compiler Data Files

The configuration system generates data files for wrapper compilers:

```mermaid
graph TB
    subgraph "MPI Wrapper Data"
        mpicc_data["mpicc-wrapper-data.txt"]
        mpicxx_data["mpic++-wrapper-data.txt"]
        mpifort_data["mpifort-wrapper-data.txt"]
    end
    
    subgraph "OpenSHMEM Wrapper Data"
        shmemcc_data["shmemcc-wrapper-data.txt"]
        shmemc_data["shmemc++-wrapper-data.txt"]
        shmemfort_data["shmemfort-wrapper-data.txt"]
    end
    
    subgraph "Generated Symlinks"
        mpicxx_link["mpicxx → mpic++"]
        mpif77_link["mpif77 → mpifort"]
        mpif90_link["mpif90 → mpifort"]
        oshcc_link["oshcc → shmemcc"]
        oshfort_link["oshfort → shmemfort"]
    end
    
    configure_ac --> mpicc_data
    configure_ac --> mpicxx_data
    configure_ac --> mpifort_data
    configure_ac --> shmemcc_data
    configure_ac --> shmemc_data
    configure_ac --> shmemfort_data
```

Sources: [ompi/tools/wrappers/Makefile.am:92-126](), [oshmem/tools/wrappers/Makefile.am:20-98]()

### pkg-config Files

The system generates pkg-config files for different language bindings:

| File | Purpose | Variables |
|------|---------|-----------|
| `ompi.pc` | General MPI library | `OMPI_PC_LIBS`, `OMPI_PC_CFLAGS` |
| `ompi-c.pc` | C bindings | `OMPI_PC_LIBS`, `OMPI_PC_CFLAGS` |
| `ompi-cxx.pc` | C++ bindings | `OMPI_PC_LIBS`, `OMPI_PC_CXXFLAGS` |
| `ompi-fort.pc` | Fortran bindings | `OMPI_PC_FC_LIBS`, `OMPI_PC_FC_CFLAGS` |

Sources: [ompi/tools/wrappers/Makefile.am:26-35](), [oshmem/tools/wrappers/oshmem.pc.in:1-22]()

## Platform-Specific Handling

The configuration system includes extensive platform-specific logic:

```mermaid
graph LR
    subgraph "macOS Handling"
        macos_check["$host = *apple-darwin*"]
        deployment_target["MACOSX_DEPLOYMENT_TARGET"]
        commons_dylibs["-Wl,-commons,use_dylibs"]
        ld_classic["-Wl,-ld_classic"]
    end
    
    subgraph "Linux Handling"
        linux_oshmem["Linux-only OpenSHMEM"]
        gnu_source["_GNU_SOURCE definition"]
        weak_symbols["Weak symbol support"]
    end
    
    subgraph "Compiler-Specific"
        intel_compiler["Intel compiler checks"]
        gcc_version["GCC version requirements"]
        xl_compiler["IBM XL compiler"]
    end
    
    macos_check --> deployment_target
    deployment_target --> commons_dylibs
    commons_dylibs --> ld_classic
```

Sources: [configure.ac:358-364](), [config/ompi_setup_fc.m4:264-285](), [config/oshmem_configure_options.m4:32-55]()

---

# Page: Compiler Detection and Fortran Bindings

# Compiler Detection and Fortran Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/README.md](.ci/README.md)
- [.ci/mellanox/README.md](.ci/mellanox/README.md)
- [.ci/mellanox/azure-pipelines.yml](.ci/mellanox/azure-pipelines.yml)
- [.clang-format](.clang-format)
- [HACKING.md](HACKING.md)
- [README.md](README.md)
- [config/ompi_configure_options.m4](config/ompi_configure_options.m4)
- [config/ompi_fortran_check_storage_size.m4](config/ompi_fortran_check_storage_size.m4)
- [config/ompi_fortran_check_warning.m4](config/ompi_fortran_check_warning.m4)
- [config/ompi_setup_cxx.m4](config/ompi_setup_cxx.m4)
- [config/ompi_setup_fc.m4](config/ompi_setup_fc.m4)
- [config/ompi_setup_mpi_fortran.m4](config/ompi_setup_mpi_fortran.m4)
- [config/opal_check_cflags.m4](config/opal_check_cflags.m4)
- [config/opal_setup_cc.m4](config/opal_setup_cc.m4)
- [contrib/annual-maintenance/convert-to-git.txt](contrib/annual-maintenance/convert-to-git.txt)
- [contrib/build-mca-comps-outside-of-tree/README.md](contrib/build-mca-comps-outside-of-tree/README.md)
- [contrib/clang-format-ompi.sh](contrib/clang-format-ompi.sh)
- [docs/developers/gnu-autotools.rst](docs/developers/gnu-autotools.rst)
- [docs/developers/prerequisites.rst](docs/developers/prerequisites.rst)
- [docs/installing-open-mpi/supported-systems.rst](docs/installing-open-mpi/supported-systems.rst)
- [docs/man-openmpi/man3/MPI_Comm_rank.3.rst](docs/man-openmpi/man3/MPI_Comm_rank.3.rst)
- [docs/release-notes/changelog/v6.0.x.rst](docs/release-notes/changelog/v6.0.x.rst)
- [ompi/include/mpif.h.in](ompi/include/mpif.h.in)

</details>



This document covers Open MPI's compiler detection system and the sophisticated Fortran binding generation process that occurs during the configure phase. This system determines which compilers are available, what features they support, and generates the appropriate Fortran MPI interfaces based on compiler capabilities.

For information about the wrapper compilers that end users invoke (like `mpicc`, `mpifort`), see [Wrapper Compilers](#2.3). For details about the M4 macro system and overall autotools configuration, see [Autotools Configuration](#2.1).

## Overview Architecture

The compiler detection and Fortran binding system operates during the configure phase to establish the compilation environment and determine what level of Fortran MPI support can be provided.

```mermaid
graph TB
    subgraph "Configure Phase"
        AutogenPL["autogen.pl"]
        ConfigureAC["configure.ac"]
    end
    
    subgraph "Compiler Detection"
        OPAL_SETUP_CC["OPAL_SETUP_CC"]
        OMPI_SETUP_CXX["OMPI_SETUP_CXX"] 
        OMPI_SETUP_FC["OMPI_SETUP_FC"]
    end
    
    subgraph "Fortran Feature Detection"
        OMPI_SETUP_MPI_FORTRAN["OMPI_SETUP_MPI_FORTRAN"]
        TypeMapping["OMPI_FORTRAN_CHECK"]
        SymbolMangling["OMPI_FORTRAN_FIND_EXT_SYMBOL_CONVENTION"]
        ModernFeatures["BIND(C), ISO_C_BINDING checks"]
    end
    
    subgraph "Binding Levels"
        NoBindings["OMPI_FORTRAN_NO_BINDINGS=0"]
        MpifhBindings["OMPI_FORTRAN_MPIFH_BINDINGS=1"]
        UsempiBindings["OMPI_FORTRAN_USEMPI_BINDINGS=2"]
        Usempif08Bindings["OMPI_FORTRAN_USEMPIF08_BINDINGS=3"]
    end
    
    subgraph "Generated Output"
        ConfigHeaders["ompi_config.h, configure-fortran-output.h"]
        WrapperData["mpifort-wrapper-data.txt"]
        FortranLibs["libmpi_mpifh, libmpi_usempi_ignore_tkr, libmpi_usempif08"]
    end
    
    AutogenPL --> ConfigureAC
    ConfigureAC --> OPAL_SETUP_CC
    ConfigureAC --> OMPI_SETUP_CXX
    ConfigureAC --> OMPI_SETUP_FC
    
    OMPI_SETUP_FC --> OMPI_SETUP_MPI_FORTRAN
    OMPI_SETUP_MPI_FORTRAN --> TypeMapping
    OMPI_SETUP_MPI_FORTRAN --> SymbolMangling
    OMPI_SETUP_MPI_FORTRAN --> ModernFeatures
    
    ModernFeatures --> NoBindings
    ModernFeatures --> MpifhBindings
    ModernFeatures --> UsempiBindings
    ModernFeatures --> Usempif08Bindings
    
    UsempiBindings --> ConfigHeaders
    Usempif08Bindings --> WrapperData
    MpifhBindings --> FortranLibs
```

Sources: [config/ompi_setup_mpi_fortran.m4:32-100](), [config/opal_setup_cc.m4:164-398](), [config/ompi_setup_fc.m4:229-422]()

## C and C++ Compiler Detection

The C and C++ compiler detection establishes the foundation compilation environment and ensures compiler compatibility.

### C Compiler Setup Process

```mermaid
graph TB
    START["OPAL_SETUP_CC macro"]
    PROG_CC["AC_PROG_CC"]
    C11Check["OPAL_PROG_CC_C11"]
    VendorDetect["OPAL_C_COMPILER_VENDOR"]
    FeatureChecks["C11 feature detection"]
    FlagSetup["Compiler flags setup"]
    
    subgraph "C11 Features Required"
        ThreadLocal["_Thread_local"]
        AtomicVars["atomic variables"]
        AtomicKeyword["_Atomic keyword"]
        Generic["_Generic keyword"]
        StaticAssert["_Static_assert"]
    end
    
    START --> PROG_CC
    PROG_CC --> C11Check
    C11Check --> VendorDetect
    C11Check --> FeatureChecks
    FeatureChecks --> ThreadLocal
    FeatureChecks --> AtomicVars
    FeatureChecks --> AtomicKeyword
    FeatureChecks --> Generic
    FeatureChecks --> StaticAssert
    VendorDetect --> FlagSetup
    FeatureChecks --> FlagSetup
```

The `OPAL_SETUP_CC` macro performs comprehensive C compiler detection and configuration. It requires C11 compliance and detects specific features needed by Open MPI.

Key variables set:
- `OPAL_C_HAVE__THREAD_LOCAL` - Thread-local storage support
- `OPAL_C_HAVE_ATOMIC_CONV_VAR` - Atomic convenience variables
- `OPAL_C_HAVE__ATOMIC` - _Atomic keyword support
- `opal_cv_c_compiler_vendor` - Compiler vendor (gnu, intel, etc.)

Sources: [config/opal_setup_cc.m4:164-398](), [config/opal_setup_cc.m4:45-122]()

### C++ Compiler Setup

The C++ compiler detection ensures compatibility with the C compiler for linking MPI applications that mix C and C++ code.

```mermaid
graph LR
    CXXDetect["OMPI_PROG_CXX"]
    LinkTest["OPAL_LANG_LINK_WITH_C"]
    CXXSetup["C++ flags setup"]
    WrapperPrep["mpicxx wrapper preparation"]
    
    CXXDetect --> LinkTest
    LinkTest --> CXXSetup
    CXXSetup --> WrapperPrep
```

The system verifies that C++ and C compilers can link together, which is essential for mixed-language MPI applications.

Sources: [config/ompi_setup_cxx.m4:69-95]()

## Fortran Compiler Detection and Symbol Mangling

Fortran compiler detection is more complex due to the need to interface Fortran code with C implementations.

### Fortran Compiler Setup

```mermaid
graph TB
    FCDetect["OMPI_SETUP_FC"]
    FCProg["AC_PROG_FC with specific compiler list"]
    PlatformFlags["Platform-specific linker flags"]
    SymbolConv["OMPI_FORTRAN_FIND_EXT_SYMBOL_CONVENTION"]
    LinkCompat["C/Fortran link compatibility"]
    
    subgraph "Symbol Mangling Detection"
        DoubleUnderscore["ompi_fortran_double_underscore"]
        SingleUnderscore["ompi_fortran_single_underscore"] 
        Caps["ompi_fortran_caps"]
        Plain["ompi_fortran_plain"]
    end
    
    FCDetect --> FCProg
    FCProg --> PlatformFlags
    PlatformFlags --> SymbolConv
    SymbolConv --> DoubleUnderscore
    SymbolConv --> SingleUnderscore
    SymbolConv --> Caps
    SymbolConv --> Plain
    SymbolConv --> LinkCompat
```

The Fortran compiler detection includes:

- Compiler list: `gfortran flang-new flang f95 fort xlf95 ifort ifc efc pgfortran pgf95 lf95 f90 xlf90 pgf90 epcf90 nagfor nvfortran`
- Symbol mangling convention detection for C/Fortran interoperability
- Platform-specific flags (especially macOS with `-Wl,-commons,use_dylibs`)

Sources: [config/ompi_setup_fc.m4:47](), [config/ompi_setup_fc.m4:354-356]()

## Fortran Binding Levels and Feature Detection

Open MPI supports four levels of Fortran bindings, each requiring progressively more compiler features.

### Binding Level Hierarchy

```mermaid
graph TB
    ConfigOption["--enable-mpi-fortran option"]
    
    subgraph "Binding Levels (Progressive)"
        Level0["OMPI_FORTRAN_NO_BINDINGS = 0<br/>No Fortran support"]
        Level1["OMPI_FORTRAN_MPIFH_BINDINGS = 1<br/>mpif.h only"]
        Level2["OMPI_FORTRAN_USEMPI_BINDINGS = 2<br/>mpif.h + use mpi module"]
        Level3["OMPI_FORTRAN_USEMPIF08_BINDINGS = 3<br/>mpif.h + use mpi + use mpi_f08"]
    end
    
    subgraph "Feature Requirements"
        Basic["Basic Fortran compiler"]
        IgnoreTKR["Ignore TKR capability"]
        ISO_C["ISO_C_BINDING support"]
        BindC["BIND(C) features"]
        F08Features["F2008 features"]
    end
    
    ConfigOption --> Level0
    Level0 --> Level1
    Level1 --> Level2
    Level2 --> Level3
    
    Level1 --> Basic
    Level2 --> IgnoreTKR
    Level3 --> ISO_C
    Level3 --> BindC
    Level3 --> F08Features
```

Sources: [config/ompi_configure_options.m4:109-167](), [config/ompi_setup_mpi_fortran.m4:111-124]()

### Fortran Feature Detection Process

The `OMPI_SETUP_MPI_FORTRAN` macro performs extensive feature detection to determine the highest level of Fortran bindings supported.

```mermaid
graph TB
    StartFortran["OMPI_SETUP_MPI_FORTRAN"]
    TypeMapping["Fortran/C type mapping"]
    StatusSize["MPI_STATUS_SIZE calculation"]
    
    subgraph "mpif.h Requirements"
        Interface["OMPI_FORTRAN_CHECK_INTERFACE"]
        IsoFortranEnv["OMPI_FORTRAN_CHECK_ISO_FORTRAN_ENV"]
        StorageSize["OMPI_FORTRAN_CHECK_STORAGE_SIZE"]
    end
    
    subgraph "use mpi Requirements"
        IgnoreTKRCheck["OMPI_FORTRAN_CHECK_IGNORE_TKR"]
        ModuleFlag["OMPI_FORTRAN_FIND_MODULE_INCLUDE_FLAG"]
        BindCType["OMPI_FORTRAN_CHECK_BIND_C_TYPE"]
    end
    
    subgraph "use mpi_f08 Requirements"
        BindCSub["OMPI_FORTRAN_CHECK_BIND_C_SUB"]
        BindCTypeName["OMPI_FORTRAN_CHECK_BIND_C_TYPE_NAME"]
        Procedure["OMPI_FORTRAN_CHECK_PROCEDURE"]
        UseOnly["OMPI_FORTRAN_CHECK_USE_ONLY"]
        OptionalArgs["OMPI_FORTRAN_CHECK_OPTIONAL_ARGS"]
        CFunloc["OMPI_FORTRAN_CHECK_C_FUNLOC"]
    end
    
    StartFortran --> TypeMapping
    StartFortran --> StatusSize
    TypeMapping --> Interface
    Interface --> IsoFortranEnv
    IsoFortranEnv --> StorageSize
    
    StorageSize --> IgnoreTKRCheck
    IgnoreTKRCheck --> ModuleFlag
    ModuleFlag --> BindCType
    
    BindCType --> BindCSub
    BindCSub --> BindCTypeName
    BindCTypeName --> Procedure
    Procedure --> UseOnly
    UseOnly --> OptionalArgs
    OptionalArgs --> CFunloc
```

Sources: [config/ompi_setup_mpi_fortran.m4:337-675]()

## Fortran Type Mapping System

Open MPI maps Fortran types to corresponding C types for the underlying MPI implementation.

### Type Detection Macros

The `OMPI_FORTRAN_CHECK` macro systematically checks Fortran types and finds corresponding C types:

```mermaid
graph LR
    subgraph "Logical Types"
        LOGICAL["LOGICAL"]
        LOGICAL1["LOGICAL*1"]
        LOGICAL2["LOGICAL*2"] 
        LOGICAL4["LOGICAL*4"]
        LOGICAL8["LOGICAL*8"]
    end
    
    subgraph "Integer Types"
        INTEGER["INTEGER"]
        INTEGER1["INTEGER*1"]
        INTEGER2["INTEGER*2"]
        INTEGER4["INTEGER*4"]
        INTEGER8["INTEGER*8"]
        INTEGER16["INTEGER*16"]
    end
    
    subgraph "Real Types"
        REAL["REAL"]
        REAL2["REAL*2"]
        REAL4["REAL*4"]
        REAL8["REAL*8"]
        REAL16["REAL*16"]
        DOUBLEPRECISION["DOUBLE PRECISION"]
    end
    
    subgraph "Complex Types"
        COMPLEX["COMPLEX"]
        COMPLEX4["COMPLEX*4"]
        COMPLEX8["COMPLEX*8"]
        COMPLEX16["COMPLEX*16"]
        COMPLEX32["COMPLEX*32"]
        DOUBLECOMPLEX["DOUBLE COMPLEX"]
    end
    
    subgraph "C Type Candidates"
        CTypes["char, int8_t, int16_t, int32_t,<br/>int64_t, float, double,<br/>long double, etc."]
    end
    
    LOGICAL --> CTypes
    INTEGER --> CTypes
    REAL --> CTypes
    COMPLEX --> CTypes
```

Each `OMPI_FORTRAN_CHECK` call tries to match a Fortran type with compatible C types from a candidate list.

Sources: [config/ompi_setup_mpi_fortran.m4:149-233]()

### MPI_STATUS_SIZE Calculation

The system calculates how many Fortran `INTEGER`s are needed to hold a C `MPI_Status` structure:

```mermaid
graph LR
    CStatus["C MPI_Status<br/>(4 ints + 1 size_t)"]
    ByteCalc["bytes = 4 * sizeof(int) + sizeof(size_t)"]
    IntCalc["num_ints = bytes / sizeof(int)"]
    FortranSize["OMPI_FORTRAN_STATUS_SIZE"]
    
    CStatus --> ByteCalc
    ByteCalc --> IntCalc
    IntCalc --> FortranSize
```

This ensures that Fortran `MPI_STATUS` arrays can properly hold C `MPI_Status` data.

Sources: [config/ompi_setup_mpi_fortran.m4:253-286]()

## Implementation Components

### Key Configuration Variables

The system sets numerous configuration variables that control compilation:

- `OMPI_BUILD_FORTRAN_BINDINGS` - Final binding level achieved
- `OMPI_FORTRAN_HAVE_IGNORE_TKR` - Can ignore type/kind/rank
- `OMPI_FORTRAN_HAVE_BIND_C` - Full BIND(C) support available
- `OMPI_FORTRAN_USEMPI_LIB` - Library name for use mpi bindings
- `OMPI_FORTRAN_USEMPIF08_LIB` - Library name for use mpi_f08 bindings

### Generated Files

The configuration process generates several key files:

- `ompi/mpi/fortran/configure-fortran-output.h` - Fortran-specific preprocessor definitions
- `mpifort-wrapper-data.txt` - Data file for the mpifort wrapper compiler
- Various `AC_CONFIG_FILES` containing Fortran interface modules

Sources: [config/ompi_setup_mpi_fortran.m4:683-831]()

### Platform-Specific Handling

The system includes special handling for different platforms:

#### macOS Specifics
On macOS, the system detects whether `-Wl,-commons,use_dylibs` works alone or needs `-Wl,-ld_classic` for the new linker in Xcode 15+.

```mermaid
graph TB
    macOSTest["macOS Detection"]
    CommonsTest["Test -Wl,-commons,use_dylibs"]
    ClassicTest["Test + -Wl,-ld_classic"]
    WrapperFlags["OMPI_FORTRAN_WRAPPER_FLAGS"]
    
    macOSTest --> CommonsTest
    CommonsTest --> ClassicTest
    ClassicTest --> WrapperFlags
```

This handles Fortran common blocks (used for MPI sentinel values like `MPI_BOTTOM`) in shared libraries.

Sources: [config/ompi_setup_fc.m4:99-224]()

The compiler detection and Fortran binding system ensures that Open MPI can provide the most capable Fortran interface possible given the available compiler features, while gracefully degrading to simpler interfaces when advanced features are not available.

---

# Page: Wrapper Compilers

# Wrapper Compilers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VERSION](VERSION)
- [config/c_weak_symbols.m4](config/c_weak_symbols.m4)
- [config/ompi_ext.m4](config/ompi_ext.m4)
- [config/opal_config_subdir.m4](config/opal_config_subdir.m4)
- [config/opal_config_subdir_args.m4](config/opal_config_subdir_args.m4)
- [config/opal_configure_options.m4](config/opal_configure_options.m4)
- [config/opal_functions.m4](config/opal_functions.m4)
- [config/opal_mca.m4](config/opal_mca.m4)
- [config/opal_set_lib_name.m4](config/opal_set_lib_name.m4)
- [config/opal_setup_wrappers.m4](config/opal_setup_wrappers.m4)
- [config/oshmem_config_files.m4](config/oshmem_config_files.m4)
- [config/oshmem_configure_options.m4](config/oshmem_configure_options.m4)
- [config/oshmem_setup_profiling.m4](config/oshmem_setup_profiling.m4)
- [configure.ac](configure.ac)
- [contrib/dist/linux/openmpi-switcher-modulefile.spec](contrib/dist/linux/openmpi-switcher-modulefile.spec)
- [contrib/dist/make_dist_tarball](contrib/dist/make_dist_tarball)
- [docs/requirements.txt](docs/requirements.txt)
- [ompi/mpiext/Makefile.am](ompi/mpiext/Makefile.am)
- [ompi/mpiext/affinity/configure.m4](ompi/mpiext/affinity/configure.m4)
- [ompi/mpiext/example/Makefile.am](ompi/mpiext/example/Makefile.am)
- [ompi/mpiext/example/c/progress.c](ompi/mpiext/example/c/progress.c)
- [ompi/mpiext/example/configure.m4](ompi/mpiext/example/configure.m4)
- [ompi/mpiext/mpiext.h](ompi/mpiext/mpiext.h)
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



This document describes Open MPI's wrapper compiler system, which provides convenient compilation and linking tools like `mpicc`, `mpifort`, and `mpic++` that automatically include the correct flags, paths, and libraries for MPI programs. These wrappers simplify the build process for MPI applications by encapsulating the complexity of compiler and linker flags.

For information about the underlying compiler detection and configuration, see [Compiler Detection and Fortran Bindings](#2.2).

## Overview

The wrapper compiler system consists of several key components that work together to provide a seamless compilation experience for MPI users:

```mermaid
graph TB
    subgraph "User Interface"
        mpicc["mpicc"]
        mpicxx["mpic++/mpicxx"]
        mpifort["mpifort/mpif77/mpif90"]
        oshcc["oshcc (OpenSHMEM)"]
    end
    
    subgraph "Wrapper Implementation"
        opal_wrapper["opal_wrapper (C-based)"]
        script_wrapper["ompi_wrapper_script (shell-based)"]
    end
    
    subgraph "Configuration Data"
        wrapper_data["*-wrapper-data.txt files"]
        pkgconfig["*.pc files"]
    end
    
    subgraph "Configuration System"
        wrapper_init["OPAL_SETUP_WRAPPER_INIT"]
        wrapper_final["OPAL_SETUP_WRAPPER_FINAL"] 
        mca_flags["MCA Component Flags"]
    end
    
    mpicc --> opal_wrapper
    mpicxx --> opal_wrapper
    mpifort --> opal_wrapper
    oshcc --> opal_wrapper
    
    opal_wrapper --> wrapper_data
    script_wrapper --> wrapper_data
    
    wrapper_init --> wrapper_final
    mca_flags --> wrapper_final
    wrapper_final --> wrapper_data
    wrapper_final --> pkgconfig
```

Sources: [config/opal_setup_wrappers.m4:84-180](), [config/opal_setup_wrappers.m4:386-end](), [ompi/tools/wrappers/Makefile.am](), [oshmem/tools/wrappers/Makefile.am]()

## Architecture Types

Open MPI supports two different wrapper compiler implementations that can be selected at configure time:

### C-based Wrappers (Default)

The default implementation uses a single C program `opal_wrapper` that reads configuration from wrapper data files:

```mermaid
graph LR
    user_cmd["mpicc app.c -o app"]
    symlink["mpicc -> opal_wrapper"]
    opal_wrapper["opal_wrapper program"]
    data_file["mpicc-wrapper-data.txt"]
    compiler["Underlying compiler (gcc, etc.)"]
    
    user_cmd --> symlink
    symlink --> opal_wrapper
    opal_wrapper --> data_file
    opal_wrapper --> compiler
```

Sources: [opal/tools/wrappers/Makefile.am:30](), [ompi/tools/wrappers/Makefile.am:104-112]()

### Script-based Wrappers

An alternative shell-script implementation enabled with `--enable-script-wrapper-compilers`:

```mermaid
graph LR
    user_cmd["mpicc app.c -o app"]
    symlink["mpicc -> ompi_wrapper_script"]
    script["ompi_wrapper_script"]
    data_file["mpicc-wrapper-data.txt"]
    compiler["Underlying compiler"]
    
    user_cmd --> symlink
    symlink --> script
    script --> data_file
    script --> compiler
```

Sources: [ompi/tools/wrappers/Makefile.am:40-82](), [config/opal_configure_options.m4:401-409]()

## Configuration Process

The wrapper configuration happens in two main phases during the configure process:

### Initialization Phase

The `OPAL_SETUP_WRAPPER_INIT` macro sets up the basic wrapper configuration:

```mermaid
graph TB
    configure_start["configure.ac startup"]
    wrapper_init["OPAL_SETUP_WRAPPER_INIT"]
    
    subgraph "Configuration Options"
        wrapper_cc["--with-wrapper-cc"]
        wrapper_cflags["--with-wrapper-cflags"]
        wrapper_ldflags["--with-wrapper-ldflags"]
        wrapper_rpath["--enable-wrapper-rpath"]
        script_mode["--enable-script-wrapper-compilers"]
    end
    
    subgraph "Compiler Detection"
        detect_cc["Detect C compiler"]
        detect_cxx["Detect C++ compiler"]
        detect_fc["Detect Fortran compiler"]
    end
    
    configure_start --> wrapper_init
    wrapper_init --> wrapper_cc
    wrapper_init --> wrapper_cflags
    wrapper_init --> wrapper_ldflags
    wrapper_init --> wrapper_rpath
    wrapper_init --> script_mode
    
    wrapper_init --> detect_cc
    wrapper_init --> detect_cxx
    wrapper_init --> detect_fc
```

Sources: [configure.ac:677](), [config/opal_setup_wrappers.m4:84-180]()

### Finalization Phase

The `OPAL_SETUP_WRAPPER_FINAL` macro collects all flags and generates the final wrapper configuration:

```mermaid
graph TB
    mca_config["MCA Component Configuration"]
    wrapper_flags["Accumulated Wrapper Flags"]
    wrapper_final["OPAL_SETUP_WRAPPER_FINAL"]
    
    subgraph "Flag Types"
        cppflags["CPPFLAGS"]
        cflags["CFLAGS"]
        cxxflags["CXXFLAGS"] 
        fcflags["FCFLAGS"]
        ldflags["LDFLAGS"]
        libs["LIBS"]
        static_flags["Static-specific flags"]
    end
    
    subgraph "Output Files"
        data_files["Wrapper data files"]
        pkgconfig_files["PKG-config files"]
        rpath_config["RPATH configuration"]
    end
    
    mca_config --> wrapper_flags
    wrapper_flags --> wrapper_final
    
    wrapper_final --> cppflags
    wrapper_final --> cflags
    wrapper_final --> cxxflags
    wrapper_final --> fcflags
    wrapper_final --> ldflags
    wrapper_final --> libs
    wrapper_final --> static_flags
    
    cppflags --> data_files
    cflags --> data_files
    ldflags --> data_files
    libs --> data_files
    
    data_files --> pkgconfig_files
    wrapper_final --> rpath_config
```

Sources: [config/opal_setup_wrappers.m4:386-709]()

## Wrapper Data Files

Each wrapper compiler has an associated data file that contains the configuration parameters:

| Wrapper | Data File | Purpose |
|---------|-----------|---------|
| `mpicc` | `mpicc-wrapper-data.txt` | C compilation flags |
| `mpic++`/`mpicxx` | `mpic++-wrapper-data.txt` | C++ compilation flags |
| `mpifort` | `mpifort-wrapper-data.txt` | Fortran compilation flags |
| `oshcc` | `shmemcc-wrapper-data.txt` | OpenSHMEM C flags |
| `oshc++` | `shmemc++-wrapper-data.txt` | OpenSHMEM C++ flags |

Sources: [ompi/tools/wrappers/Makefile.am:92-100](), [oshmem/tools/wrappers/Makefile.am:20-23]()

## Link Scenarios

The wrapper system handles different linking scenarios based on the build configuration:

```mermaid
graph TB
    build_config["Build Configuration"]
    
    subgraph "Scenario 1: Shared Only"
        shared_only["--enable-shared --disable-static"]
        shared_flags["Base flags: -L${libdir} -lmpi"]
    end
    
    subgraph "Scenario 2: Mixed Build" 
        mixed_build["--enable-shared --enable-static"]
        dynamic_link["Dynamic linking (default)"]
        static_link["Static linking (with -static)"]
        mixed_flags["Dynamic: base flags<br/>Static: base + dependencies"]
    end
    
    subgraph "Scenario 3: Static Only"
        static_only["--disable-shared --enable-static"]
        static_flags_only["Base + direct dependencies"]
    end
    
    build_config --> shared_only
    build_config --> mixed_build
    build_config --> static_only
    
    shared_only --> shared_flags
    mixed_build --> dynamic_link
    mixed_build --> static_link
    dynamic_link --> mixed_flags
    static_link --> mixed_flags
    static_only --> static_flags_only
```

Sources: [config/opal_setup_wrappers.m4:318-385]()

## RPATH Support

The wrapper system includes sophisticated RPATH/RUNPATH support for runtime library location:

```mermaid
graph TB
    rpath_check["OPAL_SETUP_RPATH"]
    
    subgraph "RPATH Detection"
        rpath_test["Test hardcode_libdir_flag_spec"]
        rpath_support["WRAPPER_RPATH_SUPPORT"]
    end
    
    subgraph "RUNPATH Detection"
        runpath_test["Test --enable-new-dtags"]
        runpath_support["Enhanced RUNPATH support"]
    end
    
    subgraph "RPATH Processing"
        rpathify["RPATHIFY_LDFLAGS"]
        lib_dirs["Extract -L directories"]
        rpath_flags["Generate RPATH flags"]
    end
    
    rpath_check --> rpath_test
    rpath_test --> rpath_support
    rpath_support --> runpath_test
    runpath_test --> runpath_support
    
    rpath_support --> rpathify
    rpathify --> lib_dirs
    lib_dirs --> rpath_flags
```

Sources: [config/opal_setup_wrappers.m4:225-283](), [config/opal_setup_wrappers.m4:289-310]()

## Installation Process

The installation creates the wrapper ecosystem through symbolic links and data file placement:

```mermaid
graph TB
    make_install["make install"]
    
    subgraph "Binary Installation"
        install_opal_wrapper["Install opal_wrapper"]
        create_symlinks["Create symbolic links"]
        mpicc_link["mpicc -> opal_wrapper"]
        mpicxx_link["mpic++ -> opal_wrapper"] 
        mpifort_link["mpifort -> opal_wrapper"]
    end
    
    subgraph "Data Installation"
        install_data["Install wrapper data files"]
        install_pkgconfig["Install PKG-config files"]
        create_data_links["Create data file symlinks"]
    end
    
    subgraph "Special Cases"
        case_sensitive["Case-sensitive filesystems"]
        mpiCC_link["mpiCC -> opal_wrapper"]
        fortran_aliases["mpif77, mpif90 -> mpifort"]
    end
    
    make_install --> install_opal_wrapper
    install_opal_wrapper --> create_symlinks
    create_symlinks --> mpicc_link
    create_symlinks --> mpicxx_link
    create_symlinks --> mpifort_link
    
    make_install --> install_data
    install_data --> install_pkgconfig
    install_data --> create_data_links
    
    create_symlinks --> case_sensitive
    case_sensitive --> mpiCC_link
    create_symlinks --> fortran_aliases
```

Sources: [ompi/tools/wrappers/Makefile.am:102-162](), [oshmem/tools/wrappers/Makefile.am:35-98]()

## PKG-config Integration

Modern wrapper compiler support includes PKG-config integration for build system compatibility:

| PKG-config File | Purpose |
|-----------------|---------|
| `ompi.pc` | Main MPI package |
| `ompi-c.pc` | MPI C bindings |
| `ompi-cxx.pc` | MPI C++ bindings |
| `ompi-fort.pc` | MPI Fortran bindings |
| `oshmem.pc` | OpenSHMEM package |

```mermaid
graph LR
    build_system["Modern Build System"]
    pkg_config["pkg-config"]
    ompi_pc["ompi-*.pc files"]
    wrapper_flags["Wrapper flags & libs"]
    compilation["Compilation"]
    
    build_system --> pkg_config
    pkg_config --> ompi_pc
    ompi_pc --> wrapper_flags
    wrapper_flags --> compilation
```

Sources: [ompi/tools/wrappers/Makefile.am:26-35](), [oshmem/tools/wrappers/Makefile.am:17-18]()

---

# Page: Runtime Environment

# Runtime Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [3rd-party/Makefile.am](3rd-party/Makefile.am)
- [config/aclocal_subcfg.m4](config/aclocal_subcfg.m4)
- [config/ompi_setup_prrte.m4](config/ompi_setup_prrte.m4)
- [config/opal_check_cuda.m4](config/opal_check_cuda.m4)
- [config/opal_check_rocm.m4](config/opal_check_rocm.m4)
- [config/opal_config_3rdparty.m4](config/opal_config_3rdparty.m4)
- [config/opal_config_hwloc.m4](config/opal_config_hwloc.m4)
- [config/opal_config_libevent.m4](config/opal_config_libevent.m4)
- [config/opal_config_pmix.m4](config/opal_config_pmix.m4)
- [config/opal_expand_tarball.m4](config/opal_expand_tarball.m4)
- [config/opal_subdir_env.m4](config/opal_subdir_env.m4)
- [ompi/dpm/dpm.c](ompi/dpm/dpm.c)
- [ompi/mca/pml/ob1/pml_ob1_progress.c](ompi/mca/pml/ob1/pml_ob1_progress.c)
- [ompi/mpiext/rocm/Makefile.am](ompi/mpiext/rocm/Makefile.am)
- [ompi/mpiext/rocm/c/Makefile.am](ompi/mpiext/rocm/c/Makefile.am)
- [ompi/mpiext/rocm/c/mpiext_rocm_c.h.in](ompi/mpiext/rocm/c/mpiext_rocm_c.h.in)
- [ompi/mpiext/rocm/configure.m4](ompi/mpiext/rocm/configure.m4)
- [ompi/runtime/ompi_rte.c](ompi/runtime/ompi_rte.c)
- [ompi/runtime/ompi_rte.h](ompi/runtime/ompi_rte.h)
- [ompi/tools/mpirun/Makefile.am](ompi/tools/mpirun/Makefile.am)
- [ompi/tools/mpirun/help-mpirun.txt](ompi/tools/mpirun/help-mpirun.txt)
- [ompi/tools/mpirun/main.c](ompi/tools/mpirun/main.c)
- [opal/datatype/Makefile.am](opal/datatype/Makefile.am)
- [opal/datatype/opal_datatype_memcpy.h](opal/datatype/opal_datatype_memcpy.h)
- [opal/datatype/opal_datatype_monotonic.c](opal/datatype/opal_datatype_monotonic.c)
- [opal/include/opal/constants.h](opal/include/opal/constants.h)
- [opal/mca/accelerator/rocm/Makefile.am](opal/mca/accelerator/rocm/Makefile.am)
- [opal/mca/accelerator/rocm/configure.m4](opal/mca/accelerator/rocm/configure.m4)
- [opal/mca/pmix/pmix-internal.h](opal/mca/pmix/pmix-internal.h)
- [opal/runtime/opal.h](opal/runtime/opal.h)
- [opal/runtime/opal_finalize.c](opal/runtime/opal_finalize.c)
- [opal/runtime/opal_init.c](opal/runtime/opal_init.c)
- [opal/runtime/opal_params.c](opal/runtime/opal_params.c)
- [opal/runtime/opal_params.h](opal/runtime/opal_params.h)
- [opal/util/proc.c](opal/util/proc.c)
- [opal/util/proc.h](opal/util/proc.h)

</details>



## Purpose and Scope

The Runtime Environment provides the foundational runtime systems that support MPI and OpenSHMEM execution in Open MPI. This includes process initialization, naming schemes, session management, and integration with external runtime components.

This document covers the core runtime infrastructure and initialization sequences. For detailed information about specific runtime components, see [OPAL Initialization](#3.1), [Process Management](#3.2), [Hardware Locality (HWLOC)](#3.3), and [PMIx Integration](#3.4).

## Runtime Initialization Sequence

The Open MPI runtime initialization follows a layered approach, starting with the OPAL (Open Portable Access Layer) foundation and building up to the MPI layer.

### OPAL Initialization Flow

```mermaid
graph TD
    Start["Application Start"] --> InitUtil["opal_init_util()"]
    InitUtil --> InitOPAL["opal_init()"]
    InitOPAL --> InitFrameworks["Initialize MCA Frameworks"]
    InitFrameworks --> InitEvent["opal_event_init()"]
    InitEvent --> InitDatatype["opal_datatype_init()"]
    InitDatatype --> InitMemory["opal_mem_hooks_init()"]
    InitMemory --> InitProgress["opal_progress_init()"]
    InitProgress --> Complete["OPAL Ready"]
    
    InitFrameworks --> IF["opal_if_base_framework"]
    InitFrameworks --> Threads["opal_threads_base_framework"]  
    InitFrameworks --> HWLOC["opal_hwloc_base_framework"]
    InitFrameworks --> PMIx["opal_pmix_base_framework"]
    InitFrameworks --> Accelerator["opal_accelerator_base_framework"]
```

The initialization process is controlled by the `opal_init_frameworks` array and follows a strict ordering to ensure dependencies are satisfied.

Sources: [opal/runtime/opal_init.c:127-194]()

### Runtime Environment Setup

```mermaid
graph TD
    OMPIInit["ompi_rte_init()"] --> SetupNaming["Setup Process Naming"]
    SetupNaming --> InitPMIx["PMIx_Init()"]
    InitPMIx --> GetProcInfo["Retrieve Process Info"]
    GetProcInfo --> SetupDirs["Setup Session Directories"]
    SetupDirs --> Complete["RTE Ready"]
    
    GetProcInfo --> JobID["opal_process_info.my_name.jobid"]
    GetProcInfo --> VPID["opal_process_info.my_name.vpid"]
    GetProcInfo --> Hostname["opal_process_info.nodename"]
    GetProcInfo --> LocalRank["opal_process_info.my_local_rank"]
    GetProcInfo --> NodeRank["opal_process_info.my_node_rank"]
```

Sources: [ompi/runtime/ompi_rte.c:537-798]()

## Process Naming and Identity

Open MPI uses a hierarchical process naming scheme that integrates with PMIx for distributed process coordination.

### Process Name Structure

The core process identity is managed through the `opal_process_name_t` structure:

```mermaid
graph LR
    ProcessName["opal_process_name_t"] --> JobID["jobid (opal_jobid_t)"]
    ProcessName --> VPID["vpid (opal_vpid_t)"]
    
    JobID --> JobIDDesc["Unique job identifier"]
    VPID --> VPIDDesc["Virtual process ID (rank)"]
```

The process naming system provides conversion utilities and print functions that are overridden by the RTE layer:

- `opal_process_name_print()` - converts process names to strings
- `opal_convert_string_to_process_name()` - parses string representations
- `ompi_rte_compare_name_fields()` - compares process names with wildcards

Sources: [opal/util/proc.h:89-100](), [ompi/runtime/ompi_rte.c:287-405]()

### Process Information Structure

```mermaid
graph TD
    ProcInfo["opal_process_info_t"] --> BasicInfo["Basic Identity"]
    ProcInfo --> LocationInfo["Location Information"]  
    ProcInfo --> SessionInfo["Session Information"]
    ProcInfo --> AppInfo["Application Information"]
    
    BasicInfo --> MyName["my_name"]
    BasicInfo --> ProcID["myprocid (pmix_proc_t)"]
    BasicInfo --> PID["pid"]
    
    LocationInfo --> NodeName["nodename"]
    LocationInfo --> LocalRank["my_local_rank"]
    LocationInfo --> NodeRank["my_node_rank"]
    LocationInfo --> CPUSet["cpuset"]
    LocationInfo --> Locality["locality"]
    
    SessionInfo --> TopSessionDir["top_session_dir"]
    SessionInfo --> JobSessionDir["job_session_dir"]
    SessionInfo --> ProcSessionDir["proc_session_dir"]
    
    AppInfo --> NumProcs["num_procs"]
    AppInfo --> AppNum["app_num"]
    AppInfo --> Command["command"]
```

Sources: [opal/util/proc.h:109-136]()

## Session Management

Open MPI manages hierarchical session directories for temporary files and communication endpoints.

### Session Directory Hierarchy

```mermaid
graph TD
    TopSession["Top Session Directory"] --> JobSession["Job Session Directory"]
    JobSession --> ProcSession["Process Session Directory"]
    
    TopSession --> TopPath["/tmp/ompi.{uid}.{hostname}.{pid}"]
    JobSession --> JobPath["{top}/job.{jobid}"]
    ProcSession --> ProcPath["{job}/proc.{vpid}"]
    
    ProcSession --> TmpFiles["Temporary Files"]
    ProcSession --> Sockets["Unix Domain Sockets"]
    ProcSession --> SharedMem["Shared Memory Segments"]
```

The session directory creation and cleanup is managed by functions in the RTE layer, with flags tracking whether the directories were created by this process for proper cleanup.

Sources: [ompi/runtime/ompi_rte.c:71-76](), [opal/util/proc.h:114-116]()

## Integration Components

The runtime environment integrates several external components that provide essential services.

### External Component Dependencies

```mermaid
graph TD
    Runtime["Open MPI Runtime"] --> PRRTE["PRRTE Process Runtime"]
    Runtime --> PMIxLib["PMIx Library"]
    Runtime --> HWLOC["Hardware Locality (hwloc)"]
    Runtime --> LibEvent["libevent"]
    
    PRRTE --> ProcMgmt["Process Management"]
    PRRTE --> JobLaunch["Job Launch (prterun)"]
    
    PMIxLib --> ProcCoord["Process Coordination"]
    PMIxLib --> DataExchange["Data Exchange"]
    PMIxLib --> EventNotify["Event Notification"]
    
    HWLOC --> TopoDiscovery["Topology Discovery"]
    HWLOC --> ProcBinding["Process Binding"]
    
    LibEvent --> EventLoop["Event Loop"]
    LibEvent --> AsyncIO["Asynchronous I/O"]
```

### Component Configuration

The build system provides extensive configuration options for these components:

- **PRRTE**: Configured via `OMPI_SETUP_PRRTE` macro, can use internal or external builds
- **PMIx**: Configured via `OPAL_CONFIG_PMIX` macro, with version compatibility checks  
- **HWLOC**: Configured via `OPAL_CONFIG_HWLOC` macro, with API version validation
- **libevent**: Configured via `OPAL_CONFIG_LIBEVENT` macro, requires thread support

Sources: [config/ompi_setup_prrte.m4:39-128](), [config/opal_config_pmix.m4:59-161](), [config/opal_config_hwloc.m4:47-91](), [config/opal_config_libevent.m4:49-94]()

### Process Launch Integration

```mermaid
graph LR
    MpiRun["mpirun"] --> FindPRTE["find_prterun()"]
    FindPRTE --> SetEnv["Setup Environment"]
    SetEnv --> ExecPRTE["execv(prterun)"]
    
    SetEnv --> SchizoPRTE["PRTE_MCA_schizo_proxy=ompi"]
    SetEnv --> OMPIVersion["OMPI_VERSION"]
    SetEnv --> MCAPrefixes["OMPI_MCA_PREFIXES"]
    SetEnv --> LibDir["OMPI_LIBDIR_LOC"]
```

The `mpirun` command acts as a proxy that locates and executes `prterun` with appropriate environment variables to integrate Open MPI with the PRRTE runtime.

Sources: [ompi/tools/mpirun/main.c:32-192]()

---

# Page: OPAL Initialization

# OPAL Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/opal_check_cuda.m4](config/opal_check_cuda.m4)
- [config/opal_check_rocm.m4](config/opal_check_rocm.m4)
- [ompi/mca/pml/ob1/pml_ob1_progress.c](ompi/mca/pml/ob1/pml_ob1_progress.c)
- [ompi/mpiext/rocm/Makefile.am](ompi/mpiext/rocm/Makefile.am)
- [ompi/mpiext/rocm/c/Makefile.am](ompi/mpiext/rocm/c/Makefile.am)
- [ompi/mpiext/rocm/c/mpiext_rocm_c.h.in](ompi/mpiext/rocm/c/mpiext_rocm_c.h.in)
- [ompi/mpiext/rocm/configure.m4](ompi/mpiext/rocm/configure.m4)
- [opal/datatype/Makefile.am](opal/datatype/Makefile.am)
- [opal/datatype/opal_datatype_memcpy.h](opal/datatype/opal_datatype_memcpy.h)
- [opal/datatype/opal_datatype_monotonic.c](opal/datatype/opal_datatype_monotonic.c)
- [opal/include/opal/constants.h](opal/include/opal/constants.h)
- [opal/mca/accelerator/rocm/Makefile.am](opal/mca/accelerator/rocm/Makefile.am)
- [opal/mca/accelerator/rocm/configure.m4](opal/mca/accelerator/rocm/configure.m4)
- [opal/runtime/opal.h](opal/runtime/opal.h)
- [opal/runtime/opal_finalize.c](opal/runtime/opal_finalize.c)
- [opal/runtime/opal_init.c](opal/runtime/opal_init.c)
- [opal/runtime/opal_params.c](opal/runtime/opal_params.c)
- [opal/runtime/opal_params.h](opal/runtime/opal_params.h)

</details>



The Open Portable Access Layer (OPAL) provides the foundational runtime services that support both MPI and OpenSHMEM execution in Open MPI. This document covers the OPAL initialization sequence, core runtime services setup, and the modular component architecture (MCA) framework initialization that forms the foundation of the entire Open MPI system.

For information about the higher-level MPI runtime initialization that builds upon OPAL, see [Runtime Initialization](#4.3). For details about the build system configuration that prepares OPAL components, see [Configuration and Build System](#2).

## Overview

OPAL initialization is the first phase of Open MPI startup, responsible for establishing core runtime services before any MPI or OpenSHMEM functionality becomes available. The initialization process is centered around the `opal_init()` function and follows a carefully orchestrated sequence to set up essential subsystems including memory management, hardware topology discovery, event processing, and the modular component framework.

```mermaid
graph TD
    A["Application Startup"] --> B["opal_init()"]
    B --> C["Utility Initialization"]
    B --> D["Framework Opening"]
    B --> E["Core Services"]
    B --> F["Component Selection"]
    
    C --> C1["opal_init_util()"]
    C --> C2["Parameter Registration"]
    C --> C3["PSM Signal Handling"]
    
    D --> D1["Interface Framework"]
    D --> D2["Hardware Topology"]
    D --> D3["Threading Framework"]
    D --> D4["Memory Management"]
    
    E --> E1["Event System"]
    E --> E2["Progress Engine"]
    E --> E3["Datatype Engine"]
    E --> E4["Memory Hooks"]
    
    F --> F1["Accelerator Selection"]
    F --> F2["Memory Checker"]
    F --> F3["Shared Memory"]
    F --> F4["Reachable Framework"]
```

Sources: [opal/runtime/opal_init.c:137-262]()

## Initialization Sequence

The OPAL initialization follows a precise sequence implemented in `opal_init()`, with each step building upon the previous ones. The process includes reference counting to support multiple initialization calls and comprehensive error handling.

### Initialization Flow

```mermaid
graph TD
    Start["opal_init()"] --> Check["Check opal_initialized"]
    Check -->|"< 0"| Error["Return OPAL_ERROR"]
    Check -->|"> 0"| Increment["++opal_initialized"]
    Check -->|"== 0"| InitUtil["opal_init_util()"]
    
    Increment --> Success["Return OPAL_SUCCESS"]
    
    InitUtil --> IFFramework["mca_base_framework_open(&opal_if_base_framework)"]
    IFFramework --> RegisterParams["opal_register_params()"]
    RegisterParams --> InitPSM["opal_init_psm()"]
    InitPSM --> NetInit["opal_net_init()"]
    NetInit --> SetupDomain["Setup finalize domain"]
    SetupDomain --> OpenFrameworks["mca_base_framework_open_list()"]
    
    OpenFrameworks --> Accelerator["Accelerator Framework"]
    Accelerator --> Datatype["opal_datatype_init()"]
    Datatype --> Events["opal_event_init()"]
    Events --> MemHooks["opal_mem_hooks_init()"]
    MemHooks --> MemChecker["opal_memchecker_base_select()"]
    MemChecker --> Progress["opal_progress_init()"]
    Progress --> Shmem["opal_shmem_base_select()"]
    Shmem --> Reachable["opal_reachable_base_select()"]
    Reachable --> FinalIncrement["++opal_initialized"]
    FinalIncrement --> Success
    
    Error --> End["End"]
    Success --> End
```

Sources: [opal/runtime/opal_init.c:137-262]()

### Framework Initialization Order

OPAL initializes MCA frameworks in a specific order defined by the `opal_init_frameworks` array. This ordering ensures dependencies are satisfied before dependent frameworks are opened.

| Order | Framework | Purpose |
|-------|-----------|---------|
| 1 | `opal_if_base_framework` | Network interface discovery |
| 2 | `opal_threads_base_framework` | Threading support |
| 3 | `opal_hwloc_base_framework` | Hardware topology |
| 4 | `opal_memcpy_base_framework` | Optimized memory copy |
| 5 | `opal_memchecker_base_framework` | Memory debugging |
| 6 | `opal_backtrace_base_framework` | Stack trace support |
| 7 | `opal_timer_base_framework` | High-resolution timers |
| 8 | `opal_shmem_base_framework` | Shared memory |
| 9 | `opal_reachable_base_framework` | Network reachability |
| 10 | `opal_pmix_base_framework` | Process management |

Sources: [opal/runtime/opal_init.c:127-135]()

## Key Subsystems

### PSM Signal Handling

Early in initialization, OPAL disables problematic signal handling behavior from PSM and PSM2 libraries by setting environment variables if not already configured by the user.

```mermaid
graph LR
    A["opal_init_psm()"] --> B["Check IPATH_NO_BACKTRACE"]
    A --> C["Check HFI_NO_BACKTRACE"]
    B -->|"Not set"| D["Set IPATH_NO_BACKTRACE=1"]
    C -->|"Not set"| E["Set HFI_NO_BACKTRACE=1"]
    D --> F["Prevent signal hijacking"]
    E --> F
```

Sources: [opal/runtime/opal_init.c:96-121]()

### Datatype Engine Initialization

The datatype engine provides fundamental data representation and conversion capabilities used throughout Open MPI. It includes parameter registration and dependency on the accelerator framework.

```mermaid
graph TD
    A["opal_datatype_init()"] --> B["Initialize core datatypes"]
    B --> C["opal_datatype_register_params()"]
    C --> D["Setup datatype parameters"]
    
    E["Accelerator Framework"] --> A
    A --> F["Datatype engine ready"]
    F --> G["Available for PML/OSC"]
```

Sources: [opal/runtime/opal_init.c:208-216]()

### Progress Engine Setup

The progress engine coordinates asynchronous operations and event processing across all Open MPI subsystems.

```mermaid
graph TD
    A["opal_progress_init()"] --> B["Initialize progress infrastructure"]
    B --> C["opal_progress_event_users_increment()"]
    C --> D["Enable event library polling"]
    D --> E["Progress engine active"]
    
    F["Event System"] --> A
    E --> G["Ready for BTL/PML registration"]
```

Sources: [opal/runtime/opal_init.c:243-248]()

### Accelerator Framework

The accelerator framework manages GPU and other accelerator devices, with selection occurring after framework opening.

```mermaid
graph TD
    A["mca_base_framework_open(&opal_accelerator_base_framework)"] --> B["Open accelerator components"]
    B --> C["opal_accelerator_base_select()"]
    C --> D["Select best accelerator component"]
    D --> E["Register finalize cleanup"]
    
    F["CUDA/ROCm Detection"] --> A
    E --> G["Accelerator services available"]
    G --> H["Datatype engine can use"]
```

Sources: [opal/runtime/opal_init.c:199-207]()

## Parameter Registration

OPAL registers runtime parameters that control various aspects of system behavior. This occurs through `opal_register_params()` which sets up MCA variables for progress control and debugging.

### Progress Parameters

| Parameter | Type | Purpose |
|-----------|------|---------|
| `opal_progress_yield_when_idle` | bool | CPU yielding during progress |
| `opal_progress_debug` | bool | Debug progress engine (debug builds) |

Sources: [opal/runtime/opal_params.c:62-98]()

## Finalization Domain Management

OPAL uses a finalization domain system to ensure proper cleanup order during shutdown. The initialization process sets up the main cleanup domain and registers framework cleanup functions.

```mermaid
graph TD
    A["OBJ_CONSTRUCT(&opal_init_domain)"] --> B["opal_finalize_domain_init()"]
    B --> C["opal_finalize_set_domain()"]
    C --> D["opal_finalize_register_cleanup_arg()"]
    D --> E["Register framework cleanup"]
    
    F["Framework Opening"] --> D
    E --> G["Cleanup order established"]
    G --> H["opal_finalize() will reverse order"]
```

Sources: [opal/runtime/opal_init.c:187-193]()

## Error Handling

OPAL initialization includes comprehensive error handling with the `opal_init_error()` function providing consistent error reporting and cleanup.

### Error Propagation

```mermaid
graph TD
    A["Subsystem Failure"] --> B["opal_init_error()"]
    B --> C["Log error details"]
    C --> D["Return error code"]
    D --> E["Caller handles failure"]
    
    F["Framework Open Failure"] --> B
    G["Service Init Failure"] --> B
    H["Component Select Failure"] --> B
```

Sources: [opal/runtime/opal_init.c:94](), [opal/runtime/opal_init.c:172](), [opal/runtime/opal_init.c:182]()

## Global State Management

OPAL maintains global state through several key variables that track initialization status and provide system-wide configuration.

| Variable | Purpose | Initial Value |
|----------|---------|---------------|
| `opal_initialized` | Reference count for init calls | 0 |
| `opal_cache_line_size` | Cache line size hint | 128 (updated by hwloc) |
| `opal_version_string` | Version identification | Set at compile time |

Sources: [opal/runtime/opal_init.c:87-91](), [opal/runtime/opal_init.c:85]()

The initialization process ensures that OPAL can be safely initialized multiple times through reference counting, and that all subsystems are properly established before higher-level MPI or OpenSHMEM operations begin.

---

# Page: Process Management

# Process Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [3rd-party/Makefile.am](3rd-party/Makefile.am)
- [config/aclocal_subcfg.m4](config/aclocal_subcfg.m4)
- [config/ompi_setup_prrte.m4](config/ompi_setup_prrte.m4)
- [config/opal_config_3rdparty.m4](config/opal_config_3rdparty.m4)
- [config/opal_config_hwloc.m4](config/opal_config_hwloc.m4)
- [config/opal_config_libevent.m4](config/opal_config_libevent.m4)
- [config/opal_config_pmix.m4](config/opal_config_pmix.m4)
- [config/opal_expand_tarball.m4](config/opal_expand_tarball.m4)
- [config/opal_subdir_env.m4](config/opal_subdir_env.m4)
- [ompi/dpm/dpm.c](ompi/dpm/dpm.c)
- [ompi/runtime/ompi_rte.c](ompi/runtime/ompi_rte.c)
- [ompi/runtime/ompi_rte.h](ompi/runtime/ompi_rte.h)
- [ompi/tools/mpirun/Makefile.am](ompi/tools/mpirun/Makefile.am)
- [ompi/tools/mpirun/help-mpirun.txt](ompi/tools/mpirun/help-mpirun.txt)
- [ompi/tools/mpirun/main.c](ompi/tools/mpirun/main.c)
- [opal/mca/pmix/pmix-internal.h](opal/mca/pmix/pmix-internal.h)
- [opal/util/proc.c](opal/util/proc.c)
- [opal/util/proc.h](opal/util/proc.h)

</details>



## Purpose and Scope

This document covers Open MPI's process management system, which handles process launching, runtime coordination, and dynamic process operations. The system encompasses the integration with PRRTE (PMIx Reference Runtime Environment), the PMIx process management interface, and dynamic process management capabilities including spawn, connect, and accept operations.

For information about hardware topology discovery and process binding, see [Hardware Locality (HWLOC)](#3.3). For details about the core runtime initialization sequence, see [OPAL Initialization](#3.1).

## Architecture Overview

Process management in Open MPI involves multiple layers working together to launch, coordinate, and manage MPI processes across distributed systems.

```mermaid
graph TB
    subgraph "User Interface"
        mpirun["mpirun/mpiexec"]
        oshrun["oshrun"]
    end
    
    subgraph "Process Launch Layer"
        prterun["prterun"]
        prrte["PRRTE Runtime"]
        pmix["PMIx Interface"]
    end
    
    subgraph "MPI Runtime Layer"
        ompi_rte["ompi_rte_init()"]
        dpm["Dynamic Process Mgmt"]
        proc_info["opal_process_info_t"]
    end
    
    subgraph "Process Operations"
        spawn["MPI_Comm_spawn()"]
        connect["MPI_Comm_connect()"]
        accept["MPI_Comm_accept()"]
        disconnect["MPI_Comm_disconnect()"]
    end
    
    mpirun --> prterun
    oshrun --> prterun
    prterun --> prrte
    prrte --> pmix
    pmix --> ompi_rte
    ompi_rte --> proc_info
    ompi_rte --> dpm
    dpm --> spawn
    dpm --> connect
    dpm --> accept
    dpm --> disconnect
```

**Sources:** [ompi/tools/mpirun/main.c:32-70](), [ompi/runtime/ompi_rte.c:537-620](), [ompi/dpm/dpm.c:827-900]()

## Process Launch Sequence

The process launch sequence begins with `mpirun` and cascades through several layers to ultimately start MPI processes.

### mpirun Implementation

The `mpirun` command is a wrapper that locates and executes the underlying `prterun` command:

```mermaid
graph LR
    user["User runs mpirun"]
    find_prterun["find_prterun()"]
    env_setup["Environment Setup"]
    exec_prterun["execv(prterun)"]
    
    user --> find_prterun
    find_prterun --> env_setup
    env_setup --> exec_prterun
    
    subgraph "Search Order"
        ompi_prterun["OMPI_PRTERUN env var"]
        internal_prrte["Internal PRRTE bindir"]
        prte_prefix["PRTE_PREFIX/bin"]
        config_path["OMPI_PRTERUN_PATH"]
        path_search["PATH search"]
    end
    
    find_prterun --> ompi_prterun
    ompi_prterun --> internal_prrte
    internal_prrte --> prte_prefix
    prte_prefix --> config_path
    config_path --> path_search
```

**Sources:** [ompi/tools/mpirun/main.c:32-70](), [ompi/tools/mpirun/main.c:119-192]()

### Environment Configuration

Before executing `prterun`, `mpirun` sets up the environment to ensure proper integration:

| Environment Variable | Purpose | Set From |
|---------------------|---------|----------|
| `PRTE_MCA_schizo_proxy` | Set to "ompi" | [ompi/tools/mpirun/main.c:137]() |
| `OMPI_VERSION` | Open MPI version | [ompi/tools/mpirun/main.c:138]() |
| `OMPI_TOOL_NAME` | Tool name (mpirun/mpiexec) | [ompi/tools/mpirun/main.c:139-141]() |
| `OMPI_LIBDIR_LOC` | Library directory location | [ompi/tools/mpirun/main.c:168]() |
| `OMPI_MCA_PREFIXES` | MCA framework prefixes | [ompi/tools/mpirun/main.c:97-116]() |

**Sources:** [ompi/tools/mpirun/main.c:133-172]()

## PRRTE Integration

Open MPI integrates with PRRTE (PMIx Reference Runtime Environment) as its process runtime system. PRRTE can be used either as an internal component or as an external dependency.

### Configuration Options

The PRRTE integration is configured through the `ompi_setup_prrte.m4` macro:

```mermaid
graph TB
    configure["configure --with-prrte=X"]
    
    subgraph "PRRTE Mode Selection"
        internal["internal"]
        external["external"] 
        path["specific path"]
        disabled["disabled"]
    end
    
    configure --> internal
    configure --> external
    configure --> path
    configure --> disabled
    
    subgraph "Internal PRRTE Setup"
        prrte_configure["_OMPI_SETUP_PRRTE_INTERNAL()"]
        prrte_args["--with-proxy-version-string"]
        prrte_deps["PMIx/hwloc/libevent deps"]
    end
    
    subgraph "External PRRTE Setup"
        ext_configure["_OMPI_SETUP_PRRTE_EXTERNAL()"]
        version_check["Version compatibility check"]
        prterun_path["prterun path detection"]
    end
    
    internal --> prrte_configure
    prrte_configure --> prrte_args
    prrte_configure --> prrte_deps
    
    external --> ext_configure
    path --> ext_configure
    ext_configure --> version_check
    ext_configure --> prterun_path
```

**Sources:** [config/ompi_setup_prrte.m4:39-128](), [config/ompi_setup_prrte.m4:130-257](), [config/ompi_setup_prrte.m4:270-341]()

### Internal vs External PRRTE

| Aspect | Internal PRRTE | External PRRTE |
|--------|---------------|----------------|
| Location | `3rd-party/prrte` submodule | System-installed PRRTE |
| Version Control | Exact version in submodule | Version compatibility check |
| Configuration | Controlled by Open MPI | Must be pre-configured |
| Headers | Build directory includes | System includes |
| Binary Location | `$(bindir)/prterun` | Detected path or `--with-prrte-bindir` |

**Sources:** [config/ompi_setup_prrte.m4:245-257](), [config/ompi_setup_prrte.m4:304-316]()

## PMIx Integration

PMIx (Process Management Interface for Exascale) provides the foundation for process management and coordination in Open MPI.

### PMIx Configuration

```mermaid
graph TB
    pmix_config["OPAL_CONFIG_PMIX()"]
    
    subgraph "PMIx Mode Detection"
        pmix_internal["Internal PMIx"]
        pmix_external["External PMIx"]
        pmix_check["OAC_CHECK_PACKAGE()"]
    end
    
    subgraph "Internal PMIx Setup"
        pmix_args["Configure arguments"]
        pmix_deps["hwloc/libevent dependencies"]
        pmix_wrapper["Wrapper data extraction"]
    end
    
    subgraph "External PMIx Setup"
        pmix_headers["pmix.h header check"]
        pmix_version["Version compatibility"]
        pmix_libs["Library detection"]
    end
    
    pmix_config --> pmix_internal
    pmix_config --> pmix_external
    
    pmix_external --> pmix_check
    pmix_check --> pmix_headers
    pmix_check --> pmix_version
    pmix_check --> pmix_libs
    
    pmix_internal --> pmix_args
    pmix_internal --> pmix_deps
    pmix_internal --> pmix_wrapper
```

**Sources:** [config/opal_config_pmix.m4:59-161](), [config/opal_config_pmix.m4:167-223](), [config/opal_config_pmix.m4:230-283]()

### Runtime PMIx Operations

The runtime PMIx integration provides process coordination and data exchange:

| Operation | Function | Purpose |
|-----------|----------|---------|
| Initialization | `PMIx_Init()` | Initialize PMIx client |
| Process Info | `OPAL_MODEX_RECV_VALUE()` | Retrieve process attributes |
| Collective Ops | `PMIx_Fence()` | Barrier and coordination |
| Data Exchange | `PMIx_Connect()` | Process connection setup |

**Sources:** [ompi/runtime/ompi_rte.c:580-620](), [opal/mca/pmix/pmix-internal.h:47-301]()

## Dynamic Process Management

Open MPI supports dynamic process management through the DPM (Dynamic Process Management) subsystem, which handles process spawning and inter-communicator operations.

### MPI_Comm_spawn Implementation

```mermaid
graph TB
    spawn_call["MPI_Comm_spawn()"]
    ompi_dpm_spawn["ompi_dpm_spawn()"]
    
    subgraph "Spawn Process"
        parse_info["Parse MPI_Info"]
        construct_apps["Construct pmix_app_t"]
        pmix_spawn["PMIx_Spawn()"]
        create_comm["Create intercommunicator"]
    end
    
    subgraph "Info Processing"
        hostfiles["hostfile/add-host"]
        mapping["map_by/rank_by/bind_to"]
        env_vars["Environment variables"]
        working_dir["Working directory"]
    end
    
    spawn_call --> ompi_dpm_spawn
    ompi_dpm_spawn --> parse_info
    parse_info --> hostfiles
    parse_info --> mapping
    parse_info --> env_vars
    parse_info --> working_dir
    
    parse_info --> construct_apps
    construct_apps --> pmix_spawn
    pmix_spawn --> create_comm
```

**Sources:** [ompi/dpm/dpm.c:827-900](), [ompi/dpm/dpm.c:900-1200]()

### Connect/Accept Operations

The `ompi_dpm_connect_accept()` function implements both `MPI_Comm_connect()` and `MPI_Comm_accept()`:

```mermaid
graph LR
    connect_side["MPI_Comm_connect()"]
    accept_side["MPI_Comm_accept()"]
    connect_accept["ompi_dpm_connect_accept()"]
    
    subgraph "Connection Process"
        publish_info["Publish participant list"]
        exchange_data["Exchange via PMIx"]
        build_comm["Build intercommunicator"]
        activate_comm["Activate collective ops"]
    end
    
    connect_side --> connect_accept
    accept_side --> connect_accept
    connect_accept --> publish_info
    publish_info --> exchange_data
    exchange_data --> build_comm
    build_comm --> activate_comm
```

**Sources:** [ompi/dpm/dpm.c:103-562]()

### Key DPM Functions

| Function | Purpose | Key Operations |
|----------|---------|----------------|
| `ompi_dpm_spawn()` | Spawn new processes | Parse info, construct apps, PMIx_Spawn |
| `ompi_dpm_connect_accept()` | Connect/accept operations | Exchange participant lists, build comm |
| `ompi_dpm_disconnect()` | Disconnect processes | PMIx_Fence barrier |
| `start_dvm()` | Start distributed virtual machine | Launch PRRTE DVM if needed |

**Sources:** [ompi/dpm/dpm.c:827-1400](), [ompi/dpm/dpm.c:607-659](), [ompi/dpm/dpm.c:78-79]()

## Process Information and Naming

Open MPI maintains comprehensive process information through the `opal_process_info_t` structure and related naming schemes.

### Process Name Structure

```mermaid
graph TB
    subgraph "Process Naming"
        proc_name["opal_process_name_t"]
        jobid["opal_jobid_t jobid"]
        vpid["opal_vpid_t vpid"]
    end
    
    subgraph "PMIx Mapping"
        pmix_proc["pmix_proc_t"]
        nspace["char nspace[PMIX_MAX_NSLEN+1]"]
        rank["pmix_rank_t rank"]
    end
    
    proc_name --> jobid
    proc_name --> vpid
    
    pmix_proc --> nspace
    pmix_proc --> rank
    
    jobid -.-> nspace
    vpid -.-> rank
```

**Sources:** [opal/util/proc.h:89-100](), [opal/mca/pmix/pmix-internal.h:51-56]()

### Process Information Structure

The `opal_process_info_t` structure contains comprehensive information about the current process:

| Field | Type | Purpose |
|-------|------|---------|
| `my_name` | `opal_process_name_t` | Process identifier |
| `myprocid` | `pmix_proc_t` | PMIx process identifier |
| `nodename` | `char*` | Node hostname |
| `num_procs` | `uint32_t` | Total processes in job |
| `my_local_rank` | `uint16_t` | Rank on local node |
| `my_node_rank` | `uint16_t` | Node-relative rank |
| `app_num` | `uint32_t` | Application number |
| `proc_session_dir` | `char*` | Process session directory |

**Sources:** [opal/util/proc.h:109-136](), [opal/util/proc.c:34-60]()

### Runtime Process Information Initialization

The process information is populated during `ompi_rte_init()`:

```mermaid
graph TB
    rte_init["ompi_rte_init()"]
    pmix_init["PMIx_Init()"]
    
    subgraph "Process Info Retrieval"
        hostname["PMIX_HOSTNAME"]
        local_rank["PMIX_LOCAL_RANK"]
        node_rank["PMIX_NODE_RANK"]
        job_size["PMIX_JOB_SIZE"]
        app_num["PMIX_APPNUM"]
    end
    
    subgraph "Session Directories"
        top_session["PMIX_TMPDIR"]
        job_session["PMIX_NSDIR"]
        proc_session["PMIX_PROCDIR"]
    end
    
    rte_init --> pmix_init
    pmix_init --> hostname
    pmix_init --> local_rank
    pmix_init --> node_rank
    pmix_init --> job_size
    pmix_init --> app_num
    
    pmix_init --> top_session
    pmix_init --> job_session
    pmix_init --> proc_session
```

**Sources:** [ompi/runtime/ompi_rte.c:622-840](), [ompi/runtime/ompi_rte.c:650-731]()

---

# Page: Hardware Locality (HWLOC)

# Hardware Locality (HWLOC)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ompi/mpiext/affinity/c/mpiext_affinity_str.c](ompi/mpiext/affinity/c/mpiext_affinity_str.c)
- [opal/mca/hwloc/base/base.h](opal/mca/hwloc/base/base.h)
- [opal/mca/hwloc/base/help-opal-hwloc-base.txt](opal/mca/hwloc/base/help-opal-hwloc-base.txt)
- [opal/mca/hwloc/base/hwloc_base_frame.c](opal/mca/hwloc/base/hwloc_base_frame.c)
- [opal/mca/hwloc/base/hwloc_base_util.c](opal/mca/hwloc/base/hwloc_base_util.c)

</details>



## Purpose and Scope

Hardware Locality (HWLOC) is a critical subsystem in Open MPI that provides hardware topology detection, representation, and management capabilities. It enables Open MPI components to discover and leverage the underlying hardware architecture, including processors, cores, hardware threads, memory hierarchies, and NUMA nodes. HWLOC is essential for optimal process placement, memory binding, and topology-aware collective operations.

This page describes the HWLOC subsystem implementation in Open MPI, its integration with the runtime environment, and how it's used throughout the codebase. For information about the runtime process management and PMIx, see [Process Management Interface (PMIx)](#2.3).

## Hardware Topology Representation

HWLOC represents hardware topology as a hierarchical tree of objects representing different hardware resources.

```mermaid
graph TD
    subgraph "HWLOC Topology Hierarchy"
        Machine["Machine"]
        NUMA["NUMA Node"]
        Socket["Socket"]
        L3["L3 Cache"]
        L2["L2 Cache"]
        L1["L1 Cache"]
        Core["Core"]
        PU["Processing Unit (HW Thread)"]
        
        Machine --> NUMA
        NUMA --> Socket
        Socket --> L3
        L3 --> L2
        L2 --> L1
        L1 --> Core
        Core --> PU
    end
```

Sources: [opal/mca/hwloc/base/hwloc_base_util.c:341-433](), [ompi/mpiext/affinity/c/mpiext_affinity_str.c:100-169]()

The HWLOC subsystem discovers this hierarchy at runtime and provides a unified interface for accessing and navigating it. The actual hierarchy may vary depending on the system architecture. For example, some systems might not have NUMA nodes or might have different cache levels.

### Key HWLOC Object Types

HWLOC defines various object types to represent different hardware components:

| Object Type | Description | Identification in Code |
|-------------|-------------|------------------------|
| HWLOC_OBJ_MACHINE | Whole system | Machine or root object |
| HWLOC_OBJ_NUMA | NUMA node (group of cores with local memory) | NM in locality strings |
| HWLOC_OBJ_SOCKET | Physical socket/package | SK in locality strings |
| HWLOC_OBJ_L3CACHE | Level 3 cache | L3 in locality strings |
| HWLOC_OBJ_L2CACHE | Level 2 cache | L2 in locality strings |
| HWLOC_OBJ_L1CACHE | Level 1 cache | L1 in locality strings |
| HWLOC_OBJ_CORE | Physical core | CR in locality strings |
| HWLOC_OBJ_PU | Processing Unit (hardware thread) | HT in locality strings |

Sources: [opal/mca/hwloc/base/hwloc_base_util.c:548-592](), [ompi/mpiext/affinity/c/mpiext_affinity_str.c:142-166]()

## Architecture and Integration

### HWLOC Components in Open MPI

```mermaid
graph TB
    subgraph "Open MPI Runtime Environment"
        PRRTE["Process RunTime Environment (PRRTE)"]
        PMIx["Process Management Interface (PMIx)"]
        HWLOC["Hardware Locality (HWLOC)"]
        
        PRRTE --> HWLOC
        PRRTE --> PMIx
        PMIx --> HWLOC
        
        subgraph "MPI Layer"
            MPI_Apps["MPI Applications"]
            OMPI["Open MPI API Implementation"]
            
            MPI_Apps --> OMPI
            OMPI --> |"queries topology"| HWLOC
        end
        
        subgraph "HWLOC Components"
            Base["HWLOC Base Layer"]
            Util["HWLOC Utilities"]
            TopoDisc["Topology Discovery"]
            XMLParse["XML Topology Parser"]
            Binding["CPU/Memory Binding"]
            
            Base --> Util
            Base --> TopoDisc
            Base --> XMLParse
            Base --> Binding
        end
        
        HWLOC --> Base
    end
```

Sources: [opal/mca/hwloc/base/hwloc_base_frame.c:13-172](), [opal/mca/hwloc/base/hwloc_base_util.c:32-67]()

### Initialization Flow

The HWLOC subsystem is initialized through `opal_hwloc_base_get_topology()`, which attempts multiple strategies for obtaining the hardware topology.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant OMPI as "Open MPI"
    participant Base as "opal_hwloc_base_get_topology()"
    participant PMIx as "PMIx MODEX"
    participant SHMem as "hwloc_shmem_topology_adopt()"
    participant Discovery as "hwloc_topology_load()"
    
    App->>OMPI: MPI_Init
    OMPI->>Base: opal_hwloc_base_get_topology()
    
    alt HWLOC v2.0+ shared memory
        Base->>PMIx: OPAL_MODEX_RECV PMIX_HWLOC_SHMEM_*
        PMIx-->>Base: shmemfile, addr, size
        Base->>SHMem: hwloc_shmem_topology_adopt()
        SHMem-->>Base: opal_hwloc_topology
        Note over Base: opal_hwloc_topo_in_shmem = true
    else XML from PMIx
        Base->>PMIx: OPAL_MODEX_RECV PMIX_HWLOC_XML_V2/V1
        PMIx-->>Base: XML string
        Base->>Base: hwloc_topology_set_xmlbuffer()
        Base->>Base: opal_hwloc_base_topology_set_flags()
        Base->>Discovery: hwloc_topology_load()
    else Direct discovery
        Base->>Base: hwloc_topology_init()
        Base->>Base: opal_hwloc_base_topology_set_flags()
        Base->>Discovery: hwloc_topology_load()
        Base->>Base: opal_hwloc_base_filter_cpus()
    end
    
    Base->>Base: fill_cache_line_size()
    Base->>Base: opal_hwloc_base_set_local_cpuset()
    Base-->>OMPI: OPAL_SUCCESS
```

Sources: [opal/mca/hwloc/base/hwloc_base_util.c:191-333]()

## Core Functionality

### Topology Discovery and Management

The HWLOC subsystem provides several key functions for accessing and managing the hardware topology:

#### Core Functions

| Function | Purpose | Key Parameters |
|----------|---------|----------------|
| `opal_hwloc_base_get_topology()` | Initialize topology from shmem, PMIx XML, or direct discovery | None |
| `opal_hwloc_base_get_nbobjs_by_type()` | Count objects by type in topology | `hwloc_obj_type_t target`, `opal_hwloc_resource_type_t rtype` |
| `opal_hwloc_base_get_obj_by_type()` | Retrieve specific object by type and index | `hwloc_obj_type_t target`, `unsigned int instance` |
| `opal_hwloc_base_filter_cpus()` | Filter CPUs based on online/allowed/user constraints | `hwloc_topology_t topo` |
| `fill_cache_line_size()` | Detect and set `opal_cache_line_size` from L1/L2 caches | None |

#### Resource Type Enumeration

The `opal_hwloc_resource_type_t` enum controls how objects are counted and accessed:

- `OPAL_HWLOC_LOGICAL`: Logical indexing (default hwloc behavior)
- `OPAL_HWLOC_PHYSICAL`: Physical indexing using `os_index` 
- `OPAL_HWLOC_AVAILABLE`: Only objects within available CPU set

The `df_search()` function implements depth-first search logic for locating objects with different resource types.

Sources: [opal/mca/hwloc/base/hwloc_base_util.c:191-333](), [opal/mca/hwloc/base/hwloc_base_util.c:436-514](), [opal/mca/hwloc/base/hwloc_base_util.c:519-545](), [opal/mca/hwloc/base/hwloc_base_util.c:341-434]()

### CPU Binding and Affinity

HWLOC provides functions for managing CPU binding and retrieving affinity information:

#### Binding Functions

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `opal_hwloc_base_set_local_cpuset()` | Set `opal_hwloc_my_cpuset` for current process | Uses `hwloc_get_cpubind()` or falls back to root cpuset |
| `opal_hwloc_compute_relative_locality()` | Calculate locality between two location strings | Compares NUMA, socket, cache, core, and thread locality |

#### Locality String Format

Locality strings encode hardware binding information using prefixed notation:

- `NM`: NUMA nodes (e.g., `NM0,1`)
- `SK`: Sockets (e.g., `SK0`) 
- `L3`/`L2`/`L1`: Cache levels (e.g., `L30`)
- `CR`: Cores (e.g., `CR0-3`)
- `HT`: Hardware threads (e.g., `HT0-7`)

The `opal_hwloc_base_get_location()` function extracts specific location components from these strings.

#### Process Binding Detection

```mermaid
graph TD
    hwloc_get_cpubind["hwloc_get_cpubind()"] --> success{"Success?"}
    success -->|"Yes"| compare["Compare with root cpuset"]
    success -->|"No"| unbound["Process not bound"]
    compare --> bound["Process bound to subset"]
    compare --> unbound
    
    opal_hwloc_base_set_local_cpuset --> hwloc_get_cpubind
    bound --> opal_hwloc_my_cpuset["opal_hwloc_my_cpuset"]
    unbound --> root_cpuset["Use root->cpuset"]
    root_cpuset --> opal_hwloc_my_cpuset
```

Sources: [opal/mca/hwloc/base/hwloc_base_util.c:172-189](), [opal/mca/hwloc/base/hwloc_base_util.c:605-668](), [opal/mca/hwloc/base/hwloc_base_util.c:547-603]()

### Representation of CPU Sets and Bitmaps

HWLOC uses bitmaps to represent sets of CPUs. These bitmaps allow for efficient operations on CPU sets, such as unions, intersections, and tests for inclusion.

```mermaid
graph TD
    subgraph "CPU Set Representation"
        Bitmap["hwloc_bitmap_t"]
        CPU0["CPU 0"]
        CPU1["CPU 1"]
        CPU2["CPU 2"]
        CPUn["CPU n"]
        
        Bitmap -->|"bit 0"| CPU0
        Bitmap -->|"bit 1"| CPU1
        Bitmap -->|"bit 2"| CPU2
        Bitmap -->|"bit n"| CPUn
    end
```

Sources: [opal/mca/hwloc/base/hwloc_base_util.c:407-431](), [opal/mca/hwloc/base/hwloc_base_util.c:625-667]()

## Memory Management and Caching

HWLOC integrates with Open MPI's memory management for performance optimization:

### Cache Line Size Detection

The `fill_cache_line_size()` function automatically detects the optimal cache line size by examining the hardware topology:

```mermaid
graph TD
    fill_cache_line_size --> check_l2["Check L2 caches"]
    check_l2 --> get_obj["opal_hwloc_base_get_obj_by_type(HWLOC_OBJ_L2CACHE)"]
    get_obj --> found_l2{"L2 cache found?"}
    found_l2 -->|"Yes"| extract_linesize["Extract obj->attr->cache.linesize"]
    found_l2 -->|"No"| check_l1["Check L1 caches"]
    check_l1 --> get_l1["opal_hwloc_base_get_obj_by_type(HWLOC_OBJ_L1CACHE)"]
    extract_linesize --> set_global["Set opal_cache_line_size"]
    get_l1 --> set_global
```

### Memory Binding Policies

The `opal_hwloc_base_mbfa_t` enum defines memory binding failure actions:

| Policy | Value | Behavior |
|--------|-------|----------|
| `OPAL_HWLOC_BASE_MBFA_SILENT` | 0 | Continue silently on binding failure |
| `OPAL_HWLOC_BASE_MBFA_WARN` | 1 | Warn once per process, continue execution |
| `OPAL_HWLOC_BASE_MBFA_ERROR` | 2 | Abort job on binding failure |

Sources: [opal/mca/hwloc/base/hwloc_base_util.c:67-103](), [opal/mca/hwloc/base/hwloc_base_frame.c:44-47](), [opal/mca/hwloc/base/hwloc_base_frame.c:56-81]()

## Integration with MPI Applications

### MPI Extensions for Affinity

Open MPI provides MPI extensions for querying affinity information through the HWLOC subsystem:

#### `OMPI_Affinity_str()` Function

```mermaid
graph TD
    OMPI_Affinity_str --> fmt_check{"Format type?"}
    fmt_check -->|"OMPI_AFFINITY_RSRC_STRING_FMT"| rsrc_funcs["Resource string functions"]
    fmt_check -->|"OMPI_AFFINITY_LAYOUT_FMT"| layout_funcs["Layout string functions"]
    
    rsrc_funcs --> get_rsrc_ompi_bound
    rsrc_funcs --> get_rsrc_current_binding  
    rsrc_funcs --> get_rsrc_exists
    
    layout_funcs --> get_layout_ompi_bound
    layout_funcs --> get_layout_current_binding
    layout_funcs --> get_layout_exists
    
    get_rsrc_current_binding --> cset2str["cset2str()"]
    get_layout_current_binding --> cset2mapstr["cset2mapstr()"]
    cset2str --> build_map["build_map()"]
    cset2mapstr --> socket_iteration["Iterate sockets/cores/PUs"]
```

#### Output Formats

**Resource String Format** (`cset2str`):
- Example: `"socket 0[core 1[hwt 0-1]], socket 1[core 0[hwt 2-3]]"`
- Uses `build_map()` to create 2D socket×core matrix
- `bitmap2rangestr()` converts PU bitmaps to range notation

**Layout Format** (`cset2mapstr`):  
- Example: `"[B./..][../BB]"`
- Key: `[]` = socket, `/` = core boundary, `.` = unbound PU, `B` = bound PU
- Directly iterates hwloc objects with `hwloc_get_obj_inside_cpuset_by_type()`

#### Integration with Process Information

The affinity extension integrates with Open MPI's process binding state:
- `ompi_rte_proc_is_bound`: Whether OMPI bound the process
- `opal_process_info.cpuset`: Process binding from runtime
- `hwloc_get_cpubind()`: Current OS-level binding

Sources: [ompi/mpiext/affinity/c/mpiext_affinity_str.c:56-93](), [ompi/mpiext/affinity/c/mpiext_affinity_str.c:245-288](), [ompi/mpiext/affinity/c/mpiext_affinity_str.c:349-398](), [ompi/mpiext/affinity/c/mpiext_affinity_str.c:100-170]()

## Hardware Topology Data Structures

HWLOC maintains several important data structures for representing and managing hardware topology:

### Global Variables

| Variable | Type | Purpose |
|----------|------|---------|
| `opal_hwloc_topology` | `hwloc_topology_t` | Global hwloc topology object |
| `opal_hwloc_my_cpuset` | `hwloc_cpuset_t` | CPU set for current process |
| `opal_hwloc_base_mbfa` | `opal_hwloc_base_mbfa_t` | Memory binding failure action policy |
| `opal_hwloc_topo_in_shmem` | `bool` | Whether topology is in shared memory |

### Object Data Classes

#### `opal_hwloc_obj_data_t`
Attached to individual hwloc objects as userdata:
- `npus_calculated`: Whether PU count is computed
- `npus`: Number of processing units  
- `idx`: Object index (UINT_MAX if unset)
- `num_bound`: Number of bound processes

#### `opal_hwloc_summary_t` 
Caches object counts by type to avoid repeated topology traversal:
- `type`: hwloc object type
- `cache_level`: Cache level for cache objects
- `num_objs`: Cached count of objects
- `rtype`: Resource type (`OPAL_HWLOC_LOGICAL/PHYSICAL/AVAILABLE`)
- `sorted_by_dist_list`: Distance-sorted object list

#### `opal_hwloc_topo_data_t`
Root-level topology metadata:
- `available`: Available CPU set bitmap
- `summaries`: List of `opal_hwloc_summary_t` cache entries
- `userdata`: Additional user data pointer

```mermaid
graph TD
    hwloc_topology_t --> root_obj["hwloc root object"]
    root_obj --> userdata["obj->userdata"]
    userdata --> opal_hwloc_topo_data_t
    opal_hwloc_topo_data_t --> summaries["summaries list"]
    summaries --> opal_hwloc_summary_t
    summaries --> available["available cpuset"]
    
    child_obj["hwloc child objects"] --> child_userdata["obj->userdata"]
    child_userdata --> opal_hwloc_obj_data_t
```

Sources: [opal/mca/hwloc/base/hwloc_base_frame.c:36-42](), [opal/mca/hwloc/base/hwloc_base_frame.c:174-217](), [opal/mca/hwloc/base/hwloc_base_util.c:65-66]()

## Error Handling

HWLOC provides configuration options for handling memory binding failures:

1. **Silent**: Continue without reporting the error.
2. **Warn**: Report the error but continue execution.
3. **Error**: Abort the job on binding failure.

These options are controlled by the `opal_hwloc_base_mbfa` variable.

Sources: [opal/mca/hwloc/base/hwloc_base_frame.c:40-46](), [opal/mca/hwloc/base/hwloc_base_frame.c:62-74]()

## Conclusion

The Hardware Locality (HWLOC) subsystem is a critical component of Open MPI that provides hardware topology detection, representation, and management capabilities. It enables efficient process placement, memory binding, and topology-aware collective operations. By understanding the underlying hardware architecture, Open MPI can make optimal decisions about resource utilization, leading to improved performance for MPI applications.

---

# Page: PMIx Integration

# PMIx Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contrib/update-my-copyright.pl](contrib/update-my-copyright.pl)
- [opal/mca/pmix/base/Makefile.am](opal/mca/pmix/base/Makefile.am)
- [opal/mca/pmix/base/base.h](opal/mca/pmix/base/base.h)
- [opal/mca/pmix/base/pmix_base_fns.c](opal/mca/pmix/base/pmix_base_fns.c)
- [opal/mca/pmix/base/pmix_base_frame.c](opal/mca/pmix/base/pmix_base_frame.c)

</details>



This document covers Open MPI's integration with the Process Management Interface (PMIx), which provides scalable process coordination and data exchange services. PMIx serves as a standardized interface between applications and process management systems, enabling features like distributed data sharing, process monitoring, and coordinated startup/shutdown operations.

For information about the underlying process management system that works with PMIx, see [Process Management](#3.2). For details about the broader runtime initialization that uses PMIx services, see [OPAL Initialization](#3.1).

## Architecture Overview

The PMIx integration in Open MPI is implemented through the OPAL MCA (Modular Component Architecture) framework, providing a modular interface to different PMIx implementations. The integration layer handles translation between OPAL's internal data structures and PMIx standard interfaces.

```mermaid
graph TB
    subgraph "Application Layer"
        MPI_App["MPI Application"]
        SHMEM_App["OpenSHMEM Application"]
    end
    
    subgraph "OMPI Runtime Layer"
        OMPI_Init["ompi_mpi_init"]
        OPAL_Init["opal_init"]
        Process_Info["opal_process_info"]
    end
    
    subgraph "PMIx Integration Layer"
        PMIx_Base["opal_pmix_base_framework"]
        PMIx_Fns["opal_pmix_base_fns.c"]
        Exchange["opal_pmix_base_exchange"]
        Convert["opal_pmix_convert_*"]
    end
    
    subgraph "PMIx Library"
        PMIx_API["PMIx_Init/PMIx_Finalize"]
        PMIx_Publish["PMIx_Publish"]
        PMIx_Lookup["PMIx_Lookup"]
        PMIx_Exchange["PMIx_Job_control_nb"]
    end
    
    subgraph "Process Manager"
        PRRTE["PRRTE Runtime"]
        Native_Launch["Native Launch Detection"]
    end
    
    MPI_App --> OMPI_Init
    SHMEM_App --> OPAL_Init
    OMPI_Init --> OPAL_Init
    OPAL_Init --> PMIx_Base
    
    PMIx_Base --> PMIx_Fns
    PMIx_Fns --> Exchange
    PMIx_Fns --> Convert
    
    Exchange --> PMIx_Publish
    Exchange --> PMIx_Lookup
    Convert --> PMIx_Exchange
    
    PMIx_API --> PRRTE
    PMIx_Publish --> PRRTE
    PMIx_Lookup --> PRRTE
    
    Native_Launch --> Process_Info
    PRRTE --> Process_Info
```

Sources: [opal/mca/pmix/base/pmix_base_frame.c:100-113](), [opal/mca/pmix/base/pmix_base_fns.c:45-80](), [opal/mca/pmix/base/base.h:38-45]()

## Core Integration Components

The PMIx integration consists of several key components that provide different aspects of functionality:

```mermaid
graph TB
    subgraph "Framework Management"
        Base_Framework["opal_pmix_base_framework"]
        Base_Register["opal_pmix_base_frame_register"]
        Base_Open["opal_pmix_base_frame_open"]
        Base_Close["opal_pmix_base_frame_close"]
    end
    
    subgraph "Data Exchange"
        Exchange_Func["opal_pmix_base_exchange"]
        Publish_Op["PMIx_Publish"]
        Lookup_Op["PMIx_Lookup"]
        Timeout_Mgmt["timeout management"]
    end
    
    subgraph "Parameter Translation"
        Translate_Params["translate_params"]
        Check_PMIx_Param["check_pmix_param"]
        Check_Overlap["check_pmix_overlap"]
        Env_Variables["OMPI_MCA_* → PMIX_MCA_*"]
    end
    
    subgraph "Namespace Management"
        Setup_Tracker["opal_pmix_setup_nspace_tracker"]
        Convert_Nspace["opal_pmix_convert_nspace"]
        Convert_Jobid["opal_pmix_convert_jobid"]
        Local_Nspaces["localnspaces list"]
    end
    
    subgraph "Status Conversion"
        Convert_RC["opal_pmix_convert_rc"]
        Convert_Status["opal_pmix_convert_status"]
        Convert_State["opal_pmix_convert_state"]
        Convert_PState["opal_pmix_convert_pstate"]
    end
    
    Base_Framework --> Base_Register
    Base_Framework --> Base_Open
    Base_Framework --> Base_Close
    
    Exchange_Func --> Publish_Op
    Exchange_Func --> Lookup_Op
    Exchange_Func --> Timeout_Mgmt
    
    Translate_Params --> Check_PMIx_Param
    Translate_Params --> Check_Overlap
    Translate_Params --> Env_Variables
    
    Setup_Tracker --> Convert_Nspace
    Setup_Tracker --> Convert_Jobid
    Setup_Tracker --> Local_Nspaces
    
    Convert_RC --> Convert_Status
    Convert_State --> Convert_PState
```

Sources: [opal/mca/pmix/base/pmix_base_frame.c:45-117](), [opal/mca/pmix/base/pmix_base_fns.c:45-680]()

## Parameter Translation System

The PMIx integration includes a sophisticated parameter translation system that converts Open MPI MCA parameters to their PMIx equivalents, particularly important for direct launch scenarios where PRRTE is not involved.

### Translation Flow

```mermaid
graph TD
    subgraph "Launch Detection"
        Check_Launch["Check PRTE_LAUNCHED env var"]
        Native_Launch["opal_process_info.nativelaunch = true"]
        Direct_Launch["Direct launch detected"]
    end
    
    subgraph "Parameter Sources"
        Env_Vars["Environment Variables<br/>OMPI_MCA_*"]
        User_Config["~/.openmpi/mca-params.conf"]
        System_Config["$OMPIHOME/etc/openmpi-mca-params.conf"]
    end
    
    subgraph "Translation Logic"
        Check_Param["check_pmix_param()"]
        Check_Overlap["check_pmix_overlap()"]
        Translate_Main["translate_params()"]
        Set_PMIx_Env["setenv(PMIX_MCA_*, value)"]
    end
    
    subgraph "Parameter Categories"
        Direct_Map["Direct mapping<br/>pmix_* → PMIX_MCA_*"]
        Overlap_Map["Overlap mapping<br/>dl_* → PMIX_MCA_pdl_*<br/>oob_* → PMIX_MCA_ptl_*"]
        Special_Map["Special cases<br/>if_* → PMIX_MCA_pif_*<br/>hwloc_* → PMIX_MCA_hwloc_*"]
    end
    
    Check_Launch --> Native_Launch
    Check_Launch --> Direct_Launch
    Direct_Launch --> Translate_Main
    
    Translate_Main --> Env_Vars
    Translate_Main --> User_Config
    Translate_Main --> System_Config
    
    Env_Vars --> Check_Param
    User_Config --> Check_Param
    System_Config --> Check_Overlap
    
    Check_Param --> Direct_Map
    Check_Overlap --> Overlap_Map
    Check_Overlap --> Special_Map
    
    Direct_Map --> Set_PMIx_Env
    Overlap_Map --> Set_PMIx_Env
    Special_Map --> Set_PMIx_Env
```

Sources: [opal/mca/pmix/base/pmix_base_fns.c:238-247](), [opal/mca/pmix/base/pmix_base_fns.c:143-226](), [opal/mca/pmix/base/pmix_base_fns.c:102-137]()

### Parameter Mapping Rules

| OMPI Parameter Pattern | PMIx Parameter Pattern | Function |
|------------------------|------------------------|----------|
| `OMPI_MCA_pmix_*` | `PMIX_MCA_*` | `check_pmix_param()` |
| `OMPI_MCA_dl_*` | `PMIX_MCA_pdl_*` | `check_pmix_overlap()` |
| `OMPI_MCA_oob_*` | `PMIX_MCA_ptl_*` | `check_pmix_overlap()` |
| `OMPI_MCA_if_*` | `PMIX_MCA_pif_*` | `check_pmix_overlap()` |
| `OMPI_MCA_hwloc_*` | `PMIX_MCA_hwloc_*` | `check_pmix_overlap()` |

Sources: [opal/mca/pmix/base/pmix_base_fns.c:82-137]()

## Data Exchange Mechanisms

The PMIx integration provides distributed data exchange capabilities through the `opal_pmix_base_exchange` function, which implements a publish-lookup pattern for sharing information across processes.

```mermaid
sequenceDiagram
    participant Client1 as "Process A"
    participant PMIx_Lib as "PMIx Library"
    participant Server as "PMIx Server"
    participant Client2 as "Process B"
    
    Client1->>PMIx_Lib: opal_pmix_base_exchange(indat, outdat, timeout)
    PMIx_Lib->>PMIx_Lib: PMIX_INFO_LOAD(persistence=FIRST_READ)
    PMIx_Lib->>Server: PMIx_Publish(info, session_scope)
    PMIx_Lib->>PMIx_Lib: PMIX_INFO_LOAD(WAIT=true, timeout)
    PMIx_Lib->>Server: PMIx_Lookup(outdat, WAIT, timeout)
    
    Note over Client2,Server: Process B publishes its data
    Client2->>Server: PMIx_Publish(data)
    
    Server->>PMIx_Lib: Data available
    PMIx_Lib->>Client1: Return converted status
    Client1->>Client1: opal_pmix_convert_status(rc)
```

Sources: [opal/mca/pmix/base/pmix_base_fns.c:45-80](), [opal/mca/pmix/base/pmix_base_fns.c:414-505]()

## Namespace and Process Management

The PMIx integration maintains a mapping between Open MPI's job identifiers and PMIx namespace identifiers through a tracking system.

### Namespace Conversion System

```mermaid
graph TD
    subgraph "Initialization"
        Setup_Tracker["opal_pmix_setup_nspace_tracker()"]
        Check_PRRTE["Check PRTE_LAUNCHED env"]
        Init_List["OBJ_CONSTRUCT(&localnspaces)"]
    end
    
    subgraph "Conversion Operations"
        Convert_To_NS["opal_pmix_convert_jobid()"]
        Convert_To_Job["opal_pmix_convert_nspace()"]
        Cache_Lookup["Search localnspaces list"]
        Hash_Compute["OPAL_HASH_STR(nspace)"]
    end
    
    subgraph "Data Structures"
        Nptr_Type["opal_nptr_t"]
        JobID["opal_jobid_t jobid"]
        NSpace["pmix_nspace_t nspace"]
        List_Entry["opal_list_item_t super"]
    end
    
    subgraph "Namespace Format"
        NS_Pattern["namespace@localjob"]
        Hash_Job["hash32 computation"]
        JobFam["jobfam (16-bit)"]
        LocalJob["localjob (16-bit)"]
    end
    
    Setup_Tracker --> Check_PRRTE
    Setup_Tracker --> Init_List
    
    Convert_To_NS --> Cache_Lookup
    Convert_To_Job --> Cache_Lookup
    Convert_To_Job --> Hash_Compute
    
    Cache_Lookup --> Nptr_Type
    Nptr_Type --> JobID
    Nptr_Type --> NSpace
    Nptr_Type --> List_Entry
    
    Hash_Compute --> NS_Pattern
    NS_Pattern --> Hash_Job
    Hash_Job --> JobFam
    Hash_Job --> LocalJob
```

Sources: [opal/mca/pmix/base/pmix_base_fns.c:237-328](), [opal/mca/pmix/base/pmix_base_fns.c:228-235]()

### Process State Mapping

The integration provides bidirectional conversion between OPAL process states and PMIx process states:

| OPAL State | PMIx State | Description |
|------------|------------|-------------|
| 0 | `PMIX_PROC_STATE_UNDEF` | Undefined |
| 1 | `PMIX_PROC_STATE_LAUNCH_UNDERWAY` | Launch in progress |
| 4 | `PMIX_PROC_STATE_RUNNING` | Process running |
| 5 | `PMIX_PROC_STATE_CONNECTED` | Connected to runtime |
| 52 | `PMIX_PROC_STATE_ABORTED` | Process aborted |
| 58 | `PMIX_PROC_STATE_CALLED_ABORT` | Process called abort |

Sources: [opal/mca/pmix/base/pmix_base_fns.c:507-594]()

## Configuration and Framework Management

The PMIx framework is configured through the standard MCA variable system with specific parameters controlling its behavior:

### Framework Configuration

```mermaid
graph TB
    subgraph "Framework Registration"
        Register_Func["opal_pmix_base_frame_register()"]
        Async_Modex["async_modex parameter"]
        Collect_Data["collect_data parameter"] 
        Exchange_Timeout["exchange_timeout parameter"]
    end
    
    subgraph "Framework Lifecycle"
        Open_Func["opal_pmix_base_frame_open()"]
        Close_Func["opal_pmix_base_frame_close()"]
        Components_Open["mca_base_framework_components_open()"]
        Components_Close["mca_base_framework_components_close()"]
    end
    
    subgraph "Runtime State"
        Base_Struct["opal_pmix_base_t"]
        Event_Base["evbase pointer"]
        Timeout_Val["timeout value"]
        Init_Flag["initialized flag"]
        Lock_Struct["opal_pmix_lock_t"]
    end
    
    subgraph "Hostname Service"
        Hostname_Func["opal_get_proc_hostname_using_pmix()"]
        Modex_Recv["OPAL_MODEX_RECV_VALUE_OPTIONAL()"]
        PMIx_Hostname["PMIX_HOSTNAME key"]
    end
    
    Register_Func --> Async_Modex
    Register_Func --> Collect_Data
    Register_Func --> Exchange_Timeout
    
    Open_Func --> Components_Open
    Open_Func --> Event_Base
    Open_Func --> Hostname_Func
    Close_Func --> Components_Close
    
    Base_Struct --> Event_Base
    Base_Struct --> Timeout_Val
    Base_Struct --> Init_Flag
    Base_Struct --> Lock_Struct
    
    Hostname_Func --> Modex_Recv
    Modex_Recv --> PMIx_Hostname
```

Sources: [opal/mca/pmix/base/pmix_base_frame.c:45-117](), [opal/mca/pmix/base/pmix_base_frame.c:67-90](), [opal/mca/pmix/base/base.h:38-45]()

### MCA Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `opal_pmix_base_async_modex` | bool | false | Use asynchronous modex mode |
| `opal_pmix_collect_all_data` | bool | true | Collect all data during modex |
| `opal_pmix_base.timeout` | int | -1 | Exchange timeout in seconds |

Sources: [opal/mca/pmix/base/pmix_base_frame.c:47-62]()

---

# Page: MPI Implementation

# MPI Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Makefile.am](docs/Makefile.am)
- [docs/man-openmpi/man3/MPI_Get_hw_resource_info.3.rst](docs/man-openmpi/man3/MPI_Get_hw_resource_info.3.rst)
- [docs/man-openmpi/man3/index.rst](docs/man-openmpi/man3/index.rst)
- [ompi/communicator/comm.c](ompi/communicator/comm.c)
- [ompi/communicator/comm_cid.c](ompi/communicator/comm_cid.c)
- [ompi/communicator/comm_init.c](ompi/communicator/comm_init.c)
- [ompi/communicator/comm_request.c](ompi/communicator/comm_request.c)
- [ompi/communicator/comm_request.h](ompi/communicator/comm_request.h)
- [ompi/communicator/communicator.h](ompi/communicator/communicator.h)
- [ompi/communicator/help-comm.txt](ompi/communicator/help-comm.txt)
- [ompi/file/file.c](ompi/file/file.c)
- [ompi/file/file.h](ompi/file/file.h)
- [ompi/include/Makefile.am](ompi/include/Makefile.am)
- [ompi/include/mpi.h.in](ompi/include/mpi.h.in)
- [ompi/info/Makefile.am](ompi/info/Makefile.am)
- [ompi/info/info.c](ompi/info/info.c)
- [ompi/info/info.h](ompi/info/info.h)
- [ompi/info/info_memkind.c](ompi/info/info_memkind.c)
- [ompi/info/info_memkind.h](ompi/info/info_memkind.h)
- [ompi/instance/instance.c](ompi/instance/instance.c)
- [ompi/instance/instance.h](ompi/instance/instance.h)
- [ompi/mca/common/ompio/common_ompio_buffer.c](ompi/mca/common/ompio/common_ompio_buffer.c)
- [ompi/mca/osc/rdma/osc_rdma_accumulate.h](ompi/mca/osc/rdma/osc_rdma_accumulate.h)
- [ompi/mca/osc/rdma/osc_rdma_active_target.h](ompi/mca/osc/rdma/osc_rdma_active_target.h)
- [ompi/mca/osc/rdma/osc_rdma_passive_target.h](ompi/mca/osc/rdma/osc_rdma_passive_target.h)
- [ompi/mpi/c/Makefile.am](ompi/mpi/c/Makefile.am)
- [ompi/mpi/c/get_hw_resource_info.c.in](ompi/mpi/c/get_hw_resource_info.c.in)
- [ompi/mpi/c/win_allocate.c.in](ompi/mpi/c/win_allocate.c.in)
- [ompi/mpi/c/win_allocate_shared.c.in](ompi/mpi/c/win_allocate_shared.c.in)
- [ompi/mpi/c/win_create.c.in](ompi/mpi/c/win_create.c.in)
- [ompi/mpi/fortran/mpif-h/Makefile.am](ompi/mpi/fortran/mpif-h/Makefile.am)
- [ompi/mpi/fortran/mpif-h/get_hw_resource_info_f.c](ompi/mpi/fortran/mpif-h/get_hw_resource_info_f.c)
- [ompi/mpi/fortran/mpif-h/profile/Makefile.am](ompi/mpi/fortran/mpif-h/profile/Makefile.am)
- [ompi/mpi/fortran/mpif-h/prototypes_mpi.h](ompi/mpi/fortran/mpif-h/prototypes_mpi.h)
- [ompi/mpi/fortran/use-mpi-f08/Makefile.am](ompi/mpi/fortran/use-mpi-f08/Makefile.am)
- [ompi/mpi/fortran/use-mpi-f08/Makefile.prototype_files](ompi/mpi/fortran/use-mpi-f08/Makefile.prototype_files)
- [ompi/mpi/fortran/use-mpi-ignore-tkr/Makefile.am](ompi/mpi/fortran/use-mpi-ignore-tkr/Makefile.am)
- [ompi/mpi/fortran/use-mpi-ignore-tkr/Makefile.prototype_files](ompi/mpi/fortran/use-mpi-ignore-tkr/Makefile.prototype_files)
- [ompi/mpi/fortran/use-mpi-ignore-tkr/mpi-ignore-tkr-interfaces.h.in](ompi/mpi/fortran/use-mpi-ignore-tkr/mpi-ignore-tkr-interfaces.h.in)
- [ompi/mpi/fortran/use-mpi-ignore-tkr/mpi-ignore-tkr.F90](ompi/mpi/fortran/use-mpi-ignore-tkr/mpi-ignore-tkr.F90)
- [ompi/runtime/ompi_info_support.h](ompi/runtime/ompi_info_support.h)
- [ompi/win/win.c](ompi/win/win.c)
- [ompi/win/win.h](ompi/win/win.h)
- [opal/util/info.c](opal/util/info.c)
- [opal/util/info.h](opal/util/info.h)
- [opal/util/info_subscriber.c](opal/util/info_subscriber.c)

</details>



This page covers the core MPI functionality in Open MPI, including the fundamental MPI objects, API definitions with language bindings, and runtime initialization processes that enable MPI applications to run.

For communication system details, see [Communication Systems](5), and for the underlying runtime environment, see [Runtime Environment](3).


## MPI Objects

Open MPI implements the fundamental MPI abstractions as C structures that inherit from the OPAL object system. These objects form the core building blocks of MPI applications.

### MPI Object Hierarchy

```mermaid
classDiagram
    class opal_object_t {
        +opal_atomic_int32_t obj_reference_count
        +opal_class_t *obj_class
    }
    
    class opal_infosubscriber_t {
        +opal_info_t *s_info
        +opal_hash_table_t *s_subscriber_table
    }
    
    class ompi_communicator_t {
        +ompi_comm_extended_cid_t c_contextid
        +ompi_comm_extended_cid_block_t c_contextidb
        +uint32_t c_index
        +int c_my_rank
        +ompi_group_t *c_local_group
        +ompi_group_t *c_remote_group
        +uint32_t c_flags
        +char *c_name
        +mca_coll_base_module_t *c_coll
        +uint32_t c_assertions
        +ompi_errhandler_t *error_handler
        +opal_hash_table_t *c_keyhash
        +ompi_instance_t *instance
    }
    
    class ompi_info_t {
        +int i_f_to_c_index
        +opal_info_t info
    }
    
    class ompi_win_t {
        +ompi_group_t *w_group
        +int w_flavor
        +void *w_baseptr
        +size_t w_size
        +int w_disp_unit
        +opal_hash_table_t *w_keyhash
        +ompi_errhandler_t *error_handler
    }
    
    class ompi_file_t {
        +ompi_communicator_t *f_comm
        +char *f_filename
        +int f_amode
        +ompi_info_t *f_info
        +mca_io_base_module_t *f_io_selected_module
        +ompi_errhandler_t *error_handler
    }
    
    class ompi_request_t {
        +ompi_request_state_t req_state
        +bool req_complete
        +ompi_request_type_t req_type
        +ompi_status_public_t req_status
        +volatile bool req_free_called
        +ompi_communicator_t *req_mpi_object.comm
    }
    
    opal_object_t <|-- opal_infosubscriber_t
    opal_infosubscriber_t <|-- ompi_communicator_t
    opal_infosubscriber_t <|-- ompi_info_t
    opal_object_t <|-- ompi_win_t
    opal_object_t <|-- ompi_file_t
    opal_object_t <|-- ompi_request_t
```

Sources: [ompi/communicator/communicator.h:275-337](), [ompi/info/info.h:67-79](), [ompi/win/win.h:76-154](), [ompi/file/file.h:72-148](), [ompi/request/request.h:178-265]()

### Communicators

The `ompi_communicator_t` structure is the core of MPI communication operations. It manages process groups, context IDs, and collective operations.

#### Key Communicator Components

**Context ID Management**
- `c_contextid`: Extended context ID structure with `cid_base` and `cid_sub` fields
- `c_contextidb`: Block structure for managing context ID allocation
- `c_index`: Local index in the `ompi_mpi_communicators` pointer array

**Process Groups**
- `c_local_group`: Group containing local processes
- `c_remote_group`: Group containing remote processes (for intercommunicators)
- `c_my_rank`: Rank of the current process in this communicator

**Communication Infrastructure**
- `c_coll`: Collective operations module selected for this communicator
- `c_flags`: Flags indicating communicator properties (`OMPI_COMM_INTER`, `OMPI_COMM_CART`, etc.)
- `c_assertions`: User-provided optimization hints

#### Predefined Communicators

```mermaid
flowchart TB
    ompi_mpi_communicators["ompi_mpi_communicators<br/>opal_pointer_array_t"] --> world["Index 0<br/>ompi_mpi_comm_world"]
    ompi_mpi_communicators --> self["Index 1<br/>ompi_mpi_comm_self"]
    ompi_mpi_communicators --> null["Index 2<br/>ompi_mpi_comm_null"]
    
    world --> world_group["c_local_group<br/>All processes"]
    self --> self_group["c_local_group<br/>Current process only"]
    null --> null_group["c_local_group<br/>ompi_mpi_group_null"]
    
    world_group --> world_coll["c_coll<br/>Selected collective module"]
    self_group --> self_coll["c_coll<br/>Basic collective module"]
```

Sources: [ompi/communicator/comm_init.c:156-204](), [ompi/communicator/comm_init.c:214-332]()

### Context ID Allocation

Context IDs enable message matching by providing unique communicator identifiers. Open MPI uses an extended context ID system to support more communicators.

```mermaid
flowchart TB
    ompi_comm_nextcid["ompi_comm_nextcid()"] --> check_extended["Check if PML supports<br/>extended CIDs"]
    check_extended -->|"Yes"| ext_path["ompi_comm_nextcid_ext_nb()"]
    check_extended -->|"No"| legacy_path["Legacy CID algorithm"]
    
    ext_path --> new_block["Need new CID block?"]
    new_block -->|"Yes"| pmix_group["PMIx_Group_construct()"]
    new_block -->|"No"| allocate["Allocate from existing block"]
    
    pmix_group --> block_init["ompi_comm_extended_cid_block_initialize()"]
    block_init --> allocate
    
    legacy_path --> global_agreement["Global agreement via<br/>ompi_comm_allreduce_getnextcid()"]
    global_agreement --> assign_legacy["Assign context ID"]
    
    allocate --> assign_ext["Assign extended context ID"]
    assign_legacy --> done["Context ID assigned"]
    assign_ext --> done
```

Sources: [ompi/communicator/comm_cid.c:501-561](), [ompi/communicator/comm_cid.c:308-499](), [ompi/communicator/comm_cid.c:640-685]()

### Info Objects

The `ompi_info_t` structure implements MPI's key-value info objects, extending the OPAL info infrastructure with MPI-specific functionality.

**Key Info Objects**
- `ompi_mpi_info_null`: The `MPI_INFO_NULL` singleton
- `ompi_mpi_info_env`: The `MPI_INFO_ENV` object containing environment information

**Fortran Handle Translation**
- `i_f_to_c_index`: Index in `ompi_info_f_to_c_table` for Fortran bindings
- Translation between Fortran integer handles and C pointers

Sources: [ompi/info/info.c:92-124](), [ompi/info/info.h:67-85]()

### Windows

The `ompi_win_t` structure implements MPI's window objects for Remote Memory Access (RMA) operations.

**Window Flavors**
- `MPI_WIN_FLAVOR_CREATE`: Created with `MPI_Win_create`
- `MPI_WIN_FLAVOR_ALLOCATE`: Created with `MPI_Win_allocate`
- `MPI_WIN_FLAVOR_DYNAMIC`: Created with `MPI_Win_create_dynamic`
- `MPI_WIN_FLAVOR_SHARED`: Created with `MPI_Win_allocate_shared`

**Memory Models**
- `MPI_WIN_UNIFIED`: Unified memory model
- `MPI_WIN_SEPARATE`: Separate memory model

Sources: [ompi/win/win.c:82-151](), [ompi/win/win.h:76-154]()

### Files

The `ompi_file_t` structure implements MPI-IO file objects for parallel I/O operations.

**Key Components**
- `f_comm`: Communicator used for collective operations
- `f_filename`: Name of the file
- `f_amode`: Access mode flags
- `f_io_selected_module`: Selected I/O component module
- `f_info`: Info object with I/O hints

Sources: [ompi/file/file.c:67-129](), [ompi/file/file.h:72-148]()

### Requests

The `ompi_request_t` structure tracks asynchronous MPI operations.

**Request States**
- `OMPI_REQUEST_INVALID`
- `OMPI_REQUEST_INACTIVE`
- `OMPI_REQUEST_ACTIVE`

**Request Types**
- `OMPI_REQUEST_PML`: Point-to-point requests
- `OMPI_REQUEST_IO`: I/O requests
- `OMPI_REQUEST_WIN`: RMA requests
- `OMPI_REQUEST_COLL`: Collective requests

Sources: [ompi/request/request.h:178-265](), [ompi/request/request.c:1-50]()

## API Definitions and Language Bindings

Open MPI provides the MPI standard API through multiple language bindings, with C as the primary implementation and additional support for Fortran interfaces.

### MPI API Type System

The MPI API defines handles as opaque types that map to internal data structures. The type definitions in `mpi.h` establish this mapping:

#### MPI Handle Type Definitions

```mermaid
flowchart LR
    subgraph "mpi.h Type Definitions"
        MPI_Comm["typedef struct ompi_communicator_t *MPI_Comm"]
        MPI_Datatype["typedef struct ompi_datatype_t *MPI_Datatype"]
        MPI_Request["typedef struct ompi_request_t *MPI_Request"]
        MPI_Group["typedef struct ompi_group_t *MPI_Group"]
        MPI_Info["typedef struct ompi_info_t *MPI_Info"]
        MPI_Win["typedef struct ompi_win_t *MPI_Win"]
        MPI_File["typedef struct ompi_file_t *MPI_File"]
        MPI_Op["typedef struct ompi_op_t *MPI_Op"]
        MPI_Errhandler["typedef struct ompi_errhandler_t *MPI_Errhandler"]
    end
    
    subgraph "Internal Structures"
        ompi_communicator_t
        ompi_datatype_t
        ompi_request_t
        ompi_group_t
        ompi_info_t
        ompi_win_t
        ompi_file_t
        ompi_op_t
        ompi_errhandler_t
    end
    
    MPI_Comm --> ompi_communicator_t
    MPI_Datatype --> ompi_datatype_t
    MPI_Request --> ompi_request_t
    MPI_Group --> ompi_group_t
    MPI_Info --> ompi_info_t
    MPI_Win --> ompi_win_t
    MPI_File --> ompi_file_t
    MPI_Op --> ompi_op_t
    MPI_Errhandler --> ompi_errhandler_t
```

Sources: [ompi/include/mpi.h.in:444-463]()

#### Additional MPI Types

**Scalar Types**
- `MPI_Aint`: Address integer type (`OMPI_MPI_AINT_TYPE`)
- `MPI_Offset`: File offset type (`OMPI_MPI_OFFSET_TYPE`)
- `MPI_Count`: Large count type (`OMPI_MPI_COUNT_TYPE`)
- `MPI_Fint`: Fortran integer type (`ompi_fortran_integer_t`)

**Status Structures**
- `MPI_Status`: C status structure (`ompi_status_public_t`)
- `MPI_F08_status`: Fortran 2008 status structure (`ompi_f08_status_public_t`)

Sources: [ompi/include/mpi.h.in:470-496]()

### Fortran Language Bindings

Open MPI supports three Fortran interfaces with different levels of type safety and features.

#### Fortran Interface Comparison

| Interface | Standard | Type Safety | Implementation |
|-----------|----------|-------------|----------------|
| `mpif.h` | Fortran 77 | Weak | C wrappers + include file |
| `use mpi` | Fortran 90 | Medium | Module interfaces |
| `use mpi_f08` | Fortran 2008 | Strong | Full type checking |

#### mpif.h Interface

The traditional `mpif.h` interface provides Fortran 77 compatibility:

```mermaid
flowchart TB
    fortran_call["Fortran Application<br/>CALL MPI_SEND(...)"] --> wrapper["C Wrapper Function<br/>ompi_send_f()"]
    wrapper --> conversion["Convert Fortran handles<br/>to C pointers"]
    conversion --> c_impl["C Implementation<br/>MPI_Send()"]
    c_impl --> result["Return status to Fortran"]
```

**Key Files**
- Build system: [ompi/mpi/fortran/mpif-h/Makefile.am:134-154]()
- Prototypes: [ompi/mpi/fortran/mpif-h/prototypes_mpi.h:1-50]()
- Profile layer: [ompi/mpi/fortran/mpif-h/profile/Makefile.am:43-74]()

Sources: [ompi/mpi/fortran/mpif-h/Makefile.am:84-133]()

#### use mpi Interface

The `use mpi` interface provides better type checking through Fortran 90 modules:

```mermaid
flowchart TB
    use_mpi["use mpi<br/>Fortran 90 Module"] --> interfaces["Interface blocks<br/>mpi-ignore-tkr-interfaces.h"]
    interfaces --> ignore_tkr["@OMPI_FORTRAN_IGNORE_TKR_TYPE@<br/>Compiler-specific TKR bypass"]
    ignore_tkr --> c_bindings["C function calls<br/>Direct to MPI implementation"]
```

**Implementation Features**
- Type-Kind-Rank (TKR) checking bypass for buffer arguments
- Compile-time interface checking
- Access to MPI constants and parameters

Sources: [ompi/mpi/fortran/use-mpi-ignore-tkr/Makefile.am:31-45](), [ompi/mpi/fortran/use-mpi-ignore-tkr/mpi-ignore-tkr-interfaces.h.in:25-130]()

#### use mpi_f08 Interface

The modern `use mpi_f08` interface provides full Fortran 2008 support:

```mermaid
flowchart TB
    use_mpi_f08["use mpi_f08<br/>Fortran 2008 Module"] --> type_safe["Type-safe handles<br/>TYPE(MPI_Comm), etc."]
    type_safe --> generated["Generated bindings<br/>api_f08_generated.F90"]
    generated --> c_wrappers["C wrapper functions<br/>with type conversion"]
    c_wrappers --> mpi_impl["MPI implementation"]
    
    templates["Template files<br/>*.c.in"] --> binding_gen["bindings.py"]
    binding_gen --> generated
```

**Key Features**
- Strong type safety with derived types
- Asynchronous attribute support for non-blocking operations
- Assumed-shape and assumed-rank array support
- Generated from templates for consistency

Sources: [ompi/mpi/fortran/use-mpi-f08/Makefile.am:432-448](), [ompi/mpi/fortran/use-mpi-f08/Makefile.prototype_files:5-15]()

### Handle Translation System

Fortran bindings require translation between Fortran integer handles and C pointers. This is implemented through pointer arrays:

#### Handle Translation Tables

```mermaid
flowchart TB
    subgraph "Fortran Handles (INTEGER)"
        f_comm["INTEGER :: comm"]
        f_info["INTEGER :: info"]
        f_req["INTEGER :: request"]
    end
    
    subgraph "Translation Tables"
        comm_table["ompi_comm_f_to_c_table<br/>opal_pointer_array_t"]
        info_table["ompi_info_f_to_c_table<br/>opal_pointer_array_t"]
        req_table["ompi_request_f_to_c_table<br/>opal_pointer_array_t"]
    end
    
    subgraph "C Structures"
        c_comm["ompi_communicator_t *"]
        c_info["ompi_info_t *"]
        c_req["ompi_request_t *"]
    end
    
    f_comm -->|"Index"| comm_table
    comm_table -->|"Lookup"| c_comm
    
    f_info -->|"Index"| info_table
    info_table -->|"Lookup"| c_info
    
    f_req -->|"Index"| req_table
    req_table -->|"Lookup"| c_req
```

**Translation Functions**
- `OMPI_FORTRAN_HANDLE_MAX`: Maximum handle value
- Each object type has `*_f_to_c_index` field for Fortran handle storage
- `opal_pointer_array_init()` initializes translation tables

Sources: [ompi/communicator/comm_init.c:124-155](), [ompi/info/info.c:96-101]()

### C Binding Generation

MPI C bindings are implemented through a combination of manual implementations and generated code from templates:

```mermaid
flowchart TB
    templates["Template files<br/>*.c.in"] --> generator["bindings.py"]
    generator --> c_code["Generated C functions"]
    
    manual["Manual implementations<br/>*.c files"] --> compile["Compile to object files"]
    c_code --> compile
    
    compile --> mpi_lib["libmpi.so"]
    compile --> profile_lib["libmpi_profile.so"]
```

**Generated vs Manual**
- Complex functions with buffer handling: Generated from templates
- Simple functions: Manual implementations
- All functions support both MPI and PMPI profiling interfaces

Sources: [ompi/mpi/c/Makefile.am:52-89](), [ompi/mpi/c/Makefile.am:1-41]()

## Error Handling

MPI operations can encounter various errors. Open MPI implements the MPI error handling infrastructure through:

1. **Error codes**: Predefined and user-defined error codes
2. **Error handlers**: Functions called when errors occur
3. **Error classes**: Categories of errors

Predefined error handlers:
- `MPI_ERRORS_ARE_FATAL`: Aborts the application on error
- `MPI_ERRORS_RETURN`: Returns error codes to the application
- `MPI_ERRORS_ABORT`: Aborts only on errors that cannot be recovered

The error handling system is initialized in `ompi_errhandler_init()` and `ompi_mpi_errcode_init()`.

Sources: [ompi/errhandler/errhandler_predefined.c:1-15](https://github.com/open-mpi/ompi/blob/master/ompi/errhandler/errhandler_predefined.c#L1-L15), [ompi/errhandler/errcode.c:1-15](https://github.com/open-mpi/ompi/blob/master/ompi/errhandler/errcode.c#L1-L15), [ompi/runtime/ompi_mpi_abort.c:1-24](https://github.com/open-mpi/ompi/blob/master/ompi/runtime/ompi_mpi_abort.c#L1-L24)

## Runtime Parameters

Open MPI's MPI implementation offers numerous runtime parameters to control behavior. These are handled through the MCA (Modular Component Architecture) parameter system.

Key runtime parameters:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `mpi_param_check` | Enable/disable parameter checking | true (if compiled in) |
| `mpi_yield_when_idle` | Yield CPU when waiting | Depends on oversubscription |
| `mpi_show_handle_leaks` | Report leaked MPI handles | false |
| `mpi_no_free_handles` | Don't free handles (for debugging) | false |
| `mpi_compat_mpi3` | Control compatibility with MPI-3 | true |
| `ft_enable` | Enable fault tolerance | false (if compiled in) |

These parameters can be set through environment variables, MCA files, or command-line options.

The runtime parameters are registered in `ompi_mpi_register_params()`.

Sources: [ompi/runtime/ompi_mpi_params.c:62-373](https://github.com/open-mpi/ompi/blob/master/ompi/runtime/ompi_mpi_params.c#L62-L373), [ompi/runtime/help-mpi-runtime.txt:1-5](https://github.com/open-mpi/ompi/blob/master/ompi/runtime/help-mpi-runtime.txt#L1-L5)

## MPI Sessions

MPI-4 introduced the Sessions model as an alternative to the World model. Open MPI implements this through the `ompi_instance_t` structure.

Key aspects of the Sessions implementation:

1. **Instance Creation**: Implemented in `MPI_Session_init`
2. **Process Set Management**: Through PMIx-based process set discovery
3. **Group Creation**: Creating groups from process sets
4. **Instance Finalization**: Releasing resources in `MPI_Session_finalize`

The Session model provides more flexibility in resource management and helps with hybrid programming models.

Sources: [ompi/instance/instance.c:102-146](https://github.com/open-mpi/ompi/blob/master/ompi/instance/instance.c#L102-L146), [ompi/instance/instance.c:224-244](https://github.com/open-mpi/ompi/blob/master/ompi/instance/instance.c#L224-L244)

---

# Page: MPI Objects

# MPI Objects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ompi/communicator/comm.c](ompi/communicator/comm.c)
- [ompi/communicator/comm_cid.c](ompi/communicator/comm_cid.c)
- [ompi/communicator/comm_init.c](ompi/communicator/comm_init.c)
- [ompi/communicator/comm_request.c](ompi/communicator/comm_request.c)
- [ompi/communicator/comm_request.h](ompi/communicator/comm_request.h)
- [ompi/communicator/communicator.h](ompi/communicator/communicator.h)
- [ompi/communicator/help-comm.txt](ompi/communicator/help-comm.txt)
- [ompi/file/file.c](ompi/file/file.c)
- [ompi/file/file.h](ompi/file/file.h)
- [ompi/info/Makefile.am](ompi/info/Makefile.am)
- [ompi/info/info.c](ompi/info/info.c)
- [ompi/info/info.h](ompi/info/info.h)
- [ompi/info/info_memkind.c](ompi/info/info_memkind.c)
- [ompi/info/info_memkind.h](ompi/info/info_memkind.h)
- [ompi/instance/instance.c](ompi/instance/instance.c)
- [ompi/instance/instance.h](ompi/instance/instance.h)
- [ompi/mca/common/ompio/common_ompio_buffer.c](ompi/mca/common/ompio/common_ompio_buffer.c)
- [ompi/mca/osc/rdma/osc_rdma_accumulate.h](ompi/mca/osc/rdma/osc_rdma_accumulate.h)
- [ompi/mca/osc/rdma/osc_rdma_active_target.h](ompi/mca/osc/rdma/osc_rdma_active_target.h)
- [ompi/mca/osc/rdma/osc_rdma_passive_target.h](ompi/mca/osc/rdma/osc_rdma_passive_target.h)
- [ompi/mpi/c/win_allocate.c.in](ompi/mpi/c/win_allocate.c.in)
- [ompi/mpi/c/win_allocate_shared.c.in](ompi/mpi/c/win_allocate_shared.c.in)
- [ompi/mpi/c/win_create.c.in](ompi/mpi/c/win_create.c.in)
- [ompi/runtime/ompi_info_support.h](ompi/runtime/ompi_info_support.h)
- [ompi/win/win.c](ompi/win/win.c)
- [ompi/win/win.h](ompi/win/win.h)
- [opal/util/info.c](opal/util/info.c)
- [opal/util/info.h](opal/util/info.h)
- [opal/util/info_subscriber.c](opal/util/info_subscriber.c)

</details>



This document describes the core MPI objects in the Open MPI implementation, their relationships, and internal structures. These objects are fundamental building blocks for MPI applications and include communicators, windows, files, and info objects. For information about the initialization of these objects, see [Runtime Environment](#2) and [Runtime Initialization](#3.3).

## Object Overview

MPI objects are the fundamental abstractions that MPI programs manipulate. Open MPI implements five primary MPI object types:

1. **Communicators** (`ompi_communicator_t`) - Define communication domains and process groups
2. **Groups** (`ompi_group_t`) - Ordered sets of processes with ranks
3. **Windows** (`ompi_win_t`) - Support one-sided (Remote Memory Access) operations  
4. **Files** (`ompi_file_t`) - Enable parallel I/O operations
5. **Info Objects** (`ompi_info_t`) - Provide hints for optimizing MPI operations

All MPI objects inherit from `opal_infosubscriber_t` and follow common patterns for lifecycle management, handle translation, and attribute caching.

MPI Object Hierarchy
```mermaid
classDiagram
    class opal_infosubscriber_t {
        +opal_object_t super
        +opal_info_t* s_info
        +opal_hash_table_t s_subscriber_table
        +opal_mutex_t s_lock
    }
    
    class ompi_communicator_t {
        +opal_infosubscriber_t super
        +opal_mutex_t c_lock
        +char* c_name
        +ompi_comm_extended_cid_t c_contextid
        +ompi_comm_extended_cid_block_t c_contextidb
        +uint32_t c_index
        +int c_my_rank
        +uint32_t c_flags
        +ompi_group_t* c_local_group
        +ompi_group_t* c_remote_group
        +ompi_errhandler_t* error_handler
        +mca_coll_base_comm_coll_t* c_coll
        +opal_hash_table_t* c_keyhash
        +ompi_instance_t* instance
    }
    
    class ompi_group_t {
        +opal_object_t super
        +int grp_proc_count
        +int grp_my_rank
        +uint32_t grp_flags
        +ompi_proc_t** grp_proc_pointers
        +ompi_instance_t* grp_instance
        +int grp_f_to_c_index
    }
    
    class ompi_win_t {
        +opal_infosubscriber_t super
        +opal_mutex_t w_lock
        +char w_name[MPI_MAX_OBJECT_NAME]
        +ompi_group_t* w_group
        +uint16_t w_flags
        +uint16_t w_flavor
        +ompi_win_accumulate_ops_t w_acc_ops
        +int32_t w_acc_order
        +ompi_errhandler_t* error_handler
        +ompi_osc_base_module_t* w_osc_module
        +opal_hash_table_t* w_keyhash
        +int w_f_to_c_index
    }
    
    class ompi_file_t {
        +opal_infosubscriber_t super
        +ompi_communicator_t* f_comm
        +char* f_filename
        +int f_amode
        +uint32_t f_flags
        +ompi_errhandler_t* error_handler
        +mca_io_base_module_t* f_io_selected_module
        +opal_mutex_t f_lock
        +int f_f_to_c_index
    }
    
    class ompi_info_t {
        +opal_info_t super
        +int i_f_to_c_index
        +bool i_freed
    }
    
    opal_infosubscriber_t <|-- ompi_communicator_t
    opal_infosubscriber_t <|-- ompi_win_t
    opal_infosubscriber_t <|-- ompi_file_t
    ompi_communicator_t --> "2" ompi_group_t : c_local_group, c_remote_group
    ompi_win_t --> "1" ompi_group_t : w_group
```

Sources: 
- [ompi/communicator/communicator.h:275-365](ompi/communicator/communicator.h:275-365)
- [ompi/group/group.h:75-150](ompi/group/group.h:75-150)
- [ompi/win/win.h:79-116](ompi/win/win.h:79-116)
- [ompi/file/file.h:50-90](ompi/file/file.h:50-90)
- [ompi/info/info.h:44-55](ompi/info/info.h:44-55)
- [opal/util/info_subscriber.c:75-104](opal/util/info_subscriber.c:75-104)

## Common Object Architecture

All MPI objects in Open MPI inherit from the `opal_infosubscriber_t` class, which provides common infrastructure for:

1. **Reference counting** - Tracking object lifetimes
2. **Info value handling** - Storing and retrieving key-value pairs
3. **Attribute caching** - Attaching user-defined attributes to objects

Each object type also maintains a global translation table to convert between C and Fortran handles, and has predefined "null" instances (e.g., `MPI_COMM_NULL`, `MPI_WIN_NULL`) that represent invalid objects.

```mermaid
graph TD
    subgraph "Handle Translation"
        FtoC["Fortran-to-C Table<br>(opal_pointer_array_t)"]
    end
    
    subgraph "Object Construction/Destruction"
        Init["Object Constructor"]
        Fini["Object Destructor"]
    end
    
    subgraph "Common Interfaces"
        Attr["Attribute Cache<br>(opal_hash_table_t)"]
        ErrH["Error Handler"]
        Info["Info Values<br>(opal_info_t)"]
    end
    
    subgraph "Object Tracking"
        RefCount["Reference Counter"]
        Registry["Global Object Registry"]
    end

    Init --> RefCount
    Init --> Attr
    Init --> Info
    Init --> FtoC
    Init --> Registry
    Registry --> FtoC
    Fini --> RefCount
    Fini --> Attr
    Fini --> Registry
```

Sources:
- [ompi/communicator/comm_init.c:84-89](ompi/communicator/comm_init.c:84-89)
- [ompi/win/win.c:75-79](ompi/win/win.c:75-79)
- [ompi/file/file.c:58-69](ompi/file/file.c:58-69)
- [ompi/info/info.c:70-79](ompi/info/info.c:70-79)
- [opal/util/info_subscriber.c:1-50](opal/util/info_subscriber.c:1-50)

## Communicators

Communicators are the most fundamental MPI objects, defining a communication domain among a group of processes. A communicator encapsulates:

1. A group of processes
2. A unique context for message matching
3. Collective operation implementations
4. Topology information (optional)

### Communicator Structure

```mermaid
classDiagram
    class ompi_communicator_t {
        +opal_infosubscriber_t super
        +opal_mutex_t c_lock
        +char* c_name
        +ompi_comm_extended_cid_t c_contextid
        +ompi_comm_extended_cid_block_t c_contextidb
        +uint32_t c_index
        +int c_my_rank
        +uint32_t c_flags
        +uint32_t c_assertions
        +ompi_group_t* c_local_group
        +ompi_group_t* c_remote_group
        +ompi_instance_t* instance
        +opal_hash_table_t* c_keyhash
    }
    
    class ompi_group_t {
        +opal_object_t super
        +int grp_proc_count
        +int grp_my_rank
        +ompi_proc_t** grp_proc_pointers
        +ompi_instance_t* grp_instance
    }
    
    class mca_coll_base_module_t {
        +mca_coll_base_comm_coll_t* coll_allgather
        +mca_coll_base_comm_coll_t* coll_allreduce
        +mca_coll_base_comm_coll_t* coll_barrier
        +mca_coll_base_comm_coll_t* coll_bcast
    }
    
    ompi_communicator_t --> "1" ompi_group_t : c_local_group 
    ompi_communicator_t --> "1" ompi_group_t : c_remote_group
    ompi_communicator_t --> "1" mca_coll_base_module_t : c_coll
```

Sources:
- [ompi/communicator/communicator.h:275-346](ompi/communicator/communicator.h:275-346)

### Communicator Types and Flags

Open MPI defines four predefined communicators in global variables:

1. **`ompi_mpi_comm_world`** (`MPI_COMM_WORLD`) - All processes in the MPI program
2. **`ompi_mpi_comm_self`** (`MPI_COMM_SELF`) - Contains only the calling process  
3. **`ompi_mpi_comm_null`** (`MPI_COMM_NULL`) - Invalid communicator
4. **`ompi_mpi_comm_parent`** (`MPI_COMM_PARENT`) - Parent communicator for spawned processes

Communicator types are determined by flags in the `c_flags` field:

| Flag | Value | Purpose |
|------|-------|---------|
| `OMPI_COMM_INTER` | 0x00000001 | Intercommunicator (two groups) |
| `OMPI_COMM_CART` | 0x00000100 | Cartesian topology |
| `OMPI_COMM_GRAPH` | 0x00000200 | Graph topology |
| `OMPI_COMM_DIST_GRAPH` | 0x00000400 | Distributed graph topology |
| `OMPI_COMM_INTRINSIC` | 0x00000004 | Predefined communicator |
| `OMPI_COMM_DYNAMIC` | 0x00000008 | Dynamic process communicator |

Communicator Type Classification
```mermaid
graph TD
    subgraph "Predefined Communicators"
        ompi_mpi_comm_world["ompi_mpi_comm_world<br>(MPI_COMM_WORLD)<br>c_index=0"]
        ompi_mpi_comm_self["ompi_mpi_comm_self<br>(MPI_COMM_SELF)<br>c_index=1"]
        ompi_mpi_comm_null["ompi_mpi_comm_null<br>(MPI_COMM_NULL)<br>c_index=2"]
        ompi_mpi_comm_parent["ompi_mpi_comm_parent<br>(MPI_COMM_PARENT)"]
    end
    
    subgraph "Communication Structure"
        INTRA["Intracommunicator<br>OMPI_COMM_IS_INTRA()"]
        INTER["Intercommunicator<br>OMPI_COMM_IS_INTER()"]
    end
    
    subgraph "Topology Extensions"
        CART["Cartesian Topology<br>OMPI_COMM_IS_CART()"]
        GRAPH["Graph Topology<br>OMPI_COMM_IS_GRAPH()"]
        DIST["Distributed Graph<br>OMPI_COMM_IS_DIST_GRAPH()"]
    end
    
    ompi_mpi_comm_world --> INTRA
    ompi_mpi_comm_self --> INTRA
    ompi_mpi_comm_parent --> INTER
    
    INTRA --> CART
    INTRA --> GRAPH
    INTRA --> DIST
```

Sources:
- [ompi/communicator/comm_init.c:69-72](ompi/communicator/comm_init.c:69-72)
- [ompi/communicator/communicator.h:60-94](ompi/communicator/communicator.h:60-94)
- [ompi/communicator/comm_init.c:214-241](ompi/communicator/comm_init.c:214-241)
- [ompi/communicator/comm_init.c:272-300](ompi/communicator/comm_init.c:272-300)

### Communicator Creation and Management

Communicators are managed through several key functions:

| Function | Purpose |
|----------|---------|
| `ompi_comm_init()` | Initialize the communicator subsystem |
| `ompi_comm_set()` | Set up a new communicator |
| `ompi_comm_nextcid()` | Allocate a new context ID |
| `ompi_comm_activate()` | Activate a communicator (setup collectives) |
| `ompi_comm_free()` | Release a communicator |

The context ID generation is a critical part of communicator creation, as it ensures each communicator has a globally unique identifier for message matching.

Sources:
- [ompi/communicator/comm.c:155-181](ompi/communicator/comm.c:155-181)
- [ompi/communicator/comm_cid.c:563-638](ompi/communicator/comm_cid.c:563-638)
- [ompi/communicator/comm_init.c:101-203](ompi/communicator/comm_init.c:101-203)

## Windows

Windows (MPI_Win) are objects used for Remote Memory Access (RMA) operations in one-sided communication. A window represents a region of memory that can be accessed by other processes through put, get, and accumulate operations.

### Window Structure

```mermaid
classDiagram
    class ompi_win_t {
        +opal_infosubscriber_t super
        +opal_mutex_t w_lock
        +char* w_name
        +ompi_communicator_t* w_comm
        +void* w_baseptr
        +size_t w_size
        +ptrdiff_t w_disp_unit
        +opal_hash_table_t* w_keyhash
        +ompi_errhandler_t* error_handler
        +int w_flavor
    }
    
    class ompi_osc_base_module_t {
        +int(*osc_win_attach)(ompi_win_t*, void*, size_t)
        +int(*osc_win_detach)(ompi_win_t*, void*)
        +int(*osc_free)(ompi_win_t*)
        +int(*osc_put)(void*, int, int, ptrdiff_t, int, int, ptrdiff_t, ompi_win_t*)
        +int(*osc_get)(void*, int, int, ptrdiff_t, int, int, ptrdiff_t, ompi_win_t*)
    }
    
    class ompi_osc_rdma_module_t {
        +ompi_osc_base_module_t super
        +ompi_win_t* win
        +opal_mutex_t lock
        +int locking_mode
        +int flavor
        +bool same_disp_unit
        +bool same_size
        +bool no_locks
        +size_t size
        +ptrdiff_t disp_unit
    }
    
    ompi_win_t --> "1" ompi_communicator_t : w_comm
    ompi_win_t --> "1" ompi_osc_base_module_t : osc_module
    ompi_osc_base_module_t <|-- ompi_osc_rdma_module_t
```

Sources:
- [ompi/win/win.h:50-130](ompi/win/win.h:50-130)
- [ompi/mca/osc/rdma/osc_rdma.h:133-308](ompi/mca/osc/rdma/osc_rdma.h:133-308)

### Window Types and Flavors

Windows can be created with different flavors that determine how memory is allocated and accessed:

| Window Flavor | Description |
|---------------|-------------|
| `MPI_WIN_FLAVOR_CREATE` | Create a window with user-allocated memory |
| `MPI_WIN_FLAVOR_ALLOCATE` | Create a window with MPI-allocated memory |
| `MPI_WIN_FLAVOR_DYNAMIC` | Create a window with dynamic memory attachment |
| `MPI_WIN_FLAVOR_SHARED` | Create a window with shared memory among processes on the same node |

There is one predefined window:
- `MPI_WIN_NULL` - An invalid window

Sources:
- [ompi/win/win.c:54-55](ompi/win/win.c:54-55)
- [ompi/mca/osc/rdma/osc_rdma_component.c:375-389](ompi/mca/osc/rdma/osc_rdma_component.c:375-389)

### Window Operations

Windows support three types of operations:

1. **RMA Operations** - Put/get data to/from remote memory
2. **Atomic Operations** - Perform atomic operations on remote memory
3. **Synchronization Operations** - Coordinate access to windows

```mermaid
graph TB
    subgraph "Window Operations"
        RMA["RMA Operations"]
        Atomic["Atomic Operations"]
        Sync["Synchronization"]
    end
    
    subgraph "RMA Operations"
        PUT["Put (MPI_Put)"]
        GET["Get (MPI_Get)"]
        ACC["Accumulate (MPI_Accumulate)"]
        GACC["Get-Accumulate (MPI_Get_accumulate)"]
    end
    
    subgraph "Atomic Operations" 
        CAS["Compare-and-Swap (MPI_Compare_and_swap)"]
        FOP["Fetch-and-Op (MPI_Fetch_and_op)"]
    end
    
    subgraph "Synchronization"
        FENCE["Fence (MPI_Win_fence)"]
        START["Start/Complete (MPI_Win_start/complete)"]
        POST["Post/Wait (MPI_Win_post/wait)"]
        LOCK["Lock/Unlock (MPI_Win_lock/unlock)"]
        FLUSH["Flush (MPI_Win_flush)"]
    end
    
    RMA --> PUT
    RMA --> GET
    RMA --> ACC
    RMA --> GACC
    
    Atomic --> CAS
    Atomic --> FOP
    
    Sync --> FENCE
    Sync --> START
    Sync --> POST
    Sync --> LOCK
    Sync --> FLUSH
```

Sources:
- [ompi/mca/osc/rdma/osc_rdma_module.c:1-50](ompi/mca/osc/rdma/osc_rdma_module.c:1-50)
- [ompi/mca/osc/rdma/osc_rdma_active_target.c:32-60](ompi/mca/osc/rdma/osc_rdma_active_target.c:32-60)
- [ompi/mca/osc/rdma/osc_rdma_passive_target.c:32-50](ompi/mca/osc/rdma/osc_rdma_passive_target.c:32-50)

## Files

MPI_File objects represent files accessed through MPI I/O operations. They enable parallel I/O operations across processes in a communicator.

### File Structure

```mermaid
classDiagram
    class ompi_file_t {
        +opal_infosubscriber_t super
        +opal_mutex_t f_lock
        +char* f_filename
        +ompi_communicator_t* f_comm
        +int f_amode
        +ompi_info_t* f_info
        +ADIOI_FileD* f_handle
        +int f_f_to_c_index
        +ompi_errhandler_t* error_handler
    }
    
    class mca_io_base_module_t {
        +int(*io_file_open)(ompi_communicator_t*, char*, int, ompi_info_t*, ompi_file_t**)
        +int(*io_file_close)(ompi_file_t*)
        +int(*io_file_read)(ompi_file_t*, void*, int, ompi_datatype_t*, ompi_status_public_t*)
        +int(*io_file_write)(ompi_file_t*, void*, int, ompi_datatype_t*, ompi_status_public_t*)
    }
    
    ompi_file_t --> "1" ompi_communicator_t : f_comm
    ompi_file_t --> "1" mca_io_base_module_t : f_io_selected_module
```

Sources:
- [ompi/file/file.h:50-90](ompi/file/file.h:50-90)

### File Operations

MPI file operations include:

1. **Open/Close** - Open and close files
2. **Read/Write** - Read from and write to files
3. **Positioning** - Set file pointers and views
4. **Collective I/O** - Perform coordinated I/O operations

MPI I/O implementations in Open MPI might include different backends, such as ROMIO from MPICH or the native OMPIO implementation.

The predefined file is:
- **`ompi_mpi_file_null`** (`MPI_FILE_NULL`) - Invalid file with `OMPI_FILE_ISCLOSED` flag

File flags in the `f_flags` field control behavior:

| Flag | Value | Purpose |
|------|-------|---------|
| `OMPI_FILE_ISCLOSED` | 0x00000001 | File has been closed |
| `OMPI_FILE_HIDDEN` | 0x00000002 | Hidden file handle |
| `OMPI_FILE_ASSERT_NO_ACCEL_BUF` | 0x00000004 | No accelerator buffers |

Sources:
- [ompi/file/file.c:51-52](ompi/file/file.c:51-52)
- [ompi/file/file.h:42-44](ompi/file/file.h:42-44)
- [ompi/file/file.c:88-94](ompi/file/file.c:88-94)

## Info Objects

Info objects (`MPI_Info`) are used to provide hints and parameters to various MPI operations. They are key-value stores where both keys and values are strings.

### Info Structure

```mermaid
classDiagram
    class opal_info_t {
        +opal_list_t super
        +opal_mutex_t* i_lock
    }
    
    class opal_info_entry_t {
        +opal_list_item_t super
        +opal_cstring_t* ie_key
        +opal_cstring_t* ie_value
        +size_t ie_key_strlen
        +size_t ie_value_strlen
        +bool ie_internal
        +int32_t ie_referenced
    }
    
    class ompi_info_t {
        +opal_info_t super
        +int i_f_to_c_index
    }
    
    opal_info_t *-- "many" opal_info_entry_t: entries
    ompi_info_t --|> opal_info_t
```

Sources:
- [ompi/info/info.h:40-80](ompi/info/info.h:40-80)
- [opal/util/info.c:1-100](opal/util/info.c:1-100)

### Predefined Info Objects

Open MPI provides two predefined info objects:

1. **`ompi_mpi_info_null`** (`MPI_INFO_NULL`) - Empty info object
2. **`ompi_mpi_info_env`** (`MPI_INFO_ENV`) - Contains execution environment information

The `MPI_INFO_ENV` object is populated by `ompi_mpiinfo_init_env()` with keys including:

| Key | Description |
|-----|-------------|
| `command` | Executable command |
| `argv` | Command line arguments |
| `maxprocs` | Maximum number of processes |
| `host` | Local hostname |
| `arch` | System architecture |
| `wdir` | Working directory |
| `thread_level` | Requested thread support level |

Info Object Usage in MPI Operations
```mermaid
graph TD
    subgraph "Info Object Creation"
        ompi_mpi_info_null["ompi_mpi_info_null<br>(MPI_INFO_NULL)"]
        ompi_mpi_info_env["ompi_mpi_info_env<br>(MPI_INFO_ENV)"]
        ompi_info_allocate["ompi_info_allocate()"]
    end
    
    subgraph "MPI Object Creation"
        ompi_comm_create_w_info["ompi_comm_create_w_info()"]
        ompi_win_create["ompi_win_create()"]
        ompi_file_open["ompi_file_open()"]
    end
    
    subgraph "Info Processing"
        opal_info_set["opal_info_set()"]
        opal_info_get["opal_info_get()"]
        ompi_info_memkind_copy_or_set["ompi_info_memkind_copy_or_set()"]
    end
    
    ompi_info_allocate --> opal_info_set
    opal_info_set --> ompi_comm_create_w_info
    opal_info_set --> ompi_win_create
    opal_info_set --> ompi_file_open
    
    ompi_comm_create_w_info --> ompi_info_memkind_copy_or_set
    ompi_win_create --> ompi_info_memkind_copy_or_set
    ompi_file_open --> ompi_info_memkind_copy_or_set
```

Sources:
- [ompi/info/info.c:63-66](ompi/info/info.c:63-66)
- [ompi/info/info.c:125-238](ompi/info/info.c:125-238)
- [ompi/info/info.c:404-428](ompi/info/info.c:404-428)

## Object Relationships and Global Tables

MPI objects maintain complex relationships and are tracked through global pointer arrays for handle translation.

### Object Relationship Graph

MPI Object Dependencies
```mermaid
graph TD
    subgraph "Global Object Tables"
        ompi_mpi_communicators["ompi_mpi_communicators<br>(opal_pointer_array_t)"]
        ompi_comm_f_to_c_table["ompi_comm_f_to_c_table<br>(opal_pointer_array_t)"]
        ompi_mpi_windows["ompi_mpi_windows<br>(opal_pointer_array_t)"]
        ompi_file_f_to_c_table["ompi_file_f_to_c_table<br>(opal_pointer_array_t)"]
        ompi_info_f_to_c_table["ompi_info_f_to_c_table<br>(opal_pointer_array_t)"]
    end
    
    subgraph "Core Objects"
        ompi_communicator_t["ompi_communicator_t<br>c_local_group<br>c_remote_group<br>c_keyhash<br>error_handler<br>instance"]
        ompi_group_t["ompi_group_t<br>grp_proc_pointers<br>grp_instance"]
        ompi_win_t["ompi_win_t<br>w_group<br>w_keyhash<br>error_handler"]
        ompi_file_t["ompi_file_t<br>f_comm<br>error_handler"]
        ompi_info_t["ompi_info_t<br>super.super (opal_list_t)"]
    end
    
    subgraph "Supporting Objects"
        ompi_proc_t["ompi_proc_t<br>proc_name<br>proc_hostname"]
        ompi_errhandler_t["ompi_errhandler_t<br>errhandler_type"]
        ompi_instance_t["ompi_instance_t<br>i_keyhash"]
        opal_hash_table_t["opal_hash_table_t<br>(Attributes)"]
    end
    
    ompi_mpi_communicators --> ompi_communicator_t
    ompi_comm_f_to_c_table --> ompi_communicator_t
    ompi_mpi_windows --> ompi_win_t
    ompi_file_f_to_c_table --> ompi_file_t
    ompi_info_f_to_c_table --> ompi_info_t
    
    ompi_communicator_t --> ompi_group_t
    ompi_communicator_t --> ompi_errhandler_t
    ompi_communicator_t --> ompi_instance_t
    ompi_communicator_t --> opal_hash_table_t
    
    ompi_group_t --> ompi_proc_t
    ompi_group_t --> ompi_instance_t
    
    ompi_win_t --> ompi_group_t
    ompi_win_t --> ompi_errhandler_t
    ompi_win_t --> opal_hash_table_t
    
    ompi_file_t --> ompi_communicator_t
    ompi_file_t --> ompi_errhandler_t
```

### Handle Translation Tables

Each object type maintains a Fortran-to-C translation table:

| Object Type | Global Table | Index Field |
|-------------|--------------|-------------|
| Communicator | `ompi_comm_f_to_c_table` | `c_f_to_c_index` |
| Group | `ompi_group_f_to_c_table` | `grp_f_to_c_index` |
| Window | (uses `ompi_mpi_windows`) | `w_f_to_c_index` |
| File | `ompi_file_f_to_c_table` | `f_f_to_c_index` |
| Info | `ompi_info_f_to_c_table` | `i_f_to_c_index` |

Sources:
- [ompi/communicator/comm_init.c:65-67](ompi/communicator/comm_init.c:65-67)
- [ompi/communicator/communicator.h:275-365](ompi/communicator/communicator.h:275-365)
- [ompi/win/win.c:52](ompi/win/win.c:52)
- [ompi/file/file.c:46](ompi/file/file.c:46)
- [ompi/info/info.c:84](ompi/info/info.c:84)

## Object Construction and Handle Management

All MPI objects follow standardized patterns for construction, handle management, and lifecycle control through the OPAL object system.

### Object Construction Pattern

Object Lifecycle Management
```mermaid
graph TD
    subgraph "Construction Phase"
        OBJ_NEW["OBJ_NEW(object_type)"]
        constructor["type_constructor()"]
        f_to_c_register["opal_pointer_array_add()<br>(f_to_c_table)"]
    end
    
    subgraph "Usage Phase"
        mpi_operations["MPI Function Calls"]
        attr_ops["Attribute Operations<br>ompi_attr_set/get()"]
        info_ops["Info Operations<br>opal_info_set/get()"]
    end
    
    subgraph "Destruction Phase"
        OBJ_RELEASE["OBJ_RELEASE(object)"]
        destructor["type_destructor()"]
        f_to_c_clear["opal_pointer_array_set_item()<br>(index, NULL)"]
    end
    
    subgraph "Handle Translation"
        c_pointer["C Pointer<br>(void*)"]
        fortran_handle["Fortran Handle<br>(MPI_Fint)"]
        translation_table["opal_pointer_array_t<br>f_to_c_table"]
    end
    
    OBJ_NEW --> constructor
    constructor --> f_to_c_register
    f_to_c_register --> mpi_operations
    
    mpi_operations --> attr_ops
    mpi_operations --> info_ops
    mpi_operations --> OBJ_RELEASE
    
    OBJ_RELEASE --> destructor
    destructor --> f_to_c_clear
    
    c_pointer --> translation_table
    translation_table --> fortran_handle
```

### Constructor/Destructor Functions

Each object type implements specific constructor and destructor functions:

| Object Type | Constructor | Destructor |
|-------------|-------------|------------|
| Communicator | `ompi_comm_construct()` | `ompi_comm_destruct()` |
| Group | `ompi_group_construct()` | `ompi_group_destruct()` |
| Window | `ompi_win_construct()` | `ompi_win_destruct()` |
| File | `file_constructor()` | `file_destructor()` |
| Info | `info_constructor()` | `info_destructor()` |

### Reference Counting and Cleanup

Objects use OPAL reference counting through `OBJ_RETAIN()` and `OBJ_RELEASE()` macros. Cleanup occurs in reverse order during finalization through registered cleanup functions:

- `ompi_comm_finalize()`
- `ompi_win_finalize()`  
- `ompi_file_finalize()`
- `ompi_mpiinfo_finalize()`

Sources:
- [ompi/communicator/comm_init.c:438-489](ompi/communicator/comm_init.c:438-489)
- [ompi/win/win.c:75-79](ompi/win/win.c:75-79)
- [ompi/file/file.c:233-250](ompi/file/file.c:233-250)
- [ompi/info/info.c:369-383](ompi/info/info.c:369-383)
- [ompi/instance/instance.c:104-122](ompi/instance/instance.c:104-122)

## Attribute Caching

All MPI objects (except MPI_Info) support attribute caching, which allows users to attach arbitrary data to MPI objects. This is implemented through hash tables associated with each object.

```mermaid
graph TD
    subgraph "Attribute Operations"
        KEYVAL["Create Keyval<br>MPI_*_create_keyval()"]
        SET["Set Attribute<br>MPI_*_set_attr()"]
        GET["Get Attribute<br>MPI_*_get_attr()"]
        DEL["Delete Attribute<br>MPI_*_delete_attr()"]
        FREE["Free Keyval<br>MPI_*_free_keyval()"]
    end
    
    subgraph "Attribute Storage"
        OBJECT["MPI Object"]
        HASH["Attribute Hash Table<br>(c_keyhash/w_keyhash)"]
        COPY["Copy Callback"]
        DELETE["Delete Callback"]
    end
    
    KEYVAL --> SET
    SET --> HASH
    GET --> HASH
    DEL --> HASH
    FREE --> KEYVAL
    
    OBJECT --> HASH
    HASH --> COPY
    HASH --> DELETE
```

Sources:
- [ompi/communicator/communicator.h:275-346](ompi/communicator/communicator.h:275-346)
- [ompi/win/win.h:50-130](ompi/win/win.h:50-130)
- [ompi/file/file.h:50-90](ompi/file/file.h:50-90)

## Conclusion

MPI objects are the cornerstone of the Open MPI implementation, providing the essential abstractions needed for parallel programming. Understanding their structures and relationships is crucial for both users and developers of Open MPI.

The key MPI objects—communicators, windows, files, and info objects—share common implementation patterns, including inheritance from `opal_infosubscriber_t`, handle management through global tables, reference counting, and attribute caching.

Sources:
- [ompi/communicator/communicator.h:275-346](ompi/communicator/communicator.h:275-346)
- [ompi/win/win.h:50-130](ompi/win/win.h:50-130)
- [ompi/file/file.h:50-90](ompi/file/file.h:50-90)
- [ompi/info/info.h:40-80](ompi/info/info.h:40-80)

---

# Page: API Definitions and Language Bindings

# API Definitions and Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Makefile.am](docs/Makefile.am)
- [docs/man-openmpi/man3/MPI_Get_hw_resource_info.3.rst](docs/man-openmpi/man3/MPI_Get_hw_resource_info.3.rst)
- [docs/man-openmpi/man3/index.rst](docs/man-openmpi/man3/index.rst)
- [ompi/include/Makefile.am](ompi/include/Makefile.am)
- [ompi/include/mpi.h.in](ompi/include/mpi.h.in)
- [ompi/mpi/c/Makefile.am](ompi/mpi/c/Makefile.am)
- [ompi/mpi/c/get_hw_resource_info.c.in](ompi/mpi/c/get_hw_resource_info.c.in)
- [ompi/mpi/fortran/mpif-h/Makefile.am](ompi/mpi/fortran/mpif-h/Makefile.am)
- [ompi/mpi/fortran/mpif-h/get_hw_resource_info_f.c](ompi/mpi/fortran/mpif-h/get_hw_resource_info_f.c)
- [ompi/mpi/fortran/mpif-h/profile/Makefile.am](ompi/mpi/fortran/mpif-h/profile/Makefile.am)
- [ompi/mpi/fortran/mpif-h/prototypes_mpi.h](ompi/mpi/fortran/mpif-h/prototypes_mpi.h)
- [ompi/mpi/fortran/use-mpi-f08/Makefile.am](ompi/mpi/fortran/use-mpi-f08/Makefile.am)
- [ompi/mpi/fortran/use-mpi-f08/Makefile.prototype_files](ompi/mpi/fortran/use-mpi-f08/Makefile.prototype_files)
- [ompi/mpi/fortran/use-mpi-ignore-tkr/Makefile.am](ompi/mpi/fortran/use-mpi-ignore-tkr/Makefile.am)
- [ompi/mpi/fortran/use-mpi-ignore-tkr/Makefile.prototype_files](ompi/mpi/fortran/use-mpi-ignore-tkr/Makefile.prototype_files)
- [ompi/mpi/fortran/use-mpi-ignore-tkr/mpi-ignore-tkr-interfaces.h.in](ompi/mpi/fortran/use-mpi-ignore-tkr/mpi-ignore-tkr-interfaces.h.in)
- [ompi/mpi/fortran/use-mpi-ignore-tkr/mpi-ignore-tkr.F90](ompi/mpi/fortran/use-mpi-ignore-tkr/mpi-ignore-tkr.F90)

</details>



This document covers how the MPI API is defined and implemented across different programming languages in Open MPI. It focuses on the structure of API definitions, the multiple Fortran binding variants, and the mechanisms used to generate consistent language bindings. For information about the actual MPI runtime objects and their implementation, see [MPI Objects](#4.1). For details about MPI initialization and runtime behavior, see [Runtime Initialization](#4.3).

## API Structure Overview

Open MPI provides a comprehensive MPI implementation with bindings for C and multiple Fortran interfaces. The API definitions serve as the foundation for all language bindings, ensuring consistency across different programming interfaces while accommodating language-specific features and conventions.

```mermaid
graph TB
    subgraph "API Definition Layer"
        MPI_Std["MPI Standard Specification"]
        API_Proto["API Prototypes<br/>*.c.in templates"]
    end
    
    subgraph "C Interface"
        MPI_H["mpi.h<br/>Main C header"]
        C_Impl["C Implementation<br/>ompi/mpi/c/"]
    end
    
    subgraph "Fortran Interfaces"
        MPIF_H["mpif.h Interface<br/>Traditional F77/F90"]
        USE_MPI["use mpi Interface<br/>Ignore TKR"]
        USE_MPI_F08["use mpi_f08 Interface<br/>Modern Fortran"]
    end
    
    subgraph "Generated Code"
        C_Bindings["C Function Bindings"]
        F_Wrappers["Fortran Wrapper Functions"]
        F_Interfaces["Fortran Interface Blocks"]
    end
    
    MPI_Std --> API_Proto
    API_Proto --> MPI_H
    API_Proto --> C_Impl
    
    MPI_H --> C_Bindings
    C_Impl --> C_Bindings
    
    C_Bindings --> MPIF_H
    C_Bindings --> USE_MPI
    C_Bindings --> USE_MPI_F08
    
    MPIF_H --> F_Wrappers
    USE_MPI --> F_Interfaces
    USE_MPI_F08 --> F_Interfaces
```

Sources: [ompi/include/mpi.h.in:1-1400](), [ompi/mpi/c/Makefile.am:50-460](), [ompi/mpi/fortran/mpif-h/Makefile.am:1-578]()

## C API Definitions

The C API is defined primarily in `mpi.h`, which is generated from `mpi.h.in` during the build process. This header contains all public MPI function prototypes, constants, and type definitions.

### Core API Structure

The main C header file defines several key components:

```mermaid
graph LR
    subgraph "mpi.h Structure"
        Config["Configuration<br/>@OMPI_*@ substitutions"]
        Types["Type Definitions<br/>MPI_Comm, MPI_Datatype"]
        Constants["Constants<br/>MPI_SUCCESS, MPI_ANY_TAG"]
        Prototypes["Function Prototypes<br/>MPI_Send, MPI_Recv"]
        Handles["Handle Definitions<br/>Predefined objects"]
    end
    
    subgraph "Language Features"
        C_Plus["C++ Compatibility<br/>extern \"C\""]
        Deprecation["Deprecation Warnings<br/>__mpi_interface_deprecated__"]
        Visibility["Symbol Visibility<br/>OMPI_DECLSPEC"]
    end
    
    Config --> Types
    Types --> Constants
    Constants --> Prototypes
    Prototypes --> Handles
    
    C_Plus --> Prototypes
    Deprecation --> Prototypes
    Visibility --> Prototypes
```

The header includes sophisticated handling for different compiler capabilities and MPI version compatibility:

- **Configuration substitution**: Build-time values are substituted using autotools patterns like `@OMPI_*@`
- **Type definitions**: MPI handle types are defined as pointers to internal structures ([ompi/include/mpi.h.in:447-465]())
- **Deprecation support**: Compiler-specific attributes mark deprecated functions ([ompi/include/mpi.h.in:292-394]())
- **ABI compatibility**: Support for MPI-1 removed functions is conditionally compiled ([ompi/include/mpi.h.in:327-362]())

Sources: [ompi/include/mpi.h.in:39-1400](), [ompi/include/Makefile.am:54-62]()

## Fortran Language Bindings

Open MPI provides three distinct Fortran binding interfaces, each serving different use cases and Fortran language evolution:

### mpif.h Interface (Traditional)

The `mpif.h` interface provides the traditional Fortran 77/90 compatibility layer:

```mermaid
graph TB
    subgraph "mpif.h Binding Architecture"
        MPIF_H["mpif.h<br/>Include file"]
        F_Constants["Fortran Constants<br/>mpif-constants.h"]
        F_Handles["Handle Definitions<br/>mpif-handles.h"]
        C_Wrappers["C Wrapper Functions<br/>*_f.c files"]
    end
    
    subgraph "Generated Components"
        F_Status["Status Conversion<br/>status-conversion.h"]
        F_Sizeof["MPI_SIZEOF<br/>sizeof_f.f90"]
        F_Proto["Function Prototypes<br/>prototypes_mpi.h"]
    end
    
    MPIF_H --> F_Constants
    MPIF_H --> F_Handles
    F_Constants --> C_Wrappers
    F_Handles --> C_Wrappers
    
    F_Status --> C_Wrappers
    F_Sizeof --> C_Wrappers
    F_Proto --> C_Wrappers
```

This interface creates C wrapper functions that handle the Fortran-to-C calling convention differences, including:
- Parameter passing by reference vs. value
- String length handling for Fortran character arguments
- Integer type conversions between Fortran and C
- Status object conversion between Fortran and C representations

Sources: [ompi/mpi/fortran/mpif-h/Makefile.am:78-578](), [ompi/mpi/fortran/mpif-h/prototypes_mpi.h:50-400]()

### use mpi Interface (Ignore TKR)

The `use mpi` interface with ignore TKR (Type/Kind/Rank) provides a more modern Fortran module interface:

```mermaid
graph TB
    subgraph "use mpi Architecture"
        MPI_MOD["mpi module<br/>mpi-ignore-tkr.F90"]
        TKR_INTERFACES["Interface Blocks<br/>mpi-ignore-tkr-interfaces.h"]
        STATUS_MOD["Status Module<br/>mpi_types from use-mpi"]
    end
    
    subgraph "Generated Interfaces"
        MAIN_IF["Main Interfaces<br/>@OMPI_FORTRAN_IGNORE_TKR_TYPE@"]
        FILE_IF["File I/O Interfaces<br/>mpi-ignore-tkr-file-interfaces.h"]
        PMPI_IF["PMPI Interfaces<br/>pmpi-ignore-tkr-interfaces.h"]
        SIZEOF_IF["SIZEOF Interfaces<br/>mpi-ignore-tkr-sizeof.f90"]
    end
    
    MPI_MOD --> TKR_INTERFACES
    TKR_INTERFACES --> MAIN_IF
    TKR_INTERFACES --> FILE_IF
    TKR_INTERFACES --> PMPI_IF
    
    STATUS_MOD --> MPI_MOD
    SIZEOF_IF --> MPI_MOD
```

This interface uses compiler-specific extensions to ignore type, kind, and rank checking for buffer arguments, allowing the same interface to work with different data types.

Sources: [ompi/mpi/fortran/use-mpi-ignore-tkr/mpi-ignore-tkr.F90:25-67](), [ompi/mpi/fortran/use-mpi-ignore-tkr/Makefile.am:29-180]()

### use mpi_f08 Interface (Modern Fortran)

The `use mpi_f08` interface provides the most advanced Fortran 2008+ binding:

```mermaid
graph TB
    subgraph "mpi_f08 Architecture"
        F08_MOD["mpi_f08 module<br/>mpi-f08.F90"]
        F08_BIND["Fortran 2008 Bindings<br/>TYPE(*), DIMENSION(..)"]
        F08_INTERFACES["Generated Interfaces<br/>api_f08_generated.F90"]
    end
    
    subgraph "Advanced Features"
        ASSUMED_TYPE["Assumed Type<br/>TYPE(*)"]
        ASSUMED_SHAPE["Assumed Shape<br/>DIMENSION(..)"]
        ASYNC_ATTR["ASYNCHRONOUS Attribute<br/>Buffer safety"]
        BIND_C["BIND(C) Interfaces<br/>Direct C interop"]
    end
    
    subgraph "Generated Components"
        F08_SIZEOF["F08 SIZEOF<br/>sizeof_f08.f90"]
        F08_STATUS["F08 Status Types<br/>MPI_F08_status"]
        BINDINGS_PY["Python Generator<br/>bindings.py"]
    end
    
    F08_MOD --> F08_BIND
    F08_BIND --> F08_INTERFACES
    
    F08_INTERFACES --> ASSUMED_TYPE
    F08_INTERFACES --> ASSUMED_SHAPE
    F08_INTERFACES --> ASYNC_ATTR
    F08_INTERFACES --> BIND_C
    
    BINDINGS_PY --> F08_INTERFACES
    F08_SIZEOF --> F08_MOD
    F08_STATUS --> F08_MOD
```

The mpi_f08 interface leverages modern Fortran features like assumed-type arguments (`TYPE(*)`) and assumed-shape arrays to provide type safety while maintaining flexibility.

Sources: [ompi/mpi/fortran/use-mpi-f08/mpi-f08.F90:1-100](), [ompi/mpi/fortran/use-mpi-f08/Makefile.am:52-472]()

## Binding Generation Process

The build system uses sophisticated code generation to create consistent bindings across all interfaces:

### Template-Based Generation

```mermaid
graph LR
    subgraph "Source Templates"
        C_TEMPLATES["C Templates<br/>*.c.in files"]
        PROTOTYPE_FILES["Prototype Lists<br/>Makefile.prototype_files"]
        BINDINGS_PY["Python Generator<br/>bindings.py"]
    end
    
    subgraph "Generation Process"
        CONFIGURE["Configure Substitution<br/>@VARIABLE@ → value"]
        PYTHON_GEN["Python Code Generation<br/>Template processing"]
        FORTRAN_GEN["Fortran Interface Generation<br/>Interface blocks"]
    end
    
    subgraph "Generated Outputs"
        C_FUNCS["C Function Implementations"]
        F_WRAPPERS["Fortran Wrapper Functions"]
        F_INTERFACES["Fortran Interface Blocks"]
        F_MODULES["Fortran Modules"]
    end
    
    C_TEMPLATES --> CONFIGURE
    PROTOTYPE_FILES --> PYTHON_GEN
    BINDINGS_PY --> PYTHON_GEN
    
    CONFIGURE --> C_FUNCS
    PYTHON_GEN --> F_WRAPPERS
    PYTHON_GEN --> F_INTERFACES
    PYTHON_GEN --> F_MODULES
    
    C_FUNCS --> F_WRAPPERS
    F_WRAPPERS --> F_INTERFACES
    F_INTERFACES --> F_MODULES
```

The generation process handles several complex requirements:
- **Type-generic functions**: Generate variants for different buffer types and ranks
- **Optional parameters**: Handle Fortran optional parameters in C wrappers
- **Error handling**: Consistent error code handling across languages
- **Profiling interface**: Generate both MPI and PMPI versions of all functions

Sources: [ompi/mpi/c/Makefile.am:52-460](), [ompi/mpi/fortran/use-mpi-f08/Makefile.am:431-448](), [ompi/mpi/fortran/use-mpi-f08/Makefile.prototype_files:1-160]()

### Build System Integration

The binding generation is integrated into the autotools build system with careful dependency management:

| Binding Type | Library Target | Key Dependencies |
|--------------|----------------|------------------|
| C API | `libmpi.la` | `mpi.h`, C implementations |
| mpif.h | `libmpi_mpifh.la` | C wrappers, Fortran constants |
| use mpi | `libmpi_usempi_ignore_tkr.la` | Interface generation, TKR handling |
| use mpi_f08 | `libmpi_usempif08.la` | Python generation, F08 features |

The build system ensures that:
- Interface consistency across all bindings
- Proper symbol visibility and linking
- Conditional compilation based on compiler capabilities
- Clean separation between profiling and non-profiling versions

Sources: [ompi/mpi/fortran/mpif-h/Makefile.am:54-76](), [ompi/mpi/fortran/use-mpi-ignore-tkr/Makefile.am:37-95](), [ompi/mpi/fortran/use-mpi-f08/Makefile.am:67-401]()

## API Consistency and Profiling

Open MPI maintains API consistency across all language bindings while supporting the MPI profiling interface (PMPI):

### Profiling Interface Implementation

```mermaid
graph TB
    subgraph "Function Symbol Structure"
        USER_CALL["User Call<br/>MPI_Send()"]
        WEAK_ALIAS["Weak Symbol Alias<br/>MPI_Send → PMPI_Send"]
        PMPI_IMPL["PMPI Implementation<br/>PMPI_Send()"]
    end
    
    subgraph "Profiling Libraries"
        PROF_LIB["Profiling Library<br/>Override MPI_* symbols"]
        PROF_CALL["Profiling Call<br/>Custom MPI_Send()"]
        PMPI_CALL["PMPI Call<br/>Call PMPI_Send()"]
    end
    
    subgraph "Language Bindings"
        C_PROF["C Profiling<br/>Direct symbol override"]
        F_PROF["Fortran Profiling<br/>Wrapper function override"]
        F08_PROF["F08 Profiling<br/>Interface redirection"]
    end
    
    USER_CALL --> WEAK_ALIAS
    WEAK_ALIAS --> PMPI_IMPL
    
    PROF_LIB --> PROF_CALL
    PROF_CALL --> PMPI_CALL
    PMPI_CALL --> PMPI_IMPL
    
    C_PROF --> PROF_LIB
    F_PROF --> PROF_LIB
    F08_PROF --> PROF_LIB
```

Each binding maintains both MPI and PMPI entry points, allowing profiling tools to intercept calls at the appropriate level while preserving the ability to call the underlying implementation.

Sources: [ompi/mpi/fortran/mpif-h/prototypes_mpi.h:65-85](), [ompi/mpi/fortran/mpif-h/profile/Makefile.am:42-45](), [ompi/mpi/fortran/use-mpi-f08/Makefile.am:416-424]()

---

# Page: Runtime Initialization

# Runtime Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ompi/debuggers/MPI_Handles_interface.txt](ompi/debuggers/MPI_Handles_interface.txt)
- [ompi/debuggers/debuggers.h](ompi/debuggers/debuggers.h)
- [ompi/debuggers/ompi_debuggers.c](ompi/debuggers/ompi_debuggers.c)
- [ompi/errhandler/Makefile.am](ompi/errhandler/Makefile.am)
- [ompi/errhandler/errhandler_predefined.c](ompi/errhandler/errhandler_predefined.c)
- [ompi/errhandler/errhandler_predefined.h](ompi/errhandler/errhandler_predefined.h)
- [ompi/errhandler/help-mpi-errors.txt](ompi/errhandler/help-mpi-errors.txt)
- [ompi/mpi/c/init.c.in](ompi/mpi/c/init.c.in)
- [ompi/mpi/c/init_thread.c.in](ompi/mpi/c/init_thread.c.in)
- [ompi/runtime/help-mpi-runtime.txt](ompi/runtime/help-mpi-runtime.txt)
- [ompi/runtime/mpiruntime.h](ompi/runtime/mpiruntime.h)
- [ompi/runtime/ompi_mpi_abort.c](ompi/runtime/ompi_mpi_abort.c)
- [ompi/runtime/ompi_mpi_finalize.c](ompi/runtime/ompi_mpi_finalize.c)
- [ompi/runtime/ompi_mpi_init.c](ompi/runtime/ompi_mpi_init.c)
- [ompi/runtime/ompi_mpi_params.c](ompi/runtime/ompi_mpi_params.c)
- [ompi/runtime/params.h](ompi/runtime/params.h)

</details>



This document covers the MPI runtime initialization subsystem, which handles the startup sequence for MPI applications through `MPI_Init` and `MPI_Init_thread`. This includes state management, parameter processing, thread level negotiation, and coordination with underlying runtime services.

For information about the underlying OPAL initialization, see [OPAL Initialization](#3.1). For details about process management and launching, see [Process Management](#3.2).

## Purpose and Scope

The runtime initialization system manages the complete startup sequence for MPI applications, transforming a collection of processes into a functioning MPI environment. Key responsibilities include:

- **State Management**: Atomic tracking of initialization progress through defined states
- **Parameter Processing**: Registration and validation of MCA parameters
- **Thread Support**: Negotiation of thread safety levels between application requirements and implementation capabilities
- **Component Coordination**: Sequential initialization of MPI subsystems (communicators, datatypes, collectives, etc.)
- **Runtime Integration**: Coordination with PRRTE/PMIx for process management and OPAL for portable services

## Initialization State Flow

The initialization process follows a strict state progression managed through the `ompi_mpi_state` atomic variable:

```mermaid
stateDiagram-v2
    [*] --> NOT_INITIALIZED
    NOT_INITIALIZED --> INIT_STARTED : "ompi_mpi_init() called"
    INIT_STARTED --> INIT_COMPLETED : "Initialization successful"
    INIT_COMPLETED --> FINALIZE_STARTED : "ompi_mpi_finalize() called"
    FINALIZE_STARTED --> FINALIZE_PAST_COMM_SELF_DESTRUCT : "MPI_COMM_SELF destroyed"
    FINALIZE_PAST_COMM_SELF_DESTRUCT --> FINALIZE_COMPLETED : "Finalization complete"
    
    INIT_STARTED --> [*] : "Initialization failed"
    NOT_INITIALIZED --> [*] : "Error: already finalized"
    INIT_STARTED --> [*] : "Error: multiple init calls"
```

Sources: [ompi/runtime/mpiruntime.h:75-90](), [ompi/runtime/ompi_mpi_init.c:356-384]()

## Core Initialization Sequence

The main initialization logic in `ompi_mpi_init` follows a carefully orchestrated sequence:

```mermaid
flowchart TD
    A["ompi_mpi_init()"] --> B["Atomic state transition<br/>NOT_INITIALIZED → INIT_STARTED"]
    B --> C["ompi_mpi_thread_level()<br/>Thread support negotiation"]
    C --> D["ompi_mpi_instance_init()<br/>Instance and OPAL setup"]
    D --> E["ompi_comm_init_mpi3()<br/>Communicator subsystem"]
    E --> F["PMIx modex/fence<br/>Process coordination"]
    F --> G["Component initialization<br/>PML, BTL, OSC, collectives"]
    G --> H["ompi_init_preconnect_mpi()<br/>Optional preconnection"]
    H --> I["State transition<br/>INIT_STARTED → INIT_COMPLETED"]
    
    B --> J["Error: Already initialized<br/>or finalized"]
    J --> K["Return error"]
```

Sources: [ompi/runtime/ompi_mpi_init.c:339-641]()

## Thread Level Management

The system negotiates thread support levels between application requirements and implementation capabilities:

| Function | Purpose |
|----------|---------|
| `ompi_getenv_mpi_thread_level()` | Parse `OMPI_MPI_THREAD_LEVEL` environment variable |
| `ompi_mpi_thread_level()` | Negotiate and set thread support level |

```mermaid
flowchart LR
    A["Application Request<br/>(MPI_THREAD_*)"] --> B["Environment Override<br/>OMPI_MPI_THREAD_LEVEL"]
    B --> C["ompi_mpi_thread_level()"]
    C --> D["Set ompi_mpi_thread_provided"]
    C --> E["Set ompi_mpi_thread_multiple"]
    C --> F["Set ompi_mpi_main_thread"]
```

Sources: [ompi/runtime/ompi_mpi_init.c:272-329](), [ompi/runtime/ompi_mpi_init.c:394]()

## Parameter Registration and Processing

MCA parameter handling is centralized in the parameter subsystem:

### Key Parameter Categories

| Category | Examples | Purpose |
|----------|----------|---------|
| **Debugging** | `mpi_param_check`, `show_handle_leaks` | Development and debugging support |
| **Performance** | `yield_when_idle`, `event_tick_rate` | Runtime performance tuning |
| **Features** | `dynamics_enabled`, `use_sparse_group_storage` | Feature enablement |
| **Fault Tolerance** | `ft_enable`, `ft_verbose` | ULFM fault tolerance support |

```mermaid
flowchart TD
    A["ompi_mpi_register_params()"] --> B["Debug Parameters<br/>param_check, handle_leaks"]
    A --> C["Performance Parameters<br/>yield_when_idle, event_tick_rate"]
    A --> D["Feature Parameters<br/>dynamics_enabled, sparse_groups"]
    A --> E["Fault Tolerance Parameters<br/>ft_enable, ft_verbose"]
    
    B --> F["Parameter Validation"]
    C --> F
    D --> F
    E --> F
    
    F --> G["Global Variable Assignment"]
```

Sources: [ompi/runtime/ompi_mpi_params.c:109-454]()

## Component Integration Points

The initialization system coordinates with multiple MPI subsystems:

```mermaid
graph TD
    Init["ompi_mpi_init()"] --> Inst["ompi_mpi_instance_init()"]
    Init --> Comm["ompi_comm_init_mpi3()"]
    Init --> PML["MCA_PML_CALL(add_comm)"]
    Init --> Coll["mca_coll_base_comm_select()"]
    Init --> DPM["ompi_dpm_dyn_init()"]
    
    Inst --> OPAL["OPAL Runtime Services"]
    Inst --> RTE["PRRTE/PMIx Integration"]
    
    Comm --> CommWorld["MPI_COMM_WORLD setup"]
    Comm --> CommSelf["MPI_COMM_SELF setup"]
    
    PML --> Transport["Transport Layer<br/>(BTL/MTL)"]
    Coll --> Algorithms["Collective Algorithms"]
```

Sources: [ompi/runtime/ompi_mpi_init.c:396-611]()

## Error Handling and Abort Mechanisms

The initialization system provides robust error handling through multiple mechanisms:

### Error Handler Setup

```mermaid
flowchart LR
    A["Initialization Error"] --> B["ompi_errhandler_invoke()"]
    B --> C["Error Handler Type"]
    C --> D["MPI_ERRORS_ARE_FATAL"]
    C --> E["MPI_ERRORS_ABORT"]
    C --> F["MPI_ERRORS_RETURN"]
    
    D --> G["ompi_mpi_abort()<br/>Terminate entire job"]
    E --> H["ompi_mpi_abort()<br/>Terminate processes in comm"]
    F --> I["Return error code"]
```

Sources: [ompi/errhandler/errhandler_predefined.c:68-216](), [ompi/runtime/ompi_mpi_abort.c:124-202]()

### State-Aware Error Reporting

The error handling system adapts its behavior based on initialization state:

| State | Error Behavior |
|-------|----------------|
| `< INIT_COMPLETED` | Simple stderr output, no MPI error handling |
| `INIT_COMPLETED` to `FINALIZE_STARTED` | Full MPI error handling with `opal_show_help()` |
| `>= FINALIZE_PAST_COMM_SELF_DESTRUCT` | Limited error handling, direct output |

Sources: [ompi/errhandler/errhandler_predefined.c:396-497]()

## Key Data Structures

### Global State Variables

```c
// Runtime state tracking
extern opal_atomic_int32_t ompi_mpi_state;
extern volatile bool ompi_rte_initialized;

// Thread support tracking  
extern bool ompi_mpi_thread_multiple;
extern int ompi_mpi_thread_requested;
extern int ompi_mpi_thread_provided;
extern opal_thread_t *ompi_mpi_main_thread;
```

Sources: [ompi/runtime/mpiruntime.h:56-67](), [ompi/runtime/ompi_mpi_init.c:128-135]()

### State Enumeration

```c
typedef enum {
    OMPI_MPI_STATE_NOT_INITIALIZED = 0,
    OMPI_MPI_STATE_INIT_STARTED,
    OMPI_MPI_STATE_INIT_COMPLETED,
    OMPI_MPI_STATE_FINALIZE_STARTED,
    OMPI_MPI_STATE_FINALIZE_PAST_COMM_SELF_DESTRUCT,
    OMPI_MPI_STATE_FINALIZE_COMPLETED
} ompi_mpi_state_t;
```

Sources: [ompi/runtime/mpiruntime.h:75-90]()

## API Functions

### Primary Initialization Functions

| Function | Purpose | Location |
|----------|---------|----------|
| `ompi_mpi_init()` | Main initialization entry point | [ompi/runtime/ompi_mpi_init.c:339]() |
| `ompi_mpi_finalize()` | Cleanup and shutdown | [ompi/runtime/ompi_mpi_finalize.c:108]() |
| `ompi_mpi_abort()` | Emergency termination | [ompi/runtime/ompi_mpi_abort.c:124]() |

### Supporting Functions

| Function | Purpose | Location |
|----------|---------|----------|
| `ompi_mpi_register_params()` | Register MCA parameters | [ompi/runtime/ompi_mpi_params.c:109]() |
| `ompi_getenv_mpi_thread_level()` | Parse thread level from environment | [ompi/runtime/ompi_mpi_init.c:272]() |
| `ompi_mpi_thread_level()` | Set thread support level | [ompi/runtime/ompi_mpi_init.c:308]() |

Sources: [ompi/runtime/mpiruntime.h:216-234](), [ompi/runtime/ompi_mpi_init.c](), [ompi/runtime/ompi_mpi_params.c]()

---

# Page: Communication Systems

# Communication Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ompi/mca/osc/rdma/osc_rdma.h](ompi/mca/osc/rdma/osc_rdma.h)
- [ompi/mca/osc/rdma/osc_rdma_accumulate.c](ompi/mca/osc/rdma/osc_rdma_accumulate.c)
- [ompi/mca/osc/rdma/osc_rdma_active_target.c](ompi/mca/osc/rdma/osc_rdma_active_target.c)
- [ompi/mca/osc/rdma/osc_rdma_comm.c](ompi/mca/osc/rdma/osc_rdma_comm.c)
- [ompi/mca/osc/rdma/osc_rdma_comm.h](ompi/mca/osc/rdma/osc_rdma_comm.h)
- [ompi/mca/osc/rdma/osc_rdma_component.c](ompi/mca/osc/rdma/osc_rdma_component.c)
- [ompi/mca/osc/rdma/osc_rdma_dynamic.c](ompi/mca/osc/rdma/osc_rdma_dynamic.c)
- [ompi/mca/osc/rdma/osc_rdma_frag.c](ompi/mca/osc/rdma/osc_rdma_frag.c)
- [ompi/mca/osc/rdma/osc_rdma_frag.h](ompi/mca/osc/rdma/osc_rdma_frag.h)
- [ompi/mca/osc/rdma/osc_rdma_lock.h](ompi/mca/osc/rdma/osc_rdma_lock.h)
- [ompi/mca/osc/rdma/osc_rdma_module.c](ompi/mca/osc/rdma/osc_rdma_module.c)
- [ompi/mca/osc/rdma/osc_rdma_passive_target.c](ompi/mca/osc/rdma/osc_rdma_passive_target.c)
- [ompi/mca/osc/rdma/osc_rdma_peer.c](ompi/mca/osc/rdma/osc_rdma_peer.c)
- [ompi/mca/osc/rdma/osc_rdma_peer.h](ompi/mca/osc/rdma/osc_rdma_peer.h)
- [ompi/mca/osc/rdma/osc_rdma_request.c](ompi/mca/osc/rdma/osc_rdma_request.c)
- [ompi/mca/osc/rdma/osc_rdma_request.h](ompi/mca/osc/rdma/osc_rdma_request.h)
- [ompi/mca/osc/rdma/osc_rdma_sync.h](ompi/mca/osc/rdma/osc_rdma_sync.h)
- [ompi/mca/osc/rdma/osc_rdma_types.h](ompi/mca/osc/rdma/osc_rdma_types.h)
- [ompi/mca/pml/ob1/pml_ob1.c](ompi/mca/pml/ob1/pml_ob1.c)
- [ompi/mca/pml/ob1/pml_ob1.h](ompi/mca/pml/ob1/pml_ob1.h)
- [ompi/mca/pml/ob1/pml_ob1_component.c](ompi/mca/pml/ob1/pml_ob1_component.c)
- [ompi/mca/pml/ob1/pml_ob1_hdr.h](ompi/mca/pml/ob1/pml_ob1_hdr.h)
- [ompi/mca/pml/ob1/pml_ob1_irecv.c](ompi/mca/pml/ob1/pml_ob1_irecv.c)
- [ompi/mca/pml/ob1/pml_ob1_isend.c](ompi/mca/pml/ob1/pml_ob1_isend.c)
- [ompi/mca/pml/ob1/pml_ob1_rdma.c](ompi/mca/pml/ob1/pml_ob1_rdma.c)
- [ompi/mca/pml/ob1/pml_ob1_rdmafrag.c](ompi/mca/pml/ob1/pml_ob1_rdmafrag.c)
- [ompi/mca/pml/ob1/pml_ob1_rdmafrag.h](ompi/mca/pml/ob1/pml_ob1_rdmafrag.h)
- [ompi/mca/pml/ob1/pml_ob1_recvfrag.c](ompi/mca/pml/ob1/pml_ob1_recvfrag.c)
- [ompi/mca/pml/ob1/pml_ob1_recvfrag.h](ompi/mca/pml/ob1/pml_ob1_recvfrag.h)
- [ompi/mca/pml/ob1/pml_ob1_recvreq.c](ompi/mca/pml/ob1/pml_ob1_recvreq.c)
- [ompi/mca/pml/ob1/pml_ob1_recvreq.h](ompi/mca/pml/ob1/pml_ob1_recvreq.h)
- [ompi/mca/pml/ob1/pml_ob1_sendreq.c](ompi/mca/pml/ob1/pml_ob1_sendreq.c)
- [ompi/mca/pml/ob1/pml_ob1_sendreq.h](ompi/mca/pml/ob1/pml_ob1_sendreq.h)
- [opal/mca/btl/sm/btl_sm_send.c](opal/mca/btl/sm/btl_sm_send.c)

</details>



This document covers the core communication subsystems in Open MPI that handle point-to-point messaging, one-sided communication (RMA), and their supporting transport mechanisms. These systems form the foundation for MPI message passing operations including `MPI_Send`, `MPI_Recv`, `MPI_Put`, `MPI_Get`, and related functions.

For collective communication algorithms, see [Collective Communication](#6). For network transport layer details, see [Network Transport Layers](#7).

## Architecture Overview

The communication systems in Open MPI are organized into several key frameworks that work together to provide efficient message passing capabilities:

```mermaid
graph TB
    subgraph "MPI API Layer"
        SendRecv["MPI_Send/MPI_Recv<br/>MPI_Isend/MPI_Irecv"]
        RMA["MPI_Put/MPI_Get<br/>MPI_Accumulate"]
        IO["MPI_File_read<br/>MPI_File_write"]
    end
    
    subgraph "Communication Frameworks"
        PML["Point-to-Point Message Layer<br/>mca_pml_ob1_t"]
        OSC["One-Sided Communication<br/>ompi_osc_rdma_module_t"]
        OMPIO["MPI-IO Implementation<br/>OMPIO"]
    end
    
    subgraph "Protocol Implementations"
        OB1["OB1 Component<br/>mca_pml_ob1_component_t"]
        MTL["MTL Framework<br/>mca_mtl_base_module_t"]
        OSC_RDMA["OSC RDMA Component<br/>ompi_osc_rdma_component_t"]
    end
    
    subgraph "Transport Layer"
        BTL["Byte Transfer Layer<br/>mca_btl_base_module_t"]
        BML["BTL Management Layer<br/>mca_bml_base_module_t"]
    end
    
    SendRecv --> PML
    RMA --> OSC
    IO --> OMPIO
    
    PML --> OB1
    PML --> MTL
    OSC --> OSC_RDMA
    
    OB1 --> BML
    MTL --> BTL
    OSC_RDMA --> BTL
    BML --> BTL
```

Sources: [ompi/mca/pml/ob1/pml_ob1.c:67-98](), [ompi/mca/osc/rdma/osc_rdma_component.c:94-112]()

## Point-to-Point Messaging (PML Framework)

The Point-to-Point Message Layer (PML) provides the core infrastructure for MPI send and receive operations. The primary implementation is the OB1 (OpenMPI Byte Transfer Layer 1) component.

### PML OB1 Component

The `mca_pml_ob1_t` structure serves as the main module for point-to-point communication:

```mermaid
graph TB
    subgraph "PML OB1 Core Structure"
        PML_OB1["mca_pml_ob1_t<br/>Main PML module"]
        SendReq["mca_pml_ob1_send_request_t<br/>Send request management"]
        RecvReq["mca_pml_ob1_recv_request_t<br/>Receive request management"]
        Comm["mca_pml_ob1_comm_t<br/>Communicator state"]
    end
    
    subgraph "Request Processing"
        SendPath["mca_pml_ob1_isend()<br/>Non-blocking send"]
        RecvPath["mca_pml_ob1_irecv()<br/>Non-blocking receive"]
        MatchEngine["mca_pml_ob1_recv_frag_match()<br/>Message matching"]
    end
    
    subgraph "Protocol Handling"
        EagerProto["Eager Protocol<br/>Small messages"]
        RendezvousProto["Rendezvous Protocol<br/>Large messages"]
        RDMAProto["RDMA Protocol<br/>Zero-copy transfers"]
    end
    
    PML_OB1 --> SendReq
    PML_OB1 --> RecvReq
    PML_OB1 --> Comm
    
    SendReq --> SendPath
    RecvReq --> RecvPath
    RecvPath --> MatchEngine
    
    SendPath --> EagerProto
    SendPath --> RendezvousProto
    SendPath --> RDMAProto
```

Sources: [ompi/mca/pml/ob1/pml_ob1.h:54-98](), [ompi/mca/pml/ob1/pml_ob1_component.c:67-89]()

#### Send Request Lifecycle

Send requests flow through several states managed by the `mca_pml_ob1_send_request_t` structure:

| Component | Function | Purpose |
|-----------|----------|---------|
| `mca_pml_ob1_isend()` | [ompi/mca/pml/ob1/pml_ob1_isend.c:152-217]() | Initiates non-blocking send |
| `mca_pml_ob1_send_inline()` | [ompi/mca/pml/ob1/pml_ob1_isend.c:79-150]() | Fast path for small messages |
| `mca_pml_ob1_send_request_start_btl()` | [ompi/mca/pml/ob1/pml_ob1_sendreq.c:430-503]() | Protocol selection and initiation |
| `mca_pml_ob1_send_request_schedule()` | [ompi/mca/pml/ob1/pml_ob1_sendreq.c:504-580]() | Fragment scheduling |

#### Receive Request Processing

Receive operations use a sophisticated matching engine to handle out-of-order message arrival:

```mermaid
graph LR
    subgraph "Message Arrival"
        Frag["mca_pml_ob1_recv_frag_t<br/>Incoming fragment"]
        Match["mca_pml_ob1_recv_frag_match()<br/>Matching logic"]
    end
    
    subgraph "Queue Management"
        Posted["Posted Receives<br/>specific_receives"]
        Unexpected["Unexpected Messages<br/>unexpected_frags"]
        OutOfOrder["Out-of-order<br/>frags_cant_match"]
    end
    
    subgraph "Request Completion"
        Progress["mca_pml_ob1_recv_request_progress_frag()<br/>Data unpacking"]
        Complete["recv_request_pml_complete_check()<br/>Completion check"]
    end
    
    Frag --> Match
    Match --> Posted
    Match --> Unexpected
    Match --> OutOfOrder
    Posted --> Progress
    Progress --> Complete
```

Sources: [ompi/mca/pml/ob1/pml_ob1_recvfrag.c:296-324](), [ompi/mca/pml/ob1/pml_ob1_recvreq.c:557-605]()

### MTL Framework Integration

The Message Transport Layer (MTL) provides an alternative interface for fabrics that support native MPI semantics:

| MTL Component | Interface | Purpose |
|---------------|-----------|---------|
| `mca_mtl_base_module_t` | MTL interface | Direct fabric access |
| `mca_mtl_ofi_module_t` | OFI implementation | OpenFabrics Interface support |
| `mca_pml_ob1_send_inline()` | BTL sendi interface | Optimized small message path |

Sources: [ompi/mca/pml/ob1/pml_ob1_isend.c:125-128](), [ompi/mca/mtl/base/base.h]()

## One-Sided Communication (RMA)

The One-Sided Communication framework enables Remote Memory Access operations through the OSC (One-Sided Communication) RDMA component.

### OSC RDMA Component Architecture

The `ompi_osc_rdma_module_t` structure manages RMA windows and operations:

```mermaid
graph TB
    subgraph "Window Management"
        Module["ompi_osc_rdma_module_t<br/>Window module"]
        State["ompi_osc_rdma_state_t<br/>Window state"]
        Peer["ompi_osc_rdma_peer_t<br/>Remote peer info"]
    end
    
    subgraph "RMA Operations"
        Put["ompi_osc_rdma_put()<br/>Put operation"]
        Get["ompi_osc_rdma_get()<br/>Get operation"]
        Acc["ompi_osc_rdma_accumulate()<br/>Accumulate operation"]
        CAS["ompi_osc_rdma_compare_and_swap()<br/>Atomic CAS"]
    end
    
    subgraph "Synchronization"
        ActiveTarget["Active Target<br/>ompi_osc_rdma_fence()"]
        PassiveTarget["Passive Target<br/>ompi_osc_rdma_lock()"]
        PSCW["Post-Start-Complete-Wait<br/>PSCW synchronization"]
    end
    
    Module --> State
    Module --> Peer
    
    Put --> Module
    Get --> Module
    Acc --> Module
    CAS --> Module
    
    ActiveTarget --> Module
    PassiveTarget --> Module
    PSCW --> Module
```

Sources: [ompi/mca/osc/rdma/osc_rdma.h:133-318](), [ompi/mca/osc/rdma/osc_rdma_component.c:115-150]()

### RMA Operation Implementation

RMA operations are implemented through several key functions in the OSC RDMA component:

| Operation | Implementation | Protocol |
|-----------|----------------|----------|
| `MPI_Put` | `ompi_osc_rdma_put()` | Direct RDMA or fragmented transfer |
| `MPI_Get` | `ompi_osc_rdma_get()` | Direct RDMA read operation |
| `MPI_Accumulate` | `ompi_osc_rdma_accumulate()` | Atomic operations or get-op-put |
| `MPI_Get_accumulate` | `ompi_osc_rdma_get_accumulate()` | Combined get and accumulate |

#### Accumulate Operations

The accumulate implementation uses multiple strategies based on operation characteristics:

```mermaid
graph TB
    subgraph "Accumulate Path Selection"
        AccOp["ompi_osc_rdma_accumulate()"]
        Check["Operation Analysis"]
        Local["ompi_osc_rdma_gacc_local()<br/>Local accumulate"]
        AMO["ompi_osc_rdma_gacc_amo()<br/>Atomic operations"]
        GetOpPut["Get-Op-Put Protocol<br/>ompi_osc_rdma_gacc_contig()"]
    end
    
    AccOp --> Check
    Check -->|"Local target"| Local
    Check -->|"Small + atomic"| AMO
    Check -->|"Large or complex"| GetOpPut
```

Sources: [ompi/mca/osc/rdma/osc_rdma_accumulate.c:67-128](), [ompi/mca/osc/rdma/osc_rdma_accumulate.c:360-427]()

### Synchronization Models

OSC RDMA supports both active and passive target synchronization:

#### Active Target Synchronization

```mermaid
graph LR
    subgraph "Fence Synchronization"
        FenceStart["MPI_Win_fence(start)"]
        RMAOps["RMA Operations"]
        FenceEnd["MPI_Win_fence(end)"]
    end
    
    subgraph "PSCW Synchronization"
        Post["MPI_Win_post()"]
        Start["MPI_Win_start()"]
        Complete["MPI_Win_complete()"]
        Wait["MPI_Win_wait()"]
    end
    
    FenceStart --> RMAOps
    RMAOps --> FenceEnd
    
    Post --> Start
    Start --> Complete
    Complete --> Wait
```

#### Passive Target Synchronization

Passive target operations use locking mechanisms implemented in `ompi_osc_rdma_lock()` and related functions:

| Lock Type | Implementation | Characteristics |
|-----------|----------------|-----------------|
| Exclusive | `OMPI_OSC_RDMA_LOCK_EXCLUSIVE` | Single accessor |
| Shared | `OMPI_OSC_RDMA_LOCK_SHARED` | Multiple readers |
| Lock All | `ompi_osc_rdma_lock_all()` | Global lock acquisition |

Sources: [ompi/mca/osc/rdma/osc_rdma_active_target.c:109-200](), [ompi/mca/osc/rdma/osc_rdma_passive_target.c:100-150](), [ompi/mca/osc/rdma/osc_rdma_lock.h:24-46]()

## Communication Protocols and Data Flow

### Protocol Selection Logic

The communication systems use multiple protocols based on message characteristics:

```mermaid
graph TB
    subgraph "Protocol Decision Tree"
        MsgSize["Message Size Analysis"]
        EagerThresh["< eager_limit"]
        RendezvousThresh["< rendezvous_limit"]
        RDMAThresh["RDMA capable"]
    end
    
    subgraph "Protocol Types"
        Eager["Eager Protocol<br/>Immediate send"]
        Rendezvous["Rendezvous Protocol<br/>Handshake + transfer"]
        RDMA["RDMA Protocol<br/>Zero-copy transfer"]
    end
    
    MsgSize --> EagerThresh
    EagerThresh -->|"Yes"| Eager
    EagerThresh -->|"No"| RendezvousThresh
    RendezvousThresh -->|"Yes"| Rendezvous
    RendezvousThresh -->|"No"| RDMAThresh
    RDMAThresh --> RDMA
```

### Memory Registration and RDMA

For high-performance transfers, the system uses BTL-level RDMA operations:

| Function | Purpose | Usage |
|----------|---------|-------|
| `ompi_osc_rdma_register()` | Memory registration | Pin memory for RDMA |
| `ompi_osc_rdma_btl_get()` | RDMA read operation | Zero-copy get |
| `ompi_osc_rdma_btl_put()` | RDMA write operation | Zero-copy put |
| `ompi_osc_rdma_btl_fop()` | Fetch-and-op atomic | Hardware atomics |

Sources: [ompi/mca/osc/rdma/osc_rdma_comm.c:53-148](), [ompi/mca/pml/ob1/pml_ob1_recvreq.c:510-547]()

The communication systems form the core of Open MPI's message passing capabilities, providing optimized protocols for different message sizes and communication patterns while maintaining compatibility across diverse network fabrics and hardware architectures.

---

# Page: Point-to-Point Messaging

# Point-to-Point Messaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/ompi_check_ucx.m4](config/ompi_check_ucx.m4)
- [ompi/mca/osc/ucx/osc_ucx.h](ompi/mca/osc/ucx/osc_ucx.h)
- [ompi/mca/osc/ucx/osc_ucx_active_target.c](ompi/mca/osc/ucx/osc_ucx_active_target.c)
- [ompi/mca/osc/ucx/osc_ucx_comm.c](ompi/mca/osc/ucx/osc_ucx_comm.c)
- [ompi/mca/osc/ucx/osc_ucx_component.c](ompi/mca/osc/ucx/osc_ucx_component.c)
- [ompi/mca/osc/ucx/osc_ucx_passive_target.c](ompi/mca/osc/ucx/osc_ucx_passive_target.c)
- [ompi/mca/osc/ucx/osc_ucx_request.c](ompi/mca/osc/ucx/osc_ucx_request.c)
- [ompi/mca/osc/ucx/osc_ucx_request.h](ompi/mca/osc/ucx/osc_ucx_request.h)
- [ompi/mca/pml/ob1/pml_ob1.c](ompi/mca/pml/ob1/pml_ob1.c)
- [ompi/mca/pml/ob1/pml_ob1.h](ompi/mca/pml/ob1/pml_ob1.h)
- [ompi/mca/pml/ob1/pml_ob1_component.c](ompi/mca/pml/ob1/pml_ob1_component.c)
- [ompi/mca/pml/ob1/pml_ob1_hdr.h](ompi/mca/pml/ob1/pml_ob1_hdr.h)
- [ompi/mca/pml/ob1/pml_ob1_irecv.c](ompi/mca/pml/ob1/pml_ob1_irecv.c)
- [ompi/mca/pml/ob1/pml_ob1_isend.c](ompi/mca/pml/ob1/pml_ob1_isend.c)
- [ompi/mca/pml/ob1/pml_ob1_rdma.c](ompi/mca/pml/ob1/pml_ob1_rdma.c)
- [ompi/mca/pml/ob1/pml_ob1_rdmafrag.c](ompi/mca/pml/ob1/pml_ob1_rdmafrag.c)
- [ompi/mca/pml/ob1/pml_ob1_rdmafrag.h](ompi/mca/pml/ob1/pml_ob1_rdmafrag.h)
- [ompi/mca/pml/ob1/pml_ob1_recvfrag.c](ompi/mca/pml/ob1/pml_ob1_recvfrag.c)
- [ompi/mca/pml/ob1/pml_ob1_recvfrag.h](ompi/mca/pml/ob1/pml_ob1_recvfrag.h)
- [ompi/mca/pml/ob1/pml_ob1_recvreq.c](ompi/mca/pml/ob1/pml_ob1_recvreq.c)
- [ompi/mca/pml/ob1/pml_ob1_recvreq.h](ompi/mca/pml/ob1/pml_ob1_recvreq.h)
- [ompi/mca/pml/ob1/pml_ob1_sendreq.c](ompi/mca/pml/ob1/pml_ob1_sendreq.c)
- [ompi/mca/pml/ob1/pml_ob1_sendreq.h](ompi/mca/pml/ob1/pml_ob1_sendreq.h)
- [ompi/mca/pml/ucx/pml_ucx.c](ompi/mca/pml/ucx/pml_ucx.c)
- [ompi/mca/pml/ucx/pml_ucx.h](ompi/mca/pml/ucx/pml_ucx.h)
- [ompi/mca/pml/ucx/pml_ucx_component.c](ompi/mca/pml/ucx/pml_ucx_component.c)
- [ompi/mca/pml/ucx/pml_ucx_datatype.c](ompi/mca/pml/ucx/pml_ucx_datatype.c)
- [ompi/mca/pml/ucx/pml_ucx_datatype.h](ompi/mca/pml/ucx/pml_ucx_datatype.h)
- [ompi/mca/pml/ucx/pml_ucx_request.c](ompi/mca/pml/ucx/pml_ucx_request.c)
- [ompi/mca/pml/ucx/pml_ucx_request.h](ompi/mca/pml/ucx/pml_ucx_request.h)
- [opal/mca/btl/sm/btl_sm_send.c](opal/mca/btl/sm/btl_sm_send.c)
- [opal/mca/common/ucx/Makefile.am](opal/mca/common/ucx/Makefile.am)
- [opal/mca/common/ucx/common_ucx.c](opal/mca/common/ucx/common_ucx.c)
- [opal/mca/common/ucx/common_ucx.h](opal/mca/common/ucx/common_ucx.h)
- [opal/mca/common/ucx/common_ucx_wpool.c](opal/mca/common/ucx/common_ucx_wpool.c)
- [opal/mca/common/ucx/common_ucx_wpool.h](opal/mca/common/ucx/common_ucx_wpool.h)
- [opal/mca/common/ucx/common_ucx_wpool_int.h](opal/mca/common/ucx/common_ucx_wpool_int.h)
- [oshmem/mca/sshmem/ucx/Makefile.am](oshmem/mca/sshmem/ucx/Makefile.am)
- [oshmem/mca/sshmem/ucx/configure.m4](oshmem/mca/sshmem/ucx/configure.m4)
- [oshmem/mca/sshmem/ucx/sshmem_ucx.h](oshmem/mca/sshmem/ucx/sshmem_ucx.h)
- [oshmem/mca/sshmem/ucx/sshmem_ucx_component.c](oshmem/mca/sshmem/ucx/sshmem_ucx_component.c)
- [oshmem/mca/sshmem/ucx/sshmem_ucx_module.c](oshmem/mca/sshmem/ucx/sshmem_ucx_module.c)
- [oshmem/mca/sshmem/ucx/sshmem_ucx_shadow.c](oshmem/mca/sshmem/ucx/sshmem_ucx_shadow.c)

</details>



## Purpose and Scope

This page covers Open MPI's point-to-point messaging infrastructure, including the Point-to-point Messaging Layer (PML) framework and its implementations. The PML provides the core message passing functionality for MPI send and receive operations, handling message protocols, request management, and transport selection.

For collective operations, see [Collective Communication](5.4). For one-sided communication operations, see [One-Sided Communication (RMA)](5.2). For I/O operations, see [I/O Subsystem](5.3).

## Architecture Overview

The point-to-point messaging system is organized into multiple layers that abstract different aspects of message transport:

```mermaid
graph TB
    subgraph "MPI API Layer"
        MPI_Send["MPI_Send"]
        MPI_Recv["MPI_Recv"] 
        MPI_Isend["MPI_Isend"]
        MPI_Irecv["MPI_Irecv"]
    end
    
    subgraph "PML Layer"
        PML_OB1["mca_pml_ob1"]
        PML_UCX["mca_pml_ucx"]
        PML_Base["mca_pml_base"]
    end
    
    subgraph "Transport Abstraction"
        MTL_OFI["MTL OFI"]
        BTL_TCP["BTL TCP"]
        BTL_OFI["BTL OFI"]
        UCX_LIB["UCX Library"]
    end
    
    subgraph "Hardware"
        Network["Network Hardware"]
    end
    
    MPI_Send --> PML_OB1
    MPI_Recv --> PML_OB1
    MPI_Isend --> PML_UCX
    MPI_Irecv --> PML_UCX
    
    PML_OB1 --> BTL_TCP
    PML_OB1 --> BTL_OFI
    PML_UCX --> UCX_LIB
    
    MTL_OFI --> Network
    BTL_TCP --> Network
    BTL_OFI --> Network
    UCX_LIB --> Network
```

Sources: [ompi/mca/pml/ob1/pml_ob1.c:67-98](), [ompi/mca/pml/ucx/pml_ucx.c:65-94]()

## PML Framework Structure

The PML (Point-to-point Messaging Layer) provides a common interface for different messaging implementations through the `mca_pml_base_module_t` structure:

```mermaid
graph TB
    subgraph "PML Interface"
        pml_add_procs["pml_add_procs"]
        pml_del_procs["pml_del_procs"]
        pml_isend["pml_isend"]
        pml_irecv["pml_irecv"]
        pml_send["pml_send"]
        pml_recv["pml_recv"]
        pml_start["pml_start"]
        pml_progress["pml_progress"]
    end
    
    subgraph "OB1 Implementation"
        ob1_isend["mca_pml_ob1_isend"]
        ob1_irecv["mca_pml_ob1_irecv"]
        ob1_send["mca_pml_ob1_send"]
        ob1_recv["mca_pml_ob1_recv"]
    end
    
    subgraph "UCX Implementation"
        ucx_isend["mca_pml_ucx_isend"]
        ucx_irecv["mca_pml_ucx_irecv"]
        ucx_send["mca_pml_ucx_send"]
        ucx_recv["mca_pml_ucx_recv"]
    end
    
    pml_isend --> ob1_isend
    pml_irecv --> ob1_irecv
    pml_send --> ob1_send
    pml_recv --> ob1_recv
    
    pml_isend --> ucx_isend
    pml_irecv --> ucx_irecv
    pml_send --> ucx_send
    pml_recv --> ucx_recv
```

The main PML components are:

| Component | Purpose | Key Files |
|-----------|---------|-----------|
| **OB1** | Default PML implementation with eager/rendezvous protocols | `ompi/mca/pml/ob1/` |
| **UCX** | UCX-based PML for high-performance networks | `ompi/mca/pml/ucx/` |
| **Base** | Common PML framework and utilities | `ompi/mca/pml/base/` |

Sources: [ompi/mca/pml/ob1/pml_ob1.c:67-98](), [ompi/mca/pml/ucx/pml_ucx.c:65-94]()

## OB1 Component (Default Implementation)

OB1 is the default PML implementation that supports multiple BTL (Byte Transfer Layer) modules and implements sophisticated message protocols:

### Request Management

OB1 uses separate request structures for send and receive operations:

```mermaid
graph TB
    subgraph "Send Request Lifecycle"
        sendreq_alloc["MCA_PML_OB1_SEND_REQUEST_ALLOC"]
        sendreq_init["MCA_PML_OB1_SEND_REQUEST_INIT"]
        sendreq_start["mca_pml_ob1_send_request_start"]
        sendreq_schedule["mca_pml_ob1_send_request_schedule"]
        sendreq_complete["MCA_PML_OB1_SEND_REQUEST_MPI_COMPLETE"]
    end
    
    subgraph "Receive Request Lifecycle"
        recvreq_alloc["MCA_PML_OB1_RECV_REQUEST_ALLOC"]
        recvreq_init["MCA_PML_OB1_RECV_REQUEST_INIT"]
        recvreq_start["mca_pml_ob1_recv_request_start"]
        recvreq_progress["mca_pml_ob1_recv_request_progress"]
        recvreq_complete["recv_request_pml_complete"]
    end
    
    sendreq_alloc --> sendreq_init
    sendreq_init --> sendreq_start
    sendreq_start --> sendreq_schedule
    sendreq_schedule --> sendreq_complete
    
    recvreq_alloc --> recvreq_init
    recvreq_init --> recvreq_start
    recvreq_start --> recvreq_progress
    recvreq_progress --> recvreq_complete
```

### Message Protocols

OB1 implements multiple protocols based on message size:

| Protocol | Message Size | Description | Files |
|----------|--------------|-------------|-------|
| **Eager** | Small messages | Sent immediately with data | `pml_ob1_sendreq.c` |
| **Rendezvous** | Large messages | Two-phase with handshake | `pml_ob1_recvreq.c:287-362` |
| **RDMA** | Very large messages | Direct memory access | `pml_ob1_rdmafrag.c` |

Sources: [ompi/mca/pml/ob1/pml_ob1_sendreq.c:177-190](), [ompi/mca/pml/ob1/pml_ob1_recvreq.c:287-362]()

### Fragment Management

OB1 uses fragments to manage message transfer:

```mermaid
graph TB
    subgraph "Fragment Types"
        send_frag["mca_pml_ob1_send_frag_t"]
        recv_frag["mca_pml_ob1_recv_frag_t"]
        rdma_frag["mca_pml_ob1_rdma_frag_t"]
    end
    
    subgraph "Fragment Pools"
        send_ranges["mca_pml_ob1.send_ranges"]
        recv_frags["mca_pml_ob1.recv_frags"]
        rdma_frags["mca_pml_ob1.rdma_frags"]
    end
    
    subgraph "Processing"
        frag_callback["mca_pml_ob1_recv_frag_callback"]
        frag_match["mca_pml_ob1_recv_frag_match"]
        frag_schedule["mca_pml_ob1_recv_request_schedule"]
    end
    
    send_frag --> send_ranges
    recv_frag --> recv_frags
    rdma_frag --> rdma_frags
    
    recv_frags --> frag_callback
    frag_callback --> frag_match
    frag_match --> frag_schedule
```

Sources: [ompi/mca/pml/ob1/pml_ob1.c:117-149](), [ompi/mca/pml/ob1/pml_ob1_recvfrag.c:79-105]()

## UCX Component

The UCX PML provides high-performance messaging through the UCX communication library:

### UCX Integration

```mermaid
graph TB
    subgraph "UCX PML Structure"
        ucx_module["ompi_pml_ucx"]
        ucp_context["ucp_context"]
        ucp_worker["ucp_worker"]
        datatype_cache["predefined_types[OMPI_DATATYPE_MAX_PREDEFINED]"]
    end
    
    subgraph "UCX Operations"
        ucp_tag_send["ucp_tag_send_nb"]
        ucp_tag_recv["ucp_tag_recv_nb"]
        ucp_tag_probe["ucp_tag_probe_nb"]
        ucp_worker_progress["ucp_worker_progress"]
    end
    
    subgraph "Request Management"
        ucx_persistent["mca_pml_ucx_persistent_request_t"]
        ucx_freelist["mca_pml_ucx_freelist_t"]
        completed_send["completed_send_req"]
    end
    
    ucx_module --> ucp_context
    ucp_context --> ucp_worker
    ucx_module --> datatype_cache
    
    ucp_worker --> ucp_tag_send
    ucp_worker --> ucp_tag_recv
    ucp_worker --> ucp_tag_probe
    ucp_worker --> ucp_worker_progress
    
    ucx_module --> ucx_persistent
    ucx_persistent --> ucx_freelist
    ucx_module --> completed_send
```

### UCX Message Protocols

The UCX PML supports different send modes:

| Mode | UCX Function | Description |
|------|--------------|-------------|
| **Standard** | `ucp_tag_send_nb` | Asynchronous send |
| **Synchronous** | `ucp_tag_send_sync_nb` | Synchronous send |
| **Buffered** | `mca_pml_ucx_bsend` | Buffered send with copying |

Sources: [ompi/mca/pml/ucx/pml_ucx.c:787-891](), [ompi/mca/pml/ucx/pml_ucx.c:848-865]()

### UCX Worker Address Exchange

UCX requires worker address exchange for endpoint creation:

```mermaid
graph TB
    subgraph "Address Exchange"
        worker_addr["ucp_worker_get_address"]
        modex_send["OPAL_MODEX_SEND"]
        modex_recv["OPAL_MODEX_RECV"]
    end
    
    subgraph "Endpoint Creation"
        ep_params["ucp_ep_params_t"]
        ep_create["ucp_ep_create"]
        proc_endpoints["proc->proc_endpoints[OMPI_PROC_ENDPOINT_TAG_PML]"]
    end
    
    worker_addr --> modex_send
    modex_recv --> ep_params
    ep_params --> ep_create
    ep_create --> proc_endpoints
```

Sources: [ompi/mca/pml/ucx/pml_ucx.c:133-177](), [ompi/mca/pml/ucx/pml_ucx.c:405-440]()

## MTL Framework

The Message Transport Layer (MTL) provides direct access to high-performance fabrics, bypassing the BTL layer for better performance:

### MTL vs PML/BTL

```mermaid
graph TB
    subgraph "PML/BTL Path"
        pml_ob1["PML OB1"]
        btl_layer["BTL Layer"]
        btl_ofi["BTL OFI"]
        btl_tcp["BTL TCP"]
    end
    
    subgraph "MTL Path"
        mtl_ofi["MTL OFI"]
        libfabric["Libfabric/OFI"]
    end
    
    subgraph "Application"
        mpi_api["MPI API"]
    end
    
    mpi_api --> pml_ob1
    mpi_api --> mtl_ofi
    
    pml_ob1 --> btl_layer
    btl_layer --> btl_ofi
    btl_layer --> btl_tcp
    
    mtl_ofi --> libfabric
    btl_ofi --> libfabric
```

Sources: Referenced from architectural understanding and TOC structure

## Request Lifecycle and Completion

Point-to-point operations follow a standard request lifecycle:

### Request States

```mermaid
stateDiagram-v2
    [*] --> OMPI_REQUEST_INACTIVE: Request Creation
    OMPI_REQUEST_INACTIVE --> OMPI_REQUEST_ACTIVE: Start Operation
    OMPI_REQUEST_ACTIVE --> OMPI_REQUEST_ACTIVE: Progress
    OMPI_REQUEST_ACTIVE --> PML_COMPLETE: PML Done
    PML_COMPLETE --> MPI_COMPLETE: User Notification
    MPI_COMPLETE --> [*]: Request Free
    
    OMPI_REQUEST_ACTIVE --> OMPI_REQUEST_CANCELLED: Cancel
    OMPI_REQUEST_CANCELLED --> [*]: Request Free
```

### Progress Engine

The progress engine drives completion of outstanding requests:

```mermaid
graph TB
    subgraph "Progress Components"
        opal_progress["opal_progress"]
        pml_progress["mca_pml_ob1_progress"]
        btl_progress["BTL progress functions"]
        ucx_progress["ucp_worker_progress"]
    end
    
    subgraph "Completion Paths"
        btl_callback["BTL completion callbacks"]
        send_completion["mca_pml_ob1_send_completion"]
        recv_completion["mca_pml_ob1_recv_completion"]
        request_complete["ompi_request_complete"]
    end
    
    opal_progress --> pml_progress
    pml_progress --> btl_progress
    opal_progress --> ucx_progress
    
    btl_progress --> btl_callback
    btl_callback --> send_completion
    btl_callback --> recv_completion
    send_completion --> request_complete
    recv_completion --> request_complete
```

Sources: [ompi/mca/pml/ob1/pml_ob1.c:587-590](), [ompi/mca/pml/ucx/pml_ucx.c:587-590]()

## Message Matching

Message matching is a critical component that pairs incoming messages with posted receives:

### Matching Logic

```mermaid
graph TB
    subgraph "Incoming Message"
        msg_header["Message Header"]
        msg_tag["Tag"]
        msg_src["Source"]
        msg_ctx["Context ID"]
    end
    
    subgraph "Posted Receives"
        specific_recv["Specific Source Receives"]
        any_source["ANY_SOURCE Receives"]
        wild_recv["Wildcard Receives"]
    end
    
    subgraph "Matching Process"
        check_specific["Check Specific Match"]
        check_wild["Check Wildcard Match"]
        unexpected["Add to Unexpected Queue"]
    end
    
    msg_header --> msg_tag
    msg_header --> msg_src
    msg_header --> msg_ctx
    
    msg_tag --> check_specific
    msg_src --> check_specific
    msg_ctx --> check_specific
    
    check_specific --> specific_recv
    check_specific --> check_wild
    check_wild --> any_source
    check_wild --> wild_recv
    check_wild --> unexpected
```

Sources: [ompi/mca/pml/ob1/pml_ob1_recvfrag.c:400-600](), [ompi/mca/pml/ob1/pml_ob1_comm.h]()

---

# Page: OB1 Component

# OB1 Component

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ompi/mca/pml/ob1/pml_ob1.c](ompi/mca/pml/ob1/pml_ob1.c)
- [ompi/mca/pml/ob1/pml_ob1.h](ompi/mca/pml/ob1/pml_ob1.h)
- [ompi/mca/pml/ob1/pml_ob1_component.c](ompi/mca/pml/ob1/pml_ob1_component.c)
- [ompi/mca/pml/ob1/pml_ob1_hdr.h](ompi/mca/pml/ob1/pml_ob1_hdr.h)
- [ompi/mca/pml/ob1/pml_ob1_irecv.c](ompi/mca/pml/ob1/pml_ob1_irecv.c)
- [ompi/mca/pml/ob1/pml_ob1_isend.c](ompi/mca/pml/ob1/pml_ob1_isend.c)
- [ompi/mca/pml/ob1/pml_ob1_rdma.c](ompi/mca/pml/ob1/pml_ob1_rdma.c)
- [ompi/mca/pml/ob1/pml_ob1_rdmafrag.c](ompi/mca/pml/ob1/pml_ob1_rdmafrag.c)
- [ompi/mca/pml/ob1/pml_ob1_rdmafrag.h](ompi/mca/pml/ob1/pml_ob1_rdmafrag.h)
- [ompi/mca/pml/ob1/pml_ob1_recvfrag.c](ompi/mca/pml/ob1/pml_ob1_recvfrag.c)
- [ompi/mca/pml/ob1/pml_ob1_recvfrag.h](ompi/mca/pml/ob1/pml_ob1_recvfrag.h)
- [ompi/mca/pml/ob1/pml_ob1_recvreq.c](ompi/mca/pml/ob1/pml_ob1_recvreq.c)
- [ompi/mca/pml/ob1/pml_ob1_recvreq.h](ompi/mca/pml/ob1/pml_ob1_recvreq.h)
- [ompi/mca/pml/ob1/pml_ob1_sendreq.c](ompi/mca/pml/ob1/pml_ob1_sendreq.c)
- [ompi/mca/pml/ob1/pml_ob1_sendreq.h](ompi/mca/pml/ob1/pml_ob1_sendreq.h)
- [opal/mca/btl/sm/btl_sm_send.c](opal/mca/btl/sm/btl_sm_send.c)

</details>



The OB1 Component is Open MPI's default Point-to-Point Messaging Layer (PML) implementation, providing reliable message passing with support for multiple transport protocols including eager send, rendezvous, and RDMA operations. This document covers the OB1 component's architecture, message protocols, request handling, and integration with the Byte Transfer Layer (BTL) framework.

For information about other PML implementations like UCX, see [UCX Component](#5.1.2). For details about the MTL framework used by some fabrics, see [MTL Framework](#5.1.3).

## Architecture Overview

The OB1 component implements a sophisticated multi-protocol messaging system that automatically selects the optimal transfer method based on message size, network capabilities, and buffer characteristics.

### Core Data Structures

```mermaid
graph TB
    subgraph "PML OB1 Module"
        PML["mca_pml_ob1_t<br/>Main module structure"]
        Component["mca_pml_ob1_component<br/>Component interface"]
    end
    
    subgraph "Request Management"
        SendReq["mca_pml_ob1_send_request_t<br/>Send request tracking"]
        RecvReq["mca_pml_ob1_recv_request_t<br/>Receive request tracking"]
        RecvFrag["mca_pml_ob1_recv_frag_t<br/>Incoming fragments"]
        RdmaFrag["mca_pml_ob1_rdma_frag_t<br/>RDMA operations"]
    end
    
    subgraph "Communication Protocols"
        EagerProto["Eager Protocol<br/>Small messages"]
        RndvProto["Rendezvous Protocol<br/>Large messages"]
        RdmaProto["RDMA Protocol<br/>High-performance transfers"]
    end
    
    subgraph "Headers"
        MatchHdr["mca_pml_ob1_match_hdr_t<br/>Message matching"]
        RndvHdr["mca_pml_ob1_rendezvous_hdr_t<br/>Rendezvous setup"]
        FragHdr["mca_pml_ob1_frag_hdr_t<br/>Fragment headers"]
    end
    
    PML --> SendReq
    PML --> RecvReq
    SendReq --> EagerProto
    SendReq --> RndvProto
    SendReq --> RdmaProto
    RecvReq --> RecvFrag
    RndvProto --> RdmaFrag
    
    EagerProto --> MatchHdr
    RndvProto --> RndvHdr
    RdmaProto --> FragHdr
```

**OB1 Component Architecture**

Sources: [ompi/mca/pml/ob1/pml_ob1.h:54-92](), [ompi/mca/pml/ob1/pml_ob1_sendreq.h:46-63](), [ompi/mca/pml/ob1/pml_ob1_recvreq.h:42-61]()

### Message Flow Pipeline

```mermaid
graph TB
    subgraph "Send Path"
        SendInit["MPI_Send/MPI_Isend"]
        SendAlloc["MCA_PML_OB1_SEND_REQUEST_ALLOC"]
        SendInit2["MCA_PML_OB1_SEND_REQUEST_INIT"]
        SendStart["MCA_PML_OB1_SEND_REQUEST_START"]
        
        SendInit --> SendAlloc
        SendAlloc --> SendInit2
        SendInit2 --> SendStart
    end
    
    subgraph "Protocol Selection"
        ProtoSelect["mca_pml_ob1_send_request_start_btl"]
        EagerCheck["Size < eager_limit?"]
        RndvCheck["RDMA capable?"]
        
        SendStart --> ProtoSelect
        ProtoSelect --> EagerCheck
        EagerCheck -->|Yes| EagerSend["Eager Send"]
        EagerCheck -->|No| RndvCheck
        RndvCheck -->|Yes| RdmaSend["RDMA Transfer"]
        RndvCheck -->|No| RndvSend["Rendezvous Send"]
    end
    
    subgraph "Receive Path"
        RecvPost["MPI_Recv/MPI_Irecv"]
        RecvAlloc["MCA_PML_OB1_RECV_REQUEST_ALLOC"]
        RecvInit2["MCA_PML_OB1_RECV_REQUEST_INIT"]
        RecvStart["MCA_PML_OB1_RECV_REQUEST_START"]
        
        RecvPost --> RecvAlloc
        RecvAlloc --> RecvInit2
        RecvInit2 --> RecvStart
    end
    
    subgraph "Matching Engine"
        FragArrive["mca_pml_ob1_recv_frag_callback_match"]
        MatchProc["mca_pml_ob1_recv_frag_match_proc"]
        MatchOne["match_one"]
        
        FragArrive --> MatchProc
        MatchProc --> MatchOne
        MatchOne --> RecvStart
    end
```

**Message Processing Pipeline**

Sources: [ompi/mca/pml/ob1/pml_ob1_sendreq.c:491-600](), [ompi/mca/pml/ob1/pml_ob1_recvfrag.c:453-500](), [ompi/mca/pml/ob1/pml_ob1_irecv.c:77-102]()

## Message Protocols

### Eager Protocol

The eager protocol is used for small messages that can be sent immediately without receiver acknowledgment. Messages are copied directly into pre-allocated buffers.

```mermaid
graph LR
    subgraph "Sender"
        App1["Application"]
        EagerSend["mca_pml_ob1_send_request_start_copy"]
        BTLSend["mca_bml_base_send"]
    end
    
    subgraph "Network"
        EagerMsg["MATCH Header + Data"]
    end
    
    subgraph "Receiver"
        EagerRecv["mca_pml_ob1_recv_frag_callback_match"]
        MatchEng["Matching Engine"]
        DataCopy["Data Copy to User Buffer"]
    end
    
    App1 --> EagerSend
    EagerSend --> BTLSend
    BTLSend --> EagerMsg
    EagerMsg --> EagerRecv
    EagerRecv --> MatchEng
    MatchEng --> DataCopy
```

**Eager Protocol Flow**

Sources: [ompi/mca/pml/ob1/pml_ob1_sendreq.c:609-700](), [ompi/mca/pml/ob1/pml_ob1_recvfrag.c:296-323]()

### Rendezvous Protocol

The rendezvous protocol is used for large messages, implementing a two-phase approach where the sender first sends a rendezvous request, waits for receiver acknowledgment, then transfers the data.

```mermaid
sequenceDiagram
    participant S as Sender
    participant R as Receiver
    
    Note over S,R: Rendezvous Protocol
    
    S->>R: RNDV Header (message info)
    Note over R: Match posted receive
    R->>S: ACK with transfer details
    S->>R: Data fragments
    Note over R: Assemble fragments
    R->>S: FIN (completion)
```

**Rendezvous Protocol Sequence**

Sources: [ompi/mca/pml/ob1/pml_ob1_sendreq.c:491-600](), [ompi/mca/pml/ob1/pml_ob1_recvreq.c:287-362]()

### RDMA Protocol

For high-performance networks supporting RDMA operations, OB1 can use remote memory access to transfer data directly between memory regions.

| Protocol Component | Function | Description |
|-------------------|----------|-------------|
| Registration | `mca_pml_ob1_rdma_btls` | Memory registration check |
| PUT Operation | `mca_pml_ob1_recv_request_put_frag` | Remote write to receiver |
| GET Operation | `mca_pml_ob1_recv_request_get_frag` | Remote read from sender |
| Completion | `mca_pml_ob1_rget_completion` | RDMA operation completion |

Sources: [ompi/mca/pml/ob1/pml_ob1_recvreq.c:449-547](), [ompi/mca/pml/ob1/pml_ob1_rdma.c:39-114]()

## Request Management

### Send Request Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Allocated: MCA_PML_OB1_SEND_REQUEST_ALLOC
    Allocated --> Initialized: MCA_PML_OB1_SEND_REQUEST_INIT
    Initialized --> Started: MCA_PML_OB1_SEND_REQUEST_START
    Started --> InProgress: Protocol selected
    InProgress --> Completing: Data transfer complete
    Completing --> MPIComplete: MCA_PML_OB1_SEND_REQUEST_MPI_COMPLETE
    MPIComplete --> PMLComplete: send_request_pml_complete
    PMLComplete --> [*]: MCA_PML_OB1_SEND_REQUEST_RETURN
    
    InProgress --> Failed: Transfer error
    Failed --> [*]: Error cleanup
```

**Send Request State Machine**

Sources: [ompi/mca/pml/ob1/pml_ob1_sendreq.h:187-200](), [ompi/mca/pml/ob1/pml_ob1_sendreq.h:258-293]()

### Receive Request Processing

The receive request handling includes message matching, fragment assembly, and completion tracking.

```mermaid
graph TB
    subgraph "Receive Request States"
        RecvPost["Posted Receive<br/>req_match_received = false"]
        RecvMatch["Matched<br/>req_match_received = true"]
        RecvProgress["In Progress<br/>req_bytes_received < req_bytes_packed"]
        RecvComplete["Complete<br/>recv_request_pml_complete"]
    end
    
    subgraph "Fragment Handling"
        FragArrive["Fragment Arrival"]
        FragMatch["Fragment Matching"]
        FragProcess["mca_pml_ob1_recv_request_progress_frag"]
        FragAssemble["Data Assembly"]
    end
    
    subgraph "Completion Check"
        CompCheck["recv_request_pml_complete_check"]
        BytesCheck["req_bytes_received >= req_bytes_packed"]
        MatchCheck["req_match_received == true"]
    end
    
    RecvPost --> RecvMatch
    RecvMatch --> RecvProgress
    RecvProgress --> RecvComplete
    
    FragArrive --> FragMatch
    FragMatch --> FragProcess
    FragProcess --> FragAssemble
    FragAssemble --> CompCheck
    
    CompCheck --> BytesCheck
    CompCheck --> MatchCheck
    BytesCheck --> RecvComplete
    MatchCheck --> RecvComplete
```

**Receive Request Processing Flow**

Sources: [ompi/mca/pml/ob1/pml_ob1_recvreq.h:209-222](), [ompi/mca/pml/ob1/pml_ob1_recvreq.c:557-605]()

## Fragment Management

### Out-of-Order Fragment Handling

OB1 implements sophisticated fragment ordering to handle out-of-order delivery while maintaining message semantics.

```mermaid
graph TB
    subgraph "Fragment Queues"
        UnexpQueue["Unexpected Queue<br/>unexpected_frags"]
        CantMatchQueue["Out-of-Order Queue<br/>frags_cant_match"]
        SpecificQueue["Posted Receives<br/>specific_receives"]
    end
    
    subgraph "Sequence Management"
        SeqCheck["Sequence Check<br/>hdr_seq vs expected_sequence"]
        SeqMatch["In Order"]
        SeqOOO["Out of Order"]
    end
    
    subgraph "Fragment Processing"
        FragCallback["mca_pml_ob1_recv_frag_callback_match"]
        FragMatch["mca_pml_ob1_recv_frag_match_proc"]
        OrderedInsert["ompi_pml_ob1_append_frag_to_ordered_list"]
    end
    
    FragCallback --> FragMatch
    FragMatch --> SeqCheck
    SeqCheck --> SeqMatch
    SeqCheck --> SeqOOO
    
    SeqMatch --> UnexpQueue
    SeqMatch --> SpecificQueue
    SeqOOO --> OrderedInsert
    OrderedInsert --> CantMatchQueue
```

**Fragment Ordering and Queue Management**

Sources: [ompi/mca/pml/ob1/pml_ob1_recvfrag.c:119-231](), [ompi/mca/pml/ob1/pml_ob1_recvfrag.c:443-451]()

### Header Types and Structure

| Header Type | Constant | Purpose | Key Fields |
|-------------|----------|---------|------------|
| Match | `MCA_PML_OB1_HDR_TYPE_MATCH` | Message matching | `hdr_ctx`, `hdr_src`, `hdr_tag`, `hdr_seq` |
| Rendezvous | `MCA_PML_OB1_HDR_TYPE_RNDV` | Large message setup | `hdr_msg_length`, `hdr_src_req` |
| Fragment | `MCA_PML_OB1_HDR_TYPE_FRAG` | Data fragments | `hdr_frag_offset`, `hdr_dst_req` |
| ACK | `MCA_PML_OB1_HDR_TYPE_ACK` | Acknowledgment | `hdr_send_offset`, `hdr_send_size` |
| PUT | `MCA_PML_OB1_HDR_TYPE_PUT` | RDMA put operation | `hdr_dst_ptr`, `hdr_dst_size` |

Sources: [ompi/mca/pml/ob1/pml_ob1_hdr.h:43-52](), [ompi/mca/pml/ob1/pml_ob1_hdr.h:104-152]()

## BTL Integration

### BTL Selection and Usage

```mermaid
graph TB
    subgraph "BML Endpoint"
        EagerBTLs["btl_eager<br/>Small message BTLs"]
        RdmaBTLs["btl_rdma<br/>RDMA capable BTLs"]
        SendBTLs["btl_send<br/>General send BTLs"]
    end
    
    subgraph "Protocol Mapping"
        EagerProto2["Eager Protocol"] --> EagerBTLs
        RndvProto2["Rendezvous Protocol"] --> SendBTLs
        RdmaProto2["RDMA Protocol"] --> RdmaBTLs
    end
    
    subgraph "BTL Operations"
        BTLSend["btl_send"]
        BTLSendi["btl_sendi"]
        BTLPut["btl_put"]
        BTLGet["btl_get"]
    end
    
    EagerBTLs --> BTLSend
    EagerBTLs --> BTLSendi
    SendBTLs --> BTLSend
    RdmaBTLs --> BTLPut
    RdmaBTLs --> BTLGet
```

**BTL Integration Architecture**

Sources: [ompi/mca/pml/ob1/pml_ob1_sendreq.c:78-149](), [ompi/mca/pml/ob1/pml_ob1_rdma.c:39-114]()

### Progress Engine

The OB1 progress engine handles pending operations and drives communication forward.

```mermaid
graph LR
    subgraph "Pending Queues"
        SendPending["send_pending"]
        RecvPending["recv_pending"]
        RdmaPending["rdma_pending"]
        PcktPending["pckt_pending"]
    end
    
    subgraph "Progress Functions"
        SendProgress["mca_pml_ob1_send_request_process_pending"]
        RecvProgress["mca_pml_ob1_recv_request_process_pending"]
        ProgressMacro["MCA_PML_OB1_PROGRESS_PENDING"]
    end
    
    SendPending --> SendProgress
    RecvPending --> RecvProgress
    RdmaPending --> SendProgress
    PcktPending --> ProgressMacro
```

**Progress Engine Components**

Sources: [ompi/mca/pml/ob1/pml_ob1_sendreq.c:50-96](), [ompi/mca/pml/ob1/pml_ob1_recvreq.c:52-69](), [ompi/mca/pml/ob1/pml_ob1.h:67-84]()

## Configuration and Parameters

Key OB1 configuration parameters control protocol behavior and performance characteristics:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `free_list_num` | 4 | Initial free list size |
| `send_pipeline_depth` | 3 | Send pipeline depth |
| `recv_pipeline_depth` | 4 | Receive pipeline depth |
| `max_rdma_per_request` | 4 | Max RDMA operations per request |
| `unexpected_limit` | 128 | Unexpected message buffer size |
| `use_all_rdma` | false | Use all available RDMA BTLs |

Sources: [ompi/mca/pml/ob1/pml_ob1_component.c:200-253]()

---

# Page: UCX Component

# UCX Component

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/ompi_check_ucx.m4](config/ompi_check_ucx.m4)
- [ompi/mca/osc/ucx/osc_ucx.h](ompi/mca/osc/ucx/osc_ucx.h)
- [ompi/mca/osc/ucx/osc_ucx_active_target.c](ompi/mca/osc/ucx/osc_ucx_active_target.c)
- [ompi/mca/osc/ucx/osc_ucx_comm.c](ompi/mca/osc/ucx/osc_ucx_comm.c)
- [ompi/mca/osc/ucx/osc_ucx_component.c](ompi/mca/osc/ucx/osc_ucx_component.c)
- [ompi/mca/osc/ucx/osc_ucx_passive_target.c](ompi/mca/osc/ucx/osc_ucx_passive_target.c)
- [ompi/mca/osc/ucx/osc_ucx_request.c](ompi/mca/osc/ucx/osc_ucx_request.c)
- [ompi/mca/osc/ucx/osc_ucx_request.h](ompi/mca/osc/ucx/osc_ucx_request.h)
- [ompi/mca/pml/ucx/pml_ucx.c](ompi/mca/pml/ucx/pml_ucx.c)
- [ompi/mca/pml/ucx/pml_ucx.h](ompi/mca/pml/ucx/pml_ucx.h)
- [ompi/mca/pml/ucx/pml_ucx_component.c](ompi/mca/pml/ucx/pml_ucx_component.c)
- [ompi/mca/pml/ucx/pml_ucx_datatype.c](ompi/mca/pml/ucx/pml_ucx_datatype.c)
- [ompi/mca/pml/ucx/pml_ucx_datatype.h](ompi/mca/pml/ucx/pml_ucx_datatype.h)
- [ompi/mca/pml/ucx/pml_ucx_request.c](ompi/mca/pml/ucx/pml_ucx_request.c)
- [ompi/mca/pml/ucx/pml_ucx_request.h](ompi/mca/pml/ucx/pml_ucx_request.h)
- [opal/mca/common/ucx/Makefile.am](opal/mca/common/ucx/Makefile.am)
- [opal/mca/common/ucx/common_ucx.c](opal/mca/common/ucx/common_ucx.c)
- [opal/mca/common/ucx/common_ucx.h](opal/mca/common/ucx/common_ucx.h)
- [opal/mca/common/ucx/common_ucx_wpool.c](opal/mca/common/ucx/common_ucx_wpool.c)
- [opal/mca/common/ucx/common_ucx_wpool.h](opal/mca/common/ucx/common_ucx_wpool.h)
- [opal/mca/common/ucx/common_ucx_wpool_int.h](opal/mca/common/ucx/common_ucx_wpool_int.h)
- [oshmem/mca/sshmem/ucx/Makefile.am](oshmem/mca/sshmem/ucx/Makefile.am)
- [oshmem/mca/sshmem/ucx/configure.m4](oshmem/mca/sshmem/ucx/configure.m4)
- [oshmem/mca/sshmem/ucx/sshmem_ucx.h](oshmem/mca/sshmem/ucx/sshmem_ucx.h)
- [oshmem/mca/sshmem/ucx/sshmem_ucx_component.c](oshmem/mca/sshmem/ucx/sshmem_ucx_component.c)
- [oshmem/mca/sshmem/ucx/sshmem_ucx_module.c](oshmem/mca/sshmem/ucx/sshmem_ucx_module.c)
- [oshmem/mca/sshmem/ucx/sshmem_ucx_shadow.c](oshmem/mca/sshmem/ucx/sshmem_ucx_shadow.c)

</details>



This document covers the UCX (Unified Communication X) components within Open MPI, including both the PML (Point-to-Point Messaging Layer) UCX component and the OSC (One-Sided Communication) UCX component. These components provide high-performance communication using the UCX library for point-to-point messaging, RMA operations, and atomic operations.

For information about other point-to-point messaging components, see [OB1 Component](#5.1.1) and [MTL Framework](#5.1.3). For details about one-sided communication concepts, see [One-Sided Communication (RMA)](#5.2).

## Architecture Overview

The UCX components in Open MPI are built on a layered architecture that leverages the UCX library's unified communication capabilities. The design includes shared infrastructure through the common UCX framework and specialized implementations for different communication patterns.

```mermaid
graph TB
    subgraph "MPI Application Layer"
        MPI_PT["MPI Point-to-Point<br/>MPI_Send/Recv"]
        MPI_RMA["MPI One-Sided<br/>MPI_Put/Get"]
    end
    
    subgraph "Open MPI UCX Components"
        PML_UCX["mca_pml_ucx_module_t<br/>PML UCX Component"]
        OSC_UCX["ompi_osc_ucx_module_t<br/>OSC UCX Component"]
    end
    
    subgraph "Common UCX Infrastructure"
        WPOOL["opal_common_ucx_wpool_t<br/>Worker Pool"]
        WPMEM["opal_common_ucx_wpmem_t<br/>Memory Management"]
        CTX["opal_common_ucx_ctx_t<br/>Communication Context"]
    end
    
    subgraph "UCX Library"
        UCP_CTX["ucp_context_h<br/>UCP Context"]
        UCP_WORKER["ucp_worker_h<br/>UCP Worker"]
        UCP_EP["ucp_ep_h<br/>UCP Endpoint"]
        UCP_MEM["ucp_mem_h<br/>UCP Memory"]
    end
    
    MPI_PT --> PML_UCX
    MPI_RMA --> OSC_UCX
    
    PML_UCX --> WPOOL
    OSC_UCX --> WPOOL
    OSC_UCX --> WPMEM
    OSC_UCX --> CTX
    
    WPOOL --> UCP_CTX
    WPOOL --> UCP_WORKER
    WPMEM --> UCP_MEM
    CTX --> UCP_EP
```

Sources: [ompi/mca/pml/ucx/pml_ucx.h:39-62](), [ompi/mca/osc/ucx/osc_ucx.h:119-159](), [opal/mca/common/ucx/common_ucx_wpool.h:45-59]()

## PML UCX Component

The PML UCX component (`mca_pml_ucx_module_t`) provides point-to-point messaging functionality using UCX's tag matching capabilities. It implements the standard MPI send/receive operations with optimizations for different message sizes and communication patterns.

### Core Structure and Initialization

```mermaid
graph TB
    subgraph "PML UCX Module"
        MODULE["mca_pml_ucx_module_t<br/>ompi_pml_ucx"]
        CONTEXT["ucp_context_h<br/>ucp_context"]
        WORKER["ucp_worker_h<br/>ucp_worker"]
        DATATYPES["predefined_types[]<br/>UCX datatypes"]
        REQUESTS["persistent_reqs<br/>Request pool"]
    end
    
    subgraph "Communication Operations"
        SEND["mca_pml_ucx_send()<br/>Blocking send"]
        ISEND["mca_pml_ucx_isend()<br/>Non-blocking send"]
        RECV["mca_pml_ucx_recv()<br/>Blocking receive"]
        IRECV["mca_pml_ucx_irecv()<br/>Non-blocking receive"]
    end
    
    subgraph "UCX Operations"
        TAG_SEND["ucp_tag_send_nb()<br/>UCX tag send"]
        TAG_RECV["ucp_tag_recv_nb()<br/>UCX tag receive"]
        EP["ucp_ep_h<br/>Endpoints"]
    end
    
    MODULE --> CONTEXT
    MODULE --> WORKER
    MODULE --> DATATYPES
    MODULE --> REQUESTS
    
    SEND --> TAG_SEND
    ISEND --> TAG_SEND
    RECV --> TAG_RECV
    IRECV --> TAG_RECV
    
    TAG_SEND --> EP
    TAG_RECV --> EP
```

The PML UCX module is initialized through `mca_pml_ucx_init()` which creates the UCP context and worker, sets up datatype mappings, and configures request handling.

Sources: [ompi/mca/pml/ucx/pml_ucx.h:39-62](), [ompi/mca/pml/ucx/pml_ucx.c:287-369]()

### Tag Encoding and Message Matching

UCX PML uses a 64-bit tag encoding scheme for message matching that includes the MPI tag, source rank, and communicator context:

```mermaid
graph LR
    subgraph "64-bit UCX Tag Structure"
        TAG["MPI Tag<br/>(24 bits)"]
        RANK["Source Rank<br/>(20 bits)"]
        CONTEXT["Context ID<br/>(20 bits)"]
    end
    
    TAG --> RANK
    RANK --> CONTEXT
    
    subgraph "Tag Operations"
        MAKE_SEND["PML_UCX_MAKE_SEND_TAG()"]
        MAKE_RECV["PML_UCX_MAKE_RECV_TAG()"]
        GET_SRC["PML_UCX_TAG_GET_SOURCE()"]
        GET_TAG["PML_UCX_TAG_GET_MPI_TAG()"]
    end
```

The tag encoding allows UCX's hardware-accelerated tag matching to efficiently route messages while preserving MPI semantics.

Sources: [ompi/mca/pml/ucx/pml_ucx_request.h:33-74]()

### Request Management and Completion

```mermaid
graph TB
    subgraph "Request Types"
        OMPI_REQ["ompi_request_t<br/>Base MPI request"]
        PERS_REQ["mca_pml_ucx_persistent_request_t<br/>Persistent requests"]
        CONV["mca_pml_ucx_convertor_t<br/>Datatype converters"]
    end
    
    subgraph "Completion Handlers"
        SEND_COMP["mca_pml_ucx_send_completion()"]
        RECV_COMP["mca_pml_ucx_recv_completion()"]
        BSEND_COMP["mca_pml_ucx_bsend_completion()"]
    end
    
    subgraph "Request Lifecycle"
        INIT["mca_pml_ucx_request_init()"]
        FREE["mca_pml_ucx_request_free()"]
        CLEANUP["mca_pml_ucx_request_cleanup()"]
    end
    
    OMPI_REQ --> SEND_COMP
    OMPI_REQ --> RECV_COMP
    PERS_REQ --> SEND_COMP
    
    INIT --> OMPI_REQ
    OMPI_REQ --> FREE
    FREE --> CLEANUP
```

Sources: [ompi/mca/pml/ucx/pml_ucx_request.c:24-48](), [ompi/mca/pml/ucx/pml_ucx_request.h:100-116]()

## OSC UCX Component

The OSC UCX component (`ompi_osc_ucx_module_t`) implements MPI's one-sided communication (RMA) operations using UCX's RMA capabilities and atomic operations.

### Window Management

```mermaid
graph TB
    subgraph "OSC UCX Module"
        MODULE["ompi_osc_ucx_module_t"]
        FLAVOR["flavor<br/>MPI_WIN_FLAVOR_*"]
        MEM["opal_common_ucx_wpmem_t<br/>Memory registration"]
        STATE_MEM["state_mem<br/>State memory"]
        ADDRS["addrs[]<br/>Remote addresses"]
    end
    
    subgraph "Window Operations"
        PUT["ompi_osc_ucx_put()"]
        GET["ompi_osc_ucx_get()"]
        ACCUMULATE["ompi_osc_ucx_accumulate()"]
        CAS["ompi_osc_ucx_compare_and_swap()"]
    end
    
    subgraph "Synchronization"
        FENCE["ompi_osc_ucx_fence()"]
        LOCK["ompi_osc_ucx_lock()"]
        FLUSH["ompi_osc_ucx_flush()"]
    end
    
    MODULE --> MEM
    MODULE --> STATE_MEM
    MODULE --> ADDRS
    
    PUT --> MEM
    GET --> MEM
    ACCUMULATE --> MEM
    CAS --> MEM
    
    FENCE --> FLUSH
    LOCK --> STATE_MEM
```

Sources: [ompi/mca/osc/ucx/osc_ucx.h:119-159](), [ompi/mca/osc/ucx/osc_ucx_comm.c:502-551]()

### RMA Operations Implementation

The OSC UCX component implements RMA operations through a combination of UCX memory operations and atomic operations:

```mermaid
graph LR
    subgraph "RMA Operation Flow"
        CHECK["check_sync_state()"]
        DYNAMIC["CHECK_DYNAMIC_WIN()"]
        OPERATION["UCX RMA Operation"]
        COMPLETION["Operation Completion"]
    end
    
    CHECK --> DYNAMIC
    DYNAMIC --> OPERATION
    OPERATION --> COMPLETION
    
    subgraph "UCX Operations"
        UCP_PUT["ucp_put_nbi()"]
        UCP_GET["ucp_get_nbi()"]
        UCP_ATOMIC["ucp_atomic_fetch_nb()"]
    end
    
    OPERATION --> UCP_PUT
    OPERATION --> UCP_GET
    OPERATION --> UCP_ATOMIC
```

Sources: [ompi/mca/osc/ucx/osc_ucx_comm.c:514-550](), [ompi/mca/osc/ucx/osc_ucx_comm.c:566-603]()

### Epoch and Synchronization Management

```mermaid
graph TB
    subgraph "Epoch Types"
        NONE["NONE_EPOCH"]
        FENCE["FENCE_EPOCH"]
        POST_WAIT["POST_WAIT_EPOCH"]
        START_COMPLETE["START_COMPLETE_EPOCH"]
        PASSIVE["PASSIVE_EPOCH"]
        PASSIVE_ALL["PASSIVE_ALL_EPOCH"]
    end
    
    subgraph "Synchronization State"
        STATE["ompi_osc_ucx_state_t"]
        LOCK_STATE["lock"]
        ACC_LOCK["acc_lock"]
        REQ_FLAG["req_flag"]
        COMPLETE_COUNT["complete_count"]
    end
    
    STATE --> LOCK_STATE
    STATE --> ACC_LOCK
    STATE --> REQ_FLAG
    STATE --> COMPLETE_COUNT
```

Sources: [ompi/mca/osc/ucx/osc_ucx.h:61-87](), [ompi/mca/osc/ucx/osc_ucx.h:102-112]()

## Common UCX Infrastructure

The common UCX infrastructure provides shared functionality for both PML and OSC components through the `opal_common_ucx` framework.

### Worker Pool Architecture

```mermaid
graph TB
    subgraph "Worker Pool (opal_common_ucx_wpool_t)"
        POOL["Worker Pool"]
        UCP_CTX["ucp_context_h<br/>ucp_ctx"]
        DFLT_WINFO["dflt_winfo<br/>Default worker"]
        IDLE["idle_workers<br/>Idle worker list"]
        ACTIVE["active_workers<br/>Active worker list"]
    end
    
    subgraph "Worker Info (opal_common_ucx_winfo_t)"
        WINFO["Worker Info"]
        WORKER["ucp_worker_h<br/>worker"]
        ENDPOINTS["endpoints[]<br/>UCP endpoints"]
        INFLIGHT["inflight_ops[]<br/>Operation tracking"]
    end
    
    subgraph "Thread-Local Storage"
        CTX_REC["_ctx_record_t<br/>Context record"]
        MEM_REC["_mem_record_t<br/>Memory record"]
        TLS_KEY["tls_key<br/>Thread-local key"]
    end
    
    POOL --> UCP_CTX
    POOL --> DFLT_WINFO
    POOL --> IDLE
    POOL --> ACTIVE
    
    IDLE --> WINFO
    ACTIVE --> WINFO
    WINFO --> WORKER
    WINFO --> ENDPOINTS
    WINFO --> INFLIGHT
    
    CTX_REC --> WINFO
    MEM_REC --> WINFO
    TLS_KEY --> CTX_REC
    TLS_KEY --> MEM_REC
```

Sources: [opal/mca/common/ucx/common_ucx_wpool.h:45-59](), [opal/mca/common/ucx/common_ucx_wpool.h:136-146]()

### Memory Management

The UCX components use a sophisticated memory management system that handles memory registration, remote key exchange, and distributed memory access:

```mermaid
graph TB
    subgraph "Memory Management"
        WPMEM["opal_common_ucx_wpmem_t<br/>Memory object"]
        MEMH["ucp_mem_h<br/>UCX memory handle"]
        MEM_ADDRS["mem_addrs[]<br/>Remote memory addresses"]
        RKEYS["rkeys[]<br/>Remote keys"]
    end
    
    subgraph "Operations"
        PUTGET["opal_common_ucx_wpmem_putget()"]
        CMPSWP["opal_common_ucx_wpmem_cmpswp()"]
        FETCH["opal_common_ucx_wpmem_fetch()"]
        FLUSH["opal_common_ucx_wpmem_flush_ep_nb()"]
    end
    
    WPMEM --> MEMH
    WPMEM --> MEM_ADDRS
    WPMEM --> RKEYS
    
    PUTGET --> WPMEM
    CMPSWP --> WPMEM
    FETCH --> WPMEM
    FLUSH --> WPMEM
```

Sources: [opal/mca/common/ucx/common_ucx_wpool.h:112-128](), [opal/mca/common/ucx/common_ucx_wpool.h:369-419]()

## Configuration and Initialization

### UCX Detection and Configuration

UCX support is detected during the configuration phase through the `OMPI_CHECK_UCX` macro, which verifies UCX library availability and feature support:

| Configuration Check | Purpose |
|-------------------|---------|
| `ucp_cleanup` | Basic UCX library presence |
| UCX version | Ensures UCX >= 1.9.x |
| `ucp_tag_send_nbr` | Non-blocking tag operations |
| `UCP_ATOMIC_*` | Atomic operation support |
| `UCP_WORKER_ADDRESS_FLAGS` | Advanced addressing |

Sources: [config/ompi_check_ucx.m4:23-141]()

### Component Priority and Selection

The UCX components use dynamic priority setting based on detected UCX capabilities:

```mermaid
graph LR
    subgraph "Priority Determination"
        DETECT["UCX Detection"]
        TRANSPORT["Transport Support"]
        DEVICE["Device Support"]
        PRIORITY["Final Priority"]
    end
    
    DETECT --> TRANSPORT
    TRANSPORT --> DEVICE
    DEVICE --> PRIORITY
    
    subgraph "Support Levels"
        NONE["SUPPORT_NONE<br/>Priority: 0"]
        TRANS["SUPPORT_TRANSPORT<br/>Priority: 9"]
        DEV["SUPPORT_DEVICE<br/>Priority: 51/60"]
    end
    
    PRIORITY --> NONE
    PRIORITY --> TRANS
    PRIORITY --> DEV
```

Sources: [ompi/mca/pml/ucx/pml_ucx_component.c:51-98](), [ompi/mca/osc/ucx/osc_ucx_component.c:293-337]()

### Initialization Sequence

```mermaid
graph TB
    subgraph "Component Initialization"
        OPEN["component_open()"]
        REGISTER["component_register()"]
        INIT["component_init()"]
        SELECT["component_select()"]
    end
    
    subgraph "UCX Setup"
        CONFIG["ucp_config_read()"]
        CTX_INIT["ucp_init()"]
        WORKER_CREATE["ucp_worker_create()"]
        ADDR_EXCHANGE["Address Exchange"]
    end
    
    OPEN --> REGISTER
    REGISTER --> INIT
    INIT --> SELECT
    
    SELECT --> CONFIG
    CONFIG --> CTX_INIT
    CTX_INIT --> WORKER_CREATE
    WORKER_CREATE --> ADDR_EXCHANGE
```

Sources: [ompi/mca/pml/ucx/pml_ucx.c:198-274](), [ompi/mca/osc/ucx/osc_ucx_component.c:512-700]()

## Key Data Structures and Operations

### UCX-Specific Request Handling

The UCX components implement custom request management to bridge MPI request semantics with UCX's completion model:

| Structure | Purpose |
|-----------|---------|
| `ompi_request_t` | Base MPI request with UCX integration |
| `mca_pml_ucx_persistent_request_t` | Persistent send/receive requests |
| `ompi_osc_ucx_accumulate_request_t` | Non-blocking accumulate operations |
| `mca_pml_ucx_convertor_t` | Datatype conversion context |

Sources: [ompi/mca/pml/ucx/pml_ucx_request.h:100-116](), [ompi/mca/osc/ucx/osc_ucx_request.h:1-91]()

### Threading and Progress

The UCX components support both single-threaded and multi-threaded execution models through the worker pool architecture:

```mermaid
graph TB
    subgraph "Threading Model"
        SINGLE["Single-threaded<br/>Shared worker"]
        MULTI["Multi-threaded<br/>Per-thread workers"]
    end
    
    subgraph "Progress Mechanism"
        CALLBACK["progress_callback()"]
        UCP_PROGRESS["ucp_worker_progress()"]
        OPAL_PROGRESS["opal_progress()"]
    end
    
    SINGLE --> CALLBACK
    MULTI --> CALLBACK
    CALLBACK --> UCP_PROGRESS
    CALLBACK --> OPAL_PROGRESS
```

Sources: [opal/mca/common/ucx/common_ucx_wpool.c:248-283](), [ompi/mca/osc/ucx/osc_ucx_component.c:239-244]()

---

# Page: MTL Framework

# MTL Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/opal_check_ofi.m4](config/opal_check_ofi.m4)
- [ompi/mca/mtl/ofi/Makefile.am](ompi/mca/mtl/ofi/Makefile.am)
- [ompi/mca/mtl/ofi/configure.m4](ompi/mca/mtl/ofi/configure.m4)
- [ompi/mca/mtl/ofi/help-mtl-ofi.txt](ompi/mca/mtl/ofi/help-mtl-ofi.txt)
- [ompi/mca/mtl/ofi/mtl_ofi.c](ompi/mca/mtl/ofi/mtl_ofi.c)
- [ompi/mca/mtl/ofi/mtl_ofi.h](ompi/mca/mtl/ofi/mtl_ofi.h)
- [ompi/mca/mtl/ofi/mtl_ofi_compat.h](ompi/mca/mtl/ofi/mtl_ofi_compat.h)
- [ompi/mca/mtl/ofi/mtl_ofi_component.c](ompi/mca/mtl/ofi/mtl_ofi_component.c)
- [ompi/mca/mtl/ofi/mtl_ofi_endpoint.c](ompi/mca/mtl/ofi/mtl_ofi_endpoint.c)
- [ompi/mca/mtl/ofi/mtl_ofi_endpoint.h](ompi/mca/mtl/ofi/mtl_ofi_endpoint.h)
- [ompi/mca/mtl/ofi/mtl_ofi_improbe_opt.pm](ompi/mca/mtl/ofi/mtl_ofi_improbe_opt.pm)
- [ompi/mca/mtl/ofi/mtl_ofi_iprobe_opt.pm](ompi/mca/mtl/ofi/mtl_ofi_iprobe_opt.pm)
- [ompi/mca/mtl/ofi/mtl_ofi_irecv_opt.pm](ompi/mca/mtl/ofi/mtl_ofi_irecv_opt.pm)
- [ompi/mca/mtl/ofi/mtl_ofi_isend_opt.pm](ompi/mca/mtl/ofi/mtl_ofi_isend_opt.pm)
- [ompi/mca/mtl/ofi/mtl_ofi_mr.c](ompi/mca/mtl/ofi/mtl_ofi_mr.c)
- [ompi/mca/mtl/ofi/mtl_ofi_opt.h](ompi/mca/mtl/ofi/mtl_ofi_opt.h)
- [ompi/mca/mtl/ofi/mtl_ofi_request.h](ompi/mca/mtl/ofi/mtl_ofi_request.h)
- [ompi/mca/mtl/ofi/mtl_ofi_types.h](ompi/mca/mtl/ofi/mtl_ofi_types.h)
- [ompi/mca/osc/ucx/configure.m4](ompi/mca/osc/ucx/configure.m4)
- [ompi/mca/pml/ucx/configure.m4](ompi/mca/pml/ucx/configure.m4)
- [opal/mca/btl/ofi/Makefile.am](opal/mca/btl/ofi/Makefile.am)
- [opal/mca/btl/ofi/btl_ofi.h](opal/mca/btl/ofi/btl_ofi.h)
- [opal/mca/btl/ofi/btl_ofi_atomics.c](opal/mca/btl/ofi/btl_ofi_atomics.c)
- [opal/mca/btl/ofi/btl_ofi_component.c](opal/mca/btl/ofi/btl_ofi_component.c)
- [opal/mca/btl/ofi/btl_ofi_context.c](opal/mca/btl/ofi/btl_ofi_context.c)
- [opal/mca/btl/ofi/btl_ofi_endpoint.c](opal/mca/btl/ofi/btl_ofi_endpoint.c)
- [opal/mca/btl/ofi/btl_ofi_endpoint.h](opal/mca/btl/ofi/btl_ofi_endpoint.h)
- [opal/mca/btl/ofi/btl_ofi_frag.c](opal/mca/btl/ofi/btl_ofi_frag.c)
- [opal/mca/btl/ofi/btl_ofi_frag.h](opal/mca/btl/ofi/btl_ofi_frag.h)
- [opal/mca/btl/ofi/btl_ofi_module.c](opal/mca/btl/ofi/btl_ofi_module.c)
- [opal/mca/btl/ofi/btl_ofi_rdma.c](opal/mca/btl/ofi/btl_ofi_rdma.c)
- [opal/mca/btl/ofi/btl_ofi_rdma.h](opal/mca/btl/ofi/btl_ofi_rdma.h)
- [opal/mca/btl/ofi/configure.m4](opal/mca/btl/ofi/configure.m4)
- [opal/mca/btl/usnic/Makefile.am](opal/mca/btl/usnic/Makefile.am)
- [opal/mca/btl/usnic/configure.m4](opal/mca/btl/usnic/configure.m4)
- [opal/mca/common/ofi/Makefile.am](opal/mca/common/ofi/Makefile.am)
- [opal/mca/common/ofi/common_ofi.c](opal/mca/common/ofi/common_ofi.c)
- [opal/mca/common/ofi/common_ofi.h](opal/mca/common/ofi/common_ofi.h)
- [opal/mca/common/ofi/configure.m4](opal/mca/common/ofi/configure.m4)
- [opal/mca/common/ofi/help-common-ofi.txt](opal/mca/common/ofi/help-common-ofi.txt)
- [opal/mca/common/ofi/owner.txt](opal/mca/common/ofi/owner.txt)

</details>



The MTL (Message Transport Layer) Framework provides an alternative path for MPI point-to-point messaging that bypasses the PML layer and communicates directly with high-performance network fabrics. This document covers the MTL framework architecture and its primary implementation for OpenFabrics Interface (OFI). For information about the standard PML-based point-to-point messaging path, see [OB1 Component](#5.1.1) and [UCX Component](#5.1.2).

## Framework Architecture

The MTL framework sits between the MPI API layer and network transport layers, providing a streamlined path for point-to-point operations on fabrics that support advanced features like native tag matching.

```mermaid
graph TB
    subgraph "MPI API Layer"
        API["MPI_Send/MPI_Recv<br/>MPI_Isend/MPI_Irecv"]
    end
    
    subgraph "MTL Framework"
        MTL_Base["mca_mtl_base_module_t<br/>MTL Interface"]
        MTL_OFI["mca_mtl_ofi_module_t<br/>OFI MTL Implementation"]
    end
    
    subgraph "OFI MTL Components"
        Component["mca_mtl_ofi_component_t<br/>Component Management"]
        Endpoint["mca_mtl_ofi_endpoint_t<br/>Peer Connections"]
        Request["ompi_mtl_ofi_request_t<br/>Operation Tracking"]
        Context["mca_mtl_ofi_context_t<br/>Execution Contexts"]
    end
    
    subgraph "Fabric Layer"
        OFI["OpenFabrics Interface<br/>libfabric"]
        Provider["OFI Providers<br/>(EFA, PSM2, etc.)"]
    end
    
    API --> MTL_Base
    MTL_Base --> MTL_OFI
    MTL_OFI --> Component
    MTL_OFI --> Endpoint
    MTL_OFI --> Request
    MTL_OFI --> Context
    Component --> OFI
    OFI --> Provider
```

**Sources:** [ompi/mca/mtl/ofi/mtl_ofi.h:41-111](), [ompi/mca/mtl/ofi/mtl_ofi_types.h:115-118]()

## OFI MTL Implementation

The OFI MTL implementation leverages libfabric's advanced features including native tag matching, scalable endpoints, and completion queue data for efficient MPI communication.

### Core Module Structure

```mermaid
graph TB
    subgraph "mca_mtl_ofi_module_t"
        Base["base: mca_mtl_base_module_t<br/>MTL Interface"]
        Fabric["fabric: struct fid_fabric*<br/>Fabric Domain"]
        Domain["domain: struct fid_domain*<br/>Access Domain"]
        AV["av: struct fid_av*<br/>Address Vector"]
        Sep["sep: struct fid_ep*<br/>Scalable Endpoint"]
    end
    
    subgraph "Context Management"
        Contexts["ofi_ctxt: mca_mtl_ofi_context_t*<br/>Execution Contexts Array"]
        CommMap["comm_to_context: int*<br/>Communicator to Context Mapping"]
        ThreadCtx["total_ctxts_used: int<br/>Active Context Count"]
    end
    
    subgraph "Configuration"
        ThreadMultiple["mpi_thread_multiple: bool<br/>Thread Safety Mode"]
        NumContexts["num_ofi_contexts: int<br/>Context Count"]
        EnableSep["enable_sep: int<br/>Scalable Endpoint Enable"]
        ThreadGrouping["thread_grouping: int<br/>Thread Grouping Feature"]
    end
    
    Base --> Fabric
    Fabric --> Domain
    Domain --> AV
    Domain --> Sep
    Sep --> Contexts
    Contexts --> CommMap
    CommMap --> ThreadCtx
```

**Sources:** [ompi/mca/mtl/ofi/mtl_ofi_types.h:41-111](), [ompi/mca/mtl/ofi/mtl_ofi_component.c:95-118]()

## Component Initialization and Provider Selection

The MTL OFI component handles provider discovery, selection, and initialization through a sophisticated process that considers hardware locality and provider capabilities.

```mermaid
graph TB
    subgraph "Component Registration"
        Register["ompi_mtl_ofi_component_register()<br/>Parameter Setup"]
        Priority["param_priority = 25<br/>Component Priority"]
        TagMode["ofi_tag_mode<br/>Tag Format Selection"]
        Progress["control_progress/data_progress<br/>Progress Model"]
    end
    
    subgraph "Provider Selection"
        GetInfo["fi_getinfo()<br/>Provider Discovery"]
        Filter["select_ofi_provider()<br/>Hardware-Aware Selection"]
        Validate["Provider Validation<br/>Capability Checks"]
    end
    
    subgraph "Initialization Flow"
        InitDevice["mca_mtl_ofi_init_device()<br/>Device Setup"]
        InitSep["ompi_mtl_ofi_init_sep()<br/>Scalable Endpoint"]
        InitRegular["ompi_mtl_ofi_init_regular_ep()<br/>Regular Endpoint"]
        TagDefine["ompi_mtl_ofi_define_tag_mode()<br/>Tag Format Setup"]
    end
    
    Register --> GetInfo
    GetInfo --> Filter
    Filter --> Validate
    Validate --> InitDevice
    InitDevice --> InitSep
    InitDevice --> InitRegular
    InitDevice --> TagDefine
```

**Sources:** [ompi/mca/mtl/ofi/mtl_ofi_component.c:567-1480](), [ompi/mca/mtl/ofi/mtl_ofi_component.c:316-374]()

## Request Management and Operation Types

The MTL OFI implementation manages different types of MPI operations through a unified request structure with specialized callbacks for each operation type.

### Request Structure and Types

```mermaid
graph TB
    subgraph "ompi_mtl_ofi_request_t"
        Super["super: mca_mtl_request_t<br/>Base Request"]
        Type["type: ompi_mtl_ofi_request_type_t<br/>Operation Type"]
        Context["ctx: struct fi_context2<br/>OFI Context"]
        CompCount["completion_count: volatile int<br/>Completion Counter"]
    end
    
    subgraph "Callback Functions"
        EventCB["event_callback<br/>Success Handler"]
        ErrorCB["error_callback<br/>Error Handler"]
    end
    
    subgraph "Request Types"
        Send["OMPI_MTL_OFI_SEND<br/>Send Operations"]
        Recv["OMPI_MTL_OFI_RECV<br/>Receive Operations"]
        Ack["OMPI_MTL_OFI_ACK<br/>Acknowledgment"]
        Probe["OMPI_MTL_OFI_PROBE<br/>Probe Operations"]
    end
    
    subgraph "Memory Management"
        Buffer["buffer: void*<br/>Pack Buffer"]
        Length["length: size_t<br/>Buffer Size"]
        Convertor["convertor: opal_convertor_t*<br/>Data Converter"]
        MR["mr: ompi_mtl_ofi_reg_t*<br/>Memory Registration"]
    end
    
    Type --> Send
    Type --> Recv
    Type --> Ack
    Type --> Probe
    Super --> EventCB
    Super --> ErrorCB
    Buffer --> MR
```

**Sources:** [ompi/mca/mtl/ofi/mtl_ofi_request.h:32-98](), [ompi/mca/mtl/ofi/mtl_ofi.h:375-442]()

## Tag Format and Protocol Management

The OFI MTL implements sophisticated tag encoding schemes to pack MPI communicator ID, source rank, and message tag information into OFI tags, with different formats optimized for various provider capabilities.

### Tag Format Selection

```mermaid
graph TB
    subgraph "Tag Mode Selection"
        Auto["MTL_OFI_TAG_AUTO<br/>Automatic Selection"]
        Full["MTL_OFI_TAG_FULL<br/>FI_REMOTE_CQ_DATA"]
        Tag1["MTL_OFI_TAG_1<br/>Fallback Format"]
        Tag2["MTL_OFI_TAG_2<br/>Alternative Format"]
    end
    
    subgraph "Tag Format Structures"
        CQData["CQ Data Mode:<br/>30 bits CID + 32 bits Tag<br/>Source in CQ Data"]
        Format1["Format 1:<br/>12 bits CID + 18 bits Source + 32 bits Tag"]
        Format2["Format 2:<br/>24 bits CID + 18 bits Source + 20 bits Tag"]
    end
    
    subgraph "Protocol Bits"
        SyncSend["sync_send<br/>Synchronous Send Mark"]
        SyncAck["sync_send_ack<br/>Acknowledgment Mark"]
        ProtoMask["sync_proto_mask<br/>Protocol Mask"]
    end
    
    Auto --> Full
    Auto --> Tag1
    Full --> CQData
    Tag1 --> Format1
    Tag2 --> Format2
    
    CQData --> SyncSend
    Format1 --> SyncSend
    Format2 --> SyncSend
```

**Sources:** [ompi/mca/mtl/ofi/mtl_ofi_types.h:141-286](), [ompi/mca/mtl/ofi/mtl_ofi_component.c:377-419]()

## Scalable Endpoints and Context Management

For providers supporting scalable endpoints, the OFI MTL can create multiple transmit and receive contexts to improve multi-threaded performance and reduce lock contention.

### Context Architecture

```mermaid
graph TB
    subgraph "Scalable Endpoint Structure"
        SEP["sep: struct fid_ep*<br/>Scalable Endpoint"]
        NumCtx["num_ofi_contexts<br/>Context Count"]
        RxBits["rx_ctx_bits<br/>Context Bits"]
    end
    
    subgraph "Context Array"
        CtxArray["ofi_ctxt[i]<br/>Context Array"]
        TxEP["tx_ep: struct fid_ep*<br/>Transmit Context"]
        RxEP["rx_ep: struct fid_ep*<br/>Receive Context"]
        CQ["cq: struct fid_cq*<br/>Completion Queue"]
        Lock["context_lock: opal_mutex_t<br/>Thread Lock"]
    end
    
    subgraph "Context Mapping"
        CommCtx["comm_to_context[comm_id]<br/>Communicator Mapping"]
        Threshold["threshold_comm_context_id<br/>Round-robin Threshold"]
        TotalUsed["total_ctxts_used<br/>Active Context Count"]
    end
    
    SEP --> CtxArray
    CtxArray --> TxEP
    CtxArray --> RxEP
    CtxArray --> CQ
    CtxArray --> Lock
    NumCtx --> CommCtx
    CommCtx --> Threshold
```

**Sources:** [ompi/mca/mtl/ofi/mtl_ofi_types.h:29-39](), [ompi/mca/mtl/ofi/mtl_ofi_component.c:444-497](), [ompi/mca/mtl/ofi/mtl_ofi.c:48-166]()

## Progress and Completion Handling

The MTL OFI implementation provides efficient progress mechanisms with support for both single-threaded and multi-threaded operation modes.

```mermaid
graph TB
    subgraph "Progress Functions"
        Progress["ompi_mtl_ofi_progress()<br/>Main Progress Function"]
        CtxProgress["ompi_mtl_ofi_context_progress()<br/>Per-Context Progress"]
        NoInline["ompi_mtl_ofi_progress_no_inline()<br/>Registration Function"]
    end
    
    subgraph "Completion Processing"
        CQRead["fi_cq_read()<br/>Read Completions"]
        EventCB["ofi_req->event_callback<br/>Success Handler"]
        ErrorRead["fi_cq_readerr()<br/>Error Processing"]
        ErrorCB["ofi_req->error_callback<br/>Error Handler"]
    end
    
    subgraph "Threading Support"
        ThreadLocal["ompi_mtl_ofi_per_thread_ctx<br/>Thread-Local Context"]
        ContextLock["MTL_OFI_CONTEXT_LOCK<br/>Context Locking"]
        RoundRobin["Round-robin Context Selection<br/>Multi-threaded Progress"]
    end
    
    Progress --> CtxProgress
    CtxProgress --> CQRead
    CQRead --> EventCB
    CQRead --> ErrorRead
    ErrorRead --> ErrorCB
    Progress --> ThreadLocal
    ThreadLocal --> ContextLock
    ContextLock --> RoundRobin
```

**Sources:** [ompi/mca/mtl/ofi/mtl_ofi.h:133-269](), [ompi/mca/mtl/ofi/mtl_ofi.h:73-79]()

---

# Page: One-Sided Communication (RMA)

# One-Sided Communication (RMA)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ompi/mca/osc/rdma/osc_rdma.h](ompi/mca/osc/rdma/osc_rdma.h)
- [ompi/mca/osc/rdma/osc_rdma_accumulate.c](ompi/mca/osc/rdma/osc_rdma_accumulate.c)
- [ompi/mca/osc/rdma/osc_rdma_active_target.c](ompi/mca/osc/rdma/osc_rdma_active_target.c)
- [ompi/mca/osc/rdma/osc_rdma_comm.c](ompi/mca/osc/rdma/osc_rdma_comm.c)
- [ompi/mca/osc/rdma/osc_rdma_comm.h](ompi/mca/osc/rdma/osc_rdma_comm.h)
- [ompi/mca/osc/rdma/osc_rdma_component.c](ompi/mca/osc/rdma/osc_rdma_component.c)
- [ompi/mca/osc/rdma/osc_rdma_dynamic.c](ompi/mca/osc/rdma/osc_rdma_dynamic.c)
- [ompi/mca/osc/rdma/osc_rdma_frag.c](ompi/mca/osc/rdma/osc_rdma_frag.c)
- [ompi/mca/osc/rdma/osc_rdma_frag.h](ompi/mca/osc/rdma/osc_rdma_frag.h)
- [ompi/mca/osc/rdma/osc_rdma_lock.h](ompi/mca/osc/rdma/osc_rdma_lock.h)
- [ompi/mca/osc/rdma/osc_rdma_module.c](ompi/mca/osc/rdma/osc_rdma_module.c)
- [ompi/mca/osc/rdma/osc_rdma_passive_target.c](ompi/mca/osc/rdma/osc_rdma_passive_target.c)
- [ompi/mca/osc/rdma/osc_rdma_peer.c](ompi/mca/osc/rdma/osc_rdma_peer.c)
- [ompi/mca/osc/rdma/osc_rdma_peer.h](ompi/mca/osc/rdma/osc_rdma_peer.h)
- [ompi/mca/osc/rdma/osc_rdma_request.c](ompi/mca/osc/rdma/osc_rdma_request.c)
- [ompi/mca/osc/rdma/osc_rdma_request.h](ompi/mca/osc/rdma/osc_rdma_request.h)
- [ompi/mca/osc/rdma/osc_rdma_sync.h](ompi/mca/osc/rdma/osc_rdma_sync.h)
- [ompi/mca/osc/rdma/osc_rdma_types.h](ompi/mca/osc/rdma/osc_rdma_types.h)

</details>



## Purpose and Scope

This document covers Open MPI's implementation of MPI Remote Memory Access (RMA) operations through the OSC (One-Sided Communication) RDMA component. RMA allows processes to directly access memory on remote processes without explicit coordination from the target process, enabling efficient communication patterns for applications with irregular or asynchronous data access.

The OSC RDMA component leverages hardware RDMA capabilities when available, falling back to active message protocols when necessary. For information about other communication systems, see [Point-to-Point Messaging](#5.1) and [I/O Subsystem](#5.3).

## Architecture Overview

The OSC RDMA component implements MPI's RMA operations using a modular architecture that can work with various network transports through the BTL (Byte Transfer Layer) framework.

### Component Structure

```mermaid
graph TB
    subgraph "MPI RMA API"
        PUT["MPI_Put"]
        GET["MPI_Get"]
        ACC["MPI_Accumulate"]
        SYNC["MPI_Win_fence/lock"]
    end
    
    subgraph "OSC RDMA Component"
        COMP["ompi_osc_rdma_component_t"]
        MOD["ompi_osc_rdma_module_t"]
        PEER["ompi_osc_rdma_peer_t"]
        SYNC_OBJ["ompi_osc_rdma_sync_t"]
    end
    
    subgraph "Communication Layer"
        COMM["osc_rdma_comm.c"]
        ACC_OP["osc_rdma_accumulate.c"]
        AT["osc_rdma_active_target.c"]
        PT["osc_rdma_passive_target.c"]
    end
    
    subgraph "Transport Integration"
        BTL_ACC["Accelerated BTL"]
        BTL_ALT["Alternate BTLs"]
        AM_RDMA["AM RDMA Interface"]
    end
    
    PUT --> COMM
    GET --> COMM
    ACC --> ACC_OP
    SYNC --> AT
    SYNC --> PT
    
    COMP --> MOD
    MOD --> PEER
    MOD --> SYNC_OBJ
    
    COMM --> BTL_ACC
    ACC_OP --> BTL_ACC
    AT --> BTL_ALT
    PT --> AM_RDMA
```

The component operates in two modes: using a single accelerated BTL that provides native RDMA capabilities, or using multiple alternate BTLs through the active message RDMA interface for broader compatibility.

Sources: [ompi/mca/osc/rdma/osc_rdma_component.c:94-113](), [ompi/mca/osc/rdma/osc_rdma.h:133-320]()

### Module Initialization

```mermaid
graph LR
    QUERY["ompi_osc_rdma_component_query"]
    SELECT["ompi_osc_rdma_component_select"]
    
    subgraph "Window Creation"
        WIN_CREATE["MPI_Win_create"]
        WIN_ALLOCATE["MPI_Win_allocate"]
        WIN_DYNAMIC["MPI_Win_create_dynamic"]
    end
    
    subgraph "Memory Setup"
        STATE_ALLOC["allocate_state_shared/single"]
        REG["ompi_osc_rdma_register"]
        PEER_SETUP["ompi_osc_rdma_peer_setup"]
    end
    
    WIN_CREATE --> QUERY
    WIN_ALLOCATE --> QUERY
    WIN_DYNAMIC --> QUERY
    
    QUERY --> SELECT
    SELECT --> STATE_ALLOC
    STATE_ALLOC --> REG
    REG --> PEER_SETUP
```

Sources: [ompi/mca/osc/rdma/osc_rdma_component.c:393-420](), [ompi/mca/osc/rdma/osc_rdma_component.c:452-562]()

## Window Types and Memory Management

The OSC RDMA component supports three MPI window flavors with different memory management strategies:

### Window Flavors

| Window Type | Creation Function | Memory Management | Use Case |
|-------------|------------------|-------------------|----------|
| `MPI_WIN_FLAVOR_CREATE` | `MPI_Win_create` | User-provided memory | Pre-allocated buffers |
| `MPI_WIN_FLAVOR_ALLOCATE` | `MPI_Win_allocate` | MPI-allocated memory | Optimized placement |
| `MPI_WIN_FLAVOR_DYNAMIC` | `MPI_Win_create_dynamic` | Runtime attachment | Flexible memory regions |

### Memory Registration

```mermaid
graph TB
    subgraph "Memory Registration Flow"
        CHECK["check use_memory_registration"]
        BTL_REG["btl->btl_register_mem()"]
        HANDLE["mca_btl_base_registration_handle_t"]
        REGION["ompi_osc_rdma_region_t"]
    end
    
    subgraph "Window State Structure"
        STATE["ompi_osc_rdma_state_t"]
        DISP["disp_unit"]
        COUNT["region_count"]
        REGIONS["regions[]"]
    end
    
    CHECK -->|true| BTL_REG
    BTL_REG --> HANDLE
    HANDLE --> REGION
    REGION --> REGIONS
    
    STATE --> DISP
    STATE --> COUNT
    STATE --> REGIONS
```

The component uses shared memory segments for efficient local communication and state sharing among processes on the same node.

Sources: [ompi/mca/osc/rdma/osc_rdma_component.c:422-450](), [ompi/mca/osc/rdma/osc_rdma_types.h:122-148]()

### Dynamic Window Management

For dynamic windows, the component maintains sorted arrays of memory regions that can be attached and detached at runtime:

```mermaid
graph LR
    ATTACH["MPI_Win_attach"]
    FIND["ompi_osc_rdma_find_region_containing"]
    INSERT["find_insertion_point"]
    REGISTER["ompi_osc_rdma_register"]
    HANDLE["ompi_osc_rdma_handle_t"]
    
    ATTACH --> FIND
    FIND -->|not found| INSERT
    INSERT --> REGISTER
    REGISTER --> HANDLE
    
    DETACH["MPI_Win_detach"]
    REMOVE["ompi_osc_rdma_remove_attachment"]
    DEREGISTER["ompi_osc_rdma_deregister"]
    
    DETACH --> REMOVE
    REMOVE --> DEREGISTER
```

Sources: [ompi/mca/osc/rdma/osc_rdma_dynamic.c:162-297](), [ompi/mca/osc/rdma/osc_rdma_dynamic.c:55-87]()

## Communication Operations

### Basic RMA Operations

The component implements the core MPI RMA operations through a unified communication interface:

```mermaid
graph TB
    subgraph "RMA Operations"
        PUT["ompi_osc_rdma_put"]
        GET["ompi_osc_rdma_get"]
        ACC["ompi_osc_rdma_accumulate"]
        GACC["ompi_osc_rdma_get_accumulate"]
        CAS["ompi_osc_rdma_compare_and_swap"]
        FOP["ompi_osc_rdma_fetch_and_op"]
    end
    
    subgraph "Implementation Layer"
        MASTER["ompi_osc_rdma_master"]
        CONTIG["ompi_osc_rdma_put/get_contig"]
        NONCONTIG["ompi_osc_rdma_master_noncontig"]
    end
    
    subgraph "BTL Interface"
        BTL_PUT["ompi_osc_rdma_btl_put"]
        BTL_GET["ompi_osc_rdma_btl_get"]
        BTL_ATOMIC["ompi_osc_rdma_btl_fop/op"]
    end
    
    PUT --> MASTER
    GET --> MASTER
    ACC --> MASTER
    
    MASTER --> CONTIG
    MASTER --> NONCONTIG
    
    CONTIG --> BTL_PUT
    CONTIG --> BTL_GET
    ACC --> BTL_ATOMIC
```

### Data Path Optimization

The component optimizes data transfer based on buffer contiguity and size:

```mermaid
graph LR
    subgraph "Fast Path Decision"
        CONTIGUOUS{"ompi_datatype_is_contiguous_memory_layout"}
        SIZE_CHECK{"size <= max_rdma_len"}
        FAST_PATH["Direct BTL operation"]
    end
    
    subgraph "Slow Path"
        CONVERTOR["opal_convertor_t"]
        DECODE["opal_convertor_raw"]
        FRAGMENT["Fragment operations"]
    end
    
    CONTIGUOUS -->|yes| SIZE_CHECK
    SIZE_CHECK -->|yes| FAST_PATH
    CONTIGUOUS -->|no| CONVERTOR
    SIZE_CHECK -->|no| CONVERTOR
    
    CONVERTOR --> DECODE
    DECODE --> FRAGMENT
```

Sources: [ompi/mca/osc/rdma/osc_rdma_comm.c:326-374](), [ompi/mca/osc/rdma/osc_rdma_comm.c:191-324]()

### Accumulate Operations

Accumulate operations support both hardware atomic operations and software-based get-operate-put protocols:

```mermaid
graph TB
    subgraph "Accumulate Operation Flow"
        ACC_START["ompi_osc_rdma_accumulate"]
        SIZE_CHECK{"datatype size <= 8 && count <= max_amo"}
        ATOMIC_SUPPORT{"BTL supports atomics"}
        
        HW_ATOMIC["ompi_osc_rdma_gacc_amo"]
        SW_ATOMIC["get-op-put protocol"]
        LOCAL_ACC["ompi_osc_rdma_gacc_local"]
    end
    
    subgraph "Atomic Operations"
        BTL_FOP["ompi_osc_rdma_btl_fop"]
        BTL_OP["ompi_osc_rdma_btl_op"]
        CAS_FALLBACK["ompi_osc_rdma_fetch_and_op_cas"]
    end
    
    ACC_START --> SIZE_CHECK
    SIZE_CHECK -->|yes| ATOMIC_SUPPORT
    SIZE_CHECK -->|no| SW_ATOMIC
    
    ATOMIC_SUPPORT -->|yes| HW_ATOMIC
    ATOMIC_SUPPORT -->|no| LOCAL_ACC
    
    HW_ATOMIC --> BTL_FOP
    HW_ATOMIC --> BTL_OP
    HW_ATOMIC --> CAS_FALLBACK
```

Sources: [ompi/mca/osc/rdma/osc_rdma_accumulate.c:360-427](), [ompi/mca/osc/rdma/osc_rdma_accumulate.c:234-262]()

## Synchronization Mechanisms

MPI RMA provides two synchronization models: active target and passive target synchronization.

### Active Target Synchronization

Active target synchronization uses collective operations where all processes participate:

```mermaid
graph LR
    subgraph "Fence Synchronization"
        FENCE_START["MPI_Win_fence"]
        BARRIER["Barrier"]
        EPOCH["Access Epoch Active"]
        FENCE_END["MPI_Win_fence"]
        COMPLETE["ompi_osc_rdma_sync_rdma_complete"]
    end
    
    subgraph "PSCW Synchronization"
        POST["MPI_Win_post"]
        START["MPI_Win_start"]
        RMA_OPS["RMA Operations"]
        COMPLETE_PSCW["MPI_Win_complete"]
        WAIT["MPI_Win_wait"]
    end
    
    FENCE_START --> BARRIER
    BARRIER --> EPOCH
    EPOCH --> FENCE_END
    FENCE_END --> COMPLETE
    
    POST --> START
    START --> RMA_OPS
    RMA_OPS --> COMPLETE_PSCW
    COMPLETE_PSCW --> WAIT
```

### Passive Target Synchronization

Passive target synchronization uses locks for fine-grained access control:

```mermaid
graph TB
    subgraph "Lock Types"
        EXCLUSIVE["MPI_LOCK_EXCLUSIVE"]
        SHARED["MPI_LOCK_SHARED"]
        LOCK_ALL["MPI_Win_lock_all"]
    end
    
    subgraph "Locking Implementation"
        TRY_LOCK["ompi_osc_rdma_lock_try_acquire_exclusive"]
        SHARED_LOCK["ompi_osc_rdma_lock_acquire_shared"]
        ATOMIC_LOCK["BTL atomic operations"]
        STATE_LOCK["ompi_osc_rdma_state_t locks"]
    end
    
    subgraph "Lock State"
        GLOBAL_LOCK["global_lock"]
        LOCAL_LOCK["local_lock"]
        ACC_LOCK["accumulate_lock"]
    end
    
    EXCLUSIVE --> TRY_LOCK
    SHARED --> SHARED_LOCK
    TRY_LOCK --> ATOMIC_LOCK
    SHARED_LOCK --> ATOMIC_LOCK
    
    ATOMIC_LOCK --> GLOBAL_LOCK
    ATOMIC_LOCK --> LOCAL_LOCK
    ATOMIC_LOCK --> ACC_LOCK
```

The component supports two locking modes: two-level locking for scalability and on-demand locking for reduced memory overhead.

Sources: [ompi/mca/osc/rdma/osc_rdma_passive_target.c:115-163](), [ompi/mca/osc/rdma/osc_rdma_lock.h:24-257]()

## Transport Integration

### BTL Selection and Configuration

```mermaid
graph TB
    subgraph "Transport Discovery"
        QUERY_ACC["ompi_osc_rdma_query_accelerated_btls"]
        QUERY_ALT["ompi_osc_rdma_query_alternate_btls"]
        BTL_MODULES["mca_btl_base_modules_initialized"]
    end
    
    subgraph "Accelerated Path"
        SINGLE_BTL["Single BTL with RDMA"]
        MEMORY_REG["Memory Registration"]
        BTL_FLUSH["BTL Flush Support"]
    end
    
    subgraph "Alternate Path"
        MULTI_BTL["Multiple BTLs"]
        AM_RDMA["Active Message RDMA"]
        NO_FLUSH["No Flush Support"]
    end
    
    BTL_MODULES --> QUERY_ACC
    BTL_MODULES --> QUERY_ALT
    
    QUERY_ACC --> SINGLE_BTL
    SINGLE_BTL --> MEMORY_REG
    SINGLE_BTL --> BTL_FLUSH
    
    QUERY_ALT --> MULTI_BTL
    MULTI_BTL --> AM_RDMA
    MULTI_BTL --> NO_FLUSH
```

### Peer Endpoint Management

The component maintains peer objects that cache BTL endpoints and state information:

```mermaid
graph LR
    subgraph "Peer Types"
        BASIC["ompi_osc_rdma_peer_basic_t"]
        EXTENDED["ompi_osc_rdma_peer_extended_t"]
        DYNAMIC["ompi_osc_rdma_peer_dynamic_t"]
    end
    
    subgraph "Peer Data"
        ENDPOINT["data_endpoint"]
        STATE_EP["state_endpoint"]
        BTL_INDEX["data_btl_index"]
        FLAGS["flags"]
    end
    
    subgraph "Window Context"
        SAME_SIZE{"same_size"}
        SAME_DISP{"same_disp_unit"}
        FLAVOR{"flavor"}
    end
    
    SAME_SIZE -->|yes| SAME_DISP
    SAME_DISP -->|yes| BASIC
    SAME_DISP -->|no| EXTENDED
    FLAVOR -->|dynamic| DYNAMIC
    
    BASIC --> ENDPOINT
    EXTENDED --> STATE_EP
    DYNAMIC --> BTL_INDEX
```

Sources: [ompi/mca/osc/rdma/osc_rdma_component.c:81-82](), [ompi/mca/osc/rdma/osc_rdma_peer.h:24-146]()

### Network Protocol Mapping

The component maps MPI operations to appropriate network protocols based on BTL capabilities:

| MPI Operation | Hardware RDMA | Active Message | Fallback |
|---------------|---------------|----------------|----------|
| `MPI_Put` | BTL Put | AM Put | Eager Send |
| `MPI_Get` | BTL Get | AM Get | Request/Reply |
| `MPI_Accumulate` | BTL Atomic | AM Accumulate | Get-Op-Put |
| `MPI_Compare_and_swap` | BTL Compare-swap | Software CAS | Lock-Op-Unlock |

Sources: [ompi/mca/osc/rdma/osc_rdma_btl_comm.h](), [ompi/mca/osc/rdma/osc_rdma_accumulate.c:205-216]()

---

# Page: I/O Subsystem

# I/O Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ompi/mca/common/ompio/Makefile.am](ompi/mca/common/ompio/Makefile.am)
- [ompi/mca/common/ompio/common_ompio.h](ompi/mca/common/ompio/common_ompio.h)
- [ompi/mca/common/ompio/common_ompio_buffer.h](ompi/mca/common/ompio/common_ompio_buffer.h)
- [ompi/mca/common/ompio/common_ompio_file_open.c](ompi/mca/common/ompio/common_ompio_file_open.c)
- [ompi/mca/common/ompio/common_ompio_file_read.c](ompi/mca/common/ompio/common_ompio_file_read.c)
- [ompi/mca/common/ompio/common_ompio_file_read_all.c](ompi/mca/common/ompio/common_ompio_file_read_all.c)
- [ompi/mca/common/ompio/common_ompio_file_view.c](ompi/mca/common/ompio/common_ompio_file_view.c)
- [ompi/mca/common/ompio/common_ompio_file_write.c](ompi/mca/common/ompio/common_ompio_file_write.c)
- [ompi/mca/common/ompio/common_ompio_print_queue.c](ompi/mca/common/ompio/common_ompio_print_queue.c)
- [ompi/mca/common/ompio/common_ompio_print_queue.h](ompi/mca/common/ompio/common_ompio_print_queue.h)
- [ompi/mca/common/ompio/common_ompio_request.c](ompi/mca/common/ompio/common_ompio_request.c)
- [ompi/mca/common/ompio/common_ompio_request.h](ompi/mca/common/ompio/common_ompio_request.h)
- [ompi/mca/fcoll/dynamic/fcoll_dynamic_file_read_all.c](ompi/mca/fcoll/dynamic/fcoll_dynamic_file_read_all.c)
- [ompi/mca/fcoll/dynamic/fcoll_dynamic_file_write_all.c](ompi/mca/fcoll/dynamic/fcoll_dynamic_file_write_all.c)
- [ompi/mca/fcoll/dynamic_gen2/fcoll_dynamic_gen2_file_read_all.c](ompi/mca/fcoll/dynamic_gen2/fcoll_dynamic_gen2_file_read_all.c)
- [ompi/mca/fcoll/dynamic_gen2/fcoll_dynamic_gen2_file_write_all.c](ompi/mca/fcoll/dynamic_gen2/fcoll_dynamic_gen2_file_write_all.c)
- [ompi/mca/io/ompio/Makefile.am](ompi/mca/io/ompio/Makefile.am)
- [ompi/mca/io/ompio/io_ompio.c](ompi/mca/io/ompio/io_ompio.c)
- [ompi/mca/io/ompio/io_ompio.h](ompi/mca/io/ompio/io_ompio.h)
- [ompi/mca/io/ompio/io_ompio_component.c](ompi/mca/io/ompio/io_ompio_component.c)
- [ompi/mca/io/ompio/io_ompio_file_open.c](ompi/mca/io/ompio/io_ompio_file_open.c)
- [ompi/mca/io/ompio/io_ompio_file_read.c](ompi/mca/io/ompio/io_ompio_file_read.c)
- [ompi/mca/io/ompio/io_ompio_file_set_view.c](ompi/mca/io/ompio/io_ompio_file_set_view.c)
- [ompi/mca/io/ompio/io_ompio_file_write.c](ompi/mca/io/ompio/io_ompio_file_write.c)

</details>



## Purpose and Scope

The I/O Subsystem provides MPI-IO functionality in Open MPI through the OMPIO (Open MPI Portable I/O) component. This subsystem implements the complete MPI-IO specification, including individual and collective file operations, file views, data representation conversion, and asynchronous I/O operations.

For point-to-point messaging infrastructure, see [Point-to-Point Messaging](#5.1). For one-sided communication operations, see [One-Sided Communication (RMA)](#5.2).

## Architecture Overview

The OMPIO I/O subsystem follows a modular design with clear separation between the MPI-IO interface and the underlying implementation layers.

### OMPIO Component Architecture

```mermaid
graph TB
    subgraph "MPI-IO API Layer"
        MPIIO["MPI_File_*"]
        FileHandle["ompi_file_t"]
    end
    
    subgraph "OMPIO Component Interface"
        IOComponent["mca_io_ompio_component"]
        IOModule["mca_io_ompio_module"]
        ComponentFuncs["mca_io_ompio_file_*"]
    end
    
    subgraph "Common OMPIO Implementation"
        CommonData["mca_common_ompio_data_t"]
        CommonFuncs["mca_common_ompio_file_*"]
        FileStruct["ompio_file_t"]
    end
    
    subgraph "Core Data Structures"
        FileView["ompio_fview_t"]
        IOArray["mca_common_ompio_io_array_t"]
        Request["mca_ompio_request_t"]
    end
    
    subgraph "Supporting Frameworks"
        FS["File System (FS)"]
        FBTL["File Byte Transfer Layer (FBTL)"]
        FCOLL["File Collective Operations (FCOLL)"]
        SharedFP["Shared File Pointer (SharedFP)"]
    end
    
    MPIIO --> FileHandle
    FileHandle --> ComponentFuncs
    ComponentFuncs --> CommonFuncs
    CommonData --> FileStruct
    CommonFuncs --> FileStruct
    
    FileStruct --> FileView
    FileStruct --> IOArray
    CommonFuncs --> Request
    
    FileStruct --> FS
    FileStruct --> FBTL
    FileStruct --> FCOLL
    FileStruct --> SharedFP
```

Sources: [ompi/mca/io/ompio/io_ompio.h](), [ompi/mca/common/ompio/common_ompio.h](), [ompi/mca/io/ompio/io_ompio_component.c]()

### File Operation Data Flow

```mermaid
graph TB
    subgraph "Application Layer"
        App["MPI Application"]
        MPICall["MPI_File_read/write"]
    end
    
    subgraph "OMPIO Interface Layer"
        InterfaceFunc["mca_io_ompio_file_read"]
        LockMgmt["OPAL_THREAD_LOCK"]
        CommonCall["mca_common_ompio_file_read"]
    end
    
    subgraph "Data Processing Layer"
        DataDecode["mca_common_ompio_decode_datatype"]
        BufferMgmt["mca_common_ompio_alloc_buf"]
        IOArrayBuild["mca_common_ompio_build_io_array"]
    end
    
    subgraph "Execution Layer"
        FBTLCall["fh->f_fbtl->fbtl_preadv"]
        FSCall["fh->f_fs->fs_file_*"]
        RequestMgmt["mca_ompio_request_t"]
    end
    
    App --> MPICall
    MPICall --> InterfaceFunc
    InterfaceFunc --> LockMgmt
    LockMgmt --> CommonCall
    CommonCall --> DataDecode
    CommonCall --> BufferMgmt
    CommonCall --> IOArrayBuild
    IOArrayBuild --> FBTLCall
    FBTLCall --> FSCall
    CommonCall --> RequestMgmt
```

Sources: [ompi/mca/io/ompio/io_ompio_file_read.c](), [ompi/mca/common/ompio/common_ompio_file_read.c](), [ompi/mca/common/ompio/common_ompio_request.c]()

## Core Data Structures

### File Handle Structure

The `ompio_file_t` structure serves as the central file handle containing all necessary metadata and state information.

| Field | Type | Purpose |
|-------|------|---------|
| `f_comm` | `ompi_communicator_t*` | MPI communicator for file operations |
| `f_fview` | `ompio_fview_t` | Current file view configuration |
| `f_fs` | `mca_fs_base_module_t*` | File system interface module |
| `f_fbtl` | `mca_fbtl_base_module_t*` | Byte transfer layer module |
| `f_fcoll` | `mca_fcoll_base_module_t*` | Collective operations module |
| `f_amode` | `int` | File access mode flags |
| `f_flags` | `uint32_t` | Internal status flags |
| `f_io_array` | `mca_common_ompio_io_array_t*` | I/O operation descriptors |
| `f_num_of_io_entries` | `int` | Number of I/O array entries |

Sources: [ompi/mca/common/ompio/common_ompio.h:167-200]()

### File View Structure

The `ompio_fview_t` structure manages the current file view, which defines how data is mapped between memory and file layouts.

```mermaid
graph TB
    subgraph "File View Components"
        FView["ompio_fview_t"]
        Offset["f_offset"]
        Disp["f_disp"]
        DecodedIOV["f_decoded_iov"]
        IOVCount["f_iov_count"]
        Position["f_position_in_file_view"]
        ViewExtent["f_view_extent"]
        EtypeSize["f_etype_size"]
    end
    
    subgraph "Data Mapping"
        MemoryLayout["Memory Layout"]
        FileLayout["File Layout"]
        DataConversion["Data Representation"]
    end
    
    FView --> Offset
    FView --> Disp
    FView --> DecodedIOV
    FView --> IOVCount
    FView --> Position
    FView --> ViewExtent
    FView --> EtypeSize
    
    DecodedIOV --> MemoryLayout
    ViewExtent --> FileLayout
    EtypeSize --> DataConversion
```

Sources: [ompi/mca/common/ompio/common_ompio.h:149-162](), [ompi/mca/common/ompio/common_ompio_file_view.c]()

## File Operations

### File Open and Close

File opening involves component selection, module initialization, and file system interaction.

```mermaid
graph TB
    subgraph "File Open Sequence"
        OpenCall["mca_io_ompio_file_open"]
        CommonOpen["mca_common_ompio_file_open"]
        FSSelect["mca_fs_base_file_select"]
        FBTLSelect["mca_fbtl_base_file_select"]
        SharedFPSelect["mca_sharedfp_base_file_select"]
        FSOpen["fs->fs_file_open"]
        SetView["mca_common_ompio_set_view"]
    end
    
    subgraph "Component Selection"
        ComponentQuery["file_query"]
        ModuleInit["module initialization"]
        ResourceAlloc["resource allocation"]
    end
    
    OpenCall --> CommonOpen
    CommonOpen --> FSSelect
    CommonOpen --> FBTLSelect
    CommonOpen --> SharedFPSelect
    FSSelect --> ComponentQuery
    FBTLSelect --> ComponentQuery
    ComponentQuery --> ModuleInit
    ModuleInit --> ResourceAlloc
    CommonOpen --> FSOpen
    CommonOpen --> SetView
```

Sources: [ompi/mca/io/ompio/io_ompio_file_open.c](), [ompi/mca/common/ompio/common_ompio_file_open.c:53-251]()

### Individual File Operations

Individual read and write operations support both synchronous and asynchronous modes with automatic data conversion and buffer management.

| Function | Purpose | Async Version |
|----------|---------|---------------|
| `mca_io_ompio_file_read` | Read from current position | `mca_io_ompio_file_iread` |
| `mca_io_ompio_file_write` | Write to current position | `mca_io_ompio_file_iwrite` |
| `mca_io_ompio_file_read_at` | Read from explicit offset | `mca_io_ompio_file_iread_at` |
| `mca_io_ompio_file_write_at` | Write to explicit offset | `mca_io_ompio_file_iwrite_at` |

Sources: [ompi/mca/io/ompio/io_ompio_file_read.c](), [ompi/mca/io/ompio/io_ompio_file_write.c]()

### File Position Management

```mermaid
graph LR
    subgraph "Position Operations"
        GetPos["mca_io_ompio_file_get_position"]
        Seek["mca_io_ompio_file_seek"]
        GetByteOffset["mca_io_ompio_file_get_byte_offset"]
    end
    
    subgraph "Position Context"
        Individual["Individual File Pointer"]
        Shared["Shared File Pointer"]
        Explicit["Explicit Offset"]
    end
    
    subgraph "Seek Modes"
        SeekSet["MPI_SEEK_SET"]
        SeekCur["MPI_SEEK_CUR"]
        SeekEnd["MPI_SEEK_END"]
    end
    
    GetPos --> Individual
    Seek --> SeekSet
    Seek --> SeekCur
    Seek --> SeekEnd
    GetByteOffset --> Explicit
```

Sources: [ompi/mca/io/ompio/io_ompio_file_open.c:443-562]()

## Data Management and Conversion

### Datatype Decoding and Buffer Management

The OMPIO subsystem handles complex datatype layouts and provides efficient buffer management for both host and device memory.

```mermaid
graph TB
    subgraph "Data Processing Pipeline"
        DecodeCall["mca_common_ompio_decode_datatype"]
        BufferAlloc["mca_common_ompio_alloc_buf"]
        IOArrayBuild["mca_common_ompio_build_io_array"]
        DataConvert["opal_convertor operations"]
    end
    
    subgraph "Buffer Types"
        HostBuf["Host Memory"]
        DeviceBuf["Device Memory"]
        TempBuf["Temporary Buffers"]
    end
    
    subgraph "Memory Management"
        AllocFunc["mca_common_ompio_alloc_buf"]
        ReleaseFunc["mca_common_ompio_release_buf"]
        GPUCheck["mca_common_ompio_check_gpu_buf"]
    end
    
    DecodeCall --> DataConvert
    BufferAlloc --> HostBuf
    BufferAlloc --> DeviceBuf
    BufferAlloc --> TempBuf
    AllocFunc --> GPUCheck
    IOArrayBuild --> ReleaseFunc
```

Sources: [ompi/mca/common/ompio/common_ompio_buffer.h](), [ompi/mca/common/ompio/common_ompio_file_read.c:130-132]()

### File View Management

File views define the mapping between memory datatypes and file layouts, supporting complex non-contiguous access patterns.

```mermaid
graph TB
    subgraph "File View Operations"
        SetView["mca_io_ompio_file_set_view"]
        GetView["mca_io_ompio_file_get_view"]
        CommonSetView["mca_common_ompio_set_view"]
    end
    
    subgraph "View Parameters"
        Displacement["disp"]
        Etype["etype"]
        Filetype["filetype"]
        Datarep["datarep"]
        Info["info"]
    end
    
    subgraph "Internal Processing"
        DatatypeDup["datatype_duplicate"]
        ViewDecode["view decoding"]
        ConverterSetup["converter setup"]
        FlagUpdate["flag updates"]
    end
    
    SetView --> CommonSetView
    CommonSetView --> Displacement
    CommonSetView --> Etype
    CommonSetView --> Filetype
    CommonSetView --> Datarep
    CommonSetView --> Info
    
    CommonSetView --> DatatypeDup
    CommonSetView --> ViewDecode
    CommonSetView --> ConverterSetup
    CommonSetView --> FlagUpdate
```

Sources: [ompi/mca/io/ompio/io_ompio_file_set_view.c](), [ompi/mca/common/ompio/common_ompio_file_view.c:68-210]()

## Collective I/O Operations

### Collective Read/Write Architecture

Collective I/O operations use sophisticated data redistribution and aggregation strategies to optimize performance for parallel file access patterns.

```mermaid
graph TB
    subgraph "Collective Operation Layers"
        CollAPI["mca_io_ompio_file_read_all"]
        CommonColl["mca_common_ompio_file_read_all"]
        FCOLLModule["fcoll->fcoll_file_read_all"]
    end
    
    subgraph "FCOLL Implementations"
        Dynamic["fcoll_dynamic"]
        DynamicGen2["fcoll_dynamic_gen2"]
        BasicColl["basic collective"]
    end
    
    subgraph "Aggregation Strategy"
        DataGather["data gathering"]
        AggregatorSel["aggregator selection"]
        IOExecution["coordinated I/O"]
        DataScatter["data scattering"]
    end
    
    CollAPI --> CommonColl
    CommonColl --> FCOLLModule
    FCOLLModule --> Dynamic
    FCOLLModule --> DynamicGen2
    FCOLLModule --> BasicColl
    
    Dynamic --> DataGather
    Dynamic --> AggregatorSel
    Dynamic --> IOExecution
    Dynamic --> DataScatter
```

Sources: [ompi/mca/common/ompio/common_ompio_file_read_all.c](), [ompi/mca/fcoll/dynamic/fcoll_dynamic_file_read_all.c](), [ompi/mca/fcoll/dynamic_gen2/fcoll_dynamic_gen2_file_read_all.c]()

### Dynamic Collective I/O Implementation

The dynamic collective implementation optimizes I/O by analyzing access patterns and performing multi-phase data redistribution.

| Component | Function | Purpose |
|-----------|----------|---------|
| File view generation | `generate_current_file_view` | Create I/O descriptors from file view |
| Data aggregation | `mca_fcoll_dynamic_file_write_all` | Coordinate data collection and writing |
| Offset sorting | `ompi_io_ompio_sort_offlen` | Sort access patterns for optimal I/O |
| Buffer cycling | `bytes_per_cycle` parameter | Manage memory usage in large operations |

Sources: [ompi/mca/fcoll/dynamic/fcoll_dynamic_file_write_all.c](), [ompi/mca/io/ompio/io_ompio.c:45-420]()

## Request Management and Asynchronous I/O

### Request Structure and Lifecycle

Asynchronous I/O operations use the `mca_ompio_request_t` structure to track operation state and manage completion.

```mermaid
graph TB
    subgraph "Request Types"
        ReadReq["MCA_OMPIO_REQUEST_READ"]
        WriteReq["MCA_OMPIO_REQUEST_WRITE"]
        ReadAllReq["MCA_OMPIO_REQUEST_READ_ALL"]
        WriteAllReq["MCA_OMPIO_REQUEST_WRITE_ALL"]
    end
    
    subgraph "Request Management"
        PendingList["mca_common_ompio_pending_requests"]
        Progress["mca_common_ompio_request_progress"]
        Completion["request completion"]
        Cleanup["resource cleanup"]
    end
    
    subgraph "Request Operations"
        Create["request creation"]
        Submit["operation submission"]
        Test["MPI_Test/Wait"]
        Free["request free"]
    end
    
    ReadReq --> Create
    WriteReq --> Create
    ReadAllReq --> Create
    WriteAllReq --> Create
    
    Create --> Submit
    Submit --> PendingList
    PendingList --> Progress
    Progress --> Test
    Test --> Completion
    Completion --> Free
    Free --> Cleanup
```

Sources: [ompi/mca/common/ompio/common_ompio_request.h](), [ompi/mca/common/ompio/common_ompio_request.c:38-200]()

## Configuration and Parameters

### MCA Parameters

The OMPIO component provides extensive configuration through MCA parameters for performance tuning.

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `cycle_buffer_size` | 536870912 | Data size per read/write cycle |
| `pipeline_buffer_size` | 1048576 | Temporary buffer size for pipelining |
| `bytes_per_agg` | 33554432 | Buffer size for collective I/O |
| `num_aggregators` | -1 | Number of aggregators for collective I/O |
| `grouping_option` | 5 | Aggregator selection algorithm |
| `verbose_info_parsing` | 0 | Debug output for info object parsing |

Sources: [ompi/mca/io/ompio/io_ompio_component.c:42-274](), [ompi/mca/io/ompio/io_ompio.c:527-571]()

---

# Page: OpenSHMEM Implementation

# OpenSHMEM Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ompi/mca/vprotocol/example/vprotocol_example_recv.c](ompi/mca/vprotocol/example/vprotocol_example_recv.c)
- [oshmem/mca/atomic/atomic.h](oshmem/mca/atomic/atomic.h)
- [oshmem/mca/atomic/base/atomic_base_available.c](oshmem/mca/atomic/base/atomic_base_available.c)
- [oshmem/mca/atomic/base/atomic_base_frame.c](oshmem/mca/atomic/base/atomic_base_frame.c)
- [oshmem/mca/atomic/base/atomic_base_select.c](oshmem/mca/atomic/base/atomic_base_select.c)
- [oshmem/mca/atomic/base/base.h](oshmem/mca/atomic/base/base.h)
- [oshmem/mca/atomic/basic/atomic_basic.h](oshmem/mca/atomic/basic/atomic_basic.h)
- [oshmem/mca/atomic/basic/atomic_basic_component.c](oshmem/mca/atomic/basic/atomic_basic_component.c)
- [oshmem/mca/atomic/basic/atomic_basic_module.c](oshmem/mca/atomic/basic/atomic_basic_module.c)
- [oshmem/mca/atomic/ucx/atomic_ucx.h](oshmem/mca/atomic/ucx/atomic_ucx.h)
- [oshmem/mca/atomic/ucx/atomic_ucx_component.c](oshmem/mca/atomic/ucx/atomic_ucx_component.c)
- [oshmem/mca/atomic/ucx/atomic_ucx_cswap.c](oshmem/mca/atomic/ucx/atomic_ucx_cswap.c)
- [oshmem/mca/atomic/ucx/atomic_ucx_module.c](oshmem/mca/atomic/ucx/atomic_ucx_module.c)
- [oshmem/mca/memheap/base/base.h](oshmem/mca/memheap/base/base.h)
- [oshmem/mca/memheap/base/memheap_base_alloc.c](oshmem/mca/memheap/base/memheap_base_alloc.c)
- [oshmem/mca/memheap/base/memheap_base_frame.c](oshmem/mca/memheap/base/memheap_base_frame.c)
- [oshmem/mca/memheap/base/memheap_base_mkey.c](oshmem/mca/memheap/base/memheap_base_mkey.c)
- [oshmem/mca/memheap/base/memheap_base_register.c](oshmem/mca/memheap/base/memheap_base_register.c)
- [oshmem/mca/memheap/base/memheap_base_select.c](oshmem/mca/memheap/base/memheap_base_select.c)
- [oshmem/mca/memheap/base/memheap_base_static.c](oshmem/mca/memheap/base/memheap_base_static.c)
- [oshmem/mca/scoll/base/base.h](oshmem/mca/scoll/base/base.h)
- [oshmem/mca/scoll/base/scoll_base_frame.c](oshmem/mca/scoll/base/scoll_base_frame.c)
- [oshmem/mca/scoll/mpi/scoll_mpi_debug.h](oshmem/mca/scoll/mpi/scoll_mpi_debug.h)
- [oshmem/mca/scoll/ucc/scoll_ucc_debug.h](oshmem/mca/scoll/ucc/scoll_ucc_debug.h)
- [oshmem/mca/spml/base/base.h](oshmem/mca/spml/base/base.h)
- [oshmem/mca/spml/base/spml_base.c](oshmem/mca/spml/base/spml_base.c)
- [oshmem/mca/spml/base/spml_base_frame.c](oshmem/mca/spml/base/spml_base_frame.c)
- [oshmem/mca/spml/base/spml_base_request.h](oshmem/mca/spml/base/spml_base_request.h)
- [oshmem/mca/spml/base/spml_base_select.c](oshmem/mca/spml/base/spml_base_select.c)
- [oshmem/mca/spml/spml.h](oshmem/mca/spml/spml.h)
- [oshmem/mca/spml/ucx/spml_ucx.c](oshmem/mca/spml/ucx/spml_ucx.c)
- [oshmem/mca/spml/ucx/spml_ucx.h](oshmem/mca/spml/ucx/spml_ucx.h)
- [oshmem/mca/spml/ucx/spml_ucx_component.c](oshmem/mca/spml/ucx/spml_ucx_component.c)
- [oshmem/mca/sshmem/base/sshmem_base_open.c](oshmem/mca/sshmem/base/sshmem_base_open.c)
- [oshmem/op/op.c](oshmem/op/op.c)
- [oshmem/op/op.h](oshmem/op/op.h)
- [oshmem/proc/proc_group_cache.c](oshmem/proc/proc_group_cache.c)
- [oshmem/runtime/oshmem_shmem_exchange.c](oshmem/runtime/oshmem_shmem_exchange.c)
- [oshmem/runtime/runtime.h](oshmem/runtime/runtime.h)
- [oshmem/shmem/c/shmem_addr_accessible.c](oshmem/shmem/c/shmem_addr_accessible.c)
- [oshmem/shmem/c/shmem_lock.c](oshmem/shmem/c/shmem_lock.c)
- [oshmem/shmem/c/shmem_ptr.c](oshmem/shmem/c/shmem_ptr.c)
- [oshmem/shmem/c/shmem_test_ivars.c](oshmem/shmem/c/shmem_test_ivars.c)
- [oshmem/shmem/c/shmem_wait_ivars.c](oshmem/shmem/c/shmem_wait_ivars.c)
- [oshmem/shmem/shmem_api_logger.h](oshmem/shmem/shmem_api_logger.h)
- [oshmem/util/oshmem_util.c](oshmem/util/oshmem_util.c)
- [oshmem/util/oshmem_util.h](oshmem/util/oshmem_util.h)

</details>



This document covers the OpenSHMEM implementation within Open MPI, focusing on the Shared Memory Programming Layer (SPML) architecture, memory management, and UCX-based transport integration. OpenSHMEM provides a partitioned global address space (PGAS) programming model with one-sided communication primitives.

For information about the broader MPI implementation, see [MPI Implementation](#4). For network transport details, see [Network Transport Layers](#7).

## Architecture Overview

The OpenSHMEM implementation is built around a modular architecture with the SPML (Shared Memory Programming Layer) as the core abstraction. The implementation primarily uses UCX (Unified Communication X) as the underlying transport mechanism.

```mermaid
graph TB
    subgraph "OpenSHMEM API Layer"
        SHMEM_API["OpenSHMEM API<br/>shmem.h"]
        CTX["Communication Contexts<br/>shmem_ctx_t"]
    end
    
    subgraph "SPML Layer"
        SPML_UCX["SPML UCX Module<br/>mca_spml_ucx_t"]
        SPML_BASE["SPML Base<br/>mca_spml_base_module_t"]
    end
    
    subgraph "Memory Management"
        MEMHEAP["Memory Heap<br/>mca_memheap_map_t"]
        MKEY["Memory Keys<br/>spml_ucx_mkey_t"]
        SYMMETRIC["Symmetric Memory<br/>sshmem_mkey_t"]
    end
    
    subgraph "Atomic Operations"
        ATOMIC_UCX["Atomic UCX<br/>mca_atomic_ucx_module_t"]
    end
    
    subgraph "UCX Transport"
        UCP_CONTEXT["UCP Context<br/>ucp_context_h"]
        UCP_WORKER["UCP Worker<br/>ucp_worker_h"]
        UCP_EP["UCP Endpoints<br/>ucp_ep_h"]
    end
    
    SHMEM_API --> SPML_UCX
    CTX --> SPML_UCX
    SPML_UCX --> SPML_BASE
    SPML_UCX --> MEMHEAP
    SPML_UCX --> MKEY
    SPML_UCX --> UCP_WORKER
    MEMHEAP --> SYMMETRIC
    ATOMIC_UCX --> SPML_UCX
    UCP_WORKER --> UCP_CONTEXT
    UCP_WORKER --> UCP_EP
```

Sources: [oshmem/mca/spml/ucx/spml_ucx.h:141-170](), [oshmem/mca/spml/spml.h:69-76](), [oshmem/mca/memheap/base/base.h:56-61]()

## SPML Layer Implementation

The SPML (Shared Memory Programming Layer) provides the core abstraction for OpenSHMEM operations. The UCX-based implementation is the primary SPML component.

### Core SPML Structure

The `mca_spml_ucx_t` structure contains the main UCX SPML implementation:

```mermaid
graph TB
    subgraph "mca_spml_ucx_t Structure"
        BASE["mca_spml_base_module_t super"]
        CONTEXT["ucp_context_h ucp_context"]
        WORKERS["unsigned int ucp_workers"]
        ARRAYS["mca_spml_ucx_ctx_array_t active_array<br/>mca_spml_ucx_ctx_array_t idle_array"]
        PROGRESS["Async Progress Support<br/>async_progress, async_tick"]
        MUTEX["Thread Safety<br/>pthread_mutex_t ctx_create_mutex"]
    end
    
    BASE --> CONTEXT
    CONTEXT --> WORKERS
    WORKERS --> ARRAYS
    ARRAYS --> PROGRESS
    PROGRESS --> MUTEX
```

The SPML interface defines operations for communication, memory registration, and context management:

```mermaid
graph LR
    subgraph "SPML Operations"
        PUT["put/put_nb<br/>mca_spml_ucx_put"]
        GET["get/get_nb<br/>mca_spml_ucx_get"]
        FENCE["fence<br/>mca_spml_ucx_fence"]
        QUIET["quiet<br/>mca_spml_ucx_quiet"]
        REG["register/deregister<br/>mca_spml_ucx_register"]
        CTX_OPS["ctx_create/destroy<br/>mca_spml_ucx_ctx_create"]
    end
    
    PUT --> UCX_PUT["ucp_put_nb/ucp_put_nbx"]
    GET --> UCX_GET["ucp_get_nb/ucp_get_nbx"]
    REG --> UCX_MEM["ucp_mem_map/ucp_rkey_pack"]
```

Sources: [oshmem/mca/spml/ucx/spml_ucx.h:141-170](), [oshmem/mca/spml/ucx/spml_ucx.c:48-113](), [oshmem/mca/spml/spml.h:229-254]()

### Communication Context Management

OpenSHMEM contexts are implemented through `mca_spml_ucx_ctx_t` structures that encapsulate UCX workers and peer connections:

```mermaid
graph TB
    subgraph "Context Structure"
        CTX["mca_spml_ucx_ctx_t"]
        WORKER["ucp_worker_h *ucp_worker"]
        PEERS["ucp_peer_t *ucp_peers"]
        OPTS["long options"]
        SYNC["Synchronization Support<br/>synchronized_quiet<br/>strong_sync"]
    end
    
    subgraph "Peer Management"
        PEER["ucp_peer_t"]
        CONN["ucp_ep_h ucp_conn"]
        MKEYS_CACHE["spml_ucx_cached_mkey_t **mkeys"]
        MKEYS_CNT["size_t mkeys_cnt"]
    end
    
    CTX --> WORKER
    CTX --> PEERS
    CTX --> OPTS
    CTX --> SYNC
    PEERS --> PEER
    PEER --> CONN
    PEER --> MKEYS_CACHE
    PEER --> MKEYS_CNT
```

Sources: [oshmem/mca/spml/ucx/spml_ucx.h:102-115](), [oshmem/mca/spml/ucx/spml_ucx.h:83-88](), [oshmem/mca/spml/ucx/spml_ucx.c:1029-1124]()

## Memory Management

OpenSHMEM requires symmetric memory allocation across all processing elements (PEs). The memory heap subsystem manages this through segmented memory regions.

### Memory Heap Architecture

```mermaid
graph TB
    subgraph "Memory Heap Map"
        MAP["mca_memheap_map_t"]
        SEGMENTS["map_segment_t *mem_segs"]
        COUNT["int n_segments"]
        TRANSPORTS["int num_transports"]
    end
    
    subgraph "Memory Segment"
        SEG["map_segment_t"]
        VA_BASE["void *va_base"]
        VA_END["void *va_end"]
        MKEYS["sshmem_mkey_t *mkeys"]
        MKEYS_CACHE["sshmem_mkey_t **mkeys_cache"]
        TYPE["MAP_SEGMENT_STATIC<br/>MAP_SEGMENT_ALLOC_UCX"]
    end
    
    subgraph "UCX Memory Key"
        UCX_MKEY["spml_ucx_mkey_t"]
        RKEY["ucp_rkey_h rkey"]
        MEM_H["ucp_mem_h mem_h"]
    end
    
    MAP --> SEGMENTS
    MAP --> COUNT
    MAP --> TRANSPORTS
    SEGMENTS --> SEG
    SEG --> VA_BASE
    SEG --> VA_END
    SEG --> MKEYS
    SEG --> MKEYS_CACHE
    SEG --> TYPE
    MKEYS --> UCX_MKEY
    UCX_MKEY --> RKEY
    UCX_MKEY --> MEM_H
```

Sources: [oshmem/mca/memheap/base/base.h:56-61](), [oshmem/mca/spml/ucx/spml_ucx.h:71-75](), [oshmem/mca/memheap/base/memheap_base_mkey.c:63-66]()

### Memory Registration Process

Memory registration involves registering memory regions with UCX and exchanging memory keys between PEs:

```mermaid
sequenceDiagram
    participant APP as "Application"
    participant SPML as "SPML UCX"
    participant UCX as "UCX"
    participant MEMHEAP as "Memory Heap"
    
    APP->>SPML: mca_spml_ucx_register()
    SPML->>UCX: ucp_mem_map()
    UCX-->>SPML: mem_h
    SPML->>UCX: ucp_rkey_pack()
    UCX-->>SPML: packed rkey
    SPML->>MEMHEAP: mca_memheap_modex_recv_all()
    MEMHEAP->>MEMHEAP: Exchange keys via allgatherv
    MEMHEAP-->>SPML: Remote keys cached
    SPML-->>APP: sshmem_mkey_t[]
```

Sources: [oshmem/mca/spml/ucx/spml_ucx.c:859-946](), [oshmem/mca/memheap/base/memheap_base_mkey.c:518-696]()

## Communication Operations

### Put/Get Operations

OpenSHMEM put and get operations are implemented using UCX RMA (Remote Memory Access) operations:

```mermaid
graph TB
    subgraph "Put Operation Flow"
        PUT_API["shmem_put()"]
        PUT_SPML["mca_spml_ucx_put()"]
        MKEY_LOOKUP["mca_spml_ucx_ctx_mkey_by_va()"]
        UCX_PUT["ucp_put_nb/ucp_put_nbx"]
        PROGRESS["Remote operation tracking"]
    end
    
    subgraph "Get Operation Flow"
        GET_API["shmem_get()"]
        GET_SPML["mca_spml_ucx_get()"]
        GET_MKEY["mca_spml_ucx_ctx_mkey_by_va()"]
        UCX_GET["ucp_get_nb/ucp_get_nbx"]
        WAIT["opal_common_ucx_wait_request()"]
    end
    
    PUT_API --> PUT_SPML
    PUT_SPML --> MKEY_LOOKUP
    MKEY_LOOKUP --> UCX_PUT
    UCX_PUT --> PROGRESS
    
    GET_API --> GET_SPML
    GET_SPML --> GET_MKEY
    GET_MKEY --> UCX_GET
    UCX_GET --> WAIT
```

Sources: [oshmem/mca/spml/ucx/spml_ucx.c:48-113](), [oshmem/mca/spml/spml.h:229-254]()

### Atomic Operations

Atomic operations are implemented through the UCX atomic interface:

```mermaid
graph TB
    subgraph "Atomic Operations"
        ATOMIC_API["shmem_atomic_add()<br/>shmem_atomic_compare_swap()"]
        ATOMIC_UCX["mca_atomic_ucx_add()<br/>mca_atomic_ucx_cswap()"]
        UCX_ATOMIC["ucp_atomic_op_nbx()<br/>ucp_atomic_fetch_nb()"]
    end
    
    subgraph "Atomic Types"
        POST_OP["Post Operations<br/>UCP_ATOMIC_OP_ADD<br/>UCP_ATOMIC_OP_AND"]
        FETCH_OP["Fetch Operations<br/>UCP_ATOMIC_OP_SWAP<br/>UCP_ATOMIC_OP_CSWAP"]
    end
    
    ATOMIC_API --> ATOMIC_UCX
    ATOMIC_UCX --> UCX_ATOMIC
    UCX_ATOMIC --> POST_OP
    UCX_ATOMIC --> FETCH_OP
```

Sources: [oshmem/mca/atomic/ucx/atomic_ucx_module.c:47-90](), [oshmem/mca/atomic/ucx/atomic_ucx_cswap.c:22-76]()

## Key Data Structures

### Memory Key Management

The UCX SPML maintains a hierarchy of memory key structures for efficient remote memory access:

```mermaid
graph TB
    subgraph "Memory Key Hierarchy"
        CACHED["spml_ucx_cached_mkey_t"]
        BASE_SEG["mkey_segment_t super"]
        UCX_KEY["spml_ucx_mkey_t key"]
        
        UCX_MKEY["spml_ucx_mkey_t"]
        RKEY["ucp_rkey_h rkey"]
        MEM_H["ucp_mem_h mem_h"]
        
        RKEY_STORE["mca_spml_ucx_rkey_store_t"]
        RKEY_ARRAY["mca_spml_ucx_rkey_t *array"]
        REFCNT["Reference counting"]
    end
    
    CACHED --> BASE_SEG
    CACHED --> UCX_KEY
    UCX_KEY --> UCX_MKEY
    UCX_MKEY --> RKEY
    UCX_MKEY --> MEM_H
    RKEY --> RKEY_STORE
    RKEY_STORE --> RKEY_ARRAY
    RKEY_STORE --> REFCNT
```

Sources: [oshmem/mca/spml/ucx/spml_ucx.h:77-81](), [oshmem/mca/spml/ucx/spml_ucx.h:71-75](), [oshmem/mca/spml/ucx/spml_ucx.h:96-100]()

### Context Arrays and Progress Management

The UCX SPML manages multiple contexts and provides asynchronous progress:

```mermaid
graph TB
    subgraph "Context Management"
        ACTIVE_ARRAY["mca_spml_ucx_ctx_array_t active_array"]
        IDLE_ARRAY["mca_spml_ucx_ctx_array_t idle_array"]
        CTXS["mca_spml_ucx_ctx_t **ctxs"]
        COUNT["int ctxs_count"]
    end
    
    subgraph "Progress Management"
        ASYNC_PROGRESS["bool async_progress"]
        ASYNC_TICK["int async_tick"]
        EVENT_BASE["opal_event_base_t *async_event_base"]
        TICK_EVENT["opal_event_t *tick_event"]
        AUX_CTX["mca_spml_ucx_ctx_t *aux_ctx"]
    end
    
    ACTIVE_ARRAY --> CTXS
    ACTIVE_ARRAY --> COUNT
    IDLE_ARRAY --> CTXS
    ASYNC_PROGRESS --> ASYNC_TICK
    ASYNC_TICK --> EVENT_BASE
    EVENT_BASE --> TICK_EVENT
    TICK_EVENT --> AUX_CTX
```

Sources: [oshmem/mca/spml/ucx/spml_ucx.h:121-125](), [oshmem/mca/spml/ucx/spml_ucx.h:154-159](), [oshmem/mca/spml/ucx/spml_ucx_component.c:352-366]()

---

# Page: SPML Layer

# SPML Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ompi/mca/vprotocol/example/vprotocol_example_recv.c](ompi/mca/vprotocol/example/vprotocol_example_recv.c)
- [oshmem/mca/atomic/atomic.h](oshmem/mca/atomic/atomic.h)
- [oshmem/mca/atomic/base/atomic_base_available.c](oshmem/mca/atomic/base/atomic_base_available.c)
- [oshmem/mca/atomic/base/atomic_base_frame.c](oshmem/mca/atomic/base/atomic_base_frame.c)
- [oshmem/mca/atomic/base/atomic_base_select.c](oshmem/mca/atomic/base/atomic_base_select.c)
- [oshmem/mca/atomic/base/base.h](oshmem/mca/atomic/base/base.h)
- [oshmem/mca/atomic/basic/atomic_basic.h](oshmem/mca/atomic/basic/atomic_basic.h)
- [oshmem/mca/atomic/basic/atomic_basic_component.c](oshmem/mca/atomic/basic/atomic_basic_component.c)
- [oshmem/mca/atomic/basic/atomic_basic_module.c](oshmem/mca/atomic/basic/atomic_basic_module.c)
- [oshmem/mca/atomic/ucx/atomic_ucx.h](oshmem/mca/atomic/ucx/atomic_ucx.h)
- [oshmem/mca/atomic/ucx/atomic_ucx_component.c](oshmem/mca/atomic/ucx/atomic_ucx_component.c)
- [oshmem/mca/atomic/ucx/atomic_ucx_cswap.c](oshmem/mca/atomic/ucx/atomic_ucx_cswap.c)
- [oshmem/mca/atomic/ucx/atomic_ucx_module.c](oshmem/mca/atomic/ucx/atomic_ucx_module.c)
- [oshmem/mca/memheap/base/base.h](oshmem/mca/memheap/base/base.h)
- [oshmem/mca/memheap/base/memheap_base_alloc.c](oshmem/mca/memheap/base/memheap_base_alloc.c)
- [oshmem/mca/memheap/base/memheap_base_frame.c](oshmem/mca/memheap/base/memheap_base_frame.c)
- [oshmem/mca/memheap/base/memheap_base_mkey.c](oshmem/mca/memheap/base/memheap_base_mkey.c)
- [oshmem/mca/memheap/base/memheap_base_register.c](oshmem/mca/memheap/base/memheap_base_register.c)
- [oshmem/mca/memheap/base/memheap_base_select.c](oshmem/mca/memheap/base/memheap_base_select.c)
- [oshmem/mca/memheap/base/memheap_base_static.c](oshmem/mca/memheap/base/memheap_base_static.c)
- [oshmem/mca/scoll/base/base.h](oshmem/mca/scoll/base/base.h)
- [oshmem/mca/scoll/base/scoll_base_frame.c](oshmem/mca/scoll/base/scoll_base_frame.c)
- [oshmem/mca/scoll/mpi/scoll_mpi_debug.h](oshmem/mca/scoll/mpi/scoll_mpi_debug.h)
- [oshmem/mca/scoll/ucc/scoll_ucc_debug.h](oshmem/mca/scoll/ucc/scoll_ucc_debug.h)
- [oshmem/mca/spml/base/base.h](oshmem/mca/spml/base/base.h)
- [oshmem/mca/spml/base/spml_base.c](oshmem/mca/spml/base/spml_base.c)
- [oshmem/mca/spml/base/spml_base_frame.c](oshmem/mca/spml/base/spml_base_frame.c)
- [oshmem/mca/spml/base/spml_base_request.h](oshmem/mca/spml/base/spml_base_request.h)
- [oshmem/mca/spml/base/spml_base_select.c](oshmem/mca/spml/base/spml_base_select.c)
- [oshmem/mca/spml/spml.h](oshmem/mca/spml/spml.h)
- [oshmem/mca/spml/ucx/spml_ucx.c](oshmem/mca/spml/ucx/spml_ucx.c)
- [oshmem/mca/spml/ucx/spml_ucx.h](oshmem/mca/spml/ucx/spml_ucx.h)
- [oshmem/mca/spml/ucx/spml_ucx_component.c](oshmem/mca/spml/ucx/spml_ucx_component.c)
- [oshmem/mca/sshmem/base/sshmem_base_open.c](oshmem/mca/sshmem/base/sshmem_base_open.c)
- [oshmem/op/op.c](oshmem/op/op.c)
- [oshmem/op/op.h](oshmem/op/op.h)
- [oshmem/proc/proc_group_cache.c](oshmem/proc/proc_group_cache.c)
- [oshmem/runtime/oshmem_shmem_exchange.c](oshmem/runtime/oshmem_shmem_exchange.c)
- [oshmem/runtime/runtime.h](oshmem/runtime/runtime.h)
- [oshmem/shmem/c/shmem_addr_accessible.c](oshmem/shmem/c/shmem_addr_accessible.c)
- [oshmem/shmem/c/shmem_lock.c](oshmem/shmem/c/shmem_lock.c)
- [oshmem/shmem/c/shmem_ptr.c](oshmem/shmem/c/shmem_ptr.c)
- [oshmem/shmem/c/shmem_test_ivars.c](oshmem/shmem/c/shmem_test_ivars.c)
- [oshmem/shmem/c/shmem_wait_ivars.c](oshmem/shmem/c/shmem_wait_ivars.c)
- [oshmem/shmem/shmem_api_logger.h](oshmem/shmem/shmem_api_logger.h)
- [oshmem/util/oshmem_util.c](oshmem/util/oshmem_util.c)
- [oshmem/util/oshmem_util.h](oshmem/util/oshmem_util.h)

</details>



The SPML (Shared Memory Programming Layer) is the core communication subsystem in OpenSHMEM that provides remote memory access operations including put, get, atomic operations, and synchronization primitives. The SPML layer abstracts the underlying transport mechanisms and provides a unified interface for OpenSHMEM communication operations.

For information about point-to-point messaging in MPI, see [Point-to-Point Messaging](#5.1). For details about memory management in OpenSHMEM, see [Memory Management](#6.2).

## Architecture Overview

The SPML layer sits between the OpenSHMEM API and the underlying transport infrastructure, providing a modular framework that can support different transport implementations.

```mermaid
graph TB
    subgraph "OpenSHMEM API Layer"
        API["OpenSHMEM API Functions"]
        CTX["shmem_ctx_t Contexts"]
    end
    
    subgraph "SPML Layer"
        SPML_BASE["SPML Base Framework"]
        SPML_UCX["SPML UCX Component"]
        SPML_OPS["SPML Operations"]
    end
    
    subgraph "SPML Operations"
        PUT["spml_put / spml_put_nb"]
        GET["spml_get / spml_get_nb"]
        ATOMIC["Atomic Operations"]
        FENCE["spml_fence / spml_quiet"]
        TEAM["Team Operations"]
    end
    
    subgraph "UCX Integration"
        UCP_CTX["ucp_context_h"]
        UCP_WORKER["ucp_worker_h"]
        UCP_EP["ucp_ep_h Endpoints"]
        UCX_MKEY["UCX Memory Keys"]
    end
    
    subgraph "Memory Management"
        MKEY_CACHE["Memory Key Cache"]
        RKEY_STORE["Remote Key Store"]
        MEMHEAP["Memory Heap Integration"]
    end
    
    API --> SPML_BASE
    CTX --> SPML_UCX
    SPML_BASE --> SPML_UCX
    SPML_UCX --> SPML_OPS
    
    PUT --> UCP_WORKER
    GET --> UCP_WORKER
    ATOMIC --> UCP_EP
    FENCE --> UCP_WORKER
    TEAM --> UCP_CTX
    
    SPML_UCX --> MKEY_CACHE
    SPML_UCX --> RKEY_STORE
    UCX_MKEY --> MEMHEAP
```

Sources: [oshmem/mca/spml/spml.h:1-700](), [oshmem/mca/spml/ucx/spml_ucx.h:1-432]()

## Core SPML Structures

### Main SPML Module Structure

The `mca_spml_ucx_t` structure represents the main UCX SPML module and contains global state for the SPML implementation:

```mermaid
graph LR
    subgraph "mca_spml_ucx_t"
        BASE["mca_spml_base_module_t super"]
        UCP_CTX["ucp_context_h ucp_context"]
        WORKERS["ucp_workers count"]
        ARRAYS["active_array / idle_array"]
        MUTEX["internal_mutex"]
        ASYNC["async_progress settings"]
    end
    
    subgraph "Context Arrays"
        ACTIVE["active_array.ctxs"]
        IDLE["idle_array.ctxs"]
        CTX1["mca_spml_ucx_ctx_t"]
        CTX2["mca_spml_ucx_ctx_t"]
    end
    
    subgraph "Global Configuration"
        PRIORITY["priority"]
        SYMMETRIC["symmetric_rkey_max_count"]
        THRESHOLDS["nb_progress_thresh_*"]
    end
    
    ARRAYS --> ACTIVE
    ARRAYS --> IDLE
    ACTIVE --> CTX1
    IDLE --> CTX2
    BASE --> PRIORITY
    UCP_CTX --> SYMMETRIC
    WORKERS --> THRESHOLDS
```

Sources: [oshmem/mca/spml/ucx/spml_ucx.h:141-170](), [oshmem/mca/spml/ucx/spml_ucx.c:48-113]()

### SPML Context Structure

Each OpenSHMEM context is represented by `mca_spml_ucx_ctx_t`:

| Field | Type | Purpose |
|-------|------|---------|
| `ucp_worker` | `ucp_worker_h*` | UCX worker handles for communication |
| `ucp_peers` | `ucp_peer_t*` | Array of peer connection information |
| `options` | `long` | Context creation options |
| `put_op_bitmap` | `opal_bitmap_t` | Tracks outstanding put operations |
| `synchronized_quiet` | `bool` | Enables synchronized quiet operations |
| `strong_sync` | `int` | Strong ordering synchronization mode |
| `rkey_store` | `mca_spml_ucx_rkey_store_t` | Cache for symmetric remote keys |

Sources: [oshmem/mca/spml/ucx/spml_ucx.h:102-114]()

## UCX Integration

### Memory Key Management

The SPML layer manages memory keys (`spml_ucx_mkey_t`) that enable remote memory access:

```mermaid
graph TB
    subgraph "Memory Key Components"
        MKEY["spml_ucx_mkey_t"]
        RKEY["ucp_rkey_h rkey"]
        MEMH["ucp_mem_h mem_h"]
    end
    
    subgraph "Memory Key Cache"
        CACHED["spml_ucx_cached_mkey_t"]
        SEGMENT["mkey_segment_t super"]
        KEY["spml_ucx_mkey_t key"]
    end
    
    subgraph "Peer Management"
        PEER["ucp_peer_t"]
        CONN["ucp_ep_h ucp_conn"]
        MKEYS["spml_ucx_cached_mkey_t **mkeys"]
        COUNT["size_t mkeys_cnt"]
    end
    
    subgraph "Remote Key Store"
        STORE["mca_spml_ucx_rkey_store_t"]
        ARRAY["mca_spml_ucx_rkey_t *array"]
        REFCNT["int refcnt"]
    end
    
    MKEY --> RKEY
    MKEY --> MEMH
    CACHED --> SEGMENT
    CACHED --> KEY
    PEER --> CONN
    PEER --> MKEYS
    PEER --> COUNT
    STORE --> ARRAY
    ARRAY --> REFCNT
    
    MKEYS --> CACHED
    KEY --> MKEY
```

Sources: [oshmem/mca/spml/ucx/spml_ucx.h:71-100](), [oshmem/mca/spml/ucx/spml_ucx.c:142-293]()

### Context Creation and Management

SPML contexts are created through `mca_spml_ucx_ctx_create` and managed in active/idle arrays:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant SPML as "SPML UCX"
    participant UCX as "UCX"
    participant Peers as "Remote PEs"

    App->>SPML: shmem_ctx_create(options)
    SPML->>SPML: mca_spml_ucx_ctx_create_common()
    SPML->>UCX: ucp_worker_create()
    SPML->>UCX: ucp_ep_create() for each PE
    
    loop For each memory segment
        SPML->>SPML: mca_spml_ucx_ctx_mkey_add()
        SPML->>UCX: ucp_ep_rkey_unpack()
    end
    
    SPML->>SPML: Add to active_array
    SPML->>App: Return context handle
```

Sources: [oshmem/mca/spml/ucx/spml_ucx.c:1029-1124](), [oshmem/mca/spml/ucx/spml_ucx.c:995-1027]()

## Communication Operations

### Put Operations

The SPML provides both blocking and non-blocking put operations:

```mermaid
graph TB
    subgraph "Put Operation Flow"
        PUT_API["mca_spml_ucx_put()"]
        PUT_NB["mca_spml_ucx_put_nb()"]
        MKEY_LOOKUP["mca_spml_ucx_ctx_mkey_by_va()"]
        UCP_PUT["ucp_put_nb() / ucp_put_nbx()"]
        PROGRESS["Progress Engine"]
    end
    
    subgraph "Memory Key Resolution"
        VA["Virtual Address"]
        SEGMENT["Find Segment"]
        CACHED["Check mkey cache"]
        REMOTE["Remote mkey lookup"]
    end
    
    subgraph "Strong Ordering Support"
        BITMAP["put_op_bitmap"]
        INDEXES["put_proc_indexes"]
        SYNC["Synchronization"]
    end
    
    PUT_API --> MKEY_LOOKUP
    PUT_NB --> MKEY_LOOKUP
    MKEY_LOOKUP --> VA
    VA --> SEGMENT
    SEGMENT --> CACHED
    CACHED --> REMOTE
    
    MKEY_LOOKUP --> UCP_PUT
    UCP_PUT --> PROGRESS
    
    PUT_API --> BITMAP
    PUT_NB --> BITMAP
    BITMAP --> INDEXES
    INDEXES --> SYNC
```

Sources: [oshmem/mca/spml/ucx/spml_ucx.h:198-216](), [oshmem/mca/spml/ucx/spml_ucx.c:417-425]()

### Atomic Operations Integration

The SPML layer integrates with the atomic operations framework:

| Operation | Function | UCX Backend |
|-----------|----------|-------------|
| Add | `mca_atomic_ucx_add` | `ucp_atomic_op_nbx` / `ucp_atomic_post` |
| Compare-and-swap | `mca_atomic_ucx_cswap` | `ucp_atomic_fetch_nb` |
| Fetch-and-add | `mca_atomic_ucx_fadd` | `ucp_atomic_op_nbx` |
| Swap | `mca_atomic_ucx_swap` | `ucp_atomic_fetch_nb` |

Sources: [oshmem/mca/atomic/ucx/atomic_ucx_module.c:47-90](), [oshmem/mca/atomic/ucx/atomic_ucx_cswap.c:22-76]()

## Synchronization and Ordering

### Strong Ordering Support

The SPML supports strong ordering semantics through several mechanisms:

```mermaid
graph TB
    subgraph "Strong Ordering Options"
        NONE["SPML_UCX_STRONG_ORDERING_NONE"]
        GETNB["SPML_UCX_STRONG_ORDERING_GETNB"]
        GET["SPML_UCX_STRONG_ORDERING_GET"]
        FLUSH["SPML_UCX_STRONG_ORDERING_FLUSH"]
    end
    
    subgraph "Implementation"
        BITMAP["put_op_bitmap tracking"]
        PROGRESS["Progress calls"]
        FLUSH_EP["EP flush operations"]
    end
    
    subgraph "Context State"
        SYNC_QUIET["synchronized_quiet"]
        STRONG_SYNC["strong_sync setting"]
        PROC_COUNT["put_proc_count"]
    end
    
    GETNB --> PROGRESS
    GET --> PROGRESS
    FLUSH --> FLUSH_EP
    
    NONE --> BITMAP
    GETNB --> BITMAP
    GET --> BITMAP
    FLUSH --> BITMAP
    
    SYNC_QUIET --> STRONG_SYNC
    STRONG_SYNC --> PROC_COUNT
```

Sources: [oshmem/mca/spml/ucx/spml_ucx.h:61-66](), [oshmem/mca/spml/ucx/spml_ucx.h:411-425]()

### Fence and Quiet Operations

Synchronization operations ensure completion of outstanding communication:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant SPML as "SPML"
    participant UCX as "UCX Workers"
    participant Remote as "Remote PEs"

    App->>SPML: shmem_fence()
    SPML->>SPML: Check strong_sync mode
    
    alt Strong ordering enabled
        SPML->>UCX: Progress outstanding ops
        SPML->>UCX: ucp_worker_flush_nb()
        UCX->>Remote: Flush to tracked PEs
    else Standard ordering
        SPML->>UCX: ucp_worker_fence()
    end
    
    SPML->>App: Operation complete
```

Sources: [oshmem/mca/spml/ucx/spml_ucx.h:243-244]()

## Team Operations

The SPML layer supports OpenSHMEM team operations for collective communication:

### Team Structure

```mermaid
graph TB
    subgraph "Team Management"
        TEAM_T["mca_spml_ucx_team_t"]
        N_PES["int n_pes"]
        MY_PE["int my_pe"]
        STRIDE["int stride"]
        START["int start"]
        CONFIG["mca_spml_ucx_team_config_t *config"]
        PARENT["struct mca_spml_ucx_team *parent_team"]
    end
    
    subgraph "Team Operations"
        SYNC["spml_team_sync"]
        SPLIT["spml_team_split_strided"]
        SPLIT2D["spml_team_split_2d"]
        COLLECTIVE["Team collectives"]
    end
    
    subgraph "Collective Types"
        ALLTOALL["spml_team_alltoall"]
        BROADCAST["spml_team_broadcast"]
        REDUCE["spml_team_reduce"]
        COLLECT["spml_team_collect"]
    end
    
    TEAM_T --> N_PES
    TEAM_T --> MY_PE
    TEAM_T --> STRIDE
    TEAM_T --> START
    TEAM_T --> CONFIG
    TEAM_T --> PARENT
    
    SYNC --> COLLECTIVE
    SPLIT --> COLLECTIVE
    SPLIT2D --> COLLECTIVE
    
    COLLECTIVE --> ALLTOALL
    COLLECTIVE --> BROADCAST
    COLLECTIVE --> REDUCE
    COLLECTIVE --> COLLECT
```

Sources: [oshmem/mca/spml/ucx/spml_ucx.h:132-139](), [oshmem/mca/spml/spml.h:289-318]()

## Component Registration and Selection

The SPML UCX component is registered through the MCA framework:

```mermaid
graph TB
    subgraph "Component Registration"
        COMP["mca_spml_ucx_component"]
        VERSION["spmlm_version"]
        INIT["spmlm_init"]
        FINALIZE["spmlm_finalize"]
    end
    
    subgraph "Selection Process"
        PRIORITY["Component priority = 21"]
        QUERY["mca_spml_ucx_component_init()"]
        UCX_INIT["spml_ucx_init()"]
        CONTEXT["UCP context creation"]
    end
    
    subgraph "Configuration Parameters"
        NUM_DISCONNECT["num_disconnect"]
        HEAP_REG_NB["heap_reg_nb"]
        ASYNC_PROGRESS["async_progress"]
        SYMMETRIC_RKEY["symmetric_rkey_max_count"]
    end
    
    COMP --> VERSION
    COMP --> INIT
    COMP --> FINALIZE
    
    INIT --> PRIORITY
    PRIORITY --> QUERY
    QUERY --> UCX_INIT
    UCX_INIT --> CONTEXT
    
    QUERY --> NUM_DISCONNECT
    QUERY --> HEAP_REG_NB
    QUERY --> ASYNC_PROGRESS
    QUERY --> SYMMETRIC_RKEY
```

Sources: [oshmem/mca/spml/ucx/spml_ucx_component.c:37-61](), [oshmem/mca/spml/ucx/spml_ucx_component.c:139-196]()

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ompi/mca/vprotocol/example/vprotocol_example_recv.c](ompi/mca/vprotocol/example/vprotocol_example_recv.c)
- [oshmem/mca/atomic/atomic.h](oshmem/mca/atomic/atomic.h)
- [oshmem/mca/atomic/base/atomic_base_available.c](oshmem/mca/atomic/base/atomic_base_available.c)
- [oshmem/mca/atomic/base/atomic_base_frame.c](oshmem/mca/atomic/base/atomic_base_frame.c)
- [oshmem/mca/atomic/base/atomic_base_select.c](oshmem/mca/atomic/base/atomic_base_select.c)
- [oshmem/mca/atomic/base/base.h](oshmem/mca/atomic/base/base.h)
- [oshmem/mca/atomic/basic/atomic_basic.h](oshmem/mca/atomic/basic/atomic_basic.h)
- [oshmem/mca/atomic/basic/atomic_basic_component.c](oshmem/mca/atomic/basic/atomic_basic_component.c)
- [oshmem/mca/atomic/basic/atomic_basic_module.c](oshmem/mca/atomic/basic/atomic_basic_module.c)
- [oshmem/mca/atomic/ucx/atomic_ucx.h](oshmem/mca/atomic/ucx/atomic_ucx.h)
- [oshmem/mca/atomic/ucx/atomic_ucx_component.c](oshmem/mca/atomic/ucx/atomic_ucx_component.c)
- [oshmem/mca/atomic/ucx/atomic_ucx_cswap.c](oshmem/mca/atomic/ucx/atomic_ucx_cswap.c)
- [oshmem/mca/atomic/ucx/atomic_ucx_module.c](oshmem/mca/atomic/ucx/atomic_ucx_module.c)
- [oshmem/mca/memheap/base/base.h](oshmem/mca/memheap/base/base.h)
- [oshmem/mca/memheap/base/memheap_base_alloc.c](oshmem/mca/memheap/base/memheap_base_alloc.c)
- [oshmem/mca/memheap/base/memheap_base_frame.c](oshmem/mca/memheap/base/memheap_base_frame.c)
- [oshmem/mca/memheap/base/memheap_base_mkey.c](oshmem/mca/memheap/base/memheap_base_mkey.c)
- [oshmem/mca/memheap/base/memheap_base_register.c](oshmem/mca/memheap/base/memheap_base_register.c)
- [oshmem/mca/memheap/base/memheap_base_select.c](oshmem/mca/memheap/base/memheap_base_select.c)
- [oshmem/mca/memheap/base/memheap_base_static.c](oshmem/mca/memheap/base/memheap_base_static.c)
- [oshmem/mca/scoll/base/base.h](oshmem/mca/scoll/base/base.h)
- [oshmem/mca/scoll/base/scoll_base_frame.c](oshmem/mca/scoll/base/scoll_base_frame.c)
- [oshmem/mca/scoll/mpi/scoll_mpi_debug.h](oshmem/mca/scoll/mpi/scoll_mpi_debug.h)
- [oshmem/mca/scoll/ucc/scoll_ucc_debug.h](oshmem/mca/scoll/ucc/scoll_ucc_debug.h)
- [oshmem/mca/spml/base/base.h](oshmem/mca/spml/base/base.h)
- [oshmem/mca/spml/base/spml_base.c](oshmem/mca/spml/base/spml_base.c)
- [oshmem/mca/spml/base/spml_base_frame.c](oshmem/mca/spml/base/spml_base_frame.c)
- [oshmem/mca/spml/base/spml_base_request.h](oshmem/mca/spml/base/spml_base_request.h)
- [oshmem/mca/spml/base/spml_base_select.c](oshmem/mca/spml/base/spml_base_select.c)
- [oshmem/mca/spml/spml.h](oshmem/mca/spml/spml.h)
- [oshmem/mca/spml/ucx/spml_ucx.c](oshmem/mca/spml/ucx/spml_ucx.c)
- [oshmem/mca/spml/ucx/spml_ucx.h](oshmem/mca/spml/ucx/spml_ucx.h)
- [oshmem/mca/spml/ucx/spml_ucx_component.c](oshmem/mca/spml/ucx/spml_ucx_component.c)
- [oshmem/mca/sshmem/base/sshmem_base_open.c](oshmem/mca/sshmem/base/sshmem_base_open.c)
- [oshmem/op/op.c](oshmem/op/op.c)
- [oshmem/op/op.h](oshmem/op/op.h)
- [oshmem/proc/proc_group_cache.c](oshmem/proc/proc_group_cache.c)
- [oshmem/runtime/oshmem_shmem_exchange.c](oshmem/runtime/oshmem_shmem_exchange.c)
- [oshmem/runtime/runtime.h](oshmem/runtime/runtime.h)
- [oshmem/shmem/c/shmem_addr_accessible.c](oshmem/shmem/c/shmem_addr_accessible.c)
- [oshmem/shmem/c/shmem_lock.c](oshmem/shmem/c/shmem_lock.c)
- [oshmem/shmem/c/shmem_ptr.c](oshmem/shmem/c/shmem_ptr.c)
- [oshmem/shmem/c/shmem_test_ivars.c](oshmem/shmem/c/shmem_test_ivars.c)
- [oshmem/shmem/c/shmem_wait_ivars.c](oshmem/shmem/c/shmem_wait_ivars.c)
- [oshmem/shmem/shmem_api_logger.h](oshmem/shmem/shmem_api_logger.h)
- [oshmem/util/oshmem_util.c](oshmem/util/oshmem_util.c)
- [oshmem/util/oshmem_util.h](oshmem/util/oshmem_util.h)

</details>



This document covers the OpenSHMEM memory management subsystem, which handles symmetric memory allocation, memory heap management, and atomic operations across processing elements (PEs). This system ensures that memory allocated on one PE is accessible from other PEs in the OpenSHMEM job, maintaining the symmetric memory model required by the OpenSHMEM specification.

For information about the underlying SPML layer that handles remote memory access, see [SPML Layer](#6.1).

## Memory Heap Architecture

The OpenSHMEM memory management system is built around a hierarchical architecture that manages different types of memory segments across all PEs in the job.

```mermaid
graph TB
    subgraph "Memory Heap Management"
        MH["mca_memheap_map_t<br/>memheap_map"]
        MS["map_segment_t[]<br/>mem_segs"]
        
        subgraph "Segment Types"
            HEAP["HEAP_SEG_INDEX<br/>Symmetric Heap"]
            STATIC["MAP_SEGMENT_STATIC<br/>Static Variables"]
            DEVICE["Device Memory<br/>Segments"]
        end
        
        subgraph "Memory Keys"
            MKEYS["sshmem_mkey_t[]<br/>mkeys"]
            CACHE["sshmem_mkey_t**<br/>mkeys_cache[pe][transport]"]
        end
    end
    
    subgraph "Transport Integration"
        REG["mca_spml_ucx_register<br/>Memory Registration"]
        UCX_MKEY["spml_ucx_mkey_t<br/>UCX Memory Keys"]
        RKEY["ucp_rkey_h<br/>Remote Keys"]
    end
    
    MH --> MS
    MS --> HEAP
    MS --> STATIC
    MS --> DEVICE
    MS --> MKEYS
    MS --> CACHE
    
    REG --> UCX_MKEY
    UCX_MKEY --> RKEY
    CACHE --> UCX_MKEY
```

The memory heap is managed through the `mca_memheap_map_t` structure, which contains an array of memory segments. Each segment represents a contiguous region of memory that can be accessed symmetrically across all PEs.

**Sources:** [oshmem/mca/memheap/base/base.h:56-61](), [oshmem/mca/memheap/base/memheap_base_mkey.c:63](), [oshmem/mca/spml/ucx/spml_ucx.h:71-75]()

## Memory Key Management System

Memory keys (mkeys) are essential for enabling remote memory access in OpenSHMEM. The system maintains a cache of memory keys for efficient access to remote PE memory.

```mermaid
graph LR
    subgraph "Memory Key Lifecycle"
        CREATE["mca_spml_ucx_ctx_mkey_new<br/>Create New MKey"]
        REGISTER["mca_spml_ucx_register<br/>Register Memory"]
        PACK["ucp_rkey_pack<br/>Serialize Key"]
        EXCHANGE["mca_memheap_modex_recv_all<br/>Exchange Keys"]
        UNPACK["mca_spml_ucx_rmkey_unpack<br/>Deserialize Key"]
        CACHE["mca_spml_ucx_ctx_mkey_cache<br/>Cache Remote Key"]
    end
    
    subgraph "Key Storage"
        LOCAL["spml_ucx_mkey_t<br/>Local Memory Key"]
        REMOTE["spml_ucx_cached_mkey_t<br/>Cached Remote Key"]
        STORE["mca_spml_ucx_rkey_store_t<br/>Shared Key Store"]
    end
    
    CREATE --> REGISTER
    REGISTER --> PACK
    PACK --> EXCHANGE
    EXCHANGE --> UNPACK
    UNPACK --> CACHE
    
    REGISTER --> LOCAL
    CACHE --> REMOTE
    REMOTE --> STORE
```

The memory key management system uses several key functions:

- `mca_spml_ucx_ctx_mkey_new()` - Creates new memory key entries
- `mca_spml_ucx_ctx_mkey_cache()` - Caches remote memory keys
- `mca_spml_ucx_rkey_store_get()` - Retrieves shared remote keys with reference counting

**Sources:** [oshmem/mca/spml/ucx/spml_ucx.c:371-387](), [oshmem/mca/spml/ucx/spml_ucx.c:389-403](), [oshmem/mca/spml/ucx/spml_ucx.c:244-267]()

## Symmetric Memory Allocation

OpenSHMEM requires that memory allocations are symmetric across all PEs, meaning the same virtual address must be available on all PEs for OpenSHMEM operations.

```mermaid
graph TB
    subgraph "Allocation Process"
        HINT["Allocation Hint<br/>SHMEM_HINT_*"]
        SEG_SELECT["mca_memheap_alloc_with_hint<br/>Select Segment"]
        ALLOC["s->allocator->sa_realloc<br/>Segment Allocator"]
        
        subgraph "Segment Types"
            HEAP_ALLOC["Heap Segment<br/>Default Allocator"]
            DEVICE_ALLOC["Device Memory<br/>Hint-based Allocation"]
        end
    end
    
    subgraph "Base Address Exchange"
        MMAP["memheap_mmap_get<br/>Map Memory"]
        BCAST["oshmem_shmem_bcast<br/>Broadcast Base"]
        SYNC["memheap_exchange_base_address<br/>Synchronize Addresses"]
    end
    
    HINT --> SEG_SELECT
    SEG_SELECT --> ALLOC
    ALLOC --> HEAP_ALLOC
    ALLOC --> DEVICE_ALLOC
    
    HEAP_ALLOC --> MMAP
    MMAP --> BCAST
    BCAST --> SYNC
```

The allocation system supports different allocation strategies:

| Allocation Type | Configuration | Purpose |
|----------------|---------------|---------|
| Default Heap | `HEAP_SEG_INDEX` | Standard symmetric allocations |
| Device Memory | `SHMEM_HINT_DEVICE_NIC_MEM` | High-performance network memory |
| Private Memory | `MEMHEAP_BASE_PRIVATE_SIZE` | PE-local allocations |

**Sources:** [oshmem/mca/memheap/base/memheap_base_alloc.c:88-103](), [oshmem/mca/memheap/base/memheap_base_select.c:111-122](), [oshmem/mca/memheap/base/base.h:51-53]()

## Memory Registration and Transport Integration

Memory regions must be registered with the underlying transport layer to enable efficient remote access.

```mermaid
graph TB
    subgraph "Registration Flow"
        SEGMENT["map_segment_t<br/>Memory Segment"]
        REG_START["_reg_segment<br/>Register with Transport"]
        UCX_REG["mca_spml_ucx_register<br/>UCX Registration"]
        
        subgraph "UCX Integration"
            MEM_MAP["ucp_mem_map<br/>Map Memory"]
            RKEY_PACK["ucp_rkey_pack<br/>Create Remote Key"]
            MKEY_CREATE["spml_ucx_mkey_t<br/>Store UCX Memory Key"]
        end
        
        subgraph "Key Distribution"
            MODEX["mca_memheap_modex_recv_all<br/>Exchange All Keys"]
            UNPACK["unpack_remote_mkeys<br/>Process Remote Keys"]
            ATTACH["memheap_attach_segment<br/>Attach Shared Memory"]
        end
    end
    
    SEGMENT --> REG_START
    REG_START --> UCX_REG
    UCX_REG --> MEM_MAP
    MEM_MAP --> RKEY_PACK
    RKEY_PACK --> MKEY_CREATE
    
    MKEY_CREATE --> MODEX
    MODEX --> UNPACK
    UNPACK --> ATTACH
```

The registration process involves several key steps:

1. **Memory Mapping** - Using `ucp_mem_map()` to register memory with UCX
2. **Key Packing** - Serializing remote keys for distribution
3. **Key Exchange** - All-to-all exchange of memory keys via PMIx
4. **Remote Key Setup** - Unpacking and caching remote keys for future use

**Sources:** [oshmem/mca/memheap/base/memheap_base_register.c:106-130](), [oshmem/mca/spml/ucx/spml_ucx.c:859-946](), [oshmem/mca/memheap/base/memheap_base_mkey.c:148-192]()

## Atomic Memory Operations

OpenSHMEM provides atomic operations that operate directly on remote memory without requiring explicit message passing.

```mermaid
graph LR
    subgraph "Atomic Operation Flow"
        API["shmem_atomic_*<br/>API Call"]
        MKEY["mca_spml_ucx_ctx_mkey_by_va<br/>Find Memory Key"]
        
        subgraph "UCX Atomic Operations"
            OP_NBX["ucp_atomic_op_nbx<br/>New UCX API"]
            FETCH_NB["ucp_atomic_fetch_nb<br/>Legacy UCX API"]
        end
        
        WAIT["opal_common_ucx_wait_request<br/>Wait for Completion"]
    end
    
    subgraph "Operation Types"
        POST["Post Operations<br/>ADD, AND, OR, XOR"]
        FETCH["Fetch Operations<br/>FADD, FAND, FOR, FXOR"]
        SWAP["Swap Operations<br/>SWAP, CSWAP"]
    end
    
    API --> MKEY
    MKEY --> OP_NBX
    MKEY --> FETCH_NB
    OP_NBX --> WAIT
    FETCH_NB --> WAIT
    
    POST --> OP_NBX
    FETCH --> OP_NBX
    SWAP --> OP_NBX
```

The atomic operations system supports various operation types:

| Operation Category | Functions | UCX Implementation |
|-------------------|-----------|-------------------|
| Post Operations | `mca_atomic_ucx_add`, `mca_atomic_ucx_and` | `UCP_ATOMIC_OP_ADD`, `UCP_ATOMIC_OP_AND` |
| Fetch Operations | `mca_atomic_ucx_fadd`, `mca_atomic_ucx_fand` | `UCP_ATOMIC_OP_ADD` with reply buffer |
| Compare-Swap | `mca_atomic_ucx_cswap` | `UCP_ATOMIC_OP_CSWAP` with conditions |

**Sources:** [oshmem/mca/atomic/ucx/atomic_ucx_module.c:46-90](), [oshmem/mca/atomic/ucx/atomic_ucx_module.c:92-135](), [oshmem/mca/atomic/ucx/atomic_ucx_cswap.c:22-76]()

## Memory Segment Management

The system manages different types of memory segments, each with specific characteristics and use cases.

```mermaid
graph TB
    subgraph "Segment Discovery"
        PROC_MAPS["/proc/self/maps<br/>Linux Memory Map"]
        PARSE["mca_memheap_base_static_init<br/>Parse Static Segments"]
        
        subgraph "Segment Validation"
            PERMS["_check_perms<br/>Check Permissions"]
            ADDR["_check_address<br/>Validate Address Range"]
            PATH["_check_pathname<br/>Verify Executable"]
        end
    end
    
    subgraph "Segment Types"
        STATIC_SEG["MAP_SEGMENT_STATIC<br/>Global/Static Variables"]
        HEAP_SEG["Heap Segment<br/>shmalloc() allocations"]
        DEVICE_SEG["Device Segments<br/>Hardware-specific memory"]
    end
    
    subgraph "Segment Operations"
        FIND_VA["memheap_find_va<br/>Find by Virtual Address"]
        FIND_SEG["memheap_find_segnum<br/>Find by PE and Address"]
        COALESCE["Segment Coalescing<br/>Merge Adjacent Segments"]
    end
    
    PROC_MAPS --> PARSE
    PARSE --> PERMS
    PARSE --> ADDR
    PARSE --> PATH
    
    PERMS --> STATIC_SEG
    ADDR --> HEAP_SEG
    PATH --> DEVICE_SEG
    
    STATIC_SEG --> FIND_VA
    HEAP_SEG --> FIND_SEG
    DEVICE_SEG --> COALESCE
```

The segment management system provides several key utilities:

- `memheap_find_va()` - Locates the segment containing a virtual address
- `memheap_find_segnum()` - Finds segment number for a PE and address
- `memheap_is_va_in_segment()` - Checks if address belongs to specific segment

**Sources:** [oshmem/mca/memheap/base/memheap_base_static.c:34-128](), [oshmem/mca/memheap/base/base.h:181-213](), [oshmem/mca/memheap/base/base.h:229-252]()

---

# Page: Network Transport Layers

# Network Transport Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/opal_check_ofi.m4](config/opal_check_ofi.m4)
- [contrib/build-mca-comps-outside-of-tree/autogen.sh](contrib/build-mca-comps-outside-of-tree/autogen.sh)
- [contrib/build-mca-comps-outside-of-tree/btl_tcp2.addr.h](contrib/build-mca-comps-outside-of-tree/btl_tcp2.addr.h)
- [contrib/build-mca-comps-outside-of-tree/btl_tcp2.c](contrib/build-mca-comps-outside-of-tree/btl_tcp2.c)
- [contrib/build-mca-comps-outside-of-tree/btl_tcp2.h](contrib/build-mca-comps-outside-of-tree/btl_tcp2.h)
- [contrib/build-mca-comps-outside-of-tree/btl_tcp2_addr.h](contrib/build-mca-comps-outside-of-tree/btl_tcp2_addr.h)
- [contrib/build-mca-comps-outside-of-tree/btl_tcp2_component.c](contrib/build-mca-comps-outside-of-tree/btl_tcp2_component.c)
- [contrib/build-mca-comps-outside-of-tree/btl_tcp2_endpoint.c](contrib/build-mca-comps-outside-of-tree/btl_tcp2_endpoint.c)
- [contrib/build-mca-comps-outside-of-tree/btl_tcp2_endpoint.h](contrib/build-mca-comps-outside-of-tree/btl_tcp2_endpoint.h)
- [contrib/build-mca-comps-outside-of-tree/btl_tcp2_frag.c](contrib/build-mca-comps-outside-of-tree/btl_tcp2_frag.c)
- [contrib/build-mca-comps-outside-of-tree/btl_tcp2_frag.h](contrib/build-mca-comps-outside-of-tree/btl_tcp2_frag.h)
- [contrib/build-mca-comps-outside-of-tree/btl_tcp2_proc.c](contrib/build-mca-comps-outside-of-tree/btl_tcp2_proc.c)
- [ompi/mca/mtl/ofi/Makefile.am](ompi/mca/mtl/ofi/Makefile.am)
- [ompi/mca/mtl/ofi/configure.m4](ompi/mca/mtl/ofi/configure.m4)
- [ompi/mca/mtl/ofi/help-mtl-ofi.txt](ompi/mca/mtl/ofi/help-mtl-ofi.txt)
- [ompi/mca/mtl/ofi/mtl_ofi.c](ompi/mca/mtl/ofi/mtl_ofi.c)
- [ompi/mca/mtl/ofi/mtl_ofi.h](ompi/mca/mtl/ofi/mtl_ofi.h)
- [ompi/mca/mtl/ofi/mtl_ofi_compat.h](ompi/mca/mtl/ofi/mtl_ofi_compat.h)
- [ompi/mca/mtl/ofi/mtl_ofi_component.c](ompi/mca/mtl/ofi/mtl_ofi_component.c)
- [ompi/mca/mtl/ofi/mtl_ofi_endpoint.c](ompi/mca/mtl/ofi/mtl_ofi_endpoint.c)
- [ompi/mca/mtl/ofi/mtl_ofi_endpoint.h](ompi/mca/mtl/ofi/mtl_ofi_endpoint.h)
- [ompi/mca/mtl/ofi/mtl_ofi_improbe_opt.pm](ompi/mca/mtl/ofi/mtl_ofi_improbe_opt.pm)
- [ompi/mca/mtl/ofi/mtl_ofi_iprobe_opt.pm](ompi/mca/mtl/ofi/mtl_ofi_iprobe_opt.pm)
- [ompi/mca/mtl/ofi/mtl_ofi_irecv_opt.pm](ompi/mca/mtl/ofi/mtl_ofi_irecv_opt.pm)
- [ompi/mca/mtl/ofi/mtl_ofi_isend_opt.pm](ompi/mca/mtl/ofi/mtl_ofi_isend_opt.pm)
- [ompi/mca/mtl/ofi/mtl_ofi_mr.c](ompi/mca/mtl/ofi/mtl_ofi_mr.c)
- [ompi/mca/mtl/ofi/mtl_ofi_opt.h](ompi/mca/mtl/ofi/mtl_ofi_opt.h)
- [ompi/mca/mtl/ofi/mtl_ofi_request.h](ompi/mca/mtl/ofi/mtl_ofi_request.h)
- [ompi/mca/mtl/ofi/mtl_ofi_types.h](ompi/mca/mtl/ofi/mtl_ofi_types.h)
- [ompi/mca/osc/ucx/configure.m4](ompi/mca/osc/ucx/configure.m4)
- [ompi/mca/pml/ucx/configure.m4](ompi/mca/pml/ucx/configure.m4)
- [opal/mca/btl/ofi/Makefile.am](opal/mca/btl/ofi/Makefile.am)
- [opal/mca/btl/ofi/btl_ofi.h](opal/mca/btl/ofi/btl_ofi.h)
- [opal/mca/btl/ofi/btl_ofi_atomics.c](opal/mca/btl/ofi/btl_ofi_atomics.c)
- [opal/mca/btl/ofi/btl_ofi_component.c](opal/mca/btl/ofi/btl_ofi_component.c)
- [opal/mca/btl/ofi/btl_ofi_context.c](opal/mca/btl/ofi/btl_ofi_context.c)
- [opal/mca/btl/ofi/btl_ofi_endpoint.c](opal/mca/btl/ofi/btl_ofi_endpoint.c)
- [opal/mca/btl/ofi/btl_ofi_endpoint.h](opal/mca/btl/ofi/btl_ofi_endpoint.h)
- [opal/mca/btl/ofi/btl_ofi_frag.c](opal/mca/btl/ofi/btl_ofi_frag.c)
- [opal/mca/btl/ofi/btl_ofi_frag.h](opal/mca/btl/ofi/btl_ofi_frag.h)
- [opal/mca/btl/ofi/btl_ofi_module.c](opal/mca/btl/ofi/btl_ofi_module.c)
- [opal/mca/btl/ofi/btl_ofi_rdma.c](opal/mca/btl/ofi/btl_ofi_rdma.c)
- [opal/mca/btl/ofi/btl_ofi_rdma.h](opal/mca/btl/ofi/btl_ofi_rdma.h)
- [opal/mca/btl/ofi/configure.m4](opal/mca/btl/ofi/configure.m4)
- [opal/mca/btl/tcp/btl_tcp.c](opal/mca/btl/tcp/btl_tcp.c)
- [opal/mca/btl/tcp/btl_tcp.h](opal/mca/btl/tcp/btl_tcp.h)
- [opal/mca/btl/tcp/btl_tcp_addr.h](opal/mca/btl/tcp/btl_tcp_addr.h)
- [opal/mca/btl/tcp/btl_tcp_component.c](opal/mca/btl/tcp/btl_tcp_component.c)
- [opal/mca/btl/tcp/btl_tcp_endpoint.c](opal/mca/btl/tcp/btl_tcp_endpoint.c)
- [opal/mca/btl/tcp/btl_tcp_endpoint.h](opal/mca/btl/tcp/btl_tcp_endpoint.h)
- [opal/mca/btl/tcp/btl_tcp_frag.c](opal/mca/btl/tcp/btl_tcp_frag.c)
- [opal/mca/btl/tcp/btl_tcp_frag.h](opal/mca/btl/tcp/btl_tcp_frag.h)
- [opal/mca/btl/tcp/btl_tcp_hdr.h](opal/mca/btl/tcp/btl_tcp_hdr.h)
- [opal/mca/btl/tcp/btl_tcp_proc.c](opal/mca/btl/tcp/btl_tcp_proc.c)
- [opal/mca/btl/tcp/btl_tcp_proc.h](opal/mca/btl/tcp/btl_tcp_proc.h)
- [opal/mca/btl/tcp/help-mpi-btl-tcp.txt](opal/mca/btl/tcp/help-mpi-btl-tcp.txt)
- [opal/mca/btl/usnic/Makefile.am](opal/mca/btl/usnic/Makefile.am)
- [opal/mca/btl/usnic/configure.m4](opal/mca/btl/usnic/configure.m4)
- [opal/mca/common/ofi/Makefile.am](opal/mca/common/ofi/Makefile.am)
- [opal/mca/common/ofi/common_ofi.c](opal/mca/common/ofi/common_ofi.c)
- [opal/mca/common/ofi/common_ofi.h](opal/mca/common/ofi/common_ofi.h)
- [opal/mca/common/ofi/configure.m4](opal/mca/common/ofi/configure.m4)
- [opal/mca/common/ofi/help-common-ofi.txt](opal/mca/common/ofi/help-common-ofi.txt)
- [opal/mca/common/ofi/owner.txt](opal/mca/common/ofi/owner.txt)
- [opal/util/malloc.c](opal/util/malloc.c)

</details>



This page covers the low-level network transport implementations in Open MPI, specifically the Byte Transfer Layer (BTL) framework and its various transport implementations, as well as OpenFabrics Interface (OFI) integration used by both BTL and MTL components.

For information about higher-level point-to-point messaging layers, see [Point-to-Point Messaging](#5.1). For OpenSHMEM transport implementation details, see [SPML Layer](#6.1).

## BTL Framework Overview

The Byte Transfer Layer (BTL) provides a unified interface for point-to-point communication across different network transports. Each BTL component implements the same base interface while providing transport-specific optimizations for different networking technologies.

### BTL Architecture

```mermaid
graph TB
    subgraph "Upper Layers"
        PML["PML OB1<br/>mca_pml_ob1_module_t"]
        OSC["OSC Components<br/>mca_osc_*_module_t"]
    end
    
    subgraph "BTL Framework"
        BTL_BASE["BTL Base<br/>mca_btl_base_module_t"]
        BTL_COMP["BTL Component<br/>mca_btl_base_component_t"]
    end
    
    subgraph "BTL Implementations"
        TCP_BTL["TCP BTL<br/>mca_btl_tcp_module_t"]
        OFI_BTL["OFI BTL<br/>mca_btl_ofi_module_t"]
        USNIC_BTL["usNIC BTL<br/>mca_btl_usnic_module_t"]
    end
    
    subgraph "Network Interfaces"
        SOCKETS["TCP Sockets"]
        LIBFABRIC["Libfabric Providers"]
        USNIC_HW["Cisco usNIC Hardware"]
    end
    
    PML --> BTL_BASE
    OSC --> BTL_BASE
    BTL_BASE --> TCP_BTL
    BTL_BASE --> OFI_BTL
    BTL_BASE --> USNIC_BTL
    
    TCP_BTL --> SOCKETS
    OFI_BTL --> LIBFABRIC
    USNIC_BTL --> USNIC_HW
```

The BTL framework defines a standard interface with operations for:
- **Memory registration**: `btl_register_mem` and `btl_deregister_mem`
- **Send operations**: `btl_send`, `btl_sendi` (send immediate)
- **RDMA operations**: `btl_put`, `btl_get`
- **Atomic operations**: `btl_atomic_op`, `btl_atomic_fop`

Sources: [opal/mca/btl/btl.h](), [opal/mca/btl/base/base.h]()

### BTL Component Registration

```mermaid
graph TB
    INIT["mca_btl_base_open"]
    QUERY["Component Query Phase"]
    SELECT["Component Selection"]
    
    subgraph "TCP BTL Registration"
        TCP_REG["mca_btl_tcp_component_register"]
        TCP_OPEN["mca_btl_tcp_component_open"]
        TCP_INIT["mca_btl_tcp_component_init"]
    end
    
    subgraph "OFI BTL Registration"
        OFI_REG["mca_btl_ofi_component_register"]
        OFI_OPEN["mca_btl_ofi_component_open"]
        OFI_INIT["mca_btl_ofi_component_init"]
    end
    
    INIT --> QUERY
    QUERY --> TCP_REG
    QUERY --> OFI_REG
    SELECT --> TCP_OPEN
    SELECT --> OFI_OPEN
    TCP_OPEN --> TCP_INIT
    OFI_OPEN --> OFI_INIT
```

Each BTL component registers parameters and capabilities during the MCA framework initialization phase. The framework then selects appropriate BTLs based on available hardware and configuration.

Sources: [opal/mca/btl/base/btl_base_frame.c](), [opal/mca/btl/tcp/btl_tcp_component.c:99-350](), [opal/mca/btl/ofi/btl_ofi_component.c:137-232]()

## TCP BTL Implementation

The TCP BTL provides socket-based communication using standard TCP/IP networking. It supports both IPv4 and IPv6 and includes connection management, flow control, and interface selection capabilities.

### TCP BTL Components

```mermaid
graph TB
    subgraph "TCP BTL Core"
        TCP_MODULE["mca_btl_tcp_module_t<br/>Main BTL module"]
        TCP_COMPONENT["mca_btl_tcp_component_t<br/>Component structure"]
        TCP_ENDPOINT["mca_btl_tcp_endpoint_t<br/>Per-peer endpoint"]
    end
    
    subgraph "Process Management"
        TCP_PROC["mca_btl_tcp_proc_t<br/>Process representation"]
        TCP_ADDR["mca_btl_tcp_addr_t<br/>Address information"]
        ADDR_RESOLVE["Address Resolution<br/>mca_btl_tcp_proc_create"]
    end
    
    subgraph "Fragment Handling"
        TCP_FRAG["mca_btl_tcp_frag_t<br/>Message fragments"]
        FRAG_SEND["mca_btl_tcp_frag_send"]
        FRAG_RECV["mca_btl_tcp_frag_recv"]
    end
    
    subgraph "Connection Management"
        CONN_EST["Connection Establishment<br/>mca_btl_tcp_endpoint_start_connect"]
        SOCK_MGR["Socket Management<br/>Event-driven I/O"]
        PROGRESS["Progress Engine<br/>opal_event_base_t"]
    end
    
    TCP_MODULE --> TCP_ENDPOINT
    TCP_ENDPOINT --> TCP_PROC
    TCP_PROC --> TCP_ADDR
    TCP_PROC --> ADDR_RESOLVE
    
    TCP_ENDPOINT --> FRAG_SEND
    TCP_ENDPOINT --> FRAG_RECV
    TCP_FRAG --> FRAG_SEND
    TCP_FRAG --> FRAG_RECV
    
    TCP_ENDPOINT --> CONN_EST
    CONN_EST --> SOCK_MGR
    SOCK_MGR --> PROGRESS
```

Sources: [opal/mca/btl/tcp/btl_tcp.h:95-200](), [opal/mca/btl/tcp/btl_tcp_proc.c:60-100](), [opal/mca/btl/tcp/btl_tcp_endpoint.c:80-120]()

### TCP Interface Selection

The TCP BTL includes sophisticated interface selection and address resolution to optimize communication across different network topologies.

```mermaid
graph TB
    subgraph "Interface Discovery"
        IF_ENUM["Interface Enumeration<br/>opal_if_*"]
        IF_FILTER["Interface Filtering<br/>if_include/if_exclude"]
        IF_SELECT["Interface Selection<br/>mca_btl_tcp_create"]
    end
    
    subgraph "Address Resolution"
        MODEX["MODEX Exchange<br/>mca_btl_tcp_modex_addr_t"]
        PROC_CREATE["mca_btl_tcp_proc_create"]
        GRAPH_CREATE["mca_btl_tcp_proc_create_interface_graph"]
    end
    
    subgraph "Bipartite Matching"
        BP_GRAPH["opal_bp_graph_t<br/>Interface graph"]
        REACHABLE["opal_reachable_t<br/>Reachability analysis"]
        SOLVE["opal_bp_graph_solve_bipartite_assignment"]
    end
    
    IF_ENUM --> IF_FILTER
    IF_FILTER --> IF_SELECT
    
    MODEX --> PROC_CREATE
    PROC_CREATE --> GRAPH_CREATE
    GRAPH_CREATE --> BP_GRAPH
    BP_GRAPH --> REACHABLE
    REACHABLE --> SOLVE
```

The TCP BTL uses a bipartite graph algorithm to optimally match local and remote network interfaces based on reachability and bandwidth characteristics.

Sources: [opal/mca/btl/tcp/btl_tcp_component.c:486-800](), [opal/mca/btl/tcp/btl_tcp_proc.c:141-357](), [opal/util/bipartite_graph.h]()

## OFI/Libfabric Integration

Open MPI provides extensive integration with OpenFabrics Interface (OFI) through both BTL and MTL implementations, along with common infrastructure for provider selection and configuration.

### OFI Architecture Overview

```mermaid
graph TB
    subgraph "MPI Layer"
        PML_OB1["PML OB1"]
        PML_UCX["PML UCX"]
        MTL_OFI["MTL OFI<br/>ompi_mtl_ofi"]
        OSC_RDMA["OSC RDMA"]
    end
    
    subgraph "Open MPI Transport Layer"
        BTL_OFI["BTL OFI<br/>mca_btl_ofi_module_t"]
        MTL_OFI_MOD["MTL OFI Module<br/>mca_mtl_ofi_module_t"]
        COMMON_OFI["Common OFI<br/>opal_common_ofi_module_t"]
    end
    
    subgraph "Libfabric API"
        FI_FABRIC["struct fid_fabric"]
        FI_DOMAIN["struct fid_domain"]
        FI_EP["struct fid_ep"]
        FI_CQ["struct fid_cq"]
        FI_AV["struct fid_av"]
    end
    
    subgraph "OFI Providers"
        EFA["EFA Provider"]
        VERBS["Verbs Provider"]
        TCP["TCP Provider"]
        PSM2["PSM2 Provider"]
    end
    
    PML_OB1 --> BTL_OFI
    MTL_OFI --> MTL_OFI_MOD
    OSC_RDMA --> BTL_OFI
    
    BTL_OFI --> COMMON_OFI
    MTL_OFI_MOD --> COMMON_OFI
    
    COMMON_OFI --> FI_FABRIC
    FI_FABRIC --> FI_DOMAIN
    FI_DOMAIN --> FI_EP
    FI_DOMAIN --> FI_CQ
    FI_DOMAIN --> FI_AV
    
    FI_FABRIC --> EFA
    FI_FABRIC --> VERBS
    FI_FABRIC --> TCP
    FI_FABRIC --> PSM2
```

Sources: [opal/mca/common/ofi/common_ofi.h:29-55](), [ompi/mca/mtl/ofi/mtl_ofi_types.h:41-111](), [opal/mca/btl/ofi/btl_ofi.h:100-200]()

### OFI Provider Selection

```mermaid
graph TB
    subgraph "Configuration Phase"
        HINTS["struct fi_info hints<br/>Capability requirements"]
        FI_GETINFO["fi_getinfo()<br/>Provider discovery"]
        VALIDATE["validate_info()<br/>Provider validation"]
    end
    
    subgraph "Provider Filtering"
        INCLUDE["provider_include<br/>Whitelist filtering"]
        EXCLUDE["provider_exclude<br/>Blacklist filtering"]
        SELECT["select_ofi_provider<br/>Provider selection"]
    end
    
    subgraph "Hardware Selection"
        NUMA_DIST["NUMA Distance<br/>opal_common_ofi_select_provider"]
        DEV_FILTER["Device Filtering<br/>get_provider_distance"]
        OPTIMAL["Optimal Provider<br/>Selected provider"]
    end
    
    HINTS --> FI_GETINFO
    FI_GETINFO --> VALIDATE
    VALIDATE --> INCLUDE
    INCLUDE --> EXCLUDE
    EXCLUDE --> SELECT
    
    SELECT --> NUMA_DIST
    NUMA_DIST --> DEV_FILTER
    DEV_FILTER --> OPTIMAL
```

The OFI integration includes sophisticated provider selection logic that considers hardware capabilities, NUMA topology, and user preferences to select optimal providers for each process.

Sources: [ompi/mca/mtl/ofi/mtl_ofi_component.c:316-374](), [opal/mca/common/ofi/common_ofi.c:711-850](), [opal/mca/btl/ofi/btl_ofi_component.c:65-135]()

### OFI Memory Registration

```mermaid
graph TB
    subgraph "Memory Registration API"
        REG_REQ["Registration Request"]
        RCACHE["mca_rcache_base_module_t<br/>Registration cache"]
        OFI_REG["ompi_mtl_ofi_reg_t<br/>OFI registration"]
    end
    
    subgraph "Device Memory Support"
        HMEM_DETECT["FI_HMEM Detection"]
        ACCEL_CHECK["opal_accelerator support"]
        MR_HMEM["FI_MR_HMEM mode"]
    end
    
    subgraph "Registration Process"
        FI_MR_REG["fi_mr_reg()<br/>Register with provider"]
        MR_KEY["Memory key<br/>fi_mr_key()"]
        MR_DESC["Memory descriptor<br/>fi_mr_desc()"]
    end
    
    REG_REQ --> RCACHE
    RCACHE --> OFI_REG
    
    HMEM_DETECT --> ACCEL_CHECK
    ACCEL_CHECK --> MR_HMEM
    
    OFI_REG --> FI_MR_REG
    FI_MR_REG --> MR_KEY
    FI_MR_REG --> MR_DESC
```

OFI components support both host and device memory registration with automatic caching to minimize registration overhead.

Sources: [ompi/mca/mtl/ofi/mtl_ofi.h:283-355](), [opal/mca/btl/ofi/btl_ofi_module.c:146-250](), [ompi/mca/mtl/ofi/mtl_ofi_component.c:637-847]()

## usNIC BTL Implementation

The usNIC BTL provides support for Cisco User Space NIC technology, enabling low-latency communication through user-space access to network hardware.

### usNIC Architecture

```mermaid
graph TB
    subgraph "usNIC BTL Core"
        USNIC_MODULE["mca_btl_usnic_module_t<br/>Main BTL module"]
        USNIC_ENDPOINT["mca_btl_usnic_endpoint_t<br/>Per-peer endpoint"]
        USNIC_PROC["mca_btl_usnic_proc_t<br/>Process representation"]
    end
    
    subgraph "Reliability Layer"
        ACK_MGR["mca_btl_usnic_ack_t<br/>ACK management"]
        RETRANS["Retransmission<br/>mca_btl_usnic_resend_frag"]
        WINDOW["Sliding Window<br/>Flow control"]
    end
    
    subgraph "Hardware Interface"
        USNIC_DEVICE["usNIC Device<br/>usd_device_t"]
        USNIC_QP["Queue Pairs<br/>usd_qp_t"]
        USNIC_WQ["Work Queues<br/>Send/Receive queues"]
    end
    
    subgraph "Fragment Management"
        SEND_FRAG["mca_btl_usnic_send_frag_t<br/>Send fragments"]
        RECV_FRAG["mca_btl_usnic_recv_frag_t<br/>Receive fragments"]
        CHUNK_FRAG["mca_btl_usnic_chunk_frag_t<br/>Large message chunks"]
    end
    
    USNIC_MODULE --> USNIC_ENDPOINT
    USNIC_ENDPOINT --> USNIC_PROC
    
    USNIC_ENDPOINT --> ACK_MGR
    ACK_MGR --> RETRANS
    RETRANS --> WINDOW
    
    USNIC_MODULE --> USNIC_DEVICE
    USNIC_DEVICE --> USNIC_QP
    USNIC_QP --> USNIC_WQ
    
    SEND_FRAG --> USNIC_WQ
    RECV_FRAG --> USNIC_WQ
    CHUNK_FRAG --> SEND_FRAG
```

The usNIC BTL implements its own reliability protocol since usNIC hardware provides unreliable delivery, requiring software-based acknowledgment and retransmission mechanisms.

Sources: [opal/mca/btl/usnic/btl_usnic.h](), [opal/mca/btl/usnic/btl_usnic_module.h](), [opal/mca/btl/usnic/btl_usnic_ack.h]()

### Transport Layer Integration

The network transport layers integrate with upper-level communication layers through well-defined interfaces:

| Transport | Use Case | Strengths | Configuration |
|-----------|----------|-----------|---------------|
| **TCP BTL** | Ethernet networks, compatibility | Universal availability, automatic tuning | `btl_tcp_if_include/exclude` |
| **OFI BTL** | High-performance networks | Hardware offload, zero-copy | `btl_ofi_provider_include/exclude` |
| **OFI MTL** | Ultra-low latency | Direct fabric access, optimized protocols | `mtl_ofi_provider_include/exclude` |
| **usNIC BTL** | Cisco UCS environments | User-space networking, CPU efficiency | Hardware auto-detection |

Each transport layer provides different trade-offs between performance, portability, and feature support, allowing Open MPI to adapt to diverse networking environments.

Sources: [opal/mca/btl/tcp/btl_tcp_component.c:225-349](), [opal/mca/btl/ofi/btl_ofi_component.c:137-231](), [ompi/mca/mtl/ofi/mtl_ofi_component.c:121-265](), [opal/mca/btl/usnic/configure.m4:36-49]()

---

# Page: BTL Framework

# BTL Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contrib/build-mca-comps-outside-of-tree/autogen.sh](contrib/build-mca-comps-outside-of-tree/autogen.sh)
- [contrib/build-mca-comps-outside-of-tree/btl_tcp2.addr.h](contrib/build-mca-comps-outside-of-tree/btl_tcp2.addr.h)
- [contrib/build-mca-comps-outside-of-tree/btl_tcp2.c](contrib/build-mca-comps-outside-of-tree/btl_tcp2.c)
- [contrib/build-mca-comps-outside-of-tree/btl_tcp2.h](contrib/build-mca-comps-outside-of-tree/btl_tcp2.h)
- [contrib/build-mca-comps-outside-of-tree/btl_tcp2_addr.h](contrib/build-mca-comps-outside-of-tree/btl_tcp2_addr.h)
- [contrib/build-mca-comps-outside-of-tree/btl_tcp2_component.c](contrib/build-mca-comps-outside-of-tree/btl_tcp2_component.c)
- [contrib/build-mca-comps-outside-of-tree/btl_tcp2_endpoint.c](contrib/build-mca-comps-outside-of-tree/btl_tcp2_endpoint.c)
- [contrib/build-mca-comps-outside-of-tree/btl_tcp2_endpoint.h](contrib/build-mca-comps-outside-of-tree/btl_tcp2_endpoint.h)
- [contrib/build-mca-comps-outside-of-tree/btl_tcp2_frag.c](contrib/build-mca-comps-outside-of-tree/btl_tcp2_frag.c)
- [contrib/build-mca-comps-outside-of-tree/btl_tcp2_frag.h](contrib/build-mca-comps-outside-of-tree/btl_tcp2_frag.h)
- [contrib/build-mca-comps-outside-of-tree/btl_tcp2_proc.c](contrib/build-mca-comps-outside-of-tree/btl_tcp2_proc.c)
- [opal/mca/btl/tcp/btl_tcp.c](opal/mca/btl/tcp/btl_tcp.c)
- [opal/mca/btl/tcp/btl_tcp.h](opal/mca/btl/tcp/btl_tcp.h)
- [opal/mca/btl/tcp/btl_tcp_addr.h](opal/mca/btl/tcp/btl_tcp_addr.h)
- [opal/mca/btl/tcp/btl_tcp_component.c](opal/mca/btl/tcp/btl_tcp_component.c)
- [opal/mca/btl/tcp/btl_tcp_endpoint.c](opal/mca/btl/tcp/btl_tcp_endpoint.c)
- [opal/mca/btl/tcp/btl_tcp_endpoint.h](opal/mca/btl/tcp/btl_tcp_endpoint.h)
- [opal/mca/btl/tcp/btl_tcp_frag.c](opal/mca/btl/tcp/btl_tcp_frag.c)
- [opal/mca/btl/tcp/btl_tcp_frag.h](opal/mca/btl/tcp/btl_tcp_frag.h)
- [opal/mca/btl/tcp/btl_tcp_hdr.h](opal/mca/btl/tcp/btl_tcp_hdr.h)
- [opal/mca/btl/tcp/btl_tcp_proc.c](opal/mca/btl/tcp/btl_tcp_proc.c)
- [opal/mca/btl/tcp/btl_tcp_proc.h](opal/mca/btl/tcp/btl_tcp_proc.h)
- [opal/mca/btl/tcp/help-mpi-btl-tcp.txt](opal/mca/btl/tcp/help-mpi-btl-tcp.txt)
- [opal/mca/btl/usnic/btl_usnic.h](opal/mca/btl/usnic/btl_usnic.h)
- [opal/mca/btl/usnic/btl_usnic_ack.c](opal/mca/btl/usnic/btl_usnic_ack.c)
- [opal/mca/btl/usnic/btl_usnic_ack.h](opal/mca/btl/usnic/btl_usnic_ack.h)
- [opal/mca/btl/usnic/btl_usnic_cagent.c](opal/mca/btl/usnic/btl_usnic_cagent.c)
- [opal/mca/btl/usnic/btl_usnic_cclient.c](opal/mca/btl/usnic/btl_usnic_cclient.c)
- [opal/mca/btl/usnic/btl_usnic_compat.c](opal/mca/btl/usnic/btl_usnic_compat.c)
- [opal/mca/btl/usnic/btl_usnic_compat.h](opal/mca/btl/usnic/btl_usnic_compat.h)
- [opal/mca/btl/usnic/btl_usnic_component.c](opal/mca/btl/usnic/btl_usnic_component.c)
- [opal/mca/btl/usnic/btl_usnic_connectivity.h](opal/mca/btl/usnic/btl_usnic_connectivity.h)
- [opal/mca/btl/usnic/btl_usnic_endpoint.c](opal/mca/btl/usnic/btl_usnic_endpoint.c)
- [opal/mca/btl/usnic/btl_usnic_endpoint.h](opal/mca/btl/usnic/btl_usnic_endpoint.h)
- [opal/mca/btl/usnic/btl_usnic_frag.h](opal/mca/btl/usnic/btl_usnic_frag.h)
- [opal/mca/btl/usnic/btl_usnic_hwloc.c](opal/mca/btl/usnic/btl_usnic_hwloc.c)
- [opal/mca/btl/usnic/btl_usnic_hwloc.h](opal/mca/btl/usnic/btl_usnic_hwloc.h)
- [opal/mca/btl/usnic/btl_usnic_map.c](opal/mca/btl/usnic/btl_usnic_map.c)
- [opal/mca/btl/usnic/btl_usnic_mca.c](opal/mca/btl/usnic/btl_usnic_mca.c)
- [opal/mca/btl/usnic/btl_usnic_module.c](opal/mca/btl/usnic/btl_usnic_module.c)
- [opal/mca/btl/usnic/btl_usnic_module.h](opal/mca/btl/usnic/btl_usnic_module.h)
- [opal/mca/btl/usnic/btl_usnic_proc.c](opal/mca/btl/usnic/btl_usnic_proc.c)
- [opal/mca/btl/usnic/btl_usnic_recv.c](opal/mca/btl/usnic/btl_usnic_recv.c)
- [opal/mca/btl/usnic/btl_usnic_recv.h](opal/mca/btl/usnic/btl_usnic_recv.h)
- [opal/mca/btl/usnic/btl_usnic_send.c](opal/mca/btl/usnic/btl_usnic_send.c)
- [opal/mca/btl/usnic/btl_usnic_send.h](opal/mca/btl/usnic/btl_usnic_send.h)
- [opal/mca/btl/usnic/btl_usnic_stats.c](opal/mca/btl/usnic/btl_usnic_stats.c)
- [opal/mca/btl/usnic/btl_usnic_stats.h](opal/mca/btl/usnic/btl_usnic_stats.h)
- [opal/mca/btl/usnic/btl_usnic_util.c](opal/mca/btl/usnic/btl_usnic_util.c)
- [opal/mca/btl/usnic/btl_usnic_util.h](opal/mca/btl/usnic/btl_usnic_util.h)
- [opal/mca/btl/usnic/help-mpi-btl-usnic.txt](opal/mca/btl/usnic/help-mpi-btl-usnic.txt)
- [opal/util/malloc.c](opal/util/malloc.c)

</details>



## Purpose and Scope

The BTL (Byte Transfer Layer) Framework provides a modular abstraction for different network protocols in Open MPI. It enables point-to-point message passing over various hardware interfaces including TCP/IP, shared memory, and high-performance interconnects. The framework handles connection management, data transfers, and network resource coordination between MPI processes. 

For information about the specific BTL implementations like TCP or shared memory, see their respective wiki pages. For details on how the Point-to-Point Messaging Layer (PML) uses the BTL framework, see [PML Framework](#4.1).

## BTL Framework Architecture

The BTL Framework follows Open MPI's Modular Component Architecture (MCA) design pattern, providing a consistent interface for various network transport implementations. Each network technology is implemented as a BTL component that conforms to the framework's interface requirements.

### Framework Structure

BTL Framework Component Hierarchy

```mermaid
graph TD
    subgraph "BTL_Framework"
        BTL_Base["mca_btl_base_component_t"]
        BTL_Registry["BTL Component Registry"]
        BTL_Base --> BTL_Registry
    end
    
    subgraph "Available_Components"
        TCP_Comp["mca_btl_tcp_component"]
        usNIC_Comp["mca_btl_usnic_component"]
        BTL_Registry --> TCP_Comp
        BTL_Registry --> usNIC_Comp
    end
    
    subgraph "Component_Instances"
        TCP_Modules["mca_btl_tcp_module_t[]<br/>(per network interface)"]
        usNIC_Modules["opal_btl_usnic_module_t[]<br/>(per usNIC device)"]
        TCP_Comp --> TCP_Modules
        usNIC_Comp --> usNIC_Modules
    end
    
    subgraph "Runtime_Objects"
        TCP_Endpoints["mca_btl_tcp_endpoint_t<br/>(per remote process)"]
        usNIC_Endpoints["opal_btl_usnic_endpoint_t<br/>(per remote process)"]
        TCP_Modules --> TCP_Endpoints
        usNIC_Modules --> usNIC_Endpoints
    end
```

Sources: [opal/mca/btl/tcp/btl_tcp_component.c:110-128](), [opal/mca/btl/tcp/btl_tcp.h:95-179](), [opal/mca/btl/usnic/btl_usnic_component.c:130-148](), [opal/mca/btl/usnic/btl_usnic_module.h:156-243]()

### Key Abstractions

The BTL Framework defines several key abstractions that are implemented by each BTL component:

1. **BTL Component**: Represents a specific network technology (e.g., TCP)
2. **BTL Module**: Instances of a component for specific network interfaces 
3. **BTL Endpoint**: Connection to a specific remote process via a specific module
4. **BTL Proc**: Representation of a remote process with which communication occurs
5. **BTL Fragment**: Container for data being sent/received

BTL Framework Class Hierarchy

```mermaid
classDiagram
    class mca_btl_base_component_3_0_0_t {
        +mca_base_component_t super
        +btl_init()
        +btl_progress()
    }
    
    class mca_btl_base_module_t {
        +mca_btl_base_component_t* btl_component
        +btl_add_procs()
        +btl_del_procs()
        +btl_finalize()
        +btl_alloc()
        +btl_free()
        +btl_prepare_src()
        +btl_send()
        +btl_put()
        +btl_get()
        +btl_register_error()
    }
    
    class mca_btl_tcp_component_t {
        +mca_btl_base_component_3_0_0_t super
        +tcp_btls[]
        +tcp_num_btls
        +tcp_listen_sd
        +tcp_procs
    }
    
    class mca_btl_tcp_module_t {
        +mca_btl_base_module_t super
        +tcp_ifkindex
        +tcp_ifaddr
        +tcp_endpoints
        +tcp_error_cb
    }
    
    class mca_btl_base_descriptor_t {
        +des_segments
        +des_segment_count
        +des_flags
        +des_cbfunc()
    }
    
    class mca_btl_tcp_frag_t {
        +mca_btl_base_descriptor_t base
        +mca_btl_tcp_hdr_t hdr
        +iov[]
        +endpoint
        +btl
    }
    
    mca_btl_base_component_3_0_0_t <|-- mca_btl_tcp_component_t
    mca_btl_base_module_t <|-- mca_btl_tcp_module_t
    mca_btl_base_descriptor_t <|-- mca_btl_tcp_frag_t
    mca_btl_tcp_component_t "1" --> "*" mca_btl_tcp_module_t
    mca_btl_base_module_t --> mca_btl_base_descriptor_t : "allocates"
```

Sources: [opal/mca/btl/tcp/btl_tcp.h:95-179](), [opal/mca/btl/tcp/btl_tcp_frag.h:47-86](), [opal/mca/btl/tcp/btl_tcp.c:46-61]()

## BTL Module Interface

The BTL module interface provides a standard set of operations that all BTL implementations must support. This enables the higher-level PML to use any available BTL component interchangeably.

Key functions in the BTL interface include:

| Function | Purpose |
|----------|---------|
| `btl_add_procs()` | Add a set of processes to the BTL communication |
| `btl_del_procs()` | Remove a set of processes from the BTL communication |
| `btl_finalize()` | Clean up resources used by the BTL module |
| `btl_alloc()` | Allocate a descriptor for data transfer |
| `btl_free()` | Free a descriptor after data transfer |
| `btl_prepare_src()` | Prepare a descriptor for sending data |
| `btl_send()` | Send data to a remote process |
| `btl_put()` | Perform an RDMA put operation |
| `btl_get()` | Perform an RDMA get operation |

Sources: [opal/mca/btl/tcp/btl_tcp.c:46-62](), [opal/mca/btl/tcp/btl_tcp.h:156-336]()

## Component Lifecycle

The BTL framework follows a standard component lifecycle defined by the MCA architecture:

```mermaid
sequenceDiagram
    participant Framework as "MCA/BTL Framework"
    participant Component as "BTL Component"
    participant Module as "BTL Module"
    participant PML as "Point-to-Point Layer"
    
    Framework->>Component: "component_register()"
    Note over Component: Register MCA parameters
    
    Framework->>Component: "component_open()"
    Note over Component: Initialize data structures
    
    Framework->>Component: "component_init()"
    Component->>Module: Create modules for interfaces
    Component-->>Framework: Return array of modules
    
    PML->>Module: "add_procs()"
    Note over Module: Create endpoints for processes
    
    PML->>Module: "send()/put()/get()"
    Note over Module: Perform data transfers
    
    PML->>Module: "del_procs()"
    Note over Module: Clean up endpoints
    
    Framework->>Component: "component_close()"
    Note over Component: Free resources
```

Sources: [opal/mca/btl/tcp/btl_tcp_component.c:99-128](), [opal/mca/btl/tcp/btl_tcp_component.c:225-349](), [opal/mca/btl/tcp/btl_tcp_component.c:352-397](), [opal/mca/btl/tcp/btl_tcp_component.c:404-479]()

## Connection Establishment

BTL components establish connections to remote processes through a sequence of steps:

1. The PML calls `add_procs()` for each BTL module with a list of remote processes
2. Each BTL module creates BTL Proc structures for these remote processes
3. BTL endpoints are created for each valid connection between a local BTL module and a remote process
4. Connections are established on-demand when data needs to be transferred

For TCP BTL, this involves socket connections, handshakes, and state management for each endpoint.

Sources: [opal/mca/btl/tcp/btl_tcp.c:75-148](), [opal/mca/btl/tcp/btl_tcp_proc.c:367-464](), [opal/mca/btl/tcp/btl_tcp_endpoint.c:346-397]()

## Data Transfer Flow

The following diagram illustrates the data flow through the BTL framework for a send operation:

BTL Data Transfer Flow

```mermaid
graph TD
    PML["PML Layer"] --> |"mca_btl_tcp_send()"| Send["mca_btl_tcp_send()"]
    Send --> |"Allocate"| Alloc["mca_btl_tcp_alloc()"]
    Alloc --> Frag["mca_btl_tcp_frag_t"]
    
    subgraph "Fragment Setup"
        Frag --> Header["mca_btl_tcp_hdr_t<br/>set type, size, tag"]
        Header --> IOV["struct iovec[]<br/>header + data segments"]
    end
    
    IOV --> |"mca_btl_tcp_endpoint_send()"| EndpointSend["mca_btl_tcp_endpoint_send()"]
    
    subgraph "Endpoint Processing"
        EndpointSend --> State{"endpoint_state"}
        State -->|"CONNECTED"| DirectSend["mca_btl_tcp_frag_send()"]
        State -->|"CONNECTING/CLOSED"| Queue["Queue on endpoint_frags<br/>start connection"]
        DirectSend --> Socket["sendmsg() to socket"]
        Queue --> Later["Process when connected"]
    end
    
    Socket --> |"Network"| RemoteSocket["Remote socket"]
    
    subgraph "Receiving Process"
        RemoteSocket --> RecvHandler["mca_btl_tcp_endpoint_recv_handler()"]
        RecvHandler --> RecvFrag["mca_btl_tcp_frag_recv()"]
        RecvFrag --> ProcessHeader["Process mca_btl_tcp_hdr_t"]
        ProcessHeader --> Callback["Call PML callback"]
    end
```

Sources: [opal/mca/btl/tcp/btl_tcp.c:302-331](), [opal/mca/btl/tcp/btl_tcp_endpoint.c:346-397](), [opal/mca/btl/tcp/btl_tcp_frag.c:104-164]()

## TCP BTL Implementation

The TCP BTL is a reference implementation of the BTL framework that uses standard TCP/IP sockets for communication.

### TCP BTL Component Structure

The TCP BTL component maintains global state and configuration for all TCP BTL modules:

TCP BTL Component and Module Structure

```mermaid
classDiagram
    class mca_btl_tcp_component_t {
        +mca_btl_base_component_3_0_0_t super
        +tcp_btls[] : mca_btl_tcp_module_t**
        +tcp_num_btls : uint32_t
        +tcp_addr_count : uint32_t
        +local_ifs : opal_list_t
        +tcp_if_include : char*
        +tcp_if_exclude : char*
        +tcp_free_list_num : int
        +tcp_free_list_max : int
        +tcp_free_list_inc : int
        +tcp_endpoint_cache : int
        +tcp_listen_sd : int
        +tcp6_listen_sd : int
        +tcp_listen_port : unsigned short
        +tcp_port_min : int
        +tcp_port_range : int
        +tcp_procs : opal_proc_table_t
        +tcp_lock : opal_mutex_t
        +tcp_events : opal_list_t
        +tcp_frag_eager : opal_free_list_t
        +tcp_frag_max : opal_free_list_t
        +tcp_frag_user : opal_free_list_t
        +tcp_enable_progress_thread : int
        +tcp_not_use_nodelay : int
    }
    
    class mca_btl_tcp_module_t {
        +mca_btl_base_module_t super
        +btl_index : uint32_t
        +tcp_ifkindex : uint16_t
        +tcp_ifaddr : struct sockaddr_storage
        +tcp_ifmask : uint32_t
        +tcp_endpoints : opal_list_t
        +tcp_endpoints_mutex : opal_mutex_t
        +tcp_error_cb : mca_btl_base_module_error_cb_fn_t
    }
    
    mca_btl_tcp_component_t "1" --> "*" mca_btl_tcp_module_t
```

Sources: [opal/mca/btl/tcp/btl_tcp.h:95-149](), [opal/mca/btl/tcp/btl_tcp.h:156-179](), [opal/mca/btl/tcp/btl_tcp_component.c:110-128]()

### TCP BTL Process Management

The TCP BTL manages remote processes via the `mca_btl_tcp_proc_t` structure:

TCP BTL Process and Endpoint Management

```mermaid
classDiagram
    class mca_btl_tcp_proc_t {
        +opal_list_item_t super
        +proc_opal : opal_proc_t*
        +proc_addrs : mca_btl_tcp_addr_t*
        +proc_addr_count : size_t
        +proc_endpoints : mca_btl_base_endpoint_t**
        +proc_endpoint_count : size_t
        +btl_index_to_endpoint : opal_hash_table_t
        +proc_lock : opal_mutex_t
    }
    
    class mca_btl_tcp_addr_t {
        +addr_union : union
        +addr_port : in_port_t
        +addr_ifkindex : int
        +addr_family : uint8_t
    }
    
    class mca_btl_tcp_endpoint_t {
        +opal_list_item_t super
        +endpoint_btl : mca_btl_tcp_module_t*
        +endpoint_proc : mca_btl_tcp_proc_t*
        +endpoint_addr : mca_btl_tcp_addr_t*
        +endpoint_sd : int
        +endpoint_sd_next : int
        +endpoint_state : mca_btl_tcp_state_t
        +endpoint_retries : uint32_t
        +endpoint_nbo : bool
        +endpoint_send_frag : mca_btl_tcp_frag_t*
        +endpoint_recv_frag : mca_btl_tcp_frag_t*
        +endpoint_frags : opal_list_t
        +endpoint_send_lock : opal_mutex_t
        +endpoint_recv_lock : opal_mutex_t
        +endpoint_send_event : opal_event_t
        +endpoint_recv_event : opal_event_t
    }
    
    class mca_btl_tcp_state_t {
        <<enumeration>>
        MCA_BTL_TCP_CONNECTING
        MCA_BTL_TCP_CONNECT_ACK
        MCA_BTL_TCP_CLOSED
        MCA_BTL_TCP_FAILED
        MCA_BTL_TCP_CONNECTED
    }
    
    mca_btl_tcp_proc_t "1" --> "*" mca_btl_tcp_addr_t
    mca_btl_tcp_proc_t "1" --> "*" mca_btl_tcp_endpoint_t
    mca_btl_tcp_endpoint_t --> mca_btl_tcp_state_t
```

Sources: [opal/mca/btl/tcp/btl_tcp_proc.h:54-73](), [opal/mca/btl/tcp/btl_tcp_addr.h:76-88](), [opal/mca/btl/tcp/btl_tcp_endpoint.h:77-117]()

### TCP BTL Fragment Management

The TCP BTL uses fragments to manage data transfers:

TCP BTL Fragment Structure

```mermaid
classDiagram
    class mca_btl_tcp_frag_t {
        +mca_btl_base_descriptor_t base
        +mca_btl_base_segment_t segments[2]
        +mca_btl_base_endpoint_t* endpoint
        +mca_btl_tcp_module_t* btl
        +mca_btl_tcp_hdr_t hdr
        +struct iovec iov[MCA_BTL_TCP_FRAG_IOVEC_NUMBER]
        +struct iovec* iov_ptr
        +uint32_t iov_cnt
        +uint32_t iov_idx
        +size_t size
        +opal_free_list_t* my_list
        +int rc
    }
    
    class mca_btl_tcp_hdr_t {
        +mca_btl_base_header_t base
        +uint8_t type
        +uint16_t count
        +uint32_t size
    }
    
    class mca_btl_tcp_hdr_type_t {
        <<enumeration>>
        MCA_BTL_TCP_HDR_TYPE_SEND
        MCA_BTL_TCP_HDR_TYPE_PUT
        MCA_BTL_TCP_HDR_TYPE_GET
        MCA_BTL_TCP_HDR_TYPE_FIN
    }
    
    class mca_btl_tcp_frag_eager_t {
        +mca_btl_tcp_frag_t super
        +char data[mca_btl_tcp_module.super.btl_eager_limit]
    }
    
    class mca_btl_tcp_frag_max_t {
        +mca_btl_tcp_frag_t super
        +char data[mca_btl_tcp_module.super.btl_max_send_size]
    }
    
    class mca_btl_tcp_frag_user_t {
        +mca_btl_tcp_frag_t super
    }
    
    mca_btl_tcp_frag_t --> mca_btl_tcp_hdr_t
    mca_btl_tcp_hdr_t --> mca_btl_tcp_hdr_type_t
    mca_btl_tcp_frag_t <|-- mca_btl_tcp_frag_eager_t
    mca_btl_tcp_frag_t <|-- mca_btl_tcp_frag_max_t
    mca_btl_tcp_frag_t <|-- mca_btl_tcp_frag_user_t
```

Sources: [opal/mca/btl/tcp/btl_tcp_frag.h:47-82](), [opal/mca/btl/tcp/btl_tcp_hdr.h:48-59]()

## Integration with Progress Engine

The BTL framework integrates with Open MPI's event-driven progress engine for efficient, non-blocking operations:

1. BTL components register event handlers for network activity
2. The progress engine calls these handlers when events occur
3. This allows communication to progress without blocking the application

For the TCP BTL, this involves socket event handlers for connection establishment, data sending, and data receiving.

BTL Progress Engine Integration

```mermaid
flowchart TD
    ProgressEngine["opal_event_base_t<br/>(mca_btl_tcp_event_base)"] --> |"opal_event_loop()"| EventDispatch["Event Dispatcher"]
    
    subgraph "TCP BTL Event Registration"
        ListenEvent["tcp_recv_event<br/>Accept connections"]
        IPv6Event["tcp6_recv_event<br/>Accept IPv6 connections"] 
        EndpointEvents["Per-endpoint events"]
    end
    
    EventDispatch --> ListenEvent
    EventDispatch --> IPv6Event
    EventDispatch --> EndpointEvents
    
    subgraph "Endpoint Event Handlers"
        RecvHandler["mca_btl_tcp_endpoint_recv_handler()<br/>OPAL_EV_READ | OPAL_EV_PERSIST"]
        SendHandler["mca_btl_tcp_endpoint_send_handler()<br/>OPAL_EV_WRITE | OPAL_EV_PERSIST"]
        AcceptHandler["mca_btl_tcp_component_accept_handler()<br/>New connection processing"]
    end
    
    ListenEvent --> AcceptHandler
    EndpointEvents --> RecvHandler
    EndpointEvents --> SendHandler
    
    subgraph "Socket State Changes"
        SocketRead["Socket readable"] --> |"triggers"| RecvHandler
        SocketWrite["Socket writable"] --> |"triggers"| SendHandler
        NewConn["New connection"] --> |"triggers"| AcceptHandler
    end
    
    RecvHandler --> |"mca_btl_tcp_frag_recv()"| FragProcess["Fragment Processing"]
    SendHandler --> |"mca_btl_tcp_frag_send()"| FragSend["Fragment Sending"]
```

Sources: [opal/mca/btl/tcp/btl_tcp_endpoint.c:320-339](), [opal/mca/btl/tcp/btl_tcp_component.c:199-201](), [opal/mca/btl/tcp/btl_tcp_frag.c:104-164]()

## Error Handling

The BTL framework provides error handling mechanisms through callback functions. When errors occur (e.g., connection failures), the BTL component calls these callbacks to notify higher layers, which can then take appropriate action.

The TCP BTL registers error callbacks during initialization and calls them when socket operations fail or connections are lost.

Sources: [opal/mca/btl/tcp/btl_tcp.c:63-69](), [opal/mca/btl/tcp/btl_tcp_endpoint.c:410-414]()

## Configuration Parameters

BTL components expose various configuration parameters that can be adjusted through the MCA parameter system. For the TCP BTL, these include:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `btl_tcp_if_include` | Comma-delimited list of interfaces to use | Empty (use all) |
| `btl_tcp_if_exclude` | Comma-delimited list of interfaces to exclude | "127.0.0.1/8,sppp" |
| `btl_tcp_free_list_num` | Number of pre-allocated send fragments | 8 |
| `btl_tcp_free_list_max` | Maximum number of send fragments | -1 (unlimited) |
| `btl_tcp_sndbuf` | TCP socket send buffer size | 0 (system default) |
| `btl_tcp_rcvbuf` | TCP socket receive buffer size | 0 (system default) |
| `btl_tcp_endpoint_cache` | Size of endpoint receive cache | 30K |

Sources: [opal/mca/btl/tcp/btl_tcp_component.c:229-315]()

## Summary

The BTL (Byte Transfer Layer) Framework provides a flexible, modular abstraction for different network protocols in Open MPI. It enables the higher-level PML to communicate over various network technologies through a consistent interface. The TCP BTL implementation serves as a reference implementation and provides reliable communication over TCP/IP networks.

By separating network-specific details from higher-level messaging semantics, the BTL Framework enables Open MPI to support a wide range of network technologies while providing a consistent interface to upper layers.

---

# Page: TCP BTL

# TCP BTL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contrib/build-mca-comps-outside-of-tree/autogen.sh](contrib/build-mca-comps-outside-of-tree/autogen.sh)
- [contrib/build-mca-comps-outside-of-tree/btl_tcp2.addr.h](contrib/build-mca-comps-outside-of-tree/btl_tcp2.addr.h)
- [contrib/build-mca-comps-outside-of-tree/btl_tcp2.c](contrib/build-mca-comps-outside-of-tree/btl_tcp2.c)
- [contrib/build-mca-comps-outside-of-tree/btl_tcp2.h](contrib/build-mca-comps-outside-of-tree/btl_tcp2.h)
- [contrib/build-mca-comps-outside-of-tree/btl_tcp2_addr.h](contrib/build-mca-comps-outside-of-tree/btl_tcp2_addr.h)
- [contrib/build-mca-comps-outside-of-tree/btl_tcp2_component.c](contrib/build-mca-comps-outside-of-tree/btl_tcp2_component.c)
- [contrib/build-mca-comps-outside-of-tree/btl_tcp2_endpoint.c](contrib/build-mca-comps-outside-of-tree/btl_tcp2_endpoint.c)
- [contrib/build-mca-comps-outside-of-tree/btl_tcp2_endpoint.h](contrib/build-mca-comps-outside-of-tree/btl_tcp2_endpoint.h)
- [contrib/build-mca-comps-outside-of-tree/btl_tcp2_frag.c](contrib/build-mca-comps-outside-of-tree/btl_tcp2_frag.c)
- [contrib/build-mca-comps-outside-of-tree/btl_tcp2_frag.h](contrib/build-mca-comps-outside-of-tree/btl_tcp2_frag.h)
- [contrib/build-mca-comps-outside-of-tree/btl_tcp2_proc.c](contrib/build-mca-comps-outside-of-tree/btl_tcp2_proc.c)
- [opal/mca/btl/tcp/btl_tcp.c](opal/mca/btl/tcp/btl_tcp.c)
- [opal/mca/btl/tcp/btl_tcp.h](opal/mca/btl/tcp/btl_tcp.h)
- [opal/mca/btl/tcp/btl_tcp_addr.h](opal/mca/btl/tcp/btl_tcp_addr.h)
- [opal/mca/btl/tcp/btl_tcp_component.c](opal/mca/btl/tcp/btl_tcp_component.c)
- [opal/mca/btl/tcp/btl_tcp_endpoint.c](opal/mca/btl/tcp/btl_tcp_endpoint.c)
- [opal/mca/btl/tcp/btl_tcp_endpoint.h](opal/mca/btl/tcp/btl_tcp_endpoint.h)
- [opal/mca/btl/tcp/btl_tcp_frag.c](opal/mca/btl/tcp/btl_tcp_frag.c)
- [opal/mca/btl/tcp/btl_tcp_frag.h](opal/mca/btl/tcp/btl_tcp_frag.h)
- [opal/mca/btl/tcp/btl_tcp_hdr.h](opal/mca/btl/tcp/btl_tcp_hdr.h)
- [opal/mca/btl/tcp/btl_tcp_proc.c](opal/mca/btl/tcp/btl_tcp_proc.c)
- [opal/mca/btl/tcp/btl_tcp_proc.h](opal/mca/btl/tcp/btl_tcp_proc.h)
- [opal/mca/btl/tcp/help-mpi-btl-tcp.txt](opal/mca/btl/tcp/help-mpi-btl-tcp.txt)
- [opal/util/malloc.c](opal/util/malloc.c)

</details>



The TCP BTL (Byte Transfer Layer) provides TCP socket-based communication for Open MPI point-to-point messaging. This document covers the architecture, components, and operational flow of the TCP transport implementation within the BTL framework.

For information about the broader BTL framework architecture, see [BTL Framework](#7.1). For other network transports, see [OFI/Libfabric Integration](#7.3) and [usNIC BTL](#7.4).

## Architecture Overview

The TCP BTL implements a modular design with distinct components handling initialization, process management, connection establishment, and message transmission. The architecture follows the standard BTL pattern while providing TCP-specific functionality for network interface discovery, connection management, and reliable data transfer.

```mermaid
graph TB
    subgraph "TCP BTL Architecture"
        Component["mca_btl_tcp_component_t<br/>Component Singleton"]
        Module["mca_btl_tcp_module_t<br/>Per-Interface Instance"]
        Proc["mca_btl_tcp_proc_t<br/>Per-Remote-Process"]
        Endpoint["mca_btl_tcp_endpoint_t<br/>Per-Connection"]
        Frag["mca_btl_tcp_frag_t<br/>Message Fragment"]
    end
    
    subgraph "Network Layer"
        Socket["TCP Socket"]
        Interface["Network Interface"]
    end
    
    subgraph "Upper Layers"
        PML["PML Layer"]
        BTLBase["BTL Base"]
    end
    
    PML --> BTLBase
    BTLBase --> Module
    Component --> Module
    Module --> Proc
    Proc --> Endpoint
    Endpoint --> Frag
    Endpoint --> Socket
    Module --> Interface
    
    Component -.-> Proc
```

Sources: [opal/mca/btl/tcp/btl_tcp.h:95-151](), [opal/mca/btl/tcp/btl_tcp.h:156-179]()

The TCP BTL operates through several key phases: component initialization, interface discovery, process creation, endpoint establishment, and message transmission. Each phase involves specific data structures and follows well-defined protocols.

```mermaid
graph LR
    subgraph "Initialization Flow"
        Init["mca_btl_tcp_component_init"]
        CreateInst["mca_btl_tcp_component_create_instances"]
        CreateBTL["mca_btl_tcp_create"]
        Listen["Socket Listen Setup"]
    end
    
    subgraph "Runtime Flow"
        AddProcs["mca_btl_tcp_add_procs"]
        CreateProc["mca_btl_tcp_proc_create"]
        CreateEndpoint["OBJ_NEW(mca_btl_tcp_endpoint_t)"]
        Connect["mca_btl_tcp_endpoint_start_connect"]
        Send["mca_btl_tcp_send"]
    end
    
    Init --> CreateInst
    CreateInst --> CreateBTL
    CreateBTL --> Listen
    
    AddProcs --> CreateProc
    CreateProc --> CreateEndpoint
    CreateEndpoint --> Connect
    Connect --> Send
```

Sources: [opal/mca/btl/tcp/btl_tcp_component.c:1066-1104](), [opal/mca/btl/tcp/btl_tcp.c:75-147]()

## Component and Module Management

The `mca_btl_tcp_component_t` serves as the global singleton managing TCP BTL configuration, interface discovery, and module instantiation. Each network interface gets its own `mca_btl_tcp_module_t` instance, enabling multi-rail communication and interface-specific configuration.

```mermaid
graph TB
    subgraph "Component Structure"
        TcpComp["mca_btl_tcp_component_t"]
        LocalIfs["local_ifs<br/>opal_list_t"]
        TcpBtls["tcp_btls[]<br/>mca_btl_tcp_module_t*"]
        TcpProcs["tcp_procs<br/>opal_proc_table_t"]
        Events["tcp_events<br/>opal_list_t"]
        FreeLists["Fragment Free Lists"]
    end
    
    subgraph "Module Structure"
        TcpModule["mca_btl_tcp_module_t"]
        BtlIndex["btl_index<br/>uint32_t"]
        IfKindex["tcp_ifkindex<br/>uint16_t"]
        IfAddr["tcp_ifaddr<br/>sockaddr_storage"]
        Endpoints["tcp_endpoints<br/>opal_list_t"]
    end
    
    TcpComp --> LocalIfs
    TcpComp --> TcpBtls
    TcpComp --> TcpProcs
    TcpComp --> Events
    TcpComp --> FreeLists
    
    TcpBtls --> TcpModule
    TcpModule --> BtlIndex
    TcpModule --> IfKindex
    TcpModule --> IfAddr
    TcpModule --> Endpoints
```

Sources: [opal/mca/btl/tcp/btl_tcp.h:95-148](), [opal/mca/btl/tcp/btl_tcp.h:156-179]()

Interface discovery occurs during component initialization through `mca_btl_tcp_component_create_instances()`, which enumerates available network interfaces, applies include/exclude filters, and creates BTL module instances for each usable interface.

```mermaid
graph LR
    subgraph "Interface Discovery"
        EnumIf["opal_ifbegin/<br/>opal_ifnext"]
        FilterIf["Include/Exclude<br/>Filtering"]
        CreateMod["mca_btl_tcp_create"]
        SetupListen["Listen Socket<br/>Setup"]
    end
    
    subgraph "Configuration"
        IfInclude["tcp_if_include<br/>Parameter"]
        IfExclude["tcp_if_exclude<br/>Parameter"]
        PortRange["Port Range<br/>Configuration"]
        Bandwidth["Interface<br/>Bandwidth"]
    end
    
    EnumIf --> FilterIf
    FilterIf --> CreateMod
    CreateMod --> SetupListen
    
    IfInclude --> FilterIf
    IfExclude --> FilterIf
    PortRange --> SetupListen
    Bandwidth --> CreateMod
```

Sources: [opal/mca/btl/tcp/btl_tcp_component.c:769-892](), [opal/mca/btl/tcp/btl_tcp_component.c:486-632]()

## Process and Endpoint Management

The `mca_btl_tcp_proc_t` structure represents a remote MPI process and manages the mapping between local and remote network interfaces. Each process maintains a collection of endpoints representing active TCP connections to different interfaces on the remote process.

```mermaid
graph TB
    subgraph "Process Management"
        ProcStruct["mca_btl_tcp_proc_t"]
        ProcOpal["proc_opal<br/>opal_proc_t*"]
        ProcAddrs["proc_addrs[]<br/>mca_btl_tcp_addr_t"]
        ProcEndpoints["proc_endpoints[]<br/>mca_btl_base_endpoint_t*"]
        BtlHash["btl_index_to_endpoint<br/>opal_hash_table_t"]
    end
    
    subgraph "Interface Matching"
        LocalList["Local Interface List"]
        RemoteList["Remote Interface List"]
        Reachable["Reachability Matrix"]
        BipartiteGraph["Bipartite Assignment<br/>opal_bp_graph_t"]
        Assignment["Interface Pairing"]
    end
    
    ProcStruct --> ProcOpal
    ProcStruct --> ProcAddrs
    ProcStruct --> ProcEndpoints
    ProcStruct --> BtlHash
    
    LocalList --> Reachable
    RemoteList --> Reachable
    Reachable --> BipartiteGraph
    BipartiteGraph --> Assignment
    Assignment --> BtlHash
```

Sources: [opal/mca/btl/tcp/btl_tcp_proc.h:39-65](), [opal/mca/btl/tcp/btl_tcp_proc.c:141-285]()

Interface matching uses a sophisticated bipartite graph algorithm to optimally pair local and remote network interfaces. The `mca_btl_tcp_proc_create_interface_graph()` function constructs a weighted graph where vertices represent interfaces and edge weights represent connection quality based on reachability metrics.

```mermaid
graph LR
    subgraph "Bipartite Matching Algorithm"
        ModexRecv["OPAL_MODEX_RECV<br/>Remote Addresses"]
        GraphCreate["opal_bp_graph_create"]
        ReachCalc["opal_reachable.reachable"]
        AddVertices["Add Local/Remote<br/>Vertices"]
        AddEdges["Add Weighted<br/>Edges"]
        Solve["opal_bp_graph_solve_<br/>bipartite_assignment"]
        StoreMatch["Store Interface<br/>Mappings"]
    end
    
    ModexRecv --> GraphCreate
    GraphCreate --> ReachCalc
    ReachCalc --> AddVertices
    AddVertices --> AddEdges
    AddEdges --> Solve
    Solve --> StoreMatch
```

Sources: [opal/mca/btl/tcp/btl_tcp_proc.c:328-357](), [opal/mca/btl/tcp/btl_tcp_proc.c:141-285]()

## Connection Establishment

TCP connections are established lazily when the first message needs to be sent to a remote endpoint. The connection process involves socket creation, address binding, connection establishment, and handshake protocol completion.

```mermaid
graph TB
    subgraph "Connection State Machine"
        Closed["MCA_BTL_TCP_CLOSED"]
        Connecting["MCA_BTL_TCP_CONNECTING"]
        ConnectAck["MCA_BTL_TCP_CONNECT_ACK"]
        Connected["MCA_BTL_TCP_CONNECTED"]
        Failed["MCA_BTL_TCP_FAILED"]
    end
    
    subgraph "Connection Events"
        StartConnect["mca_btl_tcp_endpoint_start_connect"]
        SendHandshake["Send Magic ID + GUID"]
        RecvHandshake["Receive Handshake"]
        SetupEvents["Setup Event Handlers"]
        CloseEndpoint["mca_btl_tcp_endpoint_close"]
    end
    
    Closed --> |"First Send"| Connecting
    Connecting --> |"connect() success"| ConnectAck
    ConnectAck --> |"Handshake complete"| Connected
    Connecting --> |"Error"| Failed
    ConnectAck --> |"Error"| Failed
    Connected --> |"Error/Close"| Closed
    
    StartConnect --> Connecting
    SendHandshake --> ConnectAck
    RecvHandshake --> Connected
    SetupEvents --> Connected
    CloseEndpoint --> Closed
```

Sources: [opal/mca/btl/tcp/btl_tcp_endpoint.h:36-42](), [opal/mca/btl/tcp/btl_tcp_endpoint.c:120-121]()

The handshake protocol ensures connection authenticity by exchanging a magic string and process GUID. Both sides verify the peer identity before considering the connection established.

```mermaid
graph LR
    subgraph "Handshake Protocol"
        CreateSocket["socket() + connect()"]
        SendMagic["Send Magic String<br/>+ Process GUID"]
        RecvMagic["Receive Magic String<br/>+ Process GUID"]
        VerifyPeer["Verify Peer Identity"]
        SetupEvents["Setup Send/Recv<br/>Event Handlers"]
        ReadyComm["Ready for<br/>Communication"]
    end
    
    CreateSocket --> SendMagic
    SendMagic --> RecvMagic
    RecvMagic --> VerifyPeer
    VerifyPeer --> SetupEvents
    SetupEvents --> ReadyComm
```

Sources: [opal/mca/btl/tcp/btl_tcp_endpoint.c:420-437](), [opal/mca/btl/tcp/btl_tcp_endpoint.c:630-697]()

## Message Transmission

Message transmission in TCP BTL uses a fragment-based approach where messages are broken into `mca_btl_tcp_frag_t` structures. Each fragment contains headers, payload data, and I/O vector arrays for efficient scatter-gather operations.

```mermaid
graph TB
    subgraph "Fragment Structure"
        FragBase["mca_btl_base_descriptor_t<br/>base"]
        FragSegs["segments[2]<br/>mca_btl_base_segment_t"]
        FragHdr["hdr<br/>mca_btl_tcp_hdr_t"]
        FragIov["iov[]<br/>struct iovec"]
        FragEndpoint["endpoint<br/>mca_btl_base_endpoint_t*"]
    end
    
    subgraph "Fragment Types"
        Eager["Eager Fragment<br/>Small Messages"]
        Max["Max Fragment<br/>Large Messages"] 
        User["User Fragment<br/>RDMA Operations"]
    end
    
    subgraph "Send Process"
        PrepFrag["Prepare Fragment"]
        SetupIov["Setup I/O Vectors"]
        SendMsg["sendmsg()"]
        UpdateIov["Update I/O State"]
        Complete["Fragment Complete"]
    end
    
    FragBase --> FragSegs
    FragBase --> FragHdr
    FragBase --> FragIov
    FragBase --> FragEndpoint
    
    Eager --> PrepFrag
    Max --> PrepFrag
    User --> PrepFrag
    
    PrepFrag --> SetupIov
    SetupIov --> SendMsg
    SendMsg --> UpdateIov
    UpdateIov --> Complete
```

Sources: [opal/mca/btl/tcp/btl_tcp_frag.h:47-67](), [opal/mca/btl/tcp/btl_tcp_frag.c:104-164]()

The send operation uses `sendmsg()` with I/O vectors to minimize memory copies and system calls. The `mca_btl_tcp_frag_send()` function handles partial sends by updating vector pointers and lengths appropriately.

```mermaid
graph LR
    subgraph "Send Flow"
        Send["mca_btl_tcp_send"]
        PrepHdr["Prepare TCP Header"]
        SetupIovec["Setup I/O Vectors"]
        EndpointSend["mca_btl_tcp_endpoint_send"]
        FragSend["mca_btl_tcp_frag_send"]
        Sendmsg["sendmsg() syscall"]
        UpdateVec["Update Vector State"]
        Callback["Completion Callback"]
    end
    
    Send --> PrepHdr
    PrepHdr --> SetupIovec
    SetupIovec --> EndpointSend
    EndpointSend --> FragSend
    FragSend --> Sendmsg
    Sendmsg --> UpdateVec
    UpdateVec --> Callback
```

Sources: [opal/mca/btl/tcp/btl_tcp.c:302-331](), [opal/mca/btl/tcp/btl_tcp_endpoint.c:346-397]()

Receive operations follow a similar pattern using `readv()` with I/O vectors. The TCP BTL implements an optional endpoint cache to reduce system calls by batching multiple small reads.

## Configuration and Parameters

The TCP BTL supports extensive configuration through MCA parameters controlling interface selection, port ranges, buffer sizes, and performance tuning options.

| Parameter | Default | Description |
|-----------|---------|-------------|
| `btl_tcp_if_include` | "" | Comma-separated list of interfaces to include |
| `btl_tcp_if_exclude` | "127.0.0.1/8,sppp" | Comma-separated list of interfaces to exclude |
| `btl_tcp_port_min_v4` | 1024 | Minimum IPv4 port number |
| `btl_tcp_port_range_v4` | 64511 | IPv4 port range size |
| `btl_tcp_sndbuf` | 0 | Socket send buffer size (0 = system default) |
| `btl_tcp_rcvbuf` | 0 | Socket receive buffer size (0 = system default) |
| `btl_tcp_endpoint_cache` | 30KB | Per-endpoint receive cache size |
| `btl_tcp_use_nagle` | 0 | Enable/disable Nagle's algorithm |

Sources: [opal/mca/btl/tcp/btl_tcp_component.c:232-315]()

The component registration process occurs in `mca_btl_tcp_component_register()`, which sets up all configuration parameters and validates their values. Port range validation ensures that configured port ranges fall within valid TCP port boundaries.

```mermaid
graph TB
    subgraph "Configuration Flow"
        Register["mca_btl_tcp_component_register"]
        Verify["mca_btl_tcp_component_verify"]
        Open["mca_btl_tcp_component_open"]
        Init["mca_btl_tcp_component_init"]
    end
    
    subgraph "Parameter Categories"
        Interface["Interface Selection<br/>include/exclude"]
        Network["Network Settings<br/>ports/buffers"]
        Performance["Performance Tuning<br/>cache/nagle"]
        Threading["Threading Options<br/>progress_thread"]
    end
    
    Register --> Verify
    Verify --> Open
    Open --> Init
    
    Interface --> Register
    Network --> Register
    Performance --> Register
    Threading --> Register
```

Sources: [opal/mca/btl/tcp/btl_tcp_component.c:225-350](), [opal/mca/btl/tcp/btl_tcp_component.c:352-398]()

---

# Page: OFI/Libfabric Integration

# OFI/Libfabric Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/opal_check_ofi.m4](config/opal_check_ofi.m4)
- [ompi/mca/mtl/ofi/Makefile.am](ompi/mca/mtl/ofi/Makefile.am)
- [ompi/mca/mtl/ofi/configure.m4](ompi/mca/mtl/ofi/configure.m4)
- [ompi/mca/mtl/ofi/help-mtl-ofi.txt](ompi/mca/mtl/ofi/help-mtl-ofi.txt)
- [ompi/mca/mtl/ofi/mtl_ofi.c](ompi/mca/mtl/ofi/mtl_ofi.c)
- [ompi/mca/mtl/ofi/mtl_ofi.h](ompi/mca/mtl/ofi/mtl_ofi.h)
- [ompi/mca/mtl/ofi/mtl_ofi_compat.h](ompi/mca/mtl/ofi/mtl_ofi_compat.h)
- [ompi/mca/mtl/ofi/mtl_ofi_component.c](ompi/mca/mtl/ofi/mtl_ofi_component.c)
- [ompi/mca/mtl/ofi/mtl_ofi_endpoint.c](ompi/mca/mtl/ofi/mtl_ofi_endpoint.c)
- [ompi/mca/mtl/ofi/mtl_ofi_endpoint.h](ompi/mca/mtl/ofi/mtl_ofi_endpoint.h)
- [ompi/mca/mtl/ofi/mtl_ofi_improbe_opt.pm](ompi/mca/mtl/ofi/mtl_ofi_improbe_opt.pm)
- [ompi/mca/mtl/ofi/mtl_ofi_iprobe_opt.pm](ompi/mca/mtl/ofi/mtl_ofi_iprobe_opt.pm)
- [ompi/mca/mtl/ofi/mtl_ofi_irecv_opt.pm](ompi/mca/mtl/ofi/mtl_ofi_irecv_opt.pm)
- [ompi/mca/mtl/ofi/mtl_ofi_isend_opt.pm](ompi/mca/mtl/ofi/mtl_ofi_isend_opt.pm)
- [ompi/mca/mtl/ofi/mtl_ofi_mr.c](ompi/mca/mtl/ofi/mtl_ofi_mr.c)
- [ompi/mca/mtl/ofi/mtl_ofi_opt.h](ompi/mca/mtl/ofi/mtl_ofi_opt.h)
- [ompi/mca/mtl/ofi/mtl_ofi_request.h](ompi/mca/mtl/ofi/mtl_ofi_request.h)
- [ompi/mca/mtl/ofi/mtl_ofi_types.h](ompi/mca/mtl/ofi/mtl_ofi_types.h)
- [ompi/mca/osc/ucx/configure.m4](ompi/mca/osc/ucx/configure.m4)
- [ompi/mca/pml/ucx/configure.m4](ompi/mca/pml/ucx/configure.m4)
- [opal/mca/btl/ofi/Makefile.am](opal/mca/btl/ofi/Makefile.am)
- [opal/mca/btl/ofi/btl_ofi.h](opal/mca/btl/ofi/btl_ofi.h)
- [opal/mca/btl/ofi/btl_ofi_atomics.c](opal/mca/btl/ofi/btl_ofi_atomics.c)
- [opal/mca/btl/ofi/btl_ofi_component.c](opal/mca/btl/ofi/btl_ofi_component.c)
- [opal/mca/btl/ofi/btl_ofi_context.c](opal/mca/btl/ofi/btl_ofi_context.c)
- [opal/mca/btl/ofi/btl_ofi_endpoint.c](opal/mca/btl/ofi/btl_ofi_endpoint.c)
- [opal/mca/btl/ofi/btl_ofi_endpoint.h](opal/mca/btl/ofi/btl_ofi_endpoint.h)
- [opal/mca/btl/ofi/btl_ofi_frag.c](opal/mca/btl/ofi/btl_ofi_frag.c)
- [opal/mca/btl/ofi/btl_ofi_frag.h](opal/mca/btl/ofi/btl_ofi_frag.h)
- [opal/mca/btl/ofi/btl_ofi_module.c](opal/mca/btl/ofi/btl_ofi_module.c)
- [opal/mca/btl/ofi/btl_ofi_rdma.c](opal/mca/btl/ofi/btl_ofi_rdma.c)
- [opal/mca/btl/ofi/btl_ofi_rdma.h](opal/mca/btl/ofi/btl_ofi_rdma.h)
- [opal/mca/btl/ofi/configure.m4](opal/mca/btl/ofi/configure.m4)
- [opal/mca/btl/usnic/Makefile.am](opal/mca/btl/usnic/Makefile.am)
- [opal/mca/btl/usnic/configure.m4](opal/mca/btl/usnic/configure.m4)
- [opal/mca/common/ofi/Makefile.am](opal/mca/common/ofi/Makefile.am)
- [opal/mca/common/ofi/common_ofi.c](opal/mca/common/ofi/common_ofi.c)
- [opal/mca/common/ofi/common_ofi.h](opal/mca/common/ofi/common_ofi.h)
- [opal/mca/common/ofi/configure.m4](opal/mca/common/ofi/configure.m4)
- [opal/mca/common/ofi/help-common-ofi.txt](opal/mca/common/ofi/help-common-ofi.txt)
- [opal/mca/common/ofi/owner.txt](opal/mca/common/ofi/owner.txt)

</details>



## Purpose and Scope

This document covers Open MPI's integration with OpenFabrics Interface (OFI) and the Libfabric library, which provides high-performance networking support for modern interconnect technologies. The OFI integration spans multiple layers of Open MPI's architecture, including Message Transport Layer (MTL) components for MPI point-to-point operations and Byte Transfer Layer (BTL) components for one-sided operations.

For information about other network transport implementations, see [Network Transport Layers](#7). For details about the broader MPI communication systems, see [Communication Systems](#5).

## Architecture Overview

The OFI/Libfabric integration in Open MPI consists of several interconnected components that work together to provide high-performance networking capabilities across different fabric types.

### OFI Integration Architecture

```mermaid
graph TB
    subgraph "MPI Layer"
        MPI_PTP["MPI Point-to-Point<br/>MPI_Send/Recv"]
        MPI_RMA["MPI One-Sided<br/>MPI_Put/Get"]
        MPI_COLL["MPI Collectives"]
    end
    
    subgraph "Transport Selection"
        MTL_OFI["MTL OFI<br/>mca_mtl_ofi_module_t"]
        BTL_OFI["BTL OFI<br/>mca_btl_ofi_module_t"]
        BTL_USNIC["BTL usNIC<br/>Cisco usNIC"]
    end
    
    subgraph "Common OFI Infrastructure"
        COMMON_OFI["Common OFI<br/>opal_common_ofi"]
        PROVIDER_SELECT["Provider Selection<br/>opal_common_ofi_select_provider"]
        MEM_MONITOR["Memory Monitor<br/>opal_common_ofi_export_memory_monitor"]
    end
    
    subgraph "Libfabric API"
        FI_FABRIC["fi_fabric<br/>Fabric Domain"]
        FI_ENDPOINT["fi_endpoint<br/>Communication Endpoints"]
        FI_CQ["fi_cq<br/>Completion Queues"]
        FI_AV["fi_av<br/>Address Vectors"]
        FI_MR["fi_mr<br/>Memory Registration"]
    end
    
    subgraph "OFI Providers"
        EFA["EFA Provider<br/>AWS Elastic Fabric"]
        VERBS["Verbs Provider<br/>InfiniBand/RoCE"]
        TCP["TCP Provider<br/>Sockets"]
        USNIC["usNIC Provider<br/>Cisco usNIC"]
    end
    
    MPI_PTP --> MTL_OFI
    MPI_RMA --> BTL_OFI
    MPI_COLL --> MTL_OFI
    
    MTL_OFI --> COMMON_OFI
    BTL_OFI --> COMMON_OFI
    BTL_USNIC --> COMMON_OFI
    
    COMMON_OFI --> FI_FABRIC
    PROVIDER_SELECT --> FI_FABRIC
    MEM_MONITOR --> FI_MR
    
    FI_FABRIC --> EFA
    FI_FABRIC --> VERBS
    FI_FABRIC --> TCP
    FI_FABRIC --> USNIC
    
    FI_ENDPOINT --> FI_CQ
    FI_ENDPOINT --> FI_AV
```

Sources: [ompi/mca/mtl/ofi/mtl_ofi_component.c:95-118](), [opal/mca/btl/ofi/btl_ofi_component.c:150-175](), [opal/mca/common/ofi/common_ofi.c:29-45]()

### Component Relationships

```mermaid
graph LR
    subgraph "MTL OFI Components"
        MTL_COMP["mca_mtl_ofi_component_t<br/>Component Interface"]
        MTL_MOD["mca_mtl_ofi_module_t<br/>Module Instance"]
        MTL_ENDPOINT["mca_mtl_ofi_endpoint_t<br/>Peer Endpoints"]
        MTL_REQUEST["ompi_mtl_ofi_request_t<br/>Message Requests"]
    end
    
    subgraph "BTL OFI Components"
        BTL_COMP["mca_btl_ofi_component_t<br/>Component Interface"]
        BTL_MOD["mca_btl_ofi_module_t<br/>Module Instance"]
        BTL_CONTEXT["mca_btl_ofi_context_t<br/>Communication Context"]
        BTL_REG["mca_btl_ofi_reg_t<br/>Memory Registration"]
    end
    
    subgraph "OFI Context Management"
        OFI_CONTEXT["mca_mtl_ofi_context_t<br/>OFI Context"]
        SEP["Scalable Endpoints<br/>ompi_mtl_ofi.sep"]
        THREAD_CTX["Thread Context<br/>ompi_mtl_ofi_per_thread_ctx"]
    end
    
    MTL_COMP --> MTL_MOD
    MTL_MOD --> MTL_ENDPOINT
    MTL_MOD --> MTL_REQUEST
    MTL_MOD --> OFI_CONTEXT
    
    BTL_COMP --> BTL_MOD
    BTL_MOD --> BTL_CONTEXT
    BTL_MOD --> BTL_REG
    
    OFI_CONTEXT --> SEP
    OFI_CONTEXT --> THREAD_CTX
```

Sources: [ompi/mca/mtl/ofi/mtl_ofi_types.h:115-118](), [opal/mca/btl/ofi/btl_ofi.h:108-143](), [ompi/mca/mtl/ofi/mtl_ofi_types.h:29-39]()

## MTL OFI Implementation

The MTL (Message Transport Layer) OFI component provides the primary interface for MPI point-to-point communication operations using Libfabric's tagged messaging capabilities.

### MTL OFI Module Structure

The `mca_mtl_ofi_module_t` serves as the main module structure containing OFI fabric resources and configuration parameters. Key components include fabric domain management, endpoint configuration, and tag matching optimization.

```mermaid
graph TB
    subgraph "MTL OFI Module"
        MODULE["mca_mtl_ofi_module_t<br/>ompi_mtl_ofi"]
        FABRIC["fid_fabric *fabric<br/>Fabric Domain"]
        DOMAIN["fid_domain *domain<br/>Access Domain"]
        AV["fid_av *av<br/>Address Vector"]
        SEP["fid_ep *sep<br/>Scalable Endpoint"]
    end
    
    subgraph "Context Management"
        CONTEXTS["mca_mtl_ofi_context_t *ofi_ctxt<br/>Communication Contexts"]
        TX_EP["fid_ep *tx_ep<br/>Transmit Context"]
        RX_EP["fid_ep *rx_ep<br/>Receive Context"]
        CQ["fid_cq *cq<br/>Completion Queue"]
    end
    
    subgraph "Tag Configuration"
        TAG_MODE["ofi_tag_mode<br/>Tag Bit Distribution"]
        CQ_DATA["fi_cq_data<br/>Remote CQ Data Support"]
        TAG_MASKS["Tag Masks<br/>source_rank_tag_mask"]
    end
    
    MODULE --> FABRIC
    MODULE --> DOMAIN
    MODULE --> AV
    MODULE --> SEP
    MODULE --> CONTEXTS
    MODULE --> TAG_MODE
    
    CONTEXTS --> TX_EP
    CONTEXTS --> RX_EP
    CONTEXTS --> CQ
    
    TAG_MODE --> CQ_DATA
    TAG_MODE --> TAG_MASKS
```

Sources: [ompi/mca/mtl/ofi/mtl_ofi_types.h:41-111](), [ompi/mca/mtl/ofi/mtl_ofi_component.c:95-118]()

### Tag Matching and Message Distribution

The MTL OFI implementation uses sophisticated tag matching schemes to encode MPI communicator ID, source rank, and message tag information within OFI tag bits.

```mermaid
graph LR
    subgraph "Tag Mode Selection"
        AUTO["MTL_OFI_TAG_AUTO<br/>Automatic Selection"]
        FULL["MTL_OFI_TAG_FULL<br/>FI_REMOTE_CQ_DATA"]
        TAG1["MTL_OFI_TAG_1<br/>Fallback Mode"]
        TAG2["MTL_OFI_TAG_2<br/>Extended CID"]
    end
    
    subgraph "Tag Bit Distribution"
        CID_BITS["Communicator ID<br/>MTL_OFI_CID_BIT_COUNT"]
        SRC_BITS["Source Rank<br/>MTL_OFI_SOURCE_BIT_COUNT"]
        TAG_BITS["MPI Tag<br/>MTL_OFI_TAG_BIT_COUNT"]
        PROTO_BITS["Protocol Bits<br/>MTL_OFI_PROTO_BIT_COUNT"]
    end
    
    subgraph "Tag Creation Functions"
        SEND_TAG["mtl_ofi_create_send_tag<br/>Create Send Tag"]
        RECV_TAG["mtl_ofi_create_recv_tag<br/>Create Receive Tag"]
        CQD_TAG["mtl_ofi_create_send_tag_CQD<br/>CQ Data Mode"]
    end
    
    AUTO --> FULL
    AUTO --> TAG1
    FULL --> CQD_TAG
    TAG1 --> SEND_TAG
    TAG2 --> RECV_TAG
    
    SEND_TAG --> CID_BITS
    SEND_TAG --> SRC_BITS
    SEND_TAG --> TAG_BITS
    SEND_TAG --> PROTO_BITS
```

Sources: [ompi/mca/mtl/ofi/mtl_ofi_types.h:148-276](), [ompi/mca/mtl/ofi/mtl_ofi_component.c:377-419]()

## BTL OFI Implementation

The BTL (Byte Transfer Layer) OFI component provides low-level RDMA operations and is optimized for one-sided communication patterns used in MPI RMA operations.

### BTL OFI Module Architecture

```mermaid
graph TB
    subgraph "BTL OFI Module"
        BTL_MODULE["mca_btl_ofi_module_t<br/>BTL Module"]
        FABRIC_INFO["fi_info *fabric_info<br/>Provider Information"]
        BTL_FABRIC["fid_fabric *fabric<br/>Fabric Domain"]
        BTL_DOMAIN["fid_domain *domain<br/>Access Domain"]
        BTL_ENDPOINT["fid_ep *ofi_endpoint<br/>Communication Endpoint"]
        BTL_AV["fid_av *av<br/>Address Vector"]
    end
    
    subgraph "Context Management"
        NUM_CONTEXTS["num_contexts<br/>Context Count"]
        BTL_CONTEXTS["mca_btl_ofi_context_t *contexts<br/>Context Array"]
        TX_CTX["fid_ep *tx_ctx<br/>Transmit Context"]
        RX_CTX["fid_ep *rx_ctx<br/>Receive Context"]
        BTL_CQ["fid_cq *cq<br/>Completion Queue"]
    end
    
    subgraph "Memory Management"
        RCACHE["mca_rcache_base_module_t *rcache<br/>Registration Cache"]
        USE_VIRT_ADDR["use_virt_addr<br/>Virtual Address Support"]
        USE_MR_BIND["use_fi_mr_bind<br/>MR Binding Support"]
    end
    
    BTL_MODULE --> FABRIC_INFO
    BTL_MODULE --> BTL_FABRIC
    BTL_MODULE --> BTL_DOMAIN
    BTL_MODULE --> BTL_ENDPOINT
    BTL_MODULE --> BTL_AV
    BTL_MODULE --> NUM_CONTEXTS
    BTL_MODULE --> RCACHE
    
    NUM_CONTEXTS --> BTL_CONTEXTS
    BTL_CONTEXTS --> TX_CTX
    BTL_CONTEXTS --> RX_CTX
    BTL_CONTEXTS --> BTL_CQ
    
    RCACHE --> USE_VIRT_ADDR
    RCACHE --> USE_MR_BIND
```

Sources: [opal/mca/btl/ofi/btl_ofi.h:108-143](), [opal/mca/btl/ofi/btl_ofi_component.c:496-583]()

### Memory Registration Flow

```mermaid
graph LR
    subgraph "Registration Request"
        REG_REQ["mca_btl_ofi_register_mem<br/>Registration Request"]
        BASE_ADDR["void *base<br/>Memory Base Address"]
        SIZE["size_t size<br/>Memory Size"]
        FLAGS["uint32_t flags<br/>Access Flags"]
    end
    
    subgraph "Cache Check"
        RCACHE_CHECK["rcache->rcache_register<br/>Cache Lookup"]
        CACHE_HIT["Cache Hit<br/>Return Existing"]
        CACHE_MISS["Cache Miss<br/>New Registration"]
    end
    
    subgraph "OFI Registration"
        FI_MR_REGATTR["fi_mr_regattr<br/>Register with OFI"]
        MR_ATTR["fi_mr_attr<br/>Registration Attributes"]
        HMEM_CHECK["Device Memory Check<br/>opal_accelerator.check_addr"]
    end
    
    subgraph "Registration Result"
        OFI_REG["mca_btl_ofi_reg_t<br/>Registration Object"]
        MR_KEY["fi_mr_key<br/>Remote Key"]
        MR_DESC["fi_mr_desc<br/>Local Descriptor"]
    end
    
    REG_REQ --> BASE_ADDR
    REG_REQ --> SIZE
    REG_REQ --> FLAGS
    REG_REQ --> RCACHE_CHECK
    
    RCACHE_CHECK --> CACHE_HIT
    RCACHE_CHECK --> CACHE_MISS
    
    CACHE_MISS --> FI_MR_REGATTR
    FI_MR_REGATTR --> MR_ATTR
    FI_MR_REGATTR --> HMEM_CHECK
    
    FI_MR_REGATTR --> OFI_REG
    OFI_REG --> MR_KEY
    OFI_REG --> MR_DESC
```

Sources: [opal/mca/btl/ofi/btl_ofi_module.c:205-251](), [opal/mca/btl/ofi/btl_ofi_module.c:253-331]()

## Common OFI Infrastructure

The common OFI infrastructure provides shared functionality across all OFI-based components, including provider selection, memory monitoring, and configuration management.

### Provider Selection Process

```mermaid
graph TB
    subgraph "Provider Discovery"
        FI_GETINFO["fi_getinfo<br/>Query Providers"]
        HINTS["fi_info hints<br/>Capability Requirements"]
        PROVIDER_LIST["struct fi_info *providers<br/>Provider List"]
    end
    
    subgraph "Provider Filtering"
        INCLUDE_LIST["include_list<br/>Included Providers"]
        EXCLUDE_LIST["exclude_list<br/>Excluded Providers"]
        VALIDATE["validate_info<br/>Capability Validation"]
    end
    
    subgraph "Locality Selection"
        SELECT_PROVIDER["opal_common_ofi_select_provider<br/>Locality-based Selection"]
        HWLOC_DISTANCE["Hardware Distance<br/>hwloc topology"]
        NUMA_AFFINITY["NUMA Affinity<br/>Process Binding"]
        DEVICE_DISTANCE["Device Distance<br/>PMIx device info"]
    end
    
    subgraph "Selected Provider"
        FINAL_PROVIDER["Selected Provider<br/>struct fi_info *"]
        FABRIC_NAME["fabric_attr->prov_name<br/>Provider Name"]
        DOMAIN_NAME["domain_attr->name<br/>Domain Name"]
    end
    
    FI_GETINFO --> HINTS
    FI_GETINFO --> PROVIDER_LIST
    
    PROVIDER_LIST --> INCLUDE_LIST
    PROVIDER_LIST --> EXCLUDE_LIST
    PROVIDER_LIST --> VALIDATE
    
    VALIDATE --> SELECT_PROVIDER
    SELECT_PROVIDER --> HWLOC_DISTANCE
    SELECT_PROVIDER --> NUMA_AFFINITY
    SELECT_PROVIDER --> DEVICE_DISTANCE
    
    SELECT_PROVIDER --> FINAL_PROVIDER
    FINAL_PROVIDER --> FABRIC_NAME
    FINAL_PROVIDER --> DOMAIN_NAME
```

Sources: [opal/mca/common/ofi/common_ofi.c:711-793](), [ompi/mca/mtl/ofi/mtl_ofi_component.c:316-374](), [opal/mca/btl/ofi/btl_ofi_component.c:264-461]()

### Memory Monitor Integration

The common OFI infrastructure integrates with Open MPI's memory monitoring system to provide efficient memory registration cache invalidation.

```mermaid
graph LR
    subgraph "Memory Monitor Setup"
        EXPORT_MONITOR["opal_common_ofi_export_memory_monitor<br/>Export Monitor"]
        MEM_HOOKS["opal_mem_hooks<br/>Memory Hook Framework"]
        FI_IMPORT["fi_import_fid<br/>Import Monitor to Libfabric"]
    end
    
    subgraph "Monitor Operations"
        MEM_RELEASE["opal_common_ofi_mem_release_cb<br/>Release Callback"]
        FI_NOTIFY["monitor->import_ops->notify<br/>Notify Libfabric"]
        CACHE_INVALIDATE["Cache Invalidation<br/>MR Cache Update"]
    end
    
    subgraph "Registration Cache"
        MR_CACHE["mr_cache<br/>Libfabric MR Cache"]
        CACHE_ENTRY["Cache Entry<br/>Memory Registration"]
        VALIDITY_CHECK["valid<br/>Registration Validity"]
    end
    
    EXPORT_MONITOR --> MEM_HOOKS
    EXPORT_MONITOR --> FI_IMPORT
    
    MEM_HOOKS --> MEM_RELEASE
    MEM_RELEASE --> FI_NOTIFY
    FI_NOTIFY --> CACHE_INVALIDATE
    
    CACHE_INVALIDATE --> MR_CACHE
    MR_CACHE --> CACHE_ENTRY
    CACHE_ENTRY --> VALIDITY_CHECK
```

Sources: [opal/mca/common/ofi/common_ofi.c:132-220](), [opal/mca/common/ofi/common_ofi.c:64-130]()

## Threading and Scalability

The OFI integration provides advanced threading support through scalable endpoints and context management to optimize performance in multi-threaded environments.

### Scalable Endpoint Architecture

```mermaid
graph TB
    subgraph "Scalable Endpoint Setup"
        SEP_ENABLE["enable_sep<br/>SEP Feature Flag"]
        FI_SCALABLE_EP["fi_scalable_ep<br/>Create SEP"]
        CTX_COUNT["num_ofi_contexts<br/>Context Count"]
    end
    
    subgraph "Context Creation"
        TX_CONTEXT["fi_tx_context<br/>Transmit Context"]
        RX_CONTEXT["fi_rx_context<br/>Receive Context"]
        CONTEXT_CQ["fi_cq_open<br/>Context CQ"]
        BIND_CQ["fi_ep_bind<br/>Bind CQ to Context"]
    end
    
    subgraph "Thread Mapping"
        THREAD_GROUPING["thread_grouping<br/>Thread Grouping Feature"]
        COMM_TO_CONTEXT["comm_to_context<br/>Communicator to Context Map"]
        THREAD_CONTEXT["ompi_mtl_ofi_per_thread_ctx<br/>Per-thread Context"]
    end
    
    subgraph "Context Selection"
        MAP_COMM_CTX["ompi_mtl_ofi_map_comm_to_ctxt<br/>Map Comm to Context"]
        SET_THREAD_CTX["set_thread_context<br/>Set Thread Context"]
        GET_THREAD_CTX["get_thread_context<br/>Get Thread Context"]
    end
    
    SEP_ENABLE --> FI_SCALABLE_EP
    FI_SCALABLE_EP --> CTX_COUNT
    CTX_COUNT --> TX_CONTEXT
    CTX_COUNT --> RX_CONTEXT
    
    TX_CONTEXT --> CONTEXT_CQ
    RX_CONTEXT --> CONTEXT_CQ
    CONTEXT_CQ --> BIND_CQ
    
    THREAD_GROUPING --> COMM_TO_CONTEXT
    COMM_TO_CONTEXT --> THREAD_CONTEXT
    
    THREAD_CONTEXT --> MAP_COMM_CTX
    MAP_COMM_CTX --> SET_THREAD_CTX
    MAP_COMM_CTX --> GET_THREAD_CTX
```

Sources: [ompi/mca/mtl/ofi/mtl_ofi_component.c:444-497](), [ompi/mca/mtl/ofi/mtl_ofi.h:108-125](), [ompi/mca/mtl/ofi/mtl_ofi.h:465-475]()

### Progress and Completion Handling

```mermaid
graph LR
    subgraph "Progress Functions"
        PROGRESS["ompi_mtl_ofi_progress<br/>Main Progress"]
        CONTEXT_PROGRESS["ompi_mtl_ofi_context_progress<br/>Per-context Progress"]
        NO_INLINE["ompi_mtl_ofi_progress_no_inline<br/>Non-inline Progress"]
    end
    
    subgraph "Completion Processing"
        FI_CQ_READ["fi_cq_read<br/>Read Completions"]
        CQ_ENTRIES["fi_cq_tagged_entry<br/>Completion Entries"]
        EVENT_CALLBACK["event_callback<br/>Process Event"]
        ERROR_CALLBACK["error_callback<br/>Handle Errors"]
    end
    
    subgraph "Context Locking"
        CONTEXT_LOCK["MTL_OFI_CONTEXT_LOCK<br/>Context Lock"]
        THREAD_MULTIPLE["mpi_thread_multiple<br/>Thread Safety"]
        ROUND_ROBIN["Round-robin Progress<br/>Multi-context"]
    end
    
    PROGRESS --> CONTEXT_PROGRESS
    PROGRESS --> NO_INLINE
    
    CONTEXT_PROGRESS --> FI_CQ_READ
    FI_CQ_READ --> CQ_ENTRIES
    CQ_ENTRIES --> EVENT_CALLBACK
    CQ_ENTRIES --> ERROR_CALLBACK
    
    CONTEXT_PROGRESS --> CONTEXT_LOCK
    CONTEXT_LOCK --> THREAD_MULTIPLE
    THREAD_MULTIPLE --> ROUND_ROBIN
```

Sources: [ompi/mca/mtl/ofi/mtl_ofi.h:227-269](), [ompi/mca/mtl/ofi/mtl_ofi.h:133-225](), [ompi/mca/mtl/ofi/mtl_ofi_component.c:311-314]()

## Configuration and Parameters

The OFI integration provides extensive configuration options to tune performance and compatibility across different network fabrics and deployment scenarios.

### Key Configuration Parameters

| Parameter | Component | Purpose |
|-----------|-----------|---------|
| `mtl_ofi_provider_include` | MTL | Comma-separated list of OFI providers to include |
| `mtl_ofi_provider_exclude` | MTL | Comma-separated list of OFI providers to exclude |
| `mtl_ofi_tag_mode` | MTL | Tag bit distribution mode (auto, ofi_tag_1, ofi_tag_2, ofi_tag_full) |
| `mtl_ofi_enable_sep` | MTL | Enable scalable endpoint feature |
| `mtl_ofi_num_ctxts` | MTL | Number of OFI contexts to create |
| `btl_ofi_mode` | BTL | BTL operation mode (one-sided, two-sided, full support) |
| `btl_ofi_progress_mode` | BTL | Progress mode (auto, manual, unspec) |
| `btl_ofi_num_contexts_per_module` | BTL | Number of contexts per BTL module |

Sources: [ompi/mca/mtl/ofi/mtl_ofi_component.c:122-265](), [opal/mca/btl/ofi/btl_ofi_component.c:138-232](), [opal/mca/common/ofi/common_ofi.c:325-480]()

---

# Page: usNIC BTL

# usNIC BTL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opal/mca/btl/usnic/btl_usnic.h](opal/mca/btl/usnic/btl_usnic.h)
- [opal/mca/btl/usnic/btl_usnic_ack.c](opal/mca/btl/usnic/btl_usnic_ack.c)
- [opal/mca/btl/usnic/btl_usnic_ack.h](opal/mca/btl/usnic/btl_usnic_ack.h)
- [opal/mca/btl/usnic/btl_usnic_cagent.c](opal/mca/btl/usnic/btl_usnic_cagent.c)
- [opal/mca/btl/usnic/btl_usnic_cclient.c](opal/mca/btl/usnic/btl_usnic_cclient.c)
- [opal/mca/btl/usnic/btl_usnic_compat.c](opal/mca/btl/usnic/btl_usnic_compat.c)
- [opal/mca/btl/usnic/btl_usnic_compat.h](opal/mca/btl/usnic/btl_usnic_compat.h)
- [opal/mca/btl/usnic/btl_usnic_component.c](opal/mca/btl/usnic/btl_usnic_component.c)
- [opal/mca/btl/usnic/btl_usnic_connectivity.h](opal/mca/btl/usnic/btl_usnic_connectivity.h)
- [opal/mca/btl/usnic/btl_usnic_endpoint.c](opal/mca/btl/usnic/btl_usnic_endpoint.c)
- [opal/mca/btl/usnic/btl_usnic_endpoint.h](opal/mca/btl/usnic/btl_usnic_endpoint.h)
- [opal/mca/btl/usnic/btl_usnic_frag.h](opal/mca/btl/usnic/btl_usnic_frag.h)
- [opal/mca/btl/usnic/btl_usnic_hwloc.c](opal/mca/btl/usnic/btl_usnic_hwloc.c)
- [opal/mca/btl/usnic/btl_usnic_hwloc.h](opal/mca/btl/usnic/btl_usnic_hwloc.h)
- [opal/mca/btl/usnic/btl_usnic_map.c](opal/mca/btl/usnic/btl_usnic_map.c)
- [opal/mca/btl/usnic/btl_usnic_mca.c](opal/mca/btl/usnic/btl_usnic_mca.c)
- [opal/mca/btl/usnic/btl_usnic_module.c](opal/mca/btl/usnic/btl_usnic_module.c)
- [opal/mca/btl/usnic/btl_usnic_module.h](opal/mca/btl/usnic/btl_usnic_module.h)
- [opal/mca/btl/usnic/btl_usnic_proc.c](opal/mca/btl/usnic/btl_usnic_proc.c)
- [opal/mca/btl/usnic/btl_usnic_recv.c](opal/mca/btl/usnic/btl_usnic_recv.c)
- [opal/mca/btl/usnic/btl_usnic_recv.h](opal/mca/btl/usnic/btl_usnic_recv.h)
- [opal/mca/btl/usnic/btl_usnic_send.c](opal/mca/btl/usnic/btl_usnic_send.c)
- [opal/mca/btl/usnic/btl_usnic_send.h](opal/mca/btl/usnic/btl_usnic_send.h)
- [opal/mca/btl/usnic/btl_usnic_stats.c](opal/mca/btl/usnic/btl_usnic_stats.c)
- [opal/mca/btl/usnic/btl_usnic_stats.h](opal/mca/btl/usnic/btl_usnic_stats.h)
- [opal/mca/btl/usnic/btl_usnic_util.c](opal/mca/btl/usnic/btl_usnic_util.c)
- [opal/mca/btl/usnic/btl_usnic_util.h](opal/mca/btl/usnic/btl_usnic_util.h)
- [opal/mca/btl/usnic/help-mpi-btl-usnic.txt](opal/mca/btl/usnic/help-mpi-btl-usnic.txt)

</details>



## Purpose and Scope

The usNIC BTL (Byte Transfer Layer) provides high-performance, low-latency communication over Cisco User Space NIC (usNIC) devices within Open MPI. This implementation uses libfabric to access usNIC hardware while providing reliable communication semantics on top of UDP transport. The usNIC BTL implements its own reliability protocol with sliding window acknowledgments, fragmentation for large messages, and connectivity verification.

For information about other network BTLs, see the [BTL Framework](#7.1). For details about the broader transport architecture, see [Network Transport Layers](#7).

## Architecture Overview

The usNIC BTL implements a complete reliable communication stack built on top of Cisco usNIC devices, which expose UDP-like semantics through libfabric. The implementation includes its own reliability protocol, message fragmentation, and endpoint management.

### System Architecture

```mermaid
graph TB
    subgraph "Open MPI Layer"
        PML["PML Layer"]
        BTL_BASE["BTL Base"]
    end
    
    subgraph "usNIC BTL Implementation"
        COMPONENT["opal_btl_usnic_component_t<br/>Component Management"]
        MODULE["opal_btl_usnic_module_t<br/>Per-Device Module"]
        ENDPOINT["opal_btl_usnic_endpoint_t<br/>Per-Peer Endpoint"]
        PROC["opal_btl_usnic_proc_t<br/>Process Management"]
    end
    
    subgraph "Communication Channels"
        PRIO_CHAN["Priority Channel<br/>opal_btl_usnic_channel_t"]
        DATA_CHAN["Data Channel<br/>opal_btl_usnic_channel_t"]
    end
    
    subgraph "Reliability Layer"
        SEND_SEG["Send Segments<br/>opal_btl_usnic_send_segment_t"]
        RECV_SEG["Receive Segments<br/>opal_btl_usnic_recv_segment_t"]
        ACK["ACK Handler<br/>opal_btl_usnic_handle_ack"]
        RETRANS["Retransmission<br/>pending_resend_segs"]
    end
    
    subgraph "libfabric Layer"
        FABRIC["fid_fabric"]
        DOMAIN["fid_domain"]
        EP["fid_ep endpoints"]
        CQ["fid_cq completion queues"]
        AV["fid_av address vector"]
    end
    
    subgraph "Hardware"
        USNIC["Cisco usNIC Device"]
    end
    
    PML --> BTL_BASE
    BTL_BASE --> COMPONENT
    COMPONENT --> MODULE
    MODULE --> ENDPOINT
    MODULE --> PROC
    
    MODULE --> PRIO_CHAN
    MODULE --> DATA_CHAN
    
    PRIO_CHAN --> SEND_SEG
    DATA_CHAN --> SEND_SEG
    PRIO_CHAN --> RECV_SEG
    DATA_CHAN --> RECV_SEG
    
    SEND_SEG --> ACK
    RECV_SEG --> ACK
    ACK --> RETRANS
    
    MODULE --> FABRIC
    FABRIC --> DOMAIN
    DOMAIN --> EP
    DOMAIN --> CQ
    DOMAIN --> AV
    
    EP --> USNIC
    CQ --> USNIC
    AV --> USNIC
```

Sources: [opal/mca/btl/usnic/btl_usnic.h:126-242](), [opal/mca/btl/usnic/btl_usnic_module.h:101-209]()

### Component and Module Structure

```mermaid
graph TB
    subgraph "Component Level"
        COMP["mca_btl_usnic_component"]
        COMP_INIT["usnic_component_init"]
        COMP_PROG["usnic_component_progress"]
        ALL_MODS["usnic_all_modules[]"]
        ACTIVE_MODS["usnic_active_modules[]"]
    end
    
    subgraph "Per-Module Resources"
        MOD["opal_btl_usnic_module_t"]
        FABRIC_INFO["fabric_info<br/>fi_info*"]
        FABRIC_OBJ["fabric<br/>fid_fabric*"]
        DOMAIN_OBJ["domain<br/>fid_domain*"]
        AV_OBJ["av<br/>fid_av*"]
        MODEX["local_modex<br/>opal_btl_usnic_modex_t"]
    end
    
    subgraph "Channels per Module"
        PRIO["mod_channels[USNIC_PRIORITY_CHANNEL]"]
        DATA["mod_channels[USNIC_DATA_CHANNEL]"]
        EP_PRIO["ep (fid_ep*)"]
        EP_DATA["ep (fid_ep*)"]
        CQ_PRIO["cq (fid_cq*)"]
        CQ_DATA["cq (fid_cq*)"]
    end
    
    subgraph "Endpoint Management"
        ALL_EPS["all_endpoints<br/>opal_list_t"]
        EPS_SENDS["endpoints_with_sends<br/>opal_list_t"]
        EPS_ACKS["endpoints_that_need_acks<br/>opal_list_t"]
        SENDERS["senders<br/>opal_hash_table_t"]
    end
    
    COMP --> COMP_INIT
    COMP --> COMP_PROG
    COMP --> ALL_MODS
    COMP --> ACTIVE_MODS
    
    ALL_MODS --> MOD
    ACTIVE_MODS --> MOD
    
    MOD --> FABRIC_INFO
    MOD --> FABRIC_OBJ
    MOD --> DOMAIN_OBJ
    MOD --> AV_OBJ
    MOD --> MODEX
    
    MOD --> PRIO
    MOD --> DATA
    PRIO --> EP_PRIO
    PRIO --> CQ_PRIO
    DATA --> EP_DATA
    DATA --> CQ_DATA
    
    MOD --> ALL_EPS
    MOD --> EPS_SENDS
    MOD --> EPS_ACKS
    MOD --> SENDERS
```

Sources: [opal/mca/btl/usnic/btl_usnic_component.c:562-861](), [opal/mca/btl/usnic/btl_usnic_module.h:101-209]()

## Core Components

### Component Management

The `opal_btl_usnic_component_t` structure manages global state and coordinates all usNIC BTL modules. Key responsibilities include:

- **Device Discovery**: Uses `fi_getinfo()` to discover available usNIC devices
- **Module Creation**: Creates one module per usNIC device found
- **Global Progress**: Coordinates progress across all active modules
- **Configuration**: Manages MCA parameters and component-wide settings

The component initialization in `usnic_component_init()` performs device filtering, NUMA awareness setup, and module allocation.

Sources: [opal/mca/btl/usnic/btl_usnic_component.c:562-861](), [opal/mca/btl/usnic/btl_usnic.h:126-242]()

### Module Structure

Each `opal_btl_usnic_module_t` represents a single usNIC device and contains:

- **libfabric Objects**: `fabric`, `domain`, `av` (address vector), and per-channel endpoints
- **Communication Channels**: Two channels (priority and data) with separate completion queues
- **Endpoint Management**: Lists for tracking endpoints with pending sends, ACKs needed
- **Fragment Pools**: Free lists for different fragment types (`small_send_frags`, `large_send_frags`, `chunk_segs`)
- **Statistics**: Performance counters and debugging information

The dual-channel design allows separation of small control messages (priority) from bulk data transfer.

Sources: [opal/mca/btl/usnic/btl_usnic_module.h:101-209](), [opal/mca/btl/usnic/btl_usnic_module.c:801-871]()

### Endpoint Management

The `opal_btl_usnic_endpoint_t` structure maintains per-peer communication state:

- **Sequence Numbers**: Sliding window tracking with `endpoint_next_seq_to_send`, `endpoint_ack_seq_rcvd`
- **Reliability State**: Send credits, received segment tracking, retransmission timers
- **Fragment Queues**: Queue of fragments waiting to be sent (`endpoint_frag_send_queue`)
- **Window Management**: Array tracking sent/received segments for reliability protocol

Endpoints are created in `opal_btl_usnic_create_endpoint()` and managed through the module's endpoint lists.

Sources: [opal/mca/btl/usnic/btl_usnic_endpoint.h:119-225](), [opal/mca/btl/usnic/btl_usnic_endpoint.c:42-179]()

## Communication Flow

### Message Transmission

```mermaid
graph TB
    subgraph "Send Path"
        BTL_SEND["usnic_send()"]
        ALLOC_FRAG["usnic_alloc()"]
        SMALL_FRAG["Small Fragment<br/>(<= max_frag_payload)"]
        LARGE_FRAG["Large Fragment<br/>(> max_frag_payload)"]
        CHUNK_SEG["Chunk Segments<br/>pack_chunk_seg_from_frag()"]
    end
    
    subgraph "Fragment Processing"
        PREP_SRC["opal_btl_usnic_prepare_src()"]
        QUEUE_FRAG["endpoint_frag_send_queue"]
        CHECK_RTS["opal_btl_usnic_check_rts()"]
        ENDPOINTS_SENDS["endpoints_with_sends"]
    end
    
    subgraph "Segment Transmission"
        PROGRESS["usnic_component_progress()"]
        SEND_SEG["opal_btl_usnic_send_segment()"]
        POST_SEND["fi_sendmsg()"]
        UPDATE_SEQ["Update sequence numbers"]
        HOTEL_CHECKIN["opal_hotel_checkin()"]
    end
    
    BTL_SEND --> ALLOC_FRAG
    ALLOC_FRAG --> SMALL_FRAG
    ALLOC_FRAG --> LARGE_FRAG
    LARGE_FRAG --> CHUNK_SEG
    
    SMALL_FRAG --> PREP_SRC
    CHUNK_SEG --> PREP_SRC
    PREP_SRC --> QUEUE_FRAG
    QUEUE_FRAG --> CHECK_RTS
    CHECK_RTS --> ENDPOINTS_SENDS
    
    PROGRESS --> ENDPOINTS_SENDS
    ENDPOINTS_SENDS --> SEND_SEG
    SEND_SEG --> POST_SEND
    POST_SEND --> UPDATE_SEQ
    UPDATE_SEQ --> HOTEL_CHECKIN
```

Sources: [opal/mca/btl/usnic/btl_usnic_send.h:24-185](), [opal/mca/btl/usnic/btl_usnic_module.c:627-694]()

### Message Reception

```mermaid
graph TB
    subgraph "Receive Path"
        COMP_POLL["fi_cq_read()"]
        RECV_FAST["opal_btl_usnic_recv_fast()"]
        LOOKUP_SENDER["lookup_sender()"]
        CHECK_SEQ["opal_btl_usnic_check_rx_seq()"]
        UPDATE_WINDOW["opal_btl_usnic_update_window()"]
    end
    
    subgraph "Fragment Assembly"
        FRAG_TYPE["Fragment Type Check"]
        SMALL_MSG["Small Message<br/>Complete in one segment"]
        CHUNK_MSG["Chunk Message<br/>Part of larger fragment"]
        REASSEMBLE["Fragment Reassembly"]
    end
    
    subgraph "Reliability Processing"
        PIGGY_ACK["Handle Piggyback ACK"]
        NEED_ACK["Mark endpoint_ack_needed"]
        ENDPOINTS_ACKS["endpoints_that_need_acks"]
        SEND_ACK["Send standalone ACK"]
    end
    
    subgraph "Upper Layer Delivery"
        ACTIVE_MSG["mca_btl_base_active_message_trigger"]
        PML_CALLBACK["reg->cbfunc()"]
        REPOST["Repost receive buffer"]
    end
    
    COMP_POLL --> RECV_FAST
    RECV_FAST --> LOOKUP_SENDER
    LOOKUP_SENDER --> CHECK_SEQ
    CHECK_SEQ --> UPDATE_WINDOW
    
    UPDATE_WINDOW --> FRAG_TYPE
    FRAG_TYPE --> SMALL_MSG
    FRAG_TYPE --> CHUNK_MSG
    CHUNK_MSG --> REASSEMBLE
    
    CHECK_SEQ --> PIGGY_ACK
    UPDATE_WINDOW --> NEED_ACK
    NEED_ACK --> ENDPOINTS_ACKS
    ENDPOINTS_ACKS --> SEND_ACK
    
    SMALL_MSG --> ACTIVE_MSG
    REASSEMBLE --> ACTIVE_MSG
    ACTIVE_MSG --> PML_CALLBACK
    PML_CALLBACK --> REPOST
```

Sources: [opal/mca/btl/usnic/btl_usnic_recv.h:270-437](), [opal/mca/btl/usnic/btl_usnic_recv.c:49-400]()

## Reliability Mechanisms

### Sliding Window Protocol

The usNIC BTL implements a sliding window reliability protocol with the following key elements:

- **Window Size**: Fixed at compile time (`WINDOW_SIZE`), typically 32 segments
- **Sequence Numbers**: 16-bit sequence numbers with rollover support
- **Send Window**: Tracks unacknowledged sent segments in `endpoint_sent_segs[]`
- **Receive Window**: Tracks received segments in `endpoint_rcvd_segs[]`

The window management uses modular arithmetic to handle sequence number rollover efficiently.

Sources: [opal/mca/btl/usnic/btl_usnic_endpoint.h:50-118](), [opal/mca/btl/usnic/btl_usnic_recv.h:95-137]()

### Acknowledgment Handling

```mermaid
graph TB
    subgraph "ACK Generation"
        RECV_SEG["Receive Segment"]
        UPDATE_WIN["Update Window"]
        MARK_ACK["endpoint_ack_needed = true"]
        ACK_TIME["Set endpoint_acktime"]
        PIGGY_CHECK["Check for piggyback opportunity"]
    end
    
    subgraph "ACK Transmission"
        ACK_PROGRESS["ACK progress check"]
        STANDALONE["Send standalone ACK"]
        PIGGYBACK["Piggyback on data send"]
        ACK_SEG["opal_btl_usnic_ack_segment_t"]
        POST_ACK["fi_sendmsg(ack_segment)"]
    end
    
    subgraph "ACK Processing"
        RECV_ACK["Receive ACK"]
        HANDLE_ACK["opal_btl_usnic_handle_ack()"]
        HOTEL_CHECKOUT["opal_hotel_checkout()"]
        UPDATE_CREDITS["Update send credits"]
        CALLBACK["Fragment completion callback"]
    end
    
    RECV_SEG --> UPDATE_WIN
    UPDATE_WIN --> MARK_ACK
    MARK_ACK --> ACK_TIME
    ACK_TIME --> PIGGY_CHECK
    
    ACK_PROGRESS --> STANDALONE
    PIGGY_CHECK --> PIGGYBACK
    STANDALONE --> ACK_SEG
    PIGGYBACK --> ACK_SEG
    ACK_SEG --> POST_ACK
    
    RECV_ACK --> HANDLE_ACK
    HANDLE_ACK --> HOTEL_CHECKOUT
    HOTEL_CHECKOUT --> UPDATE_CREDITS
    UPDATE_CREDITS --> CALLBACK
```

Sources: [opal/mca/btl/usnic/btl_usnic_ack.c:64-238](), [opal/mca/btl/usnic/btl_usnic_ack.h:50-150]()

### Retransmission System

The retransmission system uses the "hotel" metaphor for timeout management:

- **Hotel Checkin**: Sent segments are checked into hotel rooms with timeout values
- **Timeout Handling**: `opal_hotel_checkout_and_return_expired_occupants()` finds timed-out segments
- **Fast Retransmission**: Duplicate ACKs trigger immediate retransmission via `opal_btl_usnic_fast_retrans()`
- **Retransmission Queue**: Timed-out segments are queued in `pending_resend_segs`

The system supports both timeout-based and fast retransmission mechanisms for optimal performance.

Sources: [opal/mca/btl/usnic/btl_usnic_ack.c:32-58](), [opal/mca/btl/usnic/btl_usnic_module.c:878-931]()

## Device Integration

### libfabric Integration

The usNIC BTL uses libfabric v1.3+ for hardware access:

- **Provider Selection**: Specifically targets "usnic" provider with `FI_EP_DGRAM` endpoint type
- **API Compatibility**: Supports libfabric API versions 1.3 and 1.4 with version-specific adaptations
- **Address Resolution**: Uses `fid_av` for peer address resolution with completion event handling
- **Completion Processing**: Polls `fid_cq` completion queues for send/receive completions

The implementation includes careful handling of libfabric version differences, particularly around address vector management and message prefix handling.

Sources: [opal/mca/btl/usnic/btl_usnic_component.c:645-691](), [opal/mca/btl/usnic/btl_usnic_module.c:237-404]()

### Hardware Locality Integration

The usNIC BTL integrates with hwloc for NUMA-aware device selection:

- **NUMA Distance Calculation**: Uses hwloc distance matrices to determine processor-to-device affinity
- **Device Filtering**: Selects closest usNIC devices when `want_numa_device_assignment` is enabled
- **Performance Optimization**: Reduces memory access latency by preferring local NUMA domains

This integration helps optimize performance in multi-socket systems with multiple usNIC devices.

Sources: [opal/mca/btl/usnic/btl_usnic_hwloc.c:75-180](), [opal/mca/btl/usnic/btl_usnic_component.c:768-861]()

## Configuration and Features

### Connectivity Verification

The usNIC BTL includes a sophisticated connectivity verification system:

- **Agent Process**: One process per node runs a connectivity agent (`opal_btl_usnic_connectivity_agent`)
- **UDP Ping/ACK**: Tests connectivity with multiple message sizes to detect MTU issues
- **Client Interface**: Other processes communicate with agent via Unix domain sockets
- **Error Reporting**: Provides detailed diagnostics for connectivity failures

This system helps diagnose network configuration problems that could cause silent data loss.

Sources: [opal/mca/btl/usnic/btl_usnic_cagent.c:230-380](), [opal/mca/btl/usnic/btl_usnic_cclient.c:49-300]()

### Statistics and Monitoring

The implementation provides extensive statistics collection:

- **Performance Counters**: Tracks sends, receives, retransmissions, ACKs, and completion events
- **Error Tracking**: Monitors CRC errors, out-of-window receives, duplicate packets
- **MPI-T Integration**: Exposes performance variables through the MPI Tools interface
- **Runtime Reporting**: Optional periodic statistics output during job execution

These statistics are valuable for performance tuning and debugging network issues.

Sources: [opal/mca/btl/usnic/btl_usnic_stats.c:32-286](), [opal/mca/btl/usnic/btl_usnic_module.h:204-206]()

### MCA Parameters

Key configuration parameters include:

- **Resource Limits**: `sd_num`, `rd_num`, `cq_num` for queue sizes
- **Message Thresholds**: `eager_limit`, `rndv_eager_limit`, `pack_lazy_threshold`
- **Reliability Settings**: `retrans_timeout`, `max_resends_per_iteration`
- **Device Selection**: `if_include`, `if_exclude`, `want_numa_device_assignment`
- **Connectivity**: `connectivity_check`, `connectivity_ack_timeout`, `connectivity_num_retries`

These parameters allow fine-tuning for different network configurations and performance requirements.

Sources: [opal/mca/btl/usnic/btl_usnic_mca.c:119-323]()

---

# Page: Low-Level Systems

# Low-Level Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/riscv64-qemu-test.yaml](.github/workflows/riscv64-qemu-test.yaml)
- [VERSION](VERSION)
- [config/c_weak_symbols.m4](config/c_weak_symbols.m4)
- [config/opal_config_asm.m4](config/opal_config_asm.m4)
- [config/opal_set_lib_name.m4](config/opal_set_lib_name.m4)
- [config/oshmem_config_files.m4](config/oshmem_config_files.m4)
- [config/oshmem_configure_options.m4](config/oshmem_configure_options.m4)
- [config/oshmem_setup_profiling.m4](config/oshmem_setup_profiling.m4)
- [configure.ac](configure.ac)
- [docs/requirements.txt](docs/requirements.txt)
- [ompi/tools/wrappers/Makefile.am](ompi/tools/wrappers/Makefile.am)
- [opal/include/opal/sys/Makefile.am](opal/include/opal/sys/Makefile.am)
- [opal/include/opal/sys/arm64/atomic.h](opal/include/opal/sys/arm64/atomic.h)
- [opal/include/opal/sys/arm64/timer.h](opal/include/opal/sys/arm64/timer.h)
- [opal/include/opal/sys/atomic.h](opal/include/opal/sys/atomic.h)
- [opal/include/opal/sys/atomic_impl_spinlock.h](opal/include/opal/sys/atomic_impl_spinlock.h)
- [opal/include/opal/sys/atomic_stdc.h](opal/include/opal/sys/atomic_stdc.h)
- [opal/include/opal/sys/cma.h](opal/include/opal/sys/cma.h)
- [opal/include/opal/sys/gcc_builtin/atomic.h](opal/include/opal/sys/gcc_builtin/atomic.h)
- [opal/include/opal/sys/powerpc/atomic.h](opal/include/opal/sys/powerpc/atomic.h)
- [opal/include/opal/sys/powerpc/timer.h](opal/include/opal/sys/powerpc/timer.h)
- [opal/include/opal/sys/riscv64/Makefile.am](opal/include/opal/sys/riscv64/Makefile.am)
- [opal/include/opal/sys/riscv64/timer.h](opal/include/opal/sys/riscv64/timer.h)
- [opal/include/opal/sys/timer.h](opal/include/opal/sys/timer.h)
- [opal/include/opal/sys/x86_64/atomic.h](opal/include/opal/sys/x86_64/atomic.h)
- [opal/include/opal/sys/x86_64/timer.h](opal/include/opal/sys/x86_64/timer.h)
- [opal/include/opal_stdatomic.h](opal/include/opal_stdatomic.h)
- [opal/mca/threads/mutex.h](opal/mca/threads/mutex.h)
- [opal/mca/timer/base/base.h](opal/mca/timer/base/base.h)
- [opal/mca/timer/base/timer_base_open.c](opal/mca/timer/base/timer_base_open.c)
- [opal/mca/timer/linux/Makefile.am](opal/mca/timer/linux/Makefile.am)
- [opal/mca/timer/linux/configure.m4](opal/mca/timer/linux/configure.m4)
- [opal/mca/timer/linux/help-opal-timer-linux.txt](opal/mca/timer/linux/help-opal-timer-linux.txt)
- [opal/mca/timer/linux/timer_linux.h](opal/mca/timer/linux/timer_linux.h)
- [opal/mca/timer/linux/timer_linux_component.c](opal/mca/timer/linux/timer_linux_component.c)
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
- [test/asm/atomic_cmpset.c](test/asm/atomic_cmpset.c)

</details>



## Purpose and Scope

This document covers the foundational low-level systems that underpin Open MPI's performance and portability. These systems provide hardware abstraction, atomic operations, high-resolution timing, and modular component loading mechanisms that enable Open MPI to achieve optimal performance across diverse architectures and platforms.

The low-level systems include the Modular Component Architecture (MCA) framework for dynamic component selection, atomic operations for lock-free data structures, high-resolution timers for performance measurement, and out-of-band communication for runtime coordination. For information about network transport implementations that build on these foundations, see [Network Transport Layers](#7).

## Modular Component Architecture (MCA)

The MCA framework provides Open MPI's plugin architecture, enabling runtime selection of optimal implementations for different hardware and software environments. Components are discovered, loaded, and selected during initialization based on priority and availability.

### MCA Framework Structure

```mermaid
graph TB
    subgraph "Component Discovery"
        ConfigSys["configure.ac<br/>MCA Detection"]
        AutoGen["autogen.pl<br/>Component Scanning"]
        StaticComps["static-components.h<br/>Component Registration"]
    end
    
    subgraph "Framework Types"
        BTL["BTL Framework<br/>mca_btl_base"]
        PML["PML Framework<br/>mca_pml_base"]
        OSC["OSC Framework<br/>mca_osc_base"]
        Timer["Timer Framework<br/>mca_timer_base"]
        Memory["Memory Framework<br/>mca_memory_base"]
    end
    
    subgraph "Component Loading"
        Priority["Priority-Based<br/>Selection"]
        Runtime["Runtime<br/>Discovery"]
        Static["Static<br/>Linking"]
        DSO["Dynamic<br/>Loading"]
    end
    
    ConfigSys --> AutoGen
    AutoGen --> StaticComps
    StaticComps --> BTL
    StaticComps --> PML
    StaticComps --> OSC
    StaticComps --> Timer
    StaticComps --> Memory
    
    BTL --> Priority
    PML --> Priority
    OSC --> Runtime
    Timer --> Static
    Memory --> DSO
```

**MCA Component Selection Process**

```mermaid
graph LR
    Init["Framework<br/>Initialization"] --> Discover["Component<br/>Discovery"]
    Discover --> Filter["Availability<br/>Filtering"]
    Filter --> Priority["Priority<br/>Ranking"]
    Priority --> Select["Component<br/>Selection"]
    Select --> Open["Component<br/>Open"]
    Open --> Active["Active<br/>Component"]
    
    Filter -.-> Exclude["Excluded<br/>Components"]
    Priority -.-> Backup["Backup<br/>Components"]
```

Sources: [configure.ac:284-320](), [config/oshmem_configure_options.m4:18-154]()

## Atomics and Timers

Open MPI implements a sophisticated atomic operations system with multiple backend implementations selected at configure time based on compiler and architecture capabilities. The system provides memory barriers, compare-and-swap operations, atomic arithmetic, and spinlocks.

### Atomic Operations Architecture

**Atomic Implementation Selection Hierarchy**

```mermaid
graph TB
    Configure["configure.ac<br/>OPAL_CONFIG_ASM"] --> Detect["config/opal_config_asm.m4<br/>Implementation Detection"]
    
    Detect --> C11Check["OPAL_CHECK_C11_CSWAP_INT128<br/>C11 Atomics Test"]
    Detect --> GCCCheck["OPAL_CHECK_GCC_BUILTIN_CSWAP_INT128<br/>GCC Builtin Test"]
    Detect --> ASMCheck["OPAL_CHECK_INLINE_C_GCC<br/>Assembly Support Test"]
    
    C11Check --> C11Impl["opal/sys/atomic_stdc.h<br/>C11 Implementation"]
    GCCCheck --> GCCImpl["opal/sys/gcc_builtin/atomic.h<br/>GCC Builtin Implementation"]
    ASMCheck --> ArchImpl["Architecture-Specific<br/>Assembly Implementation"]
    
    ArchImpl --> X86["opal/sys/x86_64/atomic.h<br/>x86_64 Assembly"]
    ArchImpl --> ARM["opal/sys/arm64/atomic.h<br/>ARM64 Assembly"]
    ArchImpl --> PPC["opal/sys/powerpc/atomic.h<br/>PowerPC Assembly"]
    
    C11Impl --> Interface["opal/sys/atomic.h<br/>Unified Interface"]
    GCCImpl --> Interface
    X86 --> Interface
    ARM --> Interface
    PPC --> Interface
```

**Atomic Operations Interface**

```mermaid
graph LR
    subgraph "Memory Barriers"
        MB["opal_atomic_mb()"]
        RMB["opal_atomic_rmb()"]
        WMB["opal_atomic_wmb()"]
    end
    
    subgraph "Compare-and-Swap"
        CAS32["opal_atomic_compare_exchange_strong_32()"]
        CAS64["opal_atomic_compare_exchange_strong_64()"]
        CAS128["opal_atomic_compare_exchange_strong_128()"]
        CASPTR["opal_atomic_compare_exchange_strong_ptr()"]
    end
    
    subgraph "Atomic Math"
        ADD["opal_atomic_add_fetch_32/64()"]
        SUB["opal_atomic_sub_fetch_32/64()"]
        AND["opal_atomic_and_fetch_32/64()"]
        OR["opal_atomic_or_fetch_32/64()"]
        XOR["opal_atomic_xor_fetch_32/64()"]
    end
    
    subgraph "Spinlocks"
        LOCK["opal_atomic_lock()"]
        TRYLOCK["opal_atomic_trylock()"]
        UNLOCK["opal_atomic_unlock()"]
    end
```

### Timer System Architecture

The timer system provides high-resolution, architecture-optimized timing capabilities with automatic frequency detection and optional monotonic guarantees.

**Timer Implementation Hierarchy**

```mermaid
graph TB
    TimerFramework["opal_timer_base_framework"] --> LinuxTimer["mca_timer_linux_component"]
    
    LinuxTimer --> SysTimer["opal_sys_timer_get_cycles()"]
    LinuxTimer --> ClockGetTime["clock_gettime(CLOCK_MONOTONIC)"]
    
    SysTimer --> ArchTimer["Architecture-Specific<br/>Timer Implementation"]
    
    ArchTimer --> X86Timer["opal/sys/x86_64/timer.h<br/>RDTSC/RDTSCP"]
    ArchTimer --> ARMTimer["opal/sys/arm64/timer.h<br/>CNTVCT_EL0"]
    ArchTimer --> PPCTimer["opal/sys/powerpc/timer.h<br/>mftb"]
    ArchTimer --> RISCVTimer["opal/sys/riscv64/timer.h<br/>rdtime"]
    
    LinuxTimer --> FreqDetect["opal_timer_linux_find_freq()<br/>Frequency Detection"]
    FreqDetect --> ProcCpuInfo["/proc/cpuinfo<br/>CPU Frequency"]
    FreqDetect --> DeviceTree["/proc/device-tree<br/>Timebase Frequency"]
```

**Timer Frequency Detection Process**

```mermaid
graph LR
    Start["Timer Initialization"] --> SysFreq["opal_sys_timer_get_freq()"]
    SysFreq --> Success1{Available?}
    Success1 -->|Yes| UseSysFreq["Use System<br/>Frequency"]
    Success1 -->|No| Timebase["Check /proc/cpuinfo<br/>timebase field"]
    
    Timebase --> Success2{Found?}
    Success2 -->|Yes| UseTimebase["Use Timebase<br/>Frequency"]
    Success2 -->|No| BogoMips["Check bogomips<br/>field"]
    
    BogoMips --> Success3{Found?}
    Success3 -->|Yes| UseBogo["Calculate from<br/>BogoMips"]
    Success3 -->|No| CpuMHz["Check 'cpu MHz'<br/>field"]
    
    CpuMHz --> Success4{Found?}
    Success4 -->|Yes| UseCpuMHz["Use CPU MHz<br/>* 1000000"]
    Success4 -->|No| DevTree["Check device-tree<br/>timebase-frequency"]
```

Sources: [opal/include/opal/sys/atomic.h:1-469](), [config/opal_config_asm.m4:597-713](), [opal/mca/timer/linux/timer_linux_component.c:112-204](), [opal/include/opal/sys/timer.h:1-96]()

## Atomic Implementation Details

### Memory Barriers and Ordering

Open MPI's atomic system provides three types of memory barriers with architecture-specific implementations:

- `opal_atomic_mb()` - Full memory barrier (read and write)
- `opal_atomic_rmb()` - Read memory barrier  
- `opal_atomic_wmb()` - Write memory barrier

**Architecture-Specific Memory Barriers**

| Architecture | Full Barrier | Read Barrier | Write Barrier |
|--------------|--------------|--------------|---------------|
| x86_64 | `mfence` | compiler barrier | compiler barrier |
| ARM64 | `dmb sy` | `dmb ld` | `dmb st` |
| PowerPC | `sync` | `isync` | `lwsync` |

### Compare-and-Swap Operations

The atomic compare-and-swap operations form the foundation of lock-free data structures throughout Open MPI:

```mermaid
graph LR
    subgraph "CAS Variants"
        Basic["opal_atomic_compare_exchange_strong_XX()"]
        Acquire["opal_atomic_compare_exchange_strong_acq_XX()"]
        Release["opal_atomic_compare_exchange_strong_rel_XX()"]
    end
    
    subgraph "Size Variants"
        CAS32["32-bit CAS"]
        CAS64["64-bit CAS"]
        CAS128["128-bit CAS<br/>(when available)"]
        CASPTR["Pointer CAS"]
    end
    
    Basic --> CAS32
    Acquire --> CAS64  
    Release --> CAS128
    Basic --> CASPTR
```

### 128-bit Atomic Support

Open MPI provides 128-bit compare-and-swap when supported by the hardware and compiler:

**128-bit CAS Implementation Priority**
1. C11 atomics (`atomic_compare_exchange_strong`)
2. GCC builtins (`__atomic_compare_exchange_n`) 
3. Legacy GCC sync (`__sync_val_compare_and_swap`)
4. x86_64 inline assembly (`cmpxchg16b`)

Sources: [opal/include/opal/sys/gcc_builtin/atomic.h:125-153](), [opal/include/opal/sys/x86_64/atomic.h:103-125](), [config/opal_config_asm.m4:270-330]()

## Timer Frequency Detection

The Linux timer component implements sophisticated frequency detection across multiple architectures:

### Detection Methods by Architecture

**x86/x86_64**: Uses BogoMIPS from `/proc/cpuinfo` when TSC is monotonic, converting `bogomips * 100.0 * 5000` to get TSC frequency.

**PowerPC**: Reads `timebase` field directly from `/proc/cpuinfo` which provides the timebase frequency in Hz.

**SPARC**: Extracts `Cpu0ClkTck` field from `/proc/cpuinfo` as a hexadecimal value representing CPU frequency.

**RISC-V**: Reads binary `timebase-frequency` from `/proc/device-tree/cpus/timebase-frequency` in big-endian format.

**Fallback**: Uses `cpu MHz` field from `/proc/cpuinfo`, converting MHz to Hz.

Sources: [opal/mca/timer/linux/timer_linux_component.c:127-195]()

## Out-of-Band Communication

The out-of-band (OOB) communication system provides a separate communication channel for runtime coordination, process management, and control messages that operate independently of the main MPI communication fabric.

### OOB System Architecture

```mermaid
graph TB
    subgraph "OOB Framework"
        OOBBase["mca_oob_base"]
        OOBComponents["OOB Components"]
    end
    
    subgraph "Transport Implementation"
        OOBTCP["OOB TCP Component<br/>mca_oob_tcp"]
        Sockets["TCP Socket<br/>Management"]
        ConnMgmt["Connection<br/>Management"]
    end
    
    subgraph "Message Types"
        Control["Control Messages"]
        PMI["PMI/PMIx Messages"]  
        Error["Error Reporting"]
        Collective["Runtime Collectives"]
    end
    
    OOBBase --> OOBTCP
    OOBTCP --> Sockets
    OOBTCP --> ConnMgmt
    
    Control --> OOBBase
    PMI --> OOBBase
    Error --> OOBBase
    Collective --> OOBBase
```

The OOB system operates on separate network connections from the main MPI traffic, enabling:

- **Process Management**: Coordination between `mpirun` and worker processes
- **Runtime Services**: PMIx wire protocol for scalable process coordination  
- **Error Handling**: Propagation of errors and abort signals
- **Collective Coordination**: Bootstrap operations for MPI collective setup

Sources: [configure.ac:1-100]()

## Cross Memory Attach (CMA)

Open MPI includes optimized support for Linux Cross Memory Attach syscalls (`process_vm_readv`/`process_vm_writev`) for efficient intra-node communication.

### CMA Syscall Definitions

```mermaid
graph LR
    subgraph "CMA Operations"
        ReadV["process_vm_readv()"]
        WriteV["process_vm_writev()"]
    end
    
    subgraph "Architecture Support"
        X86_64["x86_64: syscalls 310/311"]
        X86_32["x86: syscalls 347/348"] 
        PPC32["ppc32: syscalls 351/352"]
        PPC64["ppc64: syscalls 351/352"]
        ARM32["arm: syscalls 376/377"]
        ARM64["aarch64: syscalls 270/271"]
    end
    
    ReadV --> X86_64
    WriteV --> X86_32
    ReadV --> PPC32
    WriteV --> PPC64
    ReadV --> ARM32
    WriteV --> ARM64
```

The CMA interface provides zero-copy memory transfers between processes on the same node, bypassing kernel buffer copies for improved performance in shared memory scenarios.

Sources: [opal/include/opal/sys/cma.h:34-78]()

---

# Page: Modular Component Architecture

# Modular Component Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VERSION](VERSION)
- [config/c_weak_symbols.m4](config/c_weak_symbols.m4)
- [config/ompi_ext.m4](config/ompi_ext.m4)
- [config/opal_config_subdir.m4](config/opal_config_subdir.m4)
- [config/opal_config_subdir_args.m4](config/opal_config_subdir_args.m4)
- [config/opal_configure_options.m4](config/opal_configure_options.m4)
- [config/opal_functions.m4](config/opal_functions.m4)
- [config/opal_mca.m4](config/opal_mca.m4)
- [config/opal_set_lib_name.m4](config/opal_set_lib_name.m4)
- [config/opal_setup_wrappers.m4](config/opal_setup_wrappers.m4)
- [config/oshmem_config_files.m4](config/oshmem_config_files.m4)
- [config/oshmem_configure_options.m4](config/oshmem_configure_options.m4)
- [config/oshmem_setup_profiling.m4](config/oshmem_setup_profiling.m4)
- [configure.ac](configure.ac)
- [contrib/dist/linux/openmpi-switcher-modulefile.spec](contrib/dist/linux/openmpi-switcher-modulefile.spec)
- [contrib/dist/make_dist_tarball](contrib/dist/make_dist_tarball)
- [docs/requirements.txt](docs/requirements.txt)
- [ompi/mpiext/Makefile.am](ompi/mpiext/Makefile.am)
- [ompi/mpiext/affinity/configure.m4](ompi/mpiext/affinity/configure.m4)
- [ompi/mpiext/example/Makefile.am](ompi/mpiext/example/Makefile.am)
- [ompi/mpiext/example/c/progress.c](ompi/mpiext/example/c/progress.c)
- [ompi/mpiext/example/configure.m4](ompi/mpiext/example/configure.m4)
- [ompi/mpiext/mpiext.h](ompi/mpiext/mpiext.h)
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



The Modular Component Architecture (MCA) is Open MPI's plugin system that enables dynamic discovery, selection, and loading of components at both build time and runtime. The MCA system provides a hierarchical framework for organizing functionality across Open MPI's three main projects (OPAL, OMPI, OSHMEM) and allows for flexible component selection based on available hardware and user preferences.

For information about runtime initialization and the overall system startup sequence, see [Runtime Environment](#3). For details about specific transport implementations, see [Network Transport Layers](#7).

## Overall Architecture

The MCA system is organized in a three-level hierarchy: projects contain frameworks, and frameworks contain components. Each level provides increasing specialization, from broad system areas down to specific implementations.

### MCA Hierarchy

```mermaid
graph TB
    subgraph "MCA Architecture"
        subgraph "OPAL Project"
            opal_btl["BTL Framework"]
            opal_rcache["rcache Framework"] 
            opal_timer["timer Framework"]
            opal_hwloc["hwloc Framework"]
            
            opal_btl --> opal_btl_tcp["tcp Component"]
            opal_btl --> opal_btl_ofi["ofi Component"]
            opal_btl --> opal_btl_usnic["usnic Component"]
        end
        
        subgraph "OMPI Project"
            ompi_pml["PML Framework"]
            ompi_osc["OSC Framework"]
            ompi_coll["coll Framework"]
            ompi_io["io Framework"]
            
            ompi_pml --> ompi_pml_ob1["ob1 Component"]
            ompi_pml --> ompi_pml_ucx["ucx Component"]
            ompi_osc --> ompi_osc_rdma["rdma Component"]
        end
        
        subgraph "OSHMEM Project"
            oshmem_spml["SPML Framework"]
            oshmem_atomic["atomic Framework"]
            
            oshmem_spml --> oshmem_spml_ucx["ucx Component"]
        end
    end
```

**Sources:** [config/opal_mca.m4:233-251](), [configure.ac:242-246]()

### Build System Integration

The MCA system integrates deeply with the autotools build system through specialized M4 macros that handle component discovery, configuration, and Makefile generation.

```mermaid
graph TD
    autogen["autogen.pl"] --> project_lists["mca_project_list"]
    autogen --> framework_lists["mca_PROJECT_framework_list"]
    autogen --> component_lists["mca_PROJECT_FRAMEWORK_*_component_list"]
    
    configure_ac["configure.ac"] --> opal_mca["OPAL_MCA()"]
    opal_mca --> mca_configure_project["MCA_CONFIGURE_PROJECT()"]
    mca_configure_project --> mca_configure_framework["MCA_CONFIGURE_FRAMEWORK()"]
    
    mca_configure_framework --> component_selection["Component Selection"]
    component_selection --> dso_components["DSO Components"]
    component_selection --> static_components["Static Components"] 
    component_selection --> direct_components["Direct Components"]
    
    dso_components --> makefile_dso["MCA_*_FRAMEWORK_COMPONENT_DSO_SUBDIRS"]
    static_components --> makefile_static["MCA_*_FRAMEWORK_COMPONENT_STATIC_SUBDIRS"]
    direct_components --> makefile_libs["MCA_*_FRAMEWORK_LIBS"]
```

**Sources:** [config/opal_mca.m4:42-252](), [configure.ac:280-325]()

## Component Discovery Process

Component discovery occurs during the autogen phase when `autogen.pl` scans the source tree to generate lists of available projects, frameworks, and components. This information is embedded in M4 macros that drive the configure process.

### Discovery Flow

```mermaid
graph TD
    scan_source["autogen.pl scans source tree"] --> find_projects["Discovers mca_project_list"]
    find_projects --> find_frameworks["Discovers mca_PROJECT_framework_list"]
    find_frameworks --> find_components["Discovers component lists"]
    
    find_components --> no_config["mca_PROJECT_FRAMEWORK_no_config_component_list"]
    find_components --> m4_config["mca_PROJECT_FRAMEWORK_m4_config_component_list"]
    
    no_config --> builtin["Built-in components"]
    m4_config --> configure_m4["Components with configure.m4"]
    
    configure_m4 --> component_config["Component-specific configuration"]
    component_config --> priority_sort["Priority-based ordering"]
    priority_sort --> final_lists["Final component selection"]
```

**Sources:** [config/opal_mca.m4:379-383](), [config/opal_mca.m4:407-410]()

### Component Types

The MCA system categorizes components into two main types based on their configuration requirements:

| Component Type | Description | Configuration |
|----------------|-------------|---------------|
| **No-config components** | Simple components with no external dependencies | Built automatically if framework is enabled |
| **M4-config components** | Components requiring external libraries or special configuration | Have `configure.m4` files with custom logic |

**Sources:** [config/opal_mca.m4:407-410]()

## Component Selection and Build Configuration

The MCA system provides fine-grained control over which components are built and how they are linked into the final libraries. Users can specify component selection through configure options.

### Build Type Selection

```mermaid
graph TD
    configure_options["Configure Options"] --> mca_dso["--enable-mca-dso"]
    configure_options --> mca_static["--enable-mca-static"]
    configure_options --> mca_direct["--enable-mca-direct"]
    configure_options --> mca_no_build["--enable-mca-no-build"]
    
    mca_dso --> dso_check{"dlopen support?"}
    dso_check -->|Yes| dso_build["Runtime loadable .so files"]
    dso_check -->|No| static_fallback["Force static build"]
    
    mca_static --> static_build["Statically linked into libraries"]
    mca_direct --> direct_build["Direct function calls (no plugin overhead)"]
    mca_no_build --> disabled["Component not built"]
    
    dso_build --> runtime_selection["Runtime component selection"]
    static_build --> compile_time["Compile-time linking"]
    direct_build --> optimized["Optimized direct calls"]
```

**Sources:** [config/opal_mca.m4:61-91](), [config/opal_mca.m4:173-231]()

### Component Build Variables

The configure system generates several key variables that control component building:

| Variable Pattern | Purpose |
|------------------|---------|
| `DSO_all` | Global DSO setting (0/1) |
| `STATIC_all` | Global static setting (0/1) |
| `DSO_$component` | Per-component DSO override |
| `STATIC_$component` | Per-component static override |
| `DIRECT_$framework` | Direct-call component name |
| `DISABLE_$component` | Component disable flag |

**Sources:** [config/opal_mca.m4:174-230]()

## Framework Configuration Process

Each framework undergoes a systematic configuration process that determines which components to build and how to organize the resulting build artifacts.

### Framework Processing Flow

```mermaid
graph TD
    start_framework["MCA_CONFIGURE_FRAMEWORK()"] --> check_lists["Validate component lists"]
    check_lists --> setup_vars["Initialize framework variables"]
    setup_vars --> create_outdir["Create output directories"]
    
    create_outdir --> process_no_config["Process no-config components"]
    process_no_config --> process_m4_config["Process m4-config components"]
    
    process_m4_config --> component_loop["For each component:"]
    component_loop --> check_build["Check if should build"]
    check_build --> run_configure["Run component configure.m4"]
    run_configure --> priority_check{"Framework uses priority?"}
    
    priority_check -->|Yes| sort_priority["Sort by MCA_*_PRIORITY"]
    priority_check -->|No| normal_order["Use discovery order"]
    
    sort_priority --> generate_static_h["Generate static-components.h"]
    normal_order --> generate_static_h
    generate_static_h --> update_makefiles["Update Makefile variables"]
```

**Sources:** [config/opal_mca.m4:376-475]()

### Generated Build Artifacts

For each framework, the MCA system generates several important files and variables:

```mermaid
graph LR
    framework_config["Framework Configuration"] --> static_h["static-components.h"]
    framework_config --> makefile_vars["Makefile Variables"]
    framework_config --> framework_makefile["Framework Makefile"]
    
    static_h --> component_structs["Component structure arrays"]
    static_h --> extern_decls["External component declarations"]
    
    makefile_vars --> all_subdirs["MCA_*_FRAMEWORK_COMPONENT_ALL_SUBDIRS"]
    makefile_vars --> dso_subdirs["MCA_*_FRAMEWORK_COMPONENT_DSO_SUBDIRS"]
    makefile_vars --> static_subdirs["MCA_*_FRAMEWORK_COMPONENT_STATIC_SUBDIRS"]
    makefile_vars --> static_libs["MCA_*_FRAMEWORK_LIBS"]
```

**Sources:** [config/opal_mca.m4:399-405](), [config/opal_mca.m4:295-338]()

## Runtime Component Loading

At runtime, the MCA system can dynamically load components built as DSOs (Dynamic Shared Objects). This provides flexibility to adapt to different hardware configurations and user requirements without requiring separate builds.

### Component Selection Logic

The runtime component selection process follows a well-defined priority system:

1. **Direct components** - hardcoded at compile time for maximum performance
2. **Static components** - compiled into the main library  
3. **DSO components** - loaded dynamically based on availability and priority

**Sources:** [config/opal_mca.m4:84-91](), [config/opal_mca.m4:126-164]()

### Priority-Based Selection

Some frameworks use priority-based component selection where components define a `MCA_PROJECT_FRAMEWORK_COMPONENT_PRIORITY` value. The configuration system can sort components by priority to ensure optimal selection order.

```mermaid
graph TD
    framework_init["Framework initialization"] --> scan_available["Scan available components"]
    scan_available --> check_priority{"Priority-based framework?"}
    
    check_priority -->|Yes| load_by_priority["Load components by priority"]
    check_priority -->|No| load_by_discovery["Load in discovery order"]
    
    load_by_priority --> priority_sort["Sort by MCA_*_PRIORITY values"]
    priority_sort --> try_highest["Try highest priority first"]
    try_highest --> success_check{"Component loaded successfully?"}
    
    success_check -->|Yes| component_active["Component active"]
    success_check -->|No| try_next["Try next priority"]
    try_next --> try_highest
    
    load_by_discovery --> try_first["Try first available"]
    try_first --> component_active
```

**Sources:** [config/opal_mca.m4:342-357](), [config/opal_mca.m4:415-421]()

The MCA system represents one of Open MPI's key architectural innovations, providing the flexibility to support diverse hardware environments while maintaining performance through compile-time optimizations where appropriate. The systematic approach to component discovery, selection, and loading enables Open MPI to scale from laptops to supercomputers with the same codebase.

---

# Page: Atomics and Timers

# Atomics and Timers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/riscv64-qemu-test.yaml](.github/workflows/riscv64-qemu-test.yaml)
- [config/opal_config_asm.m4](config/opal_config_asm.m4)
- [opal/include/opal/sys/Makefile.am](opal/include/opal/sys/Makefile.am)
- [opal/include/opal/sys/arm64/atomic.h](opal/include/opal/sys/arm64/atomic.h)
- [opal/include/opal/sys/arm64/timer.h](opal/include/opal/sys/arm64/timer.h)
- [opal/include/opal/sys/atomic.h](opal/include/opal/sys/atomic.h)
- [opal/include/opal/sys/atomic_impl_spinlock.h](opal/include/opal/sys/atomic_impl_spinlock.h)
- [opal/include/opal/sys/atomic_stdc.h](opal/include/opal/sys/atomic_stdc.h)
- [opal/include/opal/sys/cma.h](opal/include/opal/sys/cma.h)
- [opal/include/opal/sys/gcc_builtin/atomic.h](opal/include/opal/sys/gcc_builtin/atomic.h)
- [opal/include/opal/sys/powerpc/atomic.h](opal/include/opal/sys/powerpc/atomic.h)
- [opal/include/opal/sys/powerpc/timer.h](opal/include/opal/sys/powerpc/timer.h)
- [opal/include/opal/sys/riscv64/Makefile.am](opal/include/opal/sys/riscv64/Makefile.am)
- [opal/include/opal/sys/riscv64/timer.h](opal/include/opal/sys/riscv64/timer.h)
- [opal/include/opal/sys/timer.h](opal/include/opal/sys/timer.h)
- [opal/include/opal/sys/x86_64/atomic.h](opal/include/opal/sys/x86_64/atomic.h)
- [opal/include/opal/sys/x86_64/timer.h](opal/include/opal/sys/x86_64/timer.h)
- [opal/include/opal_stdatomic.h](opal/include/opal_stdatomic.h)
- [opal/mca/threads/mutex.h](opal/mca/threads/mutex.h)
- [opal/mca/timer/base/base.h](opal/mca/timer/base/base.h)
- [opal/mca/timer/base/timer_base_open.c](opal/mca/timer/base/timer_base_open.c)
- [opal/mca/timer/linux/Makefile.am](opal/mca/timer/linux/Makefile.am)
- [opal/mca/timer/linux/configure.m4](opal/mca/timer/linux/configure.m4)
- [opal/mca/timer/linux/help-opal-timer-linux.txt](opal/mca/timer/linux/help-opal-timer-linux.txt)
- [opal/mca/timer/linux/timer_linux.h](opal/mca/timer/linux/timer_linux.h)
- [opal/mca/timer/linux/timer_linux_component.c](opal/mca/timer/linux/timer_linux_component.c)
- [test/asm/atomic_cmpset.c](test/asm/atomic_cmpset.c)

</details>



This document covers Open MPI's low-level atomic operations and high-resolution timer implementations. These foundational systems provide thread-safe operations and precise timing mechanisms that underpin the entire MPI runtime. The atomic operations ensure data consistency in concurrent environments, while the timer systems enable performance measurement and timeout handling across different hardware architectures.

For information about the broader modular component architecture that manages these implementations, see [Modular Component Architecture](#8.1). For details about out-of-band communication that uses these primitives, see [Out-of-Band Communication](#8.3).

## Atomic Operations Architecture

Open MPI provides a unified atomic operations interface with multiple backend implementations selected based on compiler and hardware capabilities. The system prioritizes performance by choosing the most efficient implementation available.

### Implementation Selection Hierarchy

```mermaid
graph TD
    Configure["configure.ac<br/>OPAL_CONFIG_ASM"] --> Detection["Detection Phase"]
    Detection --> GCC_Check["OPAL_CHECK_GCC_ATOMIC_BUILTINS"]
    Detection --> C11_Check["OPAL_CHECK_C11_CSWAP_INT128"] 
    Detection --> ASM_Check["OPAL_CHECK_INLINE_C_GCC"]
    
    GCC_Check --> GCC_Available{"GCC Builtins<br/>Available?"}
    GCC_Available -->|Yes| GCC_Impl["opal/sys/gcc_builtin/atomic.h<br/>OPAL_USE_GCC_BUILTIN_ATOMICS=1"]
    
    GCC_Available -->|No| C11_Check
    C11_Check --> C11_Available{"C11 Atomics<br/>Available?"}
    C11_Available -->|Yes| C11_Impl["opal/sys/atomic_stdc.h<br/>OPAL_USE_C11_ATOMICS=1"]
    
    C11_Available -->|No| ASM_Check
    ASM_Check --> ASM_Available{"Inline Assembly<br/>Supported?"}
    ASM_Available -->|Yes| Arch_Select["Architecture Selection"]
    
    Arch_Select --> X86_ASM["opal/sys/x86_64/atomic.h<br/>x86_64 Assembly"]
    Arch_Select --> ARM_ASM["opal/sys/arm64/atomic.h<br/>ARM64 Assembly"]
    Arch_Select --> PPC_ASM["opal/sys/powerpc/atomic.h<br/>PowerPC Assembly"]
    
    ASM_Available -->|No| Error["Configuration Error"]
```

**Sources:** [config/opal_config_asm.m4:597-713](), [opal/include/opal/sys/atomic.h:417-435]()

### Core Atomic Interface

The atomic interface provides memory barriers, compare-and-swap operations, atomic math, and spinlocks through a consistent API regardless of the underlying implementation.

```mermaid
graph LR
    subgraph "Memory Barriers"
        MB["opal_atomic_mb()"]
        RMB["opal_atomic_rmb()"]
        WMB["opal_atomic_wmb()"]
    end
    
    subgraph "Compare and Swap"
        CAS32["opal_atomic_compare_exchange_strong_32()"]
        CAS64["opal_atomic_compare_exchange_strong_64()"]
        CAS128["opal_atomic_compare_exchange_strong_128()"]
        CASPTR["opal_atomic_compare_exchange_strong_ptr()"]
    end
    
    subgraph "Atomic Math"
        ADD["opal_atomic_add_fetch_32/64()"]
        SUB["opal_atomic_sub_fetch_32/64()"]
        AND["opal_atomic_and_fetch_32/64()"]
        OR["opal_atomic_or_fetch_32/64()"]
    end
    
    subgraph "Spinlocks"
        LOCK_INIT["opal_atomic_lock_init()"]
        TRYLOCK["opal_atomic_trylock()"]
        LOCK["opal_atomic_lock()"]
        UNLOCK["opal_atomic_unlock()"]
    end
    
    Application --> MB
    Application --> CAS32
    Application --> ADD
    Application --> LOCK_INIT
```

**Sources:** [opal/include/opal/sys/atomic.h:64-467]()

## Timer Systems Architecture

Open MPI's timer system provides high-resolution timing capabilities with architecture-specific optimizations. The system supports both cycle counters and microsecond timers, with automatic fallback to system calls when hardware timers are unavailable.

### Timer Implementation Selection

```mermaid
graph TD
    TimerInit["Timer Initialization"] --> SysCheck["opal_sys_timer_is_monotonic()"]
    SysCheck --> Monotonic{"Monotonic<br/>Required?"}
    
    Monotonic -->|Yes| ClockCheck["CLOCK_GETTIME Available?"]
    ClockCheck -->|Yes| ClockImpl["clock_gettime(CLOCK_MONOTONIC)<br/>opal_timer_linux_get_cycles_clock_gettime()"]
    ClockCheck -->|No| Error["Timer Error"]
    
    Monotonic -->|No| HWTimer["Hardware Timer Detection"]
    HWTimer --> FreqDetect["opal_timer_linux_find_freq()"]
    FreqDetect --> SysTimer["opal_sys_timer_get_cycles()<br/>Architecture-specific"]
    
    subgraph "Architecture Implementations"
        X86Timer["x86_64: RDTSC<br/>opal_sys_timer_get_cycles()"]
        ARMTimer["ARM64: CNTVCT_EL0<br/>mrs instruction"]
        PPCTimer["PowerPC: MFTB<br/>timebase register"]
        RVTimer["RISC-V: RDTIME<br/>rdtime instruction"]
    end
    
    SysTimer --> X86Timer
    SysTimer --> ARMTimer
    SysTimer --> PPCTimer
    SysTimer --> RVTimer
```

**Sources:** [opal/mca/timer/linux/timer_linux_component.c:206-228](), [opal/include/opal/sys/timer.h:58-68]()

### Timer Frequency Detection

The Linux timer component automatically detects processor frequencies from multiple sources to calibrate timing calculations.

```mermaid
graph LR
    FreqDetect["opal_timer_linux_find_freq()"] --> SysFreq["opal_sys_timer_get_freq()"]
    SysFreq --> CPUInfo["/proc/cpuinfo"]
    
    CPUInfo --> Timebase["timebase field<br/>(PowerPC)"]
    CPUInfo --> Bogomips["bogomips field<br/>(x86 TSC estimation)"]
    CPUInfo --> CPUMHz["cpu MHz field<br/>(Generic)"]
    CPUInfo --> ClkTck["Cpu0ClkTck field<br/>(SPARC)"]
    
    subgraph "RISC-V Specific"
        DevTree["/proc/device-tree/cpus/<br/>timebase-frequency"]
    end
    
    CPUInfo --> DevTree
    
    Timebase --> Result["Frequency in Hz"]
    Bogomips --> Result
    CPUMHz --> Result
    ClkTck --> Result
    DevTree --> Result
```

**Sources:** [opal/mca/timer/linux/timer_linux_component.c:112-204]()

## Architecture-Specific Implementations

### x86_64 Atomic Operations

The x86_64 implementation uses `cmpxchg` instructions with lock prefixes for atomic operations and supports 128-bit compare-and-swap via `cmpxchg16b`.

```mermaid
graph TD
    X86_Atomic["x86_64 Atomic Implementation"] --> MemBarriers["Memory Barriers"]
    X86_Atomic --> CompSwap["Compare and Swap"]
    X86_Atomic --> AtomicMath["Atomic Math"]
    
    MemBarriers --> MFENCE["opal_atomic_mb()<br/>mfence instruction"]
    MemBarriers --> Compiler["opal_atomic_rmb/wmb()<br/>compiler barriers"]
    
    CompSwap --> CMPXCHG32["opal_atomic_compare_exchange_strong_32()<br/>lock cmpxchgl"]
    CompSwap --> CMPXCHG64["opal_atomic_compare_exchange_strong_64()<br/>lock cmpxchgq"]
    CompSwap --> CMPXCHG16B["opal_atomic_compare_exchange_strong_128()<br/>lock cmpxchg16b"]
    
    AtomicMath --> XADD["opal_atomic_fetch_add_32/64()<br/>lock xaddl/xaddq"]
    AtomicMath --> CAS_LOOP["Other ops via CAS loop<br/>OPAL_ATOMIC_DEFINE_OP macro"]
```

**Sources:** [opal/include/opal/sys/x86_64/atomic.h:43-249]()

### ARM64 Atomic Operations

ARM64 uses load-linked/store-conditional instructions with acquire/release semantics for efficient atomic operations.

```mermaid
graph TD
    ARM_Atomic["ARM64 Atomic Implementation"] --> LoadLink["Load-Linked Instructions"]
    ARM_Atomic --> StoreCondl["Store-Conditional Instructions"]
    ARM_Atomic --> Barriers["Memory Barriers"]
    
    LoadLink --> LDAXR["ldaxr (acquire)"]
    LoadLink --> LDXR["ldxr (relaxed)"]
    
    StoreCondl --> STXR["stxr (relaxed)"]
    StoreCondl --> STLXR["stlxr (release)"]
    
    Barriers --> DMB_SY["dmb sy (full barrier)"]
    Barriers --> DMB_LD["dmb ld (read barrier)"]
    Barriers --> DMB_ST["dmb st (write barrier)"]
    
    subgraph "Compare-and-Swap Pattern"
        CAS_Loop["1: ldaxr %w0, [%2]<br/>cmp %w0, %w3<br/>bne 2f<br/>stxr %w1, %w4, [%2]<br/>cbnz %w1, 1b<br/>2:"]
    end
```

**Sources:** [opal/include/opal/sys/arm64/atomic.h:40-312]()

### PowerPC Atomic Operations

PowerPC uses load-reserve/store-conditional instructions (`lwarx`/`stwcx.`) with sophisticated memory barrier instructions.

```mermaid
graph TD
    PPC_Atomic["PowerPC Atomic Implementation"] --> LoadReserve["Load Reserve"]
    PPC_Atomic --> StoreCondl["Store Conditional"]
    PPC_Atomic --> SyncInstr["Synchronization Instructions"]
    
    LoadReserve --> LWARX["lwarx (32-bit)"]
    LoadReserve --> LDARX["ldarx (64-bit)"]
    
    StoreCondl --> STWCX["stwcx. (32-bit)"]
    StoreCondl --> STDCX["stdcx. (64-bit)"]
    
    SyncInstr --> SYNC["sync (full barrier)"]
    SyncInstr --> LWSYNC["lwsync (write barrier)"]
    SyncInstr --> ISYNC["isync (read barrier)"]
    
    subgraph "Atomic Math Macros"
        PPC_MACRO["OPAL_ATOMIC_POWERPC_DEFINE_ATOMIC_32/64<br/>Generates fetch/op functions"]
    end
```

**Sources:** [opal/include/opal/sys/powerpc/atomic.h:41-276]()

## Configuration and Detection

The build system performs comprehensive testing to determine the best atomic and timer implementations for the target platform.

### Atomic Feature Detection

```mermaid
graph LR
    ConfigASM["OPAL_CONFIG_ASM"] --> CompilerTest["Compiler Detection"]
    CompilerTest --> GCCBuiltin["OPAL_CHECK_GCC_ATOMIC_BUILTINS"]
    CompilerTest --> C11Test["OPAL_CHECK_C11_CSWAP_INT128"]
    CompilerTest --> InlineASM["OPAL_CHECK_INLINE_C_GCC"]
    
    GCCBuiltin --> Runtime128["Runtime 128-bit tests<br/>OPAL_ATOMIC_COMPARE_EXCHANGE_N_TEST_SOURCE"]
    C11Test --> LockFree["atomic_is_lock_free() checks"]
    InlineASM --> ArchTest["Architecture-specific assembly tests"]
    
    subgraph "Special Cases"
        PowerPCDisable["PowerPC 64-bit:<br/>Disable builtins by default<br/>for performance"]
        IntelDisable["Intel Compiler:<br/>Disable C11 atomics<br/>due to bugs"]
        CMPXCHG16B["x86_64: Test cmpxchg16b<br/>instruction availability"]
    end
    
    Runtime128 --> PowerPCDisable
    LockFree --> IntelDisable
    ArchTest --> CMPXCHG16B
```

**Sources:** [config/opal_config_asm.m4:270-423](), [config/opal_config_asm.m4:625-640]()

### Timer Component Selection

```mermaid
graph TD
    TimerConfig["Timer Configuration"] --> PlatformCheck["Platform Detection"]
    PlatformCheck --> LinuxCheck["Linux Platform?"]
    
    LinuxCheck -->|Yes| CPUInfoCheck["/proc/cpuinfo readable?"]
    CPUInfoCheck -->|Yes| TimerLinux["timer/linux component"]
    CPUInfoCheck -->|No| TimerBase["timer/base (generic)"]
    
    LinuxCheck -->|No| TimerBase
    
    subgraph "Supported Architectures"
        SupportedArch["i?86, x86_64, ia64, powerpc*,<br/>sparc*, aarch64, riscv64"]
    end
    
    TimerLinux --> SupportedArch
    TimerLinux --> MonotonicParam["mca_timer_base_monotonic<br/>MCA parameter"]
```

**Sources:** [opal/mca/timer/linux/configure.m4:49-59](), [opal/mca/timer/base/timer_base_open.c:38-46]()

## Integration with Communication Systems

Atomic operations and timers are fundamental to Open MPI's communication infrastructure, providing the building blocks for thread-safe data structures and performance measurement.

### Usage in Communication Layers

```mermaid
graph TD
    subgraph "Communication Components"
        PML["PML (Point-to-Point)"]
        OSC["OSC (One-Sided)"]
        COLL["Collective Operations"]
        BTL["BTL (Byte Transfer)"]
    end
    
    subgraph "Atomic Usage Patterns"
        RefCount["Reference Counting<br/>opal_atomic_add_fetch_32()"]
        StateManage["State Management<br/>opal_atomic_compare_exchange_strong()"]
        LockFree["Lock-Free Data Structures<br/>opal_atomic_compare_exchange_strong_ptr()"]
        Barriers["Memory Ordering<br/>opal_atomic_mb/rmb/wmb()"]
    end
    
    subgraph "Timer Usage Patterns"
        Profiling["Performance Profiling<br/>opal_timer_base_get_cycles()"]
        Timeouts["Timeout Handling<br/>opal_timer_base_get_usec()"]
        Benchmarks["Micro-benchmarks<br/>opal_timer_base_get_freq()"]
    end
    
    PML --> RefCount
    OSC --> StateManage
    COLL --> LockFree
    BTL --> Barriers
    
    PML --> Profiling
    OSC --> Timeouts
    COLL --> Benchmarks
```

**Sources:** [opal/include/opal/sys/atomic.h:1-468](), [opal/mca/timer/linux/timer_linux.h:28-32]()

The atomic operations ensure thread safety in multi-threaded MPI implementations, while timers enable precise measurement of communication performance and provide timeout capabilities for network operations. Together, these low-level systems form the foundation upon which Open MPI's high-performance communication infrastructure is built.

---

# Page: Out-of-Band Communication

# Out-of-Band Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opal/util/fd.c](opal/util/fd.c)
- [opal/util/fd.h](opal/util/fd.h)

</details>



## Purpose and Scope

Out-of-Band (OOB) Communication provides a TCP-based communication layer for runtime coordination and management messages in Open MPI. This system operates separately from the main MPI message passing infrastructure and enables critical coordination functions such as process startup, runtime management, and control plane communication between MPI processes and runtime daemons.

This document covers the OOB communication architecture, its role in the runtime system, and the supporting utilities that enable reliable communication. For information about the main MPI point-to-point messaging system, see [Point-to-Point Messaging](#5.1). For process management and PRRTE integration, see [Process Management](#3.2).

## OOB Communication Overview

The OOB communication system serves as the control plane for Open MPI's distributed runtime environment. Unlike MPI messages which carry application data, OOB messages handle runtime coordination, process management, and system administration tasks.

### Key Functions

| Function | Description |
|----------|-------------|
| Process Coordination | Startup synchronization and runtime state management |
| Management Messages | Control commands between runtime daemons and processes |
| Error Reporting | Propagation of error conditions across the runtime |
| Resource Management | Coordination of resource allocation and cleanup |

## OOB Architecture

```mermaid
graph TB
    subgraph "Runtime Processes"
        App1["MPI Process 1"]
        App2["MPI Process 2"]
        AppN["MPI Process N"]
    end
    
    subgraph "Runtime Daemons"
        PRRTE["PRRTE Daemon"]
        HNP["Head Node Process"]
    end
    
    subgraph "OOB Communication Layer"
        OOB_TCP["OOB TCP Component"]
        FD_Utils["File Descriptor Utilities"]
        Connection_Mgmt["Connection Management"]
    end
    
    subgraph "Network Infrastructure"
        TCP_Sockets["TCP Sockets"]
        IPv4["IPv4 Network"]
        IPv6["IPv6 Network"]
    end
    
    App1 --> OOB_TCP
    App2 --> OOB_TCP
    AppN --> OOB_TCP
    PRRTE --> OOB_TCP
    HNP --> OOB_TCP
    
    OOB_TCP --> FD_Utils
    OOB_TCP --> Connection_Mgmt
    
    FD_Utils --> TCP_Sockets
    Connection_Mgmt --> TCP_Sockets
    
    TCP_Sockets --> IPv4
    TCP_Sockets --> IPv6
```

Sources: Overall architecture inferred from the context of runtime coordination and process management systems

## File Descriptor Utilities

The OOB communication system relies on robust file descriptor utilities for reliable TCP communication. These utilities provide the foundation for network I/O operations.

### Core I/O Operations

```mermaid
graph LR
    subgraph "Application Layer"
        OOB_Msgs["OOB Messages"]
    end
    
    subgraph "File Descriptor Layer"
        opal_fd_read["opal_fd_read()"]
        opal_fd_write["opal_fd_write()"]
        opal_fd_set_cloexec["opal_fd_set_cloexec()"]
        opal_fd_get_peer_name["opal_fd_get_peer_name()"]
    end
    
    subgraph "System Layer"
        TCP_FD["TCP File Descriptors"]
        Socket_Ops["Socket Operations"]
    end
    
    OOB_Msgs --> opal_fd_read
    OOB_Msgs --> opal_fd_write
    
    opal_fd_read --> TCP_FD
    opal_fd_write --> TCP_FD
    opal_fd_set_cloexec --> TCP_FD
    opal_fd_get_peer_name --> TCP_FD
    
    TCP_FD --> Socket_Ops
```

Sources: [opal/util/fd.h:36-51](), [opal/util/fd.c:45-87]()

### Reliable I/O Functions

The `opal_fd_read()` and `opal_fd_write()` functions provide reliable, complete I/O operations that handle partial reads/writes and interrupted system calls:

| Function | Purpose | Error Handling |
|----------|---------|----------------|
| `opal_fd_read()` | Complete buffer read from fd | Handles EAGAIN, EINTR transparently |
| `opal_fd_write()` | Complete buffer write to fd | Handles EAGAIN, EINTR transparently |
| `opal_fd_set_cloexec()` | Set close-on-exec flag | Ensures fd cleanup on exec |
| `opal_fd_get_peer_name()` | Get peer IP address | IPv4/IPv6 address resolution |

Sources: [opal/util/fd.h:22-65](), [opal/util/fd.c:45-107]()

## Connection Management

### File Descriptor Properties

The OOB system uses several utility functions to manage TCP connections and validate file descriptor properties:

```mermaid
graph TB
    subgraph "File Descriptor Validation"
        Check_Regular["opal_fd_is_regular()"]
        Check_CharDev["opal_fd_is_chardev()"]
        Check_BlkDev["opal_fd_is_blkdev()"]
    end
    
    subgraph "Connection Information"
        Peer_Name["opal_fd_get_peer_name()"]
        IPv4_Addr["IPv4 Address"]
        IPv6_Addr["IPv6 Address"]
    end
    
    subgraph "File Descriptor Management"
        Set_CloseExec["opal_fd_set_cloexec()"]
        FD_Cleanup["Process Cleanup"]
    end
    
    Check_Regular --> Set_CloseExec
    Check_CharDev --> Set_CloseExec
    Check_BlkDev --> Set_CloseExec
    
    Peer_Name --> IPv4_Addr
    Peer_Name --> IPv6_Addr
    
    Set_CloseExec --> FD_Cleanup
```

Sources: [opal/util/fd.c:109-183](), [opal/util/fd.h:67-105]()

### Peer Identification

The `opal_fd_get_peer_name()` function provides network peer identification for OOB connections:

- **IPv4 Support**: Uses `AF_INET` and `inet_ntop()` for IPv4 address conversion
- **IPv6 Support**: Uses `AF_INET6` and `inet_ntop()` for IPv6 address conversion  
- **Error Handling**: Returns "Unknown" for unresolvable or invalid connections
- **Memory Management**: Returns dynamically allocated strings that must be freed by caller

Sources: [opal/util/fd.c:136-183]()

## Integration with Runtime Systems

The OOB communication layer integrates with several key runtime components:

### Process Management Integration

```mermaid
graph TB
    subgraph "PRRTE Integration"
        PRRTE_Daemon["PRRTE Daemon"]
        Process_Launch["Process Launch"]
        Status_Updates["Status Updates"]
    end
    
    subgraph "OOB Communication"
        Control_Messages["Control Messages"]
        Error_Propagation["Error Propagation"]
        Coordination["Process Coordination"]
    end
    
    subgraph "MPI Processes"
        Init_Sync["MPI_Init Synchronization"]
        Runtime_State["Runtime State"]
        Finalize_Coord["MPI_Finalize Coordination"]
    end
    
    PRRTE_Daemon --> Control_Messages
    Process_Launch --> Control_Messages
    Status_Updates --> Error_Propagation
    
    Control_Messages --> Init_Sync
    Error_Propagation --> Runtime_State
    Coordination --> Finalize_Coord
```

Sources: Integration patterns inferred from process management and runtime coordination requirements

### Network Protocol Support

The OOB TCP component provides reliable communication over standard network protocols:

| Protocol | Address Family | Support Level |
|----------|----------------|---------------|
| IPv4 | `AF_INET` | Full support with `inet_ntop()` conversion |
| IPv6 | `AF_INET6` | Conditional support based on `OPAL_ENABLE_IPV6` |
| TCP | Socket-based | Reliable, connection-oriented transport |

Sources: [opal/util/fd.c:158-175]()

## Error Handling and Reliability

The OOB communication system implements robust error handling for network operations:

### I/O Error Management

- **Partial Operations**: Both `opal_fd_read()` and `opal_fd_write()` handle partial I/O operations by looping until completion
- **Signal Interruption**: EINTR errors are handled transparently by retrying the operation
- **Resource Blocking**: EAGAIN errors are handled by retrying the operation
- **Connection Termination**: Zero-byte reads are detected and reported as `OPAL_ERR_TIMEOUT`

### Return Codes

| Return Code | Meaning | Usage |
|-------------|---------|-------|
| `OPAL_SUCCESS` | Operation completed successfully | Normal completion |
| `OPAL_ERR_TIMEOUT` | Connection closed before completion | EOF detected |
| `OPAL_ERR_IN_ERRNO` | System error occurred | Check errno for details |

Sources: [opal/util/fd.c:45-87]()