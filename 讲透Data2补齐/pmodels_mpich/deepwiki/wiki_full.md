# Page: MPICH Overview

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

# Page: Build System and Configuration

# Build System and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile.am](Makefile.am)
- [autogen.sh](autogen.sh)
- [confdb/aclocal_modules.m4](confdb/aclocal_modules.m4)
- [configure.ac](configure.ac)
- [examples/Makefile.am](examples/Makefile.am)
- [examples/cuda/cudapi.cu](examples/cuda/cudapi.cu)
- [examples/ircpi.c](examples/ircpi.c)
- [maint/Makefile.mk](maint/Makefile.mk)
- [maint/alias_mancnst](maint/alias_mancnst)
- [maint/configure.ac](maint/configure.ac)
- [maint/createhtmlindex](maint/createhtmlindex)
- [maint/getfuncstack.in](maint/getfuncstack.in)
- [src/env/Makefile.mk](src/env/Makefile.mk)
- [src/env/mpicc.txt](src/env/mpicc.txt)
- [src/env/mpicxx.txt](src/env/mpicxx.txt)
- [src/env/mpifort.txt](src/env/mpifort.txt)
- [src/mpi/Makefile.mk](src/mpi/Makefile.mk)
- [src/mpi/debugger/Makefile.mk](src/mpi/debugger/Makefile.mk)
- [src/mpi/romio/Makefile.am](src/mpi/romio/Makefile.am)
- [src/mpi/romio/adio/common/malloc.c](src/mpi/romio/adio/common/malloc.c)
- [src/mpi/romio/adio/common/status_setb.c](src/mpi/romio/adio/common/status_setb.c)
- [src/mpi/romio/autogen.sh](src/mpi/romio/autogen.sh)
- [src/mpi/romio/configure.ac](src/mpi/romio/configure.ac)
- [src/mpi/romio/mpi-io/Makefile.mk](src/mpi/romio/mpi-io/Makefile.mk)
- [src/mpl/configure.ac](src/mpl/configure.ac)
- [src/pm/hydra/autogen.sh](src/pm/hydra/autogen.sh)
- [src/pm/hydra/configure.ac](src/pm/hydra/configure.ac)
- [test/mpi/configure.ac](test/mpi/configure.ac)

</details>



This document covers MPICH's build system architecture, configuration process, and code generation infrastructure. The build system is responsible for configuring MPICH for different platforms, generating language bindings, managing external dependencies, and coordinating the compilation of all MPICH components.

For information about testing and validation, see [Testing and Validation](#6).

## Overview

MPICH uses a sophisticated build system based on GNU autotools (autoconf and automake) with extensive code generation capabilities. The system manages a complex hierarchy of components including multiple communication devices, language bindings, external libraries, and platform-specific adaptations.

### Build System Architecture

```mermaid
graph TB
    subgraph "Configuration Phase"
        AUTOGEN["autogen.sh<br/>Bootstrap Script"]
        MAIN_CONFIGURE["configure.ac<br/>Main Configuration"]
        GEN_CODE["Code Generation<br/>Python Scripts"]
    end
    
    subgraph "Module Configuration"
        MPL_CFG["src/mpl/configure.ac<br/>MPL Configuration"]
        HYDRA_CFG["src/pm/hydra/configure.ac<br/>Hydra Configuration"] 
        ROMIO_CFG["src/mpi/romio/configure.ac<br/>ROMIO Configuration"]
        TEST_CFG["test/mpi/configure.ac<br/>Test Configuration"]
    end
    
    subgraph "Generated Code"
        BINDINGS["Language Bindings<br/>C/C++/Fortran"]
        API_CODE["MPI API Functions<br/>Generated C Code"]
        MAKEFILES["Makefile Infrastructure<br/>Automake Files"]
    end
    
    subgraph "External Dependencies"
        HWLOC["HWLOC<br/>Hardware Topology"]
        OFI["libfabric/OFI<br/>Network Module"]
        UCX["UCX<br/>Network Module"]
        YAKSA["YAKSA<br/>Datatype Engine"]
    end
    
    AUTOGEN --> MAIN_CONFIGURE
    MAIN_CONFIGURE --> GEN_CODE
    MAIN_CONFIGURE --> MPL_CFG
    MAIN_CONFIGURE --> HYDRA_CFG
    MAIN_CONFIGURE --> ROMIO_CFG
    MAIN_CONFIGURE --> TEST_CFG
    
    GEN_CODE --> BINDINGS
    GEN_CODE --> API_CODE
    GEN_CODE --> MAKEFILES
    
    MAIN_CONFIGURE --> HWLOC
    MAIN_CONFIGURE --> OFI
    MAIN_CONFIGURE --> UCX
    MAIN_CONFIGURE --> YAKSA
```

Sources: [configure.ac:1-866](), [autogen.sh:1-851](), [Makefile.am:1-400]()

## Configuration Process

The MPICH build process follows a structured sequence of phases, each handling specific aspects of the configuration.

### Configuration Phases

The main configuration process is outlined in the top-level `configure.ac`:

1. **Module Prerequisites** - Execute `mpichprereq` scripts from each module
2. **Compiler Characteristics** - Determine compiler features and capabilities  
3. **Module Setup and Configuration** - Run `setup_<module>` scripts and configure submodules
4. **MPI Feature Determination** - Set MPI-specific features and characteristics

```mermaid
graph TD
    START["./configure"] --> PREREQ["PAC_SUBCFG_DO_PREREQ<br/>Module Prerequisites"]
    PREREQ --> COMPILER["Compiler Detection<br/>AC_PROG_CC/CXX/FC"]
    COMPILER --> MODULES["Module Configuration<br/>Submodule configure"]
    MODULES --> FEATURES["MPI Features<br/>Device Selection"]
    FEATURES --> CODEGEN["Code Generation<br/>Language Bindings"]
    CODEGEN --> OUTPUT["Generated Files<br/>Makefiles & Headers"]
    
    subgraph "Key Variables Set"
        DEVICE_VAR["device_name<br/>device_args"]
        THREAD_VAR["enable_threads<br/>thread_cs"]
        LANG_VAR["enable_fortran<br/>enable_cxx"]
    end
    
    PREREQ --> DEVICE_VAR
    COMPILER --> THREAD_VAR
    MODULES --> LANG_VAR
```

Sources: [configure.ac:19-91](), [configure.ac:858-860]()

### Device and Module Selection

The build system supports multiple communication devices and their configuration:

```mermaid
graph LR
    CONFIG["--with-device"] --> PARSE["Device Parsing<br/>device_name/device_args"]
    PARSE --> CH4["CH4 Device<br/>Modern Architecture"]
    PARSE --> CH3["CH3 Device<br/>Legacy Architecture"]
    
    subgraph "CH4 Configuration"
        CH4 --> OFI_MOD["OFI Netmod<br/>--with-libfabric"]
        CH4 --> UCX_MOD["UCX Netmod<br/>--with-ucx"]
        CH4 --> SHM_MOD["Shared Memory<br/>POSIX/IPC"]
    end
    
    subgraph "Device Variables"
        DEVICE_NAME["device_name<br/>extract from --with-device"]
        DEVICE_ARGS["device_args<br/>device-specific options"]
        DEVICE_DIR["devicedir<br/>src/mpid/device_name"]
    end
    
    PARSE --> DEVICE_NAME
    PARSE --> DEVICE_ARGS
    PARSE --> DEVICE_DIR
```

Sources: [configure.ac:834-856](), [configure.ac:840-852]()

## Code Generation Infrastructure

MPICH employs extensive code generation to create language bindings, API functions, and configuration headers.

### Language Binding Generation

The build system generates bindings for multiple programming languages using Python scripts:

```mermaid
graph TB
    subgraph "Code Generation Scripts"
        PYTHON_CHECK["check_python3()<br/>Python 3 Detection"]
        F77_GEN["fn_f77()<br/>maint/gen_binding_f77.py"]
        F08_GEN["fn_f08()<br/>maint/gen_binding_f08.py"]
        CXX_GEN["fn_cxx()<br/>buildiface script"]
        C_GEN["fn_gen_binding_c()<br/>maint/gen_binding_c.py"]
    end
    
    subgraph "Generated Outputs"
        F77_BIND["Fortran 77 Bindings<br/>mpif.h interface"]
        F08_BIND["Fortran 08 Bindings<br/>use mpi_f08 interface"]
        CXX_BIND["C++ Bindings<br/>MPI namespace"]
        C_API["C API Functions<br/>MPI_* and PMPI_*"]
    end
    
    PYTHON_CHECK --> F77_GEN
    PYTHON_CHECK --> F08_GEN
    PYTHON_CHECK --> C_GEN
    
    F77_GEN --> F77_BIND
    F08_GEN --> F08_BIND
    CXX_GEN --> CXX_BIND
    C_GEN --> C_API
```

Sources: [autogen.sh:479-530](), [autogen.sh:236-271](), [configure.ac:730-743]()

### Build Configuration Variables

Key configuration variables control various aspects of the build:

| Variable | Purpose | Default |
|----------|---------|---------|
| `device_name` | Communication device (ch3/ch4) | ch4 |
| `enable_threads` | Threading support level | default |
| `enable_fortran` | Fortran binding support | yes |
| `enable_romio` | ROMIO I/O implementation | yes |
| `with_pm` | Process manager selection | hydra |
| `enable_fast` | Optimization level | O2 |

Sources: [configure.ac:512-514](), [configure.ac:516-528](), [configure.ac:436-450]()

## External Dependencies and Submodules

MPICH integrates several external libraries and submodules, each with their own configuration requirements.

### External Library Configuration

```mermaid
graph TB
    subgraph "Core Dependencies"
        MPL["MPL (MPICH Portable Layer)<br/>src/mpl/"]
        HWLOC["HWLOC<br/>modules/hwloc/"]
        YAKSA["YAKSA<br/>Datatype Engine"]
    end
    
    subgraph "Network Libraries"
        OFI["libfabric (OFI)<br/>modules/libfabric/"]
        UCX["UCX<br/>modules/ucx/"]
        JSON["JSON-C<br/>modules/json-c/"]
    end
    
    subgraph "Configuration Macros"
        MPL_CFG["PAC_CONFIG_MPL<br/>confdb/aclocal_modules.m4"]
        HWLOC_CFG["PAC_CONFIG_HWLOC<br/>Embedded/System Detection"]
        OFI_CFG["PAC_CHECK_HEADER_LIB_OPTIONAL<br/>Capability Detection"]
    end
    
    MPL --> MPL_CFG
    HWLOC --> HWLOC_CFG
    OFI --> OFI_CFG
    UCX --> OFI_CFG
```

Sources: [confdb/aclocal_modules.m4:14-56](), [autogen.sh:190-234](), [configure.ac:859]()

### Module Directory Structure

The `autogen.sh` script coordinates configuration across multiple submodules:

```mermaid
graph TD
    subgraph "Submodule Sync Process"
        CONFDB_SYNC["sync_external confdb<br/>Distribute confdb/ to submodules"]
        MPL_SYNC["sync_external src/mpl<br/>MPL to hydra/romio/pmi"]
        VERSION_SYNC["Copy maint/version.m4<br/>Version info distribution"]
    end
    
    subgraph "Target Directories"
        SRC_MPL["src/mpl/confdb"]
        HYDRA_MPL["src/pm/hydra/modules/mpl"]
        ROMIO_MPL["src/mpi/romio/mpl"]
        PMI_MPL["src/pmi/mpl"]
    end
    
    CONFDB_SYNC --> SRC_MPL
    MPL_SYNC --> HYDRA_MPL
    MPL_SYNC --> ROMIO_MPL
    MPL_SYNC --> PML_MPL
    VERSION_SYNC --> SRC_MPL
```

Sources: [autogen.sh:288-358](), [autogen.sh:276-286]()

## Build Targets and Library Structure

MPICH's build system creates multiple libraries and executables with complex interdependencies.

### Library Build Configuration

The main Makefile structure defines several key libraries:

```mermaid
graph TB
    subgraph "Core Libraries"
        LIBMPI["lib@MPILIBNAME@.la<br/>Main MPI Library"]
        LIBPMPI["lib@PMPILIBNAME@.la<br/>Profiling Interface"]
        LIBMPIFORT["lib@MPIFCLIBNAME@.la<br/>Fortran Bindings"]
        LIBMPICXX["lib@MPICXXLIBNAME@.la<br/>C++ Bindings"]
    end
    
    subgraph "Convenience Libraries"
        PMPI_CONV["pmpi_convenience_libs<br/>MPL, HWLOC, YAKSA, PMI"]
        MPI_CONV["mpi_convenience_libs<br/>ROMIO and device-specific"]
    end
    
    subgraph "Source Categories"
        MPI_SRC["mpi_sources<br/>Public MPI functions"]
        CORE_SRC["mpi_core_sources<br/>Internal implementation"]
        CXX_SRC["mpi_cxx_sources<br/>C++ specific code"]
    end
    
    LIBPMPI --> PMPI_CONV
    LIBMPI --> LIBPMPI
    LIBMPI --> MPI_CONV
    
    LIBPMPI --> MPI_SRC
    LIBPMPI --> CORE_SRC
    LIBMPI --> MPI_SRC
    LIBMPIFORT --> LIBMPI
    LIBMPICXX --> LIBMPI
    LIBMPICXX --> CXX_SRC
```

Sources: [Makefile.am:136-161](), [Makefile.am:55-61](), [Makefile.am:123-128]()

### Compilation Wrapper Scripts

The build system generates MPI compiler wrapper scripts with platform-specific configurations:

```mermaid
graph LR
    subgraph "Wrapper Generation"
        SHELL_SELECT["shell selection<br/>bash vs sh"]
        TEMPLATE_COPY["Template Copy<br/>mpicc.shell → mpicc"]
        INSTALL_HOOK["install-exec-hook<br/>Runtime Path Setup"]
    end
    
    subgraph "Generated Wrappers"
        MPICC["mpicc<br/>C Compiler Wrapper"]
        MPICXX["mpicxx<br/>C++ Compiler Wrapper"]
        MPIFORT["mpifort<br/>Fortran Wrapper"]
    end
    
    subgraph "Configuration Files"
        CONF_FILE["mpixxx_opts.conf<br/>Default Options"]
        CC_CONF["cc_shlib.conf<br/>Shared Library Config"]
        PATHS["Path Substitution<br/>__PREFIX_TO_BE_FILLED__"]
    end
    
    SHELL_SELECT --> TEMPLATE_COPY
    TEMPLATE_COPY --> MPICC
    TEMPLATE_COPY --> MPICXX
    TEMPLATE_COPY --> MPIFORT
    
    INSTALL_HOOK --> PATHS
    CONF_FILE --> MPICC
    CC_CONF --> MPICC
```

Sources: [src/env/Makefile.mk:26-38](), [Makefile.am:239-263](), [Makefile.am:245-256]()

## Test Suite Integration

The build system includes comprehensive test suite configuration and execution capabilities.

### Test Configuration Architecture

```mermaid
graph TB
    subgraph "Test Suite Structure"
        TEST_CONFIGURE["test/mpi/configure.ac<br/>Test Configuration"]
        DTPOOLS["DTPools Integration<br/>Datatype Testing"]
        GPU_TESTS["GPU Test Detection<br/>CUDA/HIP/Level-Zero"]
    end
    
    subgraph "Test Categories"
        BASIC_TESTS["Basic MPI Tests<br/>testlist"]
        GPU_TESTLIST["GPU Tests<br/>testlist.gpu"]
        COLLALGO_TESTS["Collective Algorithm Tests<br/>testlist.collalgo"]
        DTP_TESTS["DTPools Tests<br/>testlist.dtp"]
    end
    
    subgraph "Configuration Detection"
        MPI_DETECT["MPI Implementation Detection<br/>MPICH vs Others"]
        DEVICE_DETECT["Device Detection<br/>ch4:ofi, ch4:ucx, ch3"]
        FEATURE_DETECT["Feature Detection<br/>ROMIO, threading, etc."]
    end
    
    TEST_CONFIGURE --> BASIC_TESTS
    DTPOOLS --> DTP_TESTS
    GPU_TESTS --> GPU_TESTLIST
    
    MPI_DETECT --> DEVICE_DETECT
    DEVICE_DETECT --> FEATURE_DETECT
    FEATURE_DETECT --> BASIC_TESTS
```

Sources: [test/mpi/configure.ac:466-515](), [test/mpi/configure.ac:900-920](), [test/mpi/configure.ac:135-175]()

The MPICH build system represents a sophisticated integration of autotools, code generation, and module management that enables MPICH to support diverse platforms, devices, and programming language interfaces while maintaining a unified configuration and build experience.

---

# Page: Installation and Usage

# Installation and Usage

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



This page provides comprehensive guidance for installing MPICH from source, configuring build options, and basic usage patterns for running MPI applications. For details about the internal build system and code generation, see [Build System and Configuration](#1.1). For information about the core MPI implementation architecture, see [Core MPI Implementation](#2).

## Prerequisites and System Requirements

MPICH requires several components for successful installation and operation:

**Required Components:**
- C99-compliant C compiler (gcc, icc, clang, etc.)
- Perl interpreter
- Unix-like operating system (Linux, macOS, FreeBSD, etc.)

**Optional Components:**
- C++ compiler for C++ MPI bindings (`--disable-cxx` to skip)
- Fortran 77/90+ compiler for Fortran bindings (`--disable-fortran` to skip)
- Python 3 for Fortran binding generation (when F08 is enabled)

The build system automatically detects available compilers and adapts the configuration accordingly. MPICH has been extensively tested on Linux systems and supports various architectures including x86_64, ARM, and specialized HPC platforms.

Sources: [README.vin:47-72](), [doc/installguide/install.tex.vin:125-138]()

## Basic Installation Process

### Installation Workflow

```mermaid
flowchart TD
    SOURCE["Source Tarball<br/>mpich-X.Y.Z.tar.gz"] --> EXTRACT["Extract Source"]
    EXTRACT --> BUILDDIR["Create Build Directory<br/>(optional VPATH build)"]
    BUILDDIR --> CONFIGURE["./configure --prefix=/install/path"]
    CONFIGURE --> MAKE["make"]
    MAKE --> INSTALL["make install"]
    INSTALL --> BINARIES["Installed Binaries<br/>mpicc, mpiexec, etc."]
    
    CONFIGURE --> AUTOTOOLS["Autotools Processing<br/>configure.ac → Makefiles"]
    AUTOTOOLS --> CODEGEN["Code Generation<br/>Bindings, APIs, Headers"]
    CODEGEN --> MAKE
```

### Step-by-Step Installation

**1. Extract and Prepare Source:**
```bash
tar xzf mpich-X.Y.Z.tar.gz
cd mpich-X.Y.Z
mkdir /path/to/install  # Installation directory
```

**2. Configure the Build:**
```bash
./configure --prefix=/path/to/install
```

**3. Build and Install:**
```bash
make
make install
```

**4. Update Environment:**
```bash
export PATH=/path/to/install/bin:$PATH
export LD_LIBRARY_PATH=/path/to/install/lib:$LD_LIBRARY_PATH
```

The build process generates essential wrapper scripts (`mpicc`, `mpicxx`, `mpifort`) and the runtime launcher (`mpiexec`) in the installation's `bin/` directory.

Sources: [README.vin:74-196](), [doc/installguide/install.tex.vin:146-249]()

## Core Configuration Options

### Device and Network Module Selection

```mermaid
flowchart LR
    CONFIG["./configure"] --> DEVICE_CHOICE{Device Selection}
    
    DEVICE_CHOICE -->|"--with-device=ch4:ofi"| CH4_OFI["CH4 + OFI Netmod"]
    DEVICE_CHOICE -->|"--with-device=ch4:ucx"| CH4_UCX["CH4 + UCX Netmod"] 
    DEVICE_CHOICE -->|"--with-device=ch3"| CH3["CH3 Device (Legacy)"]
    DEVICE_CHOICE -->|"Auto-detect"| AUTO["System Detection<br/>Prefers CH4:OFI"]
    
    CH4_OFI --> OFI_LIB["libfabric Integration"]
    CH4_UCX --> UCX_LIB["UCX Library Integration"]
    CH3 --> NEMESIS["Nemesis Channel<br/>(TCP + SHM)"]
    
    OFI_LIB --> PROVIDERS["Provider Support<br/>sockets, verbs, psm2, etc."]
    UCX_LIB --> UCX_TRANS["UCX Transports<br/>rc, ud, shm, etc."]
```

**Essential Configuration Options:**

| Option | Purpose | Default |
|--------|---------|---------|
| `--prefix=/path` | Installation directory | `/usr/local` |
| `--with-device=ch4:ofi` | Use CH4 device with OFI netmod | Auto-detected |
| `--with-device=ch4:ucx` | Use CH4 device with UCX netmod | - |
| `--with-pm=hydra` | Process manager selection | `hydra` |
| `--enable-shared` | Build shared libraries | Enabled |
| `--enable-fast=O3` | Optimization level | `-O2` |

**Compiler Selection:**
```bash
./configure CC=gcc CXX=g++ FC=gfortran \
           --prefix=/opt/mpich
```

**Network Library Integration:**
```bash
# OFI with custom libfabric
./configure --with-device=ch4:ofi \
           --with-libfabric=/path/to/libfabric

# UCX with custom installation  
./configure --with-device=ch4:ucx \
           --with-ucx=/path/to/ucx
```

Sources: [README.vin:102-114](), [README.vin:476-534](), [doc/installguide/install.tex.vin:437-467]()

## Testing Installation

### Basic Verification

**1. Check Installation:**
```bash
which mpicc mpiexec
mpicc --version
mpiexec --version
```

**2. Compile Test Program:**
```bash
# Use built-in examples
cd /path/to/install/share/doc/mpich/examples
mpicc -o cpi cpi.c

# Or create simple test
cat > hello.c << EOF
#include <mpi.h>
#include <stdio.h>
int main(int argc, char *argv[]) {
    MPI_Init(&argc, &argv);
    int rank; MPI_Comm_rank(MPI_COMM_WORLD, &rank);
    printf("Hello from rank %d\n", rank);
    MPI_Finalize();
    return 0;
}
EOF
mpicc -o hello hello.c
```

**3. Run Test Application:**
```bash
# Single node execution
mpiexec -n 4 ./hello

# Multi-node with hostfile
mpiexec -f hostfile -n 8 ./cpi
```

### Comprehensive Test Suite

**Run Full Test Suite:**
```bash
make testing
```

This executes the complete MPICH test suite and generates results in `test/summary.xml`. The test suite validates:
- Point-to-point communication
- Collective operations  
- RMA (Remote Memory Access)
- MPI-IO functionality
- Dynamic processes
- Thread safety

Sources: [README.vin:202-234](), [README.vin:602-618]()

## Runtime Components and Usage

### MPI Application Execution Model

```mermaid
flowchart TD
    USER["User Application"] --> MPIEXEC["mpiexec<br/>(Process Manager)"]
    MPIEXEC --> HYDRA["Hydra Process Manager"]
    MPIEXEC --> GFORKER["gforker<br/>(Single-node)"]
    
    HYDRA --> LAUNCHER{Launcher Detection}
    LAUNCHER -->|SSH/RSH| SSH_LAUNCH["SSH/RSH Launch"]
    LAUNCHER -->|SLURM| SLURM_LAUNCH["SLURM Integration"]
    LAUNCHER -->|PBS| PBS_LAUNCH["PBS Integration"]
    
    SSH_LAUNCH --> PROCESSES["MPI Processes"]
    SLURM_LAUNCH --> PROCESSES
    PBS_LAUNCH --> PROCESSES
    GFORKER --> PROCESSES
    
    PROCESSES --> MPICH_LIB["MPICH Library<br/>libmpi.so"]
    MPICH_LIB --> DEVICE_LAYER["Device Layer<br/>CH4/CH3"]
    DEVICE_LAYER --> NETWORK["Network Module<br/>OFI/UCX/Nemesis"]
```

### Process Management

**Hydra Process Manager (Default):**
- Supports various launchers: SSH, SLURM, PBS, LSF
- Automatic launcher detection
- Process binding and topology awareness
- Fault tolerance capabilities

**Basic mpiexec Usage:**
```bash
# Standard execution
mpiexec -n 4 ./application

# With hostfile
mpiexec -f hosts -n 8 ./application

# Process binding
mpiexec -n 4 -bind-to core ./application

# Environment variables
mpiexec -n 4 -env OMP_NUM_THREADS 2 ./application
```

**Hostfile Format:**
```
node1
node2:4      # 4 processes on node2  
node3:2      # 2 processes on node3
node4:1      # 1 process on node4
```

Sources: [README.vin:197-232](), [doc/userguide/user.tex.vin:94-106](), [doc/userguide/user.tex.vin:229-270]()

## Advanced Configuration

### Performance and Optimization Options

**Compiler Optimization:**
```bash
# Maximum performance build
./configure --enable-fast=O3,ndebug \
           --disable-error-checking \
           --without-timing \
           --without-mpit-pvars

# Debug build  
./configure --enable-g=dbg,mem,log \
           --enable-debuginfo
```

**GPU Support:**
```bash
# CUDA integration
./configure --with-cuda=/usr/local/cuda

# Intel GPU (Level Zero)
./configure --with-ze=/path/to/level-zero

# AMD GPU (HIP)  
./configure --with-hip=/opt/rocm
```

**Thread Safety:**
```bash
# Enable MPI_THREAD_MULTIPLE
./configure --enable-threads=multiple
```

### Capability Sets and Feature Selection

MPICH uses "capability sets" in CH4 to optimize for specific network features:

```bash
# OFI provider-specific optimization
./configure --with-device=ch4:ofi:verbs
./configure --with-device=ch4:ofi:psm2

# UCX optimization
./configure --with-device=ch4:ucx
```

The build system automatically detects available features and generates optimized code paths based on the selected configuration.

Sources: [README.vin:345-369](), [README.vin:535-556](), [README.vin:825-884]()

## Troubleshooting Common Issues

### Configuration Problems

**Missing Dependencies:**
- **libfabric not found:** Use `--with-libfabric=/path/to/libfabric`
- **UCX not found:** Use `--with-ucx=/path/to/ucx`  
- **Compiler issues:** Explicitly set `CC`, `CXX`, `FC` variables

**Build Failures:**
- Check `config.log` for detailed error information
- Use `make V=1` for verbose build output
- Ensure all prerequisites are installed

**Runtime Issues:**
- **Permission denied:** Check SSH key setup for multi-node runs
- **Library not found:** Verify `LD_LIBRARY_PATH` includes MPICH lib directory
- **Process startup failures:** Check hostfile format and network connectivity

### Version Compatibility

Current MPICH version is defined in [maint/version.m4:17]() as `5.0.0a1`. The ABI version information is maintained in [maint/version.m4:41-44]() for library compatibility tracking.

Sources: [README.vin:238-291](), [maint/version.m4:17-46]()

## Integration with HPC Systems

MPICH provides native integration with common HPC resource managers:

**SLURM Integration:**
```bash
# Native SLURM support via Hydra
salloc -N 4 -n 16 mpiexec ./application

# Direct srun usage
./configure --with-pmi=slurm --with-pm=no
srun -n 16 ./application
```

**PBS Integration:**
```bash
# Via Hydra PBS launcher
mpiexec -n 16 ./application  # Auto-detects PBS environment
```

The Hydra process manager automatically detects the available resource manager and adapts its launching strategy accordingly.

Sources: [README.vin:576-587](), [doc/userguide/user.tex.vin:394-419]()

---

# Page: Core MPI Implementation

# Core MPI Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [maint/gen_abi.py](maint/gen_abi.py)
- [maint/gen_binding_c.py](maint/gen_binding_c.py)
- [maint/gen_binding_f08.py](maint/gen_binding_f08.py)
- [maint/gen_binding_f77.py](maint/gen_binding_f77.py)
- [maint/gen_binding_f90.py](maint/gen_binding_f90.py)
- [maint/local_python/__init__.py](maint/local_python/__init__.py)
- [maint/local_python/binding_c.py](maint/local_python/binding_c.py)
- [maint/local_python/binding_common.py](maint/local_python/binding_common.py)
- [maint/local_python/binding_f08.py](maint/local_python/binding_f08.py)
- [maint/local_python/binding_f90.py](maint/local_python/binding_f90.py)
- [maint/local_python/mpi_api.py](maint/local_python/mpi_api.py)
- [src/binding/abi/mpi_abi.h](src/binding/abi/mpi_abi.h)
- [src/binding/abi/mpi_abi_util.h](src/binding/abi/mpi_abi_util.h)
- [src/binding/c/abi_api.txt](src/binding/c/abi_api.txt)
- [src/binding/c/async_api.txt](src/binding/c/async_api.txt)
- [src/binding/c/io_api.txt](src/binding/c/io_api.txt)
- [src/binding/c/part_api.txt](src/binding/c/part_api.txt)
- [src/binding/custom_mapping.txt](src/binding/custom_mapping.txt)
- [src/binding/fortran/use_mpi/mpi.f90](src/binding/fortran/use_mpi/mpi.f90)
- [src/include/mpi.h.in](src/include/mpi.h.in)
- [src/include/mpiimpl.h](src/include/mpiimpl.h)
- [src/include/mpir_err.h](src/include/mpir_err.h)
- [src/include/mpir_progress_hook.h](src/include/mpir_progress_hook.h)
- [src/mpi/errhan/baseerrnames.txt](src/mpi/errhan/baseerrnames.txt)
- [src/mpi/errhan/errnames.txt](src/mpi/errhan/errnames.txt)
- [src/mpi/errhan/errutil.c](src/mpi/errhan/errutil.c)
- [src/util/mpir_async_things.c](src/util/mpir_async_things.c)
- [src/util/mpir_async_things.h](src/util/mpir_async_things.h)
- [src/util/mpir_progress_hook.c](src/util/mpir_progress_hook.c)

</details>



The Core MPI Implementation forms the fundamental layer of MPICH that provides the essential MPI functionality, data structures, and API bindings. This layer sits between the public MPI API and the communication device layer, implementing core MPI concepts like communicators, datatypes, requests, and error handling. The implementation is centered around the `mpiimpl.h` header which defines the structure and includes for the entire core layer.

## Core Implementation Structure

### mpiimpl.h Organization

The core implementation is structured around `mpiimpl.h`, which organizes includes and declarations in a specific order to manage dependencies:

```mermaid
flowchart TD
    subgraph "mpiimpl.h Structure"
        Part1["Part 1: Independent Headers<br/>mpl.h, mpi.h, mpir_pmi.h"]
        Part2["Part 2: Forward Declarations<br/>MPIR_Request, MPIR_Comm, MPIR_Datatype, etc."]
        Part3["Part 3: Device Independent Headers<br/>mpir_misc.h, mpir_objects.h, mpir_err.h, etc."]
        Part4["Part 4: Device Pre Declaration<br/>mpidpre.h"]
        Part5["Part 5: Device Dependent Headers<br/>mpir_comm.h, mpir_request.h, mpir_datatype.h, etc."]
        Part6["Part 6: Device Post Functionality<br/>mpidpost.h"]
    end
    
    Part1 --> Part2
    Part2 --> Part3
    Part3 --> Part4
    Part4 --> Part5
    Part5 --> Part6
    
    subgraph "Key Core Headers"
        mpir_comm["mpir_comm.h<br/>Communicator management"]
        mpir_request["mpir_request.h<br/>Request lifecycle"]
        mpir_datatype["mpir_datatype.h<br/>Datatype handling"]
        mpir_err["mpir_err.h<br/>Error handling"]
        mpir_coll["mpir_coll.h<br/>Collective operations"]
    end
    
    Part5 --> mpir_comm
    Part5 --> mpir_request
    Part5 --> mpir_datatype
    Part3 --> mpir_err
    Part5 --> mpir_coll
```

Sources: [src/include/mpiimpl.h:9-32](), [src/include/mpiimpl.h:154-234]()

### API Binding Architecture

The core implementation provides language bindings through generated wrapper functions:

```mermaid
flowchart LR
    subgraph "Application Level"
        App["MPI Application"]
    end
    
    subgraph "Generated Bindings"
        CBinding["C Bindings<br/>MPI_Send, MPI_Recv, etc."]
        F77Binding["F77 Bindings<br/>mpi_send_, mpi_recv_, etc."]
        F08Binding["F08 Bindings<br/>mpi_f08 module"]
    end
    
    subgraph "Core Implementation"
        MPIR_Funcs["MPIR_* Implementation Functions<br/>MPIR_Send_impl, MPIR_Recv_impl"]
        Objects["MPIR_* Objects<br/>MPIR_Comm, MPIR_Request, MPIR_Datatype"]
    end
    
    subgraph "Device Interface"
        MPID_Funcs["MPID_* Device Functions<br/>MPID_Send, MPID_Recv"]
    end
    
    App --> CBinding
    App --> F77Binding  
    App --> F08Binding
    
    CBinding --> MPIR_Funcs
    F77Binding --> MPIR_Funcs
    F08Binding --> MPIR_Funcs
    
    MPIR_Funcs --> Objects
    MPIR_Funcs --> MPID_Funcs
```

Sources: [maint/local_python/binding_c.py:16-117](), [src/include/mpiimpl.h:36-54]()

## Core Subsystems Overview

The core implementation provides fundamental subsystems that are detailed in the following child sections:

| Subsystem | Purpose | Detailed Coverage |
|-----------|---------|-------------------|
| **API Bindings** | Language-specific MPI interfaces | [MPI API and Language Bindings](#2.1) |
| **Init/Finalize** | MPI environment setup and teardown | [Initialization and Finalization](#2.2) |
| **Request Management** | Non-blocking operation tracking | [Request Management](#2.3) |
| **Communicators** | Communication context management | [Communicator Management](#2.4) |
| **Datatypes** | Data layout and type handling | [Datatype System](#2.5) |
| **Collectives** | Group communication operations | [Collective Operations](#2.6) |

### Core Subsystem Dependencies

```mermaid
graph TB
    subgraph "Core Structures (MPIR_*)"
        MPIR_Comm["MPIR_Comm<br/>Communicator objects"]
        MPIR_Request["MPIR_Request<br/>Operation requests"]
        MPIR_Datatype["MPIR_Datatype<br/>Type descriptions"]
        MPIR_Errhandler["MPIR_Errhandler<br/>Error handlers"]
    end
    
    subgraph "Core Services"
        MPIR_Err_create_code["MPIR_Err_create_code()<br/>Error reporting"]
        MPIR_Init_impl["MPIR_Init_impl()<br/>Initialization"]
        MPIR_Progress["MPIR_Progress()<br/>Operation progress"]
    end
    
    subgraph "Generated Bindings"
        MPI_Send["MPI_Send()"]
        MPI_Recv["MPI_Recv()"]
        MPI_Bcast["MPI_Bcast()"]
    end
    
    MPIR_Init_impl --> MPIR_Comm
    MPIR_Init_impl --> MPIR_Datatype
    MPIR_Init_impl --> MPIR_Errhandler
    
    MPI_Send --> MPIR_Comm
    MPI_Send --> MPIR_Datatype
    MPI_Send --> MPIR_Request
    MPI_Send --> MPIR_Err_create_code
    
    MPI_Recv --> MPIR_Comm
    MPI_Recv --> MPIR_Datatype
    MPI_Recv --> MPIR_Request
    
    MPI_Bcast --> MPIR_Comm
    MPI_Bcast --> MPIR_Datatype
    MPI_Bcast --> MPIR_Progress
```

Sources: [src/include/mpiimpl.h:127-149](), [src/include/mpiimpl.h:198-225]()

## Core Data Structures

The core implementation defines several key data structures that represent the fundamental MPI objects:

| Structure | Purpose | Header Definition |
|-----------|---------|-------------------|
| `MPIR_Comm` | Represents MPI communicators | [src/include/mpiimpl.h:130-131]() |
| `MPIR_Datatype` | Represents MPI datatypes | [src/include/mpiimpl.h:133-134]() |
| `MPIR_Request` | Represents non-blocking operation requests | [src/include/mpiimpl.h:127-128]() |
| `MPIR_Win` | Represents windows for one-sided operations | [src/include/mpiimpl.h:136-137]() |
| `MPIR_Info` | Represents MPI_Info objects | [src/include/mpiimpl.h:139-140]() |
| `MPIR_Group` | Represents process groups | [src/include/mpiimpl.h:142-143]() |
| `MPIR_Errhandler` | Represents error handlers | [src/include/mpiimpl.h:115-124]() |
| `MPIR_Session` | Represents MPI sessions | [src/include/mpiimpl.h:148-149]() |
| `MPIR_Stream` | Represents MPI streams | [src/include/mpiimpl.h:151-152]() |

Sources: [src/include/mpiimpl.h:124-152]()

## Initialization and Finalization

The initialization process sets up the MPICH environment, including process attributes, threading support, and device initialization.

```mermaid
sequenceDiagram
    participant App as Application
    participant API as MPI_Init/MPI_Init_thread
    participant Core as MPIR_Init_impl/MPII_Init_thread
    participant Device as MPID_Init
    
    App->>API: MPI_Init/MPI_Init_thread
    API->>Core: MPIR_Init_impl/MPII_Init_thread
    
    Note over Core: Base components initialization
    Core->>Core: MPL_wtime_init()
    Core->>Core: MPID_Thread_init()
    Core->>Core: MPIR_T_env_init()
    Core->>Core: MPIR_Err_init()
    
    Note over Core: Local components initialization
    Core->>Core: MPIR_context_id_init()
    Core->>Core: MPIR_Typerep_init()
    Core->>Core: MPII_init_request()
    Core->>Core: MPIR_pmi_init()
    Core->>Core: MPII_hwtopo_init()
    Core->>Core: MPII_nettopo_init()
    Core->>Core: MPII_init_windows()
    Core->>Core: MPII_init_binding_cxx()
    Core->>Core: MPII_init_gpu()
    Core->>Core: MPII_init_local_proc_attrs()
    Core->>Core: MPII_init_builtin_infos()
    Core->>Core: MPII_Coll_init()
    Core->>Core: MPIR_Group_init()
    Core->>Core: MPIR_Datatype_init_predefined()
    
    Note over Core: State transition
    Core->>Core: MPICH_MPI_STATE__MPIR_INITIALIZED
    
    Note over Core: Device initialization
    Core->>Device: MPID_Init()
    Device-->>Core: Return
    
    Note over Core: Post-device initialization
    Core->>Core: MPIR_init_comm_world()
    Core->>Core: MPIR_init_comm_self()
    Core->>Core: MPIR_init_icomm_world()
    Core->>Core: MPII_init_tag_ub()
    Core->>Core: MPIR_Datatype_init_pairtypes()
    
    Note over Core: Final initialization
    Core->>Device: MPID_InitCompleted()
    Device-->>Core: Return
    Core->>Core: MPICH_MPI_STATE__INITIALIZED
    
    Core-->>API: Return
    API-->>App: Return
```

The finalization process reverses the initialization steps and performs cleanup:

1. Call finalization callbacks
2. Finalize built-in communicators
3. Finalize buffer send operations
4. Signal debugger for exit
5. Finalize device layer with `MPID_Finalize()`
6. Clean up PMI (Process Management Interface)
7. Finalize collectives, datatypes, and other subsystems

Sources: [src/mpi/init/mpir_init.c:124-378](), [src/mpi/init/mpir_init.c:387-499](), [src/mpi/init/mpi_init.h:46-48]()

## Error Handling

The error handling system in MPICH provides a mechanism for reporting and handling errors. It supports different error handling strategies, such as aborting, returning error codes, or throwing exceptions.

```mermaid
flowchart TD
    subgraph "Error Creation"
        EC["MPIR_Err_create_code()"]
        CE["checkValidErrcode()"]
    end
    
    subgraph "Error Return"
        ERC["MPIR_Err_return_comm()"]
        ERW["MPIR_Err_return_win()"]
        ERS["MPIR_Err_return_session()"]
        ERF["MPIR_Err_return_file()"]
    end
    
    subgraph "Error Handling"
        CH["MPIR_call_errhandler()"]
        HF["MPIR_Handle_fatal_error()"]
        EU["MPIR_Err_is_fatal()"]
    end
    
    EC --> |"creates error code"| ERC
    EC --> |"creates error code"| ERW
    EC --> |"creates error code"| ERS
    EC --> |"creates error code"| ERF
    
    ERC --> CE
    ERW --> CE
    ERS --> CE
    
    ERC --> EU
    ERW --> EU
    ERS --> EU
    
    EU --> |"yes"| HF
    
    ERC --> |"invoke handler"| CH
    ERW --> |"invoke handler"| CH
    ERS --> |"invoke handler"| CH
```

MPICH defines two types of error severity:
- `MPIR_ERR_FATAL` (1): Fatal errors that cause the program to abort
- `MPIR_ERR_RECOVERABLE` (0): Recoverable errors that can be handled

The error handling system supports several error handlers:
- `MPI_ERRORS_ARE_FATAL`: Aborts on any error
- `MPI_ERRORS_RETURN`: Returns error codes to the caller
- `MPIR_ERRORS_THROW_EXCEPTIONS`: Throws exceptions (used in C++ binding)
- `MPI_ERRORS_ABORT`: Similar to `MPI_ERRORS_ARE_FATAL`

Sources: [src/mpi/errhan/errutil.c:1-513](), [src/include/mpir_err.h:1-1010](), [src/mpi/errhan/errnames.txt:1-499]()

## Error Handling Framework

The core implementation provides a comprehensive error handling system through `MPIR_Err_*` functions:

### Error Code Generation and Handling

```mermaid
flowchart TD
    subgraph "Error Creation"
        MPIR_Err_create_code["MPIR_Err_create_code()<br/>Creates error with context"]
        Error_Codes["Error Code Structure<br/>severity | class | dynamic"]
        Error_Messages["Error Messages<br/>errnames.txt"]
    end
    
    subgraph "Error Handling"
        MPIR_Err_return_comm["MPIR_Err_return_comm()"]
        MPIR_Err_return_win["MPIR_Err_return_win()"]
        MPIR_Err_return_session["MPIR_Err_return_session()"]
        MPIR_call_errhandler["MPIR_call_errhandler()"]
    end
    
    subgraph "Error Severity"
        MPIR_ERR_FATAL["MPIR_ERR_FATAL (1)<br/>Causes abort"]
        MPIR_ERR_RECOVERABLE["MPIR_ERR_RECOVERABLE (0)<br/>Returns to caller"]
    end
    
    subgraph "Built-in Handlers"
        MPI_ERRORS_ARE_FATAL["MPI_ERRORS_ARE_FATAL"]
        MPI_ERRORS_RETURN["MPI_ERRORS_RETURN"]  
        MPI_ERRORS_ABORT["MPI_ERRORS_ABORT"]
    end
    
    MPIR_Err_create_code --> Error_Codes
    Error_Codes --> MPIR_Err_return_comm
    Error_Codes --> MPIR_Err_return_win
    Error_Codes --> MPIR_Err_return_session
    
    MPIR_Err_return_comm --> MPIR_call_errhandler
    MPIR_call_errhandler --> MPI_ERRORS_ARE_FATAL
    MPIR_call_errhandler --> MPI_ERRORS_RETURN
    MPIR_call_errhandler --> MPI_ERRORS_ABORT
    
    Error_Codes --> MPIR_ERR_FATAL
    Error_Codes --> MPIR_ERR_RECOVERABLE
```

Sources: [src/mpi/errhan/errutil.c:181-247](), [src/include/mpir_err.h:9-11](), [src/mpi/errhan/errnames.txt:1-65]()

## API Binding Generation

The core implementation uses automated code generation to create consistent language bindings:

### Binding Generation Process

```mermaid
flowchart TD
    subgraph "Input Sources"
        apis_json["apis.json<br/>Function definitions"]
        binding_c_py["binding_c.py<br/>C binding generator"]
        binding_f08_py["binding_f08.py<br/>F08 binding generator"]
        mpi_api_py["mpi_api.py<br/>API loader"]
    end
    
    subgraph "API Processing"
        load_C_func_list["load_C_func_list()<br/>Loads function definitions"]
        dump_mpi_c["dump_mpi_c()<br/>Generates C wrappers"]
        check_func_directives["check_func_directives()<br/>Processes attributes"]
        process_func_parameters["process_func_parameters()<br/>Parameter validation"]
    end
    
    subgraph "Generated Outputs"
        c_binding_c["c_binding.c<br/>C wrapper functions"]
        mpi_proto_h["mpi_proto.h<br/>Function prototypes"]
        f08ts_f90["f08ts.f90<br/>F08 bindings"]
        mpir_impl_h["mpir_impl.h<br/>Internal declarations"]
    end
    
    apis_json --> load_C_func_list
    binding_c_py --> dump_mpi_c
    binding_f08_py --> dump_mpi_c
    
    load_C_func_list --> check_func_directives
    check_func_directives --> process_func_parameters
    process_func_parameters --> dump_mpi_c
    
    dump_mpi_c --> c_binding_c
    dump_mpi_c --> mpi_proto_h
    dump_mpi_c --> f08ts_f90
    dump_mpi_c --> mpir_impl_h
```

### Function Validation and Error Checking

The binding generation includes automatic parameter validation:

```mermaid
graph LR
    subgraph "Parameter Validation"
        MPIR_ERRTEST_SEND_TAG["MPIR_ERRTEST_SEND_TAG<br/>Tag validation"]
        MPIR_ERRTEST_RANK["MPIR_ERRTEST_RANK<br/>Rank validation"]
        MPIR_ERRTEST_COUNT["MPIR_ERRTEST_COUNT<br/>Count validation"]
        MPIR_ERRTEST_ARGNULL["MPIR_ERRTEST_ARGNULL<br/>Null pointer check"]
    end
    
    subgraph "Generated Wrapper"
        MPI_Send_impl["MPI_Send() wrapper<br/>Generated function"]
        Error_Checks["Parameter validation"]
        MPIR_Send_impl["MPIR_Send_impl()<br/>Core implementation"]
    end
    
    MPI_Send_impl --> Error_Checks
    Error_Checks --> MPIR_ERRTEST_SEND_TAG
    Error_Checks --> MPIR_ERRTEST_RANK
    Error_Checks --> MPIR_ERRTEST_COUNT
    Error_Checks --> MPIR_ERRTEST_ARGNULL
    Error_Checks --> MPIR_Send_impl
```

Sources: [maint/local_python/binding_c.py:558-864](), [maint/gen_binding_c.py:62-122](), [src/include/mpir_err.h:212-277]()

## Memory Management and Object Allocation

The core implementation provides memory management for MPI objects through the `MPIR_Object_alloc_t` system:

### Object Allocation Framework

```mermaid
flowchart TD
    subgraph "Object Allocation"
        MPIR_Object_alloc_t["MPIR_Object_alloc_t<br/>Memory allocator structure"]
        MPIR_Errhandler_mem["MPIR_Errhandler_mem<br/>Error handler allocator"]
        MPIR_Errhandler_builtin["MPIR_Errhandler_builtin[]<br/>Preallocated handlers"]
        MPIR_Errhandler_direct["MPIR_Errhandler_direct[]<br/>Direct allocation pool"]
    end
    
    subgraph "Built-in Objects"
        MPI_ERRORS_ARE_FATAL_obj["MPI_ERRORS_ARE_FATAL<br/>Built-in handler"]
        MPI_ERRORS_RETURN_obj["MPI_ERRORS_RETURN<br/>Built-in handler"]
        MPI_ERRORS_ABORT_obj["MPI_ERRORS_ABORT<br/>Built-in handler"]
    end
    
    subgraph "Handle Management"
        handle_kind["Handle kind bits<br/>Object type identification"]
        handle_index["Handle index bits<br/>Object instance ID"]
        handle_builtin["Handle builtin flag<br/>Predefined object marker"]
    end
    
    MPIR_Object_alloc_t --> MPIR_Errhandler_mem
    MPIR_Errhandler_mem --> MPIR_Errhandler_builtin
    MPIR_Errhandler_mem --> MPIR_Errhandler_direct
    
    MPIR_Errhandler_builtin --> MPI_ERRORS_ARE_FATAL_obj
    MPIR_Errhandler_builtin --> MPI_ERRORS_RETURN_obj
    MPIR_Errhandler_builtin --> MPI_ERRORS_ABORT_obj
    
    MPI_ERRORS_ARE_FATAL_obj --> handle_kind
    MPI_ERRORS_ARE_FATAL_obj --> handle_index
    MPI_ERRORS_ARE_FATAL_obj --> handle_builtin
```

Sources: [src/mpi/errhan/errutil.c:116-134](), [src/mpi/errhan/errutil.c:126-134]()

## ABI Compatibility Layer

The core implementation supports binary compatibility through the MPI ABI (Application Binary Interface):

### ABI Object Mapping

```mermaid
flowchart LR
    subgraph "Application Level"
        ABI_Comm["ABI_Comm<br/>Application handle"]
        ABI_Datatype["ABI_Datatype<br/>Application handle"]
        ABI_Request["ABI_Request<br/>Application handle"]
    end
    
    subgraph "ABI Conversion Layer"
        ABI_Comm_to_mpi["ABI_Comm_to_mpi()<br/>Handle conversion"]
        ABI_Datatype_to_mpi["ABI_Datatype_to_mpi()<br/>Type conversion"]
        ABI_IS_BUILTIN["ABI_IS_BUILTIN()<br/>Builtin check"]
    end
    
    subgraph "MPICH Internal"
        MPIR_Comm_ptr["MPIR_Comm*<br/>Internal object"]
        MPIR_Datatype_ptr["MPIR_Datatype*<br/>Internal object"]
        MPI_Comm_handle["MPI_Comm<br/>MPICH handle"]
    end
    
    subgraph "Builtin Tables"
        abi_datatype_builtins["abi_datatype_builtins[]<br/>Predefined types"]
        abi_op_builtins["abi_op_builtins[]<br/>Predefined operations"]
    end
    
    ABI_Comm --> ABI_Comm_to_mpi
    ABI_Datatype --> ABI_Datatype_to_mpi
    ABI_Comm_to_mpi --> ABI_IS_BUILTIN
    ABI_Datatype_to_mpi --> ABI_IS_BUILTIN
    
    ABI_IS_BUILTIN --> abi_datatype_builtins
    ABI_IS_BUILTIN --> abi_op_builtins
    ABI_Comm_to_mpi --> MPIR_Comm_ptr
    ABI_Datatype_to_mpi --> MPIR_Datatype_ptr
    MPIR_Comm_ptr --> MPI_Comm_handle
```

### ABI Initialization Process

The ABI layer initialization sets up mapping tables for predefined objects:

```mermaid
sequenceDiagram
    participant App as "ABI Application"
    participant ABI as "ABI Layer"
    participant Core as "MPICH Core"
    
    App->>ABI: ABI function call
    ABI->>ABI: ABI_init_builtins()
    Note over ABI: Initialize builtin mapping tables
    ABI->>Core: Convert ABI handles to MPICH handles
    Core->>Core: Perform MPICH operation
    Core-->>ABI: Return MPICH result
    ABI->>ABI: Convert result to ABI format
    ABI-->>App: Return ABI result
```

Sources: [src/binding/abi/mpi_abi_util.h:20-127](), [src/binding/abi/mpi_abi.h:47-172](), [maint/gen_abi.py:36-113]()

## Progress and Asynchronous Operations

The core implementation provides progress mechanisms for asynchronous operations through hooks and async things:

### Progress Hook System

```mermaid
flowchart TD
    subgraph "Progress Hooks"
        MPIR_Progress_hook_register["MPIR_Progress_hook_register()<br/>Register progress function"]
        progress_func_ptr_t["progress_func_ptr_t<br/>Progress function pointer type"]
        MAX_PROGRESS_HOOKS["MAX_PROGRESS_HOOKS: 10<br/>Maximum registered hooks"]
    end
    
    subgraph "Async Things Framework"
        MPIR_Async_thing["MPIR_Async_thing<br/>Async operation object"]
        MPIR_Async_things_progress["MPIR_Async_things_progress()<br/>Progress async operations"]
        async_things_list["async_things_list[]<br/>Per-VCI async operation lists"]
        async_things_mutex["async_things_mutex[]<br/>Per-VCI synchronization"]
    end
    
    subgraph "VCI Support"
        MPIR_MAX_VCIS["MPIR_MAX_VCIS<br/>Maximum virtual communication interfaces"]
        vci_progress["VCI-specific progress<br/>Separate progress per VCI"]
    end
    
    MPIR_Progress_hook_register --> progress_func_ptr_t
    progress_func_ptr_t --> MPIR_Async_things_progress
    MPIR_Async_things_progress --> async_things_list
    async_things_list --> MPIR_Async_thing
    async_things_mutex --> async_things_list
    
    MPIR_MAX_VCIS --> vci_progress
    vci_progress --> async_things_list
```

### Async Operation Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Created: MPIR_Async_thing created
    Created --> Registered: Added to async_things_list
    Registered --> InProgress: Progress function called
    InProgress --> InProgress: MPIR_Async_things_progress()
    InProgress --> Complete: Operation finished
    Complete --> [*]: Removed from list
    
    note right of InProgress
        Progress hooks called during
        MPID_Progress() operations
    end note
```

Sources: [src/util/mpir_progress_hook.c:9-71](), [src/util/mpir_async_things.c:9-27](), [src/util/mpir_async_things.h:9-34]()

## Constant and Handle Definitions

The core implementation defines MPI constants and handles through systematic encoding:

### MPI Handle Encoding

```mermaid
flowchart TD
    subgraph "Handle Structure"
        Handle["MPI Handle (32-bit integer)"]
        Kind_Bits["Bits 26-29: Object Kind"]
        Builtin_Bits["Bits 30-31: Builtin Flag"]
        Index_Bits["Bits 0-25: Object Index"]
    end
    
    subgraph "Predefined Handles"
        MPI_COMM_WORLD_val["MPI_COMM_WORLD: 0x44000000"]
        MPI_COMM_SELF_val["MPI_COMM_SELF: 0x44000001"]  
        MPI_COMM_NULL_val["MPI_COMM_NULL: 0x04000000"]
        MPI_INT_val["MPI_INT: 0x4c000405"]
        MPI_FLOAT_val["MPI_FLOAT: 0x4c00040a"]
    end
    
    subgraph "Datatype Constants"
        Basic_Types["Basic C Types<br/>MPI_INT, MPI_FLOAT, etc."]
        Fortran_Types["Fortran Types<br/>MPI_INTEGER, MPI_REAL, etc."]
        C99_Types["C99 Types<br/>MPI_INT8_T, MPI_UINT64_T, etc."]
        Complex_Types["Complex Types<br/>MPI_C_FLOAT_COMPLEX, etc."]
    end
    
    Handle --> Kind_Bits
    Handle --> Builtin_Bits
    Handle --> Index_Bits
    
    Kind_Bits --> MPI_COMM_WORLD_val
    Kind_Bits --> MPI_INT_val
    Builtin_Bits --> MPI_COMM_WORLD_val
    Index_Bits --> MPI_COMM_SELF_val
    
    Basic_Types --> MPI_INT_val
    Basic_Types --> MPI_FLOAT_val
    Fortran_Types --> Basic_Types
    C99_Types --> Basic_Types
    Complex_Types --> Basic_Types
```

### Error Code Structure

MPI error codes use a structured encoding for detailed error reporting:

```mermaid
graph LR
    subgraph "Error Code Fields"
        Error_Class["Error Class<br/>Base error type"]
        Fatal_Flag["Fatal Flag<br/>MPIR_ERR_FATAL"]
        Dynamic_Flag["Dynamic Flag<br/>Instance-specific"]
        Sequence["Sequence Number<br/>Error chain"]
    end
    
    subgraph "Error Classes"
        MPI_SUCCESS_c["MPI_SUCCESS: 0"]
        MPI_ERR_BUFFER_c["MPI_ERR_BUFFER: 1"]
        MPI_ERR_COUNT_c["MPI_ERR_COUNT: 2"]
        MPI_ERR_TYPE_c["MPI_ERR_TYPE: 3"]
        MPI_ERR_COMM_c["MPI_ERR_COMM: 5"]
    end
    
    Error_Class --> MPI_SUCCESS_c
    Error_Class --> MPI_ERR_BUFFER_c
    Error_Class --> MPI_ERR_COUNT_c
    Error_Class --> MPI_ERR_TYPE_c
    Error_Class --> MPI_ERR_COMM_c
```

Sources: [src/include/mpi.h.in:154-280](), [src/include/mpi.h.in:655-733](), [src/mpi/errhan/baseerrnames.txt:10-59]()
</old_str>

<old_str>
## ABI Compatibility Layer

The ABI (Application Binary Interface) compatibility layer ensures binary compatibility between different MPI implementations.

```mermaid
flowchart TD
    subgraph "MPI ABI Layer"
        ABIInterface["ABI Interface Definitions"]
        ABITypes["ABI Type Definitions"]
        ABIConversion["ABI Conversion Functions"]
    end
    
    subgraph "MPICH Internal"
        Internal["Internal Data Structures"]
        Functions["Implementation Functions"]
        Objects["MPICH Objects"]
    end
    
    subgraph "MPI Applications"
        Apps["Application Code"]
    end
    
    Apps -->|"calls"| ABIInterface
    ABIInterface -->|"converts"| ABIConversion
    ABIConversion -->|"calls"| Functions
    ABIConversion -->|"maps"| Internal
    Internal -->|"manages"| Objects
    ABITypes -->|"defines"| ABIInterface
```

The ABI compatibility features include:
- Standard type definitions for handles (MPI_Comm, MPI_Datatype, etc.)
- Mapping between ABI handles and internal MPICH objects
- Conversion functions to translate between ABI and internal representations
- Support for MPI object lifecycle within the ABI framework

Sources: [src/binding/abi/mpi_abi.h:1-1211](), [src/binding/abi/mpi_abi_util.h:1-236](), [maint/gen_abi.py:1-352]()
</old_str>
<new_str>
## Summary

The Core MPI Implementation provides the fundamental infrastructure for MPICH through several key components:

- **mpiimpl.h Structure**: Organizes headers and dependencies in a systematic way to support the entire core implementation
- **MPIR_* Objects**: Core data structures (`MPIR_Comm`, `MPIR_Request`, `MPIR_Datatype`) that represent MPI objects internally  
- **Error Handling**: Comprehensive error reporting through `MPIR_Err_*` functions with severity levels and message generation
- **API Binding Generation**: Automated generation of C, Fortran, and other language bindings from API definitions
- **Memory Management**: Object allocation framework with preallocated pools for built-in objects
- **Progress System**: Asynchronous operation support through progress hooks and the async things framework
- **ABI Compatibility**: Binary interface layer for interoperability between MPI implementations
- **Handle Encoding**: Systematic encoding of MPI handles and constants using bit fields

The detailed implementation of specific subsystems is covered in the child sections:
- [MPI API and Language Bindings](#2.1) for language-specific interfaces
- [Initialization and Finalization](#2.2) for environment setup
- [Request Management](#2.3) for non-blocking operations  
- [Communicator Management](#2.4) for communication contexts
- [Datatype System](#2.5) for data layout handling
- [Collective Operations](#2.6) for group communication

Sources: [src/include/mpiimpl.h:1-238]()

## Summary

The Core MPI Implementation in MPICH provides the foundation for implementing the MPI standard. It bridges the gap between the MPI API exposed to applications and the underlying device-specific communication layers. Key components include:

- Initialization and finalization routines that set up the MPI environment
- Error handling mechanisms for reporting and handling errors
- Request management for non-blocking operations
- Communicator management for providing communication contexts
- Datatype handling for describing data layouts
- Collective operation implementations for group communication
- Code generation for language bindings
- ABI compatibility for binary interoperability

These components work together to provide a complete implementation of the MPI standard that can be used across a wide range of platforms and programming languages.

---

# Page: MPI API and Language Bindings

# MPI API and Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [maint/gen_abi.py](maint/gen_abi.py)
- [maint/gen_binding_c.py](maint/gen_binding_c.py)
- [maint/gen_binding_f08.py](maint/gen_binding_f08.py)
- [maint/gen_binding_f77.py](maint/gen_binding_f77.py)
- [maint/gen_binding_f90.py](maint/gen_binding_f90.py)
- [maint/local_python/__init__.py](maint/local_python/__init__.py)
- [maint/local_python/binding_c.py](maint/local_python/binding_c.py)
- [maint/local_python/binding_common.py](maint/local_python/binding_common.py)
- [maint/local_python/binding_f08.py](maint/local_python/binding_f08.py)
- [maint/local_python/binding_f90.py](maint/local_python/binding_f90.py)
- [maint/local_python/mpi_api.py](maint/local_python/mpi_api.py)
- [src/binding/abi/mpi_abi.h](src/binding/abi/mpi_abi.h)
- [src/binding/abi/mpi_abi_util.h](src/binding/abi/mpi_abi_util.h)
- [src/binding/c/abi_api.txt](src/binding/c/abi_api.txt)
- [src/binding/c/async_api.txt](src/binding/c/async_api.txt)
- [src/binding/c/io_api.txt](src/binding/c/io_api.txt)
- [src/binding/c/part_api.txt](src/binding/c/part_api.txt)
- [src/binding/custom_mapping.txt](src/binding/custom_mapping.txt)
- [src/binding/fortran/use_mpi/mpi.f90](src/binding/fortran/use_mpi/mpi.f90)
- [src/include/mpi.h.in](src/include/mpi.h.in)
- [src/include/mpiimpl.h](src/include/mpiimpl.h)
- [src/include/mpir_err.h](src/include/mpir_err.h)
- [src/include/mpir_progress_hook.h](src/include/mpir_progress_hook.h)
- [src/mpi/errhan/baseerrnames.txt](src/mpi/errhan/baseerrnames.txt)
- [src/mpi/errhan/errnames.txt](src/mpi/errhan/errnames.txt)
- [src/mpi/errhan/errutil.c](src/mpi/errhan/errutil.c)
- [src/util/mpir_async_things.c](src/util/mpir_async_things.c)
- [src/util/mpir_async_things.h](src/util/mpir_async_things.h)
- [src/util/mpir_progress_hook.c](src/util/mpir_progress_hook.c)

</details>



This page documents the MPI API layer in MPICH, including the public API interface, language bindings generation system, and error handling mechanisms. The MPI API layer serves as the bridge between user applications and MPICH's internal implementation, providing standardized interfaces across multiple programming languages.

The API layer consists of several key components: the public MPI interface definitions, automated code generation for language bindings, error handling integration, and ABI compatibility mechanisms.

## MPI API Architecture

The MPI API in MPICH is organized in a layered architecture that separates the public interface from internal implementation details.

**MPI API Layer Architecture**
```mermaid
graph TB
    subgraph "User Applications"
        APP["User Applications"]
    end
    
    subgraph "Public API Layer"
        MPI_H["mpi.h Public Interface"]
        BINDINGS["Language Bindings<br/>C/Fortran/ABI"]
        PROTO["Function Prototypes<br/>mpi_proto.h"]
    end
    
    subgraph "Generated Code"
        C_BINDING["C Binding Functions<br/>PMPI_*"]
        F08_BINDING["F08 Binding Functions<br/>mpi_f08_wrappers"]
        ABI_BINDING["ABI Binding Functions<br/>mpi_abi.h"]
    end
    
    subgraph "Internal Implementation"
        MPIIMPL["mpiimpl.h<br/>Internal Headers"]
        CORE["Core MPIR Functions<br/>MPIR_*"]
        DEVICE["Device Layer<br/>MPID_*"]
    end
    
    APP --> MPI_H
    MPI_H --> BINDINGS
    BINDINGS --> C_BINDING
    BINDINGS --> F08_BINDING
    BINDINGS --> ABI_BINDING
    
    C_BINDING --> MPIIMPL
    F08_BINDING --> MPIIMPL
    ABI_BINDING --> MPIIMPL
    
    MPIIMPL --> CORE
    CORE --> DEVICE
```

The public API consists of:
- **mpi.h**: Main header with type definitions, constants, and function declarations
- **Function Prototypes**: Generated prototypes for all MPI functions in `mpi_proto.h`
- **Language Bindings**: Generated wrapper functions for different language interfaces
- **Error Handling**: Integrated error reporting and handling mechanisms

Sources: [src/include/mpi.h.in:1-15](), [src/include/mpiimpl.h:6-32](), [maint/local_python/binding_c.py:14-52]()

## API Definition System

MPICH uses a structured approach to define MPI functions through text-based API specification files. These specifications are then processed by Python scripts to generate language bindings.

**API Definition and Code Generation Pipeline**
```mermaid
graph TD
    subgraph "API Specifications"
        API_TXT["*_api.txt files<br/>Function definitions"]
        MAPPING["apis_mapping.txt<br/>Type mappings"]
        CUSTOM["custom_mapping.txt<br/>MPIX extensions"]
    end
    
    subgraph "Code Generators"
        GEN_C["gen_binding_c.py<br/>C binding generator"]
        GEN_F08["gen_binding_f08.py<br/>F08 binding generator"]
        GEN_ABI["gen_abi.py<br/>ABI binding generator"]
    end
    
    subgraph "Python Modules"
        MPI_API["mpi_api.py<br/>API loading"]
        BINDING_C["binding_c.py<br/>C code generation"]
        BINDING_F08["binding_f08.py<br/>F08 code generation"]
        COMMON["binding_common.py<br/>Common utilities"]
    end
    
    subgraph "Generated Output"
        C_FILES["C source files<br/>*.c functions"]
        HEADERS["Header files<br/>mpi_proto.h"]
        F08_FILES["F08 modules<br/>*.f90 files"]
        ABI_FILES["ABI interface<br/>mpi_abi.h"]
    end
    
    API_TXT --> MPI_API
    MAPPING --> MPI_API
    CUSTOM --> MPI_API
    
    MPI_API --> GEN_C
    MPI_API --> GEN_F08
    MPI_API --> GEN_ABI
    
    GEN_C --> BINDING_C
    GEN_F08 --> BINDING_F08
    GEN_C --> COMMON
    GEN_F08 --> COMMON
    
    BINDING_C --> C_FILES
    BINDING_C --> HEADERS
    BINDING_F08 --> F08_FILES
    GEN_ABI --> ABI_FILES
```

### Function Definition Format

Functions are defined in `*_api.txt` files using a structured format:

```
MPI_Function_name:
    param1: PARAM_TYPE, direction=in, [description]
    param2: PARAM_TYPE, direction=out, [description]
    .desc: Function description
    .seealso: Related functions
{ 
    /* Implementation code */
}
```

The `load_mpi_api()` function in `mpi_api.py` parses these definitions and populates the global `G.FUNCS` dictionary.

Sources: [maint/local_python/mpi_api.py:112-155](), [maint/gen_binding_c.py:13-34](), [src/binding/c/part_api.txt:1-12]()

## Language Bindings Generation

MPICH generates language bindings automatically from the API specifications. This ensures consistency across languages and reduces maintenance overhead.

### C Language Bindings

The C bindings are generated by `binding_c.py` and consist of wrapper functions that handle parameter validation, error checking, and calls to internal MPIR functions.

**C Binding Generation Process**
```mermaid
sequenceDiagram
    participant API as "API Definition"
    participant GEN as "dump_mpi_c()"
    participant WRAPPER as "C Wrapper Function"
    participant INTERNAL as "MPIR Internal Function"
    
    API->>GEN: Function specification
    GEN->>GEN: Process parameters
    GEN->>GEN: Generate validation code
    GEN->>WRAPPER: Create MPI_Function()
    GEN->>WRAPPER: Create PMPI_Function()
    WRAPPER->>INTERNAL: Call MPIR_Function_impl()
    
    Note over GEN: Error checking macros added
    Note over GEN: Handle conversion added
    Note over GEN: Threading support added
```

Each generated C function includes:
- Parameter validation using `MPIR_ERRTEST_*` macros
- Handle-to-pointer conversions for MPI objects
- Calls to internal implementation functions
- Error handling and return code management

### Fortran 2008 Bindings

F08 bindings are generated by `binding_f08.py` and provide modern Fortran interfaces with proper type checking and array descriptor support.

**F08 Binding Components**
```mermaid
graph TB
    subgraph "F08 Interface Generation"
        F08_SPEC["F08 Function Spec"]
        CDESC["C Descriptor Interface<br/>f08_cdesc.c"]
        F08_WRAPPER["F08 Wrapper<br/>f08ts.f90"]
        C_INTERFACE["C Interface Module<br/>mpi_c_interface_*.f90"]
        MPI_F08["mpi_f08.f90<br/>Public Interface"]
    end
    
    F08_SPEC --> CDESC
    F08_SPEC --> F08_WRAPPER
    F08_SPEC --> C_INTERFACE
    C_INTERFACE --> MPI_F08
    F08_WRAPPER --> MPI_F08
```

The F08 bindings handle:
- Array descriptors for non-contiguous data
- Type safety for MPI handles
- Conversion between Fortran and C types
- Choice buffer arguments

### ABI Compatibility Layer

The ABI layer provides a stable binary interface that abstracts MPICH internal handle representations.

```mermaid
graph LR
    subgraph "ABI Layer Architecture"
        USER["User Application"]
        ABI_H["mpi_abi.h<br/>Stable Interface"]
        ABI_UTIL["mpi_abi_util.h<br/>Handle Conversion"]
        MPICH_INTERNAL["MPICH Internal<br/>MPIR_* objects"]
    end
    
    USER --> ABI_H
    ABI_H --> ABI_UTIL
    ABI_UTIL --> MPICH_INTERNAL
```

Sources: [maint/local_python/binding_c.py:16-52](), [maint/local_python/binding_f08.py:40-164](), [src/binding/abi/mpi_abi.h:1-30](), [src/binding/abi/mpi_abi_util.h:1-50]()

## Code Generation Process

The binding generation follows a well-defined pipeline that transforms API specifications into executable code.

**Complete Code Generation Pipeline**
```mermaid
graph TD
    subgraph "Input Sources"
        API_FILES["API Definition Files<br/>*.txt in src/binding/c/"]
        MAPPING_FILES["Type Mapping Files<br/>apis_mapping.txt"]
        TEMPLATE_FILES["Template Files<br/>mpi.h.in"]
    end
    
    subgraph "Processing Layer"
        PARSE["parse_func_attributes()<br/>Load function specs"]
        VALIDATE["check_func_directives()<br/>Validate parameters"]
        GENERATE["dump_mpi_c()<br/>Generate wrapper code"]
    end
    
    subgraph "Output Generation"
        C_WRAPPER["MPI_Function() wrapper"]
        PMPI_WRAPPER["PMPI_Function() wrapper"]
        PROTO_GEN["mpi_proto.h generation"]
        IMPL_GEN["mpir_impl.h generation"]
    end
    
    subgraph "Build Integration"
        MAKEFILE["Makefile.mk generation"]
        SOURCES["mpi_sources list"]
    end
    
    API_FILES --> PARSE
    MAPPING_FILES --> PARSE
    TEMPLATE_FILES --> PARSE
    
    PARSE --> VALIDATE
    VALIDATE --> GENERATE
    
    GENERATE --> C_WRAPPER
    GENERATE --> PMPI_WRAPPER
    GENERATE --> PROTO_GEN
    GENERATE --> IMPL_GEN
    
    PROTO_GEN --> MAKEFILE
    IMPL_GEN --> SOURCES
```

### Function Processing Pipeline

Each MPI function goes through several processing stages:

1. **Parameter Analysis**: Extract parameter types, directions, and constraints
2. **Validation Generation**: Add appropriate `MPIR_ERRTEST_*` macros
3. **Handle Conversion**: Convert MPI handles to internal pointers
4. **Threading Support**: Add thread safety where needed
5. **Error Handling**: Integrate error return mechanisms

The `process_func_parameters()` function in `binding_c.py` orchestrates this process, building validation lists and parameter conversions.

Sources: [maint/local_python/binding_c.py:558-863](), [maint/gen_binding_c.py:57-122](), [maint/local_python/mpi_api.py:15-56]()

## Error Handling Integration

Error handling is deeply integrated into the generated API bindings, providing consistent error reporting across all MPI functions.

**Error Handling Architecture in Generated Code**
```mermaid
graph TB
    subgraph "Generated MPI Function"
        ENTRY["Function Entry"]
        VALIDATE["Parameter Validation<br/>MPIR_ERRTEST_* macros"]
        CONVERT["Handle Conversion"]
        CALL["Call MPIR_*_impl()"]
        ERROR_CHECK["Error Check"]
        CLEANUP["Cleanup & Return"]
    end
    
    subgraph "Error Processing"
        ERR_CREATE["MPIR_Err_create_code()"]
        ERR_RETURN["MPIR_Err_return_*()"]
        ERR_HANDLER["Error Handler"]
    end
    
    ENTRY --> VALIDATE
    VALIDATE --> CONVERT
    CONVERT --> CALL
    CALL --> ERROR_CHECK
    ERROR_CHECK --> CLEANUP
    
    VALIDATE -->|"Error Found"| ERR_CREATE
    CALL -->|"Error Returned"| ERR_CREATE
    ERR_CREATE --> ERR_RETURN
    ERR_RETURN --> ERR_HANDLER
```

### Error Code Structure

Error codes contain multiple fields encoded in a 32-bit integer:

| Field | Bits | Purpose |
|-------|------|---------|
| Error Class | 7 | MPI standard error class (MPI_ERR_*) |
| Is Fatal | 1 | Whether error should abort |
| Is Dynamic | 1 | Has instance-specific info |
| Generic Code | 7 | Generic message index |
| Specific Index | 8 | Instance message index |
| Specific Sequence | 8 | Instance message sequence |

### Error Message System

Error messages are defined in `errnames.txt` using a structured format:

```
**argneg:Invalid argument; must be non-negative
**argneg %s %d:Invalid value for %s, must be non-negative but is %d
```

The system supports both generic and parameterized error messages for detailed diagnostics.

Sources: [src/mpi/errhan/errutil.c:80-85](), [src/include/mpir_err.h:155-157](), [src/mpi/errhan/errnames.txt:1-50](), [maint/local_python/binding_c.py:558-863]()

## Integration with MPICH Core

Error handling is deeply integrated into the MPICH core components. The following diagram shows the relationship between error handling and other core subsystems:

```mermaid
graph TD
    subgraph "Error Handling Integration"
        direction TB
        ErrHandling["Error Handling\nMPIR_Err_create_code\nMPIR_Err_return_XXX"]
        ErrHandlers["Error Handlers\nMPI_ERRORS_ARE_FATAL\nMPI_ERRORS_RETURN\nUser-defined"]
        
        Comm["Communicator\nManagement"]
        PTP["Point-to-Point\nMessaging"]
        Coll["Collective\nOperations"]
        RMA["Remote Memory\nAccess"]
        
        Comm -->|"uses"| ErrHandling
        PTP -->|"uses"| ErrHandling
        Coll -->|"uses"| ErrHandling
        RMA -->|"uses"| ErrHandling
        
        ErrHandling -->|"calls"| ErrHandlers
    end
```

Every major MPICH subsystem (communicators, point-to-point messaging, collective operations, RMA) integrates with the error handling system to report and process errors consistently.

Sources: [src/include/mpiimpl.h:158-177](), [src/include/mpiimpl.h:198-220]()

## Thread Safety Considerations

When MPICH is built with thread safety, the error handling system must be thread-safe. This is achieved through:

1. **Mutex protection**: Critical sections of error handling code are protected by mutexes
2. **Thread-local storage**: For thread-specific error state
3. **Atomic operations**: For reference counting and other shared state

The error handling in communicators, for example, uses the communicator's mutex to protect access to the error handler:

```c
MPID_THREAD_CS_ENTER(VCI, comm_ptr->mutex);
errhandler = comm_ptr->errhandler;
MPID_THREAD_CS_EXIT(VCI, comm_ptr->mutex);
```

Sources: [src/mpi/errhan/errutil.c:275-278](), [src/mpi/errhan/errutil.c:310-311](), [src/mpi/errhan/errutil.c:331]()

## Conclusion

The error handling system in MPICH provides a comprehensive framework for detecting, reporting, and processing errors according to the MPI standard. It supports both predefined and user-defined error handlers, detailed error messages, and integration with all major MPICH subsystems.

This design allows applications to choose between different error handling strategies, from aborting on any error to handling errors gracefully and continuing execution.

---

# Page: Initialization and Finalization

# Initialization and Finalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/include/mpir_process.h](src/include/mpir_process.h)
- [src/mpi/init/Makefile.mk](src/mpi/init/Makefile.mk)
- [src/mpi/init/init_async.c](src/mpi/init/init_async.c)
- [src/mpi/init/init_util.c](src/mpi/init/init_util.c)
- [src/mpi/init/init_windows.c](src/mpi/init/init_windows.c)
- [src/mpi/init/mpi_init.h](src/mpi/init/mpi_init.h)
- [src/mpi/init/mpir_init.c](src/mpi/init/mpir_init.c)
- [src/mpl/localdefs.in](src/mpl/localdefs.in)

</details>



This document details the MPICH initialization and finalization processes, which are responsible for setting up and tearing down the MPI environment. These processes include establishing process attributes, initializing core subsystems, setting up communication infrastructure, and properly cleaning up resources during program termination.

## Overview

The initialization and finalization subsystem handles the startup and shutdown of MPICH's internal components. It implements the MPI standard's entry and exit points - `MPI_Init`, `MPI_Init_thread`, `MPI_Finalize` - and manages the lifecycle of all MPI resources.

## MPICH Initialization and Finalization Architecture

```mermaid
flowchart TD
    subgraph "Application"
        App["User Application"]
    end

    subgraph "MPI API Layer"
        Init["MPI_Init/MPI_Init_thread"]
        Finalize["MPI_Finalize"]
    end

    subgraph "MPICH Core Functions"
        MPIR_Init["MPIR_Init_impl()"]
        MPIR_Init_thread["MPIR_Init_thread_impl()"]
        MPII_Init_thread["MPII_Init_thread()"]
        MPIR_Finalize["MPIR_Finalize_impl()"]
        MPII_Finalize["MPII_Finalize()"]
        init_counter["init_counter reference counting"]
    end

    subgraph "Initialization Subsystems"
        MPL_wtime["MPL_wtime_init()"]
        MPID_Thread["MPID_Thread_init()"]
        MPIR_T_env["MPIR_T_env_init()"]
        MPIR_Err["MPIR_Err_init()"]
        MPIR_context["MPIR_context_id_init()"]
        MPIR_Typerep["MPIR_Typerep_init()"]
        MPIR_pmi["MPIR_pmi_init()"]
        MPII_gpu["MPII_init_gpu()"]
        MPID_Init["MPID_Init()"]
        MPII_async["MPII_init_async()"]
    end

    App --> Init
    App --> Finalize
    Init --> MPIR_Init
    Init --> MPIR_Init_thread
    MPIR_Init --> MPII_Init_thread
    MPIR_Init_thread --> MPII_Init_thread
    Finalize --> MPIR_Finalize --> MPII_Finalize
    
    MPII_Init_thread --> init_counter
    MPII_Init_thread --> MPL_wtime
    MPII_Init_thread --> MPID_Thread
    MPII_Init_thread --> MPIR_T_env
    MPII_Init_thread --> MPIR_Err
    MPII_Init_thread --> MPIR_context
    MPII_Init_thread --> MPIR_Typerep
    MPII_Init_thread --> MPIR_pmi
    MPII_Init_thread --> MPII_gpu
    MPII_Init_thread --> MPID_Init
    MPII_Init_thread --> MPII_async
    
    MPII_Finalize --> init_counter
```

Sources: [src/mpi/init/mpir_init.c:124-149](), [src/mpi/init/mpir_init.c:151-370](), [src/mpi/init/mpir_init.c:379-485](), [src/mpi/init/mpir_init.c:112-114]().

## Initialization Process

The initialization process is responsible for setting up all the components required for proper MPI operation. This includes thread setup, error handling, communicator creation, and device initialization.

### Initialization Phases

The MPICH initialization process is broken down into seven distinct phases as implemented in `MPII_Init_thread()`:

```mermaid
sequenceDiagram
    participant App as Application
    participant API as MPI API
    participant Core as MPII_Init_thread
    participant Section1 as Section 1: Base Components 
    participant Section2 as Section 2: Local Components
    participant Section3 as Section 3: Pre-Init Complete
    participant Section4 as Section 4: Device Layer
    participant Section5 as Section 5: Post-Device
    participant Section6 as Section 6: Init Completed
    participant Section7 as Section 7: Async Thread

    App->>API: "MPI_Init() or MPI_Init_thread()"
    API->>Core: "MPIR_Init_impl() or MPIR_Init_thread_impl()"
    Core->>Core: "init_counter++"
    
    Note over Core,Section1: Section 1: Base components (lines 170-190)
    Core->>Section1: "MPL_check_arch_features()"
    Core->>Section1: "MPL_wtime_init()"
    Core->>Section1: "MPID_Thread_init()"
    Core->>Section1: "MPIR_T_env_init()"
    Core->>Section1: "MPIR_Err_init()"
    
    Note over Core,Section2: Section 2: Local components (lines 192-235)
    Core->>Section2: "MPIR_context_id_init()"
    Core->>Section2: "MPIR_Typerep_init()"
    Core->>Section2: "MPII_init_request()"
    Core->>Section2: "MPIR_pmi_init()"
    Core->>Section2: "MPII_init_gpu()"
    Core->>Section2: "MPII_init_local_proc_attrs()"
    Core->>Section2: "MPII_Coll_init()"
    Core->>Section2: "MPIR_Datatype_init_predefined()"
    
    Note over Core,Section3: Section 3: Signal pre-init complete (lines 237-242)
    Core->>Section3: "MPL_atomic_store_int(&MPIR_Process.mpich_state, MPICH_MPI_STATE__MPIR_INITIALIZED)"
    
    Note over Core,Section4: Section 4: Device initialization (lines 244-275)
    Core->>Section4: "MPID_Init(required, &thread_provided)"
    Core->>Section4: "MPIR_pmi_barrier_only() (if !MPIR_CVAR_INIT_SKIP_PMI_BARRIER)"
    
    Note over Core,Section5: Section 5: Post-device initialization (lines 294-318)
    Core->>Section5: "MPIR_init_comm_world() (for world model)"
    Core->>Section5: "MPIR_init_comm_self() (for world model)"
    Core->>Section5: "MPII_init_tag_ub()"
    Core->>Section5: "MPIR_Datatype_init_pairtypes()"
    
    Note over Core,Section6: Section 6: Init completed (lines 320-330)
    Core->>Section6: "MPID_InitCompleted() (for world model)"
    Core->>Section6: "MPL_atomic_store_int(&MPIR_Process.mpich_state, MPICH_MPI_STATE__INITIALIZED)"
    
    Note over Core,Section7: Section 7: Async thread (lines 334-362)
    Core->>Section7: "MPIR_ThreadInfo.isThreaded = (thread_provided == MPI_THREAD_MULTIPLE)"
    Core->>Section7: "MPII_init_async()"
    
    Core-->>API: "Return mpi_errno"
    API-->>App: "Return status"
```

Sources: [src/mpi/init/mpir_init.c:151-370](), [src/mpi/init/mpi_init.h:46-47]().

### Key Initialization Components

#### Thread Support Level Configuration

MPICH supports different levels of thread safety, determined by the requested thread level in `MPI_Init_thread()`:

| Thread Level | Value | Description |
|--------------|-------|-------------|
| MPI_THREAD_SINGLE | 0 | Only one thread will execute |
| MPI_THREAD_FUNNELED | 1 | Process may be multi-threaded, but only main thread makes MPI calls |
| MPI_THREAD_SERIALIZED | 2 | Multiple threads may make MPI calls, but only one at a time |
| MPI_THREAD_MULTIPLE | 3 | Multiple threads may call MPI without restriction |

The thread level can be configured in two ways:
1. Via the `MPIR_CVAR_DEFAULT_THREAD_LEVEL` environment variable for `MPI_Init()`
2. Explicitly through the `required` parameter in `MPI_Init_thread()`

The implementation in `MPIR_Init_impl()` reads the environment variable and converts string values to thread level constants:

```
if (!strcasecmp(tmp_str, "MPI_THREAD_MULTIPLE"))
    threadLevel = MPI_THREAD_MULTIPLE;
```

The final thread support level is determined by the device layer in `MPID_Init()` and stored in `MPIR_ThreadInfo.thread_provided`.

Sources: [src/mpi/init/mpir_init.c:128-143](), [src/mpi/init/mpir_init.c:257-258](), [src/mpi/init/init_util.c:79-92]().

#### GPU Support Initialization

MPICH initializes GPU support during startup via `MPII_init_gpu()`, which is called in Section 2 of the initialization process:

```mermaid
flowchart TD
    subgraph "GPU Initialization Flow"
        direction TB
        
        Init["MPII_init_gpu()"]
        Check["Check if GPU support enabled"]
        
        Init --> Check
        
        Check -->|"Enabled"| GPUInit["MPL_gpu_init()"]
        Check -->|"Disabled"| Skip["Return MPI_SUCCESS"]
        
        GPUInit --> Backend["Initialize GPU backend (CUDA/HIP/Level-Zero)"]
        Backend --> Features["Setup GPU features and capabilities"]
        Features --> Success["Return MPI_SUCCESS"]
        
        Skip --> Success
    end
```

GPU initialization must occur after PMI initialization to avoid debug message spam. The GPU support includes CUDA, HIP, and Level-Zero backends.

Sources: [src/mpi/init/mpir_init.c:210-212]().

#### Local Process Attributes Initialization

The `MPII_init_local_proc_attrs()` function initializes process-specific attributes including:

- Error checking settings via `do_error_checks`
- Built-in predefined attribute values (appnum, host, io, universe, etc.)
- Tag bit limits and universe size
- Memory allocation kinds for different memory types
- Thread level adjustments based on device capabilities

These attributes are stored in `MPIR_Process.attrs` and accessed throughout the MPI implementation.

Sources: [src/mpi/init/mpir_init.c:214-215]().

#### Reference Counting for Multiple Init/Finalize

MPICH implements reference counting to handle multiple calls to initialization and finalization functions. This is managed by the `init_counter` variable:

```mermaid
flowchart TD
    subgraph "Reference Counting System"
        direction TB
        
        Call["MPII_Init_thread() called"]
        Lock["MPL_initlock_lock(&MPIR_init_lock)"]
        Increment["init_counter++"]
        Check["Check if init_counter > 1"]
        
        Call --> Lock --> Increment --> Check
        
        Check -->|"First init (counter == 1)"| FullInit["Perform full initialization"]
        Check -->|"Subsequent init (counter > 1)"| SkipInit["Skip to fn_exit"]
        
        FullInit --> Phases["Execute all initialization phases"]
        SkipInit --> Exit["Return to caller"]
        Phases --> Exit
        
        Finalize["MPII_Finalize() called"]
        Decrement["init_counter--"]
        CheckFin["Check if init_counter > 0"]
        
        Finalize --> Decrement --> CheckFin
        CheckFin -->|"Still refs (counter > 0)"| SkipFin["Skip to fn_exit"]
        CheckFin -->|"Last finalize (counter == 0)"| FullFin["Perform full finalization"]
    end
```

This ensures that the heavy initialization work is only done once, even if `MPI_Init_thread()` is called multiple times, and finalization only occurs when the last reference is released.

Sources: [src/mpi/init/mpir_init.c:112-114](), [src/mpi/init/mpir_init.c:166-169](), [src/mpi/init/mpir_init.c:387-390]().

#### Communicator Setup

For the world model, MPICH initializes the predefined communicators:
- `MPI_COMM_WORLD` - Includes all processes
- `MPI_COMM_SELF` - Contains only the current process
- `MPID_ICOMM_WORLD` (if needed) - Internal communicator

Sources: [src/mpi/init/mpir_init.c:276-296](). [src/mpi/init/mpir_init.c:352-363]().

#### Finalize Callback System

MPICH provides a mechanism for registering cleanup functions that will be called during finalization:

```mermaid
flowchart LR
    subgraph "Finalize Callback System"
        AddFinalize["MPIR_Add_finalize()"]
        Stack[/"Finalize Function Stack"/]
        CallFinalize["MPII_Call_finalize_callbacks()"]
        
        AddFinalize -->|"Register callback"| Stack
        Stack -->|"Execute by priority"| CallFinalize
    end
```

Sources: [src/mpi/init/init_util.c:29-70]().

## Finalization Process

The finalization process in MPICH is responsible for releasing all resources and cleaning up the MPI environment when the application finishes using MPI. The process ensures an orderly shutdown by releasing resources in the opposite order of their creation.

```mermaid
sequenceDiagram
    participant App as Application
    participant API as MPI API
    participant Core as MPIR Core
    participant High as High Priority Callbacks
    participant Comms as Communicator Cleanup
    participant Device as Device Cleanup
    participant Low as Low Priority Callbacks
    
    App->>API: MPI_Finalize()
    API->>Core: MPIR_Finalize_impl()
    Core->>Core: MPII_Finalize(NULL)
    
    Core->>Core: MPII_finalize_async()
    Core->>Core: MPIR_Async_things_finalize()
    
    Core->>High: MPII_Call_finalize_callbacks(PRIO+1, MAX_PRIO)
    High-->>Core: Callbacks complete
    
    Core->>Comms: MPIR_finalize_builtin_comms()
    Comms-->>Core: Communicators released
    
    Core->>Core: MPIR_Process_bsend_finalize()
    Core->>Core: MPIR_Debugger_set_aborting()
    
    Core->>Device: MPID_Finalize()
    Device-->>Core: Device finalized
    
    Core->>Core: MPIR_pmi_finalize()
    Core->>Core: MPII_Coll_finalize()
    Core->>Core: MPIR_Datatype_finalize_pairtypes()
    
    Core->>Low: MPII_Call_finalize_callbacks(0, PRIO)
    Low-->>Core: Callbacks complete
    
    Core->>Core: MPII_hwtopo_finalize()
    Core->>Core: MPII_nettopo_finalize()
    Core->>Core: MPII_finalize_builtin_infos()
    Core->>Core: MPII_finalize_gpu()
    
    Core->>Core: Free remaining memory
    
    Core-->>API: Return success/error 
    API-->>App: Return success/error
```

Sources: [src/mpi/init/mpir_init.c:379-480](), [src/mpi/init/init_util.c:56-70]().

### Finalization Control Variables

The finalization process can be controlled with several CVARs:

| CVAR | Default | Description |
|------|---------|-------------|
| `MPIR_CVAR_NO_COLLECTIVE_FINALIZE` | false | Skip collective behavior in finalization |
| `MPIR_CVAR_FINALIZE_WAIT` | false | Poll progress until reference counts reach zero |

**Collective Behavior Control:**
- If `MPIR_CVAR_NO_COLLECTIVE_FINALIZE` is `false` (default): `MPI_Finalize` may perform collective operations to ensure clean shutdown
- If `true`: Skips collective behavior, which may lead to resource leaks but can help in debugging scenarios

**Progress Polling:**
- If `MPIR_CVAR_FINALIZE_WAIT` is `true`: MPICH polls progress until reference counts on `MPI_COMM_WORLD` and `MPI_COMM_SELF` reach zero
- This prevents remote processes from hanging with pending communication protocols (e.g., rendezvous sends)

Sources: [src/mpi/init/mpir_init.c:69-93]().

## World Model vs Session Model

MPICH supports both the traditional "world model" (using `MPI_Init`/`MPI_Finalize`) and the newer "session model" (using `MPI_Session_init`/`MPI_Session_finalize`):

```mermaid
flowchart TD
    subgraph "MPI Models"
        direction LR
        
        subgraph "World Model"
            direction TB
            World_Init["MPI_Init/MPI_Init_thread"]
            World_Ops["MPI Operations"]
            World_Fin["MPI_Finalize"]
            
            World_Init --> World_Ops --> World_Fin
        end
        
        subgraph "Session Model"
            direction TB
            Session_Init["MPI_Session_init"]
            Session_Ops["MPI Operations"]
            Session_Fin["MPI_Session_finalize"]
            
            Session_Init --> Session_Ops --> Session_Fin
        end
    end
```

MPICH keeps track of world model state with an atomic variable `MPIR_world_model_state`, which can be:
- `MPICH_WORLD_MODEL_UNINITIALIZED` (0) - Initial state
- `MPICH_WORLD_MODEL_INITIALIZED` (1) - After successful `MPI_Init`
- `MPICH_WORLD_MODEL_FINALIZED` (2) - After `MPI_Finalize`

Sources: [src/mpi/init/mpi_init.h:80-95](). [src/mpi/init/mpir_init.c:109-114]().

## Asynchronous Progress Support

MPICH provides support for asynchronous progress through a dedicated progress thread. This feature can be enabled with the `MPIR_CVAR_ASYNC_PROGRESS` control variable.

```mermaid
flowchart TD
    subgraph "Asynchronous Progress System"
        direction TB
        
        Init["MPII_init_async()"]
        Start["MPIR_Start_progress_thread_impl()"]
        Thread["Progress Thread"]
        Stop["MPIR_Stop_progress_thread_impl()"]
        Fin["MPII_finalize_async()"]
        
        Init -->|"If MPIR_CVAR_ASYNC_PROGRESS=true"| Start
        Start --> Thread
        Thread -->|"Progress loop"| Thread
        Stop --> |"Signal thread to exit"| Thread
        Fin --> Stop
    end
```

The async progress thread repeatedly calls the progress engine to ensure communication operations make progress even when the application is not actively making MPI calls.

When the async progress thread is enabled, the thread safety level is automatically increased to `MPI_THREAD_MULTIPLE`.

Sources: [src/mpi/init/init_async.c:318-341](). [src/mpi/init/init_async.c:246-296](). [src/mpi/init/init_async.c:344-363]().

## Debugging Support

MPICH includes several features to support debugging:

- `MPIR_CVAR_DEBUG_HOLD`: If set, causes processes to wait in `MPI_Init` for a debugger to attach
- `MPIR_CVAR_DEBUG_SUMMARY`: Enables printing of internal debug information summarizing memory allocation and other details
- `MPIR_CVAR_MEMDUMP`: Controls listing of memory allocated by MPICH that remains when `MPI_Finalize` completes

The `MPII_debugger_hold()` function implements a busy wait loop that a debugger can break into and control.

Sources: [src/mpi/init/mpir_init.c:34-46](). [src/mpi/init/mpi_init.h:16-41](). [src/mpi/init/mpi_init.h:152-160]().

## Error Handling during Initialization/Finalization

MPICH provides error checking for common initialization issues:

- Detecting multiple calls to `MPI_Init` with the `MPIR_ERRTEST_INITTWICE` macro
- Error handling during function registration for finalization
- Thread level validation

The error checking can be controlled with the `MPIR_CVAR_ERROR_CHECKING` control variable when MPICH is configured with runtime error checking.

Sources: [src/mpi/init/mpi_init.h:110-115](). [src/mpi/init/local_proc_attrs.c:13-25]().

## Control Variables (CVARs)

MPICH uses control variables (CVARs) to provide runtime configuration options for the initialization and finalization processes:

| CVAR | Default | Description |
|------|---------|-------------|
| `MPIR_CVAR_DEFAULT_THREAD_LEVEL` | "MPI_THREAD_SINGLE" | Default thread level for MPI_Init |
| `MPIR_CVAR_DEBUG_HOLD` | false | Hold in MPI_Init for debugger attachment |
| `MPIR_CVAR_NO_COLLECTIVE_FINALIZE` | false | Prevent collective behavior in MPI_Finalize |
| `MPIR_CVAR_FINALIZE_WAIT` | false | Poll during MPI_Finalize for reference counts |
| `MPIR_CVAR_INIT_SKIP_PMI_BARRIER` | true | Skip PMI barrier in MPI_Init |
| `MPIR_CVAR_ASYNC_PROGRESS` | false | Enable async progress thread |
| `MPIR_CVAR_PROGRESS_THREAD_AFFINITY` | "" | Set CPU affinity for progress threads |
| `MPIR_CVAR_GPU_USE_IMMEDIATE_COMMAND_LIST` | false | Use immediate command lists for GPU copying |
| `MPIR_CVAR_GPU_ROUND_ROBIN_COMMAND_QUEUES` | false | Use command queues in round-robin fashion |
| `MPIR_CVAR_MEMDUMP` | true | List unfreed memory at finalization |
| `MPIR_CVAR_DEBUG_SUMMARY` | 0 | Print internal debug summary information |

Sources: [src/mpi/init/mpir_init.c:13-105](). [src/mpi/init/init_async.c:11-56](). [src/include/mpir_gpu.h:15-61]().

---

# Page: Request Management

# Request Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/binding/c/f2c_api.txt](src/binding/c/f2c_api.txt)
- [src/binding/c/request_api.txt](src/binding/c/request_api.txt)
- [src/include/mpir_request.h](src/include/mpir_request.h)
- [src/include/mpir_status.h](src/include/mpir_status.h)
- [src/mpi/coll/nbcutil.c](src/mpi/coll/nbcutil.c)
- [src/mpi/request/mpir_request.c](src/mpi/request/mpir_request.c)
- [src/mpi/request/request_impl.c](src/mpi/request/request_impl.c)

</details>



## Purpose and Scope

This document explains the request management system in MPICH, which handles the lifecycle of asynchronous operations initiated through non-blocking communication functions. The request system tracks operation state, enables testing for completion, and manages memory for request objects. For information about communicators that are often associated with requests, see [Communicator Management](#2.3).

## Request Structure

At the core of request management is the `MPIR_Request` structure, which represents an asynchronous operation in progress:

```mermaid
classDiagram
    class MPIR_Request {
        +MPIR_OBJECT_HEADER
        +MPIR_Request_kind_t kind
        +MPIR_cc_t *cc_ptr
        +MPIR_cc_t cc
        +MPIR_Comm *comm
        +MPI_Status status
        +union u {
            ureq: "for generalized requests"
            nbc: "for non-blocking collectives"
            persist: "for persistent p2p requests"
            persist_coll: "for persistent collectives"
            part: "for partitioned communication"
            enqueue: "for GPU-enqueued operations"
            rma: "for RMA operations"
        }
    }
```

Sources: [src/include/mpir_request.h:177-231]()

Key fields include:
- `kind`: Identifies the request type (send, receive, etc.)
- `cc_ptr`: Pointer to a completion counter
- `cc`: The actual completion counter (0 = complete)
- `comm`: Associated communicator for the operation
- `status`: The MPI status for the operation
- `u`: Union containing type-specific fields

## Request Types

MPICH categorizes requests by their kind, which determines their behavior:

```mermaid
graph TD
    MPIR_Request["MPIR_Request Structure"]
    
    MPIR_Request --> Send["SEND: Standard sends"]
    MPIR_Request --> Recv["RECV: Standard receives"]
    MPIR_Request --> PreSend["PREQUEST_SEND: Persistent sends"]
    MPIR_Request --> PreRecv["PREQUEST_RECV: Persistent receives"]
    MPIR_Request --> PreColl["PREQUEST_COLL: Persistent collectives"]
    MPIR_Request --> PartSend["PART_SEND: Partitioned sends"]
    MPIR_Request --> PartRecv["PART_RECV: Partitioned receives"]
    MPIR_Request --> Grequest["GREQUEST: User-defined requests"]
    MPIR_Request --> Coll["COLL: Collective operations"]
    MPIR_Request --> Mprobe["MPROBE: Message probe operations"]
    MPIR_Request --> RMA["RMA: Remote memory access"]
```

Sources: [src/include/mpir_request.h:42-61]()

## Request Lifecycle

### Creation and Initialization

Requests are created through functions like `MPIR_Request_create`, which allocates memory from a request pool:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant API as "MPI API"
    participant Core as "MPICH Core"
    participant Pool as "Request Pool"
    
    App->>API: "MPI_Isend(), MPI_Irecv(), etc."
    API->>Core: "Create request"
    Core->>Pool: "MPIR_Request_create()"
    Pool-->>Core: "New request object"
    Core->>Core: "Initialize fields (kind, cc, etc.)"
    Core-->>API: "Return request handle"
    API-->>App: "Return MPI_Request"
```

Sources: [src/include/mpir_request.h:432-506](), [src/include/mpir_request.h:520-528]()

The `MPIR_Request_create` function:
1. Allocates a request object from a request pool
2. Sets the reference count to 1
3. Sets the request kind
4. Initializes the completion counter to 1 (incomplete)
5. Sets the status field to MPI_SUCCESS

### Testing and Waiting for Completion

Applications use `MPI_Test` and `MPI_Wait` to check or wait for request completion:

```mermaid
flowchart TD
    Test["MPIR_Test()"]
    Wait["MPIR_Wait()"]
    
    Test --> IsComplete{"Is Request Complete?
    MPIR_Request_is_complete()"}
    Wait --> IsComplete
    
    IsComplete -- "Yes" --> Process["Process Completion
    MPIR_Request_completion_processing()"]
    Process --> Return["Return status to user"]
    
    IsComplete -- "No" --> CheckProgress{"Test or Wait?"}
    CheckProgress -- "Test" --> TestProgress["MPID_Progress_test()"]
    CheckProgress -- "Wait" --> WaitProgress["MPID_Progress_wait()"]
    
    TestProgress --> ReturnNotDone["Return not complete (flag=0)"]
    WaitProgress --> BackToCheck["Check again"]
    BackToCheck --> IsComplete
```

Sources: [src/mpi/request/request_impl.c:196-249](), [src/mpi/request/request_impl.c:690-751]()

The core behavior is:
- `MPIR_Test`: Checks the completion counter once and returns
- `MPIR_Wait`: Loops, calling `MPID_Progress_wait()` until the request completes
- Both call `MPIR_Request_completion_processing()` when the request is complete

### Completion Processing

When a request completes, the MPICH core processes it based on its type:

```c
int MPIR_Request_completion_processing(MPIR_Request *request_ptr, MPI_Status *status);
```

Sources: [src/mpi/request/mpir_request.c:61-219]()

For different request types, completion processing performs different actions:
- For send/receive: Extracts the status information
- For collective operations: Cleans up buffers and extracts status
- For persistent requests: Resets the request for reuse
- For generalized requests: Calls the user-defined query function

### Freeing Requests

Once processed, requests are freed to return resources to the system:

```mermaid
flowchart TD
    Free["MPIR_Request_free()"]
    --> RefCount{"Decrement reference count
    Reference count = 0?"}
    
    RefCount -- "No" --> Done["Done (still in use)"]
    
    RefCount -- "Yes" --> ProcessKind{"Process based on kind"}
    
    ProcessKind --> ReleaseCommunicator["Release communicator reference"]
    ReleaseCommunicator --> ReturnToPool["Return to request pool
    MPIR_Handle_obj_free_unsafe()"]
```

Sources: [src/include/mpir_request.h:555-674]()

The `MPIR_Request_free` function:
1. Decrements the request's reference count
2. If the reference count reaches zero:
   - Calls kind-specific cleanup functions
   - Releases the associated communicator
   - Returns the request object to its pool

## Request Pools

MPICH uses multiple request pools for efficient memory management and thread safety:

```mermaid
graph TD
    App["Application Thread"] --> SelectPool["Select Request Pool"]
    SelectPool --> Pool0["Pool 0
    Direct and indirect blocks"]
    SelectPool --> Pool1["Pool 1
    For thread 1"]
    SelectPool --> PoolN["Pool N
    For thread N"]
    
    Pool0 --> Alloc0["Allocate request
    MPIR_Handle_obj_alloc_unsafe()"]
    Pool1 --> Alloc1["Allocate request
    MPIR_Handle_obj_alloc_unsafe()"]
    PoolN --> AllocN["Allocate request
    MPIR_Handle_obj_alloc_unsafe()"]
```

Sources: [src/include/mpir_request.h:254-290]()

Key characteristics:
- Multiple pools (up to MPIR_REQUEST_NUM_POOLS) enable thread-safe allocation
- Pools are indexed by Virtual Communication Interface (VCI) in thread-safe mode
- Request handles encode the pool index for proper deallocation
- Pool 0 contains MPIR_Request_direct[] for efficient common case allocation

## Special Request Types

### Persistent Requests

Persistent requests (PREQUEST_SEND, PREQUEST_RECV, PREQUEST_COLL) are reusable:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant API as "MPI API"
    participant PReq as "Persistent Request"
    participant RReq as "Real Request"
    
    App->>API: "MPI_Send_init() or MPI_Recv_init()"
    API-->>App: "Return persistent request"
    
    loop Can be used multiple times
        App->>API: "MPI_Start()"
        API->>PReq: "Start operation"
        PReq->>RReq: "Create real request"
        PReq->>PReq: "Store pointer to real request"
        API-->>App: "Operation started"
        
        App->>API: "MPI_Wait()"
        API->>RReq: "Wait for completion"
        RReq-->>API: "Operation complete"
        API->>PReq: "Reset for reuse (real_request = NULL)"
        PReq->>RReq: "Free real request"
        API-->>App: "Return status"
    end
    
    App->>API: "MPI_Request_free()"
    API->>PReq: "Free persistent request"
```

Sources: [src/mpi/request/mpir_request.c:99-154]()

### Generalized Requests

Generalized requests (GREQUEST) allow users to define custom completion semantics:

```mermaid
graph TD
    Create["MPI_Grequest_start() creates request"]
    --> Callbacks["Set user callbacks:
    - query_fn
    - free_fn
    - cancel_fn
    - poll_fn (extended)
    - wait_fn (extended)"]
    
    Test["MPI_Test() calls"]
    --> Poll["MPIR_Grequest_poll() if defined"]
    
    Wait["MPI_Wait() calls"]
    --> WaitFn["MPIR_Grequest_wait() if defined
    otherwise loops calling poll"]
    
    Complete["MPI_Grequest_complete() sets cc=0"]
    
    Free["When freed calls"]
    --> UserFree["User's free_fn"]
```

Sources: [src/mpi/request/mpir_request.c:310-455](), [src/include/mpir_request.h:83-102]()

## Multiple Request Operations

MPICH provides functions to test or wait on multiple requests:

| Function | Description |
|----------|-------------|
| `MPIR_Testall`/`MPIR_Waitall` | Test/wait for all requests to complete |
| `MPIR_Testany`/`MPIR_Waitany` | Test/wait for any request to complete |
| `MPIR_Testsome`/`MPIR_Waitsome` | Test/wait for some requests to complete |

These functions provide optimizations:
- Request batching with `MPIR_CVAR_REQUEST_BATCH_SIZE` for better cache usage
- Request property detection for more efficient processing
- Special handling for generalized requests

Sources: [src/mpi/request/request_impl.c:252-810]()

## MPI API Functions

The following MPI functions utilize the request management system:

| Function Group | Examples | Description |
|----------------|----------|-------------|
| Single Request Operations | `MPI_Test`, `MPI_Wait` | Test/wait for a single request |
| Multiple Request Operations | `MPI_Testall`, `MPI_Waitall`, `MPI_Testany`, `MPI_Waitany` | Operations on arrays of requests |
| Persistent Requests | `MPI_Start`, `MPI_Startall` | Start persistent requests |
| Generalized Requests | `MPI_Grequest_start`, `MPI_Grequest_complete` | User-defined request operations |
| Request Management | `MPI_Request_free`, `MPI_Cancel` | Free or cancel requests |
| Status Functions | `MPI_Request_get_status` | Non-destructive status checking |

Sources: [src/binding/c/request_api.txt]()

## Performance Considerations

Several MPICH environment variables affect request performance:

| Variable | Purpose |
|----------|---------|
| `MPIR_CVAR_PROGRESS_TIMEOUT` | Sets timeout for dumping outstanding requests |
| `MPIR_CVAR_REQUEST_ERR_FATAL` | Controls error handling in multiple request operations |
| `MPIR_CVAR_REQUEST_POLL_FREQ` | Controls polling frequency in wait operations |
| `MPIR_CVAR_REQUEST_BATCH_SIZE` | Batch size for request completion in Testall/Waitall |

Sources: [src/mpi/request/request_impl.c:9-56](), [src/include/mpir_request.h:12-27]()

---

# Page: Communicator Management

# Communicator Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/binding/c/rma_api.txt](src/binding/c/rma_api.txt)
- [src/include/mpir_comm.h](src/include/mpir_comm.h)
- [src/include/mpir_contextid.h](src/include/mpir_contextid.h)
- [src/mpi/comm/Makefile.mk](src/mpi/comm/Makefile.mk)
- [src/mpi/comm/builtin_comms.c](src/mpi/comm/builtin_comms.c)
- [src/mpi/comm/comm_impl.c](src/mpi/comm/comm_impl.c)
- [src/mpi/comm/comm_split.c](src/mpi/comm/comm_split.c)
- [src/mpi/comm/comm_split_type.c](src/mpi/comm/comm_split_type.c)
- [src/mpi/comm/comm_split_type_nbhd.c](src/mpi/comm/comm_split_type_nbhd.c)
- [src/mpi/comm/commutil.c](src/mpi/comm/commutil.c)
- [src/mpi/comm/contextid.c](src/mpi/comm/contextid.c)
- [src/mpi/comm/mpicomm.h](src/mpi/comm/mpicomm.h)
- [src/mpi/rma/rma_impl.c](src/mpi/rma/rma_impl.c)
- [src/mpid/ch3/channels/nemesis/src/ch3_init.c](src/mpid/ch3/channels/nemesis/src/ch3_init.c)
- [src/mpid/ch3/channels/nemesis/src/ch3i_comm.c](src/mpid/ch3/channels/nemesis/src/ch3i_comm.c)
- [src/mpid/ch3/include/mpidpost.h](src/mpid/ch3/include/mpidpost.h)
- [src/mpid/ch3/src/ch3u_comm.c](src/mpid/ch3/src/ch3u_comm.c)
- [src/mpid/ch3/src/ch3u_port.c](src/mpid/ch3/src/ch3u_port.c)
- [src/mpid/ch3/src/mpid_vc.c](src/mpid/ch3/src/mpid_vc.c)
- [src/mpid/ch4/include/mpidch4.h](src/mpid/ch4/include/mpidch4.h)
- [src/mpid/ch4/src/ch4_comm.c](src/mpid/ch4/src/ch4_comm.c)
- [src/mpid/ch4/src/ch4_win.c](src/mpid/ch4/src/ch4_win.c)

</details>



This page documents the creation, manipulation, and destruction of MPI communicators in MPICH. Communicators are fundamental objects in MPI that define a group of processes and provide a communication context for message passing operations. This documentation covers internal implementation details of how MPICH manages these communicator objects.

For information about the device layer implementation of communicators, see [Device Layer](#3). For details on communicator-specific collective operations, see [Collective Operations](#2.5).

## Communicator Overview

Communicators in MPICH provide process grouping and message isolation. Each communicator has a unique context ID that distinguishes messages sent through it from messages sent through other communicators. MPICH implements two types of communicators:

1. **Intracommunicators** - For communication within a single group of processes
2. **Intercommunicators** - For communication between two distinct groups of processes

```mermaid
graph TD
    subgraph "Communicator Types"
        Intracomm["Intracommunicator
        MPIR_COMM_KIND__INTRACOMM"]
        Intercomm["Intercommunicator
        MPIR_COMM_KIND__INTERCOMM"]
    end
    
    subgraph "Built-in Communicators"
        World["MPI_COMM_WORLD
        All processes"]
        Self["MPI_COMM_SELF
        Single process"]
        IWorld["MPIR_ICOMM_WORLD
        Internal copy of COMM_WORLD"]
    end
    
    subgraph "Creation Methods"
        Dup["Duplication
        MPIR_Comm_dup_impl()"]
        Split["Splitting
        MPIR_Comm_split_impl()"]
        SplitType["Split by Type
        MPIR_Comm_split_type()"]
        Create["From Group
        MPIR_Comm_create_impl()"]
    end
    
    Intracomm --- World
    Intracomm --- Self
    Intracomm --- IWorld
    
    Intracomm --> Dup
    Intracomm --> Split
    Intracomm --> SplitType
    Intracomm --> Create
    
    Intercomm --> Create
```

Sources: [src/include/mpir_comm.h:19-22](), [src/include/mpir_comm.h:112-240](), [src/mpi/comm/commutil.c:16-26]().

## Communicator Structure

The communicator structure `MPIR_Comm` contains numerous fields for managing communication, process groups, and attributes:

```mermaid
classDiagram
    class MPIR_Comm {
        +MPIR_OBJECT_HEADER
        +int context_id
        +int recvcontext_id
        +int rank
        +int local_size
        +int remote_size
        +MPIR_Group* local_group
        +MPIR_Group* remote_group
        +MPIR_Comm_kind_t comm_kind
        +int attr
        +int hierarchy_flags
        +MPIR_Comm* node_comm
        +MPIR_Comm* node_roots_comm
        +int* intranode_table
        +int* internode_table
        +MPIR_Comm* local_comm
        +char name[MPI_MAX_OBJECT_NAME]
        +MPIR_Errhandler* errhandler
        +MPIR_Attribute* attributes
        +bool vcis_enabled
        +int hints[MPIR_COMM_HINT_MAX]
    }
```

Key fields include:
- **context_id/recvcontext_id**: Unique identifiers used to tag and match messages
- **local_group/remote_group**: Process groups associated with the communicator
- **comm_kind**: Indicates if communicator is intra or inter
- **rank/local_size/remote_size**: The rank of this process and sizes of the groups
- **hierarchy information**: Optimizations for process topology (node_comm, node_roots_comm, etc.)
- **hints**: Performance and behavior hints, like assertions about communication patterns

Sources: [src/include/mpir_comm.h:112-240](), [src/mpi/comm/commutil.c:270-301]().

## Communicator Lifecycle

### Initialization

Communicator lifecycle begins with initialization. The core functions for this stage are:

1. `MPII_Comm_init` - Initializes the fields of a communicator structure
2. `MPIR_Comm_create` - Allocates a new communicator structure and initializes it
3. `MPII_Comm_copy` - Creates a copy of a communicator with a new context ID

```mermaid
flowchart TD
    Create["MPIR_Comm_create()
    Allocate memory"]
    --> Init["MPII_Comm_init()
    Initialize fields"]
    --> Commit["MPIR_Comm_commit()
    Finalize setup"]
    
    Commit --> Hierarchy["check_hierarchy()
    Detect process topology"]
    Commit --> SubComms["MPIR_Comm_create_subcomms()
    Create node/roots comms"]
    Commit --> PreHook["MPID_Comm_commit_pre_hook()
    Device-specific setup"]
    Commit --> CollInit["MPIR_Coll_comm_init()
    Setup collectives"]
    Commit --> PostHook["MPID_Comm_commit_post_hook()
    Device-specific finalization"]
```

Sources: [src/mpi/comm/commutil.c:270-336](), [src/mpi/comm/commutil.c:344-368](), [src/mpi/comm/commutil.c:802-845]().

### Creation Methods

MPICH provides several methods to create communicators:

1. **Duplication** - Creates an exact copy with a new context ID
   - `MPIR_Comm_dup_impl` - Standard duplication
   - `MPIR_Comm_dup_with_info_impl` - Duplication with info hints

2. **Splitting** - Divides an existing communicator based on colors and keys
   - `MPIR_Comm_split_impl` - General splitting 
   - `MPIR_Comm_split_type_impl` - Split by type (shared memory, etc.)

3. **Creation from Groups** - Creates a new communicator from a group of processes
   - `MPIR_Comm_create_impl` - Creates intra or intercomm from a group
   - `MPIR_Comm_create_group_impl` - Creates from a group with a local operation

4. **Intercommunicator Creation** - Creates a communicator between two groups
   - `MPIR_Intercomm_create_from_groups_impl` - Creates intercomm from two groups

Sources: [src/mpi/comm/comm_impl.c:474-504](), [src/mpi/comm/comm_split.c:82-280](), [src/mpi/comm/comm_impl.c:383-399](), [src/mpi/comm/comm_impl.c:530-612]().

### Hierarchical Optimizations

MPICH optimizes communication by identifying the process hierarchy (nodes and processes within nodes) and creating specialized sub-communicators:

```mermaid
flowchart TD
    Comm["Parent Communicator
    (MPIR_Comm)"]
    
    Comm --> NodeComm["Node Communicator
    (node_comm)
    Processes on same node"]
    
    Comm --> RootsComm["Node Roots Communicator
    (node_roots_comm)
    One process per node"]
    
    Comm -- "Rank 0" --> RootsComm
    Comm -- "Same node" --> NodeComm
    
    subgraph "Hierarchy Detection"
        CheckHierarchy["check_hierarchy()
        Detects topology"]
        CreateSubcomms["MPIR_Comm_create_subcomms()
        Creates sub-communicators"]
    end
    
    CheckHierarchy --> CreateSubcomms
```

This hierarchy is useful for:
- Two-level collective operations (first within node, then between nodes)
- Shared memory operations for processes on the same node
- Network topology-aware communication

Sources: [src/mpi/comm/commutil.c:447-579](), [src/mpi/comm/commutil.c:659-726](), [src/mpi/comm/commutil.c:728-763]().

## Context ID Management

Context IDs are crucial for distinguishing messages between different communicators. MPICH maintains a global bitmask `context_mask` to track allocated context IDs and provides functions for allocation:

```mermaid
flowchart TD
    GetContextID["MPIR_Get_contextid_sparse()
    Main allocation function"]
    
    GetContextID --> GetSparseGroup["MPIR_Get_contextid_sparse_group()
    Core allocation logic"]
    
    GetSparseGroup --> LocateBit["locate_context_bit()
    Find available bit in mask"]
    
    LocateBit --> AllocateBit["allocate_context_bit()
    Mark bit as used in context_mask"]
    
    subgraph "Context ID Structure"
        direction TB
        CID["Context ID (32-bit)"]
        Prefix["PREFIX bits (16 or 20)
        Main identifier"]
        Subcomm["SUBCOMM bits (2)
        0=parent, 1=intranode, 2=internode"]
        LocalComm["IS_LOCALCOMM bit (1)
        Local intercomm flag"]
        Suffix["SUFFIX bit (1)
        0=pt2pt, 1=collective"]
        
        CID --> Prefix
        CID --> Subcomm
        CID --> LocalComm
        CID --> Suffix
    end
    
    subgraph "Bitmask Management"
        ContextMask["static uint32_t context_mask[MPIR_MAX_CONTEXT_MASK]
        Global allocation tracker"]
        InitMask["MPIR_context_id_init()
        Initialize mask"]
        FindAlloc["find_and_allocate_context_id()
        Locate and allocate"]
    end
    
    AllocateBit --> ContextMask
    InitMask --> ContextMask
    FindAlloc --> ContextMask
```

**Context ID Allocation Process:**

1. **Sparse Allocation**: `MPIR_Get_contextid_sparse()` uses a collective algorithm to ensure all processes agree on the allocated context ID
2. **Bit Management**: The global `context_mask` array tracks which context IDs are available using bitwise operations
3. **Hierarchical IDs**: Sub-communicators (like `node_comm`) get derived context IDs by adding offsets like `MPIR_CONTEXT_INTRANODE_OFFSET`

**Context ID Structure Fields:**
- **PREFIX bits** - Core identifier (16 or 20 bits based on `HAVE_EXTENDED_CONTEXT_BITS`)
- **SUBCOMM bits** - Sub-communicator type (parent=0, intranode=1, internode=2)  
- **IS_LOCALCOMM bit** - Set for local communicators in intercommunicators
- **SUFFIX bit** - Separates point-to-point (0) from collective (1) communication

Context ID allocation is a collective operation involving all processes in the parent communicator to ensure consistency.

Sources: [src/mpi/comm/contextid.c:278-283](), [src/mpi/comm/contextid.c:174-254](), [src/mpi/comm/contextid.c:37-38](), [src/include/mpir_contextid.h:33-37]().

## Communicator Attributes and Hints

Communicators can have attributes (key-value pairs) and hints to optimize behavior:

### Attributes
- User-defined attributes through the MPI_Attr_* functions
- Copied when duplicating communicators
- Can have associated callback functions

### Hints
Communicators support various hints to guide implementation behavior through the hints system:

```mermaid
graph TB
    subgraph "Hint Registration System"
        HintInit["MPIR_Comm_hint_init()
        Initialize predefined hints"]
        HintRegister["MPIR_Comm_register_hint()
        Register hint with callback"]
        HintList["MPIR_comm_hint_list[]
        Global hint registry"]
    end
    
    subgraph "Predefined Hints"
        NoAnyTag["MPIR_COMM_HINT_NO_ANY_TAG
        mpi_assert_no_any_tag"]
        NoAnySrc["MPIR_COMM_HINT_NO_ANY_SOURCE  
        mpi_assert_no_any_source"]
        ExactLen["MPIR_COMM_HINT_EXACT_LENGTH
        mpi_assert_exact_length"]
        Overtaking["MPIR_COMM_HINT_ALLOW_OVERTAKING
        mpi_assert_allow_overtaking"]
        PersistentOrdering["MPIR_COMM_HINT_STRICT_PCOLL_ORDERING
        mpi_assert_strict_persistent_collective_ordering"]
        VCI["MPIR_COMM_HINT_VCI
        Virtual Communication Interface selection"]
    end
    
    subgraph "Hint Processing"
        SetHints["MPII_Comm_set_hints()
        Parse info and set hints"]
        GetHints["MPII_Comm_get_hints()
        Extract hints to info"]
        ParseValue["parse_string_value()
        Convert string to int"]
        GetStringValue["get_string_value()
        Convert int to string"]
    end
    
    HintInit --> HintList
    HintRegister --> HintList
    HintList --> SetHints
    SetHints --> ParseValue
    GetHints --> GetStringValue
    
    SetHints --> NoAnyTag
    SetHints --> NoAnySrc
    SetHints --> ExactLen
    SetHints --> Overtaking
    SetHints --> PersistentOrdering
    SetHints --> VCI
```

**Hint Storage and Access:**
- Hints are stored as integers in `comm_ptr->hints[MPIR_COMM_HINT_MAX]` array
- Each hint has a registered index, type (bool/int), attributes, and optional callback function
- Device-specific hints can be registered dynamically during initialization

Sources: [src/mpi/comm/commutil.c:98-133](), [src/mpi/comm/commutil.c:135-156](), [src/mpi/comm/commutil.c:223-243]().

## Communicator Release

When communicators are no longer needed, they must be released properly:

```mermaid
flowchart TD
    FreeComm["MPIR_Comm_free_impl()
    Main entry point"]
    
    FreeComm --> Release["MPIR_Comm_release()
    Decrement reference count"]
    
    Release --> RefCheck{{"Reference count == 0?"}}
    
    RefCheck -- "Yes" --> DeleteInternal["MPIR_Comm_delete_internal()
    Free resources"]
    
    DeleteInternal --> FreeAttr["Free attributes"]
    DeleteInternal --> CloseVCs["Close virtual connections"]
    DeleteInternal --> ReleaseGroups["Release groups"]
    DeleteInternal --> FreeMemory["Free communicator memory"]
    
    RefCheck -- "No" --> Done["Done
    (Communicator still in use)"]
```

The release process:
1. Decrements the reference count
2. When count reaches zero, frees associated resources:
   - Attributes
   - Process groups
   - Device-specific resources
   - The communicator structure itself

Sources: [src/mpi/comm/commutil.c:1060-1300](), [src/include/mpir_comm.h:300-315]().

## Special Communicator Types

### Subcomm (Internal Communicators)

MPICH uses lightweight "subcomms" for internal operations like node-level communication. These are optimized communicators with minimal overhead.

```c
int MPIR_Subcomm_create(MPIR_Comm * comm, int sub_size, int sub_rank, int *procs,
                        int context_offset, MPIR_Comm ** subcomm_out)
```

### Intercomm (Inter-Communicators)

Intercommunicators connect two distinct groups of processes. Creating them involves:
1. Exchanging group information between "leaders" of each group
2. Creating new context IDs
3. Setting up communication between the two groups

Sources: [src/mpi/comm/commutil.c:585-657](), [src/mpid/ch4/src/ch4_comm.c:321-423]().

## Device Layer Integration

Communicator operations have device-specific hooks that allow the underlying device to perform necessary setup:

```mermaid
flowchart TD
    CommitProcess["MPIR_Comm_commit()"]
    
    CommitProcess --> PreHook["MPID_Comm_commit_pre_hook()
    Device-specific setup"]
    
    PreHook --> Device["Device Implementation
    (CH3 or CH4)"]
    
    CommitProcess --> CollInit["MPIR_Coll_comm_init()
    Initialize collective operations"]
    
    CommitProcess --> PostHook["MPID_Comm_commit_post_hook()
    Device-specific finalization"]
    
    PostHook --> Device
    
    FreeProcess["MPIR_Comm_release()"] --> FreeHook["MPID_Comm_free_hook()
    Device cleanup"]
    
    FreeHook --> Device
```

Devices can:
- Set up device-specific state for the communicator
- Register device-specific communication methods
- Optimize communication based on communicator properties

Sources: [src/mpid/ch4/src/ch4_comm.c:121-156](), [src/mpid/ch4/src/ch4_comm.c:158-204](), [src/mpid/ch4/src/ch4_comm.c:206-284]().

## Communicator Splitting by Type

MPICH supports special communicator creation methods that split based on process characteristics through `MPIR_Comm_split_type()`:

```mermaid
flowchart TD
    SplitTypeImpl["MPIR_Comm_split_type_impl()
    Main entry point"]
    
    SplitTypeImpl --> DeviceFns{"MPIR_Comm_fns->split_type
    Device override?"}
    
    DeviceFns -- "Yes" --> DeviceSplit["Device-specific split
    (e.g., CH4, CH3)"]
    
    DeviceFns -- "No" --> CoreSplit["MPIR_Comm_split_type()
    Core implementation"]
    
    CoreSplit --> FilterUndef["Filter MPI_UNDEFINED
    via MPIR_Comm_split_impl()"]
    
    FilterUndef --> TypeSwitch{"Split Type?"}
    
    TypeSwitch -- "MPI_COMM_TYPE_SHARED" --> SharedSplit["MPIR_Comm_split_type_self()
    or split by node"]
    
    TypeSwitch -- "MPI_COMM_TYPE_HW_GUIDED" --> HWGuided["split_type_hw_guided()
    Use mpi_hw_resource_type info"]
    
    TypeSwitch -- "MPI_COMM_TYPE_HW_UNGUIDED" --> HWUnguided["split_type_hw_unguided()
    Auto-detect topology"]
    
    TypeSwitch -- "MPI_COMM_TYPE_RESOURCE_GUIDED" --> ResourceGuided["Use mpi_hw_resource_type
    or mpi_pset_name info"]
    
    TypeSwitch -- "MPIX_COMM_TYPE_NEIGHBORHOOD" --> Neighborhood["MPIR_Comm_split_type_neighborhood()
    Network topology split"]
    
    subgraph "Hardware-Guided Split Details"
        HWGuided --> InfoKey["MPII_collect_info_key()
        Get mpi_hw_resource_type"]
        InfoKey --> ResourceCheck{"Resource Type?"}
        
        ResourceCheck -- "mpi_shared_memory" --> NodeSplit["Split by node
        Same as MPI_COMM_TYPE_SHARED"]
        ResourceCheck -- "package/numanode/core" --> NodeFirst["split_type_by_node()
        Get node communicator first"]
        NodeFirst --> HWTopoSplit["MPIR_hwtopo_get_obj_by_name()
        Split by hardware object"]
    end
    
    subgraph "Hardware-Unguided Split"
        HWUnguided --> TryNode["Try node split first"]
        TryNode --> TryTopo["Try topology hierarchy:
        package, numanode, cpu, core, hwthread"]
        TryTopo --> FirstSubset["Return first true subset"]
    end
```

**Split Type Functions:**

1. **`MPIR_Comm_split_type_self()`** - Creates `MPI_COMM_SELF` duplicate for shared memory splits on non-SMP systems
2. **`split_type_by_node()`** - Uses `MPID_Get_node_id()` to split by node ID
3. **`node_split()`** - Uses hardware topology (`MPIR_hwtopo_get_obj_by_name()`) to split within nodes
4. **`MPIR_Comm_split_type_node_topo()`** - Device layer function for topology-aware node splits

**Hardware Resource Types Supported:**
- `mpi_shared_memory` - Split by shared memory accessibility  
- `package` - Split by CPU package/socket
- `numanode` - Split by NUMA domain
- `cpu` - Split by CPU
- `core` - Split by CPU core
- `hwthread` - Split by hardware thread
- `bindset` - Split by process binding set

Sources: [src/mpi/comm/comm_split_type.c:95-114](), [src/mpi/comm/comm_split_type.c:19-93](), [src/mpi/comm/comm_split_type.c:144-193](), [src/mpi/comm/comm_split_type.c:195-260]().

## Session Integration

MPICH's Session feature (MPI 4.0) integrates with communicators by maintaining a session pointer in each communicator:

```mermaid
graph TD
    Session["MPIR_Session
    MPI_Session object"]
    
    Session -->|"contains reference to"| CommGroup["Communicator Groups"]
    
    CommGroup -->|"used to create"| Comm["MPIR_Comm
    with session_ptr"]
    
    Comm -->|"session_ptr refers back to"| Session
```

When a communicator is created from a session:
1. The communicator stores a reference to its parent session
2. Communicator resources are scoped to the session
3. Sessions ensure communicator cleanup on MPI_Session_finalize

Sources: [src/include/mpir_comm.h:160](), [src/mpi/comm/commutil.c:391](), [src/mpi/comm/commutil.c:948]().

## Error Handling

Communicators have associated error handlers that determine error behavior:

1. Each communicator has an optional errhandler field
2. Error handlers can be set with MPI_Comm_set_errhandler
3. Error handlers are reference counted and inherited during duplication

Communicator functions use the standard MPIR error macros to propagate errors through the stack.

Sources: [src/include/mpir_comm.h:159-165](). [src/mpi/comm/commutil.c:955-961]().

---

# Page: Datatype System

# Datatype System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/binding/c/datatype_api.txt](src/binding/c/datatype_api.txt)
- [src/include/mpir_datatype.h](src/include/mpir_datatype.h)
- [src/include/mpir_misc.h](src/include/mpir_misc.h)
- [src/include/mpir_pt2pt.h](src/include/mpir_pt2pt.h)
- [src/include/mpir_typerep.h](src/include/mpir_typerep.h)
- [src/mpi/datatype/Makefile.mk](src/mpi/datatype/Makefile.mk)
- [src/mpi/datatype/datatype_impl.c](src/mpi/datatype/datatype_impl.c)
- [src/mpi/datatype/get_elements_x.c](src/mpi/datatype/get_elements_x.c)
- [src/mpi/datatype/pairtypes.c](src/mpi/datatype/pairtypes.c)
- [src/mpi/datatype/type_contents.c](src/mpi/datatype/type_contents.c)
- [src/mpi/datatype/type_create.c](src/mpi/datatype/type_create.c)
- [src/mpi/datatype/type_create_darray.c](src/mpi/datatype/type_create_darray.c)
- [src/mpi/datatype/type_create_subarray.c](src/mpi/datatype/type_create_subarray.c)
- [src/mpi/datatype/type_debug.c](src/mpi/datatype/type_debug.c)
- [src/mpi/datatype/typerep/Makefile.mk](src/mpi/datatype/typerep/Makefile.mk)
- [src/mpi/datatype/typerep/dataloop/Makefile.mk](src/mpi/datatype/typerep/dataloop/Makefile.mk)
- [src/mpi/datatype/typerep/dataloop/dataloop.c](src/mpi/datatype/typerep/dataloop/dataloop.c)
- [src/mpi/datatype/typerep/dataloop/dataloop.h](src/mpi/datatype/typerep/dataloop/dataloop.h)
- [src/mpi/datatype/typerep/dataloop/dataloop_internal.h](src/mpi/datatype/typerep/dataloop/dataloop_internal.h)
- [src/mpi/datatype/typerep/dataloop/dataloop_iov.c](src/mpi/datatype/typerep/dataloop/dataloop_iov.c)
- [src/mpi/datatype/typerep/dataloop/looputil.c](src/mpi/datatype/typerep/dataloop/looputil.c)
- [src/mpi/datatype/typerep/dataloop/veccpy.h](src/mpi/datatype/typerep/dataloop/veccpy.h)
- [src/mpi/datatype/typerep/src/Makefile.mk](src/mpi/datatype/typerep/src/Makefile.mk)
- [src/mpi/datatype/typerep/src/errnames.txt](src/mpi/datatype/typerep/src/errnames.txt)
- [src/mpi/datatype/typerep/src/subconfigure.m4](src/mpi/datatype/typerep/src/subconfigure.m4)
- [src/mpi/datatype/typerep/src/typerep_dataloop_commit.c](src/mpi/datatype/typerep/src/typerep_dataloop_commit.c)
- [src/mpi/datatype/typerep/src/typerep_dataloop_create.c](src/mpi/datatype/typerep/src/typerep_dataloop_create.c)
- [src/mpi/datatype/typerep/src/typerep_dataloop_debug.c](src/mpi/datatype/typerep/src/typerep_dataloop_debug.c)
- [src/mpi/datatype/typerep/src/typerep_dataloop_iov.c](src/mpi/datatype/typerep/src/typerep_dataloop_iov.c)
- [src/mpi/datatype/typerep/src/typerep_dataloop_pack.c](src/mpi/datatype/typerep/src/typerep_dataloop_pack.c)
- [src/mpi/datatype/typerep/src/typerep_dataloop_pack_external.c](src/mpi/datatype/typerep/src/typerep_dataloop_pack_external.c)
- [src/mpi/datatype/typerep/src/typerep_ext32.c](src/mpi/datatype/typerep/src/typerep_ext32.c)
- [src/mpi/datatype/typerep/src/typerep_flatten.c](src/mpi/datatype/typerep/src/typerep_flatten.c)
- [src/mpi/datatype/typerep/src/typerep_internal.h](src/mpi/datatype/typerep/src/typerep_internal.h)
- [src/mpi/datatype/typerep/src/typerep_pre.h](src/mpi/datatype/typerep/src/typerep_pre.h)
- [src/mpi/datatype/typerep/src/typerep_util.h](src/mpi/datatype/typerep/src/typerep_util.h)
- [src/mpi/datatype/typerep/src/typerep_yaksa_commit.c](src/mpi/datatype/typerep/src/typerep_yaksa_commit.c)
- [src/mpi/datatype/typerep/src/typerep_yaksa_create.c](src/mpi/datatype/typerep/src/typerep_yaksa_create.c)
- [src/mpi/datatype/typerep/src/typerep_yaksa_debug.c](src/mpi/datatype/typerep/src/typerep_yaksa_debug.c)
- [src/mpi/datatype/typerep/src/typerep_yaksa_init.c](src/mpi/datatype/typerep/src/typerep_yaksa_init.c)
- [src/mpi/datatype/typerep/src/typerep_yaksa_iov.c](src/mpi/datatype/typerep/src/typerep_yaksa_iov.c)
- [src/mpi/datatype/typerep/src/typerep_yaksa_pack.c](src/mpi/datatype/typerep/src/typerep_yaksa_pack.c)
- [src/mpi/datatype/typerep/src/typerep_yaksa_pack_external.c](src/mpi/datatype/typerep/src/typerep_yaksa_pack_external.c)
- [src/mpi/datatype/typeutil.c](src/mpi/datatype/typeutil.c)
- [src/mpi/misc/utils.c](src/mpi/misc/utils.c)

</details>



## Purpose and Scope

The MPICH Datatype System provides comprehensive support for MPI datatype handling, including type creation, memory layout representation, and efficient data movement operations. This system manages both predefined MPI datatypes and user-defined derived datatypes, with optimizations for different memory types including GPU memory.

For communication device specifics, see [Communication Devices](#3). For GPU integration details, see [GPU Support and IPC](#4.1).

## Core Architecture

The datatype system is built around the `MPIR_Datatype` structure and employs a pluggable type representation engine architecture that can use either YAKSA (modern) or Dataloop (legacy) backends.

```mermaid
graph TB
    subgraph "MPI API Layer"
        API_FUNCS["MPI_Type_* Functions"]
        PACK_UNPACK["MPI_Pack/Unpack"]
        TYPE_OPS["Type Operations"]
    end
    
    subgraph "Core Datatype Management"
        MPIR_DT["MPIR_Datatype Structure"]
        TYPE_CREATE["Type Creation (MPIR_Type_*)"]
        TYPE_UTIL["Type Utilities"]
        BUILTIN_MGR["Builtin Type Manager"]
    end
    
    subgraph "Internal Type System"
        INTERNAL_TYPES["Internal Type Constants"]
        TYPE_MAPPING["Type Mapping Logic"]
        PAIR_TYPES["Pair Type Handling"]
    end
    
    subgraph "Type Representation Engines"
        YAKSA["YAKSA Engine"]
        DATALOOP["Dataloop Engine"]
    end
    
    subgraph "Memory Operations"
        LOCAL_COPY["MPIR_Localcopy"]
        GPU_OPS["GPU Memory Ops"]
        PACK_OPS["Pack/Unpack Ops"]
    end
    
    API_FUNCS --> TYPE_CREATE
    PACK_UNPACK --> PACK_OPS
    TYPE_OPS --> TYPE_UTIL
    
    TYPE_CREATE --> MPIR_DT
    TYPE_UTIL --> MPIR_DT
    BUILTIN_MGR --> MPIR_DT
    
    MPIR_DT --> INTERNAL_TYPES
    MPIR_DT --> TYPE_MAPPING
    MPIR_DT --> PAIR_TYPES
    
    MPIR_DT --> YAKSA
    MPIR_DT --> DATALOOP
    
    YAKSA --> LOCAL_COPY
    DATALOOP --> LOCAL_COPY
    LOCAL_COPY --> GPU_OPS
    LOCAL_COPY --> PACK_OPS
```

**Sources:** [src/include/mpir_datatype.h:287-342](), [src/mpi/datatype/typeutil.c:12-21](), [src/include/mpir_typerep.h:12-107]()

## Core Datatype Structure

The `MPIR_Datatype` structure is the central data structure that represents all MPI datatypes in MPICH:

```mermaid
graph TB
    subgraph "MPIR_Datatype Structure"
        HANDLE["handle: MPI_Datatype"]
        REF_COUNT["ref_count: int"]
        
        subgraph "Size and Layout"
            SIZE["size: MPI_Aint"]
            EXTENT["extent: MPI_Aint"]
            LB_UB["lb, ub: MPI_Aint"]
            TRUE_LB_UB["true_lb, true_ub: MPI_Aint"]
        end
        
        subgraph "Type Information"
            BASIC_TYPE["basic_type: int"]
            BUILTIN_SIZE["builtin_element_size: MPI_Aint"]
            N_ELEMENTS["n_builtin_elements: MPI_Aint"]
            IS_CONTIG["is_contig: int"]
            IS_COMMITTED["is_committed: int"]
        end
        
        subgraph "Contents and Representation"
            CONTENTS["contents: MPIR_Datatype_contents*"]
            FLATTENED["flattened: void*"]
            TYPEREP["typerep.handle: MPIR_TYPEREP_HANDLE_TYPE"]
            NUM_CONTIG["typerep.num_contig_blocks: MPI_Aint"]
        end
        
        ATTRIBUTES["attributes: MPIR_Attribute*"]
        NAME["name: char[MPI_MAX_OBJECT_NAME]"]
    end
```

**Sources:** [src/include/mpir_datatype.h:287-342]()

## Internal Type System

MPICH uses an internal type system that maps external MPI datatypes to optimized internal representations. This system supports type swapping for better performance and compatibility.

```mermaid
graph LR
    subgraph "External MPI Types"
        MPI_INT["MPI_INT"]
        MPI_FLOAT["MPI_FLOAT"]
        MPI_DOUBLE["MPI_DOUBLE"]
        MPI_CHAR["MPI_CHAR"]
        DERIVED["User Derived Types"]
    end
    
    subgraph "Internal Type Constants"
        MPIR_INT32["MPIR_INT32<br/>0x4c810400"]
        MPIR_FLOAT32["MPIR_FLOAT32<br/>0x4c830400"]
        MPIR_FLOAT64["MPIR_FLOAT64<br/>0x4c830800"]
        MPIR_INT8["MPIR_INT8<br/>0x4c810100"]
        MPIR_FIXED["MPIR_FIXED*<br/>Communication Only"]
    end
    
    subgraph "Type Categories"
        SIGNED["MPIR_TYPE_SIGNED<br/>0x010000"]
        UNSIGNED["MPIR_TYPE_UNSIGNED<br/>0x020000"]
        FLOAT["MPIR_TYPE_FLOAT<br/>0x030000"]
        COMPLEX["MPIR_TYPE_COMPLEX<br/>0x040000"]
        FIXED["MPIR_TYPE_FIXED<br/>0x000000"]
    end
    
    MPI_INT --> MPIR_INT32
    MPI_FLOAT --> MPIR_FLOAT32
    MPI_DOUBLE --> MPIR_FLOAT64
    MPI_CHAR --> MPIR_INT8
    
    MPIR_INT32 --> SIGNED
    MPIR_FLOAT32 --> FLOAT
    MPIR_FLOAT64 --> FLOAT
    MPIR_INT8 --> SIGNED
```

The internal type handle format encodes type information in a 32-bit pattern:
- **AA (0x4c)**: Works with `HANDLE_IS_BUILTIN()`
- **BB**: Type category (SIGNED, UNSIGNED, FLOAT, etc.)
- **CC**: Type size in bytes
- **DD**: Index of the original builtin type

**Sources:** [src/include/mpir_datatype.h:22-84](), [src/mpi/datatype/typeutil.c:28-108]()

## Type Representation Engines

MPICH supports two type representation engines that handle the actual memory layout and operations for datatypes:

```mermaid
graph TB
    subgraph "Engine Selection"
        CONFIG_CHECK{{"Device Selection"}}
        CH4_DEVICE["CH4 Device"]
        CH3_DEVICE["CH3 Device"]
        USER_CHOICE["--with-datatype-engine"]
    end
    
    subgraph "YAKSA Engine (Modern)"
        YAKSA_INIT["MPIR_Typerep_init()"]
        YAKSA_CREATE["YAKSA Type Creation"]
        YAKSA_PACK["YAKSA Pack/Unpack"]
        YAKSA_GPU["GPU Support"]
        YAKSA_REDUCE["Reduction Operations"]
    end
    
    subgraph "Dataloop Engine (Legacy)"
        DL_INIT["Dataloop Initialization"]
        DL_CREATE["Dataloop Construction"]
        DL_SEGMENT["Segment Processing"]
        DL_PACK["Manual Pack/Unpack"]
    end
    
    CONFIG_CHECK --> CH4_DEVICE
    CONFIG_CHECK --> CH3_DEVICE
    CONFIG_CHECK --> USER_CHOICE
    
    CH4_DEVICE --> YAKSA_INIT
    CH3_DEVICE --> DL_INIT
    USER_CHOICE --> YAKSA_INIT
    USER_CHOICE --> DL_INIT
    
    YAKSA_INIT --> YAKSA_CREATE
    YAKSA_CREATE --> YAKSA_PACK
    YAKSA_PACK --> YAKSA_GPU
    YAKSA_PACK --> YAKSA_REDUCE
    
    DL_INIT --> DL_CREATE
    DL_CREATE --> DL_SEGMENT
    DL_SEGMENT --> DL_PACK
```

### YAKSA Engine
The YAKSA engine is the modern, high-performance backend that provides:
- GPU-aware operations
- Optimized reduction operations  
- Better performance for complex datatypes
- Stream-based operations

### Dataloop Engine
The legacy dataloop engine provides:
- Backwards compatibility
- Manual segment processing
- Platform-specific optimizations

**Sources:** [src/mpi/datatype/typerep/src/subconfigure.m4:14-29](), [src/mpi/datatype/typerep/src/typerep_yaksa_init.c:204-242]()

## Type Creation and Management

The datatype system provides a layered approach to type creation with three distinct function sets:

```mermaid
graph TB
    subgraph "MPI API Functions"
        MPI_TYPE_CONTIGUOUS["MPI_Type_contiguous"]
        MPI_TYPE_VECTOR["MPI_Type_vector"]
        MPI_TYPE_INDEXED["MPI_Type_indexed"]
        MPI_TYPE_STRUCT["MPI_Type_struct"]
    end
    
    subgraph "Implementation Layer (MPIR_*_impl)"
        IMPL_CONTIGUOUS["MPIR_Type_contiguous_impl"]
        IMPL_VECTOR["MPIR_Type_vector_impl"]
        IMPL_INDEXED["MPIR_Type_indexed_impl"]
        IMPL_STRUCT["MPIR_Type_struct_impl"]
    end
    
    subgraph "Core Creation Layer (MPIR_Type_*)"
        CORE_CONTIGUOUS["MPIR_Type_contiguous"]
        CORE_VECTOR["MPIR_Type_vector"]
        CORE_INDEXED["MPIR_Type_indexed"]
        CORE_STRUCT["MPIR_Type_struct"]
    end
    
    subgraph "Engine-Specific Creation"
        YAKSA_CREATE_CONTIG["MPIR_Typerep_create_contig"]
        YAKSA_CREATE_VECTOR["MPIR_Typerep_create_vector"]
        DATALOOP_CREATE["Dataloop Creation"]
    end
    
    subgraph "Type Utilities"
        CONTENTS_SET["MPIR_Datatype_set_contents"]
        TYPE_COMMIT["MPIR_Type_commit"]
        TYPE_FREE["MPIR_Type_free"]
    end
    
    MPI_TYPE_CONTIGUOUS --> IMPL_CONTIGUOUS
    MPI_TYPE_VECTOR --> IMPL_VECTOR
    MPI_TYPE_INDEXED --> IMPL_INDEXED
    MPI_TYPE_STRUCT --> IMPL_STRUCT
    
    IMPL_CONTIGUOUS --> CORE_CONTIGUOUS
    IMPL_VECTOR --> CORE_VECTOR
    IMPL_INDEXED --> CORE_INDEXED
    IMPL_STRUCT --> CORE_STRUCT
    
    CORE_CONTIGUOUS --> YAKSA_CREATE_CONTIG
    CORE_VECTOR --> YAKSA_CREATE_VECTOR
    CORE_CONTIGUOUS --> DATALOOP_CREATE
    CORE_VECTOR --> DATALOOP_CREATE
    
    IMPL_CONTIGUOUS --> CONTENTS_SET
    CONTENTS_SET --> TYPE_COMMIT
    TYPE_COMMIT --> TYPE_FREE
```

The type creation process follows this pattern:
1. **Core Creation**: Creates the basic datatype structure
2. **Implementation Layer**: Adds combiner contents and handles attributes  
3. **Engine Integration**: Delegates to appropriate type representation engine

**Sources:** [src/mpi/datatype/type_create.c:24-101](), [src/include/mpir_datatype.h:594-691]()

## Memory Operations

The datatype system provides sophisticated memory operations that handle different memory types and optimization strategies:

```mermaid
graph TB
    subgraph "High-Level Operations"
        MPIR_LOCALCOPY["MPIR_Localcopy"]
        MPIR_ILOCALCOPY["MPIR_Ilocalcopy"]
        MPIR_LOCALCOPY_GPU["MPIR_Localcopy_gpu"]
        MPIR_PACK["MPIR_Pack_impl"]
        MPIR_UNPACK["MPIR_Unpack_impl"]
    end
    
    subgraph "Core Copy Engine"
        DO_LOCALCOPY["do_localcopy()"]
        DO_LOCALCOPY_GPU["do_localcopy_gpu()"]
        COPY_KINDS["Copy Kinds:<br/>BLOCKING<br/>NONBLOCKING<br/>STREAM"]
    end
    
    subgraph "Type Representation Operations"
        TYPEREP_PACK["MPIR_Typerep_pack"]
        TYPEREP_UNPACK["MPIR_Typerep_unpack"]
        TYPEREP_COPY["MPIR_Typerep_copy"]
        TYPEREP_IPACK["MPIR_Typerep_ipack"]
    end
    
    subgraph "Memory Type Detection"
        POINTER_ATTR["MPL_pointer_attr_t"]
        GPU_QUERY["MPIR_GPU_query_pointer_attr"]
        HOST_CHECK["IS_HOST() check"]
        DEVICE_CHECK["MPL_gpu_attr_is_strict_dev()"]
    end
    
    subgraph "Optimized Paths"
        CONTIG_FAST["Contiguous Fast Path"]
        GPU_FAST_COPY["GPU Fast Copy"]
        TEMP_BUFFER["Temporary Buffer Copy"]
        STREAM_COPY["Stream-based Copy"]
    end
    
    MPIR_LOCALCOPY --> DO_LOCALCOPY
    MPIR_ILOCALCOPY --> DO_LOCALCOPY
    MPIR_LOCALCOPY_GPU --> DO_LOCALCOPY_GPU
    
    DO_LOCALCOPY --> COPY_KINDS
    DO_LOCALCOPY_GPU --> GPU_QUERY
    
    DO_LOCALCOPY --> TYPEREP_PACK
    DO_LOCALCOPY --> TYPEREP_UNPACK
    TYPEREP_PACK --> TYPEREP_IPACK
    
    GPU_QUERY --> POINTER_ATTR
    POINTER_ATTR --> HOST_CHECK
    POINTER_ATTR --> DEVICE_CHECK
    
    DO_LOCALCOPY --> CONTIG_FAST
    DO_LOCALCOPY_GPU --> GPU_FAST_COPY
    DO_LOCALCOPY --> TEMP_BUFFER
    DO_LOCALCOPY --> STREAM_COPY
```

### Memory Copy Optimization Strategy

The system uses a hierarchical approach to optimize memory operations:

1. **Contiguous Types**: Direct memory copy using `MPIR_Memcpy`
2. **GPU Memory**: Specialized GPU copy operations with threshold-based optimization
3. **Non-contiguous**: Pack/unpack through temporary buffers
4. **Stream Operations**: Asynchronous operations for GPU workloads

**Sources:** [src/mpi/misc/utils.c:56-223](), [src/mpi/misc/utils.c:225-378]()

## Pair Types and Reduction Support

The datatype system includes special support for pair types used in reduction operations like `MPI_MINLOC` and `MPI_MAXLOC`:

```mermaid
graph LR
    subgraph "Builtin Pair Types"
        MPI_2INT["MPI_2INT<br/>MPIR_2INT32"]
        MPI_2REAL["MPI_2REAL<br/>MPIR_2FLOAT32"]
        MPI_2DOUBLE["MPI_2DOUBLE<br/>MPIR_2FLOAT64"]
    end
    
    subgraph "Value-Index Pair Types"
        MPI_FLOAT_INT["MPI_FLOAT_INT"]
        MPI_DOUBLE_INT["MPI_DOUBLE_INT"]
        MPI_LONG_INT["MPI_LONG_INT"]
        MPI_SHORT_INT["MPI_SHORT_INT"]
    end
    
    subgraph "Pair Type Management"
        MPIR_PAIRTYPES["MPIR_pairtypes[]"]
        IS_PAIRTYPE["MPIR_Datatype_is_pairtype()"]
        GET_VALUE_TYPE["MPIR_Pairtype_get_value_type()"]
    end
    
    subgraph "Reduction Operations"
        MPI_MINLOC["MPI_MINLOC"]
        MPI_MAXLOC["MPI_MAXLOC"]
        YAKSA_REDUCE["YAKSA Reduction Support"]
    end
    
    MPI_2INT --> MPIR_PAIRTYPES
    MPI_FLOAT_INT --> MPIR_PAIRTYPES
    
    MPIR_PAIRTYPES --> IS_PAIRTYPE
    IS_PAIRTYPE --> GET_VALUE_TYPE
    
    GET_VALUE_TYPE --> MPI_MINLOC
    GET_VALUE_TYPE --> MPI_MAXLOC
    
    MPI_MINLOC --> YAKSA_REDUCE
    MPI_MAXLOC --> YAKSA_REDUCE
```

**Sources:** [src/include/mpir_datatype.h:192-217](), [src/mpi/datatype/typeutil.c:352-353]()

## GPU and Hardware Integration

The datatype system provides comprehensive GPU support through multiple mechanisms:

```mermaid
graph TB
    subgraph "GPU Memory Detection"
        PTR_ATTR["MPL_pointer_attr_t"]
        GPU_QUERY["MPIR_GPU_query_pointer_attr()"]
        ATTR_TYPES["Pointer Types:<br/>UNREGISTERED_HOST<br/>REGISTERED_HOST<br/>MANAGED<br/>DEVICE"]
    end
    
    subgraph "GPU Copy Optimizations"
        FAST_COPY["MPL_gpu_fast_memcpy()"]
        GPU_IMEMCPY["MPL_gpu_imemcpy()"]
        THRESHOLD_CHECK["Size Threshold Checks"]
        ENGINE_SELECT["Engine Type Selection"]
    end
    
    subgraph "GPU Configuration"
        GPU_FAST_MAX["MPIR_CVAR_GPU_FAST_COPY_MAX_SIZE"]
        GPU_H2D_MAX["MPIR_CVAR_GPU_FAST_COPY_MAX_SIZE_H2D"]
        GPU_D2H_MAX["MPIR_CVAR_GPU_FAST_COPY_MAX_SIZE_D2H"]
        GPU_ENABLE["MPIR_CVAR_ENABLE_GPU"]
    end
    
    subgraph "Integration Points"
        LOCALCOPY_GPU["MPIR_Localcopy_gpu()"]
        ILOCALCOPY_GPU["MPIR_Ilocalcopy_gpu()"]
        YAKSA_GPU["YAKSA GPU Support"]
        STREAM_OPS["Stream Operations"]
    end
    
    GPU_QUERY --> PTR_ATTR
    PTR_ATTR --> ATTR_TYPES
    
    THRESHOLD_CHECK --> GPU_FAST_MAX
    THRESHOLD_CHECK --> GPU_H2D_MAX
    THRESHOLD_CHECK --> GPU_D2H_MAX
    
    FAST_COPY --> THRESHOLD_CHECK
    GPU_IMEMCPY --> ENGINE_SELECT
    
    LOCALCOPY_GPU --> GPU_QUERY
    LOCALCOPY_GPU --> FAST_COPY
    ILOCALCOPY_GPU --> GPU_IMEMCPY
    
    YAKSA_GPU --> STREAM_OPS
    GPU_ENABLE --> YAKSA_GPU
```

### GPU Memory Copy Strategy

The system employs a sophisticated strategy for GPU memory operations:

1. **Small transfers**: Use `MPL_gpu_fast_memcpy()` for transfers below threshold
2. **Large transfers**: Use `MPL_gpu_imemcpy()` with device-specific engines
3. **Mixed memory types**: Allocate appropriate intermediate buffers
4. **Stream operations**: Support asynchronous GPU operations

**Sources:** [src/mpi/misc/utils.c:225-378](), [src/mpi/datatype/typerep/src/typerep_yaksa_init.c:216-227]()

---

# Page: Collective Operations

# Collective Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/include/mpir_coll.h](src/include/mpir_coll.h)
- [src/mpi/coll/helper_fns.c](src/mpi/coll/helper_fns.c)
- [src/mpi/coll/include/coll_impl.h](src/mpi/coll/include/coll_impl.h)
- [src/mpi/coll/src/coll_impl.c](src/mpi/coll/src/coll_impl.c)

</details>



The collective operations system in MPICH provides efficient implementations of MPI collective communication patterns such as broadcast, reduce, allreduce, gather, scatter, and barrier operations. This system includes algorithm selection frameworks, multiple algorithm families, transport protocols, and optimization strategies for different network topologies and data sizes.

For information about the underlying communication devices that implement collective operations, see [Communication Devices](#3). For details about request management used by non-blocking collectives, see [Request Management](#2.3).

## Architecture Overview

The collective operations system is structured in layers, from high-level algorithm selection down to transport-specific implementations:

```mermaid
graph TB
    subgraph "MPI Collective API"
        API["MPI_Bcast, MPI_Allreduce, MPI_Barrier, etc."]
        NBC["Non-blocking: MPI_Ibcast, MPI_Iallreduce, etc."]
    end
    
    subgraph "Algorithm Selection"
        CSEL["MPIR_Csel_root<br/>Collective Selection Framework"]
        FALLBACK["Fallback Algorithms<br/>MPIR_*_fallback"]
        CVAR["Configuration Variables<br/>MPIR_CVAR_*"]
    end
    
    subgraph "Algorithm Families"
        STUB["Stub Algorithms<br/>MPII_Stubalgo"]
        TREE["Tree Algorithms<br/>MPII_Treealgo"]
        RECEXCH["Recursive Exchange<br/>MPII_Recexchalgo"]
        TSP["Transport Scheduler<br/>MPIR_TSP"]
    end
    
    subgraph "Internal Communication"
        MPIC["MPIC_* Helper Functions<br/>src/mpi/coll/helper_fns.c"]
        CONTEXT["Collective Context<br/>MPIR_CONTEXT_COLL_OFFSET"]
    end
    
    subgraph "Memory Management"
        HOST_BUF["Host Buffer Management<br/>MPIR_Coll_host_buffer_*"]
        GPU_SUPPORT["GPU Memory Handling<br/>MPIR_gpu_*"]
    end
    
    subgraph "Device Layer"
        CH4["CH4 Device"]
        CH3["CH3 Device"]
    end
    
    API --> CSEL
    NBC --> CSEL
    CSEL --> FALLBACK
    CSEL --> CVAR
    
    CSEL --> STUB
    CSEL --> TREE
    CSEL --> RECEXCH
    CSEL --> TSP
    
    STUB --> MPIC
    TREE --> MPIC
    RECEXCH --> MPIC
    TSP --> MPIC
    
    MPIC --> CONTEXT
    MPIC --> HOST_BUF
    HOST_BUF --> GPU_SUPPORT
    
    MPIC --> CH4
    MPIC --> CH3
```

Sources: [src/include/mpir_coll.h:1-69](), [src/mpi/coll/include/coll_impl.h:1-110](), [src/mpi/coll/src/coll_impl.c:156-207]()

## Algorithm Selection Framework

MPICH uses a sophisticated collective selection (CSEL) framework to choose optimal algorithms based on communicator properties, message sizes, and system configuration:

```mermaid
graph TB
    subgraph "Selection Input"
        COMM["Communicator Properties<br/>size, topology, hierarchy"]
        MSG["Message Properties<br/>count, datatype, operation"]
        ENV["Environment<br/>CVARs, tuning files"]
    end
    
    subgraph "CSEL Framework"
        ROOT["MPIR_Csel_root<br/>Global Selection Tree"]
        COMM_CSEL["comm->csel_comm<br/>Pruned Tree per Communicator"]
        JSON["Tuning Configuration<br/>JSON or MPII_coll_generic_json"]
    end
    
    subgraph "Selection Logic"
        PRUNE["MPIR_Csel_prune()<br/>Filter algorithms by comm"]
        CONTAINER["MPII_Create_container<br/>Algorithm instantiation"]
        FALLBACK_CHECK["MPII_COLLECTIVE_FALLBACK_CHECK<br/>Validation and fallback"]
    end
    
    subgraph "Algorithm Output"
        SELECTED["Selected Algorithm<br/>Function pointer + parameters"]
        FALLBACK_ALGO["Fallback Algorithm<br/>MPIR_*_fallback"]
    end
    
    COMM --> ROOT
    MSG --> ROOT
    ENV --> JSON
    JSON --> ROOT
    
    ROOT --> PRUNE
    PRUNE --> COMM_CSEL
    COMM_CSEL --> CONTAINER
    CONTAINER --> FALLBACK_CHECK
    
    FALLBACK_CHECK --> SELECTED
    FALLBACK_CHECK --> FALLBACK_ALGO
```

The selection framework supports multiple fallback behaviors controlled by `MPIR_CVAR_COLLECTIVE_FALLBACK`: error, print, or silent fallback when user-specified algorithms are not suitable.

Sources: [src/mpi/coll/src/coll_impl.c:192-201](), [src/mpi/coll/src/coll_impl.c:256-257](), [src/mpi/coll/include/coll_impl.h:19-35]()

## Algorithm Families

MPICH implements multiple algorithm families, each optimized for different scenarios:

| Algorithm Family | Purpose | Key Features |
|------------------|---------|--------------|
| **Stub Algorithms** (`MPII_Stubalgo`) | Simple, reliable implementations | Minimal dependencies, used during initialization |
| **Tree Algorithms** (`MPII_Treealgo`) | Hierarchical communication patterns | K-ary, knomial, topology-aware trees |
| **Recursive Exchange** (`MPII_Recexchalgo`) | Efficient for power-of-2 sizes | Butterfly and recursive doubling patterns |
| **TSP Algorithms** (`MPIR_TSP`) | Advanced scheduling and pipelining | Non-blocking, dependency-aware scheduling |

### Tree Algorithm Configuration

Tree algorithms support multiple tree types configured via CVARs:

```mermaid
graph LR
    subgraph "Tree Types"
        KARY["MPIR_TREE_TYPE_KARY<br/>K-ary tree"]
        KNOMIAL1["MPIR_TREE_TYPE_KNOMIAL_1<br/>Knomial tree variant 1"]
        KNOMIAL2["MPIR_TREE_TYPE_KNOMIAL_2<br/>Knomial tree variant 2"]
        TOPO["MPIR_TREE_TYPE_TOPOLOGY_AWARE<br/>Hardware topology aware"]
        TOPO_K["MPIR_TREE_TYPE_TOPOLOGY_AWARE_K<br/>Topology aware K-ary"]
        WAVE["MPIR_TREE_TYPE_TOPOLOGY_WAVE<br/>Wave-based topology"]
    end
    
    subgraph "Global Tree Configuration"
        ALLREDUCE_TREE["MPIR_Allreduce_tree_type"]
        BCAST_TREE["MPIR_Bcast_tree_type"]
        REDUCE_TREE["MPIR_Ireduce_tree_type"]
        IALLREDUCE_TREE["MPIR_Iallreduce_tree_type"]
        IBCAST_TREE["MPIR_Ibcast_tree_type"]
    end
    
    KARY --> ALLREDUCE_TREE
    KNOMIAL1 --> BCAST_TREE
    TOPO --> REDUCE_TREE
    KARY --> IALLREDUCE_TREE
    KARY --> IBCAST_TREE
```

Sources: [src/mpi/coll/src/coll_impl.c:104-108](), [src/mpi/coll/src/coll_impl.c:112-144](), [src/mpi/coll/src/coll_impl.c:160-173]()

## Transport Layer and Scheduling

The Transport Scheduler Protocol (TSP) provides advanced scheduling capabilities for non-blocking collectives:

```mermaid
graph TB
    subgraph "TSP Core"
        TSP_SCHED["MPIR_TSP_sched_t<br/>Schedule object"]
        TSP_INIT["MPII_TSP_init()<br/>Transport initialization"]
        TSP_PROGRESS["MPII_TSP_scheds_are_pending()<br/>Progress tracking"]
    end
    
    subgraph "Schedule Creation"
        GENTRAN_CREATE["MPII_GENTRAN_CREATE_SCHED_P()<br/>Create GENTRAN schedule"]
        SCHED_CREATE["MPII_SCHED_CREATE_SCHED_P()<br/>Create regular schedule"]
        TSP_START["MPIR_TSP_sched_start()<br/>Start execution"]
    end
    
    subgraph "Algorithm Integration"
        AUTO_ALLREDUCE["MPIR_TSP_Iallreduce_sched_intra_tsp_auto"]
        AUTO_BCAST["MPIR_TSP_Ibcast_sched_intra_tsp_auto"]
        AUTO_BARRIER["MPIR_TSP_Ibarrier_sched_intra_tsp_auto"]
        AUTO_REDUCE["MPIR_TSP_Ireduce_sched_intra_tsp_auto"]
    end
    
    subgraph "Progress Engine"
        HOOK["MPIR_Nbc_progress_hook_id<br/>Progress hook registration"]
        SCHED_PROGRESS["MPIDU_Sched_progress<br/>Schedule advancement"]
        SAFE_BLOCK["MPIR_Coll_safe_to_block()<br/>Blocking safety check"]
    end
    
    TSP_INIT --> TSP_SCHED
    TSP_SCHED --> GENTRAN_CREATE
    TSP_SCHED --> SCHED_CREATE
    GENTRAN_CREATE --> TSP_START
    
    TSP_START --> AUTO_ALLREDUCE
    TSP_START --> AUTO_BCAST
    TSP_START --> AUTO_BARRIER
    TSP_START --> AUTO_REDUCE
    
    TSP_PROGRESS --> HOOK
    HOOK --> SCHED_PROGRESS
    SCHED_PROGRESS --> SAFE_BLOCK
```

Sources: [src/mpi/coll/src/coll_impl.c:176-181](), [src/mpi/coll/src/coll_impl.c:230-233](), [src/include/mpir_coll.h:59-68](), [src/mpi/coll/include/coll_impl.h:64-98]()

## Internal Communication Helpers

Collective operations use specialized internal communication functions that set appropriate context offsets and handle collective-specific attributes:

```mermaid
graph LR
    subgraph "MPIC Helper Functions"
        MPIC_SEND["MPIC_Send<br/>Blocking send"]
        MPIC_RECV["MPIC_Recv<br/>Blocking receive"]
        MPIC_ISEND["MPIC_Isend<br/>Non-blocking send"]
        MPIC_IRECV["MPIC_Irecv<br/>Non-blocking receive"]
        MPIC_SENDRECV["MPIC_Sendrecv<br/>Combined send/receive"]
        MPIC_WAIT["MPIC_Wait<br/>Wait for completion"]
        MPIC_WAITALL["MPIC_Waitall<br/>Wait for multiple"]
    end
    
    subgraph "Attribute Handling"
        SET_ATTR["SET_ATTR macro<br/>Context + error flags"]
        CONTEXT_OFFSET["MPIR_CONTEXT_COLL_OFFSET<br/>Collective context"]
        COLL_ATTR["coll_attr parameter<br/>Sync and error flags"]
    end
    
    subgraph "Device Integration"
        MPID_ISEND["MPID_Isend<br/>Device send"]
        MPID_IRECV["MPID_Irecv<br/>Device receive"]
        THREADCOMM["MPIR_Threadcomm_*<br/>Thread communicator support"]
    end
    
    MPIC_SEND --> SET_ATTR
    MPIC_RECV --> SET_ATTR
    MPIC_ISEND --> SET_ATTR
    MPIC_IRECV --> SET_ATTR
    
    SET_ATTR --> CONTEXT_OFFSET
    SET_ATTR --> COLL_ATTR
    
    MPIC_ISEND --> MPID_ISEND
    MPIC_IRECV --> MPID_IRECV
    MPID_ISEND --> THREADCOMM
    MPID_IRECV --> THREADCOMM
```

The `SET_ATTR` macro [src/mpi/coll/helper_fns.c:17-24]() configures point-to-point attributes with collective context offset and error handling flags. This ensures collective communications are properly isolated from regular point-to-point operations.

Sources: [src/mpi/coll/helper_fns.c:1-516](), [src/include/mpir_coll.h:24-48]()

## GPU and Memory Management

MPICH provides specialized memory management for collective operations involving GPU buffers:

```mermaid
graph TB
    subgraph "Buffer Management API"
        ALLOC["MPIR_Coll_host_buffer_alloc<br/>Allocate host buffers"]
        FREE["MPIR_Coll_host_buffer_free<br/>Free host buffers"]
        SWAP_BACK["MPIR_Coll_host_buffer_swap_back<br/>Copy back to device"]
        PERSIST_SET["MPIR_Coll_host_buffer_persist_set<br/>Set persistent request buffers"]
    end
    
    subgraph "GPU Memory Functions"
        GPU_SWAP["MPIR_gpu_host_swap<br/>Swap device->host"]
        GPU_ALLOC["MPIR_gpu_host_alloc<br/>Allocate host copy"]
        GPU_FREE["MPIR_gpu_host_free<br/>Free host buffer"]
        GPU_SWAP_BACK["MPIR_gpu_swap_back<br/>Copy host->device"]
    end
    
    subgraph "Request Integration"
        NBC_COLL["request->u.nbc.coll<br/>Non-blocking collective data"]
        PERSIST_COLL["request->u.persist_coll.coll<br/>Persistent collective data"]
        DATATYPE_REF["MPIR_Datatype_add_ref_if_not_builtin<br/>Reference counting"]
    end
    
    ALLOC --> GPU_SWAP
    ALLOC --> GPU_ALLOC
    FREE --> GPU_FREE
    SWAP_BACK --> GPU_SWAP_BACK
    
    SWAP_BACK --> NBC_COLL
    PERSIST_SET --> PERSIST_COLL
    NBC_COLL --> DATATYPE_REF
    PERSIST_COLL --> DATATYPE_REF
```

The buffer management system handles three scenarios: `MPI_IN_PLACE` operations, device-to-host swapping, and host buffer allocation for reduction operations. Buffers are automatically managed during request completion.

Sources: [src/mpi/coll/src/coll_impl.c:294-372](), [src/mpi/coll/include/coll_impl.h:100-108]()

## Configuration and Tuning

Collective operations support extensive configuration through CVARs and tuning files:

| Configuration Variable | Purpose | Values |
|------------------------|---------|---------|
| `MPIR_CVAR_DEVICE_COLLECTIVES` | Device algorithm preference | `all`, `none`, `percoll` |
| `MPIR_CVAR_COLLECTIVE_FALLBACK` | Fallback behavior | `error`, `print`, `silent` |
| `MPIR_CVAR_COLL_SELECTION_TUNING_JSON_FILE` | External tuning file path | File path or empty |
| `MPIR_CVAR_*_TREE_TYPE` | Tree algorithm type | `kary`, `knomial_1`, `topology_aware`, etc. |
| `MPIR_CVAR_HIERARCHY_DUMP` | Debug hierarchy output | `true`/`false` |

### Initialization and Cleanup

The collective system follows a structured initialization and cleanup sequence:

```mermaid
graph LR
    subgraph "Initialization"
        COLL_INIT["MPII_Coll_init<br/>Global collective init"]
        COMM_INIT["MPIR_Coll_comm_init<br/>Per-communicator init"]
        ALGO_INIT["Algorithm initialization<br/>Stub, Tree, RecExch, TSP"]
    end
    
    subgraph "Cleanup"
        COMM_CLEANUP["MPII_Coll_comm_cleanup<br/>Per-communicator cleanup"]
        COLL_FINALIZE["MPII_Coll_finalize<br/>Global collective cleanup"]
        HOOK_DEREG["Progress hook deregistration"]
    end
    
    COLL_INIT --> COMM_INIT
    COMM_INIT --> ALGO_INIT
    
    ALGO_INIT --> COMM_CLEANUP
    COMM_CLEANUP --> COLL_FINALIZE
    COLL_FINALIZE --> HOOK_DEREG
```

The initialization process sets up algorithm families, registers progress hooks for non-blocking operations, and creates the collective selection framework. Each communicator gets a pruned selection tree based on its properties.

Sources: [src/mpi/coll/src/coll_impl.c:156-226](), [src/mpi/coll/src/coll_impl.c:236-292](), [src/mpi/coll/include/coll_impl.h:51-62]()

---

# Page: Communication Devices

# Communication Devices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mpid/ch4/include/mpidpost.h](src/mpid/ch4/include/mpidpost.h)
- [src/mpid/ch4/include/mpidpre.h](src/mpid/ch4/include/mpidpre.h)
- [src/mpid/ch4/netmod/ofi/init_addrxchg.c](src/mpid/ch4/netmod/ofi/init_addrxchg.c)
- [src/mpid/ch4/netmod/ofi/ofi_am_events.c](src/mpid/ch4/netmod/ofi/ofi_am_events.c)
- [src/mpid/ch4/netmod/ofi/ofi_am_events.h](src/mpid/ch4/netmod/ofi/ofi_am_events.h)
- [src/mpid/ch4/netmod/ofi/ofi_am_impl.h](src/mpid/ch4/netmod/ofi/ofi_am_impl.h)
- [src/mpid/ch4/netmod/ofi/ofi_events.c](src/mpid/ch4/netmod/ofi/ofi_events.c)
- [src/mpid/ch4/netmod/ofi/ofi_events.h](src/mpid/ch4/netmod/ofi/ofi_events.h)
- [src/mpid/ch4/netmod/ofi/ofi_impl.h](src/mpid/ch4/netmod/ofi/ofi_impl.h)
- [src/mpid/ch4/netmod/ofi/ofi_init.c](src/mpid/ch4/netmod/ofi/ofi_init.c)
- [src/mpid/ch4/netmod/ofi/ofi_pre.h](src/mpid/ch4/netmod/ofi/ofi_pre.h)
- [src/mpid/ch4/netmod/ofi/ofi_probe.h](src/mpid/ch4/netmod/ofi/ofi_probe.h)
- [src/mpid/ch4/netmod/ofi/ofi_progress.h](src/mpid/ch4/netmod/ofi/ofi_progress.h)
- [src/mpid/ch4/netmod/ofi/ofi_recv.h](src/mpid/ch4/netmod/ofi/ofi_recv.h)
- [src/mpid/ch4/netmod/ofi/ofi_rma.c](src/mpid/ch4/netmod/ofi/ofi_rma.c)
- [src/mpid/ch4/netmod/ofi/ofi_rma.h](src/mpid/ch4/netmod/ofi/ofi_rma.h)
- [src/mpid/ch4/netmod/ofi/ofi_send.h](src/mpid/ch4/netmod/ofi/ofi_send.h)
- [src/mpid/ch4/netmod/ofi/ofi_spawn.c](src/mpid/ch4/netmod/ofi/ofi_spawn.c)
- [src/mpid/ch4/netmod/ofi/ofi_types.h](src/mpid/ch4/netmod/ofi/ofi_types.h)
- [src/mpid/ch4/netmod/ofi/ofi_win.h](src/mpid/ch4/netmod/ofi/ofi_win.h)
- [src/mpid/ch4/netmod/ofi/util.c](src/mpid/ch4/netmod/ofi/util.c)
- [src/mpid/ch4/src/ch4_globals.c](src/mpid/ch4/src/ch4_globals.c)
- [src/mpid/ch4/src/ch4_impl.h](src/mpid/ch4/src/ch4_impl.h)
- [src/mpid/ch4/src/ch4_init.c](src/mpid/ch4/src/ch4_init.c)
- [src/mpid/ch4/src/ch4_progress.h](src/mpid/ch4/src/ch4_progress.h)
- [src/mpid/ch4/src/ch4_request.h](src/mpid/ch4/src/ch4_request.h)
- [src/mpid/ch4/src/ch4_types.h](src/mpid/ch4/src/ch4_types.h)
- [src/mpid/ch4/src/ch4_wait.h](src/mpid/ch4/src/ch4_wait.h)
- [src/mpid/ch4/src/mpidig_init.c](src/mpid/ch4/src/mpidig_init.c)
- [src/mpid/ch4/src/mpidig_request.h](src/mpid/ch4/src/mpidig_request.h)

</details>



This page covers MPICH's communication device abstraction layer, which provides different backend implementations for network communication. The communication devices sit between the high-level MPI API and the underlying network hardware, enabling MPICH to run efficiently on various network fabrics and interconnects.

For information about the overall CH4 architecture, see [Core MPI Implementation](#2). For details about process management and initialization, see [Process Management](#5).

## Device Architecture Overview

MPICH's CH4 device layer provides a pluggable architecture for different communication backends. The primary modern device is the OFI (OpenFabrics Interfaces) netmod, with legacy CH3 device support for older systems.

```mermaid
graph TB
    subgraph "MPI Application Layer"
        MPI_API["MPI API Functions"]
    end
    
    subgraph "CH4 Device Layer"
        CH4_CORE["CH4 Core"]
        DEVICE_SELECT["Device Selection"]
        VCI_MGR["VCI Management"]
    end
    
    subgraph "Network Modules"
        OFI_NETMOD["OFI Netmod"]
        CH3_DEVICE["CH3 Device (Legacy)"]
    end
    
    subgraph "OFI Implementation"
        OFI_INIT["MPIDI_OFI_init_local()"]
        OFI_GLOBAL["MPIDI_OFI_global"]
        OFI_CONTEXTS["MPIDI_OFI_context_t[]"]
        OFI_CAPS["MPIDI_OFI_capabilities_t"]
    end
    
    subgraph "Hardware Layer"
        LIBFABRIC["libfabric Providers"]
        NETWORK_HW["Network Hardware"]
    end
    
    MPI_API --> CH4_CORE
    CH4_CORE --> DEVICE_SELECT
    DEVICE_SELECT --> OFI_NETMOD
    DEVICE_SELECT --> CH3_DEVICE
    OFI_NETMOD --> OFI_INIT
    OFI_NETMOD --> OFI_GLOBAL
    OFI_GLOBAL --> OFI_CONTEXTS
    OFI_GLOBAL --> OFI_CAPS
    OFI_INIT --> LIBFABRIC
    LIBFABRIC --> NETWORK_HW
```

Sources: [src/mpid/ch4/src/ch4_init.c:276-307](), [src/mpid/ch4/netmod/ofi/ofi_init.c:643-806](), [src/mpid/ch4/netmod/ofi/ofi_types.h:456-531]()

## Device Selection and Configuration

The device selection process determines which communication backend to use based on configuration variables and system capabilities. The selection is performed during MPI initialization.

```mermaid
graph LR
    subgraph "Configuration"
        CVAR_NETMOD["MPIR_CVAR_CH4_NETMOD"]
        CVAR_DEVICE["--with-device"]
        BUILD_CONFIG["Build Configuration"]
    end
    
    subgraph "Selection Logic"
        CHOOSE_NETMOD["choose_netmod()"]
        NETMOD_FUNCS["MPIDI_NM_funcs[]"]
        NETMOD_STRINGS["MPIDI_NM_strings[]"]
    end
    
    subgraph "Available Devices"
        OFI_SELECTED["OFI Selected"]
        CH3_SELECTED["CH3 Selected"]
        DEFAULT_DEVICE["Default: OFI"]
    end
    
    CVAR_NETMOD --> CHOOSE_NETMOD
    BUILD_CONFIG --> CHOOSE_NETMOD
    CHOOSE_NETMOD --> NETMOD_FUNCS
    CHOOSE_NETMOD --> NETMOD_STRINGS
    NETMOD_FUNCS --> OFI_SELECTED
    NETMOD_FUNCS --> CH3_SELECTED
    NETMOD_FUNCS --> DEFAULT_DEVICE
```

Sources: [src/mpid/ch4/src/ch4_init.c:276-307](), [src/mpid/ch4/include/mpidpre.h:24-46]()

## OFI Network Module

The OFI (OpenFabrics Interfaces) netmod is the primary modern communication device in MPICH. It provides high-performance communication through the libfabric library and supports various network providers.

### OFI Global State and Initialization

The OFI netmod maintains global state through the `MPIDI_OFI_global` structure and initializes communication contexts during startup.

```mermaid
graph TB
    subgraph "OFI Initialization Flow"
        INIT_LOCAL["MPIDI_OFI_init_local()"]
        FIND_PROVIDER["MPIDI_OFI_find_provider()"]
        INIT_MULTI_NIC["MPIDI_OFI_init_multi_nic()"]
        CREATE_CONTEXTS["MPIDI_OFI_create_vci_context()"]
    end
    
    subgraph "OFI Global State"
        OFI_GLOBAL_STRUCT["MPIDI_OFI_global_t"]
        PROV_USE["prov_use[MPIDI_OFI_MAX_NICS]"]
        CTX_ARRAY["ctx[MPIDI_CH4_MAX_VCIS * MPIDI_OFI_MAX_NICS]"]
        PER_VCI["per_vci[MPIDI_CH4_MAX_VCIS]"]
        CAPABILITIES["settings: MPIDI_OFI_capabilities_t"]
    end
    
    subgraph "OFI Contexts"
        DOMAIN["fid_domain"]
        ENDPOINT["fid_ep"]
        CQ["fid_cq"]
        AV["fid_av"]
        COUNTERS["fid_cntr"]
    end
    
    INIT_LOCAL --> FIND_PROVIDER
    FIND_PROVIDER --> INIT_MULTI_NIC
    INIT_MULTI_NIC --> CREATE_CONTEXTS
    CREATE_CONTEXTS --> OFI_GLOBAL_STRUCT
    OFI_GLOBAL_STRUCT --> PROV_USE
    OFI_GLOBAL_STRUCT --> CTX_ARRAY
    OFI_GLOBAL_STRUCT --> PER_VCI
    OFI_GLOBAL_STRUCT --> CAPABILITIES
    CTX_ARRAY --> DOMAIN
    CTX_ARRAY --> ENDPOINT
    CTX_ARRAY --> CQ
    CTX_ARRAY --> AV
    CTX_ARRAY --> COUNTERS
```

Sources: [src/mpid/ch4/netmod/ofi/ofi_init.c:643-806](), [src/mpid/ch4/netmod/ofi/ofi_types.h:456-531](), [src/mpid/ch4/netmod/ofi/ofi_types.h:336-356]()

### OFI Communication Operations

The OFI netmod implements various communication operations through libfabric APIs, with support for different message sizes and protocols.

| Operation Type | Implementation | Key Functions |
|---------------|----------------|---------------|
| Point-to-Point Send | [ofi_send.h]() | `MPIDI_OFI_send_lightweight()`, `MPIDI_OFI_send_normal()`, `MPIDI_OFI_send_huge()` |
| Point-to-Point Recv | [ofi_recv.h]() | `MPIDI_OFI_do_irecv()`, `MPIDI_OFI_recv_iov()` |
| RMA Operations | [ofi_rma.h]() | `MPIDI_OFI_do_put()`, `MPIDI_OFI_do_get()`, `MPIDI_OFI_do_accumulate()` |
| Active Messages | [ofi_am_impl.h]() | `MPIDI_OFI_am_isend()`, `MPIDI_OFI_am_recv_event()` |

Sources: [src/mpid/ch4/netmod/ofi/ofi_send.h:122-561](), [src/mpid/ch4/netmod/ofi/ofi_recv.h:100-290](), [src/mpid/ch4/netmod/ofi/ofi_rma.h:176-264]()

## Virtual Communication Interfaces (VCI)

MPICH uses Virtual Communication Interfaces (VCI) to support multiple communication contexts and improved threading performance. Each VCI can have dedicated communication resources.

```mermaid
graph TB
    subgraph "VCI Architecture"
        VCI_0["VCI 0 (Default)"]
        VCI_1["VCI 1"]
        VCI_N["VCI N"]
    end
    
    subgraph "Per-VCI Resources"
        PER_VCI_STRUCT["MPIDI_OFI_per_vci_t"]
        AM_BUFS["am_bufs[]"]
        AM_REQS["am_reqs[]"]
        CQ_BUFFERED["cq_buffered_*"]
        SEQ_TRACKER["am_send/recv_seq_tracker"]
    end
    
    subgraph "OFI Contexts per VCI"
        CTX_CALC["ctx_idx = nic * MPIDI_CH4_MAX_VCIS + vci"]
        OFI_CONTEXT["MPIDI_OFI_context_t"]
        TX_CTX["fid_ep tx"]
        RX_CTX["fid_ep rx"]
        COMPLETION_Q["fid_cq cq"]
    end
    
    VCI_0 --> PER_VCI_STRUCT
    VCI_1 --> PER_VCI_STRUCT
    VCI_N --> PER_VCI_STRUCT
    PER_VCI_STRUCT --> AM_BUFS
    PER_VCI_STRUCT --> AM_REQS
    PER_VCI_STRUCT --> CQ_BUFFERED
    PER_VCI_STRUCT --> SEQ_TRACKER
    VCI_0 --> CTX_CALC
    CTX_CALC --> OFI_CONTEXT
    OFI_CONTEXT --> TX_CTX
    OFI_CONTEXT --> RX_CTX
    OFI_CONTEXT --> COMPLETION_Q
```

Sources: [src/mpid/ch4/netmod/ofi/ofi_types.h:296-335](), [src/mpid/ch4/netmod/ofi/ofi_impl.h:244-247](), [src/mpid/ch4/netmod/ofi/ofi_types.h:336-356]()

## Multi-NIC Support

The OFI netmod supports multiple Network Interface Cards (NICs) for improved bandwidth and load distribution across available network resources.

```mermaid
graph LR
    subgraph "Multi-NIC Configuration"
        MAX_NICS["MPIDI_OFI_MAX_NICS"]
        NUM_NICS["MPIDI_OFI_global.num_nics"]
        NIC_INFO["nic_info[MPIDI_OFI_MAX_NICS]"]
    end
    
    subgraph "NIC Selection Strategies"
        PREF_NIC["Preferred NIC Assignment"]
        HASHING["Multi-NIC Hashing"]
        STRIPING["Message Striping"]
    end
    
    subgraph "NIC Selection Functions"
        SENDER_NIC["MPIDI_OFI_multx_sender_nic_index()"]
        RECEIVER_NIC["MPIDI_OFI_multx_receiver_nic_index()"]
        GET_PREF_NIC["MPIDI_OFI_get_pref_nic()"]
    end
    
    subgraph "Communication Context Mapping"
        CTX_INDEX["ctx_idx = nic * MPIDI_CH4_MAX_VCIS + vci"]
        PHYSICAL_ADDR["MPIDI_OFI_av_to_phys()"]
    end
    
    MAX_NICS --> NIC_INFO
    NUM_NICS --> PREF_NIC
    PREF_NIC --> SENDER_NIC
    HASHING --> SENDER_NIC
    STRIPING --> RECEIVER_NIC
    SENDER_NIC --> CTX_INDEX
    RECEIVER_NIC --> CTX_INDEX
    GET_PREF_NIC --> PHYSICAL_ADDR
```

Sources: [src/mpid/ch4/netmod/ofi/ofi_impl.h:577-622](), [src/mpid/ch4/netmod/ofi/ofi_types.h:438-447](), [src/mpid/ch4/netmod/ofi/ofi_impl.h:444-476]()

## Progress and Event Handling

The OFI netmod implements a sophisticated progress engine to handle completion events and maintain communication progress.

```mermaid
graph TB
    subgraph "Progress Engine"
        PROGRESS_ENTRY["MPIDI_NM_progress()"]
        PROGRESS_UNINLINED["MPIDI_OFI_progress_uninlined()"]
        DISPATCH["MPIDI_OFI_dispatch_function()"]
    end
    
    subgraph "Event Processing"
        CQ_READ["fi_cq_read()"]
        CQ_BUFFERED["CQ Buffering System"]
        EVENT_DISPATCH["Event Handler Dispatch"]
    end
    
    subgraph "Event Types"
        SEND_EVENT["MPIDI_OFI_EVENT_SEND"]
        RECV_EVENT["MPIDI_OFI_EVENT_RECV"]
        RMA_EVENT["MPIDI_OFI_EVENT_CHUNK_DONE"]
        AM_EVENT["MPIDI_OFI_EVENT_AM_RECV"]
        HUGE_EVENT["MPIDI_OFI_EVENT_RECV_HUGE"]
    end
    
    subgraph "Progress Macros"
        OFI_PROGRESS["MPIDI_OFI_PROGRESS(vci)"]
        OFI_PROGRESS_WHILE["MPIDI_OFI_PROGRESS_WHILE(cond, vci)"]
        VCI_PROGRESS["MPIDI_OFI_VCI_PROGRESS(vci)"]
    end
    
    PROGRESS_ENTRY --> PROGRESS_UNINLINED
    PROGRESS_UNINLINED --> CQ_READ
    CQ_READ --> CQ_BUFFERED
    CQ_BUFFERED --> EVENT_DISPATCH
    EVENT_DISPATCH --> DISPATCH
    DISPATCH --> SEND_EVENT
    DISPATCH --> RECV_EVENT
    DISPATCH --> RMA_EVENT
    DISPATCH --> AM_EVENT
    DISPATCH --> HUGE_EVENT
    OFI_PROGRESS --> PROGRESS_ENTRY
    OFI_PROGRESS_WHILE --> PROGRESS_ENTRY
    VCI_PROGRESS --> PROGRESS_ENTRY
```

Sources: [src/mpid/ch4/netmod/ofi/ofi_impl.h:66-177](), [src/mpid/ch4/netmod/ofi/ofi_events.c:1-50](), [src/mpid/ch4/netmod/ofi/ofi_impl.h:631-708]()

---

# Page: CH4 Device (Modern)

# CH4 Device (Modern)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mpid/ch4/include/mpidpost.h](src/mpid/ch4/include/mpidpost.h)
- [src/mpid/ch4/include/mpidpre.h](src/mpid/ch4/include/mpidpre.h)
- [src/mpid/ch4/netmod/ofi/init_addrxchg.c](src/mpid/ch4/netmod/ofi/init_addrxchg.c)
- [src/mpid/ch4/netmod/ofi/ofi_am_events.c](src/mpid/ch4/netmod/ofi/ofi_am_events.c)
- [src/mpid/ch4/netmod/ofi/ofi_am_events.h](src/mpid/ch4/netmod/ofi/ofi_am_events.h)
- [src/mpid/ch4/netmod/ofi/ofi_am_impl.h](src/mpid/ch4/netmod/ofi/ofi_am_impl.h)
- [src/mpid/ch4/netmod/ofi/ofi_events.c](src/mpid/ch4/netmod/ofi/ofi_events.c)
- [src/mpid/ch4/netmod/ofi/ofi_events.h](src/mpid/ch4/netmod/ofi/ofi_events.h)
- [src/mpid/ch4/netmod/ofi/ofi_impl.h](src/mpid/ch4/netmod/ofi/ofi_impl.h)
- [src/mpid/ch4/netmod/ofi/ofi_init.c](src/mpid/ch4/netmod/ofi/ofi_init.c)
- [src/mpid/ch4/netmod/ofi/ofi_pre.h](src/mpid/ch4/netmod/ofi/ofi_pre.h)
- [src/mpid/ch4/netmod/ofi/ofi_probe.h](src/mpid/ch4/netmod/ofi/ofi_probe.h)
- [src/mpid/ch4/netmod/ofi/ofi_progress.h](src/mpid/ch4/netmod/ofi/ofi_progress.h)
- [src/mpid/ch4/netmod/ofi/ofi_recv.h](src/mpid/ch4/netmod/ofi/ofi_recv.h)
- [src/mpid/ch4/netmod/ofi/ofi_rma.c](src/mpid/ch4/netmod/ofi/ofi_rma.c)
- [src/mpid/ch4/netmod/ofi/ofi_rma.h](src/mpid/ch4/netmod/ofi/ofi_rma.h)
- [src/mpid/ch4/netmod/ofi/ofi_send.h](src/mpid/ch4/netmod/ofi/ofi_send.h)
- [src/mpid/ch4/netmod/ofi/ofi_spawn.c](src/mpid/ch4/netmod/ofi/ofi_spawn.c)
- [src/mpid/ch4/netmod/ofi/ofi_types.h](src/mpid/ch4/netmod/ofi/ofi_types.h)
- [src/mpid/ch4/netmod/ofi/ofi_win.h](src/mpid/ch4/netmod/ofi/ofi_win.h)
- [src/mpid/ch4/netmod/ofi/util.c](src/mpid/ch4/netmod/ofi/util.c)
- [src/mpid/ch4/src/ch4_globals.c](src/mpid/ch4/src/ch4_globals.c)
- [src/mpid/ch4/src/ch4_impl.h](src/mpid/ch4/src/ch4_impl.h)
- [src/mpid/ch4/src/ch4_init.c](src/mpid/ch4/src/ch4_init.c)
- [src/mpid/ch4/src/ch4_progress.h](src/mpid/ch4/src/ch4_progress.h)
- [src/mpid/ch4/src/ch4_request.h](src/mpid/ch4/src/ch4_request.h)
- [src/mpid/ch4/src/ch4_types.h](src/mpid/ch4/src/ch4_types.h)
- [src/mpid/ch4/src/ch4_wait.h](src/mpid/ch4/src/ch4_wait.h)
- [src/mpid/ch4/src/mpidig_init.c](src/mpid/ch4/src/mpidig_init.c)
- [src/mpid/ch4/src/mpidig_request.h](src/mpid/ch4/src/mpidig_request.h)

</details>



## Purpose and Scope

The CH4 Device is MPICH's modern device layer that implements the Abstract Device Interface (ADI) with support for high-performance networking fabrics. CH4 provides a modular architecture with pluggable network modules (netmod) and shared memory modules (shmmod), supporting advanced features like Virtual Communication Interfaces (VCIs), GPU-aware communication, multi-NIC configurations, and multiple threading models.

The modern CH4 device is designed around the OFI (OpenFabrics Interfaces) netmod as the primary high-performance networking layer, though it also supports UCX and other network modules. This page focuses on the modern CH4 architecture and its key components.

## CH4 Device Architecture

The modern CH4 device uses a layered architecture with advanced features for high-performance computing environments.

### Overall CH4 Architecture
```mermaid
flowchart TD
    subgraph "MPI Layer"
        MPI_API["MPI API Layer"]
        LANG_BIND["Language Bindings"]
    end
    
    subgraph "CH4 Device Layer"
        ADI["Abstract Device Interface"]
        MPIDIG["MPIDIG Active Message Layer"]
        
        subgraph "Communication Infrastructure"
            VCI_MGR["VCI Manager"]
            PROGRESS["Progress Engine"]
            REQ_MGR["Request Manager"]
        end
        
        subgraph "Network Path"
            NETMOD["Network Module Interface"]
            OFI_NM["OFI Netmod"]
            UCX_NM["UCX Netmod"]
        end
        
        subgraph "Shared Memory Path"
            SHMMOD["Shared Memory Interface"] 
            POSIX_SHM["POSIX SHM"]
            GPU_IPC["GPU IPC"]
        end
    end
    
    subgraph "Hardware Layer"
        LIBFABRIC["libfabric"]
        UCX_LIB["UCX Library"]
        GPU_RUNTIME["GPU Runtime"]
        HWLOC["Hardware Topology"]
    end
    
    MPI_API --> ADI
    LANG_BIND --> ADI
    ADI --> MPIDIG
    MPIDIG --> VCI_MGR
    MPIDIG --> PROGRESS
    MPIDIG --> REQ_MGR
    
    VCI_MGR --> NETMOD
    VCI_MGR --> SHMMOD
    NETMOD --> OFI_NM
    NETMOD --> UCX_NM
    SHMMOD --> POSIX_SHM
    SHMMOD --> GPU_IPC
    
    OFI_NM --> LIBFABRIC
    UCX_NM --> UCX_LIB
    GPU_IPC --> GPU_RUNTIME
    LIBFABRIC --> HWLOC
```

The modern CH4 architecture provides:

1. **Modular Network Support**: Primary support for OFI (libfabric) with fallback to UCX
2. **VCI-based Parallelism**: Multiple Virtual Communication Interfaces for improved threading
3. **Hybrid Communication**: Automatic selection between network and shared memory paths
4. **GPU-aware Operations**: Direct GPU memory support with pipeline optimizations
5. **Multi-NIC Support**: Load balancing across multiple network interfaces

Configuration options include `MPIDI_CH4_DIRECT_NETMOD` for network-only builds and runtime selection via `MPIR_CVAR_CH4_NETMOD`.

Sources: [src/mpid/ch4/src/ch4_init.c:274-307](), [src/mpid/ch4/include/mpidpre.h:30-45](), [src/mpid/ch4/netmod/ofi/ofi_types.h:456-531]().

## Global State Management

The modern CH4 device maintains state through multiple global structures that coordinate between the device layer and network modules.

### CH4 Global State Structure
```mermaid
classDiagram
    class MPIDI_CH4_Global_t {
        +int n_vcis
        +int n_reserved_vcis  
        +int n_total_vcis
        +bool share_reserved_vcis
        +MPIDIU_avt_manager avt_mgr
        +MPIDIU_map_t* win_map
        +MPIDI_per_vci_t per_vci[]
        +MPIDI_CH4_configurations_t settings
        +void* csel_root
        +MPIDU_genq_private_pool_t pack_buf_pool
        +MPIDU_genq_private_pool_t gpu_coll_pool
    }
    
    class MPIDI_OFI_global_t {
        +int avtid
        +int num_nics_available
        +struct fi_info* prov_use[]
        +MPIDI_OFI_nic_info_t nic_info[]
        +struct fid_fabric* fabric
        +MPIDI_OFI_context_t ctx[]
        +MPIDI_OFI_per_vci_t per_vci[]
        +int num_vcis
        +int num_nics
        +MPIDU_genq_private_pool_t gpu_pipeline_send_pool
        +MPIDU_genq_private_pool_t gpu_pipeline_recv_pool
    }
    
    class MPIDI_OFI_context_t {
        +struct fid_domain* domain
        +struct fid_av* av
        +struct fid_ep* ep
        +struct fid_cntr* rma_cmpl_cntr
        +uint64_t rma_issued_cntr
        +struct fid_ep* tx
        +struct fid_ep* rx  
        +struct fid_cq* cq
    }
    
    MPIDI_CH4_Global_t --> MPIDI_OFI_global_t : netmod
    MPIDI_OFI_global_t --> MPIDI_OFI_context_t : contains
```

### Key Global State Components

**CH4 Device State (`MPIDI_global`)**:
- VCI management and allocation tracking
- Address vector table (AVT) management for process addressing
- Pack buffer pools for non-contiguous data
- Collective algorithm selection tuning data

**OFI Network Module State (`MPIDI_OFI_global`)**:
- Multi-NIC configuration with `num_nics` and `nic_info[]`
- libfabric provider information in `prov_use[]`
- Per-VCI and per-NIC communication contexts
- GPU pipeline buffer pools for accelerated transfers
- RMA completion tracking and memory region management

**Communication Contexts (`MPIDI_OFI_context_t`)**:
- libfabric domain, endpoint, and completion queue objects
- Separate transmit (`tx`) and receive (`rx`) endpoints for scalable configurations
- RMA completion counters for tracking one-sided operations

Sources: [src/mpid/ch4/src/ch4_types.h:250-305](), [src/mpid/ch4/netmod/ofi/ofi_types.h:456-531](), [src/mpid/ch4/netmod/ofi/ofi_types.h:336-356]().

## Virtual Communication Interfaces (VCIs)

The modern CH4 device uses VCIs to provide parallel communication paths that improve multi-threaded performance and enable advanced features like GPU operations.

### VCI Architecture and Context Management
```mermaid
flowchart TD
    subgraph "Application Layer"
        APP_THREADS["Application Threads"]
        GPU_OPS["GPU Operations"]
    end
    
    subgraph "CH4 VCI System"
        VCI_MGR["VCI Manager"]
        
        subgraph "VCI Contexts"
            VCI0["VCI 0 (Default)"]
            VCI1["VCI 1 (Implicit)"]
            VCI2["VCI 2 (Reserved)"]
            VCIN["VCI n"]
        end
    end
    
    subgraph "OFI Context Mapping"
        CTX0["MPIDI_OFI_context_t[0]"]
        CTX1["MPIDI_OFI_context_t[1]"] 
        CTX2["MPIDI_OFI_context_t[2]"]
        CTXN["MPIDI_OFI_context_t[n]"]
    end
    
    subgraph "Multi-NIC Support"
        NIC0["NIC 0"]
        NIC1["NIC 1"]
        NICM["NIC m"]
    end
    
    APP_THREADS --> VCI_MGR
    GPU_OPS --> VCI_MGR
    VCI_MGR --> VCI0
    VCI_MGR --> VCI1  
    VCI_MGR --> VCI2
    VCI_MGR --> VCIN
    
    VCI0 --> CTX0
    VCI1 --> CTX1
    VCI2 --> CTX2
    VCIN --> CTXN
    
    CTX0 --> NIC0
    CTX1 --> NIC1
    CTX2 --> NIC0
    CTXN --> NICM
```

### VCI Initialization and Management

The VCI system uses `MPIDI_OFI_get_ctx_index(vci, nic)` to map VCI and NIC combinations to communication contexts:

```
ctx_idx = nic * MPIDI_CH4_MAX_VCIS + vci
```

**VCI Types**:
- **Implicit VCIs**: Created automatically for improved threading, managed by `MPIR_CVAR_CH4_NUM_VCIS`
- **Reserved VCIs**: Allocated for specific purposes (GPU, collectives), controlled by `MPIR_CVAR_CH4_RESERVE_VCIS`
- **Explicit VCIs**: User-controlled through communicator hints and MPI_T variables

**Key VCI Functions**:
- `MPIDI_OFI_vci_init()`: Initializes VCI subsystem and allocates tracking structures
- `MPIDI_OFI_create_vci_context(vci, nic)`: Creates libfabric communication context
- `MPIDI_VCI_LOCK(vci)`: Provides per-VCI locking for thread safety

Each VCI maintains independent resources:
- OFI communication contexts with dedicated endpoints and completion queues
- Per-VCI active message buffers and sequence tracking
- Separate request pools and completion lists
- GPU pipeline task queues for accelerated transfers

Sources: [src/mpid/ch4/netmod/ofi/ofi_init.c:710-776](), [src/mpid/ch4/netmod/ofi/ofi_types.h:242-247](), [src/mpid/ch4/netmod/ofi/ofi_types.h:296-335]().

## Request Management System

The modern CH4 device provides a sophisticated request management system optimized for high-performance asynchronous operations with network module integration.

### Request Structure Hierarchy
```mermaid
classDiagram
    class MPIR_Request {
        +MPIR_OBJECT_HEADER
        +MPIR_Request_kind_t kind
        +MPIR_cc_t cc
        +MPIR_cc_t* cc_ptr
        +MPI_Status status
        +MPIDI_Devreq_t dev
    }
    
    class MPIDI_Devreq_t {
        +MPIR_cc_t* completion_notification
        +int is_local
        +MPIR_Request* anysrc_partner
        +MPIDI_REQ_TYPE type
        +MPIDIG_req_t am
        +MPIDI_prequest_t preq
        +union netmod
    }
    
    class MPIDI_OFI_request_t {
        +struct fi_context context[]
        +int event_id
        +int nic_num
        +union noncontig
        +union huge
        +union pipeline_info
        +MPIDI_OFI_gpu_pipeline_request* gpu_req
    }
    
    MPIR_Request --> MPIDI_Devreq_t : dev
    MPIDI_Devreq_t --> MPIDI_OFI_request_t : netmod.ofi
```

### Request Event Processing
```mermaid
flowchart TD
    CQ_READ["fi_cq_read()"] --> EVENT_DISPATCH["MPIDI_OFI_dispatch_function()"]
    
    EVENT_DISPATCH --> SEND_EVENT["MPIDI_OFI_EVENT_SEND"]
    EVENT_DISPATCH --> RECV_EVENT["MPIDI_OFI_EVENT_RECV"]
    EVENT_DISPATCH --> AM_EVENT["MPIDI_OFI_EVENT_AM_RECV"]
    EVENT_DISPATCH --> RMA_EVENT["MPIDI_OFI_EVENT_CHUNK_DONE"]
    EVENT_DISPATCH --> GPU_EVENT["MPIDI_OFI_EVENT_RECV_GPU_PIPELINE"]
    
    SEND_EVENT --> REQ_COMPLETE["MPIR_Request_complete()"]
    RECV_EVENT --> REQ_COMPLETE
    AM_EVENT --> AM_HANDLER["MPIDIG_global.target_msg_cbs[]"]
    RMA_EVENT --> RMA_COMPLETE["chunk_done_event()"]
    GPU_EVENT --> GPU_PIPELINE["pipeline_recv_event()"]
```

### Modern Request Features

**Request Creation and Management**:
- `MPIDI_OFI_REQUEST_CREATE(req, kind, vci)`: Creates requests with VCI assignment
- `MPIDI_CH4_REQUEST_CREATE(req, kind, pool, ref_count)`: Handles thread-safe allocation
- Request pools managed per-VCI for improved cache locality

**Event-Driven Completion**:
- Event IDs in `MPIDI_OFI_request_t.event_id` determine completion handlers
- Context fields map to libfabric completion events via `fi_context`
- GPU pipeline requests use separate completion paths for staged transfers

**Advanced Request Types**:
- **GPU Pipeline Requests**: `MPIDI_OFI_gpu_pipeline_request` for staged GPU transfers
- **Huge Message Requests**: Multi-part transfers with RMA-based data movement  
- **Active Message Requests**: With sequence number tracking for message ordering
- **RMA Requests**: Integrated with completion counters and memory registration

**Performance Optimizations**:
- Request pools prevent allocation overhead in critical paths
- NIC-aware request routing via `nic_num` field
- Completion notification batching to reduce progress overhead

Sources: [src/mpid/ch4/include/mpidpre.h:293-344](), [src/mpid/ch4/netmod/ofi/ofi_types.h:230-276](), [src/mpid/ch4/netmod/ofi/ofi_events.c:35-78]().

## Progress Engine

The modern CH4 progress engine coordinates asynchronous operations across multiple VCIs and network interfaces with support for advanced features like GPU operations and multi-NIC configurations.

### Progress Engine Architecture
```mermaid
flowchart TD
    MPID_Progress["MPID_Progress_test()"] --> CH4_Progress["MPIDI_progress_test()"]
    
    CH4_Progress --> GlobalProgress["Global Progress Control"]
    CH4_Progress --> VCIProgress["Per-VCI Progress"]
    
    GlobalProgress --> ProgressHooks["Progress Hooks"]
    GlobalProgress --> StreamWorkq["Stream Workqueues"]
    
    VCIProgress --> NMProgress["MPIDI_NM_progress(vci)"]
    VCIProgress --> SHMProgress["MPIDI_SHM_progress(vci)"]
    
    NMProgress --> OFIProgress["MPIDI_OFI_progress()"]
    OFIProgress --> CQRead["fi_cq_read()"]
    OFIProgress --> CQBuffer["MPIDI_OFI_get_buffered()"]
    OFIProgress --> EventDispatch["MPIDI_OFI_dispatch_function()"]
    
    EventDispatch --> AMEvents["Active Message Events"]
    EventDispatch --> RMAEvents["RMA Completion Events"] 
    EventDispatch --> GPUEvents["GPU Pipeline Events"]
    
    GPUEvents --> GPUTaskQueue["gpu_recv_task_queue[]"]
    GPUEvents --> GPUProgress["GPU Transfer Progress"]
```

### Advanced Progress Features

**Multi-VCI Progress Management**:
- `MPIDI_progress_test(vci, flags)` enables selective progress on specific VCIs
- Global progress controlled by `MPIR_CVAR_CH4_GLOBAL_PROGRESS` for threading optimization
- VCI-specific locks (`MPIDI_VCI_LOCK(vci)`) provide fine-grained concurrency

**OFI-Specific Progress Optimizations**:
- Completion queue buffering via `MPIDI_OFI_get_buffered()` reduces syscall overhead
- Multi-NIC progress across `MPIDI_OFI_global.num_nics` interfaces
- GPU pipeline task processing through dedicated queues per VCI

**Progress Control Flags**:
- `MPIDI_PROGRESS_HOOKS`: Custom progress callbacks for extensions
- `MPIDI_PROGRESS_NM`: Network module progress (OFI/UCX)
- `MPIDI_PROGRESS_SHM`: Shared memory progress
- `MPIDI_PROGRESS_NM_LOCKLESS`: Lockless threading model support

**Performance Features**:
- Completion queue read batching up to `MPIDI_OFI_NUM_CQ_ENTRIES`
- Event-driven completion via `event_id` dispatch
- Automatic progress triggering for RMA operations via `MPIR_CVAR_CH4_OFI_RMA_PROGRESS_INTERVAL`

The progress engine integrates with GPU operations by managing transfer pipelines and coordinating between CPU and GPU memory spaces through the `MPIDI_OFI_gpu_task_t` framework.

Sources: [src/mpid/ch4/src/ch4_progress.h:1-296](), [src/mpid/ch4/netmod/ofi/ofi_impl.h:632-708](), [src/mpid/ch4/netmod/ofi/ofi_events.c:400-500]().

## RMA Operations and GPU Support

The modern CH4 device provides advanced RMA capabilities with GPU-aware optimizations, multi-NIC support, and sophisticated memory management.

### RMA Architecture and GPU Integration
```mermaid
flowchart TD
    MPI_Win["MPI Window Operations"] --> WinImpl["MPIDIG Window Implementation"]
    
    WinImpl --> TargetPath["Target Selection"]
    TargetPath --> InterNode["Inter-node (Netmod)"]
    TargetPath --> IntraNode["Intra-node (SHM)"]
    
    InterNode --> OFI_RMA["MPIDI_OFI_do_put/get()"]
    InterNode --> MultiNIC["Multi-NIC Load Balancing"]
    
    OFI_RMA --> GPUCheck["MPIDI_OFI_gpu_rma_enabled()"]
    GPUCheck --> GPUPath["GPU Direct RDMA"]
    GPUCheck --> HostPath["Host Staging"]
    
    GPUPath --> HMEM["FI_HMEM Support"]
    GPUPath --> MRReg["GPU Memory Registration"]
    HostPath --> HostStaging["Host Buffer Staging"]
    
    subgraph "Memory Management"
        MRKey["MPIDI_OFI_mr_key_alloc()"]
        MRCache["Memory Registration Cache"]
        OptMR["Optimized Memory Regions"]
    end
    
    subgraph "Completion Tracking"
        LocalCnt["Local Completion Counters"]
        RemoteCnt["Remote Completion Counters"]
        WinProgress["MPIDI_OFI_win_do_progress()"]
    end
    
    OFI_RMA --> MRKey
    OFI_RMA --> LocalCnt
    LocalCnt --> WinProgress
    RemoteCnt --> WinProgress
```

### GPU-Aware RMA Features

**GPU Memory Support**:
- `MPIDI_OFI_ENABLE_HMEM`: Direct GPU memory access via libfabric
- `MPIDI_OFI_ENABLE_MR_HMEM`: GPU memory registration for zero-copy transfers
- `MPIR_CVAR_CH4_OFI_GPU_RDMA_THRESHOLD`: Threshold for GPU direct RDMA usage

**Memory Registration Management**:
- `MPIDI_OFI_mr_key_allocator_init()`: Manages memory region keys
- `MPIDI_OFI_global.max_optimized_mr_key`: Tracks optimized memory regions
- Dynamic memory registration for window memory via `MPIDI_WINATTR_NM_DYNAMIC_MR`

**Multi-NIC RMA Optimizations**:
- `MPIDI_OFI_get_pref_nic(comm, target_rank)`: Selects optimal NIC for target
- Performance tracking via `rma_pref_phy_nic_put_bytes_count[]` counters
- Load balancing across `MPIDI_OFI_global.num_nics` interfaces

### Advanced RMA Features

**Window Progress Management**:
- `MPIDI_OFI_win_do_progress(win, vci)`: Blocking progress for window completion
- `MPIDI_OFI_win_trigger_rma_progress()`: Automatic progress triggering
- Completion counter synchronization between issued and completed operations

**Atomic Operations Support**:
- `MPIDI_OFI_query_acc_atomic_support()`: Determines hardware atomic capabilities
- Provider capability tracking in `MPIDI_OFI_global.win_op_table[]`
- Fallback to active message atomics when hardware support unavailable

**Memory Region Optimization**:
- `MPIDI_OFI_prepare_target_mr()`: Efficient target memory region lookup
- Support for both virtual addressing (`FI_MR_VIRT_ADDRESS`) and provider keys
- Optimized memory regions for low-overhead unordered RMA operations

The RMA implementation leverages completion counters (`fi_cntr_read()`) and progress engines to ensure efficient operation completion while supporting both GPU and CPU memory spaces.

Sources: [src/mpid/ch4/netmod/ofi/ofi_rma.h:45-174](), [src/mpid/ch4/netmod/ofi/ofi_win.h:11-109](), [src/mpid/ch4/netmod/ofi/ofi_types.h:504-531]().

## OFI Network Module Initialization

The modern CH4 device initialization centers around the OFI network module setup with multi-NIC support, GPU capabilities, and advanced VCI management.

### OFI Initialization Sequence
```mermaid
sequenceDiagram
    participant CH4 as "CH4 Device Init"
    participant OFI as "MPIDI_OFI_init_local()"
    participant Provider as "Provider Discovery"
    participant MultiNIC as "Multi-NIC Setup"
    participant VCI as "VCI Creation"
    participant GPU as "GPU Pipeline Init"
    
    CH4->>OFI: Initialize OFI netmod
    OFI->>OFI: Create thread mutexes
    OFI->>OFI: Initialize win_map and globals
    OFI->>GPU: Setup GPU pipeline pools
    
    OFI->>Provider: MPIDI_OFI_find_provider()
    Provider-->>OFI: Return fi_info provider list
    
    OFI->>MultiNIC: MPIDI_OFI_init_multi_nic()
    MultiNIC->>MultiNIC: Setup prov_use[] array
    MultiNIC->>MultiNIC: Configure nic_info[] structures
    MultiNIC-->>OFI: Return NIC configuration
    
    OFI->>OFI: Configure scalable endpoints
    OFI->>OFI: Setup fabric domain
    
    OFI->>VCI: MPIDI_OFI_create_vci_context(0, 0)
    VCI->>VCI: Create domain and AV
    VCI->>VCI: Setup TX/RX endpoints
    VCI->>VCI: Initialize completion queues
    VCI-->>OFI: Return VCI 0 context
    
    OFI->>OFI: MPIDI_OFI_index_datatypes()
    OFI->>OFI: MPIDI_OFI_am_init() and post recv
```

### Key OFI Initialization Components

**Provider and Multi-NIC Setup**:
- `MPIDI_OFI_find_provider()`: Discovers available libfabric providers
- `MPIDI_OFI_init_multi_nic()`: Configures multiple NIC support with topology awareness
- `MPIDI_OFI_global.prov_use[]`: Array of providers for each NIC
- `MPIDI_OFI_global.num_nics`: Number of available NICs for load balancing

**VCI Context Creation**:
- `MPIDI_OFI_create_vci_context(vci, nic)`: Creates libfabric communication context
- Context index calculation: `ctx_idx = nic * MPIDI_CH4_MAX_VCIS + vci`
- Separate TX/RX endpoints for scalable configurations (`MPIDI_OFI_ENABLE_SCALABLE_ENDPOINTS`)

**GPU Pipeline Initialization**:
- `MPIDU_genq_private_pool_create()`: Creates GPU pipeline buffer pools
- `MPIDI_OFI_global.gpu_pipeline_send_pool` and `gpu_pipeline_recv_pool`
- Buffer pools use `host_alloc_registered()` for GPU-registered host memory

**Advanced Features Setup**:
- Memory region key allocator via `MPIDI_OFI_mr_key_allocator_init()`
- Active message buffer posting with `MPIDI_OFI_am_post_recv()`
- Datatype indexing for RMA atomic operations
- Completion counter initialization for RMA tracking

**Configuration Variables**:
- `MPIR_CVAR_CH4_OFI_ENABLE_SCALABLE_ENDPOINTS`: Enables scalable endpoint mode
- `MPIR_CVAR_CH4_OFI_ENABLE_HMEM`: GPU direct memory access
- `MPIR_CVAR_CH4_OFI_GPU_PIPELINE_*`: GPU pipeline configuration

The OFI initialization establishes the foundation for high-performance communication with support for GPU operations, multi-NIC configurations, and scalable VCI management.

Sources: [src/mpid/ch4/netmod/ofi/ofi_init.c:643-806](), [src/mpid/ch4/netmod/ofi/ofi_init.c:679-747](), [src/mpid/ch4/netmod/ofi/ofi_init.c:560-617]().

## Modern Network Module Architecture

The modern CH4 device integrates network modules through a standardized interface with advanced capabilities for GPU operations, multi-NIC support, and high-performance communication.

### Network Module Function Interface
```mermaid
classDiagram
    class MPIDI_NM_funcs_t {
        +mpi_init_local(tag_bits)
        +mpi_finalize()
        +progress(vci, made_progress)
        +am_send_hdr(rank, comm, handler_id)
        +am_isend(rank, comm, handler_id)
        +mpi_isend(buf, count, datatype, rank)
        +mpi_irecv(buf, count, datatype, rank)
        +mpi_win_create(base, size, disp_unit)
        +mpi_win_free(win)
        +mpi_put(origin_addr, target_rank)
        +mpi_get(origin_addr, target_rank)
        +mpi_accumulate(origin_addr, target_rank)
    }
    
    class MPIDI_OFI_Global_t {
        +struct fi_info* prov_use[]
        +MPIDI_OFI_context_t ctx[]
        +int num_nics
        +int num_vcis
        +MPIDU_genq_private_pool_t gpu_pipeline_send_pool
        +MPIDU_genq_private_pool_t gpu_pipeline_recv_pool
        +uint64_t max_msg_size
        +uint64_t max_buffered_send
        +uint64_t max_buffered_write
    }
    
    class MPIDI_OFI_capabilities_t {
        +enable_data : 1
        +enable_scalable_endpoints : 1 
        +enable_hmem : 1
        +enable_mr_hmem : 1
        +enable_tagged : 1
        +enable_am : 1
        +enable_rma : 1
        +enable_atomics : 1
        +context_bits
        +source_bits
        +tag_bits
    }
    
    MPIDI_NM_funcs_t --> MPIDI_OFI_Global_t : implements
    MPIDI_OFI_Global_t --> MPIDI_OFI_capabilities_t : settings
```

### Network Module Selection and Capabilities

**Module Selection Process**:
```c
// From choose_netmod() in ch4_init.c
static int choose_netmod(void) {
    if (strcmp(MPIR_CVAR_CH4_NETMOD, "") == 0) {
        MPIDI_NM_func = MPIDI_NM_funcs[0];        // Default to first available
        MPIDI_NM_native_func = MPIDI_NM_native_funcs[0];
    } else {
        // Search for specified network module
        for (i = 0; i < MPIDI_num_netmods; ++i) {
            if (!strncasecmp(MPIR_CVAR_CH4_NETMOD, MPIDI_NM_strings[i], 
                             MPIDI_MAX_NETMOD_STRING_LEN)) {
                MPIDI_NM_func = MPIDI_NM_funcs[i];
                MPIDI_NM_native_func = MPIDI_NM_native_funcs[i];
                break;
            }
        }
    }
}
```

**OFI Module Advanced Features**:
- **Multi-NIC Load Balancing**: `MPIDI_OFI_multx_sender_nic_index()` and `MPIDI_OFI_multx_receiver_nic_index()`
- **GPU Pipeline Support**: Dedicated pools and task queues for GPU-CPU staging
- **Scalable Endpoints**: `MPIDI_OFI_ENABLE_SCALABLE_ENDPOINTS` for improved multi-threading
- **Memory Registration**: Dynamic MR management with `MPIDI_OFI_mr_key_allocator`

**Capability Detection and Configuration**:
- Provider capability discovery via `MPIDI_OFI_find_provider()`
- Runtime capability checking through `MPIDI_OFI_capabilities_t` structure
- Tag space partitioning between context, source, and tag bits
- Atomic operation support validation via `MPIDI_OFI_query_acc_atomic_support()`

**Modern Communication Paths**:
- **Tagged Messages**: High-performance point-to-point via `fi_tsend()/fi_trecv()`
- **Active Messages**: Protocol implementation via `MPIDI_OFI_am_send_hdr()`
- **RMA Operations**: Native RMA support via `fi_write()/fi_read()/fi_atomic()`
- **GPU Direct**: HMEM support for zero-copy GPU transfers

The network module architecture enables seamless switching between different high-performance fabrics while maintaining consistent CH4 device semantics and advanced feature support.

Sources: [src/mpid/ch4/src/ch4_init.c:274-307](), [src/mpid/ch4/netmod/ofi/ofi_types.h:402-436](), [src/mpid/ch4/netmod/ofi/ofi_impl.h:577-622]().

## Multi-threading and GPU Support

The modern CH4 device provides advanced multi-threading models with GPU-aware optimizations and fine-grained concurrency control.

### Threading Models and GPU Integration
```mermaid
flowchart TD
    MPIDI_CH4_MT_MODEL["CH4 Threading Model"] --> DIRECT["Direct Model"]
    MPIDI_CH4_MT_MODEL --> LOCKLESS["Lockless Model"]
    
    DIRECT --> VCI_Lock["Per-VCI Locking"]
    DIRECT --> Global_Lock["Global Locking"]
    
    LOCKLESS --> Atomic_Ops["Atomic Operations"]
    LOCKLESS --> Safe_Alloc["Thread-safe Allocation"]
    
    subgraph "GPU Support Features"
        GPU_Pipeline["GPU Pipeline Operations"]
        GPU_Engine["GPU Engine Selection"]
        GPU_Memory["GPU Memory Registration"]
        GPU_Progress["GPU Task Queues"]
    end
    
    subgraph "Synchronization Primitives"
        VCI_MUTEX["MPIDI_VCI_LOCK(vci)"]
        OFI_MUTEX["MPIDI_OFI_THREAD_*_MUTEX"]
        AtomicCounters["MPL_atomic_*_uint64()"]
        RequestPools["Thread-safe Request Pools"]
    end
    
    VCI_Lock --> VCI_MUTEX
    VCI_Lock --> GPU_Pipeline
    Lockless --> AtomicCounters
    Lockless --> RequestPools
    
    GPU_Pipeline --> GPU_Engine
    GPU_Pipeline --> GPU_Memory
    GPU_Pipeline --> GPU_Progress
```

### Advanced Threading Features

**Multi-threading Models**:
- **Direct Model (`MPIDI_CH4_MT_DIRECT`)**: Traditional mutex-based synchronization
- **Lockless Model (`MPIDI_CH4_MT_LOCKLESS`)**: Atomic operations for high-performance threading
- Runtime selection via `MPIR_CVAR_CH4_MT_MODEL` configuration

**VCI-based Concurrency**:
- `MPIDI_VCI_LOCK(vci)`: Fine-grained locking per Virtual Communication Interface
- `MPIDI_OFI_THREAD_CS_ENTER_VCI_OPTIONAL(vci)`: Optional VCI locking based on threading model
- VCI assignment strategies for load balancing across threads

**GPU-Aware Threading**:
- **GPU Pipeline Operations**: Separate send/receive task queues per VCI
- **Engine Type Selection**: `MPIR_CVAR_CH4_OFI_GPU_SEND_ENGINE_TYPE` and `MPIR_CVAR_CH4_OFI_GPU_RECEIVE_ENGINE_TYPE`
- **GPU Task Management**: `MPIDI_OFI_gpu_task_t` structures with async GPU transfers

### Thread-Safe Resource Management

**Request Management**:
- `MPIDI_CH4_REQUEST_CREATE()`: Thread-safe request allocation based on threading model
- `MPIR_Request_create_from_pool_safe()`: Lockless model request creation
- Per-VCI request pools to reduce contention

**Atomic Operations**:
- `MPL_atomic_fetch_add_uint64()`: Thread-safe completion counter updates
- `MPL_atomic_acquire_load_uint64()`: Memory ordering for completion tracking
- RMA counter management with atomic operations in multi-threaded environments

**GPU Memory and Transfer Management**:
- Thread-safe GPU pipeline buffer pools via `MPIDU_genq_private_pool_t`
- GPU engine type configuration for optimal performance per thread
- Host memory registration for GPU pipeline operations using `host_alloc_registered()`

**Progress Engine Synchronization**:
- `MPIDI_OFI_THREAD_FI_MUTEX`: Protects libfabric API calls
- Progress yield mechanisms to prevent deadlocks: `MPID_THREAD_CS_YIELD()`
- Global progress control via `MPIR_CVAR_CH4_GLOBAL_PROGRESS`

The modern threading architecture enables scalable performance across multiple threads while maintaining correctness for GPU operations and high-performance networking.

Sources: [src/mpid/ch4/include/mpidpre.h:37-45](), [src/mpid/ch4/src/ch4_impl.h:40-56](), [src/mpid/ch4/netmod/ofi/ofi_types.h:358-396]().

## Summary

The CH4 device provides a flexible and modular architecture for implementing MPI operations on diverse networks and shared memory systems:

1. **Modular Design**: Supports pluggable network modules (OFI, UCX) and shared memory optimizations
2. **VCI System**: Enables multi-threading and multi-rail support for improved performance
3. **Active Message Layer**: Provides a unified implementation of MPI operations
4. **Progress Engine**: Ensures timely completion of asynchronous operations
5. **RMA Support**: Implements efficient one-sided operations through network and shared memory paths
6. **Threading Models**: Offers different threading models for various performance and safety needs

This architecture enables MPICH to achieve high performance across different systems while maintaining portability and compliance with the MPI standard.

---

# Page: CH4 Architecture and VCI

# CH4 Architecture and VCI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mpid/ch4/include/mpidpost.h](src/mpid/ch4/include/mpidpost.h)
- [src/mpid/ch4/include/mpidpre.h](src/mpid/ch4/include/mpidpre.h)
- [src/mpid/ch4/netmod/ofi/init_addrxchg.c](src/mpid/ch4/netmod/ofi/init_addrxchg.c)
- [src/mpid/ch4/netmod/ofi/ofi_am_events.c](src/mpid/ch4/netmod/ofi/ofi_am_events.c)
- [src/mpid/ch4/netmod/ofi/ofi_am_events.h](src/mpid/ch4/netmod/ofi/ofi_am_events.h)
- [src/mpid/ch4/netmod/ofi/ofi_am_impl.h](src/mpid/ch4/netmod/ofi/ofi_am_impl.h)
- [src/mpid/ch4/netmod/ofi/ofi_events.c](src/mpid/ch4/netmod/ofi/ofi_events.c)
- [src/mpid/ch4/netmod/ofi/ofi_events.h](src/mpid/ch4/netmod/ofi/ofi_events.h)
- [src/mpid/ch4/netmod/ofi/ofi_impl.h](src/mpid/ch4/netmod/ofi/ofi_impl.h)
- [src/mpid/ch4/netmod/ofi/ofi_init.c](src/mpid/ch4/netmod/ofi/ofi_init.c)
- [src/mpid/ch4/netmod/ofi/ofi_pre.h](src/mpid/ch4/netmod/ofi/ofi_pre.h)
- [src/mpid/ch4/netmod/ofi/ofi_probe.h](src/mpid/ch4/netmod/ofi/ofi_probe.h)
- [src/mpid/ch4/netmod/ofi/ofi_progress.h](src/mpid/ch4/netmod/ofi/ofi_progress.h)
- [src/mpid/ch4/netmod/ofi/ofi_recv.h](src/mpid/ch4/netmod/ofi/ofi_recv.h)
- [src/mpid/ch4/netmod/ofi/ofi_rma.c](src/mpid/ch4/netmod/ofi/ofi_rma.c)
- [src/mpid/ch4/netmod/ofi/ofi_rma.h](src/mpid/ch4/netmod/ofi/ofi_rma.h)
- [src/mpid/ch4/netmod/ofi/ofi_send.h](src/mpid/ch4/netmod/ofi/ofi_send.h)
- [src/mpid/ch4/netmod/ofi/ofi_spawn.c](src/mpid/ch4/netmod/ofi/ofi_spawn.c)
- [src/mpid/ch4/netmod/ofi/ofi_types.h](src/mpid/ch4/netmod/ofi/ofi_types.h)
- [src/mpid/ch4/netmod/ofi/ofi_win.h](src/mpid/ch4/netmod/ofi/ofi_win.h)
- [src/mpid/ch4/netmod/ofi/util.c](src/mpid/ch4/netmod/ofi/util.c)
- [src/mpid/ch4/src/ch4_globals.c](src/mpid/ch4/src/ch4_globals.c)
- [src/mpid/ch4/src/ch4_impl.h](src/mpid/ch4/src/ch4_impl.h)
- [src/mpid/ch4/src/ch4_init.c](src/mpid/ch4/src/ch4_init.c)
- [src/mpid/ch4/src/ch4_progress.h](src/mpid/ch4/src/ch4_progress.h)
- [src/mpid/ch4/src/ch4_request.h](src/mpid/ch4/src/ch4_request.h)
- [src/mpid/ch4/src/ch4_types.h](src/mpid/ch4/src/ch4_types.h)
- [src/mpid/ch4/src/ch4_wait.h](src/mpid/ch4/src/ch4_wait.h)
- [src/mpid/ch4/src/mpidig_init.c](src/mpid/ch4/src/mpidig_init.c)
- [src/mpid/ch4/src/mpidig_request.h](src/mpid/ch4/src/mpidig_request.h)

</details>



This document covers the CH4 device architecture in MPICH and the Virtual Communication Interface (VCI) system. CH4 is the modern device layer that provides a unified interface for different network modules while supporting advanced features like multiple communication contexts and multi-NIC configurations.

For information about specific network module implementations, see [OFI Network Module](#3.1.2) and [UCX Network Module](#3.1.3). For legacy device implementations, see [CH3 Device (Legacy)](#3.2).

## CH4 Device Overview

CH4 is the primary device implementation in MPICH that abstracts network communication through pluggable network modules (netmod) and shared memory modules (shm). It provides a modern architecture supporting multiple Virtual Communication Interfaces (VCIs) and multi-NIC configurations for improved performance and scalability.

The CH4 device supports two main transport types:
- **Network modules (netmod)**: Handle inter-node communication (OFI, UCX)
- **Shared memory modules (shm)**: Handle intra-node communication

### CH4 Device Architecture Diagram

```mermaid
graph TB
    subgraph "MPI Application Layer"
        APP["MPI Application"]
    end
    
    subgraph "CH4 Device Layer"
        CH4_CORE["CH4 Core"]
        VCI_MGR["VCI Manager"]
        NETMOD_IF["Netmod Interface"]
        SHM_IF["Shm Interface"]
    end
    
    subgraph "Network Modules"
        OFI_NETMOD["OFI Netmod"]
        UCX_NETMOD["UCX Netmod"]
    end
    
    subgraph "Shared Memory Modules"
        POSIX_SHM["POSIX Shm"]
        IPC_SHM["IPC Shm"]
    end
    
    subgraph "VCI Contexts"
        VCI0["VCI 0"]
        VCI1["VCI 1"]
        VCIN["VCI N"]
    end
    
    APP --> CH4_CORE
    CH4_CORE --> VCI_MGR
    CH4_CORE --> NETMOD_IF
    CH4_CORE --> SHM_IF
    
    VCI_MGR --> VCI0
    VCI_MGR --> VCI1
    VCI_MGR --> VCIN
    
    NETMOD_IF --> OFI_NETMOD
    NETMOD_IF --> UCX_NETMOD
    
    SHM_IF --> POSIX_SHM
    SHM_IF --> IPC_SHM
```

Sources: [src/mpid/ch4/src/ch4_init.c:275-307](), [src/mpid/ch4/include/mpidpre.h:30-45]()

## Virtual Communication Interface (VCI) System

The VCI system provides multiple independent communication contexts within a single MPI process, enabling better parallelization and resource utilization. Each VCI maintains its own progress engine, message queues, and can be associated with different physical network interfaces.

### VCI Core Concepts

- **VCI Isolation**: Each VCI operates independently with its own communication context
- **Multi-threading Support**: Different threads can use different VCIs to avoid contention
- **NIC Affinity**: VCIs can be bound to specific Network Interface Cards (NICs)
- **Progress Independence**: Each VCI has its own progress engine

### VCI Data Structures

The VCI system is built around several key data structures:

```mermaid
graph TB
    subgraph "Global VCI State"
        GLOBAL["MPIDI_OFI_global"]
        PER_VCI["per_vci[MPIDI_CH4_MAX_VCIS]"]
        CTX_ARRAY["ctx[MAX_VCIS * MAX_NICS]"]
    end
    
    subgraph "Per-VCI Structures"
        PER_VCI_STRUCT["MPIDI_OFI_per_vci_t"]
        AM_BUFS["am_bufs"]
        AM_REQS["am_reqs"]
        CQ_BUFFERED["cq_buffered_*"]
        SEQ_TRACKER["am_*_seq_tracker"]
    end
    
    subgraph "Context Structures"
        CTX_STRUCT["MPIDI_OFI_context_t"]
        DOMAIN["domain"]
        AV["av"]
        EP["ep"]
        CQ["cq"]
        COUNTERS["rma_*_cntr"]
    end
    
    GLOBAL --> PER_VCI
    GLOBAL --> CTX_ARRAY
    PER_VCI --> PER_VCI_STRUCT
    CTX_ARRAY --> CTX_STRUCT
    
    PER_VCI_STRUCT --> AM_BUFS
    PER_VCI_STRUCT --> AM_REQS
    PER_VCI_STRUCT --> CQ_BUFFERED
    PER_VCI_STRUCT --> SEQ_TRACKER
    
    CTX_STRUCT --> DOMAIN
    CTX_STRUCT --> AV
    CTX_STRUCT --> EP
    CTX_STRUCT --> CQ
    CTX_STRUCT --> COUNTERS
```

Sources: [src/mpid/ch4/netmod/ofi/ofi_types.h:296-336](), [src/mpid/ch4/netmod/ofi/ofi_types.h:337-356]()

## VCI Initialization and Management

### VCI Initialization Process

The VCI system is initialized during CH4 device startup through a multi-step process:

1. **Global Initialization**: Set up global VCI structures
2. **Context Creation**: Create communication contexts for each VCI/NIC combination  
3. **Resource Allocation**: Allocate per-VCI resources (buffers, counters, etc.)
4. **Progress Engine Setup**: Initialize progress mechanisms for each VCI

```mermaid
graph TD
    START["CH4 Device Init"]
    VCI_INIT["MPIDI_OFI_vci_init()"]
    CTX_CREATE["Create VCI Contexts"]
    RES_ALLOC["Allocate VCI Resources"]
    PROG_SETUP["Setup Progress Engines"]
    COMPLETE["VCI System Ready"]
    
    START --> VCI_INIT
    VCI_INIT --> CTX_CREATE
    CTX_CREATE --> RES_ALLOC
    RES_ALLOC --> PROG_SETUP
    PROG_SETUP --> COMPLETE
    
    subgraph "Context Creation Details"
        CTX_CREATE --> CREATE_DOMAIN["fi_domain()"]
        CREATE_DOMAIN --> CREATE_AV["fi_av_open()"]
        CREATE_AV --> CREATE_EP["fi_endpoint()"]
        CREATE_EP --> CREATE_CQ["fi_cq_open()"]
    end
```

Sources: [src/mpid/ch4/netmod/ofi/ofi_init.c:710-712](), [src/mpid/ch4/netmod/ofi/ofi_init.c:775-777]()

### VCI Context Index Calculation

The system uses a specific formula to map VCI and NIC indices to context array indices:

```c
// From ofi_impl.h
MPL_STATIC_INLINE_PREFIX int MPIDI_OFI_get_ctx_index(int vci, int nic)
{
    return nic * MPIDI_CH4_MAX_VCIS + vci;
}
```

This mapping allows the system to efficiently locate the appropriate communication context for any VCI/NIC combination.

Sources: [src/mpid/ch4/netmod/ofi/ofi_impl.h:244-247]()

## Multi-NIC Integration with VCI

The VCI system integrates with multi-NIC support to provide optimal network utilization:

### NIC Selection and VCI Binding

```mermaid
graph TB
    subgraph "VCI-NIC Mapping"
        VCI_0["VCI 0"]
        VCI_1["VCI 1"]
        VCI_N["VCI N"]
    end
    
    subgraph "Physical NICs"
        NIC_0["NIC 0"]
        NIC_1["NIC 1"]
        NIC_M["NIC M"]
    end
    
    subgraph "Context Matrix"
        CTX_00["ctx[0,0]"]
        CTX_01["ctx[0,1]"]
        CTX_10["ctx[1,0]"]
        CTX_11["ctx[1,1]"]
        CTX_N0["ctx[N,0]"]
        CTX_NM["ctx[N,M]"]
    end
    
    VCI_0 --> CTX_00
    VCI_0 --> CTX_01
    VCI_1 --> CTX_10
    VCI_1 --> CTX_11
    VCI_N --> CTX_N0
    VCI_N --> CTX_NM
    
    CTX_00 --> NIC_0
    CTX_01 --> NIC_1
    CTX_10 --> NIC_0
    CTX_11 --> NIC_1
    CTX_N0 --> NIC_0
    CTX_NM --> NIC_M
```

Sources: [src/mpid/ch4/netmod/ofi/ofi_types.h:492-495](), [src/mpid/ch4/netmod/ofi/ofi_impl.h:244-263]()

## VCI Progress and Threading

### VCI-Specific Progress

Each VCI maintains independent progress state and can be progressed separately:

- **Per-VCI Locks**: `MPIDI_VCI_LOCK(vci)` for thread safety
- **Independent Progress**: Each VCI can make progress without affecting others
- **Completion Queues**: Separate completion queues per VCI/NIC context

### Threading Models

The VCI system supports different threading models:

| Model | Description | VCI Usage |
|-------|-------------|-----------|
| `MPIDI_CH4_MT_DIRECT` | Direct threading with explicit locks | VCIs require explicit locking |
| `MPIDI_CH4_MT_LOCKLESS` | Lockless threading model | VCIs use atomic operations |

Sources: [src/mpid/ch4/include/mpidpre.h:30-45](), [src/mpid/ch4/netmod/ofi/ofi_impl.h:179-191]()

## VCI Resource Management

### Per-VCI Resources

Each VCI maintains its own set of resources:

```mermaid
graph TB
    subgraph "VCI Resources"
        AM_BUFFERS["Active Message Buffers"]
        CQ_BUFFERS["Completion Queue Buffers"]
        SEQ_TRACKERS["Sequence Trackers"]
        PROGRESS_STATE["Progress State"]
        REQUEST_POOLS["Request Pools"]
    end
    
    subgraph "Active Message Support"
        AM_BUFFERS --> AM_IOV["am_iov[]"]
        AM_BUFFERS --> AM_MSG["am_msg[]"]
        AM_BUFFERS --> AM_BUFS_PTR["am_bufs"]
        AM_BUFFERS --> AM_REQS["am_reqs[]"]
    end
    
    subgraph "Sequence Tracking"
        SEQ_TRACKERS --> SEND_SEQ["am_send_seq_tracker"]
        SEQ_TRACKERS --> RECV_SEQ["am_recv_seq_tracker"]
    end
    
    subgraph "Completion Queue Buffering"
        CQ_BUFFERS --> STATIC_LIST["cq_buffered_static_list[]"]
        CQ_BUFFERS --> DYNAMIC_HEAD["cq_buffered_dynamic_head"]
    end
```

Sources: [src/mpid/ch4/netmod/ofi/ofi_types.h:296-335](), [src/mpid/ch4/netmod/ofi/ofi_impl.h:632-642]()

## VCI Communication Patterns

### VCI Selection for Operations

The VCI system allows different communication operations to use different VCIs based on:

- **Operation Type**: Point-to-point, collective, RMA operations
- **Target Rank**: Different VCIs for different communication partners
- **Thread Affinity**: Thread-local VCI assignment
- **Load Balancing**: Distribute operations across available VCIs

### VCI Address Resolution

The system provides functions to resolve physical addresses considering both VCI and NIC:

```c
// From ofi_impl.h
fi_addr_t MPIDI_OFI_av_to_phys(MPIDI_av_entry_t * av,
                               int local_vci, int local_nic,
                               int vci, int nic)
```

This function maps abstract addresses to physical OFI addresses considering the VCI and NIC context.

Sources: [src/mpid/ch4/netmod/ofi/ofi_impl.h:444-476]()

---

# Page: OFI Network Module

# OFI Network Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [maint/Version.base.m4](maint/Version.base.m4)
- [src/mpid/ch4/include/mpidpost.h](src/mpid/ch4/include/mpidpost.h)
- [src/mpid/ch4/include/mpidpre.h](src/mpid/ch4/include/mpidpre.h)
- [src/mpid/ch4/netmod/ofi/globals.c](src/mpid/ch4/netmod/ofi/globals.c)
- [src/mpid/ch4/netmod/ofi/init_addrxchg.c](src/mpid/ch4/netmod/ofi/init_addrxchg.c)
- [src/mpid/ch4/netmod/ofi/init_provider.c](src/mpid/ch4/netmod/ofi/init_provider.c)
- [src/mpid/ch4/netmod/ofi/init_settings.c](src/mpid/ch4/netmod/ofi/init_settings.c)
- [src/mpid/ch4/netmod/ofi/ofi_am_events.c](src/mpid/ch4/netmod/ofi/ofi_am_events.c)
- [src/mpid/ch4/netmod/ofi/ofi_am_events.h](src/mpid/ch4/netmod/ofi/ofi_am_events.h)
- [src/mpid/ch4/netmod/ofi/ofi_am_impl.h](src/mpid/ch4/netmod/ofi/ofi_am_impl.h)
- [src/mpid/ch4/netmod/ofi/ofi_capability_sets.h](src/mpid/ch4/netmod/ofi/ofi_capability_sets.h)
- [src/mpid/ch4/netmod/ofi/ofi_events.c](src/mpid/ch4/netmod/ofi/ofi_events.c)
- [src/mpid/ch4/netmod/ofi/ofi_events.h](src/mpid/ch4/netmod/ofi/ofi_events.h)
- [src/mpid/ch4/netmod/ofi/ofi_impl.h](src/mpid/ch4/netmod/ofi/ofi_impl.h)
- [src/mpid/ch4/netmod/ofi/ofi_init.c](src/mpid/ch4/netmod/ofi/ofi_init.c)
- [src/mpid/ch4/netmod/ofi/ofi_init.h](src/mpid/ch4/netmod/ofi/ofi_init.h)
- [src/mpid/ch4/netmod/ofi/ofi_nic.c](src/mpid/ch4/netmod/ofi/ofi_nic.c)
- [src/mpid/ch4/netmod/ofi/ofi_pre.h](src/mpid/ch4/netmod/ofi/ofi_pre.h)
- [src/mpid/ch4/netmod/ofi/ofi_probe.h](src/mpid/ch4/netmod/ofi/ofi_probe.h)
- [src/mpid/ch4/netmod/ofi/ofi_progress.h](src/mpid/ch4/netmod/ofi/ofi_progress.h)
- [src/mpid/ch4/netmod/ofi/ofi_recv.h](src/mpid/ch4/netmod/ofi/ofi_recv.h)
- [src/mpid/ch4/netmod/ofi/ofi_rma.c](src/mpid/ch4/netmod/ofi/ofi_rma.c)
- [src/mpid/ch4/netmod/ofi/ofi_rma.h](src/mpid/ch4/netmod/ofi/ofi_rma.h)
- [src/mpid/ch4/netmod/ofi/ofi_send.h](src/mpid/ch4/netmod/ofi/ofi_send.h)
- [src/mpid/ch4/netmod/ofi/ofi_spawn.c](src/mpid/ch4/netmod/ofi/ofi_spawn.c)
- [src/mpid/ch4/netmod/ofi/ofi_types.h](src/mpid/ch4/netmod/ofi/ofi_types.h)
- [src/mpid/ch4/netmod/ofi/ofi_win.c](src/mpid/ch4/netmod/ofi/ofi_win.c)
- [src/mpid/ch4/netmod/ofi/ofi_win.h](src/mpid/ch4/netmod/ofi/ofi_win.h)
- [src/mpid/ch4/netmod/ofi/subconfigure.m4](src/mpid/ch4/netmod/ofi/subconfigure.m4)
- [src/mpid/ch4/netmod/ofi/util.c](src/mpid/ch4/netmod/ofi/util.c)
- [src/mpid/ch4/netmod/ucx/subconfigure.m4](src/mpid/ch4/netmod/ucx/subconfigure.m4)
- [src/mpid/ch4/src/ch4_globals.c](src/mpid/ch4/src/ch4_globals.c)
- [src/mpid/ch4/src/ch4_impl.h](src/mpid/ch4/src/ch4_impl.h)
- [src/mpid/ch4/src/ch4_init.c](src/mpid/ch4/src/ch4_init.c)
- [src/mpid/ch4/src/ch4_progress.h](src/mpid/ch4/src/ch4_progress.h)
- [src/mpid/ch4/src/ch4_request.h](src/mpid/ch4/src/ch4_request.h)
- [src/mpid/ch4/src/ch4_types.h](src/mpid/ch4/src/ch4_types.h)
- [src/mpid/ch4/src/ch4_wait.h](src/mpid/ch4/src/ch4_wait.h)
- [src/mpid/ch4/src/mpidig_init.c](src/mpid/ch4/src/mpidig_init.c)
- [src/mpid/ch4/src/mpidig_request.h](src/mpid/ch4/src/mpidig_request.h)
- [src/mpid/ch4/subconfigure.m4](src/mpid/ch4/subconfigure.m4)

</details>



The OFI (OpenFabrics Interfaces) Network Module is MPICH's high-performance communication backend that provides point-to-point messaging, RMA operations, and active messages through the libfabric library. This netmod is the primary network transport for the modern CH4 device, supporting multiple fabric providers and advanced features like multi-NIC communication, GPU-aware transfers, and scalable endpoints.

For information about the overall CH4 device architecture, see [CH4 Architecture and VCI](#3.1.1). For UCX-based communication, see [UCX Network Module](#3.1.3).

## Architecture Overview

The OFI netmod implements a layered architecture that abstracts libfabric providers while providing high-performance communication primitives for MPI operations.

```mermaid
graph TB
    subgraph "MPI Layer"
        PT2PT["Point-to-Point<br/>MPI_Send/Recv"]
        RMA_OPS["RMA Operations<br/>MPI_Put/Get/Accumulate"]
        COLL["Collective Operations"]
    end
    
    subgraph "OFI Netmod Layer"
        INIT["MPIDI_OFI_init_local"]
        SEND["MPIDI_OFI_send_*"]
        RECV["MPIDI_OFI_recv_*"] 
        RMA["MPIDI_OFI_do_put/get"]
        PROGRESS["MPIDI_OFI_progress"]
    end
    
    subgraph "OFI Core Components"
        PROVIDER["Provider Selection<br/>MPIDI_OFI_find_provider"]
        CTX["Context Management<br/>MPIDI_OFI_context_t"]
        EVENTS["Event Processing<br/>fi_cq_read"]
        AM["Active Messages<br/>MPIDI_OFI_am_*"]
    end
    
    subgraph "Libfabric Interface"
        FABRIC["struct fid_fabric"]
        DOMAIN["struct fid_domain"] 
        EP["struct fid_ep"]
        CQ["struct fid_cq"]
        AV["struct fid_av"]
    end
    
    subgraph "Provider Implementations"
        PSM2["PSM2"]
        VERBS["Verbs/RXM"]
        SOCKETS["Sockets"]
        CXI["CXI"]
        UCX_PROV["UCX Provider"]
    end
    
    PT2PT --> SEND
    PT2PT --> RECV
    RMA_OPS --> RMA
    COLL --> AM
    
    SEND --> CTX
    RECV --> CTX
    RMA --> CTX
    PROGRESS --> EVENTS
    
    INIT --> PROVIDER
    CTX --> EP
    CTX --> CQ
    EVENTS --> CQ
    AM --> EP
    
    EP --> FABRIC
    CQ --> DOMAIN
    AV --> DOMAIN
    DOMAIN --> FABRIC
    
    FABRIC --> PSM2
    FABRIC --> VERBS
    FABRIC --> SOCKETS
    FABRIC --> CXI
    FABRIC --> UCX_PROV
```

Sources: [src/mpid/ch4/netmod/ofi/ofi_impl.h:1-700](), [src/mpid/ch4/netmod/ofi/ofi_init.c:1-100](), [src/mpid/ch4/netmod/ofi/ofi_types.h:456-531]()

## Provider Selection and Initialization

The OFI netmod uses a sophisticated provider selection mechanism that matches application requirements with fabric capabilities through predefined capability sets.

```mermaid
graph TB
    subgraph "Initialization Flow"
        START["MPIDI_OFI_init_local"]
        FIND_PROV["MPIDI_OFI_find_provider"]
        MULTI_NIC["MPIDI_OFI_init_multi_nic"]
        CREATE_CTX["MPIDI_OFI_create_vci_context"]
        AM_INIT["MPIDI_OFI_am_init"]
    end
    
    subgraph "Provider Selection"
        HINTS["fi_info hints"]
        GETINFO["fi_getinfo"]
        CAPS["MPIDI_OFI_capabilities_t"]
        MATCH["MPIDI_OFI_match_provider"]
    end
    
    subgraph "Capability Sets"
        DEFAULT["MPIDI_OFI_SET_NUMBER_DEFAULT"]
        PSM2_SET["MPIDI_OFI_SET_NUMBER_PSM2"] 
        VERBS_SET["MPIDI_OFI_SET_NUMBER_VERBS_RXM"]
        SOCKETS_SET["MPIDI_OFI_SET_NUMBER_SOCKETS"]
        CXI_SET["MPIDI_OFI_SET_NUMBER_CXI"]
    end
    
    subgraph "Global State"
        GLOBAL["MPIDI_OFI_global"]
        PROV_USE["prov_use[MPIDI_OFI_MAX_NICS]"]
        NIC_INFO["nic_info[MPIDI_OFI_MAX_NICS]"]
        CONTEXTS["ctx[MPIDI_CH4_MAX_VCIS * MPIDI_OFI_MAX_NICS]"]
    end
    
    START --> FIND_PROV
    FIND_PROV --> HINTS
    HINTS --> GETINFO
    GETINFO --> MATCH
    MATCH --> CAPS
    
    CAPS --> DEFAULT
    CAPS --> PSM2_SET
    CAPS --> VERBS_SET
    CAPS --> SOCKETS_SET
    CAPS --> CXI_SET
    
    FIND_PROV --> MULTI_NIC
    MULTI_NIC --> PROV_USE
    MULTI_NIC --> NIC_INFO
    
    MULTI_NIC --> CREATE_CTX
    CREATE_CTX --> CONTEXTS
    CREATE_CTX --> AM_INIT
    
    GLOBAL --> PROV_USE
    GLOBAL --> NIC_INFO
    GLOBAL --> CONTEXTS
```

The provider selection process evaluates fabric capabilities against predefined sets optimized for specific providers. Each capability set defines required and optional features:

- **Tagged messaging**: `enable_tagged` for MPI point-to-point
- **RMA support**: `enable_rma` for one-sided operations  
- **Atomics**: `enable_atomics` for atomic RMA operations
- **Scalable endpoints**: `enable_scalable_endpoints` for multi-VCI support
- **HMEM support**: `enable_hmem` for GPU-aware communication

Sources: [src/mpid/ch4/netmod/ofi/ofi_init.c:722-806](), [src/mpid/ch4/netmod/ofi/ofi_capability_sets.h:21-33](), [src/mpid/ch4/netmod/ofi/init_provider.c:1-200]()

## Communication Operations

The OFI netmod provides multiple communication paths optimized for different message sizes and data layouts, supporting both eager and rendezvous protocols.

### Point-to-Point Communication

```mermaid
graph LR
    subgraph "Send Path"
        SEND_API["MPI_Send/Isend"]
        SEND_IMPL["MPIDI_OFI_send"]
        LIGHTWEIGHT["MPIDI_OFI_send_lightweight"]
        NORMAL["MPIDI_OFI_send_normal"] 
        HUGE["MPIDI_OFI_send_huge"]
        IOV["MPIDI_OFI_send_iov"]
    end
    
    subgraph "Receive Path"
        RECV_API["MPI_Recv/Irecv"]
        RECV_IMPL["MPIDI_OFI_do_irecv"]
        RECV_IOV["MPIDI_OFI_recv_iov"]
        RECV_PACK["Pack/Unpack path"]
    end
    
    subgraph "OFI Operations"
        FI_INJECT["fi_tinject"]
        FI_SEND["fi_tsend"]
        FI_SENDMSG["fi_tsendmsg"]
        FI_RECV["fi_trecv"] 
        FI_RECVMSG["fi_trecvmsg"]
    end
    
    SEND_API --> SEND_IMPL
    SEND_IMPL --> LIGHTWEIGHT
    SEND_IMPL --> NORMAL
    SEND_IMPL --> HUGE
    SEND_IMPL --> IOV
    
    RECV_API --> RECV_IMPL  
    RECV_IMPL --> RECV_IOV
    RECV_IMPL --> RECV_PACK
    
    LIGHTWEIGHT --> FI_INJECT
    NORMAL --> FI_SEND
    IOV --> FI_SENDMSG
    HUGE --> FI_SEND
    
    RECV_IOV --> FI_RECVMSG
    RECV_PACK --> FI_RECV
```

The send path selection is based on message size and data contiguity:

- **Lightweight**: Small contiguous messages use `fi_tinject` for zero-copy injection
- **Normal**: Medium messages use `fi_tsend` with optional memory registration
- **IOV**: Non-contiguous data uses scatter-gather with `fi_tsendmsg` 
- **Huge**: Large messages use a control message followed by RMA transfers

Sources: [src/mpid/ch4/netmod/ofi/ofi_send.h:122-256](), [src/mpid/ch4/netmod/ofi/ofi_recv.h:100-300]()

### RMA Operations

```mermaid
graph TB
    subgraph "RMA API"
        PUT["MPI_Put"]
        GET["MPI_Get"] 
        ACC["MPI_Accumulate"]
        GACC["MPI_Get_accumulate"]
    end
    
    subgraph "OFI RMA Implementation"
        DO_PUT["MPIDI_OFI_do_put"]
        DO_GET["MPIDI_OFI_do_get"]
        DO_ACC["MPIDI_OFI_do_accumulate"]
        TARGET_MR["MPIDI_OFI_prepare_target_mr"]
    end
    
    subgraph "Memory Registration"
        WIN_INFO["MPIDI_OFI_winfo_*"]
        MR_KEY["Memory region keys"]
        DYNAMIC_MR["Dynamic MR for GPU"]
    end
    
    subgraph "OFI RMA Calls" 
        FI_WRITE["fi_write/fi_inject_write"]
        FI_READ["fi_read"]
        FI_ATOMIC["fi_atomic/fi_fetch_atomic"]
        FI_COMPARE["fi_compare_atomic"]
    end
    
    PUT --> DO_PUT
    GET --> DO_GET
    ACC --> DO_ACC
    GACC --> DO_ACC
    
    DO_PUT --> TARGET_MR
    DO_GET --> TARGET_MR
    DO_ACC --> TARGET_MR
    
    TARGET_MR --> WIN_INFO
    TARGET_MR --> MR_KEY
    TARGET_MR --> DYNAMIC_MR
    
    DO_PUT --> FI_WRITE
    DO_GET --> FI_READ
    DO_ACC --> FI_ATOMIC
    DO_ACC --> FI_COMPARE
```

RMA operations require careful memory region management and address translation. The `MPIDI_OFI_prepare_target_mr` function handles both static windows (registered at creation) and dynamic windows (per-attachment registration).

Sources: [src/mpid/ch4/netmod/ofi/ofi_rma.h:131-410](), [src/mpid/ch4/netmod/ofi/ofi_win.h:1-200]()

## Configuration and Capabilities

The OFI netmod uses a comprehensive configuration system with CVARs (Configuration Variables) and capability sets to adapt to different fabric providers and application requirements.

### Key Configuration Variables

| CVAR | Default | Purpose |
|------|---------|---------|
| `MPIR_CVAR_CH4_OFI_ENABLE_DATA` | -1 | Enable immediate data fields for source rank |
| `MPIR_CVAR_CH4_OFI_ENABLE_SCALABLE_ENDPOINTS` | -1 | Use OFI scalable endpoints |
| `MPIR_CVAR_CH4_OFI_ENABLE_RMA` | -1 | Enable OFI RMA support |
| `MPIR_CVAR_CH4_OFI_ENABLE_ATOMICS` | -1 | Enable OFI atomics support |
| `MPIR_CVAR_CH4_OFI_ENABLE_HMEM` | 0 | Enable GPU direct RDMA |
| `MPIR_CVAR_CH4_OFI_MAX_NICS` | 1 | Maximum physical NICs to use |
| `MPIR_CVAR_CH4_OFI_EAGER_THRESHOLD` | -1 | Eager/rendezvous threshold |

### Multi-NIC Support

```mermaid
graph TB
    subgraph "Multi-NIC Configuration"
        DETECT["NIC Detection"]
        AFFINITY["Hardware Affinity"]
        SELECTION["NIC Selection"]
    end
    
    subgraph "Communication Strategies"
        STRIPING["Message Striping<br/>ENABLE_MULTI_NIC_STRIPING"]
        HASHING["NIC Hashing<br/>ENABLE_MULTI_NIC_HASHING"] 
        PREFERRED["Preferred NIC<br/>pref_nic array"]
    end
    
    subgraph "Implementation"
        SENDER_NIC["MPIDI_OFI_multx_sender_nic_index"]
        RECEIVER_NIC["MPIDI_OFI_multx_receiver_nic_index"]
        CTX_INDEX["MPIDI_OFI_get_ctx_index"]
    end
    
    DETECT --> AFFINITY
    AFFINITY --> SELECTION
    
    SELECTION --> STRIPING
    SELECTION --> HASHING
    SELECTION --> PREFERRED
    
    STRIPING --> SENDER_NIC
    HASHING --> SENDER_NIC
    PREFERRED --> SENDER_NIC
    
    SENDER_NIC --> CTX_INDEX
    RECEIVER_NIC --> CTX_INDEX
```

Sources: [src/mpid/ch4/netmod/ofi/ofi_init.c:22-462](), [src/mpid/ch4/netmod/ofi/ofi_types.h:393-447]()

## Key Data Structures

The OFI netmod maintains state through several critical data structures that coordinate provider capabilities, communication contexts, and request tracking.

### Global State Management

```mermaid
graph TB
    subgraph "MPIDI_OFI_global_t Structure"
        FABRIC["fabric: struct fid_fabric*"]
        PROVS["prov_use[MPIDI_OFI_MAX_NICS]"]
        CONTEXTS["ctx[MPIDI_CH4_MAX_VCIS * MPIDI_OFI_MAX_NICS]"]
        LIMITS["max_msg_size, max_buffered_send, etc."]
        WIN_MAP["win_map: RMA window tracking"]
    end
    
    subgraph "MPIDI_OFI_context_t Structure"
        DOMAIN["domain: struct fid_domain*"]
        EP["ep: struct fid_ep*"]
        TX["tx: struct fid_ep*"] 
        RX["rx: struct fid_ep*"]
        CQ["cq: struct fid_cq*"]
        AV["av: struct fid_av*"]
        CNTR["rma_cmpl_cntr: struct fid_cntr*"]
    end
    
    subgraph "MPIDI_OFI_capabilities_t Structure"
        DATA["enable_data: bool"]
        SCALABLE["enable_scalable_endpoints: bool"]
        RMA["enable_rma: bool"] 
        ATOMICS["enable_atomics: bool"]
        HMEM["enable_hmem: bool"]
        BITS["context_bits, source_bits, tag_bits"]
    end
    
    FABRIC --> PROVS
    PROVS --> CONTEXTS
    CONTEXTS --> DOMAIN
    CONTEXTS --> EP
    CONTEXTS --> CQ
    
    DOMAIN --> TX
    DOMAIN --> RX
    DOMAIN --> AV
    DOMAIN --> CNTR
    
    LIMITS --> DATA
    LIMITS --> SCALABLE
    LIMITS --> RMA
```

### Request Tracking

The OFI netmod extends the base MPI request structure with provider-specific fields for tracking operations through completion queues.

```c
typedef struct MPIDI_OFI_request_t {
    struct fi_context context[MPIDI_OFI_CONTEXT_STRUCTS];
    int event_id;
    union {
        struct {
            void *pack_buffer;
            struct iovec *iovs;
        } noncontig;
        struct {
            MPIDI_OFI_huge_remote_info_t *remote_info;
            struct fid_mr **send_mrs;
        } huge;
        struct {
            void *remote_addr;
            uint64_t cq_data;
            size_t chunk_sz;
        } pipeline_info;
    };
} MPIDI_OFI_request_t;
```

Sources: [src/mpid/ch4/netmod/ofi/ofi_types.h:456-694](), [src/mpid/ch4/netmod/ofi/ofi_pre.h:40-150]()

## Progress Engine and Event Processing

The OFI netmod implements a sophisticated progress engine that polls completion queues and processes events to advance communication operations.

```mermaid
graph TB
    subgraph "Progress Entry Points"
        PROGRESS["MPIDI_NM_progress"]
        VCI_PROGRESS["MPIDI_OFI_VCI_PROGRESS"] 
        UNINLINED["MPIDI_OFI_progress_uninlined"]
    end
    
    subgraph "Event Processing"
        CQ_READ["fi_cq_read"]
        DISPATCH["MPIDI_OFI_dispatch_function"]
        HANDLE_ERROR["MPIDI_OFI_handle_cq_error"]
    end
    
    subgraph "Event Types"
        SEND_EVENT["MPIDI_OFI_EVENT_SEND"]
        RECV_EVENT["MPIDI_OFI_EVENT_RECV"]
        RMA_EVENT["MPIDI_OFI_EVENT_CHUNK_DONE"]
        AM_EVENT["MPIDI_OFI_EVENT_AM_RECV"]
        HUGE_EVENT["MPIDI_OFI_EVENT_SEND_HUGE"]
    end
    
    subgraph "Completion Handling"
        REQ_COMPLETE["MPIR_Request_complete"]
        WIN_PROGRESS["MPIDI_OFI_win_do_progress"]
        AM_HANDLER["Active message handlers"]
    end
    
    PROGRESS --> VCI_PROGRESS
    VCI_PROGRESS --> UNINLINED
    UNINLINED --> CQ_READ
    
    CQ_READ --> DISPATCH
    CQ_READ --> HANDLE_ERROR
    
    DISPATCH --> SEND_EVENT
    DISPATCH --> RECV_EVENT  
    DISPATCH --> RMA_EVENT
    DISPATCH --> AM_EVENT
    DISPATCH --> HUGE_EVENT
    
    SEND_EVENT --> REQ_COMPLETE
    RECV_EVENT --> REQ_COMPLETE
    RMA_EVENT --> WIN_PROGRESS
    AM_EVENT --> AM_HANDLER
    HUGE_EVENT --> REQ_COMPLETE
```

The progress engine supports both automatic progress (when available from the provider) and manual progress through periodic polling. Event processing is optimized with completion queue buffering to handle bursts of completions efficiently.

Sources: [src/mpid/ch4/netmod/ofi/ofi_events.c:1-100](), [src/mpid/ch4/netmod/ofi/ofi_impl.h:59-708]()

---

# Page: UCX Network Module

# UCX Network Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mpid/ch4/ch4_api.txt](src/mpid/ch4/ch4_api.txt)
- [src/mpid/ch4/netmod/ofi/ofi_am.h](src/mpid/ch4/netmod/ofi/ofi_am.h)
- [src/mpid/ch4/netmod/ofi/ofi_comm.c](src/mpid/ch4/netmod/ofi/ofi_comm.c)
- [src/mpid/ch4/netmod/ucx/ucx_am.h](src/mpid/ch4/netmod/ucx/ucx_am.h)
- [src/mpid/ch4/netmod/ucx/ucx_comm.c](src/mpid/ch4/netmod/ucx/ucx_comm.c)
- [src/mpid/ch4/netmod/ucx/ucx_impl.h](src/mpid/ch4/netmod/ucx/ucx_impl.h)
- [src/mpid/ch4/netmod/ucx/ucx_init.c](src/mpid/ch4/netmod/ucx/ucx_init.c)
- [src/mpid/ch4/netmod/ucx/ucx_pre.h](src/mpid/ch4/netmod/ucx/ucx_pre.h)
- [src/mpid/ch4/netmod/ucx/ucx_probe.h](src/mpid/ch4/netmod/ucx/ucx_probe.h)
- [src/mpid/ch4/netmod/ucx/ucx_recv.h](src/mpid/ch4/netmod/ucx/ucx_recv.h)
- [src/mpid/ch4/netmod/ucx/ucx_rma.h](src/mpid/ch4/netmod/ucx/ucx_rma.h)
- [src/mpid/ch4/netmod/ucx/ucx_send.h](src/mpid/ch4/netmod/ucx/ucx_send.h)
- [src/mpid/ch4/netmod/ucx/ucx_types.h](src/mpid/ch4/netmod/ucx/ucx_types.h)
- [src/mpid/ch4/netmod/ucx/ucx_win.c](src/mpid/ch4/netmod/ucx/ucx_win.c)
- [src/mpid/ch4/netmod/ucx/ucx_win.h](src/mpid/ch4/netmod/ucx/ucx_win.h)
- [src/mpid/ch4/shm/posix/posix_rma.h](src/mpid/ch4/shm/posix/posix_rma.h)
- [src/mpid/ch4/shm/src/shm_am.h](src/mpid/ch4/shm/src/shm_am.h)
- [src/mpid/ch4/shm/src/shm_hooks.c](src/mpid/ch4/shm/src/shm_hooks.c)
- [src/mpid/ch4/src/mpidig_win.c](src/mpid/ch4/src/mpidig_win.c)
- [src/mpid/ch4/src/mpidig_win.h](src/mpid/ch4/src/mpidig_win.h)

</details>



The UCX Network Module is a network transport implementation within the CH4 device layer that provides high-performance communication using the Unified Communication X (UCX) library. This module implements the MPICH netmod interface to support point-to-point messaging, active messaging, remote memory access (RMA), and collective operations over various network fabrics.

For information about the overall CH4 device architecture, see [CH4 Architecture and VCI](#3.1.1). For details about the OFI network module alternative, see [OFI Network Module](#3.1.2).

## Architecture Overview

The UCX netmod integrates with the CH4 device layer to provide network communication services. It translates MPI operations into UCX library calls and manages the lifecycle of UCX contexts, workers, and endpoints.

### UCX Netmod Architecture

```mermaid
graph TB
    subgraph "CH4 Device Layer"
        CH4_API["CH4 API Layer"]
        VCI_MGR["VCI Management"]
    end
    
    subgraph "UCX Netmod Implementation"
        UCX_INIT["MPIDI_UCX_init_local<br/>ucx_init.c"]
        UCX_COMM["Communication Ops<br/>ucx_send.h, ucx_recv.h"]
        UCX_AM["Active Messaging<br/>ucx_am.h"]
        UCX_RMA["RMA Operations<br/>ucx_rma.h"]
        UCX_WIN["Window Management<br/>ucx_win.h, ucx_win.c"]
        UCX_PROBE["Message Probing<br/>ucx_probe.h"]
    end
    
    subgraph "UCX Library Layer"
        UCP_CONTEXT["ucp_context_h"]
        UCP_WORKER["ucp_worker_h"]
        UCP_EP["ucp_ep_h endpoints"]
        UCP_MEM["ucp_mem_h memory"]
    end
    
    subgraph "UCX Core Data Structures"
        UCX_GLOBAL["MPIDI_UCX_global"]
        UCX_AV["MPIDI_UCX_addr_t"]
        UCX_REQ["MPIDI_UCX_request_t"]
        UCX_WIN_INFO["MPIDI_UCX_win_info_t"]
    end
    
    CH4_API --> UCX_INIT
    CH4_API --> UCX_COMM
    CH4_API --> UCX_AM
    CH4_API --> UCX_RMA
    VCI_MGR --> UCX_INIT
    
    UCX_INIT --> UCP_CONTEXT
    UCX_INIT --> UCP_WORKER
    UCX_COMM --> UCP_EP
    UCX_AM --> UCP_EP
    UCX_RMA --> UCP_MEM
    UCX_WIN --> UCP_MEM
    
    UCX_INIT --> UCX_GLOBAL
    UCX_COMM --> UCX_AV
    UCX_COMM --> UCX_REQ
    UCX_WIN --> UCX_WIN_INFO
```

Sources: [src/mpid/ch4/netmod/ucx/ucx_init.c:160-234](), [src/mpid/ch4/netmod/ucx/ucx_impl.h:20-42](), [src/mpid/ch4/netmod/ucx/ucx_types.h:32-41]()

## Core Data Structures

The UCX netmod uses several key data structures to manage communication state and interact with the UCX library.

### Global State and Context Management

```mermaid
graph LR
    subgraph "MPIDI_UCX_global_t"
        GLOBAL_CTX["ucp_context_h context"]
        GLOBAL_CTXS["MPIDI_UCX_context_t ctx[MAX_VCIS]"]
        GLOBAL_VCIS["int num_vcis"]
    end
    
    subgraph "MPIDI_UCX_context_t per VCI"
        CTX_WORKER["ucp_worker_h worker"]
        CTX_ADDR["ucp_address_t* if_address"]
        CTX_LEN["size_t addrname_len"]
    end
    
    subgraph "MPIDI_UCX_addr_t per rank"
        AV_DEST["ucp_ep_h dest[vci_src][vci_dst]"]
    end
    
    GLOBAL_CTXS --> CTX_WORKER
    GLOBAL_CTXS --> CTX_ADDR
    GLOBAL_CTXS --> CTX_LEN
    
    CTX_WORKER --> AV_DEST
```

Sources: [src/mpid/ch4/netmod/ucx/ucx_types.h:25-41](), [src/mpid/ch4/netmod/ucx/ucx_pre.h:113-115]()

The `MPIDI_UCX_global` structure maintains the UCX context and per-VCI worker information. Each VCI (Virtual Communication Interface) has its own UCX worker and address, enabling concurrent communication on different VCIs.

## Initialization and Lifecycle

### UCX Netmod Initialization Flow

```mermaid
sequenceDiagram
    participant CH4 as "CH4 Device"
    participant UCX_INIT as "MPIDI_UCX_init_local"
    participant UCX_LIB as "UCX Library"
    participant ADDR_EXCH as "Address Exchange"
    
    CH4->>UCX_INIT: Initialize netmod
    UCX_INIT->>UCX_LIB: ucp_init(&ucp_params, config, &context)
    UCX_INIT->>UCX_INIT: MPIDI_UCX_init_worker(vci=0)
    UCX_INIT->>UCX_LIB: ucp_worker_create(context, &worker_params, &worker)
    UCX_INIT->>UCX_LIB: ucp_worker_get_address(worker, &if_address)
    UCX_INIT->>UCX_LIB: ucp_worker_set_am_handler(worker, handler_id, callback)
    UCX_INIT->>ADDR_EXCH: Insert self address to AV
    UCX_INIT-->>CH4: Return tag_bits capability
```

Sources: [src/mpid/ch4/netmod/ucx/ucx_init.c:160-234](), [src/mpid/ch4/netmod/ucx/ucx_init.c:41-77]()

The initialization process creates a UCX context with features for tagged messaging, RMA, and active messaging. It sets up request callbacks and exchanges addresses with other processes for endpoint creation.

### UCX Configuration and Features

The UCX netmod initializes with specific features and configuration:

- **Tagged messaging** (`UCP_FEATURE_TAG`) for point-to-point communication
- **RMA operations** (`UCP_FEATURE_RMA`) for one-sided communication  
- **Active messaging** (`UCP_FEATURE_AM`) for low-level messaging
- **Multi-threading support** when `MPICH_IS_THREADED` is defined

Sources: [src/mpid/ch4/netmod/ucx/ucx_init.c:177-192]()

## Communication Operations

### Point-to-Point Communication

The UCX netmod implements MPI point-to-point operations through tagged messaging:

```mermaid
graph TD
    subgraph "Send Operations"
        ISEND["MPIDI_NM_mpi_isend"]
        UCX_SEND["MPIDI_UCX_send"]
        UCP_SEND["ucp_tag_send_nbx/ucp_tag_send_sync_nbx"]
    end
    
    subgraph "Receive Operations"  
        IRECV["MPIDI_NM_mpi_irecv"]
        UCX_RECV["MPIDI_UCX_recv"]
        UCP_RECV["ucp_tag_recv_nbx"]
    end
    
    subgraph "Datatype Handling"
        DT_CONTIG["Contiguous Data"]
        DT_NONCONTIG["Non-contiguous Data"]
        UCX_DT["UCX Datatype"]
        PACK_UNPACK["Pack/Unpack"]
        IOV["IOV handling"]
    end
    
    ISEND --> UCX_SEND
    UCX_SEND --> UCP_SEND
    
    IRECV --> UCX_RECV  
    UCX_RECV --> UCP_RECV
    
    UCX_SEND --> DT_CONTIG
    UCX_SEND --> DT_NONCONTIG
    UCX_RECV --> DT_CONTIG
    UCX_RECV --> DT_NONCONTIG
    
    DT_NONCONTIG --> UCX_DT
    DT_NONCONTIG --> PACK_UNPACK
    DT_NONCONTIG --> IOV
```

Sources: [src/mpid/ch4/netmod/ucx/ucx_send.h:131-170](), [src/mpid/ch4/netmod/ucx/ucx_recv.h:122-228]()

### UCX Tag Layout

The UCX netmod uses a 64-bit tag layout to encode MPI message information:

| Context ID (16 bits) | Source Rank (16 bits) | Protocol (1 bit) | Message Tag (31 bits) |

The tag construction and extraction functions handle this encoding:

- `MPIDI_UCX_init_tag()` - Creates UCX tag from MPI parameters
- `MPIDI_UCX_recv_tag()` - Creates receive tag with wildcards  
- `MPIDI_UCX_get_tag()` / `MPIDI_UCX_get_source()` - Extract MPI information

Sources: [src/mpid/ch4/netmod/ucx/ucx_impl.h:43-88](), [src/mpid/ch4/netmod/ucx/ucx_types.h:43-66]()

### Active Messaging

UCX active messaging provides low-level communication for MPICH's internal protocols:

```mermaid
graph TB
    subgraph "AM Send Path"
        AM_ISEND["MPIDI_NM_am_isend"]
        AM_HDR["ucx_hdr preparation"]
        UCP_AM_SEND["ucp_am_send_nbx"]
        AM_CALLBACK["MPIDI_UCX_am_isend_callback_nbx"]
    end
    
    subgraph "AM Receive Path"
        AM_HANDLER["MPIDI_UCX_am_nbx_handler"]
        AM_RECV["MPIDI_UCX_do_am_recv"]
        MPIDIG_CB["MPIDIG handler callback"]
    end
    
    subgraph "Data Handling"
        EAGER["Eager (inline data)"]
        RNDV["Rendezvous (large data)"]
        PACK["Data packing"]
    end
    
    AM_ISEND --> AM_HDR
    AM_HDR --> UCP_AM_SEND
    UCP_AM_SEND --> AM_CALLBACK
    
    UCP_AM_SEND -.-> AM_HANDLER
    AM_HANDLER --> AM_RECV
    AM_RECV --> MPIDIG_CB
    
    AM_ISEND --> EAGER
    AM_ISEND --> RNDV
    AM_HDR --> PACK
```

Sources: [src/mpid/ch4/netmod/ucx/ucx_am.h:11-163](), [src/mpid/ch4/netmod/ucx/ucx_impl.h:134-151]()

## RMA Operations

The UCX netmod implements one-sided RMA operations using UCX's native RMA capabilities for contiguous data and falls back to active messaging for complex cases.

### RMA Operation Flow

```mermaid
graph TD
    subgraph "RMA Interface"
        PUT["MPIDI_NM_mpi_put"]
        GET["MPIDI_NM_mpi_get"]
        RPUT["MPIDI_NM_mpi_rput"]
        RGET["MPIDI_NM_mpi_rget"]
    end
    
    subgraph "UCX RMA Implementation" 
        DO_PUT["MPIDI_UCX_do_put"]
        DO_GET["MPIDI_UCX_do_get"]
        CONTIG_PUT["MPIDI_UCX_contig_put"]
        CONTIG_GET["MPIDI_UCX_contig_get"]
        NONCONTIG_PUT["MPIDI_UCX_noncontig_put"]
    end
    
    subgraph "UCX Library Calls"
        UCP_PUT["ucp_put_nbi/ucp_put_nb"]
        UCP_GET["ucp_get_nbi/ucp_get_nb"]
        UCP_FLUSH["ucp_worker_flush_nb"]
    end
    
    subgraph "Fallback Path"
        MPIDIG_PUT["MPIDIG_mpi_put"]
        MPIDIG_GET["MPIDIG_mpi_get"]
    end
    
    PUT --> DO_PUT
    GET --> DO_GET
    RPUT --> DO_PUT
    RGET --> DO_GET
    
    DO_PUT --> CONTIG_PUT
    DO_PUT --> NONCONTIG_PUT
    DO_GET --> CONTIG_GET
    
    CONTIG_PUT --> UCP_PUT
    CONTIG_GET --> UCP_GET
    NONCONTIG_PUT --> UCP_PUT
    
    DO_PUT -.-> MPIDIG_PUT
    DO_GET -.-> MPIDIG_GET
    
    UCP_PUT --> UCP_FLUSH
    UCP_GET --> UCP_FLUSH
```

Sources: [src/mpid/ch4/netmod/ucx/ucx_rma.h:182-304](), [src/mpid/ch4/netmod/ucx/ucx_rma.h:27-128]()

### Window Memory Management

UCX windows use memory mapping and remote key exchange for efficient RMA:

```mermaid
graph LR
    subgraph "Window Creation"
        WIN_CREATE["Window Create/Allocate"]
        MEM_MAP["ucp_mem_map"]
        RKEY_PACK["ucp_rkey_pack"]
        ALLGATHER["Address/RKey Exchange"]
    end
    
    subgraph "Per-Target Info"
        WIN_INFO["MPIDI_UCX_win_info_t"]
        RKEY["ucp_rkey_h rkey"]
        ADDR["uint64_t addr"]
        DISP["uint32_t disp"]
    end
    
    subgraph "Synchronization"
        TARGET_SYNC["MPIDI_UCX_win_target_sync_t"]
        FLUSH_LOCAL["FLUSH_LOCAL flag"]
        FLUSH_REMOTE["FLUSH flag"]
    end
    
    WIN_CREATE --> MEM_MAP
    MEM_MAP --> RKEY_PACK
    RKEY_PACK --> ALLGATHER
    ALLGATHER --> WIN_INFO
    
    WIN_INFO --> RKEY
    WIN_INFO --> ADDR  
    WIN_INFO --> DISP
    
    WIN_INFO --> TARGET_SYNC
    TARGET_SYNC --> FLUSH_LOCAL
    TARGET_SYNC --> FLUSH_REMOTE
```

Sources: [src/mpid/ch4/netmod/ucx/ucx_win.c:14-177](), [src/mpid/ch4/netmod/ucx/ucx_pre.h:87-110]()

## Datatype and Memory Handling

The UCX netmod supports multiple strategies for handling non-contiguous datatypes:

| Strategy | Condition | Implementation |
|----------|-----------|----------------|
| Contiguous | `dt_contig == true` | Direct pointer to data |
| UCX Datatype | `MPIR_CVAR_UCX_DT_RECV == true` | UCX native datatype |
| IOV | High density, UCX 1.16+ | `ucp_dt_iov_t` array |
| Pack/Unpack | Default fallback | Temporary buffer |

The datatype strategy selection occurs in the receive path with different completion handlers for each approach.

Sources: [src/mpid/ch4/netmod/ucx/ucx_recv.h:167-212]()

## VCI and Threading Integration

The UCX netmod integrates with CH4's VCI system for concurrent communication:

- Each VCI maintains its own UCX worker and endpoints
- Thread-safe access controlled by `MPIDI_UCX_THREAD_CS_ENTER_VCI()`
- Endpoint selection uses `[vci_src][vci_dst]` matrix in address vector
- VCI-aware progress and completion handling

Sources: [src/mpid/ch4/netmod/ucx/ucx_impl.h:29-41](), [src/mpid/ch4/netmod/ucx/ucx_pre.h:114]()

## GPU and Device Memory Support

UCX netmod provides limited GPU memory support:

- GPU device memory detection using `MPIR_GPU_query_pointer_is_dev()`
- GPU RMA operations fall back to MPIDIG for device buffers
- Memory mapping disabled for CUDA device buffers due to UCX limitations

Sources: [src/mpid/ch4/netmod/ucx/ucx_win.c:53-57](), [src/mpid/ch4/netmod/ucx/ucx_rma.h:318-320]()

---

# Page: CH3 Device (Legacy)

# CH3 Device (Legacy)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mpid/ch3/channels/nemesis/src/ch3_rma_shm.c](src/mpid/ch3/channels/nemesis/src/ch3_rma_shm.c)
- [src/mpid/ch3/channels/nemesis/src/ch3_win_fns.c](src/mpid/ch3/channels/nemesis/src/ch3_win_fns.c)
- [src/mpid/ch3/include/mpid_rma_issue.h](src/mpid/ch3/include/mpid_rma_issue.h)
- [src/mpid/ch3/include/mpid_rma_oplist.h](src/mpid/ch3/include/mpid_rma_oplist.h)
- [src/mpid/ch3/include/mpid_rma_shm.h](src/mpid/ch3/include/mpid_rma_shm.h)
- [src/mpid/ch3/include/mpid_rma_types.h](src/mpid/ch3/include/mpid_rma_types.h)
- [src/mpid/ch3/include/mpidimpl.h](src/mpid/ch3/include/mpidimpl.h)
- [src/mpid/ch3/include/mpidpkt.h](src/mpid/ch3/include/mpidpkt.h)
- [src/mpid/ch3/include/mpidpre.h](src/mpid/ch3/include/mpidpre.h)
- [src/mpid/ch3/include/mpidrma.h](src/mpid/ch3/include/mpidrma.h)
- [src/mpid/ch3/src/ch3u_handle_recv_pkt.c](src/mpid/ch3/src/ch3u_handle_recv_pkt.c)
- [src/mpid/ch3/src/ch3u_handle_recv_req.c](src/mpid/ch3/src/ch3u_handle_recv_req.c)
- [src/mpid/ch3/src/ch3u_handle_send_req.c](src/mpid/ch3/src/ch3u_handle_send_req.c)
- [src/mpid/ch3/src/ch3u_request.c](src/mpid/ch3/src/ch3u_request.c)
- [src/mpid/ch3/src/ch3u_rma_ops.c](src/mpid/ch3/src/ch3u_rma_ops.c)
- [src/mpid/ch3/src/ch3u_rma_pkthandler.c](src/mpid/ch3/src/ch3u_rma_pkthandler.c)
- [src/mpid/ch3/src/ch3u_rma_progress.c](src/mpid/ch3/src/ch3u_rma_progress.c)
- [src/mpid/ch3/src/ch3u_rma_sync.c](src/mpid/ch3/src/ch3u_rma_sync.c)
- [src/mpid/ch3/src/ch3u_win_fns.c](src/mpid/ch3/src/ch3u_win_fns.c)
- [src/mpid/ch3/src/mpid_rma.c](src/mpid/ch3/src/mpid_rma.c)
- [src/mpid/ch3/src/mpidi_rma.c](src/mpid/ch3/src/mpidi_rma.c)

</details>



The CH3 Device is the legacy implementation of MPICH's Abstract Device Interface (ADI). CH3 provides a channel-based architecture with traditional communication patterns that has been extensively tested and deployed. While CH4 is now the default and recommended device for new deployments, CH3 remains supported for backward compatibility and specialized use cases. The CH3 architecture emphasizes explicit channel selection and provides well-defined separation between device-independent and channel-specific functionality.

## CH3 Architecture Overview

The CH3 device implements a strict layered architecture that separates channel-independent device logic from channel-specific communication implementations. This design allows different channels like Nemesis and Sock to provide the same `MPIDI_CH3_*` interface while implementing different underlying transport mechanisms.

### CH3 Device Architecture

```mermaid
flowchart TD
    subgraph "MPICH Core"
        MPID_API["MPID_* API Functions"]
    end

    subgraph "CH3 Device Layer" 
        CH3_INIT["MPIDI_CH3_Init"]
        CH3_PKT["MPIDI_CH3_Pkt_t"]
        CH3_PROGRESS["MPIDI_CH3_Progress"]
        CH3_ISEND["MPIDI_CH3_iSend/iSendv"]
        CH3_HANDLERS["MPIDI_CH3_PktHandler_Fcn"]
    end

    subgraph "Channel Interface"
        CH3_STARTMSG["MPIDI_CH3_iStartMsg"]
        CH3_ISTARTMSG["MPIDI_CH3_iStartMsgv"]
    end

    subgraph "Nemesis Channel"
        NEM_INIT["MPID_nem_init"]
        NEM_PROGRESS["MPID_nem_mpich_blocking_progress"]
        NEM_SEND["MPID_nem_mpich_send"]
        NEM_SHM["Nemesis SHM Queues"]
        NEM_NET["Nemesis Network Modules"]
    end

    subgraph "Socket Channel"
        SOCK_INIT["MPIDI_CH3_Sock_init"]
        SOCK_PROGRESS["MPIDI_CH3_Sock_progress"]
        SOCK_POST["MPIDI_CH3_Sock_post"]
    end

    MPID_API --> CH3_INIT
    MPID_API --> CH3_ISEND
    MPID_API --> CH3_PROGRESS

    CH3_ISEND --> CH3_STARTMSG
    CH3_PROGRESS --> CH3_HANDLERS
    CH3_HANDLERS --> CH3_PKT

    CH3_STARTMSG --> NEM_SEND
    CH3_STARTMSG --> SOCK_POST
    
    CH3_INIT --> NEM_INIT
    CH3_INIT --> SOCK_INIT
    
    CH3_PROGRESS --> NEM_PROGRESS
    CH3_PROGRESS --> SOCK_PROGRESS
```

Sources: [src/mpid/ch3/include/mpidimpl.h:1-50](), [src/mpid/ch3/include/mpidpre.h:54-55](), [src/mpid/ch3/channels/nemesis/include/mpid_nem_impl.h:1-50]()

## Core CH3 Data Structures

The CH3 device manages communication through several key data structures that represent process groups, virtual connections, and packet handling.

### Process Groups and Virtual Connections

```mermaid
classDiagram
    class MPIDI_PG_t {
        +MPIDI_VC* vct
        +int size  
        +void* id
        +int finalize
        +void* connData
        +getConnInfo_fn_ptr getConnInfo
        +connInfoToString_fn_ptr connInfoToString
        +int32_t channel_private[MPIDI_CH3_PG_SIZE]
    }

    class MPIDI_VC_t {
        +MPIDI_VC_State_t state
        +MPIDI_PG_t* pg
        +int pg_rank
        +MPIDI_CH3_PktHandler_Fcn* pkt_handler
        +MPIDI_CH3I_VC_t ch
    }

    class MPIDI_CH3_Pkt_t {
        +MPIDI_CH3_Pkt_type_t type
        +MPIDI_CH3_Pkt_send_t send
        +MPIDI_CH3_Pkt_put_t put
        +MPIDI_CH3_Pkt_get_t get
        +MPIDI_CH3_Pkt_lock_t lock
    }

    MPIDI_PG_t "1" --> "*" MPIDI_VC_t : vct[]
    MPIDI_VC_t --> MPIDI_CH3_Pkt_t : processes
```

The `MPIDI_PG_t` structure represents a process group with a vector connection table (`vct`) containing `MPIDI_VC_t` structures for each process. Each virtual connection tracks the communication state and provides packet handling through `MPIDI_CH3_PktHandler_Fcn` function pointers.

Sources: [src/mpid/ch3/include/mpidimpl.h:68-138](), [src/mpid/ch3/include/mpidpre.h:640-690](), [src/mpid/ch3/include/mpidpkt.h:67-122]()

### Request Management Architecture

```mermaid
flowchart TD
    subgraph "Request Creation"
        MPIDI_Request_create_sreq["MPIDI_Request_create_sreq"]
        MPIDI_Request_create_rreq["MPIDI_Request_create_rreq"]
    end

    subgraph "Request Processing"
        MPIDI_Request_t["MPIDI_Request_t"]
        OnDataAvail["req->dev.OnDataAvail"]
        OnFinal["req->dev.OnFinal"]
    end

    subgraph "Completion Handlers" 
        RecvComplete["MPIDI_CH3_ReqHandler_RecvComplete"]
        PutRecvComplete["MPIDI_CH3_ReqHandler_PutRecvComplete"]
        GetRespComplete["MPIDI_CH3_ReqHandler_GetRespComplete"]
    end

    MPIDI_Request_create_sreq --> MPIDI_Request_t
    MPIDI_Request_create_rreq --> MPIDI_Request_t
    
    MPIDI_Request_t --> OnDataAvail
    MPIDI_Request_t --> OnFinal
    
    OnDataAvail --> RecvComplete
    OnDataAvail --> PutRecvComplete
    OnDataAvail --> GetRespComplete
```

CH3 uses the `MPIDI_Request` structure embedded in `MPIR_Request` to track asynchronous operations. Request completion is handled through callback function pointers (`OnDataAvail`, `OnFinal`) that are set based on the operation type.

Sources: [src/mpid/ch3/include/mpidpre.h:375-500](), [src/mpid/ch3/include/mpidimpl.h:266-288](), [src/mpid/ch3/src/ch3u_handle_recv_req.c:9-75]()

## Packet Processing and Communication Flow

CH3 implements communication through a packet-based protocol where each packet type has a dedicated handler function.

### Packet Handler Dispatch

```mermaid
flowchart TD
    subgraph "Packet Reception"
        CH3_iStartMsg["MPIDI_CH3_iStartMsg"]
        CH3_Handle_recv_pkt["MPIDI_CH3U_Handle_recv_pkt"]
    end

    subgraph "Packet Type Dispatch"
        PKT_EAGER_SEND["MPIDI_CH3_PKT_EAGER_SEND"]
        PKT_PUT["MPIDI_CH3_PKT_PUT"]
        PKT_GET["MPIDI_CH3_PKT_GET"]
        PKT_ACCUMULATE["MPIDI_CH3_PKT_ACCUMULATE"]
        PKT_LOCK["MPIDI_CH3_PKT_LOCK"]
        PKT_UNLOCK["MPIDI_CH3_PKT_UNLOCK"]
    end

    subgraph "Packet Handlers"
        PktHandler_EagerSend["MPIDI_CH3_PktHandler_EagerSend"]
        PktHandler_Put["MPIDI_CH3_PktHandler_Put"]
        PktHandler_Get["MPIDI_CH3_PktHandler_Get"]
        PktHandler_Accumulate["MPIDI_CH3_PktHandler_Accumulate"]
        PktHandler_Lock["MPIDI_CH3_PktHandler_Lock"]
        PktHandler_Unlock["MPIDI_CH3_PktHandler_Unlock"]
    end

    CH3_iStartMsg --> CH3_Handle_recv_pkt
    CH3_Handle_recv_pkt --> PKT_EAGER_SEND
    CH3_Handle_recv_pkt --> PKT_PUT
    CH3_Handle_recv_pkt --> PKT_GET
    CH3_Handle_recv_pkt --> PKT_ACCUMULATE
    CH3_Handle_recv_pkt --> PKT_LOCK
    CH3_Handle_recv_pkt --> PKT_UNLOCK

    PKT_EAGER_SEND --> PktHandler_EagerSend
    PKT_PUT --> PktHandler_Put
    PKT_GET --> PktHandler_Get
    PKT_ACCUMULATE --> PktHandler_Accumulate
    PKT_LOCK --> PktHandler_Lock
    PKT_UNLOCK --> PktHandler_Unlock
```

The `MPIDI_CH3U_Handle_recv_pkt` function examines the `type` field in `MPIDI_CH3_Pkt_t` and dispatches to the appropriate packet handler. Each handler processes the packet data and may create requests for multi-part operations.

Sources: [src/mpid/ch3/src/ch3u_handle_recv_pkt.c:35-100](), [src/mpid/ch3/src/ch3u_rma_pkthandler.c:175-400](), [src/mpid/ch3/include/mpidpkt.h:67-122]()

## RMA Operations Overview

CH3 implements Remote Memory Access through window objects (`MPIR_Win`) that manage operation queues and synchronization state. The RMA implementation uses a target-centric approach where operations are organized by target rank.

### RMA Data Structures

```mermaid
classDiagram
    class MPIR_Win {
        +MPIDI_RMA_Slot_t* slots
        +int num_slots
        +enum access_state
        +enum exposure_state
        +int outstanding_acks
        +MPIDI_RMA_Op_t* op_pool_head
        +MPIDI_RMA_Target_t* target_pool_head
    }

    class MPIDI_RMA_Target_t {
        +int target_rank
        +enum access_state
        +MPIDI_RMA_Op_t* pending_net_ops_list_head
        +MPIDI_RMA_Op_t* pending_user_ops_list_head
        +MPIDI_RMA_Op_t* next_op_to_issue
        +int sync.sync_flag
        +int sync.outstanding_acks
    }

    class MPIDI_RMA_Op_t {
        +void* origin_addr
        +MPI_Aint origin_count
        +MPI_Datatype origin_datatype
        +int target_rank
        +MPIDI_CH3_Pkt_t pkt
        +MPIR_Request* single_req
        +int piggyback_lock_candidate
    }

    MPIR_Win "1" --> "*" MPIDI_RMA_Target_t : slots[]
    MPIDI_RMA_Target_t "1" --> "*" MPIDI_RMA_Op_t : pending operations
```

The window maintains slots that hash target ranks to `MPIDI_RMA_Target_t` structures. Each target maintains separate queues for user operations (not yet issued) and network operations (issued but not complete). The `MPIDI_RMA_Op_t` structure contains the packet to be sent and operation parameters.

Sources: [src/mpid/ch3/include/mpidpre.h:307-359](), [src/mpid/ch3/include/mpid_rma_types.h:35-90](), [src/mpid/ch3/include/mpid_rma_oplist.h:104-110]()

### Synchronization State Management

```mermaid
stateDiagram-v2
    [*] --> MPIDI_RMA_NONE
    
    MPIDI_RMA_NONE --> MPIDI_RMA_FENCE_ISSUED : MPID_Win_fence
    MPIDI_RMA_FENCE_ISSUED --> MPIDI_RMA_FENCE_GRANTED : barrier complete
    MPIDI_RMA_FENCE_GRANTED --> MPIDI_RMA_NONE : MPID_Win_fence
    
    MPIDI_RMA_NONE --> MPIDI_RMA_PSCW_ISSUED : MPID_Win_start  
    MPIDI_RMA_PSCW_ISSUED --> MPIDI_RMA_PSCW_GRANTED : posts received
    MPIDI_RMA_PSCW_GRANTED --> MPIDI_RMA_NONE : MPID_Win_complete
    
    MPIDI_RMA_NONE --> MPIDI_RMA_PER_TARGET : MPID_Win_lock
    MPIDI_RMA_PER_TARGET --> MPIDI_RMA_NONE : MPID_Win_unlock
    
    MPIDI_RMA_NONE --> MPIDI_RMA_LOCK_ALL_CALLED : MPID_Win_lock_all
    MPIDI_RMA_LOCK_ALL_CALLED --> MPIDI_RMA_LOCK_ALL_ISSUED : locks sent
    MPIDI_RMA_LOCK_ALL_ISSUED --> MPIDI_RMA_LOCK_ALL_GRANTED : locks granted
    MPIDI_RMA_LOCK_ALL_GRANTED --> MPIDI_RMA_NONE : MPID_Win_unlock_all
```

CH3 tracks window synchronization state using `enum MPIDI_RMA_states` in both `win_ptr->states.access_state` and `win_ptr->states.exposure_state`. This determines when operations can be issued and what synchronization protocol is active.

Sources: [src/mpid/ch3/include/mpidpre.h:249-266](), [src/mpid/ch3/src/ch3u_rma_sync.c:454-651]()

## Progress Engine and Operation Issuing

CH3 uses a progress-driven approach where operations advance through well-defined states. The progress engine checks for operations that can be issued and completed.

### Progress Integration

```mermaid
flowchart TD
    subgraph "Progress Entry Points"
        MPID_Progress_test["MPID_Progress_test"]
        MPID_Progress_wait["MPID_Progress_wait"]
        wait_progress_engine["wait_progress_engine"]
    end

    subgraph "CH3 Progress Functions"
        MPIDI_CH3_Progress["MPIDI_CH3_Progress"]
        MPIDI_CH3I_RMA_Make_progress_global["MPIDI_CH3I_RMA_Make_progress_global"]
    end

    subgraph "RMA Progress"
        MPIDI_CH3I_RMA_Make_progress_win["MPIDI_CH3I_RMA_Make_progress_win"]
        MPIDI_CH3I_RMA_Make_progress_target["MPIDI_CH3I_RMA_Make_progress_target"]
        check_and_switch_target_state["check_and_switch_target_state"]
        issue_ops_target["issue_ops_target"]
    end

    MPID_Progress_test --> MPIDI_CH3_Progress
    MPID_Progress_wait --> MPIDI_CH3_Progress
    wait_progress_engine --> MPIDI_CH3_Progress

    MPIDI_CH3_Progress --> MPIDI_CH3I_RMA_Make_progress_global
    MPIDI_CH3I_RMA_Make_progress_global --> MPIDI_CH3I_RMA_Make_progress_win
    MPIDI_CH3I_RMA_Make_progress_win --> MPIDI_CH3I_RMA_Make_progress_target
    MPIDI_CH3I_RMA_Make_progress_target --> check_and_switch_target_state
    MPIDI_CH3I_RMA_Make_progress_target --> issue_ops_target
```

The `MPIDI_CH3I_RMA_Make_progress_global` function is registered as a progress hook and iterates through active windows. For each window, it calls `MPIDI_CH3I_RMA_Make_progress_target` to advance operations on each target.

Sources: [src/mpid/ch3/src/ch3u_rma_progress.c:47-200](), [src/mpid/ch3/src/mpid_rma.c:318-325](), [src/mpid/ch3/include/mpid_rma_oplist.h:12-16]()

## Channel Architecture Overview

CH3 supports multiple channel implementations that provide the same device interface but different underlying transport mechanisms. Channels implement functions like `MPIDI_CH3_iStartMsg` and progress functions.

### Channel Function Tables

```mermaid
flowchart TD
    subgraph "Channel Interface"
        CH3_iStartMsg["MPIDI_CH3_iStartMsg(vc, pkt, pkt_sz, req)"]
        CH3_iStartMsgv["MPIDI_CH3_iStartMsgv(vc, iov, n_iov, req)"]
        CH3_Progress["MPIDI_CH3_Progress(state, is_blocking)"]
    end

    subgraph "Nemesis Implementation"
        MPID_nem_send_iov["MPID_nem_send_iov"]
        MPID_nem_mpich_send["MPID_nem_mpich_send"]
        MPID_nem_mpich_blocking_progress["MPID_nem_mpich_blocking_progress"]
        MPID_nem_mpich_test["MPID_nem_mpich_test"]
    end

    subgraph "Socket Implementation" 
        MPIDI_CH3_Sock_post["MPIDI_CH3_Sock_post_write"]
        MPIDI_CH3_Sock_progress["MPIDI_CH3_Sock_progress"]
    end

    CH3_iStartMsg --> MPID_nem_mpich_send
    CH3_iStartMsg --> MPIDI_CH3_Sock_post
    
    CH3_iStartMsgv --> MPID_nem_send_iov
    CH3_iStartMsgv --> MPIDI_CH3_Sock_post

    CH3_Progress --> MPID_nem_mpich_blocking_progress
    CH3_Progress --> MPID_nem_mpich_test
    CH3_Progress --> MPIDI_CH3_Sock_progress
```

Channels provide transport-specific implementations of core CH3 functions. The Nemesis channel supports both shared memory and network modules, while the Sock channel provides TCP-only communication. Channel selection happens at configure time with `--with-device=ch3:nemesis` or `--with-device=ch3:sock`.

Sources: [src/mpid/ch3/channels/nemesis/include/mpid_nem_impl.h:200-250](), [src/mpid/ch3/channels/sock/include/mpidi_ch3_impl.h:1-50](), [src/mpid/ch3/channels/nemesis/src/ch3_win_fns.c:30-65]()

## Window Management and Function Tables

CH3 implements window operations through function tables that can be overridden by channels to provide optimized implementations.

### Window Function Dispatch

```mermaid
flowchart TD
    subgraph "MPI Window API"
        MPID_Win_create["MPID_Win_create"]
        MPID_Win_allocate["MPID_Win_allocate"]
        MPID_Win_allocate_shared["MPID_Win_allocate_shared"]
        MPID_Win_free["MPID_Win_free"]
    end

    subgraph "CH3 Window Functions"
        MPIDI_CH3U_Win_fns["MPIDI_CH3U_Win_fns_t"]
        win_init["win_init(size, disp_unit, ...)"]
        MPIDI_CH3U_Win_gather_info["MPIDI_CH3U_Win_gather_info"]
        MPIDI_CH3U_Win_shared_query["MPIDI_CH3U_Win_shared_query"]
    end

    subgraph "Channel Overrides"
        MPIDI_CH3I_Win_allocate_shm["MPIDI_CH3I_Win_allocate_shm"]
        MPIDI_CH3I_Win_detect_shm["MPIDI_CH3I_Win_detect_shm"]
        MPIDI_CH3_SHM_Win_shared_query["MPIDI_CH3_SHM_Win_shared_query"]
    end

    MPID_Win_create --> win_init
    MPID_Win_allocate --> win_init
    MPID_Win_allocate_shared --> win_init

    win_init --> MPIDI_CH3U_Win_fns
    MPIDI_CH3U_Win_fns --> MPIDI_CH3U_Win_gather_info
    MPIDI_CH3U_Win_fns --> MPIDI_CH3U_Win_shared_query

    MPIDI_CH3U_Win_fns --> MPIDI_CH3I_Win_allocate_shm
    MPIDI_CH3U_Win_fns --> MPIDI_CH3I_Win_detect_shm
    MPIDI_CH3U_Win_shared_query --> MPIDI_CH3_SHM_Win_shared_query
```

The `MPIDI_CH3U_Win_fns_t` structure contains function pointers that channels can override. For example, Nemesis provides `MPIDI_CH3I_Win_allocate_shm` to create shared memory windows efficiently.

Sources: [src/mpid/ch3/src/ch3u_win_fns.c:12-28](), [src/mpid/ch3/channels/nemesis/src/ch3_win_fns.c:30-46](), [src/mpid/ch3/src/mpid_rma.c:198-340]()

## Configuration and Build Integration

CH3 device and channel selection occurs at configure time through device-specific configuration scripts and makefiles.

### Configuration Variables

Key configuration variables that control CH3 behavior:

| CVAR | Default | Description |
|------|---------|-------------|
| `MPIR_CVAR_CH3_RMA_OP_WIN_POOL_SIZE` | 256 | Window-private RMA operation pool size |
| `MPIR_CVAR_CH3_RMA_TARGET_WIN_POOL_SIZE` | 256 | Window-private target pool size |
| `MPIR_CVAR_CH3_RMA_SLOTS_SIZE` | 262144 | Number of RMA slots per window |
| `MPIR_CVAR_CH3_RMA_ACTIVE_REQ_THRESHOLD` | 65536 | Threshold for blocking progress |
| `MPIR_CVAR_CH3_RMA_OP_PIGGYBACK_LOCK_DATA_SIZE` | 65536 | Data size threshold for lock piggybacking |

These control memory allocation, performance tuning, and optimization thresholds within the CH3 RMA implementation.

Sources: [src/mpid/ch3/src/mpidi_rma.c:17-80](), [src/mpid/ch3/src/ch3u_rma_ops.c:11-34](), [src/mpid/ch3/src/ch3u_rma_progress.c:11-44]()

## Summary

The CH3 Device is a mature, feature-rich implementation of the Abstract Device Interface in MPICH. It provides:

- Channel-based communication architecture
- Support for various communication media (TCP/IP, shared memory)
- Comprehensive RMA implementation with active and passive synchronization
- Efficient request and packet processing
- Integration with the MPICH progress engine

While the newer CH4 device is now recommended for new deployments, CH3 remains a stable and well-tested foundation for MPI applications.

---

# Page: RMA Operations in CH3

# RMA Operations in CH3

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mpid/ch3/channels/nemesis/src/ch3_rma_shm.c](src/mpid/ch3/channels/nemesis/src/ch3_rma_shm.c)
- [src/mpid/ch3/channels/nemesis/src/ch3_win_fns.c](src/mpid/ch3/channels/nemesis/src/ch3_win_fns.c)
- [src/mpid/ch3/include/mpid_rma_issue.h](src/mpid/ch3/include/mpid_rma_issue.h)
- [src/mpid/ch3/include/mpid_rma_oplist.h](src/mpid/ch3/include/mpid_rma_oplist.h)
- [src/mpid/ch3/include/mpid_rma_shm.h](src/mpid/ch3/include/mpid_rma_shm.h)
- [src/mpid/ch3/include/mpid_rma_types.h](src/mpid/ch3/include/mpid_rma_types.h)
- [src/mpid/ch3/include/mpidimpl.h](src/mpid/ch3/include/mpidimpl.h)
- [src/mpid/ch3/include/mpidpkt.h](src/mpid/ch3/include/mpidpkt.h)
- [src/mpid/ch3/include/mpidpre.h](src/mpid/ch3/include/mpidpre.h)
- [src/mpid/ch3/include/mpidrma.h](src/mpid/ch3/include/mpidrma.h)
- [src/mpid/ch3/src/ch3u_handle_recv_pkt.c](src/mpid/ch3/src/ch3u_handle_recv_pkt.c)
- [src/mpid/ch3/src/ch3u_handle_recv_req.c](src/mpid/ch3/src/ch3u_handle_recv_req.c)
- [src/mpid/ch3/src/ch3u_handle_send_req.c](src/mpid/ch3/src/ch3u_handle_send_req.c)
- [src/mpid/ch3/src/ch3u_request.c](src/mpid/ch3/src/ch3u_request.c)
- [src/mpid/ch3/src/ch3u_rma_ops.c](src/mpid/ch3/src/ch3u_rma_ops.c)
- [src/mpid/ch3/src/ch3u_rma_pkthandler.c](src/mpid/ch3/src/ch3u_rma_pkthandler.c)
- [src/mpid/ch3/src/ch3u_rma_progress.c](src/mpid/ch3/src/ch3u_rma_progress.c)
- [src/mpid/ch3/src/ch3u_rma_sync.c](src/mpid/ch3/src/ch3u_rma_sync.c)
- [src/mpid/ch3/src/ch3u_win_fns.c](src/mpid/ch3/src/ch3u_win_fns.c)
- [src/mpid/ch3/src/mpid_rma.c](src/mpid/ch3/src/mpid_rma.c)
- [src/mpid/ch3/src/mpidi_rma.c](src/mpid/ch3/src/mpidi_rma.c)

</details>



## Purpose and Scope

This document covers the Remote Memory Access (RMA) implementation in the CH3 device layer of MPICH. CH3 represents the legacy device architecture that provides RMA functionality through a packet-based communication model with explicit synchronization protocols. This includes window management, synchronization operations (fence, active target, passive target), RMA operations (put, get, accumulate variants), and progress management.

For information about the modern RMA implementation, see [CH4 Device (Modern)](#3.1). For general MPI window and RMA concepts at the API level, see [Core MPI Implementation](#2).

## Overview

The CH3 RMA implementation provides a complete MPI-3 RMA interface through a layered architecture that handles window creation, operation queueing, synchronization protocols, and packet-based communication. The implementation supports both shared memory optimizations for intra-node communication and network-based communication for inter-node operations.

```mermaid
graph TB
    subgraph "MPI RMA API Layer"
        API["MPI_Win_create/allocate<br/>MPI_Put/Get/Accumulate<br/>MPI_Win_fence/lock/unlock"]
    end
    
    subgraph "CH3 RMA Core"
        WIN_MGR["Window Management<br/>MPIR_Win objects<br/>MPIDI_Win_basic_info_t"]
        OP_MGR["Operation Management<br/>MPIDI_RMA_Op_t<br/>MPIDI_RMA_Target_t"]
        SYNC_MGR["Synchronization<br/>MPID_Win_fence<br/>MPID_Win_lock/unlock"]
    end
    
    subgraph "Operation Implementation"
        PUT["MPIDI_CH3I_Put<br/>PUT packets"]
        GET["MPIDI_CH3I_Get<br/>GET packets"]
        ACC["MPIDI_CH3I_Accumulate<br/>ACCUMULATE packets"]
        CAS["Compare and Swap<br/>CAS packets"]
        FOP["Fetch and Op<br/>FOP packets"]
    end
    
    subgraph "Communication Layer"
        PKT_HANDLER["Packet Handlers<br/>MPIDI_CH3_PktHandler_*"]
        PROGRESS["Progress Engine<br/>MPIDI_CH3I_RMA_Make_progress"]
        CH3_COMM["CH3 Communication<br/>MPIDI_CH3_iStartMsg"]
    end
    
    subgraph "Optimizations"
        SHM_OPS["Shared Memory<br/>MPIDI_CH3I_Shm_*_op"]
        IMMED["Immediate Operations<br/>MPIDI_RMA_IMMED_BYTES"]
    end
    
    API --> WIN_MGR
    API --> OP_MGR
    API --> SYNC_MGR
    
    OP_MGR --> PUT
    OP_MGR --> GET
    OP_MGR --> ACC
    OP_MGR --> CAS
    OP_MGR --> FOP
    
    PUT --> PKT_HANDLER
    GET --> PKT_HANDLER
    ACC --> PKT_HANDLER
    
    PKT_HANDLER --> PROGRESS
    PROGRESS --> CH3_COMM
    
    OP_MGR --> SHM_OPS
    OP_MGR --> IMMED
```

**Sources:** [src/mpid/ch3/src/ch3u_rma_sync.c:1-651](), [src/mpid/ch3/src/ch3u_rma_ops.c:36-194](), [src/mpid/ch3/include/mpidrma.h:1-100]()

## Window Management

CH3 maintains window state through `MPIR_Win` objects that contain device-specific extensions for RMA tracking. Each window includes operation pools, target tracking, and synchronization state management.

### Window Creation and Initialization

```mermaid
graph TB
    CREATE["MPID_Win_create"]
    INIT["win_init"]
    GATHER["MPIDI_CH3U_Win_gather_info"]
    
    subgraph "Window State Initialization"
        POOLS["Operation Pools<br/>op_pool_start<br/>target_pool_start"]
        SLOTS["Target Slots<br/>slots[num_slots]<br/>MPIDI_RMA_Slot_t"]
        SYNC_STATE["Sync State<br/>access_state<br/>exposure_state"]
        COUNTERS["Counters<br/>at_completion_counter<br/>outstanding_locks"]
    end
    
    subgraph "Basic Info Table"
        TABLE["basic_info_table[]<br/>MPIDI_Win_basic_info_t"]
        BASE_ADDR["base_addr"]
        WIN_HANDLE["win_handle"]
        DISP_UNIT["disp_unit"]
    end
    
    CREATE --> INIT
    INIT --> POOLS
    INIT --> SLOTS
    INIT --> SYNC_STATE
    INIT --> COUNTERS
    INIT --> GATHER
    GATHER --> TABLE
    TABLE --> BASE_ADDR
    TABLE --> WIN_HANDLE
    TABLE --> DISP_UNIT
```

The window initialization process creates operation pools for managing pending RMA operations and establishes a slot-based target tracking system for efficient access to target-specific state.

**Sources:** [src/mpid/ch3/src/mpid_rma.c:198-340](), [src/mpid/ch3/src/ch3u_win_fns.c:31-69](), [src/mpid/ch3/include/mpidpre.h:314-359]()

### RMA State Management

CH3 tracks RMA access and exposure states through enumerated state machines:

| Access State | Description | Synchronization Model |
|--------------|-------------|----------------------|
| `MPIDI_RMA_NONE` | No active access epoch | - |
| `MPIDI_RMA_FENCE_ISSUED` | Fence started, barrier in progress | Fence |
| `MPIDI_RMA_FENCE_GRANTED` | Fence completed, operations allowed | Fence |
| `MPIDI_RMA_PSCW_ISSUED` | Start called, waiting for targets | Active Target |
| `MPIDI_RMA_PSCW_GRANTED` | Start completed | Active Target |
| `MPIDI_RMA_PER_TARGET` | Per-target lock mode | Passive Target |
| `MPIDI_RMA_LOCK_ALL_GRANTED` | Lock_all completed | Passive Target |

**Sources:** [src/mpid/ch3/include/mpidpre.h:249-266](), [src/mpid/ch3/src/ch3u_rma_sync.c:454-651]()

## Synchronization Models

CH3 implements three MPI RMA synchronization models with distinct protocols and state management.

### Fence Synchronization

The fence implementation provides collective synchronization with two algorithmic variants:

```mermaid
graph TB
    FENCE_START["MPI_Win_fence"]
    
    subgraph "Algorithm Selection"
        SIZE_CHECK{"comm_size >= MPIR_CVAR_CH3_RMA_SCALABLE_FENCE_PROCESS_NUM?"}
        BASIC["Basic Algorithm<br/>Reduce-scatter"]
        SCALABLE["Scalable Algorithm<br/>Flush + Barrier"]
    end
    
    subgraph "Basic Algorithm Flow"
        MARK_TARGETS["Mark RMA targets<br/>rma_target_marks[]"]
        REDUCE_SCATTER["MPIR_Reduce_scatter_block"]
        UPDATE_COUNTER["at_completion_counter"]
        FLUSH_LOCAL["flush_local_all"]
        WAIT_COMPLETION["Wait completion<br/>at_completion_counter == 0"]
    end
    
    subgraph "Scalable Algorithm Flow"
        FLUSH_ALL["flush_all"]
        WAIT_ACKS["Wait outstanding ACKs"]
        BARRIER["MPIR_Barrier"]
    end
    
    FENCE_START --> SIZE_CHECK
    SIZE_CHECK -->|Yes| SCALABLE
    SIZE_CHECK -->|No| BASIC
    
    BASIC --> MARK_TARGETS
    MARK_TARGETS --> REDUCE_SCATTER
    REDUCE_SCATTER --> UPDATE_COUNTER
    UPDATE_COUNTER --> FLUSH_LOCAL
    FLUSH_LOCAL --> WAIT_COMPLETION
    
    SCALABLE --> FLUSH_ALL
    FLUSH_ALL --> WAIT_ACKS
    WAIT_ACKS --> BARRIER
```

**Sources:** [src/mpid/ch3/src/ch3u_rma_sync.c:454-651](), [src/mpid/ch3/src/ch3u_rma_sync.c:327-412]()

### Active Target Synchronization (PSCW)

Post-Start-Complete-Wait synchronization uses group-based coordination:

```mermaid
sequenceDiagram
    participant Origin as "Origin Process"
    participant Target as "Target Process"
    
    Note over Target: MPI_Win_post
    Target->>Origin: POST notification
    Note over Origin: MPI_Win_start
    Origin->>Origin: Wait for POST notifications
    
    Note over Origin: RMA Operations
    Origin->>Target: PUT/GET/ACCUMULATE
    
    Note over Origin: MPI_Win_complete
    Origin->>Target: Completion notification
    Note over Target: MPI_Win_wait
    Target->>Target: Wait for completion
```

The implementation handles process group validation and manages completion counters across the group.

**Sources:** [src/mpid/ch3/src/ch3u_rma_sync.c:654-1028]()

### Passive Target Synchronization

Lock-based synchronization supports both exclusive and shared locking with request queuing:

```mermaid
graph TB
    subgraph "Lock Request Processing"
        LOCK_REQ["Lock Request<br/>MPIDI_CH3_PKT_LOCK"]
        CHECK_AVAIL{"Lock Available?"}
        GRANT["Grant Lock<br/>MPIDI_CH3_PKT_LOCK_ACK"]
        QUEUE["Queue Request<br/>target_lock_queue_head"]
    end
    
    subgraph "Lock Types"
        EXCLUSIVE["MPI_LOCK_EXCLUSIVE<br/>current_lock_type"]
        SHARED["MPI_LOCK_SHARED<br/>shared_lock_ref_cnt"]
    end
    
    subgraph "Operation Queuing"
        OP_QUEUE["enqueue_lock_origin<br/>MPIDI_RMA_Target_lock_entry_t"]
        DATA_BUFFER["Lock Data Buffer<br/>current_target_lock_data_bytes"]
    end
    
    LOCK_REQ --> CHECK_AVAIL
    CHECK_AVAIL -->|Yes| GRANT
    CHECK_AVAIL -->|No| QUEUE
    QUEUE --> OP_QUEUE
    OP_QUEUE --> DATA_BUFFER
    
    CHECK_AVAIL --> EXCLUSIVE
    CHECK_AVAIL --> SHARED
```

**Sources:** [src/mpid/ch3/src/ch3u_rma_sync.c:1031-1800](), [src/mpid/ch3/include/mpidrma.h:271-486]()

## RMA Operations

CH3 implements the core RMA operations through a packet-based protocol with optimizations for small data and shared memory communication.

### Operation Dispatch and Optimization

```mermaid
graph TB
    subgraph "Operation Entry Points"
        PUT["MPIDI_CH3I_Put"]
        GET["MPIDI_CH3I_Get"]
        ACC["MPIDI_CH3I_Accumulate"]
        GACC["MPIDI_CH3I_Get_accumulate"]
        CAS["MPIDI_CH3I_Compare_and_swap"]
        FOP["MPIDI_CH3I_Fetch_and_op"]
    end
    
    subgraph "Optimization Checks"
        LOCAL_CHECK{"target_rank == rank<br/>|| SHM same node?"}
        SIZE_CHECK{"data_sz <= MPIDI_RMA_IMMED_BYTES?"}
        CONTIG_CHECK{"Both datatypes<br/>contiguous & predefined?"}
    end
    
    subgraph "Execution Paths"
        SHM_PATH["MPIDI_CH3I_Shm_*_op<br/>Direct memory access"]
        IMMED_PATH["Immediate packet<br/>Data in packet header"]
        STANDARD_PATH["Standard packet<br/>Separate data transfer"]
    end
    
    PUT --> LOCAL_CHECK
    GET --> LOCAL_CHECK
    ACC --> LOCAL_CHECK
    
    LOCAL_CHECK -->|Yes| SHM_PATH
    LOCAL_CHECK -->|No| SIZE_CHECK
    SIZE_CHECK -->|Yes| CONTIG_CHECK
    CONTIG_CHECK -->|Yes| IMMED_PATH
    SIZE_CHECK -->|No| STANDARD_PATH
    CONTIG_CHECK -->|No| STANDARD_PATH
```

**Sources:** [src/mpid/ch3/src/ch3u_rma_ops.c:36-194](), [src/mpid/ch3/src/ch3u_rma_ops.c:196-347](), [src/mpid/ch3/src/ch3u_rma_ops.c:350-500]()

### Packet Types and Structure

CH3 defines specific packet types for each RMA operation:

| Packet Type | Purpose | Key Fields |
|-------------|---------|------------|
| `MPIDI_CH3_PKT_PUT` | Standard put operation | `addr`, `count`, `datatype`, `target_win_handle` |
| `MPIDI_CH3_PKT_PUT_IMMED` | Small put with inline data | Same as PUT + `info.data[MPIDI_RMA_IMMED_BYTES]` |
| `MPIDI_CH3_PKT_GET` | Get operation | `addr`, `count`, `datatype`, response flags |
| `MPIDI_CH3_PKT_ACCUMULATE` | Accumulate operation | Target info + `op` field |
| `MPIDI_CH3_PKT_GET_ACCUM` | Get-accumulate operation | Combined get/accumulate fields |
| `MPIDI_CH3_PKT_CAS_IMMED` | Compare-and-swap | `addr`, `datatype`, compare/swap data |
| `MPIDI_CH3_PKT_FOP_IMMED` | Fetch-and-op | `addr`, `datatype`, `op`, operand data |

**Sources:** [src/mpid/ch3/include/mpidpkt.h:67-142](), [src/mpid/ch3/include/mpidpkt.h:377-500]()

### Operation Queueing and Progress

RMA operations are queued when they cannot be immediately issued due to synchronization constraints:

```mermaid
graph TB
    subgraph "Operation Lifecycle"
        CREATE_OP["MPIDI_CH3I_Win_get_op<br/>Allocate MPIDI_RMA_Op_t"]
        SETUP_PKT["Setup packet fields<br/>target address, datatypes"]
        ENQUEUE["MPIDI_CH3I_Win_enqueue_op<br/>Add to target queue"]
        PROGRESS["MPIDI_CH3I_RMA_Make_progress_target"]
    end
    
    subgraph "Target State Management"
        TARGET["MPIDI_RMA_Target_t"]
        PENDING_USER["pending_user_ops_list_head"]
        PENDING_NET["pending_net_ops_list_head"]
        SYNC_FLAG["sync.sync_flag"]
    end
    
    subgraph "Progress Conditions"
        SYNC_EVENT{"Sync event?<br/>(flush, unlock, etc.)"}
        MOVE_OPS["Move ops from user<br/>to network queue"]
        ISSUE_OPS["Issue operations<br/>to network"]
    end
    
    CREATE_OP --> SETUP_PKT
    SETUP_PKT --> ENQUEUE
    ENQUEUE --> TARGET
    TARGET --> PENDING_USER
    PROGRESS --> SYNC_EVENT
    SYNC_EVENT -->|Yes| MOVE_OPS
    MOVE_OPS --> PENDING_NET
    MOVE_OPS --> ISSUE_OPS
```

**Sources:** [src/mpid/ch3/include/mpid_rma_oplist.h:111-150](), [src/mpid/ch3/src/ch3u_rma_progress.c:47-200]()

## Packet Handling and Communication

The CH3 RMA implementation uses a comprehensive packet handling system to process incoming RMA requests and responses.

### Packet Handler Registration

```mermaid
graph TB
    subgraph "Packet Handler Table"
        HANDLER_TABLE["MPIDI_CH3_PktHandler_Fcn"]
        PUT_HANDLER["MPIDI_CH3_PktHandler_Put"]
        GET_HANDLER["MPIDI_CH3_PktHandler_Get"]
        ACC_HANDLER["MPIDI_CH3_PktHandler_Accumulate"]
        LOCK_HANDLER["MPIDI_CH3_PktHandler_Lock"]
        RESP_HANDLERS["Response Handlers<br/>*_Resp"]
    end
    
    subgraph "Handler Functions"
        VALIDATE["Validate packet<br/>Check window state"]
        PROCESS_DATA["Process data<br/>Local operations"]
        SEND_RESPONSE["Send response<br/>For GET-like ops"]
        UPDATE_STATE["Update completion<br/>counters & state"]
    end
    
    HANDLER_TABLE --> PUT_HANDLER
    HANDLER_TABLE --> GET_HANDLER
    HANDLER_TABLE --> ACC_HANDLER
    HANDLER_TABLE --> LOCK_HANDLER
    HANDLER_TABLE --> RESP_HANDLERS
    
    PUT_HANDLER --> VALIDATE
    GET_HANDLER --> VALIDATE
    ACC_HANDLER --> VALIDATE
    
    VALIDATE --> PROCESS_DATA
    PROCESS_DATA --> SEND_RESPONSE
    SEND_RESPONSE --> UPDATE_STATE
```

**Sources:** [src/mpid/ch3/src/ch3u_rma_pkthandler.c:200-1000](), [src/mpid/ch3/src/ch3u_handle_recv_pkt.c:1-500]()

### Request Completion Handlers

CH3 uses specialized request completion handlers for different types of RMA operations:

| Handler Function | Purpose | Completion Actions |
|------------------|---------|-------------------|
| `MPIDI_CH3_ReqHandler_PutRecvComplete` | PUT operation completion | Mark complete, call `finish_op_on_target` |
| `MPIDI_CH3_ReqHandler_AccumRecvComplete` | ACCUMULATE completion | Perform accumulate, free temp buffer |
| `MPIDI_CH3_ReqHandler_GaccumRecvComplete` | GET_ACCUMULATE completion | Copy data, accumulate, send response |
| `MPIDI_CH3_ReqHandler_FOPRecvComplete` | FETCH_AND_OP completion | Perform operation, send response |

**Sources:** [src/mpid/ch3/src/ch3u_handle_recv_req.c:76-217](), [src/mpid/ch3/src/ch3u_handle_recv_req.c:376-500]()

## Progress Management and Completion

CH3 implements a sophisticated progress system that manages operation completion across multiple targets and synchronization contexts.

### Progress Engine Architecture

```mermaid
graph TB
    subgraph "Global Progress"
        GLOBAL_HOOK["MPIDI_CH3I_RMA_Make_progress_global<br/>Progress hook in MPIR_Progress"]
        WIN_PROGRESS["MPIDI_CH3I_RMA_Make_progress_win"]
        TARGET_PROGRESS["MPIDI_CH3I_RMA_Make_progress_target"]
    end
    
    subgraph "Window Lists"
        ACTIVE_LIST["MPIDI_RMA_Win_active_list_head<br/>Windows with pending ops"]
        INACTIVE_LIST["MPIDI_RMA_Win_inactive_list_head<br/>Idle windows"]
    end
    
    subgraph "Operation Issuing"
        ISSUE_WIN["issue_ops_win"]
        ISSUE_TARGET["issue_ops_target"]
        STATE_CHECK["check_and_switch_target_state"]
    end
    
    subgraph "Completion Tracking"
        LOCAL_COMPLETE["Local completion<br/>Data sent"]
        REMOTE_COMPLETE["Remote completion<br/>Operation finished at target"]
        CLEANUP["MPIDI_CH3I_RMA_Cleanup_*"]
    end
    
    GLOBAL_HOOK --> ACTIVE_LIST
    ACTIVE_LIST --> WIN_PROGRESS
    WIN_PROGRESS --> TARGET_PROGRESS
    TARGET_PROGRESS --> STATE_CHECK
    STATE_CHECK --> ISSUE_TARGET
    ISSUE_TARGET --> LOCAL_COMPLETE
    LOCAL_COMPLETE --> REMOTE_COMPLETE
    REMOTE_COMPLETE --> CLEANUP
```

**Sources:** [src/mpid/ch3/src/ch3u_rma_progress.c:200-400](), [src/mpid/ch3/include/mpid_rma_oplist.h:22-102]()

### Completion Detection

The completion detection system tracks operations at multiple levels:

```mermaid
graph TB
    subgraph "Completion Levels"
        OP_LEVEL["Operation Level<br/>Individual RMA op"]
        TARGET_LEVEL["Target Level<br/>All ops to one target"]
        WIN_LEVEL["Window Level<br/>All ops on window"]
    end
    
    subgraph "Completion Types"
        LOCAL["Local Completion<br/>Data transferred from origin"]
        REMOTE["Remote Completion<br/>Operation applied at target"]
    end
    
    subgraph "Tracking Mechanisms"
        COUNTERS["Completion Counters<br/>at_completion_counter"]
        FLAGS["Sync Flags<br/>sync.sync_flag"]
        ACKS["Outstanding ACKs<br/>outstanding_acks"]
        NET_OPS["Pending Network Ops<br/>pending_net_ops_list_head"]
    end
    
    OP_LEVEL --> LOCAL
    OP_LEVEL --> REMOTE
    TARGET_LEVEL --> COUNTERS
    TARGET_LEVEL --> FLAGS
    WIN_LEVEL --> ACKS
    WIN_LEVEL --> NET_OPS
    
    LOCAL --> COUNTERS
    REMOTE --> ACKS
```

**Sources:** [src/mpid/ch3/include/mpid_rma_oplist.h:22-102](), [src/mpid/ch3/src/ch3u_rma_progress.c:400-600]()

## Shared Memory Optimizations

CH3 provides significant optimizations for RMA operations when both origin and target processes are located on the same node and share memory.

### SHM Operation Path

```mermaid
graph TB
    subgraph "SHM Detection"
        NODE_CHECK["orig_vc->node_id ==<br/>target_vc->node_id"]
        SHM_ALLOCATED["win_ptr->shm_allocated == TRUE"]
        FLAVOR_CHECK["create_flavor !=<br/>MPI_WIN_FLAVOR_SHARED"]
    end
    
    subgraph "SHM Operations"
        SHM_PUT["MPIDI_CH3I_Shm_put_op"]
        SHM_GET["MPIDI_CH3I_Shm_get_op"]
        SHM_ACC["MPIDI_CH3I_Shm_acc_op"]
        SHM_GACC["MPIDI_CH3I_Shm_gacc_op"]
    end
    
    subgraph "Direct Memory Access"
        ADDR_CALC["Calculate target address<br/>shm_base_addrs[target_rank]"]
        MUTEX_LOCK["MPIDI_CH3I_SHM_MUTEX_LOCK"]
        DIRECT_COPY["Direct memory copy<br/>or accumulate operation"]
        MUTEX_UNLOCK["MPIDI_CH3I_SHM_MUTEX_UNLOCK"]
    end
    
    NODE_CHECK --> SHM_ALLOCATED
    SHM_ALLOCATED --> FLAVOR_CHECK
    FLAVOR_CHECK --> SHM_PUT
    FLAVOR_CHECK --> SHM_GET
    FLAVOR_CHECK --> SHM_ACC
    
    SHM_PUT --> ADDR_CALC
    ADDR_CALC --> MUTEX_LOCK
    MUTEX_LOCK --> DIRECT_COPY
    DIRECT_COPY --> MUTEX_UNLOCK
```

The shared memory path bypasses the packet-based communication entirely, performing direct memory operations with appropriate synchronization.

**Sources:** [src/mpid/ch3/src/ch3u_rma_ops.c:77-89](), [src/mpid/ch3/channels/nemesis/src/ch3_rma_shm.c:1-200](), [src/mpid/ch3/include/mpid_rma_shm.h:12-150]()

### Memory Synchronization

CH3 implements careful memory barrier placement for shared memory RMA operations to ensure proper ordering:

```mermaid
graph TB
    subgraph "Memory Barrier Placement"
        FENCE_ENTRY["WIN_FENCE entry<br/>MPL_atomic_read_write_barrier()"]
        FENCE_EXIT["WIN_FENCE exit<br/>MPL_atomic_read_write_barrier()"]
        LOCK_ENTRY["WIN_LOCK entry<br/>After lock granted"]
        UNLOCK_EXIT["WIN_UNLOCK exit<br/>Before lock released"]
    end
    
    subgraph "Synchronization Points"
        PROC_SYNC["Process Synchronization<br/>Messages/barriers"]
        MEM_SYNC["Memory Synchronization<br/>Memory barriers"]
        SHM_MUTEX["SHM Mutex<br/>Per-window protection"]
    end
    
    FENCE_ENTRY --> MEM_SYNC
    FENCE_EXIT --> MEM_SYNC
    LOCK_ENTRY --> MEM_SYNC
    UNLOCK_EXIT --> MEM_SYNC
    
    MEM_SYNC --> SHM_MUTEX
    PROC_SYNC --> MEM_SYNC
```

The implementation ensures that local loads/stores are properly ordered with respect to RMA operations and process synchronization events.

**Sources:** [src/mpid/ch3/src/ch3u_rma_sync.c:9-209](), [src/mpid/ch3/channels/nemesis/src/ch3_rma_shm.c:180-190]()

---

# Page: CH3 Progress and Channels

# CH3 Progress and Channels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/include/mpichconfconst.h](src/include/mpichconfconst.h)
- [src/include/mpir_refcount.h](src/include/mpir_refcount.h)
- [src/include/mpir_refcount_vci.h](src/include/mpir_refcount_vci.h)
- [src/include/mpir_strerror.h](src/include/mpir_strerror.h)
- [src/include/mpir_thread.h](src/include/mpir_thread.h)
- [src/mpi/init/globals.c](src/mpi/init/globals.c)
- [src/mpi/init/mutex.c](src/mpi/init/mutex.c)
- [src/mpi/misc/f2c_impl.c](src/mpi/misc/f2c_impl.c)
- [src/mpid/ch3/channels/nemesis/include/mpid_nem_inline.h](src/mpid/ch3/channels/nemesis/include/mpid_nem_inline.h)
- [src/mpid/ch3/channels/nemesis/include/mpidi_ch3_impl.h](src/mpid/ch3/channels/nemesis/include/mpidi_ch3_impl.h)
- [src/mpid/ch3/channels/nemesis/include/mpidi_ch3_post.h](src/mpid/ch3/channels/nemesis/include/mpidi_ch3_post.h)
- [src/mpid/ch3/channels/nemesis/include/mpidi_ch3_pre.h](src/mpid/ch3/channels/nemesis/include/mpidi_ch3_pre.h)
- [src/mpid/ch3/channels/nemesis/netmod/tcp/Makefile.mk](src/mpid/ch3/channels/nemesis/netmod/tcp/Makefile.mk)
- [src/mpid/ch3/channels/nemesis/netmod/tcp/socksm.c](src/mpid/ch3/channels/nemesis/netmod/tcp/socksm.c)
- [src/mpid/ch3/channels/nemesis/netmod/tcp/tcp_finalize.c](src/mpid/ch3/channels/nemesis/netmod/tcp/tcp_finalize.c)
- [src/mpid/ch3/channels/nemesis/netmod/tcp/tcp_impl.h](src/mpid/ch3/channels/nemesis/netmod/tcp/tcp_impl.h)
- [src/mpid/ch3/channels/nemesis/netmod/tcp/tcp_init.c](src/mpid/ch3/channels/nemesis/netmod/tcp/tcp_init.c)
- [src/mpid/ch3/channels/nemesis/netmod/tcp/tcp_send.c](src/mpid/ch3/channels/nemesis/netmod/tcp/tcp_send.c)
- [src/mpid/ch3/channels/nemesis/netmod/tcp/tcp_utility.c](src/mpid/ch3/channels/nemesis/netmod/tcp/tcp_utility.c)
- [src/mpid/ch3/channels/nemesis/src/ch3_progress.c](src/mpid/ch3/channels/nemesis/src/ch3_progress.c)
- [src/mpid/ch3/channels/sock/include/mpidi_ch3_impl.h](src/mpid/ch3/channels/sock/include/mpidi_ch3_impl.h)
- [src/mpid/ch3/channels/sock/include/mpidi_ch3_post.h](src/mpid/ch3/channels/sock/include/mpidi_ch3_post.h)
- [src/mpid/ch3/channels/sock/include/mpidi_ch3_pre.h](src/mpid/ch3/channels/sock/include/mpidi_ch3_pre.h)
- [src/mpid/ch3/channels/sock/include/mpidu_sock.h](src/mpid/ch3/channels/sock/include/mpidu_sock.h)
- [src/mpid/ch3/channels/sock/include/mpidu_socki.h](src/mpid/ch3/channels/sock/include/mpidu_socki.h)
- [src/mpid/ch3/channels/sock/src/ch3_finalize.c](src/mpid/ch3/channels/sock/src/ch3_finalize.c)
- [src/mpid/ch3/channels/sock/src/ch3_isend.c](src/mpid/ch3/channels/sock/src/ch3_isend.c)
- [src/mpid/ch3/channels/sock/src/ch3_isendv.c](src/mpid/ch3/channels/sock/src/ch3_isendv.c)
- [src/mpid/ch3/channels/sock/src/ch3_istartmsg.c](src/mpid/ch3/channels/sock/src/ch3_istartmsg.c)
- [src/mpid/ch3/channels/sock/src/ch3_istartmsgv.c](src/mpid/ch3/channels/sock/src/ch3_istartmsgv.c)
- [src/mpid/ch3/channels/sock/src/ch3_progress.c](src/mpid/ch3/channels/sock/src/ch3_progress.c)
- [src/mpid/ch3/channels/sock/src/sock.c](src/mpid/ch3/channels/sock/src/sock.c)
- [src/mpid/ch3/include/mpid_thread.h](src/mpid/ch3/include/mpid_thread.h)
- [src/mpid/ch3/util/sock/ch3u_connect_sock.c](src/mpid/ch3/util/sock/ch3u_connect_sock.c)
- [src/mpid/ch3/util/sock/ch3u_getinterfaces.c](src/mpid/ch3/util/sock/ch3u_getinterfaces.c)
- [src/mpid/ch3/util/sock/ch3u_init_sock.c](src/mpid/ch3/util/sock/ch3u_init_sock.c)
- [src/mpid/ch3/util/sock/ch3usock.h](src/mpid/ch3/util/sock/ch3usock.h)
- [src/mpid/ch4/include/mpid_thread.h](src/mpid/ch4/include/mpid_thread.h)
- [src/mpid/common/thread/mpidu_thread_fallback.h](src/mpid/common/thread/mpidu_thread_fallback.h)

</details>



## Purpose and Scope

This document covers the CH3 device's progress engine and channel implementations in MPICH. The progress engine is responsible for making progress on communication operations (both send and receive), processing incoming packets, and managing the overall communication state. For information about CH4 device progress, see [CH4 Architecture and VCI](#3.1.1). For CH3 RMA operations, see [RMA Operations in CH3](#3.2.1).

The CH3 progress engine supports multiple channel implementations, primarily the Nemesis channel (for shared memory and netmod-based communication) and the Socket channel (for TCP-based communication). Each channel provides its own optimizations and communication strategies while sharing the common progress engine framework.

## Progress Engine Architecture

The CH3 progress engine is built around a central progress function that handles both blocking and non-blocking communication progress. The architecture is designed to be channel-agnostic while allowing channel-specific optimizations.

### Core Progress Function

```mermaid
graph TB
    subgraph "Progress Entry Points"
        TEST["MPIDI_CH3_Progress_test()"]
        WAIT["MPIDI_CH3_Progress_wait()"]
        POKE["MPIDI_CH3_Progress_poke()"]
    end
    
    subgraph "Main Progress Engine"
        PROGRESS["MPIDI_CH3I_Progress()"]
        STATE_CHECK["Progress State Check"]
        COMPLETION["Completion Count Tracking"]
    end
    
    subgraph "Channel Operations"
        RECV_PROGRESS["Receive Progress"]
        SEND_PROGRESS["Send Progress"]
        PACKET_PROCESS["Packet Processing"]
        HOOK_EXEC["Progress Hook Execution"]
    end
    
    subgraph "Threading Support"
        THREAD_CHECK["Thread State Check"]
        BLOCKING_LOGIC["Blocking Logic"]
        WAKEUP["Wakeup Mechanism"]
    end
    
    TEST --> PROGRESS
    WAIT --> PROGRESS
    POKE --> PROGRESS
    
    PROGRESS --> STATE_CHECK
    PROGRESS --> THREAD_CHECK
    STATE_CHECK --> RECV_PROGRESS
    STATE_CHECK --> SEND_PROGRESS
    STATE_CHECK --> PACKET_PROCESS
    STATE_CHECK --> HOOK_EXEC
    
    THREAD_CHECK --> BLOCKING_LOGIC
    BLOCKING_LOGIC --> WAKEUP
    
    RECV_PROGRESS --> COMPLETION
    SEND_PROGRESS --> COMPLETION
    PACKET_PROCESS --> COMPLETION
```

The progress engine maintains a completion count (`MPIDI_CH3I_progress_completion_count`) that tracks when progress has been made, enabling efficient blocking and wakeup mechanisms in threaded environments.

Sources: [src/mpid/ch3/channels/nemesis/src/ch3_progress.c:274-512](), [src/mpid/ch3/channels/sock/src/ch3_progress.c:47-221]()

### Packet Processing System

```mermaid
graph LR
    subgraph "Packet Reception"
        RECV_PKT["Received Packet"]
        PKT_TYPE["Extract Packet Type"]
        PKT_VALIDATE["Validate Packet"]
    end
    
    subgraph "Handler Dispatch"
        PKT_ARRAY["pktArray[pkt->type]"]
        HANDLER_CALL["Handler Function Call"]
        BUFFER_MGMT["Buffer Management"]
    end
    
    subgraph "Processing Result"
        REQ_CREATE["Request Creation"]
        IMMEDIATE_COMPLETE["Immediate Completion"]
        PARTIAL_RECV["Partial Receive"]
    end
    
    RECV_PKT --> PKT_TYPE
    PKT_TYPE --> PKT_VALIDATE
    PKT_VALIDATE --> PKT_ARRAY
    PKT_ARRAY --> HANDLER_CALL
    HANDLER_CALL --> BUFFER_MGMT
    
    BUFFER_MGMT --> REQ_CREATE
    BUFFER_MGMT --> IMMEDIATE_COMPLETE
    BUFFER_MGMT --> PARTIAL_RECV
```

The packet processing system uses a function pointer array (`pktArray`) indexed by packet type to dispatch packets to appropriate handlers. Each handler can either complete the operation immediately or create a request for continued processing.

Sources: [src/mpid/ch3/channels/nemesis/src/ch3_progress.c:565-771](), [src/mpid/ch3/channels/nemesis/src/ch3_progress.c:814-827]()

## Channel Implementations

### Nemesis Channel

The Nemesis channel is optimized for high-performance communication using shared memory for local processes and network modules (netmods) for remote communication.

#### Nemesis Progress Implementation

```mermaid
graph TB
    subgraph "Nemesis Progress Components"
        SHM_RECV["Shared Memory Receive"]
        SHM_SEND["MPIDI_CH3I_Shm_send_progress()"]
        NETMOD_RECV["Network Module Receive"]
        LMT_PROGRESS["LMT Progress"]
        FBOX_CHECK["Fastbox Check"]
    end
    
    subgraph "Receive Path"
        CELL_CHECK["Cell Reception Check"]
        FBOX_RECV["Fastbox Reception"]
        QUEUE_RECV["Queue Reception"]
        HANDLE_PKT["MPID_nem_handle_pkt()"]
    end
    
    subgraph "Send Path"
        ACTIVE_SEND["Active Send Check"]
        SEND_QUEUE["Send Queue Processing"]
        IOV_SEND["IOV Send Operations"]
        NONCONTIG_SEND["Non-contiguous Send"]
    end
    
    SHM_RECV --> CELL_CHECK
    CELL_CHECK --> FBOX_RECV
    CELL_CHECK --> QUEUE_RECV
    FBOX_RECV --> HANDLE_PKT
    QUEUE_RECV --> HANDLE_PKT
    
    SHM_SEND --> ACTIVE_SEND
    ACTIVE_SEND --> SEND_QUEUE
    SEND_QUEUE --> IOV_SEND
    SEND_QUEUE --> NONCONTIG_SEND
```

The Nemesis channel implements several key optimizations:
- **Fastbox communication**: Direct shared memory slots for small messages between local processes
- **Queue-based communication**: Fallback mechanism using shared memory queues
- **Network module integration**: Seamless integration with various network transports

Sources: [src/mpid/ch3/channels/nemesis/src/ch3_progress.c:122-269](), [src/mpid/ch3/channels/nemesis/src/ch3_progress.c:348-433]()

#### Send Queue Management

```mermaid
graph LR
    subgraph "Send Queue Operations"
        SENDQ_HEAD["MPIDI_CH3I_shm_sendq.head"]
        SENDQ_TAIL["MPIDI_CH3I_shm_sendq.tail"]
        ACTIVE_SEND["MPIDI_CH3I_shm_active_send"]
    end
    
    subgraph "Send Processing"
        CHECK_ACTIVE["Check Active Send"]
        IOV_SEND["Process IOV"]
        SEGMENT_SEND["Process Segments"]
        COMPLETION["Request Completion"]
    end
    
    subgraph "Queue Management"
        ENQUEUE["MPIDI_CH3I_Sendq_enqueue()"]
        DEQUEUE["MPIDI_CH3I_Sendq_dequeue()"]
        REF_COUNT["Reference Counting"]
    end
    
    SENDQ_HEAD --> CHECK_ACTIVE
    ACTIVE_SEND --> IOV_SEND
    ACTIVE_SEND --> SEGMENT_SEND
    IOV_SEND --> COMPLETION
    SEGMENT_SEND --> COMPLETION
    
    ENQUEUE --> REF_COUNT
    DEQUEUE --> REF_COUNT
    COMPLETION --> DEQUEUE
```

Sources: [src/mpid/ch3/channels/nemesis/include/mpidi_ch3_impl.h:20-47](), [src/mpid/ch3/channels/nemesis/src/ch3_progress.c:436-441]()

### Socket Channel

The Socket channel provides TCP-based communication with connection management and event-driven progress.

#### Socket Progress Implementation

```mermaid
graph TB
    subgraph "Socket Progress Components"
        SOCK_WAIT["MPIDI_CH3I_Sock_wait()"]
        EVENT_HANDLE["MPIDI_CH3I_Progress_handle_sock_event()"]
        HOOK_EXEC["MPIR_Progress_hook_exec_all()"]
    end
    
    subgraph "Socket Events"
        READ_EVENT["SOCK_OP_READ"]
        WRITE_EVENT["SOCK_OP_WRITE"]
        ACCEPT_EVENT["SOCK_OP_ACCEPT"]
        CONNECT_EVENT["SOCK_OP_CONNECT"]
        CLOSE_EVENT["SOCK_OP_CLOSE"]
        WAKEUP_EVENT["SOCK_OP_WAKEUP"]
    end
    
    subgraph "Connection Management"
        CONN_ESTABLISH["Connection Establishment"]
        CONN_TERMINATE["Connection Termination"]
        DATA_TRANSFER["Data Transfer"]
    end
    
    SOCK_WAIT --> EVENT_HANDLE
    EVENT_HANDLE --> READ_EVENT
    EVENT_HANDLE --> WRITE_EVENT
    EVENT_HANDLE --> ACCEPT_EVENT
    EVENT_HANDLE --> CONNECT_EVENT
    EVENT_HANDLE --> CLOSE_EVENT
    EVENT_HANDLE --> WAKEUP_EVENT
    
    READ_EVENT --> DATA_TRANSFER
    WRITE_EVENT --> DATA_TRANSFER
    ACCEPT_EVENT --> CONN_ESTABLISH
    CONNECT_EVENT --> CONN_ESTABLISH
    CLOSE_EVENT --> CONN_TERMINATE
```

The Socket channel uses a poll-based event system to handle multiple connections efficiently. Each socket operation generates events that are processed by specific handlers.

Sources: [src/mpid/ch3/channels/sock/src/ch3_progress.c:47-106](), [src/mpid/ch3/channels/sock/src/ch3_progress.c:356-597]()

## Threading and Synchronization

Both channels support multi-threaded operation with careful synchronization to ensure thread safety and efficient progress.

### Threading Model

```mermaid
graph TB
    subgraph "Thread Safety Mechanisms"
        PROGRESS_BLOCKED["MPIDI_CH3I_progress_blocked"]
        COMPLETION_COUNT["MPIDI_CH3I_progress_completion_count"]
        WAKEUP_SIGNAL["MPIDI_CH3I_progress_wakeup_signalled"]
    end
    
    subgraph "Synchronization Primitives"
        MUTEX["MPIR_THREAD_GLOBAL_ALLFUNC_MUTEX"]
        COND_VAR["MPIDI_CH3I_progress_completion_cond"]
        ATOMIC_OPS["MPL_atomic Operations"]
    end
    
    subgraph "Thread Coordination"
        BLOCKING_CHECK["Blocking Progress Check"]
        DELAY_FUNC["MPIDI_CH3I_Progress_delay()"]
        CONTINUE_FUNC["MPIDI_CH3I_Progress_continue()"]
        WAKEUP_FUNC["MPIDI_CH3I_Progress_wakeup()"]
    end
    
    PROGRESS_BLOCKED --> BLOCKING_CHECK
    COMPLETION_COUNT --> ATOMIC_OPS
    WAKEUP_SIGNAL --> WAKEUP_FUNC
    
    MUTEX --> DELAY_FUNC
    COND_VAR --> DELAY_FUNC
    DELAY_FUNC --> CONTINUE_FUNC
    
    BLOCKING_CHECK --> DELAY_FUNC
    BLOCKING_CHECK --> WAKEUP_FUNC
```

The threading model ensures that only one thread actively makes progress while others either yield or wait on condition variables. The completion count mechanism provides efficient notification of progress events.

Sources: [src/mpid/ch3/channels/nemesis/src/ch3_progress.c:47-58](), [src/mpid/ch3/channels/nemesis/src/ch3_progress.c:517-551](), [src/mpid/ch3/channels/sock/src/ch3_progress.c:25-36]()

### Thread Granularity Support

| Thread Model | Mutex Usage | Performance Characteristics |
|--------------|-------------|----------------------------|
| `MPICH_THREAD_GRANULARITY__GLOBAL` | Single global mutex | Simple, coarse-grained locking |
| `MPICH_THREAD_GRANULARITY__VCI` | Multiple fine-grained mutexes | Better concurrency, complex coordination |
| `MPICH_THREAD_GRANULARITY__SINGLE` | No locking | Best performance, no thread safety |

Sources: [src/mpid/common/thread/mpidu_thread_fallback.h:220-241](), [src/include/mpir_thread.h:81-90]()

## Connection Management

The CH3 progress engine includes sophisticated connection management for handling VC (Virtual Connection) lifecycles.

### Connection Lifecycle

```mermaid
stateDiagram-v2
    [*] --> UNCONNECTED
    UNCONNECTED --> CONNECTING: Connection Request
    CONNECTING --> CONNECTED: Handshake Complete
    CONNECTED --> CLOSING: Termination Request
    CONNECTING --> FAILED: Connection Error
    CONNECTED --> FAILED: Communication Error
    CLOSING --> CLOSED: Cleanup Complete
    FAILED --> CLOSED: Error Handling
    CLOSED --> [*]
```

### Connection Termination Process

```mermaid
graph LR
    subgraph "Termination Initiation"
        TERM_REQ["MPIDI_CH3_Connection_terminate()"]
        VC_STATE["Check VC State"]
        LOCAL_CHECK["Local Connection Check"]
    end
    
    subgraph "Cleanup Operations"
        SENDQ_COMPLETE["Complete Send Queue"]
        SHM_CLEANUP["shm_connection_terminated()"]
        NETMOD_CLEANUP["Netmod Cleanup"]
        HANDLE_CLEANUP["Handle Cleanup"]
    end
    
    subgraph "Queue Management"
        TERM_QUEUE["vc_term_queue"]
        QUEUE_CHECK["check_terminating_vcs()"]
        REQ_COMPLETE["Request Completion"]
    end
    
    TERM_REQ --> VC_STATE
    VC_STATE --> LOCAL_CHECK
    LOCAL_CHECK --> SENDQ_COMPLETE
    SENDQ_COMPLETE --> SHM_CLEANUP
    SHM_CLEANUP --> NETMOD_CLEANUP
    
    NETMOD_CLEANUP --> TERM_QUEUE
    TERM_QUEUE --> QUEUE_CHECK
    QUEUE_CHECK --> REQ_COMPLETE
```

The connection termination process ensures proper cleanup of resources while handling both normal termination and error conditions. The system uses a termination queue to track VCs that are being closed.

Sources: [src/mpid/ch3/channels/nemesis/src/ch3_progress.c:893-963](), [src/mpid/ch3/channels/nemesis/src/ch3_progress.c:99-119](), [src/mpid/ch3/channels/sock/src/ch3_progress.c:225-242]()

---

# Page: Hardware Integration

# Hardware Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mpid/ch4/shm/ipc/gpu/gpu_init.c](src/mpid/ch4/shm/ipc/gpu/gpu_init.c)
- [src/mpid/ch4/shm/ipc/gpu/gpu_post.c](src/mpid/ch4/shm/ipc/gpu/gpu_post.c)
- [src/mpid/ch4/shm/ipc/gpu/gpu_post.h](src/mpid/ch4/shm/ipc/gpu/gpu_post.h)
- [src/mpid/ch4/shm/ipc/gpu/gpu_pre.h](src/mpid/ch4/shm/ipc/gpu/gpu_pre.h)
- [src/mpid/ch4/shm/ipc/gpu/gpu_types.h](src/mpid/ch4/shm/ipc/gpu/gpu_types.h)
- [src/mpid/ch4/shm/ipc/src/globals.c](src/mpid/ch4/shm/ipc/src/globals.c)
- [src/mpid/ch4/shm/ipc/src/ipc_control.c](src/mpid/ch4/shm/ipc/src/ipc_control.c)
- [src/mpid/ch4/shm/ipc/src/ipc_init.c](src/mpid/ch4/shm/ipc/src/ipc_init.c)
- [src/mpid/ch4/shm/ipc/src/ipc_p2p.h](src/mpid/ch4/shm/ipc/src/ipc_p2p.h)
- [src/mpid/ch4/shm/ipc/src/ipc_pre.h](src/mpid/ch4/shm/ipc/src/ipc_pre.h)
- [src/mpid/ch4/shm/ipc/src/ipc_send.h](src/mpid/ch4/shm/ipc/src/ipc_send.h)
- [src/mpid/ch4/shm/ipc/src/ipc_types.h](src/mpid/ch4/shm/ipc/src/ipc_types.h)
- [src/mpid/ch4/shm/ipc/src/ipc_win.c](src/mpid/ch4/shm/ipc/src/ipc_win.c)
- [src/mpid/ch4/shm/ipc/xpmem/xpmem_mem.c](src/mpid/ch4/shm/ipc/xpmem/xpmem_mem.c)
- [src/mpid/ch4/shm/ipc/xpmem/xpmem_post.h](src/mpid/ch4/shm/ipc/xpmem/xpmem_post.h)
- [src/mpid/ch4/shm/ipc/xpmem/xpmem_pre.h](src/mpid/ch4/shm/ipc/xpmem/xpmem_pre.h)
- [src/mpid/ch4/shm/posix/posix_coll_gpu_ipc.h](src/mpid/ch4/shm/posix/posix_coll_gpu_ipc.h)
- [src/mpid/ch4/src/mpidig.h](src/mpid/ch4/src/mpidig.h)
- [src/mpl/include/mpl_gpu.h](src/mpl/include/mpl_gpu.h)
- [src/mpl/include/mpl_gpu_cuda.h](src/mpl/include/mpl_gpu_cuda.h)
- [src/mpl/include/mpl_gpu_fallback.h](src/mpl/include/mpl_gpu_fallback.h)
- [src/mpl/include/mpl_gpu_hip.h](src/mpl/include/mpl_gpu_hip.h)
- [src/mpl/include/mpl_gpu_ze.h](src/mpl/include/mpl_gpu_ze.h)
- [src/mpl/src/gpu/mpl_gpu_cuda.c](src/mpl/src/gpu/mpl_gpu_cuda.c)
- [src/mpl/src/gpu/mpl_gpu_cuda_kernels.cu](src/mpl/src/gpu/mpl_gpu_cuda_kernels.cu)
- [src/mpl/src/gpu/mpl_gpu_fallback.c](src/mpl/src/gpu/mpl_gpu_fallback.c)
- [src/mpl/src/gpu/mpl_gpu_hip.c](src/mpl/src/gpu/mpl_gpu_hip.c)
- [src/mpl/src/gpu/mpl_gpu_ze.c](src/mpl/src/gpu/mpl_gpu_ze.c)

</details>



This page documents MPICH's hardware integration capabilities, which enable efficient utilization of specialized hardware including GPUs, hardware topology awareness, and device affinity management. The hardware integration layer provides mechanisms for detecting specialized hardware, managing device resources, and implementing optimized communication protocols.

## Overview

MPICH hardware integration enables MPI operations to work efficiently with diverse hardware configurations by:

1. **Hardware Topology Discovery**: Automatically detecting available hardware resources and their relationships
2. **Device Affinity Management**: Binding processes and memory to specific hardware devices
3. **GPU Integration**: Providing efficient inter-process communication (IPC) mechanisms for GPU buffers
4. **Multi-Backend Support**: Supporting multiple GPU backends (CUDA, HIP, Intel Level Zero) and fallback paths
5. **Performance Optimization**: Optimizing data transfer paths based on hardware capabilities and device locations

The hardware integration is primarily implemented through the MPICH Portable Layer (MPL) which abstracts hardware differences, and the shared memory (SHM) communication path for specialized IPC mechanisms.

## Architecture

The hardware integration in MPICH follows a layered design that provides abstractions for different hardware types while maintaining a consistent interface for the upper layers.

### Hardware Integration Architecture

```mermaid
flowchart TB
    MPI["MPI Application Layer"]
    CH4["MPICH CH4 Device Layer"]
    
    subgraph "Hardware Abstraction"
        SHMIPC["CH4 SHM IPC Module"]
        GPULAYER["GPU IPC Layer"]
        MPLGPU["MPL GPU Abstraction"]
        MPLMEM["MPL Memory Management"]
        MPLTHREAD["MPL Threading"]
    end
    
    subgraph "Hardware Discovery"
        HWLOC["Hardware Topology Discovery\n(HWLOC Integration)"]
        AFFINITY["Device Affinity Management"]
        ENUMERATION["Device Enumeration"]
    end
    
    subgraph "GPU Backends"
        CUDA["CUDA Backend\n(NVIDIA)"]
        HIP["HIP Backend\n(AMD)"]
        ZE["Level Zero Backend\n(Intel)"]
        FB["Fallback Backend\n(CPU-only)"]
    end
    
    MPI --> CH4
    CH4 --> SHMIPC
    CH4 --> MPLMEM
    CH4 --> MPLTHREAD
    SHMIPC --> GPULAYER
    GPULAYER --> MPLGPU
    MPLGPU --> HWLOC
    MPLGPU --> AFFINITY
    MPLGPU --> ENUMERATION
    MPLGPU --> CUDA
    MPLGPU --> HIP
    MPLGPU --> ZE
    MPLGPU --> FB
```

Sources: [src/mpl/include/mpl_gpu.h](), [src/mpl/src/gpu/mpl_gpu_ze.c:276-278](), [src/mpl/include/mpl_gpu_cuda.h](), [src/mpl/include/mpl_gpu_hip.h](), [src/mpl/include/mpl_gpu_ze.h](), [src/mpl/include/mpl_gpu_fallback.h]()

### Hardware Abstraction Layer Components

```mermaid
flowchart TD
    subgraph "MPL Hardware Interface"
        MPL_GPU_INIT["MPL_gpu_init"]
        MPL_GPU_GET_DEV_COUNT["MPL_gpu_get_dev_count"]
        MPL_GPU_GET_DEV_LIST["MPL_gpu_get_dev_list"]
        MPL_GPU_DEV_AFFINITY["MPL_gpu_dev_affinity_to_env"]
        MPL_GPU_QUERY["MPL_gpu_query_pointer_attr"]
        MPL_GPU_GET_ROOT_DEVICE["MPL_gpu_get_root_device"]
    end
    
    subgraph "Device Management"
        DEVICE_MAPPING["local_to_global_map\nglobal_to_local_map"]
        SUBDEVICE_MAP["subdevice_map"]
        DEVICE_STATES["device_states"]
        PHYSICAL_DEVICES["physical_device_states"]
    end
    
    subgraph "Hardware Discovery Functions"
        PARSE_AFFINITY["parse_affinity_mask"]
        INIT_MAPPINGS["init_device_mappings"]
        SEARCH_PHYSICAL["search_physical_devices"]
    end
    
    MPL_GPU_INIT --> DEVICE_MAPPING
    MPL_GPU_GET_DEV_COUNT --> DEVICE_STATES
    MPL_GPU_GET_DEV_LIST --> SUBDEVICE_MAP
    MPL_GPU_DEV_AFFINITY --> PARSE_AFFINITY
    MPL_GPU_GET_ROOT_DEVICE --> PHYSICAL_DEVICES
    PARSE_AFFINITY --> INIT_MAPPINGS
    INIT_MAPPINGS --> SEARCH_PHYSICAL
```

Sources: [src/mpl/src/gpu/mpl_gpu_ze.c:294-305](), [src/mpl/src/gpu/mpl_gpu_ze.c:418-533](), [src/mpl/src/gpu/mpl_gpu_ze.c:700-715](), [src/mpl/include/mpl_gpu.h:143-145]()

### Component Relationships

```mermaid
flowchart TD
    subgraph "MPICH Core"
        MPI_API["MPI API Functions"]
        MPI_SEND["MPI_Send/Isend"]
        MPI_WIN["MPI_Win_create"]
        MPI_API --> MPI_SEND
        MPI_API --> MPI_WIN
    end
    
    subgraph "CH4 Device"
        CH4_SEND["CH4 Send Path"]
        CH4_WIN["CH4 Window Creation"]
        MPI_SEND --> CH4_SEND
        MPI_WIN --> CH4_WIN
    end
    
    subgraph "SHM Layer"
        SHM_SEND["SHM Send"]
        SHM_WIN["SHM Window"]
        CH4_SEND --> SHM_SEND
        CH4_WIN --> SHM_WIN
    end
    
    subgraph "IPC Layer"
        IPC_SEND["IPC Send"]
        IPC_WIN["IPC Window"]
        GPU_ATTR["GPU IPC Attribute"]
        GPU_HANDLE["GPU IPC Handle"]
        SHM_SEND --> IPC_SEND
        SHM_WIN --> IPC_WIN
        IPC_SEND --> GPU_ATTR
        IPC_WIN --> GPU_ATTR
        GPU_ATTR --> GPU_HANDLE
    end
    
    subgraph "MPL GPU Layer"
        MPL_GPU_INIT["MPL_gpu_init"]
        MPL_GPU_QUERY["MPL_gpu_query_pointer_attr"]
        MPL_GPU_IPC_CREATE["MPL_gpu_ipc_handle_create"]
        MPL_GPU_IPC_MAP["MPL_gpu_ipc_handle_map"]
        GPU_ATTR --> MPL_GPU_QUERY
        GPU_HANDLE --> MPL_GPU_IPC_CREATE
        GPU_HANDLE --> MPL_GPU_IPC_MAP
    end
```

Sources: [src/mpid/ch4/shm/ipc/src/ipc_send.h](), [src/mpid/ch4/shm/ipc/src/ipc_win.c](), [src/mpid/ch4/shm/ipc/gpu/gpu_post.c]()

## Hardware Topology Discovery and Device Affinity

MPICH integrates with hardware topology discovery mechanisms to efficiently manage device resources and process placement. This is particularly important for multi-GPU systems and complex hardware hierarchies.

### Device Enumeration and Affinity Management

```mermaid
flowchart TD
    INIT["Hardware Initialization"]
    DISCOVER["Device Discovery"]
    AFFINITY_PARSE["Parse Affinity Masks"]
    MAPPING["Create Device Mappings"]
    PHYSICAL["Identify Physical Devices"]
    SUBDEVICE["Handle Subdevices"]
    
    subgraph "Device Information"
        DEV_COUNT["Device Count"]
        DEV_LIST["Device List"]
        GLOBAL_MAP["Global Device Mapping"]
        LOCAL_MAP["Local Device Mapping"]
        PCI_INFO["PCI Address Information"]
    end
    
    subgraph "Affinity Sources"
        ENV_VAR["ZE_AFFINITY_MASK\nCUDA_VISIBLE_DEVICES\nHIP_VISIBLE_DEVICES"]
        HWLOC_LIB["HWLOC Library Integration"]
        SYS_TOPOLOGY["System Topology"]
    end
    
    INIT --> DISCOVER
    DISCOVER --> AFFINITY_PARSE
    AFFINITY_PARSE --> MAPPING
    MAPPING --> PHYSICAL
    PHYSICAL --> SUBDEVICE
    
    AFFINITY_PARSE --> ENV_VAR
    PHYSICAL --> HWLOC_LIB
    PHYSICAL --> SYS_TOPOLOGY
    
    SUBDEVICE --> DEV_COUNT
    SUBDEVICE --> DEV_LIST
    MAPPING --> GLOBAL_MAP
    MAPPING --> LOCAL_MAP
    PHYSICAL --> PCI_INFO
```

Sources: [src/mpl/src/gpu/mpl_gpu_ze.c:126-148](), [src/mpl/src/gpu/mpl_gpu_ze.c:418-577](), [src/mpl/src/gpu/mpl_gpu_ze.c:276-278](), [src/mpl/src/gpu/mpl_gpu_cuda.c:321-354](), [src/mpl/src/gpu/mpl_gpu_hip.c:338-373]()

### Device Mapping and Hierarchy Management

The system maintains mappings between local and global device identifiers to handle complex device hierarchies:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `MPL_gpu_get_dev_count` | Get total device count and maximum device IDs | [src/mpl/src/gpu/mpl_gpu_ze.c:294-305]() |
| `MPL_gpu_get_dev_list` | Enumerate available devices | [src/mpl/src/gpu/mpl_gpu_ze.c:307-395]() |
| `MPL_gpu_local_to_global_dev_id` | Convert local to global device ID | [src/mpl/src/gpu/mpl_gpu_ze.c:525]() |
| `MPL_gpu_global_to_local_dev_id` | Convert global to local device ID | [src/mpl/src/gpu/mpl_gpu_ze.c:521]() |
| `MPL_gpu_get_root_device` | Get root device for subdevices | [src/mpl/src/gpu/mpl_gpu_ze.c:701-704]() |

Sources: [src/mpl/include/mpl_gpu.h:135-143](), [src/mpl/src/gpu/mpl_gpu_ze.c:294-705]()

## GPU Integration and Memory Detection

GPU integration is a key component of MPICH's hardware support, enabling efficient communication when operating on GPU memory.

### GPU Memory Detection and Buffer Attributes

MPICH needs to detect when communication involves GPU memory to apply appropriate protocols. This is done through the MPL abstraction layer which provides functions to query memory attributes.

### GPU Pointer Attributes

The system categorizes memory into several types:

| Memory Type | Description | Used for |
|-------------|-------------|----------|
| MPL_GPU_POINTER_UNREGISTERED_HOST | Regular host memory | Normal CPU operations |
| MPL_GPU_POINTER_REGISTERED_HOST | Host memory registered with GPU | Fast CPU-GPU transfers |
| MPL_GPU_POINTER_DEV | GPU device memory | GPU computations |
| MPL_GPU_POINTER_MANAGED | Unified/managed memory | Automatic memory migration |

Sources: [src/mpl/include/mpl_gpu.h:25-30](), [src/mpl/src/gpu/mpl_gpu_cuda.c:84-106](), [src/mpl/src/gpu/mpl_gpu_hip.c:76-148]()

### GPU Buffer Detection Flow

```mermaid
sequenceDiagram
    participant APP as Application
    participant MPI as MPI Layer
    participant IPC as IPC Layer
    participant GPU as GPU IPC Layer
    participant MPL as MPL GPU Layer

    APP->>MPI: MPI_Isend(buf, ...)
    MPI->>IPC: MPIDI_IPCI_try_lmt_isend()
    IPC->>GPU: MPIDI_GPU_get_ipc_attr()
    GPU->>MPL: MPL_gpu_query_pointer_attr()
    MPL-->>GPU: pointer attributes
    
    Note over GPU: Check if GPU buffer
    
    GPU->>MPL: MPL_gpu_get_buffer_bounds()
    MPL-->>GPU: base address & size
    
    Alt GPU buffer above threshold
        GPU-->>IPC: ipc_attr with type=GPU
        IPC->>GPU: MPIDI_GPU_fill_ipc_handle()
        GPU->>MPL: MPL_gpu_ipc_handle_create()
        MPL-->>GPU: IPC handle
        GPU-->>IPC: Filled IPC handle
        IPC-->>MPI: Use GPU IPC protocol
    Else Not GPU or below threshold
        GPU-->>IPC: ipc_attr with type=NONE
        IPC-->>MPI: Use regular protocol
    End
```

Sources: [src/mpid/ch4/shm/ipc/gpu/gpu_post.c:270-337](), [src/mpid/ch4/shm/ipc/src/ipc_send.h:16-69]()

## GPU IPC Mechanism

The GPU IPC mechanism allows a process to share GPU memory with other processes on the same node. This is done through creating shareable handles that can be sent to other processes, which then map these handles to access the memory.

### IPC Handle Creation and Mapping

```mermaid
flowchart TD
    subgraph "Sender Process"
        DETECT["Detect GPU Buffer"]
        CREATE["Create IPC Handle"]
        SEND["Send with IPC Handle"]
        DETECT --> CREATE
        CREATE --> SEND
    end
    
    subgraph "Receiver Process"
        RECV["Receive IPC Handle"]
        MAP["Map Remote Buffer"]
        COPY["Copy Data"]
        UNMAP["Unmap Buffer"]
        ACK["Send Acknowledgment"]
        RECV --> MAP
        MAP --> COPY
        COPY --> UNMAP
        UNMAP --> ACK
    end
    
    SEND --> RECV
    ACK --> CLEANUP["Complete Send Request"]
    
    classDef process fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class "Sender Process" process;
    class "Receiver Process" process;
```

Sources: [src/mpid/ch4/shm/ipc/gpu/gpu_post.c:358-426](), [src/mpid/ch4/shm/ipc/gpu/gpu_post.c:468-546](), [src/mpid/ch4/shm/ipc/src/ipc_control.c:42-134]()

### IPC Cache Mechanism

To optimize performance, MPICH caches IPC handles and mapped buffers:

```mermaid
flowchart TD
    CHECK["Check for Cached Handle"]
    CREATE["Create New IPC Handle"]
    CACHE["Cache Handle"]
    USE["Use Handle"]
    
    CHECK -->|"Not Found"| CREATE
    CREATE --> CACHE
    CACHE --> USE
    CHECK -->|"Found"| USE
    
    MAPCHECK["Check for Mapped Buffer"]
    MAP["Map Remote Buffer"]
    MAPCACHE["Cache Mapped Buffer"]
    USEPTR["Use Mapped Pointer"]
    
    MAPCHECK -->|"Not Found"| MAP
    MAP --> MAPCACHE
    MAPCACHE --> USEPTR
    MAPCHECK -->|"Found"| USEPTR
```

Sources: [src/mpid/ch4/shm/ipc/gpu/gpu_post.c:127-179](), [src/mpid/ch4/shm/ipc/gpu/gpu_post.c:182-268](), [src/mpl/src/gpu/mpl_gpu_ze.c:897-940]()

## GPU-Specific Communication Paths

MPICH provides different communication paths depending on the memory locations and hardware capabilities.

### Send Path Decision Tree

```mermaid
flowchart TD
    START["Send Request"]
    CHECKGPU["Check Buffer Location"]
    CHECKSIZE["Check Message Size"]
    REGCOPY["Regular Copy Path"]
    GPUPATH["GPU IPC Path"]
    COMPLETE["Complete Request"]
    
    START --> CHECKGPU
    CHECKGPU -->|"Host Memory"| REGCOPY
    CHECKGPU -->|"GPU Memory"| CHECKSIZE
    CHECKSIZE -->|"< Threshold"| REGCOPY
    CHECKSIZE -->|">= Threshold"| GPUPATH
    REGCOPY --> COMPLETE
    GPUPATH --> COMPLETE
```

Sources: [src/mpid/ch4/shm/src/shm_p2p.h:13-39](), [src/mpid/ch4/shm/ipc/src/ipc_send.h:16-92]()

### Engine Selection for Data Transfer

For GPU-to-GPU transfers, MPICH can select different types of engines based on transfer characteristics:

| Engine Type | Use Case | Priority |
|-------------|----------|----------|
| Compute Engine | General purpose | Low |
| High Bandwidth Copy Engine | Same device, host-device | High for large transfers |
| Low Latency Copy Engine | Between different devices | High for cross-device |

The selection logic is implemented in:

```mermaid
flowchart TD
    START["Engine Selection"]
    CVAR["Check User Setting"]
    AUTO["Auto Selection"]
    DEV_CHECK["Check Devices"]
    SIZE_CHECK["Check Message Size"]
    
    START --> CVAR
    CVAR -->|"Auto"| AUTO
    CVAR -->|"Compute"| COMPUTE["Use Compute Engine"]
    CVAR -->|"High Bandwidth"| HBW["Use High Bandwidth Copy Engine"]
    CVAR -->|"Low Latency"| LL["Use Low Latency Copy Engine"]
    
    AUTO --> DEV_CHECK
    DEV_CHECK -->|"Host Buffer or Same Device"| HBW
    DEV_CHECK -->|"Different Devices"| LL
```

Sources: [src/mpid/ch4/shm/ipc/src/ipc_p2p.h:183-208](), [src/mpid/ch4/shm/ipc/gpu/gpu_post.c:428-466]()

## Backend-Specific Implementation Details

MPICH supports multiple GPU backends, each with specific implementation details.

### CUDA (NVIDIA)

- Uses `cudaIpcGetMemHandle` and `cudaIpcOpenMemHandle` for IPC
- Attributes are determined using `cudaPointerGetAttributes`
- Memory mapping/unmapping with `cudaIpcOpenMemHandle`/`cudaIpcCloseMemHandle`

Sources: [src/mpl/src/gpu/mpl_gpu_cuda.c:137-203]()

### HIP (AMD)

- Similar to CUDA, uses `hipIpcGetMemHandle` and `hipIpcOpenMemHandle`
- Attributes are determined using `hipPointerGetAttributes`
- Handles pre-ROCm 6.0 changes in the memory type API

Sources: [src/mpl/src/gpu/mpl_gpu_hip.c:167-234]()

### Level Zero (Intel)

- More complex due to Intel's multi-device/sub-device architecture
- Uses either `zeMemGetIpcHandle` or a file descriptor-based approach for shareable handles
- Supports both device mapping and host mapping (mmap) approaches
- Handles implicit scaling with multiple tiles

Sources: [src/mpl/src/gpu/mpl_gpu_ze.c:6-200](), [src/mpid/ch4/shm/ipc/src/ipc_fd.c:1-100]()

## GPU Window Support for Remote Memory Access (RMA)

MPICH extends GPU integration to RMA operations by supporting GPU memory in MPI windows.

```mermaid
flowchart TD
    CREATE["MPI_Win_create"]
    CHECK["Check Buffer Type"]
    SHARE["Create Shareable Handles"]
    EXCHANGE["Exchange Handles"]
    MAP["Map Remote Memories"]
    USE["Use for RMA Operations"]
    
    CREATE --> CHECK
    CHECK -->|"GPU Memory"| SHARE
    SHARE --> EXCHANGE
    EXCHANGE --> MAP
    MAP --> USE
    CHECK -->|"Host Memory"| USE
```

Sources: [src/mpid/ch4/shm/ipc/src/ipc_win.c:57-262]()

During window creation:
1. The system detects if window memory is in GPU memory
2. If so, it creates IPC handles for the memory
3. Handles are exchanged among processes in the communicator
4. Each process maps remote GPU memory into its address space
5. RMA operations can then use these mapped addresses

## Configuration Variables

Several configuration variables control hardware integration behavior:

### GPU Integration Configuration

| Variable | Description | Default |
|----------|-------------|---------|
| MPIR_CVAR_CH4_IPC_GPU_HANDLE_CACHE | Control IPC handle caching mechanism | specialized |
| MPIR_CVAR_CH4_IPC_GPU_MAX_CACHE_ENTRIES | Maximum number of cached IPC handles per device | 16 |
| MPIR_CVAR_CH4_IPC_GPU_CACHE_SIZE | IPC cache size policy (unlimited/limited/disabled) | limited |
| MPIR_CVAR_CH4_IPC_GPU_P2P_THRESHOLD | Message size threshold to use GPU IPC | 1048576 |
| MPIR_CVAR_CH4_IPC_ZE_SHAREABLE_HANDLE | Level Zero handle type (pidfd/drmfd) | drmfd |
| MPIR_CVAR_CH4_IPC_GPU_ENGINE_TYPE | Engine selection (auto/compute/copy) | auto |
| MPIR_CVAR_CH4_IPC_GPU_READ_WRITE_PROTOCOL | Protocol selection (read/write/auto) | read |
| MPIR_CVAR_CH4_IPC_GPU_RMA_ENGINE_TYPE | RMA engine selection (yaksa/auto/compute/copy) | auto |

### Hardware Topology Configuration

| Variable | Description | Default |
|----------|-------------|---------|
| MPIR_CVAR_CH4_IPC_MAP_REPEAT_ADDR | Track repeated buffer addresses for optimization | true |
| MPIR_CVAR_ENABLE_GPU | Enable GPU support globally | true |

### Device Affinity Environment Variables

| Variable | Backend | Description |
|----------|---------|-------------|
| `ZE_AFFINITY_MASK` | Intel Level Zero | Specify visible Intel GPU devices |
| `CUDA_VISIBLE_DEVICES` | NVIDIA CUDA | Specify visible CUDA devices |
| `HIP_VISIBLE_DEVICES` | AMD HIP | Specify visible HIP devices |

Sources: [src/mpid/ch4/shm/ipc/gpu/gpu_post.c:7-116](), [src/mpid/ch4/shm/ipc/src/globals.c:12-30](), [src/mpl/include/mpl_gpu_ze.h:57](), [src/mpl/include/mpl_gpu_cuda.h:27](), [src/mpl/include/mpl_gpu_hip.h:30]()

## Limitations

- GPU-to-GPU communication optimization is currently only available for intra-node communication
- Different GPU types cannot communicate directly through GPU IPC mechanisms
- Some optimizations are vendor-specific and may not be available on all platforms

Sources: [src/mpid/ch4/shm/ipc/gpu/gpu_post.c:428-466](), [src/mpid/ch4/shm/ipc/src/ipc_p2p.h:183-208]()

---

# Page: GPU Support and IPC

# GPU Support and IPC

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mpid/ch4/shm/ipc/gpu/gpu_init.c](src/mpid/ch4/shm/ipc/gpu/gpu_init.c)
- [src/mpid/ch4/shm/ipc/gpu/gpu_post.c](src/mpid/ch4/shm/ipc/gpu/gpu_post.c)
- [src/mpid/ch4/shm/ipc/gpu/gpu_post.h](src/mpid/ch4/shm/ipc/gpu/gpu_post.h)
- [src/mpid/ch4/shm/ipc/gpu/gpu_pre.h](src/mpid/ch4/shm/ipc/gpu/gpu_pre.h)
- [src/mpid/ch4/shm/ipc/gpu/gpu_types.h](src/mpid/ch4/shm/ipc/gpu/gpu_types.h)
- [src/mpid/ch4/shm/ipc/src/globals.c](src/mpid/ch4/shm/ipc/src/globals.c)
- [src/mpid/ch4/shm/ipc/src/ipc_control.c](src/mpid/ch4/shm/ipc/src/ipc_control.c)
- [src/mpid/ch4/shm/ipc/src/ipc_init.c](src/mpid/ch4/shm/ipc/src/ipc_init.c)
- [src/mpid/ch4/shm/ipc/src/ipc_p2p.h](src/mpid/ch4/shm/ipc/src/ipc_p2p.h)
- [src/mpid/ch4/shm/ipc/src/ipc_pre.h](src/mpid/ch4/shm/ipc/src/ipc_pre.h)
- [src/mpid/ch4/shm/ipc/src/ipc_send.h](src/mpid/ch4/shm/ipc/src/ipc_send.h)
- [src/mpid/ch4/shm/ipc/src/ipc_types.h](src/mpid/ch4/shm/ipc/src/ipc_types.h)
- [src/mpid/ch4/shm/ipc/src/ipc_win.c](src/mpid/ch4/shm/ipc/src/ipc_win.c)
- [src/mpid/ch4/shm/ipc/xpmem/xpmem_mem.c](src/mpid/ch4/shm/ipc/xpmem/xpmem_mem.c)
- [src/mpid/ch4/shm/ipc/xpmem/xpmem_post.h](src/mpid/ch4/shm/ipc/xpmem/xpmem_post.h)
- [src/mpid/ch4/shm/ipc/xpmem/xpmem_pre.h](src/mpid/ch4/shm/ipc/xpmem/xpmem_pre.h)
- [src/mpid/ch4/shm/posix/posix_coll_gpu_ipc.h](src/mpid/ch4/shm/posix/posix_coll_gpu_ipc.h)
- [src/mpid/ch4/src/mpidig.h](src/mpid/ch4/src/mpidig.h)
- [src/mpl/include/mpl_gpu.h](src/mpl/include/mpl_gpu.h)
- [src/mpl/include/mpl_gpu_cuda.h](src/mpl/include/mpl_gpu_cuda.h)
- [src/mpl/include/mpl_gpu_fallback.h](src/mpl/include/mpl_gpu_fallback.h)
- [src/mpl/include/mpl_gpu_hip.h](src/mpl/include/mpl_gpu_hip.h)
- [src/mpl/include/mpl_gpu_ze.h](src/mpl/include/mpl_gpu_ze.h)
- [src/mpl/src/gpu/mpl_gpu_cuda.c](src/mpl/src/gpu/mpl_gpu_cuda.c)
- [src/mpl/src/gpu/mpl_gpu_cuda_kernels.cu](src/mpl/src/gpu/mpl_gpu_cuda_kernels.cu)
- [src/mpl/src/gpu/mpl_gpu_fallback.c](src/mpl/src/gpu/mpl_gpu_fallback.c)
- [src/mpl/src/gpu/mpl_gpu_hip.c](src/mpl/src/gpu/mpl_gpu_hip.c)
- [src/mpl/src/gpu/mpl_gpu_ze.c](src/mpl/src/gpu/mpl_gpu_ze.c)

</details>



This page documents GPU support and Inter-Process Communication (IPC) capabilities in MPICH. MPICH provides a comprehensive GPU abstraction layer through the MPL (MPICH Portable Layer) that supports multiple GPU backends, and implements GPU-accelerated IPC for direct memory access between GPU buffers across different MPI processes on the same node.

## Overview and Architecture

MPICH's GPU support consists of two main components:

1. **MPL GPU Abstraction Layer**: Provides a unified interface for GPU operations across different vendors
2. **GPU-Accelerated IPC**: Enables direct communication between GPU buffers, eliminating host memory transfers

Traditional GPU communication path:
GPU (Process A) → Host Memory (Process A) → Host Memory (Process B) → GPU (Process B)

GPU-accelerated IPC path:
GPU (Process A) → GPU (Process B)

### MPICH GPU Architecture Stack

```mermaid
flowchart TD
    subgraph "Application Layer"
        APP["MPI Applications"]
    end
    
    subgraph "MPICH Core"
        API["MPI API Layer"]
        CORE["MPICH Core Implementation"]
    end
    
    subgraph "CH4 Device Layer"
        CH4["CH4 Communication Device"]
        SHM["Shared Memory Module"]
    end
    
    subgraph "IPC Module (src/mpid/ch4/shm/ipc/)"
        IPC_CTRL["IPC Control Layer<br>MPIDI_IPCI_*"]
        IPC_IMPL["IPC Implementations"]
        
        subgraph "IPC_IMPL"
            XPMEM["XPMEM<br>Cross-memory attach"]
            CMA["CMA<br>Cross-memory copy"]
            GPU_IPC["GPU IPC<br>MPIDI_GPU_*"]
        end
    end
    
    subgraph "MPL GPU Layer (src/mpl/src/gpu/)"
        MPL_GPU["MPL GPU Interface<br>MPL_gpu_*"]
        
        subgraph "GPU Backends"
            CUDA["CUDA Backend<br>mpl_gpu_cuda.c"]
            HIP["HIP Backend<br>mpl_gpu_hip.c"]
            ZE["Level Zero Backend<br>mpl_gpu_ze.c"]
            FALLBACK["Fallback Backend<br>mpl_gpu_fallback.c"]
        end
    end
    
    subgraph "Hardware"
        NVIDIA["NVIDIA GPUs"]
        AMD["AMD GPUs"]
        INTEL["Intel GPUs"]
        HOST["Host Memory"]
    end
    
    APP --> API
    API --> CORE
    CORE --> CH4
    CH4 --> SHM
    SHM --> IPC_CTRL
    IPC_CTRL --> GPU_IPC
    GPU_IPC --> MPL_GPU
    
    MPL_GPU --> CUDA
    MPL_GPU --> HIP
    MPL_GPU --> ZE
    MPL_GPU --> FALLBACK
    
    CUDA --> NVIDIA
    HIP --> AMD
    ZE --> INTEL
    FALLBACK --> HOST
```

Sources: 
- [src/mpid/ch4/shm/ipc/gpu/gpu_post.h:1-35]()
- [src/mpl/include/mpl_gpu.h:1-168]()
- [src/mpl/src/gpu/mpl_gpu_cuda.c:1-485]()
- [src/mpl/src/gpu/mpl_gpu_hip.c:1-526]()
- [src/mpl/src/gpu/mpl_gpu_ze.c:1-3162]()

## MPL GPU Abstraction Layer

The MPL (MPICH Portable Layer) provides a unified GPU interface that abstracts different GPU vendor APIs. The main interface is defined in `mpl_gpu.h` with backend-specific implementations.

### Core GPU Interface

The MPL GPU layer provides these key functions:

| Function Category | Key Functions | Purpose |
|------------------|---------------|---------|
| Initialization | `MPL_gpu_init`, `MPL_gpu_finalize` | Initialize/cleanup GPU support |
| Device Management | `MPL_gpu_get_dev_count`, `MPL_gpu_get_dev_list` | Discover and enumerate GPU devices |
| Memory Operations | `MPL_gpu_malloc`, `MPL_gpu_free`, `MPL_gpu_query_pointer_attr` | Allocate and query GPU memory |
| IPC Operations | `MPL_gpu_ipc_handle_create`, `MPL_gpu_ipc_handle_map` | Create and map IPC handles |
| Data Transfer | `MPL_gpu_imemcpy`, `MPL_gpu_fast_memcpy` | Asynchronous GPU memory copy |

### GPU Backend Implementations

Each GPU backend implements the MPL interface with vendor-specific APIs:

#### CUDA Backend (`mpl_gpu_cuda.c`)
- Uses CUDA Runtime API (`cudaMalloc`, `cudaFree`, etc.)
- IPC handles: `cudaIpcMemHandle_t` 
- Device attributes: `cudaPointerAttributes`
- Supports `CUDA_VISIBLE_DEVICES` environment variable

#### HIP Backend (`mpl_gpu_hip.c`)  
- Uses HIP API (`hipMalloc`, `hipFree`, etc.)
- IPC handles: `hipIpcMemHandle_t`
- Device attributes: `hipPointerAttribute_t`
- Supports `HIP_VISIBLE_DEVICES` environment variable

#### Level Zero Backend (`mpl_gpu_ze.c`)
- Uses Intel Level Zero API (`zeMemAllocDevice`, `zeMemFree`, etc.)
- IPC handles: `ze_ipc_mem_handle_t` with optional file descriptor sharing
- Device attributes: `ze_memory_allocation_properties_t`
- Supports `ZE_AFFINITY_MASK` environment variable
- Advanced features: subdevice support, implicit scaling, specialized caching

### Device Management and Mapping

```mermaid
flowchart TD
    subgraph "Device Discovery Process"
        INIT["MPL_gpu_init"]
        DISCOVER["Backend-specific device discovery"]
        COUNT["MPL_gpu_get_dev_count"]
        LIST["MPL_gpu_get_dev_list"] 
        MAP["Device ID mapping"]
        
        INIT --> DISCOVER
        DISCOVER --> COUNT
        DISCOVER --> LIST
        DISCOVER --> MAP
        
        subgraph "CUDA Discovery"
            CUDA_COUNT["cudaGetDeviceCount"]
            CUDA_VIS["Parse CUDA_VISIBLE_DEVICES"]
            CUDA_MAP["local_to_global_map"]
        end
        
        subgraph "Level Zero Discovery"
            ZE_DRIVERS["zeDriverGet"]
            ZE_DEVICES["zeDeviceGet"]
            ZE_SUBDEV["zeDeviceGetSubDevices"]
            ZE_AFFINITY["parse_affinity_mask"]
        end
        
        DISCOVER --> CUDA_COUNT
        DISCOVER --> ZE_DRIVERS
        CUDA_COUNT --> CUDA_VIS
        CUDA_VIS --> CUDA_MAP
        ZE_DRIVERS --> ZE_DEVICES
        ZE_DEVICES --> ZE_SUBDEV
        ZE_SUBDEV --> ZE_AFFINITY
    end
```

The device management system handles:
- **Device Enumeration**: Discovering available GPU devices
- **ID Mapping**: Converting between local and global device IDs
- **Visibility Filtering**: Respecting environment variables that limit visible devices
- **Subdevice Support**: Managing GPU tiles/compute units (Level Zero)

Sources:
- [src/mpl/include/mpl_gpu.h:110-146]()
- [src/mpl/src/gpu/mpl_gpu_cuda.c:293-372]()
- [src/mpl/src/gpu/mpl_gpu_hip.c:324-391]()
- [src/mpl/src/gpu/mpl_gpu_ze.c:535-698]()

## GPU-Accelerated IPC

GPU-Accelerated IPC enables direct memory access between GPU buffers across different MPI processes on the same node, implemented in the CH4 IPC module at `src/mpid/ch4/shm/ipc/gpu/`.

### IPC Type System

The IPC subsystem supports multiple IPC mechanisms through a unified interface:

```mermaid
flowchart TD
    subgraph "IPC Type Hierarchy"
        IPCI_TYPE["MPIDI_IPCI_type_t"]
        
        IPCI_TYPE --> NONE["MPIDI_IPCI_TYPE__NONE<br>No IPC available"]
        IPCI_TYPE --> SKIP["MPIDI_IPCI_TYPE__SKIP<br>Skip IPC (device memory)"]
        IPCI_TYPE --> XPMEM["MPIDI_IPCI_TYPE__XPMEM<br>Cross-memory attach"]
        IPCI_TYPE --> CMA["MPIDI_IPCI_TYPE__CMA<br>Cross-memory copy"]
        IPCI_TYPE --> GPU["MPIDI_IPCI_TYPE__GPU<br>GPU IPC handles"]
    end
    
    subgraph "GPU IPC Implementation"
        GPU --> GPU_ATTR["MPIDI_GPU_get_ipc_attr<br>Check buffer compatibility"]
        GPU --> GPU_HANDLE["MPIDI_GPU_fill_ipc_handle<br>Create IPC handle"]
        GPU --> GPU_MAP["MPIDI_GPU_ipc_handle_map<br>Map remote buffer"]
        GPU --> GPU_COPY["MPIDI_GPU_copy_data_async<br>Async data transfer"]
    end
```

### IPC Handle Types by Backend

Each GPU backend uses different IPC handle mechanisms:

| Backend | IPC Handle Type | Handle Creation | Key Features |
|---------|----------------|-----------------|--------------|
| **CUDA** | `cudaIpcMemHandle_t` | `cudaIpcGetMemHandle` | Standard CUDA IPC, buffer ID validation |
| **HIP** | `hipIpcMemHandle_t` | `hipIpcGetMemHandle` | AMD GPU IPC, buffer ID validation |
| **Level Zero** | `ze_ipc_mem_handle_t` | `zeMemGetIpcHandle` or `zexMemGetIpcHandles` | Multiple modes: regular, shareable FD, implicit scaling |

Sources:
- [src/mpid/ch4/shm/ipc/src/ipc_pre.h:13-19]()
- [src/mpid/ch4/shm/ipc/gpu/gpu_pre.h:17-26]()
- [src/mpl/include/mpl_gpu_cuda.h:12-15]()
- [src/mpl/include/mpl_gpu_hip.h:16-19]()
- [src/mpl/include/mpl_gpu_ze.h:24-27]()

### IPC Handle Management

The IPC handle lifecycle involves creation, transmission, mapping, data transfer, and cleanup across process boundaries.

#### IPC Handle Lifecycle

```mermaid
sequenceDiagram
    participant APP as "MPI Application"
    participant SEND as "MPIDI_IPCI_send_lmt"
    participant ATTR as "MPIDI_GPU_get_ipc_attr"
    participant HANDLE as "MPIDI_GPU_fill_ipc_handle"
    participant MPL as "MPL_gpu_ipc_handle_create"
    participant AM as "Active Message Layer"
    participant RECV as "MPIDI_IPC_rndv_cb"
    participant MAP as "MPIDI_GPU_ipc_handle_map"
    participant COPY as "MPIDI_GPU_copy_data_async"
    participant UNMAP as "MPIDI_GPU_ipc_handle_unmap"
    
    APP->>SEND: "MPI_Isend(gpu_buffer)"
    SEND->>ATTR: "Check buffer IPC compatibility"
    ATTR->>ATTR: "MPL_gpu_query_pointer_attr"
    ATTR->>ATTR: "Check threshold & repeat count"
    ATTR-->>SEND: "ipc_attr with MPIDI_IPCI_TYPE__GPU"
    
    SEND->>HANDLE: "Create IPC handle"
    HANDLE->>MPL: "MPL_gpu_ipc_handle_create"
    Note over MPL: Backend-specific:<br/>cudaIpcGetMemHandle<br/>hipIpcGetMemHandle<br/>zeMemGetIpcHandle
    MPL-->>HANDLE: "IPC handle"
    HANDLE-->>SEND: "MPIDI_GPU_ipc_handle_t"
    
    SEND->>AM: "Send MPIDIG_RNDV_IPC message"
    AM->>RECV: "Deliver message with IPC handle"
    
    RECV->>MAP: "Map remote buffer"
    MAP->>MPL: "MPL_gpu_ipc_handle_map"
    Note over MPL: Backend-specific:<br/>cudaIpcOpenMemHandle<br/>hipIpcOpenMemHandle<br/>zeMemOpenIpcHandle
    MPL-->>MAP: "Mapped pointer"
    MAP-->>RECV: "Remote buffer access"
    
    RECV->>COPY: "Async copy data"
    Note over COPY: MPIR_Ilocalcopy_gpu with<br/>engine selection
    COPY-->>RECV: "Transfer complete"
    
    RECV->>UNMAP: "Cleanup mapping"
    UNMAP->>MPL: "MPL_gpu_ipc_handle_unmap"
    RECV->>SEND: "Send ACK message"
```

#### Handle Creation Process

The `MPIDI_GPU_get_ipc_attr` function determines GPU IPC eligibility:

```c
// Key checks in MPIDI_GPU_get_ipc_attr
1. MPL_gpu_query_pointer_attr() - Verify GPU memory type
2. Check message size >= MPIR_CVAR_CH4_IPC_GPU_P2P_THRESHOLD
3. Check if buffer address is repeated (MPIDI_IPCI_is_repeat_addr)
4. MPL_gpu_get_buffer_bounds() - Get memory allocation bounds
```

Handle creation involves:
- `MPIDI_GPU_fill_ipc_handle` creates the handle structure
- `MPL_gpu_ipc_handle_create` calls backend-specific APIs
- Handle includes device IDs, memory bounds, and offset information

#### Level Zero Shareable Handles

Level Zero supports two IPC handle types controlled by `MPIR_CVAR_CH4_IPC_ZE_SHAREABLE_HANDLE`:

| Mode | Implementation | Use Case |
|------|----------------|----------|
| **drmfd** | DRM file descriptors via `ioctl` | Default, uses device file descriptors |
| **pidfd** | Process file descriptors via `pidfd_getfd` | Alternative sharing mechanism |

#### Handle Caching System

MPICH implements two-tier caching to optimize repeated IPC operations:

```mermaid
flowchart TD
    subgraph "Handle Caching Architecture"
        REQ["IPC Request"]
        
        REQ --> CACHE_CHECK{"Cache Enabled?"}
        
        CACHE_CHECK -->|Generic| GENERIC["Generic Cache<br>ipc_track_cache_search<br>Hash table: ptr → handle"]
        CACHE_CHECK -->|Specialized| SPECIAL["Specialized Cache<br>MPL_ze_ipc_* functions<br>LRU + device-specific"]
        CACHE_CHECK -->|Disabled| NOCACHE["No Caching<br>Create/destroy each time"]
        
        GENERIC --> TRACK["ipc_handle_cache<br>MPIDI_GPUI_handle_cache_entry"]
        GENERIC --> MAPPED["ipc_map_cache<br>MPIDI_GPUI_map_cache_entry"]
        
        SPECIAL --> ZE_TRACK["ipc_cache_tracked<br>MPL_ze_ipc_handle_entry_t"]
        SPECIAL --> ZE_MAPPED["ipc_cache_mapped<br>MPL_ze_mapped_buffer_entry_t"]
        SPECIAL --> ZE_LRU["LRU Management<br>ipc_lru_mapped_order_*"]
    end
```

Cache behavior is controlled by `MPIR_CVAR_CH4_IPC_GPU_HANDLE_CACHE`:
- **generic**: Use CH4-level hash table caching
- **specialized**: Use GPU-specific caching (Level Zero only)  
- **disabled**: No caching, create/destroy handles each time

Sources:
- [src/mpid/ch4/shm/ipc/gpu/gpu_post.c:270-431]()
- [src/mpid/ch4/shm/ipc/gpu/gpu_types.h:11-31]()
- [src/mpl/src/gpu/mpl_gpu_ze.c:946-968]()
- [src/mpl/src/gpu/mpl_gpu_cuda.c:137-154]()
- [src/mpl/src/gpu/mpl_gpu_hip.c:167-185]()

### Communication Protocols

GPU IPC supports multiple communication patterns through different protocol paths.

#### Point-to-Point Protocol Selection

```mermaid
flowchart TD
    SEND["MPI_Isend/MPI_Send"]
    
    SEND --> TRY_LMT["MPIDI_IPCI_try_lmt_isend"]
    TRY_LMT --> GET_ATTR["MPIDI_GPU_get_ipc_attr"]
    
    GET_ATTR --> CHECK_PTR{"GPU Pointer?"}
    CHECK_PTR -->|No| NO_IPC["Use regular communication"]
    CHECK_PTR -->|Yes| CHECK_SIZE{"Size >= Threshold?"}
    CHECK_SIZE -->|No| CHECK_REPEAT{"Repeated Address?"}
    CHECK_SIZE -->|Yes| IPC_LMT["MPIDI_IPCI_send_lmt<br>GPU IPC Protocol"]
    CHECK_REPEAT -->|Yes| IPC_LMT
    CHECK_REPEAT -->|No| RNDV["MPIDI_IPCI_send_rndv<br>Generic Rendezvous"]
    
    IPC_LMT --> FILL_HANDLE["MPIDI_GPU_fill_ipc_handle"]
    FILL_HANDLE --> SEND_HDR["Send MPIDIG_RNDV_IPC"]
    
    RNDV --> SEND_RNDV["Send MPIDIG_RNDV_GENERIC_IPC"]
```

#### IPC Read vs Write Protocols

GPU IPC supports two data transfer approaches controlled by `MPIR_CVAR_CH4_IPC_GPU_READ_WRITE_PROTOCOL`:

| Protocol | Description | Implementation |
|----------|-------------|----------------|
| **Read** | Receiver maps sender's buffer and reads | `MPIDI_GPU_copy_data_async` |
| **Write** | Sender maps receiver's buffer and writes | `MPIDI_GPU_write_data_async` |
| **Auto** | Select based on device visibility and datatype | Dynamic selection in `MPIDI_GPU_ipc_get_map_dev` |

#### Remote Memory Access (RMA) Support

GPU IPC extends to MPI RMA operations through window sharing:

```mermaid
flowchart TD
    subgraph "RMA Window Creation"
        WIN_CREATE["MPI_Win_create"]
        WIN_CREATE --> IPC_HOOK["MPIDI_IPC_mpi_win_create_hook"]
        IPC_HOOK --> CHECK_BUF["Check each process buffer"]
        CHECK_BUF --> CREATE_HANDLES["Create IPC handles"]
        CREATE_HANDLES --> ALLGATHER["MPIR_Allgather handles"]
        ALLGATHER --> MAP_REMOTE["Map remote buffers"]
        MAP_REMOTE --> SHARED_TABLE["shared_table with mapped pointers"]
    end
    
    subgraph "RMA Operations"
        RMA_OP["MPI_Put/Get/Accumulate"]
        RMA_OP --> USE_MAPPED["Use pre-mapped pointers"]
        USE_MAPPED --> DIRECT_ACCESS["Direct GPU memory access"]
    end
```

RMA GPU IPC features:
- Window creation exchanges IPC handles via `MPIR_Allgather`
- Each process maps all remote GPU buffers
- RMA operations use direct memory access to mapped buffers
- Supports both regular and fast-copy modes based on buffer size

Sources:
- [src/mpid/ch4/shm/ipc/src/ipc_send.h:16-61]()
- [src/mpid/ch4/shm/ipc/src/ipc_control.c:109-207]()
- [src/mpid/ch4/shm/ipc/src/ipc_win.c:19-218]()
- [src/mpid/ch4/shm/ipc/gpu/gpu_post.c:433-471]()

### GPU Engine Selection and Data Transfer

GPU operations can use different execution engines depending on the workload characteristics and performance requirements.

#### Engine Types and Selection Logic

```mermaid
flowchart TD
    subgraph "Engine Selection (MPIDI_IPCI_choose_engine)"
        CONFIG["MPIR_CVAR_CH4_IPC_GPU_ENGINE_TYPE"]
        
        CONFIG --> AUTO{"auto"}
        CONFIG --> COMPUTE["compute"]
        CONFIG --> HIGH_BW["copy_high_bandwidth"]
        CONFIG --> LOW_LAT["copy_low_latency"]
        
        AUTO --> CHECK_HOST{"Host involved?"}
        CHECK_HOST -->|Yes| HIGH_BW
        CHECK_HOST -->|No| CHECK_SAME{"Same device?"}
        CHECK_SAME -->|Yes| HIGH_BW
        CHECK_SAME -->|No| LOW_LAT
    end
    
    subgraph "Engine Characteristics"
        HIGH_BW --> HIGH_DESC["High-Bandwidth Copy Engine<br>• Optimized for throughput<br>• Host-device transfers<br>• Same-device copies"]
        LOW_LAT --> LOW_DESC["Low-Latency Copy Engine<br>• Optimized for latency<br>• Inter-device transfers<br>• P2P communication"]
        COMPUTE --> COMP_DESC["Compute Engine<br>• General purpose<br>• Flexible but slower<br>• Always available"]
    end
```

#### Asynchronous Data Transfer Pipeline

GPU IPC implements asynchronous data transfer through the `MPIR_Ilocalcopy_gpu` interface:

```c
// Key components in MPIDI_GPU_copy_data_async
1. Device mapping: MPIDI_GPU_ipc_get_map_dev()
2. Buffer mapping: MPIDI_GPU_ipc_handle_map() 
3. Engine selection: MPIDI_IPCI_choose_engine()
4. Async copy: MPIR_Ilocalcopy_gpu() with MPL_gpu_request
5. Completion polling: gpu_ipc_async_poll() via MPIR_Async_things
```

The asynchronous pipeline supports:
- **Non-blocking data transfer**: Operations return immediately
- **Progress tracking**: Via `MPL_gpu_test` and completion polling  
- **Engine optimization**: Automatic selection based on transfer characteristics
- **Error handling**: Proper cleanup on transfer failures

#### Level Zero Advanced Features

Level Zero backend provides additional optimization features:

| Feature | Implementation | Benefit |
|---------|----------------|---------|
| **Command Lists** | `MPL_cmdlist_pool_t` | Reusable command submissions |
| **Event Pools** | `MPL_ze_event_pool` | Efficient synchronization |
| **Implicit Scaling** | `split_size()`, `mmapFunction()` | Multi-tile GPU utilization |
| **Immediate Commands** | `ze_command_list_handle_t` | Low-latency operations |

Sources:
- [src/mpid/ch4/shm/ipc/src/ipc_p2p.h:345-370]()
- [src/mpid/ch4/shm/ipc/gpu/gpu_post.c:590-658]()
- [src/mpl/src/gpu/mpl_gpu_ze.c:797-867]()

## Configuration and Performance Optimization

GPU support and IPC behavior is controlled by numerous configuration variables that affect performance, caching, and protocol selection.

### Core Configuration Variables

| Category | Variable | Default | Options | Purpose |
|----------|----------|---------|---------|---------|
| **GPU Detection** | `MPIR_CVAR_ENABLE_GPU` | 1 | 0, 1 | Enable/disable GPU support |
| **IPC Thresholds** | `MPIR_CVAR_CH4_IPC_GPU_P2P_THRESHOLD` | 1048576 | Bytes | Minimum message size for GPU IPC |
| **Handle Caching** | `MPIR_CVAR_CH4_IPC_GPU_HANDLE_CACHE` | specialized | generic, specialized, disabled | IPC handle caching strategy |
| **Cache Size** | `MPIR_CVAR_CH4_IPC_GPU_MAX_CACHE_ENTRIES` | 16 | Integer | Max cached IPC mappings per device |
| **Engine Selection** | `MPIR_CVAR_CH4_IPC_GPU_ENGINE_TYPE` | auto | auto, compute, copy_high_bandwidth, copy_low_latency | GPU engine for data transfer |
| **Protocol Choice** | `MPIR_CVAR_CH4_IPC_GPU_READ_WRITE_PROTOCOL` | read | auto, read, write | IPC read vs write protocol |

### Backend-Specific Configuration

#### Level Zero Configuration
| Variable | Default | Options | Purpose |
|----------|---------|---------|---------|
| `MPIR_CVAR_CH4_IPC_ZE_SHAREABLE_HANDLE` | drmfd | pidfd, drmfd | Shareable handle implementation |
| `ZE_AFFINITY_MASK` | (env var) | Device list | Control visible Intel GPU devices |

#### CUDA Configuration  
| Variable | Purpose |
|----------|---------|
| `CUDA_VISIBLE_DEVICES` | Control visible NVIDIA GPU devices |

#### HIP Configuration
| Variable | Purpose |
|----------|---------|
| `HIP_VISIBLE_DEVICES` | Control visible AMD GPU devices |

### Performance Optimization Guidelines

#### Message Size Tuning
```c
// Key thresholds affecting GPU IPC selection
MPIR_CVAR_CH4_IPC_GPU_P2P_THRESHOLD = 1048576;  // 1MB default
MPIR_CVAR_GPU_FAST_COPY_MAX_SIZE;               // Fast copy threshold
```

**Recommendations**:
- Small messages (< 1MB): May use regular shared memory
- Large messages (> 1MB): GPU IPC provides significant benefit
- Adjust threshold based on GPU memory bandwidth vs IPC overhead

#### Cache Configuration Strategy
```mermaid
flowchart TD
    subgraph "Cache Strategy Selection"
        APP_PATTERN["Application Pattern"]
        
        APP_PATTERN --> REPEATED{"Repeated Communications?"}
        REPEATED -->|High| ENABLE_CACHE["Enable specialized cache<br>Higher MPIR_CVAR_CH4_IPC_GPU_MAX_CACHE_ENTRIES"]
        REPEATED -->|Low| DISABLE_CACHE["Consider disabled cache<br>Avoid memory overhead"]
        
        APP_PATTERN --> MEMORY{"Memory Constraints?"}
        MEMORY -->|Limited| LIMIT_CACHE["Use limited cache size"]
        MEMORY -->|Abundant| UNLIMITED_CACHE["Use unlimited cache"]
        
        APP_PATTERN --> LATENCY{"Latency Critical?"}
        LATENCY -->|Yes| SPECIAL_CACHE["Use specialized cache<br>GPU-optimized data structures"]
        LATENCY -->|No| GENERIC_CACHE["Use generic cache<br>Simpler implementation"]
    end
```

#### Engine Selection for Different Workloads
- **Host-GPU transfers**: `copy_high_bandwidth` for maximum throughput
- **GPU-GPU same device**: `copy_high_bandwidth` for intra-device efficiency  
- **GPU-GPU different devices**: `copy_low_latency` for inter-device transfers
- **Mixed workloads**: `auto` for dynamic selection

Sources:
- [src/mpid/ch4/shm/ipc/gpu/gpu_post.c:9-116]()
- [src/mpid/ch4/shm/ipc/gpu/gpu_init.c:45-54]()
- [src/mpl/src/gpu/mpl_gpu_ze.c:547-559]()

## Implementation Details

### Handle Caching Mechanisms

There are two main approaches to handle caching in the MPICH GPU-Accelerated IPC system:

1. **Generic Caching**: Implemented in the CH4 layer, this approach uses hash tables to track:
   - `ipc_handle_cache`: Maps a GPU buffer pointer to its IPC handle
   - `ipc_map_cache`: Maps a remote buffer pointer to its mapped local address

2. **Specialized Caching**: Implemented at the GPU-specific level (primarily for Level Zero), this approach:
   - Uses LRU (Least Recently Used) replacement for cached mapped buffers
   - Supports specialized caching structures for GPU-specific data

The specialized caching for Level Zero includes additional features:
- Handle multiple file descriptors for shareable handles
- Manage PCI device information
- Support for implicit scaling with multiple tiles/subdevices

### Multi-GPU and Subdevice Support

Level Zero implementation includes specific support for Intel GPUs with multiple tiles (subdevices):

1. **Device Mapping**: Maps between local device IDs and global device IDs
2. **Subdevice Awareness**: Supports operations targeting specific tiles
3. **Implicit Scaling**: Can split large allocations across multiple tiles and map them as a contiguous buffer

```mermaid
flowchart TD
    subgraph "GPU Device Management"
        Init["MPL_gpu_init<br>Initialize GPU support"]
        DevCount["MPL_gpu_get_dev_count<br>Get device count and IDs"]
        DevMap["MPL_gpu_global_to_local_dev_id<br>Map device IDs"]
        
        Init --> DevCount
        Init --> DevMap
        
        subgraph "Level Zero Specifics"
            ZeInit["gpu_ze_init_driver"]
            ZeDevs["zeDeviceGet<br>Get all devices"]
            ZeSubDevs["zeDeviceGetSubDevices<br>Get subdevices"]
            ZeMap["init_device_mappings<br>Map global/local IDs"]
        end
        
        Init --> ZeInit
        ZeInit --> ZeDevs
        ZeDevs --> ZeSubDevs
        ZeSubDevs --> ZeMap
    end
```

Sources:
- [src/mpid/ch4/shm/ipc/gpu/gpu_post.c:126-245]()
- [src/mpl/src/gpu/mpl_gpu_ze.c:290-529]()
- [src/mpl/src/gpu/mpl_gpu_ze.c:883-896]()

## Performance Considerations

For optimal performance with GPU-Accelerated IPC:

1. **Message Size**: GPU IPC is most effective for larger messages, above the threshold set by `MPIR_CVAR_CH4_IPC_GPU_P2P_THRESHOLD` (default: 1MB)
2. **Memory Allocation**: Use allocations that are compatible with IPC:
   - CUDA: `cudaMalloc`
   - HIP: `hipMalloc`
   - Level Zero: `zeMemAllocDevice`
3. **Device Visibility**: For best performance, ensure all GPUs are visible to all processes
4. **Engine Selection**: Different copy engines may perform better for different workloads; experiment with the `MPIR_CVAR_CH4_IPC_GPU_ENGINE_TYPE` setting
5. **Cache Tuning**: Adjust cache settings based on your application's communication pattern:
   - For memory-constrained environments, limit the cache size
   - For applications with repeated communications to the same buffers, enable caching

Sources:
- [src/mpid/ch4/shm/ipc/gpu/gpu_post.c:270-356]()
- [src/mpid/ch4/shm/ipc/src/ipc_send.h:16-118]()

---

# Page: Process Management

# Process Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pm/hydra/lib/hydra.h](src/pm/hydra/lib/hydra.h)
- [src/pm/hydra/lib/pmiserv_common.c](src/pm/hydra/lib/pmiserv_common.c)
- [src/pm/hydra/lib/pmiserv_common.h](src/pm/hydra/lib/pmiserv_common.h)
- [src/pm/hydra/lib/tools/topo/hwloc/topo_hwloc.c](src/pm/hydra/lib/tools/topo/hwloc/topo_hwloc.c)
- [src/pm/hydra/lib/tools/topo/hwloc/topo_hwloc.h](src/pm/hydra/lib/tools/topo/hwloc/topo_hwloc.h)
- [src/pm/hydra/lib/tools/topo/topo.c](src/pm/hydra/lib/tools/topo/topo.c)
- [src/pm/hydra/lib/tools/topo/topo.h](src/pm/hydra/lib/tools/topo/topo.h)
- [src/pm/hydra/lib/utils/alloc.c](src/pm/hydra/lib/utils/alloc.c)
- [src/pm/hydra/mpiexec/get_parameters.c](src/pm/hydra/mpiexec/get_parameters.c)
- [src/pm/hydra/mpiexec/hydra_server.h](src/pm/hydra/mpiexec/hydra_server.h)
- [src/pm/hydra/mpiexec/mpiexec.c](src/pm/hydra/mpiexec/mpiexec.c)
- [src/pm/hydra/mpiexec/options.c](src/pm/hydra/mpiexec/options.c)
- [src/pm/hydra/mpiexec/pg.c](src/pm/hydra/mpiexec/pg.c)
- [src/pm/hydra/mpiexec/pmiserv_cb.c](src/pm/hydra/mpiexec/pmiserv_cb.c)
- [src/pm/hydra/mpiexec/pmiserv_kvs.c](src/pm/hydra/mpiexec/pmiserv_kvs.c)
- [src/pm/hydra/mpiexec/pmiserv_misc.c](src/pm/hydra/mpiexec/pmiserv_misc.c)
- [src/pm/hydra/mpiexec/pmiserv_pmci.c](src/pm/hydra/mpiexec/pmiserv_pmci.c)
- [src/pm/hydra/mpiexec/pmiserv_pmi.c](src/pm/hydra/mpiexec/pmiserv_pmi.c)
- [src/pm/hydra/mpiexec/pmiserv_pmi.h](src/pm/hydra/mpiexec/pmiserv_pmi.h)
- [src/pm/hydra/mpiexec/pmiserv_publish.c](src/pm/hydra/mpiexec/pmiserv_publish.c)
- [src/pm/hydra/mpiexec/pmiserv_spawn.c](src/pm/hydra/mpiexec/pmiserv_spawn.c)
- [src/pm/hydra/mpiexec/pmiserv_utils.c](src/pm/hydra/mpiexec/pmiserv_utils.c)
- [src/pm/hydra/mpiexec/pmiserv_utils.h](src/pm/hydra/mpiexec/pmiserv_utils.h)
- [src/pm/hydra/mpiexec/uiu.c](src/pm/hydra/mpiexec/uiu.c)
- [src/pm/hydra/proxy/Makefile.mk](src/pm/hydra/proxy/Makefile.mk)
- [src/pm/hydra/proxy/pmip.c](src/pm/hydra/proxy/pmip.c)
- [src/pm/hydra/proxy/pmip.h](src/pm/hydra/proxy/pmip.h)
- [src/pm/hydra/proxy/pmip_barrier.c](src/pm/hydra/proxy/pmip_barrier.c)
- [src/pm/hydra/proxy/pmip_cb.c](src/pm/hydra/proxy/pmip_cb.c)
- [src/pm/hydra/proxy/pmip_pg.c](src/pm/hydra/proxy/pmip_pg.c)
- [src/pm/hydra/proxy/pmip_pmi.c](src/pm/hydra/proxy/pmip_pmi.c)
- [src/pm/hydra/proxy/pmip_pmi.h](src/pm/hydra/proxy/pmip_pmi.h)
- [src/pm/hydra/proxy/pmip_utils.c](src/pm/hydra/proxy/pmip_utils.c)

</details>



This document covers MPICH's process management infrastructure, including the Hydra process manager, mpiexec launcher, proxy processes, and the Process Management Interface (PMI). This system handles launching MPI applications across multiple nodes, managing process lifecycles, and coordinating communication setup between MPI processes.

For information about MPI communication devices and network modules, see [Communication Devices](#3). For details about the core MPI implementation and API bindings, see [Core MPI Implementation](#2).

## Architecture Overview

MPICH uses a hierarchical process management architecture centered around the Hydra process manager. The system consists of three main layers: the launcher (`mpiexec`), proxy processes (`hydra_pmi_proxy`), and the actual user MPI processes.

### Hydra Process Management Architecture

```mermaid
graph TB
    subgraph "Launch Node"
        MPIEXEC["mpiexec<br/>(main entry point)"]
        SERVER["HYD_server_info<br/>(process manager)"]
        PMISERV["PMI Server<br/>(pmiserv_*)"]
    end
    
    subgraph "Compute Node 1"
        PROXY1["hydra_pmi_proxy<br/>(pmip)"]
        PROC1A["MPI Process 0"]
        PROC1B["MPI Process 1"]
    end
    
    subgraph "Compute Node 2" 
        PROXY2["hydra_pmi_proxy<br/>(pmip)"]
        PROC2A["MPI Process 2"]
        PROC2B["MPI Process 3"]
    end
    
    MPIEXEC --> SERVER
    SERVER --> PMISERV
    SERVER -->|"HYDU_create_proxy_list<br/>HYD_send_exec_info"| PROXY1
    SERVER -->|"control connection"| PROXY2
    
    PROXY1 -->|"fork/exec<br/>HYDU_create_process"| PROC1A
    PROXY1 --> PROC1B
    PROXY2 --> PROC2A  
    PROXY2 --> PROC2B
    
    PROC1A -.->|"PMI commands"| PROXY1
    PROC1B -.-> PROXY1
    PROC2A -.-> PROXY2
    PROC2B -.-> PROXY2
    
    PROXY1 -.->|"HYD_pmcd_hdr<br/>CMD_PMI"| PMISERV
    PROXY2 -.-> PMISERV
```

Sources: [src/pm/hydra/mpiexec/mpiexec.c:24-311](), [src/pm/hydra/proxy/pmip.c:65-210](), [src/pm/hydra/mpiexec/pmiserv_cb.c:270-471]()

### Process Management Data Structures

The core data structures represent the hierarchical organization of processes:

| Structure | Purpose | Key Fields |
|-----------|---------|------------|
| `HYD_server_info_s` | Global server state | `node_list`, `control_port`, `proxy callbacks` |
| `HYD_pg` | Process group | `proxy_list`, `pg_process_count`, `rankmap` |
| `HYD_proxy` | Node-level proxy | `node`, `exec_list`, `control_fd` |
| `pmip_pg` | Proxy's view of process group | `downstreams`, `global_process_count` |
| `pmip_downstream` | Individual process at proxy | `pid`, `pmi_fd`, `exit_status` |

Sources: [src/pm/hydra/mpiexec/hydra_server.h:55-88](), [src/pm/hydra/proxy/pmip.h:77-117](), [src/pm/hydra/proxy/pmip.h:44-59]()

## mpiexec Launcher

The `mpiexec` command serves as the primary entry point for launching MPI applications. It parses command-line arguments, sets up the execution environment, and coordinates the overall launch process.

### Launch Workflow

```mermaid
graph TD
    START["main()<br/>(mpiexec.c:24)"] 
    PARSE["HYD_uii_mpx_get_parameters<br/>(parse arguments)"]
    INIT_DEMUX["HYDT_dmx_init<br/>(demux engine)"]
    INIT_BSCI["HYDT_bsci_init<br/>(bootstrap)"]
    NODE_LIST["Query node list<br/>HYDT_bsci_query_node_list"]
    CREATE_PG["Create process groups<br/>PMISERV_pg_by_id(0)"]
    RANKMAP["HYDU_gen_rankmap<br/>(process placement)"]
    PROXY_LIST["HYDU_create_proxy_list<br/>(proxy allocation)"]
    LAUNCH["HYD_pmci_launch_procs<br/>(start proxies)"]
    WAIT["HYD_pmci_wait_for_completion<br/>(wait for exit)"]
    CLEANUP["HYD_pmci_finalize<br/>(cleanup)"]
    
    START --> PARSE
    PARSE --> INIT_DEMUX
    INIT_DEMUX --> INIT_BSCI
    INIT_BSCI --> NODE_LIST
    NODE_LIST --> CREATE_PG
    CREATE_PG --> RANKMAP
    RANKMAP --> PROXY_LIST
    PROXY_LIST --> LAUNCH
    LAUNCH --> WAIT
    WAIT --> CLEANUP
```

Sources: [src/pm/hydra/mpiexec/mpiexec.c:24-311](), [src/pm/hydra/mpiexec/get_parameters.c:31-180]()

The launcher performs several key initialization steps:

1. **Argument Parsing** - `HYD_uii_mpx_get_parameters` processes command-line options and configuration files
2. **Environment Setup** - Initializes demux engine (`HYDT_dmx_init`) and bootstrap system (`HYDT_bsci_init`)  
3. **Node Discovery** - Queries available compute nodes through the resource manager
4. **Process Mapping** - `HYDU_gen_rankmap` determines which processes run on which nodes
5. **Proxy Creation** - `HYDU_create_proxy_list` allocates proxy processes for each node

Sources: [src/pm/hydra/mpiexec/mpiexec.c:47-223]()

## Proxy Processes (pmip)

Proxy processes (`hydra_pmi_proxy`) act as intermediaries between the central process manager and user MPI processes. Each compute node typically runs one proxy that manages all local MPI processes.

### Proxy Architecture

```mermaid
graph TB
    subgraph "Proxy Process (pmip)"
        MAIN["main()<br/>(pmip.c:65)"]
        INIT["init_params<br/>signal handlers"]
        CONNECT["Connect upstream<br/>HYDU_sock_connect"]
        REGISTER["HYDT_dmx_register_fd<br/>(control callback)"]
        
        subgraph "Event Loop"
            DMX_WAIT["HYDT_dmx_wait_for_event<br/>(main loop)"]
            CONTROL_CB["HYD_pmcd_pmip_control_cmd_cb<br/>(upstream commands)"]
            PMI_CB["pmi_cb<br/>(downstream PMI)"]
            STDIO_CB["stdout_cb/stderr_cb<br/>(I/O forwarding)"]
        end
        
        LAUNCH["handle_launch_procs<br/>(start user processes)"]
        WAITPID["waitpid<br/>(process monitoring)"]
    end
    
    subgraph "Managed Processes"
        PROC1["User Process 1<br/>(MPI application)"]
        PROC2["User Process 2"]
    end
    
    MAIN --> INIT
    INIT --> CONNECT
    CONNECT --> REGISTER
    REGISTER --> DMX_WAIT
    
    DMX_WAIT --> CONTROL_CB
    DMX_WAIT --> PMI_CB
    DMX_WAIT --> STDIO_CB
    
    CONTROL_CB --> LAUNCH
    LAUNCH --> PROC1
    LAUNCH --> PROC2
    
    PROC1 -.->|"PMI commands"| PMI_CB
    PROC2 -.->|"stdout/stderr"| STDIO_CB
    
    DMX_WAIT --> WAITPID
```

Sources: [src/pm/hydra/proxy/pmip.c:65-210](), [src/pm/hydra/proxy/pmip_cb.c:477-562]()

### Process Launching at Proxy

When the proxy receives a `CMD_PROC_INFO` command, it follows this sequence:

1. **Parse Execution Info** - `parse_exec_params` extracts executable arguments and environment
2. **Topology Setup** - `HYDT_topo_set` configures process binding and mapping
3. **Process Creation** - `HYDU_create_process` forks and execs user processes
4. **PMI Setup** - Establishes PMI communication channels (sockets or ports)
5. **I/O Management** - Sets up stdout/stderr forwarding to the launcher

Sources: [src/pm/hydra/proxy/pmip_cb.c:573-598](), [src/pm/hydra/proxy/pmip_cb.c:741-1052]()

## Process Management Interface (PMI)

PMI provides the communication protocol between MPI processes and the process manager. It handles job startup information, key-value store operations, and coordination primitives like barriers.

### PMI Command Flow

```mermaid
graph LR
    subgraph "MPI Process"
        MPI_INIT["MPI_Init"]
        PMI_CLIENT["PMI Client<br/>(libpmi)"]
    end
    
    subgraph "Proxy (pmip)"
        PMI_HANDLE["handle_pmi_cmd<br/>(pmip_cb.c:105)"]
        PMI_FUNCS["fn_init, fn_put, fn_get<br/>fn_barrier_in<br/>(pmip_pmi.c)"]
        CACHE["Local KVS cache<br/>(pmip_kvs)"]
    end
    
    subgraph "Server (mpiexec)"
        PMI_SERVER["handle_pmi_cmd<br/>(pmiserv_cb.c:45)"]
        KVS_OPS["HYD_pmiserv_kvs_*<br/>(kvs operations)"]
        BARRIER["HYD_pmiserv_barrier<br/>(coordination)"]
    end
    
    MPI_INIT --> PMI_CLIENT
    PMI_CLIENT -->|"PMI wire protocol"| PMI_HANDLE
    PMI_HANDLE --> PMI_FUNCS
    PMI_FUNCS --> CACHE
    PMI_FUNCS -->|"forward upstream"| PMI_SERVER
    PMI_SERVER --> KVS_OPS
    PMI_SERVER --> BARRIER
    
    KVS_OPS -->|"PMI_RESPONSE"| PMI_FUNCS
    BARRIER -->|"barrier_out"| PMI_FUNCS
    PMI_FUNCS -->|"response"| PMI_CLIENT
```

Sources: [src/pm/hydra/proxy/pmip_cb.c:105-195](), [src/pm/hydra/proxy/pmip_pmi.c:207-853](), [src/pm/hydra/mpiexec/pmiserv_cb.c:45-114]()

### Key PMI Operations

| Operation | Proxy Handler | Server Handler | Purpose |
|-----------|---------------|----------------|---------|
| `PMI_Init` | `fn_init` | N/A | Process initialization |
| `PMI_Put` | `fn_put` | `HYD_pmiserv_kvs_put` | Store key-value pair |
| `PMI_Get` | `fn_get` | `HYD_pmiserv_kvs_get` | Retrieve value by key |
| `PMI_Barrier` | `fn_barrier_in` | `HYD_pmiserv_barrier` | Synchronization point |
| `PMI_Finalize` | `fn_finalize` | N/A | Process shutdown |

Sources: [src/pm/hydra/proxy/pmip_pmi.c:207-853](), [src/pm/hydra/mpiexec/pmiserv_kvs.c:31-350](), [src/pm/hydra/mpiexec/pmiserv_misc.c:15-145]()

The PMI layer implements a two-level caching strategy:
- **Proxy Level** - Caches frequently accessed values locally using `pmip_kvs` hash table
- **Server Level** - Maintains global key-value store in `HYD_pmcd_pmi_pg_scratch`

Sources: [src/pm/hydra/proxy/pmip_pmi.c:472-537](), [src/pm/hydra/mpiexec/pmiserv_utils.c:385-450]()

## Process Lifecycle Management

The system tracks process states from launch through termination, handling both normal exits and error conditions.

### Process State Tracking

```mermaid
graph TD
    LAUNCH["Process Launch<br/>HYDU_create_process"]
    REGISTER["Register with proxy<br/>pmip_downstream"]
    PMI_ACTIVE["PMI Active<br/>(pmi_fd_active=1)"]
    RUNNING["Running State<br/>(monitoring I/O)"]
    
    subgraph "Termination Paths"
        NORMAL["Normal Exit<br/>(PMI_Finalize)"]
        SIGNAL["Signal Death<br/>(SIGKILL, SIGTERM)"]
        CRASH["Abnormal Exit<br/>(segfault, etc)"]
    end
    
    CLEANUP["Process Cleanup<br/>waitpid()"]
    EXIT_STATUS["Exit Status Report<br/>CMD_EXIT_STATUS"]
    SERVER_CLEANUP["Server Cleanup<br/>cleanup_proxy"]
    
    LAUNCH --> REGISTER
    REGISTER --> PMI_ACTIVE
    PMI_ACTIVE --> RUNNING
    
    RUNNING --> NORMAL
    RUNNING --> SIGNAL  
    RUNNING --> CRASH
    
    NORMAL --> CLEANUP
    SIGNAL --> CLEANUP
    CRASH --> CLEANUP
    
    CLEANUP --> EXIT_STATUS
    EXIT_STATUS --> SERVER_CLEANUP
```

Sources: [src/pm/hydra/proxy/pmip.c:135-184](), [src/pm/hydra/proxy/pmip_cb.c:296-383](), [src/pm/hydra/mpiexec/pmiserv_cb.c:311-353]()

### Error Handling and Cleanup

The system implements automatic cleanup mechanisms when processes fail:

1. **Signal Propagation** - Failed processes trigger `PMIP_bcast_signal` to terminate peers
2. **Exit Status Collection** - Proxies collect exit codes via `waitpid` and report upstream  
3. **Resource Cleanup** - File descriptors and memory are cleaned up through `cleanup_proxy`
4. **Fault Tolerance** - Option for graceful degradation vs. immediate termination

Sources: [src/pm/hydra/proxy/pmip_cb.c:314-347](), [src/pm/hydra/mpiexec/pmiserv_cb.c:116-184](), [src/pm/hydra/proxy/pmip.c:135-184]()

## Communication Protocols

The process management system uses multiple communication channels and protocols for coordination.

### Control Protocol (mpiexec ↔ proxy)

The control protocol uses `HYD_pmcd_hdr` messages for management commands:

| Command | Direction | Purpose |
|---------|-----------|---------|
| `CMD_PROC_INFO` | Server → Proxy | Launch process information |
| `CMD_PID_LIST` | Proxy → Server | Report launched PIDs |
| `CMD_PMI` | Proxy → Server | Forward PMI command |
| `CMD_PMI_RESPONSE` | Server → Proxy | PMI command response |
| `CMD_EXIT_STATUS` | Proxy → Server | Process termination status |
| `CMD_STDIN/STDOUT/STDERR` | Bidirectional | I/O forwarding |

Sources: [src/pm/hydra/lib/pmiserv_common.h:29-45](), [src/pm/hydra/mpiexec/pmiserv_cb.c:270-471]()

### PMI Wire Protocol

PMI uses text-based protocols for process-to-proxy communication:
- **PMI-1**: `cmd=xxx attr1=val1 attr2=val2\n`
- **PMI-2**: `length cmd=xxx;attr1=val1;attr2=val2;`

The proxy parses these using `PMIU_cmd_parse` and routes them appropriately.

Sources: [src/pm/hydra/proxy/pmip_cb.c:197-256](), [src/pm/hydra/lib/pmiserv_common.c:41-75]()

---

# Page: PMI Interface

# PMI Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/include/mpir_pmi.h](src/include/mpir_pmi.h)
- [src/include/mpir_refcount_global.h](src/include/mpir_refcount_global.h)
- [src/include/mpir_refcount_single.h](src/include/mpir_refcount_single.h)
- [src/nameserv/pmi/pmi_nameserv.c](src/nameserv/pmi/pmi_nameserv.c)
- [src/pmi/errnames.txt](src/pmi/errnames.txt)
- [src/util/mpir_pmi.c](src/util/mpir_pmi.c)
- [src/util/mpir_pmi1.inc](src/util/mpir_pmi1.inc)
- [src/util/mpir_pmi2.inc](src/util/mpir_pmi2.inc)
- [src/util/mpir_pmix.inc](src/util/mpir_pmix.inc)
- [src/util/mpir_strerror.c](src/util/mpir_strerror.c)

</details>



The PMI Interface provides a unified abstraction layer for process management services in MPICH. It supports multiple PMI implementations (PMI1, PMI2, and PMIx) and handles process initialization, key-value store operations, barriers, process spawning, and name services. For information about the Hydra process manager that works with PMI, see [Hydra Process Manager](#5.2).

## Architecture Overview

The PMI interface in MPICH uses a version-agnostic wrapper that dynamically dispatches calls to the appropriate PMI implementation based on runtime configuration. This design allows MPICH to work with different process managers and PMI versions without requiring code changes.

**PMI Interface Architecture**
```mermaid
graph TB
    subgraph "MPICH Core"
        MPI_INIT["MPI_Init/MPI_Init_thread"]
        COMM_INIT["Communicator Initialization"]
        SPAWN["MPI_Comm_spawn"]
        NAMESERV["Name Service Operations"]
    end
    
    subgraph "PMI Abstraction Layer"
        MPIR_PMI_INIT["MPIR_pmi_init()"]
        MPIR_PMI_KVS["MPIR_pmi_kvs_put/get()"]
        MPIR_PMI_BARRIER["MPIR_pmi_barrier()"]
        MPIR_PMI_SPAWN["MPIR_pmi_spawn_multiple()"]
        MPIR_PMI_NAMESERV["MPIR_pmi_publish/lookup()"]
        SWITCH_PMI["SWITCH_PMI macro"]
    end
    
    subgraph "Version-Specific Implementations"
        PMI1_IMPL["pmi1_init(), pmi1_put(), pmi1_get()"]
        PMI2_IMPL["pmi2_init(), pmi2_put(), pmi2_get()"]
        PMIX_IMPL["pmix_init(), pmix_put(), pmix_get()"]
    end
    
    subgraph "External PMI Libraries"
        PMI1_LIB["PMI1 Library"]
        PMI2_LIB["PMI2 Library"]
        PMIX_LIB["PMIx Library"]
    end
    
    MPI_INIT --> MPIR_PMI_INIT
    COMM_INIT --> MPIR_PMI_KVS
    COMM_INIT --> MPIR_PMI_BARRIER
    SPAWN --> MPIR_PMI_SPAWN
    NAMESERV --> MPIR_PMI_NAMESERV
    
    MPIR_PMI_INIT --> SWITCH_PMI
    MPIR_PMI_KVS --> SWITCH_PMI
    MPIR_PMI_BARRIER --> SWITCH_PMI
    MPIR_PMI_SPAWN --> SWITCH_PMI
    MPIR_PMI_NAMESERV --> SWITCH_PMI
    
    SWITCH_PMI --> PMI1_IMPL
    SWITCH_PMI --> PMI2_IMPL
    SWITCH_PMI --> PMIX_IMPL
    
    PMI1_IMPL --> PMI1_LIB
    PMI2_IMPL --> PMI2_LIB
    PMIX_IMPL --> PMIX_LIB
```

Sources: [src/util/mpir_pmi.c:83-97](), [src/include/mpir_pmi.h:1-133]()

## PMI Version Support

MPICH supports three PMI interface versions, selected at runtime using the `MPIR_CVAR_PMI_VERSION` configuration variable:

| Version | Library | Description |
|---------|---------|-------------|
| PMI1 | `libpmi.so` | Original PMI interface with basic KVS and barrier operations |
| PMI2 | `libpmi2.so` | Enhanced interface with improved performance and node-local operations |
| PMIx | `libpmix.so` | Modern standard with advanced features like binary data and hardware topology |

**PMI Version Selection Logic**
```mermaid
graph TD
    START["check_MPIR_CVAR_PMI_VERSION()"]
    PMI1_CHECK{"PMI1 enabled?"}
    PMI2_CHECK{"PMI2 enabled?"}
    PMIX_CHECK{"PMIx enabled?"}
    PMI1_SET["Use PMI1"]
    PMI2_SET["Use PMI2"]
    PMIX_SET["Use PMIx"]
    ERROR["MPI_ERR_INTERN"]
    
    START --> PMI1_CHECK
    PMI1_CHECK -->|No| PMI2_CHECK
    PMI1_CHECK -->|Yes| PMI1_SET
    PMI2_CHECK -->|No| PMIX_CHECK
    PMI2_CHECK -->|Yes| PMI2_SET
    PMIX_CHECK -->|No| ERROR
    PMIX_CHECK -->|Yes| PMIX_SET
```

Sources: [src/util/mpir_pmi.c:100-130]()

## Core Functionality

### Initialization and Finalization

The PMI interface handles MPI process lifecycle management:

- **`MPIR_pmi_init()`**: Initializes PMI connection, gets rank/size, builds node topology
- **`MPIR_pmi_finalize()`**: Delays actual PMI finalization until process exit
- **`MPIR_pmi_abort()`**: Aborts the MPI job with error message

```c
// Key initialization steps
int MPIR_pmi_init(void) {
    // Select PMI version based on MPIR_CVAR_PMI_VERSION
    // Call version-specific init (pmi1_init/pmi2_init/pmix_init)
    // Build node topology and process mapping
    // Register exit handler for delayed finalization
}
```

Sources: [src/util/mpir_pmi.c:145-232](), [src/include/mpir_pmi.h:47-50]()

### Key-Value Store Operations

PMI provides a distributed key-value store for exchanging process information:

| Function | Purpose |
|----------|---------|
| `MPIR_pmi_kvs_put()` | Store key-value pair in global namespace |
| `MPIR_pmi_kvs_get()` | Retrieve value by key, optionally from specific source |
| `MPIR_pmi_kvs_parent_get()` | Get value from parent process (for spawned processes) |

For large binary data, the implementation includes automatic segmentation and hex encoding.

Sources: [src/util/mpir_pmi.c:289-322](), [src/util/mpir_pmi.c:432-538]()

### Collective Operations

PMI supports various collective communication patterns during initialization:

- **`MPIR_pmi_barrier()`**: Global barrier with data collection
- **`MPIR_pmi_barrier_local()`**: Node-local barrier
- **`MPIR_pmi_barrier_group()`**: Barrier over process subset
- **`MPIR_pmi_bcast()`**: Broadcast within domain (all/local/node-roots)
- **`MPIR_pmi_allgather()`**: All-gather within domain

**PMI Domain Types**
```mermaid
graph LR
    subgraph "MPIR_PMI_DOMAIN Types"
        ALL["MPIR_PMI_DOMAIN_ALL<br/>All processes"]
        LOCAL["MPIR_PMI_DOMAIN_LOCAL<br/>Node-local processes"]
        ROOTS["MPIR_PMI_DOMAIN_NODE_ROOTS<br/>One per node"]
    end
    
    subgraph "Use Cases"
        BOOTSTRAP["Process bootstrap"]
        NODEINFO["Node topology exchange"]
        LEADERSHIP["Node leader coordination"]
    end
    
    ALL --> BOOTSTRAP
    LOCAL --> NODEINFO
    ROOTS --> LEADERSHIP
```

Sources: [src/util/mpir_pmi.c:375-682](), [src/include/mpir_pmi.h:31-36]()

### Process Spawning

`MPIR_pmi_spawn_multiple()` enables dynamic process creation with support for:
- Multiple executable commands
- Command-line arguments per process
- Environment variables
- Process placement hints
- Pre-populated key-value pairs

Sources: [src/util/mpir_pmi.c:817-839](), [src/include/mpir_pmi.h:115-118]()

### Name Service

PMI provides a simple name service for publishing and discovering connection information:

- **`MPIR_pmi_publish()`**: Publish name-port mapping
- **`MPIR_pmi_lookup()`**: Look up port by name
- **`MPIR_pmi_unpublish()`**: Remove published name

Sources: [src/util/mpir_pmi.c:841-864](), [src/nameserv/pmi/pmi_nameserv.c:32-62]()

## Key Data Structures

### PMI Configuration Variables

The PMI interface uses several configuration variables defined in [src/util/mpir_pmi.c:17-42]():

```c
MPIR_CVAR_PMI_VERSION        // PMI version selection (1, 2, or x)
MPIR_CVAR_PMI_DISABLE_GROUP  // Disable group operations if unsupported
```

### PMI Keyval Structure

```c
typedef struct MPIR_PMI_KEYVAL {
    const char *key;
    char *val;
} MPIR_PMI_KEYVAL_t;
```

### Static Variables

The implementation maintains several static variables:
- `pmi_version`, `pmi_subversion`: Version information
- `pmi_max_key_size`, `pmi_max_val_size`: Size limits
- `pmi_kvs_name`: Job identifier string
- `pmi_hostname`: Host name hint

Sources: [src/util/mpir_pmi.c:68-77](), [src/include/mpir_pmi.h:38-42]()

## Implementation Details

### Version Dispatch Mechanism

The core dispatch logic uses the `SWITCH_PMI` macro to route calls to version-specific implementations:

```c
#define SWITCH_PMI(call_pmi1, call_pmi2, call_pmix) \
    switch (MPIR_CVAR_PMI_VERSION) { \
        case MPIR_CVAR_PMI_VERSION_1: call_pmi1; break; \
        case MPIR_CVAR_PMI_VERSION_2: call_pmi2; break; \
        case MPIR_CVAR_PMI_VERSION_x: call_pmix; break; \
        default: MPIR_Assert(0); break; \
    }
```

**Version-Specific Function Mapping**
```mermaid
graph TB
    subgraph "Common Interface"
        PUT["MPIR_pmi_kvs_put()"]
        GET["MPIR_pmi_kvs_get()"]
        BARRIER["MPIR_pmi_barrier()"]
        INIT["MPIR_pmi_init()"]
    end
    
    subgraph "PMI1 Implementation"
        PMI1_PUT["pmi1_put()<br/>PMI_KVS_Put()"]
        PMI1_GET["pmi1_get()<br/>PMI_KVS_Get()"]
        PMI1_BARRIER["pmi1_barrier()<br/>PMI_Barrier()"]
        PMI1_INIT["pmi1_init()<br/>PMI_Init()"]
    end
    
    subgraph "PMI2 Implementation"
        PMI2_PUT["pmi2_put()<br/>PMI2_KVS_Put()"]
        PMI2_GET["pmi2_get()<br/>PMI2_KVS_Get()"]
        PMI2_BARRIER["pmi2_barrier()<br/>PMI2_KVS_Fence()"]
        PMI2_INIT["pmi2_init()<br/>PMI2_Init()"]
    end
    
    subgraph "PMIx Implementation"
        PMIX_PUT["pmix_put()<br/>PMIx_Put()"]
        PMIX_GET["pmix_get()<br/>PMIx_Get()"]
        PMIX_BARRIER["pmix_barrier()<br/>PMIx_Fence()"]
        PMIX_INIT["pmix_init()<br/>PMIx_Init()"]
    end
    
    PUT --> PMI1_PUT
    PUT --> PMI2_PUT
    PUT --> PMIX_PUT
    
    GET --> PMI1_GET
    GET --> PMI2_GET
    GET --> PMIX_GET
    
    BARRIER --> PMI1_BARRIER
    BARRIER --> PMI2_BARRIER
    BARRIER --> PMIX_BARRIER
    
    INIT --> PMI1_INIT
    INIT --> PMI2_INIT
    INIT --> PMIX_INIT
```

Sources: [src/util/mpir_pmi.c:83-97](), [src/util/mpir_pmi1.inc:8-289](), [src/util/mpir_pmi2.inc:12-305](), [src/util/mpir_pmix.inc:38-1049]()

### Binary Data Handling

For PMI1 and PMI2, binary data is handled through hex encoding and segmentation when values exceed size limits. PMIx supports native binary objects through `PMIX_BYTE_OBJECT` type.

### Error Handling

PMI operations return MPI error codes. The implementation includes comprehensive error message definitions in [src/pmi/errnames.txt:1-129]() covering all PMI versions.

### Hardware Topology Integration

For PMIx, the interface includes hardware topology support through `MPIR_pmi_load_hwloc_topology()`, which can load topology information from the PMI server or fall back to local detection.

Sources: [src/util/mpir_pmi.c:915-953](), [src/util/mpir_pmix.inc:923-957]()

---

# Page: Hydra Process Manager

# Hydra Process Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pm/hydra/lib/hydra.h](src/pm/hydra/lib/hydra.h)
- [src/pm/hydra/lib/pmiserv_common.c](src/pm/hydra/lib/pmiserv_common.c)
- [src/pm/hydra/lib/pmiserv_common.h](src/pm/hydra/lib/pmiserv_common.h)
- [src/pm/hydra/lib/tools/topo/hwloc/topo_hwloc.c](src/pm/hydra/lib/tools/topo/hwloc/topo_hwloc.c)
- [src/pm/hydra/lib/tools/topo/hwloc/topo_hwloc.h](src/pm/hydra/lib/tools/topo/hwloc/topo_hwloc.h)
- [src/pm/hydra/lib/tools/topo/topo.c](src/pm/hydra/lib/tools/topo/topo.c)
- [src/pm/hydra/lib/tools/topo/topo.h](src/pm/hydra/lib/tools/topo/topo.h)
- [src/pm/hydra/lib/utils/alloc.c](src/pm/hydra/lib/utils/alloc.c)
- [src/pm/hydra/mpiexec/get_parameters.c](src/pm/hydra/mpiexec/get_parameters.c)
- [src/pm/hydra/mpiexec/hydra_server.h](src/pm/hydra/mpiexec/hydra_server.h)
- [src/pm/hydra/mpiexec/mpiexec.c](src/pm/hydra/mpiexec/mpiexec.c)
- [src/pm/hydra/mpiexec/options.c](src/pm/hydra/mpiexec/options.c)
- [src/pm/hydra/mpiexec/pg.c](src/pm/hydra/mpiexec/pg.c)
- [src/pm/hydra/mpiexec/pmiserv_cb.c](src/pm/hydra/mpiexec/pmiserv_cb.c)
- [src/pm/hydra/mpiexec/pmiserv_kvs.c](src/pm/hydra/mpiexec/pmiserv_kvs.c)
- [src/pm/hydra/mpiexec/pmiserv_misc.c](src/pm/hydra/mpiexec/pmiserv_misc.c)
- [src/pm/hydra/mpiexec/pmiserv_pmci.c](src/pm/hydra/mpiexec/pmiserv_pmci.c)
- [src/pm/hydra/mpiexec/pmiserv_pmi.c](src/pm/hydra/mpiexec/pmiserv_pmi.c)
- [src/pm/hydra/mpiexec/pmiserv_pmi.h](src/pm/hydra/mpiexec/pmiserv_pmi.h)
- [src/pm/hydra/mpiexec/pmiserv_publish.c](src/pm/hydra/mpiexec/pmiserv_publish.c)
- [src/pm/hydra/mpiexec/pmiserv_spawn.c](src/pm/hydra/mpiexec/pmiserv_spawn.c)
- [src/pm/hydra/mpiexec/pmiserv_utils.c](src/pm/hydra/mpiexec/pmiserv_utils.c)
- [src/pm/hydra/mpiexec/pmiserv_utils.h](src/pm/hydra/mpiexec/pmiserv_utils.h)
- [src/pm/hydra/mpiexec/uiu.c](src/pm/hydra/mpiexec/uiu.c)
- [src/pm/hydra/proxy/Makefile.mk](src/pm/hydra/proxy/Makefile.mk)
- [src/pm/hydra/proxy/pmip.c](src/pm/hydra/proxy/pmip.c)
- [src/pm/hydra/proxy/pmip.h](src/pm/hydra/proxy/pmip.h)
- [src/pm/hydra/proxy/pmip_barrier.c](src/pm/hydra/proxy/pmip_barrier.c)
- [src/pm/hydra/proxy/pmip_cb.c](src/pm/hydra/proxy/pmip_cb.c)
- [src/pm/hydra/proxy/pmip_pg.c](src/pm/hydra/proxy/pmip_pg.c)
- [src/pm/hydra/proxy/pmip_pmi.c](src/pm/hydra/proxy/pmip_pmi.c)
- [src/pm/hydra/proxy/pmip_pmi.h](src/pm/hydra/proxy/pmip_pmi.h)
- [src/pm/hydra/proxy/pmip_utils.c](src/pm/hydra/proxy/pmip_utils.c)

</details>



## Purpose and Scope

Hydra is MPICH's default process manager responsible for launching, monitoring, and coordinating MPI processes across distributed computing environments. It provides a hierarchical process management architecture where `mpiexec` serves as the central coordinator, proxy processes (`pmip`) manage local groups of MPI processes, and the Process Management Interface (PMI) facilitates inter-process communication and coordination.

For information about PMI interface abstractions, see [PMI Interface](#5.1). For details about the underlying communication devices used by MPI processes after startup, see [Communication Devices](#3).

## Architecture Overview

Hydra employs a three-tier hierarchical architecture designed to scale across large distributed systems:

```mermaid
graph TB
    subgraph "Launch Node"
        MPIEXEC["mpiexec<br/>(HYD_server_info)"]
        LAUNCHER["Bootstrap Launcher<br/>(HYDT_bsci)"]
    end
    
    subgraph "Remote Node 1"
        PROXY1["hydra_pmi_proxy<br/>(HYD_pmcd_pmip)"]
        PROC1A["MPI Process 0"]
        PROC1B["MPI Process 1"]
    end
    
    subgraph "Remote Node 2"
        PROXY2["hydra_pmi_proxy<br/>(HYD_pmcd_pmip)"]
        PROC2A["MPI Process 2"]
        PROC2B["MPI Process 3"]
    end
    
    subgraph "Communication Protocols"
        CONTROL["Control Protocol<br/>(HYD_pmcd_hdr)"]
        PMI_PROTO["PMI Wire Protocol<br/>(PMIU_cmd)"]
    end
    
    MPIEXEC -->|"launches via"| LAUNCHER
    LAUNCHER -->|"ssh/slurm/etc"| PROXY1
    LAUNCHER -->|"ssh/slurm/etc"| PROXY2
    
    MPIEXEC <-->|CONTROL| PROXY1
    MPIEXEC <-->|CONTROL| PROXY2
    
    PROXY1 -->|"fork/exec"| PROC1A
    PROXY1 -->|"fork/exec"| PROC1B
    PROXY2 -->|"fork/exec"| PROC2A
    PROXY2 -->|"fork/exec"| PROC2B
    
    PROXY1 <-->|PMI_PROTO| PROC1A
    PROXY1 <-->|PMI_PROTO| PROC1B
    PROXY2 <-->|PMI_PROTO| PROC2A
    PROXY2 <-->|PMI_PROTO| PROC2B
```

Sources: [src/pm/hydra/mpiexec/mpiexec.c:24-311](), [src/pm/hydra/proxy/pmip.c:65-232](), [src/pm/hydra/lib/pmiserv_common.h:19-75]()

## Core Components

### mpiexec Server

The `mpiexec` process serves as the central coordinator and implements the `HYD_server_info_s` structure for managing global state:

| Component | Structure/Function | Purpose |
|-----------|-------------------|---------|
| Command Line Parser | `HYD_uii_mpx_get_parameters()` | Parse user arguments and configuration |
| Process Group Manager | `PMISERV_pg_by_id()` | Manage multiple process groups |
| Bootstrap Interface | `HYDT_bsci_init()` | Interface to various launchers |
| Control Server | `HYD_pmcd_pmiserv_control_listen_cb()` | Accept proxy connections |
| PMI Server | `HYD_pmiserv_*()` functions | Handle PMI protocol requests |

```mermaid
graph LR
    subgraph "mpiexec Process Structure"
        SERVER_INFO["HYD_server_info<br/>(global state)"]
        PG_LIST["Process Groups<br/>(HYD_pg[])"]
        PROXY_LIST["Proxy List<br/>(HYD_proxy[])"]
        NODE_LIST["Node List<br/>(HYD_node[])"]
        
        SERVER_INFO --> PG_LIST
        PG_LIST --> PROXY_LIST
        PROXY_LIST --> NODE_LIST
    end
    
    subgraph "Key Functions"
        MAIN["main()<br/>mpiexec.c:24"]
        LAUNCH["HYD_pmci_launch_procs()"]
        WAIT["HYD_pmci_wait_for_completion()"]
        
        MAIN --> LAUNCH
        LAUNCH --> WAIT
    end
```

Sources: [src/pm/hydra/mpiexec/mpiexec.c:24-311](), [src/pm/hydra/mpiexec/hydra_server.h:55-89]()

### Proxy Processes (pmip)

Each proxy process (`hydra_pmi_proxy`) manages a subset of MPI processes on a specific node and maintains state in the `HYD_pmcd_pmip_s` structure:

| Component | Structure/Function | Purpose |
|-----------|-------------------|---------|
| Upstream Connection | `HYD_pmcd_pmip.upstream` | Communication with mpiexec |
| Process Management | `pmip_pg` and `pmip_downstream[]` | Track local MPI processes |
| PMI Handling | `handle_pmi_cmd()` | Process PMI requests from children |
| I/O Forwarding | `stdout_cb()`, `stderr_cb()` | Forward process output |

```mermaid
graph TB
    subgraph "Proxy Process (pmip) Architecture"
        PMIP_MAIN["pmip main()<br/>pmip.c:65"]
        UPSTREAM["Upstream Control<br/>(server connection)"]
        
        subgraph "Process Groups"
            PG["pmip_pg<br/>(process group)"]
            DOWNSTREAM["pmip_downstream[]<br/>(child processes)"]
        end
        
        subgraph "Communication Handlers"
            CONTROL_CB["HYD_pmcd_pmip_control_cmd_cb()"]
            PMI_CB["pmi_cb()"]
            STDOUT_CB["stdout_cb()"]
        end
        
        PMIP_MAIN --> UPSTREAM
        PMIP_MAIN --> PG
        PG --> DOWNSTREAM
        
        UPSTREAM --> CONTROL_CB
        DOWNSTREAM --> PMI_CB
        DOWNSTREAM --> STDOUT_CB
    end
```

Sources: [src/pm/hydra/proxy/pmip.c:65-232](), [src/pm/hydra/proxy/pmip.h:21-220](), [src/pm/hydra/proxy/pmip_cb.c:477-562]()

## Process Lifecycle

### Launch Sequence

The process launch follows a coordinated sequence across the Hydra hierarchy:

```mermaid
sequenceDiagram
    participant User
    participant mpiexec
    participant Launcher
    participant Proxy
    participant MPI_Process
    
    User->>mpiexec: mpiexec -np 4 ./app
    mpiexec->>mpiexec: Parse arguments<br/>HYD_uii_mpx_get_parameters()
    mpiexec->>mpiexec: Create process groups<br/>PMISERV_pg_alloc()
    mpiexec->>mpiexec: Setup control server<br/>HYD_control_listen()
    
    mpiexec->>Launcher: Launch proxies<br/>HYDT_bsci_launch()
    Launcher->>Proxy: ssh/slurm exec hydra_pmi_proxy
    
    Proxy->>mpiexec: Connect control socket<br/>HYD_pmcd_init_hdr
    mpiexec->>Proxy: Send exec info<br/>CMD_PROC_INFO
    
    Proxy->>Proxy: Parse proc info<br/>procinfo()
    Proxy->>MPI_Process: fork/exec application<br/>launch_procs()
    
    MPI_Process->>Proxy: PMI_Init<br/>via PMI_FD or PMI_PORT
    Proxy->>mpiexec: Forward PMI requests<br/>CMD_PMI
    mpiexec->>Proxy: PMI responses<br/>CMD_PMI_RESPONSE
    Proxy->>MPI_Process: PMI responses
```

Sources: [src/pm/hydra/mpiexec/mpiexec.c:255-261](), [src/pm/hydra/proxy/pmip_cb.c:573-598](), [src/pm/hydra/proxy/pmip_cb.c:741-1162]()

### Process Group Management

Hydra organizes processes into process groups (`HYD_pg`) and tracks them using the `pmip_pg` structure in proxies:

```mermaid
graph TB
    subgraph "Process Group Hierarchy"
        PG0["Process Group 0<br/>(pgid=0, main job)"]
        PG1["Process Group 1<br/>(pgid=1, spawned)"]
        
        subgraph "PG0 Proxies"
            PROXY0["Proxy 0<br/>(proxy_id=0)"]
            PROXY1["Proxy 1<br/>(proxy_id=1)"]
        end
        
        subgraph "MPI Processes"
            PROC0["Rank 0<br/>(pmi_rank=0)"]
            PROC1["Rank 1<br/>(pmi_rank=1)"]
            PROC2["Rank 2<br/>(pmi_rank=2)"]
            PROC3["Rank 3<br/>(pmi_rank=3)"]
        end
        
        PG0 --> PROXY0
        PG0 --> PROXY1
        
        PROXY0 --> PROC0
        PROXY0 --> PROC1
        PROXY1 --> PROC2
        PROXY1 --> PROC3
    end
```

Sources: [src/pm/hydra/proxy/pmip_pg.c:55-84](), [src/pm/hydra/mpiexec/pg.c:15-89]()

## Communication Protocols

### Control Protocol

The control protocol uses the `HYD_pmcd_hdr` structure for communication between mpiexec and proxies:

| Command | Direction | Purpose |
|---------|-----------|---------|
| `CMD_PROC_INFO` | mpiexec → proxy | Send process launch information |
| `CMD_PID_LIST` | proxy → mpiexec | Report launched process PIDs |
| `CMD_PMI` | proxy → mpiexec | Forward PMI requests |
| `CMD_PMI_RESPONSE` | mpiexec → proxy | Send PMI responses |
| `CMD_EXIT_STATUS` | proxy → mpiexec | Report process exit codes |
| `CMD_STDOUT/STDERR` | proxy → mpiexec | Forward process output |

```mermaid
graph LR
    subgraph "Control Message Flow"
        MPIEXEC["mpiexec<br/>pmiserv_cb.c"]
        PROXY["proxy<br/>pmip_cb.c"]
        
        MPIEXEC -->|"CMD_PROC_INFO<br/>send_hdr_downstream()"| PROXY
        PROXY -->|"CMD_PID_LIST<br/>PMIP_send_hdr_upstream()"| MPIEXEC
        PROXY -->|"CMD_PMI<br/>handle_pmi_cmd()"| MPIEXEC
        MPIEXEC -->|"CMD_PMI_RESPONSE<br/>HYD_pmiserv_pmi_reply()"| PROXY
        PROXY -->|"CMD_EXIT_STATUS<br/>pg_exit()"| MPIEXEC
    end
```

Sources: [src/pm/hydra/lib/pmiserv_common.h:29-68](), [src/pm/hydra/mpiexec/pmiserv_cb.c:270-471](), [src/pm/hydra/proxy/pmip_cb.c:17-48]()

### PMI Wire Protocol

PMI communication between proxies and MPI processes uses text-based wire protocols with two versions:

| Version | Format | Example |
|---------|--------|---------|
| PMI-1 | `cmd=xxx attr1=val1 attr2=val2\n` | `cmd=init pmi_version=1 pmi_subversion=1\n` |
| PMI-2 | `length cmd=xxx;attr1=val1;attr2=val2;` | `000042 cmd=init;pmi_version=2;pmi_subversion=0;` |

```mermaid
graph TB
    subgraph "PMI Command Processing"
        MPI_APP["MPI Application"]
        PROXY_PMI["Proxy PMI Handler<br/>handle_pmi_cmd()"]
        SERVER_PMI["Server PMI Handler<br/>HYD_pmiserv_*()"]
        
        subgraph "PMI Commands"
            INIT["fn_init()"]
            PUT["fn_put()"]
            GET["fn_get()"]
            BARRIER["fn_barrier_in()"]
            FINALIZE["fn_finalize()"]
        end
        
        MPI_APP -->|"PMI wire protocol"| PROXY_PMI
        PROXY_PMI --> INIT
        PROXY_PMI --> PUT
        PROXY_PMI --> GET
        PROXY_PMI --> BARRIER
        PROXY_PMI --> FINALIZE
        
        PROXY_PMI <-->|"CMD_PMI"| SERVER_PMI
    end
```

Sources: [src/pm/hydra/proxy/pmip_cb.c:105-195](), [src/pm/hydra/proxy/pmip_pmi.c:207-852](), [src/pm/hydra/lib/pmiserv_common.c:41-94]()

## Implementation Details

### Bootstrap System Integration

Hydra supports multiple launcher backends through the bootstrap system interface (`HYDT_bsci`):

| Launcher | Implementation | Use Case |
|----------|----------------|----------|
| `ssh` | `hydt_bscd_ssh.c` | General purpose, small clusters |
| `slurm` | `hydt_bscd_slurm.c` | SLURM resource manager |
| `pbs` | `hydt_bscd_pbs.c` | PBS/Torque resource manager |
| `user` | `hydt_bscd_user.c` | User-provided host list |

### Memory and Resource Management

The proxy processes carefully manage downstream process lifecycle and resource cleanup:

```mermaid
graph TB
    subgraph "Resource Management in Proxy"
        LAUNCH["launch_procs()<br/>pmip_cb.c:741"]
        MONITOR["Process Monitoring<br/>waitpid() loop"]
        CLEANUP["Resource Cleanup"]
        
        subgraph "Process State Tracking"
            DOWNSTREAM["pmip_downstream[]"]
            PID["Process PIDs"]
            EXIT_STATUS["Exit Status"]
            FDS["File Descriptors<br/>(stdin/stdout/stderr)"]
        end
        
        LAUNCH --> DOWNSTREAM
        DOWNSTREAM --> PID
        DOWNSTREAM --> EXIT_STATUS
        DOWNSTREAM --> FDS
        
        MONITOR --> EXIT_STATUS
        EXIT_STATUS --> CLEANUP
    end
```

Sources: [src/pm/hydra/proxy/pmip_cb.c:741-1162](), [src/pm/hydra/proxy/pmip.c:135-187](), [src/pm/hydra/proxy/pmip_pg.c:11-31]()

### Error Handling and Signal Management

Hydra implements comprehensive error handling and signal propagation:

- **Signal forwarding**: Signals to mpiexec are propagated to all proxies and MPI processes
- **Auto-cleanup**: Failed processes trigger cleanup of the entire job (configurable)
- **Graceful shutdown**: PMI finalize messages coordinate orderly termination

Sources: [src/pm/hydra/mpiexec/mpiexec.c:369-398](), [src/pm/hydra/proxy/pmip.c:47-61](), [src/pm/hydra/proxy/pmip_cb.c:296-348]()

---

# Page: Testing and Validation

# Testing and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/mpi/.gitignore](test/mpi/.gitignore)
- [test/mpi/coll/Makefile.am](test/mpi/coll/Makefile.am)
- [test/mpi/coll/allgather_gpu.c](test/mpi/coll/allgather_gpu.c)
- [test/mpi/coll/allgatherv_gpu.c](test/mpi/coll/allgatherv_gpu.c)
- [test/mpi/coll/allred_float.c](test/mpi/coll/allred_float.c)
- [test/mpi/coll/alltoall_gpu.c](test/mpi/coll/alltoall_gpu.c)
- [test/mpi/coll/bcast_gpu.c](test/mpi/coll/bcast_gpu.c)
- [test/mpi/coll/coll_large.c](test/mpi/coll/coll_large.c)
- [test/mpi/coll/neighb_alltoallw2.c](test/mpi/coll/neighb_alltoallw2.c)
- [test/mpi/coll/p_inactive.c](test/mpi/coll/p_inactive.c)
- [test/mpi/coll/testlist.gpu](test/mpi/coll/testlist.gpu)
- [test/mpi/coll/testlist.in](test/mpi/coll/testlist.in)
- [test/mpi/coll/uoplong.c](test/mpi/coll/uoplong.c)
- [test/mpi/datatype/type_large.c](test/mpi/datatype/type_large.c)
- [test/mpi/maint/jenkins/set_xfail.py](test/mpi/maint/jenkins/set_xfail.py)
- [test/mpi/maint/jenkins/xfail.conf](test/mpi/maint/jenkins/xfail.conf)
- [test/mpi/pt2pt/Makefile.am](test/mpi/pt2pt/Makefile.am)
- [test/mpi/pt2pt/huge_dupcomm.c](test/mpi/pt2pt/huge_dupcomm.c)
- [test/mpi/pt2pt/huge_ssend.c](test/mpi/pt2pt/huge_ssend.c)
- [test/mpi/pt2pt/huge_underflow.c](test/mpi/pt2pt/huge_underflow.c)
- [test/mpi/pt2pt/icprobe.c](test/mpi/pt2pt/icprobe.c)
- [test/mpi/pt2pt/icsend.c](test/mpi/pt2pt/icsend.c)
- [test/mpi/pt2pt/inactivereq.c](test/mpi/pt2pt/inactivereq.c)
- [test/mpi/pt2pt/large_tag.c](test/mpi/pt2pt/large_tag.c)
- [test/mpi/pt2pt/many_isend.c](test/mpi/pt2pt/many_isend.c)
- [test/mpi/pt2pt/multi_psend_derived.c](test/mpi/pt2pt/multi_psend_derived.c)
- [test/mpi/pt2pt/pipeline.c](test/mpi/pt2pt/pipeline.c)
- [test/mpi/pt2pt/pt2pt_large.c](test/mpi/pt2pt/pt2pt_large.c)
- [test/mpi/pt2pt/recvnull.c](test/mpi/pt2pt/recvnull.c)
- [test/mpi/pt2pt/send_tests.c](test/mpi/pt2pt/send_tests.c)
- [test/mpi/pt2pt/testlist.gpu](test/mpi/pt2pt/testlist.gpu)
- [test/mpi/pt2pt/testlist.in](test/mpi/pt2pt/testlist.in)
- [test/mpi/rma/rma_contig.c](test/mpi/rma/rma_contig.c)
- [test/mpi/rma/testlist.gpu](test/mpi/rma/testlist.gpu)

</details>



The MPICH Testing and Validation system provides a comprehensive infrastructure for verifying the correctness, performance, and compliance of the MPICH implementation with the MPI standard. This document describes the testing framework, validation strategies, expected failure handling, and continuous integration support that ensure MPICH's quality and reliability across diverse platforms and configurations.

## Overview of Testing and Validation

The MPICH testing and validation system consists of thousands of individual tests that verify different aspects of the MPI implementation, along with sophisticated validation strategies and continuous integration support. Tests are organized by functionality categories (point-to-point communication, collectives, etc.) and support various testing configurations such as different message sizes, data types, and memory types (host/device). The system includes expected failure handling for known issues and platform-specific quirks, enabling comprehensive validation across diverse environments.

```mermaid
flowchart TD
    subgraph "Test Categories"
        direction TB
        pt2pt["Point-to-Point Tests"]
        coll["Collective Operation Tests"]
        datatype["Datatype Tests"]
        rma["Remote Memory Access Tests"]
        comm["Communicator Tests"]
        spawn["Process Spawn Tests"]
        err["Error Handling Tests"]
        ft["Fault Tolerance Tests"]
        io["I/O Tests"]
        gpu["GPU Tests"]
    end

    subgraph "Test Configuration"
        direction TB
        sizes["Message Sizes<br/>(small/medium/large)"]
        types["Data Types<br/>(basic/derived)"]
        memtypes["Memory Types<br/>(host/device)"]
        comms["Communicator Types<br/>(intra/inter)"]
        counts["Element Counts<br/>(incl. large counts)"]
    end

    subgraph "Test Execution"
        direction TB
        testlists["Testlist Files"]
        mtest["MTest Framework"]
        dtp["DTP (Datatype Pool)"]
        runtests["Test Runner"]
    end

    pt2pt --> testlists
    coll --> testlists
    datatype --> testlists
    rma --> testlists
    comm --> testlists
    spawn --> testlists
    err --> testlists
    ft --> testlists
    io --> testlists
    gpu --> testlists

    sizes --> mtest
    types --> mtest
    memtypes --> mtest
    comms --> mtest
    counts --> mtest

    testlists --> runtests
    mtest --> runtests
    dtp --> runtests
```

Sources:
- [test/mpi/.gitignore:1-1560]()
- [test/mpi/coll/testlist.in:1-230]()
- [test/mpi/pt2pt/testlist.in:1-84]()
- [test/mpi/coll/testlist.gpu:1-43]()
- [test/mpi/pt2pt/testlist.gpu:1-23]()

## Test Directory Structure

The tests are organized into directories by MPI functionality categories:

| Directory | Purpose |
|-----------|---------|
| `pt2pt` | Point-to-point communication tests |
| `coll` | Collective operations tests |
| `rma` | Remote memory access tests |
| `datatype` | Datatype handling tests |
| `comm` | Communicator management tests |
| `spawn` | Process creation and management tests |
| `errors` | Error handling tests |
| `f77`, `f90`, `f08` | Fortran interface tests |
| `cxx` | C++ interface tests |
| `io` | I/O tests |
| `threads` | Thread safety tests |
| `perf` | Performance benchmarks |

Sources:
- [test/mpi/.gitignore:1-1560]()

## Test Definition and Execution

### Testlist Files

Tests are defined in testlist files that specify which tests to run and their parameters. Each line in a testlist file defines a single test run with the following format:

```
<test_name> <num_processes> [arg=<value>]... [env=<env_var>=<value>]... [timeLimit=<seconds>] [mem=<MB>]
```

For example, from the collective operations testlist:

```
allred 4 arg=-count=10
allred 7 arg=-count=10
allred 4 arg=-count=100
allredmany 4
```

This runs the `allred` test with 4 and 7 processes and varying count values, followed by the `allredmany` test with 4 processes.

Special testlist files exist for specific environments:
- `testlist.gpu` - Tests specific to GPU acceleration
- `testlist.dtp` - Tests using the Datatype Pool (DTP) framework

Sources:
- [test/mpi/coll/testlist.in:1-230]()
- [test/mpi/pt2pt/testlist.in:1-84]()
- [test/mpi/coll/testlist.gpu:1-43]()
- [test/mpi/pt2pt/testlist.gpu:1-23]()

### Makefile Integration

Tests are built using automake-based Makefiles that define the test programs to be built. These Makefiles include common definitions from `Makefile_single.mtest` and often have custom build rules for specific tests that require special compilation flags.

```mermaid
flowchart LR
    subgraph "Test Building System"
        direction TB
        automake["Automake"]
        makefile_single["Makefile_single.mtest"]
        category_makefile["Category Makefile.am"]
        test_src["Test Source (.c)"]
        test_bin["Test Binary"]
    end

    automake --> category_makefile
    makefile_single --> category_makefile
    category_makefile --> test_bin
    test_src --> test_bin
```

Sources:
- [test/mpi/coll/Makefile.am:1-156]()
- [test/mpi/pt2pt/Makefile.am:1-79]()

## Test Support Frameworks

### MTest Framework

MTest is a utility framework that provides helper functions for test initialization, communication pattern creation, buffer management, and result reporting. Key functions include:

- `MTest_Init()` / `MTest_Finalize()` - Test initialization and cleanup
- `MTestGetIntracomm()` / `MTestGetIntercomm()` - Create test communicators
- `MTestPrintfMsg()` - Controlled test output
- `MTestMalloc()` / `MTestFree()` - Memory management for different memory types

Example usage from tests:

```c
MTest_Init(&argc, &argv);
// Test code here
MTest_Finalize(errs);
return MTestReturnValue(errs);
```

Sources:
- [test/mpi/pt2pt/multi_psend_derived.c:10-89]()
- [test/mpi/pt2pt/many_isend.c:10-73]()
- [test/mpi/coll/uoplong.c:6-114]()

### Datatype Pool (DTP) Framework

The DTP framework provides systematic testing of MPI operations across a wide variety of datatypes. It creates pools of different data types (basic, derived, nested) to test MPI functions with diverse data representations.

This is particularly important for thoroughly testing operations like send/receive and collectives with different data layouts.

Sources:
- [test/mpi/coll/allgather_gpu.c:10-119]()
- [test/mpi/pt2pt/pipeline.c:10-135]()

## Memory Type Testing

MPICH's testing framework has special support for testing with different memory types, particularly important for GPU-accelerated operations. Memory types include:

- Host memory (CPU)
- Registered host memory
- Device memory (GPU)
- Shared memory

Tests can specify different memory types for send and receive buffers to ensure proper handling of heterogeneous memory operations.

```mermaid
flowchart TD
    subgraph "Memory Type Testing Flow"
        direction TB
        testinit["Test Initialization"]
        allocmem["MTestMalloc(size, memtype, ...)"]
        setup["Set up test data in host memory"]
        copy["MTestCopyContent(host, device, ...)"]
        mpiop["Call MPI operation with device buffers"]
        copyback["MTestCopyContent(device, host, ...)"]
        verify["Verify results in host memory"]
    end

    testinit --> allocmem
    allocmem --> setup
    setup --> copy
    copy --> mpiop
    mpiop --> copyback
    copyback --> verify
```

Sources:
- [test/mpi/coll/allgather_gpu.c:48-94]()
- [test/mpi/coll/bcast_gpu.c:38-82]()
- [test/mpi/pt2pt/pipeline.c:43-113]()

## Test Categories and Special Tests

### Basic Functionality Tests

These tests verify that basic MPI operations work correctly under normal conditions. They typically use small messages and simple communicators.

Example: Basic point-to-point communication tests that verify send/receive operations.

Sources:
- [test/mpi/pt2pt/sendrecv1.c]()

### Edge Case Tests

These tests ensure that MPI functions handle extreme conditions correctly:

- Zero-count messages
- Very large messages
- Null processes
- Invalid requests

Example: The `huge_anysrc` test verifies handling of very large messages with wildcard receives:

Sources:
- [test/mpi/pt2pt/huge_anysrc.c:1-54]()
- [test/mpi/pt2pt/huge_dupcomm.c:1-61]()
- [test/mpi/pt2pt/huge_ssend.c:1-46]()
- [test/mpi/pt2pt/huge_underflow.c:1-51]()

### Large Count Tests

These tests verify handling of counts larger than INT_MAX, testing the large-count API extensions in MPI-4.0:

```c
MPI_Count count = (MPI_Count) INT_MAX + 100;
MPI_Send_c(sendbuf, count, datatype, dest, tag, comm);
```

Sources:
- [test/mpi/coll/coll_large.c:1-910]()
- [test/mpi/pt2pt/pt2pt_large.c:1-125]()
- [test/mpi/datatype/type_large.c:1-138]()

### GPU-Aware Tests

These tests verify MPI operations with GPU memory. They use different memory types for send and receive buffers to ensure proper handling of device memory.

```c
// Example GPU test pattern
MTestMalloc(count * size * sizeof(int), memtype, &sendbuf_h, &sendbuf, rank);
set_sendbuf(rank, size, count, sendbuf_h);
MTestCopyContent(sendbuf_h, sendbuf, count * size * sizeof(int), memtype);
MPI_Bcast(sendbuf, count, MPI_INT, root, comm);
MTestCopyContent(sendbuf, sendbuf_h, count * size * sizeof(int), memtype);
check_buf(size, count, &errs, sendbuf_h, root);
```

Sources:
- [test/mpi/coll/bcast_gpu.c:38-82]()
- [test/mpi/coll/allgather_gpu.c:48-94]()
- [test/mpi/coll/allgatherv_gpu.c:52-104]()
- [test/mpi/coll/alltoall_gpu.c:56-102]()

## Test Patterns

### Functional Test Pattern

Most tests follow a common pattern:

1. Initialize the MTest framework
2. Set up test parameters and buffers
3. Execute the MPI operation being tested
4. Verify the results
5. Clean up and report errors

Example from `allgather_gpu.c`:

```c
MTest_Init(&argc, &argv);
// Parse arguments
struct dtp_args dtp_args;
dtp_args_init(&dtp_args, MTEST_COLL_NOCOUNT, argc, argv);
while (dtp_args_get_next(&dtp_args)) {
    errs += test_allgather(dtp_args.u.coll.oddmem, dtp_args.u.coll.evenmem);
}
dtp_args_finalize(&dtp_args);
MTest_Finalize(errs);
return MTestReturnValue(errs);
```

Sources:
- [test/mpi/pt2pt/many_isend.c:18-72]()
- [test/mpi/coll/allgather_gpu.c:96-120]()

### Persistent Operations Test Pattern

Tests for persistent operations typically:
1. Create the persistent request
2. Start the operation
3. Wait for completion
4. Verify the results
5. Free the request

Sources:
- [test/mpi/pt2pt/multi_psend_derived.c:40-85]()
- [test/mpi/pt2pt/inactivereq.c:42-198]()
- [test/mpi/coll/p_inactive.c:15-80]()

## Adding New Tests

When adding a new test to MPICH, follow these guidelines:

1. Place the test in the appropriate category directory
2. Add the test to the corresponding Makefile.am
3. Add the test to the testlist file with appropriate parameters
4. Use the MTest framework for initialization and cleanup
5. For datatype testing, consider using the DTP framework
6. For GPU testing, use MTestMalloc/MTestFree and MTestCopyContent

## Testing Environment Variables

Many tests support environment variables to control their behavior. Common variables include:

| Environment Variable | Purpose |
|---------------------|---------|
| `MPIR_CVAR_*` | Control MPICH runtime configuration variables |
| `MPITEST_VERBOSE` | Control test verbosity level |
| `MTEST_GPU_VISIBILITY_AFFINITY` | Control GPU visibility to processes |

Sources:
- [test/mpi/pt2pt/testlist.in:4-6]()
- [test/mpi/coll/testlist.gpu:12-16]()

## Expected Failure Handling (XFAIL System)

MPICH includes a sophisticated expected failure system that allows tests to be marked as expected to fail under specific conditions. This enables comprehensive testing while accommodating known issues, platform limitations, and temporary regressions.

### XFAIL Configuration Format

The expected failure configuration is defined in `test/mpi/maint/jenkins/xfail.conf` using a condition-based syntax:

```
[jobname] [compiler] [jenkins_configure] [netmod] [queue] [regex] [ticket reference] [testlist]
```

Example configurations:
```
* * * ch4:ofi *         /^idup_comm_gen/ xfail=ticket3794        threads/comm/testlist
* * nofast * *          /^large_acc_flush_local/ xfail=issue4663 rma/testlist
* gnu debug ch3:tcp osx /^namepubx/             xfail=issue3506 cxx/spawn/testlist
```

### XFAIL Application Process

The `set_xfail.py` script processes XFAIL configurations and applies them to testlist files:

```mermaid
flowchart TD
    subgraph "XFAIL Processing Flow"
        direction TB
        xfail_conf["xfail.conf<br/>Configuration File"]
        parse_args["parse_args()<br/>Parse job parameters"]
        load_conf["load_xfail_conf()<br/>Load and match conditions"]
        apply_xfails["apply_xfails()<br/>Modify testlist files"]
        test_execution["Test Execution<br/>with expected failures"]
    end

    xfail_conf --> load_conf
    parse_args --> load_conf
    load_conf --> apply_xfails
    apply_xfails --> test_execution
```

### XFAIL Condition Types

| Condition | Purpose | Examples |
|-----------|---------|----------|
| `jobname` | Jenkins job pattern matching | `mpich-main-tcp`, `*-arm.*` |
| `compiler` | Compiler-specific issues | `gnu`, `solstudio`, `*` |
| `jenkins_configure` | Build configuration | `debug`, `asan`, `pmix` |
| `netmod` | Network module | `ch4:ofi`, `ch3:tcp`, `ch4:ucx` |
| `queue` | Platform/architecture | `ubuntu32`, `freebsd64`, `osx` |

Sources:
- [test/mpi/maint/jenkins/xfail.conf:1-124]()
- [test/mpi/maint/jenkins/set_xfail.py:1-141]()

## Continuous Integration and Jenkins Support

MPICH uses Jenkins for continuous integration with sophisticated job configuration and automated testing across multiple platforms and configurations.

### Jenkins Job States

The CI system tracks multiple state dimensions for each test run:

```mermaid
flowchart LR
    subgraph "Jenkins State Tracking"
        direction TB
        jobname["Job Name<br/>(e.g., mpich-main-tcp)"]
        compiler["Compiler<br/>(gnu, intel, clang)"]
        config["Jenkins Configure<br/>(debug, release, asan)"]
        netmod["Network Module<br/>(ch4:ofi, ch3:tcp)"]
        queue["Queue/Platform<br/>(ubuntu32, freebsd64)"]
    end

    jobname --> match_states
    compiler --> match_states
    config --> match_states
    netmod --> match_states
    queue --> match_states

    match_states["match_states()<br/>Condition Evaluation"] --> apply_xfail["Apply XFAIL Rules"]
```

### Platform-Specific Handling

The CI system handles platform-specific issues through targeted XFAIL rules:

- **32-bit Architectures**: Memory limitations for large count tests
- **ARM Platforms**: Performance-sensitive tests adjusted for slower hardware
- **macOS (OSX)**: C++ exception handling differences
- **FreeBSD**: Threading and mutex fairness issues
- **GPU Platforms**: Device-specific memory handling limitations

Example platform-specific rules:
```
# ARM servers performance adjustments
mpich-.*-arm.* * * * * /^sendflood /          xfail=ticket0       pt2pt/testlist
mpich-.*-arm.* * * * * /^nonblocking3 /       xfail=ticket0       coll/testlist

# 32-bit memory limitations
* * * * ubuntu32        /^getfence1 [0-9]* arg=-type=.* arg=-count=16000000/     xfail=ticket0   rma/testlist.dtp
```

Sources:
- [test/mpi/maint/jenkins/xfail.conf:44-51]()
- [test/mpi/maint/jenkins/xfail.conf:96-101]()
- [test/mpi/maint/jenkins/set_xfail.py:48-56]()

## Validation Strategies

### Multi-Dimensional Test Coverage

MPICH employs several validation strategies to ensure comprehensive coverage:

```mermaid
flowchart TD
    subgraph "Validation Dimensions"
        direction TB
        functionality["Functionality<br/>• Point-to-point<br/>• Collectives<br/>• RMA<br/>• Datatypes"]
        scale["Scale Testing<br/>• Small messages<br/>• Large messages<br/>• Large counts (>INT_MAX)"]
        memory["Memory Types<br/>• Host memory<br/>• Device memory<br/>• Shared memory"]
        platforms["Platform Coverage<br/>• x86/ARM<br/>• 32/64-bit<br/>• Multiple OS"]
        configs["Configuration Matrix<br/>• Debug/Release<br/>• Different netmods<br/>• Threading modes"]
    end

    functionality --> validation_matrix["Comprehensive<br/>Validation Matrix"]
    scale --> validation_matrix
    memory --> validation_matrix
    platforms --> validation_matrix
    configs --> validation_matrix
```

### Edge Case and Stress Testing

Specialized tests verify handling of extreme conditions:

- **Large Count Tests**: Verify MPI-4.0 large count APIs with counts > `INT_MAX`
- **Memory Stress Tests**: Test with very large messages and memory pressure
- **Zero-Count Operations**: Ensure proper handling of empty operations
- **Timeout and Cancellation**: Verify request cancellation and timeout handling

### GPU-Aware Validation

GPU testing uses systematic memory type combinations:

```mermaid
flowchart LR
    subgraph "GPU Memory Type Matrix"
        direction TB
        host_host["Host → Host"]
        host_device["Host → Device"]
        device_host["Device → Host"]
        device_device["Device → Device"]
        shared_shared["Shared → Shared"]
        reg_host["Registered Host"]
    end

    test_framework["GPU Test Framework"] --> host_host
    test_framework --> host_device
    test_framework --> device_host
    test_framework --> device_device
    test_framework --> shared_shared
    test_framework --> reg_host
```

Sources:
- [test/mpi/coll/testlist.gpu:21-36]()
- [test/mpi/pt2pt/testlist.gpu:5-20]()
- [test/mpi/coll/coll_large.c:143-181]()

## Running Tests and Validation

### Test Execution Modes

Tests can be executed in several modes depending on validation needs:

```mermaid
flowchart TD
    subgraph "Test Execution Modes"
        direction TB
        configure["./configure with<br/>test options"]
        make_build["make<br/>(build tests)"]
        individual["Individual Test<br/>./testname args"]
        suite["Test Suite<br/>make testing"]
        ci_mode["CI Mode<br/>Jenkins automation"]
        xfail_apply["set_xfail.py<br/>Apply expected failures"]
    end

    configure --> make_build
    make_build --> individual
    make_build --> suite
    make_build --> ci_mode
    ci_mode --> xfail_apply
    xfail_apply --> suite
```

### Validation Report Generation

The testing system generates comprehensive reports including:
- Pass/fail status for each test
- Expected failure tracking
- Performance metrics where applicable
- Platform-specific result summaries
- Regression detection

Sources:
- [test/mpi/.gitignore:4-5]()
- [test/mpi/maint/jenkins/set_xfail.py:93-122]()

## Special Test Types

### Non-blocking Collective Tests

These tests verify that non-blocking collective operations properly complete and provide the expected results:

```c
MPI_Request req;
MPI_Ibcast_c(buf, count, datatype, root, comm, &req);
MPI_Wait(&req, MPI_STATUS_IGNORE);
```

Sources:
- [test/mpi/coll/testlist.in:147-167]()
- [test/mpi/coll/coll_large.c:261-270]()

### Persistent Collective Tests

These tests verify the new persistent collective operations introduced in MPI-4.0:

```c
MPI_Request req;
MPI_Bcast_init(&a, 1, MPI_INT, 0, MPI_COMM_WORLD, MPI_INFO_NULL, &req);
MPI_Start(&req);
MPI_Wait(&req, &status);
MPI_Request_free(&req);
```

Sources:
- [test/mpi/coll/testlist.in:190-215]()
- [test/mpi/coll/p_inactive.c:15-80]()

### Neighborhood Collective Tests

These tests verify operations on virtual topologies:

Sources:
- [test/mpi/coll/testlist.in:169-176]()
- [test/mpi/coll/neighb_alltoallw2.c:13-74]()

---

# Page: Test Suite Framework

# Test Suite Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/mpi/.gitignore](test/mpi/.gitignore)
- [test/mpi/coll/Makefile.am](test/mpi/coll/Makefile.am)
- [test/mpi/coll/allgather_gpu.c](test/mpi/coll/allgather_gpu.c)
- [test/mpi/coll/allgatherv_gpu.c](test/mpi/coll/allgatherv_gpu.c)
- [test/mpi/coll/allred_float.c](test/mpi/coll/allred_float.c)
- [test/mpi/coll/alltoall_gpu.c](test/mpi/coll/alltoall_gpu.c)
- [test/mpi/coll/bcast_gpu.c](test/mpi/coll/bcast_gpu.c)
- [test/mpi/coll/coll_large.c](test/mpi/coll/coll_large.c)
- [test/mpi/coll/neighb_alltoallw2.c](test/mpi/coll/neighb_alltoallw2.c)
- [test/mpi/coll/p_inactive.c](test/mpi/coll/p_inactive.c)
- [test/mpi/coll/testlist.gpu](test/mpi/coll/testlist.gpu)
- [test/mpi/coll/testlist.in](test/mpi/coll/testlist.in)
- [test/mpi/coll/uoplong.c](test/mpi/coll/uoplong.c)
- [test/mpi/datatype/type_large.c](test/mpi/datatype/type_large.c)
- [test/mpi/maint/jenkins/set_xfail.py](test/mpi/maint/jenkins/set_xfail.py)
- [test/mpi/maint/jenkins/xfail.conf](test/mpi/maint/jenkins/xfail.conf)
- [test/mpi/pt2pt/Makefile.am](test/mpi/pt2pt/Makefile.am)
- [test/mpi/pt2pt/huge_dupcomm.c](test/mpi/pt2pt/huge_dupcomm.c)
- [test/mpi/pt2pt/huge_ssend.c](test/mpi/pt2pt/huge_ssend.c)
- [test/mpi/pt2pt/huge_underflow.c](test/mpi/pt2pt/huge_underflow.c)
- [test/mpi/pt2pt/icprobe.c](test/mpi/pt2pt/icprobe.c)
- [test/mpi/pt2pt/icsend.c](test/mpi/pt2pt/icsend.c)
- [test/mpi/pt2pt/inactivereq.c](test/mpi/pt2pt/inactivereq.c)
- [test/mpi/pt2pt/large_tag.c](test/mpi/pt2pt/large_tag.c)
- [test/mpi/pt2pt/many_isend.c](test/mpi/pt2pt/many_isend.c)
- [test/mpi/pt2pt/multi_psend_derived.c](test/mpi/pt2pt/multi_psend_derived.c)
- [test/mpi/pt2pt/pipeline.c](test/mpi/pt2pt/pipeline.c)
- [test/mpi/pt2pt/pt2pt_large.c](test/mpi/pt2pt/pt2pt_large.c)
- [test/mpi/pt2pt/recvnull.c](test/mpi/pt2pt/recvnull.c)
- [test/mpi/pt2pt/send_tests.c](test/mpi/pt2pt/send_tests.c)
- [test/mpi/pt2pt/testlist.gpu](test/mpi/pt2pt/testlist.gpu)
- [test/mpi/pt2pt/testlist.in](test/mpi/pt2pt/testlist.in)
- [test/mpi/rma/rma_contig.c](test/mpi/rma/rma_contig.c)
- [test/mpi/rma/testlist.gpu](test/mpi/rma/testlist.gpu)

</details>



The MPICH Test Suite Framework provides a comprehensive system for validating MPI implementation correctness across diverse configurations, platforms, and scenarios. This framework orchestrates test execution, handles expected failures, integrates with continuous integration systems, and supports specialized testing scenarios including GPU memory types and large count operations.

For information about Remote Memory Access testing specifically, see [RMA and Specialized Testing](#6.2).

## Test Organization and Structure

The test suite is organized into functional categories, each containing test programs, test specifications, and build configurations. The primary test categories include collective operations (`coll`), point-to-point communication (`pt2pt`), remote memory access (`rma`), datatypes (`datatype`), and others.

```mermaid
graph TB
    subgraph "Test Categories"
        COLL["coll/<br/>Collective Operations"]
        PT2PT["pt2pt/<br/>Point-to-Point"]
        RMA["rma/<br/>Remote Memory Access"]
        DATATYPE["datatype/<br/>Datatype Operations"]
        SPAWN["spawn/<br/>Process Management"]
        ERRORS["errors/<br/>Error Handling"]
    end
    
    subgraph "Test Components"
        SOURCE["*.c<br/>Test Source Files"]
        TESTLIST["testlist.in<br/>Test Specifications"]
        MAKEFILE["Makefile.am<br/>Build Configuration"]
        SPECIALLISTS["testlist.gpu<br/>testlist.dtp<br/>Specialized Lists"]
    end
    
    subgraph "Framework Infrastructure"
        MTEST["mpitest.h<br/>Test Utilities"]
        DTP["dtpools/<br/>Datatype Pools"]
        HARNESS["Test Execution<br/>Harness"]
    end
    
    COLL --> SOURCE
    COLL --> TESTLIST
    COLL --> MAKEFILE
    PT2PT --> SOURCE
    PT2PT --> TESTLIST
    PT2PT --> MAKEFILE
    
    SOURCE --> MTEST
    TESTLIST --> HARNESS
    SPECIALLISTS --> HARNESS
```

Each test category follows a consistent structure where `Makefile.am` defines buildable test programs, `testlist.in` specifies test execution parameters, and specialized testlists handle specific scenarios like GPU memory testing.

Sources: [test/mpi/coll/Makefile.am:1-156](), [test/mpi/pt2pt/Makefile.am:1-80](), [test/mpi/.gitignore:1-2047]()

## Test List Format and Execution

Test specifications are defined in `testlist.in` files using a structured format that specifies test programs, process counts, arguments, environment variables, and execution constraints.

### Test List Syntax

The testlist format follows the pattern:
```
<test_program> <process_count> [arg=<value>] [env=<VAR=VALUE>] [<modifiers>]
```

Key components include:
- **Process Count**: Number of MPI processes to launch
- **Arguments**: Test-specific parameters using `arg=<name>=<value>` syntax
- **Environment Variables**: Runtime environment using `env=<VAR>=<VALUE>` syntax
- **Modifiers**: Special directives like `timeLimit`, `mem`, `xfail`

```mermaid
graph LR
    subgraph "Test List Processing"
        TESTLIST_IN["testlist.in"]
        PARSER["Test List<br/>Parser"]
        EXECUTION["Test<br/>Execution"]
        RESULTS["Test<br/>Results"]
    end
    
    subgraph "Test Parameters"
        PROCCOUNT["Process Count"]
        ARGS["Arguments<br/>arg=-count=100"]
        ENV["Environment<br/>env=MPIR_CVAR_*"]
        MODIFIERS["Modifiers<br/>timeLimit=300<br/>mem=4"]
    end
    
    subgraph "Test Variants"
        BASIC["Basic Tests<br/>testlist.in"]
        GPU["GPU Tests<br/>testlist.gpu"]
        DTP["Datatype Tests<br/>testlist.dtp"]
        ALGO["Algorithm Tests<br/>testlist.collalgo"]
    end
    
    TESTLIST_IN --> PARSER
    PARSER --> PROCCOUNT
    PARSER --> ARGS
    PARSER --> ENV
    PARSER --> MODIFIERS
    PARSER --> EXECUTION
    EXECUTION --> RESULTS
    
    BASIC --> PARSER
    GPU --> PARSER
    DTP --> PARSER
    ALGO --> PARSER
```

Examples from the test suite:
- `allred 4 arg=-count=10` - Runs allreduce test with 4 processes and count=10
- `bcast_gpu 6 arg=-memtype=all env=MPIR_CVAR_BCAST_COMPOSITION=1` - GPU bcast test with memory type variation
- `coll_large 4 arg=-option=1 arg=-coll=all timeLimit=300 mem=80` - Large count collective test with 5-minute timeout and 80GB memory requirement

Sources: [test/mpi/coll/testlist.in:1-233](), [test/mpi/pt2pt/testlist.in:1-84](), [test/mpi/coll/testlist.gpu:1-43]()

## Expected Failure Management System

The framework includes a sophisticated system for handling expected test failures through the XFAIL (Expected Fail) mechanism, which allows tests to be marked as expected to fail under specific conditions without masking real regressions.

### XFAIL Configuration Format

The `xfail.conf` file uses a conditional syntax to specify when tests should be marked as expected failures:

```
[jobname] [compiler] [jenkins_configure] [netmod] [queue] [regex] [ticket reference] [testlist]
```

```mermaid
graph TD
    subgraph "XFAIL Processing Pipeline"
        XFAIL_CONF["xfail.conf<br/>Conditional Rules"]
        SET_XFAIL["set_xfail.py<br/>Processing Script"]
        TESTLIST_MOD["Modified<br/>testlist.in"]
        TEST_EXEC["Test Execution<br/>with XFAIL marks"]
    end
    
    subgraph "Condition Matching"
        JOBNAME["Job Name<br/>mpich-main-*"]
        COMPILER["Compiler<br/>gnu, intel, etc."]
        CONFIG["Build Config<br/>debug, release"]
        NETMOD["Network Module<br/>ch4:ofi, ch3:tcp"]
        QUEUE["Test Queue<br/>ubuntu32, freebsd64"]
    end
    
    subgraph "XFAIL Categories"
        PLATFORM["Platform Issues<br/>32-bit memory limits"]
        NETWORK["Network Issues<br/>UCX large buffers"]
        THREADING["Threading Issues<br/>Progress thread bugs"]
        KNOWN_BUGS["Known Bugs<br/>Ticket references"]
    end
    
    XFAIL_CONF --> SET_XFAIL
    SET_XFAIL --> JOBNAME
    SET_XFAIL --> COMPILER
    SET_XFAIL --> CONFIG
    SET_XFAIL --> NETMOD
    SET_XFAIL --> QUEUE
    
    SET_XFAIL --> TESTLIST_MOD
    TESTLIST_MOD --> TEST_EXEC
    
    PLATFORM --> XFAIL_CONF
    NETWORK --> XFAIL_CONF
    THREADING --> XFAIL_CONF
    KNOWN_BUGS --> XFAIL_CONF
```

### XFAIL Processing Workflow

The `set_xfail.py` script processes the configuration file and applies XFAIL markings to appropriate test entries:

1. **Condition Parsing**: Parses build environment parameters (job name, compiler, configuration)
2. **Rule Matching**: Matches current environment against conditional rules in `xfail.conf`
3. **Pattern Application**: Applies regex patterns to identify affected tests
4. **Testlist Modification**: Adds `xfail=<ticket>` annotations to matching test entries

Key XFAIL categories include:
- **Platform Limitations**: Memory constraints on 32-bit systems
- **Network Module Issues**: UCX large buffer problems, OFI endpoint limits
- **Threading Issues**: Progress thread deadlocks, mutex unfairness
- **Known Bugs**: Tracked issues with ticket references

Sources: [test/mpi/maint/jenkins/xfail.conf:1-124](), [test/mpi/maint/jenkins/set_xfail.py:1-141]()

## Build System Integration

The test suite integrates with MPICH's autotools-based build system through `Makefile.am` files that define test programs, dependencies, and build rules.

### Test Program Compilation

Each test category defines its programs in `noinst_PROGRAMS` variables, with automake automatically inferring source files from program names:

```mermaid
graph LR
    subgraph "Build Process"
        MAKEFILE_AM["Makefile.am<br/>Test Definitions"]
        CONFIGURE["configure<br/>Build Configuration"]
        MAKEFILE["Generated<br/>Makefile"]
        COMPILATION["Test Program<br/>Compilation"]
    end
    
    subgraph "Test Dependencies"
        MTEST_LIB["libmtest.a<br/>Test Utilities"]
        MPI_LIB["MPICH<br/>Libraries"]
        SYSTEM_LIBS["System<br/>Libraries"]
    end
    
    subgraph "Test Categories"
        COLL_TESTS["Collective Tests<br/>allred, bcast, etc."]
        PT2PT_TESTS["Point-to-Point<br/>sendrecv, isend, etc."]
        RMA_TESTS["RMA Tests<br/>put, get, acc, etc."]
    end
    
    MAKEFILE_AM --> CONFIGURE
    CONFIGURE --> MAKEFILE
    MAKEFILE --> COMPILATION
    
    MTEST_LIB --> COMPILATION
    MPI_LIB --> COMPILATION
    SYSTEM_LIBS --> COMPILATION
    
    COMPILATION --> COLL_TESTS
    COMPILATION --> PT2PT_TESTS
    COMPILATION --> RMA_TESTS
```

The build system handles:
- **Program Variants**: Multiple variants of the same test with different compilation flags
- **Conditional Compilation**: Platform-specific test inclusion
- **Dependency Management**: Linking against test utilities and MPI libraries
- **Extra Distribution**: Including testlist files and configuration in source packages

Sources: [test/mpi/coll/Makefile.am:6-156](), [test/mpi/pt2pt/Makefile.am:6-80]()

## Specialized Testing Support

The framework provides extensive support for specialized testing scenarios including GPU memory types, large count operations, and algorithm-specific testing.

### GPU Memory Testing

GPU tests use the datatype pools (DTP) system to test various memory type combinations:

```mermaid
graph TB
    subgraph "GPU Test Framework"
        GPU_TESTLIST["testlist.gpu<br/>GPU Test Specifications"]
        DTP_ARGS["dtp_args<br/>Memory Type Arguments"]
        GPU_MALLOC["MTestMalloc<br/>GPU Memory Allocation"]
        GPU_COPY["MTestCopyContent<br/>Host-Device Transfer"]
    end
    
    subgraph "Memory Types"
        HOST["host<br/>System Memory"]
        DEVICE["device<br/>GPU Memory"]
        REG_HOST["reg_host<br/>Registered Host"]
        SHARED["shared<br/>Unified Memory"]
    end
    
    subgraph "Test Variations"
        EVENMEM["Even Process<br/>Memory Type"]
        ODDMEM["Odd Process<br/>Memory Type"]
        COMBINATIONS["All Combinations<br/>host-device<br/>device-host<br/>etc."]
    end
    
    GPU_TESTLIST --> DTP_ARGS
    DTP_ARGS --> GPU_MALLOC
    GPU_MALLOC --> HOST
    GPU_MALLOC --> DEVICE
    GPU_MALLOC --> REG_HOST
    GPU_MALLOC --> SHARED
    
    DTP_ARGS --> EVENMEM
    DTP_ARGS --> ODDMEM
    EVENMEM --> COMBINATIONS
    ODDMEM --> COMBINATIONS
```

### Large Count Testing

Large count tests exercise MPI 4.0 `_c` APIs with counts exceeding `INT_MAX`:

The `coll_large.c` test demonstrates different large count scenarios:
- **Option 0**: Small count validation of `_c` APIs
- **Option 1**: Large count with contiguous datatypes (`INT_MAX + 100`)
- **Option 2**: Large count with non-contiguous datatypes
- **Option 3**: Small count with non-contiguous datatypes

### Algorithm-Specific Testing

Some tests include algorithm selection and validation:
- **Topology-Aware Collectives**: Tests using `MPIR_CVAR_COORDINATES_FILE` for topology information
- **Device vs. Host Collectives**: Tests comparing device-level vs. host-level collective implementations
- **Algorithm Composition**: Tests verifying collective algorithm layering and fallback behavior

Sources: [test/mpi/coll/testlist.gpu:1-43](), [test/mpi/pt2pt/testlist.gpu:1-23](), [test/mpi/coll/coll_large.c:1-743](), [test/mpi/rma/testlist.gpu:1-8]()

## Test Execution and Results

The framework supports various execution modes and result validation patterns:

### Test Validation Patterns

Tests follow common validation patterns implemented through the `mpitest.h` utilities:
- **Buffer Initialization**: `MTestMalloc()` for memory allocation across different memory types
- **Content Validation**: Pattern-based checking of communication results
- **Error Accumulation**: Standardized error counting with `MTest_Finalize(errs)`
- **Status Verification**: Validation of MPI status fields and completion semantics

### Continuous Integration Integration

The framework integrates with Jenkins CI through:
- **Job-Specific Configuration**: Different XFAIL rules for different Jenkins jobs
- **Platform Detection**: Automatic detection of build environment and platform characteristics
- **Resource Management**: Memory and time limit specifications for resource-intensive tests
- **Result Aggregation**: Systematic collection and reporting of test results across configurations

Sources: [test/mpi/coll/allgather_gpu.c:1-111](), [test/mpi/pt2pt/send_tests.c:1-134](), [test/mpi/coll/uoplong.c:1-115]()

---

# Page: RMA and Specialized Testing

# RMA and Specialized Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/mpi/f08/rma/aintf08.f90](test/mpi/f08/rma/aintf08.f90)
- [test/mpi/f08/rma/testlist.in](test/mpi/f08/rma/testlist.in)
- [test/mpi/f77/rma/aintf.f](test/mpi/f77/rma/aintf.f)
- [test/mpi/f77/rma/testlist.in](test/mpi/f77/rma/testlist.in)
- [test/mpi/rma/Makefile.am](test/mpi/rma/Makefile.am)
- [test/mpi/rma/acc_pairtype.c](test/mpi/rma/acc_pairtype.c)
- [test/mpi/rma/adlb_mimic1.c](test/mpi/rma/adlb_mimic1.c)
- [test/mpi/rma/aint.c](test/mpi/rma/aint.c)
- [test/mpi/rma/atomic_get.c](test/mpi/rma/atomic_get.c)
- [test/mpi/rma/contention_put.c](test/mpi/rma/contention_put.c)
- [test/mpi/rma/contention_putget.c](test/mpi/rma/contention_putget.c)
- [test/mpi/rma/get_flushlocal.c](test/mpi/rma/get_flushlocal.c)
- [test/mpi/rma/lockcontention2.c](test/mpi/rma/lockcontention2.c)
- [test/mpi/rma/manyget.c](test/mpi/rma/manyget.c)
- [test/mpi/rma/mutex_bench.c](test/mpi/rma/mutex_bench.c)
- [test/mpi/rma/req_example.c](test/mpi/rma/req_example.c)
- [test/mpi/rma/rmanull.c](test/mpi/rma/rmanull.c)
- [test/mpi/rma/testlist.in](test/mpi/rma/testlist.in)
- [test/mpi/rma/win_shared_query_null.c](test/mpi/rma/win_shared_query_null.c)
- [test/mpi/threads/comm/comm_create_group_threads2.c](test/mpi/threads/comm/comm_create_group_threads2.c)

</details>



## Purpose and Scope

This document covers MPICH's Remote Memory Access (RMA) testing framework and specialized testing scenarios. The RMA test suite validates one-sided communication operations, window management, synchronization mechanisms, and performance characteristics across different communication patterns and hardware configurations.

For information about the core RMA implementation in CH3 device, see [RMA Operations in CH3](#3.2.1). For general testing framework organization, see [Test Suite Framework](#6.1).

## RMA Test Suite Organization

The RMA test suite is organized into categories based on functionality, synchronization patterns, and performance characteristics. The main test suite is defined in [test/mpi/rma/Makefile.am:13-206]() with over 200 individual test programs.

### Test Suite Structure

```mermaid
graph TB
    subgraph "RMA Test Categories"
        BASIC["Basic RMA Operations<br/>test1, test2, test3"]
        WINDOW["Window Management<br/>wintest, window_creation"]
        ATOMIC["Atomic Operations<br/>fetch_and_op, compare_and_swap"]
        SYNC["Synchronization<br/>fence, pscw, lock operations"]
        PERF["Performance Tests<br/>mutex_bench, contention_*"]
        SPECIAL["Specialized Scenarios<br/>strided_*, overlap_wins_*"]
    end
    
    subgraph "Test Variants"
        SHM["Shared Memory Variants<br/>*_shm tests"]
        AM["Active Message Variants<br/>*_am tests"]
        DT["Datatype Tests<br/>*_dt tests"]
        HWACC["Hardware Acceleration<br/>*_hwacc tests"]
    end
    
    subgraph "Configuration Files"
        MAKEFILE["Makefile.am<br/>Build Configuration"]
        TESTLIST["testlist.in<br/>Test Execution Config"]
    end
    
    BASIC --> SHM
    WINDOW --> AM
    ATOMIC --> DT
    SYNC --> HWACC
    
    MAKEFILE --> BASIC
    MAKEFILE --> WINDOW
    MAKEFILE --> ATOMIC
    TESTLIST --> PERF
    TESTLIST --> SPECIAL
```

Sources: [test/mpi/rma/Makefile.am:1-438](), [test/mpi/rma/testlist.in:1-208]()

## Core RMA Test Categories

### Basic RMA Operations

The foundation tests validate core RMA functionality using standard synchronization patterns:

| Test Program | Purpose | Synchronization |
|--------------|---------|-----------------|
| `test1` | Basic Put/Get operations | Fence |
| `test2` | Multiple target operations | Fence |
| `test3` | Accumulate operations | Lock |
| `test4` | Mixed RMA operations | Lock |
| `test5` | Error handling | Various |

### Window Management Tests

Window creation, attachment, and memory management are validated through specialized tests:

```mermaid
graph LR
    subgraph "Window Types"
        CREATE["MPI_Win_create<br/>wintest"]
        ALLOCATE["MPI_Win_allocate<br/>window_allocation"]
        DYNAMIC["MPI_Win_create_dynamic<br/>window_attach"]
        SHARED["MPI_Win_allocate_shared<br/>win_shared"]
    end
    
    subgraph "Memory Patterns"
        CONTIG["Contiguous Memory<br/>window_creation"]
        NONCONTIG["Non-contiguous<br/>window_noncontig_allocation"]
        ZEROBYTE["Zero-byte Windows<br/>win_zero, win_shared_zerobyte"]
    end
    
    CREATE --> CONTIG
    ALLOCATE --> NONCONTIG
    DYNAMIC --> ZEROBYTE
    SHARED --> CONTIG
```

Sources: [test/mpi/rma/Makefile.am:62-85](), [test/mpi/rma/testlist.in:62-85]()

### Atomic Operations Testing

Atomic RMA operations are extensively tested across different datatypes and hardware acceleration modes:

```mermaid
graph TB
    subgraph "Atomic Operation Types"
        FOP["MPI_Fetch_and_op<br/>fetch_and_op_*"]
        CAS["MPI_Compare_and_swap<br/>compare_and_swap"]
        GACC["MPI_Get_accumulate<br/>get_accumulate_*"]
        ACC["MPI_Accumulate<br/>Various tests"]
    end
    
    subgraph "Datatype Coverage"
        BASIC_TYPES["Basic Types<br/>char, short, int, long, double"]
        PAIR_TYPES["Pair Types<br/>short_int, long_int, double_int"]
        DERIVED["Derived Types<br/>*_derived variants"]
    end
    
    subgraph "Hardware Features"
        HWACC["Hardware Acceleration<br/>*_hwacc tests"]
        ACCOPS["Accumulate Ops Info<br/>*_accop_hwacc tests"]
    end
    
    FOP --> BASIC_TYPES
    CAS --> PAIR_TYPES
    GACC --> DERIVED
    ACC --> HWACC
    
    BASIC_TYPES --> ACCOPS
```

Sources: [test/mpi/rma/Makefile.am:93-134](), [test/mpi/rma/atomic_get.c:1-205]()

## Performance and Benchmarking Tests

### Lock Contention Analysis

Lock contention tests evaluate RMA synchronization performance under different access patterns:

```mermaid
graph TB
    subgraph "Contention Test Types"
        BASIC_CONT["lockcontention<br/>Basic lock contention"]
        MULTI_CONT["lockcontention2<br/>Multiple lock operations"]
        HEAVY_CONT["lockcontention3<br/>Heavy contention scenarios"]
    end
    
    subgraph "Performance Benchmarks"
        MUTEX["mutex_bench<br/>MCS Mutex Implementation"]
        LINKED_LIST["linked_list_bench_*<br/>Lock-based data structures"]
        PUT_CONT["contention_put<br/>Put operation contention"]
        PUTGET_CONT["contention_putget<br/>Mixed operation contention"]
    end
    
    subgraph "Synchronization Modes"
        LOCK_ALL["Lock All<br/>linked_list_bench_lock_all"]
        LOCK_EXCL["Exclusive Lock<br/>linked_list_bench_lock_excl"]
        LOCK_SHR["Shared Lock<br/>linked_list_bench_lock_shr"]
        NO_CHECK["No Check Mode<br/>*_nocheck variants"]
    end
    
    BASIC_CONT --> MUTEX
    MULTI_CONT --> LINKED_LIST
    HEAVY_CONT --> PUT_CONT
    
    MUTEX --> LOCK_ALL
    LINKED_LIST --> LOCK_EXCL
    PUT_CONT --> LOCK_SHR
    PUTGET_CONT --> NO_CHECK
```

Sources: [test/mpi/rma/mutex_bench.c:1-79](), [test/mpi/rma/contention_put.c:1-106](), [test/mpi/rma/lockcontention2.c:1-285]()

### Throughput and Latency Tests

High-volume RMA operation tests measure implementation performance limits:

| Test | Operation Count | Purpose |
|------|-----------------|---------|
| `manyget` | 1000-100000 | Get operation throughput |
| `manyrma2` | Multiple | Mixed RMA throughput |
| `rma_contig` | 10-10000 iterations | Contiguous transfer performance |

Sources: [test/mpi/rma/manyget.c:1-56](), [test/mpi/rma/testlist.in:73-74](), [test/mpi/rma/testlist.in:136-137]()

## Specialized Testing Scenarios

### Shared Memory Optimization Testing

Shared memory variants validate optimized communication paths for intra-node RMA:

```mermaid
graph LR
    subgraph "Shared Memory Test Variants"
        WIN_SHM["Window Shared Memory<br/>*_shm test variants"]
        ALLOC_SHM["Allocate Shared<br/>win_shared_* tests"]
        INFO_SHM["Info-based Control<br/>USE_WIN_ALLOCATE_SHM"]
    end
    
    subgraph "Shared Memory Features"
        QUERY["Shared Query<br/>win_shared_query"]
        NONCONTIG_SHM["Non-contiguous Shared<br/>win_shared_noncontig"]
        COLL_ATTACH["Collective Attach<br/>*_collattach variants"]
    end
    
    WIN_SHM --> QUERY
    ALLOC_SHM --> NONCONTIG_SHM
    INFO_SHM --> COLL_ATTACH
```

Sources: [test/mpi/rma/Makefile.am:308-327](), [test/mpi/rma/win_shared_query_null.c:1-96]()

### Memory Access Pattern Tests

Specialized tests validate complex memory access patterns and datatype handling:

```mermaid
graph TB
    subgraph "Strided Access Patterns"
        STRIDED_ACC["strided_acc_*<br/>Strided accumulate operations"]
        STRIDED_GET["strided_get_*<br/>Strided get operations"]
        STRIDED_PUTGET["strided_putget_*<br/>Mixed strided operations"]
    end
    
    subgraph "Advanced Memory Operations"
        OVERLAP["overlap_wins_*<br/>Overlapping window operations"]
        FLUSH_LOCAL["*_flush_local<br/>Local completion testing"]
        DERIVED_ACC["derived_acc_*<br/>Derived datatype accumulate"]
    end
    
    subgraph "Address Arithmetic"
        AINT["aint tests<br/>MPI_Aint_add/diff operations"]
        DYNAMIC_RMA["win_dynamic_*<br/>Dynamic window RMA"]
    end
    
    STRIDED_ACC --> OVERLAP
    STRIDED_GET --> FLUSH_LOCAL
    STRIDED_PUTGET --> DERIVED_ACC
    
    OVERLAP --> AINT
    FLUSH_LOCAL --> DYNAMIC_RMA
```

Sources: [test/mpi/rma/Makefile.am:54-81](), [test/mpi/rma/aint.c:1-88](), [test/mpi/rma/get_flushlocal.c:1-81]()

## Test Configuration and Execution

### Test Parameter Configuration

The `testlist.in` file defines execution parameters for each test:

```mermaid
graph LR
    subgraph "Test Configuration"
        PROCESSES["Process Count<br/>1-8 processes"]
        TIMEOUT["Time Limits<br/>timeLimit parameter"]
        MEMORY["Memory Requirements<br/>mem parameter"]
        ARGS["Test Arguments<br/>arg parameter"]
    end
    
    subgraph "Special Parameters"
        STRESS["Stress Testing<br/>MTestGetStressLevel()"]
        FLAVORS["Window Flavors<br/>-flavor=create/allocate"]
        ITERATIONS["Iteration Control<br/>-iter parameter"]
        OPERATIONS["Operation Types<br/>-op parameter"]
    end
    
    PROCESSES --> STRESS
    TIMEOUT --> FLAVORS
    MEMORY --> ITERATIONS
    ARGS --> OPERATIONS
```

### Build System Integration

The RMA test suite integrates with MPICH's autotools build system through specialized configurations:

| Configuration | Purpose | Example Tests |
|---------------|---------|---------------|
| `USE_WIN_ALLOCATE` | Shared memory allocation | `*_shm` variants |
| `TEST_HWACC_INFO` | Hardware acceleration | `*_hwacc` tests |
| `USE_INFO_COLL_ATTACH` | Collective attachment | `*_collattach` tests |

Sources: [test/mpi/rma/Makefile.am:227-437](), [test/mpi/rma/testlist.in:1-208]()