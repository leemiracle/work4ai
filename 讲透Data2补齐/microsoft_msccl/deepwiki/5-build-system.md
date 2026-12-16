<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/msccl · page 5 Build System · fetched 2026-11-22 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [makefiles/common.mk](makefiles/common.mk)
- [src/Makefile](src/Makefile)
- [src/collectives/device/msccl_interpreter.h](src/collectives/device/msccl_interpreter.h)
- [src/collectives/device/sendrecv.h](src/collectives/device/sendrecv.h)
- [src/include/proxy.h](src/include/proxy.h)

</details>



This document covers the multi-layered build system used to compile MSCCL from source. The build system handles compilation of both host-side C++ code and device-side CUDA kernels, along with packaging and installation processes.

For information about device code compilation specifics, see [Device Code Compilation](#5.1).

## Build System Architecture

The MSCCL build system is organized in a hierarchical structure with three main layers: root orchestration, source compilation, and device code specialization.

```mermaid
graph TD
    RootMakefile["Makefile<br/>(Root orchestration)"]
    CommonMk["makefiles/common.mk<br/>(Compiler configuration)"]
    VersionMk["makefiles/version.mk<br/>(Version definitions)"]
    
    SrcMakefile["src/Makefile<br/>(Source compilation)"]
    PkgMakefile["pkg/Makefile<br/>(Packaging)"]
    
    DeviceMakefile["src/collectives/device/Makefile<br/>(Device code compilation)"]
    
    subgraph "Build Outputs"
        SharedLib["libnccl.so.X.Y.Z<br/>(Shared library)"]
        StaticLib["libnccl_static.a<br/>(Static library)"]
        DeviceLib["colldevice.a<br/>(Device code archive)"]
        Headers["nccl.h, nccl_net.h<br/>(Public headers)"]
        PkgConfig["nccl.pc<br/>(pkg-config file)"]
    end
    
    subgraph "Source Categories"
        HostSources["Host C++ Sources<br/>LIBSRCFILES"]
        DeviceSources["Device CUDA Sources<br/>Collective kernels"]
        TemplateHeaders["Template Headers<br/>nccl.h.in, nccl.pc.in"]
    end
    
    RootMakefile --> SrcMakefile
    RootMakefile --> PkgMakefile
    CommonMk --> SrcMakefile
    VersionMk --> SrcMakefile
    
    SrcMakefile --> DeviceMakefile
    SrcMakefile --> SharedLib
    SrcMakefile --> StaticLib
    SrcMakefile --> Headers
    SrcMakefile --> PkgConfig
    
    DeviceMakefile --> DeviceLib
    DeviceLib --> SharedLib
    DeviceLib --> StaticLib
    
    HostSources --> SrcMakefile
    DeviceSources --> DeviceMakefile
    TemplateHeaders --> SrcMakefile
```

Sources: [Makefile:1-32](), [src/Makefile:1-137](), [makefiles/common.mk:1-107]()

## Root Build Orchestration

The root `Makefile` provides the top-level build orchestration and delegates to specialized makefiles for different components.

### Build Targets and Directory Structure

| Target | Purpose | Delegation |
|--------|---------|------------|
| `default` | Builds source components | `src.build` |
| `install` | Installs built components | `src.install` |
| `clean` | Cleans build artifacts | `src.clean`, `pkg.clean` |
| `lic` | Copies license files | Direct execution |

The build system uses a configurable build directory structure:

```mermaid
graph LR
    BuildDir["BUILDDIR<br/>(./build by default)"]
    IncDir["include/<br/>(Public headers)"]
    LibDir["lib/<br/>(Libraries)"]
    ObjDir["obj/<br/>(Object files)"]
    PkgDir["lib/pkgconfig/<br/>(pkg-config)"]
    
    BuildDir --> IncDir
    BuildDir --> LibDir
    BuildDir --> ObjDir
    BuildDir --> PkgDir
```

The root makefile establishes the `BUILDDIR` variable and ensures it's passed to all sub-makefiles as `ABSBUILDDIR` for consistent absolute path handling.

Sources: [Makefile:10-32]()

## Source Compilation Process

The source compilation process in `src/Makefile` handles the main library build, including both shared and static library generation.

### Library Source Organization

The build system categorizes source files into logical groups defined in `LIBSRCFILES`:

| Category | Files | Purpose |
|----------|-------|---------|
| Core | `init.cc`, `channel.cc`, `bootstrap.cc`, `transport.cc`, `enqueue.cc`, `group.cc` | Fundamental NCCL functionality |
| Utilities | `misc/*.cc` | Hardware abstraction, utilities, profiling |
| Transport | `transport/*.cc` | Communication layer implementations |
| Collectives | `collectives/*.cc` | Host-side collective operation logic |
| Graph | `graph/*.cc` | Topology discovery and path computation |

### Compilation Flow

```mermaid
graph TD
    SourceFiles["LIBSRCFILES<br/>(C++ source files)"]
    ObjectFiles["LIBOBJ<br/>(Compiled objects)"]
    DeviceArchive["DEVICELIB<br/>(colldevice.a)"]
    
    SharedTarget["LIBTARGET<br/>(libnccl.so.X.Y.Z)"]
    StaticTarget["STATICLIBTARGET<br/>(libnccl_static.a)"]
    
    HeaderTemplate["nccl.h.in"]
    PublicHeader["nccl.h"]
    
    PkgTemplate["nccl.pc.in"]
    PkgConfigFile["nccl.pc"]
    
    SourceFiles --> ObjectFiles
    ObjectFiles --> SharedTarget
    ObjectFiles --> StaticTarget
    DeviceArchive --> SharedTarget
    DeviceArchive --> StaticTarget
    
    HeaderTemplate --> PublicHeader
    PkgTemplate --> PkgConfigFile
    
    subgraph "Template Processing"
        VersionSubst["Version substitution<br/>NCCL_MAJOR, NCCL_MINOR, NCCL_PATCH"]
    end
    
    HeaderTemplate --> VersionSubst
    PkgTemplate --> VersionSubst
    VersionSubst --> PublicHeader
    VersionSubst --> PkgConfigFile
```

### Linking and Archive Creation

The shared library linking process combines host objects with the device code archive:

- **Shared Library**: Links using `$(CXX)` with `-shared` flag and proper soname versioning
- **Static Library**: Uses `ar -M` script mode to combine multiple archives and object files
- **Device Dependency**: Always rebuilds device library via `ALWAYS_REBUILD` target

Sources: [src/Makefile:12-16](), [src/Makefile:40-50](), [src/Makefile:70-85]()

## Compiler Configuration System

The `makefiles/common.mk` file centralizes all compiler configuration and provides a sophisticated system for handling different CUDA versions and build modes.

### CUDA Architecture Support

The build system automatically detects CUDA version and configures appropriate GPU architecture support:

```mermaid
graph TD
    CudaDetection["CUDA Version Detection<br/>nvcc --version parsing"]
    
    Cuda8["CUDA 8.x<br/>sm_35, sm_50, sm_60, sm_61"]
    Cuda9["CUDA 9.x<br/>+ sm_70"]
    Cuda11["CUDA 11.x<br/>+ sm_80"]
    
    PTXTargets["PTX Targets<br/>Forward compatibility"]
    
    GenCodeFlags["NVCC_GENCODE<br/>Final architecture flags"]
    
    CudaDetection --> Cuda8
    CudaDetection --> Cuda9
    CudaDetection --> Cuda11
    
    Cuda8 --> GenCodeFlags
    Cuda9 --> GenCodeFlags
    Cuda11 --> GenCodeFlags
    
    PTXTargets --> GenCodeFlags
```

### Compilation Flags Configuration

| Flag Category | Debug Mode | Release Mode | Purpose |
|---------------|------------|--------------|---------|
| `CXXFLAGS` | `-O0 -g -ggdb3` | `-O3 -g` | Host compilation optimization |
| `NVCUFLAGS` | `-O0 -G -g` | `-O3` | Device compilation optimization |
| Register Limit | `-Xptxas -maxrregcount=96` | Same | Kernel resource management |
| C++ Standard | `-std=c++11` | Same | Language standard |

### Feature Flags System

The build system supports several conditional compilation features:

- **TRACE**: Enables detailed execution tracing (`-DENABLE_TRACE`)
- **NVTX**: Controls NVIDIA Tools Extension support (`-DNVTX_DISABLE`)
- **NPKIT**: Enables NPKit profiling framework (`-DENABLE_NPKIT`)
- **GCOV**: Adds code coverage instrumentation (`--coverage`)
- **PROFAPI**: Enables profiling API support (`-DPROFAPI`)

Sources: [makefiles/common.mk:17-26](), [makefiles/common.mk:41-48](), [makefiles/common.mk:72-107]()

## Template-Based Header Generation

The build system uses template-based generation for public headers and configuration files, allowing version information to be embedded at build time.

### Header Template Processing

```mermaid
graph LR
    Template["nccl.h.in<br/>(Template file)"]
    VersionVars["Version Variables<br/>NCCL_MAJOR, NCCL_MINOR, NCCL_PATCH"]
    SedProcessing["sed Substitution<br/>Pattern replacement"]
    OutputHeader["nccl.h<br/>(Generated header)"]
    
    Template --> SedProcessing
    VersionVars --> SedProcessing
    SedProcessing --> OutputHeader
    
    subgraph "Substitution Patterns"
        MajorPattern["${nccl:Major} → $(NCCL_MAJOR)"]
        MinorPattern["${nccl:Minor} → $(NCCL_MINOR)"]
        PatchPattern["${nccl:Patch} → $(NCCL_PATCH)"]
        VersionPattern["${nccl:Version} → Computed"]
    end
    
    SedProcessing --> MajorPattern
    SedProcessing --> MinorPattern
    SedProcessing --> PatchPattern
    SedProcessing --> VersionPattern
```

The version computation follows the NCCL versioning scheme: `NCCL_VERSION(X,Y,Z) = X*10000 + Y*100 + Z`, implemented as a printf format string in the makefile.

Sources: [src/Makefile:58-68](), [src/Makefile:86-93]()

## Installation and Packaging

The build system provides installation targets that copy built artifacts to system directories with proper permissions and symbolic link management.

### Installation Process

| Component | Source | Destination | Notes |
|-----------|--------|-------------|-------|
| Libraries | `$(BUILDDIR)/lib/lib*` | `$(PREFIX)/lib/` | Preserves symbolic links |
| Headers | `$(BUILDDIR)/include/*` | `$(PREFIX)/include/` | Public API headers |
| pkg-config | `$(BUILDDIR)/lib/pkgconfig/*` | `$(PREFIX)/lib/pkgconfig/` | Build system integration |

The installation process uses `cp -P -v` to preserve symbolic links for proper library versioning and `install -m 644` for headers to set appropriate permissions.

Sources: [src/Makefile:124-130]()

---

