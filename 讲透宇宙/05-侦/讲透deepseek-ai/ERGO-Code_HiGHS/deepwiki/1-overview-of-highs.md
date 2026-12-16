<!-- source: DeepWiki mcp.deepwiki.com · repo ERGO-Code/HiGHS · page 1 Overview of HiGHS · fetched 2026-11-19 -->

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

