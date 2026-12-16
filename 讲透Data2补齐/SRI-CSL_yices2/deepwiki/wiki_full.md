# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [Makefile.build](Makefile.build)
- [configure.ac](configure.ac)
- [doc/GMP](doc/GMP)
- [doc/LINUX](doc/LINUX)
- [doc/NOTES](doc/NOTES)
- [doc/SOLARIS8](doc/SOLARIS8)
- [doc/YICES-LANGUAGE](doc/YICES-LANGUAGE)
- [doc/manual/manual.bib](doc/manual/manual.bib)
- [doc/manual/manual.tex](doc/manual/manual.tex)
- [doc/manual/toplevel-arch.pdf](doc/manual/toplevel-arch.pdf)
- [doc/manual/toplevel-arch.svg](doc/manual/toplevel-arch.svg)
- [doc/manual/yices2-arch.pdf](doc/manual/yices2-arch.pdf)
- [doc/manual/yices2-arch.svg](doc/manual/yices2-arch.svg)
- [doc/sphinx/source/_templates/layout.html](doc/sphinx/source/_templates/layout.html)
- [doc/sphinx/source/_templates/localtoc.html](doc/sphinx/source/_templates/localtoc.html)
- [doc/sphinx/source/_templates/relations.html](doc/sphinx/source/_templates/relations.html)
- [doc/sphinx/source/_templates/searchbox.html](doc/sphinx/source/_templates/searchbox.html)
- [etc/NOTICES](etc/NOTICES)
- [etc/README.source](etc/README.source)
- [etc/lgpl-3.0.txt](etc/lgpl-3.0.txt)
- [make.include.in](make.include.in)
- [src/Makefile](src/Makefile)
- [src/api/yices_api.c](src/api/yices_api.c)
- [src/api/yices_api_lock_free.h](src/api/yices_api_lock_free.h)
- [src/api/yices_error.c](src/api/yices_error.c)
- [src/context/context.h](src/context/context.h)
- [src/context/context_solver.c](src/context/context_solver.c)
- [src/include/yices.h](src/include/yices.h)
- [src/include/yices_types.h](src/include/yices_types.h)
- [src/solvers/cdcl/smt_core.c](src/solvers/cdcl/smt_core.c)
- [src/solvers/cdcl/smt_core.h](src/solvers/cdcl/smt_core.h)
- [src/solvers/cdcl/smt_core_printer.c](src/solvers/cdcl/smt_core_printer.c)
- [tests/regress/mcsat/nra/assumptions/issue296.smt2](tests/regress/mcsat/nra/assumptions/issue296.smt2)
- [tests/regress/mcsat/nra/assumptions/issue296.smt2.gold](tests/regress/mcsat/nra/assumptions/issue296.smt2.gold)
- [utils/gmp_version](utils/gmp_version)
- [utils/lib_name](utils/lib_name)
- [utils/yices_version](utils/yices_version)

</details>



Yices2 is an SMT (Satisfiability Modulo Theories) solver developed by SRI International's Computer Science Laboratory. It determines the satisfiability of logical formulas in various theories including arithmetic, bitvectors, uninterpreted functions, and arrays. This document provides a high-level overview of Yices2's architecture, components, and capabilities. For more detailed information about installation, see [Installation and Build Process](#1.1), and for supported logics, see [Supported Logics and Theories](#1.2).

## Architecture Overview

Yices2 employs a layered architecture that integrates multiple solving approaches. At a high level, it consists of:

1. **Frontend interfaces** - API, parsers for different input formats
2. **Context management** - handling assertions, contexts, and solver configuration
3. **Core solvers** - CDCL-based SAT solving and MCSAT (Model-Constructing Satisfiability)
4. **Theory solvers** - specialized solvers for different theories
5. **Model construction** - generating and representing models for satisfiable formulas

Here's a diagram showing the high-level architecture:

```mermaid
graph TD
    User["User/Application"] --> API["Yices API"]
    User --> SMT2["SMT-LIB 2.0 Frontend"]
    User --> SMT1["SMT-LIB 1.2 Frontend"]
    User --> YicesLang["Yices Language Frontend"]
    
    API --> Context["Context Manager"]
    SMT2 --> Context
    SMT1 --> Context
    YicesLang --> Context
    
    Context --> TermManager["Term Manager"]
    Context --> TypeSystem["Type System"]
    Context --> SolverCore["Solver Core"]
    
    SolverCore --> CDCL["CDCL SAT Solver"]
    SolverCore --> MCSAT["MCSAT Solver"]
    
    CDCL <--> TheorySolvers["Theory Solvers"]
    MCSAT <--> Plugins["MCSAT Plugins"]
    
    TheorySolvers --> Egraph["Egraph/UF Solver"]
    TheorySolvers --> Simplex["Simplex/Arithmetic"]
    TheorySolvers --> BVSolver["BitVector Solver"]
    TheorySolvers --> FunSolver["Function/Array Solver"]
    
    Plugins --> BoolPlugin["Boolean Plugin"]
    Plugins --> UFPlugin["UF Plugin"]
    Plugins --> BVPlugin["BitVector Plugin"]
    Plugins --> NRAPlugin["Non-linear Arithmetic"]
    Plugins --> ITEPlugin["ITE Plugin"]
```

Sources:
- [src/Makefile:87-98](src/Makefile:87-98)
- [doc/NOTES:22-56](doc/NOTES:22-56)
- [doc/manual/manual.tex:63-79](doc/manual/manual.tex:63-79)

## Core Components

### Term and Type System

The term and type system is the foundation of Yices2, providing the internal representation for all formulas. It includes:

- **Term Manager**: Handles creation, normalization, and management of terms
- **Type System**: Supports a rich type language including boolean, integer, real, bitvector, tuple, and function types
- **Term Operations**: Provides term manipulation, substitution, and simplification

```mermaid
flowchart LR
    User(["User Input"]) --> Parser["Parser"]
    Parser --> Terms["Term Representation"]
    Terms --> Context["Context"]
    Context --> Internalize["Internalization"]
    Internalize --> SAT["SAT Solver Core"]
    Internalize --> Theories["Theory Solvers"]
    
    SAT <--> Theories
    SAT --> Result["Result: SAT/UNSAT"]
    Theories --> Model["Model Construction"]
    
    subgraph "Term Processing"
        Parser
        Terms
    end
    
    subgraph "Solving Process"
        Context
        Internalize
        SAT
        Theories
    end
    
    subgraph "Results"
        Result
        Model
    end
```

Sources:
- [src/terms/term_manager.c](src/terms/term_manager.c)
- [src/terms/types.c](src/terms/types.c)
- [src/terms/terms.c](src/terms/terms.c)
- [src/api/yices_api.c:1073-1076](src/api/yices_api.c:1073-1076)

### Context Management

The context is the central component that coordinates the entire solving process:

- **Assertion Management**: Handles adding and tracking assertions
- **Push/Pop Operations**: Supports backtracking through nested scopes
- **Solver Coordination**: Manages communication between the core SAT solver and theory solvers
- **Preprocessing and Simplification**: Applies simplifications to assertions before solving

Sources:
- [src/context/context.h:22-66](src/context/context.h:22-66)
- [src/context/context_solver.c:19-25](src/context/context_solver.c:19-25)
- [src/api/yices_api.c:1117-1127](src/api/yices_api.c:1117-1127)

## Solving Approaches

Yices2 implements two main solving approaches:

### CDCL-based SAT Solving

The Conflict-Driven Clause Learning (CDCL) approach is the traditional SMT solving method:

- **SAT Core**: Manages boolean reasoning and conflict resolution
- **Theory Solvers Integration**: Communicates with theory solvers using the DPLL(T) framework
- **Conflict Analysis**: Learns new clauses from conflicts to prune the search space

```mermaid
graph TD
    Context["context_t"] --> Core["smt_core_t"]
    
    Core <--> Egraph["egraph_t"]
    Core <--> Simplex["simplex_solver_t"]
    Core <--> BVSolver["bv_solver_t"]
    Core <--> FunSolver["fun_solver_t"]
    
    Egraph --> UFTheory["Uninterpreted Functions"]
    Egraph <--> Simplex
    Egraph <--> BVSolver
    Egraph <--> FunSolver
    
    Simplex --> LRA["Linear Real Arithmetic"]
    Simplex --> LIA["Linear Integer Arithmetic"]
    
    BVSolver --> BitBlaster["Bit Blaster"]
    BVSolver --> BVPolyCompiler["BV Poly Compiler"]
    BVSolver --> BVCDAG["BV DAG Representation"]
    
    FunSolver --> ArrayTheory["Array Theory"]
    
    Context --> ModelGen["Model Generation"]
```

Sources:
- [src/solvers/cdcl/smt_core.h:19-43](src/solvers/cdcl/smt_core.h:19-43)
- [src/solvers/cdcl/smt_core.c:19-22](src/solvers/cdcl/smt_core.c:19-22)
- [src/context/context_solver.c:362-447](src/context/context_solver.c:362-447)

### MCSAT Solver

The Model-Constructing Satisfiability (MCSAT) solver is a newer approach particularly effective for non-linear arithmetic:

- **Plugin-Based Architecture**: Different theories are handled by specialized plugins
- **Assignment Trail**: Maintains a trail of assignments to both boolean and theory variables
- **Explanation Generation**: Creates explanations for conflicts in theory-specific ways
- **Model Construction**: Builds models incrementally during the search process

```mermaid
graph TD
    MCSAT["MCSAT Solver"] --> Trail["Assignment Trail"]
    MCSAT --> VarDB["Variable Database"]
    MCSAT --> Plugins["Plugin System"]
    
    VarDB --> Terms["Term Manager"]
    
    Plugins --> BoolPlugin["Boolean Plugin"]
    Plugins --> UFPlugin["UF Plugin"]
    Plugins --> BVPlugin["BitVector Plugin"]
    Plugins --> NRAPlugin["Non-linear Arithmetic"]
    
    BoolPlugin --> Propagation["Boolean Propagation"]
    UFPlugin --> EQGraph["Equality Graph"]
    BVPlugin --> BVExplainer["BV Explainer"]
    NRAPlugin --> PolyConstraint["Polynomial Constraints"]
    
    Trail --> Decision["Decision Making"]
    Trail --> Conflict["Conflict Detection"]
    Trail --> Explanation["Explanation Generation"]
    
    BVExplainer --> ArithExp["Arithmetic Explainer"]
    BVExplainer --> EqExtCon["Equality+Congruence"]
    BVExplainer --> FullBVSAT["Full BV SAT"]
    
    NRAPlugin --> FeasibleSetDB["Feasible Set DB"]
    NRAPlugin --> LibPoly["LibPoly Integration"]
```

Sources:
- [src/Makefile:340-398](src/Makefile:340-398)
- [src/mcsat/solver.c](src/mcsat/solver.c)
- [doc/manual/manual.tex:569-588](doc/manual/manual.tex:569-588)

## Interfaces and API

Yices2 provides multiple interfaces for users:

- **C API**: The primary programmatic interface
- **SMT-LIB 2.0**: Support for the standard SMT-LIB 2.0 input format
- **SMT-LIB 1.2**: Support for the older SMT-LIB 1.2 format
- **Yices Language**: A custom input language with extended features
- **Language Bindings**: Wrappers for Python, Java, Go, and OCaml

The C API is organized into functions for:
- Type construction and manipulation
- Term construction and manipulation
- Context operations
- Model construction and querying

Sources:
- [src/include/yices.h:133-1172](src/include/yices.h:133-1172)
- [src/api/yices_api.c:19-28](src/api/yices_api.c:19-28)
- [doc/manual/manual.tex:206-224](doc/manual/manual.tex:206-224)
- [doc/manual/manual.tex:232-259](doc/manual/manual.tex:232-259)

## Supported Logics and Theories

Yices2 supports a wide range of SMT-LIB logics:

| Logic | Description | Support |
|-------|-------------|---------|
| QF_UF | Quantifier-free uninterpreted functions | Yes |
| QF_LIA | Quantifier-free linear integer arithmetic | Yes |
| QF_LRA | Quantifier-free linear real arithmetic | Yes |
| QF_NIA | Quantifier-free non-linear integer arithmetic | Yes (MCSAT) |
| QF_NRA | Quantifier-free non-linear real arithmetic | Yes (MCSAT) |
| QF_BV | Quantifier-free bitvectors | Yes |
| QF_ABV | Quantifier-free arrays and bitvectors | Yes |
| QF_AUFBV | Quantifier-free arrays, uninterpreted functions, bitvectors | Yes |
| UF | Uninterpreted functions with quantifiers | Yes |

Additionally, Yices2 supports:
- Tuple types and operations
- Enumeration types
- Extended array operations beyond the SMT-LIB standard

Sources:
- [doc/manual/manual.tex:261-388](doc/manual/manual.tex:261-388)
- [doc/YICES-LANGUAGE:22-104](doc/YICES-LANGUAGE:22-104)
- [src/Makefile:93-98](src/Makefile:93-98)

## Build System and Configuration

Yices2 uses a modular build system that allows selecting different compilation options:

- Optional MCSAT support (required for non-linear arithmetic)
- Thread-safe API option
- Support for third-party SAT solvers
- Cross-platform support (Linux, macOS, Windows)

The build system is based on GNU Make and autoconf, with platform-specific configurations.

Sources:
- [Makefile:38-62](Makefile:38-62)
- [Makefile.build:21-45](Makefile.build:21-45)
- [configure.ac:18-34](configure.ac:18-34)
- [doc/manual/manual.tex:497-569](doc/manual/manual.tex:497-569)

---

# Page: Installation and Build Process

# Installation and Build Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [Makefile.build](Makefile.build)
- [configure.ac](configure.ac)
- [doc/GMP](doc/GMP)
- [doc/LINUX](doc/LINUX)
- [doc/NOTES](doc/NOTES)
- [doc/SOLARIS8](doc/SOLARIS8)
- [doc/sphinx/source/_templates/layout.html](doc/sphinx/source/_templates/layout.html)
- [doc/sphinx/source/_templates/localtoc.html](doc/sphinx/source/_templates/localtoc.html)
- [doc/sphinx/source/_templates/relations.html](doc/sphinx/source/_templates/relations.html)
- [doc/sphinx/source/_templates/searchbox.html](doc/sphinx/source/_templates/searchbox.html)
- [etc/NOTICES](etc/NOTICES)
- [etc/README.source](etc/README.source)
- [etc/lgpl-3.0.txt](etc/lgpl-3.0.txt)
- [make.include.in](make.include.in)
- [src/Makefile](src/Makefile)
- [src/api/yices_api.c](src/api/yices_api.c)
- [src/api/yices_api_lock_free.h](src/api/yices_api_lock_free.h)
- [src/api/yices_error.c](src/api/yices_error.c)
- [src/context/context.h](src/context/context.h)
- [src/context/context_solver.c](src/context/context_solver.c)
- [src/include/yices.h](src/include/yices.h)
- [src/include/yices_types.h](src/include/yices_types.h)
- [src/solvers/cdcl/smt_core.c](src/solvers/cdcl/smt_core.c)
- [src/solvers/cdcl/smt_core.h](src/solvers/cdcl/smt_core.h)
- [src/solvers/cdcl/smt_core_printer.c](src/solvers/cdcl/smt_core_printer.c)
- [tests/regress/mcsat/nra/assumptions/issue296.smt2](tests/regress/mcsat/nra/assumptions/issue296.smt2)
- [tests/regress/mcsat/nra/assumptions/issue296.smt2.gold](tests/regress/mcsat/nra/assumptions/issue296.smt2.gold)
- [utils/gmp_version](utils/gmp_version)
- [utils/lib_name](utils/lib_name)
- [utils/yices_version](utils/yices_version)

</details>



This document describes how to install Yices2 from source or pre-built binaries. It covers the build configuration options, dependencies, and platform-specific considerations for successfully compiling and installing Yices.

## Overview of Installation Options

Yices can be installed in several ways:

1. **Pre-built binary distributions** - The easiest option for most users
2. **Building from source** - When you need customizations or the latest features
3. **Building static versions** - For deployments that include the GMP library

The build system is based on autoconf/automake and supports various platforms including Linux, macOS, Windows (via Cygwin/MinGW), Solaris, FreeBSD, and NetBSD.

## System Requirements

### Dependencies

* **Required**:
  * GMP (GNU Multiple Precision Arithmetic Library)
  * C compiler compatible with C99 standard
  * GNU make
  * gperf version 3.0 or higher

* **Optional**:
  * For MCSAT support (nonlinear arithmetic): libpoly

### Platform Compatibility

Yices has been tested on:
* Linux (32-bit and 64-bit)
* macOS (Intel and Apple Silicon)
* Windows (via Cygwin or MinGW)
* FreeBSD, NetBSD
* Solaris

Sources: [configure.ac:42-60](), [src/Makefile:20-53](), [Makefile:28-77]()

## Build System Architecture

```mermaid
flowchart TD
    configure["./configure\n(Detect system & set options)"] --> makeInclude["configs/make.include.{ARCH}"]
    makeInclude --> makefile["Makefile\n(Top-level build rules)"]
    makeInclude --> makefileBuild["Makefile.build\n(Detailed build rules)"]
    makefile --> makefileBuild
    
    makefileBuild --> srcMakefile["src/Makefile\n(Source compilation rules)"]
    
    srcMakefile --> |"make obj"| objFiles["Object Files\n(build/{ARCH}/obj)"]
    srcMakefile --> |"make static-obj"| staticObjFiles["Static Object Files\n(build/{ARCH}/static_obj)"]
    
    objFiles --> |"make lib"| dynamicLib["Dynamic Libraries\n(build/{ARCH}/lib)"]
    staticObjFiles --> |"make static-lib"| staticLib["Static Libraries\n(build/{ARCH}/static_lib)"]
    
    dynamicLib --> |"make bin"| binaries["Binaries\n(build/{ARCH}/bin)"]
    staticLib --> |"make static-bin"| staticBinaries["Static Binaries\n(build/{ARCH}/static_bin)"]
    
    binaries --> |"make dist"| distDir["Distribution Directory\n(build/{ARCH}/dist)"]
    staticBinaries --> |"make static-dist"| staticDistDir["Static Distribution Directory\n(build/{ARCH}/static_dist)"]
    
    distDir --> |"make tarfile"| tarball["Binary Distribution Tarball"]
    staticDistDir --> |"make static-tarfile"| staticTarball["Static Binary Distribution Tarball"]
    
    tarball --> |"make install"| installed["Installed Yices"]
    staticTarball --> |"make install"| installed
```

Sources: [Makefile:21-43](), [Makefile.build:23-167](), [src/Makefile:86-205]()

## Building from Source

### Obtaining the Source Code

You can get the source code from GitHub:

```bash
git clone https://github.com/SRI-CSL/yices2.git
cd yices2
```

### Configuration

Run the configure script to detect your system and generate the necessary build files:

```bash
./configure
```

Common configuration options:

| Option | Description |
|--------|-------------|
| `--prefix=PATH` | Set installation prefix (default: /usr/local) |
| `--with-static-gmp=PATH` | Specify path to static GMP library |
| `--with-static-libpoly=PATH` | Specify path to static libpoly library |
| `--enable-mcsat` | Enable MCSAT solver for nonlinear arithmetic |
| `--enable-thread-safety` | Enable thread-safe build of the library |

Sources: [configure.ac:226-272](), [configure.ac:443-490]()

### Build Process

```mermaid
flowchart TD
    srcDirs["Source Directories\nsrc/{utils, terms, solvers, etc.}"]
    
    srcDirs --> |"Configure with\n./configure"| buildDir["Build Directory\nbuild/{ARCH}-{MODE}"]
    
    buildDir --> dynObj["Dynamic Objects\nbuild/{ARCH}-{MODE}/obj"]
    buildDir --> staticObj["Static Objects\nbuild/{ARCH}-{MODE}/static_obj"]
    
    dynObj --> dynLib["Dynamic Library\nbuild/{ARCH}-{MODE}/lib/libyices.{so|dylib|dll}"]
    staticObj --> staticLib["Static Library\nbuild/{ARCH}-{MODE}/static_lib/libyices.a"]
    
    dynLib --> binaries["Binaries\nbuild/{ARCH}-{MODE}/bin/{yices,yices-smt2,etc.}"]
    staticLib --> staticBin["Static Binaries\nbuild/{ARCH}-{MODE}/static_bin/{yices,yices-smt2,etc.}"]
    
    binaries --> dist["Distribution\nbuild/{ARCH}-{MODE}/dist"]
    staticBin --> staticDist["Static Distribution\nbuild/{ARCH}-{MODE}/static_dist"]
    
    dist --> tarball["Tarball\ndistributions/yices-{VERSION}-{ARCH}.tar.gz"]
    staticDist --> staticTarball["Static Tarball\ndistributions/yices-{VERSION}-{ARCH}-static-gmp.tar.gz"]
```

Sources: [src/Makefile:63-113](), [Makefile.build:127-143]()

### Common Make Targets

The build system supports various targets:

| Target | Description |
|--------|-------------|
| `make` or `make dist` | Build dynamic libraries and executables |
| `make static-dist` | Build static libraries and executables |
| `make obj` | Build object files only |
| `make lib` | Build dynamic libraries |
| `make static-lib` | Build static libraries |
| `make bin` | Build executables |
| `make static-bin` | Build static executables |
| `make install` | Install Yices into the system |
| `make check` | Run regression tests |
| `make binary-distribution` | Create a binary distribution tarball |
| `make static-distribution` | Create a static binary distribution tarball |

To specify the build mode, use the `MODE` parameter:

```bash
make MODE=release
make MODE=debug
```

Sources: [Makefile:230-306](), [Makefile.build:396-459]()

### Build Modes

| Mode | Description |
|------|-------------|
| `release` | Optimized build with -O3 (default) |
| `debug` | Debug build with -g |
| `devel` | Development build with -O3 -g |
| `profile` | For profiling with -pg |
| `gcov` | For code coverage analysis |
| `sanitize` | With -fsanitize=address,undefined |
| `valgrind` | Optimized with debug symbols for valgrind |
| `gperftools` | For use with Google performance tools |

Sources: [src/Makefile:804-848]()

## Installation

### Standard Installation

After building, you can install Yices:

```bash
make install
```

By default, this installs to `/usr/local/`. You can specify a different prefix:

```bash
make install prefix=/your/custom/path
```

### Platform-Specific Installations

The installation process varies slightly depending on your platform:

```mermaid
flowchart LR
    make["`make install`"] --> detect{"Detect Platform"}
    
    detect --> linux["Linux Installation\n- Creates symlinks: libyices.so → libyices.so.X.Y.Z\n- Installs to prefix/bin, prefix/lib, prefix/include"]
    detect --> darwin["macOS Installation\n- Creates dynamic library with proper versioning\n- Sets install_name for library"]
    detect --> win["Windows Installation (Cygwin/MinGW)\n- Installs DLL to prefix/bin\n- Installs import library to prefix/lib"]
    detect --> bsd["FreeBSD/NetBSD Installation\n- Similar to Linux but with BSD-specific handling"]
```

Sources: [Makefile.build:493-542]()

## Binary Distributions

Yices provides pre-built binary distributions for various platforms:

### Distribution Contents

Each binary distribution contains:
- Executables (`yices`, `yices-smt2`, `yices-smt`)
- Libraries (`libyices.so` or equivalent)
- Header files
- Documentation

Two types of distributions are available:
1. **Standard distribution**: Requires GMP to be installed on the target system
2. **Static distribution**: Includes a statically linked GMP library

Sources: [Makefile.build:386-442](), [src/Makefile:1242-1275]()

## The GMP Library and Linking Options

Yices depends on the GMP library and supports different linking configurations:

```mermaid
flowchart TD
    gmp["GMP Library"] --> stdLib["Standard Library\nDynamically linked with GMP"]
    gmp --> picLib["Position-Independent Library\nFor inclusion in shared objects"]
    gmp --> staticLib["Static Library\nFor static linking"]
    
    stdLib --> dynBuild["Standard Build\nRequires GMP at runtime"]
    picLib --> staticBuild["Static GMP Build\nIncludes GMP in shared object"]
    staticLib --> fullStaticBuild["Fully Static Build\nNo external dependencies"]
```

Sources: [configure.ac:188-317](), [doc/GMP:20-72]()

### GMP Considerations

- On Windows/Cygwin/MinGW, special handling is needed for GMP libraries
- For static builds, GMP must be compiled with -fPIC on many platforms
- The configure script helps find the right GMP libraries

Sources: [doc/GMP:44-72](), [configure.ac:200-235]()

## Troubleshooting Build Issues

### Common Problems

1. **Missing GMP**: Install GMP development files
   - Debian/Ubuntu: `apt-get install libgmp-dev`
   - Red Hat/Fedora: `dnf install gmp-devel`
   - macOS: `brew install gmp`

2. **Missing gperf**: Install gperf 3.0+
   - Debian/Ubuntu: `apt-get install gperf`
   - Red Hat/Fedora: `dnf install gperf`
   - macOS: `brew install gperf`

3. **Compilation errors**: Check compiler version and flags
   - GCC 4.x or newer is recommended
   - Some platforms need specific flags for stack protectors

Sources: [configure.ac:97-118](), [configure.ac:123-147](), [src/Makefile:762-802]()

## Build Architecture and Code Organization

The Yices build system is organized to handle multiple platforms and configurations:

```mermaid
graph TD
    subgraph "Source Files"
        srcfiles["Source Files (*.c, *.h)"]
    end
    
    subgraph "Build Configuration"
        configure["./configure"]
        makeInclude["configs/make.include.{ARCH}"]
        makeTemplate["make.include.in"]
    end
    
    subgraph "Build Components"
        topMakefile["Makefile"]
        buildMakefile["Makefile.build"]
        srcMakefile["src/Makefile"]
    end
    
    subgraph "Build Products"
        objDir["build/{ARCH}-{MODE}/obj"]
        libDir["build/{ARCH}-{MODE}/lib"]
        binDir["build/{ARCH}-{MODE}/bin"]
        staticObjDir["build/{ARCH}-{MODE}/static_obj"]
        staticLibDir["build/{ARCH}-{MODE}/static_lib"]
        staticBinDir["build/{ARCH}-{MODE}/static_bin"]
    end
    
    configure --> makeInclude
    makeTemplate --> configure
    makeInclude --> topMakefile
    topMakefile --> buildMakefile
    buildMakefile --> srcMakefile
    srcMakefile --> objDir
    srcMakefile --> libDir
    srcMakefile --> binDir
    srcMakefile --> staticObjDir
    srcMakefile --> staticLibDir
    srcMakefile --> staticBinDir
    srcfiles --> objDir
    srcfiles --> staticObjDir
```

Sources: [Makefile:21-77](), [Makefile.build:23-43](), [src/Makefile:67-134]()

## Cross-Compilation

Yices supports cross-compilation through autoconf's standard cross-compilation features. Use the `--host` option with the configure script:

```bash
./configure --host=x86_64-w64-mingw32
```

This is useful for building Windows binaries from Linux or creating binaries for embedded systems.

Sources: [Makefile:125-139](), [configure.ac:51-60]()

---

# Page: Supported Logics and Theories

# Supported Logics and Theories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/YICES-LANGUAGE](doc/YICES-LANGUAGE)
- [doc/manual/manual.bib](doc/manual/manual.bib)
- [doc/manual/manual.tex](doc/manual/manual.tex)
- [doc/manual/toplevel-arch.pdf](doc/manual/toplevel-arch.pdf)
- [doc/manual/toplevel-arch.svg](doc/manual/toplevel-arch.svg)
- [doc/manual/yices2-arch.pdf](doc/manual/yices2-arch.pdf)
- [doc/manual/yices2-arch.svg](doc/manual/yices2-arch.svg)
- [doc/sphinx/source/_static/default.css](doc/sphinx/source/_static/default.css)
- [doc/sphinx/source/_static/epub.css](doc/sphinx/source/_static/epub.css)
- [doc/sphinx/source/_static/ppbox2.svg](doc/sphinx/source/_static/ppbox2.svg)
- [doc/sphinx/source/_static/ppbox2.svgz](doc/sphinx/source/_static/ppbox2.svgz)
- [doc/sphinx/source/_static/test_pp.c](doc/sphinx/source/_static/test_pp.c)
- [doc/sphinx/source/api-types.rst](doc/sphinx/source/api-types.rst)
- [doc/sphinx/source/basic-usage.rst](doc/sphinx/source/basic-usage.rst)
- [doc/sphinx/source/conf.py](doc/sphinx/source/conf.py)
- [doc/sphinx/source/context-operations.rst](doc/sphinx/source/context-operations.rst)
- [doc/sphinx/source/error-reports.rst](doc/sphinx/source/error-reports.rst)
- [doc/sphinx/source/index.rst](doc/sphinx/source/index.rst)
- [doc/sphinx/source/install-binaries.rst](doc/sphinx/source/install-binaries.rst)
- [doc/sphinx/source/install-sources.rst](doc/sphinx/source/install-sources.rst)
- [doc/sphinx/source/macros](doc/sphinx/source/macros)
- [doc/sphinx/source/misc-operations.rst](doc/sphinx/source/misc-operations.rst)
- [doc/sphinx/source/model-operations.rst](doc/sphinx/source/model-operations.rst)
- [doc/sphinx/source/overview.rst](doc/sphinx/source/overview.rst)
- [doc/sphinx/source/parameters.rst](doc/sphinx/source/parameters.rst)
- [doc/sphinx/source/pretty-printing.rst](doc/sphinx/source/pretty-printing.rst)
- [doc/sphinx/source/references.rst](doc/sphinx/source/references.rst)
- [doc/sphinx/source/term-operations.rst](doc/sphinx/source/term-operations.rst)
- [doc/sphinx/source/type-operations.rst](doc/sphinx/source/type-operations.rst)
- [doc/sphinx/source/unused/logo3.svg](doc/sphinx/source/unused/logo3.svg)
- [doc/sphinx/source/vectors.rst](doc/sphinx/source/vectors.rst)
- [doc/sphinx/source/version-data.rst](doc/sphinx/source/version-data.rst)
- [tests/api/test_mcsat_set_var_order.c](tests/api/test_mcsat_set_var_order.c)

</details>



This page documents the different logics and theories supported by the Yices SMT solver. It explains which SMT-LIB logics are implemented, the core theories available, and how they are handled by the different solver architectures within Yices. For information about the underlying solver architecture, see [Core Architecture](#2).

## Overview of SMT-LIB Logics Support

Yices supports most SMT-LIB logics that do not involve quantifiers, with the exception of the first-order logic UF (with equality and uninterpreted functions) which is supported since version 2.6.4. Quantified logics like ALIA, AUFLIA, LIA, LRA, NIA, NRA, UFLRA, and UFNIA are not supported.

The table below lists all SMT-LIB logics and their support status in Yices:

| Logic | Description | Supported |
|-------|-------------|-----------|
| QF_ABV | Arrays and Bitvectors | Yes |
| QF_ALIA | Arrays and Linear Integer Arithmetic | Yes |
| QF_AUFBV | Arrays, Bitvectors, Uninterpreted Functions | Yes |
| QF_AUFLIA | Arrays, Linear Integer Arithmetic, Uninterpreted Functions | Yes |
| QF_AX | Arrays (with extensionality) | Yes |
| QF_BV | Bitvectors | Yes |
| QF_IDL | Integer Difference Logic | Yes |
| QF_LIA | Linear Integer Arithmetic | Yes |
| QF_LIRA | Mixed Linear Arithmetic | Yes |
| QF_LRA | Linear Real Arithmetic | Yes |
| QF_NIA | Nonlinear Integer Arithmetic | Yes |
| QF_NIRA | Mixed Nonlinear Arithmetic | Yes |
| QF_NRA | Nonlinear Real Arithmetic | Yes |
| QF_RDL | Real Difference Logic | Yes |
| QF_UF | Uninterpreted Functions | Yes |
| QF_UFBV | Uninterpreted Functions, Bitvectors | Yes |
| QF_UFIDL | Uninterpreted Functions, Integer Difference Logic | Yes |
| QF_UFLIA | Uninterpreted Functions, Linear Integer Arithmetic | Yes |
| QF_UFLRA | Uninterpreted Functions, Linear Real Arithmetic | Yes |
| QF_UFNIA | Uninterpreted Functions, Nonlinear Integer Arithmetic | Yes |
| QF_UFNIRA | Uninterpreted Functions, Mixed Nonlinear Arithmetic | Yes |
| QF_UFNRA | Uninterpreted Functions, Nonlinear Real Arithmetic | Yes |
| UF | Quantifiers, Uninterpreted Functions | Yes |
| ALIA, AUFLIA, AUFLIRA, AUFNIRA, LIA, LRA, NIA, NRA, UFLRA, UFNIA | Various quantified logics | No |

Sources: [doc/manual/manual.tex:308-388]()

## Logic Naming Conventions

SMT-LIB logic names follow specific naming conventions:

- **QF_**: Prefix indicating Quantifier-Free logic
- **UF**: Uninterpreted Functions
- **LIA**: Linear Integer Arithmetic
- **LRA**: Linear Real Arithmetic
- **LIRA**: Mixed Linear Integer and Real Arithmetic
- **NIA**: Nonlinear Integer Arithmetic
- **NRA**: Nonlinear Real Arithmetic
- **NIRA**: Mixed Nonlinear Integer and Real Arithmetic
- **IDL**: Integer Difference Logic
- **RDL**: Real Difference Logic
- **BV**: Bitvectors
- **ABV**: Arrays and Bitvectors
- **AX**: Arrays with extensionality
- **ALIA**: Arrays and Linear Integer Arithmetic
- **AUFLIA**: Arrays, Uninterpreted Functions, Linear Integer Arithmetic

Sources: [doc/manual/manual.tex:261-310](), [doc/sphinx/source/context-operations.rst:80-310]()

## Solver Architecture and Theory Support

Yices employs two main solver architectures to handle different theories:

```mermaid
graph TD
    subgraph "Logic Selection"
        logics["SMT-LIB Logics"]
        config["Context Configuration"]
    end
    
    subgraph "Solver Selection"
        DPLLT["DPLL(T) Solver"]
        MCSAT["MCSAT Solver"]
    end
    
    subgraph "Theory Solvers for DPLL(T)"
        EGraph["Egraph (UF/Equality)"]
        Simplex["Simplex (Arithmetic)"]
        BVSolver["Bitvector Solver"]
        ArraySolver["Array Solver"]
    end
    
    subgraph "Fragments for Simplex"
        IDL["Integer Difference Logic"]
        RDL["Real Difference Logic"]
        LRA["Linear Real Arithmetic"]
        LIA["Linear Integer Arithmetic"]
        LIRA["Mixed Linear Arithmetic"]
    end
    
    subgraph "Plugins for MCSAT"
        BoolPlugin["Boolean Plugin"]
        UFPlugin["UF Plugin"]
        BVPlugin["BV Plugin"]
        NRAPlugin["Non-linear Arithmetic"]
    end
    
    logics -- "select" --> config
    config -- "QF_NIA, QF_NRA, QF_NIRA, etc." --> MCSAT
    config -- "QF_LIA, QF_LRA, QF_BV, QF_UF, etc." --> DPLLT
    
    DPLLT --> EGraph
    DPLLT --> Simplex
    DPLLT --> BVSolver
    DPLLT --> ArraySolver
    
    Simplex --> IDL
    Simplex --> RDL
    Simplex --> LRA
    Simplex --> LIA
    Simplex --> LIRA
    
    MCSAT --> BoolPlugin
    MCSAT --> UFPlugin
    MCSAT --> BVPlugin
    MCSAT --> NRAPlugin
```

Sources: [doc/sphinx/source/context-operations.rst:102-118](), [doc/manual/manual.tex:495-506]()

## Theory Solver Selection

Yices selects the appropriate solver architecture and theory solvers based on the requested logic:

1. **DPLL(T) Architecture** (default for most logics):
   - Used for linear arithmetic, bitvectors, arrays, and uninterpreted functions
   - Employs theory solvers like Egraph, Simplex, BV Solver, and Array Solver

2. **MCSAT Architecture** (required for nonlinear theories):
   - Used for logics involving nonlinear arithmetic (QF_NIA, QF_NRA, etc.)
   - Uses specialized plugins for different theories

The table below shows valid theory solver combinations in DPLL(T):

| Solver Combination | Description |
|--------------------|-------------|
| No solvers | Boolean formulas only |
| Egraph | Uninterpreted functions and equality |
| Bitvector | Bitvector operations |
| Simplex | Linear arithmetic |
| IFW | Integer Floyd-Warshall (for difference logic) |
| RFW | Real Floyd-Warshall (for difference logic) |
| Egraph + Bitvector | Combined UF and bitvectors |
| Egraph + Array | Combined UF and arrays |
| Egraph + Simplex | Combined UF and arithmetic |
| Egraph + Bitvector + Array | Combined UF, bitvectors, and arrays |
| Egraph + Simplex + Array | Combined UF, arithmetic, and arrays |
| Egraph + Bitvector + Simplex + Array | All theories combined (default) |

Sources: [doc/sphinx/source/context-operations.rst:120-175]()

## Arithmetic Fragments

When the Simplex solver is used, it can handle various fragments of arithmetic:

```mermaid
graph TD
    Arithmetic["Arithmetic Theory"] --> Linear["Linear Arithmetic"]
    Arithmetic --> Nonlinear["Nonlinear Arithmetic"]
    
    Linear --> IDL["Integer Difference Logic (IDL)"]
    Linear --> RDL["Real Difference Logic (RDL)"]
    Linear --> LRA["Linear Real Arithmetic (LRA)"]
    Linear --> LIA["Linear Integer Arithmetic (LIA)"]
    Linear --> LIRA["Mixed Linear Arithmetic (LIRA)"]
    
    Nonlinear --> NIA["Nonlinear Integer Arithmetic (NIA)"]
    Nonlinear --> NRA["Nonlinear Real Arithmetic (NRA)"]
    Nonlinear --> NIRA["Mixed Nonlinear Arithmetic (NIRA)"]
    
    IDL -.- IFWSolver["Integer Floyd-Warshall Solver"]
    RDL -.- RFWSolver["Real Floyd-Warshall Solver"]
    LRA -.- SimplexSolver["Simplex Solver"]
    LIA -.- SimplexSolver
    LIRA -.- SimplexSolver
    
    Nonlinear -.- MCSATSolver["MCSAT Solver"]
```

Sources: [doc/sphinx/source/context-operations.rst:177-195](), [doc/manual/manual.tex:577-583]()

## Extended Features beyond SMT-LIB

Yices supports several features beyond standard SMT-LIB:

1. **Array Operations**: More general array operations than required by SMT-LIB

2. **Tuple Types**: Support for tuple types with constructors, projections, and updates

3. **Enumeration Types**: Support for scalar types (finite enumerations)

4. **Lambda Terms**: Support for function definitions using lambda terms

5. **Type System**: Includes subtyping (e.g., integers are a subtype of reals)

Sources: [doc/manual/manual.tex:270-274](), [doc/manual/manual.tex:890-925]()

## MCSAT for Nonlinear Arithmetic

The MCSAT (Model-Constructing Satisfiability) solver is required for nonlinear arithmetic logics and is based on the calculus described in academic papers. It uses a plugin architecture where different theories are handled by specialized plugins:

1. **Boolean Plugin**: For Boolean reasoning
2. **UF Plugin**: For equality and uninterpreted functions
3. **BV Plugin**: For bitvector operations
4. **NRA Plugin**: For nonlinear real arithmetic

To enable MCSAT support when building from source, you need to install LibPoly and CUDD dependencies.

Sources: [doc/manual/manual.tex:573-585](), [doc/sphinx/source/context-operations.rst:102-118]()

## Using Different Logics in Code

You can configure a context for a specific logic using the API:

```c
ctx_config_t *config = yices_new_config();
yices_default_config_for_logic(config, "QF_LRA");  // For linear real arithmetic
context_t *ctx = yices_new_context(config);
yices_free_config(config);
```

For nonlinear arithmetic:

```c
ctx_config_t *config = yices_new_config();
yices_default_config_for_logic(config, "QF_NRA");  // Automatically selects MCSAT
context_t *ctx = yices_new_context(config);
yices_free_config(config);
```

Sources: [doc/sphinx/source/context-operations.rst:38-74]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [Makefile.build](Makefile.build)
- [configure.ac](configure.ac)
- [make.include.in](make.include.in)
- [src/Makefile](src/Makefile)
- [src/api/yices_api.c](src/api/yices_api.c)
- [src/api/yices_api_lock_free.h](src/api/yices_api_lock_free.h)
- [src/api/yices_error.c](src/api/yices_error.c)
- [src/context/context.c](src/context/context.c)
- [src/context/context.h](src/context/context.h)
- [src/context/context_simplifier.c](src/context/context_simplifier.c)
- [src/context/context_simplifier.h](src/context/context_simplifier.h)
- [src/context/context_solver.c](src/context/context_solver.c)
- [src/context/context_types.h](src/context/context_types.h)
- [src/context/context_utils.c](src/context/context_utils.c)
- [src/context/context_utils.h](src/context/context_utils.h)
- [src/include/yices.h](src/include/yices.h)
- [src/include/yices_limits.h](src/include/yices_limits.h)
- [src/include/yices_types.h](src/include/yices_types.h)
- [src/solvers/cdcl/smt_core.c](src/solvers/cdcl/smt_core.c)
- [src/solvers/cdcl/smt_core.h](src/solvers/cdcl/smt_core.h)
- [src/solvers/cdcl/smt_core_printer.c](src/solvers/cdcl/smt_core_printer.c)
- [src/terms/bit_term_conversion.c](src/terms/bit_term_conversion.c)
- [src/terms/bvarith64_buffer_terms.c](src/terms/bvarith64_buffer_terms.c)
- [src/terms/bvarith_buffer_terms.c](src/terms/bvarith_buffer_terms.c)
- [src/terms/bvfactor_buffers.c](src/terms/bvfactor_buffers.c)
- [src/terms/bvfactor_buffers.h](src/terms/bvfactor_buffers.h)
- [src/terms/bvlogic_buffers.c](src/terms/bvlogic_buffers.c)
- [src/terms/bvpoly_buffers.c](src/terms/bvpoly_buffers.c)
- [src/terms/bvpoly_buffers.h](src/terms/bvpoly_buffers.h)
- [src/terms/elim_subst.c](src/terms/elim_subst.c)
- [src/terms/elim_subst.h](src/terms/elim_subst.h)
- [src/terms/full_subst.c](src/terms/full_subst.c)
- [src/terms/power_products.c](src/terms/power_products.c)
- [src/terms/power_products.h](src/terms/power_products.h)
- [src/terms/rba_buffer_terms.c](src/terms/rba_buffer_terms.c)
- [src/terms/term_manager.c](src/terms/term_manager.c)
- [src/terms/term_manager.h](src/terms/term_manager.h)
- [src/terms/term_utils.c](src/terms/term_utils.c)
- [src/terms/term_utils.h](src/terms/term_utils.h)
- [tests/regress/mcsat/nra/assumptions/issue296.smt2](tests/regress/mcsat/nra/assumptions/issue296.smt2)
- [tests/regress/mcsat/nra/assumptions/issue296.smt2.gold](tests/regress/mcsat/nra/assumptions/issue296.smt2.gold)
- [utils/gmp_version](utils/gmp_version)
- [utils/lib_name](utils/lib_name)
- [utils/yices_version](utils/yices_version)

</details>



This document describes the core architecture of the Yices SMT solver, focusing on the central components and their interactions. Yices is designed as a modular, extensible Satisfiability Modulo Theories (SMT) solver that implements the CDCL(T) architecture, combining a SAT solver with specialized theory solvers. For information about specific theory solvers, see [Theory Solvers](#5).

## High-Level Architecture

```mermaid
graph TD
    User["User/Application"] --> API["Yices API"]
    User --> SMT2["SMT-LIB 2.0 Frontend"]
    User --> SMT1["SMT-LIB 1.2 Frontend"]
    User --> YicesLang["Yices Language Frontend"]
    
    API --> Context["Context Manager"]
    SMT2 --> Context
    SMT1 --> Context
    YicesLang --> Context
    
    Context --> TermManager["Term Manager"]
    Context --> TypeSystem["Type System"]
    Context --> SolverCore["Solver Core"]
    
    SolverCore --> CDCL["CDCL SAT Solver"]
    SolverCore --> MCSAT["MCSAT Solver"]
    
    CDCL <--> TheorySolvers["Theory Solvers"]
    MCSAT <--> Plugins["MCSAT Plugins"]
    
    TheorySolvers --> Egraph["Egraph/UF Solver"]
    TheorySolvers --> Simplex["Simplex/Arithmetic"]
    TheorySolvers --> BVSolver["BitVector Solver"]
    TheorySolvers --> FunSolver["Function/Array Solver"]
    
    Plugins --> BoolPlugin["Boolean Plugin"]
    Plugins --> UFPlugin["UF Plugin"]
    Plugins --> BVPlugin["BitVector Plugin"]
    Plugins --> NRAPlugin["Non-linear Arithmetic"]
```

The architecture follows a CDCL(T) design pattern where:
- Multiple frontends provide different interfaces for users
- The **Context Manager** is the central coordination component
- The **Term Manager** and **Type System** handle term creation and type checking
- The **Solver Core** coordinates between a CDCL SAT solver and multiple theory solvers
- Two main solving architectures are supported: traditional CDCL-based and MCSAT (Model-Constructing Satisfiability)

Sources:
- [src/api/yices_api.c:18-131](): API implementation
- [src/context/context.h:19-46](: Context definitions
- [src/Makefile:103-341](): Core components and their organization

## Context Manager

The Context Manager is implemented in the `context_t` structure and serves as the central component of Yices, coordinating the solving process.

```mermaid
graph TD
    Context["Context"] --> Terms["Term Table"]
    Context --> Types["Type Table"]
    Context --> Core["SMT Core"]
    Context --> Intern["Internalization Table"]
    
    Context --> Egraph["Egraph Solver"]
    Context --> Simplex["Simplex Solver"]
    Context --> BVSolver["BitVector Solver"]
    Context --> FunSolver["Function Solver"]
    Context --> MCSAT["MCSAT Solver"]
    
    Context --> AssertStack["Assertion Stack"]
    Context --> ModelGen["Model Generator"]
    Context --> Simplifier["Simplifier"]
    
    Intern --> CodeMapping["Term to Solver Code Mapping"]
    AssertStack --> Push["Push/Pop Support"]
    AssertStack --> Backtracking["Backtracking"]
```

The `context_t` structure contains:
- References to global **term** and **type tables**
- An **internalization table** that maps terms to solver-specific representations
- References to theory solvers (egraph, simplex, BV, etc.)
- The **SMT core** that implements the SAT solving algorithm
- An **assertion stack** for managing assertions and backtracking
- **Simplification** mechanisms for formula preprocessing

The Context provides operations for:
- Assertion management (`assert_formula`)
- Satisfiability checking (`check_context`)
- Model construction (`get_model`)
- Backtracking (`push_context`/`pop_context`)

Sources:
- [src/context/context.c:19-21](): Purpose declaration
- [src/context/context.c:60-75](): Internalization functions
- [src/context/context_solver.c:19-24](): Solving procedures

## Term and Type System

Yices has a rich term and type system for representing formulas, managed by the Term Manager.

```mermaid
graph TD
    Term["Term"] --> Const["Constants"]
    Term --> Var["Variables"]
    Term --> App["Applications"]
    Term --> BVOps["BitVector Operations"]
    Term --> ArithOps["Arithmetic Operations"]
    Term --> BoolOps["Boolean Operations"]
    
    Const --> BoolConst["Boolean Constants"]
    Const --> IntConst["Integer Constants"]
    Const --> RealConst["Real Constants"]
    Const --> BVConst["BitVector Constants"]
    
    Type["Type"] --> Bool["Bool Type"]
    Type --> Int["Int Type"]
    Type --> Real["Real Type"]
    Type --> BV["BitVector Type"]
    Type --> Fun["Function Type"]
    Type --> Tuple["Tuple Type"]
    Type --> Unint["Uninterpreted Type"]
```

### Type System

The type system supports:
- Basic types: Bool, Int, Real
- Bit-vector types with sizes from 1 to MAX_BVSIZE
- Function types for functions and arrays
- Tuple types for composite data
- Uninterpreted types for abstract types

Each type is represented by a `type_t` index into the global type table.

### Term Representation

Terms are represented as a DAG (Directed Acyclic Graph) with hash-consing to share common subexpressions. Each term is identified by a `term_t` index into the global term table.

Term categories include:
- **Constants**: Boolean, integer, real, bit-vector constants
- **Variables**: Uninterpreted terms
- **Composite terms**: Function applications, arithmetic operations, etc.
- **Special terms**: Boolean operations, bit-vector operations, etc.

The Term Manager provides:
- Term construction functions
- Term simplification
- Type checking
- DAG traversal utilities

Sources:
- [src/include/yices_types.h:40-42](): Core type definitions
- [src/terms/term_manager.c:41-69](): Term manager initialization
- [src/terms/term_utils.c:19-23](): Term manipulation utilities

## CDCL(T) Framework

Yices implements the CDCL(T) framework in the `smt_core_t` structure, which extends the Conflict-Driven Clause Learning (CDCL) algorithm with theory reasoning.

```mermaid
graph TD
    Core["CDCL SAT Solver"] --> VarManager["Variable Manager"]
    Core --> ClauseDB["Clause Database"]
    Core --> PropEngine["Propagation Engine"]
    Core --> Conflict["Conflict Analysis"]
    Core --> Backtrack["Backtracking"]
    Core --> Decide["Decision Engine"]
    
    PropEngine --> UnitProp["Unit Propagation"]
    PropEngine --> TheoryProp["Theory Propagation"]
    
    Core <--> TheorySolvers["Theory Solvers"]
    
    TheorySolvers --> CheckSAT["Check Satisfiability"]
    TheorySolvers --> Explain["Generate Explanations"]
    TheorySolvers --> Propagate["Propagate Consequences"]
    TheorySolvers --> Model["Update Model"]
```

### Core Components

The CDCL(T) framework includes:

1. **Variable Management**: Creating and tracking boolean variables
2. **Clause Management**: Storing and manipulating clauses
3. **Propagation Engine**: Unit propagation and theory propagation
4. **Conflict Analysis**: Detecting and analyzing conflicts
5. **Decision Engine**: Selecting variables for decisions
6. **Backtracking**: Undoing decisions when conflicts occur

### Theory Integration

Theory solvers integrate with the CDCL core through:

- **Theory Literals**: Boolean variables representing theory constraints
- **Theory Propagation**: Theory-specific inference rules
- **Theory Conflict Detection**: Finding theory-specific conflicts
- **Theory Explanations**: Generating explanations for conflicts

This integration uses a callback interface defined in the `th_smt_interface_t` structure.

Sources:
- [src/solvers/cdcl/smt_core.h:19-47](): CDCL module description
- [src/solvers/cdcl/smt_core.c:149-195](): Core CDCL functionality
- [src/context/context_solver.c:144-188](): Search functions

## Internalization Process

Internalization is the key process that converts high-level terms into solver-specific representations. This is critical for bridging the gap between the user-level term representation and the internal solver structures.

```mermaid
flowchart TD
    Term["Term"] --> Analyze["Term Analysis"]
    Analyze --> TheorySelect["Theory Selection"]
    TheorySelect --> VarCreate["Variable Creation"]
    VarCreate --> ConstraintGen["Constraint Generation"]
    ConstraintGen --> ClauseGen["Clause Generation"]
    
    subgraph "Boolean Level"
        ClauseGen --> SAT["SAT Solver"]
    end
    
    subgraph "Theory Level"
        ConstraintGen --> TheorySolver["Theory Solver"]
    end
    
    SAT <--> TheorySolver
```

### Internalization Steps

The main internalization functions handle different term types:

```c
static occ_t internalize_to_eterm(context_t *ctx, term_t t);
static literal_t internalize_to_literal(context_t *ctx, term_t t);
static thvar_t internalize_to_arith(context_t *ctx, term_t t);
static thvar_t internalize_to_bv(context_t *ctx, term_t t);
```

These functions map a term to one of:
- An E-graph term (for uninterpreted functions and equality reasoning)
- A boolean literal (for propositional reasoning)
- An arithmetic variable (for numeric reasoning)
- A bit-vector variable (for bit-vector reasoning)

The internalization table tracks which solver is responsible for each term and maintains the mapping between terms and their internal representations.

Sources:
- [src/context/context.c:60-75](): Internalization function declarations
- [src/context/context.c:197-225](): Code to internalization mapping
- [src/context/internalization_codes.h](): Internalization mapping codes

## Solving Process

The solving process in Yices orchestrates multiple components to determine formula satisfiability.

```mermaid
flowchart TD
    Input["Input Formula"] --> Preprocess["Preprocessing"]
    Preprocess --> Intern["Internalization"]
    Intern --> Solve["SAT Solving"]
    
    Solve --> Decide["Make Decision"]
    Decide --> Propagate["Propagate"]
    Propagate --> Conflict{"Conflict?"}
    
    Conflict -->|"Yes"| Analyze["Conflict Analysis"]
    Analyze --> Learn["Learn Clause"]
    Learn --> Backtrack["Backtrack"]
    Backtrack --> Decide
    
    Conflict -->|"No"| Check{"All Assigned?"}
    Check -->|"No"| Decide
    Check -->|"Yes"| TheoryCheck["Theory Check"]
    
    TheoryCheck --> TheoryConflict{"Theory Conflict?"}
    TheoryConflict -->|"Yes"| TheoryExplain["Theory Explanation"]
    TheoryExplain --> Learn
    
    TheoryConflict -->|"No"| BuildModel["Build Model"]
    BuildModel --> Output["Output SAT + Model"]
    
    Analyze --> UNSAT{"Learned Empty?"}
    UNSAT -->|"Yes"| OutputUNSAT["Output UNSAT"]
```

### Solving Phases

1. **Preprocessing**: Simplifying formulas through:
   - Term normalization
   - Boolean simplification
   - Arithmetic simplification
   - Equality abstraction

2. **Internalization**: Converting terms to solver representations
   - Mapping terms to theory-specific variables
   - Creating clauses for boolean structure

3. **SAT Solving**: Boolean reasoning with CDCL
   - Decision making: choosing variable assignments
   - Propagation: inferring consequences
   - Conflict detection: finding contradictions
   - Learning: adding new clauses from conflicts

4. **Theory Reasoning**: Theory-specific checks
   - Consistency checking: verifying assignments
   - Propagation: inferring additional constraints
   - Explanation: justifying theory conflicts

5. **Model Construction**: Building a model when satisfiable
   - Converting internal assignments to user-level values
   - Constructing function interpretations

The solver supports different search strategies, including variations on:
- Decision heuristics (VSIDS, phase saving)
- Restart strategies (geometric, Luby sequence)
- Clause database management

Sources:
- [src/context/context_solver.c:133-242](): Search implementation
- [src/context/context_simplifier.c:19-25](): Preprocessing
- [src/solvers/cdcl/smt_core.c:383-561](): CDCL algorithm

## Context Architecture Variants

Yices supports different context architectures based on the problem domain:

| Architecture | Description | Theory Solvers |
|--------------|-------------|----------------|
| `CTX_ARCH_EG_HYBRID` | Default architecture | Egraph, Simplex, BV solver |
| `CTX_ARCH_EGFUN_HYBRID` | Support for functions | Egraph, Simplex, BV solver, Function solver |
| `CTX_ARCH_MCSAT` | Model-constructing SAT | MCSAT plugins |
| `CTX_ARCH_IFW_HYBRID` | Integer DL specialization | IDL Floyd-Warshall solver |
| `CTX_ARCH_RFW_HYBRID` | Real DL specialization | RDL Floyd-Warshall solver |

The architecture selection impacts which theory solvers are initialized and how terms are internalized. This modular approach allows Yices to be efficient across different problem domains.

Sources:
- [src/context/context_utils.h](): Architecture definitions
- [src/context/context.c:800-900](): Context initialization based on architecture

## Memory Management

Yices employs sophisticated memory management techniques to handle large formulas efficiently:

### Term Representation Optimization

- **DAG Structure**: Terms are represented as DAGs to share common subexpressions
- **Hash Consing**: Identical terms are stored only once
- **Term Tables**: Fixed-size arrays with dynamic expansion for efficient storage

### Clause Management

- **Watch Lists**: Two-watched literal scheme for efficient unit propagation
- **Activity-Based Deletion**: Learned clauses are pruned based on activity measures
- **Memory Pools**: Efficient allocation for clauses of similar sizes

### Data Structures

Core data structures include:
- **Global Tables**: Term and type tables
- **Context-Specific Tables**: Internalization and assertion tables
- **Solver-Specific Structures**: SAT solver variables, clauses, and watch lists

Sources:
- [src/terms/term_manager.c:47-68](): Term manager initialization
- [src/solvers/cdcl/smt_core.c:147-198](): SAT solver data structures
- [src/api/yices_api.c:123-146](): Global data structure management

## Summary

The Yices core architecture provides a flexible, extensible framework for SMT solving. The context manager coordinates between the term system and solver components, while the internalization process bridges the gap between high-level terms and solver-specific representations. This architecture enables Yices to handle a wide range of logical theories efficiently.

---

# Page: Term and Type Representation

# Term and Type Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [Makefile.build](Makefile.build)
- [configure.ac](configure.ac)
- [make.include.in](make.include.in)
- [src/Makefile](src/Makefile)
- [src/api/yices_api.c](src/api/yices_api.c)
- [src/api/yices_api_lock_free.h](src/api/yices_api_lock_free.h)
- [src/api/yices_error.c](src/api/yices_error.c)
- [src/context/context.c](src/context/context.c)
- [src/context/context.h](src/context/context.h)
- [src/context/context_simplifier.c](src/context/context_simplifier.c)
- [src/context/context_simplifier.h](src/context/context_simplifier.h)
- [src/context/context_solver.c](src/context/context_solver.c)
- [src/context/context_types.h](src/context/context_types.h)
- [src/context/context_utils.c](src/context/context_utils.c)
- [src/context/context_utils.h](src/context/context_utils.h)
- [src/include/yices.h](src/include/yices.h)
- [src/include/yices_limits.h](src/include/yices_limits.h)
- [src/include/yices_types.h](src/include/yices_types.h)
- [src/solvers/cdcl/smt_core.c](src/solvers/cdcl/smt_core.c)
- [src/solvers/cdcl/smt_core.h](src/solvers/cdcl/smt_core.h)
- [src/solvers/cdcl/smt_core_printer.c](src/solvers/cdcl/smt_core_printer.c)
- [src/terms/bit_term_conversion.c](src/terms/bit_term_conversion.c)
- [src/terms/bvarith64_buffer_terms.c](src/terms/bvarith64_buffer_terms.c)
- [src/terms/bvarith_buffer_terms.c](src/terms/bvarith_buffer_terms.c)
- [src/terms/bvfactor_buffers.c](src/terms/bvfactor_buffers.c)
- [src/terms/bvfactor_buffers.h](src/terms/bvfactor_buffers.h)
- [src/terms/bvlogic_buffers.c](src/terms/bvlogic_buffers.c)
- [src/terms/bvpoly_buffers.c](src/terms/bvpoly_buffers.c)
- [src/terms/bvpoly_buffers.h](src/terms/bvpoly_buffers.h)
- [src/terms/elim_subst.c](src/terms/elim_subst.c)
- [src/terms/elim_subst.h](src/terms/elim_subst.h)
- [src/terms/full_subst.c](src/terms/full_subst.c)
- [src/terms/power_products.c](src/terms/power_products.c)
- [src/terms/power_products.h](src/terms/power_products.h)
- [src/terms/rba_buffer_terms.c](src/terms/rba_buffer_terms.c)
- [src/terms/term_manager.c](src/terms/term_manager.c)
- [src/terms/term_manager.h](src/terms/term_manager.h)
- [src/terms/term_utils.c](src/terms/term_utils.c)
- [src/terms/term_utils.h](src/terms/term_utils.h)
- [tests/regress/mcsat/nra/assumptions/issue296.smt2](tests/regress/mcsat/nra/assumptions/issue296.smt2)
- [tests/regress/mcsat/nra/assumptions/issue296.smt2.gold](tests/regress/mcsat/nra/assumptions/issue296.smt2.gold)
- [utils/gmp_version](utils/gmp_version)
- [utils/lib_name](utils/lib_name)
- [utils/yices_version](utils/yices_version)

</details>



This page explains how terms and types are represented within the Yices SMT solver. Understanding this representation is crucial for comprehending how Yices processes logical formulas and interacts with the various theory solvers. The term and type representation system provides the foundation on which the entire solver is built.

For information about how terms and types are used in solving, see [Context Management](#2.2) and [Assertion and Internalization](#2.3).

## Basic Representation

In the Yices API, terms and types are represented as 32-bit integers:

```c
typedef int32_t term_t;
typedef int32_t type_t;

#define NULL_TERM (-1)
#define NULL_TYPE (-1)
```

These integers serve as indices into internal tables that store the actual data structures. This approach provides a simple external interface while allowing complex internal representations.

```mermaid
graph TD
    API["API Layer"] --> Indices["term_t/type_t Indices"]
    Indices --> Tables["Internal Tables"]
    Tables --> Structures["Detailed Data Structures"]
    
    subgraph "External (API)"
        API
        Indices
    end
    
    subgraph "Internal"
        Tables
        Structures
    end
```

Sources: [src/include/yices_types.h:40-47](), [src/api/yices_api.c:143-145]()

## Type System

### Type Hierarchy

The Yices type system supports the following kinds of types:

| Type Kind | Description | Creation Function |
|-----------|-------------|------------------|
| Basic Types | Built-in atomic types | `yices_bool_type()`, `yices_int_type()`, `yices_real_type()` |
| Bitvector Types | Fixed-width bit arrays | `yices_bv_type(uint32_t size)` |
| Scalar Types | Enumeration types | `yices_new_scalar_type(uint32_t card)` |
| Uninterpreted Types | Abstract types | `yices_new_uninterpreted_type()` |
| Tuple Types | Product types | `yices_tuple_type(uint32_t n, const type_t tau[])` |
| Function Types | Function types | `yices_function_type(uint32_t n, const type_t dom[], type_t range)` |

Each type has a specific structure based on its kind. For instance, bitvector types include their size (number of bits), scalar types include their cardinality, and composite types (tuples and functions) include references to their component types.

```mermaid
classDiagram
    class type_table_t {
        +capacity: uint32_t
        +nelems: uint32_t
        +types: type_descriptor_t[]
    }
    
    class type_descriptor_t {
        +kind: uint32_t
        +properties: union
        +name: int32_t
    }
    
    type_table_t --> type_descriptor_t: contains
    
    class bool_type {
        kind = BOOL_TYPE
    }
    
    class int_type {
        kind = INT_TYPE
    }
    
    class real_type {
        kind = REAL_TYPE
    }
    
    class bv_type {
        kind = BITVECTOR_TYPE
        size: uint32_t
    }
    
    class scalar_type {
        kind = SCALAR_TYPE
        cardinality: uint32_t
    }
    
    class uninterpreted_type {
        kind = UNINTERPRETED_TYPE
    }
    
    class tuple_type {
        kind = TUPLE_TYPE
        components: type_t[]
    }
    
    class function_type {
        kind = FUNCTION_TYPE
        domain: type_t[]
        range: type_t
    }

    type_descriptor_t <|-- bool_type
    type_descriptor_t <|-- int_type
    type_descriptor_t <|-- real_type
    type_descriptor_t <|-- bv_type
    type_descriptor_t <|-- scalar_type
    type_descriptor_t <|-- uninterpreted_type
    type_descriptor_t <|-- tuple_type
    type_descriptor_t <|-- function_type
```

Sources: [src/include/yices.h:333-442](), [src/api/yices_api.c:1073-1074]()

### Type Exploration

The API provides functions to explore types:

- Type kind checking: `yices_type_is_bool`, `yices_type_is_int`, etc.
- Type property queries: `yices_bvtype_size`, `yices_scalar_type_card`
- Type structure exploration: `yices_type_num_children`, `yices_type_child`
- Type compatibility: `yices_test_subtype`, `yices_compatible_types`

These functions allow users to inspect and analyze types without knowledge of the internal representation.

Sources: [src/include/yices.h:462-577]()

## Term Representation

### Term Structure

Terms in Yices can be:

1. **Constants**: boolean (`true`, `false`), numeric, or bitvector constants
2. **Variables**: uninterpreted terms or variables for quantifiers
3. **Function Applications**: application of a function to arguments
4. **Composite Terms**: tuples, if-then-else expressions, etc.
5. **Operations**: arithmetic, bitvector, and boolean operations

Each term has:
- A term kind indicating its structure
- A type (determined during construction)
- Properties specific to its kind (e.g., value for constants, arguments for applications)

```mermaid
classDiagram
    class term_table_t {
        +types: type_table_t*
        +pprods: pprod_table_t*
        +capacity: uint32_t
        +nelems: uint32_t
        +terms: term_descriptor_t[]
    }
    
    class term_descriptor_t {
        +kind: uint32_t
        +type: type_t
        +properties: union
    }
    
    term_table_t --> term_descriptor_t: contains
    term_table_t --> type_table_t: references
    
    class constant_term {
        kind = CONSTANT_TERM
        value: any
    }
    
    class variable_term {
        kind = VARIABLE_TERM
        name: int32_t
    }
    
    class application_term {
        kind = APPLICATION_TERM
        function: term_t
        args: term_t[]
    }
    
    class composite_term {
        kind = COMPOSITE_TERM
        constructor: int32_t
        args: term_t[]
    }

    term_descriptor_t <|-- constant_term
    term_descriptor_t <|-- variable_term
    term_descriptor_t <|-- application_term
    term_descriptor_t <|-- composite_term
```

Sources: [src/include/yices.h:582-835](), [src/api/yices_api.c:1075-1076]()

### Term Construction

Terms are constructed through various API functions:

| Term Kind | Construction Function Examples |
|-----------|-------------------------------|
| Constants | `yices_true()`, `yices_false()`, `yices_constant()` |
| Variables | `yices_new_uninterpreted_term()`, `yices_new_variable()` |
| Applications | `yices_application()`, `yices_application1()` |
| Arithmetic | `yices_add()`, `yices_mul()`, `yices_power()` |
| Bitvector | `yices_bvadd()`, `yices_bvmul()`, `yices_bvand()` |
| Boolean | `yices_and()`, `yices_or()`, `yices_not()` |
| Conditional | `yices_ite()` |

Each construction function performs type checking and simplification when possible.

Sources: [src/include/yices.h:582-835](), [src/api/yices_api.c]()

## Term Manager

The term manager is a central component that provides high-level operations for term creation and manipulation. It manages and coordinates access to the term table, type table, and various term buffers.

```c
typedef struct term_manager_s {
  term_table_t *terms;         // Term table
  type_table_t *types;         // Type table
  pprod_table_t *pprods;       // Power product table
  
  rba_buffer_t *arith_buffer;  // Arithmetic buffer
  bvarith_buffer_t *bvarith_buffer;  // Bitvector arithmetic buffer
  bvarith64_buffer_t *bvarith64_buffer;  // 64-bit bitvector buffer
  bvlogic_buffer_t *bvlogic_buffer;  // Bitvector logic buffer
  
  // Other fields...
  
  bool simplify_ite;           // Control flags for simplification
  bool simplify_bveq1;
  bool simplify_bvite_offset;
} term_manager_t;
```

The term manager provides specialized buffers for different kinds of term operations:

1. **Arithmetic Buffer** (`rba_buffer_t`): For constructing arithmetic terms (polynomials)
2. **Bitvector Arithmetic Buffer** (`bvarith_buffer_t`): For bitvector arithmetic operations
3. **Bitvector 64-bit Buffer** (`bvarith64_buffer_t`): Optimized for bitvectors up to 64 bits
4. **Bitvector Logic Buffer** (`bvlogic_buffer_t`): For bitvector logical operations

These buffers are created on demand when needed and allow efficient term construction by reusing temporary storage.

```mermaid
graph TD
    TermManager["Term Manager"] --> TermTable["Term Table"]
    TermManager --> TypeTable["Type Table"]
    TermManager --> PProdTable["Power Products Table"]
    
    TermManager --> ArithBuf["Arithmetic Buffer"]
    TermManager --> BVArithBuf["BV Arithmetic Buffer"]
    TermManager --> BV64Buf["BV64 Arithmetic Buffer"]
    TermManager --> BVLogicBuf["BV Logic Buffer"]
    
    TermTable --> Terms["Terms"]
    TypeTable --> Types["Types"]
    PProdTable --> PowerProducts["Power Products"]
    
    ArithBuf --> PolyTerm["Polynomial Terms"]
    BVArithBuf --> BVArithTerm["BV Arithmetic Terms"]
    BV64Buf --> BV64Term["BV64 Terms"]
    BVLogicBuf --> BVLogicTerm["BV Logic Terms"]
    
    Terms --> TermConstruction["Term Construction"]
    Types --> TypeChecking["Type Checking"]
    PowerProducts --> ArithSimplification["Arithmetic Simplification"]
```

Sources: [src/terms/term_manager.c:49-74](), [src/terms/term_manager.h]()

## Internalization Process

When terms are passed to the solver, they undergo a process called "internalization" where they are converted from their representation in the term table to solver-specific internal representations. This is a key step in the solving process.

### Internalization Functions

The main internalization functions in the context module are:

```c
static occ_t internalize_to_eterm(context_t *ctx, term_t t);
static literal_t internalize_to_literal(context_t *ctx, term_t t);
static thvar_t internalize_to_arith(context_t *ctx, term_t t);
static thvar_t internalize_to_bv(context_t *ctx, term_t t);
```

Each function converts a term into a specific internal representation:

- `internalize_to_eterm`: Converts a term to an E-graph term (`occ_t`) for equality reasoning
- `internalize_to_literal`: Converts a boolean term to a SAT solver literal (`literal_t`)
- `internalize_to_arith`: Converts an arithmetic term to a theory variable (`thvar_t`) for the arithmetic solver
- `internalize_to_bv`: Converts a bitvector term to a theory variable for the bitvector solver

The internalization process depends on the term's type and structure. It often involves recursively internalizing subterms and then combining their internalized representations.

```mermaid
graph TD
    InternalizeTop["internalize()"] --> TypeCheck["Check Term Type"]
    
    TypeCheck --> BooleanType["Boolean Type"]
    TypeCheck --> ArithType["Arithmetic Type"]
    TypeCheck --> BVType["Bitvector Type"]
    TypeCheck --> OtherType["Other Type"]
    
    BooleanType --> InternLiteral["internalize_to_literal()"]
    ArithType --> InternArith["internalize_to_arith()"]
    BVType --> InternBV["internalize_to_bv()"]
    OtherType --> InternEterm["internalize_to_eterm()"]
    
    InternLiteral --> SATLit["SAT Solver Literal"]
    InternArith --> ArithVar["Arithmetic Solver Variable"]
    InternBV --> BVVar["Bitvector Solver Variable"]
    InternEterm --> ETerm["E-graph Term"]
    
    SATLit --> RecordMap["Record Mapping in Context"]
    ArithVar --> RecordMap
    BVVar --> RecordMap
    ETerm --> RecordMap
```

Sources: [src/context/context.c:70-75](), [src/context/context.c:182-220](), [src/context/context.h]()

### Internalization Table

The context maintains an internalization table (`intern_tbl_t`) that maps terms to their internalized representations. This table is used to avoid re-internalizing the same term multiple times and to maintain consistency in the internalization process.

The internalization codes stored in the table indicate what kind of internal representation a term has:

```c
// Internalization code types
#define IS_CODE_LITERAL(x)  ((x) & 1)
#define IS_CODE_ETERM(x)    (((x) & 3) == 0)
#define IS_CODE_THVAR(x)    (((x) & 3) == 2)

// Convert between codes and internal representations
#define CODE2LITERAL(x)     ((x) >> 1)
#define CODE2ETERM(x)       ((x) >> 2)
#define CODE2THVAR(x)       ((x) >> 2)

#define LITERAL2CODE(x)     (((x) << 1) | 1)
#define ETERM2CODE(x)       ((x) << 2)
#define THVAR2CODE(x)       (((x) << 2) | 2)
```

This encoding scheme allows the internalization table to compactly represent different types of internal representations while maintaining type safety.

Sources: [src/context/internalization_codes.h]()

## Global Initialization

The term and type representation system is initialized during the Yices startup process:

```c
void yices_init(void) {
  // ...
  init_globals(&__yices_globals);
  // ...
  init_type_table(__yices_globals.types, INIT_TYPE_SIZE);
  init_pprod_table(__yices_globals.pprods, 0);
  init_term_table(__yices_globals.terms, INIT_TERM_SIZE, __yices_globals.types, __yices_globals.pprods);
  init_term_manager(__yices_globals.manager, __yices_globals.terms);
  // ...
}
```

The initialization sequence establishes the global tables and managers that form the foundation of the term and type representation system:

1. The type table is initialized first
2. The power products table is initialized next
3. The term table is initialized with references to the type and power products tables
4. The term manager is initialized with a reference to the term table

```mermaid
graph TB
    YicesInit["yices_init()"] --> InitGlobals["Initialize Globals"]
    
    InitGlobals --> InitTypes["Initialize Type Table"]
    InitGlobals --> InitPprods["Initialize Power Products Table"]
    InitGlobals --> InitTerms["Initialize Term Table"]
    InitGlobals --> InitManager["Initialize Term Manager"]
    
    InitTypes --> TypeTable["__yices_globals.types"]
    InitPprods --> PProdTable["__yices_globals.pprods"]
    
    TypeTable --> InitTerms
    PProdTable --> InitTerms
    
    InitTerms --> TermTable["__yices_globals.terms"]
    TermTable --> InitManager
    
    InitManager --> TermManager["__yices_globals.manager"]
```

Sources: [src/api/yices_api.c:1052-1094]()

## Reference Management

To support garbage collection and memory management, Yices maintains reference counts for terms and types. The API provides functions to register terms and types as "roots" that should not be collected.

```c
static sparse_array_t *root_terms;
static sparse_array_t *root_types;

static sparse_array_t the_root_terms;
static sparse_array_t the_root_types;
```

When registered, a term or type is marked in the corresponding sparse array, preventing it from being deleted during garbage collection. This is important for applications that maintain references to terms and types across solver operations.

Sources: [src/api/yices_api.c:196-200]()

In conclusion, the term and type representation system in Yices provides a flexible and efficient foundation for representing logical formulas. Understanding this system is essential for working with the Yices API and extending the solver's capabilities.

---

# Page: Context Management

# Context Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/sphinx/source/_static/default.css](doc/sphinx/source/_static/default.css)
- [doc/sphinx/source/_static/epub.css](doc/sphinx/source/_static/epub.css)
- [doc/sphinx/source/_static/ppbox2.svg](doc/sphinx/source/_static/ppbox2.svg)
- [doc/sphinx/source/_static/ppbox2.svgz](doc/sphinx/source/_static/ppbox2.svgz)
- [doc/sphinx/source/_static/test_pp.c](doc/sphinx/source/_static/test_pp.c)
- [doc/sphinx/source/api-types.rst](doc/sphinx/source/api-types.rst)
- [doc/sphinx/source/basic-usage.rst](doc/sphinx/source/basic-usage.rst)
- [doc/sphinx/source/conf.py](doc/sphinx/source/conf.py)
- [doc/sphinx/source/context-operations.rst](doc/sphinx/source/context-operations.rst)
- [doc/sphinx/source/error-reports.rst](doc/sphinx/source/error-reports.rst)
- [doc/sphinx/source/index.rst](doc/sphinx/source/index.rst)
- [doc/sphinx/source/install-binaries.rst](doc/sphinx/source/install-binaries.rst)
- [doc/sphinx/source/install-sources.rst](doc/sphinx/source/install-sources.rst)
- [doc/sphinx/source/macros](doc/sphinx/source/macros)
- [doc/sphinx/source/misc-operations.rst](doc/sphinx/source/misc-operations.rst)
- [doc/sphinx/source/model-operations.rst](doc/sphinx/source/model-operations.rst)
- [doc/sphinx/source/overview.rst](doc/sphinx/source/overview.rst)
- [doc/sphinx/source/parameters.rst](doc/sphinx/source/parameters.rst)
- [doc/sphinx/source/pretty-printing.rst](doc/sphinx/source/pretty-printing.rst)
- [doc/sphinx/source/references.rst](doc/sphinx/source/references.rst)
- [doc/sphinx/source/term-operations.rst](doc/sphinx/source/term-operations.rst)
- [doc/sphinx/source/type-operations.rst](doc/sphinx/source/type-operations.rst)
- [doc/sphinx/source/unused/logo3.svg](doc/sphinx/source/unused/logo3.svg)
- [doc/sphinx/source/vectors.rst](doc/sphinx/source/vectors.rst)
- [doc/sphinx/source/version-data.rst](doc/sphinx/source/version-data.rst)
- [src/context/context.c](src/context/context.c)
- [src/context/context_simplifier.c](src/context/context_simplifier.c)
- [src/context/context_simplifier.h](src/context/context_simplifier.h)
- [src/context/context_types.h](src/context/context_types.h)
- [src/context/context_utils.c](src/context/context_utils.c)
- [src/context/context_utils.h](src/context/context_utils.h)
- [src/include/yices_limits.h](src/include/yices_limits.h)
- [src/terms/bit_term_conversion.c](src/terms/bit_term_conversion.c)
- [src/terms/bvarith64_buffer_terms.c](src/terms/bvarith64_buffer_terms.c)
- [src/terms/bvarith_buffer_terms.c](src/terms/bvarith_buffer_terms.c)
- [src/terms/bvfactor_buffers.c](src/terms/bvfactor_buffers.c)
- [src/terms/bvfactor_buffers.h](src/terms/bvfactor_buffers.h)
- [src/terms/bvlogic_buffers.c](src/terms/bvlogic_buffers.c)
- [src/terms/bvpoly_buffers.c](src/terms/bvpoly_buffers.c)
- [src/terms/bvpoly_buffers.h](src/terms/bvpoly_buffers.h)
- [src/terms/elim_subst.c](src/terms/elim_subst.c)
- [src/terms/elim_subst.h](src/terms/elim_subst.h)
- [src/terms/full_subst.c](src/terms/full_subst.c)
- [src/terms/power_products.c](src/terms/power_products.c)
- [src/terms/power_products.h](src/terms/power_products.h)
- [src/terms/rba_buffer_terms.c](src/terms/rba_buffer_terms.c)
- [src/terms/term_manager.c](src/terms/term_manager.c)
- [src/terms/term_manager.h](src/terms/term_manager.h)
- [src/terms/term_utils.c](src/terms/term_utils.c)
- [src/terms/term_utils.h](src/terms/term_utils.h)
- [tests/api/test_mcsat_set_var_order.c](tests/api/test_mcsat_set_var_order.c)

</details>



Context Management in Yices2 is a core system component responsible for handling assertions, managing solver states, supporting push/pop operations for incremental solving, and coordinating different theory solvers. The context acts as the central hub that connects the API layer to the underlying term representation, type system, and various solvers.

This document explains how contexts are structured, configured, and used in Yices2. For information about asserting formulas and internalization, see [Assertion and Internalization](#2.3).

## Context Structure

A context in Yices2 is represented by the `context_t` structure defined in `src/context/context_types.h`. The context contains all the state necessary for solving SMT formulas, including:

- Term manager and type system
- Internalization table for converting terms to solver-specific representations
- Core SAT solver (CDCL-based) or MCSAT solver 
- Theory solvers (e.g., E-graph, Simplex, Bitvector solver)
- Push/pop support via an assumption stack
- Error handling mechanism using setjmp/longjmp

```mermaid
graph TD
    Context["context_t"] --> Terms["term_manager_t"]
    Context --> Types["type_table_t *"]
    Context --> Intern["intern_tbl_t"]
    Context --> Sharing["sharing_table_t"]
    Context --> Core["smt_core_t *"]
    Context --> Solvers["Theory Solvers"]
    Context --> AStack["assumption_stack_t"]
    Context --> Env["jmp_buf env"]
    Context --> Status["uint32_t status"]
    Context --> Config["Configuration (logic, mode, flags)"]
    
    Solvers --> Egraph["egraph_t *"]
    Solvers --> Arith["arith_solver"]
    Solvers --> BV["bv_solver"]
    Solvers --> Fun["fun_solver"]
    Solvers --> Quant["quant_solver"]
    Solvers --> MCSAT["mcsat_solver"]
```

Sources: [src/context/context_types.h]()

## Context Creation and Configuration

### Configuration Options

Contexts in Yices2 can be configured for different logics and operating modes. The configuration determines which solvers are created and how they interact:

**Solver Types:**
- DPLLT: Traditional DPLL(T) approach suitable for most theories
- MCSAT: Model-Constructing Satisfiability solver, required for nonlinear arithmetic

**Theory Solvers:**
- E-graph: For equality and uninterpreted functions (UF)
- Simplex: For linear arithmetic (LRA, LIA, LIRA)
- Bitvector solver: For bitvector operations
- Array solver: For arrays with extensionality
- Floyd-Warshall: For difference logic (IDL/RDL)

**Operating Modes:**
- One-shot: Assertions only allowed before satisfiability check
- Multi-check: Incremental assertions allowed, no retraction
- Push-pop: Full incremental solving with assertion retraction
- Interactive: Same as push-pop, with clean recovery from interruptions

```mermaid
flowchart TD
    Config["ctx_config_t configuration"] --> SolverType["Solver Type:
    - DPLLT
    - MCSAT"]
    
    Config --> TheorySolvers["Theory Solvers:
    - E-graph
    - Simplex
    - BV Solver
    - Array Solver
    - Floyd-Warshall"]
    
    Config --> Mode["Operating Mode:
    - One-shot
    - Multi-check
    - Push-pop
    - Interactive"]
    
    Config --> Logic["Logic:
    - QF_UF, QF_LRA, etc.
    - Takes precedence if set"]
    
    Config --> ArithFragment["Arithmetic Fragment:
    - IDL, RDL, LRA, LIA, LIRA"]
    
    Config --> Context["context_t"]
```

Sources: [doc/sphinx/source/context-operations.rst:94-296](), [src/context/context.c:144-225]()

### Creating a Context

A context is created using the `yices_new_context` function, which takes a configuration object that specifies the desired behavior:

1. Create a configuration using `yices_new_config`
2. Set configuration parameters or specify a logic
3. Create the context with the configuration
4. Free the configuration when it's no longer needed

Sources: [doc/sphinx/source/context-operations.rst:38-91](). [src/context/context.c:281-321]()

## Context State and Status

A context maintains a status flag that indicates its current state:

- `STATUS_IDLE`: Initial state, ready to accept assertions
- `STATUS_SEARCHING`: Context is currently searching for a solution
- `STATUS_SAT`: Context is satisfiable
- `STATUS_UNSAT`: Context is unsatisfiable 
- `STATUS_UNKNOWN`: Search was inconclusive
- `STATUS_INTERRUPTED`: Search was interrupted

The status can be queried using `yices_context_status` and affects which operations are allowed on the context.

```mermaid
stateDiagram-v2
    [*] --> IDLE
    IDLE --> UNSAT: assert(false)
    IDLE --> SEARCHING: check
    SEARCHING --> SAT: solution found
    SEARCHING --> UNSAT: proven unsatisfiable
    SEARCHING --> UNKNOWN: incomplete solver
    SEARCHING --> INTERRUPTED: user interrupt
    SAT --> IDLE: reset or push/pop
    UNSAT --> IDLE: reset or push/pop
    UNKNOWN --> IDLE: reset or push/pop
    INTERRUPTED --> IDLE: reset or restore
```

Sources: [doc/sphinx/source/context-operations.rst:527-572](), [src/context/context.c:4072-4078]()

## Push/Pop Operations

Contexts in push-pop mode support incremental solving by allowing assertions to be temporarily retracted:

- `yices_push`: Saves the current state on a stack
- `yices_pop`: Restores to a previously saved state

The implementation uses an assumption stack (`assumption_stack_t`) to track all operations that need to be undone when popping.

```mermaid
sequenceDiagram
    participant App as Application
    participant Ctx as Context
    participant Sol as Solvers
    participant Stack as Assumption Stack
    
    App->>Ctx: yices_push()
    Ctx->>Stack: push_frame()
    Ctx->>Sol: push()
    Note over Ctx,Sol: State saved
    
    App->>Ctx: assert(formula)
    Ctx->>Sol: add constraints
    
    App->>Ctx: yices_pop()
    Ctx->>Stack: pop_frame()
    Ctx->>Sol: pop()
    Note over Ctx,Sol: State restored
```

Each solver in the context implements its own push/pop mechanism, and the context coordinates these operations.

Sources: [src/context/context.c:3881-3921](), [doc/sphinx/source/context-operations.rst:713-714]()

## Solver Coordination

The context manages multiple theory solvers and coordinates their interaction:

1. The core SAT solver assigns values to Boolean variables
2. The context propagates these assignments to theory solvers
3. Theory solvers check consistency and report conflicts
4. The context resolves conflicts and manages interaction

```mermaid
graph TD
    Context["context_t"] --> Core["SAT Core (CDCL)"]
    Context --> Theory["Theory Solvers"]
    
    Core <---> Context
    Theory <---> Context
    
    Theory --> Egraph["E-graph (Equality)"]
    Theory --> Simplex["Simplex (Arithmetic)"]
    Theory --> BV["BV Solver"]
    Theory --> Array["Array Solver"]
    
    Core -- "Boolean assignments" --> Theory
    Theory -- "Theory conflicts" --> Core
```

For MCSAT solving, the interaction is more integrated, with theory solvers directly participating in variable assignments.

Sources: [src/context/context.c:60-75](), [src/context/context.c:4080-4288]()

## Error Handling

Contexts use setjmp/longjmp for error handling, enabling efficient recovery from errors deep in the call stack:

1. A jump buffer (`jmp_buf env`) is established in the context
2. When an error occurs, `longjmp` is called with an error code
3. Control returns to the entry point, and the error code indicates what went wrong

Common error codes include:
- Type mismatch
- Invalid term or type
- Unsupported feature
- Internal errors

Sources: [src/context/context.c:173-215](), [src/context/context.c:1390-1400]()

## Implementation Details

### Context Initialization

When a context is created with `yices_new_context`:

1. The context struct is allocated
2. Term manager and type system are initialized
3. Solvers are created based on configuration
4. Internalization and sharing tables are initialized
5. Error handling is set up

Sources: [src/context/context.c:285-340]()

### Context Memory Management

A context allocates various data structures that need to be properly cleaned up:

1. Memory for the context itself
2. Memory for all solvers
3. Memory for internal tables and buffers
4. Memory for push/pop support

The `yices_free_context` function handles this cleanup, ensuring no memory leaks.

Sources: [src/context/context.c:342-370]()

## Preprocessing Options

Contexts support various preprocessing options that affect how assertions are handled:

- `var-elim`: Eliminate variables by substitution
- `arith-elim`: Gaussian elimination for arithmetic
- `bvarith-elim`: Variable elimination for bitvector arithmetic
- `flatten`: Flatten nested Boolean operators
- `learn-eq`: Heuristic to learn equalities in QF_UF problems
- `break-symmetries`: Detect and break symmetries
- `assert-ite-bounds`: Learn and assert bounds on if-then-else terms

These options can be enabled or disabled using `yices_context_enable_option` and `yices_context_disable_option`.

Sources: [doc/sphinx/source/context-operations.rst:440-513](), [src/context/context.c:3946-3983]()

## Context and Models

When a context is satisfiable, a model can be constructed to extract the values of terms:

1. The model captures the current state of all solvers
2. Values of theory variables are extracted
3. These values are used to compute the values of user terms

The `yices_get_model` function builds a model from a satisfiable context.

Sources: [doc/sphinx/source/context-operations.rst:713-714](), [doc/sphinx/source/model-operations.rst:24-66]()

Sources: [src/context/context.c](), [src/context/context_types.h](), [doc/sphinx/source/context-operations.rst]()

---

# Page: Assertion and Internalization

# Assertion and Internalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [Makefile.build](Makefile.build)
- [configure.ac](configure.ac)
- [make.include.in](make.include.in)
- [src/Makefile](src/Makefile)
- [src/api/yices_api.c](src/api/yices_api.c)
- [src/api/yices_api_lock_free.h](src/api/yices_api_lock_free.h)
- [src/api/yices_error.c](src/api/yices_error.c)
- [src/context/context.c](src/context/context.c)
- [src/context/context.h](src/context/context.h)
- [src/context/context_simplifier.c](src/context/context_simplifier.c)
- [src/context/context_simplifier.h](src/context/context_simplifier.h)
- [src/context/context_solver.c](src/context/context_solver.c)
- [src/context/context_types.h](src/context/context_types.h)
- [src/context/context_utils.c](src/context/context_utils.c)
- [src/context/context_utils.h](src/context/context_utils.h)
- [src/include/yices.h](src/include/yices.h)
- [src/include/yices_limits.h](src/include/yices_limits.h)
- [src/include/yices_types.h](src/include/yices_types.h)
- [src/solvers/cdcl/smt_core.c](src/solvers/cdcl/smt_core.c)
- [src/solvers/cdcl/smt_core.h](src/solvers/cdcl/smt_core.h)
- [src/solvers/cdcl/smt_core_printer.c](src/solvers/cdcl/smt_core_printer.c)
- [src/terms/bit_term_conversion.c](src/terms/bit_term_conversion.c)
- [src/terms/bvarith64_buffer_terms.c](src/terms/bvarith64_buffer_terms.c)
- [src/terms/bvarith_buffer_terms.c](src/terms/bvarith_buffer_terms.c)
- [src/terms/bvfactor_buffers.c](src/terms/bvfactor_buffers.c)
- [src/terms/bvfactor_buffers.h](src/terms/bvfactor_buffers.h)
- [src/terms/bvlogic_buffers.c](src/terms/bvlogic_buffers.c)
- [src/terms/bvpoly_buffers.c](src/terms/bvpoly_buffers.c)
- [src/terms/bvpoly_buffers.h](src/terms/bvpoly_buffers.h)
- [src/terms/elim_subst.c](src/terms/elim_subst.c)
- [src/terms/elim_subst.h](src/terms/elim_subst.h)
- [src/terms/full_subst.c](src/terms/full_subst.c)
- [src/terms/power_products.c](src/terms/power_products.c)
- [src/terms/power_products.h](src/terms/power_products.h)
- [src/terms/rba_buffer_terms.c](src/terms/rba_buffer_terms.c)
- [src/terms/term_manager.c](src/terms/term_manager.c)
- [src/terms/term_manager.h](src/terms/term_manager.h)
- [src/terms/term_utils.c](src/terms/term_utils.c)
- [src/terms/term_utils.h](src/terms/term_utils.h)
- [tests/regress/mcsat/nra/assumptions/issue296.smt2](tests/regress/mcsat/nra/assumptions/issue296.smt2)
- [tests/regress/mcsat/nra/assumptions/issue296.smt2.gold](tests/regress/mcsat/nra/assumptions/issue296.smt2.gold)
- [utils/gmp_version](utils/gmp_version)
- [utils/lib_name](utils/lib_name)
- [utils/yices_version](utils/yices_version)

</details>



This page explains how formulas are asserted into a context and internalized into the solver's internal representation in Yices. Assertion is the process of adding formulas to be solved, while internalization is the conversion of these formulas into specialized representations that can be efficiently processed by the various theory solvers. This mechanism forms the bridge between the user-facing term representation and the internal solver engines.

For information about term representation itself, see [Term and Type Representation](#2.1). For context management operations like push/pop, see [Context Management](#2.2).

## Assertion Process

When users assert formulas in Yices (via API calls like `yices_assert_formula`), these formulas enter a processing pipeline:

1. The formula is simplified and preprocessed
2. The formula is added to the assertion stack in the context
3. The formula is internalized into the solver's internal representation
4. Propagation and theory reasoning may be triggered

```mermaid
flowchart LR
    userFormula["User Formula"] --> simplify["Simplification"]
    simplify --> assert["Add to Assertion Stack"]
    assert --> internalize["Internalization"]
    internalize --> sat["SAT Solver"]
    internalize --> theories["Theory Solvers"]
    
    classDef process fill:#f9f,stroke:#333,stroke-width:1px;
    classDef data fill:#fff,stroke:#333,stroke-width:1px;
    
    class userFormula,assert data;
    class simplify,internalize,sat,theories process;
```

Sources: [src/context/context.c](). [src/context/context_simplifier.c](). [src/context/context_solver.c]().

### Formula Simplification

Before internalization, formulas undergo simplification to reduce complexity:

```mermaid
flowchart TD
    formula["Input Formula"] --> rootReduce["Root Term Reduction"]
    rootReduce --> simplify["Term Simplification"]
    simplify --> specialized["Specialized Simplifications"]
    specialized --> substitute["Substitution/Rewriting"]
    substitute --> output["Simplified Formula"]
    
    specialized --> |"if-then-else"| iteFlat["ITE Flattening"]
    specialized --> |"eq abstraction"| eqAbstract["Equality Abstraction"]
    specialized --> |"arithm"| arithSimp["Arithmetic Simplification"]
    specialized --> |"BV"| bvSimp["BitVector Simplification"]
    
    classDef process fill:#f9f,stroke:#333,stroke-width:1px;
    classDef data fill:#fff,stroke:#333,stroke-width:1px;
    
    class formula,output data;
    class rootReduce,simplify,specialized,substitute,iteFlat,eqAbstract,arithSimp,bvSimp process;
```

Sources: [src/context/context_simplifier.c:60-629](). [src/terms/term_utils.c]().

## Internalization Process

Internalization converts terms into specialized internal representations that can be efficiently processed by the solver engines. This is a key part of the SMT solving process as it bridges the gap between user-level term representation and solver-specific data structures.

```mermaid
flowchart TD
    term["Term"] --> checkType{"Term Type?"}
    
    checkType --> |"Boolean"| boolIntern["Internalize to Literal"]
    checkType --> |"Arithmetic"| arithIntern["Internalize to Arithmetic Variable"]
    checkType --> |"BitVector"| bvIntern["Internalize to BV Variable"]
    checkType --> |"Other"| otherIntern["Internalize to E-graph Term"]
    
    boolIntern --> literal["SAT Solver Literal"]
    arithIntern --> arithVar["Arithmetic Theory Variable"]
    bvIntern --> bvVar["BitVector Theory Variable"]
    otherIntern --> egraphTerm["E-graph Term"]
    
    classDef process fill:#f9f,stroke:#333,stroke-width:1px;
    classDef data fill:#fff,stroke:#333,stroke-width:1px;
    
    class term,literal,arithVar,bvVar,egraphTerm data;
    class checkType,boolIntern,arithIntern,bvIntern,otherIntern process;
```

Sources: [src/context/context.c:60-74](). [src/context/context.c:71-74]().

### Internalization Functions

Yices uses four main internalization functions that convert terms to different internal representations:

| Function | Purpose | Target Representation |
|----------|---------|------------------------|
| `internalize_to_eterm` | Convert a term to an E-graph term | E-graph terms for equality reasoning |
| `internalize_to_literal` | Convert a boolean term to a literal | Literals for the SAT solver |
| `internalize_to_arith` | Convert arithmetic terms to variables | Variables for the arithmetic solver |
| `internalize_to_bv` | Convert bitvector terms to variables | Variables for the bitvector solver |

Sources: [src/context/context.c:71-74](). [src/context/context.c:71-175]().

### Converting Terms to Egraph Terms

E-graph terms are used for equality reasoning and for handling uninterpreted functions, tuples, and other structured types:

```mermaid
flowchart TD
    term["Term t"] --> isRoot{"Is Root?"}
    isRoot --> |"No"| getRoot["Get Root Term"]
    getRoot --> alreadyDone
    
    isRoot --> |"Yes"| alreadyDone{"Already\nInternalized?"}
    alreadyDone --> |"Yes"| convert["Extract Stored Representation"]
    alreadyDone --> |"No"| analyze{"Term Kind?"}
    
    analyze --> |"App"| appConvert["Map Apply to E-term"]
    analyze --> |"Tuple"| tupleConvert["Create Tuple E-term"]
    analyze --> |"Select"| selectConvert["Map Select to E-term"]
    analyze --> |"ITE"| iteConvert["Map ITE to E-term"]
    analyze --> |"Other"| otherConvert["Create Appropriate E-term"]
    
    appConvert --> storeIntern["Store Internalization"]
    tupleConvert --> storeIntern
    selectConvert --> storeIntern
    iteConvert --> storeIntern
    otherConvert --> storeIntern
    
    storeIntern --> result["E-graph Term"]
    convert --> result
    
    classDef process fill:#f9f,stroke:#333,stroke-width:1px;
    classDef data fill:#fff,stroke:#333,stroke-width:1px;
    class term,result data;
    class isRoot,getRoot,alreadyDone,analyze,appConvert,tupleConvert,selectConvert,iteConvert,otherConvert,storeIntern,convert process;
```

Sources: [src/context/context.c:71-437](). [src/context/context.c:284-437]().

### Converting Terms to Literals

Boolean terms are converted to literals that can be handled by the SAT solver:

```mermaid
flowchart TD
    boolTerm["Boolean Term t"] --> isRoot{"Is Root?"}
    isRoot --> |"No"| getRoot["Get Root Term"]
    getRoot --> alreadyDone
    
    isRoot --> |"Yes"| alreadyDone{"Already\nInternalized?"}
    alreadyDone --> |"Yes"| convert["Extract Literal"]
    alreadyDone --> |"No"| analyze{"Term Kind?"}
    
    analyze --> |"True/False"| constConvert["Create Constant Literal"]
    analyze --> |"Boolean"| boolVar["Create Boolean Variable"]
    analyze --> |"Composite"| atomic["Create Atomic Boolean (atom)"]
    analyze --> |"ITE"| iteConvert["Process ITE Conditional"]
    
    constConvert --> storeIntern["Store Internalization"]
    boolVar --> storeIntern
    atomic --> storeIntern
    iteConvert --> storeIntern
    
    storeIntern --> result["SAT Literal"]
    convert --> result
    
    classDef process fill:#f9f,stroke:#333,stroke-width:1px;
    classDef data fill:#fff,stroke:#333,stroke-width:1px;
    class boolTerm,result data;
    class isRoot,getRoot,alreadyDone,analyze,constConvert,boolVar,atomic,iteConvert,storeIntern,convert process;
```

Sources: [src/context/context.c:700-956](). [src/solvers/cdcl/smt_core.c]().

## Internalization Table

The internalization table is a key data structure that maps terms to their internal representations, preventing redundant internalization and enabling efficient lookup:

```mermaid
flowchart LR
    subgraph "Internalization Table"
        rootMap["Root Term Map"]
        internMap["Internalization Map"]
        typeMap["Type Map"]
    end
    
    term["Term t"] --> rootMap
    rootMap --> internMap
    rootMap --> typeMap
    
    internMap --> |"Maps to"| internalRep["Internal Representation"]
    typeMap --> |"Maps to"| type["Term Type"]
    
    internalRep --> |"E-graph Term"| egraph["E-graph Occurrence"]
    internalRep --> |"Literal"| lit["SAT Literal"]
    internalRep --> |"Theory Var"| tvar["Theory Variable"]
    
    classDef data fill:#fff,stroke:#333,stroke-width:1px;
    classDef map fill:#f9f,stroke:#333,stroke-width:1px;
    class term,internalRep,type,egraph,lit,tvar data;
    class rootMap,internMap,typeMap map;
```

Sources: [src/context/context.c:1960-2100](). [src/context/internalization_table.c]().

### Encoding of Internalization Codes

Internalization uses a clever encoding scheme to store different types of representations in a single integer:

```mermaid
flowchart TD
    code["Internalization Code"] --> decode{"Code Type?"}
    
    decode --> |"00 (E-term)"| eterm["E-graph Term (direct in code)"]
    decode --> |"01 (Literal)"| literal["SAT Literal (encoded in code)"]
    decode --> |"10 (Theory Var)"| tvar["Theory Variable (encoded in code)"]
    decode --> |"11 (Reserved)"| rsvd["Reserved/Error"]
    
    classDef data fill:#fff,stroke:#333,stroke-width:1px;
    classDef process fill:#f9f,stroke:#333,stroke-width:1px;
    
    class code,eterm,literal,tvar,rsvd data;
    class decode process;
```

Sources: [src/context/internalization_codes.h](). [src/context/context.c:183-220]().

## Integration with Solver Core

After terms are internalized, they are sent to the appropriate solvers for processing:

```mermaid
flowchart TD
    assertion["Formula Assertion"] --> simplify["Simplification"]
    simplify --> internalize["Internalization"]
    
    internalize --> satLit["SAT Literals"]
    internalize --> theoryVars["Theory Variables"]
    internalize --> eterms["E-graph Terms"]
    
    satLit --> satSolver["SAT Solver (CDCL)"]
    theoryVars --> theorySolvers["Theory Solvers"]
    eterms --> egraph["E-graph Solver"]
    
    satSolver <--> theorySolvers
    satSolver <--> egraph
    theorySolvers <--> egraph
    
    satSolver --> issat{"SAT?"}
    issat --> |"Yes"| model["Build Model"]
    issat --> |"No"| unsat["UNSAT"]
    issat --> |"Unknown"| unknown["Unknown"]
    
    classDef process fill:#f9f,stroke:#333,stroke-width:1px;
    classDef data fill:#fff,stroke:#333,stroke-width:1px;
    classDef decision fill:#fff,stroke:#333,stroke-width:1px,shape:diamond;
    
    class assertion,satLit,theoryVars,eterms,model,unsat,unknown data;
    class simplify,internalize,satSolver,theorySolvers,egraph process;
    class issat decision;
```

Sources: [src/context/context_solver.c:136-242](). [src/solvers/cdcl/smt_core.c:1047-1100]().

## Error Handling during Internalization

During internalization, various errors may occur if terms cannot be handled by the current solver configuration:

| Error Code | Description | Cause |
|------------|-------------|-------|
| `INTERNAL_ERROR` | Internal error | Unexpected state or memory corruption |
| `UTYPE_NOT_SUPPORTED` | Uninterpreted type not supported | Missing E-graph solver |
| `SCALAR_NOT_SUPPORTED` | Scalar type not supported | Missing E-graph solver |
| `UF_NOT_SUPPORTED` | Uninterpreted function not supported | Missing E-graph solver |
| `TUPLE_NOT_SUPPORTED` | Tuple type not supported | Missing E-graph solver |
| `HIGH_ORDER_FUN_NOT_SUPPORTED` | Higher-order function not supported | Missing function solver |

Sources: [src/context/context.c:228-257](). [src/api/yices_error.c]().

## Performance Optimizations

Several optimizations improve the efficiency of internalization:

1. **Term Sharing**: Common subterms are internalized only once
2. **Simplification**: Terms are simplified before internalization
3. **Conditional ITE Flattening**: Nested if-then-else expressions are flattened when beneficial
4. **Skolemization**: For tuple selects and quantifiers, skolem terms are created
5. **Caching**: The internalization table caches mappings from terms to internal representations

Sources: [src/context/context.c:443-532](). [src/context/context_simplifier.c:60-122]().

---

# Page: CDCL-based SAT Solving

# CDCL-based SAT Solving

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [Makefile.build](Makefile.build)
- [configure.ac](configure.ac)
- [make.include.in](make.include.in)
- [src/Makefile](src/Makefile)
- [src/api/yices_api.c](src/api/yices_api.c)
- [src/api/yices_api_lock_free.h](src/api/yices_api_lock_free.h)
- [src/api/yices_error.c](src/api/yices_error.c)
- [src/context/context.h](src/context/context.h)
- [src/context/context_solver.c](src/context/context_solver.c)
- [src/frontend/yices_sat_new.c](src/frontend/yices_sat_new.c)
- [src/include/yices.h](src/include/yices.h)
- [src/include/yices_types.h](src/include/yices_types.h)
- [src/io/term_printer.c](src/io/term_printer.c)
- [src/solvers/bv/bvbound_cache.c](src/solvers/bv/bvbound_cache.c)
- [src/solvers/cdcl/clause_pool.c](src/solvers/cdcl/clause_pool.c)
- [src/solvers/cdcl/clause_pool.h](src/solvers/cdcl/clause_pool.h)
- [src/solvers/cdcl/delegate.c](src/solvers/cdcl/delegate.c)
- [src/solvers/cdcl/delegate.h](src/solvers/cdcl/delegate.h)
- [src/solvers/cdcl/new_sat_solver.c](src/solvers/cdcl/new_sat_solver.c)
- [src/solvers/cdcl/new_sat_solver.h](src/solvers/cdcl/new_sat_solver.h)
- [src/solvers/cdcl/sat_parameters.h](src/solvers/cdcl/sat_parameters.h)
- [src/solvers/cdcl/sat_solver.h](src/solvers/cdcl/sat_solver.h)
- [src/solvers/cdcl/sat_solver_base_types.h](src/solvers/cdcl/sat_solver_base_types.h)
- [src/solvers/cdcl/smt_core.c](src/solvers/cdcl/smt_core.c)
- [src/solvers/cdcl/smt_core.h](src/solvers/cdcl/smt_core.h)
- [src/solvers/cdcl/smt_core_base_types.h](src/solvers/cdcl/smt_core_base_types.h)
- [src/solvers/cdcl/smt_core_printer.c](src/solvers/cdcl/smt_core_printer.c)
- [src/terms/bv_slices.c](src/terms/bv_slices.c)
- [src/terms/bv_slices.h](src/terms/bv_slices.h)
- [src/terms/subst_cache.c](src/terms/subst_cache.c)
- [src/utils/arena.c](src/utils/arena.c)
- [src/utils/tag_map.h](src/utils/tag_map.h)
- [tests/regress/mcsat/nra/assumptions/issue296.smt2](tests/regress/mcsat/nra/assumptions/issue296.smt2)
- [tests/regress/mcsat/nra/assumptions/issue296.smt2.gold](tests/regress/mcsat/nra/assumptions/issue296.smt2.gold)
- [tests/unit/test_pool_alloc.c](tests/unit/test_pool_alloc.c)
- [utils/gmp_version](utils/gmp_version)
- [utils/lib_name](utils/lib_name)
- [utils/show_data.c](utils/show_data.c)
- [utils/yices_version](utils/yices_version)

</details>



This page describes the Conflict-Driven Clause Learning (CDCL) SAT solver implementation in Yices2. The CDCL solver provides the boolean reasoning foundation for the SMT solver, implementing efficient propositional satisfiability checking and integrating with theory solvers to enable DPLL(T) functionality. For information about how this integrates with the overall SMT solving process, see [Core Architecture](#2) and [Theory Solvers](#5).

## CDCL Algorithm Overview

CDCL is a state-of-the-art algorithm for solving Boolean satisfiability (SAT) problems. It extends the classic DPLL algorithm with:

1. Conflict-driven learning: When a conflict is detected, the algorithm analyzes the cause and learns a new clause to avoid similar conflicts
2. Non-chronological backtracking: The algorithm can jump back multiple decision levels based on conflict analysis
3. Efficient propagation using watched literals
4. Dynamic variable selection heuristics
5. Periodic restarts and clause database management

The implementation in Yices2 follows this algorithmic pattern while adding several optimizations for performance.

```mermaid
flowchart TD
    A["Initialize"] --> B["Preprocess"]
    B --> C["Main Loop"]
    C --> D["Decision\nSelect unassigned variable"]
    D --> E["Propagation\nInfer assignments"]
    E --> F{"Conflict?"}
    F -->|"Yes"| G["Conflict Analysis\nLearn new clause"]
    G --> H{"Conflict at\nlevel 0?"}
    H -->|"Yes"| I["UNSAT"]
    H -->|"No"| J["Backtrack\nto appropriate level"]
    J --> E
    F -->|"No"| K{"All variables\nassigned?"}
    K -->|"Yes"| L["SAT"]
    K -->|"No"| D
```

Sources: [src/solvers/cdcl/new_sat_solver.c:246-399](), [src/solvers/cdcl/smt_core.c:146-242]()

## Core Data Structures

The CDCL implementation in Yices2 relies on several key data structures:

```mermaid
classDiagram
    class sat_solver_t {
        +clause_pool_t clauses
        +vector_t* watches
        +assignment_stack assignments
        +trail_t trail
        +nvar_heap_t heap
        +stats_t stats
    }
    
    class clause_pool_t {
        +uint32_t* data
        +uint32_t learned
        +uint32_t size
        +uint32_t capacity
        +uint32_t padding
    }
    
    class nclause_t {
        +uint32_t len
        +union aux
        +literal_t c[0]
    }
    
    class watch_t {
        +uint32_t capacity
        +uint32_t size
        +uint32_t data[0]
    }
    
    class assignment_stack {
        +assignment_t* stack
        +uint32_t top
        +uint32_t capacity
    }
    
    class nvar_heap_t {
        +bvar_t* heap
        +double* activity
        +uint32_t* index
        +uint32_t size
        +uint32_t capacity
    }
    
    sat_solver_t --> clause_pool_t : "stores clauses"
    sat_solver_t --> watch_t : "watched literals"
    sat_solver_t --> assignment_stack : "variable assignments"
    sat_solver_t --> nvar_heap_t : "variable ordering"
    clause_pool_t -- nclause_t : "contains"
```

### Solver Structure

The main solver structure `sat_solver_t` manages the state of the SAT solver, including:

- Pool of clauses (problem clauses and learned clauses)
- Watch lists for efficient propagation
- Variable assignments and decision levels
- Variable activity heap for decision heuristics
- Statistics and parameters

### Clause Representation

Clauses are stored in a pool (`clause_pool_t`) as arrays of literals:

- Each clause has a header containing its length and auxiliary data
- For problem clauses, the auxiliary data is used for subsumption checks
- For learned clauses, the auxiliary data stores the clause activity
- The first two literals of each clause are designated as watched literals

### Watch Lists

The solver uses a two-watched-literals scheme for efficient unit propagation:

- Each literal has a watch list containing clauses where it's a watched literal
- When a literal is assigned false, only its watch list needs to be checked
- Binary clauses receive special treatment for additional efficiency

### Variable Ordering

The variable ordering for decisions is maintained in a heap (`nvar_heap_t`) based on activity scores:

- Variables with higher activity scores are selected first
- Activity scores are updated during conflict analysis
- Periodically scaled to prevent overflow

Sources: [src/solvers/cdcl/new_sat_solver.h:73-246](), [src/solvers/cdcl/new_sat_solver.c:186-254](), [src/solvers/cdcl/smt_core.h:110-276]()

## Initialization and Configuration

The SAT solver is initialized with various parameters that control its behavior:

```c
// Initialize solver with n variables
void init_nsat_solver(sat_solver_t *solver, uint32_t n, bool preproc);

// Configure behavior
void nsat_set_randomness(sat_solver_t *solver, float random_probability);
void nsat_set_var_decay(sat_solver_t *solver, double decay);
void nsat_set_clause_decay(sat_solver_t *solver, float decay);
void nsat_set_reduce_fraction(sat_solver_t *solver, uint32_t fraction);
```

The solver supports multiple configuration parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `VAR_DECAY_FACTOR` | 0.95 | Decay factor for variable activities |
| `CLAUSE_DECAY_FACTOR` | 0.999 | Decay factor for clause activities |
| `VAR_RANDOM_FACTOR` | 0.02 | Probability of random decisions |
| `KEEP_LBD` | 4 | LBD threshold for keeping learned clauses |
| `REDUCE_FACTOR` | 1.05 | Growth factor for clause reduction threshold |
| `RESTART_INTERVAL` | 10 | Minimal number of conflicts between restarts |

Sources: [src/solvers/cdcl/new_sat_solver.c:246-399](), [src/solvers/cdcl/delegate.c:126-136]()

## CDCL Algorithm Phases

### Decision Making

The decision phase selects an unassigned variable and assigns it a value:

```c
literal_t select_unassigned_literal(smt_core_t *core);
void decide_literal(smt_core_t *core, literal_t l);
```

The variable selection heuristic combines:
- VSIDS (Variable State Independent Decaying Sum) - variables involved in recent conflicts are preferred
- Random decisions with a small probability (controlled by `VAR_RANDOM_FACTOR`)
- Phase saving for value selection - remembers and reuses previous assignments

### Propagation

The propagation phase infers variable assignments based on current decisions:

```c
void smt_process(smt_core_t *core);
void smt_bounded_process(smt_core_t *core, uint64_t conflict_limit);
```

Propagation includes:
- Boolean constraint propagation (BCP) using watched literals
- Theory propagation when integrated with theory solvers
- Conflict detection when a clause becomes falsified

The watched literal scheme ensures efficient propagation:
- Only the watch lists of falsified literals need to be examined
- Watched literals are maintained to be either satisfied or undefined
- Binary clauses are handled specially for efficiency

### Conflict Analysis and Learning

When a conflict is detected, the solver analyzes the cause and learns a new clause:

```c
void analyze_final_conflict(sat_solver_t *solver);
void analyze_conflict(sat_solver_t *solver);
```

The conflict analysis:
1. Constructs the 1UIP (First Unique Implication Point) clause
2. Minimizes the clause when possible
3. Computes the LBD (Literal Block Distance) of the learned clause
4. Updates variable activities based on involvement in the conflict
5. Determines the backtrack level

### Backtracking

After conflict analysis, the solver backtracks to the appropriate decision level:

```c
void backtrack(sat_solver_t *solver, uint32_t level);
```

The backtracking:
1. Undoes assignments down to the target level
2. Maintains phase information for future decisions
3. Prepares for propagating the newly learned clause

Sources: [src/solvers/cdcl/new_sat_solver.c:5183-5448](), [src/solvers/cdcl/smt_core.c:969-1082](), [src/context/context_solver.c:146-188]()

## Integration with Theory Solvers (DPLL(T))

The CDCL SAT solver integrates with theory solvers to form a DPLL(T) architecture:

```mermaid
flowchart LR
    A["CDCL SAT Solver\n(Core)"] <--> B["SMT Core"]
    B <--> C["Egraph\n(UF Theory)"]
    B <--> D["Simplex\n(Arithmetic)"]
    B <--> E["BitVector\nSolver"]
    B <--> F["Function\nSolver"]
```

The integration happens through:

1. Theory propagation: Theory solvers can infer new assignments
   ```c
   void smt_th_check_and_propagate(smt_core_t *core);
   ```

2. Theory conflict handling: Theory solvers can report conflicts
   ```c
   void smt_learn_from_theory_conflict(smt_core_t *core, literal_t *conflict);
   ```

3. Theory-specific branching heuristics
   ```c
   literal_t theory_branch(smt_core_t *core, literal_t l);
   ```

This architecture allows the SAT solver to handle the boolean structure of the formula while delegating theory-specific reasoning to specialized solvers.

Sources: [src/solvers/cdcl/smt_core.c:340-409](), [src/context/context_solver.c:330-349]()

## Heuristics and Optimizations

### Variable Activity Heuristics

The VSIDS (Variable State Independent Decaying Sum) heuristic guides decision making:

- Variables involved in conflicts have their activity increased
- Activities decay over time to favor recent conflicts
- Variables with higher activity are selected first for decisions

```c
void bump_variable_activity(sat_solver_t *solver, bvar_t x);
void decay_variable_activities(sat_solver_t *solver);
```

### Restart Strategies

The solver implements several restart strategies:

- Geometric: Restart after a geometrically increasing number of conflicts
- Luby: Use the Luby sequence to determine restart intervals
- Adaptive: Adjust restart frequency based on search progress

```c
bool time_to_restart(sat_solver_t *solver);
void restart(sat_solver_t *solver);
```

### Clause Database Management

Learned clauses are periodically evaluated and some are removed:

```c
void reduce_clause_database(sat_solver_t *solver);
```

Clauses are evaluated based on:
- LBD (Literal Block Distance): Measures clause quality
- Activity: Indicates how frequently the clause has been involved in conflicts
- Size: Smaller clauses are generally more valuable

### Preprocessing Techniques

The solver includes several preprocessing techniques to simplify formulas:

```c
sat_status_t nsat_apply_preprocessing(sat_solver_t *solver);
```

Preprocessing includes:
- Subsumption: Remove clauses that are subsumed by others
- Variable elimination: Eliminate variables by resolution
- Failed literal detection: Identify literals that lead to immediate conflicts
- Binary clause simplification: Optimize handling of binary clauses

Sources: [src/solvers/cdcl/new_sat_solver.c:3890-4189](), [src/solvers/cdcl/new_sat_solver.c:4585-4849](), [src/context/context_solver.c:190-242]()

## Solver Delegation

Yices2 also supports delegating SAT solving to external solvers:

```c
void init_delegate(delegate_t *d, delegate_type_t solver_type, uint32_t nvars);
```

Supported external solvers (subject to build configuration):
- CaDiCaL
- CryptoMiniSat
- Kissat

This allows leveraging specialized external SAT solvers while maintaining the SMT integration.

Sources: [src/solvers/cdcl/delegate.c:126-136](), [src/solvers/cdcl/delegate.h:41-87]()

---

# Page: Clause Management

# Clause Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/frontend/yices_sat_new.c](src/frontend/yices_sat_new.c)
- [src/io/term_printer.c](src/io/term_printer.c)
- [src/solvers/bv/bvbound_cache.c](src/solvers/bv/bvbound_cache.c)
- [src/solvers/cdcl/clause_pool.c](src/solvers/cdcl/clause_pool.c)
- [src/solvers/cdcl/clause_pool.h](src/solvers/cdcl/clause_pool.h)
- [src/solvers/cdcl/delegate.c](src/solvers/cdcl/delegate.c)
- [src/solvers/cdcl/delegate.h](src/solvers/cdcl/delegate.h)
- [src/solvers/cdcl/new_sat_solver.c](src/solvers/cdcl/new_sat_solver.c)
- [src/solvers/cdcl/new_sat_solver.h](src/solvers/cdcl/new_sat_solver.h)
- [src/solvers/cdcl/sat_parameters.h](src/solvers/cdcl/sat_parameters.h)
- [src/solvers/cdcl/sat_solver.h](src/solvers/cdcl/sat_solver.h)
- [src/solvers/cdcl/sat_solver_base_types.h](src/solvers/cdcl/sat_solver_base_types.h)
- [src/solvers/cdcl/smt_core_base_types.h](src/solvers/cdcl/smt_core_base_types.h)
- [src/terms/bv_slices.c](src/terms/bv_slices.c)
- [src/terms/bv_slices.h](src/terms/bv_slices.h)
- [src/terms/subst_cache.c](src/terms/subst_cache.c)
- [src/utils/arena.c](src/utils/arena.c)
- [src/utils/tag_map.h](src/utils/tag_map.h)
- [tests/unit/test_pool_alloc.c](tests/unit/test_pool_alloc.c)
- [utils/show_data.c](utils/show_data.c)

</details>



This page describes the clause management system in the Yices SMT Solver's CDCL (Conflict-Driven Clause Learning) SAT solver. The system is responsible for efficiently storing, accessing, and managing clauses in memory, including both original problem clauses and learned clauses generated during conflict analysis. For details on how clauses are used in the CDCL solving process, see [CDCL-based SAT Solving](#3) and for details on decision making and propagation, see [Decision Making and Propagation](#3.2).

## Clause Pool Structure

The Yices SAT solver uses a compact, efficient data structure called the `clause_pool_t` to store all clauses. This structure is designed to minimize memory usage while providing fast access to clauses.

```mermaid
classDiagram
    class clause_pool_t {
        uint32_t *data
        uint32_t learned
        uint32_t size
        uint32_t capacity
        uint32_t available
        uint32_t num_prob_clauses
        uint32_t num_prob_literals
        uint32_t num_learned_clauses
        uint32_t num_learned_literals
    }
    
    class nclause_t {
        uint32_t len
        aux: union{uint32_t d, float f}
        literal_t c[0]
    }
    
    clause_pool_t --> nclause_t : "stores"
```

The clause pool is a contiguous array of 32-bit integers with three key regions:
1. Problem clauses (original clauses in the problem): `data[0 ... learned-1]`
2. Learned clauses (generated during conflict analysis): `data[learned ... size-1]`
3. Unused space: `data[size ... capacity-1]`

Sources: [src/solvers/cdcl/new_sat_solver.h:212-246](), [src/solvers/cdcl/clause_pool.h:91-102]()

### Memory Layout in the Clause Pool

```mermaid
graph TD
    subgraph "Clause Pool Memory Layout"
        direction LR
        A["data array start"] --> B["Problem Clauses"] 
        B --> C["Learned Clauses"]
        C --> D["Unused Space"]
        
        L1["data[0]"] --> L2["..."]
        L2 --> L3["data[learned-1]"]
        L3 --> L4["data[learned]"]
        L4 --> L5["..."]
        L5 --> L6["data[size-1]"]
        L6 --> L7["data[size]"]
        L7 --> L8["..."]
        L8 --> L9["data[capacity-1]"]
    end
```

Key statistics maintained by the clause pool:
- `num_prob_clauses`: Number of problem clauses
- `num_prob_literals`: Total number of literals in problem clauses
- `num_learned_clauses`: Number of learned clauses
- `num_learned_literals`: Total number of literals in learned clauses

Sources: [src/solvers/cdcl/clause_pool.h:91-102](), [src/solvers/cdcl/new_sat_solver.c:796-796]()

## Clause Representation

Each clause is stored in the pool as a sequence of 32-bit integers aligned at 4-byte boundaries. The structure includes a header followed by the literals of the clause.

```mermaid
graph LR
    subgraph "Clause Structure"
        direction LR
        A["Length"] --> B["Auxiliary Data"]
        B --> C["Watched Literal 1"]
        C --> D["Watched Literal 2"] 
        D --> E["Remaining Literals..."]
    end
```

### Clause Format

A clause at index `i` in the pool has the following format:
- `data[i]`: Length of the clause (number of literals)
- `data[i+1]`: Auxiliary data 
  - For problem clauses: Bit signature to accelerate subsumption checks
  - For learned clauses: Clause activity (stored as a float)
- `data[i+2]`: First watched literal
- `data[i+3]`: Second watched literal
- `data[i+4...i+n+1]`: Remaining literals of the clause (if any)

The total size of a clause with n literals is rounded up to the nearest multiple of 4 to maintain alignment.

Sources: [src/solvers/cdcl/new_sat_solver.c:886-902](), [src/solvers/cdcl/clause_pool.h:44-74]()

### Padding Blocks

When clauses are deleted or shrunk, gaps appear in the pool. These gaps are managed as padding blocks to facilitate future allocation and garbage collection:

```mermaid
graph TD
    subgraph "Padding Block"
        direction LR
        A["data[i] = 0"] --> B["data[i+1] = size of padding"]
        B --> C["Unused space..."]
    end
```

A padding block at index `i` is identified by:
- `data[i] = 0` (This distinguishes it from clauses, which have length ≥ 2)
- `data[i+1]` = Size of the padding block (always a multiple of 4)

Sources: [src/solvers/cdcl/new_sat_solver.c:1155-1180](), [src/solvers/cdcl/clause_pool.h:65-74]()

## Clause Pool Operations

### Initialization and Memory Management

The clause pool is initially allocated with a default capacity of 262,144 elements (approximately 1MB). The allocation is expanded as needed, with careful management to avoid frequent reallocations.

```c
// Initial and maximal capacity
#define DEF_CLAUSE_POOL_CAPACITY 262144
#define MAX_CLAUSE_POOL_CAPACITY (MAX_ARRAY32_SIZE & ~3)
```

Sources: [src/solvers/cdcl/new_sat_solver.c:782-795](), [src/solvers/cdcl/clause_pool.c:52-55]()

### Memory Expansion Strategy

When more space is needed, the pool capacity is increased using a growth formula designed to balance memory usage with reallocation frequency:

```c
static inline uint32_t pool_cap_increase(uint32_t cap) {
  return ((cap >> 1) + (cap >> 6) + (cap >> 7) + 2048) & ~3;
}
```

This formula increases capacity by roughly 53% plus a constant, ensuring growth from 262,144 to approximately 4 billion before arithmetic overflow.

Sources: [src/solvers/cdcl/new_sat_solver.c:747-748](), [src/solvers/cdcl/clause_pool.c:67-69]()

### Clause Addition

The system provides dedicated functions for adding problem clauses and learned clauses:

```mermaid
flowchart TB
    A["Allocate Memory"] --> B["Set Clause Header"]
    B --> C["Copy Literals"]
    C --> D["Update Statistics"]
    
    subgraph "Problem Clause"
        E["clause_pool_add_problem_clause()"]
    end
    
    subgraph "Learned Clause"
        F["clause_pool_add_learned_clause()"]
    end
    
    E --> A
    F --> A
```

The process includes:
1. Allocating space in the pool (with expansion if needed)
2. Setting the clause header (length and auxiliary data)
3. Copying the literals into the allocated space
4. Updating the pool statistics

Sources: [src/solvers/cdcl/new_sat_solver.c:886-935](), [src/solvers/cdcl/clause_pool.c:149-151]()

### Clause Access and Iteration

Clauses are accessed via their index in the pool. The system provides functions to:

- Check if an index is a valid clause: `clause_is_live()`
- Access the clause at a given index: `clause_of_idx()`
- Get the watched literals: `first_literal_of_clause()`, `second_literal_of_clause()`
- Get the clause length: `clause_length()`
- Get the clause's literals: `clause_literals()`

To iterate through clauses, functions navigate around padding blocks:
- `clause_pool_first_clause()`: Get the first clause in the pool
- `clause_pool_first_learned_clause()`: Get the first learned clause
- `clause_pool_next_clause()`: Get the next clause after a given clause

Sources: [src/solvers/cdcl/new_sat_solver.c:942-1308](), [src/solvers/cdcl/clause_pool.h:129-259]()

## Clause Deletion and Garbage Collection

### Marking Mechanism

To support clause deletion and garbage collection, the system uses a marking mechanism through the high-order bit of the clause length field:

```c
#define CLAUSE_MARK (((uint32_t) 1) << 31)

static inline void mark_clause(clause_pool_t *pool, cidx_t idx) {
  assert(good_clause_idx(pool, idx));
  pool->data[idx] |= CLAUSE_MARK;
}
```

Sources: [src/solvers/cdcl/new_sat_solver.c:974-979]()

### Deleting and Shrinking Clauses

When a clause is deleted, it becomes a padding block:

```mermaid
flowchart TD
    A["Delete Clause"] --> B["Update Statistics"]
    B --> C["Convert to Padding Block"]
    C --> D["Update Padding Block Data"]
```

When a clause is shrunk, if the new size is smaller than the original size, the excess space becomes a padding block:

```mermaid
flowchart TD
    A["Shrink Clause"] --> B["Update Statistics"]
    B --> C["Calculate New Size"]
    C --> D{"Is new size < old size?"}
    D -- "Yes" --> E["Create Padding Block"]
    D -- "No" --> F["Only Update Length"]
    E --> G["Update Clause Length"]
    F --> G
```

Sources: [src/solvers/cdcl/new_sat_solver.c:1190-1250](), [src/solvers/cdcl/clause_pool.c:223-263]()

## Clause Activities

For learned clauses, the system maintains an activity score to help determine which clauses to keep during clause database reduction:

```mermaid
flowchart TD
    A["Clause Involved in Conflict"] --> B["Increase Activity"]
    B --> C{"Activity > Threshold?"}
    C -- "Yes" --> D["Rescale All Activities"]
    C -- "No" --> E["No Rescaling Needed"]
    
    F["Decay All Activities"] --> G["Multiply by Decay Factor"]
```

The clause activity is stored in the auxiliary data field of learned clauses, using a float value. Activities are:
- Increased when clauses are involved in conflicts
- Periodically decayed to give preference to recent conflicts
- Rescaled when they exceed a threshold to prevent overflow

Sources: [src/solvers/cdcl/new_sat_solver.c:1056-1091]()

## Integration with SAT Solver

The clause pool is a core component of the SAT solver, supporting key operations such as:

```mermaid
flowchart TD
    A["SAT Solver"] --> B["Clause Addition"]
    A --> C["Boolean Constraint Propagation"]
    A --> D["Conflict Analysis"]
    A --> E["Clause Deletion"]
    
    B --> F["clause_pool_t"]
    C --> F
    D --> F
    E --> F
    
    subgraph "Clause Pool Operations"
        F --> G["Add Clauses"]
        F --> H["Access Clauses"]
        F --> I["Delete Clauses"]
        F --> J["Iterate Through Clauses"]
    end
```

The watched literal mechanism (storing the first two literals of each clause specially) is critical for efficient Boolean Constraint Propagation (BCP), allowing the solver to quickly identify clauses that might propagate when a variable is assigned.

Sources: [src/solvers/cdcl/new_sat_solver.c:1034-1047](), [src/solvers/cdcl/new_sat_solver.h:220-254]()

## Performance Considerations

The clause management system is designed with several performance optimizations:

1. **Memory alignment**: Clauses are aligned to 4-byte boundaries to improve memory access efficiency
2. **Watch literals**: The first two literals are stored at the beginning of the clause for cache-friendly access
3. **Compact representation**: All clause data is stored in a single contiguous array to minimize pointer indirection
4. **Strategic growth**: The memory expansion strategy balances between frequent reallocations and excessive memory usage
5. **Efficient iteration**: Direct navigation through clauses with skipping of padding blocks
6. **Activity-based deletion**: Using clause activities to make informed decisions about which learned clauses to keep

After significant reduction operations, if the pool capacity is much larger than needed, it can be reduced to save memory:

```c
#define RESET_CLAUSE_POOL_CAPACITY 33155608
```

Sources: [src/solvers/cdcl/new_sat_solver.c:780-782](), [src/solvers/cdcl/clause_pool.c:76-78]()

## Limitations and Constraints

- Maximum pool capacity: Limited by the 32-bit indexing (approximately 4 billion elements)
- Clause size: Each clause must have at least 2 literals (for watched literals)
- Memory overhead: Padding to maintain 4-byte alignment can waste some memory
- Activity overflow: Requires periodic rescaling to prevent floating-point overflow

Sources: [src/solvers/cdcl/new_sat_solver.c:1075-1091](), [src/solvers/cdcl/clause_pool.h:44-57]()

---

# Page: Decision Making and Propagation

# Decision Making and Propagation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/frontend/yices_sat_new.c](src/frontend/yices_sat_new.c)
- [src/io/term_printer.c](src/io/term_printer.c)
- [src/solvers/bv/bvbound_cache.c](src/solvers/bv/bvbound_cache.c)
- [src/solvers/cdcl/clause_pool.c](src/solvers/cdcl/clause_pool.c)
- [src/solvers/cdcl/clause_pool.h](src/solvers/cdcl/clause_pool.h)
- [src/solvers/cdcl/delegate.c](src/solvers/cdcl/delegate.c)
- [src/solvers/cdcl/delegate.h](src/solvers/cdcl/delegate.h)
- [src/solvers/cdcl/new_sat_solver.c](src/solvers/cdcl/new_sat_solver.c)
- [src/solvers/cdcl/new_sat_solver.h](src/solvers/cdcl/new_sat_solver.h)
- [src/solvers/cdcl/sat_parameters.h](src/solvers/cdcl/sat_parameters.h)
- [src/solvers/cdcl/sat_solver.h](src/solvers/cdcl/sat_solver.h)
- [src/solvers/cdcl/sat_solver_base_types.h](src/solvers/cdcl/sat_solver_base_types.h)
- [src/solvers/cdcl/smt_core_base_types.h](src/solvers/cdcl/smt_core_base_types.h)
- [src/terms/bv_slices.c](src/terms/bv_slices.c)
- [src/terms/bv_slices.h](src/terms/bv_slices.h)
- [src/terms/subst_cache.c](src/terms/subst_cache.c)
- [src/utils/arena.c](src/utils/arena.c)
- [src/utils/tag_map.h](src/utils/tag_map.h)
- [tests/unit/test_pool_alloc.c](tests/unit/test_pool_alloc.c)
- [utils/show_data.c](utils/show_data.c)

</details>



This page describes how variables are selected for decisions and how implications are propagated in the CDCL (Conflict-Driven Clause Learning) SAT solver of Yices. Decision making and propagation are two fundamental operations in modern SAT solvers that determine both correctness and performance. For conflict analysis and backtracking, see [Learning and Backtracking](#3.3), and for clause representation and management, see [Clause Management](#3.1).

## Overview of Decision Making and Propagation in CDCL

In a CDCL SAT solver, solving proceeds by alternating between two main operations:

1. **Decision Making**: Selecting an unassigned variable and assigning it a truth value
2. **Propagation**: Deriving implications from the current assignments using the clauses

When propagation leads to a conflict, the solver performs conflict analysis to learn a new clause and backtrack. If no conflicts occur and all variables are assigned, a satisfying assignment has been found.

## Decision Making Heuristics

The Yices SAT solver implements the Move-to-Front (MTF) heuristic for variable selection but also supports the VSIDS (Variable State Independent Decaying Sum) heuristic.

```mermaid
flowchart TD
    subgraph "Decision Making Process"
        Start["Need to make decision"] --> RandomCheck["Random Decision?"]
        RandomCheck -- "Yes (based on randomness factor)" --> RandomVar["Select random unassigned variable"]
        RandomCheck -- "No" --> MTF["Use MTF heuristic"]
        MTF --> SearchList["Search variable list starting from unassigned_index"]
        SearchList --> VarFound["Select first unassigned variable"]
        RandomVar --> AssignValue["Assign value (based on phase)"]
        VarFound --> AssignValue
        AssignValue --> PushStack["Push to assignment stack"]
        PushStack --> IncrementLevel["Increment decision level"]
        IncrementLevel --> End["Begin propagation"]
    end
```

Sources: [src/solvers/cdcl/new_sat_solver.c:253-279](), [src/solvers/cdcl/new_sat_solver.c:2400-2600](), [src/solvers/cdcl/new_sat_solver.h:507-558]()

### Move-to-Front (MTF) Heuristic

The MTF heuristic maintains a doubly-linked list of variables. Variables involved in recent conflicts are moved to the end of the list, making them more likely to be selected for future decisions.

```mermaid
flowchart LR
    subgraph "MTF Data Structure"
        direction LR
        Marker["link[0] (marker)"] -.-> LastVar["Variable in last position"]
        Marker --> FirstVar["Variable in first position"]
        FirstVar --> Var2["Variable 2"]
        Var2 --> VarN["..."]
        VarN --> LastVar
        LastVar -.-> Marker
        
        UnassignedPtr["unassigned_index pointer"] --> VarK["First potentially\nunassigned variable"]
    end
```

Sources: [src/solvers/cdcl/new_sat_solver.h:544-558](). [src/solvers/cdcl/new_sat_solver.c:9400-9600]()

Key components of the MTF implementation:

- A circular linked list storing variables
- The `unassigned_index` points to the first variable that may be unassigned, so the solver only searches from this point forward
- After a conflict, variables involved in the conflict analysis are moved to the end of the list
- This approach focuses search on variables related to recent conflicts

### Randomness in Decision Making

To prevent getting stuck in search patterns, the solver occasionally makes random decisions:

- Controlled by the `randomness` parameter (default 0.02 or 2%)
- When a random decision is made, an unassigned variable is chosen randomly
- This helps the solver escape from potential local minima

The randomness check is implemented in this way:

```
if (random_uint32(solver) & VAR_RANDOM_MASK) <= solver->randomness:
    make_random_decision()
else:
    use_normal_heuristic()
```

Sources: [src/solvers/cdcl/new_sat_solver.c:274-279](). [src/solvers/cdcl/new_sat_solver.c:2500-2550]()

### Variable Activities and Phase Saving

While the Yices solver primarily uses MTF, it also maintains variable activity scores:

- Each variable has an activity score that increases when the variable is involved in conflicts
- Activity scores decay over time
- The solver can use these scores when selecting variables

Phase saving is implemented to remember the last polarity assigned to each variable:

- When a variable is selected again, it's assigned the same value as before
- This heuristic improves performance by focusing the search on related parts of the search space

Sources: [src/solvers/cdcl/new_sat_solver.c:253-256](). [src/solvers/cdcl/new_sat_solver.h:490-500]()

## Propagation

Propagation (also called Boolean Constraint Propagation or BCP) is the process of deriving implications from the current variable assignments. It's one of the most time-critical operations in a SAT solver.

```mermaid
flowchart TD
    subgraph "Propagation Process"
        Begin["Begin propagation"] --> PropLoop["For each literal in propagation queue"]
        PropLoop --> WatchList["Get watch list for negation of literal"]
        WatchList --> ClauseLoop["For each watched clause"]
        ClauseLoop --> CheckWatch["Is other watched literal true?"]
        CheckWatch -- "Yes" --> NextClause["Skip to next clause"]
        CheckWatch -- "No" --> FindNewWatch["Try to find new watched literal"]
        FindNewWatch -- "Found" --> UpdateWatch["Update watch pointers"]
        FindNewWatch -- "Not Found" --> UnitCheck["Is other watched literal unassigned?"]
        UnitCheck -- "Yes" --> Propagate["Propagate (assign other watched literal)"]
        UnitCheck -- "No" --> Conflict["Conflict detected"]
        Propagate --> NextClause
        UpdateWatch --> NextClause
        NextClause --> ClauseLoop
        ClauseLoop -- "Done" --> PropLoop
        PropLoop -- "Queue empty" --> End["Propagation complete"]
        Conflict --> HandleConflict["Return conflict for analysis"]
    end
```

Sources: [src/solvers/cdcl/new_sat_solver.c:1325-1481](). [src/solvers/cdcl/new_sat_solver.c:12000-13000]()

### Two-Watched-Literal Scheme

The Yices solver implements the two-watched-literal scheme for efficient propagation:

- Each clause has exactly two literals being "watched"
- When a literal becomes false, the solver must find another non-false literal to watch
- If no such literal exists, the other watched literal must be true (unit propagation) or a conflict is detected
- This scheme avoids visiting clauses that cannot contribute to propagation

Watching only two literals per clause significantly reduces the number of memory accesses during propagation, as the solver only needs to visit clauses where one of the watched literals becomes false.

Sources: [src/solvers/cdcl/new_sat_solver.c:1035-1137](). [src/solvers/cdcl/new_sat_solver.h:262-306]()

### Handling Binary Clauses

Binary clauses (clauses with just two literals) are handled differently for efficiency:

- The implementation stores binary clauses directly in the watch lists rather than in the clause pool
- When a literal becomes false in a binary clause, the other literal must immediately become true
- This optimization speeds up propagation since binary clauses are common and have a simpler propagation pattern

The watch list entry format distinguishes between binary clauses and larger clauses:

- For binary clauses: `(other_literal << 1) | 1` (setting the lowest bit)
- For larger clauses: `clause_index` (with lowest bits 00)

Sources: [src/solvers/cdcl/new_sat_solver.c:262-306](). [src/solvers/cdcl/new_sat_solver.c:1434-1481]()

## Key Data Structures

The SAT solver uses several specialized data structures to efficiently implement decision making and propagation.

```mermaid
flowchart TD
    subgraph "Core Data Structures"
        Sol["sat_solver_t"] --> Stack["Assignment Stack\n(sol_stack_t)"]
        Sol --> List["Variable List\n(nvar_list_t)"]
        Sol --> Pool["Clause Pool\n(clause_pool_t)"]
        Sol --> Watch["Watch Lists\n(watch_t **)"]
        
        Stack --> LitArray["lit: Assigned literals"]
        Stack --> PropPtr["prop_ptr: Propagation pointer"]
        Stack --> LevelIdx["level_index: Decision level mapping"]
        
        List --> Link["link: Doubly-linked list"]
        List --> Rank["rank: Variable ranking"]
        List --> UnassIdx["unassigned_index: First potentially unassigned var"]
        
        Watch --> WatchVectors["Array of watch vectors\n(one per literal)"]
        WatchVectors --> Binary["Binary clause entries\n(encoded literals)"]
        WatchVectors --> Large["Large clause entries\n(clause indices)"]
        
        Pool --> Data["data: Clause storage array"]
        Pool --> Learned["learned: Index of first learned clause"]
    end
```

Sources: [src/solvers/cdcl/new_sat_solver.h:393-399](). [src/solvers/cdcl/new_sat_solver.h:544-558](). [src/solvers/cdcl/new_sat_solver.h:262-306](). [src/solvers/cdcl/new_sat_solver.h:233-245]()

### Assignment Stack

The assignment stack stores the current variable assignments and manages the propagation queue:

- `lit`: Array of assigned literals
- `top`: Index of the top of the stack
- `prop_ptr`: Propagation queue pointer (literals between `prop_ptr` and `top` need to be propagated)
- `level_index`: Maps decision levels to stack positions

When a variable is decided or propagated, its corresponding literal is pushed onto the stack. The propagation process pulls literals from the stack starting from `prop_ptr`.

Sources: [src/solvers/cdcl/new_sat_solver.h:393-399]()

### Watch Lists

Each literal has a watch list containing all the clauses where it appears as a watched literal:

- Watch lists are implemented as resizable arrays
- Binary clauses are stored directly in the watch list
- For larger clauses, the watch list stores clause indices into the clause pool
- The two-watched-literal scheme ensures that only relevant clauses are visited during propagation

Sources: [src/solvers/cdcl/new_sat_solver.h:262-306](). [src/solvers/cdcl/new_sat_solver.c:1325-1481]()

### Variable List (MTF Heuristic)

The Move-to-Front variable list is implemented as:

- A doubly-linked list of variables using `link` array
- Variable ranks to maintain order
- `unassigned_index` pointing to the first variable that may be unassigned
- Variables involved in conflicts are moved to the end of the list

This structure enables efficient variable selection for decisions and facilitates the MTF heuristic.

Sources: [src/solvers/cdcl/new_sat_solver.h:544-558]()

## Interaction Between Decision Making and Propagation

The SAT solver alternates between making decisions and performing propagation:

1. When no implications are left to propagate, the solver makes a new decision
2. After a decision, the solver propagates all implications of that decision
3. If a conflict occurs during propagation, the solver analyzes the conflict and backtracks
4. After backtracking, propagation continues

This cycle continues until either:
- A satisfying assignment is found (all variables assigned without conflicts)
- A conflict occurs at decision level 0 (problem is unsatisfiable)

Decisions increase the current decision level, while propagation assigns variables at the current level.

Sources: [src/solvers/cdcl/new_sat_solver.c:23000-24000]()

## Performance Considerations

Propagation is typically the most time-consuming operation in a SAT solver. The Yices implementation includes several optimizations:

1. Efficient implementation of the two-watched-literal scheme
2. Special handling of binary clauses
3. Cache-friendly data structures
4. Minimizing memory allocation during search

The Move-to-Front heuristic used for decision making is designed to focus on variables relevant to recent conflicts, which helps the solver quickly find the core of the problem.

Sources: [src/solvers/cdcl/new_sat_solver.c:1325-1481](), [src/solvers/cdcl/new_sat_solver.c:544-558]()

## Parameters and Configuration

The solver's behavior can be tuned through several parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `VAR_DECAY_FACTOR` | 0.95 | Decay factor for variable activities |
| `VAR_RANDOM_FACTOR` | 0.02 | Probability of making a random decision |
| `VAR_ACTIVITY_THRESHOLD` | 1e100 | Threshold for rescaling variable activities |
| `KEEP_LBD` | 4 | Learned clauses with LBD ≤ this value are kept during reduction |
| `RESTART_INTERVAL` | 10 | Minimum number of conflicts between restarts |

These parameters can be adjusted to optimize performance for specific classes of problems.

Sources: [src/solvers/cdcl/new_sat_solver.c:253-307]()

---

# Page: Learning and Backtracking

# Learning and Backtracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/frontend/yices_sat_new.c](src/frontend/yices_sat_new.c)
- [src/io/term_printer.c](src/io/term_printer.c)
- [src/solvers/bv/bvbound_cache.c](src/solvers/bv/bvbound_cache.c)
- [src/solvers/cdcl/clause_pool.c](src/solvers/cdcl/clause_pool.c)
- [src/solvers/cdcl/clause_pool.h](src/solvers/cdcl/clause_pool.h)
- [src/solvers/cdcl/delegate.c](src/solvers/cdcl/delegate.c)
- [src/solvers/cdcl/delegate.h](src/solvers/cdcl/delegate.h)
- [src/solvers/cdcl/new_sat_solver.c](src/solvers/cdcl/new_sat_solver.c)
- [src/solvers/cdcl/new_sat_solver.h](src/solvers/cdcl/new_sat_solver.h)
- [src/solvers/cdcl/sat_parameters.h](src/solvers/cdcl/sat_parameters.h)
- [src/solvers/cdcl/sat_solver.h](src/solvers/cdcl/sat_solver.h)
- [src/solvers/cdcl/sat_solver_base_types.h](src/solvers/cdcl/sat_solver_base_types.h)
- [src/solvers/cdcl/smt_core_base_types.h](src/solvers/cdcl/smt_core_base_types.h)
- [src/terms/bv_slices.c](src/terms/bv_slices.c)
- [src/terms/bv_slices.h](src/terms/bv_slices.h)
- [src/terms/subst_cache.c](src/terms/subst_cache.c)
- [src/utils/arena.c](src/utils/arena.c)
- [src/utils/tag_map.h](src/utils/tag_map.h)
- [tests/unit/test_pool_alloc.c](tests/unit/test_pool_alloc.c)
- [utils/show_data.c](utils/show_data.c)

</details>



This wiki page describes the conflict analysis, clause learning, and backtracking mechanisms in the Yices SMT Solver's CDCL (Conflict-Driven Clause Learning) SAT solver component. These mechanisms are central to the performance of the solver and represent the core of the CDCL algorithm, which is used for solving Boolean satisfiability (SAT) problems. For information about propagation and decision making, refer to [Decision Making and Propagation](#3.2).

## Overview of CDCL

When the SAT solver encounters a conflict during search (when a clause becomes falsified), it analyzes the causes of that conflict to derive a new learned clause. This learned clause represents knowledge about combinations of variable assignments that should be avoided. After learning, the solver backtracks to an appropriate decision level to continue the search with this new knowledge.

```mermaid
flowchart LR
    Decision["Make Decision"] --> Propagation["Unit Propagation"]
    Propagation --> Conflict{Conflict?}
    Conflict -- No --> Decision
    Conflict -- Yes --> Analysis["Conflict Analysis"]
    Analysis --> Learning["Clause Learning"]
    Learning --> Backtracking["Backtracking"]
    Backtracking --> Propagation
```

Sources: [src/solvers/cdcl/new_sat_solver.c:2627-2874]()

## Conflict Detection

A conflict occurs when a clause becomes falsified under the current assignment. The SAT solver keeps track of conflicts using a combination of data structures:

- `conflict_tag`: Indicates the type of conflict (binary clause or regular clause)
- `conflict_index`: For regular clauses, stores the index of the conflict clause
- `conflict_buffer`: For binary clauses, stores the two literals of the conflict clause

```mermaid
flowchart LR
    A["Unit Propagation"] --> B{Detect Conflict}
    B -- "Binary Clause" --> C["Set conflict_tag = CTAG_BINARY\nStore literals in conflict_buffer"]
    B -- "Regular Clause" --> D["Set conflict_tag = CTAG_CLAUSE\nStore clause index in conflict_index"]
    C --> E["Begin Conflict Analysis"]
    D --> E
```

Sources: [src/solvers/cdcl/new_sat_solver.c:716-722](), [src/solvers/cdcl/new_sat_solver.c:2627-2635]()

## Conflict Analysis

Once a conflict is detected, the solver analyzes it to determine the cause and learn a new clause. The conflict analysis in Yices's CDCL solver follows the First UIP (First Unique Implication Point) scheme, which is a common approach in modern SAT solvers.

The analysis process involves:

1. Starting with the conflict clause
2. Traversing the implication graph backward
3. Resolving the conflict literals with their antecedent clauses
4. Continuing until reaching the First UIP at the current decision level
5. Building a learned clause from the literals encountered during this process

```mermaid
flowchart TD
    A["Initialize learned clause with conflict literals"] --> B["Iterate through literals in clause"]
    B --> C{"Last assigned\nliteral at current level?"}
    C -- Yes --> D["First UIP found\nDone with analysis"]
    C -- No --> E["Replace literal with its antecedent clause"]
    E --> F["Update clause with resolution result"]
    F --> B
    
    D --> G["Calculate backtrack level"]
    G --> H["Add learned clause to database"]
```

Yices stores the result of conflict analysis in `solver->buffer`, which contains the learned clause.

Sources: [src/solvers/cdcl/new_sat_solver.c:2636-2800]()

## Clause Learning

After analyzing the conflict, the solver adds the learned clause to its clause database. The learned clause has several important properties:

1. It's asserting at a lower decision level (the backtrack level)
2. It helps prune the search space by avoiding similar conflicts
3. It has an associated Literal Block Distance (LBD) measure that indicates its quality

### Literal Block Distance (LBD)

The LBD of a clause is an important metric introduced by the Glucose SAT solver. It counts the number of different decision levels involved in the clause. Clauses with low LBD are considered higher quality because they tend to be more useful for pruning the search space.

```mermaid
flowchart LR
    A["Learned Clause"] --> B["Calculate LBD\n(count distinct decision levels)"]
    B --> C["LBD <= KEEP_LBD?"]
    C -- Yes --> D["High quality clause\n(never deleted)"]
    C -- No --> E["Normal clause\n(may be deleted later)"]
```

In Yices, clauses with LBD less than or equal to `KEEP_LBD` (default is 4) are considered high-quality and are never deleted during clause reduction.

Sources: [src/solvers/cdcl/new_sat_solver.c:292-313](), [src/solvers/cdcl/new_sat_solver.c:2801-2874]()

## Backtracking Mechanism

After learning a new clause, the solver needs to backtrack to a decision level where the learned clause becomes unit (has only one unassigned literal). This backtrack level is determined during conflict analysis.

The backtracking process in Yices involves:

1. Undoing all variable assignments made at levels higher than the backtrack level
2. Updating the current decision level to the backtrack level
3. Propagating the implications of the newly learned clause

```mermaid
flowchart TD
    A["Determine backtrack level"] --> B["Backtrack: undo assignments\nabove backtrack level"]
    B --> C["Update current decision level"]
    C --> D["Enqueue asserting literal\nfrom learned clause"]
    D --> E["Continue with propagation"]
```

The backtracking mechanism is implemented in functions that manipulate the assignment stack to undo assignments and reset the state of the solver to an earlier point in the search.

Sources: [src/solvers/cdcl/new_sat_solver.c:2821-2874]()

## Learned Clause Management

Yices employs several techniques to efficiently manage learned clauses:

### Clause Activity

Each learned clause has an associated activity score that measures its recent usefulness. When a learned clause participates in a conflict, its activity is increased. Periodically, all clause activities are decayed by multiplying by a decay factor (default is 0.999).

### Clause Reduction

To manage memory and computational resources, Yices periodically removes less useful learned clauses through a process called clause reduction. This happens when the number of learned clauses exceeds a threshold.

The reduction process uses both clause activity and LBD to determine which clauses to keep:

1. Clauses with LBD ≤ `KEEP_LBD` are always kept
2. Other clauses are sorted by activity, and a fraction (determined by `REDUCE_FRACTION`) of the least active clauses are removed

```mermaid
flowchart TD
    A["Too many learned clauses?"] -- Yes --> B["Identify clauses to delete"]
    B --> C["Keep clauses with LBD ≤ KEEP_LBD"]
    B --> D["Sort remaining clauses by activity"]
    D --> E["Delete fraction of least active clauses"]
    A -- No --> F["Continue with search"]
    C --> F
    E --> F
```

Sources: [src/solvers/cdcl/new_sat_solver.c:251-299](), [src/solvers/cdcl/new_sat_solver.c:1064-1091](), [src/solvers/cdcl/new_sat_solver.c:1200-1265]()

## Restart Strategies

Yices implements an adaptive restart strategy based on the quality of recently learned clauses. This strategy uses two exponential moving averages of LBD values:

- `slow_ema`: Long-term average of learned clause LBDs
- `fast_ema`: Short-term average of learned clause LBDs

When the short-term average exceeds the long-term average by a certain margin, it indicates that recent conflicts are more complex, which triggers a restart.

```mermaid
flowchart LR
    A["Learn clause with LBD"] --> B["Update fast_ema and slow_ema"]
    B --> C{"fast_ema > slow_ema\n× threshold?"}
    C -- Yes --> D["Trigger restart"]
    C -- No --> E["Continue search"]
    D --> F["Backtrack to level 0\nKeep learned clauses"]
    F --> E
```

Yices also enforces a minimum number of conflicts between restarts, controlled by the `RESTART_INTERVAL` parameter (default is 10).

Sources: [src/solvers/cdcl/new_sat_solver.c:305-307](), [src/solvers/cdcl/new_sat_solver.c:2821-2874]()

## Integration with Other Components

The learning and backtracking mechanisms are tightly integrated with other components of the SAT solver:

### Variable Activity Heuristic

During conflict analysis, the activity of variables involved in the conflict is increased. This helps the decision heuristic focus on variables that are frequently involved in conflicts.

### Data Export and Analysis

For debugging and analysis, Yices can export data about each conflict, including:
- Statistics (conflicts, decisions, propagations)
- EMA values
- LBD of the learned clause
- Decision and backtrack levels
- The learned clause itself

```mermaid
flowchart TD
    ConflictAnalysis["Conflict Analysis"] --> Learning["Clause Learning"]
    Learning --> Backtracking["Backtracking"]
    
    Learning --> UpdateActivities["Update Variable Activities"]
    Learning --> UpdateEMA["Update EMA Values"]
    Learning --> DataExport["Export Conflict Data (if enabled)"]
    
    UpdateActivities --> Decision["Decision Heuristic"]
    UpdateEMA --> RestartPolicy["Restart Policy"]
    
    subgraph "Learning and Backtracking"
        ConflictAnalysis
        Learning
        Backtracking
    end
    
    subgraph "Connected Components"
        UpdateActivities
        UpdateEMA
        DataExport
        Decision
        RestartPolicy
    end
```

Sources: [src/solvers/cdcl/new_sat_solver.c:156-197](), [src/solvers/cdcl/new_sat_solver.c:2627-2874]()

## Performance Considerations

The efficiency of learning and backtracking has a significant impact on the overall performance of the SAT solver. Yices employs several optimizations:

1. **Clause Minimization**: Learned clauses are simplified to remove redundant literals.
2. **Efficient Backtracking**: The solver uses an efficient representation of the assignment stack to support quick backtracking.
3. **Adaptive Restart Strategy**: The restart policy adapts to the characteristics of the problem being solved.

These optimizations, combined with careful parameter tuning, help Yices achieve high performance on a wide range of SAT problems.

Sources: [src/solvers/cdcl/new_sat_solver.c:251-313](), [src/solvers/cdcl/new_sat_solver.c:2627-2874]()

---

# Page: MCSAT Solver

# MCSAT Solver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [Makefile.build](Makefile.build)
- [configure.ac](configure.ac)
- [make.include.in](make.include.in)
- [src/Makefile](src/Makefile)
- [src/api/yices_api.c](src/api/yices_api.c)
- [src/api/yices_api_lock_free.h](src/api/yices_api_lock_free.h)
- [src/api/yices_error.c](src/api/yices_error.c)
- [src/context/context.h](src/context/context.h)
- [src/context/context_solver.c](src/context/context_solver.c)
- [src/include/yices.h](src/include/yices.h)
- [src/include/yices_types.h](src/include/yices_types.h)
- [src/mcsat/bool/bool_plugin.c](src/mcsat/bool/bool_plugin.c)
- [src/mcsat/bv/bv_plugin.c](src/mcsat/bv/bv_plugin.c)
- [src/mcsat/ite/ite_plugin.c](src/mcsat/ite/ite_plugin.c)
- [src/mcsat/nra/feasible_set_db.c](src/mcsat/nra/feasible_set_db.c)
- [src/mcsat/nra/feasible_set_db.h](src/mcsat/nra/feasible_set_db.h)
- [src/mcsat/nra/nra_plugin.c](src/mcsat/nra/nra_plugin.c)
- [src/mcsat/nra/nra_plugin_explain.c](src/mcsat/nra/nra_plugin_explain.c)
- [src/mcsat/nra/nra_plugin_explain.h](src/mcsat/nra/nra_plugin_explain.h)
- [src/mcsat/nra/nra_plugin_internal.c](src/mcsat/nra/nra_plugin_internal.c)
- [src/mcsat/nra/nra_plugin_internal.h](src/mcsat/nra/nra_plugin_internal.h)
- [src/mcsat/plugin.h](src/mcsat/plugin.h)
- [src/mcsat/solver.c](src/mcsat/solver.c)
- [src/solvers/cdcl/smt_core.c](src/solvers/cdcl/smt_core.c)
- [src/solvers/cdcl/smt_core.h](src/solvers/cdcl/smt_core.h)
- [src/solvers/cdcl/smt_core_printer.c](src/solvers/cdcl/smt_core_printer.c)
- [tests/regress/mcsat/nra/assumptions/issue296.smt2](tests/regress/mcsat/nra/assumptions/issue296.smt2)
- [tests/regress/mcsat/nra/assumptions/issue296.smt2.gold](tests/regress/mcsat/nra/assumptions/issue296.smt2.gold)
- [tests/regress/mcsat/nra/incremental/Problem14_prop_000.c.10.smt2](tests/regress/mcsat/nra/incremental/Problem14_prop_000.c.10.smt2)
- [tests/regress/mcsat/nra/incremental/Problem14_prop_000.c.10.smt2.gold](tests/regress/mcsat/nra/incremental/Problem14_prop_000.c.10.smt2.gold)
- [tests/regress/mcsat/nra/incremental/Problem14_prop_000.c.10.smt2.options](tests/regress/mcsat/nra/incremental/Problem14_prop_000.c.10.smt2.options)
- [utils/gmp_version](utils/gmp_version)
- [utils/lib_name](utils/lib_name)
- [utils/yices_version](utils/yices_version)

</details>



The MCSAT (Model-Constructing Satisfiability) solver is an alternative solving approach in Yices2 particularly designed to handle complex theories like non-linear arithmetic. It complements the traditional CDCL (Conflict-Driven Clause Learning) approach and is activated when the problem characteristics require it. While the CDCL solver ([Core Architecture](#2) and [CDCL-based SAT Solving](#3)) focuses on boolean reasoning with theory propagation, MCSAT builds satisfying models incrementally by directly handling theory-specific reasoning through a plugin-based architecture.

## MCSAT Architecture Overview

The MCSAT solver consists of several core components that work together to determine the satisfiability of a formula. The architecture is built around a plugin system that allows specialized reasoning for different theories.

```mermaid
graph TD
    subgraph "mcsat_solver_t"
        Trail["mcsat_trail_t\n(Assignment Trail)"]
        VarDB["variable_db_t\n(Variable Database)"]
        PluginSys["Plugin System"]
        ModelBuild["Model Construction"]
        
        VarQueue["var_queue_t\n(Variable Decision Queue)"]
        Conflict["Conflict Resolution"]
        
        Trail -- "assignments" --> ModelBuild
        VarDB -- "term mapping" --> Trail
        VarQueue -- "decision variables" --> Trail
        PluginSys -- "propagations" --> Trail
        PluginSys -- "conflicts" --> Conflict
        Conflict -- "explanations" --> PluginSys
    end
    
    subgraph "Plugins"
        BoolP["bool_plugin_t\n(Boolean Logic)"]
        UFP["uf_plugin_t\n(Uninterpreted Functions)"]
        ITEP["ite_plugin_t\n(If-Then-Else)"]
        NRAP["nra_plugin_t\n(Non-linear Arithmetic)"]
        BVP["bv_plugin_t\n(Bitvectors)"]
        FFP["ff_plugin_t\n(Finite Fields)"]
    end
    
    PluginSys --- BoolP
    PluginSys --- UFP
    PluginSys --- ITEP
    PluginSys --- NRAP
    PluginSys --- BVP
    PluginSys --- FFP
    
    Context["context_t"] -- "assertions" --> VarDB
    VarDB -- "variables" --> PluginSys
    ModelBuild -- "model" --> Context
```

Sources: [src/mcsat/solver.c:119-313](). [src/mcsat/plugin.h](). [src/Makefile:340-398]().

### Core Components

1. **Assignment Trail (mcsat_trail_t)**: Manages the current partial assignment, tracking decisions and propagations in a backtrackable structure.

2. **Variable Database (variable_db_t)**: Maps between terms in the formula and internal variables used by the MCSAT solver.

3. **Plugin System**: A collection of specialized plugins for different theories that handle theory-specific reasoning.

4. **Variable Decision Queue (var_queue_t)**: Prioritizes variables for decisions based on heuristics.

5. **Conflict Resolution**: Handles conflicts detected during solving and computes explanations.

Sources: [src/mcsat/solver.c:119-313](). [src/mcsat/trail.c](). [src/mcsat/variable_db.c]().

## Plugin Architecture

The MCSAT solver relies on a plugin-based architecture to handle different theories. Each plugin implements a common interface but provides specialized reasoning for a specific theory.

```mermaid
classDiagram
    class plugin_t {
        <<interface>>
        +construct(plugin_context_t*)
        +destruct()
        +push()
        +pop()
        +propagate(trail_token_t*)
        +decide(variable_t, trail_token_t*)
        +explain_propagation(variable_t, ivector_t*)
        +explain_conflict(ivector_t*)
        +explain_evaluation(term_t, int_mset_t*, mcsat_value_t*)
        +new_term_notify(term_t, trail_token_t*)
    }

    class plugin_context_t {
        +plugin_id
        +var_db
        +tm
        +terms
        +types
        +trail
        +stats
        +request_term_notification_by_kind()
        +request_term_notification_by_type()
        +request_decision_calls()
        +request_restart()
        +request_gc()
        +bump_variable()
    }

    class bool_plugin_t {
        -clause_db_t
        -cnf_t
        -bcp_watch_manager_t
    }

    class uf_plugin_t {
        -equality_graph_t
    }

    class nra_plugin_t {
        -poly_constraint_db_t
        -feasible_set_db_t
        -lp_data_t
    }

    class bv_plugin_t {
        -bv_bdd_manager_t
        -bv_evaluator_t
        -bv_explainer_t
        -bv_feasible_set_db_t
    }

    class ff_plugin_t {
        -poly_constraint_db_t
        -ff_feasible_set_db_t
    }

    class ite_plugin_t {
    }

    plugin_t <|-- bool_plugin_t
    plugin_t <|-- uf_plugin_t
    plugin_t <|-- nra_plugin_t
    plugin_t <|-- bv_plugin_t
    plugin_t <|-- ff_plugin_t
    plugin_t <|-- ite_plugin_t

    plugin_t -- plugin_context_t : uses
```

Sources: [src/mcsat/plugin.h](). [src/mcsat/bool/bool_plugin.c](). [src/mcsat/uf/uf_plugin.c](). [src/mcsat/nra/nra_plugin.c](). [src/mcsat/bv/bv_plugin.c](). [src/mcsat/ff/ff_plugin.c](). [src/mcsat/ite/ite_plugin.c]().

### Plugin Interface

Each plugin must implement the following key functions:

1. **propagate**: Process newly assigned variables and derive logical consequences.
2. **decide**: Make decisions on unassigned variables.
3. **explain_propagation**: Explain why a value was propagated.
4. **explain_conflict**: Generate explanations for conflicts.
5. **explain_evaluation**: Explain how a term evaluates under the current assignment.
6. **new_term_notify**: Process newly introduced terms relevant to the plugin.

Sources: [src/mcsat/plugin.h:26-61]().

### Available Plugins

| Plugin | Purpose | Key Components |
|--------|---------|----------------|
| bool_plugin | Boolean reasoning | CNF conversion, BCP (Boolean Constraint Propagation) |
| uf_plugin | Uninterpreted functions and equality | Equality reasoning, congruence closure |
| nra_plugin | Non-linear real arithmetic | Polynomial constraint solving, feasible set computation |
| bv_plugin | Bitvector operations | BDD-based reasoning, specialized bitvector operations |
| ff_plugin | Finite fields | Field-specific constraint solving |
| ite_plugin | If-then-else constructs | ITE handling and propagation |

Sources: [src/mcsat/bool/bool_plugin.c](). [src/mcsat/uf/uf_plugin.c](). [src/mcsat/nra/nra_plugin.c](). [src/mcsat/bv/bv_plugin.c](). [src/mcsat/ff/ff_plugin.c](). [src/mcsat/ite/ite_plugin.c]().

## MCSAT Solving Workflow

The MCSAT solver follows a systematic workflow to find a satisfying assignment or prove unsatisfiability.

```mermaid
flowchart TD
    start(["Start"]) --> init["Initialize Solver\n(mcsat_init)"]
    init --> processAssertions["Process Assertions\n(register_assertion_term)"]
    processAssertions --> checkPending{"Pending\nRequests?"}
    
    checkPending -- "Yes" --> handleRequests["Handle Requests\n(restart/gc)"]
    handleRequests --> checkConsistent
    
    checkPending -- "No" --> checkConsistent{"Consistent?"}
    
    checkConsistent -- "No" --> processConflict["Process Conflict\n(process_conflict)"]
    processConflict --> addLemma["Add Lemma\n(mcsat_add_lemma)"]
    addLemma --> checkConsistent
    
    checkConsistent -- "Yes" --> checkComplete{"Complete\nAssignment?"}
    
    checkComplete -- "No" --> tryPropagate["Try Propagation\n(mcsat_propagate)"]
    tryPropagate --> propagateSuccess{"Propagation\nSuccessful?"}
    
    propagateSuccess -- "Yes" --> checkConsistent
    propagateSuccess -- "No" --> makeDecision["Make Decision\n(mcsat_make_decision)"]
    makeDecision --> checkConsistent
    
    checkComplete -- "Yes" --> sat["Return SAT\nBuild Model"]
    
    processConflict --> checkUnsatisfiable{"Root Level\nConflict?"}
    checkUnsatisfiable -- "Yes" --> unsat["Return UNSAT"]
```

Sources: [src/mcsat/solver.c:1423-1731](). [src/mcsat/solver.c:1856-2073]().

### Solving Steps

1. **Initialization**: The MCSAT solver is initialized with the formula to be solved.

2. **Processing Assertions**: Formulas are converted into terms and registered in the variable database.

3. **Propagation**: Plugins examine the current partial assignment and derive logical consequences.

4. **Decision**: When propagation stalls, a decision is made on an unassigned variable.

5. **Conflict Detection**: Contradictions in the current assignment are detected.

6. **Conflict Resolution**: When a conflict occurs, an explanation is generated and backtracking occurs.

7. **Model Construction**: When a complete satisfying assignment is found, a model is built.

Sources: [src/mcsat/solver.c:1423-1731](). [src/mcsat/solver.c:1856-2073]().

## Specialized Reasoning Capabilities

The MCSAT solver excels at handling complex theories, particularly those that are challenging for traditional CDCL solvers.

### Non-linear Arithmetic (NRA Plugin)

The NRA plugin handles non-linear polynomial constraints using advanced mathematical techniques:

1. **Polynomial Constraint Database**: Manages polynomial constraints and their feasible sets.
2. **Feasible Set Computation**: Determines possible values that satisfy polynomial constraints.
3. **CAD-based Reasoning**: Uses Cylindrical Algebraic Decomposition techniques for non-linear real arithmetic.

Sources: [src/mcsat/nra/nra_plugin.c](). [src/mcsat/nra/nra_plugin_explain.c](). [src/mcsat/nra/feasible_set_db.c]().

### Bitvector Operations (BV Plugin)

The BV plugin provides specialized reasoning for bit-vector operations:

1. **BDD-based Representation**: Uses Binary Decision Diagrams for efficient bitvector constraint processing.
2. **Specialized Explainers**: Includes tailored explanation algorithms for different types of bitvector constraints.
3. **Feasible Set Computation**: Efficiently computes possible values for bitvector variables.

Sources: [src/mcsat/bv/bv_plugin.c](). [src/mcsat/bv/bv_bdd_manager.c](). [src/mcsat/bv/bv_explainer.c]().

## Integration with Yices2

The MCSAT solver integrates with the rest of Yices2 through the context architecture.

```mermaid
sequenceDiagram
    participant User as "User API"
    participant Context as "context_t"
    participant CoreManage as "Context Manager"
    participant Delegate as "Delegate"
    participant MCSAT as "MCSAT Solver"
    participant CDCL as "CDCL Solver"
    
    User->>Context: yices_check_context()
    Context->>CoreManage: check_context()
    CoreManage->>Delegate: delegate_check_context()
    
    alt Complex theories (nonlinear arithmetic)
        Delegate->>MCSAT: mcsat_solver_check()
        MCSAT-->>Delegate: STATUS_SAT/STATUS_UNSAT
    else Standard theories
        Delegate->>CDCL: check_with_cdcl()
        CDCL-->>Delegate: STATUS_SAT/STATUS_UNSAT
    end
    
    Delegate-->>CoreManage: Status
    CoreManage-->>Context: Status
    Context-->>User: Status
    
    alt STATUS_SAT
        User->>Context: yices_get_model()
        Context->>MCSAT: Build Model
        MCSAT-->>Context: model_t
        Context-->>User: model_t
    end
```

Sources: [src/context/context_solver.c:2132-2236](). [src/solvers/cdcl/delegate.c](). [src/mcsat/solver.c:2225-2309]().

### Key Integration Points

1. **Context Manager**: Decides when to use MCSAT versus CDCL based on the formula characteristics.

2. **Delegate**: Handles the selection and coordination between solvers.

3. **Model Construction**: MCSAT builds models directly from its trail when a satisfying assignment is found.

4. **Theory Integration**: MCSAT plugins directly handle theory constraints rather than relying on separate theory solvers.

Sources: [src/context/context_solver.c:2132-2236](). [src/context/context.h](). [src/solvers/cdcl/delegate.c]().

## Performance Considerations

MCSAT uses several heuristics and optimizations to improve performance:

1. **Variable Decision Heuristics**: Prioritizes variables based on activity scores similar to VSIDS in CDCL.

2. **Restart Strategies**: Implements Luby-sequence based restarts to escape search space plateaus.

3. **Caching Mechanisms**: Caches evaluation results and feasible sets to avoid redundant computations.

4. **Learning and Forgetting**: Learns lemmas from conflicts and periodically forgets less useful ones.

Sources: [src/mcsat/solver.c:325-345](). [src/mcsat/solver.c:625-736](). [src/mcsat/nra/nra_plugin.c:101-150]().

## MCSAT vs. CDCL

While both MCSAT and CDCL aim to determine satisfiability, they differ in their approaches:

| Aspect | MCSAT | CDCL |
|--------|-------|------|
| Assignment Types | Theory-consistent partial assignments | Boolean assignments with theory checks |
| Conflict Resolution | Theory-specific explanations | Boolean resolution with theory lemmas |
| Theory Integration | Direct through plugins | Through separate theory solvers |
| Strength | Complex theories (e.g., nonlinear arithmetic) | Boolean reasoning with linear theories |
| Model Construction | Built incrementally during search | Constructed after search completes |

Sources: [src/context/context_solver.c](). [src/solvers/cdcl/delegate.c](). [src/mcsat/solver.c]().

## APIs and Configuration

The MCSAT solver can be configured through various options:

1. **Feature Detection**: Applications can check for MCSAT support using `yices_has_mcsat()`.

2. **Configuration Options**: MCSAT-specific options can be set using context configuration.

3. **Internal APIs**: The solver exposes internal functions for advanced usage patterns.

Sources: [src/include/yices.h:114-130](). [src/api/yices_api.c]().

---

# Page: MCSAT Architecture

# MCSAT Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mcsat/bool/bool_plugin.c](src/mcsat/bool/bool_plugin.c)
- [src/mcsat/bv/bv_plugin.c](src/mcsat/bv/bv_plugin.c)
- [src/mcsat/ite/ite_plugin.c](src/mcsat/ite/ite_plugin.c)
- [src/mcsat/nra/feasible_set_db.c](src/mcsat/nra/feasible_set_db.c)
- [src/mcsat/nra/feasible_set_db.h](src/mcsat/nra/feasible_set_db.h)
- [src/mcsat/nra/nra_plugin.c](src/mcsat/nra/nra_plugin.c)
- [src/mcsat/nra/nra_plugin_explain.c](src/mcsat/nra/nra_plugin_explain.c)
- [src/mcsat/nra/nra_plugin_explain.h](src/mcsat/nra/nra_plugin_explain.h)
- [src/mcsat/nra/nra_plugin_internal.c](src/mcsat/nra/nra_plugin_internal.c)
- [src/mcsat/nra/nra_plugin_internal.h](src/mcsat/nra/nra_plugin_internal.h)
- [src/mcsat/plugin.h](src/mcsat/plugin.h)
- [src/mcsat/solver.c](src/mcsat/solver.c)
- [tests/regress/mcsat/nra/incremental/Problem14_prop_000.c.10.smt2](tests/regress/mcsat/nra/incremental/Problem14_prop_000.c.10.smt2)
- [tests/regress/mcsat/nra/incremental/Problem14_prop_000.c.10.smt2.gold](tests/regress/mcsat/nra/incremental/Problem14_prop_000.c.10.smt2.gold)
- [tests/regress/mcsat/nra/incremental/Problem14_prop_000.c.10.smt2.options](tests/regress/mcsat/nra/incremental/Problem14_prop_000.c.10.smt2.options)

</details>



This page describes the overall architecture of the Model-Constructing Satisfiability (MCSAT) solver within Yices2. MCSAT is a specialized approach for handling complex theories, particularly non-linear arithmetic, that goes beyond traditional CDCL-based SMT solving (described in [CDCL-based SAT Solving](#3)). This document covers the core components of the MCSAT solver, its plugin system, and the interactions between these components.

## Overview of MCSAT

MCSAT (Model-Constructing Satisfiability) is a solving approach that extends CDCL with theory-specific reasoning that can not only check consistency but also actively help construct models. Unlike the traditional CDCL+Theory approach where a SAT solver proposes Boolean assignments and theory solvers merely check them, in MCSAT the theory solvers actively participate in the search process by making theory-specific decisions and explaining conflicts in theory-specific ways.

The MCSAT solver in Yices2 is designed around a plugin architecture, where different theory reasoners (plugins) register for specific term types and work together to solve formulas involving multiple theories.

```mermaid
graph TD
    subgraph "MCSAT Solver"
        SCore["Solver Core"]
        Trail["Assignment Trail"]
        VarDB["Variable Database"]
        
        SCore <--> Trail
        SCore <--> VarDB
        
        subgraph "Plugin System"
            PlugReg["Plugin Registry"]
            SCore <--> PlugReg
            
            PlugReg <--> BoolPlug["Boolean Plugin"]
            PlugReg <--> UFPlug["UF Plugin"]
            PlugReg <--> ITEPlug["ITE Plugin"]
            PlugReg <--> NRAPlug["NRA Plugin"]
            PlugReg <--> BVPlug["BV Plugin"]
        end
    end
    
    SCore <--> Context["Context Manager"]
    SCore <--> Terms["Term Manager"]
    SCore <--> Types["Type System"]
    
    classDef core fill:#f5f5f5,stroke:#333,stroke-width:1px;
    classDef plugin fill:#f5f5f5,stroke:#333,stroke-width:1px;
    
    class SCore,Trail,VarDB core;
    class PlugReg,BoolPlug,UFPlug,ITEPlug,NRAPlug,BVPlug plugin;
```

Sources: [src/mcsat/solver.c:118-313](). This diagram shows the main components of the MCSAT solver, including the core solver, trail, variable database, and the plugin system.

## Core Components

### MCSAT Solver Structure

The MCSAT solver is defined by the `mcsat_solver_t` structure, which serves as the central coordinator for the solving process. It contains:

- References to the context, term manager, and type system
- The trail for tracking variable assignments
- The variable database for managing term-to-variable mappings
- The plugin system and registry
- Data structures for tracking assertions, lemmas, and assumptions
- Heuristic parameters for controlling the solving process
- Statistics tracking

Key fields from the structure:

| Field | Type | Description |
|-------|------|-------------|
| `ctx` | `const context_t*` | Context from Yices2 |
| `tm` | `term_manager_t` | Term manager |
| `types` | `type_table_t*` | Input types table |
| `terms` | `term_table_t*` | Input terms table |
| `var_db` | `variable_db_t*` | Variable database |
| `trail` | `mcsat_trail_t*` | Assignment trail |
| `plugins` | `struct { plugin_t*, mcsat_plugin_context_t*, char* }[10]` | Array of plugins |
| `plugins_count` | `uint32_t` | Number of active plugins |
| `assertion_vars` | `ivector_t` | Variables asserted to true |
| `assertion_terms_original` | `ivector_t` | Original assertion terms |
| `status` | `smt_status_t` | Current solver status |

Sources: [src/mcsat/solver.c:118-313]()

### Trail

The trail in MCSAT serves as the assignment stack, tracking the current variable assignments and their dependencies. It's divided into levels, with each decision creating a new level. Key features include:

- Stores both Boolean and theory-specific variable assignments
- Tracks the decision level of each assignment
- Maintains a reference to the plugin that made each assignment
- Supports backtracking to a previous level

The trail is accessed by both the core solver and the plugins for reading the current assignment and adding new assignments.

Sources: [src/mcsat/solver.c:63-76](), [src/mcsat/solver.c:167-169](), [src/mcsat/solver.c:315-319]()

### Variable Database

The variable database manages the mapping between Yices2 terms and MCSAT variables. It:

- Creates and tracks variables for terms
- Provides type information for variables
- Notifies the solver when new variables are created

The variable database is crucial for translating between the term representation used by Yices2 and the variable representation used by MCSAT internally.

Sources: [src/mcsat/solver.c:66-69](), [src/mcsat/solver.c:148-154](), [src/mcsat/solver.c:866-868]()

## Plugin System Architecture

The MCSAT plugin system is a key design element that allows theory-specific reasoning to be encapsulated in specialized components. This architecture makes it easy to add support for new theories without modifying the core solving algorithm.

```mermaid
classDiagram
    class plugin_t {
        +construct(plugin_t*, plugin_context_t*)
        +destruct(plugin_t*)
        +new_term_notify(plugin_t*, term_t, trail_token_t*)
        +propagate(plugin_t*, trail_token_t*)
        +decide(plugin_t*, variable_t, trail_token_t*, bool)
        +get_conflict(plugin_t*, ivector_t*)
        +explain_propagation(plugin_t*, variable_t, ivector_t*)
        +explain_evaluation(plugin_t*, term_t, int_mset_t*, mcsat_value_t*)
        ... [other methods]
    }
    
    class plugin_context_t {
        +plugin_id: uint32_t
        +var_db: variable_db_t*
        +tm: term_manager_t*
        +terms: term_table_t*
        +types: type_table_t*
        +trail: mcsat_trail_t*
        ... [other fields]
        +request_term_notification_by_kind(plugin_context_t*, term_kind_t, bool)
        +request_term_notification_by_type(plugin_context_t*, type_kind_t)
        +request_restart(plugin_context_t*)
        ... [other methods]
    }
    
    class trail_token_t {
        +add(trail_token_t*, variable_t, mcsat_value_t*): bool
        +add_at_level(trail_token_t*, variable_t, mcsat_value_t*, uint32_t): bool
        +conflict(trail_token_t*)
        +lemma(trail_token_t*, term_t)
        +definition_lemma(trail_token_t*, term_t, term_t)
    }
    
    class bool_plugin {
    }
    
    class nra_plugin {
    }
    
    class bv_plugin {
    }
    
    class ite_plugin {
    }
    
    plugin_t <|-- bool_plugin
    plugin_t <|-- nra_plugin
    plugin_t <|-- bv_plugin
    plugin_t <|-- ite_plugin
    
    plugin_t --> plugin_context_t : uses
    plugin_t --> trail_token_t : uses for trail operations
```

Sources: [src/mcsat/plugin.h:34-322](), [src/mcsat/solver.c:76-107]()

### Plugin Interface

The `plugin_t` interface defines the methods that all plugins must implement:

- `new_term_notify`: Called when a new term of a registered kind is created
- `propagate`: Called during the solving process to derive new assignments
- `decide`: Called when a decision is needed for a variable
- `get_conflict`: Called when the plugin reports a conflict
- `explain_propagation`: Called to justify a propagated value
- `explain_evaluation`: Called to explain how a term evaluates to a value

Plugins implement these methods to provide theory-specific reasoning.

Sources: [src/mcsat/plugin.h:166-322]()

### Plugin Context

The `plugin_context_t` provides plugins with access to solver resources and services:

- Reference to the variable database, term manager, and trail
- Methods to register interest in term kinds and types
- Methods to request solver actions (restart, GC)
- Methods to influence the search process (variable bumping, value hints)

This context encapsulates the communication channel between the solver and its plugins.

Sources: [src/mcsat/plugin.h:51-121](), [src/mcsat/solver.c:746-771]()

### Plugin Registration

Plugins register interest in specific term kinds and types, and the solver maintains a registry mapping from term kinds and types to the responsible plugins:

```mermaid
flowchart LR
    subgraph "Term Processing"
        NewTerm[("New Term")]
        KindCheck["Check Term Kind"]
        TypeCheck["Check Term Type"]
        FindPlugin["Find Responsible Plugin"]
        NotifyPlugin["Notify Plugin"]
    end
    
    NewTerm --> KindCheck
    KindCheck --> FindPlugin
    TypeCheck --> FindPlugin
    FindPlugin --> NotifyPlugin
    
    subgraph "Plugin Registry"
        KindRegistry["kind_owners[NUM_TERM_KINDS * MCSAT_MAX_PLUGINS]"]
        TypeRegistry["type_owners[NUM_TYPE_KINDS * MCSAT_MAX_PLUGINS]"]
    end
    
    FindPlugin <--> KindRegistry
    FindPlugin <--> TypeRegistry
    
    subgraph "Plugin Registration"
        RegisterKind["request_term_notification_by_kind()"]
        RegisterType["request_term_notification_by_type()"]
    end
    
    RegisterKind --> KindRegistry
    RegisterType --> TypeRegistry
```

Sources: [src/mcsat/solver.c:193-214](), [src/mcsat/plugin.h:90-92](), [src/mcsat/solver.c:593-614]()

## Core Plugins

The MCSAT solver includes several core plugins for handling different theories:

### Boolean Plugin

The Boolean plugin handles Boolean constraints (AND, OR, NOT, etc.) using techniques from CDCL SAT solving:

- Maintains a database of clauses
- Uses watch lists for efficient Boolean Constraint Propagation (BCP)
- Implements conflict analysis and clause learning

Sources: [src/mcsat/bool/bool_plugin.c:30-108](), [src/mcsat/solver.c:830]()

### Non-linear Real Arithmetic Plugin

The NRA plugin handles non-linear arithmetic constraints:

- Integrates with libpoly for polynomial operations
- Maintains feasible sets for variables
- Uses techniques like Cylindrical Algebraic Decomposition (CAD)
- Handles constraints like polynomial equalities and inequalities

Sources: [src/mcsat/nra/nra_plugin.c:35-114](), [src/mcsat/nra/nra_plugin_internal.h:34-114](), [src/mcsat/solver.c:833]()

### Bitvector Plugin

The BV plugin handles bit-vector operations:

- Uses BDDs (Binary Decision Diagrams) for representing bit-vector constraints
- Maintains feasible sets for variables
- Handles bit-vector operations like concatenation, extraction, etc.

Sources: [src/mcsat/bv/bv_plugin.c:43-123](), [src/mcsat/solver.c:835]()

### ITE Plugin

The ITE plugin handles if-then-else expressions by generating appropriate lemmas:

- Converts ITE expressions to equivalent Boolean constraints
- Works with other plugins to handle the conditions and branches

Sources: [src/mcsat/ite/ite_plugin.c:23-34](), [src/mcsat/solver.c:832]()

## Solving Process

The MCSAT solving process follows a pattern similar to CDCL, but with extensions for theory reasoning:

```mermaid
flowchart TD
    Start["Start Solving"]
    AddClauses["Process New Clauses"]
    CheckPendingLemmas["Check Pending Lemmas"]
    CheckRequests["Check Pending Requests"]
    CheckConsistent["Is Trail Consistent?"]
    Propagate["Propagate Using Plugins"]
    MakeDecision["Make Decision"]
    NoMoreDecisions["No More Decisions?"]
    SatResult["Return SAT"]
    AnalyzeConflict["Analyze Conflict"]
    BuildModel["Build Model"]
    UnsatResult["Return UNSAT"]
    
    Start --> AddClauses
    AddClauses --> CheckPendingLemmas
    CheckPendingLemmas --> CheckRequests
    CheckRequests --> CheckConsistent
    
    CheckConsistent -- "Yes" --> Propagate
    CheckConsistent -- "No" --> AnalyzeConflict
    
    Propagate -- "Found Conflict" --> AnalyzeConflict
    Propagate -- "No Conflict" --> MakeDecision
    
    MakeDecision --> CheckPendingLemmas
    
    NoMoreDecisions -- "Yes" --> SatResult
    NoMoreDecisions -- "No" --> CheckPendingLemmas
    
    AnalyzeConflict -- "Can Backtrack" --> CheckPendingLemmas
    AnalyzeConflict -- "Cannot Backtrack" --> UnsatResult
    
    SatResult --> BuildModel
```

Sources: [src/mcsat/solver.c:2056-2206]()

### Initialization and Setup

Before solving begins:

1. The solver is constructed and plugins are added
2. Assertions are processed and added to the solver
3. The trail is initialized at base level

Sources: [src/mcsat/solver.c:839-944](), [src/mcsat/solver.c:2024-2055]()

### Propagation Phase

During the propagation phase:

1. Each plugin is given a chance to derive new assignments
2. Plugins add propagations to the trail using their trail token
3. If a conflict is detected, conflict resolution begins

Sources: [src/mcsat/solver.c:2087-2112](), [src/mcsat/solver.c:447-480]()

### Decision Phase

If propagation doesn't lead to a conflict or a solution:

1. A variable is selected for decision
2. The appropriate plugin is asked to make a decision for this variable
3. The decision is added to the trail, creating a new decision level

Sources: [src/mcsat/solver.c:2113-2138](), [src/mcsat/solver.c:729-745]()

### Conflict Resolution

When a conflict is detected:

1. The plugin that reported the conflict is asked to explain it
2. The explanation is analyzed to learn a new lemma
3. The solver backtracks to an appropriate level
4. The new lemma is added to the solver

Sources: [src/mcsat/solver.c:2062-2075](), [src/mcsat/solver.c:1566-1577]()

## Integration with Yices2

The MCSAT solver integrates with the rest of Yices2 through the context manager:

1. When a problem involves theories best handled by MCSAT (e.g., non-linear arithmetic), the context creates an MCSAT solver
2. Assertions are passed to the MCSAT solver
3. The MCSAT solver processes these assertions and attempts to solve them
4. If satisfiable, the MCSAT solver builds a model that is returned to the context

The architecture allows Yices2 to use different solving approaches (CDCL-based or MCSAT) depending on the problem domain.

Sources: [src/mcsat/solver.c:2208-2252]()

## Summary

The MCSAT architecture in Yices2 provides a flexible and extensible approach to SMT solving that is particularly effective for complex theories like non-linear arithmetic. Its plugin-based design allows different theory solvers to work together seamlessly, while the core solving algorithm coordinates their interactions. This architecture enables Yices2 to handle a wide range of SMT problems efficiently.

---

# Page: MCSAT Plugin Framework

# MCSAT Plugin Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mcsat/bool/bool_plugin.c](src/mcsat/bool/bool_plugin.c)
- [src/mcsat/bv/bv_plugin.c](src/mcsat/bv/bv_plugin.c)
- [src/mcsat/eq/equality_graph.c](src/mcsat/eq/equality_graph.c)
- [src/mcsat/eq/equality_graph.h](src/mcsat/eq/equality_graph.h)
- [src/mcsat/eq/equality_graph_types.h](src/mcsat/eq/equality_graph_types.h)
- [src/mcsat/eq/merge_queue.c](src/mcsat/eq/merge_queue.c)
- [src/mcsat/eq/merge_queue.h](src/mcsat/eq/merge_queue.h)
- [src/mcsat/ite/ite_plugin.c](src/mcsat/ite/ite_plugin.c)
- [src/mcsat/nra/feasible_set_db.c](src/mcsat/nra/feasible_set_db.c)
- [src/mcsat/nra/feasible_set_db.h](src/mcsat/nra/feasible_set_db.h)
- [src/mcsat/nra/nra_plugin.c](src/mcsat/nra/nra_plugin.c)
- [src/mcsat/nra/nra_plugin_explain.c](src/mcsat/nra/nra_plugin_explain.c)
- [src/mcsat/nra/nra_plugin_explain.h](src/mcsat/nra/nra_plugin_explain.h)
- [src/mcsat/nra/nra_plugin_internal.c](src/mcsat/nra/nra_plugin_internal.c)
- [src/mcsat/nra/nra_plugin_internal.h](src/mcsat/nra/nra_plugin_internal.h)
- [src/mcsat/plugin.h](src/mcsat/plugin.h)
- [src/mcsat/solver.c](src/mcsat/solver.c)
- [src/mcsat/uf/uf_plugin.c](src/mcsat/uf/uf_plugin.c)
- [src/mcsat/utils/value_hash_map.c](src/mcsat/utils/value_hash_map.c)
- [src/mcsat/utils/value_hash_map.h](src/mcsat/utils/value_hash_map.h)
- [src/mcsat/utils/value_vector.c](src/mcsat/utils/value_vector.c)
- [src/mcsat/utils/value_vector.h](src/mcsat/utils/value_vector.h)
- [src/mcsat/weq/weak_eq_graph.c](src/mcsat/weq/weak_eq_graph.c)
- [src/mcsat/weq/weak_eq_graph.h](src/mcsat/weq/weak_eq_graph.h)
- [tests/regress/mcsat/nra/incremental/Problem14_prop_000.c.10.smt2](tests/regress/mcsat/nra/incremental/Problem14_prop_000.c.10.smt2)
- [tests/regress/mcsat/nra/incremental/Problem14_prop_000.c.10.smt2.gold](tests/regress/mcsat/nra/incremental/Problem14_prop_000.c.10.smt2.gold)
- [tests/regress/mcsat/nra/incremental/Problem14_prop_000.c.10.smt2.options](tests/regress/mcsat/nra/incremental/Problem14_prop_000.c.10.smt2.options)

</details>



The MCSAT Plugin Framework provides a standardized way for theory solvers to integrate with the Yices2 MCSAT (Model-Constructing Satisfiability) architecture. This framework enables different theories to provide theory-specific implementations for core solving tasks such as propagation, decision making, conflict explanation, and model construction. It allows a modular design where the main solver coordinates operations among specialized theory plugins.

For information on the overall MCSAT Solver architecture, see [MCSAT Solver](#4) and [MCSAT Architecture](#4.1). For details on specific plugins like Boolean, Bitvector, and Non-linear Arithmetic, see their respective pages: [MCSAT Boolean and UF Plugins](#4.3), [MCSAT Bitvector Plugin](#4.4), and [MCSAT Non-linear Arithmetic Plugin](#4.5).

## Plugin Interface Structure

The plugin framework is built around a common interface that all theory plugins must implement. This interface is defined by the `plugin_t` structure.

```mermaid
classDiagram
    class plugin_t {
        +construct(plugin_t* plugin, plugin_context_t* ctx)
        +destruct(plugin_t* plugin)
        +new_term_notify(plugin_t* plugin, term_t t, trail_token_t* prop)
        +new_lemma_notify(plugin_t* plugin, ivector_t* lemma, trail_token_t* prop)
        +propagate(plugin_t* plugin, trail_token_t* prop)
        +decide(plugin_t* plugin, variable_t x, trail_token_t* decide, bool must)
        +get_conflict(plugin_t* plugin, ivector_t* conflict)
        +explain_propagation(plugin_t* plugin, variable_t var, ivector_t* reasons)
        +explain_evaluation(plugin_t* plugin, term_t t, int_mset_t* vars, mcsat_value_t* value)
        +push(plugin_t* plugin)
        +pop(plugin_t* plugin)
        +build_model(plugin_t* plugin, model_t* model)
        +gc_mark(plugin_t* plugin, gc_info_t* gc_vars)
        +gc_sweep(plugin_t* plugin, const gc_info_t* gc_vars)
    }
```

Sources: [src/mcsat/plugin.h:19-314]()

Each plugin must implement these core functions that define how it interacts with the main solver:

1. **Lifecycle Management**: `construct` and `destruct` to initialize and clean up plugin resources
2. **Term Management**: `new_term_notify` and `new_lemma_notify` to handle new terms and lemmas
3. **Inference**: `propagate` to derive new assignments from the current trail
4. **Decision**: `decide` to select values for unassigned variables 
5. **Conflict Handling**: `get_conflict` to report conflicts when detected
6. **Explanation**: `explain_propagation` and `explain_evaluation` to justify propagations and explain term evaluations
7. **Backtracking**: `push` and `pop` to support backtracking
8. **Model Construction**: `build_model` to build a model that satisfies the input formula

## Plugin Context and Communication

Each plugin is provided with a `plugin_context_t` that serves as its connection to the main solver. This context provides:

```mermaid
classDiagram
    class plugin_context_t {
        +uint32_t plugin_id
        +variable_db_t* var_db
        +term_manager_t* tm
        +term_table_t* terms
        +type_table_t* types
        +const mcsat_options_t* options
        +const mcsat_trail_t* trail
        +statistics_t* stats
        +tracer_t* tracer
        +const bool* stop_search
        
        +request_term_notification_by_kind()
        +request_term_notification_by_type()
        +request_restart()
        +request_gc()
        +request_decision_calls()
        +bump_variable()
        +bump_variable_n()
        +request_top_decision()
        +hint_next_decision()
        +hint_value()
    }
```

Sources: [src/mcsat/plugin.h:51-121]()

The context provides both data access and operational methods:

1. **Data Access**: 
   - Variable database (`var_db`)
   - Term and type tables (`terms`, `types`, `tm`)
   - The assignment trail (`trail`)
   - Configuration options (`options`)

2. **Operational Methods**:
   - Request notifications for specific terms/types
   - Request solver operations (restart, garbage collection)
   - Influence decision heuristics (bump variables, suggest decisions)

## Trail Tokens

Plugins interact with the assignment trail via `trail_token_t` objects. These tokens encapsulate operations for adding assignments, reporting conflicts, and adding lemmas.

```mermaid
classDiagram
    class trail_token_t {
        +add(trail_token_t* token, variable_t x, const mcsat_value_t* value)
        +add_at_level(trail_token_t* token, variable_t x, const mcsat_value_t* value, uint32_t level)
        +conflict(trail_token_t* token)
        +lemma(trail_token_t* token, term_t lemma)
        +definition_lemma(trail_token_t* token, term_t lemma, term_t x)
    }
```

Sources: [src/mcsat/plugin.h:124-156](), [src/mcsat/solver.c:446-587]()

The token methods include:

1. `add`: Add an assignment at the current decision level
2. `add_at_level`: Add an assignment at a specific level
3. `conflict`: Report that the current assignment is inconsistent
4. `lemma`: Add a general lemma
5. `definition_lemma`: Add a lemma that defines a particular term

The implementation of these token methods in the solver shows how they affect the trail:

```c
static
bool trail_token_add(trail_token_t* token, variable_t x, const mcsat_value_t* value) {
  plugin_trail_token_t* tk = (plugin_trail_token_t*) token;
  mcsat_solver_t* mcsat = tk->ctx->mcsat;
  mcsat_trail_t* trail = mcsat->trail;
  bool is_decision = tk->x != variable_null;

  if (trail_has_value(trail, x)) {
    return false;
  }

  if (is_decision) {
    trail_add_decision(trail, x, value, tk->ctx->ctx.plugin_id);
  } else {
    trail_add_propagation(trail, x, value, tk->ctx->ctx.plugin_id, trail->decision_level);
  }

  return true;
}
```

Sources: [src/mcsat/solver.c:447-493]()

## Plugin Registration System

The plugin registration system allows the solver to:

1. Map specific term kinds and types to responsible plugins
2. Route term notifications to the appropriate plugins
3. Select plugins for making decisions on specific variable types

```mermaid
graph TD
    MCSAT["MCSAT Solver"] --> Kind["Term Kind Map"]
    MCSAT --> Type["Term Type Map"]
    MCSAT --> Decision["Decision Map"]
    
    Kind --> Plugin1["Boolean Plugin"]
    Kind --> Plugin2["UF Plugin"]
    Kind --> Plugin3["BV Plugin"]
    Kind --> Plugin4["NRA Plugin"]
    Kind --> Plugin5["ITE Plugin"]
    
    Type --> Plugin1
    Type --> Plugin2
    Type --> Plugin3
    Type --> Plugin4
    
    Decision --> Plugin1
    Decision --> Plugin2
    Decision --> Plugin3
    Decision --> Plugin4
```

Sources: [src/mcsat/solver.c:593-644](), [src/mcsat/solver.c:826-836]()

Registration happens through the plugin context:

```c
void mcsat_plugin_term_notification_by_kind(plugin_context_t* self, term_kind_t kind, bool is_internal) {
  uint32_t i;
  mcsat_plugin_context_t* mctx;

  mctx = (mcsat_plugin_context_t*) self;
  assert(self->plugin_id != MCSAT_MAX_PLUGINS);
  for (i = kind; mctx->mcsat->kind_owners[i] != MCSAT_MAX_PLUGINS; i += NUM_TERM_KINDS) {}
  mctx->mcsat->kind_owners[i] = self->plugin_id;
  if (is_internal) {
    int_hset_add(&mctx->mcsat->internal_kinds, kind);
  }
}
```

Sources: [src/mcsat/solver.c:593-606]()

## Plugin Implementation Pattern

All plugins follow a similar implementation pattern:

1. Define a structure that begins with the `plugin_interface`
2. Implement the required interface methods
3. Provide an allocator function that sets up the interface pointers

For example, the UF plugin follows this pattern:

```mermaid
classDiagram
    class plugin_t {
        <<interface>>
        +construct()
        +destruct()
        +new_term_notify()
        +propagate()
        +decide()
        ...
    }
    
    class uf_plugin_t {
        +plugin_t plugin_interface
        +plugin_context_t* ctx
        +scope_holder_t scope
        +ivector_t conflict
        +term_manager_t* tm
        +eq_graph_t eq_graph
        +weq_graph_t weq_graph
        ...
    }
    
    plugin_t <|-- uf_plugin_t : implements
```

Sources: [src/mcsat/uf/uf_plugin.c:43-86](), [src/mcsat/uf/uf_plugin.c:899-922]()

The plugin allocator function initializes the plugin interface:

```c
plugin_t* uf_plugin_allocator(void) {
  uf_plugin_t* plugin = safe_malloc(sizeof(uf_plugin_t));
  plugin_construct((plugin_t*) plugin);
  plugin->plugin_interface.construct             = uf_plugin_construct;
  plugin->plugin_interface.destruct              = uf_plugin_destruct;
  plugin->plugin_interface.new_term_notify       = uf_plugin_new_term_notify;
  plugin->plugin_interface.new_lemma_notify      = NULL;
  plugin->plugin_interface.event_notify          = NULL;
  plugin->plugin_interface.propagate             = uf_plugin_propagate;
  plugin->plugin_interface.decide                = uf_plugin_decide;
  plugin->plugin_interface.decide_assignment     = NULL;
  plugin->plugin_interface.learn                 = uf_plugin_learn;
  plugin->plugin_interface.get_conflict          = uf_plugin_get_conflict;
  plugin->plugin_interface.explain_propagation   = uf_plugin_explain_propagation;
  plugin->plugin_interface.explain_evaluation    = uf_plugin_explain_evaluation;
  plugin->plugin_interface.push                  = uf_plugin_push;
  plugin->plugin_interface.pop                   = uf_plugin_pop;
  plugin->plugin_interface.build_model           = uf_plugin_build_model;
  plugin->plugin_interface.gc_mark               = uf_plugin_gc_mark;
  plugin->plugin_interface.gc_sweep              = uf_plugin_gc_sweep;
  plugin->plugin_interface.set_exception_handler = uf_plugin_set_exception_handler;

  return (plugin_t*) plugin;
}
```

Sources: [src/mcsat/uf/uf_plugin.c:899-922]()

## Solver-Plugin Interaction Lifecycle

The MCSAT solver interacts with plugins through a well-defined lifecycle:

```mermaid
sequenceDiagram
    participant Solver as "MCSAT Solver"
    participant Plugin as "Theory Plugin"
    
    Solver->>Plugin: construct(ctx)
    Note over Plugin: Initialize data structures
    
    loop For each term in formula
        Solver->>Plugin: new_term_notify(term, token)
        Note over Plugin: Process term, maybe propagate
        opt Plugin propagates
            Plugin->>Solver: token.add(var, value)
        end
        opt Plugin adds lemma
            Plugin->>Solver: token.lemma(lemma)
        end
    end
    
    loop Until solved or timeout
        Solver->>Plugin: propagate(token)
        opt Plugin propagates
            Plugin->>Solver: token.add(var, value)
        end
        opt Plugin detects conflict
            Plugin->>Solver: token.conflict()
            Solver->>Plugin: get_conflict()
            Plugin-->>Solver: conflict_vector
        end
        
        alt No propagation or conflict
            Solver->>Plugin: decide(var, token)
            Plugin->>Solver: token.add(var, value)
        end
    end
    
    alt Formula is satisfiable
        Solver->>Plugin: build_model(model)
        Plugin-->>Solver: Updated model
    end
    
    Solver->>Plugin: destruct()
    Note over Plugin: Release resources
```

Sources: [src/mcsat/solver.c:829-836](), [src/mcsat/solver.c:991-983]()

## Built-in Plugins

The MCSAT solver in Yices2 includes several built-in plugins:

```c
static
void mcsat_add_plugins(mcsat_solver_t* mcsat) {
  mcsat->bool_plugin_id = mcsat_add_plugin(mcsat, bool_plugin_allocator, "bool_plugin");
  mcsat->uf_plugin_id = mcsat_add_plugin(mcsat, uf_plugin_allocator, "uf_plugin");
  mcsat->ite_plugin_id = mcsat_add_plugin(mcsat, ite_plugin_allocator, "ite_plugin");
  mcsat->nra_plugin_id = mcsat_add_plugin(mcsat, nra_plugin_allocator, "nra_plugin");
  mcsat->bv_plugin_id = mcsat_add_plugin(mcsat, bv_plugin_allocator, "bv_plugin");
  mcsat->ff_plugin_id = mcsat_add_plugin(mcsat, ff_plugin_allocator, "ff_plugin");
}
```

Sources: [src/mcsat/solver.c:829-836]()

1. **Boolean Plugin**: Handles boolean constraints through BCP (Boolean Constraint Propagation)
2. **UF Plugin**: Handles uninterpreted functions and equality reasoning
3. **ITE Plugin**: Handles if-then-else terms
4. **NRA Plugin**: Handles non-linear real arithmetic constraints
5. **BV Plugin**: Handles bit-vector operations and constraints
6. **FF Plugin**: Handles finite field arithmetic

Each plugin specializes in reasoning about a particular theory, implementing the common interface with theory-specific algorithms.

## Cooperation Between Plugins

Plugins cooperate through the main solver to handle mixed theories:

1. **Term Notifications**: Each plugin registers interest in specific term kinds/types
2. **Trail Sharing**: All plugins observe the same assignment trail
3. **Evaluation Cooperation**: 
   - When evaluating a term, the solver tries all relevant plugins
   - The first plugin that can explain the evaluation is used

```c
bool mcsat_evaluates_at(const mcsat_evaluator_interface_t* self, term_t t, int_mset_t* vars, mcsat_value_t* value, uint32_t trail_size) {
  const mcsat_solver_t* mcsat = ((const mcsat_evaluator_t*) self)->solver;
  
  // ... tracing code ...
  
  uint32_t i;
  term_kind_t kind;
  type_kind_t type_kind;
  bool evaluates = false;
  plugin_t* plugin;

  kind = term_kind(mcsat->terms, t);
  bool is_equality = false;
  // ... check if term is equality ...

  if (!is_equality) {
    // Try plugins registered for this term kind
    for (i = kind; mcsat->kind_owners[i] != MCSAT_MAX_PLUGINS; i += NUM_TERM_KINDS) {
      int_mset_clear(vars);
      plugin = mcsat->plugins[mcsat->kind_owners[i]].plugin;
      if (plugin->explain_evaluation) {
        evaluates = plugin->explain_evaluation(plugin, t, vars, value);
        if (evaluates) {
          return true;
        }
      }
    }
  } else {
    // For equalities, try plugins registered for the argument types
    composite_term_t* eq_desc = composite_term_desc(mcsat->terms, t);
    type_kind = term_type_kind(mcsat->terms, eq_desc->arg[0]);
    for (i = type_kind; mcsat->type_owners[i] != MCSAT_MAX_PLUGINS; i += NUM_TERM_KINDS) {
      int_mset_clear(vars);
      plugin = mcsat->plugins[mcsat->type_owners[i]].plugin;
      if (plugin->explain_evaluation) {
        evaluates = plugin->explain_evaluation(plugin, t, vars, value);
        if (evaluates) {
          return true;
        }
      }
    }
  }
  
  // ... try basic evaluation ...
  
  return false;
}
```

Sources: [src/mcsat/solver.c:348-437]()

## Summary

The MCSAT Plugin Framework provides a flexible and extensible architecture for integrating theory-specific reasoning into the MCSAT solver. By defining a common interface and communication protocol, it enables different theories to coexist and cooperate within the same solving framework. This modularity makes it easier to maintain existing theories and add new ones, enhancing the solver's capabilities while maintaining its core architecture.

Sources: [src/mcsat/plugin.h:19-314](), [src/mcsat/solver.c:18-991]()

---

# Page: MCSAT Boolean and UF Plugins

# MCSAT Boolean and UF Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mcsat/bool/bool_plugin.c](src/mcsat/bool/bool_plugin.c)
- [src/mcsat/bv/bv_plugin.c](src/mcsat/bv/bv_plugin.c)
- [src/mcsat/eq/equality_graph.c](src/mcsat/eq/equality_graph.c)
- [src/mcsat/eq/equality_graph.h](src/mcsat/eq/equality_graph.h)
- [src/mcsat/eq/equality_graph_types.h](src/mcsat/eq/equality_graph_types.h)
- [src/mcsat/eq/merge_queue.c](src/mcsat/eq/merge_queue.c)
- [src/mcsat/eq/merge_queue.h](src/mcsat/eq/merge_queue.h)
- [src/mcsat/ite/ite_plugin.c](src/mcsat/ite/ite_plugin.c)
- [src/mcsat/nra/feasible_set_db.c](src/mcsat/nra/feasible_set_db.c)
- [src/mcsat/nra/feasible_set_db.h](src/mcsat/nra/feasible_set_db.h)
- [src/mcsat/nra/nra_plugin.c](src/mcsat/nra/nra_plugin.c)
- [src/mcsat/nra/nra_plugin_explain.c](src/mcsat/nra/nra_plugin_explain.c)
- [src/mcsat/nra/nra_plugin_explain.h](src/mcsat/nra/nra_plugin_explain.h)
- [src/mcsat/nra/nra_plugin_internal.c](src/mcsat/nra/nra_plugin_internal.c)
- [src/mcsat/nra/nra_plugin_internal.h](src/mcsat/nra/nra_plugin_internal.h)
- [src/mcsat/plugin.h](src/mcsat/plugin.h)
- [src/mcsat/solver.c](src/mcsat/solver.c)
- [src/mcsat/uf/uf_plugin.c](src/mcsat/uf/uf_plugin.c)
- [src/mcsat/utils/value_hash_map.c](src/mcsat/utils/value_hash_map.c)
- [src/mcsat/utils/value_hash_map.h](src/mcsat/utils/value_hash_map.h)
- [src/mcsat/utils/value_vector.c](src/mcsat/utils/value_vector.c)
- [src/mcsat/utils/value_vector.h](src/mcsat/utils/value_vector.h)
- [src/mcsat/weq/weak_eq_graph.c](src/mcsat/weq/weak_eq_graph.c)
- [src/mcsat/weq/weak_eq_graph.h](src/mcsat/weq/weak_eq_graph.h)
- [tests/regress/mcsat/nra/incremental/Problem14_prop_000.c.10.smt2](tests/regress/mcsat/nra/incremental/Problem14_prop_000.c.10.smt2)
- [tests/regress/mcsat/nra/incremental/Problem14_prop_000.c.10.smt2.gold](tests/regress/mcsat/nra/incremental/Problem14_prop_000.c.10.smt2.gold)
- [tests/regress/mcsat/nra/incremental/Problem14_prop_000.c.10.smt2.options](tests/regress/mcsat/nra/incremental/Problem14_prop_000.c.10.smt2.options)

</details>



This page documents the Boolean and Uninterpreted Functions (UF) plugins in the MCSAT (Model-Constructing Satisfiability) solver of Yices2. These two plugins are fundamental components that handle boolean reasoning and equality/uninterpreted function reasoning within the MCSAT framework. For information about other MCSAT plugins such as the Bitvector plugin or Non-linear Arithmetic plugin, see [MCSAT Bitvector Plugin](#4.4) and [MCSAT Non-linear Arithmetic Plugin](#4.5).

## Plugin Architecture Overview

The MCSAT solver in Yices2 uses a plugin-based architecture where different theory plugins handle reasoning for specific theories. Each plugin implements the common `plugin_t` interface and registers with the MCSAT solver to handle terms of particular types or kinds.

```mermaid
flowchart TD
    MCResolver["MCSAT Solver"] --> BoolPlugin["Boolean Plugin"]
    MCResolver --> UFPlugin["UF Plugin"]
    MCResolver --> NRAPlugin["NRA Plugin"]
    MCResolver --> BVPlugin["BV Plugin"]
    
    BoolPlugin --> BoolProps["Boolean Propagation"]
    BoolPlugin --> CNF["CNF Conversion"]
    BoolPlugin --> BCP["Boolean Constraint Propagation"]
    
    UFPlugin --> EGraph["Equality Graph"]
    UFPlugin --> WEGraph["Weak Equality Graph<br>for Arrays"]
    
    EGraph --> CongruenceClosure["Congruence Closure"]
    EGraph --> TermMerge["Term Merging"]
    EGraph --> ValueAssignment["Value Assignment"]
    
    WEGraph --> ArrayReasoning["Array Theory Reasoning"]
    
    subgraph "Boolean Reasoning"
        BoolProps
        CNF
        BCP
    end
    
    subgraph "Equality & UF Reasoning"
        EGraph
        WEGraph
        CongruenceClosure
        TermMerge
        ValueAssignment
        ArrayReasoning
    end
```

Sources: [src/mcsat/solver.c:825-836](), [src/mcsat/uf/uf_plugin.c:899-922](), [src/mcsat/bool/bool_plugin.c]()

## Boolean Plugin

The Boolean plugin is responsible for boolean reasoning in the MCSAT solver, including CNF conversion, boolean constraint propagation (BCP), and conflict detection.

### Structure and Organization

The Boolean plugin in Yices2 is implemented as a structure `bool_plugin_t` that extends the common `plugin_t` interface with boolean-specific functionality:

```mermaid
classDiagram
    class plugin_t {
        +construct()
        +destruct()
        +new_term_notify()
        +propagate()
        +decide()
        +get_conflict()
        +explain_propagation()
        +push()
        +pop()
        +build_model()
    }
    
    class bool_plugin_t {
        -clause_db_t clause_db
        -cnf_t cnf
        -ivector_t clauses_to_add
        -ivector_t clauses
        -ivector_t lemmas
        -bcp_watch_manager_t wlm
        -ivector_t reason
        -ivector_t propagated
        -uint32_t trail_i
        -clause_ref_t conflict
        -scope_holder_t scope
        +construct()
        +destruct()
        +new_term_notify()
        +new_lemma_notify()
        +propagate()
        +decide()
        +get_conflict()
        +explain_propagation()
        +push()
        +pop()
    }
    
    plugin_t <|-- bool_plugin_t
```

Sources: [src/mcsat/bool/bool_plugin.c:31-112](), [src/mcsat/plugin.h:156-258]()

### Key Components

1. **CNF Converter (`cnf_t`)**: Converts boolean terms into Conjunctive Normal Form
2. **Clause Database (`clause_db_t`)**: Stores clauses for boolean reasoning
3. **Watch List Manager (`bcp_watch_manager_t`)**: Efficiently tracks literals for BCP
4. **Propagation and Conflict Detection**: Implements boolean constraint propagation

### Boolean Plugin Workflow

```mermaid
sequenceDiagram
    participant MCResolver as "MCSAT Solver"
    participant BoolPlugin as "Boolean Plugin"
    participant CNF as "CNF Converter"
    participant ClauseDB as "Clause Database"
    participant WatchList as "Watch List Manager"
    
    MCResolver->>BoolPlugin: new_term_notify(term)
    BoolPlugin->>CNF: convert(term)
    CNF->>ClauseDB: add_clauses()
    BoolPlugin->>WatchList: register_watches()
    
    MCResolver->>BoolPlugin: propagate()
    BoolPlugin->>WatchList: check_watches()
    WatchList-->>BoolPlugin: unit clauses
    BoolPlugin->>MCResolver: report propagations/conflicts
    
    MCResolver->>BoolPlugin: decide(var)
    BoolPlugin->>MCResolver: return decision value
```

Sources: [src/mcsat/bool/bool_plugin.c:189-194](), [src/mcsat/bool/bool_plugin.c:218-235](), [src/mcsat/bool/bool_plugin.c:618-677]()

### Boolean Term Handling

The Boolean plugin registers for and handles the following kinds of terms:

| Term Kind | Description |
|-----------|-------------|
| `OR_TERM` | Disjunction of boolean terms |
| `XOR_TERM` | Exclusive-OR of boolean terms |
| `EQ_TERM` | Equality between boolean terms |
| `ITE_TERM` | If-Then-Else term |
| `ITE_SPECIAL` | Special case of ITE terms |
| `BOOL_TYPE` | Terms of boolean type |

When a new boolean term is notified to the plugin, it:
1. Converts the term to CNF using the CNF converter
2. Adds resulting clauses to the clause database
3. Sets up watches for the clauses for efficient propagation

Sources: [src/mcsat/bool/bool_plugin.c:155-160](), [src/mcsat/bool/bool_plugin.c:189-194]()

## UF Plugin

The Uninterpreted Functions (UF) plugin handles equality reasoning and uninterpreted functions in the MCSAT solver. It maintains an equality graph for tracking equalities between terms and implements congruence closure.

### Structure and Organization

The UF plugin is implemented as a structure `uf_plugin_t` that extends the common `plugin_t` interface:

```mermaid
classDiagram
    class plugin_t {
        +construct()
        +destruct()
        +new_term_notify()
        +propagate()
        +decide()
        +get_conflict()
        +explain_propagation()
        +push()
        +pop()
        +build_model()
    }
    
    class uf_plugin_t {
        -plugin_context_t* ctx
        -scope_holder_t scope
        -ivector_t conflict
        -term_manager_t* tm
        -eq_graph_t eq_graph
        -ivector_t eq_graph_addition_trail
        -weq_graph_t weq_graph
        -int_hset_t fun_used_values
        -int_mset_t tmp
        -jmp_buf* exception
        +construct()
        +destruct()
        +new_term_notify()
        +propagate()
        +decide()
        +get_conflict()
        +explain_propagation()
        +push()
        +pop()
        +build_model()
        +explain_evaluation()
    }
    
    plugin_t <|-- uf_plugin_t
```

Sources: [src/mcsat/uf/uf_plugin.c:43-86](), [src/mcsat/plugin.h:156-258]()

### Key Components

1. **Equality Graph (`eq_graph_t`)**: Core data structure for tracking equalities
2. **Weak Equality Graph (`weq_graph_t`)**: Specialized graph for array theory reasoning
3. **Term Addition Trail**: Tracks added terms for push/pop operations
4. **Function Value Management**: Handles assigning values to uninterpreted functions

### Equality Graph

The equality graph is a central data structure in the UF plugin that tracks equalities between terms. It implements congruence closure to efficiently reason about equality.

```mermaid
flowchart TD
    subgraph "Equality Graph"
        Nodes["Nodes (Terms/Values/Pairs)"]
        Edges["Edges (Equalities)"]
        CongruenceClosure["Congruence Closure"]
        Propagate["Propagate"]
    end
    
    subgraph "Node Types"
        Term["Term Nodes (x, f(x), etc.)"]
        Value["Value Nodes (1, 2.5, etc.)"]
        Pair["Pair Nodes (f, x)"]
        EqPair["Equality Pair Nodes<br>for x = y"]
    end
    
    subgraph "Operations"
        AddTerm["Add Term"]
        MergeTerms["Merge Terms"]
        Explain["Generate Explanations"]
        GetRep["Get Representative"]
    end
    
    Nodes --> Term
    Nodes --> Value
    Nodes --> Pair
    Nodes --> EqPair
    
    Nodes --> GetRep
    Edges --> MergeTerms
    CongruenceClosure --> Propagate
    Propagate --> MergeTerms
```

Sources: [src/mcsat/eq/equality_graph.h:78-214](), [src/mcsat/eq/equality_graph.c]()

### Weak Equality Graph for Arrays

The weak equality graph is an extension for handling array theory reasoning. It works alongside the equality graph and implements efficient reasoning for array operations like select and store.

```mermaid
flowchart TD
    EGraph["Equality Graph<br>(eq_graph_t)"] --> WEGraph["Weak Equality Graph<br>(weq_graph_t)"]
    
    WEGraph --> ArrayTerms["Array Terms"]
    WEGraph --> SelectTerms["Select Terms"]
    
    ArrayTerms --> ArrayCheck["Array Property<br>Checking"]
    SelectTerms --> WeakEquiv["Weak Equivalence<br>Reasoning"]
    
    ArrayCheck --> ArrayExt["Array Extensionality<br>Axioms"]
    ArrayCheck --> ArrayIdx["Array Index<br>Axioms"]
    
    WeakEquiv --> Conflict["Conflict Detection"]
```

Sources: [src/mcsat/weq/weak_eq_graph.h:32-71](), [src/mcsat/weq/weak_eq_graph.c]()

### UF Term Handling

The UF plugin registers for and handles the following kinds of terms:

| Term Kind | Description |
|-----------|-------------|
| `APP_TERM` | Function application terms |
| `ARITH_RDIV` | Real division (treated as uninterpreted) |
| `ARITH_IDIV` | Integer division (treated as uninterpreted) |
| `ARITH_MOD` | Modulo operation (treated as uninterpreted) |
| `EQ_TERM` | Equality between terms |
| `UPDATE_TERM` | Array update terms |
| `UNINTERPRETED_TYPE` | Terms of uninterpreted type |
| `FUNCTION_TYPE` | Terms of function type |

When a new term is notified to the plugin, it:
1. Adds the term to the equality graph
2. Sets up appropriate structures for function applications
3. Tracks arrays and array operations in the weak equality graph

Sources: [src/mcsat/uf/uf_plugin.c:125-135](), [src/mcsat/uf/uf_plugin.c:296-326]()

### Decision Making in UF Plugin

When the MCSAT solver asks the UF plugin to make a decision for an uninterpreted or function type variable, the plugin:

1. Consults the equality graph to find values different from known ones
2. Picks a suitable integer value that is distinct from forbidden values
3. For function type variables, uses a different value selection strategy using a higher starting point

```mermaid
flowchart TD
    MCSAT["MCSAT Solver"] -->|"decide(x)"| UFPlugin["UF Plugin"]
    
    UFPlugin --> CheckCache["Check Cached Value"]
    CheckCache -->|"Found"| UseCache["Use Cached Value"]
    CheckCache -->|"Not Found"| GetForbidden["Get Forbidden Values"]
    
    GetForbidden --> IsFunctionType{"Is x a Function?"}
    IsFunctionType -->|"Yes"| PickFunValue["Pick Distinct Function Value<br>(≥ 2^30/64)"]
    IsFunctionType -->|"No"| PickRegValue["Pick Smallest Distinct Value"]
    
    PickFunValue --> Return["Return Value for x"]
    PickRegValue --> Return
    UseCache --> Return
    
    Return --> MCSAT
```

Sources: [src/mcsat/uf/uf_plugin.c:440-547]()

## Integration with MCSAT Solver

Both the Boolean and UF plugins are integrated into the MCSAT solver using the `plugin_t` interface. The MCSAT solver manages these plugins and delegates theory-specific reasoning to them.

### Plugin Registration

The MCSAT solver registers the plugins during initialization:

```mermaid
sequenceDiagram
    participant Solver as "MCSAT Solver"
    participant BoolPlugin as "Boolean Plugin"
    participant UFPlugin as "UF Plugin"
    
    Solver->>Solver: mcsat_construct()
    Solver->>Solver: mcsat_add_plugins()
    Solver->>BoolPlugin: bool_plugin_allocator()
    BoolPlugin-->>Solver: plugin instance
    Solver->>BoolPlugin: plugin->construct()
    
    Solver->>UFPlugin: uf_plugin_allocator()
    UFPlugin-->>Solver: plugin instance
    Solver->>UFPlugin: plugin->construct()
    
    BoolPlugin->>Solver: request_term_notification_by_kind(OR_TERM, etc.)
    UFPlugin->>Solver: request_term_notification_by_kind(APP_TERM, etc.)
    
    BoolPlugin->>Solver: request_decision_calls(BOOL_TYPE)
    UFPlugin->>Solver: request_decision_calls(UNINTERPRETED_TYPE, FUNCTION_TYPE)
```

Sources: [src/mcsat/solver.c:829-835](), [src/mcsat/solver.c:900-922]()

### Term Notification Flow

When new terms are encountered, they are notified to the appropriate plugins:

```mermaid
flowchart TD
    MCResolver["MCSAT Solver"] -->|"Term: x ∨ y"| BoolPlugin["Boolean Plugin"]
    MCResolver -->|"Term: f(x)"| UFPlugin["UF Plugin"]
    MCResolver -->|"Term: x = y"| BoolPlugin
    MCResolver -->|"Term: x = y<br>(where x, y are not boolean)"| UFPlugin
    
    BoolPlugin -->|"CNF Conversion"| CNFClauses["CNF Clauses"]
    UFPlugin -->|"Add to Equality Graph"| EGraph["Equality Graph"]
    
    CNFClauses --> PropBool["Boolean Propagation"]
    EGraph --> PropEQ["Equality Propagation"]
    
    PropBool -->|"Propagations/Conflicts"| MCResolver
    PropEQ -->|"Propagations/Conflicts"| MCResolver
```

Sources: [src/mcsat/solver.c:284-320](), [src/mcsat/bool/bool_plugin.c:189-215](), [src/mcsat/uf/uf_plugin.c:296-326]()

## Model Construction

Both plugins contribute to model construction when the MCSAT solver finds a satisfying assignment.

### Boolean Plugin Model Construction

The Boolean plugin contributes assignments to boolean variables in the model.

### UF Plugin Model Construction

The UF plugin constructs models for uninterpreted functions by:

1. Collecting concrete function mappings from the equality graph
2. Converting these into function mappings in the value table
3. Handling special cases like division by zero

```mermaid
flowchart TD
    MCSAT["MCSAT Solver"] -->|"build_model()"| UFPlugin["UF Plugin"]
    
    UFPlugin --> CollectApps["Collect Function Applications"]
    CollectApps --> SortByFunction["Sort Applications by Function"]
    
    SortByFunction --> BuildFunctions["Build Function Mappings"]
    BuildFunctions --> AddToModel["Add to Model"]
    
    subgraph "Function Mapping Construction"
        BuildFunctions
        ConcreteMap["Create Concrete Mappings<br>f: (x₁,...,xₙ) → v"]
        DefaultValue["Set Default Value<br>for Unmapped Inputs"]
    end
    
    BuildFunctions --> ConcreteMap
    BuildFunctions --> DefaultValue
    
    AddToModel --> ReturnModel["Return Model to MCSAT"]
```

Sources: [src/mcsat/uf/uf_plugin.c:743-895]()

## Summary

The Boolean and UF plugins are fundamental components of the MCSAT solver in Yices2:

1. **Boolean Plugin**: Handles boolean reasoning, CNF conversion, boolean constraint propagation, and conflict detection.

2. **UF Plugin**: Manages equality reasoning, uninterpreted functions, and array theory reasoning through the equality graph and weak equality graph.

Together, these plugins enable the MCSAT solver to efficiently handle formulas involving boolean logic, equality, uninterpreted functions, and arrays.

Sources: [src/mcsat/solver.c:829-835](), [src/mcsat/uf/uf_plugin.c:43-86](), [src/mcsat/bool/bool_plugin.c:31-112]()

---

# Page: MCSAT Bitvector Plugin

# MCSAT Bitvector Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.settings/language.settings.xml](.settings/language.settings.xml)
- [src/mcsat/bv/bv_evaluator.c](src/mcsat/bv/bv_evaluator.c)
- [src/mcsat/bv/bv_evaluator.h](src/mcsat/bv/bv_evaluator.h)
- [src/mcsat/bv/bv_explainer.c](src/mcsat/bv/bv_explainer.c)
- [src/mcsat/bv/bv_explainer.h](src/mcsat/bv/bv_explainer.h)
- [src/mcsat/bv/bv_utils.h](src/mcsat/bv/bv_utils.h)
- [src/mcsat/bv/explain/arith.c](src/mcsat/bv/explain/arith.c)
- [src/mcsat/bv/explain/arith_norm.c](src/mcsat/bv/explain/arith_norm.c)
- [src/mcsat/bv/explain/arith_norm.h](src/mcsat/bv/explain/arith_norm.h)
- [src/mcsat/bv/explain/arith_utils.c](src/mcsat/bv/explain/arith_utils.c)
- [src/mcsat/bv/explain/arith_utils.h](src/mcsat/bv/explain/arith_utils.h)
- [src/mcsat/bv/explain/eq_ext_con.c](src/mcsat/bv/explain/eq_ext_con.c)
- [src/mcsat/bv/explain/eq_ext_con.h](src/mcsat/bv/explain/eq_ext_con.h)
- [src/mcsat/bv/explain/full_bv_sat.c](src/mcsat/bv/explain/full_bv_sat.c)
- [src/mcsat/bv/explain/full_bv_sat.h](src/mcsat/bv/explain/full_bv_sat.h)
- [src/mcsat/bv/explain/full_bv_trivial.c](src/mcsat/bv/explain/full_bv_trivial.c)
- [src/mcsat/bv/explain/full_bv_trivial.h](src/mcsat/bv/explain/full_bv_trivial.h)
- [src/mcsat/conflict.c](src/mcsat/conflict.c)
- [src/mcsat/conflict.h](src/mcsat/conflict.h)
- [src/mcsat/preprocessor.c](src/mcsat/preprocessor.c)
- [src/mcsat/preprocessor.h](src/mcsat/preprocessor.h)
- [src/mcsat/variable_db.c](src/mcsat/variable_db.c)
- [src/mcsat/variable_db.h](src/mcsat/variable_db.h)
- [src/utils/pair_hash_map.c](src/utils/pair_hash_map.c)
- [src/utils/pair_hash_map.h](src/utils/pair_hash_map.h)
- [tests/regress/mcsat/bv/issue148.smt2](tests/regress/mcsat/bv/issue148.smt2)
- [tests/regress/mcsat/bv/issue148.smt2.gold](tests/regress/mcsat/bv/issue148.smt2.gold)
- [tests/regress/mcsat/bv/issue148.smt2.options](tests/regress/mcsat/bv/issue148.smt2.options)
- [tests/regress/mcsat/bv/simple10.smt2](tests/regress/mcsat/bv/simple10.smt2)
- [tests/regress/mcsat/bv/simple10.smt2.gold](tests/regress/mcsat/bv/simple10.smt2.gold)
- [tests/regress/mcsat/bv/simple10.smt2.options](tests/regress/mcsat/bv/simple10.smt2.options)

</details>



## Purpose and Scope

The MCSAT (Model-Constructing SATisfiability) Bitvector Plugin provides specialized theory-specific reasoning for bitvector constraints within the MCSAT framework of Yices2. This plugin enables efficient solving of bit-vector constraints by implementing conflict explanation and value propagation mechanisms specifically tailored to bit-vector operations. For more information about the overall MCSAT architecture, see [MCSAT Solver](#4), and for other theory plugins such as Boolean or Non-linear Arithmetic, see [MCSAT Boolean and UF Plugins](#4.3) and [MCSAT Non-linear Arithmetic Plugin](#4.5).

Sources: [src/mcsat/bv/bv_explainer.c:66-85]()

## Architecture Overview

The BV Plugin uses a layered approach with specialized "explainers" that handle different aspects of the bit-vector theory. These explainers work together to analyze conflicts and propagate values.

```mermaid
graph TD
    subgraph "BV Plugin"
        BVEXP["BV Explainer"] --> |coordinates| EQCON["Equality+Extraction+\nConcatenation Explainer"]
        BVEXP --> |coordinates| ARITH["Arithmetic Explainer"]
        BVEXP --> |coordinates| BVSAT["Full BV SAT Explainer"]
        
        EQCON --> |uses| EVAL["BV Evaluator"]
        ARITH --> |uses| EVAL
        BVSAT --> |uses| EVAL
        
        ARITH --> |uses| ANORM["Arithmetic Normalizer"]
        ARITH --> |produces| INTERV["Intervals"]
        
        EQCON --> |uses| SLICE["Slicing Algorithm"]
    end
    
    EXTERN["External MCSAT"] --> |conflict to explain| BVEXP
    BVEXP --> |explanation| EXTERN
```

The main components of the plugin are:

1. **BV Explainer**: Coordinates the specialized explainers and selects the appropriate one for a given conflict or propagation
2. **Sub-explainers**:
   - **Equality, Extraction, Concatenation (EQ+EXT+CON) Explainer**: Handles equalities, bit extraction, and concatenation
   - **Arithmetic Explainer**: Specializes in bitvector arithmetic operations
   - **Full BV SAT Explainer**: Fallback explainer capable of handling any bitvector constraint using SAT solving
3. **BV Evaluator**: Evaluates bitvector terms given values for variables
4. **Supporting components** like normalizers and interval representations

Sources: [src/mcsat/bv/bv_explainer.c:66-85](), [src/mcsat/bv/bv_explainer.h:78-94]()

## Explainer System

The BV Plugin uses a multi-level explainer system where different "sub-explainers" handle different aspects of the bit-vector theory.

### BV Explainer

The BV Explainer is the main coordinator that maintains a list of sub-explainers and delegates explanation tasks to the appropriate one.

```mermaid
sequenceDiagram
    participant MCSAT as "MCSAT Core"
    participant BVExp as "BV Explainer"
    participant SubExp as "Sub-explainers"
    
    MCSAT->>BVExp: explain_conflict(conflict, var)
    
    loop Find capable explainer
        BVExp->>SubExp: can_explain_conflict(conflict, var)
        SubExp-->>BVExp: true/false
    end
    
    BVExp->>SubExp: explain_conflict(conflict, var, out)
    SubExp-->>BVExp: explanation
    
    BVExp->>BVExp: normalize_conflict(explanation)
    BVExp-->>MCSAT: explanation
```

When asked to explain a conflict or propagation, the BV Explainer iteratively asks each sub-explainer if it can handle the situation until it finds one that can. It then uses that sub-explainer to generate the explanation, normalizes it, and returns it to the MCSAT solver.

Sources: [src/mcsat/bv/bv_explainer.c:196-235](), [src/mcsat/bv/bv_explainer.c:241-284]()

### Sub-explainers

The BV Plugin uses three main sub-explainers:

#### 1. Equality, Extraction, Concatenation Explainer

This explainer handles bitvector operations involving equality, bit extraction, and concatenation. It uses a slicing approach where bitvectors are divided into slices of individual bits or bit ranges.

```mermaid
graph TD
    subgraph "EQ+EXT+CON Explainer"
        INPUT["Input Term"] --> NORM["Normalize"]
        NORM --> SLICE["Create Slices"]
        SLICE --> ALIGN["Align Slices"]
        ALIGN --> ANALYZE["Analyze Constraints"]
        ANALYZE --> GENERATE["Generate Explanation"]
    end
```

The explainer works by:
1. Normalizing the input term
2. Creating slices (bit-level representations)
3. Aligning slices for comparison
4. Analyzing constraints between slices
5. Generating explanations based on the analysis

Sources: [src/mcsat/bv/explain/eq_ext_con.c:40-67](), [src/mcsat/bv/explain/eq_ext_con.c:95-133]()

#### 2. Arithmetic Explainer

This explainer handles arithmetic operations on bitvectors, such as addition, subtraction, and multiplication. It uses polynomial analysis and interval reasoning.

```mermaid
graph TD
    subgraph "Arithmetic Explainer"
        INPUT["Input Term"] --> EXTRACT["Extract Coefficients"]
        EXTRACT --> ANALYZE["Analyze Polynomial"]
        ANALYZE --> INTERVAL["Create Intervals"]
        INTERVAL --> COVER["Cover Domain"]
        COVER --> CONFLICT["Generate Conflict"]
    end
```

The arithmetic explainer:
1. Extracts coefficients from bitvector polynomials
2. Analyzes the polynomial structure
3. Creates intervals representing ranges of values
4. Covers the domain with these intervals
5. Generates conflicts based on interval analysis

Sources: [src/mcsat/bv/explain/arith.c:61-70](), [src/mcsat/bv/explain/arith.c:90-343](), [src/mcsat/bv/explain/arith.c:354-564]()

#### 3. Full BV SAT Explainer

This is a fallback explainer that can handle any bitvector constraint by leveraging Yices' SAT solving capabilities.

```mermaid
graph TD
    subgraph "Full BV SAT Explainer"
        INPUT["Input Conflict"] --> CREATE["Create Yices Context"]
        CREATE --> ASSERT["Assert Formulas"]
        ASSERT --> SOLVE["Solve with Yices"]
        SOLVE --> EXTRACT["Extract Unsatisfiable Core"]
        EXTRACT --> GENERATE["Generate Explanation"]
    end
```

The full BV SAT explainer:
1. Creates a Yices context
2. Asserts the conflicting formulas
3. Solves with Yices' SAT solver
4. Extracts an unsatisfiable core
5. Generates an explanation based on the core

Sources: [src/mcsat/bv/explain/full_bv_sat.c:46-116](), [src/mcsat/bv/explain/full_bv_sat.c:258-304]()

## Bitvector Evaluation

The BV Evaluator is responsible for evaluating bitvector terms given values for variables. It's used by the explainers to determine the values of terms during explanation.

```mermaid
graph TD
    subgraph "BV Evaluator"
        TERM["Input Term"] --> CACHE["Check Cache"]
        CACHE -- "Hit" --> RETURN["Return Value"]
        CACHE -- "Miss" --> ANALYZE["Analyze Term"]
        
        ANALYZE -- "Variable" --> TRAIL["Get from Trail"]
        ANALYZE -- "Constant" --> CONST["Evaluate Constant"]
        ANALYZE -- "Composite" --> EVALSUB["Evaluate Sub-terms"]
        ANALYZE -- "BV Polynomial" --> EVALPOLY["Evaluate Polynomial"]
        
        TRAIL --> STORE["Store in Cache"]
        CONST --> STORE
        EVALSUB --> COMPUTE["Compute Operation"]
        COMPUTE --> STORE
        EVALPOLY --> STORE
        
        STORE --> RETURN
    end
```

The BV Evaluator:
1. Checks if the term's value is already cached
2. If not, analyzes the term structure
3. Evaluates variables, constants, composite operations, or polynomials as appropriate
4. Stores the result in the cache
5. Returns the computed value

Sources: [src/mcsat/bv/bv_evaluator.c:33-70](), [src/mcsat/bv/bv_evaluator.c:138-267](), [src/mcsat/bv/bv_evaluator.c:273-432]()

## Explanation Mechanism

The BV Plugin's main task is to explain conflicts and propagations. This process is key to the MCSAT solving approach.

### Conflict Explanation

When a conflict is detected, the BV Plugin explains why a set of constraints is unsatisfiable. This explanation is used by MCSAT to learn from conflicts and avoid similar situations in the future.

```mermaid
flowchart TD
    START["Conflict Detected"] --> FIND["Find Capable Explainer"]
    FIND --> GEN["Generate Explanation"]
    GEN --> NORM["Normalize Explanation"]
    NORM --> CHECK["Check Explanation"]
    CHECK --> RETURN["Return to MCSAT"]
```

The conflict explanation process:
1. Finds a sub-explainer that can handle the specific conflict
2. Generates an explanation (a set of literals that together are unsatisfiable)
3. Normalizes the explanation (e.g., handling boolean equalities specially)
4. Optionally checks that the explanation is indeed unsatisfiable
5. Returns the explanation to the MCSAT solver

Sources: [src/mcsat/bv/bv_explainer.c:196-238](), [src/mcsat/bv/bv_explainer.c:108-170](), [src/mcsat/bv/bv_explainer.c:172-195]()

### Value Propagation

The BV Plugin can also explain value propagations - situations where the value of an unassigned variable is forced by the values of already assigned variables.

```mermaid
flowchart TD
    START["Propagation Requested"] --> FIND["Find Capable Explainer"]
    FIND --> GEN["Generate Explanation + Substitution"]
    GEN --> NORM["Normalize Explanation"]
    NORM --> RETURN["Return Explanation + Substitution"]
```

The propagation explanation process:
1. Finds a sub-explainer that can handle the propagation
2. Generates an explanation (literals that force the propagation) and a substitution term (the value to assign)
3. Normalizes the explanation
4. Returns the explanation and substitution term to the MCSAT solver

Sources: [src/mcsat/bv/bv_explainer.c:241-285]()

## Specialized Explanation Techniques

### Arithmetic Reasoning

The Arithmetic Explainer uses several specialized techniques:

#### 1. Coefficient Extraction

The explainer can extract coefficients from bitvector polynomials, identifying which parts depend on unassigned variables.

```
For a term t = a₁x₁ + a₂x₂ + ... + aₙxₙ + c, where only one xᵢ is unassigned:
- Extract coefficients aᵢ
- Identify the unassigned variable xᵢ
- Analyze the polynomial structure
```

Sources: [src/mcsat/bv/explain/arith.c:90-343]()

#### 2. Interval Reasoning

The explainer uses intervals to reason about ranges of values:

```
For an inequality a ≤ b involving the unassigned variable x:
- Normalize to the form lo ≤ x ≤ hi
- Create an interval [lo, hi] that x must be within
- Combine intervals from multiple constraints
- If the intervals don't cover the entire domain, there's a solution
- If they cover the entire domain, there's a conflict
```

Sources: [src/mcsat/bv/explain/arith.c:390-607](), [src/mcsat/bv/explain/arith_intervals.c]()

### Slicing Algorithm

The Equality, Extraction, Concatenation Explainer uses a slicing algorithm:

```
1. Decompose bitvector terms into individual bits or bit ranges ("slices")
2. Align slices from different terms for comparison
3. Create constraints between aligned slices
4. Analyze these constraints to find conflicts or propagations
```

This approach allows the explainer to handle complex bitvector operations by breaking them down into simpler bit-level constraints.

Sources: [src/mcsat/bv/explain/eq_ext_con.c:147-168](), [src/mcsat/bv/explain/eq_ext_con.c:489-596]()

## Integration with MCSAT

The BV Plugin integrates with the MCSAT solver through the plugin interface, providing conflict explanation and value propagation capabilities specifically for bitvector constraints.

### Plugin Interface

The plugin implements the standard MCSAT plugin interface:

```mermaid
classDiagram
    class mcsat_plugin_t {
        initialize()
        new_trail_level()
        backtrack()
        decide_default()
        propagate()
        explain_propagation()
        explain_conflict()
        final_check()
    }
    
    class bv_plugin_t {
        bv_explainer: bv_explainer_t
        bv_evaluator: bv_evaluator_t
        initialize()
        new_trail_level()
        backtrack()
        decide_default()
        propagate()
        explain_propagation()
        explain_conflict()
        final_check()
    }
    
    mcsat_plugin_t <|-- bv_plugin_t
```

The key methods where the BV Plugin interacts with MCSAT are:
- `explain_conflict`: Explains why a set of constraints is unsatisfiable
- `explain_propagation`: Explains why a variable must take a certain value
- `propagate`: Identifies variables whose values are forced by current assignments
- `decide_default`: Makes decisions when no other plugin can

Sources: [src/mcsat/bv/bv_explainer.c:196-238](), [src/mcsat/bv/bv_explainer.c:241-284]()

### Preprocessing

Before being processed by the BV Plugin, bitvector terms go through a preprocessing step:

```mermaid
flowchart TD
    INPUT["Input Formula"] --> PREPROC["Preprocessor"]
    PREPROC --> REWRITE["Rewrite Complex Operations"]
    REWRITE --> PURIFY["Purify Terms"]
    PURIFY --> SOLVE["Solve Equations"]
    SOLVE --> OUTPUT["Processed Formula"]
```

The preprocessing:
1. Rewrites complex operations (like signed division) into simpler ones
2. Purifies terms by introducing variables for subterms
3. Identifies and solves equations

This preprocessing makes the formulas more amenable to the MCSAT approach and the BV Plugin's explanation mechanisms.

Sources: [src/mcsat/preprocessor.c:363-866]()

## Conclusion

The MCSAT Bitvector Plugin provides specialized reasoning for bitvector constraints within the MCSAT framework. Its multi-layered explainer system allows it to handle a wide range of bitvector operations efficiently, from simple equalities to complex arithmetic. The plugin's ability to explain conflicts and propagate values is essential to the MCSAT solving approach, enabling effective solving of formulas involving bitvectors.

---

# Page: MCSAT Non-linear Arithmetic Plugin

# MCSAT Non-linear Arithmetic Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mcsat/bool/bool_plugin.c](src/mcsat/bool/bool_plugin.c)
- [src/mcsat/bv/bv_plugin.c](src/mcsat/bv/bv_plugin.c)
- [src/mcsat/ite/ite_plugin.c](src/mcsat/ite/ite_plugin.c)
- [src/mcsat/nra/feasible_set_db.c](src/mcsat/nra/feasible_set_db.c)
- [src/mcsat/nra/feasible_set_db.h](src/mcsat/nra/feasible_set_db.h)
- [src/mcsat/nra/nra_plugin.c](src/mcsat/nra/nra_plugin.c)
- [src/mcsat/nra/nra_plugin_explain.c](src/mcsat/nra/nra_plugin_explain.c)
- [src/mcsat/nra/nra_plugin_explain.h](src/mcsat/nra/nra_plugin_explain.h)
- [src/mcsat/nra/nra_plugin_internal.c](src/mcsat/nra/nra_plugin_internal.c)
- [src/mcsat/nra/nra_plugin_internal.h](src/mcsat/nra/nra_plugin_internal.h)
- [src/mcsat/plugin.h](src/mcsat/plugin.h)
- [src/mcsat/solver.c](src/mcsat/solver.c)
- [tests/regress/mcsat/nra/incremental/Problem14_prop_000.c.10.smt2](tests/regress/mcsat/nra/incremental/Problem14_prop_000.c.10.smt2)
- [tests/regress/mcsat/nra/incremental/Problem14_prop_000.c.10.smt2.gold](tests/regress/mcsat/nra/incremental/Problem14_prop_000.c.10.smt2.gold)
- [tests/regress/mcsat/nra/incremental/Problem14_prop_000.c.10.smt2.options](tests/regress/mcsat/nra/incremental/Problem14_prop_000.c.10.smt2.options)

</details>



The Non-linear Arithmetic (NRA) Plugin is a key component of Yices2's MCSAT (Model-Constructing SATisfiability) solver that handles non-linear real and integer arithmetic. This plugin provides decision procedures, constraint propagation, and conflict explanation capabilities for polynomial constraints, allowing Yices to solve problems involving complex arithmetic expressions like polynomial equalities and inequalities. For information about the overall MCSAT architecture, see [MCSAT Architecture](#4.1), and for information about the general MCSAT plugin framework, see [MCSAT Plugin Framework](#4.2).

## Overview and Architecture

The NRA plugin implements the MCSAT plugin interface, providing specialized handling for non-linear arithmetic constraints. It leverages LibPoly (a library for polynomial manipulations) to perform crucial operations such as polynomial factorization, root isolation, and feasible set computation.

```mermaid
graph TD
    subgraph "MCSAT Solver"
        Trail["MCSAT Trail"]
        VarDB["Variable Database"]
        Plugins["Plugin System"]
    end
    
    subgraph "NRA Plugin"
        NRAPlugin["nra_plugin_t"]
        ConstraintDB["Polynomial Constraint DB"]
        FeasibleSetDB["Feasible Set DB"]
        LPData["LP Data Connection"]
    end
    
    subgraph "External Libraries"
        LibPoly["LibPoly"]
    end
    
    Trail -- "Variable assignments" --> NRAPlugin
    VarDB -- "Variable management" --> NRAPlugin
    Plugins -- "Plugin integration" --> NRAPlugin
    
    NRAPlugin -- "Manages" --> ConstraintDB
    NRAPlugin -- "Maintains" --> FeasibleSetDB
    NRAPlugin -- "Uses" --> LPData
    
    LPData -- "Polynomial operations" --> LibPoly
    
    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class Trail,VarDB,Plugins,NRAPlugin,ConstraintDB,FeasibleSetDB,LPData,LibPoly component;
```

Sources: [src/mcsat/nra/nra_plugin.c:37-113](), [src/mcsat/solver.c:832-835]()

### Core Components

The NRA plugin consists of several key components:

1. **Polynomial Constraint Database**: Stores and manages polynomial constraints in a format that enables efficient evaluation and feasible set computation.

2. **Feasible Set Database**: Maintains the feasible sets for variables based on the constraints in which they participate. A feasible set represents the possible values a variable can take while satisfying all relevant constraints.

3. **LP Data Connection**: Provides the interface between Yices terms and LibPoly's polynomial representation.

4. **Watch List Manager**: Tracks which variables are involved in which constraints and notifies the plugin when relevant variables are assigned values.

5. **Explanation Mechanism**: Generates explanations for conflicts and propagations using polynomial projection techniques.

```mermaid
classDiagram
    class nra_plugin_t {
        +plugin_interface
        +plugin_context_t* ctx
        +watch_list_manager_t wlm
        +constraint_unit_info_t unit_info
        +variable_t conflict_variable
        +variable_t conflict_variable_int
        +poly_constraint_db_t* constraint_db
        +feasible_set_db_t* feasible_set_db
        +lp_data_t lp_data
    }
    
    class feasible_set_db_t {
        +Update feasible sets
        +Track conflicts
        +Support backtracking
    }
    
    class poly_constraint_db_t {
        +Store polynomial constraints
        +Evaluate constraints
        +Compute feasible sets
    }
    
    class lp_data_t {
        +Connect to LibPoly
        +Convert terms to polynomials
        +Maintain variable mapping
    }
    
    class watch_list_manager_t {
        +Track variable dependencies
        +Notify on variable assignments
    }
    
    nra_plugin_t --> feasible_set_db_t: uses
    nra_plugin_t --> poly_constraint_db_t: uses
    nra_plugin_t --> lp_data_t: uses
    nra_plugin_t --> watch_list_manager_t: uses
```

Sources: [src/mcsat/nra/nra_plugin_internal.h:34-114](), [src/mcsat/nra/nra_plugin.c:79-149]()

## Constraint Processing and Variable Management

When the NRA plugin receives a new term notification, it first determines if the term represents a constraint (like `x^2 + y - 3 ≥ 0`) or a simple term (like a variable or constant). Constraints are registered with the polynomial constraint database and added to the watch lists for their variables.

### Term Registration Process

When a new term is registered, the plugin:

1. Extracts all variables from the term
2. Registers these variables with LibPoly
3. Creates watch lists to monitor when these variables are assigned
4. Registers the term with the constraint database if it's a constraint
5. Processes the constraint if all its variables are already assigned

```mermaid
flowchart TD
    Start["New Term Notification"] --> Analyze["Analyze Term"]
    Analyze --> IsConstraint{"Is a constraint?"}
    
    IsConstraint -- "Yes" --> ExtractVars["Extract Variables"]
    IsConstraint -- "No" --> HandleSimple["Handle Simple Term\n(Variable/Constant)"]
    
    ExtractVars --> RegisterLP["Register with LibPoly"]
    RegisterLP --> CreateWatches["Create Variable Watches"]
    CreateWatches --> AddToConstraintDB["Add to Constraint DB"]
    AddToConstraintDB --> CheckAssigned{"All vars assigned?"}
    
    CheckAssigned -- "Yes" --> EvaluateConstraint["Evaluate Constraint"]
    CheckAssigned -- "No" --> SetUnitStatus["Set Unit Status"]
    
    HandleSimple --> RegisterVariable["Register Variable"]
    RegisterVariable --> Done
    
    EvaluateConstraint --> Done
    SetUnitStatus --> Done
    
    Done["End Processing"]
```

Sources: [src/mcsat/nra/nra_plugin.c:366-568]()

### Constraint Types

The plugin handles several types of arithmetic terms and constraints:

| Term Type | Description | Handling |
|-----------|-------------|----------|
| `ARITH_EQ_ATOM` | Equality constraint (e.g., p = 0) | Registers polynomial p with constraint DB |
| `ARITH_GE_ATOM` | Inequality constraint (e.g., p ≥ 0) | Registers polynomial p with constraint DB |
| `ARITH_BINEQ_ATOM` | Binary equality (e.g., p = q) | Registers both sides with constraint DB |
| `ARITH_ROOT_ATOM` | Root constraint (e.g., x is kth root of p) | Special handling using LibPoly root isolation |
| `ARITH_POLY` | Polynomial term | Extracts all variables and monomials |
| `POWER_PRODUCT` | Product of variables with exponents | Extracts variables and their degrees |

Sources: [src/mcsat/nra/nra_plugin.c:391-482](), [src/mcsat/nra/nra_plugin_internal.c:18-110]()

## Feasible Set Computation and Propagation

The NRA plugin maintains feasible sets for each arithmetic variable. A feasible set represents the possible values that a variable can take while satisfying all constraints involving that variable.

### Feasible Set Database

The feasible set database maintains a backtrackable data structure that tracks:

1. The current feasible set for each variable
2. The history of feasible set updates for backtracking
3. The reasons (constraints) for each update

When a constraint becomes unit (all variables except one are assigned), the plugin computes the feasible set for the unassigned variable and updates its current feasible set in the database.

```mermaid
graph TD
    subgraph "Feasible Set Management"
        FS1["Compute Constraint's\nFeasible Set"]
        FS2["Update Variable's\nFeasible Set"]
        FS3["Check Consistency"]
        FS4["Process Result"]
    end
    
    ConstraintUnit["Unit Constraint\nDetected"] --> FS1
    FS1 --> FS2
    FS2 --> FS3
    FS3 -- "Consistent" --> PropagateValue["Propagate Value\n(if singleton)"]
    FS3 -- "Inconsistent" --> ReportConflict["Report Conflict"]
    
    PropagateValue --> UpdateTrail["Update Trail"]
    ReportConflict --> ExplainConflict["Generate Conflict\nExplanation"]
    
    FS3 -- "Integer variable\nno integer solutions" --> ReportIntConflict["Report Integer Conflict"]
```

Sources: [src/mcsat/nra/nra_plugin.c:735-769](), [src/mcsat/nra/feasible_set_db.c:212-311]()

### Propagation Mechanism

When a constraint becomes unit in a variable x, the plugin:

1. Computes the feasible set for x based on the constraint and current assignments
2. Intersects this with x's current feasible set
3. If the result is a singleton set, propagates the single value
4. If the result is empty, reports a conflict
5. For integer variables, checks if the feasible set contains any integer points

```mermaid
flowchart TD
    Unit["Unit Constraint\nDetected"] --> Compute["Compute Feasible Set"]
    Compute --> Intersect["Intersect with Current\nFeasible Set"]
    Intersect --> Check{"Check Result"}
    
    Check -- "Empty Set" --> Conflict["Report Conflict"]
    Check -- "Singleton" --> Propagate["Propagate Value"]
    Check -- "Non-singleton" --> Hint["Hint Value\n(for decisions)"]
    
    Check -- "Integer Variable" --> IntCheck{"Contains\nInteger?"}
    IntCheck -- "No" --> IntConflict["Report Integer Conflict"]
    IntCheck -- "Yes" --> Continue["Continue"]
```

Sources: [src/mcsat/nra/nra_plugin.c:735-792]()

## Decision Making

When asked to make a decision for a variable, the NRA plugin:

1. Retrieves the current feasible set for the variable
2. Picks a value from this feasible set (using various heuristics)
3. For integer variables, ensures the chosen value is an integer
4. Assigns this value to the variable via the trail token

The plugin employs different strategies for selecting values, including:
- Choosing rational points when possible
- Using algebraic values only when necessary
- For integers, choosing integer values within the feasible set

Sources: [src/mcsat/nra/nra_plugin.c:1055-1121](), [src/mcsat/nra/feasible_set_db.c:669-700]()

## Conflict Explanation

When a conflict occurs (empty feasible set), the NRA plugin must provide an explanation in the form of a lemma that can be learned by the solver.

### Explanation Process

The explanation process involves:

1. Identifying the conflicting constraints
2. Using projection techniques to isolate the source of the conflict
3. Constructing a cell description for the current assignment
4. Generating a lemma that captures the conflict

```mermaid
flowchart TD
    Start["Conflict Detected"] --> GetReasons["Get Conflict Reasons"]
    GetReasons --> ConstructProjection["Construct Projection Map"]
    ConstructProjection --> ProcessVars["Process Variables"]
    ProcessVars --> ConstructCell["Construct Cell Description"]
    ConstructCell --> GenerateLemma["Generate Conflict Lemma"]
    GenerateLemma --> Return["Return Explanation"]
```

Sources: [src/mcsat/nra/nra_plugin_explain.c:452-563]()

### Projection Techniques

The NRA plugin uses advanced projection techniques from computational real algebraic geometry:

1. **Polynomial Factorization**: Breaks down polynomials into irreducible factors
2. **Root Isolation**: Identifies the roots of polynomials that separate regions
3. **Cylindrical Algebraic Decomposition (CAD)**: Decomposes space into sign-invariant regions

These techniques allow the plugin to generate precise conflict explanations that can be learned by the solver to avoid similar conflicts in the future.

Sources: [src/mcsat/nra/nra_plugin_explain.c:126-347]()

## Integration with MCSAT

The NRA plugin integrates with the MCSAT solver through the plugin interface, which includes methods for:

- Term notification (`new_term_notify`)
- Propagation (`propagate`)
- Decision making (`decide`)
- Conflict generation (`get_conflict`)
- Explanation of propagation (`explain_propagation`)
- Evaluation explanation (`explain_evaluation`)

This interface allows the MCSAT solver to delegate theory-specific reasoning to the NRA plugin while maintaining the overall search process.

Sources: [src/mcsat/plugin.h:166-323](), [src/mcsat/solver.c:832-835]()

## Performance Considerations

The NRA plugin employs several optimizations to improve performance:

1. **Caching**: Feasible sets, evaluation results, and algebraic computations are cached to avoid recomputation
2. **Lazy Evaluation**: Constraints are only evaluated when necessary
3. **Heuristic Value Selection**: Strategic selection of values for decisions to guide search efficiently
4. **Model-based GCD**: Uses the current model to simplify polynomial GCD computations
5. **Incremental Cell Construction**: Builds cells incrementally to avoid unnecessary computation

These optimizations are crucial because non-linear arithmetic decision procedures have high computational complexity.

Sources: [src/mcsat/nra/nra_plugin.c:264-333](), [src/mcsat/nra/nra_plugin_explain.c:462-469]()

## Conclusion

The MCSAT Non-linear Arithmetic Plugin is a sophisticated component of the Yices2 SMT solver that enables it to handle complex non-linear arithmetic constraints. By leveraging advanced techniques from computational algebra and maintaining feasible sets for variables, the plugin provides efficient decision procedures, propagation, and conflict explanation for non-linear arithmetic theories. This capability is essential for applications in formal verification, program analysis, and automated theorem proving that involve non-linear constraints.

---

# Page: Theory Solvers

# Theory Solvers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [Makefile.build](Makefile.build)
- [configure.ac](configure.ac)
- [make.include.in](make.include.in)
- [src/Makefile](src/Makefile)
- [src/api/yices_api.c](src/api/yices_api.c)
- [src/api/yices_api_lock_free.h](src/api/yices_api_lock_free.h)
- [src/api/yices_error.c](src/api/yices_error.c)
- [src/context/context.c](src/context/context.c)
- [src/context/context.h](src/context/context.h)
- [src/context/context_simplifier.c](src/context/context_simplifier.c)
- [src/context/context_simplifier.h](src/context/context_simplifier.h)
- [src/context/context_solver.c](src/context/context_solver.c)
- [src/context/context_types.h](src/context/context_types.h)
- [src/context/context_utils.c](src/context/context_utils.c)
- [src/context/context_utils.h](src/context/context_utils.h)
- [src/include/yices.h](src/include/yices.h)
- [src/include/yices_limits.h](src/include/yices_limits.h)
- [src/include/yices_types.h](src/include/yices_types.h)
- [src/solvers/cdcl/smt_core.c](src/solvers/cdcl/smt_core.c)
- [src/solvers/cdcl/smt_core.h](src/solvers/cdcl/smt_core.h)
- [src/solvers/cdcl/smt_core_printer.c](src/solvers/cdcl/smt_core_printer.c)
- [src/terms/bit_term_conversion.c](src/terms/bit_term_conversion.c)
- [src/terms/bvarith64_buffer_terms.c](src/terms/bvarith64_buffer_terms.c)
- [src/terms/bvarith_buffer_terms.c](src/terms/bvarith_buffer_terms.c)
- [src/terms/bvfactor_buffers.c](src/terms/bvfactor_buffers.c)
- [src/terms/bvfactor_buffers.h](src/terms/bvfactor_buffers.h)
- [src/terms/bvlogic_buffers.c](src/terms/bvlogic_buffers.c)
- [src/terms/bvpoly_buffers.c](src/terms/bvpoly_buffers.c)
- [src/terms/bvpoly_buffers.h](src/terms/bvpoly_buffers.h)
- [src/terms/elim_subst.c](src/terms/elim_subst.c)
- [src/terms/elim_subst.h](src/terms/elim_subst.h)
- [src/terms/full_subst.c](src/terms/full_subst.c)
- [src/terms/power_products.c](src/terms/power_products.c)
- [src/terms/power_products.h](src/terms/power_products.h)
- [src/terms/rba_buffer_terms.c](src/terms/rba_buffer_terms.c)
- [src/terms/term_manager.c](src/terms/term_manager.c)
- [src/terms/term_manager.h](src/terms/term_manager.h)
- [src/terms/term_utils.c](src/terms/term_utils.c)
- [src/terms/term_utils.h](src/terms/term_utils.h)
- [tests/regress/mcsat/nra/assumptions/issue296.smt2](tests/regress/mcsat/nra/assumptions/issue296.smt2)
- [tests/regress/mcsat/nra/assumptions/issue296.smt2.gold](tests/regress/mcsat/nra/assumptions/issue296.smt2.gold)
- [utils/gmp_version](utils/gmp_version)
- [utils/lib_name](utils/lib_name)
- [utils/yices_version](utils/yices_version)

</details>



This page provides an overview of the theory solvers in Yices2, explaining their architecture, purpose, and how they integrate with the core CDCL SAT solver. Theory solvers are specialized modules that handle constraints expressed in specific logical theories, such as linear arithmetic, bit-vectors, or uninterpreted functions.

In the DPLL(T) architecture used by Yices, the "T" stands for Theory, and these theory solvers are responsible for checking the satisfiability of formulas in their respective theories when the CDCL SAT solver assigns truth values to theory atoms.

For information about the MCSAT-based approach for complex theories like non-linear arithmetic, see [MCSAT Solver](#4).

## Theory Solver Architecture

Yices implements a traditional DPLL(T) architecture where a CDCL SAT solver core is coupled with various theory solvers. This architecture follows the Nelson-Oppen approach for combining theories, with the E-graph solver playing a central role in equality sharing.

### Theory Solver Framework

```mermaid
graph TD
    Core["CDCL SAT Core"]
    Core <--> TheorySolvers["Theory Solvers Framework"]
    TheorySolvers <--> Egraph["E-graph Solver"]
    TheorySolvers <--> Simplex["Simplex Solver"]
    TheorySolvers <--> BVSolver["BitVector Solver"]
    TheorySolvers <--> FunSolver["Function Solver"]
    TheorySolvers <--> FloydWarshall["Floyd-Warshall Solvers"]
    
    Egraph <--> Simplex
    Egraph <--> BVSolver
    Egraph <--> FunSolver
    
    subgraph "Interface"
        CoreInterface["- Propagation\n- Conflict Explanation\n- Backtracking\n- Final Check"]
    end
    
    TheorySolvers --- CoreInterface
    
    class Core,TheorySolvers,CoreInterface primary;
    class Egraph,Simplex,BVSolver,FunSolver,FloydWarshall secondary;
```

Sources:
- [src/solvers/cdcl/smt_core.h:23-47]()
- [src/context/context.c:60-75]()
- [src/context/context.h:33-45]()

### Term Internalization Process

The internalization process converts high-level Yices terms to the internal representations used by theory solvers:

```mermaid
flowchart LR
    Term["User-level Term"] --> Context["Context"]
    Context --> InternTable["Internalization Table"]
    InternTable --> Classifier["Term Classifier"]
    
    Classifier -->|"Boolean"| Literal["Literals\n(SMT Core)"]
    Classifier -->|"Arithmetic"| ArithVar["Arithmetic Variables\n(Simplex Solver)"]
    Classifier -->|"BitVector"| BVVar["BitVector Variables\n(BV Solver)"]
    Classifier -->|"UF/Tuple/Function"| ETerm["E-terms\n(E-graph Solver)"]
    
    subgraph "Theory-Specific Representation"
        Literal
        ArithVar
        BVVar
        ETerm
    end
```

The context contains methods for internalizing terms to each theory solver:
- `internalize_to_eterm`: For E-graph terms (equality, UF, tuples, functions)
- `internalize_to_literal`: For boolean terms
- `internalize_to_arith`: For integer/real terms
- `internalize_to_bv`: For bit-vector terms

Sources:
- [src/context/context.c:71-74]()
- [src/context/context.c:83-220]()
- [src/context/context_utils.h:226-235]()

## Core Theory Solvers

Yices implements several specialized theory solvers to handle different logical theories:

### E-graph Solver (Egraph)

The E-graph solver is responsible for reasoning about equality and uninterpreted functions. It plays a central role in the theory combination framework by handling shared equalities between theories.

Key features:
- Maintains equivalence classes of terms
- Implements congruence closure
- Provides explanations for derived equalities
- Handles disequality constraints
- Serves as the communication hub between different theory solvers

Sources:
- [src/solvers/egraph/egraph.c]()
- [src/solvers/egraph/egraph_explanations.c]()
- [src/solvers/egraph/theory_explanations.c]()

### Simplex Solver (Linear Arithmetic)

The Simplex solver handles linear arithmetic constraints over real and integer variables. It implements a variant of the Simplex algorithm specialized for SMT solving.

Key features:
- Supports both real and integer arithmetic
- Handles linear equations and inequalities
- Provides integer solutions through Gomory cuts
- Implements specialized algorithms for bounds propagation
- Generates conflict explanations for unsatisfiable constraints

Sources:
- [src/solvers/simplex/simplex.c]()
- [src/solvers/simplex/gomory_cuts.c]()
- [src/solvers/simplex/integrality_constraints.c]()

### Floyd-Warshall Solvers (Difference Logic)

Yices includes specialized solvers for difference logic constraints of the form x - y ≤ c, implemented using the Floyd-Warshall algorithm:

- **IDL Solver**: For Integer Difference Logic (x - y ≤ c where x, y are integers)
- **RDL Solver**: For Real Difference Logic (x - y ≤ c where x, y are reals)

These solvers are more efficient than the general Simplex solver for problems that only involve difference constraints.

Sources:
- [src/solvers/floyd_warshall/idl_floyd_warshall.c]()
- [src/solvers/floyd_warshall/rdl_floyd_warshall.c]()

### BitVector Solver

The BitVector solver handles constraints over fixed-width bit-vectors. It supports a wide range of bit-vector operations including arithmetic, logical, and comparison operations.

Key components:
- **Bit-blaster**: Converts bit-vector operations to boolean constraints
- **BV Polynomial Compiler**: Handles arithmetic operations efficiently
- **BV DAG Representation**: Internal representation of bit-vector terms
- **BV Atom Table**: Manages bit-vector atoms for the SMT core

Sources:
- [src/solvers/bv/bit_blaster.c]()
- [src/solvers/bv/bvpoly_compiler.c]()
- [src/solvers/bv/bvpoly_dag.c]()
- [src/solvers/bv/bvsolver.c]()

### Function/Array Solver

The Function solver handles constraints involving arrays and uninterpreted functions. It implements the theory of arrays with extensionality and supports high-order reasoning.

Key features:
- Array reads and writes
- Function application
- Function extensionality
- Array extensionality
- Lambda terms

Sources:
- [src/solvers/funs/fun_solver.c]()
- [src/solvers/funs/stratification.c]()

## Theory Solver Interfaces

The theory solvers in Yices implement a standard interface to interact with the SMT core. This interface is defined through a set of function pointers in the SMT core data structure.

### Theory Interface Functions

| Function | Purpose |
|----------|---------|
| `assert_lit` | Assert a literal to the theory solver |
| `increase_decision_level` | Notify the theory solver that the decision level has increased |
| `push` | Push a backtracking point |
| `pop` | Backtrack to a previous state |
| `propagate` | Perform theory propagation |
| `final_check` | Perform a full consistency check when all variables are assigned |
| `explain_literal` | Explain why a literal was propagated |
| `explain_conflict` | Provide an explanation for a conflict |
| `get_model` | Build a model if the constraints are satisfiable |

Sources:
- [src/solvers/cdcl/smt_core.h:399-416]()
- [src/context/context.c:4067-4106]()

### Theory Propagation and Conflict Handling

When a theory solver detects that a constraint must be satisfied or that the current partial assignment leads to a conflict:

1. For propagation: The theory solver notifies the SMT core about a propagated literal
2. For conflicts: The theory solver provides an explanation (in the form of a clause)
3. The SMT core uses these explanations for conflict-driven clause learning

```mermaid
sequenceDiagram
    participant Core as CDCL Core
    participant Theory as Theory Solver
    
    Core->>Theory: assert_lit(l)
    Theory->>Theory: Process constraint
    
    alt Propagation
        Theory->>Core: theory_propagate(l')
        Core->>Theory: explain_literal(l')
        Theory->>Core: Returns explanation clause
    else Conflict
        Theory->>Core: theory_conflict()
        Core->>Theory: explain_conflict()
        Theory->>Core: Returns conflict clause
    end
    
    Core->>Core: Conflict analysis & backtracking
```

Sources:
- [src/solvers/cdcl/smt_core.c:3950-4020]()
- [src/context/context_solver.c:117-133]()

## Theory Combination

Yices implements the Nelson-Oppen approach for combining theory solvers, with the E-graph solver playing a central role in managing equality sharing between theories.

### Theory Communication Architecture

```mermaid
graph TD
    Core["CDCL SAT Core"]
    Core <--> Egraph["E-graph Solver"]
    
    Egraph <--> Simplex["Simplex Solver"]
    Egraph <--> BVSolver["BitVector Solver"]
    Egraph <--> FunSolver["Function Solver"]
    
    subgraph "Equality Sharing"
        Egraph -->|"x = y"| Simplex
        Egraph -->|"a = b"| BVSolver
        Simplex -->|"v1 = v2"| Egraph
        BVSolver -->|"bv1 = bv2"| Egraph
    end
    
    class Core,Egraph primary;
    class Simplex,BVSolver,FunSolver secondary;
```

In this architecture:
1. Each theory solver reasons about constraints in its theory
2. When a theory solver derives an equality between variables, it notifies the E-graph
3. The E-graph shares relevant equalities with other theory solvers
4. This process continues until a fixed point is reached or a conflict is detected

Sources:
- [src/solvers/egraph/egraph.c]()
- [src/solvers/egraph/theory_explanations.c]()
- [src/context/context.c:3066-3098]()

### Theory Combination Workflow

The theory combination process follows these steps:

1. The SMT core assigns truth values to theory atoms
2. Each theory solver processes its constraints
3. Theory-specific reasoning produces equalities or conflicts
4. The E-graph propagates derived equalities to other theories
5. If a conflict is detected, an explanation is generated and returned to the core
6. If no conflict is found and all variables are assigned, the problem is satisfiable

Sources:
- [src/context/context_solver.c:390-433]()
- [src/solvers/cdcl/smt_core.c:4570-4620]()

## Implementation Structure

Yices organizes its theory solvers in a modular way, with each solver implemented in its own directory under `src/solvers/`:

| Directory | Theory Solver |
|-----------|---------------|
| `solvers/egraph/` | E-graph solver for equality and uninterpreted functions |
| `solvers/simplex/` | Simplex solver for linear arithmetic |
| `solvers/bv/` | BitVector solver |
| `solvers/funs/` | Function/array solver |
| `solvers/floyd_warshall/` | Floyd-Warshall solvers for difference logic |
| `solvers/quant/` | Quantifier solver |

The SMT core in `solvers/cdcl/` coordinates these theory solvers during the search process.

Sources:
- [src/Makefile:87-93]()
- [Makefile.build:89-93]()

## Theory Solver Initialization and Configuration

The context initializes and configures theory solvers based on the context architecture, which specifies which theory solvers are needed:

```mermaid
flowchart TD
    Config["Context Configuration"] --> Context["Context Initialization"]
    Context --> DetectArchitecture["Detect Required Architecture"]
    DetectArchitecture --> InitSolvers["Initialize Theory Solvers"]
    
    InitSolvers -->|"If needed"| InitEgraph["Initialize E-graph"]
    InitSolvers -->|"If needed"| InitSimplex["Initialize Simplex"]
    InitSolvers -->|"If needed"| InitBV["Initialize BV Solver"]
    InitSolvers -->|"If needed"| InitFuns["Initialize Function Solver"]
    
    InitEgraph --> SetupTheoryCombo["Setup Theory Combination"]
```

The context configuration determines which theory solvers are created based on the logical theories used in the formulas being solved.

Sources:
- [src/context/context.c:3550-3620]()
- [src/context/context.h:37-45]()
- [src/api/context_config.c]()

---

# Page: Egraph (UF Theory)

# Egraph (UF Theory)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/solvers/egraph/egraph.c](src/solvers/egraph/egraph.c)
- [src/solvers/egraph/egraph.h](src/solvers/egraph/egraph.h)
- [src/solvers/egraph/egraph_base_types.h](src/solvers/egraph/egraph_base_types.h)
- [src/solvers/egraph/egraph_types.h](src/solvers/egraph/egraph_types.h)
- [src/solvers/simplex/diophantine_systems.c](src/solvers/simplex/diophantine_systems.c)
- [src/solvers/simplex/diophantine_systems.h](src/solvers/simplex/diophantine_systems.h)
- [src/solvers/simplex/dsolver_printer.c](src/solvers/simplex/dsolver_printer.c)
- [src/solvers/simplex/gomory_cuts.c](src/solvers/simplex/gomory_cuts.c)
- [src/solvers/simplex/gomory_cuts.h](src/solvers/simplex/gomory_cuts.h)
- [src/solvers/simplex/simplex.c](src/solvers/simplex/simplex.c)
- [src/solvers/simplex/simplex.h](src/solvers/simplex/simplex.h)
- [src/solvers/simplex/simplex_types.h](src/solvers/simplex/simplex_types.h)
- [tests/regress/mantis/0019.smt2](tests/regress/mantis/0019.smt2)
- [tests/regress/mantis/0019.smt2.gold](tests/regress/mantis/0019.smt2.gold)

</details>



## Introduction

The Egraph (Equivalence graph) is the component of Yices2 that implements the theory of uninterpreted functions with equality (UF theory). It manages term equality relationships, performs congruence closure, and handles core equality reasoning that serves as a foundation for other theories in the solver.

This page covers the internal structure and operation of the Egraph module, its data structures, and how it handles equality and uninterpreted functions. For information about how theory solvers integrate with the Egraph, see [Theory Solvers](#5).

Sources: [src/solvers/egraph/egraph.h:20-21](), [src/solvers/egraph/egraph.c:19-21]()

## Architecture Overview

The Egraph serves as the central equality reasoning engine in Yices2, connecting the SAT core with various theory solvers. It maintains a congruence closure data structure that efficiently tracks equality relationships between terms.

```mermaid
graph TD
    SAT["CDCL SAT Solver"] <--> EG["Egraph/UF Solver"]
    EG <--> Simp["Simplex Solver\n(Arithmetic)"]
    EG <--> BV["BitVector Solver"]
    EG <--> Func["Function/Array Solver"]
    
    EG -->|"manages"| Terms["Term Table"]
    EG --> |"maintains"| Classes["Equivalence Classes"]
    EG --> |"tracks"| Congr["Congruence Closure"]
    EG --> |"manages"| Atoms["Egraph Atoms"]
    
    Classes --> |"represented by"| ClassTable["Class Table"]
    Terms --> |"stored in"| TermTable["Term Table"]
    
    subgraph "Egraph Internal Structure"
        Terms
        Classes
        Congr
        Atoms
    end
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [src/solvers/egraph/egraph.h:30-102](), [src/solvers/egraph/egraph_types.h:20-145]()

## Core Data Structures

The Egraph is built around several key data structures that work together to efficiently represent terms, track equivalence classes, and manage congruence closure.

### Data Structure Overview

```mermaid
classDiagram
    class egraph_t {
        terms: eterm_table_t
        classes: class_table_t
        stack: egraph_stack_t
        undo: undo_stack_t
        distinct: distinct_table_t
        ltags: ltag_table_t
        atom_store: objstore_t
        composites: hash_table_t
        types: type_table_t*
        core: smt_core_t*
    }
    
    class eterm_table_t {
        body: composite_t**
        label: elabel_t*
        next: occ_t*
        edge: int32_t*
        thvar: thvar_t*
        mark: bitvector_t
        real_type: type_t*
        size: uint32_t
        nterms: uint32_t
    }
    
    class class_table_t {
        root: occ_t*
        dmask: uint32_t*
        parents: use_vector_t*
        etype: unsigned char*
        thvar: thvar_t*
        size: uint32_t
        nclasses: uint32_t
    }
    
    egraph_t --> eterm_table_t
    egraph_t --> class_table_t
```

Sources: [src/solvers/egraph/egraph_types.h:500-635](), [src/solvers/egraph/egraph_types.h:64-139](), [src/solvers/egraph/egraph_types.h:186-215]()

### Terms and Occurrences

A **term** (`eterm_t`) is a 32-bit signed integer that represents a node in the E-graph. Terms can be constants, variables, or composite expressions.

An **occurrence** (`occ_t`) represents a term with a polarity bit, which is particularly important for boolean terms (positive polarity means the term itself, negative polarity means its negation).

```mermaid
graph LR
    Term["eterm_t (Term)"] --> |"is either"| Constant["Constant"]
    Term --> |"is either"| Variable["Variable"]
    Term --> |"is either"| Composite["Composite Term"]
    
    Composite --> |"can be"| Apply["Apply: f(t1,...,tn)"]
    Composite --> |"can be"| Update["Update: f[i]=v"]
    Composite --> |"can be"| Tuple["Tuple: (t1,...,tn)"]
    Composite --> |"can be"| Eq["Equality: t1=t2"]
    Composite --> |"can be"| Distinct["Distinct: distinct(t1,...tn)"]
    Composite --> |"can be"| ITE["If-then-else"]
    Composite --> |"can be"| Or["Or: t1 ∨ t2 ∨...∨ tn"]
    Composite --> |"can be"| Lambda["Lambda: λx.t"]
    
    Occ["occ_t (Occurrence)"] --> |"consists of"| TermPart["Term Part\n(31 bits)"]
    Occ --> |"consists of"| Polarity["Polarity Bit\n(1 bit)"]
```

Sources: [src/solvers/egraph/egraph_base_types.h:37-109](), [src/solvers/egraph/egraph_types.h:176-195]()

## Equivalence Classes

The Egraph maintains equivalence classes of terms that are known to be equal. Each class has a unique representative term.

### Class Structure

- Each class is identified by a `class_t` index
- Classes have a **root term** that serves as the class representative
- A **label** (`elabel_t`) consists of a class ID plus a polarity bit
- Boolean terms have complementary classes (one for the term, one for its negation)

```mermaid
graph TD
    Class["Equivalence Class"] --> |"has"| Root["Root Term\n(Class Representative)"]
    Class --> |"tracks"| Members["Member Terms"]
    Class --> |"maintains"| Parents["Parent Vector\n(Terms using this class)"]
    Class --> |"has"| Type["Type\n(Boolean/Non-Boolean)"]
    Class --> |"optionally has"| TheoryVar["Theory Variable"]
    
    Members --> |"form"| CircularList["Circular List\nvia next[] pointers"]
    
    Boolean["Boolean Class"] --> |"has"| Complement["Complementary Class\n(Opposite Polarity)"]
```

Sources: [src/solvers/egraph/egraph.c:64-190](), [src/solvers/egraph/egraph_types.h:114-145]()

### Term Labels

Each term `t` is associated with a label that indicates its equivalence class. For boolean terms, the label also encodes polarity information.

| Term Type | Label Meaning |
|-----------|---------------|
| Non-Boolean | Simple equivalence class ID |
| Boolean | Class ID + polarity bit |

Sources: [src/solvers/egraph/egraph_base_types.h:113-162]()

## Congruence Closure

The Egraph implements congruence closure to efficiently determine which terms should be equal based on the properties of equality and function congruence. The core principle is: if `f` is a function and `a = b`, then `f(a) = f(b)`.

### Congruence Closure Process

```mermaid
flowchart TD
    Start["New Equality: a = b"] --> |"merge classes"| Merge["Merge Equivalence Classes"]
    Merge --> |"triggers"| PropCheck["Check for Congruent Terms"]
    PropCheck --> Congruent{"Are there\ncongruent terms?"}
    Congruent --> |"Yes"| NewEq["Create New Equality"]
    Congruent --> |"No"| Done["Done"]
    NewEq --> |"loop back"| Merge
    
    subgraph "Example"
        Ex1["a = b asserted"]
        Ex2["We have terms f(a) and f(b)"]
        Ex3["Infer f(a) = f(b)"]
    end
```

Sources: [src/solvers/egraph/egraph.c:660-1090]()

### Implementation Details

The congruence closure algorithm is implemented through several key mechanisms:

1. **Parent Lists**: Each equivalence class maintains a list of composite terms that contain terms from that class. When classes are merged, these parent lists are used to find potentially congruent terms.

2. **Equality Propagation Queue**: When new equalities are discovered through congruence, they are added to a propagation queue for processing.

3. **Backtracking Support**: The algorithm supports backtracking through an undo stack that records merge operations.

Sources: [src/solvers/egraph/egraph.c:558-659](), [src/solvers/egraph/egraph_types.h:558-670]()

## Interaction with Theory Solvers

The Egraph serves as a central hub that coordinates equality reasoning between different theory solvers.

### Theory Propagation Flow

```mermaid
sequenceDiagram
    participant Core as "SAT Core"
    participant EG as "Egraph"
    participant Simplex as "Simplex Solver"
    participant BV as "Bitvector Solver"
    
    Core->>EG: Assert atom (a = b)
    EG->>EG: Merge classes, perform congruence closure
    EG->>Simplex: Propagate equality (a = b)
    EG->>BV: Propagate equality (a = b)
    Simplex-->>EG: Propagate theory-specific equality
    BV-->>EG: Propagate theory-specific equality
    EG->>Core: Propagate implied boolean equalities
```

Sources: [src/solvers/egraph/egraph.h:527-599](), [src/solvers/simplex/simplex.h:531-579]()

### Interface Functions

The Egraph provides several interface functions for theory solvers to interact with it:

1. **Equality Propagation**: Theory solvers can propagate equalities to the Egraph
2. **Disequality Propagation**: Theory solvers can assert disequalities
3. **Model Reconciliation**: Before a model is returned, theory solvers can check for consistency with their own models

Sources: [src/solvers/egraph/egraph.h:527-599](), [src/solvers/simplex/simplex.h:545-579]()

## Term Representation and Creation

The Egraph provides several functions for creating and manipulating terms.

### Term Types

| Term Type | Description |
|-----------|-------------|
| Constants | Immutable values (e.g., true, 42) |
| Variables | Named placeholders |
| Apply | Function application: f(t₁, ..., tₙ) |
| Update | Array/function update: f[i] = v |
| Tuple | Tuples: (t₁, ..., tₙ) |
| Equality | Equality between terms: t₁ = t₂ |
| ITE | If-then-else: ite(c, t, e) |
| Distinct | Distinct constraint: distinct(t₁, ..., tₙ) |
| Or | Boolean disjunction: t₁ ∨ ... ∨ tₙ |
| Lambda | Lambda abstraction: λx.t |

Sources: [src/solvers/egraph/egraph.h:152-246](), [src/solvers/egraph/egraph_types.h:176-195]()

### Term Creation Process

```mermaid
flowchart TD
    Start["Request to create term"] --> Check{"Term exists?"}
    Check --> |"Yes"| ReturnExisting["Return existing term"]
    Check --> |"No"| Create["Create new term"]
    Create --> HashCons["Hash-consing\n(Check for identical terms)"]
    HashCons --> Activate["Activate term\n(Add to congruence closure)"]
    Activate --> AddTheoryVar{"Theory solver\nneeded?"}
    AddTheoryVar --> |"Yes"| CreateTheoryVar["Create theory variable"]
    AddTheoryVar --> |"No"| Skip["Skip"]
    CreateTheoryVar --> ReturnNew["Return new term"]
    Skip --> ReturnNew
```

Sources: [src/solvers/egraph/egraph.c:1134-1175](), [src/solvers/egraph/egraph.h:152-246]()

## Boolean Reasoning and Atoms

The Egraph handles boolean terms differently from other terms, as they need to integrate with the SAT solver.

### Egraph Atoms

An Egraph atom is a pairing between a boolean term in the Egraph and a boolean variable in the SAT solver. The Egraph maintains circular lists of atoms for boolean terms in the same equivalence class, allowing it to propagate implied equalities to the SAT solver.

```mermaid
graph LR
    EgraphTerm["Boolean Term\nin Egraph"] <--> |"linked by\natom object"| SATVar["Boolean Variable\nin SAT Solver"]
    
    EgraphTerm1["t1: a=b"] --> |"same\nclass"| AtomList[("Circular Atom List")]
    EgraphTerm2["t2: c=d"] --> |"same\nclass"| AtomList
    EgraphTerm3["t3: p∧q"] --> |"same\nclass"| AtomList
    
    AtomList --> |"enables"| Propagation["Propagate Implied\nEqualities to SAT Solver"]
```

Sources: [src/solvers/egraph/egraph.c:997-1117](), [src/solvers/egraph/egraph_types.h:147-162]()

### Handling Disequalities

The Egraph implements an efficient mechanism for handling disequalities (`a ≠ b`), which are represented internally as negated equalities.

For "distinct" constraints (`distinct(t₁, ..., tₙ)`), which assert that all terms are pairwise different, the Egraph uses special tracking through the `distinct_table_t` structure.

Sources: [src/solvers/egraph/egraph.c:347-359](), [src/solvers/egraph/egraph_types.h:349-359]()

## Advanced Features

### Push/Pop Support

The Egraph supports push/pop operations that allow the solver to save and restore states when exploring different branches of the search space. This is implemented using the trail stack and undo mechanism.

Sources: [src/solvers/egraph/egraph_types.h:876-955](), [src/solvers/egraph/egraph.c:827-893]()

### Lambda Terms

The Egraph supports lambda terms (λx.t) through a special tag system. Each lambda term is associated with a tag that identifies its domain types, stored in the lambda tag table.

Sources: [src/solvers/egraph/egraph.c:361-551](), [src/solvers/egraph/egraph_types.h:362-408]()

### Model Construction

When a satisfiable result is found, the Egraph plays a key role in model construction by:

1. Assigning consistent values to terms in the same equivalence class
2. Ensuring that the model respects functional consistency (if f(a) = v in the model, then f(b) = v whenever a = b)
3. Coordinating with theory solvers to build theory-specific parts of the model

Sources: [src/solvers/egraph/egraph_types.h:1345-1469](), [src/solvers/egraph/egraph.c:930-996]()

## Performance Considerations

The Egraph implementation includes several optimizations to ensure efficient equality reasoning:

1. **Hash Consing**: Ensures that structurally identical terms are represented only once
2. **Efficient Union-Find**: Uses path compression and union by rank for equivalence class operations
3. **Parent List Management**: Carefully manages parent lists to avoid redundant congruence checks
4. **Explanation Generation**: Lazily generates explanations for derived equalities

Sources: [src/solvers/egraph/egraph.c:1134-1240](), [src/solvers/egraph/egraph.c:1934-2076]()

## Integration with Simplex Solver

The Egraph has special integration with the Simplex solver (arithmetic theory) that allows efficient propagation of equalities and disequalities between the two solvers.

### Equality Propagation to Simplex

When the Egraph discovers that two terms are equal, and those terms have arithmetic theory variables attached, it propagates this information to the Simplex solver.

```mermaid
sequenceDiagram
    participant EG as "Egraph"
    participant Simp as "Simplex Solver"
    
    EG->>EG: Discover a = b
    EG->>EG: Check if a, b have theory variables
    EG->>Simp: Call simplex_assert_var_eq(x1, x2, edge)
    Simp->>Simp: Record equality constraint
    Simp->>Simp: Update bounds on variables
    Simp-->>EG: May later propagate derived equalities
```

Sources: [src/solvers/simplex/simplex.h:545-547](), [src/solvers/egraph/egraph.h:527-544]()

### Offset Equality Propagation

The Simplex solver can detect and propagate offset equalities of the form `x = y + c` back to the Egraph, which enhances equality reasoning for arithmetic terms.

Sources: [src/solvers/simplex/simplex.c:1358-1417]()

## Conclusion

The Egraph serves as a critical component in the Yices2 SMT solver, providing efficient equality reasoning and uninterpreted function handling. Its integration with other theory solvers creates a powerful framework for solving complex logical formulas across multiple theories.

The congruence closure algorithm at the heart of the Egraph ensures that all logical consequences of equality assertions are efficiently derived, while the carefully designed data structures and algorithms enable high performance even for large and complex formulas.

---

# Page: Simplex (Linear Arithmetic)

# Simplex (Linear Arithmetic)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/solvers/egraph/egraph.c](src/solvers/egraph/egraph.c)
- [src/solvers/egraph/egraph.h](src/solvers/egraph/egraph.h)
- [src/solvers/egraph/egraph_base_types.h](src/solvers/egraph/egraph_base_types.h)
- [src/solvers/egraph/egraph_types.h](src/solvers/egraph/egraph_types.h)
- [src/solvers/simplex/diophantine_systems.c](src/solvers/simplex/diophantine_systems.c)
- [src/solvers/simplex/diophantine_systems.h](src/solvers/simplex/diophantine_systems.h)
- [src/solvers/simplex/dsolver_printer.c](src/solvers/simplex/dsolver_printer.c)
- [src/solvers/simplex/gomory_cuts.c](src/solvers/simplex/gomory_cuts.c)
- [src/solvers/simplex/gomory_cuts.h](src/solvers/simplex/gomory_cuts.h)
- [src/solvers/simplex/simplex.c](src/solvers/simplex/simplex.c)
- [src/solvers/simplex/simplex.h](src/solvers/simplex/simplex.h)
- [src/solvers/simplex/simplex_types.h](src/solvers/simplex/simplex_types.h)
- [tests/regress/mantis/0019.smt2](tests/regress/mantis/0019.smt2)
- [tests/regress/mantis/0019.smt2.gold](tests/regress/mantis/0019.smt2.gold)

</details>



The Simplex module in Yices is a theory solver that handles linear arithmetic constraints. It efficiently processes constraints over rational and integer variables, detecting inconsistencies and propagating implied bounds. This document explains the architecture, algorithms, and implementation details of the Simplex solver in Yices2.

For information about other theory solvers, see [Egraph (UF Theory)](#5.1) and [Bitvector Solver](#5.3).

## Architecture Overview

The Simplex solver is a key component in Yices' theory solver framework. It handles constraints of the form `ax + by + ... ≤ c` or `ax + by + ... = c` where `a`, `b`, and `c` are rational constants.

```mermaid
flowchart TD
    subgraph "External Interface"
        API["Yices API"]
        SMT2["SMT-LIB 2.0 Frontend"]
    end

    subgraph "Core System"
        Context["Context Manager"]
        Core["CDCL SAT Solver"]
    end

    subgraph "Theory Solvers"
        Simplex["Simplex Solver"]
        Egraph["E-graph/UF Solver"]
        BVSolver["BitVector Solver"]
    end

    API --> Context
    SMT2 --> Context
    Context --> Core
    Core <--> Simplex
    Core <--> Egraph
    Core <--> BVSolver
    Simplex <--> Egraph
```

The Simplex solver maintains:
1. A tableau of linear equalities
2. Variable assignments satisfying these equalities
3. Upper and lower bounds on variables
4. Mechanisms for theory propagation and conflict explanation

Sources: [src/solvers/simplex/simplex.c:19-49](). [src/solvers/simplex/simplex_types.h:19-126]().

## Internal Structure

The Simplex solver is built around several key data structures that work together to process linear arithmetic constraints.

```mermaid
flowchart TD
    subgraph "Simplex Solver"
        VTBL["Variable Table\n(arith_vartable_t)"]
        MATRIX["Matrix/Tableau"]
        BSTACK["Bound Stack\n(arith_bstack_t)"]
        ASTACK["Assertion Stack\n(arith_astack_t)"]
        ATOMS["Atom Table\n(arith_atomtable_t)"]
        EQPROP["Equality Propagator\n(eq_propagator_t)"]
    end

    BSTACK <--> VTBL
    ASTACK --> ATOMS
    ATOMS <--> VTBL
    MATRIX <--> VTBL
    EQPROP <--> VTBL
    VTBL <--> MATRIX
```

### Main Components

1. **Variable Table** (`arith_vartable_t`): Maps variables to their values, definitions, and attached constraints.
2. **Matrix/Tableau**: Represents the system of linear equalities.
3. **Bound Stack** (`arith_bstack_t`): Stores all bounds on variables with their explanations.
4. **Assertion Stack** (`arith_astack_t`): Stores assertions from the core SAT solver.
5. **Atom Table** (`arith_atomtable_t`): Maps boolean variables to arithmetic constraints.
6. **Equality Propagator** (optional): Handles equality propagation to the E-graph.

Sources: [src/solvers/simplex/simplex_types.h:130-170](). [src/solvers/simplex/simplex.c:173-290]().

## Key Data Structures

### Bound Stack

The bound stack (`arith_bstack_t`) tracks all bounds on variables:

```c
typedef struct arith_bstack_s {
  xrational_t *bound;    // Array of bounds (extended rationals)
  thvar_t *var;          // Variables to which the bounds apply
  arith_expl_t *expl;    // Explanation for each bound
  int32_t *pre;          // Previous bound index (for backtracking)
  uint8_t *tag;          // Type information (lower/upper bound, explanation type)
  
  uint32_t top;          // Top of stack
  uint32_t prop_ptr;     // Theory propagation pointer
  uint32_t fix_ptr;      // Assignment update pointer
  uint32_t size;         // Size of arrays
} arith_bstack_t;
```

Each constraint on the stack is either a lower bound (`x ≥ l`) or an upper bound (`x ≤ u`), with an associated explanation (axiom, assertion, or derived).

Sources: [src/solvers/simplex/simplex_types.h:196-216](). [src/solvers/simplex/simplex.c:172-208]().

### Assertion Stack

The assertion stack (`arith_astack_t`) stores assertions from the SAT solver:

```c
typedef struct arith_astack_s {
  uint32_t size;         // Size of the stack
  uint32_t top;          // Top of the stack
  uint32_t prop_ptr;     // Propagation pointer
  int32_t *data;         // Assertion data
} arith_astack_t;
```

Each assertion encodes a literal from the SAT solver, corresponding to an arithmetic atom (e.g., `x ≤ 5`).

Sources: [src/solvers/simplex/simplex_types.h:329-336](). [src/solvers/simplex/simplex.c:314-376]().

## Simplex Algorithm Implementation

The Simplex solver operates in several phases:

```mermaid
flowchart TD
    Start["Start Search"] --> ProcessAssertions["Process Assertions"]
    ProcessAssertions --> UpdateAssignments["Update Assignments"]
    UpdateAssignments --> CheckFeasible["Check Feasibility\n(make_feasible)"]
    CheckFeasible -->|"Conflict"| GenerateConflict["Generate Conflict Explanation"]
    CheckFeasible -->|"Feasible"| TheoryProp["Theory Propagation"]
    TheoryProp --> PropagateLiterals["Propagate Implied Literals"]
    
    CheckFeasible -.->|"Integer Variables"| IntCheck["Integer Feasibility Check"]
    IntCheck -.->|"Not Integer Feasible"| BranchBound["Branch & Bound"]
    IntCheck -.->|"Not Integer Feasible"| GomoryCuts["Gomory Cuts"]
    IntCheck -.->|"Not Integer Feasible"| DiophCheck["Diophantine Check"]
```

### Processing Assertions and Bounds

When an assertion is received:
1. The bound is checked against existing bounds
2. If contradictory, a conflict is generated
3. If not redundant, the bound is added to the bound stack
4. The variable assignment is updated accordingly

Sources: [src/solvers/simplex/simplex.c:972-1037](). [src/solvers/simplex/simplex.c:1267-1417]().

### Feasibility Check

The core simplex algorithm makes the assignment satisfy all bounds:

1. Finding a basic variable outside its bounds
2. Selecting a non-basic variable to pivot with
3. Updating the tableau and assignment
4. Repeating until all variables are within bounds or a conflict is found

Sources: [src/solvers/simplex/simplex.c:6585-6747]().

### Theory Propagation

The simplex solver can derive new bounds from the current state:
1. For each variable with a bound, new bounds on other variables may be implied
2. These implied bounds are added to the bound stack
3. Corresponding literals are propagated to the SAT solver

Sources: [src/solvers/simplex/simplex.c:8268-8387]().

## Integer Arithmetic

For constraints over integer variables, the simplex solver uses additional techniques:

### Branch and Bound

For a non-integer solution:
1. Find a variable `x` with a non-integer value `v`
2. Create a case split by asserting either `x ≤ ⌊v⌋` or `x ≥ ⌈v⌉`
3. The solver then explores both branches

Sources: [src/solvers/simplex/simplex.c:14490-14650]().

### Gomory Cuts

When a non-integer solution is found:
1. Create a cut from the tableau row of a basic variable with a fractional value
2. The cut is a new constraint that excludes the current non-integer solution
3. Add this constraint to the system

This accelerates the search for integer solutions by eliminating regions containing non-integer points.

```c
// Example of Gomory cut creation
bool make_gomory_cut(gomory_vector_t *v, poly_buffer_t *buffer) {
  gomory_add_bounds(v);  // Compute bounds
  
  // Get fractional and extended parts
  f = &v->fraction;     // f is fractional part of sum
  e = &v->ext;          // e is 1 - f
  
  // Process variables and create the cut
  for (i=0; i<n; i++) {
    // Calculate coefficients...
    poly_buffer_add_monomial(buffer, v->var[i], c_i);
  }
  
  poly_buffer_sub_one(buffer);  // Final adjustment
  return true;
}
```

Sources: [src/solvers/simplex/gomory_cuts.c:143-250](). [src/solvers/simplex/gomory_cuts.h:19-65]().

### Diophantine Equation Solver

For systems of linear equations with integer variables:
1. The Diophantine solver checks if the system has integer solutions
2. If not, it provides an explanation of unsatisfiability
3. If yes, it provides a general solution

The Diophantine solver uses Rosser's algorithm to find a basis for the solution space.

Sources: [src/solvers/simplex/diophantine_systems.c:19-23](). [src/solvers/simplex/diophantine_systems.c:651-757]().

## Integration with Yices

### SAT Solver Integration

The simplex solver interacts with the SAT solver through:
1. **Assertion**: When the SAT solver assigns a boolean variable, the corresponding arithmetic constraint is asserted to the simplex solver
2. **Propagation**: When the simplex solver derives bounds, it may propagate implied literals back to the SAT solver
3. **Conflict**: When the simplex solver detects unsatisfiability, it reports a conflict with an explanation

Sources: [src/solvers/simplex/simplex.h:335-346](). [src/solvers/simplex/simplex.c:8768-8921]().

### E-graph Integration

The simplex solver can propagate equalities to the E-graph:
1. When two variables are detected to be equal
2. When disequalities are asserted
3. For reconciling models during final check

```mermaid
sequenceDiagram
    participant Core as "SAT Core"
    participant Simplex as "Simplex Solver"
    participant Egraph as "E-graph"
    
    Core->>Simplex: Assert atom(x ≤ 5)
    Core->>Simplex: Assert atom(x ≥ 5)
    Simplex->>Simplex: Derive x = 5
    Simplex->>Egraph: Propagate equality (x = 5)
    Egraph->>Simplex: Assert equality (y = z)
    Simplex->>Simplex: Process equality
    Simplex->>Core: Propagate implied literal
    Simplex->>Core: Report conflicts
```

Sources: [src/solvers/simplex/simplex.h:539-578](). [src/solvers/simplex/simplex.c:1131-1418]().

## Model Construction

When a satisfying assignment is found, the simplex solver contributes to the model by:
1. Providing rational values for all arithmetic variables
2. For integer variables, ensuring the values are integers
3. Adjusting values to make them simpler while preserving all constraints

```c
// Simplified model construction process
void simplex_build_model(simplex_solver_t *solver) {
  // 1. Collect all variable values
  // 2. For integer variables, ensure integer values
  // 3. Optionally adjust values for simplicity
  // 4. Store the model
}
```

Sources: [src/solvers/simplex/simplex.h:396-398](). [src/solvers/simplex/simplex.c:15050-15250]().

## Performance Features

The simplex solver includes several optimizations:
1. **Sparse tableau representation**: Efficient for large systems with many variables
2. **Variable elimination**: Removes redundant variables before solving
3. **Row simplification**: Reduces the complexity of tableau rows
4. **Specialized pivot selection**: Uses advanced heuristics for pivot selection
5. **Randomization**: Uses random decisions to avoid cycling

Sources: [src/solvers/simplex/simplex.c:9950-10150](). [src/solvers/simplex/simplex.c:117-140]().

## Statistics Tracking

The simplex solver tracks various statistics for performance analysis:
- Number of pivots performed
- Number of conflicts detected
- Number of theory propagations
- Number of Gomory cuts applied
- Number of branch and bound decisions

Sources: [src/solvers/simplex/simplex.h:419-524](). [src/solvers/simplex/simplex.c:604-646]().

## Conclusion

The Simplex solver in Yices is a sophisticated implementation of the simplex algorithm that efficiently handles linear arithmetic constraints over rational and integer variables. It integrates tightly with the SAT core and other theory solvers, providing fast detection of unsatisfiability and effective theory propagation.

---

# Page: Bitvector Solver

# Bitvector Solver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mcsat/bv/explain/arith.h](src/mcsat/bv/explain/arith.h)
- [src/solvers/bv/bit_blaster.c](src/solvers/bv/bit_blaster.c)
- [src/solvers/bv/bit_blaster.h](src/solvers/bv/bit_blaster.h)
- [src/solvers/bv/bvpoly_compiler.c](src/solvers/bv/bvpoly_compiler.c)
- [src/solvers/bv/bvpoly_compiler.h](src/solvers/bv/bvpoly_compiler.h)
- [src/solvers/bv/bvpoly_dag.c](src/solvers/bv/bvpoly_dag.c)
- [src/solvers/bv/bvpoly_dag.h](src/solvers/bv/bvpoly_dag.h)
- [src/solvers/bv/bvsolver.c](src/solvers/bv/bvsolver.c)
- [src/solvers/bv/bvsolver_printer.c](src/solvers/bv/bvsolver_printer.c)
- [src/solvers/bv/bvsolver_printer.h](src/solvers/bv/bvsolver_printer.h)
- [src/solvers/cdcl/gates_manager.c](src/solvers/cdcl/gates_manager.c)
- [src/solvers/cdcl/gates_manager.h](src/solvers/cdcl/gates_manager.h)
- [src/terms/bv_constants.h](src/terms/bv_constants.h)
- [tests/unit/test_bvarith_circuits.c](tests/unit/test_bvarith_circuits.c)
- [tests/unit/test_gate_manager.c](tests/unit/test_gate_manager.c)

</details>



The Bitvector Solver is a specialized theory solver within the Yices SMT system that efficiently handles constraints over fixed-width bit-vectors. It provides capabilities for representing, manipulating, and solving problems involving bit-vector arithmetic, bit-wise operations, and comparison operations. This component plays a crucial role in solving verification problems related to hardware design, software analysis, and security applications.

For information about other theory solvers like the Egraph or Simplex solver, see [Egraph (UF Theory)](#5.1) and [Simplex (Linear Arithmetic)](#5.2) respectively.

## Architecture Overview

The Bitvector Solver consists of several integrated components that work together to efficiently solve bit-vector constraints. The solver uses a multi-stage approach, combining symbolic representation, term compilation, and bit-blasting techniques.

```mermaid
flowchart TD
    subgraph "Bitvector Solver"
        BVSolver["BV Solver (bvsolver.c)"]
        VarTable["Variable Table"]
        AtomTable["Atom Table"]
        MergeTable["Merge Table"]
        Compiler["BV Compiler"]
        Dag["BV Poly DAG"]
        BitBlaster["Bit Blaster"]
    end
    
    Input["Input Constraints"] --> BVSolver
    BVSolver <--> VarTable
    BVSolver <--> AtomTable
    BVSolver <--> MergeTable
    BVSolver --> Compiler
    Compiler <--> Dag
    BVSolver --> BitBlaster
    
    BitBlaster --> SATCore["SAT Solver Core"]
    
    style BVSolver fill:#f9f9f9,stroke:#333,stroke-width:2px
    style SATCore fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Main Components of the Bitvector Solver:**

- **Variable Table**: Manages bit-vector variables of different types (constants, polynomials, etc.)
- **Atom Table**: Stores and manages atomic constraints (equalities, inequalities)
- **Merge Table**: Handles equality between bit-vector variables
- **BV Compiler**: Transforms complex bit-vector expressions into simpler forms
- **BV Poly DAG**: Provides a directed acyclic graph representation for bit-vector expressions
- **Bit Blaster**: Converts bit-vector operations to equivalent Boolean constraints

Sources: [src/solvers/bv/bvsolver.c:19-22](), [src/solvers/bv/bvpoly_dag.c:19-21](), [src/solvers/bv/bvpoly_compiler.c:19-23](), [src/solvers/bv/bit_blaster.c:19-21]()

## Variable and Term Representation

### Variable Types

The Bitvector Solver represents bit-vector terms using a specialized variable table structure. Each variable can have one of several types:

```mermaid
classDiagram
    class BVVariable {
        +tag: bvtag_t
        +bitsize: uint32_t
    }
    
    BVVariable <|-- BVVar
    BVVariable <|-- BVConst64
    BVVariable <|-- BVConst
    BVVariable <|-- BVPoly64
    BVVariable <|-- BVPoly
    BVVariable <|-- BVPProd
    BVVariable <|-- BVBitArray
    BVVariable <|-- BVITE
    BVVariable <|-- BVBinaryOp
    BVVariable <|-- BVUnaryOp
    
    class BVVar {
        "Basic variable"
    }
    class BVConst64 {
        "64-bit constant"
        +val64: uint64_t
    }
    class BVConst {
        "Large constant"
        +val: uint32_t*
    }
    class BVPoly64 {
        "64-bit polynomial"
        +poly: bvpoly64_t*
    }
    class BVPoly {
        "Large polynomial"
        +poly: bvpoly_t*
    }
    class BVPProd {
        "Power product"
        +pprod: pprod_t*
    }
    class BVBitArray {
        "Array of bits"
        +bits: literal_t*
    }
    class BVITE {
        "If-then-else"
        +cond: literal_t
        +left: thvar_t
        +right: thvar_t
    }
    class BVBinaryOp {
        "Binary operation"
        +op: thvar_t[2]
    }
    class BVUnaryOp {
        "Unary operation"
        +op: thvar_t[1]
    }
```

Binary operations include addition, subtraction, multiplication, division, remainder, shifts, and more. This flexible representation allows the solver to handle a wide range of bit-vector expressions.

Sources: [src/solvers/bv/bvsolver.c:624-668](), [src/solvers/bv/bv_vartable.h]()

### Atom Representation

Bit-vector constraints (atoms) are represented as relationships between two bit-vector terms:

```mermaid
flowchart LR
    subgraph "Bit-Vector Atom"
        Left["Left Term"] --- Relation{{"Relation Type"}} --- Right["Right Term"]
    end
    
    Relation -- "equals" --> EQ["BV_EQ (equality)"]
    Relation -- "unsigned ≥" --> GE["BV_GE (unsigned ≥)"]
    Relation -- "signed ≥" --> SGE["BV_SGE (signed ≥)"]
```

Each atom has a literal in the SAT solver that represents its truth value, allowing the solver to reason about bit-vector constraints as part of its search process.

Sources: [src/solvers/bv/bvsolver.c:220-240]()

## Compilation Process

The Bitvector Solver uses a compilation process to transform complex bit-vector expressions (like polynomials) into simpler, more manageable forms that can be bit-blasted efficiently.

```mermaid
flowchart LR
    Complex["Complex BV Expression\n(Polynomials, Power Products)"] --> DAG["DAG Representation"]
    DAG --> Elementary["Elementary BV Operations\n(add, mul, neg)"]
    Elementary --> BitBlast["Bit-Blasting"]
    BitBlast --> Boolean["Boolean Logic"]
    
    style Complex fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Boolean fill:#f9f9f9,stroke:#333,stroke-width:2px
```

### DAG Representation

Complex expressions are first converted to a directed acyclic graph (DAG) representation that enables sharing of common subexpressions and efficient compilation.

```mermaid
flowchart TD
    subgraph "BV Poly DAG"
        direction TB
        Node1["Leaf Node"] --> Node4["Sum Node"]
        Node2["Constant Node"] --> Node4
        Node3["Leaf Node"] --> Node5["Mono Node"]
        Node5 --> Node4
        Node6["Zero Node"]
        Node7["Offset Node"]
        Node8["Product Node"]
    end
    
    style Node1 fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Node2 fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Node3 fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Node4 fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Node5 fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Node6 fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Node7 fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Node8 fill:#f9f9f9,stroke:#333,stroke-width:2px
```

The DAG supports several node types:
- **Leaf Node**: Represents a bit-vector variable
- **Zero Node**: Represents the constant 0
- **Constant Node**: Represents a non-zero constant
- **Offset Node**: Represents a term (a₀ + n), where a₀ is a constant and n is another node
- **Mono Node**: Represents a term (a₀ × n), where a₀ is a constant and n is another node
- **Product Node**: Represents a product of nodes with exponents (n₁^d₁ × ... × nₖ^dₖ)
- **Sum Node**: Represents a sum of nodes (n₁ + ... + nₖ)
- **Alias Node**: A special node type used during compilation to map a node to another

Sources: [src/solvers/bv/bvpoly_dag.h:169-178](), [src/solvers/bv/bvpoly_dag.c:19-21]()

### Compilation to Elementary Operations

The compiler transforms the DAG representation into elementary bit-vector operations (addition, multiplication, and negation) that can be directly bit-blasted:

```mermaid
flowchart TD
    Identify["Identify Complex Expressions"] --> DAG["Convert to DAG"]
    DAG --> Simplify["Simplify and Optimize DAG"]
    Simplify --> Map["Map to Elementary Operations"]
    Map --> Elementary["Elementary BV Variables"]
    
    style Identify fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Elementary fill:#f9f9f9,stroke:#333,stroke-width:2px
```

The compilation process uses hash-consing to ensure that equivalent expressions share representation, reducing memory usage and improving performance.

Sources: [src/solvers/bv/bvpoly_compiler.c:119-191](), [src/solvers/bv/bvpoly_compiler.c:525-585]()

## Bit-Blasting Process

Bit-blasting is the process of converting bit-vector operations to equivalent Boolean logic. This allows the solver to leverage SAT solving technology for bit-vector constraints.

```mermaid
flowchart LR
    BVOp["Bit-Vector Operation"] --> Bits["Per-Bit Encoding"]
    Bits --> Gates["Boolean Gates"]
    Gates --> Clauses["CNF Clauses"]
    Clauses --> SAT["SAT Solver"]
    
    style BVOp fill:#f9f9f9,stroke:#333,stroke-width:2px
    style SAT fill:#f9f9f9,stroke:#333,stroke-width:2px
```

### Gate Encoding

The bit-blaster creates Boolean circuits for common bit-vector operations:

| Gate Type | Description | Implementation |
|-----------|-------------|----------------|
| XOR Gate | Exclusive OR operation | `bit_blaster_xor2_gate`, `bit_blaster_xor3_gate` |
| OR Gate | Logical OR operation | `bit_blaster_or2_gate`, `bit_blaster_or3_gate` |
| MUX Gate | Multiplexer (if-then-else) | `bit_blaster_mux` |
| Half Adder | Sum and carry for binary addition | `bit_blaster_half_adder` |
| Full Adder | Sum and carry with carry-in | `bit_blaster_full_adder` |
| Comparator | For unsigned/signed comparison | `bit_blaster_cmp` |

Each gate is encoded as a set of clauses that define its behavior, which are then added to the SAT solver.

Sources: [src/solvers/bv/bit_blaster.h:158-240](), [src/solvers/bv/bit_blaster.c:158-333]()

### Clause Simplification

The bit-blaster includes mechanisms to simplify the generated clauses:
- Removing subsumed clauses
- Resolution-based simplification
- Detecting and handling tautologies

These optimizations help reduce the size of the SAT problem and improve solving efficiency.

Sources: [src/solvers/bv/bit_blaster.c:303-386]()

## Solving Process

The overall solving process for bit-vector constraints follows these steps:

```mermaid
flowchart TD
    Input["Input BV Constraints"] --> Preprocess["Preprocessing\n(Variable Creation, Atom Internalization)"]
    Preprocess --> Compile["Compile Complex Expressions"]
    Compile --> Blast["Bit-Blast Operations"]
    Blast --> PropagateBasic["Propagate Basic Constraints"]
    PropagateBasic --> CDCL["CDCL SAT Solving"]
    CDCL --> PropagateTheory["Theory Propagation"]
    PropagateTheory --> Decision{"Decision:\nSAT/UNSAT"}
    Decision -- "SAT" --> Model["Construct BV Model"]
    Decision -- "UNSAT" --> Conflict["Return Conflict"]
    
    style Input fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Decision fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Model fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Conflict fill:#f9f9f9,stroke:#333,stroke-width:2px
```

### Key Solving Components

1. **Variable Management**: The solver maintains a sophisticated variable table that supports different bit-vector term types, from simple variables to complex polynomials.

2. **Constraint Propagation**: The solver implements interval-based reasoning to quickly detect unsatisfiable constraints and propagate bounds on bit-vector variables.

3. **Compilation**: Complex expressions (polynomials and power products) are compiled to simpler forms that can be efficiently bit-blasted.

4. **Bit-Blasting**: Bit-vector operations are converted to Boolean circuits represented as clauses in the SAT solver.

5. **SAT Solving**: The CDCL SAT solver searches for a satisfying assignment to the Boolean variables.

6. **Model Construction**: When a solution is found, the solver constructs a model that assigns values to bit-vector variables.

Sources: [src/solvers/bv/bvsolver.c:3559-3633](), [src/solvers/bv/bvsolver.c:1900-2000]()

## Optimizations and Special Handling

The Bitvector Solver incorporates several optimizations to improve performance:

### Pseudo-Literal Mapping

The solver uses a "pseudo-literal mapping" technique to efficiently represent the bits of bit-vector variables before they are fully bit-blasted, allowing for lazy bit-blasting.

```mermaid
flowchart LR
    BVVar["Bit-Vector Variable"] --> PseudoMap["Pseudo-Literal Array"]
    PseudoMap --> RemapTable["Remapping Table"]
    RemapTable --> ActualLits["Actual SAT Literals"]
    
    style BVVar fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ActualLits fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [src/solvers/bv/bvsolver.c:1047-1134](), [src/solvers/bv/bvsolver.c:1147-1188]()

### Polynomial Compilation Optimization

The polynomial compiler uses an efficient DAG representation that:
- Maximizes sharing of common subexpressions
- Applies algebraic simplifications
- Uses hash-consing to ensure unique representation of equivalent terms

Sources: [src/solvers/bv/bvpoly_compiler.c:704-772](), [src/solvers/bv/bvpoly_dag.c:423-465]()

### Bit-Blasting Efficiency

The bit-blaster includes several techniques to optimize the generated Boolean encodings:
- Gate reuse through hash-consing
- Clause simplification for common patterns
- Special handling for arithmetic operations

Sources: [src/solvers/bv/bit_blaster.c:111-127](), [src/solvers/bv/bit_blaster.c:255-286]()

## Integration with Other Components

The Bitvector Solver is designed to work closely with other components of the Yices SMT system:

```mermaid
flowchart TD
    BVSolver["Bitvector Solver"] <--> Core["SMT Core"]
    BVSolver <--> Egraph["Egraph Solver"]
    BVSolver <--> MCSAT["MCSAT Solver"]
    
    Core <--> API["Yices API"]
    Core <--> Frontend["SMT-LIB Frontend"]
    
    style BVSolver fill:#f9f9f9,stroke:#333,stroke-width:2px,stroke-dasharray: 5 5
    style API fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Frontend fill:#f9f9f9,stroke:#333,stroke-width:2px
```

### Interface with SMT Core

The Bitvector Solver integrates with the SMT Core through:
- Bit-blasting bit-vector operations to Boolean constraints
- Asserting these constraints to the core SAT solver
- Responding to theory propagation queries
- Constructing models when a solution is found

Sources: [src/solvers/bv/bvsolver.c:3559-3633]()

### Interface with Egraph

The Bitvector Solver can interact with the Egraph solver when:
- Handling equalities between bit-vector terms
- Dealing with uninterpreted functions applied to bit-vectors
- Processing mixed constraints involving bit-vectors and other theories

Sources: [src/solvers/bv/bvsolver.c:4100-4150]()

## Conclusion

The Bitvector Solver is a sophisticated component of Yices that efficiently handles bit-vector constraints through a combination of:
- Flexible term representation
- DAG-based compilation
- Efficient bit-blasting
- Optimization techniques

This architecture allows Yices to effectively solve complex problems involving bit-vectors, making it suitable for hardware verification, software analysis, and other applications requiring precise reasoning about fixed-width integer operations.

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [Makefile.build](Makefile.build)
- [configure.ac](configure.ac)
- [make.include.in](make.include.in)
- [src/Makefile](src/Makefile)
- [src/api/yices_api.c](src/api/yices_api.c)
- [src/api/yices_api_lock_free.h](src/api/yices_api_lock_free.h)
- [src/api/yices_error.c](src/api/yices_error.c)
- [src/context/context.h](src/context/context.h)
- [src/context/context_solver.c](src/context/context_solver.c)
- [src/exists_forall/ef_analyze.c](src/exists_forall/ef_analyze.c)
- [src/exists_forall/ef_analyze.h](src/exists_forall/ef_analyze.h)
- [src/exists_forall/ef_skolemize.c](src/exists_forall/ef_skolemize.c)
- [src/exists_forall/ef_skolemize.h](src/exists_forall/ef_skolemize.h)
- [src/exists_forall/ef_values.c](src/exists_forall/ef_values.c)
- [src/exists_forall/ef_values.h](src/exists_forall/ef_values.h)
- [src/exists_forall/efsolver.c](src/exists_forall/efsolver.c)
- [src/exists_forall/efsolver.h](src/exists_forall/efsolver.h)
- [src/include/yices.h](src/include/yices.h)
- [src/include/yices_types.h](src/include/yices_types.h)
- [src/solvers/cdcl/smt_core.c](src/solvers/cdcl/smt_core.c)
- [src/solvers/cdcl/smt_core.h](src/solvers/cdcl/smt_core.h)
- [src/solvers/cdcl/smt_core_printer.c](src/solvers/cdcl/smt_core_printer.c)
- [src/solvers/quant/ef_problem.c](src/solvers/quant/ef_problem.c)
- [src/solvers/quant/ef_problem.h](src/solvers/quant/ef_problem.h)
- [tests/regress/mcsat/nra/assumptions/issue296.smt2](tests/regress/mcsat/nra/assumptions/issue296.smt2)
- [tests/regress/mcsat/nra/assumptions/issue296.smt2.gold](tests/regress/mcsat/nra/assumptions/issue296.smt2.gold)
- [utils/gmp_version](utils/gmp_version)
- [utils/lib_name](utils/lib_name)
- [utils/yices_version](utils/yices_version)

</details>



This page provides an overview of Yices' advanced solving capabilities beyond its core SAT, SMT, and theory solver functionalities. The features documented here represent Yices' support for handling quantified formulas and more complex problem domains that go beyond standard SMT solving. For information about the core architecture and theory solvers, see [Core Architecture](#2) and [Theory Solvers](#5).

## Overview of Advanced Features

Yices supports several advanced features that extend its solving capabilities:

1. **Exists-Forall Solving** - For handling quantified formulas of the form ∃x∀y.φ(x,y)
2. **Quantifier Handling and E-matching** - For dealing with arbitrary quantified formulas
3. **Model-Based Quantifier Elimination** - For eliminating quantifiers using model-based techniques

These advanced features build on top of Yices' core architecture and theory solvers to handle more complex logical formulations.

Sources: [src/exists_forall/efsolver.h](), [src/exists_forall/ef_analyze.h](), [src/solvers/quant/quant_solver.c]()

## Exists-Forall Solver

The Exists-Forall (EF) solver handles formulas of the form ∃x∀y.φ(x,y), where the goal is to find values for the existential variables x such that the formula φ(x,y) holds for all possible values of the universal variables y. This type of formula appears in many applications, including synthesis problems, game solving, and verification.

### Architecture of the Exists-Forall Solver

```mermaid
graph TD
    Client["EF Client (ef_client_t)"] --> Analyzer["Formula Analyzer (ef_analyzer_t)"]
    Client --> Solver["EF Solver (ef_solver_t)"]
    
    Analyzer --> Problem["Problem Representation (ef_prob_t)"]
    Analyzer --> Skolemizer["Skolemizer (ef_skolemize_t)"]
    
    Problem --> EVars["Existential Variables"]
    Problem --> UVars["Universal Variables"]
    Problem --> Constraints["Constraints/Assertions"]
    
    Solver --> ExistsContext["Exists Context"]
    Solver --> ForallContext["Forall Context"]
    Solver --> ValueTable["Value Table (ef_table_t)"]
    
    ExistsContext --> CoreSolvers["Core SMT Solvers"]
    ForallContext --> CoreSolvers
    
    Solver --> Skolemizer
    
    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class Client,Analyzer,Solver,Problem,Skolemizer,ExistsContext,ForallContext,ValueTable component;
```

The EF solver operates through a Counter-Example Guided Inductive Synthesis (CEGIS) loop:

1. **Problem Analysis**: The `ef_analyzer_t` examines the formula to identify existential and universal variables
2. **Initial Candidate**: The solver proposes candidate values for existential variables
3. **Counter-Example Search**: It searches for counter-examples (values of universal variables) that falsify the formula
4. **Refinement**: If counter-examples are found, the solver refines the candidate solution
5. **Skolemization**: When appropriate, universal quantifiers are eliminated via skolemization

Sources: [src/exists_forall/efsolver.c:192-260](), [src/exists_forall/ef_client.c](), [src/exists_forall/ef_analyze.c:128-187]()

### EF Solver Workflow

```mermaid
sequenceDiagram
    participant User
    participant EFClient as "EF Client"
    participant EFSolver as "EF Solver"
    participant ExistsCtx as "Exists Context"
    participant ForallCtx as "Forall Context"
    
    User->>EFClient: exists_forall_api call
    EFClient->>EFSolver: init_ef_solver()
    
    loop CEGIS Loop
        EFSolver->>ExistsCtx: Solve for existentials
        ExistsCtx-->>EFSolver: Candidate solution
        
        EFSolver->>ForallCtx: Check universal validity
        ForallCtx-->>EFSolver: Counter-example or valid
        
        alt Counter-example found
            EFSolver->>EFSolver: Refine candidate
        else Valid solution
            EFSolver-->>EFClient: SAT + model
        end
    end
    
    alt No solution exists
        EFSolver-->>EFClient: UNSAT
    end
    
    EFClient-->>User: Result
```

The EF solver maintains two separate SMT contexts:
- **Exists Context**: For finding candidate solutions for existential variables
- **Forall Context**: For checking if the formula is valid for all values of universal variables

Sources: [src/exists_forall/efsolver.c:609-747](), [src/exists_forall/ef_client.c:268-357]()

## Quantifier Handling and E-matching

Yices supports handling of arbitrary quantified formulas through E-matching, a technique for quantifier instantiation based on pattern matching.

### E-matching Architecture

```mermaid
graph TD
    QSolver["Quantifier Solver (quant_solver_t)"] --> Patterns["Pattern Matcher"]
    QSolver --> EMatchCompiler["E-matching Compiler"]
    QSolver --> EMatchExecutor["E-matching Executor"]
    QSolver --> TermLearner["Term Learner"]
    QSolver --> CnstrLearner["Constraint Learner"]
    
    Patterns --> MatchInstr["Matching Instructions"]
    EMatchCompiler --> MatchInstr
    
    MatchInstr --> EMatchExecutor
    
    EMatchExecutor --> Instances["Quantifier Instances"]
    
    Instances --> TermLearner
    Instances --> CnstrLearner
    
    TermLearner --> CoreSolvers["Core SMT Solvers"]
    CnstrLearner --> CoreSolvers
    
    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class QSolver,Patterns,EMatchCompiler,EMatchExecutor,TermLearner,CnstrLearner,MatchInstr,Instances component;
```

The quantifier solving process involves:

1. **Pattern Selection**: Identifying terms or subterms as triggers for instantiation
2. **Instruction Compilation**: Converting patterns into matching instructions
3. **E-matching Execution**: Finding matches in the current context
4. **Instance Generation**: Creating ground instances of quantified formulas
5. **Learning**: Adding learned instances to the context

Sources: [src/solvers/quant/quant_ematching.c](), [src/solvers/quant/quant_solver.c](), [src/solvers/quant/ematch_compile.c]()

### Pattern-Based E-matching Process

```mermaid
flowchart LR
    subgraph "Input"
        QFormula["Quantified Formula"]
        Patterns["Pattern Selection"]
    end
    
    subgraph "Compilation"
        Instructions["Matching Instructions"]
    end
    
    subgraph "Execution"
        EGraph["E-graph Search"]
        Instances["Generated Instances"]
    end
    
    subgraph "Learning"
        TermLearn["Term Learning"]
        CnstrLearn["Constraint Learning"]
    end
    
    QFormula --> Patterns
    Patterns --> Instructions
    Instructions --> EGraph
    EGraph --> Instances
    Instances --> TermLearn
    Instances --> CnstrLearn
    TermLearn --> Results["Solver Results"]
    CnstrLearn --> Results
```

Yices implements E-matching with several optimizations:
- Efficient pattern selection to minimize the number of instances
- Incremental matching to avoid redundant work
- Instance prioritization based on relevance

Sources: [src/solvers/quant/ematch_execute.c](), [src/solvers/quant/term_learner.c](), [src/solvers/quant/cnstr_learner.c]()

## Model-Based Quantifier Elimination

Yices also supports model-based quantifier elimination, which eliminates quantifiers by constructing explicit models and projections.

### Model-Based Elimination Process

```mermaid
graph TD
    Model["Model Construction"] --> Implicant["Literal Collection/Implicant"]
    Implicant --> Projection["Model Projection"]
    Projection --> QElimination["Quantifier Elimination"]
    
    Model --> ArithProjection["Arithmetic Projection"]
    ArithProjection --> QElimination
    
    QElimination --> QFFormula["Quantifier-Free Formula"]
    
    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class Model,Implicant,Projection,QElimination,ArithProjection,QFFormula component;
```

The model-based approach works as follows:

1. **Model Construction**: Build a model for the quantifier-free body of the formula
2. **Implicant Extraction**: Extract literals from the model that imply the formula
3. **Projection**: Project the model to eliminate quantified variables
4. **Substitution**: Replace quantified variables with model values or functions

For arithmetic theories, Yices implements specialized projection techniques based on:
- Fourier-Motzkin elimination for linear real arithmetic
- Cooper's method for linear integer arithmetic
- Virtual substitution for non-linear arithmetic when available

Sources: [src/model/projection.c](), [src/model/literal_collector.c](), [src/model/arith_projection.c]()

## Integration with the Core Solver

The advanced features in Yices integrate with the core SAT/SMT solving infrastructure through various interfaces.

```mermaid
graph TD
    API["Yices API"] --> ContextMgr["Context Manager"]
    
    ContextMgr --> EFClient["EF Client"]
    ContextMgr --> QuantContext["Quantifier Context"]
    ContextMgr --> CoreContext["Core Context"]
    
    EFClient --> EFSolver["EF Solver"]
    QuantContext --> QuantSolver["Quantifier Solver"]
    
    EFSolver --> CoreSolvers["Core Solvers"]
    QuantSolver --> CoreSolvers
    CoreContext --> CoreSolvers
    
    CoreSolvers --> CDCL["CDCL SAT Solver"]
    CoreSolvers --> EGraph["E-graph"]
    CoreSolvers --> Simplex["Simplex"]
    CoreSolvers --> BVSolver["BV Solver"]
    
    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class API,ContextMgr,EFClient,QuantContext,CoreContext,EFSolver,QuantSolver,CoreSolvers,CDCL,EGraph,Simplex,BVSolver component;
```

The integration provides:
- A unified API for both quantified and quantifier-free problems
- Shared term and type management
- Common model representation
- Coordinated solving strategies

Sources: [src/api/yices_api.c:64-131](), [src/context/context_solver.c:357-743]()

## Usage and Configuration

Advanced features in Yices can be configured through parameters and options.

### Exists-Forall Solver Configuration

| Parameter | Description | Default |
|-----------|-------------|---------|
| `ef_gen_mode` | Generation mode for EF solver | `EF_GEN_BY_SUBST_OPTION` |
| `ef_max_samples` | Maximum number of samples to try | 0 (unlimited) |
| `ef_max_iters` | Maximum number of CEGIS iterations | 0 (unlimited) |
| `max_ematching` | Whether to use E-matching | `false` |

### Quantifier Solver Configuration

| Parameter | Description | Default |
|-----------|-------------|---------|
| `inst_threshold` | Instance threshold | 1000 |
| `max_inst_rounds` | Maximum number of instantiation rounds | 2 |
| `max_ematch_rounds` | Maximum number of E-matching rounds | 1 |
| `ematching_multipattern` | Whether to use multi-patterns | `true` |

Sources: [src/solvers/quant/quant_parameters.c](), [src/exists_forall/ef_parameters.c](), [src/context/context_solver.c:468-519]()

## Limitations and Considerations

When using Yices' advanced features, keep in mind the following limitations:

1. **Completeness**: Quantifier handling is generally incomplete (semi-decision procedure)
2. **Performance**: Quantified formulas can significantly increase solving time
3. **Pattern Selection**: E-matching performance depends heavily on good pattern selection
4. **Skolemization**: May introduce function symbols that complicate the problem

For optimal performance:
- Use the exists-forall solver for ∃∀ formulas rather than the general quantifier solver
- Provide explicit patterns for E-matching when possible
- Consider quantifier-free approximations when appropriate

Sources: [src/exists_forall/efsolver.c:192-228](), [src/solvers/quant/quant_solver.c]()

---

# Page: Exists-Forall Solver

# Exists-Forall Solver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/exists_forall/ef_analyze.c](src/exists_forall/ef_analyze.c)
- [src/exists_forall/ef_analyze.h](src/exists_forall/ef_analyze.h)
- [src/exists_forall/ef_skolemize.c](src/exists_forall/ef_skolemize.c)
- [src/exists_forall/ef_skolemize.h](src/exists_forall/ef_skolemize.h)
- [src/exists_forall/ef_values.c](src/exists_forall/ef_values.c)
- [src/exists_forall/ef_values.h](src/exists_forall/ef_values.h)
- [src/exists_forall/efsolver.c](src/exists_forall/efsolver.c)
- [src/exists_forall/efsolver.h](src/exists_forall/efsolver.h)
- [src/solvers/quant/ef_problem.c](src/solvers/quant/ef_problem.c)
- [src/solvers/quant/ef_problem.h](src/solvers/quant/ef_problem.h)

</details>



This document explains the Exists-Forall (EF) Solver, a specialized component of the Yices SMT solver that handles quantified formulas with alternating quantifiers of the form "∃x. ∀y. φ(x,y)". These formulas appear in applications such as program synthesis, controller synthesis, and verification of security properties.

## Overview

The Exists-Forall solver addresses problems of the form:

∃x₁...xₙ. ∀y₁...yₘ. φ(x₁...xₙ, y₁...yₘ)

More generally, it can handle formulas with multiple universal constraints:

∃x. A(x) ∧ (∀y₁. B₁(y₁) ⇒ C₁(x,y₁)) ∧ ... ∧ (∀yₖ. Bₖ(yₖ) ⇒ Cₖ(x,yₖ))

Where:
- x represents existential variables (the ones we seek values for)
- y₁...yₖ represent universal variables (which must work for all possible values)
- A(x) represents conditions on existential variables
- Bᵢ(yᵢ) represents assumptions on universal variables
- Cᵢ(x,yᵢ) represents guarantees relating existential and universal variables

The solver's goal is to find values for existential variables that satisfy all universal constraints.

## Architecture

### High-Level Components

```mermaid
graph TD
    User["User/Application"] --> EFSolver["Exists-Forall Solver (ef_solver_t)"]
    EFSolver --> EFProb["Problem Descriptor (ef_prob_t)"]
    EFSolver --> EFAnalyzer["Formula Analyzer (ef_analyzer_t)"]
    EFSolver --> ExistsCtx["Exists Context"]
    EFSolver --> ForallCtx["Forall Context"]
    EFSolver --> ValueTable["Value Table (ef_table_t)"]
    EFSolver --> Skolemizer["Skolemizer (ef_skolemize_t)"]
    
    EFProb --> EVars["Existential Variables"]
    EFProb --> UVars["Universal Variables"]
    EFProb --> Conditions["Conditions A(x)"]
    EFProb --> Constraints["Universal Constraints"]
    
    ExistsCtx --> CheckExists["Check SAT"]
    ExistsCtx --> ExistsModel["Exists Model"]
    
    ForallCtx --> CheckForall["Check Counterexample"]
    ForallCtx --> WitnessModel["Universal Witness"]
    
    WitnessModel --> Learning["Learning Module"]
    Learning --> ExistsCtx
```

Sources: [src/exists_forall/efsolver.h:197-244](), [src/solvers/quant/ef_problem.h:84-98](), [src/exists_forall/ef_analyze.h:99-117]()

### Core Components

1. **EF Solver (`ef_solver_t`)**: Orchestrates the solving process.
   
2. **Problem Descriptor (`ef_prob_t`)**: Stores the exists-forall problem specification:
   - Lists of existential and universal variables
   - Conditions on existential variables
   - Universal constraints, each with assumptions and guarantees

3. **Formula Analyzer (`ef_analyzer_t`)**: Processes input formulas and extracts their components:
   - Decomposes complex formulas into simpler EF forms
   - Identifies existential and universal variables
   - Extracts assumptions and guarantees from universal constraints

4. **Solver Contexts**:
   - **Exists Context**: Context for finding candidate models for existential variables
   - **Forall Context**: Context for checking if universal constraints are satisfied

5. **Value Table (`ef_table_t`)**: Manages term values and their representations during solving.

6. **Skolemizer (`ef_skolemize_t`)**: Handles skolemization for nested quantifiers.

Sources: [src/exists_forall/efsolver.c:192-245](), [src/solvers/quant/ef_problem.c:62-102]()

## Solving Process

The EF solver employs a Counter-Example Guided Abstraction Refinement (CEGAR) approach:

```mermaid
sequenceDiagram
    participant User
    participant EFSolver as "EF Solver"
    participant ExistsCtx as "Exists Context"
    participant ForallCtx as "Forall Context"
    participant Learning as "Learning Module"
    
    User->>EFSolver: Check formula ∃x.∀y.φ(x,y)
    EFSolver->>ExistsCtx: Initialize with conditions A(x)
    
    Note over EFSolver: Option: Pre-sample universal constraints
    
    loop Until solved or limit reached
        EFSolver->>ExistsCtx: Check satisfiability
        alt Exists context unsat
            ExistsCtx->>EFSolver: UNSAT (no solution)
            EFSolver->>User: Return UNSAT
        else Exists context sat
            ExistsCtx->>EFSolver: Return model M for x
            
            loop For each universal constraint i
                EFSolver->>ForallCtx: Assert B_i(y) ∧ ¬C_i(M,y)
                ForallCtx->>EFSolver: Check satisfiability
                
                alt Forall context sat
                    ForallCtx->>EFSolver: Return witness y
                    EFSolver->>Learning: Generate constraint from y
                    Learning->>ExistsCtx: Add learned constraint
                    Note over EFSolver, Learning: Break loop, try new model
                else Forall context unsat for all constraints
                    EFSolver->>User: Return SAT with model M
                end
            end
        end
    end
```

Sources: [src/exists_forall/efsolver.c:878-905](), [src/exists_forall/efsolver.c:658-671](), [src/exists_forall/efsolver.c:1196-1359]()

### Algorithm Steps

1. **Initialization**:
   - Process input formula to extract existential and universal components
   - Initialize exists context with conditions A(x)
   - Optionally perform pre-sampling (see below)

2. **Main Loop**:
   - Check if the exists context is satisfiable
   - If UNSAT, the problem has no solution
   - If SAT, obtain a candidate model M for existential variables

3. **Verification**:
   - For each universal constraint (∀yᵢ. Bᵢ(yᵢ) ⇒ Cᵢ(x,yᵢ))
   - Check if there exists a yᵢ where Bᵢ(yᵢ) ∧ ¬Cᵢ(M,yᵢ) is satisfiable
   - If such yᵢ exists, the model M is invalid (found a counterexample)

4. **Learning**:
   - For invalid models, learn from the counterexample yᵢ
   - Generate a constraint that eliminates M and possibly other invalid models
   - Add this constraint to the exists context and continue search

5. **Result**:
   - A model that passes all verification checks is a solution
   - If no such model exists, the problem is UNSAT

Sources: [src/exists_forall/efsolver.c:286-350](), [src/exists_forall/efsolver.c:437-485]()

### Pre-Sampling Optimization

To improve efficiency, the solver can perform pre-sampling before the main loop:

```mermaid
graph TD
    Start["Start EF Solving"] --> PreSample{"Pre-sampling enabled?"}
    PreSample -->|"Yes"| Sample["For each constraint i:
    Sample y where B_i(y) holds"]
    Sample --> Learn["Add C_i(x,y) to exists context
    for each sampled y"]
    Learn --> MainLoop["Begin main solving loop"]
    PreSample -->|"No"| MainLoop
```

- For each universal constraint, sample values y that satisfy the assumption B(y)
- For each sample y, add the constraint C(x,y) to the exists context
- This guides the search toward promising regions early on

Sources: [src/exists_forall/efsolver.c:764-859]()

## Learning Strategies

The EF solver implements three strategies for learning from counterexamples:

```mermaid
graph TD
    Counterexample["Counterexample y for model M"] --> Strategy{"Learning Strategy"}
    
    Strategy -->|"Option 1: No Generalization"| NoGen["Exclude exact model:
    (x₁ ≠ M₁) ∨ ... ∨ (xₙ ≠ Mₙ)"]
    
    Strategy -->|"Option 2: Substitution"| Subst["Generalize by substitution:
    C(x,y) with witness y fixed"]
    
    Strategy -->|"Option 3: Implicant + Projection"| Implicant["Compute implicant of B(y)∧¬C(M,y)
    Project out universal variables"]
    
    NoGen --> NewConstraint["Add constraint to Exists Context"]
    Subst --> NewConstraint
    Implicant --> NewConstraint
```

Sources: [src/exists_forall/efsolver.c:964-1094](), [src/exists_forall/efsolver.h:183-196]()

### 1. No Generalization

The simplest approach that excludes only the current model:
- For model M of existential variables, add (x₁ ≠ M₁) ∨ ... ∨ (xₙ ≠ Mₙ)
- Implementation in [src/exists_forall/efsolver.c:964-967]()

### 2. Generalization by Substitution

A more effective approach that generalizes from the counterexample:
- For witness y, add the constraint C(x,y) to exists context
- Eliminates any model that would fail with this particular y
- Implementation in [src/exists_forall/efsolver.c:974-986]()

### 3. Implicant and Projection

The most sophisticated approach:
1. Build a full model with existential and universal variables
2. Compute an implicant of B(y) ∧ ¬C(M,y) using the model
3. Project out universal variables from the implicant
4. Add negation of the result to the exists context
5. This often eliminates larger regions of the search space

Implementation in [src/exists_forall/efsolver.c:992-1094]()

## Value Management

The EF solver uses a value table (`ef_table_t`) to efficiently manage term values:

```mermaid
graph TD
    ValueTable["Value Table (ef_table_t)"] -->|"Maps"| ValToTerm["Value to Term Mapping"]
    ValueTable -->|"Maintains"| Generation["Generation Information"]
    ValueTable -->|"Stores"| Representatives["Value Representatives"]
    
    ValToTerm --> ModelConversion["Model Conversion"]
    Generation --> ConstraintGen["Domain Constraint Generation"]
    Representatives --> Substitution["Term Substitution"]
```

Key features:
- Maps between internal Yices values and term representations
- Tracks dependencies between values through generation information
- Identifies representative terms for values to simplify substitution
- Generates constraints for uninterpreted sorts and domains

Sources: [src/exists_forall/ef_values.c:48-62](), [src/exists_forall/ef_values.c:512-531](), [src/exists_forall/ef_values.c:691-798]()

## Skolemization

For handling nested quantifiers, the EF solver uses skolemization:

```mermaid
graph TB
    Input["Input: ∀x. ∃y. φ(x,y)"] --> Skolemize["Skolemize"]
    Skolemize --> Skolemized["Output: ∀x. φ(x, f(x))"]
    Skolemize --> SkolemFn["Create skolem function f"]
    
    Note["Note: Negating gives ∃x. ¬φ(x, f(x))
    which fits EF form"]
```

The skolemization process:
1. Identifies quantified subformulas
2. Creates fresh skolem functions or constants
3. Applies appropriate substitutions
4. Produces a formula in proper exists-forall form

The implementation allows nested quantifiers to be handled by introducing skolem functions that depend on the outer quantified variables.

Sources: [src/exists_forall/ef_skolemize.c:296-353](), [src/exists_forall/ef_skolemize.c:383-417]()

## Error Handling

The EF solver provides detailed error status information:

| Status Code | Description |
|-------------|-------------|
| `EF_STATUS_IDLE` | Solver not yet started |
| `EF_STATUS_SEARCHING` | Search in progress |
| `EF_STATUS_UNKNOWN` | Iteration limit reached |
| `EF_STATUS_SAT` | Satisfiable, solution found |
| `EF_STATUS_UNSAT` | Unsatisfiable, no solution exists |
| `EF_STATUS_INTERRUPTED` | Search was interrupted |
| `EF_STATUS_SUBST_ERROR` | Error during substitution |
| `EF_STATUS_TVAL_ERROR` | Error converting model to terms |
| `EF_STATUS_CHECK_ERROR` | Unexpected SAT solver status |
| `EF_STATUS_ASSERT_ERROR` | Error in formula assertion |
| `EF_STATUS_MDL_ERROR` | Error in model construction |
| `EF_STATUS_IMPLICANT_ERROR` | Error computing implicant |
| `EF_STATUS_PROJECTION_ERROR` | Error during projection |

These status codes provide diagnostic information when solving fails.

Sources: [src/exists_forall/efsolver.h:163-178](), [src/exists_forall/ef_analyze.h:124-132]()

## Integration with Yices

The EF solver is integrated with the main Yices system:

```mermaid
graph TD
    User["User/Application"] --> YicesAPI["Yices API"]
    YicesAPI --> Context["Context Manager"]
    Context --> EFClient["EF Client"]
    EFClient --> EFSolver["EF Solver"]
    EFSolver --> ExistsContext["Exists Context"]
    EFSolver --> ForallContext["Forall Context"]
    
    EFSolver --> EFAnalyzer["EF Analyzer"]
    EFSolver --> Result["Result (SAT/UNSAT + Model)"]
    Result --> User
```

Key integration points:
- Accepts formulas through Yices API or SMT-LIB frontend
- Uses standard Yices contexts for satisfiability checking
- Leverages Yices model representation for solutions
- Returns results in standard Yices format

The EF solver operates as a client of the main Yices context system rather than as a standalone solver, allowing it to leverage the full power of Yices for both existential and universal reasoning tasks.

Sources: [src/exists_forall/efsolver.c:192-245](), [src/exists_forall/efsolver.c:322-336]()

---

# Page: Quantifier Handling and E-matching

# Quantifier Handling and E-matching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/context/quant_context.c](src/context/quant_context.c)
- [src/solvers/quant/cnstr_learner.c](src/solvers/quant/cnstr_learner.c)
- [src/solvers/quant/cnstr_learner.h](src/solvers/quant/cnstr_learner.h)
- [src/solvers/quant/ematch_compile.c](src/solvers/quant/ematch_compile.c)
- [src/solvers/quant/ematch_compile.h](src/solvers/quant/ematch_compile.h)
- [src/solvers/quant/ematch_execute.c](src/solvers/quant/ematch_execute.c)
- [src/solvers/quant/ematch_execute.h](src/solvers/quant/ematch_execute.h)
- [src/solvers/quant/ematch_instance.c](src/solvers/quant/ematch_instance.c)
- [src/solvers/quant/ematch_instance.h](src/solvers/quant/ematch_instance.h)
- [src/solvers/quant/ematch_instr.c](src/solvers/quant/ematch_instr.c)
- [src/solvers/quant/ematch_instr.h](src/solvers/quant/ematch_instr.h)
- [src/solvers/quant/quant_ematching.c](src/solvers/quant/quant_ematching.c)
- [src/solvers/quant/quant_ematching.h](src/solvers/quant/quant_ematching.h)
- [src/solvers/quant/quant_parameters.h](src/solvers/quant/quant_parameters.h)
- [src/solvers/quant/quant_pattern.c](src/solvers/quant/quant_pattern.c)
- [src/solvers/quant/quant_pattern.h](src/solvers/quant/quant_pattern.h)
- [src/solvers/quant/quant_solver.c](src/solvers/quant/quant_solver.c)
- [src/solvers/quant/quant_solver.h](src/solvers/quant/quant_solver.h)
- [src/solvers/quant/term_learner.c](src/solvers/quant/term_learner.c)
- [src/solvers/quant/term_learner.h](src/solvers/quant/term_learner.h)
- [tests/regress/efsmt/ematch/issue333.smt2](tests/regress/efsmt/ematch/issue333.smt2)
- [tests/regress/efsmt/ematch/issue333.smt2.gold](tests/regress/efsmt/ematch/issue333.smt2.gold)

</details>



This page describes the quantifier handling system in Yices, focusing on the E-matching mechanism used to instantiate universal quantifiers. The system provides efficient reasoning with quantified formulas by detecting and exploiting patterns within formulas to generate relevant ground instances.

For information about the Exists-Forall solver, which handles specific quantifier alternations, see [Exists-Forall Solver](#6.1). For model-based approaches to quantifier elimination, see [Model-Based Quantifier Elimination](#6.3).

## 1. Quantifier Solver Architecture

The quantifier solver in Yices uses E-matching (equality-based matching) to handle universally quantified formulas. It detects patterns in quantified formulas and uses them to generate ground instances by matching these patterns against ground terms in the current context.

```mermaid
graph TD
    Context["Context Manager"] --> QuantSolver["Quantifier Solver (quant_solver_t)"]
    QuantSolver --> PatternTable["Pattern Table (pattern_table_t)"]
    QuantSolver --> QuantTable["Quantifier Table (quant_table_t)"]
    QuantSolver --> EM["E-matching Engine (ematch_globals_t)"]
    
    EM --> Compiler["Pattern Compiler (ematch_compile_t)"]
    EM --> Executor["Pattern Executor (ematch_exec_t)"]
    EM --> InstTable["Instance Table (instance_table_t)"]
    
    QuantSolver --> CLearner["Constraint Learner (cnstr_learner_t)"]
    QuantSolver --> TLearner["Term Learner (term_learner_t)"]
    
    QuantSolver --> CoreSolver["CDCL SAT Solver"]
    QuantSolver --> EGraph["E-Graph"]
    
    subgraph "Pattern Management"
        PatternTable
        QuantTable
    end
    
    subgraph "E-matching Engine"
        Compiler
        Executor
        InstTable
    end
    
    subgraph "Learning Components"
        CLearner
        TLearner
    end
```

The main components of the quantifier solver are:

1. **Quantifier Solver (`quant_solver_t`)**: Main component managing the E-matching process.
2. **Pattern Table**: Stores patterns extracted from quantified formulas.
3. **Quantifier Table**: Manages quantifier constraints and their associated patterns.
4. **E-matching Engine**: Handles pattern compilation and matching against the E-graph.
5. **Learning Components**: Help prioritize which patterns to match and which terms to consider.

Sources:
- [src/solvers/quant/quant_solver.h:72-116]()
- [src/solvers/quant/quant_ematching.h:34-45]()

## 2. Pattern Management

### 2.1 Pattern Representation

Patterns are terms extracted from quantified formulas that guide the instantiation process. A pattern is represented by the `pattern_t` structure:

```mermaid
classDiagram
    class "pattern_t" {
        term_t p              %Pattern expression
        term_t* pvars         %Pattern variables
        term_t* fun           %Functions in pattern
        term_t* fapps         %Function applications in pattern
        term_t* consts        %Constants in pattern
        int32_t code          %Compiled code index
        ivector_t matches     %Found matches
    }
    
    class "pattern_table_t" {
        uint32_t size
        uint32_t npatterns
        pattern_t* data
    }
    
    "pattern_table_t" --> "pattern_t" : contains
```

The pattern structure includes:
- The pattern term itself
- Variables appearing in the pattern
- Functions and function applications within the pattern
- Constants in the pattern
- A compiled code index for execution
- A list of matches found during E-matching

Sources:
- [src/solvers/quant/quant_pattern.h:36-45]()
- [src/solvers/quant/quant_pattern.h:50-54]()

### 2.2 Pattern Inference

When working with quantified formulas, patterns can be:
1. Explicitly specified by the user
2. Automatically inferred when no explicit patterns are provided

The pattern inference process looks for terms containing all quantified variables, preferring terms that provide good matching potential:

```mermaid
flowchart TD
    Start[Start pattern inference] --> HasPatterns{Are patterns\nprovided?}
    HasPatterns -->|Yes| UseProvided[Use provided patterns]
    HasPatterns -->|No| TrySingle[Try to infer single patterns]
    TrySingle --> Found{Found patterns?}
    Found -->|Yes| Done[Return inferred patterns]
    Found -->|No| TryMulti[Try to infer multi-patterns]
    TryMulti --> Done
```

For **single pattern** inference, the system looks for function applications that contain all quantified variables. For **multi-pattern** inference, it finds a set of function applications that collectively contain all quantified variables.

Sources:
- [src/solvers/quant/quant_solver.c:152-190]()
- [src/solvers/quant/quant_pattern.c:166-243]()
- [src/solvers/quant/quant_pattern.c:249-366]()
- [src/solvers/quant/quant_pattern.c:394-676]()

## 3. E-matching Mechanism

The E-matching mechanism consists of pattern compilation and execution phases.

### 3.1 Pattern Compilation

Patterns are compiled into instructions that will be executed to find matches. The compilation process transforms the pattern term into a sequence of instructions that guide the matching process:

```mermaid
flowchart LR
    PatternTerm[Pattern Term] --> Compiler[Pattern Compiler]
    Compiler --> InstrTable[Instruction Table]
    
    subgraph "Instruction Types"
        Init[INIT: Initialize matching]
        Bind[BIND: Bind function application]
        Check[CHECK: Check constant equality]
        Compare[COMPARE: Compare terms]
        Filter[FILTER: Filter by function]
        Yield[YIELD: Output match]
    end
    
    InstrTable --> Init
    InstrTable --> Bind
    InstrTable --> Check
    InstrTable --> Compare
    InstrTable --> Filter
    InstrTable --> Yield
```

The compiler uses a working set (`W`) to track terms that need to be processed, prioritizing different kinds of terms:
1. Variables (for comparison)
2. Constants (for equality checking)
3. Functions (for filtering)
4. Other terms

Sources:
- [src/solvers/quant/ematch_compile.c:107-247]()
- [src/solvers/quant/ematch_compile.c:348-380]()
- [src/solvers/quant/ematch_compile.c:533-628]()

### 3.2 Pattern Execution

Pattern execution follows the compiled instructions to find matches in the E-graph:

```mermaid
flowchart TD
    Start[Start execution] --> InitReg[Initialize registers]
    InitReg --> ExecInstr[Execute instructions]
    ExecInstr --> Type{Instruction type}
    
    Type -->|INIT| InitEgraph[Initialize with E-graph term]
    Type -->|BIND| BindFunc[Bind function application]
    Type -->|CHECK| CheckConst[Check constant equality]
    Type -->|COMPARE| CompTerms[Compare terms]
    Type -->|FILTER| FilterFunc[Filter by function]
    Type -->|YIELD| YieldMatch[Yield match]
    
    InitEgraph --> ExecNext[Execute next instruction]
    BindFunc --> ExecNext
    CheckConst --> Equal{Equal?}
    Equal -->|Yes| ExecNext
    Equal -->|No| Backtrack[Backtrack]
    CompTerms --> Equal2{Equal?}
    Equal2 -->|Yes| ExecNext
    Equal2 -->|No| Backtrack
    FilterFunc --> HasApp{Has matching\napplication?}
    HasApp -->|Yes| ExecNext
    HasApp -->|No| Backtrack
    YieldMatch --> Backtrack
    
    ExecNext --> Type
    Backtrack --> Done[Done]
```

During execution, the E-matching engine:
1. Initializes registers with terms from the E-graph
2. Follows the instruction sequence
3. Backtracks when matches fail
4. Records successful matches in the instance table

The execution leverages the E-graph's congruence closure to efficiently find matching terms.

Sources:
- [src/solvers/quant/ematch_execute.c:118-1150]()
- [src/solvers/quant/ematch_execute.h:36-64]()

### 3.3 Instance Management

Successful matches are stored as instances in the instance table:

```mermaid
classDiagram
    class "instance_t" {
        term_t* vdata         %Variables to be replaced
        occ_t* odata          %Occurrences in E-graph
        uint32_t nelems       %Number of elements
        int32_t compile_idx   %Compilation index
    }
    
    class "instance_table_t" {
        uint32_t size
        uint32_t ninstances
        instance_t* data
        int_htbl_t htbl      %Hash table for fast lookup
    }
    
    "instance_table_t" --> "instance_t" : contains
```

Each instance represents a substitution from quantified variables to ground terms that can be used to instantiate the quantified formula.

Sources:
- [src/solvers/quant/ematch_instance.h:36-41]()
- [src/solvers/quant/ematch_instance.h:47-53]()
- [src/solvers/quant/ematch_instance.c:137-214]()

## 4. Learning and Heuristics

The quantifier solver employs learning mechanisms to improve pattern selection and matching efficiency.

### 4.1 Constraint Learning

The constraint learner (`cnstr_learner_t`) helps prioritize which quantifier constraints to instantiate:

```mermaid
flowchart LR
    QAct[Quantifier Activity] --> CLearner[Constraint Learner]
    InstSuccess[Instantiation Success] --> CLearner
    TermCost[Term Cost] --> CLearner
    LemmaCost[Lemma Cost] --> CLearner
    
    CLearner --> Strategy{Strategy}
    
    Strategy -->|All| All[Try all constraints]
    Strategy -->|Random| Random[Try random constraints]
    Strategy -->|Greedy| Greedy[Try highest-reward constraints]
    Strategy -->|ε-greedy| EpsGreedy[Balance exploration/exploitation]
```

The constraint learner uses reinforcement learning to track which quantifiers are most productive to instantiate, updating rewards based on:
- Term cost (complexity of instantiated terms)
- Lemma cost (complexity of lemmas generated)
- Decision and backtracking information

Sources:
- [src/solvers/quant/cnstr_learner.h:32-37]()
- [src/solvers/quant/cnstr_learner.c:36-68]()
- [src/solvers/quant/cnstr_learner.c:89-119]()
- [src/solvers/quant/quant_solver.c:842-964]()

### 4.2 Term Learning

The term learner (`term_learner_t`) prioritizes which terms to consider during E-matching:

```mermaid
flowchart LR
    TermAct[Term Activity] --> TLearner[Term Learner]
    MatchSuccess[Match Success] --> TLearner
    UnmatchCost[Unmatch Cost] --> TLearner
    DepthCost[Term Depth Cost] --> TLearner
    
    TLearner --> Strategy{Strategy}
    
    Strategy -->|All| All[Use all terms]
    Strategy -->|Random| Random[Use random terms]
    Strategy -->|Greedy| Greedy[Use highest-reward terms]
    Strategy -->|ε-greedy| EpsGreedy[Balance exploration/exploitation]
```

The term learner optimizes which terms are considered during function application matching, with rewards based on:
- Match success (when a term leads to successful matches)
- Unmatch cost (when a term fails to match)
- Term depth (preferring shallower terms)

Sources:
- [src/solvers/quant/term_learner.h:32-40]()
- [src/solvers/quant/term_learner.c:36-106]()
- [src/solvers/quant/term_learner.c:177-251]()
- [src/solvers/quant/ematch_execute.c:410-439]()

## 5. Quantifier Instantiation Process

The end-to-end quantifier instantiation process combines all these components:

```mermaid
sequenceDiagram
    participant Context as Context
    participant QSolver as Quantifier Solver
    participant CLearner as Constraint Learner
    participant EMatcher as E-Matcher
    participant TLearner as Term Learner
    participant EGraph as E-Graph
    participant Core as Core Solver
    
    Context->>QSolver: Start final check
    QSolver->>CLearner: Get constraint priorities
    
    loop For each constraint
        QSolver->>EMatcher: Process constraint
        EMatcher->>TLearner: Get term priorities
        EMatcher->>EGraph: Find matching terms
        EMatcher->>QSolver: Return matches
        
        QSolver->>QSolver: Create instantiated formulas
        QSolver->>Core: Assert instantiated formulas
        
        QSolver->>CLearner: Update constraint rewards
        EMatcher->>TLearner: Update term rewards
    end
    
    Core->>QSolver: Return solving result
    QSolver->>Context: Return final check result
```

The quantifier instantiation process is triggered during final check of the SMT solver:

1. The quantifier solver initiates E-matching
2. The constraint learner selects which quantifier constraints to process
3. For each selected constraint, the E-matcher:
   - Uses the term learner to prioritize terms
   - Finds matching terms in the E-graph
   - Returns successful matches
4. The quantifier solver creates instantiated formulas
5. Instantiated formulas are asserted to the core solver
6. Rewards are updated based on the results

Sources:
- [src/solvers/quant/quant_solver.c:1273-1373]()
- [src/solvers/quant/quant_solver.c:760-775]()
- [src/solvers/quant/quant_solver.c:631-674]()
- [src/solvers/quant/quant_solver.c:500-537]()

## 6. Configuration Parameters

The quantifier solver has several configuration parameters to control its behavior:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `ematch_inst_per_round` | Maximum instances per round | 10 |
| `ematch_inst_per_search` | Maximum instances per search | 100 |
| `ematch_inst_total` | Maximum total instances | 100000 |
| `ematch_rounds_per_search` | Maximum rounds per search | 30 |
| `ematch_search_total` | Maximum searches | 5000 |
| `ematch_exec_max_fdepth` | Maximum function depth | 100 |
| `ematch_exec_max_vdepth` | Maximum variable depth | 40 |
| `ematch_exec_max_fapps` | Maximum function applications | 5 |
| `ematch_exec_max_matches` | Maximum matches | 1 |
| `ematch_cnstr_mode` | Constraint iteration mode | ε-greedy |
| `ematch_term_mode` | Term iteration mode | ε-greedy |
| `ematch_cnstr_alpha` | Constraint learning rate | 0.2 |
| `ematch_term_alpha` | Term learning rate | 0.2 |

These parameters can be tuned to control:
- The maximum number of quantifier instantiations
- The depth and breadth of the matching process
- The balance between exploration and exploitation in the learning algorithms

Sources:
- [src/solvers/quant/quant_parameters.h:47-52]()
- [src/solvers/quant/quant_parameters.h:60-66]()
- [src/solvers/quant/quant_parameters.h:72-103]()
- [src/solvers/quant/quant_solver.c:386-403]()

## 7. Integration with Yices Architecture

The quantifier solver integrates with the overall Yices architecture as follows:

```mermaid
flowchart TD
    Context["Context Manager"] --> Core["CDCL SAT Core"]
    Context --> EGraph["E-Graph"]
    Context --> QuantSolver["Quantifier Solver"]
    
    Core <--> EGraph
    EGraph <--> QuantSolver
    Core <--> QuantSolver
    
    QuantSolver --> InternMap["Internalization Map"]
    QuantSolver --> Pattern["Pattern Management"]
    QuantSolver --> EMatcher["E-Matcher"]
    
    EMatcher --> FinalCheck["Final Check Phase"]
    Pattern --> Compilation["Compilation Phase"]
    
    subgraph "Initial Setup"
        Preprocessing["Preprocess Quantifiers"]
        PatternInference["Infer Patterns"]
        Compilation
    end
    
    subgraph "Solving Loop"
        FinalCheck
        Instantiation["Generate Instances"]
        Learning["Update Learners"]
    end
```

The quantifier solver is initialized during context creation and is activated during the final check phase of SMT solving. It can trigger propagations and conflicts through the core solver and relies on the E-graph for term matching and equality reasoning.

Sources:
- [src/context/quant_context.c:28-40]()
- [src/solvers/quant/quant_solver.c:1050-1131]()
- [src/solvers/quant/quant_solver.c:1216-1305]()

---

# Page: Model-Based Quantifier Elimination

# Model-Based Quantifier Elimination

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/ef-tests/presburger/example_16.smt2](examples/ef-tests/presburger/example_16.smt2)
- [src/model/arith_projection.c](src/model/arith_projection.c)
- [src/model/arith_projection.h](src/model/arith_projection.h)
- [src/model/generalization.c](src/model/generalization.c)
- [src/model/generalization.h](src/model/generalization.h)
- [src/model/literal_collector.c](src/model/literal_collector.c)
- [src/model/literal_collector.h](src/model/literal_collector.h)
- [src/model/model_queries.c](src/model/model_queries.c)
- [src/model/model_queries.h](src/model/model_queries.h)
- [src/model/presburger.c](src/model/presburger.c)
- [src/model/presburger.h](src/model/presburger.h)
- [src/model/projection.c](src/model/projection.c)
- [src/model/projection.h](src/model/projection.h)
- [src/model/val_to_term.c](src/model/val_to_term.c)
- [src/model/val_to_term.h](src/model/val_to_term.h)

</details>



Model-Based Quantifier Elimination (MBQE) is an approach implemented in Yices2 for eliminating quantifiers from formulas using information from a concrete model. This technique transforms a formula of the form `∃y. F(x,y)` into a quantifier-free formula `G(x)` such that `G(x) ⇒ ∃y. F(x,y)` is valid. For existential quantification, this provides an under-approximation that is guaranteed to be true in the given model. For universal quantification (through negation), this approach can help refine counterexamples for quantified formulas. For related techniques like E-matching, see [Quantifier Handling and E-matching](#6.2), or for the Exists-Forall solving framework, see [Exists-Forall Solver](#6.1).

## Overview of MBQE Approaches

Yices2 implements several different approaches to model-based quantifier elimination, depending on the domain of the variables being eliminated:

```mermaid
flowchart TD
    A["Input: Quantified Formula + Model"] --> B{"Variable types?"}
    B -->|"Integer"| C["Presburger/Cooper Elimination"]
    B -->|"Real"| D["Arithmetic Projection"]
    B -->|"Boolean/BV/UF"| E["Substitution-Based Elimination"]
    C --> F["Output: Quantifier-free formula"]
    D --> F
    E --> F
```

Sources: [src/model/generalization.c:246-275](), [src/model/projection.c:810-850]()

The elimination approach is determined by the type of variables to eliminate:

1. **Presburger Arithmetic**: For integer variables and integer constraints, Cooper's algorithm is used.
2. **Linear Real Arithmetic**: For real variables with linear constraints, a combination of Gaussian elimination, Fourier-Motzkin elimination, and Virtual Term Substitution is used.
3. **Substitution-Based**: For Boolean, bitvector, and uninterpreted function (UF) variables, simple substitution of model values is used.

## Core Elimination Process

The MBQE process follows these general steps:

```mermaid
flowchart TB
    Input["Quantified Formula + Model"] --> Implicant["Generate Implicant"]
    Implicant -->|"Literals"| Split["Split Variables by Type"]
    Split --> A["Eliminate Discrete Variables"]
    A --> B["Eliminate Arithmetic Variables"]
    B --> Result["Quantifier-free Formula"]
    
    subgraph "Implicant Generation"
        IG1["Collect Literals from Formula"]
        IG2["Ensure Literals True in Model"]
        IG3["Simplify ITE Terms"]
        IG1 --> IG2 --> IG3
    end
    
    subgraph "Elimination Methods"
        EM1["Substitution (all types)"]
        EM2["Cooper's Algorithm (integers)"]
        EM3["Fourier-Motzkin (reals)"]
        EM4["Virtual Term Substitution (reals)"]
    end
```

Sources: [src/model/generalization.c:246-280](), [src/model/projection.c:810-850](), [src/model/literal_collector.c:1-200]()

## Architecture and Components

The quantifier elimination implementation is spread across several files:

```mermaid
graph TD
    A["generalization.c"] --> B["projection.c"]
    B --> C["presburger.c"]
    B --> D["arith_projection.c"]
    A --> E["literal_collector.c"]
    B --> F["val_to_term.c"]
    
    A["generalization.c"] --> G["model_queries.c"]
    
    subgraph "Main API"
        A
    end
    
    subgraph "Core Elimination"
        B
        C
        D
    end
    
    subgraph "Support Functions"
        E
        F
        G
    end
```

Sources: [src/model/generalization.c](), [src/model/projection.c](), [src/model/presburger.c](), [src/model/arith_projection.c]()

### Key Data Structures

The implementation uses several key data structures:

1. **projector_t**: The central structure for variable elimination that manages the elimination process
2. **presburger_t**: Handles elimination of integer variables using Cooper's algorithm
3. **arith_projector_t**: Handles elimination of real variables using arithmetic projection techniques
4. **cooper_t**: Used in the Presburger elimination to track bound information

Sources: [src/model/projection.h:88-122](), [src/model/presburger.h:159-166](), [src/model/arith_projection.h:228-245]()

## Presburger Arithmetic Elimination

For integer variables, Yices2 implements Cooper's algorithm for quantifier elimination in Presburger arithmetic. This method works with linear integer constraints including:
- Linear equalities (`t = 0`)
- Linear inequalities (`t >= 0`, `t > 0`)
- Divisibility constraints (`k | t` where k is a constant)

```mermaid
flowchart TD
    A["Input: Integer Variables + Constraints"] --> B["Normalize Constraints"]
    B --> C["Convert to Cooper Form"]
    C --> D["Compute Bounds/Divisibility Info"]
    D --> E["Construct Elimination Term"]
    E --> F["Substitute and Simplify"]
    F --> G["Output: Quantifier-free formula"]
    
    subgraph "Cooper Form"
        CF1["y < e"]
        CF2["y > e"]
        CF3["y = e"]
        CF4["d | y + r"]
    end
    
    subgraph "Bound Tracking"
        BT1["Greatest Lower Bound (GLB)"]
        BT2["Least Upper Bound (LUB)"]
        BT3["Exact Solution"]
        BT4["Divisibility lcm (delta)"]
    end
```

Sources: [src/model/presburger.c:1235-1456](), [src/model/presburger.c:75-90]()

The `cooper_t` structure tracks:
- Greatest lower bound and its value
- Least upper bound and its value 
- Exact solution if one exists
- LCM of all divisibility constraints

The elimination algorithm:
1. Normalizes constraints to have coefficient +1 or -1 for the variable being eliminated
2. Converts each constraint to a standard Cooper form
3. Computes bounds and divisibility information
4. Constructs a suitable quantifier-free term based on the model

Sources: [src/model/presburger.c:1039-1114](), [src/model/presburger.c:1201-1323]()

## Arithmetic Projection for Real Variables

For real variables, Yices2 uses a combination of techniques:

```mermaid
flowchart TD
    A["Input: Real Variables + Constraints"] --> B["Add Variables to Projector"]
    B --> C["Add Constraints"]
    C --> D{"Select Elimination Method"}
    D -->|"Easy case"| E["Gaussian Elimination"]
    D -->|"Cheap case"| F["Fourier-Motzkin"]
    D -->|"Default"| G["Virtual Term Substitution"]
    E --> H["Output: Quantifier-free formula"]
    F --> H
    G --> H
    
    subgraph "Method Selection"
        MS1["Is there an equality?"]
        MS2["Is FM elimination cheap?"]
        MS1 -->|"Yes"| E
        MS1 -->|"No"| MS2
        MS2 -->|"Yes"| F
        MS2 -->|"No"| G
    end
```

Sources: [src/model/arith_projection.c:2220-2550]()

1. **Gaussian Elimination**: Used when the variable appears in an equality constraint.
2. **Fourier-Motzkin Elimination**: Used in "cheap" cases where the variable appears with positive coefficients in few constraints and negative coefficients in few constraints.
3. **Virtual Term Substitution**: Used as a fallback when other methods are not applicable:
   - Identifies upper and lower bounds
   - Substitutes the variable with an average of bounds from the model

Sources: [src/model/arith_projection.c:1870-2050](), [src/model/arith_projection.c:2100-2200](), [src/model/arith_projection.c:2280-2400]()

## Substitution-Based Elimination

For Boolean variables, bitvector variables, and other discrete types, Yices2 uses simple substitution:

```mermaid
flowchart LR
    A["Variables + Values in Model"] --> B["Convert Values to Terms"]
    B --> C["Create Substitution Map"]
    C --> D["Apply Substitution to Formulas"]
    D --> E["Output: Quantifier-free formula"]
```

Sources: [src/model/projection.c:795-807](), [src/model/val_to_term.c:66-124]()

The process:
1. Evaluate variable values in the model
2. Convert these values to constant terms
3. Create a substitution map
4. Apply the substitution to all formulas

This approach is often faster and produces simpler results than the arithmetic elimination methods, which is why it's preferred for non-arithmetic variables.

Sources: [src/model/generalization.c:113-161]()

## Integration with the Solver

Model-based quantifier elimination is integrated with other components through:

1. **Generalization**: The `generalize_model` function provides the main API for eliminating variables from a formula using a model.
2. **Implicant Generation**: The literal collector is used to simplify formulas into a set of literals before elimination.
3. **Model Queries**: Used to extract variable values from the model.

```mermaid
graph TD
    A["Client Code"] --> B["generalize_model()"]
    B --> C["get_implicant()"]
    B --> D["project_literals()"]
    D --> E["Presburger/Cooper"]
    D --> F["Arithmetic Projection"]
    D --> G["Term Substitution"]
    C --> H["Literal Collector"]
```

Sources: [src/model/generalization.c:252-280](), [src/model/projection.c:874-897](), [src/model/literal_collector.c:262-264]()

## Usage Example

Consider a simple example from the Yices test suite:

```
(assert
 (not (forall ((x Int))
        (=> (not ((_ divisible 11) x))
            (exists ((y Int)) (and (> (* 5 y) 23) ((_ divisible 11) (+ x (+ (* (* 2 3) x) y)))))))))
```

For this formula, the model-based quantifier elimination might:
1. Generate an implicant of the negated formula
2. Use Cooper's algorithm to eliminate the existentially quantified variable `y`
3. Produce a quantifier-free formula that's valid for the specific model
4. This is used in conjunction with the Exists-Forall solver to refine the search

Sources: [examples/ef-tests/presburger/example_16.smt2]()

## Error Handling

The implementation includes specific error codes for different failure cases:

| Error Type | Description |
|------------|-------------|
| Evaluation errors | Problems evaluating terms in the model |
| Conversion errors | Problems converting model values to terms |
| Projection errors | Issues with constraint handling |
| Non-linear arithmetic | Unsupported non-linear constraints |

Sources: [src/model/generalization.h:59-86](), [src/model/projection.h:54-63]()

## Limitations

The implementation has several known limitations:

1. Non-linear arithmetic constraints are only handled by the MCSAT solver if available
2. Certain types of arithmetic disequalities are not directly supported
3. The algorithms can produce complex formulas that may not be the most concise representation
4. Cooper's algorithm can produce large formulas in some cases

Sources: [src/model/projection.c:362-394](), [src/model/presburger.h:122-126]()

## Performance Considerations

The approaches have different performance characteristics:

- **Substitution** is fast but provides less generalization
- **Fourier-Motzkin** is only used when the projected variable occurs in few constraints
- **Cooper's algorithm** can produce large formulas for complex integer constraints
- **Virtual Term Substitution** is used as a fallback but is generally efficient

The implementation selects the most appropriate method based on the variable types and constraint forms.

Sources: [src/model/generalization.c:37-46](), [src/model/arith_projection.c:2220-2250]()

---

# Page: API and Interfaces

# API and Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/sphinx/source/_static/default.css](doc/sphinx/source/_static/default.css)
- [doc/sphinx/source/_static/epub.css](doc/sphinx/source/_static/epub.css)
- [doc/sphinx/source/_static/ppbox2.svg](doc/sphinx/source/_static/ppbox2.svg)
- [doc/sphinx/source/_static/ppbox2.svgz](doc/sphinx/source/_static/ppbox2.svgz)
- [doc/sphinx/source/_static/test_pp.c](doc/sphinx/source/_static/test_pp.c)
- [doc/sphinx/source/api-types.rst](doc/sphinx/source/api-types.rst)
- [doc/sphinx/source/basic-usage.rst](doc/sphinx/source/basic-usage.rst)
- [doc/sphinx/source/conf.py](doc/sphinx/source/conf.py)
- [doc/sphinx/source/context-operations.rst](doc/sphinx/source/context-operations.rst)
- [doc/sphinx/source/error-reports.rst](doc/sphinx/source/error-reports.rst)
- [doc/sphinx/source/index.rst](doc/sphinx/source/index.rst)
- [doc/sphinx/source/install-binaries.rst](doc/sphinx/source/install-binaries.rst)
- [doc/sphinx/source/install-sources.rst](doc/sphinx/source/install-sources.rst)
- [doc/sphinx/source/macros](doc/sphinx/source/macros)
- [doc/sphinx/source/misc-operations.rst](doc/sphinx/source/misc-operations.rst)
- [doc/sphinx/source/model-operations.rst](doc/sphinx/source/model-operations.rst)
- [doc/sphinx/source/overview.rst](doc/sphinx/source/overview.rst)
- [doc/sphinx/source/parameters.rst](doc/sphinx/source/parameters.rst)
- [doc/sphinx/source/pretty-printing.rst](doc/sphinx/source/pretty-printing.rst)
- [doc/sphinx/source/references.rst](doc/sphinx/source/references.rst)
- [doc/sphinx/source/term-operations.rst](doc/sphinx/source/term-operations.rst)
- [doc/sphinx/source/type-operations.rst](doc/sphinx/source/type-operations.rst)
- [doc/sphinx/source/unused/logo3.svg](doc/sphinx/source/unused/logo3.svg)
- [doc/sphinx/source/vectors.rst](doc/sphinx/source/vectors.rst)
- [doc/sphinx/source/version-data.rst](doc/sphinx/source/version-data.rst)
- [tests/api/test_mcsat_set_var_order.c](tests/api/test_mcsat_set_var_order.c)
- [utils/truth_table_compiler.c](utils/truth_table_compiler.c)

</details>



This page provides an overview of the Yices SMT solver's application programming interfaces (APIs) and language interfaces. It explains how users and applications can interact with Yices, the organization of the API, and the available language interfaces. For detailed information about specific API functions and operations, see the corresponding sub-pages on [C API](#7.1), [SMT-LIB 2.0 Interface](#7.2), and [Yices Language Interface](#7.3).

## Core Interfaces Overview

Yices offers multiple ways to interact with its SMT solving capabilities:

1. **C API** - A comprehensive programmatic interface for integrating Yices into applications
2. **SMT-LIB 2.0 Interface** - Support for the standard SMT-LIB 2.0 language
3. **Yices Language Interface** - Yices' native input language
4. **SMT-LIB 1.2 Interface** - Support for the older SMT-LIB 1.2 standard (legacy)

These interfaces serve as entry points to the Yices core functionality, providing access to its term management, context operations, and solving capabilities.

### Interface Architecture

The following diagram illustrates how the different interfaces connect to the core Yices architecture:

```mermaid
flowchart TD
    subgraph "External Interfaces"
        CAPI["C API"]
        SMTLIB2["SMT-LIB 2.0 Interface"]
        SMTLIB1["SMT-LIB 1.2 Interface (Legacy)"]
        YICES["Yices Language Interface"]
    end

    subgraph "Core Components"
        CTX["Context Manager"]
        TERMS["Term Management"]
        TYPES["Type System"]
        SOLVER["Solver Core"]
    end

    CAPI --> CTX
    SMTLIB2 --> PARSER["Parser Subsystem"]
    SMTLIB1 --> PARSER
    YICES --> PARSER
    
    PARSER --> CTX
    
    CTX --> TERMS
    CTX --> TYPES
    CTX --> SOLVER
    
    SOLVER --> SAT["SAT Solver"]
    SOLVER --> THEORY["Theory Solvers"]
    
    SAT <--> THEORY
    
    THEORY --> MODEL["Model Construction"]
    SAT --> RESULT["Result: SAT/UNSAT"]
```

Sources: [doc/sphinx/source/context-operations.rst:10-29](). [doc/sphinx/source/overview.rst:1-20]()

## C API

The C API is the primary programmatic interface to Yices. It provides direct access to all Yices functionality through a set of C functions, types, and constants defined in the following header files:

- `yices.h` - Main API functions
- `yices_types.h` - Type definitions
- `yices_limits.h` - Constant definitions and limits

The C API allows applications to:
- Create and manipulate terms and types
- Configure and manage contexts
- Assert formulas and check satisfiability
- Extract models and query results
- Handle errors and diagnostic information

### API Data Flow

The following diagram shows the typical data flow when using the Yices C API:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant API as "Yices API"
    participant CTX as "Context"
    participant TERMS as "Term Manager"
    participant SOLVER as "Solver"
    participant MODEL as "Model"
    
    App->>API: yices_init()
    App->>TERMS: Create types/terms
    Note over TERMS: Type/term construction<br>and manipulation
    
    App->>API: yices_new_context()
    App->>CTX: Assert formulas
    Note over CTX: Formula internalization
    
    App->>CTX: yices_check_context()
    CTX->>SOLVER: Solve
    SOLVER-->>CTX: SAT/UNSAT result
    CTX-->>App: Status code
    
    alt if SAT
        App->>MODEL: yices_get_model()
        MODEL-->>App: Model data
        App->>MODEL: Query values
    end
    
    App->>API: yices_exit()
```

Sources: [doc/sphinx/source/basic-usage.rst:20-36](), [doc/sphinx/source/context-operations.rst:35-91]()

### Key API Types and Functions

The C API is organized around several core types:

| Type | Description | Key Functions |
|------|-------------|---------------|
| `type_t` | Represents types | `yices_bool_type()`, `yices_int_type()`, `yices_real_type()`, `yices_bv_type()` |
| `term_t` | Represents terms | `yices_new_uninterpreted_term()`, `yices_and()`, `yices_or()`, `yices_not()` |
| `context_t` | Manages assertions and solver state | `yices_new_context()`, `yices_assert_formula()`, `yices_check_context()` |
| `model_t` | Represents solutions | `yices_get_model()`, `yices_get_bool_value()`, `yices_get_int32_value()` |
| `param_t` | Solver configuration | `yices_new_param_record()`, `yices_set_param()` |
| `error_code_t` | Error codes | `yices_error_code()`, `yices_print_error()` |

Sources: [doc/sphinx/source/api-types.rst:14-107](), [doc/sphinx/source/term-operations.rst:10-27]()

### Basic API Usage Pattern

A typical usage pattern for the Yices C API follows these steps:

1. Initialize the library with `yices_init()`
2. Create types and terms
3. Create a context with `yices_new_context()`
4. Assert formulas with `yices_assert_formula()`
5. Check satisfiability with `yices_check_context()`
6. If satisfiable, get a model with `yices_get_model()`
7. Query values from the model
8. Clean up with `yices_free_model()`, `yices_free_context()`, and `yices_exit()`

Sources: [doc/sphinx/source/basic-usage.rst:38-164]()

## SMT-LIB 2.0 Interface

The SMT-LIB 2.0 interface allows Yices to process input in the standard SMT-LIB v2 format, a common language used by various SMT solvers. This interface supports the command structure and syntax defined in the SMT-LIB 2.0 standard.

### SMT-LIB 2.0 Command Processing

```mermaid
flowchart LR
    subgraph "SMT-LIB 2.0 Interface"
        INPUT["SMT-LIB 2.0 Input"]
        LEXER["Lexer"]
        PARSER["Parser"]
        CMD["Command Processor"]
    end
    
    subgraph "Core Components"
        CTX["Context"]
        LOGIC["Logic Selection"]
        ASSERT["Assertion Stack"]
        SOLVER["Solver"]
    end
    
    INPUT --> LEXER
    LEXER --> PARSER
    PARSER --> CMD
    
    CMD -- "set-logic" --> LOGIC
    CMD -- "assert" --> ASSERT
    CMD -- "check-sat" --> SOLVER
    CMD -- "get-model" --> MODEL["Model Output"]
    CMD -- "push/pop" --> ASSERT
    
    LOGIC --> CTX
    ASSERT --> CTX
    CTX --> SOLVER
    SOLVER --> MODEL
```

Sources: [doc/sphinx/source/context-operations.rst:34-91](), [doc/sphinx/source/model-operations.rst:21-66]()

## Yices Language Interface

The Yices Language Interface processes input in Yices' native language format, which offers a more concise syntax compared to SMT-LIB. This interface supports all Yices features including those not available in the SMT-LIB standards.

### Yices Language Processing

```mermaid
flowchart LR
    subgraph "Yices Language Interface"
        INPUT["Yices Language Input"]
        LEXER["Lexer"]
        PARSER["Parser"]
        CMD["Command Processor"]
    end
    
    subgraph "Core Components"
        SYMTAB["Symbol Tables"]
        TYPES["Type Manager"]
        TERMS["Term Manager"]
        CTX["Context"]
        SOLVER["Solver"]
    end
    
    INPUT --> LEXER
    LEXER --> PARSER
    PARSER --> CMD
    
    CMD -- "type declarations" --> TYPES
    CMD -- "term declarations" --> TERMS
    CMD -- "assertions" --> CTX
    CMD -- "check" --> SOLVER
    
    PARSER <--> SYMTAB
    TYPES <--> SYMTAB
    TERMS <--> SYMTAB
    TYPES --> TERMS
    TERMS --> CTX
    CTX --> SOLVER
```

Sources: [doc/sphinx/source/misc-operations.rst:19-179](), [doc/sphinx/source/term-operations.rst:10-27]()

## Integration Patterns and Workflow

The following diagram illustrates the typical workflow when integrating Yices into applications:

```mermaid
stateDiagram-v2
    [*] --> Initialize: yices_init()
    
    state "Choose Interface" as Interface {
        C_API: Use C API directly
        SMTLIB: Use SMT-LIB 2.0
        YICES_LANG: Use Yices Language
    }
    
    Initialize --> Interface
    
    Interface --> BuildProblem
    
    state "Build Problem" as BuildProblem {
        Types: Create/Declare Types
        Terms: Build Terms/Formulas
        Assert: Assert Formulas
    }
    
    BuildProblem --> Solve: check_context()
    
    state "Solve Problem" as Solve {
        Check: Check Satisfiability
        GetModel: Get Model if SAT
        Query: Query Values
    }
    
    Solve --> ManageState
    
    state "Manage State" as ManageState {
        Push: Push State
        Modify: Modify Assertions
        Pop: Pop State
        Incremental: Incremental Solving
    }
    
    ManageState --> Solve
    
    Solve --> Cleanup: Free resources
    Cleanup --> [*]: yices_exit()
```

Sources: [doc/sphinx/source/basic-usage.rst:127-228](), [doc/sphinx/source/context-operations.rst:521-809]()

## API and Interface Components

This section details the key components across all interfaces:

### Common Interface Components

| Component | Description | C API | SMT-LIB 2.0 | Yices Language |
|-----------|-------------|-------|-------------|----------------|
| Type Construction | Creating and manipulating types | Direct function calls | `declare-sort`, `define-sort` | `define-type` |
| Term Construction | Building terms and formulas | Direct function calls | `declare-fun`, `assert` | `define`, `assert` |
| Context Management | Assertion management | `yices_assert_formula()` | `assert`, `push`, `pop` | `assert`, `push`, `pop` |
| Satisfiability Checking | Checking satisfiability | `yices_check_context()` | `check-sat` | `check` |
| Model Handling | Getting and querying models | `yices_get_model()`, value query functions | `get-model`, `get-value` | `show-model` |
| Error Handling | Handling errors and diagnostics | Error codes, error reporting functions | Standard output messages | Standard output messages |

Sources: [doc/sphinx/source/context-operations.rst:34-91](), [doc/sphinx/source/api-types.rst:379-406]()

### API and Component Relationships

The following diagram shows the relationships between the main API components and how they interact:

```mermaid
classDiagram
    class ContextConfig {
        +solver_type (dpllt/mcsat)
        +arith_solver
        +bv_solver
        +array_solver
        +uf_solver
        +arith_fragment
        +mode
    }
    
    class Parameters {
        +restart_parameters
        +variable_order
        +clause_deletion
        +simplification_options
    }
    
    class Type {
        +bool/int/real
        +bitvector
        +scalar
        +uninterpreted
        +tuple/function
    }
    
    class Term {
        +variables
        +constants
        +operations
        +formulas
    }
    
    class Context {
        +assertions
        +push/pop
        +check
        +status
    }
    
    class Model {
        +values
        +functions
        +query methods
    }
    
    ContextConfig --> Context : configures
    Parameters --> Context : tunes solver
    Type --> Term : defines term types
    Term --> Context : assert formulas
    Context --> Model : produces if SAT
    Model --> Term : provides values for
```

Sources: [doc/sphinx/source/context-operations.rst:235-437](), [doc/sphinx/source/api-types.rst:379-486]()

## Error Handling

All interfaces provide mechanisms for error handling:

- **C API**: Returns error codes and provides functions to access error information
  - `yices_error_code()` - Get the error code
  - `yices_print_error()` - Print error message
  - `yices_error_string()` - Get error message as string

- **SMT-LIB 2.0 and Yices Language Interfaces**: Report errors through standard output

The C API defines a comprehensive set of error codes, categorized by the type of error:

1. Type and term construction errors
2. Context operation errors
3. Model construction and query errors
4. I/O and parsing errors

Sources: [doc/sphinx/source/error-reports.rst:7-61](), [doc/sphinx/source/api-types.rst:667-1035]()

## Interface Comparison

This table compares the key features and characteristics of the different interfaces:

| Feature | C API | SMT-LIB 2.0 | Yices Language |
|---------|-------|-------------|----------------|
| Integration Method | Programmatic | File/string input | File/string input |
| Language Support | C (with bindings possible) | Text-based | Text-based |
| Expressiveness | Full access | Standard compliant | Full access |
| Incremental Solving | Yes | Yes | Yes |
| Push/Pop Support | Yes | Yes | Yes |
| Model Generation | Yes | Yes | Yes |
| Error Handling | Detailed error codes | Text messages | Text messages |
| Typical Use Cases | Integration in applications | Tool interoperability | Interactive use |

Sources: [doc/sphinx/source/overview.rst:14-43](), [doc/sphinx/source/basic-usage.rst:20-36]()

## Thread Safety and Performance Considerations

When integrating Yices through its API, consider these important aspects:

1. **Thread Safety**: By default, the Yices library is not thread-safe. If you need to use Yices in a multi-threaded application, you must:
   - Build Yices with thread-safety enabled
   - Never share contexts or models between threads
   - Use separate instances of Yices in each thread

2. **Memory Management**: Proper cleanup is essential to avoid memory leaks
   - Call `yices_free_model()` for models
   - Call `yices_free_context()` for contexts
   - Call `yices_exit()` at program termination

3. **Performance Tuning**:
   - Choose the appropriate context configuration for your problem domain
   - Use the solver parameters to tune the solving process
   - Consider the incremental solving capabilities for related problems

Sources: [doc/sphinx/source/context-operations.rst:235-321](), [doc/sphinx/source/parameters.rst:15-97]()

## Summary

Yices provides multiple interfaces to access its SMT solving capabilities, ranging from a comprehensive C API for tight integration to language interfaces for SMT-LIB 2.0 and Yices' native language. These interfaces offer different trade-offs in terms of integration effort, flexibility, and standard compliance, allowing users to choose the most appropriate approach for their use case.

Most applications will use either the C API for deep integration or the SMT-LIB 2.0 interface for standardized interoperability with other tools. The Yices Language interface provides a more concise alternative with access to all Yices features.

Sources: [doc/sphinx/source/overview.rst:44-96](), [doc/sphinx/source/basic-usage.rst:229-270]()

---

# Page: C API

# C API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/sphinx/source/_static/default.css](doc/sphinx/source/_static/default.css)
- [doc/sphinx/source/_static/epub.css](doc/sphinx/source/_static/epub.css)
- [doc/sphinx/source/_static/ppbox2.svg](doc/sphinx/source/_static/ppbox2.svg)
- [doc/sphinx/source/_static/ppbox2.svgz](doc/sphinx/source/_static/ppbox2.svgz)
- [doc/sphinx/source/_static/test_pp.c](doc/sphinx/source/_static/test_pp.c)
- [doc/sphinx/source/api-types.rst](doc/sphinx/source/api-types.rst)
- [doc/sphinx/source/basic-usage.rst](doc/sphinx/source/basic-usage.rst)
- [doc/sphinx/source/conf.py](doc/sphinx/source/conf.py)
- [doc/sphinx/source/context-operations.rst](doc/sphinx/source/context-operations.rst)
- [doc/sphinx/source/error-reports.rst](doc/sphinx/source/error-reports.rst)
- [doc/sphinx/source/index.rst](doc/sphinx/source/index.rst)
- [doc/sphinx/source/install-binaries.rst](doc/sphinx/source/install-binaries.rst)
- [doc/sphinx/source/install-sources.rst](doc/sphinx/source/install-sources.rst)
- [doc/sphinx/source/macros](doc/sphinx/source/macros)
- [doc/sphinx/source/misc-operations.rst](doc/sphinx/source/misc-operations.rst)
- [doc/sphinx/source/model-operations.rst](doc/sphinx/source/model-operations.rst)
- [doc/sphinx/source/overview.rst](doc/sphinx/source/overview.rst)
- [doc/sphinx/source/parameters.rst](doc/sphinx/source/parameters.rst)
- [doc/sphinx/source/pretty-printing.rst](doc/sphinx/source/pretty-printing.rst)
- [doc/sphinx/source/references.rst](doc/sphinx/source/references.rst)
- [doc/sphinx/source/term-operations.rst](doc/sphinx/source/term-operations.rst)
- [doc/sphinx/source/type-operations.rst](doc/sphinx/source/type-operations.rst)
- [doc/sphinx/source/unused/logo3.svg](doc/sphinx/source/unused/logo3.svg)
- [doc/sphinx/source/vectors.rst](doc/sphinx/source/vectors.rst)
- [doc/sphinx/source/version-data.rst](doc/sphinx/source/version-data.rst)
- [tests/api/test_mcsat_set_var_order.c](tests/api/test_mcsat_set_var_order.c)
- [utils/truth_table_compiler.c](utils/truth_table_compiler.c)

</details>



This page documents the C API for the Yices SMT solver, which provides programmatic access to all solver functionality. The C API is the foundational interface upon which other language bindings are built. This document covers API types, initialization, term and type construction, context operations, model manipulation, and error handling mechanisms.

For information about other interfaces such as the SMT-LIB 2.0 Interface or the Yices Language Interface, see [SMT-LIB 2.0 Interface](#7.2) and [Yices Language Interface](#7.3) respectively.

## API Overview and Architecture

The C API provides a comprehensive set of functions for constructing terms and types, asserting formulas, checking satisfiability, and extracting models. The API is designed around several key abstractions:

```mermaid
graph TD
    subgraph "Global State"
        Init["Global Initialization<br>(yices_init/yices_exit)"]
        TypeTable["Type Table"]
        TermTable["Term Table"]
        SymTable["Symbol Tables<br>(Names for terms/types)"]
        ErrorReport["Error Reporting Structure"]
    end
    
    subgraph "Core Abstractions"
        Types["Types (type_t)"]
        Terms["Terms (term_t)"]
        Contexts["Contexts (context_t)"]
        Models["Models (model_t)"]
        Config["Context Config (ctx_config_t)"]
        Params["Solver Parameters (param_t)"]
    end
    
    subgraph "Operations"
        TypeOps["Type Construction<br>and Manipulation"]
        TermOps["Term Construction<br>and Manipulation"]
        CtxOps["Context Operations<br>(assert, check, push/pop)"]
        ModelOps["Model Operations<br>(construction, value extraction)"]
        PPrint["Pretty Printing"]
        ErrorHandling["Error Handling"]
    end
    
    Init --> TypeTable
    Init --> TermTable
    Init --> SymTable
    
    Types --> TypeOps
    Terms --> TermOps
    Contexts --> CtxOps
    Models --> ModelOps
    
    TypeTable --> Types
    TermTable --> Terms
    SymTable --> Types
    SymTable --> Terms
    
    Config --> Contexts
    Params --> CtxOps
    
    CtxOps --> Models
    ErrorReport --> ErrorHandling
```

Sources: [doc/sphinx/source/api-types.rst], [doc/sphinx/source/context-operations.rst], [doc/sphinx/source/basic-usage.rst]

## Initialization and Cleanup

Before using any Yices functionality, the library must be initialized, and it should be cleaned up when no longer needed:

```c
// Initialize Yices
yices_init();

// Use Yices functions...

// Clean up when done
yices_exit();
```

The initialization function sets up global data structures, and the exit function frees all memory allocated by Yices.

Sources: [doc/sphinx/source/basic-usage.rst:20-35], [doc/sphinx/source/overview.rst]

## API Types

The Yices API defines several fundamental types that represent the core abstractions of the solver:

| Type | Description | C Definition |
|------|-------------|--------------|
| `type_t` | Represents types in Yices | `typedef int32_t type_t;` |
| `term_t` | Represents terms in Yices | `typedef int32_t term_t;` |
| `context_t` | Container for assertions and solvers | `typedef struct context_s context_t;` |
| `model_t` | Represents a model for satisfiable assertions | `typedef struct model_s model_t;` |
| `ctx_config_t` | Configuration for context creation | `typedef struct ctx_config_s ctx_config_t;` |
| `param_t` | Search parameters for satisfiability checking | `typedef struct param_s param_t;` |
| `smt_status_t` | Status of a satisfiability check | Enumeration with values like `STATUS_SAT`, `STATUS_UNSAT` |
| `error_code_t` | Type of error code | Enumeration of error codes |

Types and terms are represented as integer indices into global tables maintained by Yices. Invalid types or terms are represented by the constants `NULL_TYPE` and `NULL_TERM` respectively (both defined as -1).

The API also defines various vector types for collections of terms (`term_vector_t`), types (`type_vector_t`), and model values (`yval_vector_t`).

Sources: [doc/sphinx/source/api-types.rst:10-100], [doc/sphinx/source/term-operations.rst:10-30]

## Type Construction

Yices supports various types, including primitive types (Boolean, integer, real, bitvector), uninterpreted types, and composite types (tuples, functions):

```mermaid
graph TD
    subgraph "Type System"
        Primitive["Primitive Types"]
        Composite["Composite Types"]
        
        Primitive --> Boolean["Boolean<br>(yices_bool_type)"]
        Primitive --> Integer["Integer<br>(yices_int_type)"]
        Primitive --> Real["Real<br>(yices_real_type)"]
        Primitive --> Bitvector["Bitvector<br>(yices_bv_type)"]
        Primitive --> Scalar["Scalar<br>(yices_new_scalar_type)"]
        Primitive --> Uninterpreted["Uninterpreted<br>(yices_new_uninterpreted_type)"]
        
        Composite --> Tuple["Tuple<br>(yices_tuple_type)"]
        Composite --> Function["Function<br>(yices_function_type)"]
    end
```

Type constructors return a `type_t` value, which is an index in the global type table. If an error occurs, they return `NULL_TYPE`.

Example of type construction:

```c
// Primitive types
type_t bool_type = yices_bool_type();
type_t int_type = yices_int_type();
type_t real_type = yices_real_type();
type_t bv_type = yices_bv_type(32);  // 32-bit bitvector

// Uninterpreted and scalar types
type_t unint_type = yices_new_uninterpreted_type();
type_t scalar_type = yices_new_scalar_type(5);  // Scalar with 5 elements

// Composite types
type_t tuple_type = yices_tuple_type2(int_type, bool_type);
type_t func_type = yices_function_type1(int_type, bool_type);  // int -> bool
```

Sources: [doc/sphinx/source/type-operations.rst:1-100], [doc/sphinx/source/basic-usage.rst:38-50]

## Term Construction

Terms are constructed using various functions depending on the kind of term:

```mermaid
graph TD
    subgraph "Term Construction"
        Basic["Basic Terms"]
        Boolean["Boolean Terms"]
        Arithmetic["Arithmetic Terms"]
        Bitvector["Bitvector Terms"]
        Function["Function Terms"]
        
        Basic --> Variables["Variables<br>(yices_new_variable)"]
        Basic --> Uninterpreted["Uninterpreted Terms<br>(yices_new_uninterpreted_term)"]
        Basic --> Constants["Constants<br>(yices_constant)"]
        Basic --> Equality["Equality<br>(yices_eq)"]
        Basic --> ITE["If-Then-Else<br>(yices_ite)"]
        
        Boolean --> True["True<br>(yices_true)"]
        Boolean --> False["False<br>(yices_false)"]
        Boolean --> Not["Not<br>(yices_not)"]
        Boolean --> And["And<br>(yices_and)"]
        Boolean --> Or["Or<br>(yices_or)"]
        Boolean --> Xor["Xor<br>(yices_xor)"]
        
        Arithmetic --> ArithOps["Arithmetic Operations<br>(+, -, *, /, ^)"]
        Arithmetic --> ArithComparison["Comparisons<br>(≤, <, ≥, >)"]
        
        Bitvector --> BVOps["Bitvector Operations<br>(+, -, *, &, |, ^, etc.)"]
        Bitvector --> BVComparison["Comparisons"]
        
        Function --> Application["Function Application<br>(yices_application)"]
        Function --> Update["Function Update<br>(yices_update)"]
        Function --> Lambda["Lambda Term<br>(yices_lambda)"]
    end
```

Term constructors return a `term_t` value, which is an index in the global term table. If an error occurs, they return `NULL_TERM`.

Example of term construction:

```c
// Create variables
term_t x = yices_new_uninterpreted_term(int_type);
term_t y = yices_new_uninterpreted_term(int_type);

// Assign names (for pretty printing)
yices_set_term_name(x, "x");
yices_set_term_name(y, "y");

// Build a formula: x ≥ 0 ∧ y ≥ 0 ∧ x + y = 100
term_t formula = yices_and3(
    yices_arith_geq0_atom(x),
    yices_arith_geq0_atom(y),
    yices_arith_eq_atom(yices_add(x, y), yices_int32(100))
);
```

Sources: [doc/sphinx/source/term-operations.rst:100-750], [doc/sphinx/source/basic-usage.rst:40-90]

## Context Management and Satisfiability Checking

Contexts are central data structures in Yices that manage assertions and solvers. The typical workflow involves:

1. Creating a context with appropriate configuration
2. Asserting formulas into the context
3. Checking satisfiability
4. If satisfiable, extracting a model

```mermaid
flowchart LR
    Config["Create Context Configuration<br>(yices_new_config)"]
    Context["Create Context<br>(yices_new_context)"]
    Assert["Assert Formulas<br>(yices_assert_formula)"]
    Check["Check Satisfiability<br>(yices_check_context)"]
    Model["Build Model<br>(yices_get_model)"]
    Extract["Extract Values<br>(yices_get_int32_value, etc.)"]
    Free["Free Resources<br>(yices_free_model, yices_free_context)"]
    
    Config --> Context
    Context --> Assert
    Assert --> Check
    Check -->|"STATUS_SAT"| Model
    Model --> Extract
    Extract --> Free
    Check -->|"STATUS_UNSAT"| Free
```

Example of context operations:

```c
// Create a context (with default configuration)
context_t* ctx = yices_new_context(NULL);

// Assert formula
int32_t code = yices_assert_formula(ctx, formula);
if (code < 0) {
    // Handle error
    yices_print_error(stderr);
}

// Check satisfiability
switch (yices_check_context(ctx, NULL)) {
    case STATUS_SAT:
        printf("Formula is satisfiable\n");
        // Build a model...
        break;
    case STATUS_UNSAT:
        printf("Formula is unsatisfiable\n");
        break;
    case STATUS_UNKNOWN:
        printf("Status is unknown\n");
        break;
    default:
        // Handle error
        yices_print_error(stderr);
        break;
}

// Clean up
yices_free_context(ctx);
```

For incremental solving, contexts support push and pop operations:

```c
yices_push(ctx);              // Save current state
yices_assert_formula(ctx, f); // Add more assertions
yices_check_context(ctx, NULL);
yices_pop(ctx);               // Restore previous state
```

Sources: [doc/sphinx/source/context-operations.rst:1-800], [doc/sphinx/source/basic-usage.rst:127-164]

## Context Configuration

Contexts can be configured in various ways to control solver behavior:

| Configuration Aspect | Description | Configuration Functions |
|----------------------|-------------|-------------------------|
| Solver Type | DPLL(T) or MCSAT | `yices_set_config("solver-type", "dpllt"/"mcsat")` |
| Theory Solvers | Egraph, Simplex, BV, Array | `yices_set_config("uf-solver"/"arith-solver"/etc.)` |
| Arithmetic Fragment | IDL, RDL, LRA, LIA, LIRA | `yices_set_config("arith-fragment", "...")` |
| Operating Mode | one-shot, multi-check, push-pop, interactive | `yices_set_config("mode", "...")` |
| Logic | SMT-LIB logic name | `yices_default_config_for_logic(config, "QF_LIA")` |

Example of context configuration:

```c
// Create and configure a context for linear real arithmetic
ctx_config_t* config = yices_new_config();
yices_default_config_for_logic(config, "QF_LRA");
yices_set_config(config, "mode", "push-pop");  // Enable push/pop
context_t* ctx = yices_new_context(config);
yices_free_config(config);
```

For nonlinear arithmetic, MCSAT should be used:

```c
ctx_config_t* config = yices_new_config();
yices_set_config(config, "solver-type", "mcsat");
// Or simply:
yices_default_config_for_logic(config, "QF_NRA");
```

Sources: [doc/sphinx/source/context-operations.rst:35-418]

## Model Construction and Value Extraction

When a context is satisfiable, a model can be constructed and values of terms can be extracted:

```mermaid
flowchart TD
    subgraph "Model Operations"
        Construction["Model Construction<br>(yices_get_model)"]
        ValueExtraction["Value Extraction"]
        
        Construction --> ValueExtraction
        
        ValueExtraction --> BoolValue["Boolean Value<br>(yices_get_bool_value)"]
        ValueExtraction --> IntValue["Integer Value<br>(yices_get_int32_value, yices_get_int64_value)"]
        ValueExtraction --> RatValue["Rational Value<br>(yices_get_rational32_value, yices_get_rational64_value)"]
        ValueExtraction --> BVValue["Bitvector Value<br>(yices_get_bv_value)"]
        ValueExtraction --> ScalarValue["Scalar/Uninterpreted Value<br>(yices_get_scalar_value)"]
        ValueExtraction --> ComplexValue["Complex Values<br>(yices_get_value)"]
    end
```

Example of model operations:

```c
// Build a model
model_t* model = yices_get_model(ctx, 1);  // 1 means keep variable substitutions

// Extract values
int32_t x_val, y_val;
if (yices_get_int32_value(model, x, &x_val) == 0) {
    printf("x = %d\n", x_val);
}
if (yices_get_int32_value(model, y, &y_val) == 0) {
    printf("y = %d\n", y_val);
}

// Print the model
yices_pp_model(stdout, model, 80, 20, 0);

// Clean up
yices_free_model(model);
```

For complex values like tuples and functions, Yices represents values as nodes in a DAG. Functions are provided to explore this DAG and extract values of non-atomic terms.

Sources: [doc/sphinx/source/model-operations.rst:1-450], [doc/sphinx/source/basic-usage.rst:184-220]

## Error Handling

Most functions in the Yices API return a special value (typically a negative integer or `NULL`) to indicate an error. Details about the error are stored in a global error report structure that can be accessed through error reporting functions:

```c
// Check for error after a function call
if (code < 0) {
    // Get the error code
    error_code_t error = yices_error_code();
    
    // Print the error message
    yices_print_error(stderr);
    
    // Or get the error as a string
    char* error_string = yices_error_string();
    printf("Error: %s\n", error_string);
    yices_free_string(error_string);
}
```

Common error codes include:
- `INVALID_TYPE`, `INVALID_TERM`: Invalid type or term argument
- `TYPE_MISMATCH`: Type error in term construction
- `INCOMPATIBLE_TYPES`: Arguments have incompatible types
- `CTX_INVALID_OPERATION`: Invalid operation on a context
- `CTX_OPERATION_NOT_SUPPORTED`: Operation not supported by the context

Sources: [doc/sphinx/source/api-types.rst:664-1032], [doc/sphinx/source/error-reports.rst:1-60]

## Pretty Printing

The API includes functions for pretty-printing terms, types, and models:

| Function | Description |
|----------|-------------|
| `yices_pp_type` | Pretty-prints a type to a stream |
| `yices_pp_term` | Pretty-prints a term to a stream |
| `yices_pp_model` | Pretty-prints a model to a stream |
| `yices_type_to_string` | Converts a type to a string |
| `yices_term_to_string` | Converts a term to a string |
| `yices_model_to_string` | Converts a model to a string |

Pretty-printing functions take parameters that define the display area (width, height, offset):

```c
// Print a term with display area 80 columns x 20 lines, offset 0
yices_pp_term(stdout, term, 80, 20, 0);

// Or get the term as a string
char* term_str = yices_term_to_string(term, 80, 20, 0);
printf("%s\n", term_str);
yices_free_string(term_str);
```

Sources: [doc/sphinx/source/pretty-printing.rst:1-200]

## Complete Usage Example

Here's a complete example demonstrating the core functionality of the C API:

```c
#include <stdio.h>
#include <yices.h>

int main(void) {
    // Initialize Yices
    yices_init();
    
    // Create types
    type_t int_type = yices_int_type();
    
    // Create variables
    term_t x = yices_new_uninterpreted_term(int_type);
    term_t y = yices_new_uninterpreted_term(int_type);
    yices_set_term_name(x, "x");
    yices_set_term_name(y, "y");
    
    // Create formula: x ≥ 0 ∧ y ≥ 0 ∧ x + y = 100
    term_t formula = yices_and3(
        yices_arith_geq0_atom(x),
        yices_arith_geq0_atom(y),
        yices_arith_eq_atom(yices_add(x, y), yices_int32(100))
    );
    
    // Create context and assert formula
    context_t* ctx = yices_new_context(NULL);
    yices_assert_formula(ctx, formula);
    
    // Check satisfiability
    smt_status_t status = yices_check_context(ctx, NULL);
    if (status == STATUS_SAT) {
        printf("Formula is satisfiable\n");
        
        // Build model and extract values
        model_t* model = yices_get_model(ctx, 1);
        yices_pp_model(stdout, model, 80, 20, 0);
        
        int32_t x_val, y_val;
        if (yices_get_int32_value(model, x, &x_val) == 0) {
            printf("x = %d\n", x_val);
        }
        if (yices_get_int32_value(model, y, &y_val) == 0) {
            printf("y = %d\n", y_val);
        }
        
        yices_free_model(model);
    } else if (status == STATUS_UNSAT) {
        printf("Formula is unsatisfiable\n");
    } else {
        printf("Status is unknown or error occurred\n");
        yices_print_error(stderr);
    }
    
    // Clean up
    yices_free_context(ctx);
    yices_exit();
    
    return 0;
}
```

Sources: [doc/sphinx/source/basic-usage.rst:1-270]

## Summary

The Yices C API provides a comprehensive set of functions for constructing terms and types, creating contexts, asserting formulas, checking satisfiability, and extracting models. The API follows a consistent pattern where most functions return a special value to indicate errors, and details about the error can be obtained through error reporting functions.

The primary workflow involves:
1. Initialize Yices
2. Construct terms and types
3. Create and configure a context
4. Assert formulas in the context
5. Check satisfiability
6. If satisfiable, extract a model
7. Clean up resources

The C API is designed to be efficient and easy to use, making it a solid foundation for building SMT-based applications.

---

# Page: SMT-LIB 2.0 Interface

# SMT-LIB 2.0 Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/exists_forall/ef_client.c](src/exists_forall/ef_client.c)
- [src/exists_forall/ef_client.h](src/exists_forall/ef_client.h)
- [src/frontend/smt2/smt2_commands.c](src/frontend/smt2/smt2_commands.c)
- [src/frontend/smt2/smt2_commands.h](src/frontend/smt2/smt2_commands.h)
- [src/frontend/yices/yices_reval.c](src/frontend/yices/yices_reval.c)
- [src/frontend/yices_smt.c](src/frontend/yices_smt.c)
- [src/frontend/yices_smt2.c](src/frontend/yices_smt2.c)
- [src/frontend/yices_smtcomp.c](src/frontend/yices_smtcomp.c)
- [src/utils/error.c](src/utils/error.c)
- [src/utils/error.h](src/utils/error.h)

</details>



The SMT-LIB 2.0 interface in Yices2 provides support for the standardized SMT-LIB version 2.0 input language, enabling users to interact with the Yices SMT solver using a standard syntax. This interface handles parsing and executing SMT-LIB 2.0 commands, managing solver state, and reporting results according to SMT-LIB standards. For information about the native Yices language interface, see [Yices Language Interface](#7.3).

## Overview

The SMT-LIB 2.0 interface is implemented as a frontend to the Yices solver core. It processes input conforming to the SMT-LIB 2.0 specification, converting it to Yices's internal representations, and then interacts with the Yices solving engine to check satisfiability, construct models, and perform other requested operations.

Key features of the SMT-LIB 2.0 interface include:

- Support for the full SMT-LIB 2.0 command set
- Incremental solving with push/pop operations
- Model generation and query capabilities
- Unsat core extraction
- Integration with all of Yices's solving capabilities

```mermaid
flowchart TD
    Input["SMT-LIB 2.0 Input"] --> Parser["SMT-LIB 2.0 Parser"]
    Parser --> CommandProc["Command Processor"]
    CommandProc --> TermStack["Term Stack"]
    CommandProc --> Context["Yices Context"]
    
    Context --> Core["Solver Core"]
    Core --> Result["Result (sat/unsat/unknown)"]
    Context --> Model["Model (if sat)"]
    
    subgraph "SMT-LIB 2.0 Interface"
        Parser
        CommandProc
        TermStack
    end
    
    subgraph "Yices Core"
        Context
        Core
        Model
    end
```

Sources: [src/frontend/smt2/smt2_commands.c:18-61](). [src/frontend/yices_smt2.c:19-22]().

## Architecture

The SMT-LIB 2.0 interface consists of several key components:

1. **Lexer and Parser** - Parse SMT-LIB 2.0 syntax into internal representations
2. **Command Processor** - Execute SMT-LIB commands and manage solver state  
3. **Term Stack** - Build and manage terms during parsing
4. **Context Interface** - Connect to the Yices solving context
5. **Global State** - Maintain the interface state across commands

```mermaid
graph TD
    subgraph "Frontend Components"
        Lexer["SMT2 Lexer"] --> Parser["SMT2 Parser"]
        Parser --> Stack["Term Stack"]
        Stack --> Commands["SMT2 Command Processor"]
    end
    
    subgraph "Global State"
        Globals["__smt2_globals"]
        PushPopStack["SMT2 Stack<br>(push/pop state)"]
        TermNames["Name Stacks<br>(term/type/macro names)"]
        Attributes["Attribute Table"]
    end
    
    subgraph "Yices Core"
        Context["Yices Context"]
        Model["Model"]
        Logic["Logic Fragment"]
    end
    
    Commands --> Globals
    Globals --> PushPopStack
    Globals --> TermNames
    Globals --> Attributes
    Globals --> Context
    Context --> Model
    Globals --> Logic
```

Sources: [src/frontend/smt2/smt2_commands.h:20-37](). [src/frontend/smt2/smt2_commands.c:740-756]().

## Global State Management

The SMT-LIB 2.0 interface maintains its state in a global structure called `__smt2_globals` which contains all the necessary information for processing commands and maintaining solver state between commands.

Key components of the global state:

| Component | Purpose |
|-----------|---------|
| `logic_code` | Current SMT-LIB logic being used |
| `benchmark_mode` | Whether running in benchmark or incremental mode |
| `ctx` | Pointer to Yices solving context |
| `model` | Current model (if available) |
| `stack` | Push/pop stack for scoping |
| `term_names`, `type_names`, `macro_names` | Stacks to track declarations |
| `named_bools`, `named_asserts` | Stacks for named assertions (unsat core) |
| `assertions` | Vector of asserted formulas (for delayed processing) |
| `unsat_core`, `unsat_assumptions` | For unsat core extraction |

The interface operates in different modes:

- **Benchmark Mode**: Optimized for a set of declarations/assertions followed by a single check-sat
- **Incremental Mode**: Supports push/pop and multiple check-sat operations

Sources: [src/frontend/smt2/smt2_commands.h:336-464](). [src/frontend/smt2/smt2_commands.c:740-756]().

## Push/Pop State Management

SMT-LIB 2.0 supports scoped operations through push/pop commands. The Yices implementation uses several data structures to track declarations and support reverting to previous states when pop is called.

```mermaid
graph TD
    Push["(push n)"] --> Stack["smt2_stack_t<br>Track multiplicity and declaration counts"]
    Push --> Context["Context push"]
    
    Pop["(pop n)"] --> StackPop["smt2_stack_pop<br>Retrieve scope info"]
    StackPop --> TermPop["smt2_pop_term_names<br>Remove term declarations"]
    StackPop --> TypePop["smt2_pop_type_names<br>Remove type declarations"]
    StackPop --> MacroPop["smt2_pop_macro_names<br>Remove macro declarations"]
    StackPop --> ContextPop["Context pop"]
    
    subgraph "Name Stacks"
        TermNames["term_names<br>(term declarations)"]
        TypeNames["type_names<br>(type declarations)"]
        MacroNames["macro_names<br>(constructor declarations)"]
    end
    
    TermPop --> TermNames
    TypePop --> TypeNames
    MacroPop --> MacroNames
```

Each push/pop operation records:
- Multiplicity (`n` for push n)
- Term declarations count
- Type declarations count
- Macro declarations count
- Named boolean terms
- Named assertions

When a pop operation is performed, the interface removes the appropriate declarations from each name stack and restores the solver state to the previous level.

Sources: [src/frontend/smt2/smt2_commands.c:319-471](). [src/frontend/smt2/smt2_commands.c:510-615]().

## Command Processing Flow

When SMT-LIB 2.0 commands are processed, they go through several stages from input to execution:

```mermaid
sequenceDiagram
    participant Input as "SMT-LIB Input"
    participant Lexer as "SMT2 Lexer"
    participant Parser as "SMT2 Parser"
    participant Stack as "Term Stack"
    participant Commands as "Command Processor"
    participant Context as "Yices Context"
    
    Input->>Lexer: Raw text input
    Lexer->>Parser: Tokens
    Parser->>Stack: S-expressions
    Stack->>Commands: Command with arguments
    Commands->>Context: Yices API calls
    Context-->>Commands: Results
    Commands-->>Input: Output (success/sat/unsat/model)
```

Most SMT-LIB 2.0 commands map to functions in the command processor:

1. **Initialization Commands**:
   - `set-logic` - Sets the logic fragment to use
   - `set-option` - Sets solver and output options
   - `set-info` - Sets metadata for the problem

2. **Definition Commands**:
   - `declare-sort` - Declares uninterpreted sorts
   - `define-sort` - Defines new sorts
   - `declare-fun` - Declares function symbols
   - `define-fun` - Defines new functions

3. **Assertion Commands**:
   - `assert` - Adds a formula to the assertion stack
   - `push` - Pushes a new scope level
   - `pop` - Reverts to a previous scope

4. **Query Commands**:
   - `check-sat` - Checks satisfiability
   - `get-model` - Retrieves model if satisfiable
   - `get-value` - Retrieves specific term values
   - `get-unsat-core` - Retrieves unsatisfiable core

Sources: [src/frontend/smt2/smt2_commands.c:18-61](). [src/frontend/yices_smt2.c:19-22]().

## Command Implementation

The SMT-LIB 2.0 commands are implemented in the file `smt2_commands.c`. Each command is mapped to a function that processes the command and updates the solver state accordingly.

Here's how core commands are implemented:

### Assert Command

The `assert` command adds a formula to the assertion set. Depending on the mode:
- In benchmark mode, assertions are stored for later processing
- In incremental mode, assertions are processed immediately

```mermaid
flowchart TD
    Assert["(assert formula)"] --> Mode{"Mode?"}
    Mode -->|"Benchmark"| Store["Store in assertions vector"]
    Mode -->|"Incremental"| Process["Process assertion immediately"]
    Process --> Context["Update context state"]
    Store --> Delayed["Processed on check-sat"]
```

Sources: [src/frontend/smt2/smt2_commands.c:740-756]().

### Check-Sat Command

The `check-sat` command verifies satisfiability of the current assertion set:

```mermaid
flowchart TD
    CheckSat["(check-sat)"] --> BenchmarkMode{"Benchmark mode?"}
    
    BenchmarkMode -->|"Yes"| ProcessDelayed["Process delayed assertions"]
    BenchmarkMode -->|"No"| DirectCheck["Direct context check"]
    
    ProcessDelayed --> CT["Check context with timeout"]
    DirectCheck --> CT
    
    CT --> Result{"Result?"}
    Result -->|"SAT"| SAT["sat + build model"]
    Result -->|"UNSAT"| UNSAT["unsat"]
    Result -->|"UNKNOWN"| UNKNOWN["unknown"]
```

The command processor also handles variations like `check-sat-assuming` for assumption-based solving.

Sources: [src/frontend/smt2/smt2_commands.c:657-717]().

### Model Queries

The SMT-LIB 2.0 interface supports model retrieval commands:

```mermaid
flowchart TD
    GetModel["(get-model)"] --> CheckSAT{"Is SAT?"}
    GetValue["(get-value terms)"] --> CheckSAT
    
    CheckSAT -->|"No"| Error["Error: no model available"]
    CheckSAT -->|"Yes"| BuildModel["Access/build model"]
    
    BuildModel --> Format{"Output format?"}
    Format -->|"SMT2"| SMTFormat["SMT-LIB format output"]
    Format -->|"Yices"| YicesFormat["Yices native format output"]
```

Sources: [src/frontend/smt2/smt2_commands.c:740-756]().

## Integration with Yices Core

The SMT-LIB 2.0 interface connects to the Yices solving engine through the context API. This connection involves:

1. **Context Configuration**: Setting up the appropriate logic fragment and solver options
2. **Term Translation**: Converting SMT-LIB terms to Yices internal terms
3. **Command Execution**: Mapping SMT-LIB commands to Yices API calls
4. **Result Processing**: Formatting results according to SMT-LIB standards

```mermaid
graph TD
    subgraph "SMT-LIB 2.0 Interface"
        Parser["Parser"]
        Commands["Command Processor"]
        TermStack["Term Stack"]
    end
    
    subgraph "Yices API"
        YicesAPI["Yices C API"]
    end
    
    subgraph "Yices Core"
        Context["Context Manager"]
        TermManager["Term Manager"]
        TypeSystem["Type System"]
        Solvers["Theory Solvers"]
    end
    
    Parser --> TermStack
    TermStack --> Commands
    Commands --> YicesAPI
    YicesAPI --> Context
    Context --> TermManager
    Context --> TypeSystem
    Context --> Solvers
```

Sources: [src/frontend/smt2/smt2_commands.c:39-41](). [src/frontend/smt2/smt2_commands.h:484-548]().

## Error Handling

The SMT-LIB 2.0 interface provides comprehensive error handling, reporting errors according to the SMT-LIB standard format:

```
(error "error message")
```

The interface handles several types of errors:

1. **Syntax Errors**: Problems with the SMT-LIB syntax
2. **Type Errors**: Type mismatches in terms
3. **Undeclared Symbol Errors**: Use of undeclared names
4. **Logic Fragment Errors**: Operations not supported by the current logic
5. **Context Errors**: Problems from the Yices context

When errors occur, they are reported with line and column information when available.

Sources: [src/frontend/smt2/smt2_commands.c:832-844](). [src/frontend/smt2/smt2_commands.c:878-936]().

## Command Line Interface

Yices provides a dedicated executable `yices-smt2` for processing SMT-LIB 2.0 input. This executable supports various command-line options:

| Option | Description |
|--------|-------------|
| `--version` | Show version information |
| `--help` | Display help message |
| `--verbosity=<level>` | Set verbosity level |
| `--timeout=<seconds>` | Set a timeout for solving |
| `--incremental` | Enable incremental solving mode |
| `--interactive` | Run in interactive mode |
| `--mcsat` | Use the MCSat solver |
| `--dimacs=<file>` | Bitblast and export to DIMACS format |
| `--nthreads=<n>` | Use multithreaded solving with n threads |

The executable can read from standard input or from a file, making it suitable for both interactive use and batch processing.

Sources: [src/frontend/yices_smt2.c:266-291](). [src/frontend/yices_smt2.c:378-606]().

## Conclusion

The SMT-LIB 2.0 interface in Yices provides a standards-compliant interface to the powerful Yices solving engine. It supports the full range of SMT-LIB 2.0 commands, multiple operational modes, and extensive error reporting. The interface implementation carefully manages the state of the solver through commands like push and pop, tracks declarations at different scoping levels, and provides various output options for models and unsatisfiable cores.

This interface makes Yices accessible to users familiar with the standard SMT-LIB language and tools without requiring knowledge of the Yices native language.

---

# Page: Yices Language Interface

# Yices Language Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/YICES-LANGUAGE](doc/YICES-LANGUAGE)
- [doc/manual/manual.bib](doc/manual/manual.bib)
- [doc/manual/manual.tex](doc/manual/manual.tex)
- [doc/manual/toplevel-arch.pdf](doc/manual/toplevel-arch.pdf)
- [doc/manual/toplevel-arch.svg](doc/manual/toplevel-arch.svg)
- [doc/manual/yices2-arch.pdf](doc/manual/yices2-arch.pdf)
- [doc/manual/yices2-arch.svg](doc/manual/yices2-arch.svg)
- [src/exists_forall/ef_client.c](src/exists_forall/ef_client.c)
- [src/exists_forall/ef_client.h](src/exists_forall/ef_client.h)
- [src/frontend/smt2/smt2_commands.c](src/frontend/smt2/smt2_commands.c)
- [src/frontend/smt2/smt2_commands.h](src/frontend/smt2/smt2_commands.h)
- [src/frontend/yices/yices_reval.c](src/frontend/yices/yices_reval.c)
- [src/frontend/yices_smt.c](src/frontend/yices_smt.c)
- [src/frontend/yices_smt2.c](src/frontend/yices_smt2.c)
- [src/frontend/yices_smtcomp.c](src/frontend/yices_smtcomp.c)
- [src/utils/error.c](src/utils/error.c)
- [src/utils/error.h](src/utils/error.h)

</details>



The Yices Language Interface is the native input language for the Yices SMT solver. This frontend allows users to interact with the solver using Yices's own specification language, which provides a type-rich and concise syntax for defining and solving satisfiability problems. This page explains the syntax, features, and implementation of the Yices language interface. For information about the SMT-LIB interfaces, see [SMT-LIB 2.0 Interface](#7.2) and for programmatic access, see [C API](#7.1).

## Language Overview

The Yices language is a typed logic designed for expressing satisfiability problems efficiently. It offers built-in types, operations, and commands for defining and manipulating logical formulas.

Diagram: Yices Language Processing Pipeline

```mermaid
flowchart TD
    Input["Input Text"] --> Lexer["Lexical Analysis"]
    Lexer --> Parser["Parsing"]
    Parser --> TermStack["Term Construction"]
    TermStack --> CommandExec["Command Execution"]
    CommandExec --> Context["Context Manipulation"]
    CommandExec --> Model["Model Generation (if SAT)"]
    Context --> Result["Result"]
    Model --> Result

    classDef default fill:white,stroke:black,stroke-width:1px;
```

Sources: [src/frontend/yices/yices_reval.c:100-180](), [src/frontend/yices/yices_lexer.c](), [src/frontend/yices/yices_parser.c]()

### Type System

Yices supports the following types:

| Type Category | Syntax | Description |
|---------------|--------|-------------|
| Basic Types | `bool`, `int`, `real` | Boolean, integer, and real types |
| Bitvector Type | `(bitvector k)` | Fixed-width bit vectors of size k |
| Uninterpreted Type | `(define-type T)` | User-declared types with no constraints |
| Scalar Type | `(define-type T (scalar e1 ... en))` | Finite enumeration types |
| Tuple Type | `(tuple τ1 ... τn)` | Compound types with n components |
| Function Type | `(-> τ1 ... τn σ)` | Function from τ1×...×τn to σ |

Sources: [doc/YICES-LANGUAGE:203-237](), [doc/manual/manual.tex:882-915]()

### Expression Syntax

Expressions in Yices include:

- **Boolean operations**: `true`, `false`, `and`, `or`, `not`, `xor`, `<=>`, `=>`
- **Arithmetic operations**: `+`, `-`, `*`, `/`, `^`, `<`, `<=`, `>`, `>=`
- **Bitvector operations**: `bv-add`, `bv-sub`, `bv-mul`, `bv-not`, etc.
- **Tuple operations**: `mk-tuple`, `select`, `tuple-update`
- **Function application**: `(f x1 ... xn)` or `(update f (arg1 ... argn) value)`
- **Quantifiers**: `forall`, `exists`, `lambda`
- **Let-bindings**: `(let ((x1 e1) ... (xn en)) body)`

Sources: [doc/YICES-LANGUAGE:160-185](), [doc/manual/manual.tex:916-995]()

## Command Structure

Diagram: Yices Commands

```mermaid
flowchart TD
    Commands["Yices Commands"] --> TypeDefs["Type Definitions\n(define-type)"]
    Commands --> TermDefs["Term Definitions\n(define)"]
    Commands --> Assertions["Assertions\n(assert)"]
    Commands --> Checking["Satisfiability Checking\n(check, ef-solve)"]
    Commands --> StackMgmt["Stack Management\n(push, pop)"]
    Commands --> ModelCmd["Model Commands\n(show-model, eval)"]
    Commands --> ParamCmd["Parameter Commands\n(set-param)"]
    Commands --> Utilities["Utilities\n(echo, help, dump-context)"]
    
    classDef default fill:white,stroke:black,stroke-width:1px;
```

Sources: [doc/YICES-LANGUAGE:108-142](), [src/frontend/yices/yices_reval.c:200-270]()

### Key Commands

The Yices language supports the following commands:

| Command | Syntax | Description |
|---------|--------|-------------|
| Type Definition | `(define-type name [typedef])` | Declare/define a new type |
| Term Definition | `(define symbol :: type [expression])` | Define a constant or function |
| Assertion | `(assert expression [name])` | Assert a formula (optionally with a name) |
| Check | `(check)` | Check satisfiability of assertions |
| Check Assuming | `(check-assuming assumptions)` | Check with additional assumptions |
| EF-Solve | `(ef-solve)` | Solve exists-forall problems |
| Push | `(push)` | Save the current context |
| Pop | `(pop)` | Restore the previous context |
| Show Model | `(show-model)` | Display model if satisfiable |
| Evaluate | `(eval expression)` | Evaluate expression in the current model |
| Set Parameter | `(set-param name value)` | Set solver parameter |

Sources: [doc/YICES-LANGUAGE:108-142](), [src/frontend/yices/yices_reval.c:400-500]()

## Implementation Architecture

The Yices language interface integrates with the core solver components as follows:

Diagram: Interface Integration

```mermaid
flowchart TD
    User["User/Application"] --> YicesLang["Yices Language Interface\n(yices_reval.c)"]
    User --> SMT2["SMT-LIB 2.0 Interface\n(smt2_commands.c)"]
    User --> SMT1["SMT-LIB 1.2 Interface"]
    
    YicesLang --> ContextMgr["Context Manager"]
    SMT2 --> ContextMgr
    SMT1 --> ContextMgr
    
    ContextMgr --> TermManager["Term Manager"]
    ContextMgr --> TypeSystem["Type System"]
    ContextMgr --> SolverCore["Solver Core"]
    
    SolverCore --> CDCL["CDCL SAT Solver"]
    SolverCore --> MCSAT["MCSAT Solver"]
    SolverCore --> EFSolver["Exists/Forall Solver\n(ef_client.c)"]
    
    CDCL <--> TheorySolvers["Theory Solvers"]
    MCSAT <--> Plugins["MCSAT Plugins"]
    
    classDef default fill:white,stroke:black,stroke-width:1px;
```

Sources: [src/frontend/yices/yices_reval.c:90-180](), [src/frontend/yices_smt2.c:90-150](), [src/exists_forall/ef_client.c:40-65]()

### Key Components

The Yices language interface consists of several core components:

1. **Lexer** (`yices_lexer.c`): Tokenizes input text into symbols, keywords, numbers, etc.
2. **Parser** (`yices_parser.c`): Parses tokens into abstract syntax tree structures.
3. **Term Stack** (`yices_tstack_ops.c`): Builds internal term representations from parsed structures.
4. **Read-Eval Loop** (`yices_reval.c`): Processes commands and manages the solver state.
5. **Context Manager**: Interfaces with the solver core to manipulate the context.

Sources: [src/frontend/yices/yices_reval.c:164-169](), [src/frontend/yices/yices_lexer.c](), [src/frontend/yices/yices_parser.c]()

## Execution Modes

The Yices language interface supports several execution modes that can be set via command-line options:

| Mode | Description | Context Flag |
|------|-------------|--------------|
| One-Shot | Only one call to `check` allowed; no assertions after checking | `CTX_MODE_ONECHECK` |
| Multi-Check | Multiple calls to `check` allowed; assertions can be added between checks | `CTX_MODE_MULTICHECKS` |
| Push-Pop | Like Multi-Check but with support for `push` and `pop` commands | `CTX_MODE_PUSHPOP` |
| Interactive | Like Push-Pop; restores context to clean state if `check` is interrupted | `CTX_MODE_INTERACTIVE` |
| EF | Enables the exists/forall solver with the `ef-solve` command | `efmode` flag |

Sources: [src/frontend/yices/yices_reval.c:371-394](), [src/frontend/yices/yices_reval.c:666-704]()

## Advanced Features

### Exists/Forall Solving

The Yices language interface provides support for solving exists/forall problems through the `ef-solve` command. This feature leverages the `ef_client` component to analyze and solve quantified formulas.

```mermaid
flowchart TD
    EFSolve["ef-solve command"] --> EFClient["ef_client\n(ef_client.c)"]
    EFClient --> EFAnalyzer["ef_analyzer\n(ef_analyze.c)"]
    EFClient --> EFSolver["ef_solver\n(efsolver.c)"]
    EFAnalyzer --> EFProblem["ef_prob\n(Problem Construction)"]
    EFProblem --> EFSolver
    EFSolver --> Status["Satisfiability Result"]
    EFSolver --> Model["Model (if SAT)"]
    
    classDef default fill:white,stroke:black,stroke-width:1px;
```

Sources: [src/exists_forall/ef_client.c:144-181](), [src/exists_forall/ef_client.h:36-108]()

### Model Inspection

The Yices language interface provides rich capabilities for inspecting satisfiable models:

- `(show-model)`: Displays all variable assignments in the model
- `(show-reduced-model)`: Displays model containing only relevant variables
- `(eval expression)`: Evaluates an expression in the current model

Sources: [src/frontend/yices/yices_reval.c:570-620](), [doc/YICES-LANGUAGE:122-126]()

## Comparison with Other Interfaces

The Yices language interface offers several advantages compared to the SMT-LIB interfaces:

| Feature | Yices Language | SMT-LIB 2.0 |
|---------|---------------|-------------|
| Syntax | More concise | More verbose |
| Type System | Rich (tuples, scalars) | Limited |
| Commands | Yices-specific | Standard |
| Exists/Forall | Direct support via `ef-solve` | Limited |
| Model Inspection | Rich commands | Basic commands |

Sources: [doc/manual/manual.tex:210-224](), [src/frontend/yices/yices_reval.c](), [src/frontend/smt2/smt2_commands.c]()

## Lexical Structure

The Yices language has the following lexical elements:

- **Comments**: Start with `;` and extend to the end of the line
- **Symbols**: Identifiers that don't start with a digit and aren't reserved keywords
- **Strings**: Enclosed in double quotes with C-style escape sequences
- **Numbers**: Integers, rationals (`n/m`), and floating-point numbers
- **Bitvector literals**: Binary (`0b...`) or hexadecimal (`0x...`) notation

Sources: [doc/YICES-LANGUAGE:27-67](), [doc/manual/manual.tex:1020-1055]()

## Command Line Usage

The `yices` executable that implements the Yices language interface supports various command-line options:

| Option | Description |
|--------|-------------|
| `--logic=<name>` | Configure for a specific SMT-LIB logic |
| `--arith-solver=<solver>` | Select arithmetic solver (simplex, floyd-warshall, auto) |
| `--mode=<mode>` | Set execution mode (one-shot, multi-checks, push-pop, interactive, ef) |
| `--mcsat` | Force use of the MC-SAT solver |
| `--verbosity=<level>` | Set verbosity level |

Sources: [src/frontend/yices/yices_reval.c:269-294](), [src/frontend/yices/yices_reval.c:407-450]()

## Summary

The Yices Language Interface provides a powerful and flexible way to interact with the Yices SMT solver using a concise, type-rich specification language. It supports a wide range of types, expressions, and commands, and offers advanced features such as exists/forall solving and rich model inspection capabilities. The interface is implemented through a pipeline of lexical analysis, parsing, term construction, and command execution components that integrate with the core solver architecture.