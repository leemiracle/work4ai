<!-- source: DeepWiki mcp.deepwiki.com · repo p4lang/p4c · page 2 Build System · fetched 2026-11-22 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [backends/bmv2/.gitignore](backends/bmv2/.gitignore)
- [backends/bmv2/README.md](backends/bmv2/README.md)
- [backends/bmv2/pna_nic/midend.cpp](backends/bmv2/pna_nic/midend.cpp)
- [backends/bmv2/psa_switch/midend.cpp](backends/bmv2/psa_switch/midend.cpp)
- [backends/bmv2/simple_switch/midend.cpp](backends/bmv2/simple_switch/midend.cpp)
- [backends/dpdk/midend.cpp](backends/dpdk/midend.cpp)
- [backends/ebpf/README.md](backends/ebpf/README.md)
- [backends/ebpf/midend.cpp](backends/ebpf/midend.cpp)
- [backends/ebpf/scope.png](backends/ebpf/scope.png)
- [backends/p4test/midend.cpp](backends/p4test/midend.cpp)
- [backends/p4tools/README.md](backends/p4tools/README.md)
- [backends/p4tools/modules/testgen/benchmarks/README.md](backends/p4tools/modules/testgen/benchmarks/README.md)
- [backends/ubpf/midend.cpp](backends/ubpf/midend.cpp)
- [bazel/example/README.md](bazel/example/README.md)
- [bootstrap.sh](bootstrap.sh)
- [cmake/FindBMV2.cmake](cmake/FindBMV2.cmake)
- [cmake/FindPythonModule.cmake](cmake/FindPythonModule.cmake)
- [docs/CodingStandardPhilosophy.md](docs/CodingStandardPhilosophy.md)
- [docs/Eclipse-readme.md](docs/Eclipse-readme.md)
- [docs/README.md](docs/README.md)
- [docs/assets/p4-fav.svg](docs/assets/p4-fav.svg)
- [docs/assets/p4-logo.png](docs/assets/p4-logo.png)
- [docs/doxygen/00_revision_history.md](docs/doxygen/00_revision_history.md)
- [docs/doxygen/01_overview.md](docs/doxygen/01_overview.md)
- [docs/doxygen/bfn_footer.tex](docs/doxygen/bfn_footer.tex)
- [docs/doxygen/bfn_header.tex](docs/doxygen/bfn_header.tex)
- [docs/doxygen/doxygen.cfg](docs/doxygen/doxygen.cfg)
- [docs/doxygen/p4c_footer.html](docs/doxygen/p4c_footer.html)
- [docs/doxygen/p4c_header.html](docs/doxygen/p4c_header.html)
- [docs/doxygen/p4c_layout.xml](docs/doxygen/p4c_layout.xml)
- [docs/p4-mode.el](docs/p4-mode.el)
- [frontends/CMakeLists.txt](frontends/CMakeLists.txt)
- [frontends/p4/frontend.cpp](frontends/p4/frontend.cpp)
- [frontends/p4/frontend.h](frontends/p4/frontend.h)
- [frontends/p4/optimizeExpressions.h](frontends/p4/optimizeExpressions.h)
- [frontends/p4/staticAssert.h](frontends/p4/staticAssert.h)
- [frontends/p4/strengthReduction.cpp](frontends/p4/strengthReduction.cpp)
- [frontends/p4/strengthReduction.h](frontends/p4/strengthReduction.h)
- [ir/CMakeLists.txt](ir/CMakeLists.txt)
- [lib/CMakeLists.txt](lib/CMakeLists.txt)
- [midend/CMakeLists.txt](midend/CMakeLists.txt)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/gtest/constant_folding.cpp](test/gtest/constant_folding.cpp)
- [test/gtest/strength_reduction.cpp](test/gtest/strength_reduction.cpp)
- [testdata/p4_16_samples/annotation-inline-propagate.p4](testdata/p4_16_samples/annotation-inline-propagate.p4)
- [testdata/p4_16_samples_outputs/annotation-inline-propagate-first.p4](testdata/p4_16_samples_outputs/annotation-inline-propagate-first.p4)
- [testdata/p4_16_samples_outputs/annotation-inline-propagate-frontend.p4](testdata/p4_16_samples_outputs/annotation-inline-propagate-frontend.p4)
- [testdata/p4_16_samples_outputs/annotation-inline-propagate-midend.p4](testdata/p4_16_samples_outputs/annotation-inline-propagate-midend.p4)
- [testdata/p4_16_samples_outputs/annotation-inline-propagate.p4](testdata/p4_16_samples_outputs/annotation-inline-propagate.p4)
- [testdata/p4_16_samples_outputs/annotation-inline-propagate.p4-stderr](testdata/p4_16_samples_outputs/annotation-inline-propagate.p4-stderr)
- [testdata/p4_16_samples_outputs/precedence-first.p4](testdata/p4_16_samples_outputs/precedence-first.p4)
- [tools/ci-build.sh](tools/ci-build.sh)
- [tools/debian-build/packaging.conf](tools/debian-build/packaging.conf)
- [tools/install_bmv2_from_source.sh](tools/install_bmv2_from_source.sh)
- [tools/install_fedora_deps.sh](tools/install_fedora_deps.sh)
- [tools/install_mac_deps.sh](tools/install_mac_deps.sh)

