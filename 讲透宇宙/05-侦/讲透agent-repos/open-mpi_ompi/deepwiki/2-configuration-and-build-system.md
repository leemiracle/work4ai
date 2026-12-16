<!-- source: DeepWiki mcp.deepwiki.com · repo open-mpi/ompi · page 2 Configuration and Build System · fetched 2026-11-19 -->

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

