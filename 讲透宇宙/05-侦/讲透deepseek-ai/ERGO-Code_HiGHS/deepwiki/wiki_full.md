# Page: Overview of HiGHS

# Overview of HiGHS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-nuget-package.yml](.github/workflows/build-nuget-package.yml)
- [.github/workflows/test-nuget-macos.yml](.github/workflows/test-nuget-macos.yml)
- [.github/workflows/test-nuget-package.yml](.github/workflows/test-nuget-package.yml)
- [.github/workflows/test-nuget-ubuntu.yml](.github/workflows/test-nuget-ubuntu.yml)
- [.github/workflows/test-nuget-win.yml](.github/workflows/test-nuget-win.yml)
- [CITATION.cff](CITATION.cff)
- [FEATURES.md](FEATURES.md)
- [README.md](README.md)
- [Version.txt](Version.txt)
- [docs/make.jl](docs/make.jl)
- [docs/src/executable.md](docs/src/executable.md)
- [docs/src/guide/basic.md](docs/src/guide/basic.md)
- [docs/src/guide/further.md](docs/src/guide/further.md)
- [docs/src/guide/index.md](docs/src/guide/index.md)
- [docs/src/index.md](docs/src/index.md)
- [docs/src/installation.md](docs/src/installation.md)
- [docs/src/interfaces/cpp/index.md](docs/src/interfaces/cpp/index.md)
- [docs/src/interfaces/cpp/library.md](docs/src/interfaces/cpp/library.md)
- [docs/src/interfaces/csharp.md](docs/src/interfaces/csharp.md)
- [docs/src/interfaces/julia/index.md](docs/src/interfaces/julia/index.md)
- [docs/src/interfaces/other.md](docs/src/interfaces/other.md)
- [docs/src/interfaces/python/example-py.md](docs/src/interfaces/python/example-py.md)
- [docs/src/interfaces/python/index.md](docs/src/interfaces/python/index.md)
- [docs/src/options/definitions.md](docs/src/options/definitions.md)
- [docs/src/options/intro.md](docs/src/options/intro.md)
- [docs/src/parallel.md](docs/src/parallel.md)
- [docs/src/solvers.md](docs/src/solvers.md)
- [docs/src/terminology.md](docs/src/terminology.md)
- [meson.build](meson.build)
- [nuget/README.md](nuget/README.md)

</details>



## Introduction

This document provides an overview of the HiGHS (High-performance software for linear optimization) linear optimization suite, a high-performance solver for large-scale sparse optimization problems. HiGHS is designed to efficiently solve:

- **Linear Programming (LP)** problems
- **Convex Quadratic Programming (QP)** problems
- **Mixed Integer Programming (MIP)** problems

The suite is primarily written in C++ with some C components and has no third-party dependencies for its core functionality. It is open-source under the MIT License and supports Linux, MacOS, and Windows.

Sources: [README.md:44-51](), [Version.txt:1-3]()

## High-Level Architecture

The HiGHS architecture centers around the `Highs` class, which manages model data, options, and the optimization pipeline. The solver selects the most appropriate technique based on the problem type and user configuration.

### Core System Architecture

```mermaid
flowchart TB
    User["User Application"] --> API["API Layer (C/C++, Python, C#, Fortran, Julia)"]
    
    subgraph Core["Core HiGHS System"]
        direction TB
        Highs["Highs Class"] --> Model["HighsModel (LP/MIP/QP)"]
        Highs --> Options["HighsOptions"]
        Highs --> Info["HighsInfo"]
        
        Model --> |"HPresolve"| Presolve["Presolve System"]
        Presolve --> |"Reduced Model"| SolverManager["Solver Manager"]
        
        SolverManager --> |"LP/QP"| Simplex["Simplex (HEkk)"]
        SolverManager --> |"LP/QP"| IPM["IPM (HiPO / IPX)"]
        SolverManager --> |"LP"| PDLP["PDLP (HiPDLP / cuPDLP-C)"]
        SolverManager --> |"MIP"| MIP["MIP Solver"]
        
        MIP --> |"Relaxations"| Simplex
    end
    
    API --> Highs
```