</details>



This page documents the build configuration, dependency management, and test framework integration used in P4C. It provides a high-level overview of the build architecture, options, dependency acquisition, library organization, IR generation integration, testing infrastructure, CI/CD orchestration, backend registration, linter integration, and installation/packaging workflows.

Details and technical specifics about each topic are covered in dedicated child pages:

- [CMake Build System](#2.1) — Primary CMake-based build system including configuration options, backend registration, and test integration
- [Bazel Build System](#2.2) — Alternative Bazel build system support
- [CI/CD Pipeline](#2.3) — Continuous integration with ci-build.sh, GitHub Actions, Docker, and dependency installation

---

## Overview

P4C adopts a primarily CMake-based build system, with optional Bazel support. The build system handles compiling the core libraries, registering backends, resolving dependencies across platforms (Ubuntu, Fedora, macOS), managing tests and linters, and packaging/installing releases.

Key responsibilities of the build system include:

- Multi-platform build configuration
- Dependency downloading and building using CMake FetchContent
- Layered library compilation: core utilities, IR, frontend, midend, backends
- Backend build and test registration
- Generating IR code from declarative `.def` files
- Test framework integration using CTest and backend-specific drivers
- Installation targets and packaging, including Debian packages
- CI/CD orchestration via scripts and Docker

For backend-specific build details and test framework usage, see child pages linked above.

Sources: [README.md:534-677](), [CMakeLists.txt:1-664]()

---

## Build Configuration Structure

The entire build system is orchestrated via the root `CMakeLists.txt` supported by modular CMake scripts:

```mermaid
graph TB
    subgraph "Root Configuration"
        RootCMake["CMakeLists.txt<br/>Project setup<br/>Options definition"]
        ConfigH["config.h.cmake<br/>Platform detection<br/>Feature flags"]
        BootstrapSh["bootstrap.sh<br/>Initial setup<br/>CMake invocation"]
    end
    
    subgraph "CMake Modules"
        P4CUtils["P4CUtils.cmake<br/>p4c_add_tests()<br/>p4c_add_library()"]
        Protobuf["Protobuf.cmake<br/>p4c_obtain_protobuf()"]
        Abseil["Abseil.cmake<br/>p4c_obtain_abseil()"]
        BDWGC["BDWGC.cmake<br/>p4c_obtain_bdwgc()"]
        GoogleTest["GoogleTest.cmake<br/>p4c_obtain_googletest()"]
        Linters["Linters.cmake<br/>cpplint, clang-format"]
    end
    
    subgraph "Core Libraries"
        LibCMake["lib/CMakeLists.txt<br/>p4ctoolkit library"]
        IRCMake["ir/CMakeLists.txt<br/>IR generation<br/>ir-generated library"]
        FrontCMake["frontends/CMakeLists.txt<br/>frontend library"]
        MidCMake["midend/CMakeLists.txt<br/>midend library"]
    end
    
    subgraph "Backend Registration"
        BackendCMake["backends/*/CMakeLists.txt<br/>Backend executables<br/>Test registration"]
        BMV2["backends/bmv2/CMakeLists.txt"]
        EBPF["backends/ebpf/CMakeLists.txt"]
        DPDK["backends/dpdk/CMakeLists.txt"]
        P4TC["backends/tc/CMakeLists.txt"]
    end
    
    subgraph "Test Infrastructure"
        TestCMake["test/CMakeLists.txt<br/>GTest suites"]
        Driver["tools/driver/CMakeLists.txt<br/>p4c driver script"]
    end
    
    RootCMake --> ConfigH
    BootstrapSh --> RootCMake
    
    RootCMake --> P4CUtils
    RootCMake --> Protobuf
    RootCMake --> Abseil
    RootCMake --> BDWGC
    RootCMake --> GoogleTest
    RootCMake --> Linters
    
    RootCMake --> LibCMake
    RootCMake --> IRCMake
    RootCMake --> FrontCMake
    RootCMake --> MidCMake
    RootCMake --> Driver
    
    RootCMake --> BackendCMake
    BackendCMake --> BMV2
    BackendCMake --> EBPF
    BackendCMake --> DPDK
    BackendCMake --> P4TC
    
    RootCMake --> TestCMake
    
    P4CUtils --> BackendCMake
```

This hierarchy ensures modular compilation, clear dependency management, and integration of external dependencies.

Sources: [CMakeLists.txt:1-117](), [cmake/P4CUtils.cmake:1-122]()

---

## Build Options and Configuration

The root CMake configuration defines many options controlling compilation, optimization, backend enablement, and testing.

### Core Build Options

| Option                        | Default  | Description                      |
|-------------------------------|----------|--------------------------------|
| `CMAKE_BUILD_TYPE`             | Release  | Debug or Release build          |
| `CMAKE_INSTALL_PREFIX`         | /usr/local | Installation directory         |
| `ENABLE_GC`                   | ON       | Use Boehm garbage collector     |
| `ENABLE_GTESTS`               | ON       | Build and run GTest unit tests  |
| `ENABLE_WERROR`               | OFF      | Treat warnings as errors        |
| `CMAKE_UNITY_BUILD`           | OFF      | Unity build for faster compile  |
| `ENABLE_LTO`                  | OFF (ON for static) | Link time optimization    |

### Backend Enable Flags

| Backend Flag | Default | Description                    |
|--------------|---------|--------------------------------|
| `ENABLE_BMV2` | ON      | BMv2 behavioral model backend   |
| `ENABLE_EBPF` | ON      | eBPF kernel/XDP backend         |
| `ENABLE_DPDK` | ON      | DPDK software switch backend    |
| `ENABLE_P4TC` | ON      | P4 Traffic Control backend      |
| `ENABLE_UBPF` | ON      | User-space BPF backend          |
| `ENABLE_P4TEST` | ON     | Frontend test backend           |
| `ENABLE_P4C_GRAPHS` | ON | Graph visualization backend      |
| `ENABLE_TEST_TOOLS` | OFF | P4Tools test platform           |

### Static Build Options

For creating mostly static release binaries, two options are provided:

- `STATIC_BUILD_WITH_DYNAMIC_GLIBC=ON` links all except glibc statically
- `STATIC_BUILD_WITH_DYNAMIC_STDLIB=ON` links glibc and libstdc++ dynamically

These switch build parameters such as `BUILD_SHARED_LIBS`, Boost linkage, linker flags, and enable LTO.

Sources: [CMakeLists.txt:39-77](), [tools/ci-build.sh:49-62](), [README.md:210-242]()

---

## Dependency Management

The build installs system packages, downloads dependencies with FetchContent, and manages Python dependencies with `uv`.

```mermaid
graph TB
    subgraph "System Dependencies"
        SysPackages["System Packages<br/>apt-get/dnf/brew<br/>CMake, Flex, Bison<br/>Boost, Python3"]
    end
    
    subgraph "CMake FetchContent"
        FetchContent["FetchContent Module<br/>Automatic download<br/>Source integration"]
        
        ProtobufFC["Protobuf v3.25.3<br/>Required for P4Runtime"]
        AbseilFC["Abseil LTS 20240116.1<br/>Hash tables, utilities"]
        BDWGCFC["Boehm GC v8.2.6<br/>Memory management"]
        GTestFC["GoogleTest<br/>For unit tests"]
        P4RuntimeFC["P4Runtime proto<br/>Git submodule"]
        LibBPFFC["Libbpf v7.5.0<br/>eBPF backend"]
    end
    
    subgraph "Python Dependencies"
        UV["uv Package Manager<br/>uv sync"]
        VirtualEnv["Virtual Environment<br/>Isolated packages"]
    end
    
    subgraph "Optional Build Tools"
        LLVM["LLVM/Clang<br/>eBPF compilation<br/>Min 3.7.1"]
        Doxygen["Doxygen + Graphviz<br/>Documentation"]
        Linters["clang-format, cpplint<br/>black, isort"]
    end
    
    SysPackages --> FetchContent
    FetchContent --> ProtobufFC
    FetchContent --> AbseilFC
    FetchContent --> BDWGCFC
    FetchContent --> GTestFC
    FetchContent --> P4RuntimeFC
    FetchContent --> LibBPFFC
    
    SysPackages --> UV
    UV --> VirtualEnv
    
    SysPackages --> LLVM
    SysPackages --> Doxygen
    UV --> Linters
```

Dependencies are declared and downloaded automatically using CMake FetchContent modules such as `Protobuf.cmake`, `Abseil.cmake`, and `BDWGC.cmake`.

Python dependencies (e.g., `ply`, `scapy`, `nnpy`) are managed with the `uv` tool, described in `tools/ci-build.sh` and relevant scripts.

Sources: [CMakeLists.txt:203-247](), [tools/ci-build.sh:91-137]()

---

## Library Organization and Linking

P4C's core is organized into layered static libraries with clear dependencies. Backends link against these with additional backend-specific libraries.

```mermaid
graph LR
    subgraph "Core Libraries - P4C_LIBRARIES"
        P4CToolkit["libp4ctoolkit.a<br/>GC, bitvec, logging, options"]
        IR["libir.a<br/>IR base classes, visitor, json"]
        IRGenerated["ir-generated.o<br/>Auto-generated IR classes"]
        Frontend["libfrontend.a<br/>Parser, lexers, type checker"]
        Midend["libmidend.a<br/>Common midend passes"]
    end
    
    subgraph "Optional Libraries"
        ControlPlane["libcontrolplane.a<br/>P4Runtime serialization"]
    end
    
    subgraph "Backend Libraries"
        BackendsCommon["backends-common.a<br/>Shared backend code"]
        BMV2Backend["libbmv2backend.a<br/>BMv2 JSON generation"]
        PortableCommon["libportable-common.a<br/>PSA/PNA common code"]
    end
    
    subgraph "Backend Executables"
        P4CBM2SS["p4c-bm2-ss<br/>v1model compiler"]
        P4CBM2PSA["p4c-bm2-psa<br/>PSA compiler"]
        P4CEBPF["p4c-ebpf<br/>kernel/XDP backend"]
        P4CDPDK["p4c-dpdk<br/>DPDK SWX backend"]
        P4Test["p4test<br/>Frontend test backend"]
    end
    
    subgraph "External Dependencies - P4C_LIB_DEPS"
        Threads["Threads (pthread)"]
        Boost["Boost libraries"]
        BoostGraph["Boost Graph (optional)"]
        GC["Boehm GC (libgc)"]
        Abseil["Abseil(flat_hash_map/set)"]
        Protobuf["Protobuf (control plane)"]
    end
    
    P4CToolkit --> GC
    P4CToolkit --> Abseil
    P4CToolkit --> Boost
    P4CToolkit --> Threads
    
    IR --> P4CToolkit
    IRGenerated --> IR
    Frontend --> IR
    Frontend --> IRGenerated
    Midend --> Frontend
    
    ControlPlane --> Protobuf
    ControlPlane --> Midend
    
    BackendsCommon --> Midend
    BMV2Backend --> BackendsCommon
    BMV2Backend --> IRGenerated
    PortableCommon --> BMV2Backend
    
    P4CBM2SS --> BMV2Backend
    P4CBM2PSA --> PortableCommon
    P4CEBPF --> BackendsCommon
    P4CDPDK --> BackendsCommon
    P4Test --> Midend
    
    BoostGraph -.-> P4CToolkit
```

Each static library encapsulates logical compiler components, with dependencies injected bottom-up. Backends compile their own libraries and link in core libraries plus external dependencies.

Sources: [CMakeLists.txt:405-409](), [backends/bmv2/CMakeLists.txt:103-120]()

---

## IR Generation Integration

P4C’s IR classes are auto-generated from declarative `.def` files using a custom toolchain:

```mermaid
graph TB
    subgraph "IR Definition Files"
        BaseDef["ir/base.def<br/>Core Node, INode"]
        TypeDef["ir/type.def<br/>Type hierarchy"]
        ExprDef["ir/expression.def<br/>Expressions"]
        IRDef["ir/ir.def<br/>Program, declarations"]
        BackendDef["Backend .def files<br/>e.g. bmv2.def"]
    end
    
    subgraph "IR Generator Tool"
        IRGenYpp["tools/ir-generator/ir-generator.ypp<br/>Parser for .def"]
        IRGenTool["irgenerator executable"]
    end
    
    subgraph "Generated IR Files"
        GenCpp["ir-generated.cpp.tmp"]
        GenH["ir-generated.h.tmp"]
        GenMacro["gen-tree-macro.h.tmp"]
        FixupScript["irgen-fixup.awk<br/>Canonicalizes #line directives"]
        FinalCpp["ir-generated.cpp"]
        FinalH["ir-generated.h"]
        FinalMacro["gen-tree-macro.h"]
    end
    
    subgraph "Build Targets"
        IRGenTarget["irgenerator target"]
        GenIRTarget["genIR target<br/>Depends on irgenerator"]
        IRGenLib["ir-generated library"]
    end
    
    BaseDef --> IRGenTool
    TypeDef --> IRGenTool
    ExprDef --> IRGenTool
    IRDef --> IRGenTool
    BackendDef --> IRGenTool
    
    IRGenYpp --> IRGenTarget
    IRGenTarget --> IRGenTool
    
    IRGenTool --> GenCpp
    IRGenTool --> GenH
    IRGenTool --> GenMacro
    
    GenCpp --> FixupScript
    GenH --> FixupScript
    GenMacro --> FixupScript
    
    FixupScript --> FinalCpp
    FixupScript --> FinalH
    FixupScript --> FinalMacro
    
    FinalCpp --> GenIRTarget
    FinalH --> GenIRTarget
    FinalMacro --> GenIRTarget
    
    GenIRTarget --> IRGenLib
```

**Process**:
1. The `ir-generator` executable parses all `.def` files, including core and backend-specific extensions.
2. Generates temporary C++ files.
3. Runs an AWK script to normalize line markers for cleaner debugging.
4. Copies only if the output differs to avoid rebuilds.
5. Compiles into `ir-generated` object library.

Backends extend the IR by appending `.def` files to `IR_DEF_FILES` and adding other IR source files to `EXTENSION_IR_SOURCES`.

Sources: [CMakeLists.txt:516-560](), [backends/bmv2/CMakeLists.txt:101]()

---

## Test Framework Integration

Testing is implemented via CTest, with tests registered in CMake using custom macros. Each test corresponds to a shell script wrapper invoking a backend-specific driver.

```mermaid
graph TB
    subgraph "Test Registration Macros"
        P4CAddTests["p4c_add_tests(tag, driver,<br/>testsuites, xfails, args)"]
        P4CAddTestList["p4c_add_test_list(tag, driver,<br/>tests, xfails, args)"]
        P4CAddTestWithArgs["p4c_add_test_with_args(tag, driver,<br/>isXfail, alias, p4test, args)"]
    end
    
    subgraph "Test Discovery"
        FindTestNames["p4c_find_test_names()<br/>Expands glob patterns"]
        SanitizePath["p4c_sanitize_path()<br/>Absolute paths"]
    end
    
    subgraph "Test Scripts"
        TestScript["${tag}/${p4test}.test<br/>Shell wrapper"]
        TestContent["bash script:<br/>cd BUILD_DIR<br/>driver SRC_DIR args p4file"]
    end
    
    subgraph "CTest Integration"
        AddTest["add_test(NAME ${tag}/${alias})"]
        TestProperties["Labels, timeout, can mark XFAIL"]
    end
    
    subgraph "Test Targets"
        CheckAll["make check-all"]
        CheckTag["make check-${tag}"]
        RecheckAll["make recheck-all"]
        RecheckTag["make recheck-${tag}"]
    end
    
    subgraph "Test Drivers"
        BMV2Driver["run-bmv2-test.py"]
        EBPFDriver["run-ebpf-test.py"]
        P4TestDriver["run-p4-sample.py"]
    end
    
    P4CAddTests --> FindTestNames
    FindTestNames --> SanitizePath
    SanitizePath --> P4CAddTestList
    
    P4CAddTestList --> P4CAddTestWithArgs
    P4CAddTestWithArgs --> TestScript
    TestScript --> TestContent
    
    TestContent --> AddTest
    AddTest --> TestProperties
    
    TestProperties --> CheckAll
    TestProperties --> CheckTag
    TestProperties --> RecheckAll
    TestProperties --> RecheckTag
    
    BMV2Driver -.-> TestScript
    EBPFDriver -.-> TestScript
    P4TestDriver -.-> TestScript
```

**Macro Example** registering BMv2 tests:

```cmake
set(BMV2_V1MODEL_TEST_SUITES
  "${P4C_SOURCE_DIR}/testdata/p4_16_samples/*-bmv2.p4"
  "${P4C_SOURCE_DIR}/testdata/p4_14_samples/*.p4"
)
set(XFAIL_TESTS
  testdata/p4_16_samples/issue907-bmv2.p4
  testdata/p4_16_samples/issue986-bmv2.p4
)
p4c_add_tests("bmv2" ${BMV2_DRIVER} 
  "${BMV2_V1MODEL_TEST_SUITES}" 
  "${XFAIL_TESTS}")
```

The registered shell script wraps test execution, invoking the driver with appropriate arguments, allowing extensibility and consistent test invocation.

Sources: [cmake/P4CUtils.cmake:114-239](), [backends/bmv2/CMakeLists.txt:149-264]()

---

## CI/CD Build Orchestration

The build system is integrated into CI pipelines and Docker using `tools/ci-build.sh`, which performs environment detection, dependency installation, build configuration, compilation, and installation.

```mermaid
graph TB
    subgraph "Entry Points"
        CIBuildSh["tools/ci-build.sh<br/>Main CI build orchestration"]
        Dockerfile["Dockerfile<br/>Copies source, runs ci-build.sh"]
        GitHubActions["GitHub Actions workflows<br/>ci-test.yml, ci-validation.yml"]
    end
    
    subgraph "Platform Detection"
        LSBRelease["/etc/lsb-release<br/>Detect Ubuntu version"]
        InDocker["IN_DOCKER env var<br/>Skip sudo if set"]
    end
    
    subgraph "Dependency Installation"
        CoreDeps["Core packages<br/>bison, flex, boost, python3"]
        BMV2Deps["build_bmv2()<br/>Simple_switch packages"]
        EBPFDeps["build_ebpf()<br/>llvm, clang, libelf"]
        P4TCDeps["build_p4tc()<br/>libbpf, iproute2"]
        DPDKDeps["build_dpdk()<br/>protobuf, netaddr"]
    end
    
    subgraph "Build Configuration"
        CMakeFlags["CMake flags assembly<br/>Backend enables"]
        CompilerSetup["Compiler env variables<br/>CXXFLAGS optimization"]
        BuildGen["Build generator<br/>Makefiles or Ninja"]
    end
    
    subgraph "Build Execution"
        CMakeConfig["uv run cmake -B build<br/>With flags, generator"]
        CMakeBuild["uv run cmake --build build<br/>Parallel jobs"]
        CMakeInstall["sudo uv run cmake --install build"]
        CCacheStats["ccache -p -s<br/>Show cache stats"]
    end
    
    subgraph "Cleanup"
        TestImage["IMAGE_TYPE=test<br/>Keep sources/deps"]
        BuildImage["IMAGE_TYPE=build<br/>Clean sources/deps"]
    end
    
    CIBuildSh --> LSBRelease
    Dockerfile --> CIBuildSh
    GitHubActions --> CIBuildSh
    
    CIBuildSh --> InDocker
    LSBRelease --> CoreDeps
    
    CoreDeps --> BMV2Deps
    CoreDeps --> EBPFDeps
    CoreDeps --> P4TCDeps
    CoreDeps --> DPDKDeps
    
    BMV2Deps --> CMakeFlags
    EBPFDeps --> CMakeFlags
    P4TCDeps --> CMakeFlags
    DPDKDeps --> CMakeFlags
    
    CMakeFlags --> CompilerSetup
    CompilerSetup --> BuildGen
    BuildGen --> CMakeConfig
    
    CMakeConfig --> CMakeBuild
    CMakeBuild --> CMakeInstall
    CMakeInstall --> CCacheStats
    
    CCacheStats --> TestImage
    CCacheStats --> BuildImage
```

The script uses environment variables for customization such as backend enablement, build type, unity builds, and static linking.

Dependencies are installed conditionally per platform and backend enable flags.

Sources: [tools/ci-build.sh:1-378](), [Dockerfile:1-56]()

---

## Backend Registration and Testing

Backends follow a common pattern in their `CMakeLists.txt` files for IR extension, compilation, test registration, and installation.

Typical structure:

1. **IR Extension**: Append backend-specific `.def` files to `IR_DEF_FILES` for IR generation.

2. **Source Lint Registration**: Add backend source and Python files for linting with `add_cpplint_files()` and `add_black_files()`.

3. **Library and Executable Targets**:

```cmake
add_library(bmv2backend STATIC ${BMV2_BACKEND_COMMON_SRCS})
target_link_libraries(bmv2backend ir-generated frontend backends-common)

add_executable(p4c-bm2-ss ${BMV2_SIMPLE_SWITCH_SRCS})
target_link_libraries(p4c-bm2-ss bmv2backend ${P4C_LIBRARIES} ${P4C_LIB_DEPS})
add_dependencies(p4c-bm2-ss genIR frontend)
```

4. **Installation**:

```cmake
install(TARGETS p4c-bm2-ss
  RUNTIME DESTINATION ${P4C_RUNTIME_OUTPUT_DIRECTORY})

install(DIRECTORY ${CMAKE_CURRENT_SOURCE_DIR}/p4include
  DESTINATION ${P4C_ARTIFACTS_OUTPUT_DIRECTORY})
```

5. **Test Registration**: Backend tests registered using macros like `p4c_add_tests()` with driver scripts.

Sources: [backends/bmv2/CMakeLists.txt:1-301](), [backends/ebpf/CMakeLists.txt:1-255]()

Test drivers follow a consistent invocation pattern:

- Required arguments: root directory, P4 source file
- Optional arguments: STF test file, test directory, verbosity
- Test phases: compilation, STF parsing, backend-specific execution, output validation

Example:

```bash
run-bmv2-test.py /path/to/p4c testdata/basic-bmv2.p4 -tf testdata/basic-bmv2.stf
```

---

## Linter Integration

P4C enforces style compliance using several linters managed via CMake:

```mermaid
graph TB
    subgraph "File Registration"
        AddCpplint["add_cpplint_files(dir, files)"]
        AddClangFormat["add_clang_format_files(dir, files)"]
        AddBlack["add_black_files(dir, files)"]
    end
    
    subgraph "Global Properties"
        CpplintFiles["CPPLINT-files"]
        ClangFormatFiles["CLANG_FORMAT-files"]
        BlackFiles["BLACK-files"]
    end
    
    subgraph "Linter Tools"
        Cpplint["tools/cpplint.py<br/>Google C++ style"]
        ClangFormat["clang-format<br/>Code formatter"]
        Black["black<br/>Python formatter"]
        Isort["isort<br/>Python import sorter"]
    end
    
    subgraph "Execution Targets"
        CpplintTarget["make cpplint"]
        ClangFormatTarget["make clang-format"]
        ClangFormatFix["make clang-format-fix-errors"]
        BlackTarget["make black"]
        BlackFix["make black-fix-errors"]
        IsortTarget["make isort"]
        IsortFix["make isort-fix-errors"]
    end
    
    subgraph "Git Hooks"
        InstallHooks["tools/install_git_hooks.sh"]
        PreCommit[".git/hooks/pre-commit<br/>Runs linters before commit"]
    end
    
    AddCpplint --> CpplintFiles
    AddClangFormat --> ClangFormatFiles
    AddBlack --> BlackFiles
    
    CpplintFiles --> CpplintTarget
    ClangFormatFiles --> ClangFormatTarget
    ClangFormatFiles --> ClangFormatFix
    BlackFiles --> BlackTarget
    BlackFiles --> BlackFix
    BlackFiles --> IsortTarget
    BlackFiles --> IsortFix
    
    InstallHooks --> PreCommit
    PreCommit --> Cpplint
    PreCommit --> ClangFormat
    PreCommit --> Black
```

Backends register their `.cpp`, `.h`, and Python files for linting in their CMakeLists with macros documented in `cmake/P4CUtils.cmake`.

Linters are run prior to integration and can be enforced as blocking steps.

Sources: [cmake/Linters.cmake:1-175](), [cmake/P4CUtils.cmake:71-112](), [README.md:494-502]()

---

## Installation and Packaging

### Install Targets

Installation rules cover executable binaries, headers, configuration files, and documentation:

```cmake
install(TARGETS p4c-bm2-ss p4c-bm2-psa p4c-ebpf p4c-dpdk p4test
  RUNTIME DESTINATION ${P4C_RUNTIME_OUTPUT_DIRECTORY})

install(DIRECTORY ${P4C_SOURCE_DIR}/p4include
  DESTINATION ${P4C_ARTIFACTS_OUTPUT_DIRECTORY})

install(TARGETS p4c_driver
  RUNTIME DESTINATION ${P4C_RUNTIME_OUTPUT_DIRECTORY})

install(FILES driver/p4c.*.cfg
  DESTINATION ${P4C_ARTIFACTS_OUTPUT_DIRECTORY}/p4c_src)

install(DIRECTORY ${P4C_BINARY_DIR}/doxygen-out/html/
  DESTINATION ${P4C_ARTIFACTS_OUTPUT_DIRECTORY}/docs)
```

By default, binaries are installed in `/usr/local/bin` and shared artifacts in `/usr/local/share/p4c`.

A simple `sudo make install` from the build directory performs installation.

Sources: [CMakeLists.txt:584-654](), [backends/bmv2/CMakeLists.txt:109-120]()

### Packaging

CPack is configured for source tarballs:

```cmake
SET(CPACK_SOURCE_GENERATOR "TXZ")
SET(CPACK_SOURCE_PACKAGE_FILE_NAME "p4c-${P4C_SEM_VERSION_STRING}")
SET(CPACK_SOURCE_IGNORE_FILES
  "${PROJECT_SOURCE_DIR}/build/"
  "/.git/"
  "/CMakeFiles/"
  "CMakeCache.txt$"
  ".tar.gz$"
  "~$"
)

ADD_CUSTOM_TARGET(dist 
  COMMAND ${CMAKE_MAKE_PROGRAM} clean package_source)
```

Running `make dist` produces a `.tar.xz` tarball of the source at the configured version.

### Debian Packaging

Debian packaging is supported via the `tools/debian-build/` directory.

Optimized builds use:

```bash
CONFOPT=""
export CXXFLAGS="${CXXFLAGS} -O3"
CONFOPT+="-DCMAKE_UNITY_BUILD=ON "
CONFOPT+="-DSTATIC_BUILD_WITH_DYNAMIC_GLIBC=ON "
CONFOPT+="-DENABLE_LTO=ON "
```

Pre-built apt packages are distributed from OpenSUSE Build Service for Ubuntu 20.04+ and Debian 11+.

Sources: [tools/debian-build/packaging.conf:1-27](), [README.md:150-189]()

---

# See Also

- [CMake Build System](#2.1)
- [Bazel Build System](#2.2)
- [CI/CD Pipeline](#2.3)

---

*End of Build System documentation section.*

Sources:  
[README.md:534-677](),  
[CMakeLists.txt:1-664](),  
[tools/ci-build.sh:1-378](),  
[Dockerfile:1-56](),  
[backends/bmv2/CMakeLists.txt:1-301](),  
[cmake/P4CUtils.cmake:1-239](),  
[cmake/Linters.cmake:1-175](),  
[tools/install_fedora_deps.sh:1-100](),  
[tools/install_mac_deps.sh:1-82](),  
[tools/debian-build/packaging.conf:1-27]()

---

