<!-- source: DeepWiki mcp.deepwiki.com · repo snap-stanford/snap · page 2 Building and Testing · fetched 2026-11-19 -->

# Building and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Credits.txt](Credits.txt)
- [Makefile](Makefile)
- [Makefile.config](Makefile.config)
- [ReadMe.txt](ReadMe.txt)
- [Release.txt](Release.txt)
- [contrib/ReadMe.txt](contrib/ReadMe.txt)
- [examples/Makefile](examples/Makefile)
- [examples/ReadMe.txt](examples/ReadMe.txt)
- [examples/localmotifcluster/C-elegans-frontal.txt](examples/localmotifcluster/C-elegans-frontal.txt)
- [examples/localmotifcluster/Makefile](examples/localmotifcluster/Makefile)
- [examples/localmotifcluster/Makefile.ex](examples/localmotifcluster/Makefile.ex)
- [examples/localmotifcluster/ReadMe.txt](examples/localmotifcluster/ReadMe.txt)
- [examples/localmotifcluster/localmotifclustermain.cpp](examples/localmotifcluster/localmotifclustermain.cpp)
- [examples/localmotifcluster/localmotifclustermain.vcxproj](examples/localmotifcluster/localmotifclustermain.vcxproj)
- [examples/localmotifcluster/stdafx.cpp](examples/localmotifcluster/stdafx.cpp)
- [examples/localmotifcluster/stdafx.h](examples/localmotifcluster/stdafx.h)
- [examples/snap-examples.xcodeproj/project.pbxproj](examples/snap-examples.xcodeproj/project.pbxproj)
- [examples/snap-examples.xcodeproj/project.xcworkspace/contents.xcworkspacedata](examples/snap-examples.xcodeproj/project.xcworkspace/contents.xcworkspacedata)
- [test/Makefile](test/Makefile)
- [test/snap-test.xcodeproj/project.pbxproj](test/snap-test.xcodeproj/project.pbxproj)
- [test/test-file.cpp](test/test-file.cpp)
- [tutorials/Makefile](tutorials/Makefile)

</details>