The system processes optimization problems through a pipeline of model loading, optional presolve, solver execution, and post-processing. For details on specific solver capabilities, see [Project Features and Capabilities](#1.1).

Sources: [README.md:53-54](), [docs/src/solvers.md:5-16](), [docs/src/guide/further.md:3-16]()

## Main Components

### The Highs Class
The `Highs` class is the primary interface. It provides methods for model manipulation, setting parameters via the `HighsOptions` system, and executing the solver. Key methods include `run()`, `passModel()`, and specialized functions like `getIis()` for Irreducible Infeasible Subsystem computation. Recent updates have added `setBasis()` and `setLogicalBasis()` for better control over solver state.

Sources: [FEATURES.md:52-54](), [FEATURES.md:82-85](), [FEATURES.md:100-101](), [docs/src/guide/further.md:29-33]()

### Model Representation
HiGHS uses specialized structures to represent mathematical models:
- `HighsLp`: Stores the linear part of the problem, including the constraint matrix.
- `HighsHessian`: Stores the quadratic objective coefficients for QP problems.
- `HighsModel`: A container combining `HighsLp` and `HighsHessian`.

Sources: [docs/src/guide/further.md:139-140](), [FEATURES.md:39-44]()

### Solver Engines
HiGHS includes several state-of-the-art solvers:
- **Simplex**: Efficient revised primal and dual simplex solvers. Dual simplex is the default for LP.
- **Interior Point (IPM)**: Includes **IPX** (serial, preconditioned conjugate gradient) and **HiPO** (parallel, factorisation-based). HiPO now supports both LP and convex QP and is available in Python.
- **PDLP**: First-order primal-dual hybrid gradient solvers (**HiPDLP** and **cuPDLP-C**) with NVIDIA GPU support.
- **MIP**: A branch-and-cut solver. Version 1.15 introduced the first variant of a parallel MIP solver.

For a detailed breakdown of these algorithms, see [Project Features and Capabilities](#1.1).

Sources: [docs/src/solvers.md:20-94](), [FEATURES.md:15-17](), [FEATURES.md:20-24](), [FEATURES.md:29-33]()

## Interfaces and Distribution

HiGHS is accessible through multiple programming environments and distribution channels.

### Interface Layer

```mermaid
flowchart TB
    subgraph Bindings ["Language Bindings"]
        highspy["highspy (Python package)"]
        HighsNative["Highs.Native (NuGet/C#)"]
        HighsJL["Highs.jl (Julia via BinaryBuilder)"]
        Fortran["Fortran API"]
    end

    subgraph NativeCore ["Native Core"]
        CAPI["C API (highs_c_api.h)"]
        CppAPI["C++ API (Highs.h)"]
    end

    highspy --> CAPI
    HighsNative --> CAPI
    HighsJL --> CAPI
    Fortran --> CAPI
    CAPI --> CppAPI
```

HiGHS is distributed via:
- **Python**: `highspy` on PyPI, with optional `highspy-extras` providing HiPO dependencies like OpenBLAS and Metis.
- **.NET**: `Highs.Native` on NuGet, supporting `win-x64`, `win-x86`, `linux-x64`, `linux-arm64`, and `macos`.
- **C++**: Source builds via CMake (official, version 3.15+) or Meson (community).
- **Binaries**: Precompiled static and shared libraries (MIT and Apache variants). The Apache variant includes HiPO.

For installation and packaging details, see [Distribution and Packaging](#1.2).

Sources: [README.md:12-16](), [README.md:35-40](), [FEATURES.md:117-123](), [README.md:143-144](), [.github/workflows/build-nuget-package.yml:24-144]()

## Project Sub-pages
- [Project Features and Capabilities](#1.1) — Detailed overview of LP, MIP, and QP capabilities, including parallel MIP, HiPO, and PDLP GPU support.
- [Distribution and Packaging](#1.2) — Technical details on CMake/Meson builds, NuGet packaging, Python wheel distribution, and Nix flakes.

Sources: [README.md:27-40](), [FEATURES.md:1-17](), [README.md:88-134]()

---

# Page: Project Features and Capabilities

# Project Features and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-nuget-package.yml](.github/workflows/build-nuget-package.yml)
- [.github/workflows/test-nuget-macos.yml](.github/workflows/test-nuget-macos.yml)
- [.github/workflows/test-nuget-package.yml](.github/workflows/test-nuget-package.yml)
- [.github/workflows/test-nuget-ubuntu.yml](.github/workflows/test-nuget-ubuntu.yml)
- [.github/workflows/test-nuget-win.yml](.github/workflows/test-nuget-win.yml)
- [FEATURES.md](FEATURES.md)
- [README.md](README.md)
- [Version.txt](Version.txt)
- [docs/src/guide/advanced.md](docs/src/guide/advanced.md)
- [docs/src/guide/further.md](docs/src/guide/further.md)
- [docs/src/guide/gpu.md](docs/src/guide/gpu.md)
- [docs/src/guide/kkt.md](docs/src/guide/kkt.md)
- [docs/src/interfaces/cpp/library.md](docs/src/interfaces/cpp/library.md)
- [docs/src/interfaces/csharp.md](docs/src/interfaces/csharp.md)
- [docs/src/options/definitions.md](docs/src/options/definitions.md)
- [docs/src/parallel.md](docs/src/parallel.md)
- [docs/src/solvers.md](docs/src/solvers.md)
- [docs/src/structures/classes/HighsHessian.md](docs/src/structures/classes/HighsHessian.md)
- [docs/src/structures/classes/HighsIis.md](docs/src/structures/classes/HighsIis.md)
- [docs/src/structures/classes/HighsLp.md](docs/src/structures/classes/HighsLp.md)
- [docs/src/structures/classes/HighsModel.md](docs/src/structures/classes/HighsModel.md)
- [docs/src/structures/classes/HighsSparseMatrix.md](docs/src/structures/classes/HighsSparseMatrix.md)
- [docs/src/structures/classes/index.md](docs/src/structures/classes/index.md)
- [docs/src/structures/enums.md](docs/src/structures/enums.md)
- [docs/src/structures/index.md](docs/src/structures/index.md)
- [docs/src/structures/structs/HighsInfo.md](docs/src/structures/structs/HighsInfo.md)
- [docs/src/structures/structs/index.md](docs/src/structures/structs/index.md)
- [docs/src/terminology.md](docs/src/terminology.md)
- [highs/ipm/ipx/ipm.cc](highs/ipm/ipx/ipm.cc)
- [highs/ipm/ipx/iterate.cc](highs/ipm/ipx/iterate.cc)
- [highs/ipm/ipx/iterate.h](highs/ipm/ipx/iterate.h)
- [highs/ipm/ipx/utils.h](highs/ipm/ipx/utils.h)
- [highs/lp_data/Iis.md](highs/lp_data/Iis.md)
- [meson.build](meson.build)
- [nuget/README.md](nuget/README.md)

</details>



This document provides a comprehensive overview of HiGHS solver capabilities, supported optimization problem types, algorithmic approaches, and recent feature additions. For information about the core `Highs` class interface and API methods, see [The Highs Class](#2.1). For details about building and configuring HiGHS, see [CMake Configuration](#5.1).

## Core Optimization Problem Types

HiGHS is a high-performance solver for large-scale sparse linear optimization problems. It supports three primary problem types, formulated as:

$$\min \quad \dfrac{1}{2}x^TQx + c^Tx \qquad \textrm{s.t.}~ \quad L \leq Ax \leq U; \quad l \leq x \leq u $$

```mermaid
graph TD
    HIGHS["Highs Solver Engine"]
    
    subgraph "Problem Types"
        LP["Linear Programming (LP)<br/>Q = 0"]
        QP["Quadratic Programming (QP)<br/>Q is Positive Semi-Definite"]
        MIP["Mixed Integer Programming (MIP)<br/>Some variables in {HighsVarType}"]
    end
    
    subgraph "Core Data Structures"
        HIGHSLP["HighsLp Class"]
        HIGHSMODEL["HighsModel Class"]
        MATRIX["HighsSparseMatrix (A)"]
        HESSIAN["HighsHessian (Q)"]
    end
    
    LP --> HIGHS
    QP --> HIGHS
    MIP --> HIGHS
    
    HIGHS --> HIGHSLP
    HIGHS --> HIGHSMODEL
    HIGHSLP --> MATRIX
    HIGHSMODEL --> HESSIAN
```

*   **Linear Programming (LP)**: Solves problems where the objective is linear ($Q=0$). HiGHS provides primal and dual revised simplex solvers and interior point methods. [README.md:46-51](), [docs/src/solvers.md:18-38]()
*   **Quadratic Programming (QP)**: Supports convex QPs where $Q$ is positive semi-definite. The HiPO interior point solver and the active-set solver (`qpasm`) handle these problems. Recent updates improved the identification of non-convexity in QP solvers. [README.md:49-51](), [FEATURES.md:44-49](), [docs/src/solvers.md:121-127]()
*   **Mixed Integer Programming (MIP)**: Solves linear problems where some variables are constrained to integer values. Integrates branch-and-cut with sophisticated heuristics. [README.md:51-53](), [docs/src/solvers.md:149-151]()

Sources: [README.md:44-53](), [FEATURES.md:44-49](), [docs/src/solvers.md:1-17]()

## Solver Algorithm Portfolio

HiGHS implements a diverse set of algorithms that can be selected via the `solver` option. [docs/src/options/definitions.md:8-11]()

| Solver Option | Algorithm | Implementation | Key Capabilities |
| :--- | :--- | :--- | :--- |
| `simplex` | Dual/Primal Revised Simplex | `HEkk` | High-performance, provides basic solutions, hot-starting. [docs/src/solvers.md:20-38]() |
| `ipm` / `hipo` | Interior Point Method | `HiPO` | Parallel, direct factorization-based, handles LP and QP. Now available in Python. [docs/src/solvers.md:41-58](), [FEATURES.md:15-16]() |
| `ipx` | Interior Point Method | `IPX` | Serial, PCG-based, efficient for smaller/medium LPs. [docs/src/solvers.md:43-51]() |
| `pdlp` / `hipdlp` | First-order Method | `PDLP` / `HiPDLP` | Target large-scale sparse problems; supports GPU acceleration. [docs/src/solvers.md:83-94]() |
| `qpasm` | Active-Set Method | `Michael Feldmeier's solver` | Specialized for QP; uses dense Cholesky for reduced Hessian. [docs/src/solvers.md:121-127]() |

```mermaid
graph TB
    subgraph "Solver Selection [Option: solver]"
        CHOOSE["'choose' (Default)"]
        SOLVERS["Algorithm Engines"]
    end
    
    subgraph "LP Engines"
        SIMPLEX["'simplex' (HEkk)"]
        IPM_ENGINES["IPM Options"]
        PDLP_ENGINES["PDLP Options"]
    end
    
    subgraph "QP Engines"
        QPASM["'qpasm' (Active Set)"]
        HIPO_QP["'hipo' (Interior Point)"]
    end

    IPM_ENGINES --> HIPO["'hipo' (Parallel)"]
    IPM_ENGINES --> IPX["'ipx' (Serial)"]
    
    PDLP_ENGINES --> CUPDLP["'pdlp' (cuPDLP-C)"]
    PDLP_ENGINES --> HIDLP["'hipdlp' (Native)"]

    CHOOSE --> SIMPLEX
    CHOOSE --> QPASM
```

Sources: [docs/src/solvers.md:1-94](), [FEATURES.md:15-16](), [docs/src/options/definitions.md:8-11]()

## Recent Feature Additions (v1.15)

*   **Parallel MIP Solver**: First release of a multithreaded MIP solver refactoring the branch-and-cut logic to run across multiple threads. [FEATURES.md:15-24]()
*   **HiPO in Python**: HiPO can now be used to solve LPs and QPs directly from the `highspy` Python interface. [FEATURES.md:29-33]()
*   **QP Improvements**: Added QP hot start and improved identification of non-convexity. Square Hessians that are slightly asymmetric are now accepted. [FEATURES.md:39-50]()
*   **IIS Computation**: Several bug fixes in the Irreducible Infeasible Subsystem (IIS) computation via `Highs::getIis`. [FEATURES.md:52-54]()
*   **Presolve Enhancements**: Strengthened variable bounds found during presolve are now retained, and handling of semi-continuous/semi-integer variables was corrected. [FEATURES.md:60-68]()
*   **Basis Management**: Implementation of `Highs::setBasis` and `Highs::setLogicalBasis` to allow finer control over solver starting points. [FEATURES.md:82-85]()

Sources: [FEATURES.md:1-115]()

## Language Interfaces and APIs

HiGHS provides a layered interface architecture, ensuring high-performance access from multiple environments:

*   **C++ API**: The native interface centered around the `Highs` class. [README.md:51-53]()
*   **C API**: A comprehensive wrapper (e.g., `Highs_lpCall`, `Highs_mipCall`) used as the basis for other bindings. [README.md:37]()
*   **Python (`highspy`)**: Pybind11-based bindings. Recently added support for scalar division and context managers. [FEATURES.md:75-80](), [README.md:12-13]()
*   **C# (`Highs.Native`)**: Distributed via NuGet. The build process now uses trusted publishing and supports multiple runtimes including `win-x64`, `linux-arm64`, and `macos-arm64`. [README.md:15-16](), [nuget/README.md:13-20](), [FEATURES.md:143-146]()
*   **Other Bindings**: Official support for Julia and Fortran. Community-provided support for Nix and Meson. [README.md:53-55](), [README.md:88-104]()

Sources: [README.md:1-55](), [FEATURES.md:75-80](), [nuget/README.md:1-20]()

## Advanced Capabilities

### Presolve and Postsolve
HiGHS features a sophisticated presolve system (`HPresolve`) that reduces model dimensions for both LP and MIP. Users can manually invoke presolve to extract the reduced model. [docs/src/guide/further.md:3-26](), [FEATURES.md:99-101]()

### Hot Starting
The simplex solver supports "hot starting" from a known basis or solution. QP hot start was also recently introduced. [docs/src/guide/further.md:74-122](), [FEATURES.md:49-50]()

### Multi-objective Optimization
Allows users to define multiple linear objectives. These can be solved by blending (weighted sum) or lexicographically. [docs/src/guide/further.md:133-146]()

### Numerical Control
Fine-grained control over numerical behavior via options such as `kkt_tolerance`, `primal_feasibility_tolerance`, and `small_matrix_value`. [docs/src/options/definitions.md:52-87]()

Sources: [docs/src/guide/further.md:1-146](), [docs/src/options/definitions.md:1-240](), [FEATURES.md:49-50]()

---

# Page: Distribution and Packaging

# Distribution and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/julia/build_tarballs.jl](.github/julia/build_tarballs.jl)
- [.github/workflows/build-nuget-package.yml](.github/workflows/build-nuget-package.yml)
- [.github/workflows/build-python-package.yml](.github/workflows/build-python-package.yml)
- [.github/workflows/build-python-sdist.yml](.github/workflows/build-python-sdist.yml)
- [.github/workflows/build-wheels-push.yml](.github/workflows/build-wheels-push.yml)
- [.github/workflows/hipo-fetch.yml](.github/workflows/hipo-fetch.yml)
- [.github/workflows/hipo-vcpkg.yml](.github/workflows/hipo-vcpkg.yml)
- [.github/workflows/hipo.yml](.github/workflows/hipo.yml)
- [.github/workflows/julia-tests.yml](.github/workflows/julia-tests.yml)
- [.github/workflows/release-cpack.yml](.github/workflows/release-cpack.yml)
- [.github/workflows/test-nuget-macos.yml](.github/workflows/test-nuget-macos.yml)
- [.github/workflows/test-nuget-package.yml](.github/workflows/test-nuget-package.yml)
- [.github/workflows/test-nuget-ubuntu.yml](.github/workflows/test-nuget-ubuntu.yml)
- [.github/workflows/test-nuget-win.yml](.github/workflows/test-nuget-win.yml)
- [.github/workflows/test-python-macos.yml](.github/workflows/test-python-macos.yml)
- [.github/workflows/test-python-ubuntu.yml](.github/workflows/test-python-ubuntu.yml)
- [.github/workflows/test-python-win.yml](.github/workflows/test-python-win.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [Version.txt](Version.txt)
- [cmake/FindHipoDeps.cmake](cmake/FindHipoDeps.cmake)
- [docs/src/installation.md](docs/src/installation.md)
- [docs/src/interfaces/cpp/index.md](docs/src/interfaces/cpp/index.md)
- [docs/src/interfaces/csharp.md](docs/src/interfaces/csharp.md)
- [docs/src/interfaces/other.md](docs/src/interfaces/other.md)
- [docs/src/interfaces/python/example-py.md](docs/src/interfaces/python/example-py.md)
- [docs/src/interfaces/python/index.md](docs/src/interfaces/python/index.md)
- [extern/CMakeLists.txt](extern/CMakeLists.txt)
- [highs/CMakeLists.txt](highs/CMakeLists.txt)
- [highs/HConfig.h.in](highs/HConfig.h.in)
- [meson.build](meson.build)
- [nuget/README.md](nuget/README.md)

</details>



## Purpose and Scope

This document covers how HiGHS is distributed across different platforms and package managers. It details the automated packaging workflows for Python wheels via `cibuildwheel`, the multi-platform NuGet package construction for .NET, Julia binary distribution, and alternative build support via Bazel and Meson.

## Package Distribution Overview

HiGHS employs a multi-channel distribution strategy to support various programming environments. Automated GitHub Actions pipelines generate platform-specific binaries for major package managers, ensuring that users can access high-performance solvers without local compilation.

Title: Distribution Pipeline Overview
```mermaid
graph TB
    subgraph "Source & Versioning"
        SRC["HiGHS Source"]
        V_TXT["Version.txt"]
        BAZEL_MOD["MODULE.bazel"]
    end
    
    subgraph "Automated Build Pipelines"
        WHEEL_WF[".github/workflows/build-wheels-push.yml"]
        NUGET_WF[".github/workflows/build-nuget-package.yml"]
        RELEASE_WF[".github/workflows/release-cpack.yml"]
    end
    
    subgraph "Distribution Channels"
        PYPI["PyPI (highspy)"]
        NUGET_ORG["NuGet (Highs.Native)"]
        RELEASES["GitHub Releases (Binaries)"]
        CONAN["Conan Center"]
    end
    
    V_TXT --> WHEEL_WF
    V_TXT --> NUGET_WF
    SRC --> RELEASE_WF
    
    WHEEL_WF --> PYPI
    NUGET_WF --> NUGET_ORG
    RELEASE_WF --> RELEASES
    
    subgraph "Target Platforms"
        LINUX["Linux (x64, ARM64)"]
        WINDOWS["Windows (x64, x32)"]
        MACOS["macOS (Universal)"]
    end
    
    PYPI --> LINUX & WINDOWS & MACOS
    NUGET_ORG --> LINUX & WINDOWS & MACOS
```

**Sources:** [README.md:10-16](), [Version.txt:1-3](), [MODULE.bazel:1-6](), [.github/workflows/build-wheels-push.yml:1-10]()

## Python Package Distribution (highspy)

The Python interface `highspy` is distributed as binary wheels and source distributions (`sdist`). The build process utilizes `cibuildwheel` to ensure compatibility across a wide matrix of Python versions and operating systems.

### Build Matrix and Tooling
HiGHS supports Python versions from 3.9 up to 3.14 [[.github/workflows/build-wheels-push.yml:51]](). The CI pipeline builds for:
- **Linux**: `manylinux_x86_64`, `manylinux_aarch64`, and `musllinux` variants [[.github/workflows/build-wheels-push.yml:41-46]]().
- **macOS**: `macosx_x86_64` (Intel) and `macosx_arm64` (Apple Silicon) [[.github/workflows/build-wheels-push.yml:47-48]]().
- **Windows**: `win_amd64` and `win32` [[.github/workflows/build-wheels-push.yml:49-50]]().

### Python Release Workflow
The release process is triggered by a published tag or manual dispatch [[.github/workflows/build-wheels-push.yml:5-8]](). It follows a multi-stage pipeline:
1. **build_sdist**: Generates the source distribution using `pipx run build --sdist` [[.github/workflows/build-wheels-push.yml:23]]().
2. **build_wheels**: Runs `pypa/cibuildwheel` across the platform matrix [[.github/workflows/build-wheels-push.yml:55]]().
3. **highspy-extras**: A separate set of wheels is built for `highspy-extras`, which includes additional dependencies like OpenBLAS for the HiPO solver [[.github/workflows/build-wheels-push.yml:65-96]]().
4. **upload_pypi**: Collects all artifacts and publishes to PyPI [[.github/workflows/build-wheels-push.yml:166-188]]().

**Sources:** [.github/workflows/build-wheels-push.yml:1-210](), [.github/workflows/build-python-package.yml:1-100]()

## .NET/C# Package Distribution (Highs.Native)

The `Highs.Native` NuGet package is a "native wrapper" package. It contains the compiled C++ shared libraries for all supported platforms, allowing .NET applications to run HiGHS via P/Invoke on Windows, Linux, or macOS.

### NuGet Multi-Platform Assembly
The assembly of the NuGet package is a coordinated effort across multiple CI jobs that upload artifacts to a central "packer" job.

| Build Job | Target Runtime Identifier (RID) | Key Flags |
|-----------|---------------------------------|-----------|
| `build_macos_intel` | `osx-x64` | `-DCSHARP=ON -DBUILD_DOTNET=ON` [[.github/workflows/build-nuget-package.yml:36]]() |
| `build_macos_arm` | `osx-arm64` | `-DCSHARP=ON -DBUILD_DOTNET=ON` [[.github/workflows/build-nuget-package.yml:61]]() |
| `build_linux` | `linux-x64` | `-DCSHARP=ON -DBUILD_DOTNET=ON` [[.github/workflows/build-nuget-package.yml:110]]() |
| `build_linux_arm64` | `linux-arm64` | `-DCMAKE_TOOLCHAIN_FILE=.../arm-toolchain.cmake` [[.github/workflows/build-nuget-package.yml:133]]() |
| `build_windows_32` | `win-x86` | `-A Win32 -DCMAKE_MSVC_RUNTIME_LIBRARY=MultiThreaded` [[.github/workflows/build-nuget-package.yml:87]]() |

The final `build_windows` job downloads all these artifacts [[.github/workflows/build-nuget-package.yml:169-197]]() and executes `dotnet pack` with the specified version [[.github/workflows/build-nuget-package.yml:208]]().

Title: NuGet Package Entity Mapping
```mermaid
graph LR
    subgraph "Code Entities (CMake/C#)"
        CS_PROJ["dotnet/Highs.Native/Highs.Native.csproj"]
        DOTNET_CMAKE["highs/CMakeLists.txt"]
        CS_EXAMPLE["examples/call_highs_from_csharp.cs"]
    end
    
    subgraph "Packaging Output"
        NUPKG["Highs.Native.nupkg"]
        RUNTIMES["runtimes/"]
    end
    
    DOTNET_CMAKE -- "configures dotnet targets" --> CS_PROJ
    CS_PROJ -- "defines package" --> NUPKG
    RUNTIMES -- "contains" --> LIBHIGHS["highs.dll / libhighs.so"]
    NUPKG -- "bundles" --> RUNTIMES
    CS_EXAMPLE -- "consumes" --> NUPKG
```

**Sources:** [.github/workflows/build-nuget-package.yml:25-214](), [.github/workflows/test-nuget-package.yml:1-210](), [highs/CMakeLists.txt:102-138]()

## Binary Releases and Licensing

HiGHS provides precompiled static binaries for various platforms via GitHub Releases [[README.md:139]](). The `release-cpack.yml` workflow uses CMake's `CPack` to generate these archives [[.github/workflows/release-cpack.yml:26]]().

### Licensing Variants
The distribution provides two distinct binary flavors:
1. **`*-mit`**: Contains the core HiGHS solver under the MIT license [[README.md:143]](). Built with `BUILD_STATIC_EXE=ON` [[.github/workflows/release-cpack.yml:209]]().
2. **`*-apache`**: Contains HiGHS integrated with the **HiPO** interior point solver. These are Apache-licensed due to the licensing of the dependencies of HiPO (like OpenBLAS) [[README.md:144]](). Built with `-DHIPO=ON -DBUILD_OPENBLAS=ON` [[.github/workflows/release-cpack.yml:23]]().

### Community Distributions
- **Nix**: A community-maintained Nix flake provides the `highs` binary and `highspy` package [[README.md:103-122]]().
- **Meson**: Community-provided Meson build files are available. It handles platform detection and granular compiler flags [[meson.build:1-68]]().
- **Julia**: Binary distribution is managed via `BinaryBuilder` and the `HiGHS_jll.jl` package [[README.md:53]]().

**Sources:** [README.md:135-147](), [.github/workflows/release-cpack.yml:1-260](), [meson.build:1-110]()

## Dependency Management: HiPO and OpenBLAS

When building the Apache-licensed version with the HiPO solver, HiGHS manages external BLAS dependencies through `cmake/FindHipoDeps.cmake`.

- **OpenBLAS Fetching**: If `BUILD_OPENBLAS` is enabled, CMake uses `FetchContent` to download and build a minimal version of OpenBLAS [[cmake/FindHipoDeps.cmake:84-170]]().
- **Minimal Flags**: To reduce binary size, it disables unused components like LAPACK, complex numbers, and single precision [[cmake/FindHipoDeps.cmake:95-103]]().
- **Metadata**: The system tracks the vendor and license of the linked BLAS for compliance [[cmake/FindHipoDeps.cmake:30-52]]().

**Sources:** [cmake/FindHipoDeps.cmake:1-170](), [highs/CMakeLists.txt:7-10]()

## Versioning System

HiGHS uses a centralized versioning file `Version.txt` to synchronize version numbers across all distribution platforms.

| File | Entity | Purpose |
|------|--------|---------|
| `Version.txt` | `HIGHS_MAJOR`, `HIGHS_MINOR`, `HIGHS_PATCH` | Authoritative source of versioning [[Version.txt:1-3]](). |
| `meson.build` | `version` | Meson project versioning [[meson.build:2]](). |
| `highs/CMakeLists.txt` | `SOVERSION` | Shared library versioning [[highs/CMakeLists.txt:42]](). |
| `dotnet pack` | `/p:Version` | Passed during NuGet creation [[.github/workflows/build-nuget-package.yml:208]](). |

**Sources:** [Version.txt:1-3](), [meson.build:1-5](), [highs/CMakeLists.txt:37-45](), [.github/workflows/build-nuget-package.yml:200-210]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/HighsRuntimeOptions.h](app/HighsRuntimeOptions.h)
- [app/RunHighs.cpp](app/RunHighs.cpp)
- [check/TestIis.cpp](check/TestIis.cpp)
- [highs/Highs.h](highs/Highs.h)
- [highs/io/HMPSIO.cpp](highs/io/HMPSIO.cpp)
- [highs/io/HMPSIO.h](highs/io/HMPSIO.h)
- [highs/lp_data/HConst.h](highs/lp_data/HConst.h)
- [highs/lp_data/HStruct.h](highs/lp_data/HStruct.h)
- [highs/lp_data/Highs.cpp](highs/lp_data/Highs.cpp)
- [highs/lp_data/HighsIis.cpp](highs/lp_data/HighsIis.cpp)
- [highs/lp_data/HighsIis.h](highs/lp_data/HighsIis.h)
- [highs/lp_data/HighsInfo.cpp](highs/lp_data/HighsInfo.cpp)
- [highs/lp_data/HighsInfo.h](highs/lp_data/HighsInfo.h)
- [highs/lp_data/HighsInterface.cpp](highs/lp_data/HighsInterface.cpp)
- [highs/lp_data/HighsLp.cpp](highs/lp_data/HighsLp.cpp)
- [highs/lp_data/HighsLp.h](highs/lp_data/HighsLp.h)
- [highs/lp_data/HighsLpSolverObject.h](highs/lp_data/HighsLpSolverObject.h)
- [highs/lp_data/HighsLpUtils.cpp](highs/lp_data/HighsLpUtils.cpp)
- [highs/lp_data/HighsLpUtils.h](highs/lp_data/HighsLpUtils.h)
- [highs/lp_data/HighsModelUtils.cpp](highs/lp_data/HighsModelUtils.cpp)
- [highs/lp_data/HighsModelUtils.h](highs/lp_data/HighsModelUtils.h)
- [highs/lp_data/HighsOptions.cpp](highs/lp_data/HighsOptions.cpp)
- [highs/lp_data/HighsOptions.h](highs/lp_data/HighsOptions.h)
- [highs/lp_data/HighsSolution.cpp](highs/lp_data/HighsSolution.cpp)
- [highs/lp_data/HighsSolution.h](highs/lp_data/HighsSolution.h)
- [highs/simplex/HApp.h](highs/simplex/HApp.h)
- [highs/util/HFactorRefactor.cpp](highs/util/HFactorRefactor.cpp)
- [highs/util/HighsSparseMatrix.cpp](highs/util/HighsSparseMatrix.cpp)
- [highs/util/HighsUtils.cpp](highs/util/HighsUtils.cpp)
- [highs/util/HighsUtils.h](highs/util/HighsUtils.h)

</details>



This document covers the fundamental classes and data structures that form the foundation of the HiGHS optimization solver. These core components provide the essential building blocks for representing optimization problems, managing solver configuration, handling solutions, and coordinating the solving process.

For details about specific sub-topics, see the following child pages:
- [The Highs Class](#2.1) — Main API interface and optimization pipeline.
- [LP Data Structures](#2.2) — `HighsLp`, `HighsModel`, and sparse matrix formats.
- [Options and Configuration System](#2.3) — `HighsOptions` and parameter management.
- [Model Input/Output](#2.4) — File format support and logging.

## Overview of Core Architecture

The HiGHS core is built around several key components that work together to provide a complete optimization solving framework. The architecture centers on the `Highs` class, which aggregates model data (`HighsModel`), configuration (`HighsOptions`), and solution results.

**Core Component Architecture**
```mermaid
graph TD
    Highs["Highs Class<br/>(Highs.h)"]
    HighsLp["HighsLp<br/>(HighsLp.h)"]
    HighsOptions["HighsOptions<br/>(HighsOptions.h)"]
    HighsSolution["HighsSolution<br/>(HStruct.h)"]
    HighsInfo["HighsInfo<br/>(HighsInfo.h)"]
    HighsBasis["HighsBasis<br/>(HStruct.h)"]
    HighsModel["HighsModel<br/>(HighsModel.h)"]
    
    Highs --> ["model_ : HighsModel"]
    Highs --> ["options_ : HighsOptions"]
    Highs --> ["solution_ : HighsSolution"]
    Highs --> ["info_ : HighsInfo"]
    Highs --> ["basis_ : HighsBasis"]
    HighsModel --> ["lp_ : HighsLp"]
    
    subgraph "Matrix Representation"
        HighsMatrix["HighsSparseMatrix<br/>(HighsSparseMatrix.h)"]
        HighsHessian["HighsHessian<br/>(HighsHessian.h)"]
    end
    
    HighsLp --> ["a_matrix_ : HighsSparseMatrix"]
    HighsModel --> ["hessian_ : HighsHessian"]
    
    subgraph "Status Management"
        HighsStatus["HighsStatus<br/>(HighsStatus.h)"]
        HighsModelStatus["HighsModelStatus<br/>(HConst.h)"]
    end
    
    Highs --> HighsStatus
    Highs --> HighsModelStatus
```
Sources: [highs/Highs.h:43-45](), [highs/lp_data/Highs.cpp:52-76](), [highs/lp_data/HConst.h:201-220](), [highs/lp_data/HStruct.h:20-86]()

## The Highs Class

The `Highs` class is the primary entry point for the library. It encapsulates the optimization pipeline, including presolve, solver selection, and postsolve. It manages the "incumbent" model and provides methods to modify it incrementally.

**Key Responsibilities:**
- **Model Loading**: Methods like `passModel()` [highs/Highs.h:118-151]() and `readModel()` [highs/Highs.h:217-217]().
- **Solver Execution**: The `run()` method triggers the optimization process [highs/Highs.h:234-234]().
- **IIS Computation**: Finding Irreducible Inconsistent Subsets for infeasible models via `getIis()` [highs/lp_data/HighsIis.cpp:157-160]().
- **State Management**: Clearing solver data via `clearSolver()` [highs/lp_data/Highs.cpp:70-76]() and releasing heap memory with `releaseMemory()` [highs/lp_data/Highs.cpp:85-138]().

For details, see [The Highs Class](#2.1).

**Core Highs Class Interface**
```mermaid
graph TD
    User["User Application"]
    HighsClass["Highs Class<br/>(Highs.cpp)"]
    
    subgraph "Model Operations"
        ReadModel["readModel()"]
        PassModel["passModel()"]
        ClearModel["clearModel()"]
    end
    
    subgraph "Solver Control"
        Run["run()"]
        GetIis["getIis()"]
        ReleaseMem["releaseMemory()"]
    end
    
    subgraph "Options Management"
        SetOption["setOptionValue()"]
        ReadOptions["readOptions()"]
    end
    
    subgraph "Solution Access"
        GetSolution["getSolution()"]
        GetInfo["getInfo()"]
        GetStatus["getModelStatus()"]
    end
    
    User --> HighsClass
    HighsClass --> ReadModel
    HighsClass --> PassModel
    HighsClass --> Run
    HighsClass --> SetOption
    HighsClass --> GetSolution
```
Sources: [highs/Highs.h:79-234](), [highs/lp_data/Highs.cpp:52-181]()

## Problem Data Structures

HiGHS uses specialized structures to represent mathematical programs. The `HighsLp` structure handles linear components, while `HighsModel` extends this to include quadratic terms and multiple objectives.

- **HighsLp**: Stores the linear objective, variable bounds, and the constraint matrix `a_matrix_` [highs/lp_data/HighsInterface.cpp:26-67]().
- **HighsHessian**: Stores quadratic objective terms, supporting `kTriangular` and `kSquare` formats [highs/lp_data/HighsInterface.cpp:68-87](), [highs/lp_data/HConst.h:136-136]().
- **Matrix Formats**: Supports `kColwise` (CSC) and `kRowwise` (CSR) through the `HighsSparseMatrix` class [highs/lp_data/HConst.h:134-134]().
- **Solution & Basis**: `HighsSolution` holds primal/dual values [highs/lp_data/HStruct.h:20-35](), while `HighsBasis` stores the status of variables (e.g., `kBasic`, `kLower`) [highs/lp_data/HStruct.h:60-86]().

For details, see [LP Data Structures](#2.2).

Sources: [highs/lp_data/HighsInterface.cpp:25-126](), [highs/lp_data/HConst.h:101-136](), [highs/lp_data/HStruct.h:20-86]()

## Configuration System

The `HighsOptions` system manages parameters using a record-based hierarchy. Each option is represented by an internal record which includes default values and validation logic.

**Option Management:**
- **Accessors**: Options are modified via `setOptionValue()` overloads for `bool`, `int`, `double`, and `string` [highs/lp_data/Highs.cpp:140-180]().
- **Persistence**: Options can be loaded from files using `readOptions()` [highs/lp_data/Highs.cpp:181-193]().
- **Record Types**: The system uses `OptionRecordBool`, `OptionRecordInt`, `OptionRecordDouble`, and `OptionRecordString` to store and validate values [highs/lp_data/HighsOptions.h:47-125]().

For details, see [Options and Configuration System](#2.3).

Sources: [highs/lp_data/Highs.cpp:140-193](), [highs/lp_data/HighsOptions.h:47-125](), [highs/lp_data/HConst.h:109-109]()

## Model Input/Output

HiGHS provides robust I/O for standard optimization file formats and a flexible logging system.

- **File Formats**: Native support for MPS and LP files via the `Filereader` architecture [highs/lp_data/Highs.cpp:21-23]().
- **Logging**: Controlled by `HighsLogOptions`. System supports different levels: `kInfo`, `kDetailed`, `kVerbose`, `kWarning`, and `kError` [highs/lp_data/HConst.h:47-47]().
- **IIS Reporting**: Specialized reporting for Irreducible Inconsistent Subsets, including iteration progress and final status via `HighsIis::reportFinal()` [highs/lp_data/HighsIis.cpp:116-131]().
- **Model Stats**: High-level summaries of model dimensions and types (LP, MIP, QP, etc.) are reported via `reportModelStats()` [highs/lp_data/HighsInterface.cpp:25-126]().

For details, see [Model Input/Output](#2.4).

Sources: [highs/lp_data/Highs.cpp:181-193](), [highs/lp_data/HighsIis.cpp:116-131](), [highs/lp_data/HighsInterface.cpp:25-126]()

---

# Page: The Highs Class

# The Highs Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [check/TestIis.cpp](check/TestIis.cpp)
- [check/TestUserScale.cpp](check/TestUserScale.cpp)
- [highs/Highs.h](highs/Highs.h)
- [highs/HighsRun.md](highs/HighsRun.md)
- [highs/lp_data/HStruct.h](highs/lp_data/HStruct.h)
- [highs/lp_data/Highs.cpp](highs/lp_data/Highs.cpp)
- [highs/lp_data/HighsCallback.cpp](highs/lp_data/HighsCallback.cpp)
- [highs/lp_data/HighsCallback.h](highs/lp_data/HighsCallback.h)
- [highs/lp_data/HighsCallbackStruct.h](highs/lp_data/HighsCallbackStruct.h)
- [highs/lp_data/HighsIis.cpp](highs/lp_data/HighsIis.cpp)
- [highs/lp_data/HighsIis.h](highs/lp_data/HighsIis.h)
- [highs/lp_data/HighsInterface.cpp](highs/lp_data/HighsInterface.cpp)
- [highs/lp_data/HighsLpSolverObject.h](highs/lp_data/HighsLpSolverObject.h)
- [highs/lp_data/HighsSolve.cpp](highs/lp_data/HighsSolve.cpp)
- [highs/lp_data/HighsSolve.h](highs/lp_data/HighsSolve.h)
- [highs/simplex/HApp.h](highs/simplex/HApp.h)

</details>



## Purpose and Scope

This document covers the main `Highs` class, which serves as the primary interface for interacting with the HiGHS optimization solver. The `Highs` class provides the core API for model management, solver control, and result retrieval. For detailed information about the underlying LP data structures, see [LP Data Structures](#2.2). For configuration management, see [Options and Configuration System](#2.3). For file I/O operations, see [Model Input/Output](#2.4).

## Class Overview

The `Highs` class is the central orchestrator of the HiGHS solver system. It encapsulates model data, solver options, and provides a unified interface for optimization operations. The class manages the lifecycle of optimization problems from model construction through solving to result extraction.

**Core Responsibilities of the Highs Class:**
```mermaid
graph TD
    [HighsClass] --> [ModelMgmt]
    [HighsClass] --> [SolverCtrl]
    [HighsClass] --> [OptionsMgmt]
    [HighsClass] --> [ResultAccess]
    [HighsClass] --> [BasisOps]
    
    [ModelMgmt] --> [readModel]
    [ModelMgmt] --> [passModel]
    [ModelMgmt] --> [addColsRows]
    [ModelMgmt] --> [changeModel]
    
    [SolverCtrl] --> [run]
    [SolverCtrl] --> [presolve]
    [SolverCtrl] --> [getModelStatus]
    
    [OptionsMgmt] --> [setOptionValue]
    [OptionsMgmt] --> [readOptions]
    
    [ResultAccess] --> [getSolution]
    [ResultAccess] --> [getInfo]
    [ResultAccess] --> [getIis]
    
    [BasisOps] --> [getBasis]
    [BasisOps] --> [setBasis]

    subgraph "Code Entities"
    [HighsClass]
    [readModel]
    [passModel]
    [run]
    [getIis]
    [setOptionValue]
    end
```
Sources: [highs/Highs.h:43-45](), [highs/Highs.h:81-96](), [highs/Highs.h:120-151](), [highs/Highs.h:217-218](), [highs/Highs.h:245-255]()

## Core Interface Methods

The `Highs` class provides several categories of methods that form the core API:

### Model Loading and Construction Methods

| Method Category | Key Methods | Purpose |
|-----------------|-------------|---------|
| **File I/O** | `readModel()`, `readBasis()` | Load models or basis files [highs/Highs.h:217-222]() |
| **Model Passing** | `passModel()`, `passHessian()` | Pass complete `HighsModel`, `HighsLp`, or Hessian data [highs/Highs.h:120-164]() |
| **Incremental Building** | `addCols()`, `addRows()`, `addLinearObjective()` | Build models piece by piece [highs/Highs.h:175-176]() |
| **Memory Management**| `clear()`, `releaseMemory()` | Reset state or free heap memory [highs/lp_data/Highs.cpp:58-138]() |

**Model Construction Workflow:**
```mermaid
graph TD
    [Start] --> [Choice]
    
    [Choice] -->|"readModel()"| [ValidateModel]
    [Choice] -->|"passModel()"| [ValidateModel]
    [Choice] -->|"Incremental"| [BuildStep]
    
    [BuildStep] --> [MoreBuild]
    [MoreBuild] -->|"Yes"| [BuildStep]
    [MoreBuild] -->|"No"| [ValidateModel]
    
    [ValidateModel] --> [assessLp]
    [assessLp] --> [Ready]
    
    [Ready] --> [Modify]
    [Modify] -->|"changeLpCosts()"| [Ready]
    [Modify] -->|"No"| [Solve]

    subgraph "Logic Flow"
    [Choice]{"Model Source?"}
    [MoreBuild]{"More components?"}
    [Modify]{"Modify?"}
    [Solve]["Highs::run()"]
    end
```
Sources: [highs/lp_data/Highs.cpp:58-62](), [highs/Highs.h:120-151]()

### Solver Control Methods

The solver control interface manages the optimization process:

```mermaid
graph LR
    subgraph "Pre-Solve Phase"
        [presolve]
    end
    
    subgraph "Solve Phase"
        [run]
        [getModelStatus]
    end
    
    subgraph "Post-Solve Phase"
        [getSolution]
        [getInfo]
        [getIis]
    end
    
    [presolve] --> [run]
    [run] --> [getModelStatus]
    [getModelStatus] --> [getSolution]
    [getSolution] --> [getInfo]
```
Sources: [highs/Highs.h:245-255](), [highs/Highs.h:312-320](), [highs/Highs.h:360-370]()

## Optimization Pipeline: run()

The `run()` method is the primary entry point for solving a model. It has evolved to handle multiple problem classes (LP, MIP, QP) and performs "HiGHS files" actions like reading/writing solutions based on options [highs/HighsRun.md:3-28](). Internally, it dispatches to `solveLp` or specialized solvers like the MIP solver [highs/lp_data/HighsSolve.cpp:20-117]().

```mermaid
graph TD
    [Highs::run] --> [solveLp]
    [Highs::run] --> [HighsMipSolver::run]
    
    [solveLp] --> [solveLpSimplex]
    [solveLp] --> [solveLpIpx]
    [solveLp] --> [solveLpHipo]
    [solveLp] --> [solveLpCupdlp]
    
    [solveLpSimplex] --> [HEkk]
    [solveLpIpx] --> [IpxWrapper]
    [solveLpHipo] --> [HiPO]

    subgraph "Solver Entities"
    [solveLp]
    [solveLpSimplex]
    [HEkk]
    [HighsMipSolver]
    end
```
Sources: [highs/lp_data/HighsSolve.cpp:20-117](), [highs/simplex/HApp.h:94-150](), [highs/HighsRun.md:98-124]()

## Irreducible Inconsistent Set (IIS) Computation

HiGHS provides a mechanism for diagnosing infeasible models via the `getIis()` method, which computes an Irreducible Inconsistent Set.

### IIS Workflow
1. **Initial Check**: `trivial()` check for simple bound contradictions where `lower - upper > 2 * tolerance` [highs/lp_data/HighsIis.cpp:157-175]().
2. **Strategy Selection**: Controlled by `iis_strategy` option, allowing row or column priority [highs/lp_data/HighsIis.h:128](), [check/TestIis.cpp:13-16]().
3. **Reduction Loop**: Iteratively removes constraints/bounds and resolves to determine if the model remains infeasible [highs/lp_data/HighsIis.h:106-110]().
4. **Result Extraction**: Populates the `HighsIis` structure with conflicting row and column indices [highs/lp_data/HighsIis.cpp:133-141]().

Sources: [highs/lp_data/HighsIis.cpp:157-175](), [highs/lp_data/HighsIis.h:77-137](), [check/TestIis.cpp:66-70]()

## Model Manipulation and Stats

The `Highs` class offers methods to query model properties and statistics.

### reportModelStats()
This method analyzes the `HighsLp` and `HighsHessian` to determine the problem type (LP, MIP, QP, MIQP) and logs counts of variables (binary, integer, semi-continuous) and non-zeros [highs/lp_data/HighsInterface.cpp:25-126]().

### standard_form transformation
The `formStandardFormLp()` method transforms the user's model into a standardized row-wise format required by specific sub-solvers like the IPM [highs/lp_data/HighsInterface.cpp:128-180]().

## Advanced Basis Operations

The `Highs` class provides basis manipulation capabilities:
- `getBasis()`: Retrieve the current logical/structural basis [highs/Highs.h:312-315]().
- `setBasis()`: Manually provide a basis to warm-start the simplex solver [highs/Highs.h:320-323]().
- `clearSolverDualData()`: Invalidates internal dual information while keeping the model [highs/lp_data/Highs.cpp:78-83]().

Sources: [highs/Highs.h:312-323](), [highs/lp_data/Highs.cpp:78-83]()

## Component Integration Architecture

The `Highs` class serves as the integration point for all major system components:

```mermaid
graph TD
    [HighsClass] --> [HighsModel]
    [HighsClass] --> [HighsOptions]
    [HighsClass] --> [HighsSolution]
    [HighsClass] --> [HighsInfo]
    [HighsClass] --> [HighsIis]
    
    [HighsClass] --> [Solvers]
    [Solvers] --> [HEkk]
    [Solvers] --> [HighsMipSolver]
    [Solvers] --> [IpxWrapper]
    
    [HighsClass] --> [HighsTimer]

    subgraph "Entity Mapping"
    [HighsClass]
    [HighsModel]
    [HEkk]
    [HighsMipSolver]
    end
```
Sources: [highs/Highs.h:16-25](), [highs/lp_data/Highs.cpp:21-38](), [highs/lp_data/HStruct.h:20-86]()

---

# Page: LP Data Structures

# LP Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [check/TestHighsHessian.cpp](check/TestHighsHessian.cpp)
- [check/TestHighsModel.cpp](check/TestHighsModel.cpp)
- [check/TestModelProperties.cpp](check/TestModelProperties.cpp)
- [check/TestNames.cpp](check/TestNames.cpp)
- [highs/io/HMPSIO.cpp](highs/io/HMPSIO.cpp)
- [highs/io/HMPSIO.h](highs/io/HMPSIO.h)
- [highs/io/HMpsFF.cpp](highs/io/HMpsFF.cpp)
- [highs/io/HMpsFF.h](highs/io/HMpsFF.h)
- [highs/lp_data/HighsInfo.cpp](highs/lp_data/HighsInfo.cpp)
- [highs/lp_data/HighsInfo.h](highs/lp_data/HighsInfo.h)
- [highs/lp_data/HighsLp.cpp](highs/lp_data/HighsLp.cpp)
- [highs/lp_data/HighsLp.h](highs/lp_data/HighsLp.h)
- [highs/lp_data/HighsLpUtils.cpp](highs/lp_data/HighsLpUtils.cpp)
- [highs/lp_data/HighsLpUtils.h](highs/lp_data/HighsLpUtils.h)
- [highs/lp_data/HighsModelUtils.cpp](highs/lp_data/HighsModelUtils.cpp)
- [highs/lp_data/HighsModelUtils.h](highs/lp_data/HighsModelUtils.h)
- [highs/lp_data/HighsSolution.cpp](highs/lp_data/HighsSolution.cpp)
- [highs/lp_data/HighsSolution.h](highs/lp_data/HighsSolution.h)
- [highs/model/HighsHessian.cpp](highs/model/HighsHessian.cpp)
- [highs/model/HighsHessian.h](highs/model/HighsHessian.h)
- [highs/model/HighsHessianUtils.cpp](highs/model/HighsHessianUtils.cpp)
- [highs/model/HighsHessianUtils.h](highs/model/HighsHessianUtils.h)
- [highs/util/HFactorRefactor.cpp](highs/util/HFactorRefactor.cpp)
- [highs/util/HighsMatrixUtils.cpp](highs/util/HighsMatrixUtils.cpp)
- [highs/util/HighsMatrixUtils.h](highs/util/HighsMatrixUtils.h)
- [highs/util/HighsSparseMatrix.cpp](highs/util/HighsSparseMatrix.cpp)
- [highs/util/HighsUtils.cpp](highs/util/HighsUtils.cpp)
- [highs/util/HighsUtils.h](highs/util/HighsUtils.h)

</details>



This document covers the core data structures used to represent linear programming (LP) problems in HiGHS, including the main `HighsLp` class, solution storage, basis representation, and matrix formats. For information about the `Highs` class interface and API methods, see [The Highs Class](#2.1). For details about configuration and parameter management, see [Options and Configuration System](#2.3).

## Core LP Representation

The fundamental LP data structure in HiGHS is the `HighsLp` class, which stores all problem data including variables, constraints, objective function, and bounds. This class serves as the primary container for optimization problem definition.

Title: HighsLp Class Structure
```mermaid
graph TD
    HighsLp["HighsLp"] --> num_col_["num_col_<br/>HighsInt"]
    HighsLp --> num_row_["num_row_<br/>HighsInt"]
    HighsLp --> col_cost_["col_cost_<br/>vector&lt;double&gt;"]
    HighsLp --> col_lower_["col_lower_<br/>vector&lt;double&gt;"]
    HighsLp --> col_upper_["col_upper_<br/>vector&lt;double&gt;"]
    HighsLp --> row_lower_["row_lower_<br/>vector&lt;double&gt;"]
    HighsLp --> row_upper_["row_upper_<br/>vector&lt;double&gt;"]
    HighsLp --> a_matrix_["a_matrix_<br/>HighsSparseMatrix"]
    HighsLp --> sense_["sense_<br/>ObjSense"]
    HighsLp --> offset_["offset_<br/>double"]
    HighsLp --> integrality_["integrality_<br/>vector&lt;HighsVarType&gt;"]
    
    a_matrix_ --> format_["format_<br/>MatrixFormat"]
    a_matrix_ --> start_["start_<br/>vector&lt;HighsInt&gt;"]
    a_matrix_ --> index_["index_<br/>vector&lt;HighsInt&gt;"]
    a_matrix_ --> value_["value_<br/>vector&lt;double&gt;"]
```

The `HighsLp` class contains essential problem dimensions (`num_col_`, `num_row_`), objective coefficients (`col_cost_`), variable and constraint bounds, and the constraint matrix (`a_matrix_`). The constraint matrix uses sparse storage through the `HighsSparseMatrix` class. Integrality constraints are tracked via the `integrality_` vector using `HighsVarType` [highs/lp_data/HighsLp.h:19-66](). The `isMip()` method checks if any variables have non-continuous types [highs/lp_data/HighsLp.cpp:18-26]().

Sources: [highs/lp_data/HighsLp.h:19-66](), [highs/lp_data/HighsLp.cpp:18-50](), [highs/lp_data/HighsLp.cpp:142-145]()

## Matrix Storage Formats

HiGHS supports multiple sparse matrix storage formats for the constraint matrix, with automatic conversion between formats as needed by different solvers and operations.

Title: HighsSparseMatrix Formats
```mermaid
graph TD
    HighsSparseMatrix["HighsSparseMatrix"] --> MatrixFormat["MatrixFormat"]
    
    MatrixFormat --> kColwise["kColwise<br/>Column-wise CSC"]
    MatrixFormat --> kRowwise["kRowwise<br/>Row-wise CSR"] 
    MatrixFormat --> kRowwisePartitioned["kRowwisePartitioned<br/>Partitioned CSR"]
    
    kColwise --> col_start["start_[col] to start_[col+1]<br/>entries for column col"]
    kRowwise --> row_start["start_[row] to start_[row+1]<br/>entries for row row"]
    
    col_start --> col_indices["index_[k] = row index<br/>value_[k] = coefficient"]
    row_start --> row_indices["index_[k] = col index<br/>value_[k] = coefficient"]
```

The matrix format affects performance of different operations. Column-wise format (`kColwise`) is preferred for simplex operations, while row-wise format (`kRowwise`) is used for adding constraints and some presolve operations. The function `setFormat()` [highs/lp_data/HighsLp.cpp:155-157]() is used to set the matrix orientation. Matrix values are validated against `small_matrix_value` and `large_matrix_value` during assessment [highs/util/HighsMatrixUtils.cpp:20-56]().

Sources: [highs/lp_data/HighsLp.cpp:155-157](), [highs/util/HighsMatrixUtils.cpp:20-56](), [highs/lp_data/HighsLpUtils.cpp:87-92]()

## Solution Data Structures

Solutions and basis information are stored in separate structures that complement the problem definition in `HighsLp`.

Title: Solution and Basis Entities
```mermaid
graph TD
    HighsSolution["HighsSolution"] --> col_value["col_value<br/>vector&lt;double&gt;"]
    HighsSolution --> row_value["row_value<br/>vector&lt;double&gt;"]
    HighsSolution --> col_dual["col_dual<br/>vector&lt;double&gt;"]
    HighsSolution --> row_dual["row_dual<br/>vector&lt;double&gt;"]
    HighsSolution --> value_valid["value_valid<br/>bool"]
    HighsSolution --> dual_valid["dual_valid<br/>bool"]
    
    HighsBasis["HighsBasis"] --> col_status["col_status<br/>vector&lt;HighsBasisStatus&gt;"]
    HighsBasis --> row_status["row_status<br/>vector&lt;HighsBasisStatus&gt;"]
    HighsBasis --> valid["valid<br/>bool"]
    
    col_status --> kBasic["kBasic"]
    col_status --> kLower["kLower"] 
    col_status --> kUpper["kUpper"]
    col_status --> kZero["kZero"]
    col_status --> kNonbasic["kNonbasic"]
```

The `HighsSolution` structure stores both primal values (`col_value`, `row_value`) and dual values (`col_dual`, `row_dual`) with validity flags [highs/lp_data/HighsSolution.cpp:137-138](). The `HighsBasis` structure tracks which variables are basic or nonbasic for simplex-based solvers. Basis statuses include `kLower`, `kBasic`, `kUpper`, `kZero`, and `kNonbasic` [highs/lp_data/HighsModelUtils.cpp:90-118]().

Sources: [highs/lp_data/HighsSolution.h:129-161](), [highs/lp_data/HighsSolution.cpp:137-183](), [highs/lp_data/HighsModelUtils.cpp:90-118]()

## Model and Information Structures

The `HighsModel` class serves as a higher-level container that combines LP data with quadratic information for QP problems. Solution quality and solver statistics are tracked via `HighsInfo`.

Title: Model Container and Statistics
```mermaid
graph TD
    HighsModel["HighsModel"] --> lp_["lp_<br/>HighsLp"]
    HighsModel --> hessian_["hessian_<br/>HighsHessian"]
    
    HighsInfo["HighsInfo"] --> objective_function_value["objective_function_value<br/>double"]
    HighsInfo --> num_primal_infeasibilities["num_primal_infeasibilities<br/>HighsInt"]
    HighsInfo --> max_primal_infeasibility["max_primal_infeasibility<br/>double"]
    HighsInfo --> simplex_iteration_count["simplex_iteration_count<br/>HighsInt"]
    
    lp_ --> LinearProblem["Linear Problem Data"]
    hessian_ --> QuadraticTerms["HighsHessian"]
```

`HighsInfo` provides detailed feedback on the optimization result, including KKT failures and iteration counts. The function `getKktFailures()` computes residuals and infeasibilities to populate this structure [highs/lp_data/HighsSolution.cpp:30-130](). Quadratic terms are managed in the `HighsHessian` structure, which supports symmetric storage and validation through `assessHessian()` [highs/model/HighsHessianUtils.cpp:22-90]().

Sources: [highs/lp_data/HighsInfo.h:20-150](), [highs/lp_data/HighsSolution.cpp:30-130](), [highs/lp_data/HighsModelUtils.cpp:180-187](), [highs/model/HighsHessianUtils.cpp:22-90]()

## Data Validation and Modification

HiGHS provides extensive validation and modification capabilities for LP data structures, ensuring data integrity and supporting dynamic problem modification.

| Operation Category | Key Functions | Purpose |
|-------------------|---------------|---------|
| Validation | `assessLp()`, `lpDimensionsOk()` | Check problem consistency and dimensions [highs/lp_data/HighsLpUtils.cpp:33-105]() |
| Matrix Operations | `assessMatrix()`, `setFormat()` | Validate matrix coefficients and orientations [highs/util/HighsMatrixUtils.cpp:20-56]() |
| Bound Changes | `changeLpColBounds()`, `changeLpRowBounds()` | Modify variable/constraint bounds [highs/lp_data/HighsLpUtils.h:136-144]() |
| Integrity | `assessCosts()`, `assessBounds()` | Validate numerical ranges and integrality [highs/lp_data/HighsLpUtils.cpp:49-71]() |
| Hessian | `assessHessian()`, `normaliseHessian()` | Validate and normalize quadratic data [highs/model/HighsHessianUtils.cpp:22-60]() |

Title: Data Flow and Validation Pipeline
```mermaid
graph LR
    UserInput["User LP Data"] --> Validation["assessLp()"]
    Validation --> DimCheck["lpDimensionsOk()"]
    DimCheck --> Normalization["assessCosts() / assessBounds()"]
    Normalization --> MatrixSetup["a_matrix_.assess()"]
    MatrixSetup --> SolverReady["HighsLp instance"]
    
    SolverReady --> Modification["changeLpCosts() / changeLpColBounds()"]
    Modification --> Revalidation["Incremental Validation"]
    Revalidation --> SolverReady
```

The validation process includes checking for infinite values, duplicate matrix entries, dimension consistency, and bound feasibility. If entries are removed during assessment (e.g., small values below tolerance), the matrix vectors are resized to prevent downstream errors [highs/lp_data/HighsLpUtils.cpp:95-99]().

Sources: [highs/lp_data/HighsLpUtils.cpp:33-105](), [highs/lp_data/HighsLpUtils.h:132-145](), [highs/util/HighsMatrixUtils.cpp:20-56](), [highs/model/HighsHessianUtils.cpp:22-90]()

## Memory Management and Performance

HiGHS LP data structures are designed for efficient memory usage and performance, particularly for large-scale problems.

Title: LP Memory and Access Optimization
```mermaid
graph TD
    MemoryLayout["LP Memory Layout"] --> VectorStorage["STL Vector Storage<br/>Contiguous memory"]
    MemoryLayout --> SparseFormat["HighsSparseMatrix<br/>CSC/CSR formats"]
    
    Performance["Performance Optimizations"] --> MatrixOrientation["Matrix Orientation<br/>kColwise vs kRowwise"]
    Performance --> InplaceOps["In-place Modifications<br/>Minimize copies"]
    Performance --> NameMapping["Name to Index Mapping<br/>unordered_map&lt;string, int&gt;"]
    
    VectorStorage --> AutoResize["exactResize()"]
    NameMapping --> getIndexFromName["getIndexFromName()"]
```

The data structures support efficient resizing via `exactResize()`, which ensures vectors like `col_cost_` and `row_lower_` match current dimensions [highs/lp_data/HighsLp.cpp:159-170](). For models with named variables, HiGHS maintains an internal mapping to allow efficient retrieval of indices by name via `getIndexFromName` [highs/lp_data/HighsLpUtils.h:33-37]().

Sources: [highs/lp_data/HighsLp.cpp:159-170](), [highs/lp_data/HighsLpUtils.h:33-37](), [highs/lp_data/HighsLpUtils.cpp:95-99]()

---

# Page: Options and Configuration System

# Options and Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FEATURES.md](FEATURES.md)
- [app/HighsRuntimeOptions.h](app/HighsRuntimeOptions.h)
- [app/RunHighs.cpp](app/RunHighs.cpp)
- [check/TestBasis.cpp](check/TestBasis.cpp)
- [check/TestBasisSolves.cpp](check/TestBasisSolves.cpp)
- [check/TestCheckSolution.cpp](check/TestCheckSolution.cpp)
- [check/TestInfo.cpp](check/TestInfo.cpp)
- [check/TestOptions.cpp](check/TestOptions.cpp)
- [docs/src/guide/further.md](docs/src/guide/further.md)
- [docs/src/interfaces/cpp/library.md](docs/src/interfaces/cpp/library.md)
- [docs/src/options/definitions.md](docs/src/options/definitions.md)
- [docs/src/parallel.md](docs/src/parallel.md)
- [docs/src/solvers.md](docs/src/solvers.md)
- [docs/src/terminology.md](docs/src/terminology.md)
- [highs/lp_data/HConst.h](highs/lp_data/HConst.h)
- [highs/lp_data/HighsOptions.cpp](highs/lp_data/HighsOptions.cpp)
- [highs/lp_data/HighsOptions.h](highs/lp_data/HighsOptions.h)

</details>



The Options and Configuration System provides comprehensive parameter management for HiGHS, handling user preferences, solver settings, and runtime configuration across multiple interfaces. This system supports type-safe option validation, file-based configuration, command-line parsing, and programmatic access through multiple APIs.

For information about the core solver interfaces that consume these options, see [The Highs Class](2.1). For details about file I/O operations that load and save option configurations, see [Model Input/Output](2.4).

## System Architecture

The options system operates through multiple interconnected components that handle different aspects of configuration management. At its core, the system uses an `OptionRecord` hierarchy to store metadata and pointers to the actual option values.

Title: Options Data Flow and Lifecycle
```mermaid
graph TB
    subgraph "External Configuration Sources"
        CLI["Command Line Arguments"]
        FILE["Options Files (.set)"]
        API["Programmatic API Calls"]
    end
    
    subgraph "Parsing and Loading Layer"
        CMD_OPTIONS["HighsCommandLineOptions"]
        LOAD_OPTIONS["loadOptions()"]
        SETUP_CLI["setupCommandLineOptions()"]
    end
    
    subgraph "Core Options Management"
        HIGHS_OPTIONS["HighsOptions"]
        LOG_OPTIONS["HighsLogOptions"]
        OPTION_RECORDS["std::vector<OptionRecord*>"]
    end
    
    subgraph "Validation and Type System"
        CHECK_OPTIONS["checkOptions()"]
        SET_LOCAL["setLocalOptionValue()"]
        OPTION_TYPES["HighsOptionType enum"]
    end
    
    subgraph "Highs Core Interface"
        HIGHS_CLASS["Highs class"]
        PASS_OPTIONS["passOptions()"]
        GET_OPTIONS["getOptions()"]
        SET_OPTION["setOptionValue()"]
        WRITE_OPTIONS["writeOptions()"]
    end
    
    CLI --> SETUP_CLI
    FILE --> LOAD_OPTIONS
    API --> SET_OPTION
    
    SETUP_CLI --> CMD_OPTIONS
    LOAD_OPTIONS --> HIGHS_OPTIONS
    CMD_OPTIONS --> HIGHS_OPTIONS
    
    HIGHS_OPTIONS --> LOG_OPTIONS
    HIGHS_OPTIONS --> OPTION_RECORDS
    
    OPTION_RECORDS --> CHECK_OPTIONS
    OPTION_RECORDS --> SET_LOCAL
    CHECK_OPTIONS --> OPTION_TYPES
    
    HIGHS_OPTIONS --> PASS_OPTIONS
    PASS_OPTIONS --> HIGHS_CLASS
    HIGHS_CLASS --> GET_OPTIONS
    HIGHS_CLASS --> SET_OPTION
    HIGHS_CLASS --> WRITE_OPTIONS
```
**Sources:** [app/RunHighs.cpp:42-105](), [highs/lp_data/HighsOptions.h:29-125](), [check/TestOptions.cpp:92-104]()

## Core Configuration Components

The system's data structures and primary interfaces map directly to specific code entities. The `HighsOptions` class contains the actual configuration values, while the `OptionRecord` hierarchy provides the reflection mechanism for runtime access.

### OptionRecord Hierarchy
All parameters are tracked via the `OptionRecord` base class and its type-specific derivatives:
- `OptionRecordBool`: Manages `bool` values [highs/lp_data/HighsOptions.h:47-62]().
- `OptionRecordInt`: Manages `HighsInt` values with range bounds [highs/lp_data/HighsOptions.h:64-84]().
- `OptionRecordDouble`: Manages `double` values with range bounds [highs/lp_data/HighsOptions.h:86-107]().
- `OptionRecordString`: Manages `std::string` values [highs/lp_data/HighsOptions.h:109-125]().

### Code Entity Relationship
Title: Configuration Code Entities and Relationships
```mermaid
graph TD
    subgraph "HighsOptions Structure"
        MAIN_OPTIONS["HighsOptions"]
        LOG_OPTS["log_options: HighsLogOptions"]
        RECORDS["records: std::vector<OptionRecord*>"]
    end
    
    subgraph "Runtime Configuration (app/HighsRuntimeOptions.h)"
        CMD_LINE["HighsCommandLineOptions struct"]
        MODEL_FILE["model_file: std::string"]
    end
    
    subgraph "External API Methods (Highs.h)"
        SET_OPTION_VAL["setOptionValue()"]
        GET_OPTION_VAL["getOptionValue()"]
        GET_OPTION_TYPE["getOptionType()"]
        GET_NUM_OPTIONS["getNumOptions()"]
        GET_OPTION_NAME["getOptionName()"]
        WRITE_OPTIONS_API["writeOptions()"]
    end
    
    subgraph "Internal Validation (HighsOptions.cpp)"
        CHECK_OPTIONS_FUNC["checkOptions()"]
        SET_LOCAL_VAL["setLocalOptionValue()"]
        SOLVER_OK["optionSolverOk()"]
    end
    
    MAIN_OPTIONS --> LOG_OPTS
    MAIN_OPTIONS --> RECORDS
    
    CMD_LINE --> MODEL_FILE
    
    SET_OPTION_VAL --> SET_LOCAL_VAL
    GET_OPTION_VAL --> RECORDS
    GET_OPTION_TYPE --> RECORDS
    GET_NUM_OPTIONS --> RECORDS
    GET_OPTION_NAME --> RECORDS
    
    RECORDS --> CHECK_OPTIONS_FUNC
    SET_LOCAL_VAL --> SOLVER_OK
```
**Sources:** [highs/lp_data/HighsOptions.h:29-170](), [app/HighsRuntimeOptions.h:25-44](), [highs/lp_data/HighsOptions.cpp:82-111]()

## Option Types and Validation

The system supports four primary option types defined in the `HighsOptionType` enum [highs/lp_data/HConst.h:109-109](). Validation is performed during assignment to ensure numerical stability and solver compatibility.

| Type | Class Name | Validation Features |
|------|------------|-------------------|
| `bool` | `OptionRecordBool` | `boolFromString` handles "true/false", "T/F", "on/off" [highs/lp_data/HighsOptions.h:148-149](). |
| `HighsInt` | `OptionRecordInt` | Validates against `lower_bound` and `upper_bound` [highs/lp_data/HighsOptions.h:67-69](). |
| `double` | `OptionRecordDouble` | Validates against `lower_bound` and `upper_bound` [highs/lp_data/HighsOptions.h:89-91](). |
| `string` | `OptionRecordString` | Validates against fixed sets via functions like `optionSolverOk` [highs/lp_data/HighsOptions.cpp:82-111](). |

### Solver Option Validation
The `solver` option is a string that undergoes strict validation in `optionSolverOk` [highs/lp_data/HighsOptions.cpp:82-111]().
- Supported values: `simplex`, `ipm`, `ipx`, `pdlp`, `qpasm`, `hipdlp`, and `choose` [highs/lp_data/HighsOptions.cpp:84-89]().
- `hipo`: Checked for availability via `HighsExternalApi::isAvailable<HighsExtras::hipo>()` [highs/lp_data/HighsOptions.cpp:86-87]().
- String values (except file names) are converted to lower case before validation [FEATURES.md:9-10]().

**Sources:** [highs/lp_data/HighsOptions.h:47-125](), [highs/lp_data/HighsOptions.cpp:82-111](), [highs/lp_data/HConst.h:109-109](), [FEATURES.md:9-10]()

## Configuration Sources and Loading

### Command Line Processing
The `setupCommandLineOptions` function uses `CLI11` to define the mapping between command-line flags and the `HighsCommandLineOptions` structure [app/HighsRuntimeOptions.h:46-152]().
- `--model_file` (or `-m`) for the input model [app/HighsRuntimeOptions.h:57-62]().
- `--options_file` for a separate settings file [app/HighsRuntimeOptions.h:64-67]().
- Algorithmic overrides: `--presolve`, `--solver`, `--parallel`, `--threads`, `--time_limit`, and `--random_seed` [app/HighsRuntimeOptions.h:99-132]().

### File-Based Configuration
Options can be loaded from a file using `loadOptionsFromFile` [app/HighsRuntimeOptions.h:173-183](). The parser ignores lines containing only spaces [FEATURES.md:110-113](). If the file is empty, HiGHS returns `HighsLoadOptionsStatus::kEmpty` [app/HighsRuntimeOptions.h:177]().

### Programmatic API
Users interacting with the `Highs` class can use:
- `setOptionValue(const std::string& name, const T& value)`: Performs type checking and bound validation via `setLocalOptionValue` [check/TestOptions.cpp:117-156]().
- `writeOptions(const std::string& filename, const bool report_only_non_default)`: Generates a summary of current settings. Passing an empty string logs to the user stream [app/RunHighs.cpp:111]().

**Sources:** [app/HighsRuntimeOptions.h:46-183](), [app/RunHighs.cpp:42-105](), [check/TestOptions.cpp:92-113](), [FEATURES.md:110-113]()

## Logging and I/O Configuration

The `HighsLogOptions` structure manages output streams and verbosity levels [highs/lp_data/HighsOptions.h:127-129]().
- **File Management**: `highsOpenLogFile` handles opening the stream, appending to existing files, and updating the `log_file` option record [highs/lp_data/HighsOptions.cpp:20-45]().
- **Output Control**: The `output_flag` acts as a master switch. If `false`, HiGHS avoids creating empty log files [app/RunHighs.cpp:97-99]().
- **Default Behavior**: The CLI application sets `kHighsRunLogFile` as the default log file name for the app [app/RunHighs.cpp:54]().
- **Shutdown**: `runHighsReturn` ensures the log header is written and the log file is explicitly closed via `highs.closeLogFile()` [app/RunHighs.cpp:27-35]().

Title: Logging Configuration Logic
```mermaid
graph LR
    subgraph "Logging Control"
        OUT_FLAG["output_flag (bool)"]
        LOG_FILE_OPT["log_file (string)"]
    end
    
    subgraph "Internal State"
        LOG_OPTS_STRUCT["HighsLogOptions"]
        LOG_STREAM["log_stream (FILE*)"]
    end
    
    subgraph "Functions"
        OPEN_LOG["highsOpenLogFile()"]
        LOG_USER["highsLogUser()"]
        CLOSE_LOG["closeLogFile()"]
    end
    
    LOG_FILE_OPT --> OPEN_LOG
    OPEN_LOG --> LOG_STREAM
    LOG_STREAM --> LOG_OPTS_STRUCT
    OUT_FLAG --> LOG_USER
    LOG_OPTS_STRUCT --> LOG_USER
    LOG_OPTS_STRUCT --> CLOSE_LOG
```
**Sources:** [highs/lp_data/HighsOptions.cpp:20-45](), [app/RunHighs.cpp:27-35](), [app/RunHighs.cpp:97-105]()

---

# Page: Model Input/Output

# Model Input/Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [check/SpecialLps.h](check/SpecialLps.h)
- [check/TestEkk.cpp](check/TestEkk.cpp)
- [check/TestFilereader.cpp](check/TestFilereader.cpp)
- [check/TestHighsHessian.cpp](check/TestHighsHessian.cpp)
- [check/TestHighsSparseMatrix.cpp](check/TestHighsSparseMatrix.cpp)
- [check/TestHighsVersion.cpp](check/TestHighsVersion.cpp)
- [check/TestICrash.cpp](check/TestICrash.cpp)
- [check/TestIO.cpp](check/TestIO.cpp)
- [check/TestLPFileFormat.cpp](check/TestLPFileFormat.cpp)
- [check/TestLogging.cpp](check/TestLogging.cpp)
- [check/TestLpModification.cpp](check/TestLpModification.cpp)
- [check/TestLpOrientation.cpp](check/TestLpOrientation.cpp)
- [check/TestLpSolvers.cpp](check/TestLpSolvers.cpp)
- [check/TestLpValidation.cpp](check/TestLpValidation.cpp)
- [check/TestRanging.cpp](check/TestRanging.cpp)
- [check/TestRays.cpp](check/TestRays.cpp)
- [check/TestSpecialLps.cpp](check/TestSpecialLps.cpp)
- [highs/io/FilereaderLp.cpp](highs/io/FilereaderLp.cpp)
- [highs/io/FilereaderLp.h](highs/io/FilereaderLp.h)
- [highs/io/FilereaderMps.cpp](highs/io/FilereaderMps.cpp)
- [highs/io/HMpsFF.cpp](highs/io/HMpsFF.cpp)
- [highs/io/HMpsFF.h](highs/io/HMpsFF.h)
- [highs/io/filereaderlp/LICENSE](highs/io/filereaderlp/LICENSE)
- [highs/io/filereaderlp/builder.hpp](highs/io/filereaderlp/builder.hpp)
- [highs/io/filereaderlp/def.hpp](highs/io/filereaderlp/def.hpp)
- [highs/io/filereaderlp/model.hpp](highs/io/filereaderlp/model.hpp)
- [highs/io/filereaderlp/reader.cpp](highs/io/filereaderlp/reader.cpp)
- [highs/io/filereaderlp/reader.hpp](highs/io/filereaderlp/reader.hpp)
- [highs/model/HighsHessian.cpp](highs/model/HighsHessian.cpp)
- [highs/model/HighsHessian.h](highs/model/HighsHessian.h)
- [highs/model/HighsHessianUtils.cpp](highs/model/HighsHessianUtils.cpp)
- [highs/model/HighsHessianUtils.h](highs/model/HighsHessianUtils.h)
- [highs/util/HighsMatrixUtils.cpp](highs/util/HighsMatrixUtils.cpp)
- [highs/util/HighsMatrixUtils.h](highs/util/HighsMatrixUtils.h)

</details>



The Model Input/Output system in HiGHS provides comprehensive support for reading optimization models from files and writing models, solutions, and solver state to various file formats. This system handles the translation between external file representations and HiGHS internal data structures, with robust error handling and validation.

For information about the core LP data structures that these I/O operations populate, see [LP Data Structures](#2.2).

## Supported File Formats

HiGHS supports several standard optimization file formats for both input and output operations:

| Format | Extension | Description | Read Support | Write Support |
|--------|-----------|-------------|--------------|---------------|
| MPS | `.mps` | Mathematical Programming System format | ✓ | ✓ |
| LP | `.lp` | CPLEX LP format | ✓ | ✓ |
| EMS | `.ems` | Extended MPS format | ✓ | ✓ |

The system automatically detects file format based on file extension and provides appropriate parsing and generation logic for each format.

**Sources:** [check/TestFilereader.cpp:40-62](), [highs/io/Filereader.cpp:15-45]()

## I/O System Architecture

```mermaid
graph TD
    subgraph "User Interface"
        HIGHS["Highs Class"]
        READ_API["Highs::readModel()"]
        WRITE_API["Highs::writeModel()"]
    end
    
    subgraph "I/O Coordination"
        FILEREADER_CTX["Filereader Class"]
        FILE_DETECTION["Filereader::getFilereader()"]
        VALIDATION["assessLp()"]
    end
    
    subgraph "Format-Specific Readers"
        MPS_READER["FilereaderMps"]
        LP_READER["FilereaderLp"]
        EMS_READER["FilereaderEms"]
    end
    
    subgraph "Core Data Structures"
        HIGHS_LP["HighsLp"]
        HIGHS_MODEL["HighsModel"]
        HIGHS_HESSIAN["HighsHessian"]
    end
    
    subgraph "Logging System"
        LOG_USER["highsLogUser()"]
        LOG_DEV["highsLogDev()"]
        CALLBACK["HighsCallback"]
    end
    
    %% Read path
    HIGHS --> READ_API
    READ_API --> FILEREADER_CTX
    FILEREADER_CTX --> FILE_DETECTION
    FILE_DETECTION --> MPS_READER
    FILE_DETECTION --> LP_READER
    FILE_DETECTION --> EMS_READER
    
    MPS_READER --> HIGHS_MODEL
    LP_READER --> HIGHS_MODEL
    
    HIGHS_MODEL --> HIGHS_LP
    HIGHS_MODEL --> HIGHS_HESSIAN
    
    HIGHS_LP --> VALIDATION
    
    %% Logging path
    HIGHS --> LOG_USER
    LOG_USER --> CALLBACK
```

The I/O system uses a layered architecture where the main `Highs` class delegates to the `Filereader` factory. The factory selects the appropriate implementation (e.g., `FilereaderLp`) based on the file extension.

**Sources:** [highs/io/Filereader.cpp:15-45](), [highs/io/FilereaderLp.cpp:22-30](), [highs/io/HighsIO.cpp:109-122]()

## Reading Models from Files

### Primary Read Interface

The main entry point for reading models is the `Highs::readModel()` method, which accepts a file path and automatically determines the appropriate parser. The method returns a `HighsStatus` indicating success (`kOk`), warnings (`kWarning`), or errors (`kError`).

```cpp
HighsStatus return_status = highs.readModel(model_file);
```

**Sources:** [check/TestFilereader.cpp:41-44](), [check/TestFilereader.cpp:74-78]()

### LP File Format Parser

The LP reader (`FilereaderLp`) utilizes an externalized parser logic defined in `highs/io/filereaderlp/reader.hpp`. It maps variables and constraints from the `.lp` format to the internal `HighsLp` and `HighsHessian` structures.

Key implementation details in `FilereaderLp::readModelFromFile`:
- **Variable Mapping**: Uses `std::map<std::string, unsigned int> varindex` to map string names to internal column indices [highs/io/FilereaderLp.cpp:38-46]().
- **Integrality**: Detects `VariableType::BINARY`, `GENERAL`, `SEMICONTINUOUS`, and `SEMIINTEGER` to populate `lp.integrality_` [highs/io/FilereaderLp.cpp:50-61]().
- **Quadratic Objectives**: Parses `m.objective->quadterms` to populate the `HighsHessian` matrix [highs/io/FilereaderLp.cpp:78-115]().
- **Constraint Handling**: Validates that no quadratic constraints exist, as HiGHS only supports quadratic objectives [highs/io/FilereaderLp.cpp:140-145]().

**Sources:** [highs/io/FilereaderLp.cpp:22-145](), [check/TestLPFileFormat.cpp:17-19]()

### MPS Parsing Modes

HiGHS supports two MPS parsing strategies, toggled via the `mps_parser_type_free` option:
1. **Fixed Format**: Traditional MPS format with strict column alignments, handled by `HMPSIO.cpp`.
2. **Free Format**: Modern MPS format allowing flexible spacing and long names, handled by `HMpsFF.cpp`.

**Sources:** [check/TestFilereader.cpp:160-169](), [check/TestFilereader.cpp:192-202](), [highs/io/HMpsFF.cpp:1-50]()

## I/O System and Logging

The logging system is centralized in `highs/io/HighsIO.cpp` and provides multi-channel output: console, file, and user-defined callbacks.

### Logging Architecture

```mermaid
graph LR
    subgraph "Natural Language Log Calls"
        HLU["highsLogUser()"]
        HLD["highsLogDev()"]
    end

    subgraph "Code Entity Space"
        HLO["HighsLogOptions"]
        HLT["HighsLogTypeTag"]
        IOB["kIoBufferSize"]
        UBC["user_log_callback"]
        HCB["HighsCallback"]
    end

    HLU --> HLO
    HLD --> HLO
    HLO --> UBC
    HLO --> HCB
    HLU --> HLT
    HLU --> IOB
```

### Logging Configuration and Callbacks
Users can redirect logs to a file using the `log_file` option or intercept them via `Highs::setCallback`.

- **File Logging**: Setting `log_file` to a non-empty string opens the file for writing. The `log_stream` pointer in `HighsLogOptions` is used for `vfprintf` calls [highs/io/HighsIO.cpp:130-137]().
- **Callbacks**: The `kCallbackLogging` type allows users to receive log messages as strings. The callback is triggered within `highsLogUser` if `user_callback_active` is true [highs/io/HighsIO.cpp:172-178]().

**Sources:** [highs/io/HighsIO.cpp:109-181](), [check/TestIO.cpp:100-131](), [check/TestLogging.cpp:19-45]()

### Implementation Details: `highsLogUser`
The function `highsLogUser` checks the `output_flag` before processing [highs/io/HighsIO.cpp:107-107](). It handles prefixes for `HighsLogType::kWarning` and `kError` by looking up the tag in `HighsLogTypeTag` [highs/io/HighsIO.cpp:123-124](). It uses `vsnprintf` to format messages into a `msgbuffer` of size `kIoBufferSize` before dispatching to active channels [highs/io/HighsIO.cpp:149-163]().

**Sources:** [highs/io/HighsIO.cpp:109-181]()

## Model Validation

Before solving, models loaded via I/O are validated using `assessLp` and specialized Hessian assessments.

### LP Validation
Validation checks for:
- **Dimensions**: Consistency between `num_col_`, `num_row_`, and matrix buffer sizes. For example, `a_matrix_.start_.size()` must be `num_col_ + 1` for column-wise matrices [check/TestLpValidation.cpp:13-80]().
- **Integrity**: Valid start indices in the sparse matrix and checking for duplicate indices within the same column/row [check/TestLpValidation.cpp:82-107]().
- **Bounds**: Valid lower and upper bounds, ensuring that `col_lower_ <= col_upper_`. Models with conflicting bounds (e.g., `a >= 1` and `a <= 0`) are flagged as errors during reading [check/TestFilereader.cpp:118-122]().

### Hessian Assessment
Quadratic models require Hessian validation via `assessHessian` [highs/model/HighsHessianUtils.cpp:22-22]():
- **Dimensions**: Checks if `hessian.dim_` matches the number of variables in the LP [highs/model/HighsHessianUtils.cpp:92-102]().
- **Triangular Format**: Normalizes the Hessian to a pure column-wise lower triangle format [highs/model/HighsHessianUtils.cpp:56-60]().
- **Diagonal Completion**: Automatically inserts explicit zeros for missing diagonal entries to ensure the matrix is properly defined for the solver [highs/model/HighsHessianUtils.cpp:104-124]().

**Sources:** [check/TestLpValidation.cpp:11-107](), [check/TestFilereader.cpp:118-122](), [highs/util/HighsMatrixUtils.cpp:10-50](), [highs/model/HighsHessianUtils.cpp:22-124]()

---

# Page: Solver Components

# Solver Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [check/TestIis.cpp](check/TestIis.cpp)
- [check/TestMipSolver.cpp](check/TestMipSolver.cpp)
- [check/TestPresolve.cpp](check/TestPresolve.cpp)
- [check/instances/gesa2.mps](check/instances/gesa2.mps)
- [check/instances/issue-2388.lp](check/instances/issue-2388.lp)
- [highs/Highs.h](highs/Highs.h)
- [highs/lp_data/HStruct.h](highs/lp_data/HStruct.h)
- [highs/lp_data/Highs.cpp](highs/lp_data/Highs.cpp)
- [highs/lp_data/HighsIis.cpp](highs/lp_data/HighsIis.cpp)
- [highs/lp_data/HighsIis.h](highs/lp_data/HighsIis.h)
- [highs/lp_data/HighsInterface.cpp](highs/lp_data/HighsInterface.cpp)
- [highs/lp_data/HighsLpSolverObject.h](highs/lp_data/HighsLpSolverObject.h)
- [highs/mip/HighsLpRelaxation.cpp](highs/mip/HighsLpRelaxation.cpp)
- [highs/mip/HighsLpRelaxation.h](highs/mip/HighsLpRelaxation.h)
- [highs/mip/HighsMipSolver.cpp](highs/mip/HighsMipSolver.cpp)
- [highs/mip/HighsMipSolver.h](highs/mip/HighsMipSolver.h)
- [highs/mip/HighsMipSolverData.cpp](highs/mip/HighsMipSolverData.cpp)
- [highs/mip/HighsMipSolverData.h](highs/mip/HighsMipSolverData.h)
- [highs/mip/HighsPrimalHeuristics.cpp](highs/mip/HighsPrimalHeuristics.cpp)
- [highs/presolve/HPresolve.cpp](highs/presolve/HPresolve.cpp)
- [highs/presolve/HPresolve.h](highs/presolve/HPresolve.h)
- [highs/simplex/HApp.h](highs/simplex/HApp.h)
- [highs/simplex/HEkk.cpp](highs/simplex/HEkk.cpp)
- [highs/simplex/HEkk.h](highs/simplex/HEkk.h)
- [highs/simplex/HEkkDebug.cpp](highs/simplex/HEkkDebug.cpp)
- [highs/simplex/HEkkPrimal.cpp](highs/simplex/HEkkPrimal.cpp)
- [highs/simplex/SimplexStruct.h](highs/simplex/SimplexStruct.h)
- [highs/util/HighsLinearSumBounds.cpp](highs/util/HighsLinearSumBounds.cpp)
- [highs/util/HighsLinearSumBounds.h](highs/util/HighsLinearSumBounds.h)

</details>



This document describes the individual solver algorithms and optimization engines within HiGHS. These components implement the core mathematical algorithms for solving linear programming (LP), mixed integer programming (MIP), and quadratic programming (QP) problems.

For information about the main `Highs` class interface and model data structures, see [Core Components](#2). For details about language interfaces and APIs, see [Interfaces and APIs](#4).

## Overview

HiGHS provides multiple solver components that can be selected based on problem type and performance requirements. The solver components are organized into distinct categories for different problem types and solution approaches.

### Solver Architecture

```mermaid
graph TB
    subgraph "User Interface"
        HIGHS["Highs Class (Highs.h)"]
        API["HighsInterface.cpp"]
    end
    
    subgraph "Solver Selection"
        SOLVE_LP["solveLp (HighsSolve.cpp)"]
        MIP_CORE["HighsMipSolver (HighsMipSolver.cpp)"]
    end
    
    subgraph "Linear Programming Solvers"
        SIMPLEX["HEkk (HEkk.h)"]
        IPM["IpxWrapper (IpxWrapper.h)"]
        PDLP["solveLpHiPdlp (HiPdlpWrapper.h)"]
    end
    
    subgraph "Mixed Integer Programming"
        MIP_DATA["HighsMipSolverData"]
        HEURISTICS["HighsPrimalHeuristics"]
        SEARCH["HighsSearch.h"]
    end
    
    subgraph "Preprocessing"
        PRESOLVE["HPresolve (HPresolve.cpp)"]
        IIS["HighsIis (HighsIis.cpp)"]
    end
    
    subgraph "Linear Algebra"
        HFACTOR["HFactor (HFactor.h)"]
    end
    
    HIGHS --> SOLVE_LP
    HIGHS --> MIP_CORE
    
    SOLVE_LP --> SIMPLEX
    SOLVE_LP --> IPM
    SOLVE_LP --> PDLP
    
    MIP_CORE --> MIP_DATA
    MIP_DATA --> HEURISTICS
    MIP_DATA --> PRESOLVE
    
    HIGHS --> PRESOLVE
    HIGHS --> IIS
    
    SIMPLEX --> HFACTOR
```
Sources: [highs/lp_data/HighsSolve.cpp:19-35](), [highs/lp_data/Highs.cpp:52-76](), [highs/mip/HighsMipSolver.cpp:31-70](), [highs/presolve/HPresolve.cpp:70-96]()

## Linear Programming Solvers

HiGHS provides three main LP solver engines: `simplex`, `ipm`, and `pdlp`. For detailed information, see [Linear Programming Solvers](#3.1).

### Simplex Solvers
The simplex method is implemented via the `HEkk` class, which handles the dual and primal simplex algorithms.
- **Dual Simplex**: The core algorithm (`HEkkDual`) is the default for most LP problems [highs/simplex/HEkk.h:20-50]().
- **Primal Simplex**: Implemented in `HEkkPrimal` [highs/simplex/HEkkPrimal.cpp:1-20]().
- **Basis Operations**: Managed through `HFactor` for LU factorization [highs/lp_data/HStruct.h:43-50]().

### Interior Point Method (IPM)
HiGHS uses the `IPX` solver for its interior point method, wrapped in `IpxWrapper.h`.
- **HiPO**: A parallel factorization-based subsystem for IPM [highs/lp_data/Highs.cpp:24-24]().
- **Crossover**: Typically follows IPM to produce a basic solution [highs/lp_data/HighsSolve.cpp:145-151]().

### PDLP Solver
A first-order primal-dual hybrid gradient method for extremely large-scale problems. For details, see [PDLP First-Order Solver](#3.5).

Sources: [highs/lp_data/HighsSolve.cpp:68-117](), [highs/simplex/HEkk.h:1-100](), [highs/lp_data/HStruct.h:60-86]()

## Mixed Integer Programming Solver

The MIP solver (`HighsMipSolver`) follows a branch-and-cut architecture. For detailed information, see [Mixed Integer Programming Solver](#3.2).

### MIP Solver Components

| Component | Code Entity | Role |
|-----------|-------------|------|
| **Solver Core** | `HighsMipSolver` | Main entry point for MIP solving [highs/mip/HighsMipSolver.cpp:95-170](). |
| **Data Container** | `HighsMipSolverData` | Stores clique tables, implications, and cut pools [highs/mip/HighsMipSolverData.cpp:22-85](). |
| **Heuristics** | `HighsPrimalHeuristics` | Implements sub-MIP solvers and rounding [highs/mip/HighsPrimalHeuristics.cpp:35-81](). |
| **LP Relaxation** | `HighsLpRelaxation` | Manages the sequence of LPs solved at nodes [highs/mip/HighsLpRelaxation.cpp:179-200](). |

Sources: [highs/mip/HighsMipSolver.cpp:107-126](), [highs/mip/HighsMipSolverData.h:1-50](), [highs/mip/HighsPrimalHeuristics.h:1-40]()

## Presolve System

The presolve system reduces problem size and improves numerical properties. For detailed information, see [Presolve System](#3.3).

- **HPresolve Class**: The primary engine for performing reductions [highs/presolve/HPresolve.cpp:70-148]().
- **Reductions**: Removes redundant rows, fixes variables, and performs bound propagation [highs/presolve/HPresolve.h:181-203]().
- **Postsolve**: The `HighsPostsolveStack` reconstructs the solution for the original model [highs/presolve/HPresolve.h:35-35]().
- **MIP Presolve**: Specialized reductions for integer variables, including symmetry detection [highs/mip/HighsMipSolverData.cpp:37-37]().

Sources: [highs/presolve/HPresolve.cpp:1-148](), [highs/presolve/HPresolve.h:37-164]()

## Quadratic Programming Solver

HiGHS supports convex Quadratic Programming (QP). For detailed information, see [Quadratic Programming Solver](#3.6).

- **QPASM**: An active-set method (`a_quass.hpp`) for solving QPs [highs/lp_data/Highs.cpp:33-34]().
- **Hessian Handling**: `HighsHessian` data structures store the quadratic objective terms [highs/Highs.h:154-164]().
- **Validation**: HiGHS reports statistics for QPs and MIQPs during model loading [highs/lp_data/HighsInterface.cpp:54-66]().

Sources: [highs/lp_data/HighsInterface.cpp:54-87](), [highs/Highs.h:154-164]()

## Basis Operations and Linear Algebra

The linear algebra core provides the foundation for Simplex and IPM solvers. For detailed information, see [Basis Operations and Linear Algebra](#3.4).

- **HFactor**: LU factorization and system solving core [highs/lp_data/HStruct.h:43-50]().
- **Basis Management**: `HighsBasis` tracks column and row statuses [highs/lp_data/HStruct.h:60-86]().
- **Scaling**: `HighsScale` manages scaling factors to improve numerical stability [highs/lp_data/HStruct.h:88-96]().

Sources: [highs/lp_data/HStruct.h:43-96](), [highs/lp_data/Highs.cpp:100-102]()

## Irreducible Infeasible Set (IIS)

For infeasible models, HiGHS computes an Irreducible Infeasible Set (IIS).

```mermaid
graph LR
    subgraph "IIS Engine (HighsIis.cpp)"
        IIS_CALL["Highs::getIis()"]
        IIS_STRUCT["HighsIis Struct"]
        IIS_STRAT["iis_strategy"]
    end
    
    subgraph "Output Status"
        IIS_BOUND["kIisBoundStatus"]
        IIS_MODEL["kIisModelStatus"]
    end
    
    IIS_CALL --> IIS_STRUCT
    IIS_STRUCT --> IIS_STRAT
    IIS_STRAT --> IIS_BOUND
    IIS_STRAT --> IIS_MODEL
```

- **Functionality**: Identifies a minimal subset of inconsistent constraints [highs/lp_data/Highs.h:265-270]().
- **Reporting**: Provides search progress and iteration counts [check/TestIis.cpp:18-32]().
- **Strategies**: Options to prioritize rows or columns in the search [check/TestIis.cpp:13-16]().

Sources: [highs/lp_data/HighsIis.h:1-50](), [highs/Highs.h:265-270](), [check/TestIis.cpp:42-165]()

---

# Page: Linear Programming Solvers

# Linear Programming Solvers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [check/TestCrossover.cpp](check/TestCrossover.cpp)
- [check/TestDualize.cpp](check/TestDualize.cpp)
- [check/TestHighsExternalDeps.cpp](check/TestHighsExternalDeps.cpp)
- [check/TestIpx.cpp](check/TestIpx.cpp)
- [check/TestSetup.cpp](check/TestSetup.cpp)
- [highs/HighsExternalDeps.cpp](highs/HighsExternalDeps.cpp)
- [highs/HighsExternalDeps.h](highs/HighsExternalDeps.h)
- [highs/io/HighsIO.cpp](highs/io/HighsIO.cpp)
- [highs/io/HighsIO.h](highs/io/HighsIO.h)
- [highs/ipm/IpxWrapper.cpp](highs/ipm/IpxWrapper.cpp)
- [highs/ipm/IpxWrapper.h](highs/ipm/IpxWrapper.h)
- [highs/ipm/ipx/basis.cc](highs/ipm/ipx/basis.cc)
- [highs/ipm/ipx/control.cc](highs/ipm/ipx/control.cc)
- [highs/ipm/ipx/control.h](highs/ipm/ipx/control.h)
- [highs/ipm/ipx/ipm.h](highs/ipm/ipx/ipm.h)
- [highs/ipm/ipx/ipx_internal.h](highs/ipm/ipx/ipx_internal.h)
- [highs/ipm/ipx/lp_solver.cc](highs/ipm/ipx/lp_solver.cc)
- [highs/ipm/ipx/timer.cc](highs/ipm/ipx/timer.cc)
- [highs/ipm/ipx/timer.h](highs/ipm/ipx/timer.h)
- [highs/simplex/HEkk.cpp](highs/simplex/HEkk.cpp)
- [highs/simplex/HEkk.h](highs/simplex/HEkk.h)
- [highs/simplex/HEkkControl.cpp](highs/simplex/HEkkControl.cpp)
- [highs/simplex/HEkkDebug.cpp](highs/simplex/HEkkDebug.cpp)
- [highs/simplex/HEkkDual.cpp](highs/simplex/HEkkDual.cpp)
- [highs/simplex/HEkkDual.h](highs/simplex/HEkkDual.h)
- [highs/simplex/HEkkDualMulti.cpp](highs/simplex/HEkkDualMulti.cpp)
- [highs/simplex/HEkkDualRow.cpp](highs/simplex/HEkkDualRow.cpp)
- [highs/simplex/HEkkDualRow.h](highs/simplex/HEkkDualRow.h)
- [highs/simplex/HEkkPrimal.cpp](highs/simplex/HEkkPrimal.cpp)
- [highs/simplex/SimplexStruct.h](highs/simplex/SimplexStruct.h)
- [highs/util/HFactor.h](highs/util/HFactor.h)

</details>



This page documents the linear programming (LP) solver algorithms available in HiGHS and their implementation. Linear programming solvers form the computational core of HiGHS, providing multiple algorithmic approaches for solving continuous optimization problems. These solvers also serve as the foundation for mixed-integer programming through LP relaxations.

## Available LP Solver Algorithms

HiGHS provides three primary LP solving architectures, each with distinct computational characteristics and use cases:

### Simplex Methods (HEkk)
The simplex algorithm implementation, located in the `highs/simplex/` directory, supports both primal and dual strategies. The dual simplex method (`HEkkDual`) is the default approach due to its robustness and efficiency on most problem types [highs/simplex/HEkk.cpp:18-19](). The `HEkk` class serves as the core engine for these operations, managing the simplex basis, linear algebra (via `SimplexNla`), and solver state [highs/simplex/HEkk.h:35-100]().

### Interior Point Method (IPM)
HiGHS features two IPM implementations:
1.  **HiPO (Highs Primal-Dual Optimizer)**: A modern, modular IPM solver located in `highs/ipm/hipo/`. It supports both Linear Programming and Quadratic Programming (QP) [highs/ipm/IpxWrapper.h:31-37]().
2.  **IPX**: A high-performance interior point solver for LP, integrated via a wrapper. It includes crossover capabilities to produce basic (vertex) solutions [highs/ipm/IpxWrapper.cpp:21-55]().

### PDLP (Primal-Dual LP)
PDLP offers a first-order method approach that can be effective for very large problems where second-order methods (like IPM) may struggle with memory or time constraints due to factorization costs. It supports GPU acceleration via CUDA when available [highs/HighsExternalDeps.cpp:24-35]().

## Architecture and Data Flow

The following diagram bridges the high-level solver selection to the specific code entities responsible for the optimization.

**LP Solver Entity Mapping**
```mermaid
graph TD
    subgraph "Highs Class Interface"
        H_RUN["Highs::run()"]
        H_SOLVE_LP["Highs::solveLp()"]
    end

    subgraph "Simplex Engine (HEkk)"
        EKK["HEkk Class"]
        DUAL["HEkkDual::solve()"]
        PRIMAL["HEkkPrimal::solve()"]
    end

    subgraph "IPM Engine (HiPO/IPX)"
        HIPO_S["solveLpHipo()"]
        IPX_W["solveLpIpx()"]
        IPX_LPS["ipx::LpSolver"]
    end

    H_RUN --> H_SOLVE_LP
    H_SOLVE_LP -- "options.solver == 'simplex'" --> EKK
    H_SOLVE_LP -- "options.solver == 'ipm'" --> HIPO_S
    H_SOLVE_LP -- "options.solver == 'ipm'" --> IPX_W
    
    EKK --> DUAL
    EKK --> PRIMAL
    IPX_W --> IPX_LPS
    HIPO_S -- "crossover" --> IPX_LPS
```
Sources: [highs/ipm/IpxWrapper.cpp:21-32](), [highs/ipm/IpxWrapper.h:23-37](), [highs/simplex/HEkkPrimal.cpp:20](), [highs/simplex/HEkk.h:35-40]()

## Simplex Solver Implementation (HEkk)

The `HEkk` class is the central manager for simplex operations. It maintains the `HighsSimplexStatus` and `HighsSimplexInfo` structures which track the state of the solve [highs/simplex/HEkk.cpp:45-66]().

### Primal Simplex
Implemented in `HEkkPrimal`, the solver transitions between Phase 1 (finding feasibility) and Phase 2 (optimizing the objective) [highs/simplex/HEkkPrimal.cpp:101-108](). It uses bound perturbation to handle degeneracy and can backtrack to a previous valid basis if numerical issues are detected [highs/simplex/HEkkPrimal.cpp:87-93]().

### Dual Simplex
The dual simplex algorithm (`HEkkDual`) is generally the workhorse for HiGHS. It utilizes specialized row and column selection logic and supports multi-threaded execution in some configurations [highs/simplex/HEkkDual.h:15-30]().

**Simplex State Management**
| Component | Responsibility | Source |
| :--- | :--- | :--- |
| `HEkk` | Main class, data ownership, and high-level control. | [highs/simplex/HEkk.h:35]() |
| `HighsSimplexInfo` | Stores iteration counts, objective values, and strategy parameters. | [highs/simplex/HEkk.cpp:168-210]() |
| `HighsSimplexStatus` | Flags for basis validity, matrix availability, and NLA status. | [highs/simplex/HEkk.cpp:49-66]() |
| `SimplexNla` | Handles basis matrix factorization and solves ($B^{-1}x$). | [highs/simplex/HEkk.cpp:40]() |

Sources: [highs/simplex/HEkk.cpp:31-218](), [highs/simplex/HEkkPrimal.cpp:20-160]()

## Interior Point Solver (IPX)

IPX is integrated into HiGHS as an external engine for high-performance IPM solves. It handles the transformation of `HighsLp` data into its internal sparse format (CSC) and manages its own timing and callback systems [highs/ipm/IpxWrapper.cpp:65-175]().

### Configuration and Parameters
The `solveLpIpx` function maps `HighsOptions` to IPX-specific `ipx::Parameters`:
*   **Dualization**: Can be set to Lukas-style, Filippo-style, or off [highs/ipm/IpxWrapper.cpp:108-115]().
*   **Tolerances**: IPM feasibility and optimality tolerances are derived from the global `primal_feasibility_tolerance` and `dual_feasibility_tolerance` [highs/ipm/IpxWrapper.cpp:120-129]().
*   **Crossover**: Transforming the interior point solution into a basic solution is optional but enabled by default to provide a basis for sensitivity analysis [highs/ipm/IpxWrapper.cpp:142-151]().

**IPX Solve Flow**
```mermaid
graph TD
    subgraph "IPX Wrapper Logic"
        WRAP["solveLpIpx()"]
        DATA["fillInIpxData()"]
        PARAMS["SetParameters()"]
        SOLVE["lps.Solve()"]
    end

    subgraph "IPX Internal"
        LOAD["LoadModel()"]
        IPM["IPM Iterations"]
        CROSS["Crossover"]
        BASIS["GetBasicSolution()"]
    end

    WRAP --> DATA
    DATA --> LOAD
    WRAP --> PARAMS
    PARAMS --> SOLVE
    SOLVE --> IPM
    IPM --> CROSS
    CROSS --> BASIS
    BASIS --> WRAP
```
Sources: [highs/ipm/IpxWrapper.cpp:29-175](), [check/TestIpx.cpp:45-88]()

## Solution Representation and Status

After an LP solve, the solution is returned via `HighsSolution` and `HighsBasis` structures. 

*   **Non-Vertex Solutions**: If crossover is not run, the solver returns a primal-dual pair that may not be at a vertex of the feasible region [highs/ipm/IpxWrapper.cpp:54-56]().
*   **Model Status**: Status values like `kOptimal`, `kInfeasible`, or `kUnbounded` are mapped from internal solver results back to `HighsModelStatus` [highs/ipm/IpxWrapper.cpp:36-52]().
*   **Infeasibility Certificates**: For infeasible models, the simplex solver can provide dual rays, while IPM provides certificates of primal/dual infeasibility [highs/simplex/HEkk.cpp:82-85]().

Sources: [highs/ipm/IpxWrapper.cpp:36-64](), [highs/ipm/IpxWrapper.h:90-96](), [highs/simplex/HEkk.cpp:144-147]()

---

# Page: Mixed Integer Programming Solver

# Mixed Integer Programming Solver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [check/TestMipSolver.cpp](check/TestMipSolver.cpp)
- [highs/ipm/ipx/lp_solver.h](highs/ipm/ipx/lp_solver.h)
- [highs/ipm/ipx/lu_update.h](highs/ipm/ipx/lu_update.h)
- [highs/ipm/ipx/maxvolume.h](highs/ipm/ipx/maxvolume.h)
- [highs/ipm/ipx/model.h](highs/ipm/ipx/model.h)
- [highs/mip/HighsCliqueTable.cpp](highs/mip/HighsCliqueTable.cpp)
- [highs/mip/HighsCliqueTable.h](highs/mip/HighsCliqueTable.h)
- [highs/mip/HighsConflictPool.cpp](highs/mip/HighsConflictPool.cpp)
- [highs/mip/HighsConflictPool.h](highs/mip/HighsConflictPool.h)
- [highs/mip/HighsCutGeneration.cpp](highs/mip/HighsCutGeneration.cpp)
- [highs/mip/HighsCutGeneration.h](highs/mip/HighsCutGeneration.h)
- [highs/mip/HighsCutPool.cpp](highs/mip/HighsCutPool.cpp)
- [highs/mip/HighsCutPool.h](highs/mip/HighsCutPool.h)
- [highs/mip/HighsDomain.cpp](highs/mip/HighsDomain.cpp)
- [highs/mip/HighsDomain.h](highs/mip/HighsDomain.h)
- [highs/mip/HighsFeasibilityJump.cpp](highs/mip/HighsFeasibilityJump.cpp)
- [highs/mip/HighsGFkSolve.h](highs/mip/HighsGFkSolve.h)
- [highs/mip/HighsImplications.cpp](highs/mip/HighsImplications.cpp)
- [highs/mip/HighsImplications.h](highs/mip/HighsImplications.h)
- [highs/mip/HighsLpRelaxation.cpp](highs/mip/HighsLpRelaxation.cpp)
- [highs/mip/HighsLpRelaxation.h](highs/mip/HighsLpRelaxation.h)
- [highs/mip/HighsMipSolver.cpp](highs/mip/HighsMipSolver.cpp)
- [highs/mip/HighsMipSolver.h](highs/mip/HighsMipSolver.h)
- [highs/mip/HighsMipSolverData.cpp](highs/mip/HighsMipSolverData.cpp)
- [highs/mip/HighsMipSolverData.h](highs/mip/HighsMipSolverData.h)
- [highs/mip/HighsMipWorker.cpp](highs/mip/HighsMipWorker.cpp)
- [highs/mip/HighsMipWorker.h](highs/mip/HighsMipWorker.h)
- [highs/mip/HighsModkSeparator.h](highs/mip/HighsModkSeparator.h)
- [highs/mip/HighsNodeQueue.cpp](highs/mip/HighsNodeQueue.cpp)
- [highs/mip/HighsNodeQueue.h](highs/mip/HighsNodeQueue.h)
- [highs/mip/HighsPathSeparator.h](highs/mip/HighsPathSeparator.h)
- [highs/mip/HighsPrimalHeuristics.cpp](highs/mip/HighsPrimalHeuristics.cpp)
- [highs/mip/HighsPrimalHeuristics.h](highs/mip/HighsPrimalHeuristics.h)
- [highs/mip/HighsPseudocost.cpp](highs/mip/HighsPseudocost.cpp)
- [highs/mip/HighsPseudocost.h](highs/mip/HighsPseudocost.h)
- [highs/mip/HighsRedcostFixing.cpp](highs/mip/HighsRedcostFixing.cpp)
- [highs/mip/HighsRedcostFixing.h](highs/mip/HighsRedcostFixing.h)
- [highs/mip/HighsSearch.cpp](highs/mip/HighsSearch.cpp)
- [highs/mip/HighsSearch.h](highs/mip/HighsSearch.h)
- [highs/mip/HighsSeparation.cpp](highs/mip/HighsSeparation.cpp)
- [highs/mip/HighsSeparation.h](highs/mip/HighsSeparation.h)
- [highs/mip/HighsSeparator.cpp](highs/mip/HighsSeparator.cpp)
- [highs/mip/HighsSeparator.h](highs/mip/HighsSeparator.h)
- [highs/mip/HighsTableauSeparator.cpp](highs/mip/HighsTableauSeparator.cpp)
- [highs/mip/HighsTableauSeparator.h](highs/mip/HighsTableauSeparator.h)
- [highs/mip/HighsTransformedLp.cpp](highs/mip/HighsTransformedLp.cpp)
- [highs/mip/HighsTransformedLp.h](highs/mip/HighsTransformedLp.h)
- [highs/mip/MipTimer.h](highs/mip/MipTimer.h)
- [highs/mip/feasibilityjump.hh](highs/mip/feasibilityjump.hh)
- [highs/qpsolver/matrix.hpp](highs/qpsolver/matrix.hpp)
- [highs/simplex/HSimplex.cpp](highs/simplex/HSimplex.cpp)
- [highs/util/HighsTimer.h](highs/util/HighsTimer.h)

</details>



This page documents the Mixed Integer Programming (MIP) solver within the HiGHS optimization suite. The MIP solver is designed to efficiently find optimal solutions to linear optimization problems where some or all variables must take integer values. It implements a branch-and-cut algorithm with advanced features including presolve, primal heuristics, domain propagation, conflict analysis, and cutting plane generation.

## Overview of the MIP Solver

The HiGHS MIP solver implements a branch-and-cut algorithm, which combines branch-and-bound tree search with cutting plane techniques. It includes advanced features such as presolve, primal heuristics, domain propagation, conflict analysis, and various cutting plane generators.

### MIP Architecture and Code Entities

The following diagram bridges the high-level architecture with the specific C++ classes and data structures used in the implementation.

Title: MIP Solver Architecture and Entity Mapping
```mermaid
flowchart TD
    subgraph "MIP Solver Architecture [HighsMipSolver]"
        direction TB
        
        highsMipSolver["HighsMipSolver"] --> mipSolverData["HighsMipSolverData"]
        
        subgraph "Core Algorithmic Engines"
            lpRelaxation["HighsLpRelaxation (LP Interface)"] --- search["HighsSearch (Tree Control)"]
            search --- separation["HighsSeparation (Cut Control)"]
            separation --- primalHeuristics["HighsPrimalHeuristics"]
        end
        
        mipSolverData --> lpRelaxation
        mipSolverData --> search
        mipSolverData --> separation
        mipSolverData --> primalHeuristics
        
        subgraph "Internal State & Tables"
            domain["HighsDomain (Bound Propagation)"]
            nodeQueue["HighsNodeQueue (Open Nodes)"]
            cutPool["HighsCutPool (Row Storage)"]
            cliquetable["HighsCliqueTable (Logical Impl)"]
            implications["HighsImplications (Var Bounds)"]
            pseudocost["HighsPseudocost (Branching History)"]
            conflictPool["HighsConflictPool (Infeasibility Learning)"]
        end
        
        mipSolverData --> domain
        mipSolverData --> nodeQueue
        mipSolverData --> cutPool
        mipSolverData --> cliquetable
        mipSolverData --> implications
        mipSolverData --> pseudocost
        mipSolverData --> conflictPool
        
        lpRelaxation --> lpsolver_obj["Highs lpsolver (Internal Highs Instance)"]
    end
```
Sources: [highs/mip/HighsMipSolver.h:36-68](), [highs/mip/HighsMipSolverData.h:70-85](), [highs/mip/HighsMipSolver.cpp:31-45]()

## Key Components

### HighsMipSolver
The `HighsMipSolver` class serves as the entry point. It manages the lifecycle of the solve, from receiving the `HighsLp` model to cleaning up results.
- **Initialization**: Sets up timers, initial solutions, and the parallel task environment [highs/mip/HighsMipSolver.cpp:31-70]().
- **Execution**: The `run()` method orchestrates presolve via `runMipPresolve`, setup, and the search loop [highs/mip/HighsMipSolver.cpp:95-125]().
- **Sub-MIP Support**: Supports recursive solving for heuristics, tracking `submip_level` and `max_submip_level` [highs/mip/HighsMipSolver.h:60-62]().
- **Parallelism**: Uses `runTask` to spawn concurrent solver tasks across threads [highs/mip/HighsMipSolver.cpp:74-93]().

### HighsMipSolverData
The central data hub for the solver. It contains deques of core structures like `HighsDomain`, `HighsLpRelaxation`, and various pools [highs/mip/HighsMipSolverData.h:70-78](). It also maintains global statistics like `total_lp_iterations`, `num_nodes`, and the `incumbent` solution [highs/mip/HighsMipSolverData.h:132-154]().
- **Incumbent Management**: Tracks the best integer solution found and updates the `upper_bound` and `gap_` [highs/mip/HighsMipSolverData.h:150-154]().
- **Symmetry Detection**: Integrates `HighsSymmetryDetection` to compute `globalOrbits` for pruning symmetric branches [highs/mip/HighsMipSolverData.h:111-112](), [highs/mip/HighsMipSolverData.h:173-182]().

### Branch-and-Bound Components

#### HighsLpRelaxation
This component wraps an internal `Highs` instance (`lpsolver`) to solve node relaxations [highs/mip/HighsLpRelaxation.cpp:179-194](). It handles the mapping between the MIP model rows and the LP rows, including extracting cuts from the `HighsCutPool` [highs/mip/HighsLpRelaxation.cpp:28-50]().

#### HighsSearch
Implements the tree search logic. It manages node creation [highs/mip/HighsSearch.cpp:126-129](), node cutoff, and branching decisions (upwards/downwards) [highs/mip/HighsSearch.cpp:161-181]().
- **RINS/RENS**: Implements neighborhood search by fixing variables in `localdom` based on relaxation and incumbent values [highs/mip/HighsSearch.cpp:83-124]().

#### HighsNodeQueue
Stores unexplored nodes. It is managed within `HighsMipSolverData` to control the order of node exploration [highs/mip/HighsMipSolverData.h:156]().

## Domain Management and Propagation

### HighsDomain
Manages the current bounds of all variables (`col_lower_`, `col_upper_`) [highs/mip/HighsDomain.cpp:70-71](). It performs **Bound Propagation** to deduce tighter bounds and tracks the `infeasible_` status [highs/mip/HighsDomain.cpp:76-78]().
- **Conflict Propagation**: Links to `HighsConflictPool` to watch literals and trigger propagation when bounds change [highs/mip/HighsDomain.cpp:85-124]().

### HighsCliqueTable
Stores logical relationships between binary variables.
- **Cliques**: Sets of binaries where at most one can be true [highs/mip/HighsCliqueTable.cpp:131-175]().
- **Subsumption**: Identifies redundant cliques or variable fixings when a new clique is discovered [highs/mip/HighsCliqueTable.cpp:95-130]().
- **Bron-Kerbosch**: Used to find maximal cliques in the conflict graph [highs/mip/HighsCliqueTable.cpp:196-200]().

### HighsImplications
Tracks "If-Then" relationships. For example, if a binary variable is set, it may imply bounds on other variables [highs/mip/HighsImplications.cpp:15-35](). 
- **Variable Bounds**: Manages Variable Upper Bounds (VUBs) and Variable Lower Bounds (VLBs) to strengthen the model [highs/mip/HighsImplications.cpp:115-141]().
- **Selection**: Provides `getBestVub` to identify the most restrictive variable bound for a given column [highs/mip/HighsImplications.cpp:157-182]().

## Primal Heuristics

HiGHS employs several heuristics to find feasible integer solutions early in the search.

| Heuristic | Description | Source |
| :--- | :--- | :--- |
| **Trivial** | Checks simple points like all-zeros, all-lower, or all-upper bounds. | [highs/mip/HighsMipSolverData.cpp:140-152]() |
| **Feasibility Jump** | A local search heuristic that attempts to minimize integrality and linear violations. | [highs/mip/HighsMipSolverData.cpp:110-112]() |
| **Sub-MIP** | Solves a restricted version of the original MIP (e.g., RENS, RINS). | [highs/mip/HighsPrimalHeuristics.cpp:77-110]() |
| **RENS/RINS** | Neighbourhood search based on fixing variables that agree between the LP relaxation and incumbent. | [highs/mip/HighsSearch.cpp:83-101]() |

Sources: [highs/mip/HighsPrimalHeuristics.cpp:35-80](), [highs/mip/HighsMipSolverData.cpp:87-162]()

## MIP Solving Pipeline

The following diagram illustrates the data flow and sequence of operations during a MIP solve.

Title: MIP Solving Data Flow
```mermaid
sequenceDiagram
    participant HM as HighsMipSolver
    participant MD as HighsMipSolverData
    participant HD as HighsDomain
    participant LR as HighsLpRelaxation
    participant HS as HighsSearch
    participant PH as HighsPrimalHeuristics

    HM->>MD: init() & runMipPresolve()
    MD->>HD: Initial Propagation
    HM->>PH: trivialHeuristics()
    HM->>HM: evaluateRootNode()
    
    loop Branch and Cut Loop
        HS->>LR: solveLpRelaxation()
        LR->>HD: propagate()
        alt Infeasible
            HS->>MD: conflictAnalysis()
        else Fractional
            HS->>PH: runHeuristics()
            HS->>HS: selectBranchingVariable()
            HS->>HM: branchUpwards() / branchDownwards()
        end
    end
    HM->>HM: cleanupSolve()
```
Sources: [highs/mip/HighsMipSolver.cpp:95-180](), [highs/mip/HighsSearch.cpp:137-181]()

## Cut Generation

The solver uses a `HighsCutPool` to manage cutting planes that tighten the LP relaxation without branching [highs/mip/HighsCutPool.h]().
- **Separation**: The `HighsSeparation` class coordinates different separators [highs/mip/HighsSeparation.h]().
- **Storage**: Cuts are stored in `cutpools` within `HighsMipSolverData` [highs/mip/HighsMipSolverData.h:74]().
- **Integration**: The `HighsLpRelaxation` retrieves cuts from the pool to add them to the internal LP solver [highs/mip/HighsLpRelaxation.cpp:28-50]().

Sources: [highs/mip/HighsLpRelaxation.cpp:89-99](), [highs/mip/HighsImplications.cpp:80-86]()

## Branching Strategies

Variable selection is primarily driven by **Pseudocosts**, which estimate the objective change per unit of change in a variable's value [highs/mip/HighsPseudocost.h]().
- **Initialisation**: Pseudocosts can be initialized from the `pscostinit` pointer provided during construction [highs/mip/HighsMipSolver.cpp:43-45]().
- **Reliability**: The solver tracks "inference observations" via `HighsImplications` to improve branching decisions over time [highs/mip/HighsImplications.cpp:70-71]().
- **Symmetry**: Integrates with `HighsSymmetries` to avoid exploring symmetric branches [highs/mip/HighsMipSolverData.h:111-112]().

Sources: [highs/mip/HighsSearch.cpp:17-40](), [highs/mip/HighsMipSolverData.h:77]()

---

# Page: Presolve System

# Presolve System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [check/HCheckConfig.h.meson.in](check/HCheckConfig.h.meson.in)
- [check/TestPresolve.cpp](check/TestPresolve.cpp)
- [check/TestPresolveRules.cpp](check/TestPresolveRules.cpp)
- [check/TestRunData.cpp](check/TestRunData.cpp)
- [check/TestSemiVariables.cpp](check/TestSemiVariables.cpp)
- [check/instances/3015.mps](check/instances/3015.mps)
- [check/instances/gesa2.mps](check/instances/gesa2.mps)
- [check/instances/issue-2388.lp](check/instances/issue-2388.lp)
- [check/meson.build](check/meson.build)
- [highs/lp_data/HighsRunData.cpp](highs/lp_data/HighsRunData.cpp)
- [highs/lp_data/HighsRunData.h](highs/lp_data/HighsRunData.h)
- [highs/presolve/HPresolve.cpp](highs/presolve/HPresolve.cpp)
- [highs/presolve/HPresolve.h](highs/presolve/HPresolve.h)
- [highs/presolve/HPresolveTest.cpp](highs/presolve/HPresolveTest.cpp)
- [highs/presolve/HighsPostsolveStack.cpp](highs/presolve/HighsPostsolveStack.cpp)
- [highs/presolve/HighsPostsolveStack.h](highs/presolve/HighsPostsolveStack.h)
- [highs/presolve/HighsSymmetry.cpp](highs/presolve/HighsSymmetry.cpp)
- [highs/presolve/HighsSymmetry.h](highs/presolve/HighsSymmetry.h)
- [highs/util/HighsLinearSumBounds.cpp](highs/util/HighsLinearSumBounds.cpp)
- [highs/util/HighsLinearSumBounds.h](highs/util/HighsLinearSumBounds.h)
- [meson_options.txt](meson_options.txt)

</details>



The presolve system in HiGHS performs model reductions to simplify optimization problems before solving, then reconstructs solutions to the original problem. This system handles both linear programming (LP) and mixed-integer programming (MIP) models, applying various reduction techniques to eliminate redundant variables and constraints.

## Core Components and Architecture

The presolve system centers around the `HPresolve` class and `HighsPostsolveStack`. The system operates in two phases: reduction (presolve) and reconstruction (postsolve).

### Presolve Architecture Overview

```mermaid
graph TD
    subgraph "Main Interface (Highs.h)"
        Highs["Highs"]
        presolve_method["presolve()"]
        postsolve_method["postsolve()"]
        getPresolvedLp["getPresolvedLp()"]
    end
    
    subgraph "Presolve Engine (HPresolve.h)"
        HPresolve["presolve::HPresolve"]
        HPresolveAnalysis["presolve::HPresolveAnalysis"]
        reduction_techniques["Reduction Techniques"]
        implied_bounds["HighsLinearSumBounds"]
    end
    
    subgraph "Postsolve System (HighsPostsolveStack.h)"
        HighsPostsolveStack["presolve::HighsPostsolveStack"]
        solution_reconstruction["Solution Reconstruction"]
    end
    
    subgraph "MIP Integration"
        HighsMipSolver["HighsMipSolver"]
        HighsCliqueTable["HighsCliqueTable"]
    end
    
    Highs --> presolve_method
    Highs --> postsolve_method
    
    presolve_method --> HPresolve
    HPresolve --> HPresolveAnalysis
    HPresolve --> reduction_techniques
    HPresolve --> implied_bounds
    
    HPresolve --> HighsPostsolveStack
    postsolve_method --> HighsPostsolveStack
    
    HPresolve --> HighsMipSolver
    HighsMipSolver --> HighsCliqueTable
```

Sources: [highs/presolve/HPresolve.h:37-160](), [highs/presolve/HPresolve.cpp:70-147](), [check/TestPresolve.cpp:15-151]()

### Key Classes and Data Structures

| Component | Purpose | Key Methods / Members |
|-----------|---------|-------------|
| `HPresolve` | Main presolve engine | `okSetInput`, `updateColImpliedBounds`, `isImpliedFree` |
| `HighsPostsolveStack` | Solution reconstruction | Maintains history for reversing reductions |
| `HPresolveAnalysis` | Statistics and logging | `startPresolveRuleLog`, `stopPresolveRuleLog` |
| `HighsLinearSumBounds` | Bound propagation | `getResidualSumLower`, `updatedVarUpper` |
| `HighsPresolveStatus` | Result tracking | `kNotReduced`, `kReduced`, `kInfeasible` |
| `HighsSymmetryDetection` | Detects problem automorphisms | `removeFixPoints`, `vertexToCell` |

Sources: [highs/presolve/HPresolve.h:37-165](), [highs/util/HighsLinearSumBounds.h:21-47](), [highs/presolve/HPresolve.cpp:70-96](), [highs/presolve/HighsSymmetry.h:164-206]()

## Data Flow and Implementation

The `HPresolve` class manages the model using a triplet storage format (`Avalue`, `Arow`, `Acol`) and linked lists for efficient column/row access.

### Internal Matrix Representation
The matrix is maintained using:
- **Column-wise links:** `colhead`, `Anext`, and `Aprev` for fast column iteration [highs/presolve/HPresolve.h:51-53]().
- **Row-wise links:** A splay tree implementation using `rowroot`, `ARleft`, and `ARright` for efficient row-based lookup and modification [highs/presolve/HPresolve.h:56-58]().

### Bound Propagation System
HiGHS uses `HighsLinearSumBounds` to maintain and update implied bounds on primal and dual variables. This is critical for detecting redundant constraints and fixing variables.

```mermaid
graph LR
    subgraph "Bound Propagation (HighsLinearSumBounds.cpp)"
        var_bounds["Variable Bounds<br/>(col_lower, col_upper)"]
        impl_bounds["Implied Bounds<br/>(implColLower, implColUpper)"]
        sum_bounds["HighsLinearSumBounds::add/remove"]
        dual_bounds["Dual Implied Bounds<br/>(rowDualLower, rowDualUpper)"]
    end

    var_bounds --> sum_bounds
    sum_bounds --> impl_bounds
    impl_bounds --> detect_redundancy["Detect Redundant Rows"]
    impl_bounds --> fix_variables["Fix Variables"]
    detect_redundancy --> dual_bounds
```

Sources: [highs/presolve/HPresolve.h:74-90](), [highs/util/HighsLinearSumBounds.cpp:12-25](), [highs/util/HighsLinearSumBounds.h:21-59]()

## Reduction Techniques

The presolve system applies a loop of reductions until no further simplifications are found or a limit is reached.

### Common Reductions
1.  **Singleton Columns/Rows:** Variables appearing in only one constraint or constraints with only one variable [highs/presolve/HPresolve.h:113-114]().
2.  **Doubleton Equalities:** Constraints like $ax + by = c$ used for variable substitution, handled via `DoubletonEquation` struct [highs/presolve/HPresolve.h:97](), [highs/presolve/HighsPostsolveStack.cpp:149-151]().
3.  **Implied Free Variables:** Variables whose bounds are never hit, allowing them to be substituted out [highs/presolve/HPresolve.h:206]().
4.  **Symmetry Detection:** Handled by `HighsSymmetryDetection` which colors the matrix and detects orbits to apply orbital fixing [highs/presolve/HighsSymmetry.cpp:24-97]().
5.  **Probing:** Specifically for MIPs, setting a binary variable to 0 or 1 to derive further implications, tracked by `numProbes` [highs/presolve/HPresolve.h:124-128]().

### Presolve Status Handling
The `HPresolve::Result` enum tracks the state of the reduction process:
- `kOk`: Reductions applied successfully.
- `kPrimalInfeasible`: Contradiction found in primal constraints.
- `kDualInfeasible`: Contradiction found in dual constraints (implies primal unboundedness).
- `kStopped`: Interrupted by timer or reduction limit.

Sources: [highs/presolve/HPresolve.h:140-145](), [highs/presolve/HPresolve.cpp:139-147](), [highs/presolve/HighsSymmetry.h:122-132]()

## Solution Reconstruction (Postsolve)

Postsolve reverses the reductions stored in `HighsPostsolveStack` to produce a valid solution for the original model.

### Postsolve Workflow

```mermaid
graph TD
    subgraph "Input"
        reduced_sol["Reduced HighsSolution"]
        stack["HighsPostsolveStack"]
    end
    
    subgraph "Reconstruction (HighsPostsolveStack.cpp)"
        rev_steps["undo() for each reduction"]
        calc_primal["FreeColSubstitution::undo"]
        calc_dual["DoubletonEquation::undo"]
        calc_basis["computeBasisStatus"]
    end
    
    subgraph "Verification"
        kkt_check["KKT Failure Check"]
        status_update["Set HighsModelStatus"]
    end
    
    reduced_sol --> rev_steps
    stack --> rev_steps
    rev_steps --> calc_primal
    rev_steps --> calc_dual
    calc_primal --> kkt_check
    calc_dual --> kkt_check
    kkt_check --> status_update
```

Sources: [check/TestPresolve.cpp:50-62](), [highs/presolve/HighsPostsolveStack.cpp:84-127](), [highs/presolve/HighsPostsolveStack.cpp:149-191]()

### KKT Validation
After postsolve, HiGHS calculates KKT failures to ensure the reconstructed solution is feasible and optimal within tolerances. This is often triggered via the `highs.postsolve(solution)` call in the main API.

Sources: [check/TestPresolve.cpp:50-59]()

## Integration with MIP Solver

For MIP models, `HPresolve` is initialized with a reference to `HighsMipSolver` [highs/presolve/HPresolve.cpp:151-171](). This enables MIP-specific techniques:
- **Integrality Analysis:** Checking if a continuous variable must take integer values.
- **Clique Table Integration:** Using logical implications between binary variables to tighten bounds [highs/presolve/HPresolve.cpp:22-24]().
- **Symmetry Orbital Fixing:** Using `HighsOrbitopeMatrix` to fix variables in symmetric structures like packing orbitopes [highs/presolve/HighsSymmetry.h:74-120]().
- **Probing:** Controlled by a `probingContingent` to limit computational effort [highs/presolve/HPresolve.h:126]().

Sources: [highs/presolve/HPresolve.cpp:151-171](), [highs/presolve/HPresolve.h:42](), [highs/presolve/HighsSymmetry.cpp:156-176]()

---

# Page: Basis Operations and Linear Algebra

# Basis Operations and Linear Algebra

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [check/TestAlienBasis.cpp](check/TestAlienBasis.cpp)
- [check/TestFactor.cpp](check/TestFactor.cpp)
- [extern/rcm/rcm.cpp](extern/rcm/rcm.cpp)
- [extern/rcm/rcm.h](extern/rcm/rcm.h)
- [highs/ipm/hipo/auxiliary/Auxiliary.cpp](highs/ipm/hipo/auxiliary/Auxiliary.cpp)
- [highs/ipm/hipo/auxiliary/Auxiliary.h](highs/ipm/hipo/auxiliary/Auxiliary.h)
- [highs/ipm/hipo/factorhighs/Analyse.cpp](highs/ipm/hipo/factorhighs/Analyse.cpp)
- [highs/ipm/hipo/factorhighs/Analyse.h](highs/ipm/hipo/factorhighs/Analyse.h)
- [highs/ipm/hipo/factorhighs/CallAndTimeBlas.cpp](highs/ipm/hipo/factorhighs/CallAndTimeBlas.cpp)
- [highs/ipm/hipo/factorhighs/CliqueStack.cpp](highs/ipm/hipo/factorhighs/CliqueStack.cpp)
- [highs/ipm/hipo/factorhighs/CliqueStack.h](highs/ipm/hipo/factorhighs/CliqueStack.h)
- [highs/ipm/hipo/factorhighs/DenseFact.h](highs/ipm/hipo/factorhighs/DenseFact.h)
- [highs/ipm/hipo/factorhighs/DenseFactHybrid.cpp](highs/ipm/hipo/factorhighs/DenseFactHybrid.cpp)
- [highs/ipm/hipo/factorhighs/DenseFactKernel.cpp](highs/ipm/hipo/factorhighs/DenseFactKernel.cpp)
- [highs/ipm/hipo/factorhighs/FactorHiGHS.cpp](highs/ipm/hipo/factorhighs/FactorHiGHS.cpp)
- [highs/ipm/hipo/factorhighs/FactorHiGHS.h](highs/ipm/hipo/factorhighs/FactorHiGHS.h)
- [highs/ipm/hipo/factorhighs/FactorHiGHSSettings.h](highs/ipm/hipo/factorhighs/FactorHiGHSSettings.h)
- [highs/ipm/hipo/factorhighs/Factorise.cpp](highs/ipm/hipo/factorhighs/Factorise.cpp)
- [highs/ipm/hipo/factorhighs/Factorise.h](highs/ipm/hipo/factorhighs/Factorise.h)
- [highs/ipm/hipo/factorhighs/FormatHandler.cpp](highs/ipm/hipo/factorhighs/FormatHandler.cpp)
- [highs/ipm/hipo/factorhighs/FormatHandler.h](highs/ipm/hipo/factorhighs/FormatHandler.h)
- [highs/ipm/hipo/factorhighs/HybridHybridFormatHandler.cpp](highs/ipm/hipo/factorhighs/HybridHybridFormatHandler.cpp)
- [highs/ipm/hipo/factorhighs/HybridHybridFormatHandler.h](highs/ipm/hipo/factorhighs/HybridHybridFormatHandler.h)
- [highs/ipm/hipo/factorhighs/HybridSolveHandler.cpp](highs/ipm/hipo/factorhighs/HybridSolveHandler.cpp)
- [highs/ipm/hipo/factorhighs/Numeric.cpp](highs/ipm/hipo/factorhighs/Numeric.cpp)
- [highs/ipm/hipo/factorhighs/Numeric.h](highs/ipm/hipo/factorhighs/Numeric.h)
- [highs/ipm/hipo/factorhighs/Swaps.cpp](highs/ipm/hipo/factorhighs/Swaps.cpp)
- [highs/ipm/hipo/factorhighs/Swaps.h](highs/ipm/hipo/factorhighs/Swaps.h)
- [highs/ipm/hipo/factorhighs/Symbolic.cpp](highs/ipm/hipo/factorhighs/Symbolic.cpp)
- [highs/ipm/hipo/factorhighs/Symbolic.h](highs/ipm/hipo/factorhighs/Symbolic.h)
- [highs/ipm/hipo/ipm/FactorHiGHSSolver.cpp](highs/ipm/hipo/ipm/FactorHiGHSSolver.cpp)
- [highs/ipm/hipo/ipm/FactorHiGHSSolver.h](highs/ipm/hipo/ipm/FactorHiGHSSolver.h)
- [highs/ipm/hipo/ipm/LinearSolver.h](highs/ipm/hipo/ipm/LinearSolver.h)

</details>



This page documents the basis management and linear algebra operations in HiGHS, centered around the `HFactor` class for simplex basis factorization and the `hipo` (Highs Interior Point Optimizer) factorization subsystem for interior point methods.

## Overview

HiGHS provides two distinct linear algebra subsystems:

1.  **Simplex Basis Operations (`HFactor`)**: Handles LU factorization, refactorization, and sparse matrix operations (FTRAN/BTRAN) for the dual and primal simplex solvers.
2.  **IPM Factorization (`hipo`)**: A specialized multifrontal symbolic and numerical factorization subsystem for solving the symmetric indefinite systems (KKT systems) arising in interior point methods.

### System Architecture and Code Entities

The following diagram maps high-level linear algebra concepts to the specific classes and methods implemented in the codebase.

```mermaid
graph TD
    subgraph "HiGHS Linear Algebra"
        HFactor["HFactor Class<br/>(util/HFactor.h)"]
        HiPO["hipo Subsystem<br/>(hipo namespace)"]
    end

    subgraph "Simplex Flow (HFactor)"
        HFactor --> FTRAN["ftranCall()<br/>Forward Substitution"]
        HFactor --> BTRAN["btranCall()<br/>Backward Substitution"]
        HFactor --> Build["build()<br/>Factorization & Rank Detection"]
        HFactor --> Setup["setup()<br/>Basis Initialization"]
    end

    subgraph "IPM Flow (hipo)"
        Analyse["Analyse::run()<br/>Symbolic Phase"] --> Factorise["Factorise::run()<br/>Numerical Phase"]
        Factorise --> Solve["Numeric::solve()<br/>Triangular Solve"]
        FH["FHsolver<br/>(Top-level API)"] --> Analyse
        FH --> Factorise
    end
```

Sources: [highs/ipm/hipo/factorhighs/Analyse.h:20-63](), [check/TestAlienBasis.cpp:22-59](), [highs/ipm/hipo/factorhighs/FactorHiGHS.h:58-108]()

## HFactor: Simplex Basis Management

The `HFactor` class is the core engine for basis matrix factorization. It handles the transition from a set of basic indices to a factored LU representation.

### Rank Detection and Matrix Completion
`HFactor` can detect rank deficiency and complete a basis by adding logical columns (slacks) to maintain a non-singular square matrix. This is critical when the user-provided basis is "alien" (e.g., from another solver or heuristic) and may be singular.

| HFactor Member | Type | Purpose |
|----------------|------|---------|
| `row_with_no_pivot` | `vector<HighsInt>` | Rows where no pivot was found during factorization [check/TestAlienBasis.cpp:131-132](). |
| `col_with_no_pivot` | `vector<HighsInt>` | Indices in the `col_set` where columns were linearly dependent [check/TestAlienBasis.cpp:134-135](). |
| `var_with_no_pivot` | `vector<HighsInt>` | Variable indices for which no pivot was found [check/TestAlienBasis.cpp:137-138](). |

### Key Functions
- `setup()`: Initializes the matrix pointers and basic variable indices [check/TestAlienBasis.cpp:41-46]().
- `setupGeneral()`: For rank-detection of rectangular matrices and completion of tall matrices [check/TestAlienBasis.cpp:51-57]().
- `build()`: Performs the actual LU factorization and returns the rank deficiency [check/TestAlienBasis.cpp:35-35]().
- `ftranCall()` / `btranCall()`: Performs $B^{-1}x$ and $B^{-T}x$ operations respectively [check/TestFactor.cpp:201-201]().

Sources: [check/TestAlienBasis.cpp:22-59](), [check/TestAlienBasis.cpp:128-142](), [check/TestFactor.cpp:157-165]()

## HiPO: IPM Factorization Subsystem

The `hipo` namespace contains a high-performance multifrontal solver designed for the symmetric matrices encountered in IPM. It solves either the Augmented System (AS) or the Normal Equations (NE).

### 1. Symbolic Phase (Analyse)
The `hipo::Analyse` class performs the symbolic factorization of a symmetric matrix.

- **Elimination Tree**: Computed in `Analyse::eTree()` to define the dependency structure of the factorization [highs/ipm/hipo/factorhighs/Analyse.cpp:70-100]().
- **Postordering**: Reorders the elimination tree using depth-first search to improve data locality [highs/ipm/hipo/factorhighs/Analyse.cpp:102-142]().
- **Supernode Amalgamation**: Identifies "fundamental supernodes" and relaxes them to improve BLAS-3 performance [highs/ipm/hipo/factorhighs/Analyse.cpp:199-243]().

```mermaid
flowchart LR
    Matrix["Symmetric Matrix (CSC)"] --> Permute["permuteSym()<br/>Reordering (AMD/METIS)"]
    Permute --> ETree["Analyse::eTree()<br/>Elimination Tree"]
    ETree --> PostOrder["Analyse::postorder()<br/>Postordering"]
    PostOrder --> Supernodes["Analyse::fundamentalSupernodes()"]
    Supernodes --> Symbolic["Symbolic Object"]
```

Sources: [highs/ipm/hipo/factorhighs/Analyse.cpp:20-63](), [highs/ipm/hipo/factorhighs/Analyse.cpp:70-142](), [highs/ipm/hipo/factorhighs/Analyse.cpp:199-243]()

### 2. Numerical Phase (Factorise)
Numerical factorization is managed by `Factorise` and `FormatHandler`. It uses a blocked supernodal approach.

- **Frontal Matrices**: Dense matrices where elimination happens. `HybridHybridFormatHandler` manages the assembly of original values and child contributions [highs/ipm/hipo/factorhighs/HybridHybridFormatHandler.cpp:13-23]().
- **Clique Stack**: A `CliqueStack` stores generated elements (cliques) for assembly into parent supernodes [highs/ipm/hipo/factorhighs/Factorise.cpp:131-140]().
- **Pivoting**: Uses a static variation of Bunch-Kaufman pivoting with potential dynamic regularization [highs/ipm/hipo/factorhighs/FactorHiGHSSettings.h:12-15]().
- **Regularization**: Static regularization is set via `FHsolver::setRegularisation` [highs/ipm/hipo/factorhighs/FactorHiGHS.cpp:32-35]().

Sources: [highs/ipm/hipo/factorhighs/Factorise.cpp:97-121](), [highs/ipm/hipo/factorhighs/HybridHybridFormatHandler.cpp:50-82](), [highs/ipm/hipo/factorhighs/FactorHiGHS.cpp:45-51]()

### 3. Solve Phase
The `hipo::HybridSolveHandler` performs forward and backward substitution.

- **Forward Solve**: Solves $Ly = b$ using `dtrsv` and `dgemv` on supernodal blocks [highs/ipm/hipo/factorhighs/HybridSolveHandler.cpp:18-139]().
- **Backward Solve**: Solves $L^T x = y$ in reverse supernode order [highs/ipm/hipo/factorhighs/HybridSolveHandler.cpp:141-223]().
- **Pivoting Application**: Swaps are applied during the solve phase using `permuteWithSwaps` if pivoting occurred during factorization [highs/ipm/hipo/factorhighs/HybridSolveHandler.cpp:54-59]().

Sources: [highs/ipm/hipo/factorhighs/HybridSolveHandler.cpp:12-16](), [highs/ipm/hipo/factorhighs/HybridSolveHandler.cpp:18-139](), [highs/ipm/hipo/factorhighs/HybridSolveHandler.cpp:141-223]()

## Integration with IPM

The `FactorHiGHSSolver` class bridges the `hipo` factorization engine with the IPM solver.

- **System Selection**: `chooseNla()` decides between the Augmented System (AS) and Normal Equations (NE) based on sparsity and problem type [highs/ipm/hipo/ipm/FactorHiGHSSolver.cpp:202-221]().
- **Factorization Call**: `factorAS()` and `factorNE()` build KKT values and call the `FHsolver::factorise` method [highs/ipm/hipo/ipm/FactorHiGHSSolver.cpp:84-120]().
- **Solve Call**: `solveAS()` and `solveNE()` manage the RHS/LHS vectors and invoke the solve phase [highs/ipm/hipo/ipm/FactorHiGHSSolver.cpp:126-172]().

```mermaid
graph TD
    subgraph "FactorHiGHSSolver (ipm/hipo/ipm/FactorHiGHSSolver.cpp)"
        AS["factorAS()"]
        NE["factorNE()"]
        SOLVE["solveAS() / solveNE()"]
    end

    subgraph "FHsolver (ipm/hipo/factorhighs/FactorHiGHS.h)"
        AN["analyse()"]
        FACT["factorise()"]
        SL["solve()"]
    end

    AS --> FACT
    NE --> FACT
    SOLVE --> SL
```

Sources: [highs/ipm/hipo/ipm/FactorHiGHSSolver.cpp:84-120](), [highs/ipm/hipo/ipm/FactorHiGHSSolver.cpp:126-172](), [highs/ipm/hipo/ipm/FactorHiGHSSolver.h:17-64]()

---

# Page: PDLP First-Order Solver

# PDLP First-Order Solver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [check/TestPdlp.cpp](check/TestPdlp.cpp)
- [check/TestPdlpHi.cpp](check/TestPdlpHi.cpp)
- [highs/pdlp/CupdlpWrapper.cpp](highs/pdlp/CupdlpWrapper.cpp)
- [highs/pdlp/CupdlpWrapper.h](highs/pdlp/CupdlpWrapper.h)
- [highs/pdlp/HiPdlpWrapper.cpp](highs/pdlp/HiPdlpWrapper.cpp)
- [highs/pdlp/cupdlp/cuda/CMakeLists.txt](highs/pdlp/cupdlp/cuda/CMakeLists.txt)
- [highs/pdlp/cupdlp/cuda/cupdlp_cudalinalg.cu](highs/pdlp/cupdlp/cuda/cupdlp_cudalinalg.cu)
- [highs/pdlp/cupdlp/cupdlp_defs.h](highs/pdlp/cupdlp/cupdlp_defs.h)
- [highs/pdlp/cupdlp/cupdlp_restart.c](highs/pdlp/cupdlp/cupdlp_restart.c)
- [highs/pdlp/cupdlp/cupdlp_solver.c](highs/pdlp/cupdlp/cupdlp_solver.c)
- [highs/pdlp/cupdlp/cupdlp_step.c](highs/pdlp/cupdlp/cupdlp_step.c)
- [highs/pdlp/cupdlp/cupdlp_utils.c](highs/pdlp/cupdlp/cupdlp_utils.c)
- [highs/pdlp/cupdlp/cupdlp_utils.h](highs/pdlp/cupdlp/cupdlp_utils.h)
- [highs/pdlp/hipdlp/defs.hpp](highs/pdlp/hipdlp/defs.hpp)
- [highs/pdlp/hipdlp/linalg.cc](highs/pdlp/hipdlp/linalg.cc)
- [highs/pdlp/hipdlp/linalg.hpp](highs/pdlp/hipdlp/linalg.hpp)
- [highs/pdlp/hipdlp/logger.cc](highs/pdlp/hipdlp/logger.cc)
- [highs/pdlp/hipdlp/logger.hpp](highs/pdlp/hipdlp/logger.hpp)
- [highs/pdlp/hipdlp/pdhg.cc](highs/pdlp/hipdlp/pdhg.cc)
- [highs/pdlp/hipdlp/pdhg.cu](highs/pdlp/hipdlp/pdhg.cu)
- [highs/pdlp/hipdlp/pdhg.hpp](highs/pdlp/hipdlp/pdhg.hpp)
- [highs/pdlp/hipdlp/pdhg_kernels.hpp](highs/pdlp/hipdlp/pdhg_kernels.hpp)
- [highs/pdlp/hipdlp/pdlp_gpu_debug.hpp](highs/pdlp/hipdlp/pdlp_gpu_debug.hpp)
- [highs/pdlp/hipdlp/restart.cc](highs/pdlp/hipdlp/restart.cc)
- [highs/pdlp/hipdlp/restart.hpp](highs/pdlp/hipdlp/restart.hpp)
- [highs/pdlp/hipdlp/scaling.cc](highs/pdlp/hipdlp/scaling.cc)
- [highs/pdlp/hipdlp/scaling.hpp](highs/pdlp/hipdlp/scaling.hpp)
- [highs/pdlp/hipdlp/solver_results.hpp](highs/pdlp/hipdlp/solver_results.hpp)

</details>



The PDLP (Primal-Dual Hybrid Gradient) solver in HiGHS is a first-order optimization engine designed to solve large-scale Linear Programming (LP) problems. Unlike traditional Simplex or Interior Point Methods (IPM), PDLP relies on proximal operators and gradient-based updates, making it particularly well-suited for extremely large instances and hardware acceleration via GPUs.

## Architecture and Main Interface

The PDLP implementation is split into two primary wrappers: `HiPdlp` (the HiGHS-native implementation) and `cupdlp` (a C-based implementation with GPU support). The core logic is encapsulated in the `PDLPSolver` class, which manages the lifecycle of the optimization process from preprocessing to solution unscaling.

### Key Classes and Data Flow

| Entity | Role | File |
| :--- | :--- | :--- |
| `PDLPSolver` | Main solver class managing iterations and convergence. | [highs/pdlp/hipdlp/pdhg.hpp:79-109]() |
| `PrimalDualParams` | Configuration for step sizes, restarts, and scaling. | [highs/pdlp/hipdlp/defs.hpp:62-101]() |
| `PdlpIterate` | Stores primal ($x$) and dual ($y$) vectors and cached products ($Ax, A^Ty$). | [highs/pdlp/hipdlp/defs.hpp:103-170]() |
| `Scaling` | Implements Ruiz, Pock-Chambolle, and L2 scaling strategies. | [highs/pdlp/hipdlp/scaling.hpp:22-72]() |
| `CUPDLPwork` | Workspace structure for the C-based `cupdlp` implementation. | [highs/pdlp/cupdlp/cupdlp_defs.h:58-58]() |

### System Architecture Diagram
The following diagram illustrates the data flow from a `HighsLp` model through the PDLP pipeline.

"PDLP Solver Architecture"
```mermaid
graph TD
    subgraph "Highs_Main"
        A["HighsLp"] --> B["solveLpCupdlp"]
    end

    subgraph "PDLP_Pipeline"
        B --> C["PDLPSolver::preprocessLp"]
        C --> D["PDLPSolver::scaleProblem"]
        D --> E["PDLPSolver::solve"]
        
        subgraph "Iteration_Loop"
            E --> F["performPdhgStep"]
            F --> G["performHalpernStep"]
            G --> H["runConvergenceCheck"]
            H -- "Not Converged" --> F
        end
        
        H -- "Converged" --> I["PDLPSolver::unscaleSolution"]
    end

    subgraph "Hardware_Acceleration"
        F -- "CUDA Kernels" --> J["kernelUpdateX"]
        F -- "CUDA Kernels" --> K["kernelUpdateY"]
        H -- "CUDA Kernels" --> L["kernelCheckPrimal/Dual"]
    end
```
Sources: [highs/pdlp/hipdlp/pdhg.hpp:81-125](), [highs/pdlp/hipdlp/pdhg.cu:59-85](), [highs/pdlp/CupdlpWrapper.cpp:23-34]()

## Algorithm Implementation

### PDHG Step and Halpern Iteration
The solver implements the Primal-Dual Hybrid Gradient algorithm. In each iteration, it performs a primal update (projected gradient step on $x$) followed by a dual update (gradient step on $y$).

To improve convergence rates, the solver utilizes **Halpern Iteration**, which provides a mechanism for anchoring iterates to the starting point to ensure stronger convergence properties in non-smooth optimization.

*   **Primal Update**: $x^{k+1} = \Pi_{\mathcal{X}}(x^k - \tau (A^T y^k - c))$
*   **Dual Update**: $y^{k+1} = \Pi_{\mathcal{Y}}(y^k + \sigma (A(2x^{k+1} - x^k) - b))$

In the CUDA implementation, these updates are performed by `kernelUpdateX` and `kernelUpdateY`. `kernelUpdateY` specifically uses a residual calculation $b - (2Ax_{new} - Ax_{old})$ to compute the dual step.

Sources: [highs/pdlp/hipdlp/pdhg.cc:122-124](), [highs/pdlp/hipdlp/pdhg.cu:59-85](), [highs/pdlp/hipdlp/pdhg.cu:226-250]()

### Adaptive Step-Size and Restarts
PDLP performance is highly sensitive to the primal and dual step sizes ($\tau, \sigma$). The solver supports several strategies defined in `StepSizeStrategy`:
*   **Fixed**: Constant step sizes based on the operator norm $\|A\|$.
*   **Adaptive**: Dynamically adjusts steps based on the ratio of primal and dual progress.
*   **Malitsky-Pock**: A linesearch-based adaptive strategy using `MalitskyPockParams`.
*   **PID**: A controller-based approach for step-size regulation using $K_p, K_i, K_d$ gains.

**Restart Schemes** are used to reset the averaging process when progress stalls. Strategies include `FIXED_RESTART`, `ADAPTIVE_RESTART`, and `HALPERN_RESTART`. The function `checkRestartCriteria` evaluates whether the normalized duality gap or fixed intervals warrant a restart.

Sources: [highs/pdlp/hipdlp/defs.hpp:30-30](), [highs/pdlp/hipdlp/defs.hpp:49-60](), [highs/pdlp/hipdlp/pdhg.hpp:119-121](), [highs/pdlp/hipdlp/defs.hpp:70-76]()

## GPU Acceleration via CUDA

PDLP leverages NVIDIA GPUs through custom CUDA kernels and vendor libraries (`cuBLAS`, `cuSPARSE`). The GPU implementation focuses on parallelizing the most expensive operations: matrix-vector multiplications and vector projections.

### Code Entity Mapping: CUDA Kernels
This diagram maps the mathematical steps of the PDHG algorithm to their corresponding CUDA kernel implementations in the codebase.

"Mathematical Step to CUDA Kernel Mapping"
```mermaid
graph LR
    subgraph "Math_Space"
        M1["Primal Update: x = proj(x - step * grad)"]
        M2["Dual Update: y = proj(y + step * res)"]
        M3["Averaging: x_sum = x_sum + w * x_next"]
        M4["Residuals: Ax - b"]
    end

    subgraph "Code_Space_(pdhg.cu)"
        M1 --> C1["kernelUpdateX"]
        M2 --> C2["kernelUpdateY"]
        M3 --> C3["kernelUpdateAverages"]
        M4 --> C4["kernelCheckPrimal"]
    end

    subgraph "Data_(Device_Pointers)"
        C1 --> D1["d_x_new"]
        C2 --> D2["d_y_new"]
        C4 --> D3["d_results (Reduction Buffer)"]
    end
```
Sources: [highs/pdlp/hipdlp/pdhg.cu:59-155](), [highs/pdlp/hipdlp/pdhg.hpp:40-74]()

### GPU Memory Management
The solver allocates device memory for the constraint matrix (in both CSR and CSC formats to optimize $Ax$ and $A^Ty$ multiplications) and the primal/dual vectors.

*   `CUPDLP_MATRIX_FORMAT`: Supports `CSC` and `CSR_CSC`. [highs/pdlp/CupdlpWrapper.cpp:82-83]()
*   `CUDA_CHECK`: Macro used for robust error handling during API calls. [highs/pdlp/hipdlp/pdhg.hpp:45-53]()
*   `CUSPARSE_CHECK` & `CUBLAS_CHECK`: Ensure reliability of vendor library interactions. [highs/pdlp/hipdlp/pdhg.hpp:55-73]()
*   `CUDA_GRID_STRIDE_LOOP`: A utility macro used in kernels to handle arbitrary vector sizes efficiently. [highs/pdlp/hipdlp/pdhg.cu:36-39]()

## Preprocessing and Scaling

### Formulation
The solver transforms the general HiGHS LP into a form suitable for PDLP, typically adding slack variables to handle inequality constraints and variable bounds.
*   `preprocessLp()`: Classifies constraints into `EQ`, `GEQ`, `LEQ`, `BOUND`, or `FREE` and augments the matrix with slacks. [highs/pdlp/hipdlp/pdhg.cc:152-197]()
*   `num_eq_rows_`: Tracks the number of equality constraints which are processed first in the augmented system. [highs/pdlp/hipdlp/pdhg.cc:112-115]()

### Scaling Methods
Numerical stability is maintained through the `Scaling` class, which implements:
1.  **Ruiz Scaling**: An iterative equilibration method to reduce the condition number of the constraint matrix. [highs/pdlp/hipdlp/scaling.cc:56-122]()
2.  **Pock-Chambolle Scaling**: Uses the $\alpha$ parameter to balance row and column norms. [highs/pdlp/hipdlp/scaling.cc:124-180]()
3.  **L2 Norm Scaling**: Normalizes rows and columns based on their Euclidean norms. [highs/pdlp/hipdlp/scaling.cc:182-210]()

Sources: [highs/pdlp/hipdlp/scaling.hpp:48-72](), [highs/pdlp/hipdlp/pdhg.cc:152-205](), [highs/pdlp/hipdlp/defs.hpp:21-21]()

## Logging and Convergence

The `Logger` class provides detailed feedback on the solver's progress, including primal/dual objectives, feasibility, and duality gaps.

| Log Field | Description |
| :--- | :--- |
| `pinf` | Primal Infeasibility ($\|Ax - b\|_2$). |
| `dinf` | Dual Infeasibility ($\|A^Ty + s - c\|_2$). |
| `gap` | Relative Duality Gap. |
| `pr wt` | Primal weight used in the adaptive step-size logic. |

Sources: [highs/pdlp/hipdlp/logger.cc:131-166](), [highs/pdlp/hipdlp/logger.hpp:25-52]()

### Termination Criteria
The solver terminates when the KKT residuals fall below the `tolerance` specified in `PrimalDualParams`. Convergence is checked for both the `LAST_ITERATE` and the `AVERAGE_ITERATE`.
*   `OPTIMAL`: KKT conditions satisfied.
*   `TIMELIMIT_OR_ITERLIMIT`: Limit reached before convergence.
*   `INFEASIBLE` / `UNBOUNDED`: Detected via infeasibility rays.

Sources: [highs/pdlp/hipdlp/pdhg.hpp:116-118](), [highs/pdlp/hipdlp/logger.cc:173-181](), [highs/pdlp/cupdlp/cupdlp_defs.h:61-73]()

---

# Page: Quadratic Programming Solver

# Quadratic Programming Solver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [check/TestHighsHessian.cpp](check/TestHighsHessian.cpp)
- [check/TestQpSolver.cpp](check/TestQpSolver.cpp)
- [highs/io/HMpsFF.cpp](highs/io/HMpsFF.cpp)
- [highs/io/HMpsFF.h](highs/io/HMpsFF.h)
- [highs/model/HighsHessian.cpp](highs/model/HighsHessian.cpp)
- [highs/model/HighsHessian.h](highs/model/HighsHessian.h)
- [highs/model/HighsHessianUtils.cpp](highs/model/HighsHessianUtils.cpp)
- [highs/model/HighsHessianUtils.h](highs/model/HighsHessianUtils.h)
- [highs/qpsolver/a_quass.cpp](highs/qpsolver/a_quass.cpp)
- [highs/qpsolver/dantzigpricing.hpp](highs/qpsolver/dantzigpricing.hpp)
- [highs/qpsolver/devexpricing.hpp](highs/qpsolver/devexpricing.hpp)
- [highs/qpsolver/feasibility_bounded.hpp](highs/qpsolver/feasibility_bounded.hpp)
- [highs/qpsolver/feasibility_highs.hpp](highs/qpsolver/feasibility_highs.hpp)
- [highs/qpsolver/instance.hpp](highs/qpsolver/instance.hpp)
- [highs/qpsolver/quass.cpp](highs/qpsolver/quass.cpp)
- [highs/qpsolver/settings.hpp](highs/qpsolver/settings.hpp)
- [highs/qpsolver/steepestedgepricing.hpp](highs/qpsolver/steepestedgepricing.hpp)
- [highs/util/HighsMatrixUtils.cpp](highs/util/HighsMatrixUtils.cpp)
- [highs/util/HighsMatrixUtils.h](highs/util/HighsMatrixUtils.h)

</details>



The HiGHS Quadratic Programming (QP) solver is designed to solve continuous optimization problems with a quadratic objective function and linear constraints. The primary algorithm implemented is **QUASS**, a Quadratic Active-Set Solver (QPASM), which is integrated into the core `Highs` class and supports various Hessian data structures.

## Overview and Integration

HiGHS handles QP models through the `HighsModel` structure, which extends the standard Linear Programming (LP) definition by adding a `HighsHessian` member. The solver can be invoked by setting the `solver` option to `qpasm` [check/TestQpSolver.cpp:13]().

### Data Flow
1.  **Model Loading**: The `HMpsFF` (MPS Free Format) reader parses `QUADOBJ`, `QMATRIX`, or `QSECTION` blocks to populate the `HighsHessian` [highs/io/HMpsFF.cpp:83-126]().
2.  **Hessian Validation**: Before solving, `assessHessian` verifies dimensions, checks for symmetry, and ensures the format is consistent with HiGHS requirements [highs/model/HighsHessianUtils.cpp:22-35]().
3.  **Solver Execution**: The `Highs::run()` method dispatches the model to the QP solver. The solver uses a null-space active-set method implemented in the `Quass` class [highs/qpsolver/quass.cpp:31]().

## Hessian Data Structures

The `HighsHessian` class manages the quadratic part of the objective function: $\frac{1}{2}x^T Q x$.

### Hessian Formats
HiGHS supports two primary formats for the Hessian matrix $Q$, defined in the `HessianFormat` enum:
*   **`kTriangular`**: Only the lower triangle of the Hessian is stored. This is the standard internal format [highs/model/HighsHessian.cpp:21]().
*   **`kSquare`**: The full matrix is stored. The solver typically normalizes this to triangular format before processing [highs/model/HighsHessianUtils.cpp:57-60]().

### HighsHessian Class Properties
| Property | Type | Description |
| :--- | :--- | :--- |
| `dim_` | `HighsInt` | Dimension of the Hessian (number of variables) [highs/model/HighsHessian.h:25]() |
| `format_` | `HessianFormat` | `kTriangular` or `kSquare` [highs/model/HighsHessian.h:26]() |
| `start_` | `vector<HighsInt>` | Column starts in the sparse matrix [highs/model/HighsHessian.h:27]() |
| `index_` | `vector<HighsInt>` | Row indices [highs/model/HighsHessian.h:28]() |
| `value_` | `vector<double>` | Non-zero values [highs/model/HighsHessian.h:29]() |

**Sources:** [highs/model/HighsHessian.h:22-52](), [highs/model/HighsHessian.cpp:16-34]()

## The QUASS Solver (QPASM)

The core algorithm is an active-set method that maintains a basis and explores the null space of the active constraints.

### Key Solver Components
The solver is orchestrated by the `Quass` class and utilizes several specialized sub-components:
*   **`Basis`**: Manages the set of active constraints and their status [highs/qpsolver/quass.cpp:52-59]().
*   **`CholeskyFactor`**: Performs the linear algebra required to solve for the search direction in the null space [highs/qpsolver/quass.cpp:95]().
*   **`Pricing`**: Strategies to select the next constraint to enter or leave the active set (e.g., `DantzigPricing`, `DevexPricing`, `SteepestEdgePricing`) [highs/qpsolver/quass.cpp:189-195]().

### Search Direction Computation
The solver computes search directions based on whether it is in a major or minor iteration:
*   **Minor Iteration**: Moves within the current null space using `computesearchdirection_minor` [highs/qpsolver/quass.cpp:87-101]().
*   **Major Iteration**: Adjusts the active set and computes a new direction via `computesearchdirection_major` [highs/qpsolver/quass.cpp:104-134]().

### Diagram: QP Solver Logic and Code Entities

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Load QP Model"]
        B["Validate Hessian"]
        C["Active-Set Iteration"]
        D["Compute Step"]
    end

    subgraph "Code Entity Space"
        A -->|"HMpsFF::loadProblem"| E["HighsModel"]
        E --> F["HighsHessian"]
        B -->|"assessHessian"| G["HighsHessianUtils.cpp"]
        C -->|"Quass::run"| H["quass.cpp"]
        H -->|"computesearchdirection_minor"| I["QpVector"]
        H -->|"CholeskyFactor::solve"| J["cf.solve"]
    end
```
**Sources:** [highs/qpsolver/quass.cpp:87-134](), [highs/io/HMpsFF.cpp:21-30](), [highs/model/HighsHessianUtils.cpp:22-28]()

## Model Handling and Validation

### Hessian Assessment
The `assessHessian` function performs a multi-stage check:
1.  **Dimensions**: Ensures the Hessian dimension matches the number of variables in the LP [highs/model/HighsHessianUtils.cpp:92-102]().
2.  **Symmetry**: For `kSquare` matrices, it checks that $Q_{ij} = Q_{ji}$ and normalizes to lower triangular [highs/model/HighsHessianUtils.cpp:57-60]().
3.  **Diagonal Completion**: Inserts explicit zeros on the diagonal if they are missing, which is required for some internal sparse matrix operations [highs/model/HighsHessianUtils.cpp:71-76]().

### Regularization
The solver includes a regularization mechanism to handle semi-definite or ill-conditioned Hessians. This is controlled by the `qp_regularization_value` option [check/TestQpSolver.cpp:128-129]().
*   If enabled, a small multiple of the identity matrix is added to the Hessian: $Q \leftarrow Q + \epsilon I$ [highs/qpsolver/settings.hpp:52-55]().

### Diagram: Hessian Processing Pipeline

```mermaid
graph LR
    subgraph "Input"
        M["MPS/LP File"]
    end

    subgraph "HighsHessianUtils"
        AH["assessHessian"]
        NH["normaliseHessian"]
        CD["completeHessianDiagonal"]
    end

    subgraph "Internal Representation"
        TH["Triangular Hessian"]
    end

    M --> AH
    AH --> NH
    NH --> CD
    CD --> TH
```
**Sources:** [highs/model/HighsHessianUtils.cpp:22-90](), [highs/model/HighsHessianUtils.h:25-35]()

## Solver Options and Settings

The QP solver behavior is governed by the `Settings` struct in `highs/qpsolver/settings.hpp`.

| Option | Default | Description |
| :--- | :--- | :--- |
| `pricing` | `Devex` | Pricing strategy for active-set changes [highs/qpsolver/settings.hpp:26]() |
| `nullspace_limit` | 4000 | Maximum dimension of the null space before switching strategies [highs/qpsolver/settings.hpp:67]() |
| `pQp_zero_threshold` | 1e-7 | Threshold to determine if a direction has zero curvature [highs/qpsolver/settings.hpp:38]() |
| `hessian_regularization_value` | 1e-7 | Identity matrix multiplier for regularization [highs/qpsolver/settings.hpp:52]() |

**Sources:** [highs/qpsolver/settings.hpp:21-83]()

---

# Page: Interfaces and APIs

# Interfaces and APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [check/TestCAPI.c](check/TestCAPI.c)
- [check/TestFortranAPI.f90](check/TestFortranAPI.f90)
- [check/TestIpm.cpp](check/TestIpm.cpp)
- [examples/call_highs_from_c.c](examples/call_highs_from_c.c)
- [examples/call_highs_from_csharp.cs](examples/call_highs_from_csharp.cs)
- [examples/call_highs_from_fortran.f90](examples/call_highs_from_fortran.f90)
- [highs/interfaces/highs_c_api.cpp](highs/interfaces/highs_c_api.cpp)
- [highs/interfaces/highs_c_api.h](highs/interfaces/highs_c_api.h)
- [highs/interfaces/highs_csharp_api.cs](highs/interfaces/highs_csharp_api.cs)
- [highs/interfaces/highs_fortran_api.f90](highs/interfaces/highs_fortran_api.f90)
- [highs/lp_data/HighsCallback.cpp](highs/lp_data/HighsCallback.cpp)
- [highs/lp_data/HighsCallback.h](highs/lp_data/HighsCallback.h)
- [highs/lp_data/HighsCallbackStruct.h](highs/lp_data/HighsCallbackStruct.h)
- [highs/lp_data/HighsInfoDebug.cpp](highs/lp_data/HighsInfoDebug.cpp)
- [highspy/highs_bindings.cpp](highspy/highs_bindings.cpp)
- [highspy/highspy/highs.py](highspy/highspy/highs.py)
- [highspy/tests/test_highspy.py](highspy/tests/test_highspy.py)

</details>



This section documents the programming interfaces and APIs that provide access to HiGHS optimization functionality from different programming languages. HiGHS offers multiple interface layers ranging from simple function calls to comprehensive object-oriented APIs, supporting C, C++, Python, Fortran, C#, and Julia.

For information about the core solver components that these interfaces access, see [Core Components](#2). For details about specific solver algorithms, see [Solver Components](#3).

## Interface Architecture

HiGHS provides a layered interface architecture with the C++ `Highs` class at its core, wrapped by language-specific bindings. The C API serves as the primary bridge for many higher-level language bindings like C# and Fortran.

Title: HiGHS Interface Architecture
```mermaid
graph TB
    subgraph "ApplicationLayer"
        ["USER_CPP"] -- "C++ Applications" --> ["CPP_API"]
        ["USER_C"] -- "C Applications" --> ["C_API"]
        ["USER_PY"] -- "Python (highspy)" --> ["PY_BIND"]
        ["USER_F90"] -- "Fortran Applications" --> ["F90_API"]
        ["USER_CS"] -- "C# Applications" --> ["CS_API"]
    end
    
    subgraph "InterfaceLayer"
        ["CPP_API"] -- "Highs Class" --> ["HIGHS_CORE"]
        ["C_API"] -- "highs_c_api.h" --> ["CPP_API"]
        ["PY_BIND"] -- "highs_bindings.cpp" --> ["CPP_API"]
        ["F90_API"] -- "highs_fortran_api" --> ["C_API"]
        ["CS_API"] -- "Highs.Native" --> ["C_API"]
    end
    
    subgraph "CoreEngine"
        ["HIGHS_CORE"] -- "Highs.h" --> ["SOLVER_COMPONENTS"]
        ["SOLVER_COMPONENTS"] -- "Simplex/IPM/MIP" --> ["RESULT"]
    end
```
**Sources:** [highs/interfaces/highs_c_api.h:18-22](), [highspy/highs_bindings.cpp:9-12](), [highs/interfaces/highs_c_api.cpp:10-12]()

## API Function Categories

The HiGHS interfaces provide functions organized into several categories based on their purpose, allowing users to choose between a "one-shot" call or a persistent solver instance.

Title: Functional Mapping of C API to Engine Actions
```mermaid
graph LR
    subgraph "SimpleCallAPIs"
        ["LP_CALL"] -- "Highs_lpCall" --> ["INTERNAL_RUN"]
        ["MIP_CALL"] -- "Highs_mipCall" --> ["INTERNAL_RUN"]
        ["QP_CALL"] -- "Highs_qpCall" --> ["INTERNAL_RUN"]
    end
    
    subgraph "InstanceManagement"
        ["CREATE"] -- "Highs_create" --> ["INSTANCE"]
        ["DESTROY"] -- "Highs_destroy" --> ["CLEANUP"]
    end
    
    subgraph "ModelBuilding"
        ["PASS_LP"] -- "Highs_passLp" --> ["MODEL_DATA"]
        ["ADD_ROWS"] -- "Highs_addRows" --> ["MODEL_DATA"]
        ["READ_MODEL"] -- "Highs_readModel" --> ["MODEL_DATA"]
    end
    
    subgraph "Execution"
        ["INTERNAL_RUN"] -- "Highs_run" --> ["GET_SOL"]
        ["GET_SOL"] -- "Highs_getSolution" --> ["OUTPUT"]
        ["GET_INFO"] -- "Highs_getInfoValue" --> ["OUTPUT"]
    end
```
**Sources:** [highs/interfaces/highs_c_api.cpp:12-113](), [highs/interfaces/highs_c_api.cpp:115-124](), [check/TestCAPI.c:100-104]()

## C and C++ APIs

### C++ Native Interface
The primary interface is the `Highs` class located in `highs/Highs.h`. It provides the most comprehensive access to HiGHS functionality, including model modification, analytic centering via `run_centring` [check/TestIpm.cpp:23-25](), and advanced model passing.

### C API Wrapper
The C API is implemented in `highs/interfaces/highs_c_api.h` and `highs/interfaces/highs_c_api.cpp`. It provides:
- **Simple Call Interface**: `Highs_lpCall`, `Highs_mipCall`, and `Highs_qpCall` allow solving problems in a single function call by passing all data arrays directly [highs/interfaces/highs_c_api.cpp:12-21](), [highs/interfaces/highs_c_api.cpp:70-78](), [highs/interfaces/highs_c_api.cpp:115-124]().
- **Instance Management**: Functions for creating and destroying solver pointers, allowing C programs to maintain state across multiple solver calls [highs/interfaces/highs_c_api.h:18-23]().

For details, see [C and C++ API](#4.1).

**Sources:** [highs/interfaces/highs_c_api.h:1-109](), [highs/interfaces/highs_c_api.cpp:12-160](), [examples/call_highs_from_c.c:100-104]()

## Python Interface

The Python interface, distributed as the `highspy` package, provides a high-level, "Pythonic" way to interact with the solver while maintaining performance through `pybind11` bindings.

- **NumPy Integration**: The interface uses `pybind11` to map C++ vectors to NumPy arrays without unnecessary copying via `dense_array_t` and buffer requests [highspy/highs_bindings.cpp:28-56]().
- **Model Builder**: Supports a high-level builder API (e.g., `h.addVariable`, `h.addConstr`) allowing constraints to be defined using standard Python comparison operators [highspy/tests/test_highspy.py:93-99]().
- **Thread Management**: The Python side manages model passing through specialized wrappers like `highs_passModelPointers` which handle data marshaling between Python buffers and HiGHS [highspy/highs_bindings.cpp:62-109]().

For details, see [Python Interface](#4.2).

**Sources:** [highspy/highs_bindings.cpp:1-142](), [highspy/tests/test_highspy.py:10-150](), [highspy/highspy/highs.py:87-184]()

## Language Bindings

### .NET (C#) Interface
The C# interface provides classes like `HighsLpSolver` and `HighsModel` to wrap the underlying C API calls [examples/call_highs_from_csharp.cs:26-34](). It uses `DllImport` to access native functions such as `Highs_create`, `Highs_passLp`, and `Highs_run` [highs/interfaces/highs_csharp_api.cs:210-250](). It supports both LP and QP (Hessian) model passing [examples/call_highs_from_csharp.cs:54-61]().

### Fortran Interface
A native Fortran module `highs_fortran_api` wraps the C API using `iso_c_binding` [highs/interfaces/highs_fortran_api.f90:1-10](). It handles the mapping of Fortran's 1-based indexing to HiGHS's internal 0-based indexing for sparse matrix `astart` and `aindex` vectors [examples/call_highs_from_fortran.f90:174-194]().

### Julia Interface
HiGHS is a core solver for the Julia optimization ecosystem via the C API, enabling usage within `JuMP.jl`.

For details, see [Language Bindings](#4.3).

**Sources:** [examples/call_highs_from_csharp.cs:1-83](), [highs/interfaces/highs_csharp_api.cs:188-281](), [examples/call_highs_from_fortran.f90:1-215](), [check/TestFortranAPI.f90:1-65]()

## Callback System

The callback system allows users to inject custom logic into the solver's execution loop for monitoring or interruption.

- **Callback Types**: Supports logging (`kHighsCallbackLogging`), Simplex/IPM interrupts, and MIP progress notifications like `kHighsCallbackMipImprovingSolution` [highs/interfaces/highs_c_api.h:99-108]().
- **Data Exchange**: Uses `HighsCallbackDataOut` to provide solver metrics (e.g., `running_time`, `objective_function_value`, `mip_node_count`) [highs/interfaces/highs_c_api.h:110-128]().
- **Implementation**: The core logic is handled by the `HighsCallback` class, which manages the `user_callback` function pointer and provides C-compatible operators for data structures [highs/lp_data/HighsCallback.cpp:55-152]().
- **Accessor Functions**: The C API provides `Highs_getCallbackDataOutItem` to safely retrieve specific data points from the opaque callback structures [check/TestCAPI.c:15-29]().

For details, see [Callback System](#4.4).

**Sources:** [highs/interfaces/highs_c_api.h:99-146](), [highs/lp_data/HighsCallback.cpp:21-152](), [check/TestCAPI.c:103-199](), [highspy/highs_bindings.cpp:10-11]()

---

# Page: C and C++ API

# C and C++ API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/valgrind.yml](.github/workflows/valgrind.yml)
- [app/HighsAppExternalDeps.h](app/HighsAppExternalDeps.h)
- [check/TestCAPI.c](check/TestCAPI.c)
- [check/TestFortranAPI.f90](check/TestFortranAPI.f90)
- [check/TestIpm.cpp](check/TestIpm.cpp)
- [check/matrix_multiplication.hpp](check/matrix_multiplication.hpp)
- [cmake/dotnet.cmake](cmake/dotnet.cmake)
- [docs/src/installation.md](docs/src/installation.md)
- [docs/src/interfaces/cpp/index.md](docs/src/interfaces/cpp/index.md)
- [docs/src/interfaces/other.md](docs/src/interfaces/other.md)
- [docs/src/interfaces/python/example-py.md](docs/src/interfaces/python/example-py.md)
- [docs/src/interfaces/python/index.md](docs/src/interfaces/python/index.md)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/call_highs_from_c.c](examples/call_highs_from_c.c)
- [examples/call_highs_from_c_minimal.c](examples/call_highs_from_c_minimal.c)
- [examples/call_highs_from_cpp.cpp](examples/call_highs_from_cpp.cpp)
- [examples/call_highs_from_csharp.cs](examples/call_highs_from_csharp.cs)
- [examples/call_highs_from_fortran.f90](examples/call_highs_from_fortran.f90)
- [highs/HighsExternalApi.h](highs/HighsExternalApi.h)
- [highs/interfaces/highs_c_api.cpp](highs/interfaces/highs_c_api.cpp)
- [highs/interfaces/highs_c_api.h](highs/interfaces/highs_c_api.h)
- [highs/ipm/ipx/basis.h](highs/ipm/ipx/basis.h)
- [highs/util/HighsDynamicLibrary.cpp](highs/util/HighsDynamicLibrary.cpp)
- [highs/util/HighsDynamicLibrary.h](highs/util/HighsDynamicLibrary.h)
- [nuget/HiGHS_Logo.png](nuget/HiGHS_Logo.png)
- [nuget/Highs.csproj.in](nuget/Highs.csproj.in)

</details>



This document describes the C and C++ interfaces to HiGHS, allowing users to formulate and solve optimization problems programmatically. The C++ API provides the most direct access to HiGHS features, while the C API offers compatibility with C codebases and serves as the foundation for other language bindings such as Python, Fortran, and C#.

## Overview

HiGHS provides two main API approaches:

1.  **C++ API**: The primary interface through the `Highs` class, offering comprehensive control over problem formulation and solving.
2.  **C API**: A wrapper around the C++ API, with both simple one-call interfaces and advanced instance management functionality.

The C API provides three main solving approaches:
*   `Highs_lpCall()` - single-call LP solver.
*   `Highs_mipCall()` - single-call MIP solver.
*   `Highs_qpCall()` - single-call QP solver.
*   Full API via `Highs_create()`, `Highs_run()`, etc.

### System Mapping: Natural Language to Code Entities

The following diagram bridges conceptual optimization terms to their specific identifiers within the HiGHS codebase.

**Concept to Code Mapping**
```mermaid
flowchart TD
    subgraph "Problem Specification"
        LP["Linear Program"] <--> LP_DATA["HighsLp (lp_data/HighsLp.h)"]
        MIP["Integer Program"] <--> INTEGRALITY["integrality (HighsInt*)"]
        QP["Quadratic Program"] <--> HESSIAN["HighsHessian (lp_data/HighsHessian.h)"]
    end
    
    subgraph "Matrix Representation"
        COLWISE["Column-wise"] <--> FORMAT_COL["kHighsMatrixFormatColwise (1)"]
        ROWWISE["Row-wise"] <--> FORMAT_ROW["kHighsMatrixFormatRowwise (2)"]
    end
    
    subgraph "Execution & Results"
        RUN["Solve Model"] <--> HIGHS_RUN["Highs::run() (highs/Highs.cpp)"]
        STATUS["Solution Status"] <--> MODEL_STATUS["HighsModelStatus (highs/interfaces/highs_c_api.h)"]
        PRIMAL["Primal Solution"] <--> COL_VALUE["col_value (HighsSolution)"]
        DUAL["Dual Solution"] <--> COL_DUAL["col_dual (HighsSolution)"]
    end

    LP_DATA --- HIGHS_RUN
    INTEGRALITY --- HIGHS_RUN
    HESSIAN --- HIGHS_RUN
```
Sources: [highs/interfaces/highs_c_api.h:47-54](), [highs/interfaces/highs_c_api.cpp:12-21](), [examples/call_highs_from_c.c:68-83]()

## API Architecture

The `Highs` class is the core of the HiGHS API. The C API wraps this class, providing functions that create and manipulate `Highs` objects behind the scenes.

**Core C++ API Data Structures**
```mermaid
flowchart TD
    subgraph "Core Highs Class"
        HighsClass["Highs\n(Highs.h)"]
    end
    
    subgraph "Model Data"
        HighsLp["HighsLp\n(lp_data/HighsLp.h)"]
        HighsHessian["HighsHessian\n(lp_data/HighsHessian.h)"]
    end
    
    subgraph "Configuration & Solution"
        HighsOptions["HighsOptions\n(lp_data/HighsOptions.h)"]
        HighsSolution["HighsSolution\n(lp_data/HighsSolution.h)"]
        HighsBasis["HighsBasis\n(lp_data/HighsBasis.h)"]
    end
    
    HighsClass --> HighsLp
    HighsClass --> HighsHessian
    HighsClass --> HighsOptions
    HighsClass --> HighsSolution
    HighsClass --> HighsBasis
```
Sources: [highs/interfaces/highs_c_api.cpp:22-36](), [highs/interfaces/highs_c_api.cpp:89-92](), [check/TestIpm.cpp:17-25]()

## C++ API

The C++ API revolves around the `Highs` class. It is the native entry point for the solver and is used by the HiGHS executable and test suites.

### Core Workflow
The standard lifecycle involves creating an instance, loading a model (either via file or programmatically), and calling `run()`.

```cpp
Highs highs;
highs.readModel("model.mps"); // [check/TestIpm.cpp:19]()
highs.run();                  // [check/TestIpm.cpp:25]()
```

### Model Management
Models can be passed as structured objects or via individual component methods.
*   `passModel(HighsLp& lp)`: Pass a full LP structure. [check/TestIpm.cpp:22]()
*   `addRow(...)`: Add a single row to the existing model. [check/TestIpm.cpp:71]()
*   `getLp()`: Retrieve the current LP data structure. [check/TestIpm.cpp:20]()

Sources: [check/TestIpm.cpp:12-29](), [examples/call_highs_from_cpp.cpp:72-110]()

## C API

The C API is defined in `highs_c_api.h` and implemented in `highs_c_api.cpp`. It provides two primary modes of operation.

### Simple One-Call Interface
Designed for users who want to solve a problem with a single function call without managing solver instances. The implementation of these functions creates a temporary `Highs` instance, passes the model data, runs the solver, and marshals the results back to C-style pointers before cleaning up.

| Function | Purpose | Key Parameters |
| :--- | :--- | :--- |
| `Highs_lpCall` | Solve Linear Program | `num_col`, `num_row`, `a_start`, `a_index`, `a_value`, `col_value`, `col_dual` |
| `Highs_mipCall` | Solve Mixed-Integer Program | Same as LP + `integrality` array |
| `Highs_qpCall` | Solve Quadratic Program | Same as LP + `q_start`, `q_index`, `q_value` |

Sources: [highs/interfaces/highs_c_api.cpp:12-113](), [highs/interfaces/highs_c_api.h:13-16]()

### Advanced Instance Interface
Allows for incremental model building and fine-grained control.
1.  **Instance Creation**: `void* highs = Highs_create();` [highs/interfaces/highs_c_api.h:20]()
2.  **Configuration**: `Highs_setOptionValue(highs, ...)`
3.  **Solving**: `Highs_run(highs)`
4.  **Retrieval**: `Highs_getSolution(highs, ...)`
5.  **Cleanup**: `Highs_destroy(highs)`

Sources: [highs/interfaces/highs_c_api.h:18-22](), [check/TestCAPI.c:103-166]()

## Data Marshaling and Formats

### Matrix Representation
HiGHS uses a Compressed Sparse Column (CSC) or Compressed Sparse Row (CSR) format.
*   `a_start`: Array of length `num_col + 1` (for CSC) or `num_row + 1` (for CSR) containing the starting index of each vector in `a_index`/`a_value`. The last entry `a_start[num_col]` must equal the total number of nonzeros (`num_nz`). [examples/call_highs_from_c.c:38-41]()
*   `a_index`: Array of row indices (CSC) or column indices (CSR). [examples/call_highs_from_c.c:34]()
*   `a_value`: Array of nonzero coefficients. [examples/call_highs_from_c.c:36]()

### Integrality
For MIPs, the `integrality` array defines variable types using specific constants:
*   `kHighsVarTypeContinuous` (0)
*   `kHighsVarTypeInteger` (1)
*   `kHighsVarTypeSemiContinuous` (2)
*   `kHighsVarTypeSemiInteger` (3)
*   `kHighsVarTypeImplicitInteger` (4)

Sources: [highs/interfaces/highs_c_api.h:32-37](), [examples/call_highs_from_c.c:164-168]()

## Callback System

The C API supports user-defined callbacks to monitor progress or interrupt the solver. The `HighsCallbackDataOut` structure provides access to solver metrics during the run.

**Callback Data Flow**
```mermaid
sequenceDiagram
    participant Solver as "HiGHS Solver (C++)"
    participant Wrapper as "C API Wrapper"
    participant User as "User C Callback"
    
    Solver->>Wrapper: "HighsCallbackDataOut (C++ Struct)"
    Wrapper->>User: "userCallback(type, message, data_out, data_in, user_data)"
    Note over User: "Check objective_function_value"
    User->>Wrapper: "Set data_in->user_interrupt = 1"
    Wrapper->>Solver: "Interrupt request"
```
Sources: [check/TestCAPI.c:103-124](), [highs/interfaces/highs_c_api.h:99-109](), [check/TestCAPI.c:15-29]()

## Language Binding Patterns

The C API serves as the bridge for multiple languages. The following examples demonstrate how the API is marshaled across different environments.

### Fortran
The Fortran API uses `iso_c_binding` to map C pointers and types.
*   Arrays must be 0-indexed when passed to the C interface despite Fortran's 1-indexing. For example, `astart(1)` must be set to 0 to satisfy the C API's expectation of 0-based offsets. [examples/call_highs_from_fortran.f90:174-191]()
*   Uses `Highs_lpCall` for simple LP solving. [examples/call_highs_from_fortran.f90:213-216]()

### C#
The C# interface uses P/Invoke to call the C API.
*   `HighsModel` and `HighsLpSolver` classes wrap the native pointers. [examples/call_highs_from_csharp.cs:26-31]()
*   Supports QP solving via `passHessian` using `HessianFormat`. [examples/call_highs_from_csharp.cs:55-62]()

### Dynamic Loading
For applications requiring runtime binding, HiGHS provides a `HighsDynamicLibrary` utility to load the shared library and resolve symbols like `Highs_lpCall` dynamically. [highs/util/HighsDynamicLibrary.h:26-41]()

Sources: [examples/call_highs_from_fortran.f90:1-4](), [examples/call_highs_from_csharp.cs:1-6](), [highs/util/HighsDynamicLibrary.h:8-16]()

---

# Page: Python Interface

# Python Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/vcpkg.cmake](cmake/vcpkg.cmake)
- [docs/src/installation.md](docs/src/installation.md)
- [docs/src/interfaces/cpp/index.md](docs/src/interfaces/cpp/index.md)
- [docs/src/interfaces/other.md](docs/src/interfaces/other.md)
- [docs/src/interfaces/python/example-py.md](docs/src/interfaces/python/example-py.md)
- [docs/src/interfaces/python/index.md](docs/src/interfaces/python/index.md)
- [docs/src/interfaces/python/model-py.md](docs/src/interfaces/python/model-py.md)
- [examples/Docs.py](examples/Docs.py)
- [examples/branch-and-price.py](examples/branch-and-price.py)
- [examples/call_highs_from_python.py](examples/call_highs_from_python.py)
- [examples/call_highs_from_python_highspy.py](examples/call_highs_from_python_highspy.py)
- [examples/call_highs_from_python_mps.py](examples/call_highs_from_python_mps.py)
- [examples/callback_gap.py](examples/callback_gap.py)
- [examples/chip.py](examples/chip.py)
- [examples/chip0.py](examples/chip0.py)
- [examples/distillation.py](examples/distillation.py)
- [examples/knapsack.py](examples/knapsack.py)
- [examples/minimal.py](examples/minimal.py)
- [examples/multi_objective.py](examples/multi_objective.py)
- [examples/multiple_objective.py](examples/multiple_objective.py)
- [examples/network_flow.py](examples/network_flow.py)
- [examples/nqueens.py](examples/nqueens.py)
- [extern/HighsExtrasApi.h](extern/HighsExtrasApi.h)
- [highspy-extras/pyproject.toml](highspy-extras/pyproject.toml)
- [highspy-extras/tests/test_highspy_extras.py](highspy-extras/tests/test_highspy_extras.py)
- [highspy/CMakeLists.txt](highspy/CMakeLists.txt)
- [highspy/highs_bindings.cpp](highspy/highs_bindings.cpp)
- [highspy/highspy/__init__.py](highspy/highspy/__init__.py)
- [highspy/highspy/highs.py](highspy/highspy/highs.py)
- [highspy/tests/test_highspy.py](highspy/tests/test_highspy.py)
- [pyproject.toml](pyproject.toml)

</details>



The Python interface provides developers with access to the HiGHS optimization solver through the `highspy` package. This interface utilizes `pybind11` to create Python bindings around the core C++ HiGHS library, enabling users to define, solve, and analyze optimization problems using Pythonic syntax and NumPy integration.

## Architecture Overview

The Python interface acts as a bridge between the high-level Python environment and the performance-critical C++ engine.

### Data Flow and Binding Layer

```mermaid
graph TD
    subgraph "Python User Space"
        [USER_APP] --> [BUILDER_API]
        [NUMPY_DATA]
    end
    
    subgraph "highspy Package (Python/C++)"
        [BUILDER_API] --> [highs_py]
        [highs_py] --> [core_binary]
        [highs_bindings_cpp] -- "pybind11" --> [core_binary]
    end
    
    subgraph "HiGHS C++ Core"
        [core_binary] --> [Highs_h]
        [Highs_h] --> [HighsLp]
        [HighsLp] --> [SOLVER_ENGINES]
    end
    
    [NUMPY_DATA] -.-> [highs_bindings_cpp]

    style highs_py fill:none
    style core_binary fill:none
    style highs_bindings_cpp fill:none
    style Highs_h fill:none
```

**Sources:** [pyproject.toml:9-12](), [highspy/highs_bindings.cpp:1-13](), [highspy/highspy/highs.py:1-50]()

## Package Structure and Build System

The `highspy` package is built using `scikit-build-core`, which integrates the CMake build system into the Python packaging pipeline.

### Build Configuration

HiGHS uses `pyproject.toml` to define its build-time dependencies and package metadata.

| Feature | Specification | Source |
| :--- | :--- | :--- |
| **Build Backend** | `scikit-build-core.build` | [pyproject.toml:7]() |
| **Dependencies** | `numpy`, `pybind11`, `scikit-build-core` | [pyproject.toml:6]() |
| **Python Support** | `>=3.9` | [pyproject.toml:21]() |
| **CMake Defines** | `HIPO=ON`, `HIPO_PYTHON=ON` | [pyproject.toml:102-103]() |

### External Dependencies Extension
A separate package, `highspy-extras`, provides external dependencies like OpenBLAS for the HiPO interior point solver [highspy-extras/pyproject.toml:10-12](). It uses a custom `build_backend.py` to handle parent directory file access limitations in `scikit-build-core` [highspy-extras/pyproject.toml:1-7](). This extension is linked via the `HighsExtrasApi` which uses C linkage for symbol lookup while maintaining C++ types for ABI-compatible toolchains [extern/HighsExtrasApi.h:19-54]().

### File Layout

The package includes both the compiled extension and high-level Python wrappers:
*   `highspy/highspy/highs.py`: High-level builder API (e.g., `addVariable`, `addConstr`) [pyproject.toml:52]().
*   `highspy/highs_bindings.cpp`: The pybind11 source file that maps C++ classes like `Highs`, `HighsLp`, and `HighsModel` to Python [highspy/highs_bindings.cpp:1-20]().
*   `highspy/_core`: The compiled binary module generated by `python_add_library` in CMake [highspy/CMakeLists.txt:29]().

**Sources:** [pyproject.toml:1-63](), [highspy-extras/pyproject.toml:1-43](), [highspy/CMakeLists.txt:1-31](), [extern/HighsExtrasApi.h:42-72]()

## NumPy Integration and Data Handling

The interface is designed for efficiency by supporting NumPy arrays for bulk data transfer via `pybind11::array_t`.

### Binding Implementation
The binding layer uses template wrappers to handle data conversion between Python and C++:
*   `dense_array_t<T>`: A type alias for `py::array_t` with `py::array::c_style` and `py::array::forcecast` to ensure contiguous memory [highspy/highs_bindings.cpp:28-29]().
*   `make_readonly_ptr`: A wrapper that exposes `std::vector<T>` data to NumPy without copying data by using `py::cast(self)` to maintain ownership [highspy/highs_bindings.cpp:32-40]().
*   `make_setter_ptr`: A wrapper that copies data from NumPy arrays into `std::vector<T>` members, checking that input is a 1D array [highspy/highs_bindings.cpp:44-56]().

### Model Passing Methods
Users can pass models through structured objects or raw pointers:
*   `highs_passModel`: Passes a `HighsModel` object to `h->passModel(model)` [highspy/highs_bindings.cpp:58-60]().
*   `highs_passModelPointers`: Accepts individual NumPy arrays for costs, bounds, and sparse matrix components (`a_start`, `a_index`, `a_value`, `q_start`, etc.) [highspy/highs_bindings.cpp:62-109]().

**Sources:** [highspy/highs_bindings.cpp:25-109](), [examples/call_highs_from_python.py:41-53]()

## High-Level Builder API

In addition to the direct C++ mapping, `highspy` provides a high-level API for more natural model construction, found in `highspy.highs`.

### Linear Expressions
The interface supports Pythonic operator overloading for building constraints:
*   `highs_linear_expression`: Handles linear combinations of variables [highspy/tests/test_highspy.py:4]().
*   `qsum`: Utility for summing variables or expressions [highspy/tests/test_highspy.py:4]().

### Model Construction
*   `addVariable(lb, ub, obj)`: Adds a variable to the model and returns a variable object/index [highspy/tests/test_highspy.py:95-96]().
*   `addConstr(expression)`: Parses Python comparison expressions like `5 <= x0 + 2 * x1 <= 15` and adds them to the underlying `Highs` instance [highspy/tests/test_highspy.py:98-99]().
*   `minimize(expression)` / `maximize(expression)`: Sets the objective function and objective sense (`ObjSense.kMinimize` or `ObjSense.kMaximize`) [highspy/tests/test_highspy.py:49-50](), [examples/minimal.py:11]().

**Sources:** [highspy/tests/test_highspy.py:85-112](), [examples/minimal.py:1-11](), [examples/call_highs_from_python.py:44]()

## CI/CD and Distribution

HiGHS uses `cibuildwheel` to automate binary wheel creation across platforms [pyproject.toml:114]().

### Platform Support
*   **macOS**: Uses `delocate-wheel` to repair wheels and handles universal tags. It specifically ignores missing dependencies like `libunwind` [pyproject.toml:125-131]().
*   **Windows/Linux**: Supports `auto64` and `auto32` architectures [pyproject.toml:116]().

```mermaid
graph LR
    subgraph "CI Build Process"
        [Source_Code] --> [cibuildwheel_tool]
        [cibuildwheel_tool] --> [scikit_build_core]
        [scikit_build_core] --> [CMake_System]
        [CMake_System] --> [Pytest_Runner]
    end

    style cibuildwheel_tool fill:none
    style scikit_build_core fill:none
    style CMake_System fill:none
    style Pytest_Runner fill:none
```

**Sources:** [pyproject.toml:114-131](), [docs/src/installation.md:16-22]()

## Testing Infrastructure

The Python interface is validated using `pytest` and `unittest`.

*   **Test Suite**: Located in `highspy/tests/test_highspy.py` [pyproject.toml:111]().
*   **Coverage**: Tests include model building, solving basic LPs, quadratic programming (QP) via `HighsModel`, and basis manipulation [highspy/tests/test_highspy.py:38-183]().
*   **Callback Testing**: Demonstrates user-defined callbacks for solver progress monitoring, utilizing `highspy.cb` [examples/call_highs_from_python.py:7-8](), [examples/call_highs_from_python.py:238-245]().

**Sources:** [pyproject.toml:105-113](), [highspy/tests/test_highspy.py:9-37](), [examples/call_highs_from_python.py:236-245]()

---

# Page: Language Bindings

# Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/julia/build_tarballs.jl](.github/julia/build_tarballs.jl)
- [.github/workflows/build-nuget-package.yml](.github/workflows/build-nuget-package.yml)
- [.github/workflows/hipo-fetch.yml](.github/workflows/hipo-fetch.yml)
- [.github/workflows/hipo-vcpkg.yml](.github/workflows/hipo-vcpkg.yml)
- [.github/workflows/hipo.yml](.github/workflows/hipo.yml)
- [.github/workflows/julia-tests.yml](.github/workflows/julia-tests.yml)
- [.github/workflows/release-cpack.yml](.github/workflows/release-cpack.yml)
- [.github/workflows/test-fortran-macos.yml](.github/workflows/test-fortran-macos.yml)
- [.github/workflows/test-fortran-ubuntu.yml](.github/workflows/test-fortran-ubuntu.yml)
- [.github/workflows/test-nuget-macos.yml](.github/workflows/test-nuget-macos.yml)
- [.github/workflows/test-nuget-package.yml](.github/workflows/test-nuget-package.yml)
- [.github/workflows/test-nuget-ubuntu.yml](.github/workflows/test-nuget-ubuntu.yml)
- [.github/workflows/test-nuget-win.yml](.github/workflows/test-nuget-win.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [Version.txt](Version.txt)
- [check/TestCAPI.c](check/TestCAPI.c)
- [check/TestFortranAPI.f90](check/TestFortranAPI.f90)
- [check/TestIpm.cpp](check/TestIpm.cpp)
- [cmake/FindHipoDeps.cmake](cmake/FindHipoDeps.cmake)
- [cmake/README.md](cmake/README.md)
- [docs/src/interfaces/csharp.md](docs/src/interfaces/csharp.md)
- [examples/call_highs_from_c.c](examples/call_highs_from_c.c)
- [examples/call_highs_from_csharp.cs](examples/call_highs_from_csharp.cs)
- [examples/call_highs_from_fortran.f90](examples/call_highs_from_fortran.f90)
- [extern/CMakeLists.txt](extern/CMakeLists.txt)
- [highs/CMakeLists.txt](highs/CMakeLists.txt)
- [highs/HConfig.h.in](highs/HConfig.h.in)
- [highs/interfaces/highs_c_api.cpp](highs/interfaces/highs_c_api.cpp)
- [highs/interfaces/highs_c_api.h](highs/interfaces/highs_c_api.h)
- [highs/interfaces/highs_csharp_api.cs](highs/interfaces/highs_csharp_api.cs)
- [highs/interfaces/highs_fortran_api.f90](highs/interfaces/highs_fortran_api.f90)
- [highs/lp_data/HighsInfoDebug.cpp](highs/lp_data/HighsInfoDebug.cpp)
- [meson.build](meson.build)
- [nuget/README.md](nuget/README.md)

</details>



This page documents the language interfaces for HiGHS beyond the core C/C++ API and Python bindings. For information about the native C/C++ interface, see [C and C++ API](#4.1). For Python-specific bindings, see [Python Interface](#4.2).

The language bindings covered here include Fortran, C#, and Julia interfaces, which provide access to HiGHS optimization capabilities from additional programming environments. These bindings are built on top of the C API foundation and follow consistent patterns for model creation, solving, and data marshaling.

## Architecture Overview

The HiGHS language binding system follows a layered architecture where the C API serves as the foundation for higher-level language interfaces. This allows the core C++ engine to be maintained independently of the specific language wrappers.

### System Mapping: Native to Language Space

The following diagram maps the native code entities to their respective language binding representations.

```mermaid
graph TD
    subgraph "Native_Code_Space"
        HIGHS_CPP["Highs.cpp (C++ Class)"]
        C_API["highs_c_api.cpp (C Wrapper)"]
        C_HDR["highs_c_api.h (Prototypes)"]
    end
    
    subgraph "Language_Binding_Space"
        FORTRAN_MOD["highs_fortran_api.f90 (Module)"]
        CSHARP_CLS["highs_csharp_api.cs (HighsLpSolver)"]
        JULIA_BIN["build_tarballs.jl (BinaryBuilder)"]
    end
    
    subgraph "Interface_Functions"
        LP_CALL["Highs_lpCall"]
        MIP_CALL["Highs_mipCall"]
        QP_CALL["Highs_qpCall"]
    end

    HIGHS_CPP --> C_API
    C_API --> C_HDR
    C_HDR --> LP_CALL
    C_HDR --> MIP_CALL
    C_HDR --> QP_CALL

    LP_CALL -.-> FORTRAN_MOD
    MIP_CALL -.-> CSHARP_CLS
    QP_CALL -.-> JULIA_BIN
```

**Bridge: Native Code to Language Entities**

Sources: [README.md:51-54](), [highs/interfaces/highs_c_api.h:1-20](), [highs/interfaces/highs_fortran_api.f90:1-10](), [highs/interfaces/highs_csharp_api.cs:186-207]()

## Fortran Interface

The Fortran interface provides access to HiGHS functionality through the `highs_fortran_api` module. It utilizes the `iso_c_binding` intrinsic module to ensure binary compatibility with the C API symbols exported by the HiGHS library.

### Implementation and Data Flow

The Fortran API requires manual management of the HiGHS instance via a C pointer (`type(c_ptr)`). Data flow typically involves passing Fortran arrays (aliased as C pointers) into the underlying C functions.

```mermaid
sequenceDiagram
    participant F as "Fortran_Application"
    participant FAPI as "highs_fortran_api.f90"
    participant C as "HiGHS_C_API"
    
    F->>FAPI: "Highs_create()"
    FAPI->>C: "Highs_create()"
    C-->>F: "returns_type(c_ptr)"
    
    F->>FAPI: "Highs_passLp(highs, ...)"
    FAPI->>C: "Highs_passLp(highs, ...)"
    
    F->>FAPI: "Highs_run(highs)"
    FAPI->>C: "Highs_run(highs)"
    
    F->>FAPI: "Highs_destroy(highs)"
    FAPI->>C: "Highs_destroy(highs)"
```

**Fortran API Call Sequence**

Sources: [highs/interfaces/highs_fortran_api.f90:1-15](), [.github/workflows/test-fortran-macos.yml:42-47]()

### Matrix Format Handling

A critical technical detail for Fortran users is the handling of matrix indexing. While Fortran arrays are traditionally 1-based, the HiGHS C API expects 0-based indices. The Fortran interface is a direct bind to the C API, meaning no automatic index conversion is performed. Users must supply vectors that are 0-based to be compatible with the C engine.

| Array | Requirement | Description |
|-------|-------------|-------------|
| `a_start` | `a_start(1) = 0` | The first entry must be 0, regardless of Fortran 1-based indexing. |
| `a_index` | `[0, num_row-1]` | Row indices must be in the 0-based interval. |

Sources: [highs/interfaces/highs_fortran_api.f90:12-25](), [examples/call_highs_from_c.c:83-86]()

### Build and Test
The Fortran interface is enabled in CMake via the `-DFORTRAN=ON` flag [[.github/workflows/test-fortran-macos.yml:35-35]](). Automated testing is performed on Ubuntu and macOS using GFortran [[.github/workflows/test-fortran-ubuntu.yml:16-38]](), [[.github/workflows/test-fortran-macos.yml:20-35]]().

## C# Interface

The C# interface provides .NET integration through P/Invoke (Platform Invocation Services) declarations. It is designed to allow .NET developers to interact with HiGHS using familiar object-oriented patterns while delegating the heavy lifting to the native library.

### Key Classes and P/Invoke

The C# wrapper defines several classes to mirror the HiGHS data structures:
- `HighsModel`: Encapsulates LP/MIP model data including costs, bounds, and the constraint matrix [[highs/interfaces/highs_csharp_api.cs:77-113]]().
- `HighsLpSolver`: The primary interface class that manages the native `IntPtr highs` instance [[highs/interfaces/highs_csharp_api.cs:180-185]]().
- `HighsSolution`: Holds primal and dual solution vectors [[highs/interfaces/highs_csharp_api.cs:138-160]]().

### Implementation Detail: Native Library Loading
The C# interface uses `[DllImport("highs")]` to link against the native shared library [[highs/interfaces/highs_csharp_api.cs:186-189]](). This requires the `highs.dll` (Windows), `libhighs.so` (Linux), or `libhighs.dylib` (macOS) to be present in the application's runtime path.

### NuGet Distribution
The C# bindings are distributed via the `Highs.Native` NuGet package [[README.md:15-16]](). The build process for this package involves collecting native runtimes for multiple platforms into a single package structure:

```mermaid
graph LR
    subgraph "NuGet_Package_Structure"
        ROOT["Highs.Native.nupkg"]
        RT["runtimes/"]
    end
    
    subgraph "Platform_Binaries"
        WIN["win-x64/native/highs.dll"]
        WIN32["win-x86/native/highs.dll"]
        LINUX["linux-x64/native/libhighs.so"]
        LINUX_ARM["linux-arm64/native/libhighs.so"]
        MAC["macos-x64/native/libhighs.dylib"]
        MAC_ARM["macos-arm64/native/libhighs.dylib"]
    end
    
    RT --> WIN
    RT --> WIN32
    RT --> LINUX
    RT --> LINUX_ARM
    RT --> MAC
    RT --> MAC_ARM
    ROOT --> RT
```

**Highs.Native NuGet Runtime Distribution**

Sources: [.github/workflows/build-nuget-package.yml:25-144](), [.github/workflows/build-nuget-package.yml:206-214]()

The package is bundled using `dotnet pack` and supports .NET 6.0 and .NET 8.0 [[.github/workflows/test-nuget-package.yml:34-40]](), [[.github/workflows/test-nuget-package.yml:169-175]]().

## Julia Interface

HiGHS is integrated into the Julia ecosystem primarily through the binary distribution mechanism provided by `BinaryBuilder.jl` and `Yggdrasil`.

### BinaryBuilder and JLLs
The Julia distribution uses a `build_tarballs.jl` script to compile HiGHS for all supported Julia platforms [[.github/julia/build_tarballs.jl:1-81]](). This process generates "JLL" packages (e.g., `HiGHS_jll`) which contain the precompiled native binaries.

**Julia Build Configuration:**
- **Compiler**: Uses GCC 11 by default [[.github/julia/build_tarballs.jl:78-78]]().
- **Dependencies**: Links against `OpenBLAS`, `Zlib`, and `CompilerSupportLibraries` [[.github/julia/build_tarballs.jl:62-67]]().
- **HiPO Support**: Built with `HIPO=ON` to include the interior point solver [[.github/julia/build_tarballs.jl:37-37]]().
- **Shared Libraries**: Built with `-DBUILD_SHARED_LIBS=ON` [[.github/julia/build_tarballs.jl:35-35]]().

### Cross-Platform Support
The Julia binary distribution covers a wide range of architectures including Linux (x64, ARM, PowerPC), macOS (Intel, Apple Silicon), and Windows [[.github/julia/build_tarballs.jl:59-61]]().

Sources: [[.github/julia/build_tarballs.jl:54-57]](), [[.github/workflows/julia-tests.yml:1-10]]()

## Distribution Summary

The following table summarizes the distribution methods and key build requirements for each language binding.

| Language | Distribution Method | Key Artifacts | Build Flags |
|----------|---------------------|---------------|-------------|
| **Fortran** | Source / CMake | `highs_fortran_api.f90` | `-DFORTRAN=ON` |
| **C#** | NuGet | `Highs.Native` | `-DCSHARP=ON -DBUILD_DOTNET=ON` |
| **Julia** | BinaryBuilder | `HiGHS_jll` | `-DHIPO=ON -DBUILD_SHARED_LIBS=ON` |

Sources: [.github/workflows/build-nuget-package.yml:36-36](), [.github/workflows/test-fortran-macos.yml:35-35](), [.github/julia/build_tarballs.jl:31-38]()

---

# Page: Callback System

# Callback System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [check/TestCallbacks.cpp](check/TestCallbacks.cpp)
- [docs/src/callbacks.md](docs/src/callbacks.md)
- [highs/lp_data/HighsCallback.cpp](highs/lp_data/HighsCallback.cpp)
- [highs/lp_data/HighsCallback.h](highs/lp_data/HighsCallback.h)
- [highs/lp_data/HighsCallbackStruct.h](highs/lp_data/HighsCallbackStruct.h)
- [highspy/highs_bindings.cpp](highspy/highs_bindings.cpp)
- [highspy/highspy/highs.py](highspy/highspy/highs.py)
- [highspy/tests/test_highspy.py](highspy/tests/test_highspy.py)

</details>



The HiGHS callback system enables user applications to monitor solver progress, interrupt execution, and provide custom solutions during optimization. This system provides real-time access to solver state and allows users to implement custom termination criteria, solution heuristics, and progress monitoring.

For information about the core solver interface, see [The Highs Class](2.1). For details on options configuration, see [Options and Configuration System](2.3).

## Callback Architecture Overview

The callback system is built around user-defined functions that are invoked at specific points during the optimization process. The system supports both C++ lambda functions (`std::function`) and C-style function pointers.

### Core Callback Flow

```mermaid
graph TD
    subgraph "User Application Space"
        USER_FUNC["User Callback Function"]
        USER_DATA["void* user_callback_data"]
    end
    
    subgraph "Highs Entity Space"
        HIGHS_CLASS["class Highs"]
        CB_MANAGER["struct HighsCallback"]
        SET_CB["Highs::setCallback()"]
        START_CB["Highs::startCallback()"]
    end
    
    subgraph "Solver Algorithms"
        SIMPLEX["HEkk Simplex"]
        IPM["IPX/HiPO IPM"]
        MIP["HighsMipSolver"]
    end
    
    subgraph "Data Transfer Objects"
        CB_OUT["struct HighsCallbackOutput"]
        CB_IN["struct HighsCallbackInput"]
    end
    
    USER_FUNC --> SET_CB
    USER_DATA --> SET_CB
    SET_CB --> CB_MANAGER
    
    START_CB --> CB_MANAGER
    
    SIMPLEX -- "callbackAction()" --> CB_MANAGER
    IPM -- "callbackAction()" --> CB_MANAGER
    MIP -- "callbackAction()" --> CB_MANAGER
    
    CB_MANAGER -- "Populate" --> CB_OUT
    CB_OUT --> USER_FUNC
    USER_FUNC -- "Modify" --> CB_IN
    CB_IN -- "Return Action" --> CB_MANAGER
    CB_MANAGER -- "Interrupt/Solution" --> MIP
```

Sources: [highs/lp_data/HighsCallback.h:83-103](), [highs/lp_data/HighsCallback.cpp:77-94](), [check/TestCallbacks.cpp:43-169]()

### Code Entity Mapping

| System Name | Code Entity | File |
|:---|:---|:---|
| Callback Manager | `HighsCallback` | [highs/lp_data/HighsCallback.h:83-103]() |
| Output Data | `HighsCallbackOutput` | [highs/lp_data/HighsCallback.h:36-60]() |
| Input Data | `HighsCallbackInput` | [highs/lp_data/HighsCallback.h:62-77]() |
| C API Output | `HighsCallbackDataOut` | [highs/lp_data/HighsCallbackStruct.h:24-48]() |
| C API Input | `HighsCallbackDataIn` | [highs/lp_data/HighsCallbackStruct.h:53-59]() |

Sources: [highs/lp_data/HighsCallback.h:1-104](), [highs/lp_data/HighsCallbackStruct.h:1-71]()

## Callback Function Signatures

### C++ Interface
The C++ interface uses `std::function` to allow for lambdas with captures or standard functions.

```cpp
using HighsCallbackFunctionType =
    std::function<void(int callback_type, 
                       const std::string& message, 
                       const HighsCallbackOutput* data_out,
                       HighsCallbackInput* data_in, 
                       void* user_callback_data)>;
```
Sources: [highs/lp_data/HighsCallback.h:79-81]()

### C API Interface
The C API uses a standard function pointer with POD structs.

```cpp
typedef void (*HighsCCallbackType)(int callback_type, 
                                   const char* message,
                                   const HighsCallbackDataOut* data_out,
                                   HighsCallbackDataIn* data_in, 
                                   void* user_callback_data);
```
Sources: [highs/lp_data/HighsCallbackStruct.h:62-64]()

## Callback Types and Usage

HiGHS defines specific points where callbacks can be triggered, controlled by the `HighsCallbackType` enum.

| Callback Type | Logic Point | Use Case |
|:---|:---|:---|
| `kCallbackLogging` | `highsLogUser` / `highsLogDev` | Custom log redirection |
| `kCallbackSimplexInterrupt` | Every Simplex iteration | Iteration limits, custom UI |
| `kCallbackIpmInterrupt` | Every IPM iteration | Progress monitoring |
| `kCallbackMipSolution` | Feasible solution found | Solution logging |
| `kCallbackMipImprovingSolution` | New incumbent found | Heuristic triggers |
| `kCallbackMipInterrupt` | Node limit/Time check | Custom termination |
| `kCallbackMipUserSolution` | Root node / Dive setup | Injecting external solutions |
| `kCallbackMipGetCutPool` | Post-root cut generation | Cut analysis |

Sources: [docs/src/callbacks.md:68-150](), [highs/lp_data/HighsCallback.cpp:86-91]()

## Data Structures

### HighsCallbackOutput
Provides read-only solver state. The C++ struct is converted to the C-style `HighsCallbackDataOut` for language bindings via overloaded operators.

| Field | Type | Description |
|:---|:---|:---|
| `running_time` | `double` | Total wall clock time |
| `simplex_iteration_count` | `HighsInt` | Iterations for Simplex |
| `mip_node_count` | `int64_t` | Nodes explored in B&B |
| `mip_primal_bound` | `double` | Current upper bound (Min) |
| `mip_dual_bound` | `double` | Current lower bound (Min) |
| `mip_solution` | `vector<double>` | Primal values for MIP solutions |
| `cutpool_start` | `vector<HighsInt>` | Start indices for cut pool matrix |

Sources: [highs/lp_data/HighsCallback.h:36-60](), [highs/lp_data/HighsCallback.cpp:99-140]()

### HighsCallbackInput
Allows the user to send signals back to the solver.

- `user_interrupt`: If set to `true`, the solver terminates. In simplex and IPM, this returns `HighsStatus::kInterrupt`. [highs/lp_data/HighsCallback.cpp:83-83](), [check/TestCallbacks.cpp:145-168]()
- `user_has_solution`: Indicates that the user has provided a primal solution in `user_solution`. [highs/lp_data/HighsCallback.cpp:52-52]()
- `setSolution()`: Utility methods to safely populate the solution buffer for the MIP solver. [highs/lp_data/HighsCallback.cpp:164-180]()

Sources: [highs/lp_data/HighsCallback.h:62-77](), [highs/lp_data/HighsCallback.cpp:42-53]()

## Python Bindings and GIL Management

The Python interface `highspy` wraps these structures using `pybind11`.

### Threading and Interrupts
The Python `Highs` class provides specialized methods for handling asynchronous interruptions, such as `KeyboardInterrupt`, by running the solver in a separate thread and managing a termination signal.

```mermaid
sequenceDiagram
    participant P as Python Main Thread
    participant T as Solver Thread (C++)
    participant H as Highs Instance
    P->>H: startSolve()
    H->>T: super().run() (Releases GIL)
    Note over P: Waiting for signal or join
    P->>H: cancelSolve() (User Ctrl-C)
    H->>T: __solver_should_stop = True
    T->>H: callbackAction(kCallbackMipInterrupt)
    H-->>T: user_interrupt = True
    T->>P: joinSolve() returns HighsStatus
```

Sources: [highspy/highspy/highs.py:135-182](), [highspy/highs_bindings.cpp:2-15]()

### Memory and Data Passing
Python callbacks receive data as `HighsCallbackOutput` and `HighsCallbackInput` objects. Vectors like `mip_solution` are exposed to Python via `pybind11` as NumPy-compatible views or copies depending on the access pattern.

Sources: [highspy/highs_bindings.cpp:32-56](), [highspy/highspy/highs.py:101-102]()

## Implementation Details

### Callback Activation
Callbacks must be explicitly enabled using `startCallback(type)`. This populates the `active` bitset in the `HighsCallback` class.

```cpp
bool HighsCallback::callbackActive(const int callback_type) {
  if (!this->user_callback) return false;
  const bool callback_type_ok =
      callback_type >= kCallbackMin && callback_type <= kCallbackMax;
  assert(callback_type_ok);
  if (!callback_type_ok) return false;
  if (!this->active[callback_type]) return false;
  return true;
}
```
Sources: [highs/lp_data/HighsCallback.cpp:63-75]()

### Logging Integration
The logging system uses `kCallbackLogging` to redirect HiGHS output. The `log_type` (e.g., `kInfo`, `kWarning`, `kError`) is passed within the `HighsCallbackOutput` structure, and the text message is passed as a `const char*`.

Sources: [docs/src/callbacks.md:68-77](), [highs/lp_data/HighsCallback.cpp:22-22](), [check/TestCallbacks.cpp:44-47]()

### External MIP Solutions
Users can inject solutions via `kCallbackMipUserSolution`. HiGHS provides different origins for these queries via the `ExternalMipSolutionQueryOrigin` enum, allowing the user to distinguish between calls made after setup, before a dive, or at various root node evaluation stages.

Sources: [highs/lp_data/HighsCallback.h:23-31](), [docs/src/callbacks.md:130-141](), [highs/lp_data/HighsCallback.cpp:38-40]()

---

# Page: Build System and Development

# Build System and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/julia/build_tarballs.jl](.github/julia/build_tarballs.jl)
- [.github/workflows/build-bazel.yml](.github/workflows/build-bazel.yml)
- [.github/workflows/hipo-fetch.yml](.github/workflows/hipo-fetch.yml)
- [.github/workflows/hipo-vcpkg.yml](.github/workflows/hipo-vcpkg.yml)
- [.github/workflows/hipo.yml](.github/workflows/hipo.yml)
- [.github/workflows/julia-tests.yml](.github/workflows/julia-tests.yml)
- [.github/workflows/release-cpack.yml](.github/workflows/release-cpack.yml)
- [.gitignore](.gitignore)
- [BUILD.bazel](BUILD.bazel)
- [CMakeLists.txt](CMakeLists.txt)
- [app/CMakeLists.txt](app/CMakeLists.txt)
- [app/highs_webdemo_shell.html](app/highs_webdemo_shell.html)
- [build_webdemo.sh](build_webdemo.sh)
- [check/CMakeLists.txt](check/CMakeLists.txt)
- [cmake/FindHipoDeps.cmake](cmake/FindHipoDeps.cmake)
- [cmake/cpp-highs.cmake](cmake/cpp-highs.cmake)
- [cmake/sources.cmake](cmake/sources.cmake)
- [extern/CMakeLists.txt](extern/CMakeLists.txt)
- [highs/CMakeLists.txt](highs/CMakeLists.txt)
- [highs/HConfig.h.in](highs/HConfig.h.in)
- [highs/meson.build](highs/meson.build)

</details>



This document describes the HiGHS build system and development infrastructure. The build system is primarily based on CMake and supports comprehensive CI/CD pipelines, automated testing, and multi-platform package distribution. This guide covers CMake configuration, continuous integration workflows, and package generation for developers and contributors.

## Development Environment Overview

HiGHS uses CMake (version 3.15 to 3.27) as its build system generator with extensive CI/CD automation. The development infrastructure supports cross-platform building, automated testing, and package distribution through GitHub Actions workflows.

### Development Infrastructure Overview

```mermaid
flowchart TD
    subgraph "Development Workflow"
        SourceCode["Source Code\n(C++, CUDA, Fortran)"]
        GitCommit["Git Commit/PR"]
        CITrigger["CI/CD Trigger"]
    end
    
    subgraph "Build Configuration"
        RootCMakeLists["CMakeLists.txt\n(Root configuration)"]
        HighsCMakeLists["highs/CMakeLists.txt\n(Library targets)"]
        AppCMakeLists["app/CMakeLists.txt\n(highs-bin executable)"]
        CheckCMakeLists["check/CMakeLists.txt\n(unit_tests, capi_unit_tests)"]
        CppHighsCmake["cmake/cpp-highs.cmake\n(Installation config)"]
    end
    
    subgraph "CI/CD Workflows"
        HipoFetch["hipo-fetch.yml"]
        HipoWorkflow["hipo.yml"]
        JuliaTests["julia-tests.yml"]
        ReleaseCPack["release-cpack.yml"]
    end
    
    subgraph "Build Artifacts"
        LibTarget["highs library target"]
        BinTarget["highs-bin executable"]
        TestTargets["unit_tests, capi_unit_tests, fortrantest"]
        CudaTarget["cudalin (if CUPDLP_GPU=ON)"]
    end
    
    GitCommit --> CITrigger
    CITrigger --> HipoFetch
    CITrigger --> HipoWorkflow
    CITrigger --> JuliaTests
    
    RootCMakeLists --> HighsCMakeLists
    RootCMakeLists --> AppCMakeLists
    RootCMakeLists --> CheckCMakeLists
    
    HighsCMakeLists --> LibTarget
    AppCMakeLists --> BinTarget
    CheckCMakeLists --> TestTargets
    LibTarget --> CudaTarget
```

Sources: [CMakeLists.txt:1-26](), [app/CMakeLists.txt:1-32](), [check/CMakeLists.txt:1-155](), [cmake/cpp-highs.cmake:1-64]()

## Prerequisites

To build HiGHS from source, you need:

- **CMake 3.15 to 3.27**: Required minimum version [CMakeLists.txt:7-7]().
- **C++11 compliant compiler**: Set as the project standard [CMakeLists.txt:32-34]().
- **Git**: Used for versioning and githash identification [CMakeLists.txt:44-58]().
- **CUDA Toolkit**: Required if building with GPU acceleration (`CUPDLP_GPU=ON`) [CMakeLists.txt:209-214]().

## CMake Configuration

HiGHS supports two build modes, controlled by the `FAST_BUILD` option. By default, it uses modern target-based CMake patterns.

### Build Mode Architecture

```mermaid
flowchart TD
    BuildConfig["FAST_BUILD option\n(CMakeLists.txt:42)"]
    
    subgraph "Standard Build (FAST_BUILD=OFF)"
        StdPath["Legacy Build Logic"]
        LibhighsTarget["libhighs target"]
        HiGHSExe["highs executable"]
    end
    
    subgraph "Fast Build (FAST_BUILD=ON)"
        FastPath["Modern Build Logic"]
        HiGHSTarget["highs target"]
        HiGHSBinExe["highs-bin executable"]
        CppHighsInclude["cpp-highs.cmake"]
    end
    
    BuildConfig -->|OFF| StdPath
    BuildConfig -->|ON| FastPath
    
    StdPath --> LibhighsTarget
    StdPath --> HiGHSExe
    
    FastPath --> HiGHSTarget
    FastPath --> HiGHSBinExe
    FastPath --> CppHighsInclude
```

Sources: [CMakeLists.txt:42-42](), [app/CMakeLists.txt:1-124](), [cmake/cpp-highs.cmake:1-7]()

### Core Build Options

| Option | Default | Description |
|--------|---------|-------------|
| `BUILD_CXX` | ON | Build C++ library [CMakeLists.txt:77-77]() |
| `BUILD_CXX_EXE` | ON | Build C++ executable [CMakeLists.txt:80-80]() |
| `BUILD_TESTING` | ON | Build test suite [CMakeLists.txt:83-83]() |
| `FORTRAN` | OFF | Build Fortran interface [CMakeLists.txt:94-94]() |
| `CSHARP` | OFF | Build C# interface [CMakeLists.txt:96-96]() |
| `CUPDLP_GPU` | OFF | Build PDLP with GPU support [CMakeLists.txt:150-150]() |
| `HIPO` | OFF | Build HiPO interior point solver [CMakeLists.txt:103-103]() |
| `BUILD_OPENBLAS` | OFF | Fetch and build OpenBLAS for HiPO [CMakeLists.txt:173-173]() |

For details on CMake variables, target organization, and HiPO dependency management, see [CMake Configuration](#5.1).

## CI/CD Pipelines

HiGHS uses GitHub Actions for comprehensive continuous integration across Linux, macOS, and Windows. The pipelines validate builds using multiple compilers and configurations, including ARM and 32-bit targets.

### Quality Control and Testing
The CI system runs:
- **Unit Tests**: Using the Catch2 framework to test core logic [check/CMakeLists.txt:19-21]().
- **C API Tests**: Validating the stable C interface via `TestCAPI.c` [check/CMakeLists.txt:155-163]().
- **HiPO Validation**: Specialized workflows for the interior point solver using OpenBLAS [hipo-fetch.yml:33-49]().
- **Julia Integration**: Automated testing of Julia bindings and binary artifacts [.github/workflows/julia-tests.yml:1-124]().

For details on continuous integration workflows, automated testing across platforms, and release processes, see [CI/CD Pipelines](#5.2).

## Package Distribution

HiGHS is distributed through several platform-specific package managers and formats.

### Distribution Channels
- **CPack Releases**: Automated generation of `.tar.gz` and `.zip` artifacts for Linux, Windows, and macOS [.github/workflows/release-cpack.yml:26-101]().
- **Julia**: Binary artifacts are built using `BinaryBuilder.jl` and distributed via `Yggdrasil` [.github/julia/build_tarballs.jl:69-80]().
- **NuGet**: Support for C# users via the `CSHARP` option [CMakeLists.txt:96-97]().
- **Python**: Support for Python wheel distribution via `cibuildwheel` (managed via `pyproject.toml`).
- **Bazel**: Alternative build support via `BUILD.bazel` for integration into Bazel-based monorepos [BUILD.bazel:52-131]().
- **Meson**: Alternative build support via `meson.build` [highs/meson.build:1-10]().

For details on NuGet packages, Python wheels, Bazel support, and distribution across package managers, see [Package Distribution](#5.3).

## Development Workflow

1. **Out-of-source builds**: Required; the system prevents building in the source directory [CMakeLists.txt:36-41]().
2. **Compiler Preference**: The build system prioritizes Clang and Intel compilers over GCC [CMakeLists.txt:9-16]().
3. **Testing**: New features should include tests added to `TEST_SOURCES` in `check/CMakeLists.txt` [check/CMakeLists.txt:30-86]().
4. **Versioning**: Version information is derived from Git tags or the root configuration [CMakeLists.txt:23-26]().

Sources: [CMakeLists.txt:1-221](), [check/CMakeLists.txt:1-190](), [.github/workflows/hipo-fetch.yml:1-50](), [BUILD.bazel:1-255]()

---

# Page: CMake Configuration

# CMake Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.envrc](.envrc)
- [.github/julia/build_tarballs.jl](.github/julia/build_tarballs.jl)
- [.github/workflows/build-bazel.yml](.github/workflows/build-bazel.yml)
- [.github/workflows/hipo-fetch.yml](.github/workflows/hipo-fetch.yml)
- [.github/workflows/hipo-vcpkg.yml](.github/workflows/hipo-vcpkg.yml)
- [.github/workflows/hipo.yml](.github/workflows/hipo.yml)
- [.github/workflows/julia-tests.yml](.github/workflows/julia-tests.yml)
- [.github/workflows/release-cpack.yml](.github/workflows/release-cpack.yml)
- [.gitignore](.gitignore)
- [BUILD.bazel](BUILD.bazel)
- [CMakeLists.txt](CMakeLists.txt)
- [MODULE.bazel](MODULE.bazel)
- [app/CMakeLists.txt](app/CMakeLists.txt)
- [app/highs_webdemo_shell.html](app/highs_webdemo_shell.html)
- [build_webdemo.sh](build_webdemo.sh)
- [check/CMakeLists.txt](check/CMakeLists.txt)
- [cmake/FindHipoDeps.cmake](cmake/FindHipoDeps.cmake)
- [cmake/cpp-highs.cmake](cmake/cpp-highs.cmake)
- [cmake/sources.cmake](cmake/sources.cmake)
- [extern/CMakeLists.txt](extern/CMakeLists.txt)
- [flake.lock](flake.lock)
- [flake.nix](flake.nix)
- [highs/CMakeLists.txt](highs/CMakeLists.txt)
- [highs/HConfig.h.bazel.in](highs/HConfig.h.bazel.in)
- [highs/HConfig.h.in](highs/HConfig.h.in)
- [highs/HConfig.h.meson.in](highs/HConfig.h.meson.in)
- [highs/meson.build](highs/meson.build)

</details>



This document covers the CMake build system configuration for HiGHS, including build options, targets, cross-platform building, and dependency management. The CMake system orchestrates compilation of the core library, executable, tests, and language bindings across multiple platforms.

For information about continuous integration workflows, see [CI/CD Pipelines](5.2). For package creation and distribution, see [Package Distribution](5.3).

## Project Structure and Build Targets

The HiGHS CMake configuration follows a modular structure with the root `CMakeLists.txt` coordinating multiple subdirectories and build modes. It requires CMake 3.15 or higher [CMakeLists.txt:7-8]().

### CMake File Organization

The following diagram maps the CMake configuration files to their respective roles in the build process.

```mermaid
graph TD
    ROOT["CMakeLists.txt<br/>(Root Configuration)"]
    CPP_HIGHS["cmake/cpp-highs.cmake<br/>(C++ Library Build)"]
    HIGHS_DIR["highs/CMakeLists.txt<br/>(Core Library Sources)"]
    APP_DIR["app/CMakeLists.txt<br/>(Executable Build)"]
    CHECK_DIR["check/CMakeLists.txt<br/>(Testing Configuration)"]
    SOURCES["cmake/sources.cmake<br/>(Source File Lists)"]
    HIPO_DEPS["cmake/FindHipoDeps.cmake<br/>(HiPO Dependencies)"]
    
    ROOT --> CPP_HIGHS
    ROOT --> HIPO_DEPS
    CPP_HIGHS --> HIGHS_DIR
    HIGHS_DIR --> SOURCES
    ROOT --> APP_DIR
    ROOT --> CHECK_DIR
```

**Sources:** [CMakeLists.txt:1-26](), [cmake/cpp-highs.cmake:1-7](), [highs/CMakeLists.txt:6-9](), [app/CMakeLists.txt:1-2](), [check/CMakeLists.txt:1-2](), [cmake/FindHipoDeps.cmake:1-4]()

### Build Targets and Dependencies

The build system creates multiple targets depending on configuration options. The primary library target is named `highs` (or `libhighs` in the legacy non-`FAST_BUILD` mode) [highs/CMakeLists.txt:23](), [highs/CMakeLists.txt:145]().

```mermaid
graph TD
    subgraph "Core Components"
        HIGHS_LIB["highs<br/>(Core Library)"]
        HIGHS_BIN["highs-bin<br/>(Executable)"]
    end

    subgraph "Solver Modules"
        CUPDLP["cupdlp_sources<br/>(PDLP Solver)"]
        IPX["ipx_sources<br/>(Interior Point)"]
        BASICLU["basiclu_sources<br/>(LU Factorization)"]
        HIPO["hipo_sources<br/>(HiPO Solver)"]
    end

    subgraph "Testing Targets"
        UNIT_TESTS["unit_tests<br/>(Catch2)"]
        CAPI_TESTS["capi_unit_tests<br/>(C API)"]
        FORTRAN_TEST["fortrantest<br/>(Fortran)"]
    end

    HIGHS_LIB --- CUPDLP
    HIGHS_LIB --- IPX
    HIGHS_LIB --- BASICLU
    HIGHS_LIB --- HIPO
    
    HIGHS_BIN --> HIGHS_LIB
    UNIT_TESTS --> HIGHS_LIB
    CAPI_TESTS --> HIGHS_LIB
    FORTRAN_TEST --> HIGHS_LIB
```

**Sources:** [highs/CMakeLists.txt:7-9](), [app/CMakeLists.txt:13-32](), [check/CMakeLists.txt:5-10](), [check/CMakeLists.txt:109-120](), [check/CMakeLists.txt:155-161]()

## Build Configuration Options

The CMake system provides extensive configuration through build options that control features, languages, and build modes.

### Primary Build Options

| Option | Default | Purpose |
|--------|---------|---------|
| `FAST_BUILD` | ON | Modern CMake approach using `target_*` commands [CMakeLists.txt:42]() |
| `BUILD_CXX` | ON | Build the core C++ library [CMakeLists.txt:77]() |
| `BUILD_CXX_EXE` | ON | Build the `highs` command-line executable [CMakeLists.txt:80]() |
| `BUILD_TESTING` | ON | Build the test suite [CMakeLists.txt:83]() |
| `FORTRAN` | OFF | Build the Fortran interface [CMakeLists.txt:94]() |
| `CSHARP` | OFF | Build the C# interface [CMakeLists.txt:96]() |
| `HIPO` | OFF | Build the HiPO interior point solver [CMakeLists.txt:103]() |
| `CUPDLP_GPU` | OFF | Build the PDLP solver with GPU support [CMakeLists.txt:150]() |
| `ZLIB` | ON | Enable ZLIB support for compressed file I/O [CMakeLists.txt:132]() |
| `BUILD_STATIC_EXE` | OFF | Build a statically linked executable [CMakeLists.txt:87]() |

**Sources:** [CMakeLists.txt:42-150]()

### HiPO and Dependency Management

The HiPO solver requires external linear algebra libraries. The build system can fetch and build `OpenBLAS` automatically if requested [cmake/FindHipoDeps.cmake:4-5]().

- **`BUILD_OPENBLAS`**: When ON, uses `FetchContent` to download and build a minimal version of OpenBLAS [cmake/FindHipoDeps.cmake:84-170]().
- **Architecture Tuning**: The system detects processor types to apply specific configuration flags. For example, it detects 32-bit vs 64-bit targets [cmake/FindHipoDeps.cmake:118-120]() and disables AVX512 on Skylake processors to avoid register spills [cmake/FindHipoDeps.cmake:130-144]().
- **`NO_AVX512`**: Option to manually disable AVX512 instructions [CMakeLists.txt:175]().
- **`BLAS_ROOT`**: Allows users to specify a path to an existing BLAS installation [cmake/FindHipoDeps.cmake:11]().

**Sources:** [cmake/FindHipoDeps.cmake:73-170](), [CMakeLists.txt:173-183]()

## Cross-Platform Support

### Compiler Detection
The configuration prioritizes `clang` and `intel` compilers over `gcc` on Unix-like systems [CMakeLists.txt:12-16](). For Intel LLVM compilers (`IntelLLVM`), it specifically requires the `IntelSYCL` package [CMakeLists.txt:61-70]().

### Platform-Specific Settings
- **Windows (MSVC)**: Uses `version.rc` for resource metadata [highs/CMakeLists.txt:11-15](). If `CUPDLP_GPU` is active, it enables shared libraries and requires the `CUDAToolkit` [CMakeLists.txt:195-214]().
- **macOS**: Configures `INSTALL_RPATH` to `@loader_path` for portable shared libraries [highs/CMakeLists.txt:65-66](). It also defaults `BUILD_OPENBLAS` to `OFF` as it prefers Apple's Accelerate framework [cmake/FindHipoDeps.cmake:6-9]().
- **Emscripten**: Supports building for the web with `EMSCRIPTEN_HTML` which generates `.html` output and uses a specific web demo shell [app/CMakeLists.txt:127-130]().

**Sources:** [CMakeLists.txt:12-16](), [CMakeLists.txt:61-70](), [highs/CMakeLists.txt:11-18](), [highs/CMakeLists.txt:65-69](), [app/CMakeLists.txt:127-130](), [cmake/FindHipoDeps.cmake:6-9]()

## Testing and Validation

The testing infrastructure uses the `check/` directory and is primarily based on the Catch2 framework [check/CMakeLists.txt:17-21]().

### Test Suites
- **`unit_tests`**: The main C++ test executable containing dozens of test files covering components like `TestBasis`, `TestPresolve`, and `TestMipSolver` [check/CMakeLists.txt:30-86]().
- **`capi_unit_tests`**: Validates the C API wrapper using `TestCAPI.c` [check/CMakeLists.txt:155-163]().
- **Fortran Tests**: If `FORTRAN` is enabled, builds `fortrantest` using `TestFortranAPI.f90` [check/CMakeLists.txt:3-14]().

### Advanced Testing Features
- **`ALL_TESTS`**: Enables comprehensive testing [CMakeLists.txt:114]().
- **`BUILD_EXTRA_UNIT_TESTS`**: Integrates additional tests from external modules like `highs-unit-tests` [check/CMakeLists.txt:100-107]().
- **Memory Sanitizers**: Configurable via `DEBUG_MEMORY` to enable Address, Thread, or Leak sanitizers [CMakeLists.txt:144]().
- **Instance Tests**: The build system includes a predefined set of LP instances (e.g., `afiro`, `adlittle`, `shell`) for regression testing [check/CMakeLists.txt:207-220]().

**Sources:** [check/CMakeLists.txt:1-163](), [CMakeLists.txt:114-123](), [CMakeLists.txt:144](), [check/CMakeLists.txt:207-220]()

## Integration and Packaging

### CMake Package Integration
HiGHS generates configuration files so it can be used via `find_package(highs)` in other projects:
- `highs-config.cmake`: Configures the include paths and dependencies like `ZLIB` [cmake/cpp-highs.cmake:127-130]().
- `highs-targets.cmake`: Exports the library targets with the `highs::` namespace [cmake/cpp-highs.cmake:108-112]().

### Pkg-Config Support
A `highs.pc` file is generated and installed to `lib/pkgconfig` for projects using `pkg-config` [cmake/cpp-highs.cmake:145-149]().

### Bazel Support
In addition to CMake, the project includes a `BUILD.bazel` file for Bazel build system support. It defines the core `highs` library target [BUILD.bazel:52](), the `highs-bin` executable [BUILD.bazel:145](), and a set of test targets generated from `TEST_NAMES` [BUILD.bazel:199-255](). It also includes support for `cuda_library` when GPU support is enabled [BUILD.bazel:34-49]().

**Sources:** [cmake/cpp-highs.cmake:108-149](), [BUILD.bazel:34-255]()

---

# Page: CI/CD Pipelines

# CI/CD Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/action-sanitizers-bazel.yml](.github/workflows/action-sanitizers-bazel.yml)
- [.github/workflows/build-clang.yml](.github/workflows/build-clang.yml)
- [.github/workflows/build-fast.yml](.github/workflows/build-fast.yml)
- [.github/workflows/build-intel.yml](.github/workflows/build-intel.yml)
- [.github/workflows/build-linux.yml](.github/workflows/build-linux.yml)
- [.github/workflows/build-macos.yml](.github/workflows/build-macos.yml)
- [.github/workflows/build-meson.yml](.github/workflows/build-meson.yml)
- [.github/workflows/build-mingw.yml](.github/workflows/build-mingw.yml)
- [.github/workflows/build-unit-tests-external.yml](.github/workflows/build-unit-tests-external.yml)
- [.github/workflows/build-windows.yml](.github/workflows/build-windows.yml)
- [.github/workflows/check-python-package.yml](.github/workflows/check-python-package.yml)
- [.github/workflows/clang-format.yml](.github/workflows/clang-format.yml)
- [.github/workflows/cmake-linux-cpp.yml](.github/workflows/cmake-linux-cpp.yml)
- [.github/workflows/cmake-macos-cpp.yml](.github/workflows/cmake-macos-cpp.yml)
- [.github/workflows/cmake-windows-cpp.yml](.github/workflows/cmake-windows-cpp.yml)
- [.github/workflows/code-coverage.yml](.github/workflows/code-coverage.yml)
- [.github/workflows/conan-cpp20.yml](.github/workflows/conan-cpp20.yml)
- [.github/workflows/release-archive-artifact.yml](.github/workflows/release-archive-artifact.yml)
- [.github/workflows/sanitizers-cmake.yml](.github/workflows/sanitizers-cmake.yml)
- [.github/workflows/sanitizers-meson.yml](.github/workflows/sanitizers-meson.yml)
- [.github/workflows/test-c-example.yml](.github/workflows/test-c-example.yml)
- [.github/workflows/test-csharp-win.yml](.github/workflows/test-csharp-win.yml)
- [.github/workflows/test-exe.yml](.github/workflows/test-exe.yml)
- [.github/workflows/valgrind-hipo.yml](.github/workflows/valgrind-hipo.yml)
- [extern/HighsExtrasApi.cpp](extern/HighsExtrasApi.cpp)
- [extern/HighsExtrasApiBinding.h](extern/HighsExtrasApiBinding.h)
- [extern/HighsExtrasExternalDeps.cpp](extern/HighsExtrasExternalDeps.cpp)
- [extern/HighsExtrasExternalDeps.h](extern/HighsExtrasExternalDeps.h)
- [highs/ipm/basiclu/lu_def.h](highs/ipm/basiclu/lu_def.h)
- [highspy-extras/highspy_extras/__init__.py](highspy-extras/highspy_extras/__init__.py)

</details>



This document covers the continuous integration and continuous deployment (CI/CD) infrastructure for HiGHS, including automated testing, building, and package distribution workflows. The CI/CD system uses GitHub Actions to ensure code quality across multiple platforms, compilers, and configurations.

For information about the underlying CMake build configuration that these pipelines utilize, see [CMake Configuration](). For details about package distribution mechanisms, see [Package Distribution]().

## Overview

The HiGHS CI/CD infrastructure consists of a comprehensive set of GitHub Actions workflows that provide automated testing, static analysis, memory safety checks, and distribution automation. The system supports multiple operating systems (Linux, Windows, macOS), compiler toolchains (GCC, Clang, MSVC, MinGW, Intel oneAPI), and specialized build configurations (Sanitizers, Valgrind, Code Coverage).

## CI/CD Architecture

The following diagram maps the relationship between GitHub Action workflows and the build/test outcomes they produce.

**Pipeline Data Flow**

```mermaid
graph TB
    subgraph "Trigger_Events"
        PUSH["push events"]
        PR["pull_request events"]
        TAG["tag events (v*.*.*)"]
    end
    
    subgraph "Build_Analysis_Workflows"
        CORE_BUILD["Platform Builds (Linux, Win, macOS)"]
        CLANG_BUILD[".github/workflows/build-clang.yml"]
        INTEL_BUILD[".github/workflows/build-intel.yml"]
        SANITIZERS[".github/workflows/sanitizers-cmake.yml"]
        COVERAGE[".github/workflows/code-coverage.yml"]
    end
    
    subgraph "Specialized_Testing"
        VALGRIND[".github/workflows/valgrind-hipo.yml"]
        C_API[".github/workflows/test-c-example.yml"]
        MESON[".github/workflows/build-meson.yml"]
    end
    
    subgraph "Release_Artifacts"
        ARCHIVE[".github/workflows/release-archive-artifact.yml"]
    end
    
    PUSH --> CORE_BUILD
    PR --> CORE_BUILD
    PR --> SANITIZERS
    PR --> COVERAGE
    TAG --> ARCHIVE
    
    CORE_BUILD --> CTEST["ctest execution"]
    SANITIZERS --> MEM_CHECK["Memory Safety Report"]
    COVERAGE --> CODECOV["Codecov.io Upload"]
    VALGRIND --> V_LOG["Valgrind Error Summary"]
    
    CTEST --> RESULTS["Test Results"]
```

**Sources:** [.github/workflows/build-windows.yml:1-9](), [.github/workflows/code-coverage.yml:1-4](), [.github/workflows/sanitizers-cmake.yml:1-8](), [.github/workflows/release-archive-artifact.yml:1-11](), [.github/workflows/valgrind-hipo.yml:1-8]()

## Build Matrix and Platform Support

HiGHS is tested against a diverse matrix of environments. The primary build system is CMake, but Meson is also maintained as an alternative.

### Core Build Configurations

| Configuration | Options | Purpose |
|---------------|---------|---------|
| `CMAKE_BUILD_TYPE` | `Debug`, `Release`, `RelWithDebInfo` | Controls optimization and debug symbols. |
| `FAST_BUILD` | `ON`, `OFF` | Toggles unity builds and reduced test sets for faster CI feedback. |
| `HIGHSINT64` | `on`, `off` | Validates the 64-bit integer build of the solver. |
| `ALL_TESTS` | `ON`, `OFF` | Controls the execution of the full integration test suite. |
| `HIPO` | `ON`, `OFF` | Enables the High-performance Interior Point Optimizer. |

**Sources:** [.github/workflows/build-windows.yml:29-30](), [.github/workflows/build-clang.yml:91](), [.github/workflows/valgrind-hipo.yml:26](), [.github/workflows/build-fast.yml:25]()

### Platform-Specific Implementations

*   **Windows:** Supports MSVC (via `windows-2022`) and MinGW/UCRT64/Clang64 environments. It specifically tests builds with `HIGHS_NO_DEFAULT_THREADS=ON` to ensure thread-safe configurations. [.github/workflows/build-windows.yml:11-104](), [.github/workflows/build-mingw.yml:23-26]()
*   **Linux:** Tests GCC and Clang. Includes specific jobs for Intel oneAPI using `icx` and `icpx` compilers. [.github/workflows/build-clang.yml:32-33](), [.github/workflows/build-intel.yml:43-44]()
*   **macOS:** Validates builds on `macOS-latest` (ARM-based). [.github/workflows/build-fast.yml:14]()

## Quality Assurance and Verification

### Memory and Thread Safety
HiGHS utilizes runtime sanitizers and Valgrind to detect memory leaks, buffer overflows, and race conditions.

*   **Address/Thread/Leak Sanitizers:** Integrated into the CMake build via `-DDEBUG_MEMORY`. Workflows run these across both GCC and Clang. [.github/workflows/sanitizers-cmake.yml:16-27]()
*   **Valgrind:** The `valgrind-hipo.yml` workflow performs extensive leak checking on unit tests and examples, specifically monitoring the HIPO solver. It checks for "ERROR SUMMARY: 0 errors" in the logfile to determine success. [.github/workflows/valgrind-hipo.yml:43-59]()
*   **HiPO Verification:** Specialized sanitizer runs for the HIPO solver, requiring `BUILD_OPENBLAS=ON` and `-DHIPO=ON` to provide the necessary linear algebra backends. [.github/workflows/sanitizers-cmake.yml:133-136]()

### Code Coverage
The `code-coverage.yml` workflow generates coverage reports using `lcov`. It filters out external dependencies like `extern/pdqsort`, `extern/zstr`, and `extern/catch` to focus on the core HiGHS logic. Results are uploaded to Codecov.

**Sources:** [.github/workflows/code-coverage.yml:25-30](), [.github/workflows/code-coverage.yml:48-55](), [.github/workflows/code-coverage.yml:67-75]()

### API and Integration Testing
Beyond internal unit tests, the CI validates external usage patterns:
*   **C API:** The `test-c-example.yml` workflow compiles `examples/call_highs_from_c.c` against a shared library build of HiGHS to ensure the binary interface remains stable. [.github/workflows/test-c-example.yml:33-40]()
*   **Meson:** A dedicated workflow ensures that the Meson build system can successfully build the project and run tests using `ninja`. [.github/workflows/build-meson.yml:41-43]()
*   **External Dependencies:** Metadata for external features (provider, version, license) is managed via `HighsExtrasFeatureInfo` to ensure compatibility when building with optional dependencies like BLAS. [extern/HighsExtrasApiBinding.h:20-33]()

## Release and Artifact Generation

The release process is automated via GitHub Actions, focusing on source archives.

### Source Archives
When a tag is pushed, the `release-archive-artifact.yml` workflow creates a `source-archive.tar.gz` and attaches it to the GitHub Release using `softprops/action-gh-release`.

**Sources:** [.github/workflows/release-archive-artifact.yml:30-58]()

### Build and Distribution Entity Map

The following diagram bridges the GitHub Action entities to the specific build targets and files they interact with.

```mermaid
graph LR
    subgraph "CI_Workflow_Entities"
        BUILD_WIN[".github/workflows/build-windows.yml"]
        BUILD_INTEL[".github/workflows/build-intel.yml"]
        TEST_C[".github/workflows/test-c-example.yml"]
        FORMAT[".github/workflows/clang-format.yml"]
    end

    subgraph "Code_Build_Entities"
        CMAKE_LISTS["CMakeLists.txt"]
        UNIT_TESTS["bin/unit_tests"]
        HIGHS_EXE["bin/highs"]
        C_EXAMPLE["examples/call_highs_from_c.c"]
        LIB_HIGHS["libhighs.so / highs.lib"]
        EXTRAS_BINDING["HighsExtrasFeatureInfo"]
    end

    BUILD_WIN -- "defines" --> CMAKE_LISTS
    BUILD_WIN -- "executes" --> UNIT_TESTS
    BUILD_INTEL -- "uses" --> ICPX["icpx compiler"]
    TEST_C -- "links" --> C_EXAMPLE
    TEST_C -- "against" --> LIB_HIGHS
    FORMAT -- "checks" --> SRC_FILES["highs/lp_data/*.cpp"]
    BUILD_INTEL -- "configures" --> EXTRAS_BINDING
```

**Sources:** [.github/workflows/build-windows.yml:144](), [.github/workflows/build-intel.yml:33](), [.github/workflows/test-c-example.yml:36-39](), [.github/workflows/clang-format.yml:13-14](), [extern/HighsExtrasApiBinding.h:20]()

## Pipeline Maintenance

### Concurrency Control
To save runner minutes, all workflows use a concurrency group based on the workflow name and git reference. This cancels in-progress runs if a new commit is pushed to the same branch.

```yaml
concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true
```

**Sources:** [.github/workflows/build-windows.yml:5-7](), [.github/workflows/build-clang.yml:5-7](), [.github/workflows/valgrind-hipo.yml:5-7]()

### Static Analysis
Code style is enforced via `clang-format` version 18. The workflow targets specific directories including `highs/lp_data`, `highs/mip`, `highs/presolve`, and `highs/qpsolver`.

**Sources:** [.github/workflows/clang-format.yml:14-17]()

---

# Page: Package Distribution

# Package Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-bazel.yml](.github/workflows/build-bazel.yml)
- [.github/workflows/build-nuget-package.yml](.github/workflows/build-nuget-package.yml)
- [.github/workflows/build-python-package.yml](.github/workflows/build-python-package.yml)
- [.github/workflows/build-python-sdist.yml](.github/workflows/build-python-sdist.yml)
- [.github/workflows/build-wheels-push.yml](.github/workflows/build-wheels-push.yml)
- [.github/workflows/test-nuget-macos.yml](.github/workflows/test-nuget-macos.yml)
- [.github/workflows/test-nuget-package.yml](.github/workflows/test-nuget-package.yml)
- [.github/workflows/test-nuget-ubuntu.yml](.github/workflows/test-nuget-ubuntu.yml)
- [.github/workflows/test-nuget-win.yml](.github/workflows/test-nuget-win.yml)
- [.github/workflows/test-python-macos.yml](.github/workflows/test-python-macos.yml)
- [.github/workflows/test-python-ubuntu.yml](.github/workflows/test-python-ubuntu.yml)
- [.github/workflows/test-python-win.yml](.github/workflows/test-python-win.yml)
- [BUILD.bazel](BUILD.bazel)
- [README.md](README.md)
- [Version.txt](Version.txt)
- [cmake/sources.cmake](cmake/sources.cmake)
- [cmake/vcpkg.cmake](cmake/vcpkg.cmake)
- [docs/src/interfaces/csharp.md](docs/src/interfaces/csharp.md)
- [docs/src/interfaces/python/hipo-in-python.md](docs/src/interfaces/python/hipo-in-python.md)
- [extern/HighsExtrasApi.h](extern/HighsExtrasApi.h)
- [highs/meson.build](highs/meson.build)
- [highspy-extras/CMakeLists.txt](highspy-extras/CMakeLists.txt)
- [highspy-extras/README.md](highspy-extras/README.md)
- [highspy-extras/pyproject.toml](highspy-extras/pyproject.toml)
- [highspy-extras/tests/test_highspy_extras.py](highspy-extras/tests/test_highspy_extras.py)
- [meson.build](meson.build)
- [nuget/README.md](nuget/README.md)
- [pyproject.toml](pyproject.toml)

</details>



This document covers the packaging and distribution mechanisms for HiGHS across different platforms and package managers. It details the automated workflows that build, test, and publish HiGHS packages to various distribution channels including PyPI, NuGet, and community-supported alternatives like Meson and Nix.

## Distribution Channels Overview

HiGHS is distributed through multiple channels to support different programming languages and deployment scenarios:

```mermaid
graph TB
    subgraph "Source Distribution"
        [GITHUB] --> [RELEASES]
        [GITHUB] --> [SOURCE_TAR]
    end
    
    subgraph "Python Ecosystem"
        [PYPI] --> [HIGHSPY]
        [HIGHSPY] --> [WHEELS]
        [HIGHSPY] --> [SDIST]
        [HIGHSPY] --> [HIGHSPY_EXTRAS]
    end
    
    subgraph "C# Ecosystem"
        [NUGET_ORG] --> [HIGHS_NATIVE]
        [HIGHS_NATIVE] --> [DOTNET_RUNTIMES]
    end
    
    subgraph "Other Ecosystems"
        [CONAN]
        [JULIA]
        [NIX]
        [MESON]
        [BAZEL]
    end
    
    subgraph "Platform Targets"
        [WHEELS] --> [WINDOWS_x64_x32]
        [WHEELS] --> [LINUX_x64_ARM64]
        [WHEELS] --> [MACOS_INTEL_ARM]
        [WHEELS] --> [MUSL_LINUX]
    end
```

Sources: [README.md:10-16](), [README.md:137-146](), [pyproject.toml:9-13](), [highspy-extras/pyproject.toml:10-13]()

## Python Package Distribution

### PyPI Publishing Workflow

The primary Python package, `highspy`, provides `pybind11` wrappers for the HiGHS solver [pyproject.toml:10-12](). Distribution is managed via two packages:
1.  **highspy**: The core solver with MIT-licensed components [pyproject.toml:10-15]().
2.  **highspy-extras**: Extensions containing external dependencies like HiPO and OpenBLAS, distributed under Apache-2.0 and BSD-3-Clause licenses [highspy-extras/pyproject.toml:10-15]().

The distribution uses `scikit-build-core` as the build backend [pyproject.toml:7](). A multi-platform wheel building system is powered by `cibuildwheel`, targeting Python versions 3.9 through 3.14 [pyproject.toml:21-32]().

```mermaid
graph TD
    subgraph "GitHub Actions: build-wheels-push.yml"
        [build_sdist] --> [SDIST_ARTIFACT]
        [build_wheels] --> [WHEEL_ARTIFACTS]
        [build_wheels_extras] --> [EXTRAS_WHEELS]
        
        [SDIST_ARTIFACT] --> [upload_pypi]
        [WHEEL_ARTIFACTS] --> [upload_pypi]
        [EXTRAS_WHEELS] --> [upload_pypi_extras]
    end

    subgraph "Code Entities"
        [scikit-build-core]
        [cibuildwheel]
        [pyproject.toml]
    end

    [build_wheels] -- "Uses" --> [cibuildwheel]
    [cibuildwheel] -- "Reads" --> [pyproject.toml]
    [pyproject.toml] -- "Specifies" --> [scikit-build-core]
```

### Build Configuration
The `pyproject.toml` file configures the build environment, requiring `pybind11` and `numpy` [pyproject.toml:6](). It explicitly defines which files are included in the source distribution (SDist), such as `highspy/highs.py`, `highspy/__init__.py`, and the `highs` C++ source directory [pyproject.toml:51-63]().

For macOS, the build uses `delocate-wheel` to repair wheels and ensure they contain necessary dynamic libraries while ignoring standard system dependencies like `libunwind` [pyproject.toml:126-131]().

Sources: [pyproject.toml:5-131](), [.github/workflows/build-wheels-push.yml:34-96](), [highspy-extras/pyproject.toml:1-43]()

## NuGet Package Distribution

### Multi-Platform NuGet Building

The NuGet package, `Highs.Native`, bundles native shared libraries for multiple platforms into a single artifact. The build process is orchestrated to collect binaries from diverse runners before packing.

```mermaid
graph TD
    subgraph "Platform Build Jobs"
        [build_macos_intel]
        [build_macos_arm]
        [build_windows_32]
        [build_linux]
        [build_linux_arm64]
    end
    
    subgraph "Artifact Collection"
        [build_windows_Master]
    end
    
    [build_macos_intel] -- "Upload" --> [macos-x64_bin]
    [build_macos_arm] -- "Upload" --> [macos-arm64_bin]
    [build_windows_32] -- "Upload" --> [win-x86_bin]
    [build_linux] -- "Upload" --> [linux-x64_bin]
    [build_linux_arm64] -- "Upload" --> [linux-arm64_bin]
    
    [macos-x64_bin] -- "Download" --> [build_windows_Master]
    [macos-arm64_bin] -- "Download" --> [build_windows_Master]
    [win-x86_bin] -- "Download" --> [build_windows_Master]
    [linux-x64_bin] -- "Download" --> [build_windows_Master]
    [linux-arm64_bin] -- "Download" --> [build_windows_Master]
    
    [build_windows_Master] -- "dotnet pack" --> [Highs.Native.nupkg]
```

The workflow builds HiGHS with `-DCSHARP=ON -DBUILD_DOTNET=ON` [.github/workflows/build-nuget-package.yml:36, 61, 110, 133, 157](). Linux ARM64 builds utilize a specific toolchain file located at `nuget/arm-toolchain.cmake` [.github/workflows/build-nuget-package.yml:133](). The final package is created using `dotnet pack` with a version typically defaulted to `1.15.1` [.github/workflows/build-nuget-package.yml:208]().

### NuGet Testing
Verification is performed by creating a fresh .NET console project, adding the locally built `Highs.Native` package, and executing the `call_highs_from_csharp.cs` example [.github/workflows/test-nuget-package.yml:49-57]().

Sources: [.github/workflows/build-nuget-package.yml:1-214](), [.github/workflows/test-nuget-package.yml:49-57]()

## Alternative Build and Distribution Systems

### Bazel Build Support
HiGHS provides native Bazel support through `BUILD.bazel`. It defines several key targets:
*   `cc_library(name = "highs")`: The core solver library, including all algorithmic components from `highs/simplex`, `highs/ipm`, `highs/mip`, etc. [BUILD.bazel:52-131]().
*   `cc_binary(name = "highs-bin")`: The standalone executable using `app/RunHighs.cpp` [BUILD.bazel:145-153]().
*   `cuda_library(name = "cupdlp")`: GPU acceleration support for the PDLP solver [BUILD.bazel:34-49]().

The Bazel configuration uses `select` statements to handle platform-specific compiler options (e.g., `msvc-cl` vs default) and conditional compilation for GPU support via `cupdlp_gpu_enabled` [BUILD.bazel:88-100]().

### Meson Build
HiGHS includes a `meson.build` file as a community-supported alternative to CMake [README.md:90-97](). It requires Meson >= 1.1.0 and defaults to the C++17 standard [meson.build:1-7](). The configuration handles:
*   **Platform Detection**: Identifies Windows and MinGW environments [meson.build:19-21]().
*   **Compiler Flags**: Manages granular warning suppressions for MSVC (e.g., `/wd4244`, `/wd4267`) and GCC/Clang (e.g., `-Wno-unused-variable`) [meson.build:25-95]().
*   **Dependencies**: Resolves `threads`, `zlib`, and checks for the necessity of `libatomic` on 32-bit platforms [meson.build:112-160]().

### Nix Flake
A Nix flake is provided to facilitate reproducible builds and development environments. It offers:
*   `nix run .`: Runs the `highs` binary directly [README.md:103-107]().
*   `nix build .#highspy`: Builds the Python package [README.md:117-122]().
*   `nix develop .#highspy`: Provides a shell with `highspy` and its dependencies pre-installed [README.md:124-131]().

Sources: [BUILD.bazel:1-256](), [meson.build:1-186](), [README.md:90-133]()

## Support Matrix and Versioning

### Platform Support

| Distribution | OS / Arch | Technology |
| :--- | :--- | :--- |
| **Python Wheels** | Windows (x64/x86), Linux (x64/ARM64/musl), macOS (Intel/ARM) | `cibuildwheel` + `scikit-build-core` |
| **NuGet** | Windows (x64/x86), Linux (x64/ARM64), macOS (Intel/ARM) | `dotnet pack` + CMake |
| **Precompiled** | Windows x64 (Shared), Static Binaries (MIT/Apache) | GitHub Releases |

Sources: [.github/workflows/build-wheels-push.yml:40-51](), [.github/workflows/build-nuget-package.yml:25-145](), [README.md:137-146]()

### Version Management
The project version is defined in `Version.txt`. This source of truth is propagated to:
*   `pyproject.toml`: `version = "1.15.1"` [pyproject.toml:11]()
*   `meson.build`: `version : '1.15.1'` [meson.build:2]()
*   NuGet Packaging: Passed via `/p:Version` during `dotnet pack` [.github/workflows/build-nuget-package.yml:208]()

Sources: [pyproject.toml:11](), [meson.build:2](), [.github/workflows/build-nuget-package.yml:208]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [check/SpecialLps.h](check/SpecialLps.h)
- [check/TestBasis.cpp](check/TestBasis.cpp)
- [check/TestBasisSolves.cpp](check/TestBasisSolves.cpp)
- [check/TestCheckSolution.cpp](check/TestCheckSolution.cpp)
- [check/TestEkk.cpp](check/TestEkk.cpp)
- [check/TestFilereader.cpp](check/TestFilereader.cpp)
- [check/TestIis.cpp](check/TestIis.cpp)
- [check/TestInfo.cpp](check/TestInfo.cpp)
- [check/TestLpModification.cpp](check/TestLpModification.cpp)
- [check/TestLpOrientation.cpp](check/TestLpOrientation.cpp)
- [check/TestLpSolvers.cpp](check/TestLpSolvers.cpp)
- [check/TestLpValidation.cpp](check/TestLpValidation.cpp)
- [check/TestOptions.cpp](check/TestOptions.cpp)
- [check/TestRanging.cpp](check/TestRanging.cpp)
- [check/TestRays.cpp](check/TestRays.cpp)
- [check/TestSpecialLps.cpp](check/TestSpecialLps.cpp)
- [highs/Highs.h](highs/Highs.h)
- [highs/lp_data/HStruct.h](highs/lp_data/HStruct.h)
- [highs/lp_data/Highs.cpp](highs/lp_data/Highs.cpp)
- [highs/lp_data/HighsIis.cpp](highs/lp_data/HighsIis.cpp)
- [highs/lp_data/HighsIis.h](highs/lp_data/HighsIis.h)
- [highs/lp_data/HighsInterface.cpp](highs/lp_data/HighsInterface.cpp)
- [highs/lp_data/HighsLpSolverObject.h](highs/lp_data/HighsLpSolverObject.h)
- [highs/simplex/HApp.h](highs/simplex/HApp.h)

</details>



This page covers advanced usage patterns, debugging capabilities, and specialized functionality within HiGHS. It serves as a high-level overview of solution validation, the testing framework, and development tools.

## Solution Validation and Numerical Analysis

HiGHS provides comprehensive solution validation through KKT (Karush-Kuhn-Tucker) condition checking, numerical quality assessment, and Irreducible Inconsistent Subsystem (IIS) detection.

### KKT Validation System

**KKT Validation Architecture**
```mermaid
graph TD
    A["Highs::getKktFailures()"] --> B["Highs::getVariableKktFailures()"]
    A --> C["getComplementarityViolations()"]
    
    B --> B1["primal_infeasibility"]
    B --> B2["dual_infeasibility"]
    B --> B3["at_status"]
    B --> B4["mid_status"]
    
    E["HighsInfo"] --> E1["num_primal_infeasibilities"]
    E --> E2["max_primal_infeasibility"]
    E --> E3["num_dual_infeasibilities"]
    E --> E4["max_dual_infeasibility"]
    E --> E7["objective_function_value"]
    
    A --> E
```

HiGHS reassesses solution quality to ensure consistency across different solver algorithms. While Simplex solvers satisfy many KKT conditions by construction, the solver tracks various metrics in the `HighsInfo` struct [highs/lp_data/HStruct.h:210-222]().

Key validation metrics include:
- **Primal feasibility**: Assessed via `num_primal_infeasibilities` and `max_primal_infeasibility` [check/TestLpSolvers.cpp:195-197]().
- **Dual feasibility**: Assessed via `num_dual_infeasibilities` and `max_dual_infeasibility` [check/TestLpSolvers.cpp:200-202]().
- **Gap Analysis**: The relative primal-dual gap is monitored to ensure optimality [check/TestLpSolvers.cpp:23-26]().

Sources: [highs/lp_data/HStruct.h:210-222](), [check/TestLpSolvers.cpp:193-204](), [check/TestLpSolvers.cpp:9-26]()

### Ranging, Rays, and IIS

HiGHS supports sensitivity analysis (ranging), detection of unbounded directions (rays), and isolation of infeasibilities (IIS).
- **Ranging**: The `HighsRanging` structure provides cost and bound sensitivity [highs/Highs.h:19](). It tracks how much a cost or bound can change before the current basis becomes suboptimal [highs/lp_data/Highs.cpp:103-127]().
- **Ray Detection**: For unbounded models, HiGHS provides a `dual_ray_value` [check/TestRays.cpp:119](). The system validates these directions by ensuring they satisfy dual unboundedness conditions [check/TestRays.cpp:54-55]().
- **IIS Detection**: The `HighsIis` struct and `Highs::getIis()` method identify the minimal set of constraints causing infeasibility [highs/lp_data/HighsIis.h:18-28](). Strategies include `kIisStrategyFromLp` and `kIisStrategyFromRay` [check/TestIis.cpp:13-16]().

For details, see **[Solution Validation and Numerical Analysis](#6.1)**.

Sources: [highs/lp_data/Highs.cpp:103-127](), [check/TestRays.cpp:119-140](), [check/TestIis.cpp:65-80]()

## Testing Framework

HiGHS utilizes **Catch2** for its extensive testing suite, covering unit tests, integration tests, and regression tests.

**Testing Infrastructure**
```mermaid
graph TD
    A["HiGHS Testing Framework"] --> B["Unit/Functional Tests"]
    A --> C["Integration Tests"]
    A --> D["Regression/Instance Tests"]
    
    B --> B1["TestLpModification.cpp"]
    B --> B2["TestOptions.cpp"]
    
    C --> C1["TestLpSolvers.cpp"]
    C --> C2["TestFilereader.cpp"]
    
    D --> D1["check/instances/*.mps"]
    D --> D2["SpecialLps.cpp"]
    
    E["Catch2 Framework"] --> E1["TEST_CASE"]
    E --> E2["REQUIRE"]
    
    B1 -.-> E
    C1 -.-> E
```

### Testing Components

1.  **Model Modification**: `TestLpModification.cpp` ensures that incremental changes to the model (adding/deleting rows/cols) maintain solver integrity [check/TestLpModification.cpp:57-71]().
2.  **Solver Correctness**: `TestLpSolvers.cpp` verifies optimal objectives and primal-dual gaps across different algorithms [check/TestLpSolvers.cpp:9-26]().
3.  **File I/O**: `TestFilereader.cpp` handles edge cases like missing newlines, garbage input, and unsupported file types [check/TestFilereader.cpp:15-66]().
4.  **Special LPs**: The `SpecialLps` class generates specific problem instances to reproduce historical issues (e.g., `issue285` for infeasibility segfaults) [check/TestSpecialLps.cpp:117-131]().
5.  **Option Validation**: `TestOptions.cpp` verifies the robustness of the `HighsOptions` system [check/TestOptions.cpp:92-114]().

For details, see **[Testing Framework](#6.2)**.

Sources: [check/TestLpModification.cpp:57-71](), [check/TestFilereader.cpp:15-60](), [check/TestSpecialLps.cpp:117-131](), [check/TestOptions.cpp:92-114]()

## Development Environment Setup

HiGHS supports multi-threaded execution and specialized resource management.

-   **Parallel Execution**: The solver includes a global scheduler that can be reset via `highs.resetGlobalScheduler(true)` to manage resources between solves [check/TestFilereader.cpp:147](), [check/TestLpSolvers.cpp:28]().
-   **Memory Management**: The `Highs::releaseMemory()` method allows long-running services to shrink internal vectors and free unused capacity, preventing unbounded RSS growth [highs/lp_data/Highs.cpp:85-106]().
-   **Solution Assessment**: Developers can use `Highs::assessPrimalSolution()` to check if a provided solution is valid, integral, and feasible without performing a full solve [check/TestCheckSolution.cpp:112-113]().

For details on contribution guidelines, example programs, and the parallel task executor, see **[Development Environment Setup](#6.3)**.

Sources: [highs/lp_data/Highs.cpp:85-106](), [check/TestFilereader.cpp:147](), [check/TestCheckSolution.cpp:112-113]()

---

# Page: Solution Validation and Numerical Analysis

# Solution Validation and Numerical Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [check/SpecialLps.h](check/SpecialLps.h)
- [check/TestBasis.cpp](check/TestBasis.cpp)
- [check/TestBasisSolves.cpp](check/TestBasisSolves.cpp)
- [check/TestCheckSolution.cpp](check/TestCheckSolution.cpp)
- [check/TestEkk.cpp](check/TestEkk.cpp)
- [check/TestFilereader.cpp](check/TestFilereader.cpp)
- [check/TestHighsCDouble.cpp](check/TestHighsCDouble.cpp)
- [check/TestIis.cpp](check/TestIis.cpp)
- [check/TestInfo.cpp](check/TestInfo.cpp)
- [check/TestLpModification.cpp](check/TestLpModification.cpp)
- [check/TestLpOrientation.cpp](check/TestLpOrientation.cpp)
- [check/TestLpSolvers.cpp](check/TestLpSolvers.cpp)
- [check/TestLpValidation.cpp](check/TestLpValidation.cpp)
- [check/TestMultiObjective.cpp](check/TestMultiObjective.cpp)
- [check/TestOptions.cpp](check/TestOptions.cpp)
- [check/TestRanging.cpp](check/TestRanging.cpp)
- [check/TestRays.cpp](check/TestRays.cpp)
- [check/TestSpecialLps.cpp](check/TestSpecialLps.cpp)
- [docs/src/guide/gpu.md](docs/src/guide/gpu.md)
- [docs/src/guide/kkt.md](docs/src/guide/kkt.md)
- [docs/src/structures/structs/HighsInfo.md](docs/src/structures/structs/HighsInfo.md)
- [highs/Highs.h](highs/Highs.h)
- [highs/ipm/ipx/ipm.cc](highs/ipm/ipx/ipm.cc)
- [highs/ipm/ipx/iterate.cc](highs/ipm/ipx/iterate.cc)
- [highs/ipm/ipx/iterate.h](highs/ipm/ipx/iterate.h)
- [highs/ipm/ipx/utils.h](highs/ipm/ipx/utils.h)
- [highs/lp_data/HStruct.h](highs/lp_data/HStruct.h)
- [highs/lp_data/Highs.cpp](highs/lp_data/Highs.cpp)
- [highs/lp_data/HighsIis.cpp](highs/lp_data/HighsIis.cpp)
- [highs/lp_data/HighsIis.h](highs/lp_data/HighsIis.h)
- [highs/lp_data/HighsInterface.cpp](highs/lp_data/HighsInterface.cpp)
- [highs/lp_data/HighsLpSolverObject.h](highs/lp_data/HighsLpSolverObject.h)
- [highs/simplex/HApp.h](highs/simplex/HApp.h)

</details>



This page documents the numerical analysis capabilities and solution validation mechanisms in HiGHS. These systems ensure that solutions produced by the various solvers are correctly verified, analyzed for numerical issues, and reported with appropriate quality measures.

## Overview

The HiGHS optimization suite includes robust functionality for validating the mathematical correctness of solutions and analyzing their numerical properties. These capabilities are critical for verifying solution feasibility and optimality (via KKT conditions), detecting numerical errors, and performing sensitivity analysis (ranging).

```mermaid
graph TD
    subgraph "Natural Language Space"
    V["Validate Solution"]
    QA["Quality Assessment"]
    SA["Sensitivity Analysis"]
    IIS_N["Irreducible Infeasible Set"]
    end

    subgraph "Code Entity Space"
    HSol["HighsSolution"]
    HKKT["HighsSolutionDebug.h"]
    HRan["HighsRanging"]
    HInf["HighsInfo"]
    HIIS["HighsIis"]
    end

    V --> HSol
    HSol --> HKKT
    QA --> HInf
    SA --> HRan
    IIS_N --> HIIS
    
    HKKT -->|Populates| HInf
    HRan -->|Calculates| SA
    HIIS -->|Computes| IIS_N
```

Sources:
- [highs/Highs.h:17-21]()
- [highs/lp_data/HStruct.h:20-35]()
- [check/TestCheckSolution.cpp:11-49]()

## KKT Conditions Validation Framework

The Karush-Kuhn-Tucker (KKT) conditions are checked to ensure primal feasibility, dual feasibility, and complementarity. HiGHS implements these checks to ensure that the reported `HighsModelStatus` accurately reflects the mathematical state of the solution.

### Core KKT Validation Components

The system uses specific structures to track failures in the KKT conditions. This is essential for distinguishing between a solution that is "optimal" within tolerances and one that is numerically unstable.

| Component | Role | File Reference |
|-----------|------|----------------|
| `HighsSolution` | Container for column and row values/duals. | [highs/lp_data/HStruct.h:20-35]() |
| `assessPrimalSolution` | API method to check if a provided primal solution is valid, integral, and feasible. | [highs/Highs.h:589-591]() |
| `assessDualSolution` | API method to check if a provided dual solution is valid and feasible. | [highs/Highs.h:598-599]() |
| `HighsInfo` | Stores aggregate KKT violation statistics (max/sum). | [docs/src/structures/structs/HighsInfo.md:1-20]() |

The `assessPrimalSolution` function is particularly useful when a user provides a solution (e.g., from a file) and wants to verify its quality before or after a solve [check/TestCheckSolution.cpp:112-114]().

Sources:
- [highs/lp_data/HStruct.h:20-35]()
- [check/TestCheckSolution.cpp:102-114]()
- [check/TestCheckSolution.cpp:167-168]()

### Numerical Error Analysis

HiGHS tracks several categories of numerical errors through the `HighsInfo` structure. The system distinguishes between absolute and relative errors.

| Error Type | HighsInfo Field | Description |
|------------|-----------------|-------------|
| Primal Infeasibility | `max_primal_infeasibility` | Maximum violation of variable bounds [check/TestLpSolvers.cpp:197-197](). |
| Dual Infeasibility | `max_dual_infeasibility` | Maximum violation of dual sign constraints [check/TestLpSolvers.cpp:202-202](). |
| Simplex Iterations | `simplex_iteration_count` | Total iterations performed by the simplex solver [check/TestFilereader.cpp:79-79](). |
| Objective Value | `objective_function_value` | The calculated value of the objective function [check/TestFilereader.cpp:145-145](). |

Sources:
- [check/TestLpSolvers.cpp:193-203]()
- [check/TestFilereader.cpp:79-80]()

## Ranging and Sensitivity Analysis

HiGHS provides ranging (sensitivity analysis) to determine how the optimal solution changes with respect to perturbations in costs or bounds. This is handled by the `HighsRanging` structure.

### Ranging Metrics
Ranging analysis computes the allowable increase/decrease for:
- **Column Costs**: `col_cost_up` and `col_cost_dn` [highs/lp_data/Highs.cpp:104-111]().
- **Column Bounds**: `col_bound_up` and `col_bound_dn` [highs/lp_data/Highs.cpp:112-119]().
- **Row Bounds**: `row_bound_up` and `row_bound_dn` [highs/lp_data/Highs.cpp:120-127]().

The internal data is cleared and memory managed within the `Highs::releaseMemory()` method [highs/lp_data/Highs.cpp:103-127]().

Sources:
- [highs/lp_data/Highs.cpp:103-127]()
- [highs/Highs.h:19-19]()

## Ray Detection and Infeasibility

For models that are not optimal, HiGHS provides tools to analyze the cause of failure, such as unboundedness or infeasibility.

### Unboundedness and Dual Rays
When a model is primal unbounded, HiGHS can provide a primal ray. Conversely, for primal infeasible models, a dual ray (Farkas certificate) is provided.
- `checkDualRayValue`: Validates the dual ray against the LP matrix and basis status [check/TestRays.cpp:119-140]().
- `checkDualUnboundednessDirection`: Verifies that the dual step direction is consistent with variable bounds [check/TestRays.cpp:54-117]().

```mermaid
flowchart TD
    subgraph "Ray Analysis"
    DR["dual_ray_value"]
    DUD["dual_unboundedness_direction"]
    end

    subgraph "Validation Logic"
    CRV["checkDualRayValue"]
    CUD["checkDualUnboundednessDirection"]
    end

    DR --> CRV
    CRV --> CUD
    CUD -->|Verify| BS["HighsBasisStatus"]
```

Sources:
- [check/TestRays.cpp:54-140]()
- [check/TestRays.cpp:119-122]()

### Irreducible Infeasible Set (IIS)
HiGHS can compute an IIS for infeasible models, identifying a minimal set of constraints and bounds that make the problem infeasible. This is accessed via the `getIis()` method in the main `Highs` class [highs/Highs.h:608-608]().

The `HighsIis` structure tracks the conflict status of rows and columns:
- `kIisStatusInConflict`: Element is part of the IIS [check/TestIis.cpp:89-89]().
- `kIisStatusNotInConflict`: Element is not part of the IIS [check/TestIis.cpp:86-86]().

IIS computation behavior is controlled by the `iis_strategy` option, which can prioritize rows or columns [check/TestIis.cpp:76-95]().

Sources:
- [highs/lp_data/HighsIis.h:1-50]()
- [check/TestIis.cpp:67-112]()
- [highs/Highs.h:608-608]()

## Basis Operations and Numerical Stability

Numerical stability is maintained through rigorous basis management and factorization checks.

### Basis Solves
The `Highs` class provides methods to perform linear algebra operations using the optimal basis matrix $B$:
- `getBasisSolve`: Solves $Bx = b$ [highs/Highs.h:651-652]().
- `getBasisTransposeSolve`: Solves $B^T x = b$ [highs/Highs.h:661-662]().
- `getBasicVariables`: Retrieves the indices of columns/rows currently in the basis [highs/Highs.h:642-642]().

### Singular Basis Handling
HiGHS detects singular or ill-conditioned bases during the solve process. The `HighsBasis` structure tracks the validity and origin of the basis [highs/lp_data/HStruct.h:60-86](). If a basis is "alien" (set externally), it must be validated before use [highs/lp_data/HStruct.h:72-74]().

Sources:
- [highs/Highs.h:642-672]()
- [highs/lp_data/HStruct.h:60-86]()

## Model Validation

Before solving, HiGHS performs extensive validation on the input `HighsLp` or `HighsModel` to prevent numerical crashes or undefined behavior.

### Dimension and Data Validation
The `passModel` and internal assessment routines check for:
- Invalid dimensions (e.g., `num_col_` vs `num_row_`) [highs/lp_data/HighsInterface.cpp:143-146]().
- Sparse matrix integrity (e.g., format consistency between row-wise and column-wise) [highs/lp_data/HighsInterface.cpp:131-135]().
- Standard form transformation: HiGHS can convert general LPs into a standard form (minimization with equality constraints and non-negative variables) for specific solvers [highs/lp_data/HighsInterface.cpp:128-180]().

Sources:
- [highs/lp_data/HighsInterface.cpp:25-126]()
- [highs/lp_data/HighsInterface.cpp:128-180]()
- [highs/Highs.h:118-151]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [app/CMakeLists.txt](app/CMakeLists.txt)
- [app/highs_webdemo_shell.html](app/highs_webdemo_shell.html)
- [build_webdemo.sh](build_webdemo.sh)
- [check/Avgas.cpp](check/Avgas.cpp)
- [check/Avgas.h](check/Avgas.h)
- [check/CMakeLists.txt](check/CMakeLists.txt)
- [check/SpecialLps.h](check/SpecialLps.h)
- [check/TestEkk.cpp](check/TestEkk.cpp)
- [check/TestFilereader.cpp](check/TestFilereader.cpp)
- [check/TestHSet.cpp](check/TestHSet.cpp)
- [check/TestHighsGFkSolve.cpp](check/TestHighsGFkSolve.cpp)
- [check/TestHighsIntegers.cpp](check/TestHighsIntegers.cpp)
- [check/TestLpModification.cpp](check/TestLpModification.cpp)
- [check/TestLpOrientation.cpp](check/TestLpOrientation.cpp)
- [check/TestLpSolvers.cpp](check/TestLpSolvers.cpp)
- [check/TestLpValidation.cpp](check/TestLpValidation.cpp)
- [check/TestRanging.cpp](check/TestRanging.cpp)
- [check/TestRays.cpp](check/TestRays.cpp)
- [check/TestSort.cpp](check/TestSort.cpp)
- [check/TestSpecialLps.cpp](check/TestSpecialLps.cpp)
- [check/instances/1448.lp](check/instances/1448.lp)
- [check/instances/1449a.lp](check/instances/1449a.lp)
- [check/instances/1449b.lp](check/instances/1449b.lp)
- [check/instances/1451.lp](check/instances/1451.lp)
- [cmake/cpp-highs.cmake](cmake/cpp-highs.cmake)

</details>



The HiGHS testing framework provides comprehensive validation of the optimization solver through unit tests, integration tests, and problem instance validation. The framework uses the Catch2 testing library with CTest integration and supports multiple test configurations for different build scenarios.

For information about the build system configuration, see [CMake Configuration](5.1). For details about CI/CD automation, see [CI/CD Pipelines](5.2).

## Test Organization and Structure

The testing framework is organized around several key components that validate different aspects of the HiGHS solver. The core test logic resides in the `check/` directory.

```mermaid
graph TD
    subgraph "Test Configuration"
        CMakeRoot["CMakeLists.txt"]
        CheckCMake["check/CMakeLists.txt"]
        CppHighs["cmake/cpp-highs.cmake"]
    end
    
    subgraph "Test Executables"
        UnitTests["unit_tests"]
        CapiTests["capi_unit_tests"]
        FortranTest["fortrantest"]
    end
    
    subgraph "Test Categories"
        LpTests["TestLpSolvers.cpp"]
        MipTests["TestMipSolver.cpp"]
        FileTests["TestFilereader.cpp"]
        ModTests["TestLpModification.cpp"]
        ValTests["TestLpValidation.cpp"]
        SortTests["TestSort.cpp"]
        SpecialTests["TestSpecialLps.cpp"]
        RayTests["TestRays.cpp"]
    end
    
    subgraph "Test Infrastructure"
        Catch["Catch2 Framework"]
        CTest["CTest Integration"]
        Avgas["Avgas Helper"]
        SpecialLps["SpecialLps Utility"]
    end
    
    CMakeRoot --> CheckCMake
    CheckCMake --> UnitTests
    CheckCMake --> CapiTests
    CheckCMake --> FortranTest
    
    UnitTests --> LpTests
    UnitTests --> MipTests
    UnitTests --> FileTests
    UnitTests --> ModTests
    UnitTests --> ValTests
    UnitTests --> SortTests
    UnitTests --> SpecialTests
    UnitTests --> RayTests
    
    Catch --> UnitTests
    CTest --> UnitTests
    Avgas --> UnitTests
    SpecialLps --> UnitTests
```

**Test Framework Architecture**

Sources: [CMakeLists.txt:78-114](), [check/CMakeLists.txt:1-86](), [cmake/cpp-highs.cmake:157-196]()

## Test Configuration and Build Options

The testing framework supports multiple configuration options that control which tests are built and executed:

| Option | Description | Default |
|--------|-------------|---------|
| `BUILD_TESTING` | Enable/disable test building | `ON` [CMakeLists.txt:83]() |
| `ALL_TESTS` | Build comprehensive test suite | `OFF` [CMakeLists.txt:114]() |
| `BUILD_EXTRA_UNIT_TESTS` | Include additional unit tests from `highs-unit-tests` | `OFF` [CMakeLists.txt:117]() |
| `BUILD_EXTRA_PROBLEM_SET` | Include extra problem instances from `highs-problem-set` | `OFF` [CMakeLists.txt:127]() |
| `FAST_BUILD` | Streamlined build configuration linking to `highs` instead of `libhighs` | `ON` [CMakeLists.txt:42]() |

Sources: [CMakeLists.txt:80-127](), [check/CMakeLists.txt:100-107]()

## Core Test Components

### Unit Test Executable (`unit_tests`)

The main `unit_tests` executable contains comprehensive validation of HiGHS components using Catch2. It is defined in `check/CMakeLists.txt` [check/CMakeLists.txt:109]().

Key test files include:
*   **LP Solvers**: `TestLpSolvers.cpp` validates Simplex and IPM behavior, including dual objective value upper bounds [check/TestLpSolvers.cpp:47-58]().
*   **File Reader**: `TestFilereader.cpp` validates MPS and LP parsers, including edge cases like files without newlines at EOF [check/TestFilereader.cpp:62-69]() and garbage file handling [check/TestFilereader.cpp:81-104]().
*   **Model Modification**: `TestLpModification.cpp` tests dynamic changes to models, such as adding columns to row-wise matrices and vice-versa [check/TestLpModification.cpp:73-173]().
*   **Validation**: `TestLpValidation.cpp` ensures that `Highs::passModel` correctly identifies illegal values in `HighsLp` structures [check/TestLpValidation.cpp:11-151]().
*   **Ray Detection**: `TestRays.cpp` validates the computation of primal and dual rays for unbounded/infeasible problems [check/TestRays.cpp:54-117]().
*   **Ranging**: `TestRanging.cpp` performs sensitivity analysis validation by comparing ranging results with re-solved models [check/TestRanging.cpp:174-210]().
*   **Special LP Cases**: `TestSpecialLps.cpp` solve specific models that historically triggered bugs (e.g., FuOR MIP maximization issue #272) [check/TestSpecialLps.cpp:69-83]().

### C API Testing (`capi_unit_tests`)

The `capi_unit_tests` executable validates the native C interface by compiling `TestCAPI.c`. It ensures that C-compatible headers and linkings work correctly across supported platforms [check/CMakeLists.txt:155-163]().

## Infrastructure and Helpers

### Avgas Test Helper
The `Avgas` class (defined in `check/Avgas.cpp`) provides a programmatic way to build the "avgas" model. It includes methods to add rows and columns manually to a `HighsLp` structure [check/Avgas.cpp:22-43](), [check/Avgas.cpp:135-157]().

### Special LP Utility
The `SpecialLps` utility (defined in `check/SpecialLps.h`) is used to generate specific problem instances for testing, such as distillation LPs [check/TestSpecialLps.cpp:55-67]() or models from specific GitHub issues [check/TestSpecialLps.cpp:133-153]().

### Test Data Flow: Model Modification
The framework validates that the solver can handle orientation flips when adding data to a matrix.

```mermaid
graph LR
    subgraph "Natural Language Space"
        MatrixOrientation["Matrix Format Change"]
        ModelUpdate["Dynamic Model Update"]
    end

    subgraph "Code Entity Space"
        HighsPass["Highs::passModel()"]
        HighsAddCols["Highs::addCols()"]
        HighsAddRows["Highs::addRows()"]
        MatrixFormat["MatrixFormat::kRowwise"]
    end

    MatrixOrientation --> MatrixFormat
    ModelUpdate --> HighsAddCols
    ModelUpdate --> HighsAddRows
    HighsPass --> MatrixFormat
    HighsAddRows --> MatrixFormat
```

**Model Modification Flow**

Sources: [check/TestLpModification.cpp:80-93](), [check/TestLpModification.cpp:148-155](), [check/TestLpModification.cpp:162-170]()

## Instance-Based Testing

HiGHS uses a set of standard instances (MPS/LP files) to perform regression testing. These are defined as lists in `check/CMakeLists.txt` and executed via CTest.

| Category | Examples | Purpose |
|----------|----------|---------|
| `successInstances` | `25fv47`, `adlittle`, `afiro` | Verify optimal objective values [check/CMakeLists.txt:207-218]() |
| `infeasibleInstances` | `box1`, `chemcom` | Ensure solver correctly identifies infeasibility [check/CMakeLists.txt:306-310]() |
| `mipInstances` | `avgas`, `egout`, `flugpl` | Validate MIP solver convergence and integrality [check/CMakeLists.txt:339-345]() |

## Integration with CTest

The framework integrates with CTest to automate execution. 

```mermaid
graph TD
    subgraph "CTest Command Space"
        BuildTest["unit-test-build"]
        RunAll["unit_tests_all"]
        RunCAPI["capi_unit_tests"]
    end

    subgraph "Code Execution"
        BinUnit["unit_tests executable"]
        BinCAPI["capi_unit_tests executable"]
    end

    BuildTest -->|Depends On| RunAll
    RunAll --> BinUnit
    RunCAPI --> BinCAPI
```

**CTest Execution Logic**

Sources: [check/CMakeLists.txt:169-190]()

## Development Guidelines

### Test Isolation
Every `TEST_CASE` is expected to be independent. A common pattern is to reset the global task scheduler at the end of a test to prevent interference with parallel execution in subsequent tests:
`highs.resetGlobalScheduler(true);` [check/TestFilereader.cpp:147](), [check/TestLpSolvers.cpp:28]().

### Verbose Debugging
Most tests include a `dev_run` constant. When set to `true`, it enables solver output and detailed logging for local debugging [check/TestFilereader.cpp:12-29](), [check/TestLpSolvers.cpp:7-13]().

Sources: [check/TestFilereader.cpp:12-29](), [check/TestLpSolvers.cpp:7-13](), [check/TestLpModification.cpp:11-15](), [check/TestRanging.cpp:9-21]()

---

# Page: Development Environment Setup

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelrc](.bazelrc)
- [.github/workflows/valgrind.yml](.github/workflows/valgrind.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [check/TestHighsParallel.cpp](check/TestHighsParallel.cpp)
- [check/matrix_multiplication.hpp](check/matrix_multiplication.hpp)
- [cmake/dotnet.cmake](cmake/dotnet.cmake)
- [docs/src/interfaces/python/model-py.md](docs/src/interfaces/python/model-py.md)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/Docs.py](examples/Docs.py)
- [examples/branch-and-price.py](examples/branch-and-price.py)
- [examples/call_highs_from_c_minimal.c](examples/call_highs_from_c_minimal.c)
- [examples/call_highs_from_cpp.cpp](examples/call_highs_from_cpp.cpp)
- [examples/call_highs_from_python.py](examples/call_highs_from_python.py)
- [examples/call_highs_from_python_highspy.py](examples/call_highs_from_python_highspy.py)
- [examples/call_highs_from_python_mps.py](examples/call_highs_from_python_mps.py)
- [examples/callback_gap.py](examples/callback_gap.py)
- [examples/chip.py](examples/chip.py)
- [examples/chip0.py](examples/chip0.py)
- [examples/distillation.py](examples/distillation.py)
- [examples/knapsack.py](examples/knapsack.py)
- [examples/minimal.py](examples/minimal.py)
- [examples/multi_objective.py](examples/multi_objective.py)
- [examples/multiple_objective.py](examples/multiple_objective.py)
- [examples/network_flow.py](examples/network_flow.py)
- [examples/nqueens.py](examples/nqueens.py)
- [examples/plot_highs_log.py](examples/plot_highs_log.py)
- [highs/ipm/ipx/basis.h](highs/ipm/ipx/basis.h)
- [highs/parallel/HighsParallel.h](highs/parallel/HighsParallel.h)
- [highs/parallel/HighsSplitDeque.h](highs/parallel/HighsSplitDeque.h)
- [highs/parallel/HighsTaskExecutor.h](highs/parallel/HighsTaskExecutor.h)
- [nuget/HiGHS_Logo.png](nuget/HiGHS_Logo.png)
- [nuget/Highs.csproj.in](nuget/Highs.csproj.in)

</details>



This document covers the setup and configuration of development environments for contributing to HiGHS. It includes build system configuration, debugging workflows, contribution guidelines, and examples for multi-language integration and parallel task execution.

## Prerequisites and Platform Support

HiGHS supports development across multiple platforms and compilers. The development environment is designed to work consistently across Windows, Linux, and macOS.

### Supported Development Configurations

```mermaid
graph TB
    subgraph "Platform Support"
        WINDOWS["windows-2022<br/>windows-latest"]
        UBUNTU["ubuntu-latest"]
        MACOS["macos-latest"]
    end
    
    subgraph "Compiler Toolchains"
        GCC["GCC (Default Linux)"]
        CLANG["Clang/LLVM"]
        MSVC["MSVC (Windows)"]
        MINGW["MinGW64/UCRT64/CLANG64"]
    end
    
    subgraph "Build Tools"
        CMAKE["CMake 3.13+"]
        NINJA["Ninja (MinGW)"]
        MAKE["Make (Unix)"]
        MSBUILD["MSBuild (Windows)"]
        BAZEL["Bazel"]
    end
    
    WINDOWS --> MSVC
    WINDOWS --> MINGW
    UBUNTU --> GCC
    UBUNTU --> CLANG
    MACOS --> CLANG
    
    CMAKE --> NINJA
    CMAKE --> MAKE
    CMAKE --> MSBUILD
```

Sources: `[.github/workflows/valgrind.yml:11-14]()`, `[.bazelrc:1-32]()`

## Build System Configuration

The HiGHS build system primarily uses CMake, though alternative systems like Bazel and Nix are supported for specific workflows.

### Core CMake Build Options

| Option | Default | Purpose |
|--------|---------|---------|
| `CMAKE_BUILD_TYPE` | - | Debug/Release configuration. Use `Debug` for memory analysis `[.github/workflows/valgrind.yml:28]()`. |
| `ALL_TESTS` | OFF | Build all test targets including unit tests and instance tests `[.github/workflows/valgrind.yml:77]()`. |
| `BUILD_EXAMPLES` | ON | Compiles example programs in `examples/` `[examples/CMakeLists.txt:1-3]()`. |
| `BUILD_DOTNET` | OFF | Enables C# interface build and NuGet package generation `[cmake/dotnet.cmake:1-3]()`. |
| `BUILD_CXX_EXAMPLE` | - | Specifically enables C and C++ example compilation `[examples/CMakeLists.txt:5-10]()`. |

### Build Configuration Workflow

```mermaid
graph TD
    DEV_START["Developer Checkout"]
    CREATE_BUILD["cmake -E make_directory build"]
    CONFIGURE["cmake .. -DCMAKE_BUILD_TYPE=Debug -DALL_TESTS=ON"]
    BUILD["cmake --build . --parallel"]
    TEST["ctest"]
    
    DEV_START --> CREATE_BUILD
    CREATE_BUILD --> CONFIGURE
    CONFIGURE --> BUILD
    BUILD --> TEST
    
    subgraph "Configuration Entities"
        DEBUG_CONFIG["-DCMAKE_BUILD_TYPE=Debug"]
        DOTNET_CONFIG["-DBUILD_DOTNET=ON"]
    end
    
    CONFIGURE --> DEBUG_CONFIG
    CONFIGURE --> DOTNET_CONFIG
```

Sources: `[.github/workflows/valgrind.yml:23-34]()`, `[.github/workflows/valgrind.yml:72-83]()`, `[cmake/dotnet.cmake:1-9]()`, `[examples/CMakeLists.txt:1-5]()`

## Debugging and Memory Analysis

HiGHS utilizes Valgrind and compiler sanitizers to ensure numerical stability and memory safety.

### Valgrind Workflow
The CI pipeline runs Valgrind on unit tests and example programs using specific flags:
* `--leak-check=full`: Reports all memory leaks `[.github/workflows/valgrind.yml:41]()`.
* `--show-leak-kinds=all`: Details all types of leaks (definite, indirect, etc.) `[.github/workflows/valgrind.yml:42]()`.
* `--track-origins=yes`: Tracks the origin of uninitialized values `[.github/workflows/valgrind.yml:43]()`.

### Sanitizer Support (Bazel)
The codebase includes configuration for various sanitizers:
* **ASAN**: Address Sanitizer for memory errors `[.bazelrc:5-10]()`.
* **TSAN**: Thread Sanitizer for data races `[.bazelrc:12-17]()`.
* **UBSAN**: Undefined Behavior Sanitizer `[.bazelrc:26-31]()`.

Sources: `[.github/workflows/valgrind.yml:40-46]()`, `[.github/workflows/valgrind.yml:89-97]()`, `[.bazelrc:5-31]()`

## Multi-Language Example Programs

HiGHS provides extensive examples demonstrating how to interface with the solver across C, C++, Python, C#, and Fortran.

### C and C++ Examples
The C++ interface uses the `Highs` class `[examples/call_highs_from_cpp.cpp:93]()`. The C interface provides wrappers like `Highs_lpCall` and `Highs_mipCall`.

* **C Minimal**: `[examples/call_highs_from_c_minimal.c:100-104]()` demonstrates the direct `Highs_lpCall` for LP problems.
* **C++ Example**: `[examples/call_highs_from_cpp.cpp:72-114]()` shows populating a `HighsModel` and executing `highs.run()`.
* **MIP in C**: `[examples/call_highs_from_c_minimal.c:165-168]()` shows solving a model as a MIP using `Highs_mipCall` with an integrality array.

### Python Interface (`highspy`)
The Python interface supports both high-level modeling and low-level data structures.

* **Numpy Integration**: `[examples/call_highs_from_python.py:41-53]()` shows defining a `HighsLp` instance using Numpy arrays for `a_matrix_.start_`, `index_`, and `value_`.
* **Fluent API**: `[examples/minimal.py:3-11]()` demonstrates a simplified modeling approach with `addVariable`, `addConstrs`, and `minimize`.
* **Branch-and-Price**: `[examples/branch-and-price.py:118-141]()` illustrates an advanced usage of the Python API for column generation in bin packing.
* **Quadratic Models**: `[examples/call_highs_from_python.py:110-113]()` shows passing Hessian data for QP problems.

### C# and .NET
The build system generates a `Highs.Native` NuGet package `[cmake/dotnet.cmake:9]()`. It targets multiple frameworks including `netstandard2.1` and `net6.0` `[cmake/dotnet.cmake:48-56]()`. The C# API file `highs_csharp_api.cs` is copied to the project directory during build `[cmake/dotnet.cmake:87-88]()`.

Sources: `[examples/call_highs_from_c_minimal.c:165-168]()`, `[examples/call_highs_from_python.py:97-113]()`, `[cmake/dotnet.cmake:9-72]()`, `[examples/minimal.py:1-12]()`

## Parallel Task Executor

HiGHS includes a custom task executor for multi-threaded solving, providing primitives like `parallel::for_each`, `parallel::spawn`, and `parallel::sync`.

### Task Execution Architecture

```mermaid
graph TD
    subgraph "highs::parallel namespace"
        HTE["HighsTaskExecutor"]
        PS["spawn()"]
        PF["for_each()"]
        PSY["sync()"]
        INIT["initialize_scheduler()"]
    end

    subgraph "Implementation Entities"
        SD["HighsSplitDeque"]
        THREAD["std::thread"]
    end

    INIT --> HTE
    HTE --> PF
    HTE --> PS
    PS --> PSY
    HTE --> SD
    SD --> THREAD
```

* **Scheduler Initialization**: The scheduler must be initialized with the desired number of threads using `parallel::initialize_scheduler(numThreads)` `[check/TestHighsParallel.cpp:224]()`.
* **Parallel Loops**: `parallel::for_each` is used to parallelize independent iterations, such as in matrix multiplication `[check/TestHighsParallel.cpp:136-142]()`.
* **Task Spawning**: `parallel::spawn` allows for asynchronous task execution, used for recursive algorithms like Fibonacci `[check/TestHighsParallel.cpp:27-30]()`.
* **Synchronization**: `parallel::sync()` is used to wait for all spawned tasks in the current scope to complete `[check/TestHighsParallel.cpp:35]()`.
* **Shutdown**: Resources are released via `HighsTaskExecutor::shutdown()` `[check/TestHighsParallel.cpp:223]()`.

Sources: `[highs/parallel/HighsTaskExecutor.h]()`, `[highs/parallel/HighsParallel.h]()`, `[check/TestHighsParallel.cpp:27-41]()`, `[check/TestHighsParallel.cpp:136-168]()`, `[check/TestHighsParallel.cpp:223-228]()`

## Contribution Guidelines

HiGHS is open source for distribution, but core solver contributions are primarily managed by the HiGHS team.

* **Branching**: All pull requests must be made to the `latest` branch `[CONTRIBUTING.md:25-26]()`.
* **Scope**: External contributions are primarily encouraged for interfaces and documentation `[CONTRIBUTING.md:22-23]()`.
* **AI Policy**: AI-generated pull requests are not accepted due to review resource constraints `[CONTRIBUTING.md:29-31]()`.
* **Contact**: Technical leads are Julian Hall (Solvers) and Ivet Galabova (Build/Interfaces) `[CONTRIBUTING.md:11-12]()`.
* **Code of Conduct**: Participants are expected to uphold the HiGHS Code of Conduct `[CONTRIBUTING.md:7]()`.

Sources: `[CONTRIBUTING.md:1-32]()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-nuget-package.yml](.github/workflows/build-nuget-package.yml)
- [.github/workflows/test-nuget-macos.yml](.github/workflows/test-nuget-macos.yml)
- [.github/workflows/test-nuget-package.yml](.github/workflows/test-nuget-package.yml)
- [.github/workflows/test-nuget-ubuntu.yml](.github/workflows/test-nuget-ubuntu.yml)
- [.github/workflows/test-nuget-win.yml](.github/workflows/test-nuget-win.yml)
- [FEATURES.md](FEATURES.md)
- [README.md](README.md)
- [Version.txt](Version.txt)
- [app/HighsRuntimeOptions.h](app/HighsRuntimeOptions.h)
- [app/RunHighs.cpp](app/RunHighs.cpp)
- [check/TestCAPI.c](check/TestCAPI.c)
- [check/TestFortranAPI.f90](check/TestFortranAPI.f90)
- [check/TestIis.cpp](check/TestIis.cpp)
- [check/TestIpm.cpp](check/TestIpm.cpp)
- [check/TestMipSolver.cpp](check/TestMipSolver.cpp)
- [check/TestPdlp.cpp](check/TestPdlp.cpp)
- [check/TestPresolve.cpp](check/TestPresolve.cpp)
- [check/instances/gesa2.mps](check/instances/gesa2.mps)
- [check/instances/issue-2388.lp](check/instances/issue-2388.lp)
- [docs/src/guide/further.md](docs/src/guide/further.md)
- [docs/src/interfaces/cpp/library.md](docs/src/interfaces/cpp/library.md)
- [docs/src/interfaces/csharp.md](docs/src/interfaces/csharp.md)
- [docs/src/options/definitions.md](docs/src/options/definitions.md)
- [docs/src/parallel.md](docs/src/parallel.md)
- [docs/src/solvers.md](docs/src/solvers.md)
- [docs/src/terminology.md](docs/src/terminology.md)
- [examples/call_highs_from_c.c](examples/call_highs_from_c.c)
- [examples/call_highs_from_csharp.cs](examples/call_highs_from_csharp.cs)
- [examples/call_highs_from_fortran.f90](examples/call_highs_from_fortran.f90)
- [highs/Highs.h](highs/Highs.h)
- [highs/interfaces/highs_c_api.cpp](highs/interfaces/highs_c_api.cpp)
- [highs/interfaces/highs_c_api.h](highs/interfaces/highs_c_api.h)
- [highs/lp_data/HConst.h](highs/lp_data/HConst.h)
- [highs/lp_data/HStruct.h](highs/lp_data/HStruct.h)
- [highs/lp_data/Highs.cpp](highs/lp_data/Highs.cpp)
- [highs/lp_data/HighsIis.cpp](highs/lp_data/HighsIis.cpp)
- [highs/lp_data/HighsIis.h](highs/lp_data/HighsIis.h)
- [highs/lp_data/HighsInterface.cpp](highs/lp_data/HighsInterface.cpp)
- [highs/lp_data/HighsLpSolverObject.h](highs/lp_data/HighsLpSolverObject.h)
- [highs/lp_data/HighsOptions.cpp](highs/lp_data/HighsOptions.cpp)
- [highs/lp_data/HighsOptions.h](highs/lp_data/HighsOptions.h)
- [highs/mip/HighsLpRelaxation.cpp](highs/mip/HighsLpRelaxation.cpp)
- [highs/mip/HighsLpRelaxation.h](highs/mip/HighsLpRelaxation.h)
- [highs/mip/HighsMipSolver.cpp](highs/mip/HighsMipSolver.cpp)
- [highs/mip/HighsMipSolver.h](highs/mip/HighsMipSolver.h)
- [highs/mip/HighsMipSolverData.cpp](highs/mip/HighsMipSolverData.cpp)
- [highs/mip/HighsMipSolverData.h](highs/mip/HighsMipSolverData.h)
- [highs/mip/HighsPrimalHeuristics.cpp](highs/mip/HighsPrimalHeuristics.cpp)
- [highs/pdlp/cupdlp/cupdlp_defs.h](highs/pdlp/cupdlp/cupdlp_defs.h)
- [highs/pdlp/cupdlp/cupdlp_restart.c](highs/pdlp/cupdlp/cupdlp_restart.c)
- [highs/pdlp/cupdlp/cupdlp_step.c](highs/pdlp/cupdlp/cupdlp_step.c)
- [highs/pdlp/hipdlp/pdhg.cc](highs/pdlp/hipdlp/pdhg.cc)
- [highs/pdlp/hipdlp/pdhg.cu](highs/pdlp/hipdlp/pdhg.cu)
- [highs/pdlp/hipdlp/pdhg.hpp](highs/pdlp/hipdlp/pdhg.hpp)
- [highs/pdlp/hipdlp/pdlp_gpu_debug.hpp](highs/pdlp/hipdlp/pdlp_gpu_debug.hpp)
- [highs/presolve/HPresolve.cpp](highs/presolve/HPresolve.cpp)
- [highs/presolve/HPresolve.h](highs/presolve/HPresolve.h)
- [highs/simplex/HApp.h](highs/simplex/HApp.h)
- [highs/util/HighsLinearSumBounds.cpp](highs/util/HighsLinearSumBounds.cpp)
- [highs/util/HighsLinearSumBounds.h](highs/util/HighsLinearSumBounds.h)
- [meson.build](meson.build)
- [nuget/README.md](nuget/README.md)

</details>



This glossary defines codebase-specific terms, abbreviations, and domain concepts used within HiGHS. It provides technical details on implementation and links to core classes and data structures.

## Core Optimization Concepts

### HighsLp
The fundamental data structure representing a Linear Programming (LP) model. It stores the objective function, column/row bounds, and the constraint matrix in sparse format.
*   **Implementation:** It includes `num_col_`, `num_row_`, `col_cost_`, and a `HighsSparseMatrix` `a_matrix_` [highs/lp_data/HighsInterface.cpp:26-68]().
*   **Integrality:** For Mixed-Integer Programming (MIP), it uses the `integrality_` vector of `HighsVarType` [highs/lp_data/HighsInterface.cpp:34-50]().

### HighsModel
A container that extends `HighsLp` to include Quadratic Programming (QP) data via a Hessian matrix.
*   **Implementation:** Combines `HighsLp` and `HighsHessian` [highs/lp_data/HighsInterface.cpp:26-27]().
*   **Data Flow:** Passed to the solver and cleared via `Highs::clearModel` [highs/lp_data/Highs.cpp:63-68]().

### IIS (Irreducible Infeasible Subset)
A minimal subset of constraints and variable bounds that is infeasible, but becomes feasible if any one member is removed.
*   **Calculation:** Computed using the `Highs::getIis` method and managed within the `iis_` member of the `Highs` class [highs/lp_data/Highs.cpp:128-129]().

## Solver Components

### HiPO (Highs Interior Point Optimizer)
The primary interior point solver for LP and convex QP problems.
*   **Capabilities:** Handles convex QPs and can now be used from `highspy` [FEATURES.md:29-33]().
*   **Performance:** Features faster handling of free variables and triangular solves [FEATURES.md:34-37]().

### PDLP (Primal-Dual Hybrid Gradient)
A first-order solver suitable for very large-scale linear programming problems, often accelerated via GPU (CUDA).
*   **Implementation:** Core logic in `PDLPSolver` [highs/pdlp/hipdlp/pdhg.cc:37]().
*   **Preprocessing:** Uses a specific `cupdlp` formulation that adds slack variables for bounds [highs/pdlp/hipdlp/pdhg.cc:152-158]().

### HEkk
The name used internally for the Highs Simplex solver (Dual and Primal).
*   **Implementation:** Found in the `simplex` directory [highs/lp_data/Highs.cpp:35]().
*   **Instance Management:** Managed within the `Highs` class via `ekk_instance_` [highs/lp_data/Highs.cpp:74]().

## Presolve and MIP Terms

### HPresolve
The component responsible for reducing model size before solving by removing redundant constraints and variables.
*   **Implementation:** The `HPresolve` class [highs/presolve/HPresolve.cpp:45]().
*   **Reductions:** Includes singleton row/column removal, bound propagation, and substitution [highs/presolve/HPresolve.cpp:128-135]().

### Probing
A technique used in MIP presolve where variables are temporarily fixed to their bounds to derive implications and tighter bounds.
*   **Implementation:** Tracked in `HPresolve` using `numProbes` and `probingContingent` [highs/presolve/HPresolve.cpp:153-158]().

### Solution Source
A classification of where a MIP solution originated (e.g., heuristics, branching, or external).
*   **Implementation:** Defined via constants like `kSolutionSourceHeuristic` or `kSolutionSourceBranching` and converted to strings in `HighsMipSolverData::solutionSourceToString` [highs/mip/HighsMipSolverData.cpp:87-162]().

## Mapping: Natural Language to Code Entity

The following diagram bridges conceptual solver operations to the specific C++ entities that implement them.

**System Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ModelDefinition"]
        B["OptimizationRun"]
        C["PresolveLogic"]
        D["MIPHeuristics"]
    end

    subgraph "CodeEntitySpace"
        A --> LP["HighsLp (lp_data/HighsLp.h)"]
        A --> MODEL["HighsModel (lp_data/HighsModel.h)"]
        B --> RUN["Highs::run() (lp_data/Highs.cpp)"]
        B --> MIP["HighsMipSolver (mip/HighsMipSolver.cpp)"]
        C --> PRE["HPresolve (presolve/HPresolve.cpp)"]
        D --> HEUR["HighsPrimalHeuristics (mip/HighsPrimalHeuristics.cpp)"]
    end
```
Sources: [highs/lp_data/Highs.cpp:139-140](), [highs/mip/HighsMipSolver.cpp:95-107](), [highs/presolve/HPresolve.cpp:45-72](), [highs/mip/HighsMipSolverData.cpp:22-31]().

## Data Flow and Solver State

The diagram below illustrates the flow of data from model input through presolve into the core solvers.

**Optimization Data Flow**
```mermaid
graph LR
    Input["Highs::readModel"] --> HighsClass["HighsInstance"]
    HighsClass --> Presolve["HPresolve::okSetInput"]
    Presolve --> ReducedModel["PresolvedModel"]
    
    ReducedModel --> Simplex["HEkk (Simplex)"]
    ReducedModel --> IPM["IpxWrapper (Interior Point)"]
    ReducedModel --> PDLP["PDLPSolver (First-order)"]
    
    Simplex --> Solution["HighsSolution"]
    IPM --> Solution
    PDLP --> Solution
```
Sources: [highs/lp_data/Highs.cpp:58-75](), [highs/presolve/HPresolve.cpp:70-75](), [highs/lp_data/Highs.cpp:114-140](), [highs/lp_data/Highs.cpp:24-35]().

## Technical Abbreviations

| Abbreviation | Full Term | Description | Relevant File |
| :--- | :--- | :--- | :--- |
| **CSC** | Compressed Sparse Column | Standard matrix storage format for LP columns. | [highs/presolve/HPresolve.cpp:110-112]() |
| **CSR** | Compressed Sparse Row | Matrix storage format used for row-wise operations. | [highs/presolve/HPresolve.cpp:106-108]() |
| **KKT** | Karush-Kuhn-Tucker | Conditions for optimality in mathematical programming. | [highs/lp_data/Highs.cpp:28]() |
| **MPS** | Mathematical Programming System | Standard file format for defining optimization models. | [app/RunHighs.cpp:76-78]() |
| **PDHG** | Primal-Dual Hybrid Gradient | The underlying algorithm for the PDLP solver. | [highs/pdlp/hipdlp/pdhg.cc:11]() |
| **IIS** | Irreducible Infeasible Subset | Minimal subset of constraints causing infeasibility. | [highs/lp_data/Highs.cpp:128]() |

Sources: [highs/presolve/HPresolve.cpp:106-112](), [highs/lp_data/Highs.cpp:28](), [app/RunHighs.cpp:76-78](), [highs/pdlp/hipdlp/pdhg.cc:11](), [highs/lp_data/Highs.cpp:128]().