This page explains how to compile SNAP on Linux, macOS, and Windows; describes the Makefile structure and platform-specific compiler flags; covers OpenMP handling; and explains how to run the unit test suite. For an overview of what each source directory contains, see [Repository Structure](#1.1).

---

## Prerequisites

| Dependency | Purpose | Required |
|---|---|---|
| `g++` (GCC) | C++ compiler | Yes (Linux, macOS with GCC, Cygwin) |
| Microsoft Visual Studio 2019+ | C++ compiler | Yes (Windows native) |
| Google Test (`libgtest`) | Unit test framework | Only for `test/` |
| GnuPlot | Plot generation | Some examples only |
| GraphViz | Graph visualization | Some examples only |
| ARPACK | Sparse eigenvalue routines | `motifcluster` only |

---

## Build System Architecture

All Makefiles in the repository include `Makefile.config` to share a common set of variables and compiler flags. The central library artifact is `snap-core/Snap.o`, a single compiled object file that every executable links against.

**Build dependency diagram:**

```mermaid
graph TD
    MC["Makefile.config"]
    SCMK["snap-core/Makefile"]
    TMAIN["Makefile (root)"]
    EXMK["examples/Makefile"]
    TUTMK["tutorials/Makefile"]
    TESTMK["test/Makefile"]
    SNAPO["snap-core/Snap.o"]
    EXE["example binaries\n(Release/)"]
    TUTBIN["tutorial binaries"]
    TESTBIN["test/run-all-tests"]

    MC --> SCMK
    MC --> EXMK
    MC --> TUTMK
    MC --> TESTMK
    SCMK --> SNAPO
    SNAPO --> EXE
    SNAPO --> TUTBIN
    SNAPO --> TESTBIN
    TMAIN --> SCMK
    TMAIN --> EXMK
    EXMK --> EXE
    TUTMK --> TUTBIN
    TESTMK --> TESTBIN
```

Sources: [Makefile:1-20](), [test/Makefile:1-76](), [tutorials/Makefile:1-36](), [examples/Makefile:1-106]()

---

## Global Configuration: `Makefile.config`

[Makefile.config:1-74]() is the single source of truth for all compiler flags and directory paths.

### Directory Variables

| Variable | Value | Resolved Path (from subdirectory) |
|---|---|---|
| `GLIB` | `glib-core` | — |
| `SNAP` | `snap-core` | — |
| `GLIBADV` | `glib-adv` | — |
| `SNAPADV` | `snap-adv` | — |
| `SNAPEXP` | `snap-exp` | — |
| `CGLIB` | `../$(GLIB)` | Used from `test/`, `tutorials/` |
| `CSNAP` | `../$(SNAP)` | Used from `test/`, `tutorials/` |
| `EXGLIB` | `../../$(GLIB)` | Used from `examples/*/` |
| `EXSNAP` | `../../$(SNAP)` | Used from `examples/*/` |

---

## Platform-Specific Compiler Flags

Platform is detected at build time via `$(shell uname)` in `Makefile.config`.

```mermaid
flowchart TD
    UNAME["uname result"]
    LINUX["Linux"]
    DARWIN["Darwin (macOS)"]
    CYGWIN["Cygwin"]

    UNAME --> LINUX
    UNAME --> DARWIN
    UNAME --> CYGWIN

    LINUX --> L1["-std=c++98 -Wall"]
    LINUX --> L2["-O3 -DNDEBUG -fopenmp"]
    LINUX --> L3["LIBS += -lrt"]
    LINUX --> L4["CXXOPENMP = (empty, OMP already in CXXFLAGS)"]

    DARWIN --> D_CHECK["detect clang vs GCC\nvia g++ -v | grep clang"]
    D_CHECK --> D_CLANG["LLVM or clang"]
    D_CHECK --> D_GCC["other (GCC)"]
    D_CLANG --> D1["-std=c++98 -Wall -Wno-unknown-pragmas"]
    D_CLANG --> D2["-O3 -DNDEBUG -DNOMP"]
    D_CLANG --> D3["CXXOPENMP = (empty)"]
    D_GCC --> D4["-std=c++98 -Wall -Wno-unknown-pragmas"]
    D_GCC --> D5["-O3 -DNDEBUG -fopenmp"]

    CYGWIN --> C1["-Wall -D__STDC_LIMIT_MACROS"]
    CYGWIN --> C2["-O3 -DNDEBUG"]
    CYGWIN --> C3["CXXOPENMP = -fopenmp"]
    CYGWIN --> C4["LDFLAGS += -fopenmp"]
```

Sources: [Makefile.config:22-73]()

### Key Preprocessor Flags

| Flag | Platform | Effect |
|---|---|---|
| `-DNDEBUG` | All | Disables assertions in production builds |
| `-DNOMP` | macOS with Clang | Disables all OpenMP code paths |
| `-fopenmp` | Linux, GCC on macOS, Cygwin | Enables OpenMP parallelism |
| `-D__STDC_LIMIT_MACROS` | Cygwin | Exposes integer limit macros |
| `-lrt` | Linux | Links POSIX real-time extensions |

### OpenMP Notes

On macOS, the system `g++` is typically an alias for Clang/LLVM, which does not include OpenMP support. The Makefile detects this by checking `g++ -v 2>&1 | grep clang`. When Clang is detected, `-DNOMP` is defined, which disables OpenMP `#pragma omp` directives inside the SNAP source. When a real GCC compiler is present on macOS, `-fopenmp` is included in `CXXFLAGS` directly (not in `CXXOPENMP`).

The `CXXOPENMP` variable is an optional additive flag. In `test/Makefile`, it is appended via `CXXFLAGS += $(CXXOPENMP)` [test/Makefile:15]().

---

## Building the Library

The root `Makefile` orchestrates the full build:

```
make all       # builds snap-core, then all examples
make test      # compiles and runs the unit test suite
make clean     # cleans snap-core, examples, test, and tutorials
```

[Makefile:1-20]()

The `snap-core` directory compiles all its source files into `snap-core/Snap.o`. Every other target in the repo depends on this object file.

### Building Examples

```
cd examples
make all       # builds all example binaries into Release/
make clean
```

[examples/Makefile:1-106]()

Most examples are built by default. The `motifcluster` example is excluded because it requires ARPACK [examples/Makefile:37-38]():

```
# 'motifcluster' compilation skipped by default, it requires ARPACK
#$(MAKE) -C motifcluster
```

### Building Tutorials

```
cd tutorials
make all       # builds all demo-* tutorial binaries
make clean
```

[tutorials/Makefile:1-36]()

Each tutorial binary depends on `$(CSNAP)/Snap.o`. If `snap-core/Snap.o` does not exist, the tutorials Makefile triggers its compilation automatically via the rule at [tutorials/Makefile:29-30]().

---

## Unit Test Suite

The test suite is located in `test/` and uses Google Test as its framework.

### Setup

Install Google Test and ensure `libgtest` is available for linking. The test `Makefile` links with `-lgtest` [test/Makefile:16](). On systems where Google Test is installed in a non-standard location (e.g., Anaconda), a static library path can be substituted:

```
#LIBS += $(HOME)/miniconda3/lib/libgtest.a
```

[test/Makefile:18]()

### Running Tests

```
cd test
make run       # compiles and executes run-all-tests
```

`make run` is an alias for `make test`, which builds the `run-all-tests` binary and executes it [test/Makefile:55-68]().

### Test Sources

The test binary `run-all-tests` is built from the following source files:

**Graph type tests:**

| File | Tests |
|---|---|
| `test-TUNGraph.cpp` | `TUNGraph` (undirected) |
| `test-TNGraph.cpp` | `TNGraph` (directed) |
| `test-TNEGraph.cpp` | `TNEGraph` (directed multigraph) |
| `test-TNEANet.cpp` | `TNEANet` (attributed network) |
| `test-TMMNet.cpp` | `TMMNet` (multimodal) |
| `test-TModeNet.cpp` | `TModeNet` |
| `test-TCrossNet.cpp` | `TCrossNet` |
| `test-multimodal.cpp` | Multimodal graph operations |
| `test-TNodeNet.cpp` | `TNodeNet` |
| `test-TNodeEDatNet.cpp` | `TNodeEDatNet` |
| `test-TNodeEdgeNet.cpp` | `TNodeEdgeNet` |
| `test-TUndirNet.cpp` | `TUndirNet` |
| `test-TDirNet.cpp` | `TDirNet` |

**Algorithm tests:**

| File | Tests |
|---|---|
| `test-subgraph.cpp` | Subgraph extraction |
| `test-ggen.cpp` | Graph generators |
| `test-gio.cpp` | Graph I/O |
| `test-gviz.cpp` | GraphViz output |
| `test-cncom.cpp` | Connected components |
| `test-bfsdfs.cpp` | BFS/DFS traversal |
| `test-alg.cpp` | General algorithms |
| `test-triad.cpp` | Triads and clustering |
| `test-flow.cpp` | Network flow |
| `test-randwalk.cpp` | Random walk / PageRank |

**Data structure and utility tests:**

| File | Tests |
|---|---|
| `test-TTable.cpp` | `TTable` relational data |
| `test-THash.cpp` | `THash` hash table |
| `test-THashSet.cpp` | `THashSet` |
| `test-TAttr.cpp` | `TAttr` sparse attributes |
| `test-TStrPool.cpp` | `TStrPool` string pool |
| `test-TSysTm.cpp` | System time (`TSysTm`) |
| `test-priority-queue.cpp` | `TMaxPriorityQueue` |
| `test-sim.cpp` | Similarity functions |
| `test-helper.cpp` | Shared test utilities |

[test/Makefile:23-50]()

### Test Compilation Rule

Each `.cpp` test file compiles with include paths pointing to both `snap-core` and `glib-core`:

```
$(CC) $(CXXFLAGS) -I$(CSNAP) -I$(CGLIB) -c $<
```

[test/Makefile:58-59]()

The final link step:

```
$(CC) $(CXXFLAGS) -o run-all-tests $(TEST_OBJS) $(CSNAP)/Snap.o -I$(CSNAP) -I$(CGLIB) $(LDFLAGS) $(LIBS)
```

[test/Makefile:61-62]()

### Cleaning Test Artifacts

```
make clean
```

This removes `.o` files, the `run-all-tests` binary, and generated test data files matching patterns like `test_*.dat`, `test_*.dot`, and `graphviz/test_*` [test/Makefile:70-75]().

---

## Windows (Visual Studio)

SNAP provides Visual Studio 2019 project files (`.sln` / `.vcxproj`) for building on Windows without Cygwin. Each example directory contains a `.vcxproj` file. The solution file `examples/snap-examples.xcodeproj` is the macOS/Xcode equivalent.

For Windows builds, include paths are configured to point at `..\..\glib-core`, `..\..\snap-core`, and `..\..\snap-adv` relative to each example subdirectory. An example from `examples/localmotifcluster/localmotifclustermain.vcxproj` [examples/localmotifcluster/localmotifclustermain.vcxproj:67-68]():

```xml
<IncludePath>..\..\glib-core;..\..\snap-core;..\..\snap-adv;$(IncludePath)</IncludePath>
```

Cygwin with GCC is also supported; Cygwin builds use the same Makefile infrastructure as Linux but with `CXXOPENMP = -fopenmp` and `LDFLAGS += -fopenmp` [Makefile.config:64-73]().

---

## Build Flow Summary

**How a typical program is compiled and linked:**

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Config as "Makefile.config"
    participant SnapCore as "snap-core/Makefile"
    participant SnapO as "snap-core/Snap.o"
    participant TargetMk as "target Makefile\n(examples/ or test/)"
    participant Binary as "output binary"

    Dev->>Config: "include Makefile.config"
    Config-->>TargetMk: "exports CC, CXXFLAGS, LDFLAGS, LIBS, CSNAP, CGLIB"
    TargetMk->>SnapCore: "$(MAKE) -C $(CSNAP)"
    SnapCore->>SnapO: "compile all snap-core sources"
    SnapO-->>TargetMk: "Snap.o ready"
    TargetMk->>Binary: "$(CC) $(CXXFLAGS) main.o Snap.o -I$(CSNAP) -I$(CGLIB) $(LDFLAGS) $(LIBS)"
```

Sources: [Makefile.config:1-74](), [tutorials/Makefile:26-30](), [test/Makefile:57-68]()

---

