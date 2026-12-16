# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [doc/Doxyfile.in](doc/Doxyfile.in)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/examples/CMakeLists.txt](src/examples/CMakeLists.txt)
- [src/examples/cpp/CMakeLists.txt](src/examples/cpp/CMakeLists.txt)
- [src/examples/cpp/hooking_libc.cpp](src/examples/cpp/hooking_libc.cpp)
- [src/libtriton/arch/x86/x86Specifications.cpp](src/libtriton/arch/x86/x86Specifications.cpp)
- [src/libtriton/bindings/python/namespaces/initArchNamespace.cpp](src/libtriton/bindings/python/namespaces/initArchNamespace.cpp)
- [src/libtriton/bindings/python/namespaces/initOpcodesNamespace.cpp](src/libtriton/bindings/python/namespaces/initOpcodesNamespace.cpp)
- [src/libtriton/bindings/python/namespaces/initRegNamespace.cpp](src/libtriton/bindings/python/namespaces/initRegNamespace.cpp)
- [src/libtriton/context/context.cpp](src/libtriton/context/context.cpp)
- [src/libtriton/includes/triton/archEnums.hpp](src/libtriton/includes/triton/archEnums.hpp)
- [src/libtriton/includes/triton/context.hpp](src/libtriton/includes/triton/context.hpp)
- [src/libtriton/includes/triton/externalLibs.hpp](src/libtriton/includes/triton/externalLibs.hpp)
- [src/libtriton/includes/triton/shortcutRegister.hpp](src/libtriton/includes/triton/shortcutRegister.hpp)
- [src/libtriton/includes/triton/x86Specifications.hpp](src/libtriton/includes/triton/x86Specifications.hpp)

</details>



Triton is a dynamic binary analysis framework that provides components for building program analysis tools, automating reverse engineering, performing software verification, and emulating code. This page provides a high-level overview of the framework's architecture, core components, and workflow.

For details on installation and building, see [Installation and Building](#1.1). For a quick introduction to using Triton, see [Quick Start Guide](#1.2).

## Core Purpose and Features

Triton provides a comprehensive set of capabilities for binary analysis:

- Dynamic **symbolic execution**: Allows exploration of program paths by modeling execution symbolically
- Dynamic **taint analysis**: Tracks data flow through a program to identify potentially vulnerable code
- **Architecture support**: Provides AST (Abstract Syntax Tree) representation of x86, x86-64, ARM32, AArch64, and RISC-V 32/64 instruction semantics
- **Expression synthesis**: Creates simplified representations of complex operations
- **SMT simplification**: Optimizes symbolic formulas through various simplification passes
- **Lifting**: Converts binary code to LLVM IR or Z3 formulas and back
- **SMT solver integration**: Interfaces with Z3 and Bitwuzla solvers
- **Dual API**: Offers both C++ and Python interfaces

Sources: [README.md:3-13](), [src/libtriton/bindings/python/modules/tritonCallbacks.cpp:21-71]()

## Architecture Overview

Triton has a layered architecture with core components that interact to provide binary analysis capabilities.

```mermaid
graph TD
    subgraph "User Interface"
        PythonAPI["Python API"]
        CPPAPI["C++ API"]
    end
    
    subgraph "Core Components"
        TritonContext["TritonContext"]
        SymbolicEngine["Symbolic Engine"]
        TaintEngine["Taint Engine"]
        SolverEngine["Solver Engine"]
        AstContext["AST Context"]
        PathManager["Path Manager"]
    end
    
    subgraph "Architecture Support"
        ArchInterface["Architecture Interface"]
        X86Sem["x86 Semantics"]
        X86_64Sem["x86-64 Semantics"]
        ARM32Sem["ARM32 Semantics"]
        AArch64Sem["AArch64 Semantics"]
        RISCVSem["RISC-V Semantics"]
    end
    
    subgraph "External Libraries"
        Capstone["Capstone Disassembler"]
        Z3["Z3 Solver"]
        Bitwuzla["Bitwuzla Solver"]
        LLVM["LLVM"]
    end
    
    PythonAPI --> TritonContext
    CPPAPI --> TritonContext
    
    TritonContext --> SymbolicEngine
    TritonContext --> TaintEngine
    TritonContext --> SolverEngine
    TritonContext --> AstContext
    TritonContext --> ArchInterface
    
    ArchInterface --> X86Sem
    ArchInterface --> X86_64Sem
    ArchInterface --> ARM32Sem
    ArchInterface --> AArch64Sem
    ArchInterface --> RISCVSem
    
    SolverEngine --> Z3
    SolverEngine --> Bitwuzla
    
    SymbolicEngine --> AstContext
    SymbolicEngine --> PathManager
    
    ArchInterface --> Capstone
    TritonContext --> LLVM
```

Sources: [src/libtriton/arch/architecture.cpp:25-360](), [src/libtriton/engines/symbolic/symbolicEngine.cpp:19-1462](), [README.md:15-17]()

## Core Components

### TritonContext

The `TritonContext` is the primary interface to Triton's functionality. It coordinates all the other components and provides a unified API to work with the framework. It manages:

- Architecture configuration
- Memory and register states
- Symbolic execution
- Taint analysis
- Solver interactions

The context serves as the entry point for all operations, allowing users to configure the environment, process instructions, and analyze results.

Sources: [src/libtriton/bindings/python/objects/pyTritonContext.cpp:18-456]()

### Symbolic Engine

The `SymbolicEngine` is responsible for:

- Creating and managing symbolic expressions
- Handling symbolic variables
- Transforming concrete execution into symbolic representations
- Maintaining symbolic memory and register states
- Providing APIs to access and manipulate symbolic formulas

The engine tracks program state symbolically, enabling path exploration and constraint solving.

Sources: [src/libtriton/engines/symbolic/symbolicEngine.cpp:19-1462](), [src/libtriton/includes/triton/symbolicEngine.hpp:19-365]()

### Architecture Support

Triton supports multiple CPU architectures through a common interface. The architecture component:

- Handles architecture-specific instruction semantics
- Provides disassembly of binary code
- Manages register and memory state
- Converts instructions to their symbolic representation

This allows Triton to perform analysis on binaries from different architectures using a consistent approach.

```mermaid
classDiagram
    class CpuInterface {
        <<interface>>
        +disassembly(Instruction)
        +getConcreteMemoryValue()
        +getConcreteRegisterValue()
        +setConcreteMemoryValue()
        +setConcreteRegisterValue()
    }
    
    class Architecture {
        +getArchitecture()
        +setArchitecture(arch_e)
        +isValid()
        +disassembly(Instruction)
        +getRegister(reg_e)
        +getRegisters()
    }
    
    class x86Cpu {
        -handle: cs_handle
        -memory: map
        -registers: array
        +disassembly(Instruction)
        +getRegisterValue()
        +setRegisterValue()
    }
    
    class x8664Cpu {
        -handle: cs_handle
        -memory: map
        -registers: array
        +disassembly(Instruction)
        +getRegisterValue()
        +setRegisterValue()
    }
    
    class AArch64Cpu {
        // ARM64 implementation
    }
    
    class Arm32Cpu {
        // ARM32 implementation
    }
    
    class RISCVCpu {
        // RISC-V implementation
    }
    
    CpuInterface <|-- x86Cpu
    CpuInterface <|-- x8664Cpu
    CpuInterface <|-- AArch64Cpu
    CpuInterface <|-- Arm32Cpu
    CpuInterface <|-- RISCVCpu
    
    Architecture --> CpuInterface
```

Sources: [src/libtriton/arch/architecture.cpp:25-360](), [src/libtriton/arch/x86/x86Cpu.cpp:22-389](), [src/libtriton/arch/x86/x8664Cpu.cpp:22-481]()

## Working with Triton

### Symbolic Execution Workflow

```mermaid
sequenceDiagram
    participant User
    participant TritonContext as "TritonContext"
    participant Architecture as "Architecture"
    participant SymEngine as "SymbolicEngine"
    participant Solver as "Solver"
    
    User->>TritonContext: setArchitecture(ARCH_X86_64)
    User->>TritonContext: setConcreteRegisterValue(reg, value)
    User->>TritonContext: symbolizeRegister(reg, "symVar")
    
    User->>TritonContext: processing(instruction)
    TritonContext->>Architecture: disassembly(instruction)
    TritonContext->>Architecture: buildSemantics(instruction)
    Architecture->>SymEngine: createSymbolicExpression()
    SymEngine-->>TritonContext: SymbolicExpression
    
    User->>TritonContext: getSymbolicRegister(reg)
    TritonContext->>SymEngine: getSymbolicRegister(reg)
    SymEngine-->>User: SymbolicExpression
    
    User->>TritonContext: getModel(constraint)
    TritonContext->>Solver: getModel(constraint)
    Solver-->>User: Model with concrete values
```

The typical workflow includes:

1. **Initialization**: Create a `TritonContext` and set the target architecture
2. **State Setup**: Set initial concrete values and/or symbolize registers/memory
3. **Instruction Processing**: Process each instruction, which gets disassembled and converted to symbolic expressions
4. **Analysis**: Retrieve symbolic expressions to analyze program state
5. **Constraint Solving**: Use solver to find inputs that satisfy certain conditions

Sources: [README.md:62-91](), [src/libtriton/bindings/python/objects/pyTritonContext.cpp:42-220]()

### API Usage

Triton provides both C++ and Python APIs with similar capabilities. The Python API is implemented as bindings over the C++ core, offering the same functionality with a more accessible interface.

Example Python usage pattern:

```python
from triton import TritonContext, ARCH

# Initialize context
ctx = TritonContext()
ctx.setArchitecture(ARCH.X86_64)

# Set concrete values
ctx.setConcreteRegisterValue(ctx.registers.rax, 0x1234)

# Symbolize register
symvar = ctx.symbolizeRegister(ctx.registers.rbx, "myInput")

# Process instruction
inst = Instruction(b"\x48\x01\xd8")  # add rax, rbx
ctx.processing(inst)

# Get symbolic expression
expr = ctx.getSymbolicRegister(ctx.registers.rax)

# Solve constraint
model = ctx.getModel(expr.getAst() == 0x1337)
```

Sources: [README.md:62-91](), [src/libtriton/bindings/python/modules/tritonCallbacks.cpp:73-245]()

## Core Strength: Integration of Analysis Techniques

What makes Triton powerful is the integration of multiple analysis techniques into a cohesive framework:

- **Disassembly** (via Capstone) provides the foundation for understanding binary code
- **Symbolic execution** explores possible program paths
- **Taint analysis** tracks the flow of user-controlled data
- **SMT solving** verifies program properties and generates inputs
- **Path constraint management** allows for systematic path exploration
- **Architecture abstraction** enables analysis across different CPU architectures

This integration enables advanced use cases such as automated vulnerability discovery, reverse engineering assistance, protocol implementation verification, and malware analysis.

Sources: [README.md:3-13](), [README.md:217-447]()

## Conclusion

Triton provides a powerful set of tools for binary analysis through its integrated approach to symbolic execution, taint analysis, and SMT solving. Its architecture is designed to be extensible and accessible through both C++ and Python APIs, making it suitable for a wide range of applications from vulnerability research to reverse engineering.

For more detailed information about specific components, refer to the corresponding sections in this documentation.

---

# Page: Installation and Building

# Installation and Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codecov.yml](.github/workflows/codecov.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/linux.yml](.github/workflows/linux.yml)
- [.github/workflows/osx.yml](.github/workflows/osx.yml)
- [.github/workflows/python.yml](.github/workflows/python.yml)
- [.github/workflows/vcpkg.yml](.github/workflows/vcpkg.yml)
- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [doc/CMakeLists.txt](doc/CMakeLists.txt)
- [doc/Doxyfile.in](doc/Doxyfile.in)
- [setup.py](setup.py)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/examples/CMakeLists.txt](src/examples/CMakeLists.txt)
- [src/examples/cpp/CMakeLists.txt](src/examples/cpp/CMakeLists.txt)
- [src/examples/cpp/hooking_libc.cpp](src/examples/cpp/hooking_libc.cpp)
- [src/libtriton/CMakeLists.txt](src/libtriton/CMakeLists.txt)
- [src/libtriton/arch/irBuilder.cpp](src/libtriton/arch/irBuilder.cpp)
- [src/libtriton/includes/triton/irBuilder.hpp](src/libtriton/includes/triton/irBuilder.hpp)
- [src/scripts/docker/Dockerfile](src/scripts/docker/Dockerfile)
- [src/scripts/docker/build-docker-image.sh](src/scripts/docker/build-docker-image.sh)
- [src/scripts/docker/build-wheel-linux.sh](src/scripts/docker/build-wheel-linux.sh)
- [src/scripts/macos/delocate-wheel-custom.py](src/scripts/macos/delocate-wheel-custom.py)
- [src/testers/CMakeLists.txt](src/testers/CMakeLists.txt)
- [src/testers/unittests/test_examples.py](src/testers/unittests/test_examples.py)

</details>



This page describes how to install and build Triton from source, including dependency management, CMake configuration options, and platform-specific considerations. For information about using Triton after installation, see the Quick Start Guide (page 1.2). For details about the CI/CD system that automates building and testing, see page 5.3.

## Installation Methods Overview

Triton can be installed through multiple methods depending on your needs:

```mermaid
graph LR
    User["User/Developer"]
    
    subgraph "Installation Methods"
        Pip["pip install<br/>triton-library"]
        Source["Build from Source<br/>CMake + Make"]
        Vcpkg["vcpkg install<br/>triton"]
        Docker["Docker Image<br/>Pre-configured"]
    end
    
    subgraph "Artifacts"
        PyWheel["Python Wheel<br/>.whl packages"]
        LibTriton["libtriton.so<br/>C++ Library"]
        PyBinding["triton.so<br/>Python Module"]
        Container["Docker Container<br/>Full Environment"]
    end
    
    User --> Pip
    User --> Source
    User --> Vcpkg
    User --> Docker
    
    Pip --> PyWheel
    Source --> LibTriton
    Source --> PyBinding
    Vcpkg --> LibTriton
    Docker --> Container
    
    PyWheel --> PyBinding
```

**Installation Method Comparison**

| Method | Use Case | Requires Build Tools | Customization |
|--------|----------|---------------------|---------------|
| `pip install` | Quick Python usage | No | Limited |
| Build from source | Development, custom configurations | Yes | Full |
| `vcpkg` | C++ integration on Windows | Yes | Moderate |
| Docker | Isolated testing, reproducibility | No | Pre-configured |

Sources: [README.md:94-206](), [setup.py:1-219]()

## Dependencies

Triton has one required dependency and several optional ones that enable additional features:

```mermaid
graph TB
    subgraph "Required"
        Capstone["libcapstone >= 5.0<br/>Disassembly Engine"]
    end
    
    subgraph "Optional Dependencies"
        Z3["libz3 >= 4.6.0<br/>SMT Solver"]
        Bitwuzla["libbitwuzla >= 0.4<br/>SMT Solver"]
        LLVM["LLVM >= 12<br/>Lifting to LLVM IR"]
        Boost["libboost >= 1.68<br/>Multiprecision"]
        Python["libpython >= 3.6<br/>Python Bindings"]
    end
    
    subgraph "Build System"
        CMake["CMake >= 3.20"]
        Compiler["C++17 Compiler<br/>GCC/Clang/MSVC"]
    end
    
    Capstone --> LibTriton["libtriton"]
    Z3 -.optional.-> LibTriton
    Bitwuzla -.optional.-> LibTriton
    LLVM -.optional.-> LibTriton
    Boost -.optional.-> LibTriton
    Python -.optional.-> LibTriton
    
    CMake --> BuildProcess["Build Process"]
    Compiler --> BuildProcess
    LibTriton --> BuildProcess
```

**Dependency Details**

| Dependency | CMake Option | Purpose | Default |
|------------|--------------|---------|---------|
| Capstone | N/A (required) | Instruction disassembly for all architectures | Required |
| Z3 | `Z3_INTERFACE` | SMT constraint solving, model generation | ON |
| Bitwuzla | `BITWUZLA_INTERFACE` | Alternative SMT solver | OFF |
| LLVM | `LLVM_INTERFACE` | Lift Triton IR to LLVM IR | OFF |
| Boost | `BOOST_INTERFACE` | Multiprecision integers (alternative to built-in) | OFF |
| Python | `PYTHON_BINDINGS` | Python API generation | ON |

Sources: [README.md:104-113](), [CMakeLists.txt:22-38]()

## Building from Source on Linux/macOS

The standard build process uses CMake with out-of-tree builds:

```bash
$ git clone https://github.com/JonathanSalwan/Triton
$ cd Triton
$ mkdir build && cd build
$ cmake ..
$ make -j$(nproc)
$ sudo make install
```

**Full-Featured Build Command**

To enable all optional features:

```bash
$ cmake -DLLVM_INTERFACE=ON \
        -DCMAKE_PREFIX_PATH=$(llvm-config --prefix) \
        -DBITWUZLA_INTERFACE=ON \
        -DZ3_INTERFACE=ON \
        ..
$ make -j$(nproc)
```

The build process generates multiple artifacts based on configuration:

```mermaid
graph TB
    subgraph "CMake Configuration"
        RootCMake["CMakeLists.txt<br/>Root Level"]
        LibCMake["src/libtriton/<br/>CMakeLists.txt"]
        TestCMake["src/testers/<br/>CMakeLists.txt"]
        DocCMake["doc/<br/>CMakeLists.txt"]
    end
    
    subgraph "Build Targets"
        LibTarget["triton target<br/>Library Build"]
        PyTarget["python-triton target<br/>Python Module"]
        TestTarget["check target<br/>Run Tests"]
        DocTarget["doc target<br/>Generate Docs"]
    end
    
    subgraph "Output Artifacts"
        SharedLib["libtriton.so<br/>Shared Library"]
        StaticLib["libtriton.a<br/>Static Library"]
        PyModule["triton.so<br/>Python Module"]
        Headers["Header Files<br/>includes/triton/"]
    end
    
    RootCMake --> LibCMake
    RootCMake --> TestCMake
    RootCMake --> DocCMake
    
    LibCMake --> LibTarget
    LibCMake --> PyTarget
    
    LibTarget --> SharedLib
    LibTarget --> StaticLib
    LibTarget --> Headers
    PyTarget --> PyModule
```

Sources: [README.md:115-130](), [CMakeLists.txt:1-234](), [src/libtriton/CMakeLists.txt:1-381]()

## CMake Configuration Variables

The build system is controlled through CMake options and environment variables:

### Core Build Options

Defined in [CMakeLists.txt:22-38]():

| Option | Type | Description | Default |
|--------|------|-------------|---------|
| `BUILD_SHARED_LIBS` | Boolean | Build shared library (.so/.dylib) | ON |
| `BUILD_EXAMPLES` | Boolean | Build C++ example programs | ON (if shared) |
| `ENABLE_TEST` | Boolean | Enable test suite | ON (if shared) |
| `PYTHON_BINDINGS` | Boolean | Generate Python bindings | ON (if shared) |
| `PYTHON_BINDINGS_AUTOCOMPLETE` | Boolean | Generate `.pyi` stub file | OFF |

### Feature Flags

| Option | Description | Default |
|--------|-------------|---------|
| `Z3_INTERFACE` | Enable Z3 SMT solver | ON |
| `BITWUZLA_INTERFACE` | Enable Bitwuzla SMT solver | OFF |
| `LLVM_INTERFACE` | Enable LLVM lifting | OFF |
| `BOOST_INTERFACE` | Use Boost multiprecision | OFF |

### Dependency Path Configuration

When dependencies are not in standard locations, use these variables:

**Z3 Configuration:**
```bash
-DZ3_INCLUDE_DIRS=/path/to/z3/include
-DZ3_LIBRARIES=/path/to/z3/lib/libz3.so
```

**Capstone Configuration:**
```bash
-DCAPSTONE_INCLUDE_DIRS=/path/to/capstone/include
-DCAPSTONE_LIBRARIES=/path/to/capstone/lib/libcapstone.so
```

**LLVM Configuration:**
```bash
-DLLVM_INTERFACE=ON
-DCMAKE_PREFIX_PATH=$(llvm-config --prefix)
```

**Python Configuration (for custom Python installations):**
```bash
-DPYTHON_EXECUTABLE=/path/to/python3
-DPYTHON_LIBRARIES=/path/to/libpython3.x.so
-DPYTHON_INCLUDE_DIRS=/path/to/python3.x/include
```

Sources: [CMakeLists.txt:47-121](), [setup.py:100-149]()

### Development and Debugging Options

| Option | Description | Use Case |
|--------|-------------|----------|
| `ASAN` | Enable AddressSanitizer | Memory debugging |
| `GCOV` | Enable code coverage | Coverage analysis |
| `MSVC_STATIC` | Use static MSVC runtime (Windows) | Static linking |

Sources: [CMakeLists.txt:25-33]()

## Build System Architecture

The multi-level CMake structure orchestrates compilation of core libraries, bindings, tests, and documentation:

```mermaid
graph TB
    Root["CMakeLists.txt<br/>Version: 1.0.x<br/>Line 9-20"]
    
    subgraph "Configuration Phase"
        Options["CMake Options<br/>Line 22-38"]
        FindDeps["Find Dependencies<br/>Line 154-226"]
        Configure["Configure Headers<br/>version.hpp.in<br/>config.hpp.in"]
    end
    
    subgraph "src/ Directory"
        SrcRoot["src/CMakeLists.txt<br/>Line 1-16"]
        LibTriton["src/libtriton/<br/>CMakeLists.txt"]
        Testers["src/testers/<br/>CMakeLists.txt"]
        Examples["src/examples/<br/>CMakeLists.txt"]
    end
    
    subgraph "libtriton Build"
        Sources["Source Files<br/>Line 18-73"]
        Headers["Header Files<br/>Line 76-160"]
        Bindings["Python Bindings<br/>Line 201-251"]
        TargetTriton["add_library triton<br/>Line 268-277"]
    end
    
    subgraph "Installation"
        InstallLib["Install Library<br/>Line 333-341"]
        InstallPy["Install Python Module<br/>Line 365-380"]
        InstallCfg["Install CMake Config<br/>Line 343-363"]
    end
    
    Root --> Options
    Root --> FindDeps
    Root --> Configure
    Root --> SrcRoot
    
    SrcRoot --> LibTriton
    SrcRoot --> Testers
    SrcRoot --> Examples
    
    LibTriton --> Sources
    LibTriton --> Headers
    LibTriton --> Bindings
    Sources --> TargetTriton
    Headers --> TargetTriton
    Bindings --> TargetTriton
    
    TargetTriton --> InstallLib
    TargetTriton --> InstallPy
    TargetTriton --> InstallCfg
```

**Key Build Stages:**

1. **Dependency Resolution** [CMakeLists.txt:154-226]() - Locates Capstone, Z3, Bitwuzla, LLVM using `find_package()`
2. **Source Compilation** [src/libtriton/CMakeLists.txt:18-277]() - Compiles architecture semantics, AST system, engines
3. **Python Binding Generation** [src/libtriton/CMakeLists.txt:201-251]() - Wraps C++ API for Python (conditional)
4. **Test Configuration** [src/testers/CMakeLists.txt:1-88]() - Sets up Unicorn-based semantic validation tests
5. **Installation** [src/libtriton/CMakeLists.txt:325-380]() - Installs headers, libraries, and Python module

Sources: [CMakeLists.txt:1-234](), [src/libtriton/CMakeLists.txt:1-381]()

## Building Python Packages

The Python package build uses `setup.py` which wraps the CMake build process:

```bash
$ python -m pip install build
$ python -m build --wheel
```

The `setup.py` implements a custom `CMakeBuild` class that:

```mermaid
graph LR
    subgraph "setup.py Workflow"
        SetupPy["setup.py<br/>Line 42-218"]
        CMakeExt["CMakeExtension<br/>Line 42-45"]
        CMakeBuild["CMakeBuild Class<br/>Line 48-186"]
    end
    
    subgraph "Build Steps"
        ConfigEnv["Configure Env Vars<br/>Line 59-149"]
        RunCMake["Run CMake<br/>Line 157"]
        BuildTarget["Build python-triton<br/>Line 158"]
        CopyArtifact["Copy Artifact<br/>Line 164-181"]
        CopyStub["Copy .pyi Stub<br/>Line 182-185"]
    end
    
    subgraph "Outputs"
        WhlFile["triton_library-*.whl<br/>Wheel Package"]
        SoFile["triton.so/.pyd<br/>Compiled Module"]
        PyiFile["triton.pyi<br/>Type Stubs"]
    end
    
    SetupPy --> CMakeExt
    CMakeExt --> CMakeBuild
    
    CMakeBuild --> ConfigEnv
    ConfigEnv --> RunCMake
    RunCMake --> BuildTarget
    BuildTarget --> CopyArtifact
    CopyArtifact --> CopyStub
    
    CopyArtifact --> SoFile
    CopyStub --> PyiFile
    SoFile --> WhlFile
    PyiFile --> WhlFile
```

**Environment Variables for Package Building:**

The build can be customized via environment variables [setup.py:73-149]():

```bash
# Interface toggles
export Z3_INTERFACE=On
export LLVM_INTERFACE=On
export BITWUZLA_INTERFACE=On
export BOOST_INTERFACE=Off

# Custom paths
export Z3_LIBRARIES=/path/to/libz3.so
export Z3_INCLUDE_DIRS=/path/to/z3/include
export CAPSTONE_LIBRARIES=/path/to/libcapstone.so
export CAPSTONE_INCLUDE_DIRS=/path/to/capstone/include
export CMAKE_PREFIX_PATH=/path/to/llvm

# Python paths (usually auto-detected)
export PYTHON_EXECUTABLE=/usr/bin/python3
export PYTHON_LIBRARY=/usr/lib/libpython3.x.so
export PYTHON_INCLUDE_DIRS=/usr/include/python3.x

# Enable stub generation
export PYTHON_BINDINGS_AUTOCOMPLETE=ON
```

Sources: [setup.py:1-219](), [CMakeLists.txt:47-121]()

## Platform-Specific Build Instructions

### Linux

Standard build with system package manager dependencies:

```bash
# Install dependencies (Ubuntu/Debian)
$ sudo apt-get install build-essential cmake libboost-dev \
                       libgmp-dev libz3-dev python3-dev

# Install Capstone from source
$ wget https://github.com/capstone-engine/capstone/archive/5.0.3.tar.gz
$ tar -xf 5.0.3.tar.gz
$ cd capstone-5.0.3
$ ./make.sh
$ sudo make install

# Build Triton
$ cd Triton
$ mkdir build && cd build
$ cmake -DZ3_INTERFACE=ON ..
$ make -j$(nproc)
$ sudo make install
```

Sources: [.github/workflows/linux.yml:27-83](), [README.md:115-124]()

### macOS

macOS requires special attention to Python paths, particularly on M1 systems:

```bash
# Install dependencies via Homebrew
$ brew install cmake capstone z3 gmp ninja

# Build Triton
$ mkdir build && cd build
$ cmake -DCMAKE_INSTALL_PREFIX=/opt/homebrew/ \
        -DZ3_INTERFACE=ON \
        ..
$ make -j$(sysctl -n hw.ncpu)
$ sudo make install
```

**macOS M1 Python Configuration** [README.md:132-156]():

If you encounter `Could NOT find PythonLibs` errors:

```bash
$ cmake -DCMAKE_INSTALL_PREFIX=/opt/homebrew/ \
        -DPYTHON_EXECUTABLE=/opt/homebrew/bin/python3 \
        -DPYTHON_LIBRARIES=/opt/homebrew/Cellar/python@3.10/3.10.8/Frameworks/Python.framework/Versions/3.10/lib/libpython3.10.dylib \
        -DPYTHON_INCLUDE_DIRS=/opt/homebrew/opt/python@3.10/Frameworks/Python.framework/Versions/3.10/include/python3.10/ \
        ..
```

Get Python paths programmatically:
```python
from sysconfig import get_paths
print(get_paths())
```

Sources: [README.md:132-156](), [.github/workflows/osx.yml:28-82]()

### Windows

Windows builds use Visual Studio with pre-built dependencies:

```bash
> git clone https://github.com/JonathanSalwan/Triton.git
> cd Triton
> mkdir build && cd build

> cmake -G "Visual Studio 17 2022" ^
        -DBOOST_ROOT="C:/path/to/boost" ^
        -DPYTHON_INCLUDE_DIRS="C:/Python3x/include" ^
        -DPYTHON_LIBRARIES="C:/Python3x/libs/python3x.lib" ^
        -DZ3_INCLUDE_DIRS="C:/path/to/z3/include" ^
        -DZ3_LIBRARIES="C:/path/to/z3/bin/libz3.lib" ^
        -DCAPSTONE_INCLUDE_DIRS="C:/path/to/capstone/include" ^
        -DCAPSTONE_LIBRARIES="C:/path/to/capstone/capstone.lib" ^
        ..

> cmake --build . --config Release
```

**Pre-built Windows Binaries:**

Download from GitHub Actions artifacts or AppVeyor [README.md:186-188]():
- Requires [Visual C++ Redistributable 2012](https://www.microsoft.com/en-US/download/details.aspx?id=30679)

Sources: [README.md:167-188](), [.github/workflows/python.yml:67-150]()

## Docker Installation

For reproducible environments, use the provided Dockerfile:

```bash
$ docker build -t triton .
$ docker run -it triton
```

The Dockerfile [Dockerfile:1-90]() performs:

1. **Base Image**: Ubuntu 24.04 with build tools [Dockerfile:1-28]()
2. **Dependency Installation**:
   - CMake >= 3.20 via pip [Dockerfile:36-43]()
   - Capstone 5.0.1 from source [Dockerfile:46-52]()
   - Bitwuzla from git [Dockerfile:54-61]()
   - Z3 via pip [Dockerfile:36-43]()
   - LLVM 16 from apt [Dockerfile:11-28]()
3. **Triton Compilation** with all features enabled [Dockerfile:63-80]()
4. **Verification** - Tests Z3 and Bitwuzla integration [Dockerfile:82-87]()

Build configuration in Docker:
```cmake
cmake \
    -DLLVM_INTERFACE=ON \
    -DCMAKE_PREFIX_PATH=$(llvm-config-16 --prefix) \
    -DZ3_INTERFACE=ON \
    -DZ3_INCLUDE_DIRS=$Z3_PATH/include/ \
    -DZ3_LIBRARIES=$Z3_PATH/lib/libz3.so \
    -DBITWUZLA_INTERFACE=ON \
    -DBITWUZLA_INCLUDE_DIRS=/usr/local/include \
    -DBITWUZLA_LIBRARIES=/usr/local/lib/x86_64-linux-gnu/libbitwuzla.so \
    /Triton
```

Sources: [Dockerfile:1-90](), [.github/workflows/docker.yml:1-15]()

## vcpkg Integration

Triton is available through Microsoft's vcpkg package manager:

```bash
$ git clone https://github.com/Microsoft/vcpkg.git
$ cd vcpkg
$ ./bootstrap-vcpkg.sh
$ ./vcpkg integrate install
$ ./vcpkg install triton
```

The vcpkg build uses custom triplets for optimized releases [.github/workflows/vcpkg.yml:19-31]():
- `x64-windows-static-release-md`
- `x64-linux-release`
- `x64-osx-release`

CMake integration with vcpkg:
```bash
$ cmake --preset=linux-x64 \
        -DVCPKG_TARGET_TRIPLET=x64-linux-release \
        -DVCPKG_OVERLAY_TRIPLETS=/path/to/vcpkg/triplets
```

Sources: [README.md:191-205](), [.github/workflows/vcpkg.yml:1-96]()

## Testing the Build

After building, verify the installation:

### C++ API Test

```bash
$ cd build
$ make check
```

This runs tests defined in [src/testers/CMakeLists.txt:1-88]():
- Unicorn-based semantic validation tests
- 35 ARM32 test cases (various optimization levels)
- AArch64, x86, RISC-V semantic tests

### Python API Test

```bash
$ python3 -c "from triton import *; ctx = TritonContext(ARCH.X86_64); print('Triton loaded successfully')"
```

### Full Test Suite

```bash
$ cd build
$ ctest --output-on-failure
```

**Test Categories:**

| Test Type | Location | Description |
|-----------|----------|-------------|
| Unit Tests | `src/testers/unittests/` | Python-based API tests |
| Unicorn Tests | `src/testers/{x86,aarch64,arm32,riscv}/` | Semantic correctness validation |
| Example Tests | `src/examples/cpp/` | C++ integration tests |

The test infrastructure uses environment variable `PYTHONPATH=$<TARGET_FILE_DIR:triton>/` to locate the built module [src/testers/CMakeLists.txt:86-87]().

Sources: [src/testers/CMakeLists.txt:1-88](), [CMakeLists.txt:40-45]()

## Python Autocomplete Stub Generation

To enable IDE autocomplete for Python bindings:

```bash
$ cmake -DPYTHON_BINDINGS_AUTOCOMPLETE=ON ..
$ make python_autocomplete
```

This generates `triton.pyi` in the build directory [doc/CMakeLists.txt:48-64](). Copy it to your Python site-packages directory alongside the `triton.so` module.

Programmatically find the installation path:
```python
from sysconfig import get_path
print(get_path('platlib'))
```

Sources: [README.md:158-165](), [doc/CMakeLists.txt:48-64](), [CMakeLists.txt:228-230]()

## CI/CD Build Matrix

Triton's GitHub Actions workflows validate builds across multiple configurations:

```mermaid
graph TB
    subgraph "Linux Builds"
        LinuxTest["linux.yml<br/>Ubuntu Latest"]
        LinuxPy["Python 3.9-3.13"]
        LinuxBoost["Boost ON/OFF"]
        LinuxCap["Capstone 5.0.3"]
    end
    
    subgraph "macOS Builds"
        MacTest["osx.yml<br/>macOS-14 M1"]
        MacPy["Python 3.9-3.13"]
        MacLLVM["LLVM 14.0"]
    end
    
    subgraph "Windows Builds"
        WinTest["python.yml<br/>Windows Latest"]
        WinPy["Python 3.9-3.13"]
        WinVS["Visual Studio 2022"]
    end
    
    subgraph "Package Builds"
        ManyLinux["manylinux_2_34<br/>Wheel Building"]
        Docker["docker.yml<br/>Container Validation"]
        Vcpkg["vcpkg.yml<br/>Package Manager"]
    end
    
    subgraph "Quality Checks"
        Coverage["codecov.yml<br/>Code Coverage"]
        Tests["Unit + Unicorn Tests"]
    end
    
    LinuxTest --> Tests
    MacTest --> Tests
    WinTest --> Tests
    ManyLinux --> Tests
    Docker --> Tests
    Vcpkg --> Tests
    
    Tests --> Coverage
```

**Build Configurations** [.github/workflows/linux.yml:8-13]():
- Python versions: 3.9, 3.10, 3.11, 3.12, 3.13
- Boost interface: ON/OFF
- Capstone versions: 5.0.3
- Optional features: Z3, Bitwuzla, LLVM

**Wheel Distribution** [.github/workflows/python.yml:9-66]():
- manylinux_2_34_x86_64 wheels (Python 3.9-3.13)
- Windows wheels (Python 3.9-3.13)
- Repaired with `auditwheel`/`delvewheel` for bundled dependencies

Sources: [.github/workflows/linux.yml:1-88](), [.github/workflows/python.yml:1-270](), [.github/workflows/osx.yml:1-92]()

## Common Build Issues

### Issue: "Could NOT find PythonLibs"
**Solution**: Explicitly specify Python paths [README.md:132-148]()
```bash
-DPYTHON_EXECUTABLE=/path/to/python3
-DPYTHON_LIBRARIES=/path/to/libpython3.x.so
-DPYTHON_INCLUDE_DIRS=/path/to/python3.x/include
```

### Issue: Capstone not found
**Solution**: Build Capstone from source or specify paths
```bash
-DCAPSTONE_INCLUDE_DIRS=/usr/local/include
-DCAPSTONE_LIBRARIES=/usr/local/lib/libcapstone.so
```

### Issue: LLVM version mismatch
**Solution**: Use `CMAKE_PREFIX_PATH` to point to specific LLVM installation
```bash
-DCMAKE_PREFIX_PATH=$(llvm-config-14 --prefix)
```

### Issue: Python module not found after installation
**Solution**: Check installation path matches Python's site-packages
```bash
$ python3 -c "from sysconfig import get_path; print(get_path('platlib'))"
# Ensure Triton installed to this location
```

Sources: [README.md:132-156](), [CMakeLists.txt:154-227]()

## Installation Verification

After successful installation, verify core functionality:

```python
from triton import *

# Check architecture support
ctx = TritonContext(ARCH.X86_64)
print(f"Architecture: {ctx.getArchitecture()}")

# Check solver availability
if ctx.isSolverValid(SOLVER.Z3):
    ctx.setSolver(SOLVER.Z3)
    print("Z3 solver: Available")

if ctx.isSolverValid(SOLVER.BITWUZLA):
    ctx.setSolver(SOLVER.BITWUZLA)
    print("Bitwuzla solver: Available")

# Check LLVM interface
try:
    inst = Instruction(b"\x48\x89\xc3")  # mov rbx, rax
    ctx.processing(inst)
    print("Instruction processing: OK")
except Exception as e:
    print(f"Error: {e}")
```

Expected output shows available features based on build configuration.

Sources: [Dockerfile:82-87](), [README.md:64-92]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [doc/Doxyfile.in](doc/Doxyfile.in)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/examples/CMakeLists.txt](src/examples/CMakeLists.txt)
- [src/examples/cpp/CMakeLists.txt](src/examples/cpp/CMakeLists.txt)
- [src/examples/cpp/hooking_libc.cpp](src/examples/cpp/hooking_libc.cpp)
- [src/libtriton/bindings/python/modules/tritonCallbacks.cpp](src/libtriton/bindings/python/modules/tritonCallbacks.cpp)
- [src/libtriton/bindings/python/objects/pyTritonContext.cpp](src/libtriton/bindings/python/objects/pyTritonContext.cpp)
- [src/libtriton/engines/symbolic/symbolicEngine.cpp](src/libtriton/engines/symbolic/symbolicEngine.cpp)
- [src/libtriton/includes/triton/pythonObjects.hpp](src/libtriton/includes/triton/pythonObjects.hpp)
- [src/libtriton/includes/triton/symbolicEngine.hpp](src/libtriton/includes/triton/symbolicEngine.hpp)

</details>



This guide provides a practical introduction to get you started with Triton, a dynamic binary analysis framework. It covers the essential steps for installation, basic usage, and common workflows to help you begin working with Triton quickly. For in-depth documentation of Triton's architecture, see [Core Architecture](#2).

## Installation

Triton requires the following dependencies:

- libcapstone (>= 5.0.x)
- libboost (>= 1.68, optional)
- libpython (>= 3.6, optional)
- libz3 (>= 4.6.0, optional)
- libbitwuzla (>= 0.4.x, optional)
- llvm (>= 12, optional)

### Linux and MacOS

```bash
git clone https://github.com/JonathanSalwan/Triton
cd Triton
mkdir build ; cd build
cmake ..
make -j3
sudo make install
```

For full functionality including LLVM and Bitwuzla support:

```bash
cmake -DLLVM_INTERFACE=ON -DCMAKE_PREFIX_PATH=$(llvm-config --prefix) -DBITWUZLA_INTERFACE=ON ..
```

### Windows

Using Visual Studio:

```bash
git clone https://github.com/JonathanSalwan/Triton
cd Triton
mkdir build
cd build
cmake -G "Visual Studio 14 2015 Win64" \
  -DBOOST_ROOT="C:/path/to/boost" \
  -DPYTHON_INCLUDE_DIRS="C:/Python36/include" \
  -DPYTHON_LIBRARIES="C:/Python36/libs/python36.lib" \
  -DZ3_INCLUDE_DIRS="C:/path/to/z3/include" \
  -DZ3_LIBRARIES="C:/path/to/z3/bin/libz3.lib" \
  -DCAPSTONE_INCLUDE_DIRS="C:/path/to/capstone/include" \
  -DCAPSTONE_LIBRARIES="C:/path/to/capstone/capstone.lib" ..
```

### Using vcpkg

```bash
git clone https://github.com/Microsoft/vcpkg.git
cd vcpkg
./bootstrap-vcpkg.sh  # ./bootstrap-vcpkg.bat for Windows
./vcpkg integrate install
./vcpkg install triton
```

Sources: [README.md:95-200]()

## Basic Usage

### Setting Up the Context

To use Triton, you first need to create a `TritonContext` object and set the architecture:

```python
from triton import *

# Create the Triton context with a defined architecture
ctx = TritonContext(ARCH.X86_64)

# Alternatively, you can create the context and set the architecture separately
ctx = TritonContext()
ctx.setArchitecture(ARCH.X86_64)
```

### Setting Concrete Values (Optional)

You can define concrete values for registers:

```python
# Define concrete values for registers
ctx.setConcreteRegisterValue(ctx.registers.rip, 0x40000)
ctx.setConcreteRegisterValue(ctx.registers.rax, 0x1122334455667788)
```

### Symbolizing Data (Optional)

Symbolic execution requires defining symbolic variables:

```python
# Symbolize a register
ctx.symbolizeRegister(ctx.registers.rax, 'my_rax')

# Symbolize memory
ctx.symbolizeMemory(MemoryAccess(0x1000, CPUSIZE.BYTE), 'byte_at_1000')
```

### Processing Instructions

Create and process instructions:

```python
# Create an instruction with opcode and address
instruction = Instruction(0x400000, b"\x48\x01\xd8")  # add rax, rbx

# Or set opcode and address separately
instruction = Instruction()
instruction.setOpcode(b"\x48\x01\xd8")
instruction.setAddress(0x400000)

# Process the instruction
ctx.processing(instruction)

# Access the instruction's disassembly
print(instruction.getDisassembly())  # add rax, rbx
```

### Accessing Results

After processing an instruction, you can access registers, memory, and symbolic expressions:

```python
# Get the concrete value of a register
rax_value = ctx.getConcreteRegisterValue(ctx.registers.rax)

# Get the symbolic register expression
rax_expr = ctx.getSymbolicRegister(ctx.registers.rax)
print(rax_expr)

# Solve constraints
model = ctx.getModel(rax_expr.getAst() == 0xdead)
print(model)
```

Sources: [README.md:62-92](), [src/testers/unittests/test_instruction.py:10-110]()

## Usage Diagram

### Basic Triton Workflow

```mermaid
flowchart TD
    subgraph "Setup"
        Init["Initialize TritonContext"]
        SetArch["Set Architecture"]
        SetMode["Set Optional Modes"]
    end
    
    subgraph "Data Preparation"
        SetMemory["Set Concrete Memory Values"]
        SetRegisters["Set Concrete Register Values"]
        Symbolize["Symbolize Variables (optional)"]
    end
    
    subgraph "Processing"
        CreateInst["Create Instruction"]
        Process["Process Instruction"]
        NextInst["Next Instruction"]
    end
    
    subgraph "Analysis"
        GetSymExpr["Get Symbolic Expressions"]
        GetModel["Solve Constraints"]
        TaintAnalysis["Perform Taint Analysis"]
    end
    
    Init --> SetArch
    SetArch --> SetMode
    SetMode --> SetMemory
    SetMemory --> SetRegisters
    SetRegisters --> Symbolize
    Symbolize --> CreateInst
    CreateInst --> Process
    Process --> NextInst
    NextInst -.-> CreateInst
    Process --> GetSymExpr
    GetSymExpr --> GetModel
    Process --> TaintAnalysis
```

Sources: [README.md:62-92](), [src/testers/unittests/test_simulation.py:41-117](), [src/examples/python/small_x86-64_symbolic_emulator.py:400-426]()

## Common Use Cases

### Symbolic Execution Example

This example demonstrates basic symbolic execution to find an input that satisfies a condition:

```python
from triton import *

# Create context and set architecture
ctx = TritonContext(ARCH.X86_64)

# Initialize registers with concrete values
ctx.setConcreteRegisterValue(ctx.registers.rax, 0)

# Symbolize a memory region (our input)
ctx.symbolizeMemory(MemoryAccess(0x1000, CPUSIZE.BYTE), "input_byte")

# Process some instructions
# xor rax, 0x1234
ctx.processing(Instruction(b"\x48\x35\x34\x12\x00\x00"))
# mov rcx, rax
ctx.processing(Instruction(b"\x48\x89\xc1"))

# Get the symbolic expression for RCX
rcx_expr = ctx.getSymbolicRegister(ctx.registers.rcx)

# Find an input that makes RCX equal to 0xdead
model = ctx.getModel(rcx_expr.getAst() == 0xdead)

# Print the solution
print(f"Input value: 0x{model[0].getValue():x}")
```

### Taint Analysis Example

```python
from triton import *

# Create context and set architecture
ctx = TritonContext(ARCH.X86_64)

# Enable taint through pointers mode (optional)
ctx.setMode(MODE.TAINT_THROUGH_POINTERS, True)

# Taint a register
ctx.taintRegister(ctx.registers.rax)

# Process an instruction that propagates taint
# mov rcx, rax
ctx.processing(Instruction(b"\x48\x89\xc1"))

# Check if RCX is tainted
if ctx.isRegisterTainted(ctx.registers.rcx):
    print("RCX is tainted")
```

Sources: [src/testers/unittests/test_simulation.py:97-117](), [src/testers/unittests/test_simulation.py:404-415]()

## Core Components

### Component Architecture

```mermaid
classDiagram
    class TritonContext {
        +setArchitecture()
        +setMode()
        +processing(Instruction)
        +getConcreteRegisterValue()
        +setConcreteRegisterValue()
        +getConcreteMemoryValue()
        +setConcreteMemoryValue()
        +symbolizeRegister()
        +symbolizeMemory()
        +taintRegister()
        +taintMemory()
        +getModel()
    }
    
    class SymbolicEngine {
        +newSymbolicExpression()
        +newSymbolicVariable()
        +getSymbolicExpression()
        +getSymbolicRegister()
        +getOperandAst()
    }
    
    class TaintEngine {
        +taintRegister()
        +taintMemory()
        +isRegisterTainted()
        +isMemoryTainted()
    }
    
    class SolverEngine {
        +getModel()
        +isSat()
        +simplify()
    }
    
    class Instruction {
        +setOpcode()
        +setAddress()
        +getDisassembly()
        +getOperands()
        +getSymbolicExpressions()
    }
    
    class Architecture {
        +disassembly()
        +buildSemantics()
    }
    
    TritonContext --> SymbolicEngine
    TritonContext --> TaintEngine
    TritonContext --> SolverEngine
    TritonContext --> Architecture
    TritonContext ..> Instruction : processes
```

Sources: [README.md:3-17](), [src/testers/unittests/test_instruction.py:10-110]()

### Memory Model

The memory model in Triton allows for both concrete and symbolic operations:

```mermaid
flowchart LR
    subgraph "Memory Access Methods"
        ConcMem["Concrete Memory"]
        SymMem["Symbolic Memory"]
        MemAccess["MemoryAccess"]
    end
    
    subgraph "Memory Operations"
        Read["Read: getConcreteMemoryValue()"]
        Write["Write: setConcreteMemoryValue()"]
        SymWrite["Symbolize: symbolizeMemory()"]
        TaintMem["Taint: taintMemory()"]
    end
    
    MemAccess --> ConcMem
    MemAccess --> SymMem
    ConcMem --> Read
    ConcMem --> Write
    SymMem --> SymWrite
    SymMem --> TaintMem
```

Sources: [src/testers/unittests/test_instruction.py:242-274](), [src/examples/python/small_x86-64_symbolic_emulator.py:51-64]()

## Emulation Example

The following shows how to emulate a binary using Triton:

```python
from triton import *
import lief

# Initialize Triton
ctx = TritonContext(ARCH.X86_64)

# Load the binary into memory
binary = lief.parse("./binary")
for phdr in binary.segments:
    size = phdr.physical_size
    vaddr = phdr.virtual_address
    print(f"Loading 0x{vaddr:x} - 0x{vaddr+size:x}")
    ctx.setConcreteMemoryAreaValue(vaddr, list(phdr.content))

# Define a stack
ctx.setConcreteRegisterValue(ctx.registers.rbp, 0x7fffffff)
ctx.setConcreteRegisterValue(ctx.registers.rsp, 0x6fffffff)

# Start emulation at the entry point
pc = binary.entrypoint
while pc:
    # Fetch opcode
    opcode = ctx.getConcreteMemoryAreaValue(pc, 16)
    
    # Create the instruction
    instruction = Instruction()
    instruction.setOpcode(opcode)
    instruction.setAddress(pc)
    
    # Process it
    ctx.processing(instruction)
    
    # Get the next PC
    pc = ctx.getConcreteRegisterValue(ctx.registers.rip)
```

Sources: [src/examples/python/small_x86-64_symbolic_emulator.py:400-426](), [src/examples/python/small_x86-64_symbolic_emulator.py:428-438]()

## Setting Configuration Modes

Triton provides several modes to optimize or configure its behavior:

| Mode | Description |
|------|-------------|
| `MODE.ALIGNED_MEMORY` | Optimize memory access if it's aligned |
| `MODE.ONLY_ON_SYMBOLIZED` | Only perform symbolic execution on symbolized data |
| `MODE.AST_OPTIMIZATIONS` | Enable AST optimizations |
| `MODE.CONSTANT_FOLDING` | Enable constant folding optimizations |
| `MODE.TAINT_THROUGH_POINTERS` | Propagate taint through pointer dereferencing |
| `MODE.SYMBOLIZE_INDEX_ROTATION` | Allows symbolizing index rotation |

Example:
```python
ctx = TritonContext(ARCH.X86_64)
ctx.setMode(MODE.ALIGNED_MEMORY, True)
ctx.setMode(MODE.ONLY_ON_SYMBOLIZED, True)
```

Sources: [src/testers/unittests/test_simulation.py:386-427](), [src/testers/unittests/test_simulation.py:443-478]()

## Hooking Libc Functions Example

When emulating binaries, you often need to hook library functions:

```python
from triton import *

# Define hook handler for strlen
def strlenHandler(ctx):
    # Get the string pointer from RDI
    arg1 = getMemoryString(ctx, ctx.getConcreteRegisterValue(ctx.registers.rdi))
    # Return the length
    return len(arg1)

# Define hook handler for printf
def printfHandler(ctx):
    # Get format string and arguments
    format_str = getMemoryString(ctx, ctx.getConcreteRegisterValue(ctx.registers.rdi))
    arg2 = ctx.getConcreteRegisterValue(ctx.registers.rsi)
    # Process the format string
    print(format_str.format(arg2))
    return len(format_str)

# Map hooks to addresses
customRelocation = [
    ('strlen', strlenHandler, 0x10000000),
    ('printf', printfHandler, 0x10000001),
]

# Hooking handler
def hookingHandler(ctx):
    pc = ctx.getConcreteRegisterValue(ctx.registers.rip)
    for rel in customRelocation:
        if rel[2] == pc:
            # Call the hook function
            ret_value = rel[1](ctx)
            # Set the return value
            ctx.setConcreteRegisterValue(ctx.registers.rax, ret_value)
            # Skip the call
            ret_addr = ctx.getConcreteMemoryValue(MemoryAccess(
                ctx.getConcreteRegisterValue(ctx.registers.rsp), CPUSIZE.QWORD))
            ctx.setConcreteRegisterValue(ctx.registers.rip, ret_addr)
            # Restore stack
            ctx.setConcreteRegisterValue(ctx.registers.rsp, 
                ctx.getConcreteRegisterValue(ctx.registers.rsp) + CPUSIZE.QWORD)
```

Sources: [src/examples/python/hooking_libc.py:94-191](), [src/examples/python/small_x86-64_symbolic_emulator.py:115-322]()

## Constraint Solving Examples

Triton can solve for values that satisfy given constraints:

```python
from triton import *

# Create context
ctx = TritonContext(ARCH.X86_64)
astCtxt = ctx.getAstContext()

# Create symbolic variables
x = ctx.symbolizeRegister(ctx.registers.rax)
y = ctx.symbolizeRegister(ctx.registers.rbx)

# Create a constraint: x + y == 41
constraint = astCtxt.equal(
    astCtxt.bvadd(x.getAst(), y.getAst()),
    astCtxt.bv(41, 64)
)

# Solve for x and y
model = ctx.getModel(constraint)

# Print solutions
for k, v in model.items():
    symVar = ctx.getSymbolicVariable(k)
    print(f"{symVar.getName()} = {v.getValue()}")
```

### Path Constraints and Solving

```python
# Get path constraints from the last execution
pathConstraints = ctx.getPathConstraints()

# Define previous constraints (start with True)
previousConstraints = astCtxt.equal(astCtxt.bvtrue(), astCtxt.bvtrue())

# Iterate through path constraints
for pc in pathConstraints:
    # Check if there are multiple branches
    if pc.isMultipleBranches():
        branches = pc.getBranchConstraints()
        for branch in branches:
            # Find branches not taken
            if branch['isTaken'] == False:
                # Create a model for the alternate path
                model = ctx.getModel(astCtxt.land([
                    previousConstraints, 
                    branch['constraint']
                ]))
                # Use model to find new inputs
                
    # Update previous constraints with taken predicate
    previousConstraints = astCtxt.land([
        previousConstraints, 
        pc.getTakenPredicate()
    ])
```

Sources: [src/testers/unittests/test_simulation.py:241-281](), [src/examples/python/ctf-writeups/hackover-ctf-2015-r150/solve.py:234-265]()

## Next Steps

Once you're comfortable with Triton's basics, you can explore more advanced topics and use cases:

1. Learn more about the architecture and key components in [Core Architecture](#2)
2. Explore the [Symbolic Engine](#3.1) for detailed symbolic execution capabilities
3. Learn about the [AST system](#3.2) for manipulating symbolic expressions
4. Check out the [Python API](#4) for a complete reference of all available functions

Sources: [README.md:55-60]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/libtriton/arch/architecture.cpp](src/libtriton/arch/architecture.cpp)
- [src/libtriton/arch/arm/aarch64/aarch64Cpu.cpp](src/libtriton/arch/arm/aarch64/aarch64Cpu.cpp)
- [src/libtriton/arch/arm/arm32/arm32Cpu.cpp](src/libtriton/arch/arm/arm32/arm32Cpu.cpp)
- [src/libtriton/arch/x86/x8664Cpu.cpp](src/libtriton/arch/x86/x8664Cpu.cpp)
- [src/libtriton/arch/x86/x86Cpu.cpp](src/libtriton/arch/x86/x86Cpu.cpp)
- [src/libtriton/arch/x86/x86Specifications.cpp](src/libtriton/arch/x86/x86Specifications.cpp)
- [src/libtriton/bindings/python/namespaces/initArchNamespace.cpp](src/libtriton/bindings/python/namespaces/initArchNamespace.cpp)
- [src/libtriton/bindings/python/namespaces/initOpcodesNamespace.cpp](src/libtriton/bindings/python/namespaces/initOpcodesNamespace.cpp)
- [src/libtriton/bindings/python/namespaces/initRegNamespace.cpp](src/libtriton/bindings/python/namespaces/initRegNamespace.cpp)
- [src/libtriton/context/context.cpp](src/libtriton/context/context.cpp)
- [src/libtriton/includes/triton/aarch64Cpu.hpp](src/libtriton/includes/triton/aarch64Cpu.hpp)
- [src/libtriton/includes/triton/archEnums.hpp](src/libtriton/includes/triton/archEnums.hpp)
- [src/libtriton/includes/triton/architecture.hpp](src/libtriton/includes/triton/architecture.hpp)
- [src/libtriton/includes/triton/arm32Cpu.hpp](src/libtriton/includes/triton/arm32Cpu.hpp)
- [src/libtriton/includes/triton/context.hpp](src/libtriton/includes/triton/context.hpp)
- [src/libtriton/includes/triton/cpuInterface.hpp](src/libtriton/includes/triton/cpuInterface.hpp)
- [src/libtriton/includes/triton/externalLibs.hpp](src/libtriton/includes/triton/externalLibs.hpp)
- [src/libtriton/includes/triton/shortcutRegister.hpp](src/libtriton/includes/triton/shortcutRegister.hpp)
- [src/libtriton/includes/triton/x8664Cpu.hpp](src/libtriton/includes/triton/x8664Cpu.hpp)
- [src/libtriton/includes/triton/x86Cpu.hpp](src/libtriton/includes/triton/x86Cpu.hpp)
- [src/libtriton/includes/triton/x86Specifications.hpp](src/libtriton/includes/triton/x86Specifications.hpp)

</details>



The Core Architecture of Triton defines the fundamental components and their interactions that enable dynamic binary analysis capabilities. This page describes the main architectural components, their responsibilities, and how they work together to support symbolic execution, taint analysis, and constraint solving across multiple CPU architectures.

For information about specific architecture implementations, see [Architecture Support](#2.2).

## Overview of Core Components

Triton's architecture follows a modular design that separates concerns into distinct components while maintaining a cohesive interface through the `TritonContext` class.

```mermaid
graph TD
    subgraph "Main User Interface"
        TritonContext["TritonContext"]
    end

    subgraph "Core Analysis Engines"
        SymbolicEngine["SymbolicEngine"]
        TaintEngine["TaintEngine"]
        SolverEngine["SolverEngine"]
    end

    subgraph "Architecture Support"
        Architecture["Architecture"]
        CpuInterface["CpuInterface"]
        x86["x86 Implementation"]
        x8664["x86-64 Implementation"]
        arm32["ARM32 Implementation"]
        aarch64["AArch64 Implementation"]
        riscv["RISC-V Implementation"]
    end

    subgraph "Expression Representation"
        AstContext["AstContext"]
        AstNodes["AST Nodes"]
    end
    
    TritonContext --> Architecture
    TritonContext --> SymbolicEngine
    TritonContext --> TaintEngine
    TritonContext --> SolverEngine
    TritonContext --> AstContext
    
    Architecture --> CpuInterface
    CpuInterface --> x86
    CpuInterface --> x8664
    CpuInterface --> arm32
    CpuInterface --> aarch64
    CpuInterface --> riscv
    
    SymbolicEngine --> AstContext
    SolverEngine --> AstContext
    TaintEngine --> SymbolicEngine
```

Sources:
- [src/libtriton/engines/symbolic/symbolicEngine.cpp:23-44]()(constructor showing dependencies)
- [src/libtriton/arch/architecture.cpp:53-71]()(architecture initialization)
- [src/libtriton/context/context.cpp]()(context implementation)

## TritonContext: The Central Interface

`TritonContext` serves as the main entry point for using Triton. It coordinates all the components and provides a unified API for binary analysis. This class acts as a facade that manages interactions between different subsystems.

```mermaid
classDiagram
    class TritonContext {
        +setArchitecture(architecture_e)
        +processing(Instruction)
        +buildSemantics(Instruction)
        +getSymbolicRegister(Register)
        +getSymbolicMemory(address)
        +getModel(AstNode)
        +taintRegister(Register)
        +taintMemory(MemoryAccess)
        +symbolizeRegister(Register)
        +symbolizeMemory(MemoryAccess)
        +simplify(AstNode)
    }
    
    class SymbolicEngine {
        +newSymbolicExpression()
        +newSymbolicVariable()
        +getSymbolicExpression()
        +getSymbolicRegister()
        +getOperandAst()
    }
    
    class TaintEngine {
        +taintRegister()
        +taintMemory()
        +isTainted()
    }
    
    class SolverEngine {
        +getModel()
        +getModels()
        +isSat()
    }
    
    class Architecture {
        +setArchitecture()
        +disassembly()
        +getRegister()
        +getParentRegister()
        +getConcreteRegisterValue()
    }
    
    TritonContext --> SymbolicEngine : manages
    TritonContext --> TaintEngine : manages
    TritonContext --> SolverEngine : manages
    TritonContext --> Architecture : manages
```

The `TritonContext` class delegates operations to the appropriate components:
- Architecture-specific operations to the `Architecture` class
- Symbolic execution to the `SymbolicEngine`
- Taint analysis to the `TaintEngine`
- Constraint solving to the `SolverEngine`

Python users interact primarily with the `TritonContext` class through the Python bindings, which expose most of Triton's functionality.

Sources:
- [src/libtriton/bindings/python/objects/pyTritonContext.cpp:18-456]()(Python API documentation)
- [src/libtriton/bindings/python/modules/tritonCallbacks.cpp:214-227]()(TritonContext constructor in Python)

## Architecture Abstraction Layer

The `Architecture` class provides an abstraction layer to support multiple CPU architectures in Triton. It manages the concrete state of registers and memory, and delegates architecture-specific operations to the appropriate CPU implementation.

```mermaid
classDiagram
    class Architecture {
        -architecture_e arch
        -CpuInterface* cpu
        +setArchitecture(architecture_e)
        +disassembly(Instruction)
        +getRegister(register_e)
        +getParentRegister(Register)
        +getConcreteRegisterValue(Register)
        +setConcreteRegisterValue(Register, value)
        +getConcreteMemoryValue(address)
        +setConcreteMemoryValue(address, value)
    }
    
    class CpuInterface {
        <<interface>>
        +disassembly(Instruction)
        +isFlag(register_e)
        +isRegister(register_e)
        +getRegister(register_e)
        +getConcreteRegisterValue(Register)
        +getConcreteMemoryValue(address)
    }
    
    class x86Cpu {
        +disassembly(Instruction)
        +getRegister(register_e)
        +isFlag(register_e)
    }
    
    class x8664Cpu {
        +disassembly(Instruction)
        +getRegister(register_e)
        +isFlag(register_e)
    }
    
    class arm32Cpu {
        +disassembly(Instruction)
        +getRegister(register_e)
        +isFlag(register_e)
        +isThumb()
        +setThumb(bool)
    }
    
    class aarch64Cpu {
        +disassembly(Instruction)
        +getRegister(register_e)
        +isFlag(register_e)
    }
    
    Architecture o-- CpuInterface : contains
    CpuInterface <|-- x86Cpu : implements
    CpuInterface <|-- x8664Cpu : implements
    CpuInterface <|-- arm32Cpu : implements
    CpuInterface <|-- aarch64Cpu : implements
```

The architecture abstraction layer follows a strategy pattern, allowing Triton to support different CPU architectures through a common interface.

Key components:
- `architecture_e`: An enumeration of supported architectures (ARCH_X86, ARCH_X86_64, ARCH_ARM32, ARCH_AARCH64, ARCH_RV32, ARCH_RV64)
- `CpuInterface`: Abstract interface that all CPU implementations must follow
- CPU implementations (x86Cpu, x8664Cpu, arm32Cpu, aarch64Cpu, riscv32Cpu, riscv64Cpu): Concrete implementations for different architectures

When a user sets the architecture via `tritonContext.setArchitecture()`, the appropriate CPU implementation is instantiated and used for all subsequent operations.

Sources:
- [src/libtriton/arch/architecture.cpp:53-71]()(architecture initialization)
- [src/libtriton/includes/triton/archEnums.hpp:32-40]()(architecture enumeration)
- [src/libtriton/includes/triton/cpuInterface.hpp:40-185]()(CPU interface definition)

## Symbolic Execution Engine

The Symbolic Engine is the core component that handles symbolic execution in Triton. It creates and manages symbolic expressions and variables, and provides methods to compute the symbolic values of registers and memory.

```mermaid
graph TD
    subgraph "SymbolicEngine"
        SymbolicExpressions["Symbolic Expressions"]
        SymbolicVariables["Symbolic Variables"]
        MemorySymbolic["Memory Symbolic State"]
        RegisterSymbolic["Register Symbolic State"]
    end
    
    subgraph "Expression Creation"
        NewExpr["newSymbolicExpression()"]
        NewVar["newSymbolicVariable()"]
    end
    
    subgraph "AST Operations"
        GetAst["getOperandAst()"]
        GetRegAst["getRegisterAst()"]
        GetMemAst["getMemoryAst()"]
    end
    
    subgraph "Symbolization"
        SymbolizeReg["symbolizeRegister()"]
        SymbolizeMem["symbolizeMemory()"]
    end
    
    NewExpr --> SymbolicExpressions
    NewVar --> SymbolicVariables
    GetAst --> SymbolicExpressions
    GetRegAst --> RegisterSymbolic
    GetMemAst --> MemorySymbolic
    SymbolizeReg --> RegisterSymbolic
    SymbolizeMem --> MemorySymbolic
```

The Symbolic Engine tracks the symbolic state of the program being analyzed, allowing Triton to reason about the values that registers and memory locations can take.

Key components:
- `SymbolicExpression`: Represents a symbolic formula that defines the value of a register, memory location, or temporary computation
- `SymbolicVariable`: Represents an input to the program that can take any value within its domain
- Memory and register maps: Map concrete registers and memory addresses to their symbolic expressions

The Symbolic Engine provides several important methods:
- `newSymbolicExpression()`: Creates a new symbolic expression
- `newSymbolicVariable()`: Creates a new symbolic variable
- `getSymbolicExpressions()`: Returns all symbolic expressions
- `getSymbolicRegister()`: Returns the symbolic expression assigned to a register
- `getSymbolicMemory()`: Returns the symbolic expression assigned to a memory address
- `getOperandAst()`: Returns the AST corresponding to an operand

Sources:
- [src/libtriton/engines/symbolic/symbolicEngine.cpp:23-44]()(SymbolicEngine constructor)
- [src/libtriton/engines/symbolic/symbolicEngine.cpp:367-425]()(newSymbolicExpression implementation)
- [src/libtriton/engines/symbolic/symbolicEngine.cpp:663-673]()(newSymbolicVariable implementation)
- [src/libtriton/includes/triton/symbolicEngine.hpp:60-348]()(SymbolicEngine class definition)

## Abstract Syntax Tree System

The Abstract Syntax Tree (AST) system is used to represent symbolic formulas in Triton. It provides a way to express complex operations on symbolic values.

```mermaid
classDiagram
    class AstContext {
        +variable(SymbolicVariable)
        +bv(value, size)
        +equal(node1, node2)
        +extract(high, low, node)
        +concat(nodes)
        +ite(ifNode, thenNode, elseNode)
        +land(node1, node2)
        +lor(node1, node2)
        +lnot(node)
        +bvadd(node1, node2)
        +bvsub(node1, node2)
        +bvmul(node1, node2)
        +bvudiv(node1, node2)
        +bvshl(node1, node2)
        +bvlshr(node1, node2)
    }
    
    class AbstractNode {
        <<abstract>>
        +evaluate()
        +getChildren()
        +getBitvectorSize()
        +isSymbolized()
        +toString()
    }
    
    class BinaryNode {
        <<abstract>>
        -lhs: AbstractNode
        -rhs: AbstractNode
    }
    
    class UnaryNode {
        <<abstract>>
        -child: AbstractNode
    }
    
    class VariableNode {
        -symVar: SymbolicVariable
    }
    
    class BvNode {
        -value: value
        -size: size
    }
    
    AstContext --> AbstractNode : creates
    AbstractNode <|-- BinaryNode : extends
    AbstractNode <|-- UnaryNode : extends
    AbstractNode <|-- VariableNode : extends
    AbstractNode <|-- BvNode : extends
```

The AST system represents symbolic formulas as a tree of nodes, where each node represents an operation or a value. This allows Triton to manipulate and reason about symbolic expressions.

Key components:
- `AstContext`: Factory for creating AST nodes
- `AbstractNode`: Base class for all AST nodes
- Node types: Various node types for different operations (binary operations, unary operations, variables, constants, etc.)

The AST system is used by the Symbolic Engine to represent symbolic expressions and by the Solver Engine to solve constraints.

Sources:
- [src/libtriton/engines/symbolic/symbolicEngine.cpp:367-425]()(AST usage in newSymbolicExpression)
- [src/libtriton/includes/triton/symbolicEngine.hpp:60-348]()(AST usage in SymbolicEngine)

## Instruction Processing Flow

The instruction processing flow in Triton shows how an instruction is analyzed through the system, from disassembly to symbolic execution.

```mermaid
sequenceDiagram
    participant User
    participant TritonContext
    participant Architecture
    participant CpuImpl as CPU Implementation
    participant IrBuilder
    participant SymbolicEngine
    
    User->>TritonContext: processing(Instruction)
    TritonContext->>Architecture: disassembly(Instruction)
    Architecture->>CpuImpl: disassembly(Instruction)
    CpuImpl-->>Architecture: Disassembled instruction
    Architecture-->>TritonContext: Disassembled instruction
    
    TritonContext->>TritonContext: buildSemantics(Instruction)
    TritonContext->>IrBuilder: buildSemantics(Instruction)
    IrBuilder->>Semantics: buildSemantics(Instruction)
    
    Note over Semantics: Architecture-specific semantics<br>Translates instruction into symbolic effects
    
    Semantics->>SymbolicEngine: createSymbolicExpression()
    SymbolicEngine-->>Semantics: Symbolic expression
    Semantics-->>IrBuilder: Symbolic expressions
    IrBuilder-->>TritonContext: Instruction with symbolic effects
    TritonContext-->>User: Processed instruction
```

The instruction processing flow illustrates how Triton analyzes an instruction:

1. The user calls `TritonContext.processing(instruction)`
2. The instruction is disassembled using the appropriate architecture implementation
3. The semantics of the instruction are built, translating the instruction into symbolic effects
4. Symbolic expressions are created to represent the effects of the instruction
5. The instruction with its symbolic effects is returned to the user

This process allows Triton to analyze the effects of instructions on the program's state, enabling symbolic execution and other analyses.

Sources:
- [src/libtriton/bindings/python/objects/pyTritonContext.cpp:307-308]()(processing method documentation)
- [src/libtriton/arch/architecture.cpp:236-252]()(disassembly implementation)
- [src/libtriton/arch/x86/x8664Cpu.cpp:510-639]()(x86-64 disassembly implementation)

## Architecture Support Matrix

Triton supports multiple CPU architectures through a common interface. The following table shows the currently supported architectures:

| Architecture | Description | Enum Value | Implementation Class |
|--------------|-------------|------------|----------------------|
| x86          | 32-bit x86  | ARCH_X86   | x86Cpu               |
| x86-64       | 64-bit x86  | ARCH_X86_64| x8664Cpu             |
| ARM32        | 32-bit ARM  | ARCH_ARM32 | Arm32Cpu             |
| AArch64      | 64-bit ARM  | ARCH_AARCH64 | AArch64Cpu         |
| RISC-V 32    | 32-bit RISC-V | ARCH_RV32 | riscv32Cpu          |
| RISC-V 64    | 64-bit RISC-V | ARCH_RV64 | riscv64Cpu          |

Each architecture implementation provides its own register set, instruction semantics, and other architecture-specific details, but all are accessed through the common `CpuInterface` interface.

Sources:
- [src/libtriton/includes/triton/archEnums.hpp:32-40]()(architecture enumeration)
- [src/libtriton/arch/architecture.cpp:53-71]()(architecture initialization)

## Initialization and Configuration

When setting up Triton for analysis, the typical initialization flow is as follows:

```mermaid
flowchart TD
    Start([Start Analysis]) --> CreateContext["Create TritonContext"]
    CreateContext --> SetArch["Set Architecture"]
    SetArch --> SetModes["Set Analysis Modes"]
    SetModes --> PrepareMemory["Load Binary/Set Memory"]
    PrepareMemory --> SetRegisters["Set Initial Register Values"]
    SetRegisters --> DefineSymbolicVariables["Define Symbolic Variables"]
    DefineSymbolicVariables --> RunAnalysis["Run Analysis"]
    
    subgraph "Common Modes"
        Mode1["SYMBOLIZE_INDEX_ROTATION"]
        Mode2["TAINT_THROUGH_POINTERS"]
        Mode3["CONCRETIZE_UNDEFINED_REGISTERS"]
        Mode4["ONLY_ON_SYMBOLIZED"]
        Mode5["AST_OPTIMIZATIONS"]
    end
```

Triton's flexibility allows various configuration options through modes and callbacks, which can be set after creating a TritonContext and before running analysis:

1. **Create TritonContext**: Initialize the core analysis environment
2. **Set Architecture**: Define the CPU architecture to analyze (e.g., `ARCH_X86_64`)
3. **Set Analysis Modes**: Configure analysis behavior (e.g., enable AST optimizations)
4. **Load Binary/Set Memory**: Load the program to analyze into Triton's memory
5. **Set Initial Register Values**: Set the initial state of registers
6. **Define Symbolic Variables**: Create symbolic variables for inputs
7. **Run Analysis**: Process instructions and analyze the results

This initialization process prepares Triton for analyzing a binary with the desired configuration.

Sources:
- [src/libtriton/bindings/python/objects/pyTritonContext.cpp:323-324]()(setArchitecture method documentation)
- [src/libtriton/bindings/python/objects/pyTritonContext.cpp:352-353]()(setMode method documentation)

## Integration with Python

Triton provides comprehensive Python bindings, allowing users to build analysis tools in Python while leveraging the performance of the C++ core.

```mermaid
graph TD
    subgraph "Python API"
        PyTritonContext["PyTritonContext"]
        PyAstContext["PyAstContext"]
        PyInstruction["PyInstruction"]
        PyRegister["PyRegister"]
        PySymbolicExpression["PySymbolicExpression"]
    end
    
    subgraph "C++ Core"
        TritonContext["TritonContext"]
        AstContext["AstContext"]
        Instruction["Instruction"]
        Register["Register"]
        SymbolicExpression["SymbolicExpression"]
    end
    
    PyTritonContext --> TritonContext
    PyAstContext --> AstContext
    PyInstruction --> Instruction
    PyRegister --> Register
    PySymbolicExpression --> SymbolicExpression
```

The Python bindings provide a one-to-one mapping of Triton's C++ API, making it easy to use Triton's full functionality from Python. This enables users to write powerful analysis scripts without having to work directly with C++.

Example Python usage:
```python
from triton import TritonContext, ARCH, REG

# Create a Triton context and set the architecture
ctx = TritonContext()
ctx.setArchitecture(ARCH.X86_64)

# Create an instruction
instruction = ctx.Instruction(b"\x48\x89\xd8")  # mov rax, rbx

# Set initial register values
ctx.setConcreteRegisterValue(ctx.registers.rbx, 0x1122334455667788)

# Process the instruction
ctx.processing(instruction)

# Get the symbolic expression for rax
raxExpr = ctx.getSymbolicRegister(ctx.registers.rax)
print(raxExpr)
```

Sources:
- [src/libtriton/bindings/python/modules/tritonCallbacks.cpp:73-245]()(Python module initialization)
- [src/libtriton/bindings/python/objects/pyTritonContext.cpp:18-456]()(Python TritonContext documentation)

## Summary

Triton's core architecture provides a flexible and powerful framework for dynamic binary analysis. The key components work together to enable symbolic execution, taint analysis, and constraint solving:

1. **TritonContext**: The main interface that coordinates all components
2. **Architecture**: An abstraction layer for multiple CPU architectures
3. **Symbolic Engine**: Manages symbolic expressions and variables
4. **Taint Engine**: Performs taint analysis on data flow
5. **Solver Engine**: Interfaces with SMT solvers for constraint solving
6. **AST System**: Represents symbolic formulas

This modular design allows Triton to be used for a wide range of applications, including vulnerability discovery, reverse engineering, and program verification.

Sources:
- [src/libtriton/context/context.cpp:31-37]()(Triton description)

---

# Page: TritonContext

# TritonContext

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/libtriton/arch/x86/x86Specifications.cpp](src/libtriton/arch/x86/x86Specifications.cpp)
- [src/libtriton/bindings/python/modules/tritonCallbacks.cpp](src/libtriton/bindings/python/modules/tritonCallbacks.cpp)
- [src/libtriton/bindings/python/namespaces/initArchNamespace.cpp](src/libtriton/bindings/python/namespaces/initArchNamespace.cpp)
- [src/libtriton/bindings/python/namespaces/initOpcodesNamespace.cpp](src/libtriton/bindings/python/namespaces/initOpcodesNamespace.cpp)
- [src/libtriton/bindings/python/namespaces/initRegNamespace.cpp](src/libtriton/bindings/python/namespaces/initRegNamespace.cpp)
- [src/libtriton/bindings/python/objects/pyTritonContext.cpp](src/libtriton/bindings/python/objects/pyTritonContext.cpp)
- [src/libtriton/context/context.cpp](src/libtriton/context/context.cpp)
- [src/libtriton/engines/symbolic/symbolicEngine.cpp](src/libtriton/engines/symbolic/symbolicEngine.cpp)
- [src/libtriton/includes/triton/archEnums.hpp](src/libtriton/includes/triton/archEnums.hpp)
- [src/libtriton/includes/triton/context.hpp](src/libtriton/includes/triton/context.hpp)
- [src/libtriton/includes/triton/externalLibs.hpp](src/libtriton/includes/triton/externalLibs.hpp)
- [src/libtriton/includes/triton/pythonObjects.hpp](src/libtriton/includes/triton/pythonObjects.hpp)
- [src/libtriton/includes/triton/shortcutRegister.hpp](src/libtriton/includes/triton/shortcutRegister.hpp)
- [src/libtriton/includes/triton/symbolicEngine.hpp](src/libtriton/includes/triton/symbolicEngine.hpp)
- [src/libtriton/includes/triton/x86Specifications.hpp](src/libtriton/includes/triton/x86Specifications.hpp)

</details>



## Purpose and Scope

The `TritonContext` class serves as the central orchestrator and entry point for all Triton framework operations. It manages the lifecycle and interactions of all core subsystems including architecture specification, symbolic execution, taint analysis, SMT solving, and IR building. This document covers the structure, initialization, and usage of the `TritonContext` class in both C++ and Python APIs.

For information about specific engines managed by the context, see:
- Architecture support: [Architecture Support](#2.2)
- Symbolic execution: [SymbolicEngine](#3.1)
- Taint analysis: [Taint Engine](#3.4)
- IR building: [IR Builder](#2.4)

---

## Role as Central Orchestrator

The `TritonContext` class is the primary interface between user code and Triton's internal subsystems. It owns and coordinates all engines, maintains architectural state, and provides a unified API for analysis operations. Every operation in Triton—from processing instructions to querying symbolic state—flows through a `TritonContext` instance.

**Key Responsibilities:**
- **Lifecycle Management**: Initializes and destroys all engine instances
- **Architecture Configuration**: Sets up CPU-specific components (x86, AArch64, ARM32, RISC-V)
- **State Coordination**: Synchronizes concrete and symbolic state across engines
- **API Gateway**: Provides unified interface for all analysis operations

Sources: [src/libtriton/includes/triton/context.hpp:43-106](), [src/libtriton/context/context.cpp:24-158]()

---

## Internal Structure

The following diagram shows the components owned and managed by `TritonContext`:

```mermaid
graph TB
    Context["triton::Context<br/>(Central Orchestrator)"]
    
    subgraph "Core Components"
        Arch["arch: Architecture<br/>CPU state & disassembly"]
        IrBuilder["irBuilder: IrBuilder*<br/>Semantic translation"]
        AstCtxt["astCtxt: SharedAstContext<br/>AST node factory"]
    end
    
    subgraph "Analysis Engines"
        Symbolic["symbolic: SymbolicEngine*<br/>Symbolic expressions & variables"]
        Taint["taint: TaintEngine*<br/>Taint propagation"]
        Solver["solver: SolverEngine*<br/>Constraint solving"]
        Lifting["lifting: LiftingEngine*<br/>LLVM IR generation"]
    end
    
    subgraph "Configuration"
        Modes["modes: SharedModes<br/>Analysis modes"]
        Callbacks["callbacks: Callbacks<br/>User hooks"]
        Registers["registers: ShortcutRegister<br/>Register shortcuts"]
    end
    
    Context --> Arch
    Context --> IrBuilder
    Context --> AstCtxt
    Context --> Symbolic
    Context --> Taint
    Context --> Solver
    Context --> Lifting
    Context --> Modes
    Context --> Callbacks
    Context --> Registers
    
    IrBuilder -.uses.-> Arch
    IrBuilder -.uses.-> Symbolic
    IrBuilder -.uses.-> Taint
    Symbolic -.uses.-> AstCtxt
    Symbolic -.uses.-> Modes
    Taint -.uses.-> Arch
    Solver -.uses.-> AstCtxt
```

**Component Details:**

| Component | Type | Purpose |
|-----------|------|---------|
| `arch` | `Architecture` | Manages CPU state, register/memory access, and Capstone disassembly |
| `irBuilder` | `IrBuilder*` | Translates instructions to semantic operations |
| `astCtxt` | `SharedAstContext` | Factory for creating and managing AST nodes |
| `symbolic` | `SymbolicEngine*` | Tracks symbolic expressions and variables |
| `taint` | `TaintEngine*` | Propagates taint through operations |
| `solver` | `SolverEngine*` | Interfaces with Z3/Bitwuzla for constraint solving |
| `lifting` | `LiftingEngine*` | Converts ASTs to LLVM IR (optional) |
| `modes` | `SharedModes` | Configuration flags (AST_OPTIMIZATIONS, ALIGNED_MEMORY, etc.) |
| `callbacks` | `Callbacks` | User-defined hooks for events |
| `registers` | `ShortcutRegister` | Convenient access to architecture registers |

Sources: [src/libtriton/includes/triton/context.hpp:66-93](), [src/libtriton/context/context.cpp:51-124]()

---

## Initialization and Configuration

### C++ Initialization

```cpp
// Default constructor (no architecture set)
triton::Context ctx;

// Constructor with architecture
triton::Context ctx(triton::arch::ARCH_X86_64);

// Manual architecture setup
triton::Context ctx;
ctx.setArchitecture(triton::arch::ARCH_X86_64);
```

### Python Initialization

```python
from triton import TritonContext, ARCH

# Default constructor
ctx = TritonContext()

# With architecture
ctx = TritonContext(ARCH.X86_64)

# Manual setup
ctx = TritonContext()
ctx.setArchitecture(ARCH.X86_64)
```

### Architecture Selection

The architecture must be set before most operations. Setting the architecture:
1. Initializes the appropriate `CpuInterface` implementation (x86Cpu, AArch64Cpu, etc.)
2. Creates the `IrBuilder` with architecture-specific semantics
3. Initializes `SymbolicEngine`, `TaintEngine`, and `SolverEngine`
4. Populates the `registers` shortcut object

```mermaid
flowchart LR
    Start["setArchitecture()"]
    CheckValid{"Architecture<br/>valid?"}
    ClearOld["clearArchitecture()<br/>Delete old engines"]
    CreateArch["Create new Architecture<br/>(x86Cpu, AArch64Cpu, etc.)"]
    CreateEngines["Initialize engines:<br/>- IrBuilder<br/>- SymbolicEngine<br/>- TaintEngine<br/>- SolverEngine<br/>- LiftingEngine"]
    InitRegs["registers.init(arch)"]
    End["Architecture ready"]
    
    Start --> CheckValid
    CheckValid -->|Yes| ClearOld
    CheckValid -->|No| Error["Throw exception"]
    ClearOld --> CreateArch
    CreateArch --> CreateEngines
    CreateEngines --> InitRegs
    InitRegs --> End
```

Sources: [src/libtriton/context/context.cpp:178-239](), [src/libtriton/bindings/python/objects/pyTritonContext.cpp:211-231]()

---

## Instruction Processing Pipeline

The `TritonContext` provides methods to process instructions through its analysis engines. The main entry point is `processing()`, which orchestrates all subsystems.

### Processing Flow

```mermaid
flowchart TB
    Input["Instruction object"]
    Disasm["disassembly(inst)<br/>Capstone disassembly"]
    PreIR["irBuilder->preIrInit(inst)<br/>Setup implicit reads"]
    BuildSem["buildSemantics(inst)<br/>Dispatch to arch-specific handler"]
    PostIR["irBuilder->postIrInit(inst)<br/>Setup implicit writes"]
    Output["Instruction processed<br/>Symbolic expressions created<br/>Taint propagated"]
    
    Input --> Disasm
    Disasm --> PreIR
    PreIR --> BuildSem
    BuildSem --> PostIR
    PostIR --> Output
    
    subgraph "buildSemantics()"
        ArchDispatch["Architecture dispatch"]
        x86Handler["x86Semantics::mov_s()"]
        AArch64Handler["aarch64Semantics::ldr_s()"]
        CreateExpr["createSymbolicExpression()<br/>createSymbolicMemoryExpression()<br/>createSymbolicRegisterExpression()"]
        PropTaint["taintAssignment()<br/>taintUnion()"]
        
        ArchDispatch --> x86Handler
        ArchDispatch --> AArch64Handler
        x86Handler --> CreateExpr
        AArch64Handler --> CreateExpr
        CreateExpr --> PropTaint
    end
```

### Key Methods

| Method | Purpose |
|--------|---------|
| `disassembly(Instruction& inst)` | Disassembles instruction bytes using Capstone |
| `buildSemantics(Instruction& inst)` | Builds semantic representation (IR) |
| `processing(Instruction& inst)` | Complete pipeline: disassembly → semantics → engines |
| `processing(BasicBlock& block)` | Process multiple instructions |

**Example Usage:**

```cpp
// C++
triton::Context ctx(triton::arch::ARCH_X86_64);
triton::arch::Instruction inst;
inst.setOpcode("\x48\x89\xd8", 3); // mov rax, rbx
inst.setAddress(0x400000);

ctx.processing(inst);  // Disassemble + build semantics

// Access results
auto& exprs = inst.symbolicExpressions;
bool tainted = ctx.isRegisterTainted(ctx.registers.x86_rax);
```

```python
# Python
from triton import Instruction

ctx = TritonContext(ARCH.X86_64)
inst = Instruction(b"\x48\x89\xd8")  # mov rax, rbx
inst.setAddress(0x400000)

ctx.processing(inst)

# Access results
exprs = inst.getSymbolicExpressions()
tainted = ctx.isRegisterTainted(ctx.registers.x86_rax)
```

Sources: [src/libtriton/context/context.cpp:1191-1244](), [src/libtriton/includes/triton/context.hpp:350-357]()

---

## Engine Access and Interaction

`TritonContext` provides methods to interact with each managed engine. The context acts as a facade, delegating operations to the appropriate engine while maintaining consistency.

### Symbolic Execution Access

```cpp
// Create symbolic variables
auto symVar = ctx.symbolizeRegister(ctx.registers.x86_rax);

// Get symbolic expressions
auto symExpr = ctx.getSymbolicRegister(ctx.registers.x86_rbx);

// Access symbolic memory
auto memExpr = ctx.getSymbolicMemory(0x7fffffffe000);

// Get all symbolic expressions
auto allExprs = ctx.getSymbolicExpressions();
```

### Taint Analysis Access

```cpp
// Taint registers/memory
ctx.taintRegister(ctx.registers.x86_rax);
ctx.taintMemory(0x7fffffffe000);

// Check taint status
bool isTainted = ctx.isRegisterTainted(ctx.registers.x86_rax);

// Taint propagation
ctx.taintAssignment(dstReg, srcReg);  // Assignment semantics
ctx.taintUnion(dstReg, srcReg);       // Union semantics
```

### Solver Access

```cpp
// Create constraint
auto constraint = ctx.getPathPredicate();

// Solve for model
auto model = ctx.getModel(constraint);

// Check satisfiability
bool sat = ctx.isSat(constraint);

// Get multiple models
auto models = ctx.getModels(constraint, 5);  // Get 5 models
```

### AST Access

```cpp
// Get AST context
auto& astCtxt = ctx.getAstContext();

// Build AST manually
auto node = astCtxt->bvadd(
    astCtxt->bv(10, 64),
    astCtxt->bv(20, 64)
);

// Simplify AST
auto simplified = ctx.simplify(node);
```

Sources: [src/libtriton/includes/triton/context.hpp:359-543]()

---

## State Management

The `TritonContext` manages both concrete and symbolic state for registers and memory.

### Concrete State Operations

```mermaid
graph TB
    subgraph "Register State"
        GetReg["getConcreteRegisterValue(reg)"]
        SetReg["setConcreteRegisterValue(reg, value)"]
        RegStorage["Architecture::registers<br/>(concrete values)"]
        
        GetReg --> RegStorage
        SetReg --> RegStorage
    end
    
    subgraph "Memory State"
        GetMem["getConcreteMemoryValue(addr)"]
        SetMem["setConcreteMemoryValue(addr, value)"]
        MemStorage["Architecture::memory<br/>(unordered_map)"]
        
        GetMem --> MemStorage
        SetMem --> MemStorage
    end
    
    subgraph "Callbacks"
        GetCb["GET_CONCRETE_REGISTER_VALUE<br/>GET_CONCRETE_MEMORY_VALUE"]
        SetCb["SET_CONCRETE_REGISTER_VALUE<br/>SET_CONCRETE_MEMORY_VALUE"]
        
        GetReg -.optional.-> GetCb
        GetMem -.optional.-> GetCb
        SetReg -.optional.-> SetCb
        SetMem -.optional.-> SetCb
    end
```

**Concrete State API:**

| Method | Description |
|--------|-------------|
| `getConcreteRegisterValue(Register& reg)` | Returns concrete value of register |
| `setConcreteRegisterValue(Register& reg, uint512 value)` | Sets concrete value of register |
| `getConcreteMemoryValue(uint64 addr)` | Returns concrete byte at address |
| `setConcreteMemoryValue(uint64 addr, uint8 value)` | Sets concrete byte at address |
| `getConcreteMemoryAreaValue(uint64 addr, usize size)` | Returns byte vector |
| `setConcreteMemoryAreaValue(uint64 addr, vector<uint8>)` | Sets byte vector |

### Symbolic State Operations

```cpp
// Concretization (remove symbolic tracking)
ctx.concretizeRegister(ctx.registers.x86_rax);
ctx.concretizeMemory(0x7fffffffe000);
ctx.concretizeAllRegister();
ctx.concretizeAllMemory();

// Symbolization (create symbolic variables)
auto symVar = ctx.symbolizeRegister(ctx.registers.x86_rax, "my_rax");
auto memVar = ctx.symbolizeMemory(MemoryAccess(0x7fffffffe000, 8), "my_mem");

// Query symbolic state
bool isSymbolized = ctx.isRegisterSymbolized(ctx.registers.x86_rax);
auto symExpr = ctx.getSymbolicRegister(ctx.registers.x86_rax);
```

**State Synchronization:** When setting concrete values, the symbolic state is NOT automatically updated. Users must call `concretize*()` methods to synchronize symbolic and concrete states.

Sources: [src/libtriton/context/context.cpp:289-427](), [src/libtriton/includes/triton/context.hpp:185-232]()

---

## Modes and Configuration

The `TritonContext` supports various configuration modes that affect analysis behavior.

### Available Modes

| Mode | Description |
|------|-------------|
| `ALIGNED_MEMORY` | Cache aligned memory accesses for performance |
| `AST_OPTIMIZATIONS` | Enable algebraic simplifications during AST construction |
| `ONLY_ON_SYMBOLIZED` | Only track symbolized memory/registers |
| `ONLY_ON_TAINTED` | Only track tainted memory/registers |
| `CONCRETIZE_UNDEFINED_REGISTERS` | Auto-concretize undefined registers |
| `CONSTANT_FOLDING` | Fold constant sub-expressions |
| `SYMBOLIZE_INDEX_ROTATION` | Symbolize vector index rotations |

**Mode Management:**

```cpp
// Enable mode
ctx.setMode(triton::modes::AST_OPTIMIZATIONS, true);

// Disable mode
ctx.setMode(triton::modes::ALIGNED_MEMORY, false);

// Check mode status
bool enabled = ctx.isModeEnabled(triton::modes::AST_OPTIMIZATIONS);

// Clear all modes
ctx.clearModes();
```

```python
# Python
ctx.setMode(MODE.AST_OPTIMIZATIONS, True)
enabled = ctx.isModeEnabled(MODE.AST_OPTIMIZATIONS)
```

Sources: [src/libtriton/context/context.cpp:1383-1395](), [src/libtriton/includes/triton/context.hpp:585-591]()

---

## Callback System

The callback system allows users to intercept and customize behavior at key points in the analysis pipeline.

### Callback Types

```mermaid
graph LR
    subgraph "Concrete Value Callbacks"
        GetMemCb["GET_CONCRETE_MEMORY_VALUE"]
        GetRegCb["GET_CONCRETE_REGISTER_VALUE"]
        SetMemCb["SET_CONCRETE_MEMORY_VALUE"]
        SetRegCb["SET_CONCRETE_REGISTER_VALUE"]
    end
    
    subgraph "Symbolic Callbacks"
        SymSimp["SYMBOLIC_SIMPLIFICATION"]
    end
    
    UserCode["User Callback Function"]
    
    GetMemCb -.invokes.-> UserCode
    GetRegCb -.invokes.-> UserCode
    SetMemCb -.invokes.-> UserCode
    SetRegCb -.invokes.-> UserCode
    SymSimp -.invokes.-> UserCode
```

**Callback Registration (Python Example):**

```python
def my_memory_callback(ctx, mem):
    """Called when reading concrete memory"""
    addr = mem.getAddress()
    print(f"Reading from 0x{addr:x}")
    # Can modify memory here
    return

ctx.addCallback(CALLBACK.GET_CONCRETE_MEMORY_VALUE, my_memory_callback)

# Remove callback
ctx.removeCallback(CALLBACK.GET_CONCRETE_MEMORY_VALUE, my_memory_callback)

# Clear all callbacks
ctx.clearCallbacks()
```

**Use Cases:**
- Implement custom memory models (e.g., lazy loading from file)
- Hook register accesses for debugging
- Apply custom simplification rules to symbolic expressions
- Instrument specific memory ranges

Sources: [src/libtriton/bindings/python/objects/pyTritonContext.cpp:489-820](), [src/libtriton/includes/triton/context.hpp:593-599]()

---

## Python API Overview

The Python bindings provide a near 1:1 mapping to the C++ API with Pythonic conveniences.

### PyTritonContext Structure

```mermaid
graph TB
    PyCtx["PyTritonContext<br/>(Python wrapper)"]
    CppCtx["triton::Context<br/>(C++ instance)"]
    RefFlag["ref: bool<br/>(ownership flag)"]
    RegAttr["regAttr: PyObject*<br/>(registers namespace)"]
    
    PyCtx --> CppCtx
    PyCtx --> RefFlag
    PyCtx --> RegAttr
    
    RegAttrDict["Python dict:<br/>{'rax': Register, 'rbx': Register, ...}"]
    RegAttr --> RegAttrDict
    
    PyMethod["Python methods:<br/>processing()<br/>setArchitecture()<br/>getSymbolicRegister()<br/>etc."]
    
    PyMethod -.delegates to.-> CppCtx
```

### Key Python Features

**Register Shortcuts:**
```python
ctx = TritonContext(ARCH.X86_64)

# Access registers via shortcut
rax = ctx.registers.rax
rbx = ctx.registers.rbx

# Alternative: get register by name
rax = ctx.getRegister(REG.X86_64.RAX)
```

**Operator Overloading for AST:**
```python
# Build AST using Python operators
ast = ctx.getAstContext()
a = ast.variable(ctx.newSymbolicVariable(64))
b = ast.variable(ctx.newSymbolicVariable(64))

# Pythonic operators
expr = (a + b) * 2
expr = (a >> 8) & 0xff
```

**Namespace Access:**
```python
from triton import ARCH, REG, MODE, CALLBACK, OPCODE, AST_NODE

# Architecture constants
ctx.setArchitecture(ARCH.X86_64)

# Register IDs
reg = ctx.getRegister(REG.X86_64.RAX)

# Modes
ctx.setMode(MODE.AST_OPTIMIZATIONS, True)

# Callbacks
ctx.addCallback(CALLBACK.GET_CONCRETE_MEMORY_VALUE, handler)
```

### Type Conversion

The Python bindings handle automatic conversion between Python and C++ types:

| Python Type | C++ Type | Notes |
|-------------|----------|-------|
| `int` | `triton::uint64`, `triton::uint512` | Automatic conversion |
| `bytes` | `triton::uint8*` | For instruction opcodes |
| `bool` | `bool` | Direct mapping |
| `TritonContext` | `triton::Context&` | Reference wrapper |
| `Instruction` | `triton::arch::Instruction` | Object wrapper |
| `Register` | `triton::arch::Register` | Object wrapper |
| `MemoryAccess` | `triton::arch::MemoryAccess` | Object wrapper |
| `AstNode` | `triton::ast::SharedAbstractNode` | Smart pointer wrapper |

Sources: [src/libtriton/bindings/python/objects/pyTritonContext.cpp:18-460](), [src/libtriton/includes/triton/pythonObjects.hpp:202-213]()

---

## Common Usage Patterns

### Pattern 1: Basic Instruction Analysis

```python
from triton import TritonContext, Instruction, ARCH

ctx = TritonContext(ARCH.X86_64)

# Set initial register state
ctx.setConcreteRegisterValue(ctx.registers.rax, 0x1234)
ctx.setConcreteRegisterValue(ctx.registers.rbx, 0x5678)

# Process instruction
inst = Instruction(b"\x48\x01\xd8")  # add rax, rbx
ctx.processing(inst)

# Get result
result = ctx.getConcreteRegisterValue(ctx.registers.rax)
print(f"RAX = 0x{result:x}")  # 0x68ac

# Get symbolic expression
symExpr = ctx.getSymbolicRegister(ctx.registers.rax)
print(symExpr.getAst())  # (bvadd (_ bv0x1234 64) (_ bv0x5678 64))
```

### Pattern 2: Path Constraint Collection

```python
ctx = TritonContext(ARCH.X86_64)
ctx.symbolizeRegister(ctx.registers.rax, "input")

# Process conditional branch
inst = Instruction(b"\x48\x85\xc0")  # test rax, rax
ctx.processing(inst)

inst = Instruction(b"\x74\x05")  # je +5
ctx.processing(inst)

# Add path constraint (branch taken)
pc = ctx.getPathPredicate()
print(pc)  # (= (bvand input input) (_ bv0 64))
```

### Pattern 3: Taint Analysis

```python
ctx = TritonContext(ARCH.X86_64)

# Taint input
ctx.taintRegister(ctx.registers.rdi)  # Mark first argument as tainted

# Process operations
inst1 = Instruction(b"\x48\x89\xf8")  # mov rax, rdi
ctx.processing(inst1)

inst2 = Instruction(b"\x48\x01\xc3")  # add rbx, rax
ctx.processing(inst2)

# Check taint propagation
print(ctx.isRegisterTainted(ctx.registers.rax))  # True
print(ctx.isRegisterTainted(ctx.registers.rbx))  # True
print(ctx.isRegisterTainted(ctx.registers.rcx))  # False
```

### Pattern 4: Memory Callbacks

```python
memory_data = {0x1000: 0x42, 0x1001: 0x43}

def mem_read_callback(ctx, mem):
    addr = mem.getAddress()
    if addr in memory_data:
        ctx.setConcreteMemoryValue(addr, memory_data[addr])

ctx = TritonContext(ARCH.X86_64)
ctx.addCallback(CALLBACK.GET_CONCRETE_MEMORY_VALUE, mem_read_callback)

# Now memory reads will trigger callback
inst = Instruction(b"\x8b\x04\x25\x00\x10\x00\x00")  # mov eax, [0x1000]
ctx.processing(inst)
result = ctx.getConcreteRegisterValue(ctx.registers.rax)
print(f"EAX = 0x{result:x}")  # 0x42
```

Sources: [src/libtriton/bindings/python/objects/pyTritonContext.cpp:18-460]()

---

## Thread Safety

The `TritonContext` class is **not thread-safe**. Each thread should use its own `TritonContext` instance. Concurrent access to a single context from multiple threads will result in undefined behavior.

For multi-threaded analysis:
- Create separate `TritonContext` instances per thread
- Use the copy constructor to duplicate state if needed (though deep copying is expensive)
- Synchronize access if sharing is absolutely necessary (not recommended)

Sources: [src/libtriton/context/context.cpp:24-158]()

---

## Summary

The `TritonContext` class provides:

- **Unified API**: Single entry point for all Triton operations
- **Lifecycle Management**: Automatic initialization and cleanup of engines
- **State Management**: Coordinated concrete and symbolic state
- **Flexibility**: Modes, callbacks, and configuration options
- **Language Bindings**: Native C++ and Python APIs

**Typical Workflow:**
1. Create `TritonContext` and set architecture
2. Configure modes and callbacks (optional)
3. Set initial concrete state (registers, memory)
4. Process instructions via `processing()`
5. Query results (symbolic expressions, taint, constraints)
6. Solve constraints via solver engine
7. Repeat or modify state for new analysis

Sources: [src/libtriton/includes/triton/context.hpp:1-655](), [src/libtriton/context/context.cpp:1-1565]()

---

# Page: Architecture Support

# Architecture Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/libtriton/arch/architecture.cpp](src/libtriton/arch/architecture.cpp)
- [src/libtriton/arch/arm/aarch64/aarch64Cpu.cpp](src/libtriton/arch/arm/aarch64/aarch64Cpu.cpp)
- [src/libtriton/arch/arm/arm32/arm32Cpu.cpp](src/libtriton/arch/arm/arm32/arm32Cpu.cpp)
- [src/libtriton/arch/x86/x8664Cpu.cpp](src/libtriton/arch/x86/x8664Cpu.cpp)
- [src/libtriton/arch/x86/x86Cpu.cpp](src/libtriton/arch/x86/x86Cpu.cpp)
- [src/libtriton/arch/x86/x86Specifications.cpp](src/libtriton/arch/x86/x86Specifications.cpp)
- [src/libtriton/bindings/python/namespaces/initArchNamespace.cpp](src/libtriton/bindings/python/namespaces/initArchNamespace.cpp)
- [src/libtriton/bindings/python/namespaces/initOpcodesNamespace.cpp](src/libtriton/bindings/python/namespaces/initOpcodesNamespace.cpp)
- [src/libtriton/bindings/python/namespaces/initRegNamespace.cpp](src/libtriton/bindings/python/namespaces/initRegNamespace.cpp)
- [src/libtriton/context/context.cpp](src/libtriton/context/context.cpp)
- [src/libtriton/includes/triton/aarch64Cpu.hpp](src/libtriton/includes/triton/aarch64Cpu.hpp)
- [src/libtriton/includes/triton/archEnums.hpp](src/libtriton/includes/triton/archEnums.hpp)
- [src/libtriton/includes/triton/architecture.hpp](src/libtriton/includes/triton/architecture.hpp)
- [src/libtriton/includes/triton/arm32Cpu.hpp](src/libtriton/includes/triton/arm32Cpu.hpp)
- [src/libtriton/includes/triton/context.hpp](src/libtriton/includes/triton/context.hpp)
- [src/libtriton/includes/triton/cpuInterface.hpp](src/libtriton/includes/triton/cpuInterface.hpp)
- [src/libtriton/includes/triton/externalLibs.hpp](src/libtriton/includes/triton/externalLibs.hpp)
- [src/libtriton/includes/triton/shortcutRegister.hpp](src/libtriton/includes/triton/shortcutRegister.hpp)
- [src/libtriton/includes/triton/x8664Cpu.hpp](src/libtriton/includes/triton/x8664Cpu.hpp)
- [src/libtriton/includes/triton/x86Cpu.hpp](src/libtriton/includes/triton/x86Cpu.hpp)
- [src/libtriton/includes/triton/x86Specifications.hpp](src/libtriton/includes/triton/x86Specifications.hpp)

</details>



This page documents how Triton provides support for multiple CPU architectures through a unified interface. Understanding this system is essential for using Triton with different architectures and extending it to support new ones.

## Overview

Triton's architecture support is designed to provide a consistent API regardless of the underlying CPU architecture. This allows users to write architecture-agnostic analysis tools while still leveraging architecture-specific features when needed.

The current version of Triton supports the following architectures:
- x86 (32-bit)
- x86-64 (64-bit)
- ARM32 (32-bit)
- AArch64 (64-bit)

Sources: [src/libtriton/includes/triton/architecture.hpp:43-227](src/libtriton/includes/triton/architecture.hpp:43-227)

## Architecture Interface Hierarchy

Triton implements architecture support through a layered design that abstracts the differences between CPU architectures.

### Class Hierarchy Diagram

```mermaid
classDiagram
    class CpuInterface {
        <<interface>>
        +disassembly(Instruction)
        +getConcreteMemoryValue()
        +getConcreteRegisterValue()
        +setConcreteMemoryValue()
        +setConcreteRegisterValue()
        +isFlag(register_e)
        +isRegister(register_e)
        +getProgramCounter()
        +getStackPointer()
        +isThumb()
        +setThumb(bool)
        +isMemoryExclusive()
        +setMemoryExclusiveTag()
    }
    
    class Architecture {
        -architecture_e arch
        -CpuInterface* cpu
        +setArchitecture(architecture_e)
        +getAllRegisters()
        +disassembly(Instruction)
        +getConcreteRegisterValue()
        +setConcreteRegisterValue()
    }
    
    class x86Cpu {
        +disassembly(Instruction)
        +getConcreteMemoryValue()
        +getConcreteRegisterValue()
    }
    
    class x8664Cpu {
        +disassembly(Instruction)
        +getConcreteMemoryValue()
        +getConcreteRegisterValue()
    }
    
    class Arm32Cpu {
        +disassembly(Instruction)
        +getConcreteMemoryValue()
        +getConcreteRegisterValue()
        +isThumb()
        +setThumb(bool)
        +isMemoryExclusive()
        +setMemoryExclusiveTag()
    }
    
    class AArch64Cpu {
        +disassembly(Instruction)
        +getConcreteMemoryValue()
        +getConcreteRegisterValue()
        +isMemoryExclusive()
        +setMemoryExclusiveTag()
    }
    
    class TritonContext {
        -Architecture* architecture
        +setArchitecture(architecture_e)
        +getConcreteRegisterValue()
        +setConcreteRegisterValue()
        +processing(Instruction)
    }
    
    CpuInterface <|-- x86Cpu
    CpuInterface <|-- x8664Cpu
    CpuInterface <|-- Arm32Cpu
    CpuInterface <|-- AArch64Cpu
    Architecture *-- CpuInterface
    TritonContext *-- Architecture
```

Sources: 
- [src/libtriton/includes/triton/cpuInterface.hpp:40-230](src/libtriton/includes/triton/cpuInterface.hpp:40-230)
- [src/libtriton/includes/triton/architecture.hpp:43-227](src/libtriton/includes/triton/architecture.hpp:43-227)
- [src/libtriton/includes/triton/x86Cpu.hpp:51-300](src/libtriton/includes/triton/x86Cpu.hpp:51-300)
- [src/libtriton/includes/triton/x8664Cpu.hpp:51-370](src/libtriton/includes/triton/x8664Cpu.hpp:51-370)
- [src/libtriton/includes/triton/arm32Cpu.hpp:59-207](src/libtriton/includes/triton/arm32Cpu.hpp:59-207)
- [src/libtriton/includes/triton/aarch64Cpu.hpp:59-291](src/libtriton/includes/triton/aarch64Cpu.hpp:59-291)

## Key Components

### CpuInterface

The `CpuInterface` is the abstract base class that defines the common interface for all CPU architectures. It declares pure virtual methods that must be implemented by each architecture-specific class.

Key methods include:
- Register management (isFlag, isRegister, getRegister)
- Memory access (getConcreteMemoryValue, setConcreteMemoryValue)
- Register access (getConcreteRegisterValue, setConcreteRegisterValue)
- Instruction disassembly (disassembly)
- Architecture information (getEndianness, gprSize, gprBitSize)

Sources: [src/libtriton/includes/triton/cpuInterface.hpp:40-230](src/libtriton/includes/triton/cpuInterface.hpp:40-230)

### Architecture Class

The `Architecture` class acts as a bridge between the `TritonContext` and the architecture-specific CPU implementation. It forwards calls to the appropriate CPU implementation based on the selected architecture.

```mermaid
sequenceDiagram
    participant User
    participant TritonContext
    participant Architecture
    participant CpuImplementation
    
    User->>TritonContext: setArchitecture(ARCH.X86_64)
    TritonContext->>Architecture: setArchitecture(ARCH.X86_64)
    Architecture->>CpuImplementation: create x8664Cpu instance
    
    User->>TritonContext: getRegister("rax")
    TritonContext->>Architecture: getRegister("rax")
    Architecture->>CpuImplementation: getRegister("rax")
    CpuImplementation-->>Architecture: Register object
    Architecture-->>TritonContext: Register object
    TritonContext-->>User: Register object
    
    User->>TritonContext: processing(instruction)
    TritonContext->>Architecture: disassembly(instruction)
    Architecture->>CpuImplementation: disassembly(instruction)
```

Sources: [src/libtriton/includes/triton/architecture.hpp:43-227](src/libtriton/includes/triton/architecture.hpp:43-227)

### Architecture-Specific CPU Classes

Each supported architecture has its own CPU implementation class that inherits from `CpuInterface`:

| CPU Class | Architecture | Description |
|-----------|--------------|-------------|
| x86Cpu | x86 (32-bit) | Implements the x86 (32-bit) instruction set and register model |
| x8664Cpu | x86-64 (64-bit) | Implements the x86-64 (64-bit) instruction set and register model |
| Arm32Cpu | ARM32 (32-bit) | Implements the ARM (32-bit) instruction set and register model |
| AArch64Cpu | AArch64 (64-bit) | Implements the ARM (64-bit) instruction set and register model |

Each CPU class provides concrete implementations of the methods declared in `CpuInterface`, tailored to the specific architecture.

Sources:
- [src/libtriton/includes/triton/x86Cpu.hpp:51-300](src/libtriton/includes/triton/x86Cpu.hpp:51-300)
- [src/libtriton/includes/triton/x8664Cpu.hpp:51-370](src/libtriton/includes/triton/x8664Cpu.hpp:51-370)
- [src/libtriton/includes/triton/arm32Cpu.hpp:59-207](src/libtriton/includes/triton/arm32Cpu.hpp:59-207)
- [src/libtriton/includes/triton/aarch64Cpu.hpp:59-291](src/libtriton/includes/triton/aarch64Cpu.hpp:59-291)

## Architecture Features Comparison

Each architecture has specific features, register sets, and characteristics:

| Feature | x86 | x86-64 | ARM32 | AArch64 |
|---------|-----|--------|-------|---------|
| GPR Size | 32 bits | 64 bits | 32 bits | 64 bits |
| Endianness | Little | Little | Little | Little |
| Main Registers | eax, ebx, ecx, etc. | rax, rbx, rcx, etc. | r0-r12, sp, lr, pc | x0-x30, sp, pc |
| Flag Registers | eflags | rflags | apsr | spsr |
| SIMD Support | MMX, SSE, AVX | MMX, SSE, AVX, AVX-512 | - | NEON |
| Special Features | - | - | Thumb mode | - |
| Exclusive Memory | No | No | Yes | Yes |

Sources:
- [src/libtriton/includes/triton/x86.spec:9-500](src/libtriton/includes/triton/x86.spec:9-500)
- [src/libtriton/includes/triton/x86Cpu.hpp:51-300](src/libtriton/includes/triton/x86Cpu.hpp:51-300)
- [src/libtriton/includes/triton/x8664Cpu.hpp:51-370](src/libtriton/includes/triton/x8664Cpu.hpp:51-370)
- [src/libtriton/includes/triton/arm32Cpu.hpp:59-207](src/libtriton/includes/triton/arm32Cpu.hpp:59-207)
- [src/libtriton/includes/triton/aarch64Cpu.hpp:59-291](src/libtriton/includes/triton/aarch64Cpu.hpp:59-291)

## Architecture-Specific Features

### ARM Thumb Mode

ARM32 supports Thumb mode, which uses a different instruction encoding that produces more compact code. Triton supports switching between ARM and Thumb modes:

```cpp
// Check if CPU is in Thumb mode
bool isThumb = ctx.isThumb();

// Set CPU to Thumb mode
ctx.setThumb(true);
```

The `Arm32Cpu` class maintains internal state to track the current execution mode and uses the appropriate Capstone engine (ARM or Thumb) for disassembly.

Sources: [src/libtriton/arch/arm/arm32/arm32Cpu.cpp:27-35](src/libtriton/arch/arm/arm32/arm32Cpu.cpp:27-35), [src/libtriton/arch/arm/arm32/arm32Cpu.cpp:780-787](src/libtriton/arch/arm/arm32/arm32Cpu.cpp:780-787)

### Exclusive Memory Access

ARM32 and AArch64 architectures support exclusive memory access, which is used for implementing atomic operations. Triton provides methods to check and set exclusive memory tags:

```cpp
// Check if memory is tagged as exclusive
bool isExclusive = ctx.isMemoryExclusive(memAccess);

// Set exclusive memory tag
ctx.setMemoryExclusiveTag(memAccess, true);
```

This feature is used by instructions like LDREX/STREX (ARM32) and LDXR/STXR (AArch64) for atomic operations.

Sources: 
- [src/libtriton/arch/arm/arm32/arm32Cpu.cpp:790-814](src/libtriton/arch/arm/arm32/arm32Cpu.cpp:790-814)
- [src/libtriton/arch/arm/aarch64/aarch64Cpu.cpp:258-291](src/libtriton/arch/arm/aarch64/aarch64Cpu.cpp:258-291)

## Usage Examples

### Setting the Architecture

To use a specific architecture, you need to set it in the `TritonContext`:

```python
from triton import ARCH, TritonContext

# Create Triton context with x86-64 architecture
ctx = TritonContext()
ctx.setArchitecture(ARCH.X86_64)

# Alternatively, set the architecture during initialization
ctx = TritonContext(ARCH.X86_64)
```

### Working with Registers

Once the architecture is set, you can work with architecture-specific registers:

```python
# Access a register by name
rax_reg = ctx.getRegister("rax")

# Get concrete register value
rax_value = ctx.getConcreteRegisterValue(rax_reg)

# Set concrete register value
ctx.setConcreteRegisterValue(rax_reg, 0x1234567890ABCDEF)
```

The register names and availability depend on the selected architecture.

Sources: [src/testers/unittests/test_concrete_value.py:1-178](src/testers/unittests/test_concrete_value.py:1-178)

### Processing Instructions

```python
from triton import ARCH, Instruction, TritonContext

ctx = TritonContext()
ctx.setArchitecture(ARCH.X86_64)

# Create an instruction
inst = Instruction()
inst.setOpcode(b"\x48\x89\xd8")  # mov rax, rbx
inst.setAddress(0x1000)

# Process the instruction
ctx.processing(inst)

# Print disassembly
print(inst.getDisassembly())  # "mov rax, rbx"
```

The disassembly and semantic processing are handled by the architecture-specific CPU implementation.

## Internal Architecture Implementation

### Instruction Disassembly

Each CPU implementation uses Capstone for disassembly, but with architecture-specific configurations:

```mermaid
flowchart TD
    subgraph "Disassembly Process"
        A["User code calls\nTritonContext.processing()"] --> B["TritonContext forwards to\nArchitecture.disassembly()"]
        B --> C["Architecture forwards to\nCpuImplementation.disassembly()"]
        C --> D["CpuImplementation uses Capstone\nto disassemble instruction"]
        D --> E["CpuImplementation populates Instruction\nwith operands and metadata"]
        E --> F["Semantics building\n(architecture-specific)"]
    end
```

For example, ARM32 maintains two Capstone handles - one for ARM mode and one for Thumb mode:

```cpp
// ARM32 disassembly initialization
void Arm32Cpu::disassInit(void) {
  // Open capstone in ARM mode
  if (triton::extlibs::capstone::cs_open(
    triton::extlibs::capstone::CS_ARCH_ARM,
    triton::extlibs::capstone::CS_MODE_ARM,
    &this->handleArm) != triton::extlibs::capstone::CS_ERR_OK) {
      throw triton::exceptions::Disassembly("Cannot open capstone in ARM mode.");
  }
  
  // Open capstone in Thumb mode
  if (triton::extlibs::capstone::cs_open(
    triton::extlibs::capstone::CS_ARCH_ARM,
    triton::extlibs::capstone::CS_MODE_THUMB,
    &this->handleThumb) != triton::extlibs::capstone::CS_ERR_OK) {
      throw triton::exceptions::Disassembly("Cannot open capstone in Thumb mode.");
  }
}
```

Sources: 
- [src/libtriton/arch/arm/arm32/arm32Cpu.cpp:60-81](src/libtriton/arch/arm/arm32/arm32Cpu.cpp:60-81)
- [src/libtriton/arch/arm/arm32/arm32Cpu.cpp:249-526](src/libtriton/arch/arm/arm32/arm32Cpu.cpp:249-526)
- [src/libtriton/arch/arm/aarch64/aarch64Cpu.cpp:49-58](src/libtriton/arch/arm/aarch64/aarch64Cpu.cpp:49-58)
- [src/libtriton/arch/arm/aarch64/aarch64Cpu.cpp:369-574](src/libtriton/arch/arm/aarch64/aarch64Cpu.cpp:369-574)

### Register Management

Each CPU implementation maintains a set of concrete register values and provides methods to access and manipulate them:

```cpp
// Example from AArch64Cpu
triton::uint512 AArch64Cpu::getConcreteRegisterValue(const triton::arch::Register& reg, bool execCallbacks) const {
  switch (reg.getId()) {
    case triton::arch::ID_REG_AARCH64_X0:   return (*((triton::uint64*)(this->x0)));
    case triton::arch::ID_REG_AARCH64_W0:   return (*((triton::uint32*)(this->x0)));
    case triton::arch::ID_REG_AARCH64_X1:   return (*((triton::uint64*)(this->x1)));
    // ... more cases for other registers
    default:
      throw triton::exceptions::Cpu("Invalid register.");
  }
}
```

Sources:
- [src/libtriton/arch/arm/aarch64/aarch64Cpu.cpp:620-680](src/libtriton/arch/arm/aarch64/aarch64Cpu.cpp:620-680)
- [src/libtriton/arch/arm/arm32/arm32Cpu.cpp:635-668](src/libtriton/arch/arm/arm32/arm32Cpu.cpp:635-668)

### Memory Management

Each CPU implementation provides methods to access and manipulate concrete memory values:

```cpp
// Simplified example from Arm32Cpu
triton::uint8 Arm32Cpu::getConcreteMemoryValue(triton::uint64 addr, bool execCallbacks) const {
  auto it = this->memory.find(addr);
  if (it == this->memory.end())
    return 0x00;
  return it->second;
}
```

Sources:
- [src/libtriton/arch/arm/arm32/arm32Cpu.cpp:592-622](src/libtriton/arch/arm/arm32/arm32Cpu.cpp:592-622)
- [src/libtriton/arch/arm/aarch64/aarch64Cpu.cpp:577-617](src/libtriton/arch/arm/aarch64/aarch64Cpu.cpp:577-617)

## Extending Triton with New Architectures

To add support for a new architecture, you would need to:

1. Create a new CPU class that inherits from `CpuInterface`
2. Implement all the required methods for register and memory management
3. Implement the disassembly logic using Capstone or another disassembly engine
4. Update the `Architecture` class to instantiate your new CPU class
5. Add the new architecture to the `architecture_e` enum

The modular design of Triton's architecture support makes it relatively straightforward to add new architectures while maintaining compatibility with existing code.

---

# Page: CPU Interface and Specifications

# CPU Interface and Specifications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/libtriton/arch/architecture.cpp](src/libtriton/arch/architecture.cpp)
- [src/libtriton/arch/arm/aarch64/aarch64Cpu.cpp](src/libtriton/arch/arm/aarch64/aarch64Cpu.cpp)
- [src/libtriton/arch/arm/arm32/arm32Cpu.cpp](src/libtriton/arch/arm/arm32/arm32Cpu.cpp)
- [src/libtriton/arch/x86/x8664Cpu.cpp](src/libtriton/arch/x86/x8664Cpu.cpp)
- [src/libtriton/arch/x86/x86Cpu.cpp](src/libtriton/arch/x86/x86Cpu.cpp)
- [src/libtriton/arch/x86/x86Specifications.cpp](src/libtriton/arch/x86/x86Specifications.cpp)
- [src/libtriton/bindings/python/namespaces/initArchNamespace.cpp](src/libtriton/bindings/python/namespaces/initArchNamespace.cpp)
- [src/libtriton/bindings/python/namespaces/initOpcodesNamespace.cpp](src/libtriton/bindings/python/namespaces/initOpcodesNamespace.cpp)
- [src/libtriton/bindings/python/namespaces/initRegNamespace.cpp](src/libtriton/bindings/python/namespaces/initRegNamespace.cpp)
- [src/libtriton/context/context.cpp](src/libtriton/context/context.cpp)
- [src/libtriton/includes/triton/aarch64Cpu.hpp](src/libtriton/includes/triton/aarch64Cpu.hpp)
- [src/libtriton/includes/triton/archEnums.hpp](src/libtriton/includes/triton/archEnums.hpp)
- [src/libtriton/includes/triton/architecture.hpp](src/libtriton/includes/triton/architecture.hpp)
- [src/libtriton/includes/triton/arm32Cpu.hpp](src/libtriton/includes/triton/arm32Cpu.hpp)
- [src/libtriton/includes/triton/context.hpp](src/libtriton/includes/triton/context.hpp)
- [src/libtriton/includes/triton/cpuInterface.hpp](src/libtriton/includes/triton/cpuInterface.hpp)
- [src/libtriton/includes/triton/externalLibs.hpp](src/libtriton/includes/triton/externalLibs.hpp)
- [src/libtriton/includes/triton/shortcutRegister.hpp](src/libtriton/includes/triton/shortcutRegister.hpp)
- [src/libtriton/includes/triton/x8664Cpu.hpp](src/libtriton/includes/triton/x8664Cpu.hpp)
- [src/libtriton/includes/triton/x86Cpu.hpp](src/libtriton/includes/triton/x86Cpu.hpp)
- [src/libtriton/includes/triton/x86Specifications.hpp](src/libtriton/includes/triton/x86Specifications.hpp)

</details>



## Purpose and Scope

This page documents the abstraction layer that enables Triton's multi-architecture support. The CPU Interface defines a uniform API for interacting with different CPU architectures, while Architecture Specifications handle the translation between Capstone disassembler identifiers and Triton's internal representation. 

For information about specific architecture semantics and instruction implementations, see [x86/x86_64 Architecture](#2.2.2), [AArch64 Architecture](#2.2.3), and [ARM32 Architecture](#2.2.4). For the higher-level orchestration, see [Architecture Support](#2.2).

---

## CpuInterface Abstract Base Class

The `CpuInterface` class defines the contract that all CPU implementations must fulfill. It serves as the abstract base class for architecture-specific CPU classes.

### Core Interface Methods

```mermaid
classDiagram
    class CpuInterface {
        <<interface>>
        +clear() void
        +getEndianness() endianness_e
        +isFlag(regId) bool
        +isRegister(regId) bool
        +isRegisterValid(regId) bool
        +numberOfRegisters() uint32
        +gprSize() uint32
        +gprBitSize() uint32
        +getAllRegisters() unordered_map
        +getParentRegisters() set
        +getRegister(id) Register
        +getRegister(name) Register
        +getParentRegister(reg) Register
        +getProgramCounter() Register
        +getStackPointer() Register
        +disassembly(inst) void
        +getConcreteMemoryValue(addr) uint8
        +getConcreteRegisterValue(reg) uint512
        +setConcreteMemoryValue(addr, value) void
        +setConcreteRegisterValue(reg, value) void
    }
    
    class x86Cpu {
        -handle: size_t
        -memory: unordered_map
        -eax[4]: uint8
        -ebx[4]: uint8
        +isGPR(regId) bool
        +isMMX(regId) bool
        +isSSE(regId) bool
        +isAVX256(regId) bool
    }
    
    class x8664Cpu {
        -handle: size_t
        -memory: unordered_map
        -rax[8]: uint8
        -rbx[8]: uint8
        +isGPR(regId) bool
        +isMMX(regId) bool
        +isSSE(regId) bool
        +isAVX512(regId) bool
    }
    
    class Arm32Cpu {
        -handleArm: size_t
        -handleThumb: size_t
        -r0[4]: uint8
        -r1[4]: uint8
        -thumb: bool
        +isGPR(regId) bool
        +isThumb() bool
        +setThumb(state) void
    }
    
    class AArch64Cpu {
        -handle: size_t
        -memory: unordered_map
        -x0[8]: uint8
        -x1[8]: uint8
        +isGPR(regId) bool
        +isScalarRegister(regId) bool
        +isVectorRegister(regId) bool
        +isSystemRegister(regId) bool
    }
    
    CpuInterface <|-- x86Cpu
    CpuInterface <|-- x8664Cpu
    CpuInterface <|-- Arm32Cpu
    CpuInterface <|-- AArch64Cpu
```

**Sources:** [src/libtriton/includes/triton/cpuInterface.hpp:40-143](), [src/libtriton/includes/triton/x86Cpu.hpp:52-300](), [src/libtriton/includes/triton/x8664Cpu.hpp:52-348](), [src/libtriton/includes/triton/arm32Cpu.hpp:60-234](), [src/libtriton/includes/triton/aarch64Cpu.hpp:60-288]()

### Register and Memory State Management

Each CPU implementation maintains concrete state through:

| Component | Description | Implementation |
|-----------|-------------|----------------|
| **memory** | `unordered_map<uint64, uint8>` mapping addresses to byte values | All architectures |
| **Register arrays** | Raw byte arrays for each register (e.g., `rax[8]`, `x0[8]`, `r0[4]`) | Architecture-specific |
| **Capstone handle** | Disassembler context handle(s) | `handle` field or `handleArm`/`handleThumb` for ARM32 |
| **id2reg** | Map from register enum to Register object | Inherited from Specifications |
| **name2id** | Map from register name string to register enum | Inherited from Specifications |

The register arrays use fixed-size byte buffers that overlay the register hierarchy. For example, in x86_64:
- `rax[8]` stores the full 64-bit register
- Reading `EAX` accesses `rax[0-3]`
- Reading `AX` accesses `rax[0-1]`
- Reading `AH` accesses `rax[1]`
- Reading `AL` accesses `rax[0]`

**Sources:** [src/libtriton/includes/triton/x8664Cpu.hpp:79-276](), [src/libtriton/includes/triton/x86Cpu.hpp:79-213](), [src/libtriton/arch/x86/x8664Cpu.cpp:669-831]()

---

## Architecture Specifications

Architecture Specifications classes provide the mapping layer between Capstone's enum values and Triton's internal representation. Each architecture has a corresponding Specifications class.

### Capstone to Triton ID Translation Flow

```mermaid
flowchart TD
    Capstone["Capstone Disassembler<br/>cs_insn* insn<br/>cs_x86_op* operand"]
    
    CapstoneReg["Capstone Register ID<br/>X86_REG_RAX = 35"]
    CapstoneIns["Capstone Instruction ID<br/>X86_INS_ADD = 8"]
    
    SpecReg["capstoneRegisterToTritonRegister()"]
    SpecIns["capstoneInstructionToTritonInstruction()"]
    
    TritonReg["Triton Register ID<br/>ID_REG_X86_RAX"]
    TritonIns["Triton Instruction ID<br/>ID_INS_ADD"]
    
    RegMap["id2reg map<br/>ID_REG_X86_RAX → Register object"]
    
    RegObj["Register Object<br/>name: 'rax'<br/>parent: ID_REG_X86_RAX<br/>high: 63, low: 0"]
    
    Capstone --> CapstoneReg
    Capstone --> CapstoneIns
    
    CapstoneReg --> SpecReg
    CapstoneIns --> SpecIns
    
    SpecReg --> TritonReg
    SpecIns --> TritonIns
    
    TritonReg --> RegMap
    RegMap --> RegObj
```

**Sources:** [src/libtriton/arch/x86/x86Specifications.cpp:63-82](), [src/libtriton/arch/x86/x86Specifications.cpp:85-5447]()

### Specifications Class Structure

Each architecture inherits from its Specifications class:

| Architecture | CPU Class | Specifications Class | Spec File |
|--------------|-----------|---------------------|-----------|
| x86 | `x86Cpu` | `x86Specifications` | `triton/x86.spec` |
| x86_64 | `x8664Cpu` | `x86Specifications` | `triton/x86.spec` |
| ARM32 | `Arm32Cpu` | `Arm32Specifications` | `triton/arm32.spec` |
| AArch64 | `AArch64Cpu` | `AArch64Specifications` | `triton/aarch64.spec` |
| RISC-V 32 | `riscv32Cpu` | `riscvSpecifications` | `triton/riscv32.spec` |
| RISC-V 64 | `riscv64Cpu` | `riscvSpecifications` | `triton/riscv64.spec` |

The Specifications classes contain two key methods:

1. **`capstoneRegisterToTritonRegister(uint32 id)`** - Converts Capstone register enums to Triton register enums
2. **`capstoneInstructionToTritonInstruction(uint32 id)`** - Converts Capstone instruction enums to Triton instruction enums

**Sources:** [src/libtriton/includes/triton/x86Specifications.hpp:46-127](), [src/libtriton/arch/x86/x86Specifications.cpp:22-60]()

---

## Register Enumeration System

The register enumeration system maps register identifiers to `Register` objects containing metadata about each register.

### Register Specification Format

Registers are defined using the `REG_SPEC` macro in architecture-specific `.spec` files. For x86/x86_64, the format is:

```
REG_SPEC(UPPER_NAME, LOWER_NAME, X86_64_UPPER, X86_64_LOWER, X86_64_PARENT, X86_UPPER, X86_LOWER, X86_PARENT, X86_AVAIL)
```

Example from `x86.spec`:
```
REG_SPEC(RAX, rax, 63, 0, RAX, -, -, -, 0)
REG_SPEC(EAX, eax, 31, 0, RAX, 31, 0, EAX, 1)
REG_SPEC(AX,  ax,  15, 0, RAX, 15, 0, EAX, 1)
REG_SPEC(AH,  ah,  15, 8, RAX, 15, 8, EAX, 1)
REG_SPEC(AL,  al,   7, 0, RAX,  7, 0, EAX, 1)
```

### Register Hierarchy and Mappings

```mermaid
graph TD
    subgraph "Register Definition (.spec file)"
        Spec["REG_SPEC(RAX, rax, 63, 0, RAX, -, -, -, 0)"]
    end
    
    subgraph "Specifications Constructor"
        Build["x86Specifications::x86Specifications()"]
        CreateReg["Create Register object:<br/>id = ID_REG_X86_RAX<br/>name = 'rax'<br/>parent = ID_REG_X86_RAX<br/>high = 63, low = 0"]
        
        Build --> CreateReg
    end
    
    subgraph "Internal Mappings"
        ID2Reg["id2reg map<br/>ID_REG_X86_RAX → Register(...)"]
        Name2ID["name2id map<br/>'rax' → ID_REG_X86_RAX"]
        
        CreateReg --> ID2Reg
        CreateReg --> Name2ID
    end
    
    subgraph "Public API"
        GetByID["getRegister(ID_REG_X86_RAX)"]
        GetByName["getRegister('rax')"]
        GetParent["getParentRegister(Register&)"]
        
        ID2Reg --> GetByID
        Name2ID --> GetByName
        GetByName --> GetByID
    end
    
    Spec --> Build
```

**Sources:** [src/libtriton/arch/x86/x86Specifications.cpp:22-60](), [src/libtriton/arch/x86/x8664Cpu.cpp:470-497]()

### Register Access Methods

The `CpuInterface` provides several methods for register lookup:

| Method | Parameters | Return Type | Description |
|--------|-----------|-------------|-------------|
| `getRegister` | `register_e id` | `const Register&` | Retrieve register by enum ID |
| `getRegister` | `string name` | `const Register&` | Retrieve register by name (case-insensitive) |
| `getParentRegister` | `Register& reg` | `const Register&` | Get the parent register of a sub-register |
| `getParentRegister` | `register_e id` | `const Register&` | Get parent register by ID |
| `getAllRegisters` | none | `unordered_map<register_e, Register>&` | Get all registers |
| `getParentRegisters` | none | `set<const Register*>` | Get only top-level parent registers |

Example usage patterns:
- `getRegister(ID_REG_X86_AL)` → returns Register for AL
- `getRegister("al")` → same, via name lookup
- `getParentRegister(AL_register)` → returns Register for RAX

**Sources:** [src/libtriton/arch/x86/x8664Cpu.cpp:470-507](), [src/libtriton/includes/triton/cpuInterface.hpp:88-113]()

---

## Instruction Enumeration System

The instruction enumeration maps Capstone instruction IDs to Triton instruction IDs, enabling architecture-independent instruction processing.

### Instruction ID Translation

```mermaid
flowchart LR
    subgraph Capstone
        CINS["capstone::X86_INS_ADD<br/>value: 8"]
    end
    
    subgraph "Specifications"
        Switch["switch(id)<br/>case X86_INS_ADD:"]
        Map["return ID_INS_ADD"]
    end
    
    subgraph Triton
        TINS["triton::arch::x86::ID_INS_ADD"]
    end
    
    subgraph "Instruction Object"
        InstType["Instruction::setType(ID_INS_ADD)"]
    end
    
    CINS --> Switch
    Switch --> Map
    Map --> TINS
    TINS --> InstType
```

**Sources:** [src/libtriton/arch/x86/x86Specifications.cpp:85-5447](), [src/libtriton/arch/x86/x8664Cpu.cpp:545-546]()

### Instruction Prefix and Metadata

Beyond instruction type, the Specifications handle additional instruction metadata:

| Metadata | Method | Description |
|----------|--------|-------------|
| Prefix | `capstonePrefixToTritonPrefix()` | Maps instruction prefixes (REP, LOCK, etc.) |
| Condition Code | `capstoneConditionToTritonCondition()` | Maps conditional codes (ARM/AArch64) |
| Shift Type | `capstoneShiftToTritonShift()` | Maps shift operations (ARM/AArch64) |
| Extend Type | `capstoneExtendToTritonExtend()` | Maps extend operations (AArch64) |
| VAS Type | `capstoneVASToTritonVAS()` | Maps vector arrangement specifiers (AArch64) |

Example from x86 prefix handling:
```cpp
// In x86Specifications.cpp
triton::arch::x86::prefix_e capstonePrefixToTritonPrefix(triton::uint32 id) {
  switch (id) {
    case triton::extlibs::capstone::X86_PREFIX_LOCK:
      return triton::arch::x86::ID_PREFIX_LOCK;
    case triton::extlibs::capstone::X86_PREFIX_REP:
      return triton::arch::x86::ID_PREFIX_REP;
    // ... more cases
  }
}
```

**Sources:** [src/libtriton/arch/x86/x86Specifications.cpp:5449-5558](), [src/libtriton/arch/x86/x8664Cpu.cpp:548]()

---

## Disassembly Integration

Each CPU implementation integrates with Capstone for disassembly through the `disassembly()` method. This method populates an `Instruction` object with operands and metadata.

### Disassembly Workflow

```mermaid
flowchart TD
    Input["Instruction object<br/>opcode bytes<br/>address"]
    
    CapstoneCall["cs_disasm(handle, opcode, size, addr, 0, &insn)"]
    
    CapstoneResult["cs_insn* insn<br/>cs_detail* detail"]
    
    ExtractOps["Extract operands<br/>detail->x86.operands[]<br/>detail->arm.operands[]"]
    
    TypeConv["Convert types:<br/>capstoneRegisterToTritonRegister()<br/>capstoneInstructionToTritonInstruction()"]
    
    BuildOps["Build OperandWrapper objects:<br/>Register<br/>MemoryAccess<br/>Immediate"]
    
    PopulateInst["Populate Instruction:<br/>setType()<br/>setDisassembly()<br/>operands.push_back()"]
    
    Input --> CapstoneCall
    CapstoneCall --> CapstoneResult
    CapstoneResult --> ExtractOps
    ExtractOps --> TypeConv
    TypeConv --> BuildOps
    BuildOps --> PopulateInst
```

**Sources:** [src/libtriton/arch/x86/x8664Cpu.cpp:510-622](), [src/libtriton/arch/arm/arm32/arm32Cpu.cpp:249-542](), [src/libtriton/arch/arm/aarch64/aarch64Cpu.cpp:369-737]()

### Architecture-Specific Disassembly Details

#### x86/x86_64

- Single Capstone handle initialized in `disassInit()` with `CS_MODE_32` or `CS_MODE_64`
- Operand types: `X86_OP_IMM`, `X86_OP_MEM`, `X86_OP_REG`
- Memory operands include segment, base, index, displacement, and scale
- PC-relative addressing detected via base register check

**Sources:** [src/libtriton/arch/x86/x8664Cpu.cpp:48-58](), [src/libtriton/arch/x86/x8664Cpu.cpp:554-603]()

#### ARM32

- Dual Capstone handles: `handleArm` and `handleThumb` for ARM and Thumb modes
- Mode switching via `thumb` boolean flag
- IT block processing for conditional execution
- Shift and subtract flags on register and immediate operands

**Sources:** [src/libtriton/arch/arm/arm32/arm32Cpu.cpp:60-81](), [src/libtriton/arch/arm/arm32/arm32Cpu.cpp:311-344]()

#### AArch64

- Single Capstone handle with `CS_MODE_ARM`
- Extended operand metadata: VAS (Vector Arrangement Specifier), extend type, shift type
- System register handling via `capstoneRegisterToTritonRegister()`
- Memory operands include barrier and index modes

**Sources:** [src/libtriton/arch/arm/aarch64/aarch64Cpu.cpp:49-58](), [src/libtriton/arch/arm/aarch64/aarch64Cpu.cpp:418-625]()

---

## Python Namespace Generation

The register and instruction enumerations are exposed to Python through namespace generation in the bindings layer.

### Register Namespace Structure

```mermaid
graph TD
    subgraph "Python REG Namespace"
        REG["REG"]
        X86["REG.X86"]
        X8664["REG.X86_64"]
        AARCH64["REG.AARCH64"]
        ARM32["REG.ARM32"]
        
        REG --> X86
        REG --> X8664
        REG --> AARCH64
        REG --> ARM32
    end
    
    subgraph "X86_64 Registers"
        RAX["REG.X86_64.RAX = ID_REG_X86_RAX"]
        EAX["REG.X86_64.EAX = ID_REG_X86_EAX"]
        AX["REG.X86_64.AX = ID_REG_X86_AX"]
        
        X8664 --> RAX
        X8664 --> EAX
        X8664 --> AX
    end
    
    subgraph "Generation Process"
        Spec["#define REG_SPEC macro"]
        Init["initRegNamespace()"]
        Dict["xPyDict_SetItemString()"]
        
        Spec --> Init
        Init --> Dict
    end
    
    Dict --> X8664
```

The register namespace is populated by processing `.spec` files with conditional compilation:

```cpp
// From initRegNamespace.cpp
#define REG_SPEC(UPPER_NAME, _1, _2, _3, _4, _5, _6, _7, _8) \
  xPyDict_SetItemString(x8664RegistersDict, #UPPER_NAME, \
    PyLong_FromUint32(triton::arch::ID_REG_X86_##UPPER_NAME));
#define REG_SPEC_NO_CAPSTONE REG_SPEC
#include "triton/x86.spec"
```

**Sources:** [src/libtriton/bindings/python/namespaces/initRegNamespace.cpp:86-114](), [src/libtriton/bindings/python/namespaces/initOpcodesNamespace.cpp:44-97]()

---

## Architecture Initialization in Context

The `Architecture` class uses the CPU interface through a factory pattern:

```mermaid
flowchart TD
    User["User calls<br/>setArchitecture(ARCH_X86_64)"]
    
    Factory["Architecture::setArchitecture()"]
    
    Switch["switch(arch)"]
    
    CreateCPU["cpu.reset(new x8664Cpu(callbacks))"]
    
    CPUInit["x8664Cpu constructor:<br/>1. Initialize x86Specifications<br/>2. Build id2reg & name2id<br/>3. disassInit() - open Capstone"]
    
    Ready["cpu interface ready<br/>via Architecture::cpu"]
    
    User --> Factory
    Factory --> Switch
    Switch --> CreateCPU
    CreateCPU --> CPUInit
    CPUInit --> Ready
```

The initialization sequence:
1. User calls `Context::setArchitecture()` or `Architecture::setArchitecture()`
2. Factory creates appropriate CPU implementation (x86Cpu, x8664Cpu, Arm32Cpu, etc.)
3. CPU constructor calls Specifications base class constructor
4. Specifications constructor processes `.spec` file to build mappings
5. CPU constructor initializes Capstone disassembler
6. CPU instance stored in `Architecture::cpu` unique_ptr

**Sources:** [src/libtriton/arch/architecture.cpp:53-72](), [src/libtriton/arch/x86/x8664Cpu.cpp:26-32](), [src/libtriton/arch/x86/x86Specifications.cpp:22-60]()

---

## Summary Table: Architecture-Specific Details

| Feature | x86 | x86_64 | ARM32 | AArch64 | RISC-V |
|---------|-----|--------|-------|---------|--------|
| **Endianness** | LE | LE | LE | LE | LE/BE |
| **GPR Size** | 4 bytes | 8 bytes | 4 bytes | 8 bytes | 4/8 bytes |
| **Capstone Handles** | 1 | 1 | 2 (ARM/Thumb) | 1 | 1 |
| **Register Count** | ~200 | ~500+ | ~20 | ~600+ | ~100 |
| **PC Register** | EIP | RIP | PC | PC | PC |
| **SP Register** | ESP | RSP | SP | SP | SP |
| **Special Features** | FPU, SSE, AVX-256 | FPU, SSE, AVX-512 | IT blocks, Thumb | VAS, System regs | CSR regs |
| **Conditional Execution** | Via Jcc | Via Jcc | On most instructions | On branches | On branches |
| **Memory Model** | Seg:Base+Index*Scale+Disp | Seg:Base+Index*Scale+Disp | Base+/-Index<<Shift+/-Disp | Base+Index<<Shift+Disp | Base+Disp |

**Sources:** [src/libtriton/arch/x86/x86Cpu.cpp:214-309](), [src/libtriton/arch/x86/x8664Cpu.cpp:278-403](), [src/libtriton/arch/arm/arm32/arm32Cpu.cpp:140-177](), [src/libtriton/arch/arm/aarch64/aarch64Cpu.cpp:229-281]()

---

# Page: x86/x86_64 Architecture

# x86/x86_64 Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.build_number](.build_number)
- [src/libtriton/arch/architecture.cpp](src/libtriton/arch/architecture.cpp)
- [src/libtriton/arch/arm/aarch64/aarch64Cpu.cpp](src/libtriton/arch/arm/aarch64/aarch64Cpu.cpp)
- [src/libtriton/arch/arm/arm32/arm32Cpu.cpp](src/libtriton/arch/arm/arm32/arm32Cpu.cpp)
- [src/libtriton/arch/x86/x8664Cpu.cpp](src/libtriton/arch/x86/x8664Cpu.cpp)
- [src/libtriton/arch/x86/x86Cpu.cpp](src/libtriton/arch/x86/x86Cpu.cpp)
- [src/libtriton/arch/x86/x86Semantics.cpp](src/libtriton/arch/x86/x86Semantics.cpp)
- [src/libtriton/includes/triton/aarch64Cpu.hpp](src/libtriton/includes/triton/aarch64Cpu.hpp)
- [src/libtriton/includes/triton/architecture.hpp](src/libtriton/includes/triton/architecture.hpp)
- [src/libtriton/includes/triton/arm32Cpu.hpp](src/libtriton/includes/triton/arm32Cpu.hpp)
- [src/libtriton/includes/triton/cpuInterface.hpp](src/libtriton/includes/triton/cpuInterface.hpp)
- [src/libtriton/includes/triton/x8664Cpu.hpp](src/libtriton/includes/triton/x8664Cpu.hpp)
- [src/libtriton/includes/triton/x86Cpu.hpp](src/libtriton/includes/triton/x86Cpu.hpp)
- [src/libtriton/includes/triton/x86Semantics.hpp](src/libtriton/includes/triton/x86Semantics.hpp)
- [src/testers/x86/unicorn_test_x86.py](src/testers/x86/unicorn_test_x86.py)

</details>



## Overview

Triton provides comprehensive support for both x86 (32-bit) and x86-64 (64-bit) architectures through two dedicated CPU implementations: `x86Cpu` and `x8664Cpu`. These classes manage the concrete CPU state, handle disassembly via Capstone, and work in conjunction with the `x86Semantics` class to provide symbolic execution capabilities for over 200 x86 instructions.

The x86/x86-64 architecture support is one of Triton's most mature implementations, featuring:
- Complete register hierarchies including overlapping sub-registers (RAX/EAX/AX/AH/AL)
- Extensive SIMD support (MMX, SSE, AVX, AVX-512)
- x87 FPU register state
- Precise flag calculations (CF, PF, AF, ZF, SF, OF)
- System registers (control, debug, segment)

For other architectures, see AArch64 (page 2.2.3) or ARM32 (page 2.2.4).

Sources: [src/libtriton/arch/x86/x86Cpu.cpp:26-32](), [src/libtriton/arch/x86/x8664Cpu.cpp:26-32]()

## Architecture Components

The x86/x86-64 architecture implementation consists of three main components:

**Architecture Component Diagram**
```mermaid
flowchart TD
    subgraph "Architecture Selection"
        Architecture["Architecture Class"]
        Architecture -->|"ARCH_X86"| x86Cpu["x86Cpu (32-bit)"]
        Architecture -->|"ARCH_X86_64"| x8664Cpu["x8664Cpu (64-bit)"]
    end
    
    subgraph "CPU State Management"
        x86Cpu --> x86Specs["x86Specifications"]
        x8664Cpu --> x86Specs
        x86Specs --> CapstoneIDs["Capstone ID Mapping"]
        x86Specs --> RegisterDefs["Register Definitions"]
        x86Cpu --> ConcreteState32["Concrete State (32-bit)<br/>EAX, EBX, ..., YMM0-7"]
        x8664Cpu --> ConcreteState64["Concrete State (64-bit)<br/>RAX, RBX, ..., ZMM0-31"]
    end
    
    subgraph "Disassembly"
        x86Cpu --> CapstoneX86["Capstone CS_MODE_32"]
        x8664Cpu --> CapstoneX64["Capstone CS_MODE_64"]
        CapstoneX86 --> Disasm["disassembly() Method"]
        CapstoneX64 --> Disasm
    end
    
    subgraph "Instruction Semantics"
        x86Semantics["x86Semantics Class"]
        x86Semantics --> InstructionHandlers["200+ Instruction Handlers<br/>add_s, sub_s, mov_s, etc."]
        InstructionHandlers --> FlagHandlers["Flag Calculation Methods<br/>cf_s, of_s, zf_s, etc."]
    end
    
    Architecture --> x86Semantics
```

Sources: [src/libtriton/arch/architecture.cpp:53-71](), [src/libtriton/arch/x86/x86Cpu.cpp:26-58](), [src/libtriton/arch/x86/x8664Cpu.cpp:26-58]()

## CPU Implementation Classes

Both `x86Cpu` and `x8664Cpu` inherit from `CpuInterface` and `x86Specifications`, providing a common interface for CPU state management while maintaining architecture-specific details.

**CPU Class Hierarchy**
```mermaid
classDiagram
    class CpuInterface {
        <<interface>>
        +clear() void
        +getEndianness() endianness_e
        +isFlag(register_e) bool
        +isRegister(register_e) bool
        +gprSize() uint32
        +gprBitSize() uint32
        +disassembly(Instruction) void
        +getConcreteRegisterValue(Register) uint512
        +setConcreteRegisterValue(Register, uint512) void
        +getConcreteMemoryValue(uint64) uint8
        +setConcreteMemoryValue(uint64, uint8) void
    }
    
    class x86Specifications {
        +capstoneInstructionToTritonInstruction(id) instruction_e
        +capstoneRegisterToTritonRegister(id) register_e
        +id2reg unordered_map
        +name2id unordered_map
    }
    
    class x86Cpu {
        -handle size_t
        -memory unordered_map~uint64, uint8~
        -eax uint8[4]
        -ebx uint8[4]
        -ecx uint8[4]
        -ymm0 uint8[32]
        +x86Cpu(Callbacks*)
        +disassInit() void
        +isGPR(register_e) bool
        +isSSE(register_e) bool
        +isAVX256(register_e) bool
        +gprSize() 4
        +gprBitSize() 32
    }
    
    class x8664Cpu {
        -handle size_t
        -memory unordered_map~uint64, uint8~
        -rax uint8[8]
        -rbx uint8[8]
        -rcx uint8[8]
        -zmm0 uint8[64]
        +x8664Cpu(Callbacks*)
        +disassInit() void
        +isGPR(register_e) bool
        +isSSE(register_e) bool
        +isAVX256(register_e) bool
        +isAVX512(register_e) bool
        +gprSize() 8
        +gprBitSize() 64
    }
    
    CpuInterface <|-- x86Cpu
    CpuInterface <|-- x8664Cpu
    x86Specifications <|-- x86Cpu
    x86Specifications <|-- x8664Cpu
```

Sources: [src/libtriton/includes/triton/x86Cpu.hpp:52-53](), [src/libtriton/includes/triton/x8664Cpu.hpp:52-53](), [src/libtriton/includes/triton/cpuInterface.hpp:42-162]()

## Register Architecture

### Register Hierarchies

x86/x86-64 features complex register hierarchies where smaller registers are sub-parts of larger ones. This is particularly evident in general-purpose registers:

**Register Hierarchy Example (RAX Family)**
```mermaid
graph TD
    RAX["RAX (64-bit)<br/>ID_REG_X86_RAX<br/>Bits 0-63"] --> EAX["EAX (32-bit)<br/>ID_REG_X86_EAX<br/>Bits 0-31"]
    EAX --> AX["AX (16-bit)<br/>ID_REG_X86_AX<br/>Bits 0-15"]
    AX --> AL["AL (8-bit low)<br/>ID_REG_X86_AL<br/>Bits 0-7"]
    AX --> AH["AH (8-bit high)<br/>ID_REG_X86_AH<br/>Bits 8-15"]
    
    RAX2["Note: Writing to EAX<br/>zero-extends to RAX<br/>(clears upper 32 bits)"]
    
    style RAX2 fill:#fff,stroke:#333,stroke-width:1px
```

The CPU classes store the full parent register (RAX/EAX) as a byte array, and sub-registers are accessed via pointer arithmetic. For example, in `x8664Cpu`:
- `rax[8]` stores the full 64-bit RAX register
- `EAX` accesses `rax[0..3]` 
- `AX` accesses `rax[0..1]`
- `AL` accesses `rax[0]`
- `AH` accesses `rax[1]`

Sources: [src/libtriton/arch/x86/x8664Cpu.cpp:677-681](), [src/libtriton/includes/triton/x8664Cpu.hpp:81-117]()

### General Purpose Registers

| Register Set | x86 (32-bit) | x86-64 (64-bit) Additional |
|--------------|--------------|---------------------------|
| Accumulator  | EAX/AX/AH/AL | RAX |
| Base         | EBX/BX/BH/BL | RBX |
| Counter      | ECX/CX/CH/CL | RCX |
| Data         | EDX/DX/DH/DL | RDX |
| Source Index | ESI/SI | RSI |
| Dest Index   | EDI/DI | RDI |
| Base Pointer | EBP/BP | RBP |
| Stack Pointer| ESP/SP | RSP |
| Instruction Pointer | EIP | RIP |
| Extended GPRs | - | R8-R15 (with R8D, R8W, R8B sub-registers) |

The `gprSize()` method returns 4 bytes for x86 and 8 bytes for x86-64, representing the size of the primary general-purpose registers.

Sources: [src/libtriton/arch/x86/x86Cpu.cpp:317-324](), [src/libtriton/arch/x86/x8664Cpu.cpp:396-403]()

### EFLAGS/RFLAGS

The flags register contains condition codes updated by arithmetic and logical operations:

| Flag | Bit | Name | Purpose |
|------|-----|------|---------|
| CF | 0 | Carry Flag | Unsigned overflow |
| PF | 2 | Parity Flag | Even parity of low byte |
| AF | 4 | Adjust Flag | BCD arithmetic carry |
| ZF | 6 | Zero Flag | Result is zero |
| SF | 7 | Sign Flag | Result is negative |
| OF | 11 | Overflow Flag | Signed overflow |
| DF | 10 | Direction Flag | String operation direction |
| IF | 9 | Interrupt Flag | Interrupt enable |

In Triton, flags are modeled as individual register entities (e.g., `ID_REG_X86_ZF`, `ID_REG_X86_CF`) that are sub-registers of EFLAGS/RFLAGS. The `isFlag()` method identifies these flag registers.

Sources: [src/libtriton/arch/x86/x86Cpu.cpp:219-226](), [src/libtriton/arch/x86/x8664Cpu.cpp:283-292]()

### SIMD and FPU Registers

**x87 FPU Registers:**
- **ST0-ST7**: 80-bit floating point registers (10 bytes each)
- **FCW**: FPU Control Word (16-bit)
- **FSW**: FPU Status Word (16-bit)
- **FTW**: FPU Tag Word (16-bit)
- **FOP**: FPU Opcode (16-bit)
- **FIP/FCS**: FPU Instruction Pointer
- **FDP/FDS**: FPU Data Pointer

**MMX Registers:**
- **MM0-MM7**: 64-bit registers (aliased to ST0-ST7 mantissa)

**SSE Registers:**
- **XMM0-XMM7** (x86): 128-bit registers
- **XMM0-XMM15** (x86-64): 128-bit registers
- **MXCSR**: SSE control/status register (32-bit)
- **MXCSR_MASK**: Valid MXCSR bits mask

**AVX Registers:**
- **YMM0-YMM7** (x86): 256-bit registers (extends XMM)
- **YMM0-YMM15** (x86-64): 256-bit registers

**AVX-512 Registers (x86-64 only):**
- **ZMM0-ZMM31**: 512-bit registers (extends YMM)
- **XMM16-XMM31**: Additional 128-bit registers
- **YMM16-YMM31**: Additional 256-bit registers

The CPU classes provide type-checking methods: `isSTX()`, `isMMX()`, `isSSE()`, `isAVX256()`, `isAVX512()`.

Sources: [src/libtriton/arch/x86/x86Cpu.cpp:257-294](), [src/libtriton/arch/x86/x8664Cpu.cpp:324-375](), [src/libtriton/includes/triton/x8664Cpu.hpp:133-229]()

### System Registers

**Control Registers (CR0-CR15):**
Control various CPU operation modes and features. Used by `isControl()`.

**Debug Registers (DR0-DR7):**
Hardware breakpoint support. Used by `isDebug()`.

**Segment Registers:**
- **CS**: Code Segment
- **DS**: Data Segment
- **ES**: Extra Segment
- **FS, GS**: Additional segments (often used for thread-local storage)
- **SS**: Stack Segment

**Other System Registers:**
- **EFER**: Extended Feature Enable Register (MSR)
- **TSC**: Time Stamp Counter

Sources: [src/libtriton/arch/x86/x8664Cpu.cpp:376-388](), [src/libtriton/includes/triton/x8664Cpu.hpp:230-280]()

## Memory Management

### Concrete Memory Storage

Both `x86Cpu` and `x8664Cpu` maintain a sparse memory model using `std::unordered_map<uint64, uint8>`:
- Keys represent memory addresses
- Values represent 8-bit concrete values
- Unallocated memory returns 0x00 by default

**Memory Access Methods:**

| Method | Purpose |
|--------|---------|
| `getConcreteMemoryValue(addr)` | Read single byte from address |
| `getConcreteMemoryValue(MemoryAccess)` | Read multi-byte value with proper endianness |
| `getConcreteMemoryAreaValue(baseAddr, size)` | Read contiguous memory region |
| `setConcreteMemoryValue(addr, value)` | Write single byte to address |
| `setConcreteMemoryValue(MemoryAccess, value)` | Write multi-byte value |
| `setConcreteMemoryAreaValue(baseAddr, values)` | Write contiguous memory region |

### Endianness

x86/x86-64 uses **little-endian** byte order. The `getEndianness()` method returns `LE_ENDIANNESS`. Multi-byte reads/writes are automatically handled with little-endian semantics.

For example, reading a 32-bit value at address 0x1000:
- Byte at 0x1000 becomes bits 0-7 (least significant)
- Byte at 0x1001 becomes bits 8-15
- Byte at 0x1002 becomes bits 16-23
- Byte at 0x1003 becomes bits 24-31 (most significant)

Sources: [src/libtriton/arch/x86/x86Cpu.cpp:214-216](), [src/libtriton/arch/x86/x8664Cpu.cpp:278-280](), [src/libtriton/arch/x86/x8664Cpu.cpp:625-656]()

## Disassembly

### Capstone Integration

Both CPU implementations use Capstone as the disassembly engine:
- `x86Cpu` initializes Capstone with `CS_ARCH_X86` and `CS_MODE_32`
- `x8664Cpu` initializes Capstone with `CS_ARCH_X86` and `CS_MODE_64`
- Both use Intel syntax (`CS_OPT_SYNTAX_INTEL`)
- Detail mode is enabled (`CS_OPT_DETAIL`) for operand information

**Disassembly Process Flow**
```mermaid
sequenceDiagram
    participant Inst as Instruction
    participant CPU as x86Cpu/x8664Cpu
    participant Capstone as Capstone Library
    
    Inst->>CPU: disassembly(instruction)
    CPU->>CPU: Check opcode and size defined
    CPU->>Capstone: cs_disasm(handle, opcode, size, addr, 0, &insn)
    Capstone-->>CPU: Disassembled instruction
    CPU->>CPU: Extract mnemonic and operands
    CPU->>CPU: Build OperandWrapper objects
    Note over CPU: Register operands: OperandWrapper(Register)
    Note over CPU: Memory operands: OperandWrapper(MemoryAccess)
    Note over CPU: Immediate operands: OperandWrapper(Immediate)
    CPU->>CPU: Set instruction type (ID_INS_*)
    CPU->>CPU: Set instruction prefix
    CPU->>CPU: Mark branch/control flow
    CPU->>Capstone: cs_free(insn, count)
    CPU-->>Inst: Instruction fully populated
```

### Operand Extraction

The `disassembly()` method extracts three types of operands:

1. **Register Operands**: Mapped from Capstone register IDs to Triton register IDs via `capstoneRegisterToTritonRegister()`
2. **Memory Operands**: Decomposed into segment, base, index, displacement, and scale components
3. **Immediate Operands**: Direct constant values with appropriate size

Memory operands support PC-relative addressing. If the base register is the program counter (EIP/RIP), the `setPcRelative()` method is called with the next instruction address.

Sources: [src/libtriton/arch/x86/x86Cpu.cpp:432-542](), [src/libtriton/arch/x86/x8664Cpu.cpp:510-622](), [src/libtriton/arch/x86/x86Cpu.cpp:48-58]()

## Instruction Semantics

### The x86Semantics Class

The `x86Semantics` class implements instruction-level behavior for symbolic execution. It implements the `SemanticsInterface` and provides a `buildSemantics()` method that dispatches to specific instruction handlers.

**x86Semantics Components**
```mermaid
classDiagram
    class SemanticsInterface {
        <<interface>>
        +buildSemantics(Instruction) exception_e
    }
    
    class x86Semantics {
        -Architecture* architecture
        -SymbolicEngine* symbolicEngine
        -TaintEngine* taintEngine
        -SharedModes modes
        -SharedAstContext astCtxt
        -exception_e exception
        +x86Semantics(...)
        +buildSemantics(Instruction) exception_e
        -add_s(Instruction) void
        -sub_s(Instruction) void
        -mov_s(Instruction) void
        -push_s(Instruction) void
        -pop_s(Instruction) void
        -cfAdd_s(...) void
        -ofAdd_s(...) void
        -zf_s(...) void
        -sf_s(...) void
        -pf_s(...) void
    }
    
    SemanticsInterface <|-- x86Semantics
```

The `buildSemantics()` method uses a large switch statement to dispatch based on instruction type (e.g., `ID_INS_ADD`, `ID_INS_SUB`). Each case calls a corresponding handler method (e.g., `add_s()`, `sub_s()`).

Sources: [src/libtriton/arch/x86/x86Semantics.cpp:425-444](), [src/libtriton/arch/x86/x86Semantics.cpp:447-1076]()

### Instruction Handler Pattern

Each instruction handler follows a common pattern:
1. Extract operands from the instruction
2. Get symbolic AST nodes for operands via `symbolicEngine->getOperandAst()`
3. Create AST node representing the operation (e.g., `astCtxt->bvadd(op1, op2)`)
4. Create symbolic expression linking the result to the destination
5. Spread taint from source(s) to destination
6. Update affected flags by calling flag helper methods
7. Call `controlFlow_s()` to update the program counter

**Instruction Processing Example (Simplified ADD)**
```mermaid
sequenceDiagram
    participant IB as IrBuilder
    participant Sem as x86Semantics
    participant SE as SymbolicEngine
    participant AST as AstContext
    
    IB->>Sem: buildSemantics(instruction)
    Sem->>Sem: Switch on instruction type
    Sem->>Sem: call add_s(instruction)
    Sem->>SE: getOperandAst(instruction, dst)
    SE-->>Sem: dstAst
    Sem->>SE: getOperandAst(instruction, src)
    SE-->>Sem: srcAst
    Sem->>AST: bvadd(dstAst, srcAst)
    AST-->>Sem: addNode
    Sem->>SE: createSymbolicExpression(inst, addNode, dst)
    SE-->>Sem: expression (parent)
    Sem->>Sem: cfAdd_s(inst, parent, dst, dstAst, srcAst)
    Sem->>Sem: ofAdd_s(inst, parent, dst, dstAst, srcAst)
    Sem->>Sem: zf_s(inst, parent, dst)
    Sem->>Sem: sf_s(inst, parent, dst)
    Sem->>Sem: pf_s(inst, parent, dst)
    Sem->>Sem: controlFlow_s(inst)
    Sem-->>IB: NO_FAULT
```

Sources: [src/libtriton/arch/x86/x86Semantics.cpp:447-550]()

### Flag Calculation Methods

The `x86Semantics` class contains specialized methods for each flag, tailored to different operation types. These methods create symbolic AST expressions that precisely model flag behavior.

**Common Flag Methods:**

| Method Pattern | Purpose | Example Methods |
|----------------|---------|-----------------|
| `af_s()` | Adjust Flag calculation | `af_s()`, `afAaa_s()`, `afNeg_s()` |
| `cfXXX_s()` | Carry Flag for operation XXX | `cfAdd_s()`, `cfSub_s()`, `cfMul_s()`, `cfShl_s()` |
| `ofXXX_s()` | Overflow Flag for operation XXX | `ofAdd_s()`, `ofSub_s()`, `ofMul_s()`, `ofShl_s()` |
| `pf_s()` | Parity Flag (even parity of low byte) | `pf_s()`, `pfShl_s()` |
| `sf_s()` | Sign Flag (MSB of result) | `sf_s()`, `sfShl_s()` |
| `zf_s()` | Zero Flag (result == 0) | `zf_s()`, `zfShl_s()` |

Each flag method:
1. Creates an AST expression for the flag's new value
2. Creates a symbolic expression associating the AST with the flag register
3. Propagates taint from the parent operation to the flag

Sources: [src/libtriton/includes/triton/x86Semantics.hpp:100-430]()

## Supported Instructions

The x86Semantics implementation supports **over 200 instructions** covering the full range of x86 and x86-64 operation modes. Each instruction has a dedicated semantic handler (e.g., `add_s()`, `mov_s()`).

### Instruction Categories

| Category | Count | Example Instructions |
|----------|-------|---------------------|
| **Arithmetic** | ~30 | ADD, ADC, SUB, SBB, MUL, IMUL, DIV, IDIV, INC, DEC, NEG, ADCX |
| **Logical** | ~20 | AND, OR, XOR, NOT, ANDN, TEST |
| **Bit Manipulation** | ~25 | SHL, SHR, SAR, ROL, ROR, RCL, RCR, SHLD, SHRD, BT, BTC, BTR, BTS, BSF, BSR, BSWAP |
| **Data Transfer** | ~40 | MOV, MOVABS, MOVSX, MOVZX, MOVSXD, MOVBE, PUSH, POP, XCHG, XADD, LEA, CMOV*, CMPXCHG |
| **String Operations** | ~12 | MOVS*, LODS*, STOS*, CMPS*, SCAS* (B/W/D/Q variants) |
| **Control Flow** | ~30 | JMP, Jcc (JE, JNE, JA, JB, etc.), CALL, RET, LOOP, JCXZ, JECXZ, JRCXZ |
| **Stack Operations** | ~8 | PUSH, POP, PUSHF*, POPF*, PUSHA*, POPA*, ENTER, LEAVE |
| **MMX/SSE** | ~40 | MOVD, MOVQ, MOVDQA, MOVDQU, PADDB, PADDW, PADDD, PADDQ, PSUBB, PAND, POR, PXOR, PCMPEQ*, PCMPGT*, PMAXUB, PMINUB |
| **SSE2/SSE3/SSE4** | ~30 | MOVAPD, MOVAPS, MOVUPD, MOVUPS, ANDPD, ANDPS, ORPD, ORPS, XORPD, XORPS, PEXTRB, PEXTRD, PEXTRQ, PEXTRW, PINSRB, PINSRD, PINSRQ, PINSRW |
| **AVX/AVX2** | ~35 | VMOVD, VMOVQ, VMOVDQA, VMOVDQU, VMOVAPS, VMOVUPS, VPADDB, VPADDD, VPADDW, VPAND, VPANDN, VPOR, VPXOR, VEXTRACTI128, VPERM2I128, VPERMQ |
| **BMI1/BMI2** | ~10 | ANDN, BEXTR, BLSI, BLSMSK, BLSR, TZCNT, LZCNT, MULX, RORX, SARX, SHLX, SHRX |
| **System/Privileged** | ~15 | CPUID, RDTSC, SYSENTER, SYSCALL, CLI, STI, CLC, CLD, CMC, STC, STD, CLTS, INVD, INVLPG, CLFLUSH |
| **FPU x87** | ~5 | FXSAVE, FXSAVE64, FXRSTOR, FXRSTOR64, WAIT |
| **Misc** | ~15 | NOP, ENDBR32, ENDBR64, INT3, LAHF, SAHF, CBW, CWDE, CDQE, CWD, CDQ, CQO, POPCNT, EXTRACTPS, LDMXCSR, STMXCSR |

### Full Instruction List

The complete instruction list with extensions and descriptions is documented in [src/libtriton/arch/x86/x86Semantics.cpp:27-417](). This includes:

**Sample of Supported Instructions:**
- **AAA**: ASCII Adjust After Addition
- **AAD**: ASCII Adjust AX Before Division  
- **AAM**: ASCII Adjust AX After Multiply
- **AAS**: ASCII Adjust AL After Subtraction
- **ADC**: Add with Carry
- **ADCX** (adx): Unsigned Integer Addition with Carry Flag
- **ADD**: Add
- **AND**: Logical AND
- **ANDN** (bmi1): Logical AND NOT
- **ANDNPD** (sse2): Bitwise Logical AND NOT of Packed Double-Precision
- **ANDNPS** (sse1): Bitwise Logical AND NOT of Packed Single-Precision
- **ANDPD** (sse2): Bitwise Logical AND of Packed Double-Precision
- **ANDPS** (sse1): Bitwise Logical AND of Packed Single-Precision
- **BEXTR** (bmi1/tbm): Bit Field Extract
- **BLSI** (bmi1): Extract Lowest Set Isolated Bit
- **BLSMSK** (bmi1): Get Mask Up to Lowest Set Bit
- **BLSR** (bmi1): Reset Lowest Set Bit
- ...and 200+ more

Each instruction entry documents:
- Mnemonic
- Required CPU extension (if any)
- Description

Sources: [src/libtriton/arch/x86/x86Semantics.cpp:27-417]()

## Integration with Symbolic Engine

The x86Semantics module relies heavily on the SymbolicEngine to create and manage symbolic expressions. This integration is key to Triton's ability to perform symbolic execution of x86 code.

```mermaid
sequenceDiagram
    participant Inst as Instruction
    participant x86Sem as x86Semantics
    participant SymEngine as SymbolicEngine
    participant AstCtx as AstContext
    
    Inst->>x86Sem: buildSemantics(instruction)
    x86Sem->>x86Sem: Identify instruction type
    x86Sem->>x86Sem: Call handler (e.g., add_s)
    x86Sem->>SymEngine: getOperandAst(instruction, operand)
    SymEngine-->>x86Sem: Returns AST for operand
    x86Sem->>AstCtx: bvadd(op1, op2)
    AstCtx-->>x86Sem: Returns new AST node
    x86Sem->>SymEngine: createSymbolicExpression(inst, node, dest, comment)
    SymEngine-->>x86Sem: Returns symbolic expression
    x86Sem->>x86Sem: Update flags (af_s, cf_s, etc.)
    x86Sem->>SymEngine: createSymbolicExpression(inst, flagExpr, flagReg, comment)
    SymEngine-->>x86Sem: Returns flag symbolic expression
    x86Sem->>x86Sem: controlFlow_s(instruction)
    x86Sem-->>Inst: Return exception status
```

Key interactions include:
1. Getting AST representations of operands 
2. Creating AST nodes for operations
3. Creating symbolic expressions for results
4. Creating symbolic expressions for flags

Sources: [src/libtriton/engines/symbolic/symbolicEngine.cpp:677-697](), [src/libtriton/arch/x86/x86Semantics.cpp:447-550]()

## Using x86 Semantics in Triton

### Python Usage Example

Using x86 semantics in Triton typically involves:
1. Creating a TritonContext
2. Setting the architecture to x86 or x86-64
3. Processing instructions

```python
from triton import TritonContext, ARCH

# Create a Triton context
ctx = TritonContext()

# Set the architecture to x86-64
ctx.setArchitecture(ARCH.X86_64)

# Create an instruction
instruction = Instruction(b"\x48\x01\xd8")  # add rax, rbx

# Process the instruction (disassembly + symbolic execution)
ctx.processing(instruction)

# Access symbolic expressions created during processing
for expr in instruction.getSymbolicExpressions():
    print(expr)
```

Sources: [src/libtriton/bindings/python/objects/pyTritonContext.cpp:307-313]()

## Implementation Details

### Memory and Register Handling

The x86 semantics module interfaces with the symbolic engine to handle memory and register accesses:

1. **Register Access**: Uses `getRegisterAst` to get symbolic representations of registers
2. **Memory Access**: Uses `getMemoryAst` to get symbolic representations of memory
3. **Expression Creation**: Uses `createSymbolicExpression` to create new expressions

Sources: [src/libtriton/engines/symbolic/symbolicEngine.cpp:222-227](), [src/libtriton/engines/symbolic/symbolicEngine.cpp:177-220]()

### Flag Update Process

When updating flags, the semantics module:

1. Creates an AST node representing the flag's new value
2. Creates a symbolic expression tying the flag to its new value
3. Propagates taint information from the parent operation to the flag

Sources: [src/libtriton/includes/triton/x86Semantics.hpp:100-290]()

## Conclusion

The x86 Semantics module is a vital component of Triton's ability to analyze x86 and x86-64 code. By accurately modeling the behavior of x86 instructions, including their effects on flags and registers, it enables sophisticated symbolic execution and taint analysis.

The module interfaces closely with the Symbolic Engine to create and manage symbolic expressions, which form the basis for Triton's capabilities in vulnerability discovery, exploit development, and reverse engineering.

---

# Page: AArch64 Architecture

# AArch64 Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/libtriton/arch/arm/aarch64/aarch64Semantics.cpp](src/libtriton/arch/arm/aarch64/aarch64Semantics.cpp)
- [src/libtriton/arch/arm/aarch64/aarch64Specifications.cpp](src/libtriton/arch/arm/aarch64/aarch64Specifications.cpp)
- [src/libtriton/arch/arm/armOperandProperties.cpp](src/libtriton/arch/arm/armOperandProperties.cpp)
- [src/libtriton/bindings/python/namespaces/initVASNamespace.cpp](src/libtriton/bindings/python/namespaces/initVASNamespace.cpp)
- [src/libtriton/includes/triton/aarch64Semantics.hpp](src/libtriton/includes/triton/aarch64Semantics.hpp)
- [src/libtriton/includes/triton/armOperandProperties.hpp](src/libtriton/includes/triton/armOperandProperties.hpp)
- [src/testers/aarch64/unicorn_test_aarch64.py](src/testers/aarch64/unicorn_test_aarch64.py)
- [src/testers/unittests/test_github_issues.py](src/testers/unittests/test_github_issues.py)

</details>



## Overview

This document covers Triton's support for the AArch64 (ARM 64-bit) architecture. AArch64 is a clean 64-bit RISC architecture with 64 general-purpose registers, 32 SIMD/floating-point registers, and comprehensive SIMD capabilities. Triton implements semantics for 150+ AArch64 instructions, supporting arithmetic, logical, memory, control flow, and vector operations.

AArch64 features a simple condition code system (N, Z, C, V flags) and supports flexible operand modifiers including shifts and extends. The architecture is commonly found in ARM Cortex-A series processors and Apple Silicon.

For information about other supported architectures, see [x86/x86_64 Architecture](#2.2.2) or [ARM32 Architecture](#2.2.4).

## Register Architecture

AArch64 provides a rich register set organized into general-purpose and vector/SIMD registers.

### General-Purpose Registers

AArch64 has 31 general-purpose registers accessible in 64-bit (X registers) or 32-bit (W registers) forms:

| Register Type | Count | Names | Size |
|---------------|-------|-------|------|
| 64-bit GPRs | 31 | X0-X30 | 64 bits |
| 32-bit GPRs | 31 | W0-W30 | 32 bits (lower half of X) |
| Stack Pointer | 1 | SP | 64 bits |
| Program Counter | 1 | PC | 64 bits |
| Zero Register | 1 | XZR/WZR | 64/32 bits (always reads 0) |
| Link Register | 1 | X30 (LR) | 64 bits |

### Vector and SIMD Registers

| Register Type | Count | Names | Size | Purpose |
|---------------|-------|-------|------|---------|
| SIMD/FP registers | 32 | V0-V31 | 128 bits | Vector operations |
| Scalar FP/SIMD | 32 | Q0-Q31 | 128 bits | Quad-word access |
| Scalar FP/SIMD | 32 | D0-D31 | 64 bits | Double-word access |
| Scalar FP/SIMD | 32 | S0-S31 | 32 bits | Single-word access |
| Scalar FP/SIMD | 32 | H0-H31 | 16 bits | Half-word access |
| Scalar FP/SIMD | 32 | B0-B31 | 8 bits | Byte access |

### System Registers

AArch64 includes various system registers for processor state and control:
- **NZCV**: Condition flags (Negative, Zero, Carry, oVerflow)
- **FPCR**: Floating-Point Control Register
- **FPSR**: Floating-Point Status Register
- **TPIDR_EL0**: Thread Pointer Register

AArch64 Architecture Components Diagram:
```mermaid
graph TB
    subgraph "AArch64 CPU State"
        GPR["General Purpose Registers<br/>X0-X30 (64-bit)<br/>W0-W30 (32-bit)<br/>SP, PC, LR"]
        SIMD["SIMD/FP Registers<br/>V0-V31 (128-bit)<br/>Q/D/S/H/B views"]
        FLAGS["Condition Flags<br/>N, Z, C, V"]
        SYSREG["System Registers<br/>FPCR, FPSR, TPIDR_EL0"]
    end
    
    subgraph "Processing Pipeline"
        INST["Instruction Bytes"]
        CAPSTONE["Capstone Disassembler"]
        SPECS["AArch64Specifications<br/>ID mappings"]
        SEM["AArch64Semantics<br/>150+ instruction handlers"]
    end
    
    INST --> CAPSTONE
    CAPSTONE --> SPECS
    SPECS --> SEM
    SEM --> GPR
    SEM --> SIMD
    SEM --> FLAGS
    SEM --> SYSREG
```

Sources: [src/libtriton/includes/triton/aarch64Specifications.hpp](), [src/libtriton/arch/arm/aarch64/aarch64Specifications.cpp:21-40]()

## Condition Codes and Flags

AArch64 uses a simple four-flag condition code system stored in the NZCV register. These flags are updated by arithmetic and comparison instructions, and checked by conditional instructions.

### Flag Register (NZCV)

| Flag | Bit | Name | Description | Set When |
|------|-----|------|-------------|----------|
| N | 31 | Negative | Result is negative | MSB of result is 1 |
| Z | 30 | Zero | Result is zero | Result equals 0 |
| C | 29 | Carry | Carry occurred | Unsigned overflow in addition, or no borrow in subtraction |
| V | 28 | Overflow | Signed overflow | Signed overflow in addition/subtraction |

### Condition Codes

AArch64 instructions can be conditionally executed based on flag states:

| Code | Meaning | Flags Checked | Description |
|------|---------|---------------|-------------|
| EQ | Equal | Z == 1 | Zero flag set |
| NE | Not Equal | Z == 0 | Zero flag clear |
| CS/HS | Carry Set / Unsigned Higher or Same | C == 1 | Carry flag set |
| CC/LO | Carry Clear / Unsigned Lower | C == 0 | Carry flag clear |
| MI | Minus/Negative | N == 1 | Negative flag set |
| PL | Plus/Positive or Zero | N == 0 | Negative flag clear |
| VS | Overflow Set | V == 1 | Overflow flag set |
| VC | Overflow Clear | V == 0 | Overflow flag clear |
| HI | Unsigned Higher | C == 1 && Z == 0 | Unsigned greater than |
| LS | Unsigned Lower or Same | C == 0 \|\| Z == 1 | Unsigned less than or equal |
| GE | Signed Greater or Equal | N == V | Signed >= |
| LT | Signed Less Than | N != V | Signed < |
| GT | Signed Greater Than | Z == 0 && N == V | Signed > |
| LE | Signed Less or Equal | Z == 1 \|\| N != V | Signed <= |
| AL | Always | - | Unconditional (default) |

Condition Code Evaluation Flow:
```mermaid
flowchart TD
    INST["Conditional Instruction<br/>(e.g., B.EQ, CSEL)"]
    COND["Extract Condition Code"]
    INST --> COND
    
    COND --> EQ["EQ: Z == 1?"]
    COND --> NE["NE: Z == 0?"]
    COND --> GT["GT: Z==0 && N==V?"]
    COND --> LT["LT: N != V?"]
    COND --> GE["GE: N == V?"]
    COND --> LE["LE: Z==1 || N!=V?"]
    COND --> HI["HI: C==1 && Z==0?"]
    COND --> LS["LS: C==0 || Z==1?"]
    COND --> AL["AL: Always true"]
    
    EQ --> EVAL["Evaluate<br/>thenNode or elseNode"]
    NE --> EVAL
    GT --> EVAL
    LT --> EVAL
    GE --> EVAL
    LE --> EVAL
    HI --> EVAL
    LS --> EVAL
    AL --> EVAL
    
    EVAL --> RESULT["Execute Conditional Path"]
```

Sources: [src/libtriton/arch/arm/aarch64/aarch64Semantics.cpp:395-569](), [src/libtriton/includes/triton/aarch64Semantics.hpp:85-91]()


## Instruction Semantics

Triton implements semantics for over 150 AArch64 instructions. The `AArch64Semantics` class provides handlers for each supported instruction, translating them into symbolic expressions.

Instruction Semantic Processing:
```mermaid
flowchart LR
    BYTES["Instruction Bytes"]
    DIS["Capstone<br/>Disassembly"]
    DISPATCH["buildSemantics()<br/>Instruction Dispatch"]
    
    BYTES --> DIS
    DIS --> DISPATCH
    
    DISPATCH --> ARITH["Arithmetic Handlers<br/>add_s, sub_s, mul_s, div_s"]
    DISPATCH --> LOGIC["Logical Handlers<br/>and_s, orr_s, eor_s, bic_s"]
    DISPATCH --> MEM["Memory Handlers<br/>ldr_s, str_s, ldp_s, stp_s"]
    DISPATCH --> CTRL["Control Flow Handlers<br/>b_s, bl_s, br_s, ret_s"]
    DISPATCH --> COND["Conditional Handlers<br/>csel_s, cset_s, cinc_s"]
    
    ARITH --> EXPR["Symbolic Expression"]
    LOGIC --> EXPR
    MEM --> EXPR
    CTRL --> EXPR
    COND --> EXPR
    
    EXPR --> FLAGS["Update NZCV Flags<br/>(if applicable)"]
    EXPR --> TAINT["Propagate Taint"]
```

### Supported Instruction Categories

| Category | Instruction Count | Examples |
|----------|-------------------|----------|
| **Data Processing - Immediate** | 20+ | ADD (imm), SUB (imm), MOVZ, MOVK, ADR, ADRP |
| **Data Processing - Register** | 30+ | ADD (reg), SUB (reg), MUL, DIV, MADD, MSUB, SDIV, UDIV |
| **Logical Operations** | 15+ | AND, ORR, EOR, BIC, ORN, EON, TST, ANDS |
| **Shift and Bitfield** | 15+ | LSL, LSR, ASR, ROR, UBFIZ, UBFX, SBFX, BFI, BFXIL, EXTR |
| **Load/Store - Single** | 25+ | LDR, LDRB, LDRH, LDRSB, LDRSH, LDRSW, STR, STRB, STRH |
| **Load/Store - Pair** | 10+ | LDP, LDPSW, STP, LDNP, STNP |
| **Load/Store - Exclusive** | 8+ | LDXR, LDXRB, LDXRH, LDXP, STXR, STXRB, STXRH, STXP |
| **Load/Store - Acquire/Release** | 8+ | LDAR, LDARB, LDARH, LDAXR, STLR, STLRB, STLRH, STLXR |
| **Load/Store - Unprivileged** | 6+ | LDTR, LDTRB, LDTRH, LDTRSB, LDTRSH, LDTRSW, STTR, STTRB, STTRH |
| **Load/Store - Unscaled** | 6+ | LDUR, LDURB, LDURH, LDURSB, LDURSH, LDURSW, STUR, STURB, STURH |
| **Conditional Branches** | 5+ | B.cond, CBZ, CBNZ, TBZ, TBNZ |
| **Unconditional Branches** | 5+ | B, BL, BR, BLR, RET |
| **Conditional Select** | 8+ | CSEL, CSINC, CSINV, CSNEG, CSET, CSETM, CINC, CNEG |
| **Conditional Compare** | 2 | CCMP, CCMN |
| **Bit Operations** | 5+ | RBIT, REV, REV16, REV32, CLZ |
| **Multiply/Divide** | 10+ | MADD, MSUB, MNEG, MUL, SMADDL, SMSUBL, SMULH, SMULL, UMADDL, UMSUBL, UMULH, UMULL |
| **Extend/Sign Extend** | 6+ | SXTB, SXTH, SXTW, UXTB, UXTH |
| **Vector/SIMD** | 10+ | LD3, LD3R, LD4, LD4R, MOVI, FMOV, UMOV |
| **System/Other** | 5+ | NOP, BRK, SVC, MRS, MSR |

### Example: Arithmetic Instructions

Common arithmetic instructions with flag updates:

| Instruction | Description | Flags Updated | Handler Method |
|-------------|-------------|---------------|----------------|
| ADD | Add (register/immediate) | Optional (ADDS) | `add_s()` |
| SUB | Subtract (register/immediate) | Optional (SUBS) | `sub_s()` |
| ADC | Add with Carry | Optional (ADCS) | `adc_s()` |
| SBC | Subtract with Carry | Optional (SBCS) | `sbc_s()` |
| MUL | Multiply | No | `mul_s()` |
| MADD | Multiply-Add | No | `madd_s()` |
| MSUB | Multiply-Subtract | No | `msub_s()` |
| SDIV | Signed Divide | No | `sdiv_s()` |
| UDIV | Unsigned Divide | No | `udiv_s()` |
| NEG | Negate | Optional (NEGS) | `neg_s()` |
| CMP | Compare (alias of SUBS) | Yes | `cmp_s()` |
| CMN | Compare Negative (alias of ADDS) | Yes | `cmn_s()` |

### Example: Memory Instructions

Load and store operations with various addressing modes:

| Instruction | Description | Addressing Modes | Handler Method |
|-------------|-------------|------------------|----------------|
| LDR | Load Register | Base + offset, pre/post-indexed, literal | `ldr_s()` |
| LDRB | Load Register Byte | Base + offset, pre/post-indexed | `ldrb_s()` |
| LDRH | Load Register Halfword | Base + offset, pre/post-indexed | `ldrh_s()` |
| LDRSB | Load Register Signed Byte | Base + offset, pre/post-indexed | `ldrsb_s()` |
| LDRSH | Load Register Signed Halfword | Base + offset, pre/post-indexed | `ldrsh_s()` |
| LDRSW | Load Register Signed Word | Base + offset, pre/post-indexed | `ldrsw_s()` |
| STR | Store Register | Base + offset, pre/post-indexed | `str_s()` |
| STRB | Store Register Byte | Base + offset, pre/post-indexed | `strb_s()` |
| STRH | Store Register Halfword | Base + offset, pre/post-indexed | `strh_s()` |
| LDP | Load Pair of Registers | Base + offset, pre/post-indexed | `ldp_s()` |
| STP | Store Pair of Registers | Base + offset, pre/post-indexed | `stp_s()` |

The complete list of supported instructions is documented in the semantic handler definitions.

Sources: [src/libtriton/arch/arm/aarch64/aarch64Semantics.cpp:16-202](), [src/libtriton/includes/triton/aarch64Semantics.hpp:169-584]()

## Operand Modifiers

AArch64 supports flexible operand modifiers that extend the capabilities of instructions. These are represented by the `ArmOperandProperties` class.

### Shift Operations

Many data processing instructions can apply a shift to their source operand:

| Shift Type | Mnemonic | Description | Example |
|------------|----------|-------------|---------|
| Logical Shift Left | LSL | Shift left, filling with zeros | `ADD X0, X1, X2, LSL #3` |
| Logical Shift Right | LSR | Shift right, filling with zeros | `ADD X0, X1, X2, LSR #3` |
| Arithmetic Shift Right | ASR | Shift right, sign-extending | `ADD X0, X1, X2, ASR #3` |
| Rotate Right | ROR | Rotate bits right | `ADD X0, X1, X2, ROR #3` |

Shifts can be specified as immediate values (0-63 for 64-bit, 0-31 for 32-bit) or register-specified amounts.

### Extend Operations

Extend operations sign-extend or zero-extend a smaller value when used as an operand:

| Extend Type | Description | Source Size | Example |
|-------------|-------------|-------------|---------|
| UXTB | Unsigned extend byte | 8 bits | `ADD X0, X1, W2, UXTB` |
| UXTH | Unsigned extend halfword | 16 bits | `ADD X0, X1, W2, UXTH` |
| UXTW | Unsigned extend word | 32 bits | `ADD X0, X1, W2, UXTW` |
| UXTX | Unsigned extend doubleword | 64 bits | `ADD X0, X1, X2, UXTX` |
| SXTB | Signed extend byte | 8 bits | `ADD X0, X1, W2, SXTB` |
| SXTH | Signed extend halfword | 16 bits | `ADD X0, X1, W2, SXTH` |
| SXTW | Signed extend word | 32 bits | `ADD X0, X1, W2, SXTW` |
| SXTX | Signed extend doubleword | 64 bits | `ADD X0, X1, X2, SXTX` |

Extends are commonly used in memory addressing and data processing with mixed register sizes.

### Vector Arrangement Specifiers (VAS)

Vector instructions operate on data arranged in lanes within SIMD registers. The VAS specifies the lane configuration:

| VAS | Description | Element Size | Elements | Total Size |
|-----|-------------|--------------|----------|------------|
| 16B | 16 bytes | 8 bits | 16 | 128 bits |
| 8B | 8 bytes | 8 bits | 8 | 64 bits |
| 4B | 4 bytes | 8 bits | 4 | 32 bits |
| 1B | 1 byte | 8 bits | 1 | 8 bits |
| 8H | 8 halfwords | 16 bits | 8 | 128 bits |
| 4H | 4 halfwords | 16 bits | 4 | 64 bits |
| 2H | 2 halfwords | 16 bits | 2 | 32 bits |
| 1H | 1 halfword | 16 bits | 1 | 16 bits |
| 4S | 4 single-precision | 32 bits | 4 | 128 bits |
| 2S | 2 single-precision | 32 bits | 2 | 64 bits |
| 1S | 1 single-precision | 32 bits | 1 | 32 bits |
| 2D | 2 double-precision | 64 bits | 2 | 128 bits |
| 1D | 1 double-precision | 64 bits | 1 | 64 bits |
| 1Q | 1 quad-word | 128 bits | 1 | 128 bits |

Example vector instruction: `LD3 {V0.8B, V1.8B, V2.8B}, [X0]` loads three 64-bit vectors, each containing 8 bytes.

ArmOperandProperties Structure:
```mermaid
classDiagram
    class ArmOperandProperties {
        -shift_e shiftType
        -uint32 shiftValueImmediate
        -register_e shiftValueRegister
        -extend_e extendType
        -vas_e vasType
        -sint32 vectorIndex
        -uint32 extendSize
        -bool subtracted
        +getShiftType() shift_e
        +getShiftImmediate() uint32
        +getShiftRegister() register_e
        +getExtendType() extend_e
        +getExtendSize() uint32
        +getVASType() vas_e
        +getVASSize() uint32
        +getVASName() string
        +getVectorIndex() sint32
        +isSubtracted() bool
        +setShiftType()
        +setShiftValue()
        +setExtendType()
        +setExtendedSize()
        +setVASType()
        +setVectorIndex()
        +setSubtracted()
    }
```

Sources: [src/libtriton/includes/triton/armOperandProperties.hpp:42-134](), [src/libtriton/arch/arm/armOperandProperties.cpp:18-212](), [src/libtriton/bindings/python/namespaces/initVASNamespace.cpp:63-80]()

## Architecture Specifications

The `AArch64Specifications` class handles the mapping between Capstone's representation of AArch64 and Triton's internal representation.

### Register Mapping

Capstone disassembler identifies AArch64 registers using its own enumeration (e.g., `ARM64_REG_X0`). These are mapped to Triton's register IDs (e.g., `ID_REG_AARCH64_X0`) through the `capstoneRegisterToTritonRegister()` method.

The mapping is defined in the specification file `aarch64.spec`, which uses macros to generate both the Triton register definitions and the Capstone-to-Triton conversion logic.

### Instruction Mapping

Similarly, Capstone instruction IDs (e.g., `ARM64_INS_ADD`) are mapped to Triton instruction IDs (e.g., `ID_INS_ADD`) via the `capstoneInstructionToTritonInstruction()` method. This ensures consistent instruction identification throughout the analysis pipeline.

### Operand Property Mapping

The specifications also handle conversion of operand properties:

| Property Type | Capstone Type | Triton Type | Conversion Method |
|---------------|---------------|-------------|-------------------|
| Shift | `ARM64_SFT_*` | `shift_e` | `capstoneShiftToTritonShift()` |
| Extend | `ARM64_EXT_*` | `extend_e` | `capstoneExtendToTritonExtend()` |
| VAS | `ARM64_VAS_*` | `vas_e` | `capstoneVASToTritonVAS()` |
| Condition | `ARM64_CC_*` | `condition_e` | `capstoneConditionToTritonCondition()` |

Architecture Specification Mapping:
```mermaid
flowchart LR
    subgraph "Capstone Representation"
        CREG["ARM64_REG_X0<br/>ARM64_REG_W0<br/>ARM64_REG_V0"]
        CINS["ARM64_INS_ADD<br/>ARM64_INS_LDR<br/>ARM64_INS_B"]
        CSHIFT["ARM64_SFT_LSL<br/>ARM64_SFT_ASR"]
        CEXT["ARM64_EXT_UXTB<br/>ARM64_EXT_SXTW"]
        CVAS["ARM64_VAS_8B<br/>ARM64_VAS_4S"]
        CCC["ARM64_CC_EQ<br/>ARM64_CC_GT"]
    end
    
    subgraph "AArch64Specifications Mappings"
        SPECS["AArch64Specifications"]
        REG_MAP["capstoneRegisterToTritonRegister()"]
        INS_MAP["capstoneInstructionToTritonInstruction()"]
        SHIFT_MAP["capstoneShiftToTritonShift()"]
        EXT_MAP["capstoneExtendToTritonExtend()"]
        VAS_MAP["capstoneVASToTritonVAS()"]
        CC_MAP["capstoneConditionToTritonCondition()"]
    end
    
    subgraph "Triton Representation"
        TREG["ID_REG_AARCH64_X0<br/>ID_REG_AARCH64_W0<br/>ID_REG_AARCH64_V0"]
        TINS["ID_INS_ADD<br/>ID_INS_LDR<br/>ID_INS_B"]
        TSHIFT["ID_SHIFT_LSL<br/>ID_SHIFT_ASR"]
        TEXT["ID_EXTEND_UXTB<br/>ID_EXTEND_SXTW"]
        TVAS["ID_VAS_8B<br/>ID_VAS_4S"]
        TCC["ID_CONDITION_EQ<br/>ID_CONDITION_GT"]
    end
    
    CREG --> REG_MAP
    CINS --> INS_MAP
    CSHIFT --> SHIFT_MAP
    CEXT --> EXT_MAP
    CVAS --> VAS_MAP
    CCC --> CC_MAP
    
    REG_MAP --> TREG
    INS_MAP --> TINS
    SHIFT_MAP --> TSHIFT
    EXT_MAP --> TEXT
    VAS_MAP --> TVAS
    CC_MAP --> TCC
```

Sources: [src/libtriton/arch/arm/aarch64/aarch64Specifications.cpp:21-310](), [src/libtriton/includes/triton/aarch64Specifications.hpp]()

## Usage Example

```python
# Create a Triton context with AArch64 architecture
ctx = TritonContext(ARCH.AARCH64)

# Define an AArch64 instruction (ADD x0, x1, x2)
instruction = Instruction(b"\x20\x00\x02\x8b")

# Process the instruction
ctx.processing(instruction)

# Get the symbolic expression for the result
expr = ctx.getSymbolicRegister(ctx.registers.x0)
print(expr)
```

This example demonstrates how Triton uses AArch64Semantics internally to process an ADD instruction and create a symbolic expression for the result.

Sources: [src/testers/aarch64/unicorn_test_aarch64.py:60-93]()

---

# Page: ARM32 Architecture

# ARM32 Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/libtriton/arch/arm/arm32/arm32Semantics.cpp](src/libtriton/arch/arm/arm32/arm32Semantics.cpp)
- [src/libtriton/includes/triton/arm32Semantics.hpp](src/libtriton/includes/triton/arm32Semantics.hpp)
- [src/testers/arm32/unicorn_test_arm32_branch_arm_1.py](src/testers/arm32/unicorn_test_arm32_branch_arm_1.py)
- [src/testers/arm32/unicorn_test_arm32_branch_arm_2.py](src/testers/arm32/unicorn_test_arm32_branch_arm_2.py)
- [src/testers/arm32/unicorn_test_arm32_branch_pc_arm_1.py](src/testers/arm32/unicorn_test_arm32_branch_pc_arm_1.py)
- [src/testers/arm32/unicorn_test_arm32_branch_pc_arm_2.py](src/testers/arm32/unicorn_test_arm32_branch_pc_arm_2.py)
- [src/testers/arm32/unicorn_test_arm32_branch_thumb_1.py](src/testers/arm32/unicorn_test_arm32_branch_thumb_1.py)
- [src/testers/arm32/unicorn_test_arm32_branch_thumb_2.py](src/testers/arm32/unicorn_test_arm32_branch_thumb_2.py)
- [src/testers/arm32/unicorn_test_arm32_data_arm.py](src/testers/arm32/unicorn_test_arm32_data_arm.py)
- [src/testers/arm32/unicorn_test_arm32_data_thumb.py](src/testers/arm32/unicorn_test_arm32_data_thumb.py)
- [src/testers/arm32/unicorn_test_arm32_interworking_thumb.py](src/testers/arm32/unicorn_test_arm32_interworking_thumb.py)
- [src/testers/arm32/unicorn_test_arm32_loadstore_arm_1.py](src/testers/arm32/unicorn_test_arm32_loadstore_arm_1.py)
- [src/testers/arm32/unicorn_test_arm32_loadstore_arm_4.py](src/testers/arm32/unicorn_test_arm32_loadstore_arm_4.py)
- [src/testers/arm32/unicorn_test_arm32_loadstore_thumb_1.py](src/testers/arm32/unicorn_test_arm32_loadstore_thumb_1.py)

</details>



## Overview

The ARM32 architecture support in Triton provides symbolic execution and taint analysis for 32-bit ARM processors. ARM32 has several distinctive features that distinguish it from other architectures:

- **100+ instruction semantics** covering arithmetic, logical, memory, branch, and specialized operations
- **Conditional execution** on almost all instructions via condition codes in the instruction encoding
- **Dual instruction sets**: ARM (32-bit) and Thumb (16-bit) modes with interworking support
- **ISS bit management**: Instruction Set Selection bit (LSB of PC) controls mode switching

The ARM32 implementation consists of two main components: the `Arm32Cpu` class managing CPU state and disassembly, and the `Arm32Semantics` class translating instructions into symbolic expressions.

Sources: [src/libtriton/includes/triton/arm32Semantics.hpp:52-484](), [src/libtriton/arch/arm/arm32/arm32Semantics.cpp:19-103]()

## Register Set and CPU State

ARM32 provides 16 general-purpose registers:

| Register | Name | Special Use |
|----------|------|-------------|
| r0-r12 | General Purpose | Function arguments, return values, temporaries |
| r13 | SP (Stack Pointer) | Points to top of stack |
| r14 | LR (Link Register) | Stores return address for function calls |
| r15 | PC (Program Counter) | Current instruction address |

Additionally, the CPSR (Current Program Status Register) contains four main condition flags:
- **N** (Negative): Set if result is negative
- **Z** (Zero): Set if result is zero  
- **C** (Carry): Set if operation produces a carry
- **V** (oVerflow): Set if signed overflow occurs

The LSB of PC serves as the **Instruction Set Selection (ISS) bit**: when set, the processor is in Thumb mode; when clear, it's in ARM mode.

Sources: [src/libtriton/arch/arm/arm32/arm32Semantics.cpp:252-274]()

## Architecture Integration

**Diagram: ARM32 Architecture Components**

```mermaid
graph TB
    TritonContext["TritonContext"]
    Arm32Cpu["Arm32Cpu"]
    Arm32Semantics["Arm32Semantics"]
    Arm32Specifications["Arm32Specifications"]
    SymbolicEngine["SymbolicEngine"]
    TaintEngine["TaintEngine"]
    AstContext["AstContext"]
    Capstone["Capstone Disassembler"]
    
    TritonContext --> Arm32Cpu
    TritonContext --> Arm32Semantics
    Arm32Cpu --> Capstone
    Arm32Cpu --> Arm32Specifications
    Arm32Semantics --> SymbolicEngine
    Arm32Semantics --> TaintEngine
    Arm32Semantics --> AstContext
    Arm32Semantics --> Arm32Cpu
```

The ARM32 architecture implementation consists of:
- **Arm32Cpu**: Manages register state, memory access, and disassembly via Capstone
- **Arm32Semantics**: Implements `SemanticsInterface::buildSemantics()` to generate symbolic expressions
- **Arm32Specifications**: Maps Capstone instruction IDs to Triton's internal representation

Sources: [src/libtriton/includes/triton/arm32Semantics.hpp:52-79](), [src/libtriton/arch/arm/arm32/arm32Semantics.cpp:112-130]()

## Instruction Processing Flow

```mermaid
flowchart TB
    subgraph "Instruction Execution"
        TritonContext["TritonContext"]
        Instruction["Instruction"]
        Arm32Semantics["Arm32Semantics"]
        buildSemantics["buildSemantics()"]
        instructionHandlers["Instruction Handlers (e.g., add_s(), sub_s())"]
        flagUpdates["Flag Updates (e.g., nf_s(), zf_s())"]
        symbolicExpressions["Symbolic Expressions"]
        
        TritonContext -->|"processing()"| Instruction
        Instruction -->|"passed to"| Arm32Semantics
        Arm32Semantics -->|"calls"| buildSemantics
        buildSemantics -->|"dispatches to"| instructionHandlers
        instructionHandlers -->|"updates"| flagUpdates
        instructionHandlers -->|"creates"| symbolicExpressions
        flagUpdates -->|"creates"| symbolicExpressions
    end
```

When processing an ARM32 instruction:
1. The `TritonContext` calls the `processing` method with an `Instruction` object
2. The instruction is passed to `Arm32Semantics::buildSemantics`
3. Based on the instruction type, the appropriate instruction handler is called
4. The handler creates symbolic expressions representing the instruction's effect
5. Flag updates are applied as needed
6. Symbolic expressions are created and stored in the symbolic engine

Sources: [src/libtriton/arch/arm/arm32/arm32Semantics.cpp:133-219]()

## Instruction Set Coverage

ARM32 semantics in Triton implements **100+ instructions** across multiple categories:

**Diagram: Instruction Coverage Breakdown**

```mermaid
graph LR
    subgraph "100+ Instructions"
        Arithmetic["Arithmetic<br/>ADC, ADD, ADDW, ADR<br/>SUB, SUBW, RSB, RSC<br/>SBC, MUL, MLA, MLS<br/>SMULL, UMULL, SDIV, UDIV<br/>SMLABB, SMLABT, SMLATB, SMLATT"]
        Logical["Logical/Bitwise<br/>AND, BIC, EOR, ORR, ORN<br/>MOV, MOVT, MOVW, MVN"]
        Comparison["Comparison<br/>CMP, CMN, TST, TEQ"]
        Shift["Shift Operations<br/>ASR, LSL, LSR, ROR, RRX"]
        Bitfield["Bitfield/Bit Manipulation<br/>BFC, BFI, SBFX, UBFX<br/>CLZ, RBIT, REV, REV16"]
        Branch["Branch/Control Flow<br/>B, BL, BLX, BX<br/>CBNZ, CBZ, IT<br/>TBB, TBH"]
        LoadStore["Load/Store<br/>LDR, LDRB, LDRH, LDRD<br/>LDRSB, LDRSH, LDREX<br/>STR, STRB, STRH, STRD<br/>STREX, STRH"]
        Multiple["Multiple Load/Store<br/>LDM, STM, STMIB<br/>PUSH, POP"]
        Extend["Sign/Zero Extend<br/>SXTB, SXTH<br/>UXTB, UXTH"]
    end
```

The instruction dispatch occurs in `Arm32Semantics::buildSemantics()` via a switch statement on instruction type, routing to dedicated handler methods (e.g., `add_s()`, `ldr_s()`, `b_s()`).

Sources: [src/libtriton/arch/arm/arm32/arm32Semantics.cpp:19-103](), [src/libtriton/arch/arm/arm32/arm32Semantics.cpp:133-219]()

## Conditional Execution

A defining feature of ARM32 is that **almost all instructions support conditional execution**. Each instruction can be suffixed with a condition code that determines whether it executes based on CPSR flags.

**Diagram: Conditional Execution Flow**

```mermaid
flowchart TB
    Instruction["ARM32 Instruction<br/>(e.g., ADDEQ, MOVNE)"]
    GetCondition["getCodeConditionAst()"]
    EvaluateFlags["Evaluate CPSR Flags<br/>(N, Z, C, V)"]
    BuildConditional["buildConditionalSemantics()"]
    ITE["AST: ITE Node<br/>(if-then-else)"]
    Execute["Execute: Updated Value"]
    NoExecute["No Execute: Original Value"]
    
    Instruction --> GetCondition
    GetCondition --> EvaluateFlags
    EvaluateFlags --> BuildConditional
    BuildConditional --> ITE
    ITE -->|"condition true"| Execute
    ITE -->|"condition false"| NoExecute
```

### Condition Codes

| Code | Meaning | Flag Test |
|------|---------|-----------|
| EQ | Equal | Z = 1 |
| NE | Not Equal | Z = 0 |
| CS/HS | Carry Set / Unsigned Higher or Same | C = 1 |
| CC/LO | Carry Clear / Unsigned Lower | C = 0 |
| MI | Minus (Negative) | N = 1 |
| PL | Plus (Positive or Zero) | N = 0 |
| VS | Overflow Set | V = 1 |
| VC | Overflow Clear | V = 0 |
| HI | Unsigned Higher | C = 1 AND Z = 0 |
| LS | Unsigned Lower or Same | C = 0 OR Z = 1 |
| GE | Signed Greater or Equal | N = V |
| LT | Signed Less Than | N ≠ V |
| GT | Signed Greater Than | Z = 0 AND N = V |
| LE | Signed Less or Equal | Z = 1 OR N ≠ V |
| AL | Always | (unconditional) |

### Implementation

The conditional execution implementation has three key methods:

1. **`getCodeConditionAst()`** [src/libtriton/arch/arm/arm32/arm32Semantics.cpp:473-589](): Creates an AST node representing the condition based on flag values
2. **`buildConditionalSemantics()`** [src/libtriton/arch/arm/arm32/arm32Semantics.cpp:222-239](): Wraps the instruction's operation in an ITE (if-then-else) AST node: `ITE(condition, new_value, original_value)`
3. **`spreadTaint()`** [src/libtriton/arch/arm/arm32/arm32Semantics.cpp:665-681](): Propagates taint conditionally - if flags are tainted, the result is tainted regardless of execution

Sources: [src/libtriton/arch/arm/arm32/arm32Semantics.cpp:222-239](), [src/libtriton/arch/arm/arm32/arm32Semantics.cpp:473-589](), [src/libtriton/arch/arm/arm32/arm32Semantics.cpp:665-681]()

## Flag Management

ARM32 has four main status flags that are updated by instructions:
- N (Negative) - Set if the result is negative
- Z (Zero) - Set if the result is zero
- C (Carry) - Set if an operation results in a carry
- V (oVerflow) - Set if an operation results in overflow

The `Arm32Semantics` class implements flag handling through specialized methods:
- `nf_s`: Updates the negative flag
- `zf_s`: Updates the zero flag
- `cfAdd_s`, `cfSub_s`, etc.: Updates the carry flag for different operations
- `vfAdd_s`, `vfSub_s`, etc.: Updates the overflow flag for different operations

```mermaid
flowchart TB
    Instruction["ARM32 Instruction"]
    Handler["Instruction Handler (e.g., add_s)"]
    Parent["Parent Symbolic Expression"]
    NF["nf_s (Negative Flag)"]
    ZF["zf_s (Zero Flag)"]
    CF["cfAdd_s/cfSub_s (Carry Flag)"]
    VF["vfAdd_s/vfSub_s (Overflow Flag)"]
    FlagExpressions["Flag Symbolic Expressions"]
    
    Instruction -->|"processed by"| Handler
    Handler -->|"creates"| Parent
    Parent -->|"used by"| NF
    Parent -->|"used by"| ZF
    Parent -->|"used by"| CF
    Parent -->|"used by"| VF
    NF --> FlagExpressions
    ZF --> FlagExpressions
    CF --> FlagExpressions
    VF --> FlagExpressions
```

Flag updates respect conditional execution - if an instruction is conditional, its flag updates are also conditional.

Sources: [src/libtriton/arch/arm/arm32/arm32Semantics.cpp:684-738](), [src/libtriton/includes/triton/arm32Semantics.hpp:139-262]()

## ARM/Thumb Interworking

ARM32 processors support two instruction sets that can be switched at runtime:
- **ARM mode**: 32-bit fixed-width instructions, full instruction set
- **Thumb mode**: 16-bit variable-width instructions (Thumb-1) or mixed 16/32-bit (Thumb-2), more code-dense

**Diagram: ARM/Thumb Mode Switching**

```mermaid
stateDiagram-v2
    [*] --> ARMMode
    [*] --> ThumbMode
    
    ARMMode --> ThumbMode : BX/BLX (register LSB=1)<br/>Branch to odd address
    ThumbMode --> ARMMode : BX/BLX (register LSB=0)<br/>Branch to even address
    
    note right of ARMMode
        32-bit instructions
        PC reads as addr+8
        ISS bit (PC[0]) = 0
    end note
    
    note right of ThumbMode
        16-bit instructions
        PC reads as addr+4
        ISS bit (PC[0]) = 1
    end note
```

### Mode Switching Mechanism

Mode switching is controlled by the **Instruction Set Selection (ISS) bit** - the LSB of the PC register:

| PC[0] (ISS) | Mode | PC Read Offset |
|-------------|------|----------------|
| 0 | ARM | Current instruction + 8 |
| 1 | Thumb | Current instruction + 4 |

### Implementation Methods

The `Arm32Semantics` class provides four key methods for interworking:

1. **`exchangeInstructionSet()`** [src/libtriton/arch/arm/arm32/arm32Semantics.cpp:252-274](): Switches between ARM and Thumb modes
   - For immediate operands: toggles current mode
   - For register operands: uses register's LSB to determine new mode
   - Calls `Architecture::setThumb(state)`

2. **`adjustISSB()`** [src/libtriton/arch/arm/arm32/arm32Semantics.cpp:277-283](): Sets the ISS bit according to current mode
   - Returns `node | 1` if Thumb mode, `node | 0` if ARM mode
   - Used when storing addresses that need mode information (e.g., return addresses in LR)

3. **`clearISSB()`** [src/libtriton/arch/arm/arm32/arm32Semantics.cpp:286-290](): Clears the ISS bit for address calculations
   - Returns `node & 0xFFFFFFFE` 
   - Used when PC is written to remove mode bit from address

4. **`updateExecutionState()`** [src/libtriton/arch/arm/arm32/arm32Semantics.cpp:242-249](): Checks if PC is the destination and triggers mode switch

### Branch Instructions and Interworking

- **BX** (Branch and Exchange): Always checks LSB to switch modes
- **BLX** (Branch with Link and Exchange): Stores return address with ISS bit set, then switches mode
- **MOV pc, reg** / **LDR pc, [...]**: Implicitly perform mode switch based on loaded address LSB

Sources: [src/libtriton/arch/arm/arm32/arm32Semantics.cpp:242-290]()

## ISS Bit Management

The Instruction Set Selection (ISS) bit is the **LSB of the PC register** and controls ARM/Thumb mode. Proper ISS bit management is critical for correct ARM32 emulation.

**Diagram: ISS Bit Usage Scenarios**

```mermaid
flowchart TB
    subgraph "Writing PC"
        WritePCImm["Write PC<br/>(immediate)"]
        WritePCReg["Write PC<br/>(register)"]
        ClearISS["clearISSB()<br/>PC & 0xFFFFFFFE"]
        CheckLSB["Check LSB<br/>exchangeInstructionSet()"]
        
        WritePCImm --> ClearISS
        WritePCReg --> CheckLSB
        CheckLSB --> ClearISS
    end
    
    subgraph "Reading PC"
        ReadPC["Read PC<br/>in instruction"]
        CurrentMode{Current<br/>Mode?}
        ARMOffset["Return addr + 8<br/>(ARM mode)"]
        ThumbOffset["Return addr + 4<br/>(Thumb mode)"]
        
        ReadPC --> CurrentMode
        CurrentMode -->|"ARM"| ARMOffset
        CurrentMode -->|"Thumb"| ThumbOffset
    end
    
    subgraph "Function Return"
        BLInstr["BL/BLX<br/>instruction"]
        AdjustLR["adjustISSB()<br/>Set LR with ISS"]
        ReturnBX["BX LR"]
        RestoreMode["Restore mode<br/>from LR[0]"]
        
        BLInstr --> AdjustLR
        AdjustLR --> ReturnBX
        ReturnBX --> RestoreMode
    end
```

### ISS Bit in Different Contexts

| Context | ISS Bit Handling | Method Used |
|---------|------------------|-------------|
| **Writing to PC (immediate)** | Toggle current mode, clear ISS | `exchangeInstructionSet()`, `clearISSB()` |
| **Writing to PC (register)** | Use register's LSB for mode, clear ISS | `exchangeInstructionSet()`, `clearISSB()` |
| **Reading from PC** | Add offset based on mode (4 or 8) | `getArm32SourceOperandAst()` |
| **Branch with Link (BL/BLX)** | Store return address with ISS set | `adjustISSB()` |
| **Returning (BX LR)** | Restore mode from LR's LSB | `exchangeInstructionSet()` |

### Key Implementation Details

From [src/libtriton/arch/arm/arm32/arm32Semantics.cpp:222-290]():

```
// When PC is destination, clear ISS bit before assignment
if (dst.getRegister().getId() == ID_REG_ARM32_PC) {
    thenNode = this->clearISSB(opNode);
}

// When reading PC, add mode-dependent offset
if (op.getType() == triton::arch::OP_REG && op.getRegister().getId() == ID_REG_ARM32_PC) {
    auto thumb  = this->architecture->isThumb();
    auto offset = thumb ? 4 : 8;
    node = this->astCtxt->bv(inst.getAddress() + offset, op.getBitSize());
}
```

The ISS bit ensures that:
1. Function calls via BL/BLX can return to the correct mode
2. Indirect branches via registers respect the target's mode
3. PC-relative addressing uses the correct offset
4. Code can seamlessly transition between ARM and Thumb execution

Sources: [src/libtriton/arch/arm/arm32/arm32Semantics.cpp:234-236](), [src/libtriton/arch/arm/arm32/arm32Semantics.cpp:277-290](), [src/libtriton/arch/arm/arm32/arm32Semantics.cpp:326-337]()

## PC-Relative Addressing

ARM32 has special PC handling when the Program Counter is used as an operand:

1. **PC reads return a future address**, not the current instruction:
   - ARM mode: current address + 8
   - Thumb mode: current address + 4
   
2. **PC reads are aligned** to 4-byte boundaries in certain contexts

3. **Writing to PC** triggers branch behavior and potential mode switches

The `getArm32SourceOperandAst()` method [src/libtriton/arch/arm/arm32/arm32Semantics.cpp:320-349]() handles these special cases when PC appears as a source operand.

Sources: [src/libtriton/arch/arm/arm32/arm32Semantics.cpp:320-349](), [src/libtriton/arch/arm/arm32/arm32Semantics.cpp:242-249]()

## Operand Handling

ARM32 instructions can have operands with shift operations. The `Arm32Semantics` class provides methods to handle these:

1. `getArm32SourceOperandAst`: Gets the AST for a source operand, handling PC-relative addressing
2. `getArm32SourceBaseOperandAst`: Gets the AST for a source operand without any shift

The class also handles special cases like reading from PC, which returns the address of the current instruction plus an offset (8 in ARM mode, 4 in Thumb mode).

Sources: [src/libtriton/arch/arm/arm32/arm32Semantics.cpp:301-349]()

## Instruction Semantics Implementation

Each instruction's semantics are implemented in a dedicated handler method. Let's look at the structure of a typical handler using the `add_s` (ADD instruction) as an example:

1. Extract operands from the instruction
2. Get the AST representation of the operands
3. Create a new AST that represents the instruction's operation
4. Create a symbolic expression linking the AST to the destination operand
5. Update flags if needed
6. Handle PC updates if the destination is the program counter
7. Handle taint propagation

The handlers follow a consistent pattern but adapt to the specific behavior of each instruction.

Source: [src/libtriton/arch/arm/arm32/arm32Semantics.cpp:134-214]()

## Testing and Validation

The ARM32 semantics are validated through **35 separate test files** comparing Triton's execution against the Unicorn CPU emulator. These tests cover:

| Test Category | Test Files | Purpose |
|---------------|------------|---------|
| **ARM Data Processing** | `unicorn_test_arm32_data_arm.py` | Arithmetic, logical, shift operations in ARM mode |
| **Thumb Data Processing** | `unicorn_test_arm32_data_thumb.py` | Same operations in Thumb mode |
| **ARM Load/Store** | `unicorn_test_arm32_loadstore_arm_*.py` (4 files) | Memory access patterns in ARM mode |
| **Thumb Load/Store** | `unicorn_test_arm32_loadstore_thumb_*.py` (2 files) | Memory access patterns in Thumb mode |
| **ARM Branches** | `unicorn_test_arm32_branch_arm_*.py` (2 files) | Branch/control flow in ARM mode |
| **Thumb Branches** | `unicorn_test_arm32_branch_thumb_*.py` (2 files) | Branch/control flow in Thumb mode |
| **PC-relative** | `unicorn_test_arm32_branch_pc_arm_*.py` (2 files) | PC as operand in ARM mode |
| **Thumb PC-relative** | `unicorn_test_arm32_branch_pc_thumb_*.py` (2 files) | PC as operand in Thumb mode |
| **Interworking** | `unicorn_test_arm32_interworking_*.py` (2 files) | ARM ↔ Thumb mode switching |

Each test:
1. Executes an instruction in both Triton and Unicorn with randomized initial state
2. Compares resulting register values, memory contents, and flags
3. Verifies that Triton's symbolic semantics match actual hardware behavior

The extensive testing particularly validates:
- Conditional execution correctness across all condition codes
- ARM/Thumb interworking and ISS bit handling
- PC-relative addressing in both modes
- Flag updates (N, Z, C, V) for all instruction variants

Sources: [src/testers/arm32/unicorn_test_arm32_data_arm.py:1-20](), [src/testers/arm32/unicorn_test_arm32_data_thumb.py:1-20](), [src/testers/arm32/unicorn_test_arm32_interworking_thumb.py:1-20]()

## Summary

The ARM32 semantics module in Triton provides a complete implementation of ARM32 instruction behavior for symbolic execution and binary analysis. It handles the unique features of ARM32 architecture, including:

- Conditional execution
- Flexible second operand with shifts
- Status flag updates
- ARM/Thumb mode switching
- PC-relative addressing

This implementation enables accurate analysis of ARM32 binaries within the Triton framework.

---

# Page: Instruction Representation

# Instruction Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/examples/cpp/ctest_api.cpp](src/examples/cpp/ctest_api.cpp)
- [src/examples/cpp/info_reg.cpp](src/examples/cpp/info_reg.cpp)
- [src/examples/cpp/taint_reg.cpp](src/examples/cpp/taint_reg.cpp)
- [src/libtriton/arch/immediate.cpp](src/libtriton/arch/immediate.cpp)
- [src/libtriton/arch/instruction.cpp](src/libtriton/arch/instruction.cpp)
- [src/libtriton/arch/memoryAccess.cpp](src/libtriton/arch/memoryAccess.cpp)
- [src/libtriton/arch/operandWrapper.cpp](src/libtriton/arch/operandWrapper.cpp)
- [src/libtriton/arch/register.cpp](src/libtriton/arch/register.cpp)
- [src/libtriton/includes/triton/coreUtils.hpp](src/libtriton/includes/triton/coreUtils.hpp)
- [src/libtriton/includes/triton/immediate.hpp](src/libtriton/includes/triton/immediate.hpp)
- [src/libtriton/includes/triton/instruction.hpp](src/libtriton/includes/triton/instruction.hpp)
- [src/libtriton/includes/triton/memoryAccess.hpp](src/libtriton/includes/triton/memoryAccess.hpp)
- [src/libtriton/includes/triton/operandWrapper.hpp](src/libtriton/includes/triton/operandWrapper.hpp)
- [src/libtriton/includes/triton/register.hpp](src/libtriton/includes/triton/register.hpp)
- [src/libtriton/includes/triton/softfloat.hpp](src/libtriton/includes/triton/softfloat.hpp)
- [src/libtriton/includes/triton/symbolicEnums.hpp](src/libtriton/includes/triton/symbolicEnums.hpp)
- [src/libtriton/includes/triton/tritonTypes.hpp](src/libtriton/includes/triton/tritonTypes.hpp)
- [src/libtriton/includes/triton/uintwide_t.h](src/libtriton/includes/triton/uintwide_t.h)
- [src/libtriton/utils/coreUtils.cpp](src/libtriton/utils/coreUtils.cpp)
- [src/libtriton/utils/softfloat.cpp](src/libtriton/utils/softfloat.cpp)

</details>



## Purpose and Scope

This document explains how machine instructions and their operands are represented in Triton. It covers the core classes used to model CPU instructions, their operands, and how these components interact within Triton's architecture. For information about architecture-specific instruction semantics, see [Architecture Support](#2.2).

## Overview

Triton's instruction representation system provides a unified way to handle instructions across different architectures. The system models the structure and behavior of CPU instructions, including operands, register access, memory access, and symbolic expressions.

```mermaid
classDiagram
    class Instruction {
        -triton::arch::architecture_e arch
        -triton::uint64 address
        -triton::uint32 type
        -triton::uint32 size
        -triton::uint8 opcode[16]
        -std::stringstream disassembly
        -std::vector~OperandWrapper~ operands
        -std::set~pair~Register, AbstractNode~~ readRegisters
        -std::set~pair~Register, AbstractNode~~ writtenRegisters
        -std::set~pair~MemoryAccess, AbstractNode~~ loadAccess
        -std::set~pair~MemoryAccess, AbstractNode~~ storeAccess
        -std::set~pair~Immediate, AbstractNode~~ readImmediates
        -std::set~Register~ undefinedRegisters
        -std::vector~SymbolicExpression~ symbolicExpressions
        +getAddress()
        +getSize()
        +getType()
        +getDisassembly()
        +isMemoryRead()
        +isMemoryWrite()
        +isReadFrom()
        +isWriteTo()
        +isTainted()
        +isSymbolized()
    }
    
    class OperandWrapper {
        -Immediate imm
        -MemoryAccess mem
        -Register reg
        -operand_e type
        +getType()
        +getImmediate()
        +getMemory()
        +getRegister()
        +getSize()
        +getBitSize()
        +getHigh()
        +getLow()
    }
    
    class BitsVector {
        -triton::uint32 high
        -triton::uint32 low
        +getBitSize()
        +getHigh()
        +getLow()
        +getBit()
        +getVectorSize()
    }
    
    class Register {
        -std::string name
        -triton::arch::register_e id
        -triton::arch::register_e parent
        -bool vmutable
        +getName()
        +getId()
        +getParent()
        +getSize()
        +getBitSize()
        +isOverlapWith()
        +isMutable()
    }
    
    class MemoryAccess {
        -triton::uint64 address
        -triton::uint64 pcRelative
        -Register segmentReg
        -Register baseReg
        -Register indexReg
        -Immediate displacement
        -Immediate scale
        -SharedAbstractNode leaAst
        +getAddress()
        +getSize()
        +getBitSize()
        +isOverlapWith()
    }
    
    class Immediate {
        -triton::uint64 value
        +getValue()
        +getSize()
        +getBitSize()
    }
    
    Instruction "1" --> "*" OperandWrapper : contains
    OperandWrapper --> "1" Register : may contain
    OperandWrapper --> "1" MemoryAccess : may contain
    OperandWrapper --> "1" Immediate : may contain
    BitsVector <|-- Register
    BitsVector <|-- MemoryAccess
    BitsVector <|-- Immediate
```

*Instruction Representation Class Hierarchy*

Sources: [src/libtriton/includes/triton/instruction.hpp:45-330](), [src/libtriton/includes/triton/operandWrapper.hpp:35-124](), [src/libtriton/includes/triton/register.hpp:44-116](), [src/libtriton/includes/triton/memoryAccess.hpp:37-172](), [src/libtriton/includes/triton/immediate.hpp:34-91]()

## Instruction Class

The `Instruction` class is the core component of Triton's instruction representation system. It encapsulates all information related to a CPU instruction, including:

- Basic properties (address, opcode, size, type)
- Disassembly text
- Operands
- Register/memory access tracking
- Symbolic expression tracking
- Architecture-specific information

### Key Properties

| Property | Type | Description |
|----------|------|-------------|
| `address` | `triton::uint64` | The instruction's memory address |
| `opcode` | `triton::uint8[16]` | Raw bytes of the instruction |
| `size` | `triton::uint32` | Size of the instruction in bytes |
| `type` | `triton::uint32` | Architecture-specific instruction type |
| `disassembly` | `std::stringstream` | Assembly text representation |
| `arch` | `triton::arch::architecture_e` | Architecture type |
| `operands` | `std::vector<OperandWrapper>` | Explicit operands |
| `symbolicExpressions` | `std::vector<SharedSymbolicExpression>` | Symbolic expressions |

Sources: [src/libtriton/includes/triton/instruction.hpp:49-114]()

### Memory and Register Access Tracking

The `Instruction` class tracks memory and register access using sets of pairs:

```mermaid
classDiagram
    class Instruction {
        -std::set~pair~Register, AbstractNode~~ readRegisters
        -std::set~pair~Register, AbstractNode~~ writtenRegisters
        -std::set~pair~MemoryAccess, AbstractNode~~ loadAccess
        -std::set~pair~MemoryAccess, AbstractNode~~ storeAccess
        -std::set~pair~Immediate, AbstractNode~~ readImmediates
        -std::set~Register~ undefinedRegisters
    }
```

*Instruction Access Tracking*

Sources: [src/libtriton/includes/triton/instruction.hpp:77-94]()

These sets pair the accessed operand with an AST node representing its symbolic value, enabling both concrete and symbolic analysis.

### Key Methods

| Method | Description |
|--------|-------------|
| `getAddress()` | Returns the instruction's memory address |
| `getDisassembly()` | Returns the disassembled string |
| `getOperands()` | Returns the list of operands |
| `isMemoryRead()` | Checks if the instruction reads memory |
| `isMemoryWrite()` | Checks if the instruction writes to memory |
| `isReadFrom(operand)` | Checks if the instruction reads from a specific operand |
| `isWriteTo(operand)` | Checks if the instruction writes to a specific operand |
| `isTainted()` | Checks if the instruction is tainted |
| `isSymbolized()` | Checks if the instruction contains symbolic variables |
| `setTaint(bool)` | Sets the taint attribute of the instruction |
| `addSymbolicExpression(expr)` | Adds a symbolic expression |

Sources: [src/libtriton/includes/triton/instruction.hpp:154-323](), [src/libtriton/arch/instruction.cpp:102-394]()

## Operand System

Triton uses a flexible operand system to represent different types of instruction operands:

1. **OperandWrapper**: A generic wrapper for different operand types
2. **Register**: Represents CPU registers
3. **MemoryAccess**: Represents memory access operations
4. **Immediate**: Represents immediate (constant) values

### OperandWrapper

The `OperandWrapper` class serves as a generic container for different types of operands, allowing instructions to handle operands uniformly.

```mermaid
graph TD
    subgraph "OperandWrapper"
        OW["OperandWrapper"]
        OType["operand_e type"]
        Imm["Immediate imm"]
        Mem["MemoryAccess mem"]
        Reg["Register reg"]
        
        OW --- OType
        OW --- Imm
        OW --- Mem
        OW --- Reg
    end
```

*OperandWrapper Structure*

Sources: [src/libtriton/includes/triton/operandWrapper.hpp:38-51](), [src/libtriton/arch/operandWrapper.cpp:16-40]()

Key methods:

| Method | Description |
|--------|-------------|
| `getType()` | Returns the type of the wrapped operand |
| `getImmediate()` | Returns the immediate operand |
| `getMemory()` | Returns the memory access operand |
| `getRegister()` | Returns the register operand |
| `getSize()` | Returns the operand size in bytes |
| `getBitSize()` | Returns the operand size in bits |

Sources: [src/libtriton/includes/triton/operandWrapper.hpp:65-106]()

### Concrete Operand Types

All concrete operand types inherit from the `BitsVector` class, which provides bit manipulation capabilities.

```mermaid
classDiagram
    class BitsVector {
        -triton::uint32 high
        -triton::uint32 low
        +getHigh()
        +getLow()
        +getBitSize()
    }
    
    class Register {
        -std::string name
        -register_e id
        -register_e parent
        +getId()
        +getName()
        +getParent()
        +isOverlapWith()
    }
    
    class MemoryAccess {
        -triton::uint64 address
        -Register baseReg
        -Register indexReg
        -Immediate scale
        -Immediate displacement
        +getAddress()
        +getBaseRegister()
        +getIndexRegister()
        +isOverlapWith()
    }
    
    class Immediate {
        -triton::uint64 value
        +getValue()
        +setValue()
    }
    
    BitsVector <|-- Register
    BitsVector <|-- MemoryAccess
    BitsVector <|-- Immediate
```

*Operand Type Hierarchy*

Sources: [src/libtriton/includes/triton/register.hpp:44-106](), [src/libtriton/includes/triton/memoryAccess.hpp:37-156](), [src/libtriton/includes/triton/immediate.hpp:34-76]()

#### Register

The `Register` class represents a CPU register and provides methods to access its properties, such as name, ID, and parent register.

Key properties:
- `name`: Register name (e.g., "rax")
- `id`: Register ID (enumeration value)
- `parent`: Parent register ID
- Bit position (high and low bits)

Key features:
- Support for partial registers (e.g., "ah" as part of "rax")
- Register overlap detection
- Mutability information

Sources: [src/libtriton/arch/register.cpp:16-139]()

#### MemoryAccess

The `MemoryAccess` class represents a memory access operation and encapsulates all information needed to calculate the effective address.

Key properties:
- `address`: Memory address
- Address components for LEA (Load Effective Address):
  - `segmentReg`: Segment register
  - `baseReg`: Base register
  - `indexReg`: Index register
  - `displacement`: Displacement value
  - `scale`: Scale factor
- Size (in bytes and bits)

Key methods:
- `getAddress()`: Returns the memory address
- `getSize()`: Returns the access size in bytes
- `isOverlapWith()`: Checks for overlap with another memory access

Sources: [src/libtriton/arch/memoryAccess.cpp:17-258]()

#### Immediate

The `Immediate` class represents a constant value used in an instruction.

Key properties:
- `value`: The immediate value
- Size (in bytes and bits)

Key methods:
- `getValue()`: Returns the immediate value
- `setValue()`: Sets the immediate value
- `getSize()`: Returns the size in bytes

Sources: [src/libtriton/arch/immediate.cpp:24-198]()

## Instruction Processing Flow

The instruction representation system is used in the context of Triton's execution/analysis flow as shown below:

```mermaid
sequenceDiagram
    participant User
    participant TritonContext
    participant IrBuilder
    participant Instruction
    participant Semantics
    participant SymbolicEngine
    
    Note over User,SymbolicEngine: Instruction Representation Workflow
    
    User->>TritonContext: setArchitecture()
    User->>TritonContext: Create instruction with opcode
    TritonContext->>Instruction: Initialize with opcode bytes
    User->>TritonContext: processing(instruction)
    TritonContext->>Instruction: Disassemble instruction
    TritonContext->>IrBuilder: buildSemantics(instruction)
    IrBuilder->>Semantics: buildSemantics(instruction) 
    Semantics->>Instruction: Add operands
    Semantics->>Instruction: Record register reads/writes
    Semantics->>Instruction: Record memory accesses
    Semantics->>SymbolicEngine: createSymbolicExpression()
    SymbolicEngine->>Instruction: Add symbolic expression
    TritonContext-->>User: Processed instruction
    User->>Instruction: Query instruction properties (isTainted, isMemoryRead, etc.)
    User->>Instruction: Access operands, registers, memory
```

*Instruction Processing Workflow*

Sources: [src/libtriton/arch/instruction.cpp:20-561]()

## Usage Examples

Here are some examples of how to work with the instruction representation:

### Creating and Processing an Instruction

```cpp
// Create an instruction
triton::arch::Instruction inst;

// Set opcode bytes (e.g., "mov rax, rbx" - 48 89 d8)
triton::uint8 opcodeBytes[] = {0x48, 0x89, 0xd8};
inst.setOpcode(opcodeBytes, 3);
inst.setAddress(0x1000);

// Process the instruction (disassembly and semantics)
ctx.processing(inst);

// Access information
std::cout << "Disassembly: " << inst.getDisassembly() << std::endl;
std::cout << "Operands count: " << inst.operands.size() << std::endl;
std::cout << "Is memory read: " << inst.isMemoryRead() << std::endl;
```

### Working with Operands

```cpp
// Iterate over instruction operands
for (const auto& op : inst.operands) {
    switch (op.getType()) {
        case triton::arch::OP_REG:
            std::cout << "Register: " << op.getRegister().getName() << std::endl;
            break;
        case triton::arch::OP_MEM:
            std::cout << "Memory access at: 0x" << std::hex << op.getMemory().getAddress() << std::endl;
            break;
        case triton::arch::OP_IMM:
            std::cout << "Immediate value: 0x" << std::hex << op.getImmediate().getValue() << std::endl;
            break;
    }
}
```

### Checking Register and Memory Access

```cpp
// Check if a register is read
if (inst.isReadFrom(triton::arch::OperandWrapper(ctx.registers.x86_rax))) {
    std::cout << "Instruction reads from RAX" << std::endl;
}

// Check if a register is written
if (inst.isWriteTo(triton::arch::OperandWrapper(ctx.registers.x86_rbx))) {
    std::cout << "Instruction writes to RBX" << std::endl;
}

// Check memory accesses
for (const auto& access : inst.getLoadAccess()) {
    std::cout << "Memory read at: 0x" << std::hex << access.first.getAddress() << std::endl;
}
```

## Relationship to Symbolic Engine

The instruction representation system integrates closely with Triton's symbolic engine. Each instruction can have symbolic expressions associated with it, representing its semantics in a form that can be analyzed.

```mermaid
graph TD
    subgraph "Instruction Representation"
        Inst["Instruction"]
        Op["Operands"]
        Reg["Registers"]
        Mem["Memory Access"]
        Imm["Immediates"]
        
        Inst --- Op
        Inst --- Reg
        Inst --- Mem
        Inst --- Imm
    end
    
    subgraph "Symbolic System"
        SymExpr["Symbolic Expressions"]
        AST["AST Nodes"]
        SymVar["Symbolic Variables"]
        
        SymExpr --- AST
        AST --- SymVar
    end
    
    Inst -- "addSymbolicExpression()" --> SymExpr
    Reg -- "setReadRegister(reg, node)" --> AST
    Mem -- "setLoadAccess(mem, node)" --> AST
```

*Integration with Symbolic Engine*

Sources: [src/libtriton/arch/instruction.cpp:358-363]()

The symbolic expressions represent the operation performed by the instruction and are used for:
- Tracking taint propagation
- Symbolic execution
- Constraint solving
- Vulnerability detection

---

# Page: IR Builder

# IR Builder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.build_number](.build_number)
- [CMakeLists.txt](CMakeLists.txt)
- [doc/CMakeLists.txt](doc/CMakeLists.txt)
- [src/libtriton/CMakeLists.txt](src/libtriton/CMakeLists.txt)
- [src/libtriton/arch/irBuilder.cpp](src/libtriton/arch/irBuilder.cpp)
- [src/libtriton/arch/x86/x86Semantics.cpp](src/libtriton/arch/x86/x86Semantics.cpp)
- [src/libtriton/includes/triton/irBuilder.hpp](src/libtriton/includes/triton/irBuilder.hpp)
- [src/libtriton/includes/triton/x86Semantics.hpp](src/libtriton/includes/triton/x86Semantics.hpp)
- [src/testers/CMakeLists.txt](src/testers/CMakeLists.txt)
- [src/testers/unittests/test_examples.py](src/testers/unittests/test_examples.py)
- [src/testers/x86/unicorn_test_x86.py](src/testers/x86/unicorn_test_x86.py)

</details>



The **IR Builder** is the central orchestrator for instruction processing in Triton. It receives disassembled instructions, delegates to architecture-specific semantic handlers, and manages pre/post-processing tasks including symbolic expression lifecycle, taint propagation, and AST node garbage collection.

For information about the architecture-specific implementations that the IR Builder delegates to, see [Architecture Support](#2.2). For details on how instructions are represented before processing, see [Instruction Representation](#2.3).

---

## Overview

The `IrBuilder` class acts as the instruction processing pipeline coordinator. It:

1. Initializes memory operand target addresses (LEA computation)
2. Dispatches instructions to architecture-specific semantic handlers
3. Manages symbolic expression lifecycle based on configuration modes
4. Triggers taint propagation and AST garbage collection

The IR Builder does **not** implement instruction semantics itself—it delegates to architecture-specific classes like `x86Semantics`, `AArch64Semantics`, `Arm32Semantics`, and `riscvSemantics`.

Sources: [src/libtriton/includes/triton/irBuilder.hpp:38-107](), [src/libtriton/arch/irBuilder.cpp:22-272]()

---

## Class Structure

```mermaid
classDiagram
    class IrBuilder {
        -Architecture* architecture
        -SharedModes modes
        -SharedAstContext astCtxt
        -SymbolicEngine* symbolicEngine
        -TaintEngine* taintEngine
        -SemanticsInterface* aarch64Isa
        -SemanticsInterface* arm32Isa
        -SemanticsInterface* x86Isa
        -SemanticsInterface* riscvIsa
        +buildSemantics(Instruction&) exception_e
        +buildSemantics(BasicBlock&) exception_e
        +preIrInit(Instruction&) void
        +postIrInit(Instruction&) void
    }
    
    class SemanticsInterface {
        <<interface>>
        +buildSemantics(Instruction&) exception_e
    }
    
    class x86Semantics {
        +buildSemantics(Instruction&) exception_e
        -aaa_s(Instruction&) void
        -adc_s(Instruction&) void
        -add_s(Instruction&) void
        ...
    }
    
    class AArch64Semantics {
        +buildSemantics(Instruction&) exception_e
    }
    
    class Arm32Semantics {
        +buildSemantics(Instruction&) exception_e
    }
    
    class riscvSemantics {
        +buildSemantics(Instruction&) exception_e
    }
    
    IrBuilder o-- SemanticsInterface : delegates to
    SemanticsInterface <|-- x86Semantics : implements
    SemanticsInterface <|-- AArch64Semantics : implements
    SemanticsInterface <|-- Arm32Semantics : implements
    SemanticsInterface <|-- riscvSemantics : implements
```

**Description**: The `IrBuilder` maintains pointers to all architecture-specific semantic handlers. Each handler implements the `SemanticsInterface` and provides instruction-level semantic definitions for its respective architecture.

Sources: [src/libtriton/includes/triton/irBuilder.hpp:40-107](), [src/libtriton/arch/irBuilder.cpp:44-48]()

---

## Initialization

The `IrBuilder` constructor instantiates all architecture-specific semantic handlers:

| Architecture | Handler Class | Initialization Line |
|--------------|---------------|---------------------|
| AArch64 | `triton::arch::arm::aarch64::AArch64Semantics` | [irBuilder.cpp:44]() |
| ARM32 | `triton::arch::arm::arm32::Arm32Semantics` | [irBuilder.cpp:45]() |
| RISC-V | `triton::arch::riscv::riscvSemantics` | [irBuilder.cpp:46]() |
| x86/x86-64 | `triton::arch::x86::x86Semantics` | [irBuilder.cpp:47]() |

Each handler is passed:
- `Architecture*` - for accessing register/memory state
- `SymbolicEngine*` - for creating symbolic expressions
- `TaintEngine*` - for taint propagation
- `SharedModes` - for mode-based behavior
- `SharedAstContext` - for AST node creation

Sources: [src/libtriton/arch/irBuilder.cpp:25-53]()

---

## Instruction Processing Pipeline

```mermaid
flowchart TB
    Start["buildSemantics(Instruction& inst)"]
    InitLEA["Initialize Memory Operands<br/>(initLeaAst for OP_MEM)"]
    PreInit["preIrInit(inst)<br/>Clear previous state"]
    Dispatch{"Architecture?"}
    AArch64["aarch64Isa->buildSemantics(inst)"]
    ARM32["arm32Isa->buildSemantics(inst)"]
    x86["x86Isa->buildSemantics(inst)"]
    RISCV["riscvIsa->buildSemantics(inst)"]
    PostInit["postIrInit(inst)<br/>Mode-based filtering"]
    Return["return exception_e"]
    
    Start --> InitLEA
    InitLEA --> PreInit
    PreInit --> Dispatch
    Dispatch -->|ARCH_AARCH64| AArch64
    Dispatch -->|ARCH_ARM32| ARM32
    Dispatch -->|ARCH_X86/X86_64| x86
    Dispatch -->|ARCH_RV32/RV64| RISCV
    AArch64 --> PostInit
    ARM32 --> PostInit
    x86 --> PostInit
    RISCV --> PostInit
    PostInit --> Return
```

**Description**: The pipeline ensures consistent pre-processing (state clearing, LEA initialization), delegates to the appropriate architecture handler, and applies post-processing (mode filtering, garbage collection).

Sources: [src/libtriton/arch/irBuilder.cpp:64-110]()

---

## Pre-Processing: `preIrInit`

The `preIrInit` method prepares an instruction for semantic processing:

```mermaid
flowchart LR
    A["preIrInit(inst)"] --> B["Clear symbolicExpressions"]
    B --> C["Clear implicit/explicit semantics:<br/>loadAccess, readRegisters,<br/>readImmediates, storeAccess,<br/>writtenRegisters"]
    C --> D["Set instruction address<br/>if undefined"]
```

**Key Operations**:

| Line | Operation | Purpose |
|------|-----------|---------|
| [134]() | `inst.symbolicExpressions.clear()` | Remove previous symbolic expressions |
| [137-141]() | Clear `loadAccess`, `readRegisters`, `readImmediates`, `storeAccess`, `writtenRegisters` | Reset implicit/explicit semantic tracking |
| [144-146]() | Set `inst.setAddress()` if zero | Update instruction address from PC register |

Sources: [src/libtriton/arch/irBuilder.cpp:132-147]()

---

## Architecture Dispatching

The `buildSemantics` method uses a switch statement to route instructions to the correct handler:

```cpp
switch (arch) {
  case triton::arch::ARCH_AARCH64:
    ret = this->aarch64Isa->buildSemantics(inst);
    break;
  case triton::arch::ARCH_ARM32:
    ret = this->arm32Isa->buildSemantics(inst);
    break;
  case triton::arch::ARCH_X86:
  case triton::arch::ARCH_X86_64:
    ret = this->x86Isa->buildSemantics(inst);
    break;
  case triton::arch::ARCH_RV64:
  case triton::arch::ARCH_RV32:
    ret = this->riscvIsa->buildSemantics(inst);
    break;
  default:
    throw triton::exceptions::IrBuilder("Architecture not supported.");
}
```

Each architecture handler implements its own `buildSemantics` method that performs a secondary dispatch to instruction-specific semantic functions (e.g., `add_s`, `mov_s`, `ldr_s`).

Sources: [src/libtriton/arch/irBuilder.cpp:82-104]()

---

## Post-Processing: `postIrInit`

After semantic processing, `postIrInit` applies mode-based filtering and performs cleanup:

```mermaid
flowchart TB
    Start["postIrInit(inst)"]
    SetTaint["inst.setTaint()"]
    CheckMode1{"ONLY_ON_SYMBOLIZED<br/>mode enabled?"}
    CollectUnsym["collectUnsymbolizedNodes()<br/>Remove concrete expressions"]
    CheckMode2{"ONLY_ON_TAINTED<br/>mode enabled?"}
    CheckTainted{"inst.isTainted()?"}
    CollectAll["collectNodes()<br/>removeSymbolicExpressions()<br/>Remove all expressions"]
    GC["astCtxt->garbage()<br/>Collect unused AST nodes"]
    End["Return"]
    
    Start --> SetTaint
    SetTaint --> CheckMode1
    CheckMode1 -->|Yes| CollectUnsym
    CheckMode1 -->|No| CheckMode2
    CollectUnsym --> GC
    CheckMode2 -->|Yes| CheckTainted
    CheckMode2 -->|No| GC
    CheckTainted -->|No| CollectAll
    CheckTainted -->|Yes| GC
    CollectAll --> GC
    GC --> End
```

**Description**: Post-processing handles two important optimization modes that reduce memory usage and processing overhead by filtering out unwanted symbolic expressions.

Sources: [src/libtriton/arch/irBuilder.cpp:150-220]()

---

## Mode-Based Filtering

### ONLY_ON_SYMBOLIZED Mode

When `triton::modes::ONLY_ON_SYMBOLIZED` is enabled, the IR Builder removes all **concrete** (non-symbolized) expressions:

| Step | Method | Target | Line Reference |
|------|--------|--------|----------------|
| 1 | `collectUnsymbolizedNodes` | Memory operands | [163]() |
| 2 | `collectUnsymbolizedNodes` | Load access | [166]() |
| 3 | `collectUnsymbolizedNodes` | Read registers | [169]() |
| 4 | `collectUnsymbolizedNodes` | Read immediates | [172]() |
| 5 | `collectUnsymbolizedNodes` | Store access | [175]() |
| 6 | `collectUnsymbolizedNodes` | Written registers | [178]() |
| 7 | Remove unsymbolized expressions | Symbolic expressions | [181-188]() |

**Purpose**: Reduce memory usage when only symbolized data is relevant for analysis.

Sources: [src/libtriton/arch/irBuilder.cpp:161-189]()

### ONLY_ON_TAINTED Mode

When `triton::modes::ONLY_ON_TAINTED` is enabled and the instruction is **not tainted**, the IR Builder removes **all** expressions:

| Step | Method | Target | Line Reference |
|------|--------|--------|----------------|
| 1 | `collectNodes` | All operands | [198]() |
| 2 | `collectNodes` | All implicit/explicit semantics | [201-213]() |
| 3 | `removeSymbolicExpressions` | All symbolic expressions | [216]() |

**Purpose**: Reduce memory usage when only tainted instructions are relevant for analysis.

Sources: [src/libtriton/arch/irBuilder.cpp:196-217]()

---

## Memory Operand Initialization

Before dispatching to semantic handlers, the IR Builder initializes Load Effective Address (LEA) ASTs for all memory operands:

```cpp
for (auto& operand : inst.operands) {
  if (operand.getType() == triton::arch::OP_MEM) {
    this->symbolicEngine->initLeaAst(operand.getMemory());
  }
}
```

This computes the symbolic representation of memory addresses (e.g., `[rax + rbx * 4 + 0x10]`) before the instruction's semantic handler runs.

Sources: [src/libtriton/arch/irBuilder.cpp:72-76]()

---

## Basic Block Processing

The `buildSemantics(BasicBlock&)` method processes all instructions in a basic block sequentially:

```cpp
for (auto& inst : block.getInstructions()) {
  ret = this->buildSemantics(inst);
  if (ret != triton::arch::NO_FAULT) {
    return ret;
  }
  count--;
  if (inst.isControlFlow() && count) {
    throw triton::exceptions::IrBuilder(
      "Do not add instructions in a block after a branch instruction.");
  }
}
```

**Validation**: The method enforces that control flow instructions (branches, calls, returns) must be the **last** instruction in a block.

Sources: [src/libtriton/arch/irBuilder.cpp:113-129]()

---

## Example: x86 Semantic Handler

The x86 semantic handler demonstrates how architecture-specific semantics are implemented:

```mermaid
flowchart LR
    BuildSem["x86Semantics::buildSemantics(inst)"]
    Switch["switch(inst.getType())"]
    ADD["case ID_INS_ADD:<br/>this->add_s(inst)"]
    MOV["case ID_INS_MOV:<br/>this->mov_s(inst)"]
    JMP["case ID_INS_JMP:<br/>this->jmp_s(inst)"]
    Return["return NO_FAULT"]
    
    BuildSem --> Switch
    Switch --> ADD
    Switch --> MOV
    Switch --> JMP
    ADD --> Return
    MOV --> Return
    JMP --> Return
```

**Description**: Each instruction type (identified by Capstone's `ID_INS_*` enumeration) is mapped to a dedicated semantic function (e.g., `add_s`, `mov_s`). These functions construct AST representations of the instruction's behavior.

The x86 handler supports **200+ instructions** with dedicated semantic implementations, as documented in [x86Semantics.cpp:27-417]().

Sources: [src/libtriton/arch/x86/x86Semantics.cpp:447-1017](), [src/libtriton/includes/triton/x86Semantics.hpp:68-76]()

---

## Interaction with Other Systems

```mermaid
graph TB
    TritonContext["TritonContext<br/>(Orchestrator)"]
    IrBuilder["IrBuilder"]
    Instruction["Instruction<br/>(operands, address, bytes)"]
    SymbolicEngine["SymbolicEngine<br/>(expressions, variables)"]
    TaintEngine["TaintEngine<br/>(taint propagation)"]
    AstContext["AstContext<br/>(AST node factory)"]
    Architecture["Architecture<br/>(register/memory state)"]
    
    TritonContext -->|"calls"| IrBuilder
    IrBuilder -->|"processes"| Instruction
    IrBuilder -->|"calls initLeaAst"| SymbolicEngine
    IrBuilder -->|"delegates to"| Architecture
    Instruction -->|"contains"| SymbolicEngine
    IrBuilder -->|"triggers garbage()"| AstContext
    IrBuilder -->|"reads modes"| TritonContext
    TaintEngine -->|"updates taint"| Instruction
```

**Description**: The IR Builder sits between the high-level `TritonContext` orchestrator and the low-level semantic handlers. It coordinates state updates across the Symbolic Engine, Taint Engine, and AST Context.

Sources: [src/libtriton/arch/irBuilder.cpp:25-53](), [src/libtriton/arch/irBuilder.cpp:64-110]()

---

## Exception Handling

All semantic processing methods return `triton::arch::exception_e`:

| Exception Type | Meaning | Line Reference |
|----------------|---------|----------------|
| `NO_FAULT` | Semantic processing succeeded | [66]() |
| Other values | Architecture-specific exceptions (division by zero, etc.) | Returned by semantic handlers |

The IR Builder propagates these exceptions to the caller without modifying them.

Sources: [src/libtriton/arch/irBuilder.cpp:64-110]()

---

## Key Responsibilities Summary

| Responsibility | Method | Description |
|----------------|--------|-------------|
| **State Initialization** | `preIrInit` | Clear previous expressions, reset semantic tracking |
| **LEA Computation** | `buildSemantics` (lines 72-76) | Initialize memory operand addresses |
| **Architecture Dispatch** | `buildSemantics` (lines 82-104) | Route to correct semantic handler |
| **Expression Filtering** | `postIrInit` | Apply mode-based optimizations |
| **AST Cleanup** | `postIrInit` (line 219) | Trigger garbage collection |
| **Taint Propagation** | `postIrInit` (line 154) | Update instruction taint status |

Sources: [src/libtriton/arch/irBuilder.cpp:64-220]()

---

# Page: Symbolic Execution System

# Symbolic Execution System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/libtriton/ast/ast.cpp](src/libtriton/ast/ast.cpp)
- [src/libtriton/ast/astContext.cpp](src/libtriton/ast/astContext.cpp)
- [src/libtriton/ast/representations/astPythonRepresentation.cpp](src/libtriton/ast/representations/astPythonRepresentation.cpp)
- [src/libtriton/ast/representations/astSmtRepresentation.cpp](src/libtriton/ast/representations/astSmtRepresentation.cpp)
- [src/libtriton/bindings/python/modules/tritonCallbacks.cpp](src/libtriton/bindings/python/modules/tritonCallbacks.cpp)
- [src/libtriton/bindings/python/namespaces/initAstNodeNamespace.cpp](src/libtriton/bindings/python/namespaces/initAstNodeNamespace.cpp)
- [src/libtriton/bindings/python/objects/pyAstContext.cpp](src/libtriton/bindings/python/objects/pyAstContext.cpp)
- [src/libtriton/bindings/python/objects/pyTritonContext.cpp](src/libtriton/bindings/python/objects/pyTritonContext.cpp)
- [src/libtriton/engines/symbolic/symbolicEngine.cpp](src/libtriton/engines/symbolic/symbolicEngine.cpp)
- [src/libtriton/includes/triton/ast.hpp](src/libtriton/includes/triton/ast.hpp)
- [src/libtriton/includes/triton/astContext.hpp](src/libtriton/includes/triton/astContext.hpp)
- [src/libtriton/includes/triton/astEnums.hpp](src/libtriton/includes/triton/astEnums.hpp)
- [src/libtriton/includes/triton/astPythonRepresentation.hpp](src/libtriton/includes/triton/astPythonRepresentation.hpp)
- [src/libtriton/includes/triton/astSmtRepresentation.hpp](src/libtriton/includes/triton/astSmtRepresentation.hpp)
- [src/libtriton/includes/triton/pythonObjects.hpp](src/libtriton/includes/triton/pythonObjects.hpp)
- [src/libtriton/includes/triton/symbolicEngine.hpp](src/libtriton/includes/triton/symbolicEngine.hpp)

</details>



The Symbolic Execution System is a core component of Triton's dynamic binary analysis framework. It transforms concrete instruction execution into symbolic representations using Abstract Syntax Trees (ASTs), enabling the analysis of multiple execution paths and data flow tracking. This system consists of the `SymbolicEngine` class (which manages symbolic state), the AST infrastructure (which represents operations), and integration with solver and taint engines.

For detailed information about specific components, see [SymbolicEngine](#3.1), [AST System](#3.2), [Symbolic Simplification](#3.3), [Taint Engine](#3.4), and [Solver Engine](#3.5).

## System Architecture

The Symbolic Execution System maintains the symbolic state of a program by tracking symbolic expressions for memory, registers, and intermediate computations. It integrates with Triton's architecture layer to process instruction semantics and with the solver engine to reason about path constraints.

### Diagram: Symbolic Execution System Components

```mermaid
graph TB
    subgraph "triton::engines::symbolic"
        SymbolicEngine["SymbolicEngine<br/>(symbolicEngine.cpp)"]
        SymbolicSimplification["SymbolicSimplification<br/>(inherited base)"]
        PathManager["PathManager<br/>(inherited base)"]
        
        SymbolicEngine ---|"inherits"| SymbolicSimplification
        SymbolicEngine ---|"inherits"| PathManager
    end
    
    subgraph "Data Structures"
        symbolicExpressions["symbolicExpressions<br/>unordered_map<usize, WeakSymbolicExpression>"]
        symbolicVariables["symbolicVariables<br/>unordered_map<usize, WeakSymbolicVariable>"]
        symbolicReg["symbolicReg<br/>vector<SharedSymbolicExpression>"]
        memoryBitvector["memoryBitvector<br/>unordered_map<uint64, SharedSymbolicExpression>"]
        memoryArray["memoryArray<br/>SharedSymbolicExpression"]
        alignedBitvectorMemory["alignedBitvectorMemory<br/>map<pair<addr, size>, SharedSymbolicExpression>"]
        
        SymbolicEngine --> symbolicExpressions
        SymbolicEngine --> symbolicVariables
        SymbolicEngine --> symbolicReg
        SymbolicEngine --> memoryBitvector
        SymbolicEngine --> memoryArray
        SymbolicEngine --> alignedBitvectorMemory
    end
    
    subgraph "Integration"
        AstContext["triton::ast::AstContext"]
        Architecture["triton::arch::Architecture"]
        Callbacks["triton::callbacks::Callbacks"]
        Modes["triton::modes::SharedModes"]
        
        SymbolicEngine --> AstContext
        SymbolicEngine --> Architecture
        SymbolicEngine --> Callbacks
        SymbolicEngine --> Modes
    end
    
    style SymbolicEngine fill:#e1f5ff
    style symbolicExpressions fill:#fff4e1
    style symbolicVariables fill:#fff4e1
```

**Key Classes and Data Structures:**

| Entity | Type | Purpose |
|--------|------|---------|
| `SymbolicEngine` | Class | Main orchestrator for symbolic execution |
| `symbolicExpressions` | `unordered_map<usize, WeakSymbolicExpression>` | Stores all symbolic expressions by ID |
| `symbolicVariables` | `unordered_map<usize, WeakSymbolicVariable>` | Stores symbolic variables by ID |
| `symbolicReg` | `vector<SharedSymbolicExpression>` | Maps registers to symbolic expressions |
| `memoryBitvector` | `unordered_map<uint64, SharedSymbolicExpression>` | Maps memory addresses to expressions (bitvector model) |
| `memoryArray` | `SharedSymbolicExpression` | Single symbolic array for memory (array model) |
| `uniqueSymExprId` | `triton::usize` | Counter for assigning unique expression IDs |
| `uniqueSymVarId` | `triton::usize` | Counter for assigning unique variable IDs |

Sources: [src/libtriton/includes/triton/symbolicEngine.hpp:60-104](), [src/libtriton/engines/symbolic/symbolicEngine.cpp:23-44](), [src/libtriton/engines/symbolic/symbolicEngine.cpp:47-64]()

## Instruction-to-AST Translation Pipeline

When Triton processes an instruction, the Symbolic Execution System translates it into AST representations through the following workflow:

### Diagram: Instruction Processing Flow

```mermaid
flowchart LR
    subgraph "Stage 1: Disassembly"
        Inst["triton::arch::Instruction"]
        Capstone["Capstone Engine"]
        
        Inst --> Capstone
    end
    
    subgraph "Stage 2: Semantic Dispatch"
        IrBuilder["triton::arch::IrBuilder"]
        x86Sem["x86Semantics::mov_s()<br/>add_s(), etc."]
        AArch64Sem["AArch64Semantics::ldr_s()<br/>add_s(), etc."]
        
        Capstone --> IrBuilder
        IrBuilder --> x86Sem
        IrBuilder --> AArch64Sem
    end
    
    subgraph "Stage 3: AST Construction"
        getOperandAst["SymbolicEngine::getOperandAst()"]
        getRegisterAst["SymbolicEngine::getRegisterAst()"]
        getMemoryAst["SymbolicEngine::getMemoryAst()"]
        AstCtxt["AstContext::bvadd()<br/>bvand(), etc."]
        
        x86Sem --> getOperandAst
        AArch64Sem --> getOperandAst
        getOperandAst --> getRegisterAst
        getOperandAst --> getMemoryAst
        getRegisterAst --> AstCtxt
        getMemoryAst --> AstCtxt
    end
    
    subgraph "Stage 4: Expression Creation"
        newSymExpr["SymbolicEngine::newSymbolicExpression()"]
        simplify["SymbolicSimplification::simplify()"]
        SymExpr["SharedSymbolicExpression"]
        
        AstCtxt --> newSymExpr
        newSymExpr --> simplify
        simplify --> SymExpr
    end
    
    subgraph "Stage 5: State Update"
        assignSymbolic["assignSymbolicExpressionToMemory()<br/>assignSymbolicExpressionToRegister()"]
        symbolicReg2["symbolicReg[regId]"]
        memoryBitvector2["memoryBitvector[addr]"]
        
        SymExpr --> assignSymbolic
        assignSymbolic --> symbolicReg2
        assignSymbolic --> memoryBitvector2
    end
```

**Translation Methods:**

| Method | Purpose | Returns |
|--------|---------|---------|
| `getOperandAst(OperandWrapper)` | Dispatches to register/memory/immediate AST builder | `SharedAbstractNode` |
| `getRegisterAst(Register)` | Returns AST for register's current value | `SharedAbstractNode` |
| `getMemoryAst(MemoryAccess)` | Returns AST for memory location's value | `SharedAbstractNode` |
| `getImmediateAst(Immediate)` | Returns AST for immediate value | `SharedAbstractNode` |
| `newSymbolicExpression(node, type)` | Creates new symbolic expression with given AST | `SharedSymbolicExpression` |

Sources: [src/libtriton/engines/symbolic/symbolicEngine.cpp:676-697](), [src/libtriton/engines/symbolic/symbolicEngine.cpp:837-862](), [src/libtriton/engines/symbolic/symbolicEngine.cpp:1132-1212](), [src/libtriton/engines/symbolic/symbolicEngine.cpp:393-425]()

## Symbolic Expressions and Variables

### Symbolic Expressions

A `SymbolicExpression` encapsulates an AST node along with metadata about its origin and type. Each expression has a unique ID assigned by `getUniqueSymExprId()`.

**Expression Types** (`triton::engines::symbolic::expression_e`):

| Type | Value | Usage |
|------|-------|-------|
| `MEMORY_EXPRESSION` | Bound to memory address | Created by memory writes |
| `REGISTER_EXPRESSION` | Bound to register | Created by register assignments |
| `VOLATILE_EXPRESSION` | Temporary, not bound | Intermediate computations |
| `UNDEFINED_EXPRESSION` | Default | Unspecified type |

**Key Methods:**

```cpp
// Create new symbolic expression
SharedSymbolicExpression newSymbolicExpression(
    const SharedAbstractNode& node, 
    expression_e type, 
    const std::string& comment = ""
)

// Retrieve expression by ID
SharedSymbolicExpression getSymbolicExpression(triton::usize symExprId) const

// Get all expressions
std::unordered_map<usize, SharedSymbolicExpression> getSymbolicExpressions() const
```

Sources: [src/libtriton/engines/symbolic/symbolicEngine.cpp:393-425](), [src/libtriton/engines/symbolic/symbolicEngine.cpp:450-483]()

### Symbolic Variables

A `SymbolicVariable` represents an unknown input value. Variables are created through `newSymbolicVariable()` which assigns a unique ID via `getUniqueSymVarId()`.

**Variable Types** (`triton::engines::symbolic::variable_e`):

| Type | Usage |
|------|-------|
| `MEMORY_VARIABLE` | Symbolized memory location |
| `REGISTER_VARIABLE` | Symbolized register |
| `UNDEFINED_VARIABLE` | Default |

**Symbolization Methods:**

```cpp
// Symbolize memory to variable
SharedSymbolicVariable symbolizeMemory(
    const MemoryAccess& mem, 
    const std::string& symVarAlias = ""
)

// Symbolize register to variable  
SharedSymbolicVariable symbolizeRegister(
    const Register& reg,
    const std::string& symVarAlias = ""
)

// Convert expression to variable
SharedSymbolicVariable symbolizeExpression(
    triton::usize exprId, 
    triton::uint32 symVarSize,
    const std::string& symVarAlias = ""
)
```

Sources: [src/libtriton/engines/symbolic/symbolicEngine.cpp:662-673](), [src/libtriton/engines/symbolic/symbolicEngine.cpp:583-629](), [src/libtriton/engines/symbolic/symbolicEngine.cpp:632-659](), [src/libtriton/engines/symbolic/symbolicEngine.cpp:559-571]()

## Memory Models

The Symbolic Execution System supports two approaches to modeling symbolic memory, selected via configuration modes.

### Diagram: Memory Model Selection

```mermaid
flowchart TB
    MemAccess["triton::arch::MemoryAccess"]
    
    subgraph "Mode Check"
        isArrayMode["isArrayMode()?<br/>(checks MEMORY_ARRAY mode)"]
    end
    
    MemAccess --> isArrayMode
    
    subgraph "Bitvector Model (Default)"
        memoryBitvector["memoryBitvector<br/>unordered_map<uint64, SharedSymbolicExpression>"]
        alignedBitvectorMemory["alignedBitvectorMemory (optimization)<br/>map<pair<addr,size>, SharedSymbolicExpression>"]
        
        memoryBitvector -."|ALIGNED_MEMORY mode|".-> alignedBitvectorMemory
    end
    
    subgraph "Array Model"
        memoryArray["memoryArray<br/>SharedSymbolicExpression of ARRAY_NODE"]
        storeNode["AstContext::store(array, index, value)"]
        selectNode["AstContext::select(array, index)"]
        
        memoryArray --> storeNode
        memoryArray --> selectNode
    end
    
    isArrayMode -->|"false"| memoryBitvector
    isArrayMode -->|"true"| memoryArray
```

### Bitvector Memory Model

**Data Structure:** `memoryBitvector` (`std::unordered_map<triton::uint64, SharedSymbolicExpression>`)

- Maps each byte address to a symbolic expression
- Default model, efficient for sparse memory access
- Optional aligned memory optimization via `alignedBitvectorMemory`

**Key Methods:**

```cpp
// Add bitvector memory expression
void addBitvectorMemory(triton::uint64 mem, const SharedSymbolicExpression& expr)

// Get aligned memory (optimization)
const SharedSymbolicExpression& getAlignedMemory(triton::uint64 address, triton::uint32 size)

// Check if aligned
bool isAlignedMemory(triton::uint64 address, triton::uint32 size)
```

### Array Memory Model

**Data Structure:** `memoryArray` (`SharedSymbolicExpression` of type `ARRAY_NODE`)

- Represents entire address space as single SMT array: `(Array (_ BitVec indexSize) (_ BitVec 8))`
- Enabled via `triton::modes::MEMORY_ARRAY` mode
- More efficient for symbolic memory scanning operations
- Uses SMT-LIB `store` and `select` operations

**Key Methods:**

```cpp
// Get or initialize memory array
SharedSymbolicExpression getMemoryArray(void)

// Memory stored as:
// (store (store array addr1 val1) addr2 val2)
```

**Comparison:**

| Feature | Bitvector Model | Array Model |
|---------|-----------------|-------------|
| Data Structure | `unordered_map<uint64, SharedSymbolicExpression>` | Single `SharedSymbolicExpression` (ARRAY_NODE) |
| Memory Usage | Scales with accessed addresses | Fixed overhead plus array operations |
| Best For | Targeted memory operations | Symbolic address computations |
| Performance | Fast direct lookups | Efficient for SMT solver reasoning |
| Mode Flag | Default | `triton::modes::MEMORY_ARRAY` |

Sources: [src/libtriton/engines/symbolic/symbolicEngine.cpp:138-150](), [src/libtriton/engines/symbolic/symbolicEngine.cpp:383-389](), [src/libtriton/engines/symbolic/symbolicEngine.cpp:162-222](), [src/libtriton/engines/symbolic/symbolicEngine.cpp:859-952]()

## Path Constraint Management

The Symbolic Execution System tracks the conditions (branch decisions) taken during execution through the `PathManager` base class. These constraints form the path predicate that characterizes the current execution path.

### Diagram: Path Constraint Workflow

```mermaid
flowchart TD
    subgraph "Instruction Semantics"
        BranchInst["Branch Instruction<br/>(jz, jne, cbnz, etc.)"]
        CondExpr["Condition Expression<br/>(AST Node)"]
        
        BranchInst --> CondExpr
    end
    
    subgraph "PathManager Operations"
        pushPath["pushPathConstraint(astNode, comment)"]
        popPath["popPathConstraint()"]
        getConstraints["getPathConstraints()"]
        getPredicate["getPathPredicate()"]
        
        CondExpr --> pushPath
    end
    
    subgraph "Path Constraint Storage"
        pathConstraints["vector<PathConstraint>"]
        PathConstraint["PathConstraint<br/>{branches, srcAddr, dstAddr, pc}"]
        
        pushPath --> pathConstraints
        pathConstraints --> PathConstraint
    end
    
    subgraph "Solver Integration"
        getModel["SolverEngine::getModel()"]
        pathPredicate["Logical AND of all constraints"]
        
        getPredicate --> pathPredicate
        pathPredicate --> getModel
    end
```

**Key Methods:**

```cpp
// Add constraint to current path
void pushPathConstraint(const SharedAbstractNode& node, const std::string& comment = "")

// Remove last constraint
void popPathConstraint(void)

// Get all constraints as vector
std::vector<PathConstraint> getPathConstraints(void) const

// Get logical conjunction of all constraints
SharedAbstractNode getPathPredicate(void) const

// Get predicate size
triton::usize getPathPredicateSize(void) const
```

**PathConstraint Structure:**

Each `PathConstraint` contains:
- `branches`: Vector of branch AST nodes (conditions taken)
- `srcAddr`: Source address of the branch
- `dstAddr`: Destination address taken
- `pc`: Program counter value
- `comment`: Optional description

Sources: [src/libtriton/includes/triton/pathManager.hpp:1-100](), [src/libtriton/engines/symbolic/pathManager.cpp:1-200]()

## Concretization and State Management

The Symbolic Execution System allows selective concretization, removing symbolic bindings while preserving concrete values.

### Diagram: Concretization Operations

```mermaid
flowchart LR
    subgraph "Concretization Operations"
        concretizeReg["concretizeRegister(Register)"]
        concretizeMem["concretizeMemory(MemoryAccess)"]
        concretizeAllReg["concretizeAllRegister()"]
        concretizeAllMem["concretizeAllMemory()"]
    end
    
    subgraph "State Structures"
        symbolicReg["symbolicReg[parentId]"]
        memoryBitvector["memoryBitvector[addr]"]
        alignedBitMem["alignedBitvectorMemory"]
        memArray["memoryArray"]
    end
    
    concretizeReg -->|"set to nullptr"| symbolicReg
    concretizeMem -->|"erase addr"| memoryBitvector
    concretizeMem -->|"erase aligned"| alignedBitMem
    concretizeMem -->|"update concrete"| memArray
    concretizeAllReg -->|"clear all"| symbolicReg
    concretizeAllMem -->|"clear all"| memoryBitvector
    concretizeAllMem -->|"clear all"| alignedBitMem
    concretizeAllMem -->|"set to nullptr"| memArray
```

**Concretization Methods:**

```cpp
// Remove symbolic binding from register
void concretizeRegister(const Register& reg)

// Remove symbolic binding from memory
void concretizeMemory(const MemoryAccess& mem, bool array = true)
void concretizeMemory(triton::uint64 addr, bool array = true)

// Remove all symbolic bindings
void concretizeAllRegister(void)
void concretizeAllMemory(void)
```

**Query Methods:**

```cpp
// Check if memory/register is symbolized
bool isMemorySymbolized(const MemoryAccess& mem) const
bool isRegisterSymbolized(const Register& reg) const

// Get concrete values from symbolic state
triton::uint512 getSymbolicMemoryValue(const MemoryAccess& mem)
triton::uint512 getSymbolicRegisterValue(const Register& reg)
```

Sources: [src/libtriton/engines/symbolic/symbolicEngine.cpp:101-158](), [src/libtriton/engines/symbolic/symbolicEngine.cpp:334-363](), [src/libtriton/includes/triton/symbolicEngine.hpp:232-258]()

## Python API Usage

The Symbolic Execution System is exposed through the `TritonContext` Python API, providing methods to control symbolic state and analysis.

### Diagram: Python API to C++ Mapping

```mermaid
flowchart LR
    subgraph "Python API (pyTritonContext.cpp)"
        py_symbolizeMemory["symbolizeMemory(mem, alias)"]
        py_symbolizeRegister["symbolizeRegister(reg, alias)"]
        py_getSymbolicExpression["getSymbolicExpression(id)"]
        py_newSymbolicExpression["newSymbolicExpression(node)"]
        py_concretizeMemory["concretizeMemory(mem)"]
        py_getPathConstraints["getPathConstraints()"]
        py_pushPathConstraint["pushPathConstraint(node)"]
    end
    
    subgraph "C++ Implementation"
        cpp_symbolizeMemory["SymbolicEngine::symbolizeMemory()"]
        cpp_symbolizeRegister["SymbolicEngine::symbolizeRegister()"]
        cpp_getSymbolicExpression["SymbolicEngine::getSymbolicExpression()"]
        cpp_newSymbolicExpression["SymbolicEngine::newSymbolicExpression()"]
        cpp_concretizeMemory["SymbolicEngine::concretizeMemory()"]
        cpp_getPathConstraints["PathManager::getPathConstraints()"]
        cpp_pushPathConstraint["PathManager::pushPathConstraint()"]
    end
    
    py_symbolizeMemory --> cpp_symbolizeMemory
    py_symbolizeRegister --> cpp_symbolizeRegister
    py_getSymbolicExpression --> cpp_getSymbolicExpression
    py_newSymbolicExpression --> cpp_newSymbolicExpression
    py_concretizeMemory --> cpp_concretizeMemory
    py_getPathConstraints --> cpp_getPathConstraints
    py_pushPathConstraint --> cpp_pushPathConstraint
```

**Example Workflow (Python):**

```python
from triton import TritonContext, ARCH, MemoryAccess

ctx = TritonContext(ARCH.X86_64)

# 1. Symbolize input
mem = MemoryAccess(0x1000, 4)
symvar = ctx.symbolizeMemory(mem, "user_input")

# 2. Process instruction
inst = Instruction(b"\x8b\x04\x25\x00\x10\x00\x00")  # mov eax, [0x1000]
ctx.processing(inst)

# 3. Get symbolic expression for RAX
rax_expr = ctx.getSymbolicRegister(ctx.registers.rax)
print(rax_expr.getAst())  # Prints: ref!0 or variable depending on simplification

# 4. Check path constraints
constraints = ctx.getPathConstraints()

# 5. Concretize when done
ctx.concretizeMemory(mem)
```

**Key Python Methods:**

| Python Method | Returns | Purpose |
|---------------|---------|---------|
| `symbolizeMemory(mem, alias)` | `SymbolicVariable` | Convert memory to symbolic variable |
| `symbolizeRegister(reg, alias)` | `SymbolicVariable` | Convert register to symbolic variable |
| `getSymbolicMemory(addr)` | `SymbolicExpression` | Get expression at address |
| `getSymbolicRegister(reg)` | `SymbolicExpression` | Get expression for register |
| `newSymbolicExpression(node, comment)` | `SymbolicExpression` | Create new expression |
| `getSymbolicExpressions()` | `dict` | Get all expressions |
| `sliceExpressions(expr)` | `dict` | Get expression dependencies |

Sources: [src/libtriton/bindings/python/objects/pyTritonContext.cpp:386-459](), [src/libtriton/bindings/python/objects/pyTritonContext.cpp:186-231]()

## Memory Models: Bitvector vs Array

The Symbolic Execution Engine supports two memory models with different tradeoffs:

| Feature | Bitvector Model | Array Model |
|---------|-----------------|-------------|
| Representation | Map of address → expression | Symbolic array in SMT-LIB array theory |
| Performance | Better for targeted memory accesses | Better for memory scanning |
| Memory Usage | Lower for sparse access | Higher but consistent |
| Enabled Via | Default mode | `MODE.MEMORY_ARRAY` |
| Implementation | `memoryBitvector` map | `memoryArray` symbolic expression |

The choice of memory model depends on the type of analysis being performed.

Sources: [src/libtriton/engines/symbolic/symbolicEngine.cpp:142-148](), [src/libtriton/engines/symbolic/symbolicEngine.cpp:383-389]()

## Performance Optimizations

The Symbolic Execution Engine includes several optimizations:

1. **Aligned Memory Optimization**: Caches aligned memory accesses for faster lookup
2. **AST Optimizations**: Simplifies expressions to reduce complexity
3. **Expression Slicing**: Extracts only relevant parts of expressions
4. **Lazy Symbolization**: Only creates symbolic variables when needed

These optimizations help manage the complexity of symbolic execution, especially for large programs.

Sources: [src/libtriton/engines/symbolic/symbolicEngine.cpp:162-222](), [src/libtriton/engines/symbolic/symbolicEngine.cpp:394-408]()

## Use Cases

The Symbolic Execution Engine enables various analysis techniques:

1. **Vulnerability Discovery**: Finding inputs that trigger crashes or vulnerabilities
2. **Reverse Engineering**: Understanding how a binary works by tracking data flow
3. **Exploit Development**: Crafting specific inputs to reach program locations
4. **Protocol Analysis**: Discovering protocol formats through execution tracing
5. **CTF Challenges**: Solving complex reverse engineering puzzles

Examples of these use cases can be found in the examples directory of the Triton repository.

Sources: [src/examples/python/ctf-writeups/hackcon-2016-angry-reverser/solve.py:1-51](), [src/examples/python/ctf-writeups/google2016-unbreakable/solve.py:1-105]()

## Conclusion

The Symbolic Execution Engine is a powerful component of Triton that enables advanced program analysis through symbolic representation of program states. By converting concrete execution into symbolic form, it allows exploring multiple execution paths, solving constraints, and analyzing program behavior more deeply than traditional debugging techniques.

To use the engine effectively, users should understand its integration with the AST system, solver engine, and architecture-specific semantics.

---

# Page: SymbolicEngine

# SymbolicEngine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/libtriton/bindings/python/modules/tritonCallbacks.cpp](src/libtriton/bindings/python/modules/tritonCallbacks.cpp)
- [src/libtriton/bindings/python/objects/pyTritonContext.cpp](src/libtriton/bindings/python/objects/pyTritonContext.cpp)
- [src/libtriton/engines/symbolic/symbolicEngine.cpp](src/libtriton/engines/symbolic/symbolicEngine.cpp)
- [src/libtriton/includes/triton/pythonObjects.hpp](src/libtriton/includes/triton/pythonObjects.hpp)
- [src/libtriton/includes/triton/symbolicEngine.hpp](src/libtriton/includes/triton/symbolicEngine.hpp)

</details>



The SymbolicEngine is a fundamental component of the Triton framework responsible for creating and managing symbolic expressions and variables during dynamic binary analysis. It serves as the core symbolic execution engine, tracking the symbolic state of memory and registers, and facilitating the construction of abstract syntax trees (ASTs) for program expressions. For information about path constraints specifically, see [PathManager](#3.2), and for details on the AST system that represents symbolic formulas, see [AST System](#3.2).

## Overview

The SymbolicEngine enables the transformation of concrete program execution into symbolic representations, allowing Triton to reason about multiple execution paths from a single concrete execution. This capability is essential for various security applications including vulnerability discovery, reverse engineering, and malware analysis.

```mermaid
flowchart TD
    subgraph "SymbolicEngine Core Components"
        SymExpr["Symbolic Expressions"]
        SymVar["Symbolic Variables"]
        MemModel["Memory Models"]
        RegState["Register State"]
        AST["AST Generation"]
    end

    subgraph "External Components"
        Architecture["Architecture Interface"]
        AstContext["AST Context"]
        Modes["Execution Modes"]
        Callbacks["Callbacks"]
    end

    SymbolicEngine --> SymExpr
    SymbolicEngine --> SymVar
    SymbolicEngine --> MemModel
    SymbolicEngine --> RegState
    SymbolicEngine --> AST

    SymbolicEngine -.-> Architecture
    SymbolicEngine -.-> AstContext
    SymbolicEngine -.-> Modes
    SymbolicEngine -.-> Callbacks

    MemModel --> Bitvector["Bitvector Memory"]
    MemModel --> ArrayMemory["Array Memory"]
```

Sources: [src/libtriton/includes/triton/symbolicEngine.hpp:58-312](), [src/libtriton/engines/symbolic/symbolicEngine.cpp:23-46]()

## Architecture and Key Components

The SymbolicEngine sits at the core of Triton's symbolic execution capabilities, managing both concrete and symbolic states of the program being analyzed.

### Class Hierarchy

The SymbolicEngine inherits from two base classes:
- **SymbolicSimplification**: Provides simplification capabilities for symbolic expressions
- **PathManager**: Handles path constraints during symbolic execution

```mermaid
classDiagram
    class SymbolicSimplification {
        +simplify(node) SharedAbstractNode
    }
    
    class PathManager {
        +pushPathConstraint(node, comment)
        +popPathConstraint()
        +getPathConstraints() vector
        +getPathPredicate() SharedAbstractNode
    }
    
    class SymbolicEngine {
        -uniqueSymExprId: usize
        -uniqueSymVarId: usize
        -symbolicVariables: unordered_map
        -symbolicExpressions: unordered_map
        -symbolicReg: vector
        -memoryBitvector: unordered_map
        -memoryArray: SharedSymbolicExpression
        +newSymbolicExpression()
        +newSymbolicVariable()
        +getSymbolicExpression()
        +getSymbolicVariable()
        +getOperandAst()
        +createSymbolicExpression()
        +symbolizeMemory()
        +symbolizeRegister()
        +concretizeMemory()
        +concretizeRegister()
    }
    
    SymbolicSimplification <|-- SymbolicEngine
    PathManager <|-- SymbolicEngine
```

Sources: [src/libtriton/includes/triton/symbolicEngine.hpp:60-63](), [src/libtriton/engines/symbolic/symbolicEngine.cpp:23-30]()

### Core Data Structures

The SymbolicEngine maintains several critical data structures for tracking symbolic state:

| Data Structure | Type | Purpose |
|----------------|------|---------|
| `symbolicVariables` | `unordered_map<usize, WeakSymbolicVariable>` | Maps IDs to symbolic variables |
| `symbolicExpressions` | `unordered_map<usize, WeakSymbolicExpression>` | Maps IDs to symbolic expressions |
| `alignedBitvectorMemory` | `map<pair<uint64, uint32>, SharedSymbolicExpression>` | Optimized memory storage for aligned accesses |
| `symbolicReg` | `vector<SharedSymbolicExpression>` | Array of symbolic expressions for registers |
| `memoryBitvector` | `unordered_map<uint64, SharedSymbolicExpression>` | Maps addresses to symbolic expressions |
| `memoryArray` | `SharedSymbolicExpression` | Array memory model representation |

Sources: [src/libtriton/includes/triton/symbolicEngine.hpp:73-90]()

### Dependencies

The SymbolicEngine interacts with several other components:

```mermaid
flowchart LR
    subgraph "SymbolicEngine"
        SymExpr["Expression Management"]
        SymVar["Variable Management"]
        AST["AST Creation"]
        Mem["Memory Handling"]
        Reg["Register Handling"]
    end
    
    subgraph "External Dependencies"
        AstCtxt["AstContext"]
        Arch["Architecture"]
        CallBacksAPI["Callbacks API"]
        ModesAPI["Modes API"] 
    end
    
    SymbolicEngine --- AstCtxt
    SymbolicEngine --- Arch
    SymbolicEngine --- CallBacksAPI
    SymbolicEngine --- ModesAPI
    
    AST --> AstCtxt
    Mem --> Arch
    Reg --> Arch
```

Sources: [src/libtriton/includes/triton/symbolicEngine.hpp:93-103](), [src/libtriton/engines/symbolic/symbolicEngine.cpp:23-41]()

## Symbolic Expressions and Variables

Symbolic expressions and variables are the foundational abstractions in the SymbolicEngine.

### Symbolic Expressions

Symbolic expressions represent operations or values and are categorized into different types:

| Expression Type | Description |
|-----------------|-------------|
| `MEMORY_EXPRESSION` | Represents memory contents |
| `REGISTER_EXPRESSION` | Represents register contents |
| `VOLATILE_EXPRESSION` | Temporary expression that isn't tied to a specific memory or register |

Each symbolic expression has:
- A unique ID
- An AST node representing its value
- A type (memory, register, or volatile)
- An optional comment
- Origin information (for memory or register expressions)

```mermaid
flowchart LR
    subgraph "Symbolic Expression Creation"
        Create["newSymbolicExpression()"]
        Simplify["simplify()"]
        Save["Store in symbolicExpressions"]
    end
    
    Create --> Simplify
    Simplify --> Save
    
    subgraph "Expression Types"
        MemExpr["Memory Expression"]
        RegExpr["Register Expression"]
        VolExpr["Volatile Expression"]
    end
    
    Save --> MemExpr
    Save --> RegExpr
    Save --> VolExpr
```

Sources: [src/libtriton/engines/symbolic/symbolicEngine.cpp:393-425]()

### Symbolic Variables

Symbolic variables represent inputs or unknown values. They have:
- A unique ID
- A name and optional alias
- A size (in bits)
- A type (memory, register, or undefined)
- An origin (memory address or register ID)

```mermaid
flowchart LR
    subgraph "Symbolic Variable Creation"
        GetId["getUniqueSymVarId()"]
        Create["newSymbolicVariable()"]
        Store["Store in symbolicVariables"]
    end
    
    GetId --> Create
    Create --> Store
    
    subgraph "Variable Types"
        MemVar["Memory Variable"]
        RegVar["Register Variable"]
        UndefinedVar["Undefined Variable"]
    end
    
    Store --> MemVar
    Store --> RegVar
    Store --> UndefinedVar
```

Sources: [src/libtriton/engines/symbolic/symbolicEngine.cpp:663-673]()

## Memory Models

The SymbolicEngine supports two memory modeling approaches:

### Bitvector Memory Model

The default representation that maps each memory address to a separate symbolic expression. This model is more precise and efficient for small, discrete memory accesses.

### Array Memory Model

A unified representation that models memory as an array. This model is enabled with the `MEMORY_ARRAY` mode and is more efficient for large contiguous memory accesses.

```mermaid
flowchart TB
    subgraph "Memory Models"
        direction TB
        
        subgraph "Bitvector Model"
            direction LR
            Addr1["Address 1"] --> SymExpr1["SymExpr 1"]
            Addr2["Address 2"] --> SymExpr2["SymExpr 2"]
            AddrN["Address N"] --> SymExprN["SymExpr N"]
        end
        
        subgraph "Array Model"
            direction LR
            Store["store(array, index, value)"]
            MemArray["memoryArray"] --- Store
            Index1["index 1"] --> Store
            Index2["index 2"] --> Store
            IndexN["index N"] --> Store
        end
    end
```

Sources: [src/libtriton/engines/symbolic/symbolicEngine.cpp:138-158](), [src/libtriton/engines/symbolic/symbolicEngine.cpp:383-389](), [src/libtriton/engines/symbolic/symbolicEngine.cpp:614-626]()

## Key Operations

### Symbolization

Symbolization converts concrete values into symbolic variables for memory or registers:

```mermaid
flowchart TD
    subgraph "Symbolization Process"
        direction TB
        
        subgraph "Memory Symbolization"
            SymMemAddr["symbolizeMemory(addr, size)"]
            SymMemSingle["symbolizeMemory(mem, alias)"]
            CreateMemVar["Create Symbolic Variable"]
            AssignMemVar["Assign to Memory Cells"]
        end
        
        subgraph "Register Symbolization"
            SymReg["symbolizeRegister(reg, alias)"]
            CreateRegVar["Create Symbolic Variable"]
            AssignRegVar["Assign to Register"]
        end
        
        SymMemAddr --> SymMemSingle
        SymMemSingle --> CreateMemVar
        CreateMemVar --> AssignMemVar
        
        SymReg --> CreateRegVar
        CreateRegVar --> AssignRegVar
    end
```

Sources: [src/libtriton/engines/symbolic/symbolicEngine.cpp:575-629](), [src/libtriton/engines/symbolic/symbolicEngine.cpp:632-659]()

### Concretization

Concretization replaces symbolic values with concrete values:

```mermaid
flowchart TD
    subgraph "Concretization Process"
        direction TB
        
        subgraph "Memory Concretization"
            ConcMemAll["concretizeAllMemory()"]
            ConcMemArea["concretizeMemory(mem)"]
            ConcMemAddr["concretizeMemory(addr)"]
            ClearMemExpr["Clear Expressions"]
        end
        
        subgraph "Register Concretization"
            ConcRegAll["concretizeAllRegister()"]
            ConcReg["concretizeRegister(reg)"]
            ClearRegExpr["Clear Expression"]
        end
        
        ConcMemAll --> ClearMemExpr
        ConcMemArea --> ConcMemAddr
        ConcMemAddr --> ClearMemExpr
        
        ConcRegAll --> ClearRegExpr
        ConcReg --> ClearRegExpr
    end
```

Sources: [src/libtriton/engines/symbolic/symbolicEngine.cpp:101-115](), [src/libtriton/engines/symbolic/symbolicEngine.cpp:122-150]()

### AST Generation

The SymbolicEngine provides methods to create AST representations for various operands:

```mermaid
flowchart TD
    subgraph "AST Generation"
        direction TB
        
        GetOp["getOperandAst(op)"]
        
        GetImm["getImmediateAst(imm)"]
        GetMem["getMemoryAst(mem)"]
        GetReg["getRegisterAst(reg)"]
        
        GetOp --> GetImm
        GetOp --> GetMem
        GetOp --> GetReg
        
        GetReg --> ParentReg["Handle Parent Register"]
        GetMem --> MemModel["Use Memory Model"]
        GetImm --> ImmValue["Create Value Node"]
    end
```

Sources: [src/libtriton/engines/symbolic/symbolicEngine.cpp:677-697](), [src/libtriton/engines/symbolic/symbolicEngine.cpp:837-855](), [src/libtriton/engines/symbolic/symbolicEngine.cpp:858-948](), [src/libtriton/engines/symbolic/symbolicEngine.cpp:951-1063]()

## Integration with Instruction Processing

The SymbolicEngine processes instructions by creating symbolic expressions for their operations and their effects on registers and memory:

```mermaid
sequenceDiagram
    participant Inst as Instruction
    participant SymEng as SymbolicEngine
    participant AST as AstContext
    
    Inst->>SymEng: createSymbolicExpression(node, dst, comment)
    alt Memory Destination
        SymEng->>SymEng: createSymbolicMemoryExpression()
        SymEng->>AST: Create AST
        SymEng->>SymEng: Assign to Memory
    else Register Destination
        SymEng->>SymEng: createSymbolicRegisterExpression()
        SymEng->>AST: Create AST
        SymEng->>SymEng: Assign to Register
    else Volatile Expression
        SymEng->>SymEng: createSymbolicVolatileExpression()
        SymEng->>AST: Create AST
    end
    SymEng->>Inst: Link Expression to Instruction
    SymEng-->>Inst: Return Expression
```

Sources: [src/libtriton/engines/symbolic/symbolicEngine.cpp:1066-1154]()

## Slicing and Optimizations

The SymbolicEngine includes optimizations and utilities for working with symbolic expressions:

### Expression Slicing

The `sliceExpressions` method extracts all expressions that a given expression depends on:

```mermaid
flowchart LR
    subgraph "Expression Slicing"
        Expr["Target Expression"]
        Extract["Extract Child References"]
        Collect["Collect All Dependencies"]
        Result["Dependency Map"]
        
        Expr --> Extract
        Extract --> Collect
        Collect --> Result
    end
```

Sources: [src/libtriton/engines/symbolic/symbolicEngine.cpp:487-506]()

### Aligned Memory Optimization

The engine tracks aligned memory accesses for optimization:

```mermaid
flowchart TD
    subgraph "Aligned Memory Management"
        AddAligned["addAlignedMemory(addr, size, expr)"]
        CheckAligned["isAlignedMemory(addr, size)"]
        GetAligned["getAlignedMemory(addr, size)"]
        RemoveAligned["removeAlignedMemory(addr, size)"]
        
        AddAligned --> CheckAligned
        CheckAligned --> GetAligned
        AddAligned --> RemoveAligned
    end
```

Sources: [src/libtriton/engines/symbolic/symbolicEngine.cpp:162-222]()

## Usage Example

The SymbolicEngine is typically accessed through the TritonContext API. Here's how it fits into the typical workflow:

```mermaid
flowchart TB
    subgraph "Typical Workflow"
        Init["Initialize TritonContext"]
        SetArch["Set Architecture"]
        ProcessInst["Process Instruction"]
        SymbolizeInput["Symbolize Inputs"]
        BuildConstraint["Build Path Constraint"]
        Solve["Solve Constraint"]
        
        Init --> SetArch
        SetArch --> ProcessInst
        ProcessInst --> SymbolizeInput
        SymbolizeInput --> BuildConstraint
        BuildConstraint --> Solve
    end
    
    subgraph "SymbolicEngine Involvement"
        CreateExpr["Create Symbolic Expressions"]
        SymVar["Manage Symbolic Variables"]
        BuildAST["Build AST Representations"]
        
        ProcessInst --> CreateExpr
        SymbolizeInput --> SymVar
        BuildConstraint --> BuildAST
    end
```

Sources: [src/libtriton/bindings/python/objects/pyTritonContext.cpp:18-456]()

## Conclusion

The SymbolicEngine is a central component of Triton's symbolic execution capabilities. It manages symbolic expressions and variables, maintains the symbolic state of memory and registers, and provides the foundation for constructing symbolic formulas. Working in conjunction with the AstContext and SolverEngine, it enables powerful binary analysis through symbolic execution.

---

# Page: AST System

# AST System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/libtriton/ast/ast.cpp](src/libtriton/ast/ast.cpp)
- [src/libtriton/ast/astContext.cpp](src/libtriton/ast/astContext.cpp)
- [src/libtriton/ast/representations/astPythonRepresentation.cpp](src/libtriton/ast/representations/astPythonRepresentation.cpp)
- [src/libtriton/ast/representations/astSmtRepresentation.cpp](src/libtriton/ast/representations/astSmtRepresentation.cpp)
- [src/libtriton/bindings/python/namespaces/initAstNodeNamespace.cpp](src/libtriton/bindings/python/namespaces/initAstNodeNamespace.cpp)
- [src/libtriton/bindings/python/objects/pyAstContext.cpp](src/libtriton/bindings/python/objects/pyAstContext.cpp)
- [src/libtriton/includes/triton/ast.hpp](src/libtriton/includes/triton/ast.hpp)
- [src/libtriton/includes/triton/astContext.hpp](src/libtriton/includes/triton/astContext.hpp)
- [src/libtriton/includes/triton/astEnums.hpp](src/libtriton/includes/triton/astEnums.hpp)
- [src/libtriton/includes/triton/astPythonRepresentation.hpp](src/libtriton/includes/triton/astPythonRepresentation.hpp)
- [src/libtriton/includes/triton/astSmtRepresentation.hpp](src/libtriton/includes/triton/astSmtRepresentation.hpp)

</details>



The Abstract Syntax Tree (AST) system in Triton provides a flexible framework for representing symbolic expressions and formulas. It forms a core component of the symbolic execution engine (see [Symbolic Execution Engine](#3)), enabling the representation and manipulation of expressions that model the semantics of binary code.

## Overview

The AST system serves several key purposes:

1. **Expression Representation**: Provides a tree-based structure to represent complex mathematical and logical expressions
2. **Symbolic Computation**: Enables symbolic evaluation and reasoning about program state
3. **SMT Integration**: Allows expressions to be converted to SMT formulas for constraint solving
4. **Multiple Representation Formats**: Supports different output formats (SMT2-LIB and Python)

Sources: [src/libtriton/includes/triton/ast.hpp:47-53](), [src/libtriton/ast/ast.cpp:25-28]()

## Architecture

The AST system is built around a core set of components that work together to create, manage, and process abstract syntax trees.

```mermaid
classDiagram
    direction TB
    class AstContext {
        +bv(value, size)
        +bvadd(expr1, expr2)
        +bvand(expr1, expr2)
        +extract(high, low, expr)
        +concat(exprs)
        +ite(ifExpr, thenExpr, elseExpr)
        +variable(symbolicVariable)
        +collect(node)
        +garbage()
        ... (many other node creators)
    }
    
    class AbstractNode {
        -type: ast_e
        -children: vector~SharedAbstractNode~
        -parents: map
        -size: uint32
        -eval: uint512
        -hash: uint512
        -symbolized: bool
        -logical: bool
        +evaluate(): uint512
        +getHash(): uint512
        +getBitvectorSize(): uint32
        +isSymbolized(): bool
        +getChildren()
        +getParents()
        +init()
    }
    
    class "AstRepresentation" {
        <<interface>>
        +print(stream, node)
    }
    
    class "AstSmtRepresentation" {
        +print(stream, BvaddNode)
        +print(stream, BvandNode)
        ... (for each node type)
    }
    
    class "AstPythonRepresentation" {
        +print(stream, BvaddNode)
        +print(stream, BvandNode)
        ... (for each node type)
    }
    
    AstContext --o AbstractNode: "creates & manages"
    AstContext --o "AstRepresentation": "uses"
    "AstRepresentation" <|-- "AstSmtRepresentation"
    "AstRepresentation" <|-- "AstPythonRepresentation"
    
    AbstractNode <|-- "Node Types"
    
    class "Node Types" {
        BvNode
        BvaddNode
        BvandNode
        ConcatNode
        ExtractNode
        ... (80+ node types)
    }
```

Sources: [src/libtriton/includes/triton/astContext.hpp:52-367](), [src/libtriton/includes/triton/ast.hpp:67-110]()

## AST Context

The `AstContext` class is the main entry point for creating and managing AST nodes. It acts as a factory for different types of AST nodes and provides memory management for the nodes it creates.

### Key Responsibilities

1. **Node Creation**: Provides methods to construct all types of AST nodes
2. **Memory Management**: Tracks created nodes to handle garbage collection
3. **Optimization**: Applies simplification rules when possible
4. **Representation Selection**: Manages how nodes are displayed (SMT vs Python)

### Example Node Creation Methods

| Method | Description | Result in SMT2-LIB | Result in Python |
|--------|-------------|-------------------|-----------------|
| `bv(value, size)` | Creates a bit vector constant | `(_ bv<value> <size>)` | `0x<value>` |
| `bvadd(expr1, expr2)` | Adds two expressions | `(bvadd expr1 expr2)` | `((expr1 + expr2) & mask)` |
| `bvand(expr1, expr2)` | Bitwise AND | `(bvand expr1 expr2)` | `(expr1 & expr2)` |
| `extract(high, low, expr)` | Extracts bits | `((_ extract <high> <low>) expr)` | `((expr >> low) & mask)` |
| `concat(expr1, expr2)` | Concatenates bit vectors | `(concat expr1 expr2)` | `((expr1 << size2) \| expr2)` |
| `variable(symVar)` | Creates a variable reference | `SymVar_<id>` | `SymVar_<id>` |

Sources: [src/libtriton/includes/triton/astContext.hpp:89-350](), [src/libtriton/ast/astContext.cpp:73-105]()

## AST Nodes

The AST system contains over 80 different node types, each representing a specific operation or value. All nodes inherit from the base `AbstractNode` class.

### Node Hierarchy

```mermaid
classDiagram
    direction TB
    AbstractNode <|-- "Terminal Nodes"
    AbstractNode <|-- "Binary Operation Nodes"
    AbstractNode <|-- "Unary Operation Nodes"
    AbstractNode <|-- "Special Operation Nodes"
    AbstractNode <|-- "Array Operation Nodes"
    
    class "Terminal Nodes" {
        BvNode
        VariableNode
        ReferenceNode
        StringNode
        IntegerNode
    }
    
    class "Binary Operation Nodes" {
        BvaddNode
        BvandNode
        BvorNode
        BvxorNode
        BvmulNode
        ... (many more)
    }
    
    class "Unary Operation Nodes" {
        BvnotNode
        BvnegNode
        SxNode
        ZxNode
        ... (more)
    }
    
    class "Special Operation Nodes" {
        ConcatNode
        ExtractNode
        IteNode
        ForallNode
    }
    
    class "Array Operation Nodes" {
        ArrayNode
        SelectNode
        StoreNode
    }
```

Sources: [src/libtriton/includes/triton/ast.hpp:192-785](), [src/libtriton/includes/triton/astEnums.hpp:29-87]()

### Node Categories

| Category | Examples | Purpose |
|----------|----------|---------|
| Terminal Nodes | `BvNode`, `VariableNode` | Represent constants, variables, and references |
| Arithmetic Operations | `BvaddNode`, `BvsubNode` | Perform math operations on expressions |
| Bitwise Operations | `BvandNode`, `BvorNode` | Perform bitwise operations |
| Comparisons | `BvultNode`, `EqualNode` | Compare expressions |
| Logical Operations | `LandNode`, `LorNode` | Perform logical operations |
| Memory Operations | `ArrayNode`, `SelectNode` | Model memory arrays and accesses |
| Special Operations | `ConcatNode`, `ExtractNode` | Manipulate bit vectors |

Sources: [src/libtriton/includes/triton/astEnums.hpp:29-87]()

### Node Properties

Each AST node has several important properties:

1. **Type**: Identifies the kind of operation (e.g., `BVADD_NODE`, `BV_NODE`)
2. **Children**: Points to the operands of the operation
3. **Size**: Bit width of the result
4. **Evaluation**: Concrete value of the expression (if it can be computed)
5. **Hash**: Unique identifier calculated from the node type and children
6. **Symbolized Flag**: Indicates if the expression contains symbolic variables

Sources: [src/libtriton/includes/triton/ast.hpp:68-106]()

## Node Creation and Evaluation

Nodes in the AST system are created through the `AstContext` and can be evaluated when needed.

### Creating AST Expressions

```mermaid
flowchart TB
    Start["Start"] --> Context["Get AstContext"]
    Context --> Variables["Create symbolic variables"]
    Variables --> Expression["Build expression using\nast methods (bvadd, bvand, etc.)"]
    Expression --> Uses["Use expression for:\n- Symbolic expressions\n- Path constraints\n- Evaluations\n- SMT conversion"]
    
    subgraph "Example"
        ex1["// Get context\nAstContext& ast = ctx.getAstContext()"]
        --> ex2["// Create variables\nSymbolicVariable x = ctx.newSymbolicVariable(32)\nAstNode v = ast.variable(x)"]
        --> ex3["// Build expression\nAstNode expr = ast.bvadd(v, ast.bv(5, 32))"]
        --> ex4["// Evaluate if possible\ntriton::uint512 result = expr.evaluate()"]
    end
```

Sources: [src/libtriton/ast/astContext.cpp:100-135]()

### AST Evaluation Process

1. **Terminal Nodes**: Constants are evaluated directly; variables are evaluated using concrete values if available
2. **Operation Nodes**: Children are evaluated first, then the operation is applied
3. **Symbolized Nodes**: If a node contains variables without concrete values, full evaluation may not be possible

Sources: [src/libtriton/ast/ast.cpp:155-162]()

## AST Representation

The AST system provides multiple ways to represent expressions as text:

1. **SMT2-LIB Format**: Standard format for SMT solvers
2. **Python Format**: More readable format for Python users

### Representation Class Hierarchy

```mermaid
classDiagram
    direction TB
    AstRepresentationInterface <|-- AstSmtRepresentation
    AstRepresentationInterface <|-- AstPythonRepresentation
    
    class AstRepresentationInterface {
        <<interface>>
        +print(stream, node): ostream&
    }
    
    class AstSmtRepresentation {
        +print(stream, node): ostream&
        ... (one print method per node type)
    }
    
    class AstPythonRepresentation {
        +print(stream, node): ostream&
        ... (one print method per node type)
    }
```

Sources: [src/libtriton/includes/triton/astSmtRepresentation.hpp:42-284](), [src/libtriton/includes/triton/astPythonRepresentation.hpp:42-284]()

### Representation Examples

| Expression | SMT2-LIB Representation | Python Representation |
|------------|------------------------|----------------------|
| Add 1 and 2 | `(bvadd (_ bv1 8) (_ bv2 8))` | `((0x1 + 0x2) & 0xff)` |
| Bitwise AND | `(bvand x y)` | `(x & y)` |
| Extract bits | `((_ extract 7 4) x)` | `((x >> 4) & 0xf)` |
| If-Then-Else | `(ite cond then else)` | `(then if cond else else)` |

Sources: [src/libtriton/ast/representations/astSmtRepresentation.cpp:91-178](), [src/libtriton/ast/representations/astPythonRepresentation.cpp:91-178]()

## Integration with Symbolic Engine

The AST system is tightly integrated with Triton's Symbolic Engine. The relationship works as follows:

```mermaid
flowchart TB
    TritonContext --> SymbolicEngine
    TritonContext --> AstContext
    
    SymbolicEngine -->|"uses"| AstContext
    SymbolicEngine -->|"creates"| SymbolicExpression
    
    AstContext -->|"builds"| AstNodes
    
    SymbolicExpression -->|"contains"| AstNodes
    
    subgraph "When processing an instruction"
        Instruction[/"Instruction"/] -->|"disassembled by"| Architecture
        Architecture -->|"builds semantics using"| AstContext
        AstContext -->|"creates expression"| SymbolicEngine
        SymbolicEngine -->|"registers"| RegisterState["Register State ASTs"]
        SymbolicEngine -->|"memory"| MemoryState["Memory State ASTs"]
    end
```

Sources: [src/libtriton/includes/triton/symbolicEngine.hpp](), [src/libtriton/includes/triton/astContext.hpp:53-55]()

## Integration with Solver Engine

The AST expressions generated by Triton can be passed to SMT solvers to find inputs that satisfy specific constraints:

```mermaid
flowchart TB
    AstNode -->|"converted to"| SolverFormula["Solver Formula"]
    SolverFormula -->|"solved by"| SMTSolver["SMT Solver (Z3, Bitwuzla)"]
    SMTSolver -->|"produces"| Models["Models (Solutions)"]
    
    subgraph "Path Constraints"
        PathCond1["Branch Condition 1"]
        PathCond2["Branch Condition 2"]
        PathCond3["Branch Condition 3"]
    end
    
    PathCond1 & PathCond2 & PathCond3 -->|"combined into"| AstNode
```

Sources: [src/libtriton/includes/triton/solverEngine.hpp](), [src/libtriton/engines/solver/solverEngine.cpp]()

## Python Bindings

One of Triton's strengths is its Python API, which makes the AST system easily accessible to Python users.

### Python API Example

```python
# Get AST context
ctx = TritonContext()
ctx.setArchitecture(ARCH.X86_64)
astCtxt = ctx.getAstContext()

# Create symbolic variables
v1 = ctx.newSymbolicVariable(8)
v2 = ctx.newSymbolicVariable(8)
var1 = astCtxt.variable(v1)
var2 = astCtxt.variable(v2)

# Build an expression: (var1 + var2) & 0xff
expr = var1 + var2

# Create a constraint: var1 + var2 == 0x42
constraint = expr == 0x42

# Solve the constraint
model = ctx.getModel(constraint)
```

Sources: [src/libtriton/bindings/python/objects/pyAstContext.cpp:45-365]()

## Operator Overloading

The Python API supports operator overloading for AST nodes, making formula construction more intuitive:

| Python Operator | Equivalent AST Method | SMT2-Lib Format |
|-----------------|----------------------|-----------------|
| `a + b` | `astCtxt.bvadd(a, b)` | `(bvadd a b)` |
| `a - b` | `astCtxt.bvsub(a, b)` | `(bvsub a b)` |
| `a * b` | `astCtxt.bvmul(a, b)` | `(bvmul a b)` |
| `a & b` | `astCtxt.bvand(a, b)` | `(bvand a b)` |
| `a | b` | `astCtxt.bvor(a, b)` | `(bvor a b)` |
| `a ^ b` | `astCtxt.bvxor(a, b)` | `(bvxor a b)` |
| `~a` | `astCtxt.bvnot(a)` | `(bvnot a)` |
| `a == b` | `astCtxt.equal(a, b)` | `(= a b)` |
| `a < b` | `astCtxt.bvult(a, b)` | `(bvult a b)` |

Sources: [src/testers/unittests/test_ast_representation.py:145-165]()

## Memory Management

The AST system implements a form of garbage collection to manage memory efficiently:

1. **Node Sharing**: Identical nodes are shared to reduce memory usage
2. **Collection**: The `AstContext::collect()` method registers nodes for tracking
3. **Garbage Collection**: The `AstContext::garbage()` method removes unreferenced nodes

Sources: [src/libtriton/ast/astContext.cpp:46-70]()

## Optimization Features

The AST system includes several optimization features:

1. **Constant Folding**: Evaluates operations on constants during construction
2. **Expression Simplification**: Applies algebraic rules to simplify expressions
3. **AST Deduplication**: Ensures identical expressions share the same AST node

Sources: [src/libtriton/ast/astContext.cpp:110-135]()

## Conclusion

The AST System forms the backbone of Triton's symbolic computation capabilities, providing a comprehensive framework for representing, manipulating, and reasoning about expressions. It enables the symbolic execution engine to model program behavior symbolically and facilitates the conversion of path constraints into SMT formulas for solving.

---

# Page: AST Node Types

# AST Node Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/libtriton/ast/ast.cpp](src/libtriton/ast/ast.cpp)
- [src/libtriton/ast/astContext.cpp](src/libtriton/ast/astContext.cpp)
- [src/libtriton/ast/representations/astPythonRepresentation.cpp](src/libtriton/ast/representations/astPythonRepresentation.cpp)
- [src/libtriton/ast/representations/astSmtRepresentation.cpp](src/libtriton/ast/representations/astSmtRepresentation.cpp)
- [src/libtriton/bindings/python/namespaces/initAstNodeNamespace.cpp](src/libtriton/bindings/python/namespaces/initAstNodeNamespace.cpp)
- [src/libtriton/bindings/python/objects/pyAstContext.cpp](src/libtriton/bindings/python/objects/pyAstContext.cpp)
- [src/libtriton/includes/triton/ast.hpp](src/libtriton/includes/triton/ast.hpp)
- [src/libtriton/includes/triton/astContext.hpp](src/libtriton/includes/triton/astContext.hpp)
- [src/libtriton/includes/triton/astEnums.hpp](src/libtriton/includes/triton/astEnums.hpp)
- [src/libtriton/includes/triton/astPythonRepresentation.hpp](src/libtriton/includes/triton/astPythonRepresentation.hpp)
- [src/libtriton/includes/triton/astSmtRepresentation.hpp](src/libtriton/includes/triton/astSmtRepresentation.hpp)

</details>



This document describes the 50+ Abstract Syntax Tree (AST) node types available in Triton's AST system. These node types form the building blocks for representing instruction semantics, symbolic expressions, and constraints in a standardized tree structure.

For information about creating and managing AST nodes, see [AST Context and Optimizations](#3.2.2). For the overall symbolic execution system, see [Symbolic Execution System](#3).

---

## Node Type Overview

Triton provides specialized node classes for representing bitvector operations, logical operations, memory access, and symbolic references. Each node type corresponds to an operation in SMT-LIB2 theory or represents a structural element of the AST.

All node types inherit from the `AbstractNode` base class and are identified by the `triton::ast::ast_e` enumeration defined in [src/libtriton/includes/triton/astEnums.hpp:29-87](). Node types use prime number values for efficient hashing.

Sources: [src/libtriton/includes/triton/astEnums.hpp:29-87](), [src/libtriton/includes/triton/ast.hpp:68-189]()

---

## Node Class Hierarchy

```mermaid
graph TB
    AbstractNode["AbstractNode<br/>(Base Class)"]
    
    subgraph Concrete["Concrete Value Nodes"]
        BvNode["BvNode<br/>(_ bv&lt;value&gt; &lt;size&gt;)"]
        IntegerNode["IntegerNode<br/>(integer value)"]
        StringNode["StringNode<br/>(string value)"]
    end
    
    subgraph Arithmetic["Arithmetic Operation Nodes"]
        BvaddNode["BvaddNode<br/>(bvadd x y)"]
        BvsubNode["BvsubNode<br/>(bvsub x y)"]
        BvmulNode["BvmulNode<br/>(bvmul x y)"]
        BvnegNode["BvnegNode<br/>(bvneg x)"]
        BvsdivNode["BvsdivNode<br/>(bvsdiv x y)"]
        BvudivNode["BvudivNode<br/>(bvudiv x y)"]
    end
    
    subgraph Bitwise["Bitwise Operation Nodes"]
        BvandNode["BvandNode<br/>(bvand x y)"]
        BvorNode["BvorNode<br/>(bvor x y)"]
        BvxorNode["BvxorNode<br/>(bvxor x y)"]
        BvnotNode["BvnotNode<br/>(bvnot x)"]
        BvnandNode["BvnandNode<br/>(bvnand x y)"]
        BvnorNode["BvnorNode<br/>(bvnor x y)"]
    end
    
    subgraph Comparison["Comparison Nodes"]
        BvsltNode["BvsltNode<br/>(bvslt x y)"]
        BvultNode["BvultNode<br/>(bvult x y)"]
        EqualNode["EqualNode<br/>(= x y)"]
        DistinctNode["DistinctNode<br/>(distinct x y)"]
    end
    
    subgraph Logical["Logical Operation Nodes"]
        LandNode["LandNode<br/>(and x y)"]
        LorNode["LorNode<br/>(or x y)"]
        LnotNode["LnotNode<br/>(not x)"]
        IteNode["IteNode<br/>(ite if then else)"]
    end
    
    subgraph Memory["Memory/Array Nodes"]
        ArrayNode["ArrayNode<br/>(Array (_ BitVec n) (_ BitVec 8))"]
        SelectNode["SelectNode<br/>(select array index)"]
        StoreNode["StoreNode<br/>(store array index value)"]
    end
    
    subgraph Reference["Reference Nodes"]
        VariableNode["VariableNode<br/>(symbolic variable)"]
        ReferenceNode["ReferenceNode<br/>(ref!&lt;id&gt;)"]
    end
    
    subgraph Structural["Structural Nodes"]
        ConcatNode["ConcatNode<br/>(concat x y ...)"]
        ExtractNode["ExtractNode<br/>((_ extract hi lo) x)"]
        SxNode["SxNode<br/>((_ sign_extend n) x)"]
        ZxNode["ZxNode<br/>((_ zero_extend n) x)"]
    end
    
    AbstractNode --> BvNode
    AbstractNode --> IntegerNode
    AbstractNode --> StringNode
    AbstractNode --> BvaddNode
    AbstractNode --> BvsubNode
    AbstractNode --> BvmulNode
    AbstractNode --> BvandNode
    AbstractNode --> BvorNode
    AbstractNode --> BvxorNode
    AbstractNode --> BvsltNode
    AbstractNode --> BvultNode
    AbstractNode --> EqualNode
    AbstractNode --> LandNode
    AbstractNode --> LorNode
    AbstractNode --> IteNode
    AbstractNode --> ArrayNode
    AbstractNode --> SelectNode
    AbstractNode --> StoreNode
    AbstractNode --> VariableNode
    AbstractNode --> ReferenceNode
    AbstractNode --> ConcatNode
    AbstractNode --> ExtractNode
    AbstractNode --> SxNode
    AbstractNode --> ZxNode
```

Sources: [src/libtriton/includes/triton/ast.hpp:68-836](), [src/libtriton/includes/triton/astEnums.hpp:29-87]()

---

## Node Categories and Types

### Concrete Value Nodes

These nodes represent concrete values without symbolic content.

| Node Type | Class | SMT-LIB2 Syntax | Description |
|-----------|-------|-----------------|-------------|
| `BV_NODE` | `BvNode` | `(_ bv<value> <size>)` | Bitvector constant with specified bit width |
| `INTEGER_NODE` | `IntegerNode` | `<integer>` | Integer value used for indices and sizes |
| `STRING_NODE` | `StringNode` | `"<string>"` | String literal for debugging/annotations |

Sources: [src/libtriton/includes/triton/ast.hpp:574-701](), [src/libtriton/ast/ast.cpp:3229-3315]()

### Arithmetic Operation Nodes

Bitvector arithmetic operations following two's complement semantics.

| Node Type | Class | SMT-LIB2 Syntax | Description |
|-----------|-------|-----------------|-------------|
| `BVADD_NODE` | `BvaddNode` | `(bvadd x y)` | Bitvector addition modulo 2^n |
| `BVSUB_NODE` | `BvsubNode` | `(bvsub x y)` | Bitvector subtraction modulo 2^n |
| `BVMUL_NODE` | `BvmulNode` | `(bvmul x y)` | Bitvector multiplication modulo 2^n |
| `BVNEG_NODE` | `BvnegNode` | `(bvneg x)` | Two's complement negation |
| `BVSDIV_NODE` | `BvsdivNode` | `(bvsdiv x y)` | Signed division (rounds toward zero) |
| `BVUDIV_NODE` | `BvudivNode` | `(bvudiv x y)` | Unsigned division |
| `BVSMOD_NODE` | `BvsmodNode` | `(bvsmod x y)` | Signed remainder (sign follows divisor) |
| `BVSREM_NODE` | `BvsremNode` | `(bvsrem x y)` | Signed remainder (sign follows dividend) |
| `BVUREM_NODE` | `BvuremNode` | `(bvurem x y)` | Unsigned remainder |

Sources: [src/libtriton/includes/triton/ast.hpp:253-548](), [src/libtriton/ast/ast.cpp:474-2161]()

### Bitwise Operation Nodes

Binary operations on bitvectors at the bit level.

| Node Type | Class | SMT-LIB2 Syntax | Description |
|-----------|-------|-----------------|-------------|
| `BVAND_NODE` | `BvandNode` | `(bvand x y)` | Bitwise AND |
| `BVOR_NODE` | `BvorNode` | `(bvor x y)` | Bitwise OR |
| `BVXOR_NODE` | `BvxorNode` | `(bvxor x y)` | Bitwise XOR |
| `BVNOT_NODE` | `BvnotNode` | `(bvnot x)` | Bitwise NOT (one's complement) |
| `BVNAND_NODE` | `BvnandNode` | `(bvnand x y)` | Bitwise NAND |
| `BVNOR_NODE` | `BvnorNode` | `(bvnor x y)` | Bitwise NOR |
| `BVXNOR_NODE` | `BvxnorNode` | `(bvxnor x y)` | Bitwise XNOR |

Sources: [src/libtriton/includes/triton/ast.hpp:264-570](), [src/libtriton/ast/ast.cpp:528-2085]()

### Shift and Rotate Nodes

Bit manipulation operations for shifting and rotating bitvectors.

| Node Type | Class | SMT-LIB2 Syntax | Description |
|-----------|-------|-----------------|-------------|
| `BVSHL_NODE` | `BvshlNode` | `(bvshl x y)` | Shift left (fill with zeros) |
| `BVLSHR_NODE` | `BvlshrNode` | `(bvlshr x y)` | Logical shift right (fill with zeros) |
| `BVASHR_NODE` | `BvashrNode` | `(bvashr x y)` | Arithmetic shift right (sign extend) |
| `BVROL_NODE` | `BvrolNode` | `((_ rotate_left n) x)` | Rotate left by n bits |
| `BVROR_NODE` | `BvrorNode` | `((_ rotate_right n) x)` | Rotate right by n bits |

Sources: [src/libtriton/includes/triton/ast.hpp:274-383](), [src/libtriton/ast/ast.cpp:582-1160]()

### Comparison Nodes

Relational operations returning boolean (1-bit bitvector) results.

| Node Type | Class | SMT-LIB2 Syntax | Signedness | Description |
|-----------|-------|-----------------|------------|-------------|
| `BVSLT_NODE` | `BvsltNode` | `(bvslt x y)` | Signed | Signed less than |
| `BVSLE_NODE` | `BvsleNode` | `(bvsle x y)` | Signed | Signed less than or equal |
| `BVSGT_NODE` | `BvsgtNode` | `(bvsgt x y)` | Signed | Signed greater than |
| `BVSGE_NODE` | `BvsgeNode` | `(bvsge x y)` | Signed | Signed greater than or equal |
| `BVULT_NODE` | `BvultNode` | `(bvult x y)` | Unsigned | Unsigned less than |
| `BVULE_NODE` | `BvuleNode` | `(bvule x y)` | Unsigned | Unsigned less than or equal |
| `BVUGT_NODE` | `BvugtNode` | `(bvugt x y)` | Unsigned | Unsigned greater than |
| `BVUGE_NODE` | `BvugeNode` | `(bvuge x y)` | Unsigned | Unsigned greater than or equal |
| `EQUAL_NODE` | `EqualNode` | `(= x y)` | N/A | Equality (works on any type) |
| `DISTINCT_NODE` | `DistinctNode` | `(distinct x y)` | N/A | Disequality |

Sources: [src/libtriton/includes/triton/ast.hpp:397-647](), [src/libtriton/ast/ast.cpp:1758-2906]()

### Logical Operation Nodes

Boolean logic operations on 1-bit bitvectors.

| Node Type | Class | SMT-LIB2 Syntax | Description |
|-----------|-------|-----------------|-------------|
| `LAND_NODE` | `LandNode` | `(and x y ...)` | Logical AND |
| `LOR_NODE` | `LorNode` | `(or x y ...)` | Logical OR |
| `LXOR_NODE` | `LxorNode` | `(xor x y ...)` | Logical XOR |
| `LNOT_NODE` | `LnotNode` | `(not x)` | Logical NOT |
| `IFF_NODE` | `IffNode` | `(iff x y)` | If and only if (logical equivalence) |
| `ITE_NODE` | `IteNode` | `(ite cond then else)` | If-then-else conditional |

Sources: [src/libtriton/includes/triton/ast.hpp:678-785](), [src/libtriton/ast/ast.cpp:3091-3488]()

### Structural Manipulation Nodes

Operations for manipulating the structure and size of bitvectors.

| Node Type | Class | SMT-LIB2 Syntax | Description |
|-----------|-------|-----------------|-------------|
| `CONCAT_NODE` | `ConcatNode` | `(concat x y ...)` | Concatenate bitvectors (MSB to LSB) |
| `EXTRACT_NODE` | `ExtractNode` | `((_ extract hi lo) x)` | Extract bits [hi:lo] from bitvector |
| `SX_NODE` | `SxNode` | `((_ sign_extend n) x)` | Sign extend by n bits |
| `ZX_NODE` | `ZxNode` | `((_ zero_extend n) x)` | Zero extend by n bits |
| `BSWAP_NODE` | `BswapNode` | `(bswap x)` | Byte swap (reverse byte order) |

Sources: [src/libtriton/includes/triton/ast.hpp:242-249](), [src/libtriton/ast/ast.cpp:418-473](), [src/libtriton/ast/ast.cpp:2982-3228]()

### Memory and Array Nodes

SMT array theory operations for modeling memory.

| Node Type | Class | SMT-LIB2 Syntax | Description |
|-----------|-------|-----------------|-------------|
| `ARRAY_NODE` | `ArrayNode` | `(Array (_ BitVec idx) (_ BitVec 8))` | Array declaration (memory model) |
| `SELECT_NODE` | `SelectNode` | `(select array index)` | Read byte from array at index |
| `STORE_NODE` | `StoreNode` | `(store array index value)` | Write byte to array at index |

The `ArrayNode` maintains an internal `std::unordered_map<triton::uint64, triton::uint8>` for concrete memory values, enabling both symbolic and concrete evaluation.

Sources: [src/libtriton/includes/triton/ast.hpp:193-227](), [src/libtriton/ast/ast.cpp:287-363](), [src/libtriton/ast/ast.cpp:3689-3849]()

### Symbolic Reference Nodes

Nodes that reference symbolic variables and expressions.

| Node Type | Class | Syntax | Description |
|-----------|-------|--------|-------------|
| `VARIABLE_NODE` | `VariableNode` | `SymVar_<id>` | Reference to a symbolic variable |
| `REFERENCE_NODE` | `ReferenceNode` | `ref!<id>` | Reference to a symbolic expression (SSA) |

The `VariableNode` wraps a `SharedSymbolicVariable` and the `ReferenceNode` wraps a `SharedSymbolicExpression`, providing the connection between AST nodes and the symbolic engine's state.

Sources: [src/libtriton/includes/triton/ast.hpp:789-819](), [src/libtriton/ast/ast.cpp:3489-3601]()

### Declaration and Quantifier Nodes

Special nodes for SMT-LIB2 declarations and quantified formulas.

| Node Type | Class | SMT-LIB2 Syntax | Description |
|-----------|-------|-----------------|-------------|
| `DECLARE_NODE` | `DeclareNode` | `(declare-fun name () sort)` | Variable or array declaration |
| `LET_NODE` | `LetNode` | `(let ((alias expr)) body)` | Local binding |
| `FORALL_NODE` | `ForallNode` | `(forall ((x BitVec)) body)` | Universal quantification |
| `ASSERT_NODE` | `AssertNode` | `(assert expr)` | Assertion statement |

Sources: [src/libtriton/includes/triton/ast.hpp:618-675](), [src/libtriton/ast/ast.cpp:2907-3090]()

### Compound Node

| Node Type | Class | Syntax | Description |
|-----------|-------|--------|-------------|
| `COMPOUND_NODE` | `CompoundNode` | `[expr1 expr2 ...]` | Container for multiple expressions |

Used to group multiple AST nodes together without semantic meaning, primarily for returning multiple results.

Sources: [src/libtriton/includes/triton/ast.hpp:585-597](), [src/libtriton/ast/ast.cpp:3316-3368]()

---

## AbstractNode Core Attributes

All AST nodes inherit common attributes from the `AbstractNode` base class:

```mermaid
graph LR
    AbstractNode["AbstractNode"]
    
    subgraph Identification["Identification"]
        type["type: ast_e<br/>(prime number enum)"]
        hash["hash: uint512<br/>(cached for performance)"]
    end
    
    subgraph Evaluation["Evaluation"]
        eval["eval: uint512<br/>(concrete value)"]
        size["size: uint32<br/>(bitvector width)"]
    end
    
    subgraph Properties["Properties"]
        symbolized["symbolized: bool<br/>(contains symbolic vars)"]
        logical["logical: bool<br/>(1-bit boolean result)"]
        array["array: bool<br/>(array type)"]
    end
    
    subgraph Structure["Structure"]
        children["children: vector&lt;SharedAbstractNode&gt;<br/>(operands)"]
        parents["parents: map&lt;AbstractNode*, pair&lt;count, weak_ptr&gt;&gt;<br/>(reference counting)"]
        level["level: uint32<br/>(tree depth)"]
    end
    
    subgraph Context["Context"]
        ctxt["ctxt: SharedAstContext<br/>(factory context)"]
    end
    
    AbstractNode --> type
    AbstractNode --> hash
    AbstractNode --> eval
    AbstractNode --> size
    AbstractNode --> symbolized
    AbstractNode --> logical
    AbstractNode --> array
    AbstractNode --> children
    AbstractNode --> parents
    AbstractNode --> level
    AbstractNode --> ctxt
```

Sources: [src/libtriton/includes/triton/ast.hpp:68-189](), [src/libtriton/ast/ast.cpp:31-286]()

### Key Attribute Details

| Attribute | Type | Purpose |
|-----------|------|---------|
| `type` | `triton::ast::ast_e` | Node type identifier (prime number for hashing) |
| `hash` | `triton::uint512` | Cached hash value computed during `init()` |
| `eval` | `triton::uint512` | Concrete evaluation result |
| `size` | `triton::uint32` | Bitvector size in bits (0 for arrays, 1 for logical) |
| `symbolized` | `bool` | True if any descendant is a `VARIABLE_NODE` |
| `logical` | `bool` | True if result is 1-bit boolean |
| `array` | `bool` | True for `ARRAY_NODE` and `STORE_NODE` |
| `children` | `std::vector<SharedAbstractNode>` | Ordered child nodes (operands) |
| `parents` | `std::unordered_map` | Parent nodes with reference counts |
| `level` | `triton::uint32` | Maximum depth from leaves (1 + max child level) |
| `ctxt` | `SharedAstContext` | Factory context that created this node |

Sources: [src/libtriton/includes/triton/ast.hpp:74-106](), [src/libtriton/ast/ast.cpp:31-48]()

---

## Node Initialization and Lifecycle

### Creation Through AstContext

All AST nodes are created through factory methods in the `AstContext` class, never directly instantiated.

```mermaid
graph LR
    User["User Code"]
    AstContext["AstContext<br/>(Factory)"]
    Node["Concrete Node<br/>(e.g., BvaddNode)"]
    
    User -->|"ctx->bvadd(x, y)"| AstContext
    AstContext -->|"std::make_shared&lt;BvaddNode&gt;"| Node
    AstContext -->|"node->init()"| Node
    AstContext -->|"collect(node)"| Node
    Node -->|"SharedAbstractNode"| User
    
    subgraph "Init Process"
        direction TB
        Init1["1. Validate children"]
        Init2["2. Compute size/eval"]
        Init3["3. Update symbolized flag"]
        Init4["4. Set parent pointers"]
        Init5["5. Compute level"]
        Init6["6. initHash()"]
        
        Init1 --> Init2 --> Init3 --> Init4 --> Init5 --> Init6
    end
    
    Node -.-> Init1
```

Sources: [src/libtriton/ast/astContext.cpp:110-133](), [src/libtriton/ast/ast.cpp:483-525]()

### Initialization Process

Each node type implements the `init(bool withParents = false)` method following this pattern:

1. **Validation**: Check number and types of children (e.g., matching bitvector sizes)
2. **Size Computation**: Set `size` attribute based on operation semantics
3. **Concrete Evaluation**: Compute `eval` by evaluating operation on children's `eval` values
4. **Symbolization Propagation**: Set `symbolized = true` if any child is symbolized
5. **Parent Registration**: Call `setParent(this)` on each child to establish bidirectional links
6. **Level Computation**: Set `level = 1 + max(child levels)`
7. **Hash Computation**: Call `initHash()` to compute and cache the node's hash

Example from `BvaddNode::init()`:

```cpp
// Validation
if (this->children.size() < 2)
  throw triton::exceptions::Ast("BvaddNode::init(): Must take at least two children.");
if (this->children[0]->getBitvectorSize() != this->children[1]->getBitvectorSize())
  throw triton::exceptions::Ast("BvaddNode::init(): Must take two nodes of same size.");

// Size and evaluation
this->size = this->children[0]->getBitvectorSize();
this->eval = ((this->children[0]->evaluate() + this->children[1]->evaluate()) & this->getBitvectorMask());

// Propagate symbolization and level
for (triton::uint32 index = 0; index < this->children.size(); index++) {
  this->children[index]->setParent(this);
  this->symbolized |= this->children[index]->isSymbolized();
  this->level = std::max(this->children[index]->getLevel() + 1, this->level);
}

// Hash computation
this->initHash();
```

Sources: [src/libtriton/ast/ast.cpp:483-525]()

### Hash Computation

Each node type computes a unique hash combining:
- The node `type` value (prime number)
- The number of children
- The hash values of all children (order-sensitive for non-commutative operations)
- A rotation based on tree `level`

Most operations use commutative hashing (simple multiplication), but non-commutative operations like shifts use `hash2n()` to incorporate position:

```cpp
// Commutative (e.g., BvaddNode)
void BvaddNode::initHash(void) {
  triton::uint512 s = this->children.size();
  this->hash = static_cast<triton::uint64>(this->type);
  if (s) this->hash = this->hash * s;
  for (triton::uint32 index = 0; index < this->children.size(); index++) {
    this->hash = this->hash * this->children[index]->getHash();
  }
  this->hash = triton::ast::rotl(this->hash, this->level);
}

// Non-commutative (e.g., BvshlNode)
void BvshlNode::initHash(void) {
  triton::uint512 s = this->children.size();
  this->hash = static_cast<triton::uint64>(this->type);
  if (s) this->hash = this->hash * s;
  for (triton::uint32 index = 0; index < this->children.size(); index++) {
    this->hash = this->hash * triton::ast::hash2n(this->children[index]->getHash(), index+1);
  }
  this->hash = triton::ast::rotl(this->hash, this->level);
}
```

Sources: [src/libtriton/ast/ast.cpp:515-525](), [src/libtriton/ast/ast.cpp:2148-2161]()

---

## Node Type Queries

### Type Identification

```cpp
// Get node type
triton::ast::ast_e type = node->getType();

// Check specific type
if (node->getType() == triton::ast::BVADD_NODE) { ... }
```

### Property Queries

```cpp
// Check if node contains symbolic variables
bool isSymbolic = node->isSymbolized();

// Check if result is boolean (1-bit)
bool isLogical = node->isLogical();

// Check if node is array type
bool isArray = node->isArray();

// Check if MSB is set (signed interpretation)
bool isSigned = node->isSigned();

// Get bitvector size
triton::uint32 size = node->getBitvectorSize();

// Get concrete value
triton::uint512 value = node->evaluate();
```

The `isLogical()` method returns true for comparison nodes (`BVSLT_NODE`, `EQUAL_NODE`, etc.) and logical operation nodes (`LAND_NODE`, `LNOT_NODE`, etc.). For `ITE_NODE` and `REFERENCE_NODE`, it propagates the `logical` flag from their operands.

Sources: [src/libtriton/ast/ast.cpp:72-135](), [src/libtriton/includes/triton/ast.hpp:118-157]()

---

## Parent-Child Relationships

AST nodes maintain bidirectional relationships between parents and children for efficient tree traversal and garbage collection.

### Parent Tracking

The `parents` map uses reference counting to handle cases where the same parent uses a child multiple times (e.g., `xor rax, rax` where `rax` appears twice):

```cpp
std::unordered_map<AbstractNode*, std::pair<triton::uint32, WeakAbstractNode>> parents;
```

- **Key**: Raw pointer to parent node
- **Value**: Pair of (reference count, weak_ptr to parent)

### Setting Parents

```cpp
void AbstractNode::setParent(AbstractNode* p) {
  auto it = parents.find(p);
  
  if (it == parents.end()) {
    // First time this parent uses this child
    SharedAbstractNode A = p->shared_from_this();
    this->parents.insert(std::make_pair(p, std::make_pair(1, WeakAbstractNode(A))));
  }
  else {
    if (it->second.second.expired()) {
      // Parent was garbage collected, re-add
      parents.erase(it);
      SharedAbstractNode A = p->shared_from_this();
      this->parents.insert(std::make_pair(p, std::make_pair(1, WeakAbstractNode(A))));
    }
    else {
      // Parent already exists, increment count
      it->second.first += 1;
    }
  }
}
```

### Removing Parents

When updating a child, the old parent reference is decremented and removed if count reaches zero:

```cpp
void AbstractNode::removeParent(AbstractNode* p) {
  auto it = this->parents.find(p);
  if (it == parents.end())
    return;
  
  it->second.first--;
  if (it->second.first == 0)
    this->parents.erase(it);
}
```

### Child Replacement

The `setChild(index, child)` method handles parent bookkeeping:

```cpp
void AbstractNode::setChild(triton::uint32 index, const SharedAbstractNode& child) {
  if (this->children[index] != child) {
    // Remove parent from old child
    this->children[index]->removeParent(this);
    
    // Set parent on new child
    child->setParent(this);
    
    // Update child pointer
    this->children[index] = child;
    
    // Reinitialize parent chain
    child->initParents();
  }
}
```

Sources: [src/libtriton/ast/ast.cpp:205-270]()

---

## Logical vs Bitvector Nodes

Triton distinguishes between logical (boolean) nodes and bitvector nodes:

### Logical Nodes

Return 1-bit bitvector results representing boolean values:

- All comparison nodes: `BVSLT_NODE`, `BVULT_NODE`, `EQUAL_NODE`, etc.
- All logical operations: `LAND_NODE`, `LOR_NODE`, `LNOT_NODE`, `IFF_NODE`
- Returns: `(_ bv1 1)` for true, `(_ bv0 1)` for false

### Bitvector Nodes

Return n-bit bitvector results:

- Arithmetic operations: `BVADD_NODE`, `BVMUL_NODE`, etc.
- Bitwise operations: `BVAND_NODE`, `BVOR_NODE`, etc.
- Concrete values: `BV_NODE`
- Size preserved through operations

### Type Propagation

The `ITE_NODE` (if-then-else) propagates the type from its branches:

```cpp
// The condition must be logical
this->children[0]->isLogical() == true

// The result type matches the branches
this->logical = this->children[1]->isLogical();
```

Similarly, `REFERENCE_NODE` propagates types from the referenced expression.

Sources: [src/libtriton/ast/ast.cpp:84-113](), [src/libtriton/ast/ast.cpp:3418-3488]()

---

## Special Node Types

### ArrayNode Memory Model

The `ArrayNode` represents memory as an SMT array with an internal concrete memory map:

```cpp
class ArrayNode : public AbstractNode {
private:
  std::unordered_map<triton::uint64, triton::uint8> memory;  // Concrete values
  triton::uint32 indexSize;  // Address space size in bits
  
public:
  void store(triton::uint64 addr, triton::uint8 value);
  triton::uint8 select(triton::uint64 addr) const;
  std::unordered_map<triton::uint64, triton::uint8>& getMemory(void);
};
```

This dual representation enables:
- **Symbolic reasoning**: Using SMT array theory for solver queries
- **Concrete execution**: Direct memory access for non-symbolic addresses

Sources: [src/libtriton/includes/triton/ast.hpp:193-227](), [src/libtriton/ast/ast.cpp:287-363]()

### VariableNode and SymbolicVariable

The `VariableNode` wraps a `SharedSymbolicVariable` to represent symbolic input:

```cpp
class VariableNode : public AbstractNode {
protected:
  triton::engines::symbolic::SharedSymbolicVariable symVar;
  
public:
  VariableNode(const triton::engines::symbolic::SharedSymbolicVariable& symVar);
  triton::engines::symbolic::SharedSymbolicVariable getSymbolicVariable(void);
};
```

When printed, it displays as `SymVar_<id>` where `<id>` is the unique variable identifier from the symbolic engine.

Sources: [src/libtriton/includes/triton/ast.hpp:789-806](), [src/libtriton/ast/ast.cpp:3489-3538]()

### ReferenceNode and SSA

The `ReferenceNode` implements Single Static Assignment (SSA) by referencing symbolic expressions:

```cpp
class ReferenceNode : public AbstractNode {
protected:
  triton::engines::symbolic::SharedSymbolicExpression expr;
  
public:
  ReferenceNode(const triton::engines::symbolic::SharedSymbolicExpression& expr);
  triton::engines::symbolic::SharedSymbolicExpression getSymbolicExpression(void);
};
```

References appear as `ref!<id>` in output. The AST can be "unrolled" to expand all references into their full expressions.

Sources: [src/libtriton/includes/triton/ast.hpp:789-819](), [src/libtriton/ast/ast.cpp:3540-3601]()

---

## Node Type Enumeration

The complete enumeration from `triton::ast::ast_e`:

| Enum Value | Numeric | Category |
|------------|---------|----------|
| `INVALID_NODE` | 0 | Special |
| `ANY_NODE` | 0 | Special (wildcard) |
| `ASSERT_NODE` | 3 | Declaration |
| `BSWAP_NODE` | 5 | Structural |
| `BVADD_NODE` | 7 | Arithmetic |
| `BVAND_NODE` | 13 | Bitwise |
| `BVASHR_NODE` | 17 | Shift |
| `BVLSHR_NODE` | 19 | Shift |
| `BVMUL_NODE` | 23 | Arithmetic |
| `BVNAND_NODE` | 29 | Bitwise |
| `BVNEG_NODE` | 31 | Arithmetic |
| `BVNOR_NODE` | 37 | Bitwise |
| `BVNOT_NODE` | 41 | Bitwise |
| `BVOR_NODE` | 43 | Bitwise |
| `BVROL_NODE` | 47 | Rotate |
| `BVROR_NODE` | 53 | Rotate |
| `BVSDIV_NODE` | 59 | Arithmetic |
| `BVSGE_NODE` | 61 | Comparison |
| `BVSGT_NODE` | 67 | Comparison |
| `BVSHL_NODE` | 71 | Shift |
| `BVSLE_NODE` | 73 | Comparison |
| `BVSLT_NODE` | 79 | Comparison |
| `BVSMOD_NODE` | 83 | Arithmetic |
| `BVSREM_NODE` | 89 | Arithmetic |
| `BVSUB_NODE` | 97 | Arithmetic |
| `BVUDIV_NODE` | 101 | Arithmetic |
| `BVUGE_NODE` | 103 | Comparison |
| `BVUGT_NODE` | 107 | Comparison |
| `BVULE_NODE` | 109 | Comparison |
| `BVULT_NODE` | 113 | Comparison |
| `BVUREM_NODE` | 127 | Arithmetic |
| `BVXNOR_NODE` | 131 | Bitwise |
| `BVXOR_NODE` | 137 | Bitwise |
| `BV_NODE` | 139 | Concrete |
| `COMPOUND_NODE` | 149 | Structural |
| `CONCAT_NODE` | 151 | Structural |
| `DECLARE_NODE` | 157 | Declaration |
| `DISTINCT_NODE` | 163 | Comparison |
| `EQUAL_NODE` | 167 | Comparison |
| `EXTRACT_NODE` | 173 | Structural |
| `FORALL_NODE` | 179 | Quantifier |
| `IFF_NODE` | 181 | Logical |
| `INTEGER_NODE` | 191 | Concrete |
| `ITE_NODE` | 193 | Logical |
| `LAND_NODE` | 197 | Logical |
| `LET_NODE` | 199 | Declaration |
| `LNOT_NODE` | 211 | Logical |
| `LOR_NODE` | 223 | Logical |
| `LXOR_NODE` | 227 | Logical |
| `REFERENCE_NODE` | 229 | Reference |
| `STRING_NODE` | 233 | Concrete |
| `SX_NODE` | 239 | Structural |
| `VARIABLE_NODE` | 241 | Reference |
| `ZX_NODE` | 251 | Structural |
| `ARRAY_NODE` | 257 | Memory |
| `SELECT_NODE` | 263 | Memory |
| `STORE_NODE` | 269 | Memory |

Prime numbers are used to ensure unique hash values when combined via multiplication.

Sources: [src/libtriton/includes/triton/astEnums.hpp:29-87]()

---

## Python Namespace

All node types are exposed in the Python API through the `AST_NODE` namespace:

```python
from triton import AST_NODE

# Access node type constants
if node.getType() == AST_NODE.BVADD:
    print("This is an addition node")

# Available constants:
# AST_NODE.ANY, AST_NODE.ARRAY, AST_NODE.ASSERT, AST_NODE.BSWAP,
# AST_NODE.BV, AST_NODE.BVADD, AST_NODE.BVAND, AST_NODE.BVASHR,
# ... (all 50+ node types)
```

Sources: [src/libtriton/bindings/python/namespaces/initAstNodeNamespace.cpp:93-150]()

---

# Page: AST Context and Optimizations

# AST Context and Optimizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/libtriton/ast/ast.cpp](src/libtriton/ast/ast.cpp)
- [src/libtriton/ast/astContext.cpp](src/libtriton/ast/astContext.cpp)
- [src/libtriton/ast/representations/astPythonRepresentation.cpp](src/libtriton/ast/representations/astPythonRepresentation.cpp)
- [src/libtriton/ast/representations/astSmtRepresentation.cpp](src/libtriton/ast/representations/astSmtRepresentation.cpp)
- [src/libtriton/bindings/python/namespaces/initAstNodeNamespace.cpp](src/libtriton/bindings/python/namespaces/initAstNodeNamespace.cpp)
- [src/libtriton/bindings/python/objects/pyAstContext.cpp](src/libtriton/bindings/python/objects/pyAstContext.cpp)
- [src/libtriton/includes/triton/ast.hpp](src/libtriton/includes/triton/ast.hpp)
- [src/libtriton/includes/triton/astContext.hpp](src/libtriton/includes/triton/astContext.hpp)
- [src/libtriton/includes/triton/astEnums.hpp](src/libtriton/includes/triton/astEnums.hpp)
- [src/libtriton/includes/triton/astPythonRepresentation.hpp](src/libtriton/includes/triton/astPythonRepresentation.hpp)
- [src/libtriton/includes/triton/astSmtRepresentation.hpp](src/libtriton/includes/triton/astSmtRepresentation.hpp)

</details>



This document describes the `AstContext` class, which serves as a factory for creating AST nodes, and the optimization mechanisms that simplify symbolic expressions during construction. This includes algebraic optimizations, constant folding, garbage collection, and parent-child relationship management.

For information about the structure and types of AST nodes, see [AST Node Types](#3.2.1). For symbolic simplification techniques applied after node construction, see [Symbolic Simplification](#3.3).

---

## Overview

The `AstContext` class implements a factory pattern for creating AST nodes with built-in optimization capabilities. All nodes in Triton's AST system are created through an `AstContext` instance, which applies optimizations during construction based on configured modes. The context also manages node lifecycle through a level-based garbage collection strategy and maintains parent-child relationships using weak pointers to prevent memory leaks.

**Sources:** [src/libtriton/includes/triton/astContext.hpp:51-364](), [src/libtriton/ast/astContext.cpp:23-26]()

---

## AstContext Factory Pattern

The `AstContext` class acts as a centralized factory for creating all AST nodes. Each node creation method follows a consistent pattern: allocate the node, initialize its properties, optionally apply optimizations, and register it for garbage collection.

```mermaid
graph TB
    subgraph "AstContext Factory"
        Factory["AstContext<br/>(Factory)"]
        Modes["modes::SharedModes<br/>(Configuration)"]
        Nodes["std::deque&lt;SharedAbstractNode&gt;<br/>(GC Registry)"]
        ValueMap["valueMapping<br/>(Variable State)"]
        AstRep["AstRepresentation<br/>(Output Format)"]
    end
    
    subgraph "Node Creation Flow"
        Request["bvadd(expr1, expr2)"]
        Check1{"AST_OPTIMIZATIONS<br/>enabled?"}
        Optimize["Apply algebraic rules:<br/>0 + A → A<br/>A + 0 → A"]
        Allocate["std::make_shared<br/>&lt;BvaddNode&gt;(expr1, expr2)"]
        Init["node->init()"]
        Check2{"CONSTANT_FOLDING<br/>enabled?"}
        Fold["node->isSymbolized()?<br/>No: bv(evaluate(), size)"]
        Collect["collect(node)"]
        Return["Return SharedAbstractNode"]
    end
    
    Request --> Check1
    Check1 -->|Yes| Optimize
    Check1 -->|No| Allocate
    Optimize --> Allocate
    Allocate --> Init
    Init --> Check2
    Check2 -->|Yes| Fold
    Check2 -->|No| Collect
    Fold --> Collect
    Collect --> Return
    
    Factory --> Request
    Modes --> Check1
    Modes --> Check2
    Collect --> Nodes
```

### Factory Methods

The `AstContext` provides builder methods for each node type. These methods are responsible for:

1. **Validation**: Checking operand types and sizes
2. **Optimization**: Applying simplification rules before allocation
3. **Allocation**: Creating the shared pointer to the node
4. **Initialization**: Calling `init()` to compute properties (size, eval, hash, level, symbolized)
5. **Collection**: Registering the node for garbage collection
6. **Folding**: Replacing concrete expressions with bitvector constants

Example builder method structure for `bvadd`:

| Step | Code Location | Action |
|------|---------------|--------|
| Check optimizations | [src/libtriton/ast/astContext.cpp:111-119]() | Test if `AST_OPTIMIZATIONS` mode is enabled and apply identity rules |
| Allocate node | [src/libtriton/ast/astContext.cpp:121-123]() | Create `std::make_shared<BvaddNode>` |
| Initialize | [src/libtriton/ast/astContext.cpp:124]() | Call `node->init()` to compute properties |
| Constant folding | [src/libtriton/ast/astContext.cpp:126-130]() | If `CONSTANT_FOLDING` enabled and not symbolized, return concrete value |
| Collect | [src/libtriton/ast/astContext.cpp:132]() | Register node in garbage collection system |

**Sources:** [src/libtriton/ast/astContext.cpp:110-133](), [src/libtriton/includes/triton/astContext.hpp:74-364]()

---

## Algebraic Optimizations

When the `AST_OPTIMIZATIONS` mode is enabled, the `AstContext` applies algebraic simplification rules during node construction. These optimizations reduce AST complexity by recognizing mathematical identities and replacing operations with simpler equivalent expressions.

```mermaid
graph LR
    subgraph "Addition Optimizations"
        Add1["0 + A"] --> A1["A"]
        Add2["A + 0"] --> A2["A"]
    end
    
    subgraph "Bitwise AND Optimizations"
        And1["0 & A"] --> Z1["0"]
        And2["A & 0"] --> Z2["0"]
        And3["A & -1"] --> A3["A"]
        And4["-1 & A"] --> A4["A"]
        And5["A & A"] --> A5["A"]
    end
    
    subgraph "Bitwise OR Optimizations"
        Or1["0 | A"] --> A6["A"]
        Or2["A | 0"] --> A7["A"]
        Or3["-1 | A"] --> M1["-1"]
        Or4["A | -1"] --> M2["-1"]
        Or5["A | A"] --> A8["A"]
    end
    
    subgraph "Bitwise XOR Optimizations"
        Xor1["A ^ 0"] --> A9["A"]
        Xor2["0 ^ A"] --> A10["A"]
        Xor3["A ^ A"] --> Z3["0"]
    end
    
    subgraph "Subtraction Optimizations"
        Sub1["A - 0"] --> A11["A"]
        Sub2["0 - A"] --> N1["-A"]
        Sub3["A - A"] --> Z4["0"]
    end
    
    subgraph "Multiplication Optimizations"
        Mul1["0 * A"] --> Z5["0"]
        Mul2["A * 0"] --> Z6["0"]
        Mul3["1 * A"] --> A12["A"]
        Mul4["A * 1"] --> A13["A"]
    end
    
    subgraph "Division Optimizations"
        Div1["A / 1"] --> A14["A"]
    end
    
    subgraph "Shift Optimizations"
        Shl1["0 << A"] --> Z7["0"]
        Shl2["A << 0"] --> A15["A"]
        Shl3["A << B≥size"] --> Z8["0"]
        Shr1["0 >> A"] --> Z9["0"]
        Shr2["A >> 0"] --> A16["A"]
        Shr3["A >> B≥size"] --> Z10["0"]
    end
```

### Implementation Pattern

Each optimized operation follows this pattern:

1. **Early exit for identity**: Return simplified operand without allocation
2. **Node allocation**: If no optimization applies, allocate the node normally
3. **Deferred folding**: Constant folding happens after allocation

### Optimization Examples

| Operation | Rule | Code Location |
|-----------|------|---------------|
| `bvadd` | `0 + A → A` | [src/libtriton/ast/astContext.cpp:112-114]() |
| `bvadd` | `A + 0 → A` | [src/libtriton/ast/astContext.cpp:116-118]() |
| `bvand` | `0 & A → 0` | [src/libtriton/ast/astContext.cpp:138-140]() |
| `bvand` | `A & -1 → A` | [src/libtriton/ast/astContext.cpp:146-148]() |
| `bvand` | `A & A → A` | [src/libtriton/ast/astContext.cpp:154-156]() |
| `bvor` | `0 | A → A` | [src/libtriton/ast/astContext.cpp:339-341]() |
| `bvor` | `A | A → A` | [src/libtriton/ast/astContext.cpp:355-357]() |
| `bvxor` | `A ^ A → 0` | [src/libtriton/ast/astContext.cpp:734-736]() |
| `bvsub` | `A - A → 0` | [src/libtriton/ast/astContext.cpp:605-607]() |
| `bvmul` | `A * 1 → A` | [src/libtriton/ast/astContext.cpp:253-255]() |
| `bvsdiv` | `A / 1 → A` | [src/libtriton/ast/astContext.cpp:477-479]() |
| `bvshl` | `A << B≥size → 0` | [src/libtriton/ast/astContext.cpp:525-527]() |
| `bvlshr` | `A >> B≥size → 0` | [src/libtriton/ast/astContext.cpp:219-221]() |

### Specialized Optimizations

**Concatenation Simplification** ([src/libtriton/ast/astContext.cpp:770-776]()):
- Merges adjacent `extract` operations into a single extract when possible
- Reduces AST depth for bit-field operations

**Extract Simplification** ([src/libtriton/ast/astContext.cpp:813-823]()):
- Returns the original expression if extracting the full size: `extract(high=size-1, low=0, expr) → expr`
- Simplifies nested extracts into a single extract operation

**Rotation with Symbolic Index** ([src/libtriton/ast/astContext.cpp:399-407](), [441-457]()):
- When `SYMBOLIZE_INDEX_ROTATION` mode is enabled, transforms rotation operations into shifts and ORs
- `bvrol(expr, rot) → (expr << (rot % size)) | (expr >> (size - (rot % size)))`
- Otherwise, concretizes the rotation amount to avoid solver complexity

**Sources:** [src/libtriton/ast/astContext.cpp:110-750](), [src/libtriton/includes/triton/astContext.hpp:88-340]()

---

## Constant Folding

Constant folding evaluates AST subtrees containing only concrete values and replaces them with bitvector constants. This optimization reduces AST size and simplifies solver queries by eliminating trivial computations.

```mermaid
graph TB
    subgraph "Before Constant Folding"
        Before["bvadd(bv(5, 8), bv(3, 8))<br/>Type: BVADD_NODE<br/>Children: 2<br/>Symbolized: false"]
    end
    
    subgraph "After Constant Folding"
        After["bv(8, 8)<br/>Type: BV_NODE<br/>Children: 0<br/>Symbolized: false"]
    end
    
    Before -->|"evaluate() = 8<br/>isSymbolized() = false"| After
    
    subgraph "Mixed Example (No Folding)"
        Mixed["bvadd(var(SymVar_0), bv(3, 8))<br/>Symbolized: true"]
        NoFold["No folding:<br/>contains symbolic variable"]
        Mixed --> NoFold
    end
```

### Folding Conditions

Constant folding applies when:
1. **Mode enabled**: `CONSTANT_FOLDING` mode is set in the context's modes
2. **Not symbolized**: The node's `isSymbolized()` method returns `false`
3. **After initialization**: Folding occurs after `init()` computes the concrete value

### Implementation

The constant folding check appears in most node builders:

```cpp
if (this->modes->isModeEnabled(triton::modes::CONSTANT_FOLDING)) {
  if (node->isSymbolized() == false) {
    return this->bv(node->evaluate(), node->getBitvectorSize());
  }
}
```

**Key Properties:**

| Property | Description | Code Reference |
|----------|-------------|----------------|
| `node->evaluate()` | Returns the concrete value computed during `init()` | [src/libtriton/includes/triton/ast.hpp:154-155]() |
| `node->isSymbolized()` | Returns `true` if the subtree contains a `VARIABLE_NODE` or `REFERENCE_NODE` | [src/libtriton/includes/triton/ast.hpp:133-134]() |
| `node->getBitvectorSize()` | Returns the bit width of the expression | [src/libtriton/includes/triton/ast.hpp:122]() |

### Examples of Folded Operations

| Expression | Before Folding | After Folding |
|------------|----------------|---------------|
| `(5 + 3)` | `BVADD_NODE` with 2 children | `BV_NODE(8)` |
| `(0xFF & 0x0F)` | `BVAND_NODE` with 2 children | `BV_NODE(0x0F)` |
| `(10 << 2)` | `BVSHL_NODE` with 2 children | `BV_NODE(40)` |
| `extract(7, 0, 0x1234)` | `EXTRACT_NODE` with 1 child | `BV_NODE(0x34)` |
| `concat(0x12, 0x34)` | `CONCAT_NODE` with 2 children | `BV_NODE(0x1234)` |

**Sources:** [src/libtriton/ast/astContext.cpp:126-130](), [164-168](), [225-233](), [src/libtriton/includes/triton/astContext.hpp:51-364]()

---

## Garbage Collection Strategy

The `AstContext` implements a level-based garbage collection strategy to prevent stack overflow during recursive destruction of large AST trees. Nodes are kept alive at regular depth intervals (every 10,000 levels), allowing the destructor chain to be broken into manageable chunks.

```mermaid
graph TB
    subgraph "Node Creation and Collection"
        Create["Node created<br/>level = 1"]
        ChildLevel["Child 1: level = 2<br/>Child 2: level = 2"]
        DeepNode["Deep node: level = 10,000"]
        VeryDeep["Very deep: level = 20,000"]
        
        Create --> ChildLevel
        ChildLevel --> DeepNode
        DeepNode --> VeryDeep
    end
    
    subgraph "Collection Registry"
        Deque["std::deque&lt;SharedAbstractNode&gt;<br/>nodes"]
        L10k["node at level 10,000"]
        L20k["node at level 20,000"]
        L30k["node at level 30,000"]
        
        Deque --> L10k
        Deque --> L20k
        Deque --> L30k
    end
    
    subgraph "Garbage Collection"
        GC["garbage() called"]
        Check["For each node:<br/>use_count == 1?"]
        Remove["Remove from deque"]
        Keep["Keep in deque"]
        
        GC --> Check
        Check -->|Yes| Remove
        Check -->|No| Keep
    end
    
    DeepNode -.registered.-> L10k
    VeryDeep -.registered.-> L20k
    
    style L10k fill:#f9f9f9
    style L20k fill:#f9f9f9
    style L30k fill:#f9f9f9
```

### Level-Based Collection

The `collect()` method registers nodes at specific depth levels:

```cpp
SharedAbstractNode AstContext::collect(const SharedAbstractNode& node) {
  triton::uint32 lvl = node->getLevel();
  if (lvl != 0 && (lvl % 10000) == 0) {
    this->nodes.push_front(node);
  }
  return node;
}
```

**How It Works:**

1. **Level calculation**: Each node's level is computed as `max(child->getLevel()) + 1`
2. **Checkpoint registration**: Nodes at levels 10,000, 20,000, 30,000, etc., are kept in `nodes` deque
3. **Reference holding**: The deque holds a `SharedAbstractNode`, keeping the reference count above zero
4. **Controlled destruction**: When the root node is destroyed, recursion stops at checkpoints
5. **Incremental cleanup**: Next allocation triggers `garbage()`, which continues destruction

### Garbage Collection

The `garbage()` method removes nodes that are no longer referenced:

```cpp
void AstContext::garbage(void) {
  this->nodes.erase(std::remove_if(this->nodes.begin(), this->nodes.end(),
    [](const SharedAbstractNode& n) {
      return (n.use_count() == 1 ? true : false);
    }), this->nodes.end()
  );
}
```

**Reference Counting:**
- `use_count() == 1` means only the `nodes` deque holds a reference
- The node and its descendants are safe to delete
- Nodes still referenced elsewhere (use_count > 1) are kept

### Why This Approach?

| Problem | Solution |
|---------|----------|
| Stack overflow on deep AST destruction | Break recursion at regular intervals |
| Memory leaks from circular references | Use weak pointers for parent relationships |
| Premature node deletion | Register checkpoint nodes to keep subtrees alive |
| Manual memory management complexity | Use shared pointers with automatic cleanup |

**Sources:** [src/libtriton/ast/astContext.cpp:46-71](), [src/libtriton/includes/triton/astContext.hpp:64-87]()

---

## Parent-Child Relationship Management

AST nodes track both their children (owned references) and their parents (weak references). This bidirectional relationship enables AST transformations while preventing reference cycles that would cause memory leaks.

```mermaid
graph TB
    subgraph "Node Relationships"
        Parent1["BvaddNode<br/>(parent1)<br/>use_count: 2"]
        Parent2["BvmulNode<br/>(parent2)<br/>use_count: 2"]
        Child["BvNode<br/>(value: 42)<br/>use_count: 3"]
        
        Parent1 -->|"children[0]<br/>SharedAbstractNode"| Child
        Parent2 -->|"children[0]<br/>SharedAbstractNode"| Child
        Child -.->|"parents[parent1*]<br/>WeakAbstractNode"| Parent1
        Child -.->|"parents[parent2*]<br/>WeakAbstractNode"| Parent2
    end
    
    subgraph "Parent Map Structure"
        Map["std::unordered_map<br/>AbstractNode*,<br/>std::pair<uint32, WeakAbstractNode>>"]
        Entry1["parent1* → (count: 1, weak_ptr)"]
        Entry2["parent2* → (count: 2, weak_ptr)"]
        
        Map --> Entry1
        Map --> Entry2
    end
    
    subgraph "Reference Counting"
        SetP["setParent(p)"]
        Check1{"p in map?"}
        Increment["count++"]
        Insert["Insert (p, (1, weak_ptr))"]
        
        SetP --> Check1
        Check1 -->|Yes| Increment
        Check1 -->|No| Insert
    end
```

### Parent Tracking with Weak Pointers

Each `AbstractNode` maintains a map of its parents:

```cpp
std::unordered_map<AbstractNode*, std::pair<triton::uint32, WeakAbstractNode>> parents;
```

**Map Structure:**
- **Key**: Raw pointer to parent node (for fast lookup)
- **Value pair**:
  - `triton::uint32`: Reference count (how many times this parent uses this child)
  - `WeakAbstractNode`: Weak pointer to parent (doesn't increase reference count)

### Parent Management Methods

| Method | Purpose | Code Location |
|--------|---------|---------------|
| `setParent(AbstractNode* p)` | Adds or increments parent reference | [src/libtriton/ast/ast.cpp:205-223]() |
| `removeParent(AbstractNode* p)` | Decrements or removes parent reference | [src/libtriton/ast/ast.cpp:226-235]() |
| `getParents()` | Returns vector of living parent nodes | [src/libtriton/ast/ast.cpp:187-202]() |
| `setChild(index, child)` | Replaces child and updates parent links | [src/libtriton/ast/ast.cpp:250-270]() |
| `initParents()` | Reinitializes parent properties after modification | [src/libtriton/ast/ast.cpp:174-179]() |

### setParent Implementation

The `setParent` method handles reference counting:

1. **Lookup**: Check if parent is already in the map
2. **Existing parent**: Increment the counter
3. **New parent**: Insert with counter = 1 and create weak pointer
4. **Expired weak pointer**: Remove old entry and insert fresh one

### Child Replacement

The `setChild` method maintains parent-child consistency:

```cpp
void AbstractNode::setChild(triton::uint32 index, const SharedAbstractNode& child) {
  if (this->children[index] != child) {
    /* Remove the parent of the old child */
    this->children[index]->removeParent(this);
    
    /* Setup the parent of the child */
    child->setParent(this);
    
    /* Setup the child of the parent */
    this->children[index] = child;
    
    /* Init parents */
    child->initParents();
  }
}
```

### Why Weak Pointers?

| Aspect | With Weak Pointers | Without Weak Pointers |
|--------|-------------------|----------------------|
| Reference cycles | Avoided | Would occur |
| Memory leaks | Prevented | Guaranteed |
| Parent queries | `getParents()` filters expired | N/A |
| Ownership semantics | Clear: children own, parents observe | Ambiguous |

### Parent Reinitialization

After modifying a node, `initParents()` propagates changes upward:

```cpp
void AbstractNode::initParents(void) {
  auto ancestors = parentsExtraction(this->shared_from_this(), false);
  for (auto& sp : ancestors) {
    sp->init();
  }
}
```

This ensures that properties like `symbolized`, `level`, and `hash` remain consistent across the AST.

**Sources:** [src/libtriton/ast/ast.cpp:174-270](), [src/libtriton/includes/triton/ast.hpp:68-189]()

---

## Node Initialization and Properties

Every AST node undergoes initialization to compute its properties. The `init()` method is called immediately after node construction and is responsible for calculating derived attributes.

### Computed Properties

| Property | Type | Purpose | Computation |
|----------|------|---------|-------------|
| `size` | `triton::uint32` | Bitvector size in bits | Inherited from children or specified |
| `eval` | `triton::uint512` | Concrete value | Computed from operation on children's values |
| `hash` | `triton::uint512` | Structural hash | Based on type, children hashes, and level |
| `level` | `triton::uint32` | Tree depth | `max(children[i]->getLevel()) + 1` |
| `symbolized` | `bool` | Contains symbolic variables | OR of all children's `symbolized` flags |
| `logical` | `bool` | Returns boolean (1-bit) | Based on node type |
| `array` | `bool` | Array theory node | Based on node type |

### Initialization Pattern

Each node type implements `init(bool withParents=false)`:

```cpp
void BvaddNode::init(bool withParents) {
  // Validate children
  if (this->children.size() < 2)
    throw triton::exceptions::Ast("BvaddNode::init(): Must take at least two children.");
  
  // Validate sizes match
  if (this->children[0]->getBitvectorSize() != this->children[1]->getBitvectorSize())
    throw triton::exceptions::Ast("BvaddNode::init(): Must take two nodes of same size.");
  
  // Compute properties
  this->size       = this->children[0]->getBitvectorSize();
  this->eval       = ((this->children[0]->evaluate() + this->children[1]->evaluate()) 
                      & this->getBitvectorMask());
  this->level      = 1;
  this->symbolized = false;
  
  // Propagate information from children
  for (triton::uint32 index = 0; index < this->children.size(); index++) {
    this->children[index]->setParent(this);
    this->symbolized |= this->children[index]->isSymbolized();
    this->level = std::max(this->children[index]->getLevel() + 1, this->level);
  }
  
  // Optionally reinitialize parents
  if (withParents) {
    this->initParents();
  }
  
  // Compute hash
  this->initHash();
}
```

### Hash Computation

Hash values enable structural comparison and caching. The hash combines:
- Node type
- Number of children
- Children's hashes (possibly position-dependent)
- Level (via rotation)

Example from `BvaddNode`:

```cpp
void BvaddNode::initHash(void) {
  triton::uint512 s = this->children.size();
  
  this->hash = static_cast<triton::uint64>(this->type);
  if (s) this->hash = this->hash * s;
  for (triton::uint32 index = 0; index < this->children.size(); index++) {
    this->hash = this->hash * this->children[index]->getHash();
  }
  
  this->hash = triton::ast::rotl(this->hash, this->level);
}
```

For non-commutative operations (shifts, extracts), position matters:

```cpp
this->hash = this->hash * triton::ast::hash2n(this->children[index]->getHash(), index+1);
```

**Sources:** [src/libtriton/ast/ast.cpp:483-526](), [src/libtriton/includes/triton/ast.hpp:108-189]()

---

## Integration with Configuration Modes

The `AstContext` behavior is controlled by configuration modes from the `triton::modes::Modes` system. These modes are shared across the entire Triton context and affect optimization strategies.

```mermaid
graph TB
    subgraph "Modes Configuration"
        ModesObj["modes::SharedModes<br/>(shared pointer)"]
        Check["isModeEnabled(mode_e)"]
    end
    
    subgraph "Optimization Modes"
        AstOpt["AST_OPTIMIZATIONS<br/>Enable algebraic rules"]
        ConstFold["CONSTANT_FOLDING<br/>Replace concrete subexprs"]
        SymIdx["SYMBOLIZE_INDEX_ROTATION<br/>Symbolic shift amounts"]
    end
    
    subgraph "Memory Modes"
        MemArray["MEMORY_ARRAY<br/>Use SMT array theory"]
        AlignedMem["ALIGNED_MEMORY<br/>Optimize aligned accesses"]
    end
    
    subgraph "AstContext Methods"
        Bvadd["bvadd(e1, e2)"]
        Bvrol["bvrol(expr, rot)"]
        
        Bvadd -->|check| AstOpt
        Bvadd -->|check| ConstFold
        Bvrol -->|check| SymIdx
    end
    
    ModesObj --> Check
    Check --> AstOpt
    Check --> ConstFold
    Check --> SymIdx
    Check --> MemArray
    Check --> AlignedMem
```

### Mode Effects

| Mode | Effect on AstContext | Code Example |
|------|---------------------|--------------|
| `AST_OPTIMIZATIONS` | Enables algebraic simplifications in node builders | [src/libtriton/ast/astContext.cpp:111]() |
| `CONSTANT_FOLDING` | Replaces concrete expressions with bitvector values | [src/libtriton/ast/astContext.cpp:126-130]() |
| `SYMBOLIZE_INDEX_ROTATION` | Keeps rotation amounts symbolic instead of concretizing | [src/libtriton/ast/astContext.cpp:399-407]() |
| `MEMORY_ARRAY` | Uses `ARRAY_NODE` for memory instead of bitvector loads/stores | Referenced in symbolic engine |
| `ALIGNED_MEMORY` | Enables aligned memory access optimizations | Referenced in symbolic engine |

### Mode Checking Pattern

All mode-dependent optimizations follow this pattern:

```cpp
if (this->modes->isModeEnabled(triton::modes::MODE_NAME)) {
  // Apply optimization or transformation
}
```

### Mode Sharing

The `AstContext` receives a `SharedModes` pointer during construction:

```cpp
AstContext::AstContext(const triton::modes::SharedModes& modes)
  : modes(modes) {
}
```

This ensures that:
- All contexts in a Triton instance share the same configuration
- Mode changes affect all future node creations
- No need to pass modes to individual node builder calls

**Sources:** [src/libtriton/ast/astContext.cpp:23-26](), [src/libtriton/includes/triton/astContext.hpp:55-56](), [src/libtriton/includes/triton/modes.hpp:1-200]()

---

## Representation Modes

The `AstContext` supports multiple output formats for AST nodes through the `AstRepresentation` interface. The representation mode determines how nodes are formatted when printed.

### Supported Representations

| Mode | Description | Example Output |
|------|-------------|----------------|
| `SMT_REPRESENTATION` | SMT-LIB2 format | `(bvadd #x0000000000000005 #x0000000000000003)` |
| `PYTHON_REPRESENTATION` | Python-like syntax | `((0x5 + 0x3) & 0xFF)` |
| `PCODE_REPRESENTATION` | P-Code format | `INT_ADD 0x5:8 0x3:8` |

### Implementation

The `AstContext` holds an `AstRepresentation` object:

```cpp
triton::ast::representations::AstRepresentation astRepresentation;
```

Representation methods are delegated:

```cpp
std::ostream& AstContext::print(std::ostream& stream, AbstractNode* node) {
  return this->astRepresentation.print(stream, node);
}
```

### Setting Representation Mode

```cpp
void AstContext::setRepresentationMode(triton::ast::representations::mode_e mode);
triton::ast::representations::mode_e AstContext::getRepresentationMode(void) const;
```

**Sources:** [src/libtriton/includes/triton/astContext.hpp:59](), [src/libtriton/includes/triton/astRepresentation.hpp:1-100](), [src/libtriton/ast/representations/astSmtRepresentation.cpp:1-500](), [src/libtriton/ast/representations/astPythonRepresentation.cpp:1-500]()

---

## Variable Management

The `AstContext` tracks concrete values for symbolic variables through the `valueMapping` structure. This enables variable evaluation and constraint concretization.

### Value Mapping Structure

```cpp
std::unordered_map<std::string, std::pair<triton::ast::WeakAbstractNode, triton::uint512>> valueMapping;
```

**Map Contents:**
- **Key**: Variable name (e.g., `"SymVar_0"`)
- **Value pair**:
  - `WeakAbstractNode`: Weak pointer to the variable's AST node
  - `triton::uint512`: Current concrete value

### Variable Management Methods

| Method | Purpose | Code Location |
|--------|---------|---------------|
| `initVariable(name, value, node)` | Register a new variable with initial value | [src/libtriton/includes/triton/astContext.hpp:342]() |
| `updateVariable(name, value)` | Update a variable's concrete value | [src/libtriton/includes/triton/astContext.hpp:345]() |
| `getVariableNode(name)` | Retrieve the AST node for a variable | [src/libtriton/includes/triton/astContext.hpp:348]() |
| `getVariableValue(name)` | Retrieve the concrete value of a variable | [src/libtriton/includes/triton/astContext.hpp:354]() |

### Usage Pattern

1. **Creation**: Symbolic variable created by symbolic engine
2. **Registration**: `initVariable()` called with name, value, and node
3. **Evaluation**: Variable node's `evaluate()` returns the registered value
4. **Update**: `updateVariable()` modifies the concrete value
5. **Query**: Nodes referencing the variable see updated values

**Sources:** [src/libtriton/includes/triton/astContext.hpp:61-62](), [src/libtriton/includes/triton/astContext.hpp:341-354]()

---

## Summary

The `AstContext` class implements a sophisticated factory pattern for AST node creation with integrated optimizations. Key design principles include:

- **Factory Pattern**: Centralized node creation with consistent initialization
- **Mode-Based Behavior**: Configurable optimizations through shared modes
- **Algebraic Simplification**: Identity and equivalence rules applied during construction
- **Constant Folding**: Automatic evaluation of concrete expressions
- **Level-Based GC**: Prevention of stack overflow in deep AST destruction
- **Weak Parent Pointers**: Bidirectional relationships without reference cycles
- **Multiple Representations**: Pluggable output formats (SMT-LIB2, Python, P-Code)
- **Variable Tracking**: Concrete value management for symbolic variables

This architecture enables Triton to build and manipulate complex symbolic expressions efficiently while maintaining memory safety and allowing user customization through configuration modes.

**Sources:** [src/libtriton/includes/triton/astContext.hpp:51-374](), [src/libtriton/ast/astContext.cpp:1-1500](), [src/libtriton/includes/triton/ast.hpp:1-850](), [src/libtriton/ast/ast.cpp:1-5000]()

---

# Page: Symbolic Simplification

# Symbolic Simplification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/examples/cpp/constraint.cpp](src/examples/cpp/constraint.cpp)
- [src/examples/cpp/simplification.cpp](src/examples/cpp/simplification.cpp)
- [src/examples/python/simplification.py](src/examples/python/simplification.py)
- [src/libtriton/ast/ast.cpp](src/libtriton/ast/ast.cpp)
- [src/libtriton/ast/astContext.cpp](src/libtriton/ast/astContext.cpp)
- [src/libtriton/ast/representations/astPythonRepresentation.cpp](src/libtriton/ast/representations/astPythonRepresentation.cpp)
- [src/libtriton/ast/representations/astSmtRepresentation.cpp](src/libtriton/ast/representations/astSmtRepresentation.cpp)
- [src/libtriton/bindings/python/namespaces/initAstNodeNamespace.cpp](src/libtriton/bindings/python/namespaces/initAstNodeNamespace.cpp)
- [src/libtriton/bindings/python/namespaces/initCallbackNamespace.cpp](src/libtriton/bindings/python/namespaces/initCallbackNamespace.cpp)
- [src/libtriton/bindings/python/objects/pyAstContext.cpp](src/libtriton/bindings/python/objects/pyAstContext.cpp)
- [src/libtriton/callbacks/callbacks.cpp](src/libtriton/callbacks/callbacks.cpp)
- [src/libtriton/engines/symbolic/symbolicSimplification.cpp](src/libtriton/engines/symbolic/symbolicSimplification.cpp)
- [src/libtriton/includes/triton/ast.hpp](src/libtriton/includes/triton/ast.hpp)
- [src/libtriton/includes/triton/astContext.hpp](src/libtriton/includes/triton/astContext.hpp)
- [src/libtriton/includes/triton/astEnums.hpp](src/libtriton/includes/triton/astEnums.hpp)
- [src/libtriton/includes/triton/astPythonRepresentation.hpp](src/libtriton/includes/triton/astPythonRepresentation.hpp)
- [src/libtriton/includes/triton/astSmtRepresentation.hpp](src/libtriton/includes/triton/astSmtRepresentation.hpp)
- [src/libtriton/includes/triton/callbacks.hpp](src/libtriton/includes/triton/callbacks.hpp)
- [src/testers/unittests/test_ast_simplification.py](src/testers/unittests/test_ast_simplification.py)
- [src/testers/unittests/test_callback.py](src/testers/unittests/test_callback.py)
- [src/testers/unittests/test_im_callback.py](src/testers/unittests/test_im_callback.py)

</details>



This page documents Triton's symbolic simplification system, which reduces the complexity of AST expressions through algebraic transformations, constant folding, and user-defined rules. Simplification occurs automatically during AST construction and can be invoked explicitly via the `simplify()` API.

For information about the AST system itself, see [AST System](#3.2). For information about the Symbolic Execution Engine that produces expressions, see [SymbolicEngine](#3.1).

## Overview

Triton's simplification system operates at multiple layers to reduce expression complexity while preserving semantic equivalence. The system applies optimizations during AST node construction and provides hooks for custom transformation rules.

**Key Simplification Layers:**

| Layer | Timing | Purpose |
|-------|--------|---------|
| Built-in Optimizations | Node construction | Algebraic identities (e.g., `x + 0 → x`) |
| Constant Folding | Node construction | Evaluate concrete sub-expressions |
| User Callbacks | On demand / Node construction | Custom transformation rules |
| Z3 Simplification | On demand | External SMT solver simplification |
| Dead Store Elimination | Basic block analysis | Remove unused assignments |

Sources: [src/libtriton/engines/symbolic/symbolicSimplification.cpp:1-325](), [src/libtriton/ast/astContext.cpp:1-850]()

## Simplification Architecture

```mermaid
graph TB
    subgraph "AST Construction"
        NodeCreation["Node Creation Request<br/>(e.g., bvadd, bvand)"]
        AstContext["AstContext Builder"]
        ModeCheck{"AST_OPTIMIZATIONS<br/>mode enabled?"}
        AlgOpt["Algebraic Optimizations<br/>(0+x→x, x&0→0, etc)"]
        NodeInit["Node::init()"]
        ConstFold{"CONSTANT_FOLDING<br/>mode enabled?"}
        EvalCheck{"isSymbolized()?"}
        FoldNode["Return Concrete BV Node"]
        
        NodeCreation --> AstContext
        AstContext --> ModeCheck
        ModeCheck -->|Yes| AlgOpt
        ModeCheck -->|No| NodeInit
        AlgOpt --> NodeInit
        NodeInit --> ConstFold
        ConstFold -->|Yes| EvalCheck
        EvalCheck -->|No| FoldNode
        EvalCheck -->|Yes| Collect
        ConstFold -->|No| Collect
        FoldNode --> Collect["collect(node)"]
    end
    
    subgraph "User Simplification"
        UserCallback["SYMBOLIC_SIMPLIFICATION<br/>Callbacks"]
        SimplifyAPI["Context::simplify(node)"]
        SymbolicSimplification["SymbolicSimplification::simplify()"]
        Worklist["Depth-first Worklist<br/>Processing"]
        CustomRules["Apply Custom Rules<br/>to Each Node"]
        
        SimplifyAPI --> SymbolicSimplification
        SymbolicSimplification --> Worklist
        Worklist --> CustomRules
        CustomRules --> UserCallback
    end
    
    subgraph "External Simplification"
        Z3Simplify["Z3 Simplification<br/>(optional)"]
        TritonToZ3["tritonToZ3()"]
        Z3Solver["Z3 ctx.simplify()"]
        Z3ToTriton["z3ToTriton()"]
        
        Z3Simplify --> TritonToZ3
        TritonToZ3 --> Z3Solver
        Z3Solver --> Z3ToTriton
    end
    
    subgraph "Basic Block Optimization"
        BBSimplify["simplify(BasicBlock)"]
        DSE["deadStoreElimination()"]
        SliceExpr["sliceExpressions()"]
        LifetimeAnalysis["Compute Expression<br/>Lifetime"]
        FilterInst["Keep Only Live<br/>Instructions"]
        
        BBSimplify --> DSE
        DSE --> SliceExpr
        SliceExpr --> LifetimeAnalysis
        LifetimeAnalysis --> FilterInst
    end
    
    Collect --> SimplifyAPI
    SimplifyAPI -.optional.-> Z3Simplify
    
    style AstContext fill:#f9f9f9,stroke:#333,stroke-width:2px
    style SymbolicSimplification fill:#f9f9f9,stroke:#333,stroke-width:2px
    style DSE fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [src/libtriton/ast/astContext.cpp:110-133](), [src/libtriton/engines/symbolic/symbolicSimplification.cpp:183-218](), [src/libtriton/engines/symbolic/symbolicSimplification.cpp:226-314]()

## Built-in Algebraic Simplifications

The `AstContext` class applies algebraic identities during node construction when the `AST_OPTIMIZATIONS` mode is enabled. These optimizations are implemented in the node builder methods.

### Common Simplification Rules

| Operation | Rule | Implementation |
|-----------|------|----------------|
| **Addition** | `0 + A → A` | [astContext.cpp:112-114]() |
| | `A + 0 → A` | [astContext.cpp:116-118]() |
| **Subtraction** | `A - 0 → A` | [astContext.cpp:597-599]() |
| | `0 - A → -A` | [astContext.cpp:601-603]() |
| | `A - A → 0` | [astContext.cpp:605-607]() |
| **Multiplication** | `0 * A → 0` | [astContext.cpp:241-243]() |
| | `A * 0 → 0` | [astContext.cpp:245-247]() |
| | `1 * A → A` | [astContext.cpp:249-251]() |
| | `A * 1 → A` | [astContext.cpp:253-255]() |
| **Bitwise AND** | `0 & A → 0` | [astContext.cpp:138-140]() |
| | `A & 0 → 0` | [astContext.cpp:142-144]() |
| | `A & -1 → A` | [astContext.cpp:146-148]() |
| | `-1 & A → A` | [astContext.cpp:150-152]() |
| | `A & A → A` | [astContext.cpp:154-156]() |
| **Bitwise OR** | `0 \| A → A` | [astContext.cpp:339-341]() |
| | `A \| 0 → A` | [astContext.cpp:343-345]() |
| | `-1 \| A → -1` | [astContext.cpp:347-349]() |
| | `A \| -1 → -1` | [astContext.cpp:351-353]() |
| | `A \| A → A` | [astContext.cpp:355-357]() |
| **Bitwise XOR** | `A ^ 0 → A` | [astContext.cpp:726-728]() |
| | `0 ^ A → A` | [astContext.cpp:730-732]() |
| | `A ^ A → 0` | [astContext.cpp:734-736]() |
| **Shift Left** | `0 << A → 0` | [astContext.cpp:517-519]() |
| | `A << 0 → A` | [astContext.cpp:521-523]() |
| | `A << B≥size → 0` | [astContext.cpp:525-527]() |
| **Logical Shift Right** | `0 >> A → 0` | [astContext.cpp:211-213]() |
| | `A >> 0 → A` | [astContext.cpp:215-217]() |
| | `A >> B≥size → 0` | [astContext.cpp:219-221]() |
| **Arithmetic Shift Right** | `0 >> A → 0` | [astContext.cpp:176-178]() |
| | `A >> 0 → A` | [astContext.cpp:180-182]() |
| **Division** | `A / 1 → A` | [astContext.cpp:477-479]() (signed) |
| | `A / 1 → A` | [astContext.cpp:636-638]() (unsigned) |
| **Extract** | `extract[high:0](A) where high+1=size → A` | [astContext.cpp:814-816]() |

Sources: [src/libtriton/ast/astContext.cpp:110-750]()

## Constant Folding

When the `CONSTANT_FOLDING` mode is enabled, Triton evaluates AST nodes that contain no symbolic variables and replaces them with concrete bitvector values.

```mermaid
graph LR
    Node["AST Node<br/>(e.g., bvadd)"]
    SymCheck{"node->isSymbolized()"}
    Evaluate["node->evaluate()"]
    CreateBV["Create BV Node<br/>with concrete value"]
    ReturnNode["Return Node<br/>Unchanged"]
    
    Node --> SymCheck
    SymCheck -->|false| Evaluate
    SymCheck -->|true| ReturnNode
    Evaluate --> CreateBV
```

**Example:**
```cpp
// With CONSTANT_FOLDING enabled
auto node = ctx.bvadd(ctx.bv(5, 32), ctx.bv(10, 32));
// Returns: bv(15, 32) - a concrete node
// Without constant folding, returns: bvadd(bv(5,32), bv(10,32))
```

The constant folding check is performed after node initialization in most node builder methods:

```cpp
if (this->modes->isModeEnabled(triton::modes::CONSTANT_FOLDING)) {
  if (node->isSymbolized() == false) {
    return this->bv(node->evaluate(), node->getBitvectorSize());
  }
}
```

Sources: [src/libtriton/ast/astContext.cpp:126-130](), [src/libtriton/ast/astContext.cpp:164-168]()

## User-Defined Simplification Callbacks

Users can register custom simplification rules via the callback system. The `SYMBOLIC_SIMPLIFICATION` callback is invoked during the `simplify()` method and applied to each node in the AST.

### Callback Registration

**C++ API:**
```cpp
triton::ast::SharedAbstractNode my_simplification(
  triton::Context& ctx, 
  const triton::ast::SharedAbstractNode& node
) {
  // Apply transformation
  if (node->getType() == triton::ast::BVXOR_NODE) {
    if (node->getChildren()[0]->equalTo(node->getChildren()[1])) {
      return ctx.getAstContext().bv(0, node->getBitvectorSize());
    }
  }
  return node; // Return unchanged if no rule applies
}

ctx.addCallback(triton::callbacks::SYMBOLIC_SIMPLIFICATION, my_simplification);
```

**Python API:**
```python
def my_simplification(ctx, node):
    if node.getType() == AST_NODE.BVXOR:
        if node.getChildren()[0].equalTo(node.getChildren()[1]):
            return ctx.getAstContext().bv(0, node.getBitvectorSize())
    return node

ctx.addCallback(CALLBACK.SYMBOLIC_SIMPLIFICATION, my_simplification)
```

Sources: [src/examples/cpp/simplification.cpp:29-43](), [src/examples/python/simplification.py:32-36]()

### Callback Processing

The `SymbolicSimplification::simplify()` method processes callbacks using a worklist strategy to avoid stack overflow on deep ASTs:

```mermaid
graph TB
    Input["Input AST Node"]
    InitCallback["Apply Callbacks to Root"]
    Worklist["Initialize Worklist<br/>with Root"]
    PopNode["Pop Node from Worklist"]
    IterChildren["For each child"]
    HasBVSize{"child->getBitvectorSize() > 0?"}
    ApplyCallback["Apply Callbacks to Child"]
    NeedsUpdate{"Node changed?"}
    SetChild["ast->setChild(index, simplified)"]
    PushWorklist["Push Child to Worklist"]
    InitParents["ast->init(true)"]
    Continue["Continue to Next Child"]
    MoreWork{"Worklist empty?"}
    Return["Return Simplified AST"]
    
    Input --> InitCallback
    InitCallback --> Worklist
    Worklist --> PopNode
    PopNode --> IterChildren
    IterChildren --> HasBVSize
    HasBVSize -->|Yes| ApplyCallback
    HasBVSize -->|No| Continue
    ApplyCallback --> SetChild
    SetChild --> NeedsUpdate
    NeedsUpdate -->|Yes| PushWorklist
    NeedsUpdate -->|No| PushWorklist
    PushWorklist --> Continue
    Continue --> IterChildren
    IterChildren -->|All children processed| NeedsUpdate
    NeedsUpdate -->|Yes| InitParents
    NeedsUpdate -->|No| MoreWork
    InitParents --> MoreWork
    MoreWork -->|No| PopNode
    MoreWork -->|Yes| Return
```

The worklist strategy prevents recursive calls and avoids stack overflow when processing large ASTs.

Sources: [src/libtriton/engines/symbolic/symbolicSimplification.cpp:183-218]()

### Example: Complex XOR Simplification

This example demonstrates a more complex rule that transforms `((A & ~B) | (~A & B))` into `(A ^ B)`:

```python
def xor_bitwise(ctx, node):
    def getNot(node):
        a = node.getChildren()[0]
        b = node.getChildren()[1]
        if a.getType() == AST_NODE.BVNOT and b.getType() != AST_NODE.BVNOT:
            return a
        if b.getType() == AST_NODE.BVNOT and a.getType() != AST_NODE.BVNOT:
            return b
        return None

    def getNonNot(node):
        a = node.getChildren()[0]
        b = node.getChildren()[1]
        if a.getType() != AST_NODE.BVNOT and b.getType() == AST_NODE.BVNOT:
            return a
        if b.getType() != AST_NODE.BVNOT and a.getType() == AST_NODE.BVNOT:
            return b
        return None

    if node.getType() == AST_NODE.BVOR:
        c1 = node.getChildren()[0]
        c2 = node.getChildren()[1]
        if c1.getType() == AST_NODE.BVAND and c2.getType() == AST_NODE.BVAND:
            c1_not = getNot(c1)
            c2_not = getNot(c2)
            c1_nonNot = getNonNot(c1)
            c2_nonNot = getNonNot(c2)
            if c1_not.equalTo(~c2_nonNot) and c2_not.equalTo(~c1_nonNot):
                return c1_nonNot ^ c2_nonNot
    return node
```

Sources: [src/examples/python/simplification.py:40-71](), [src/testers/unittests/test_ast_simplification.py:63-96]()

## Z3 Integration for Simplification

Triton can leverage the Z3 SMT solver's simplification engine by converting Triton ASTs to Z3 expressions, applying Z3's `simplify()`, and converting back.

### Using Z3 Simplification

**Python Example:**
```python
# Enable Z3 simplification
var = ctx.newSymbolicVariable(8)
a = ctx.getAstContext().variable(var)
b = bv(0x38, 8)
c = bv(0xde, 8)
d = bv(0x4f, 8)
e = a * ((b & c) | d)

# Without Z3: (bvmul SymVar_0 (bvor (bvand (_ bv56 8) (_ bv222 8)) (_ bv79 8)))
# With Z3:
f = ctx.simplify(e, usingZ3=True)
# Result: (bvmul (_ bv95 8) SymVar_0)
```

**Note:** Z3 simplification may produce results that are semantically equivalent but less human-readable. Z3 performs bit-level transformations that can be more aggressive than Triton's algebraic rules.

Sources: [src/libtriton/engines/symbolic/symbolicSimplification.cpp:20-156]() (documentation)

## Dead Store Elimination

Dead store elimination is a basic-block optimization that removes instructions whose results are never used. This optimization operates at the instruction level rather than the AST node level.

### Algorithm Overview

```mermaid
graph TB
    Input["Input BasicBlock"]
    TempCtx["Create Temporary<br/>TritonContext"]
    SyncState["Sync Concrete State"]
    Process["Process Block"]
    GetSymRegs["Get Symbolic Registers"]
    GetSymMem["Get Symbolic Memory"]
    SliceRegs["For each sym register:<br/>sliceExpressions()"]
    SliceMem["For each sym memory:<br/>sliceExpressions()"]
    Lifetime["Build Lifetime Map<br/>(expr_id → expr)"]
    KeepLEA["Keep Instructions for<br/>Memory Address Computation"]
    ExtractInst["Extract Origin Instructions<br/>from Live Expressions"]
    SortInst["Sort by Address"]
    Padding{"padding=true?"}
    InsertNOP["Insert NOP Instructions<br/>for gaps"]
    BuildOutput["Build Output BasicBlock"]
    Return["Return Optimized Block"]
    
    Input --> TempCtx
    TempCtx --> SyncState
    SyncState --> Process
    Process --> GetSymRegs
    Process --> GetSymMem
    GetSymRegs --> SliceRegs
    GetSymMem --> SliceMem
    SliceRegs --> Lifetime
    SliceMem --> Lifetime
    Lifetime --> KeepLEA
    KeepLEA --> ExtractInst
    ExtractInst --> SortInst
    SortInst --> Padding
    Padding -->|Yes| InsertNOP
    Padding -->|No| BuildOutput
    InsertNOP --> BuildOutput
    BuildOutput --> Return
```

### Implementation Details

The `deadStoreElimination()` method creates a temporary `TritonContext`, processes the input block, and computes which expressions are "alive" by:

1. **Collecting live expressions** from symbolic registers and memory
2. **Slicing dependencies** using `sliceExpressions()` to find all expressions that contribute to live values
3. **Preserving LEA computations** for memory access address calculations
4. **Filtering instructions** that produce only dead expressions

The method maintains instruction address ordering and optionally inserts NOP instructions to preserve the original address space.

Sources: [src/libtriton/engines/symbolic/symbolicSimplification.cpp:226-314]()

### Example Usage

**C++ API:**
```cpp
triton::arch::BasicBlock block;
// ... add instructions to block ...

// Simplify with dead store elimination
auto optimized = ctx.simplify(block, /* padding */ false);
```

**Python API:**
```python
block = BasicBlock()
# ... add instructions to block ...

optimized = ctx.simplify(block, padding=False)
```

Sources: [src/libtriton/engines/symbolic/symbolicSimplification.cpp:221-223]()

## Configuration Modes

Simplification behavior is controlled by two mode flags in the `TritonContext`:

| Mode | Default | Purpose |
|------|---------|---------|
| `AST_OPTIMIZATIONS` | Enabled | Apply built-in algebraic simplifications during node construction |
| `CONSTANT_FOLDING` | Enabled | Replace concrete sub-expressions with bitvector values |

**Enabling/Disabling Modes:**

```cpp
// C++
ctx.setMode(triton::modes::AST_OPTIMIZATIONS, true);
ctx.setMode(triton::modes::CONSTANT_FOLDING, false);
```

```python
# Python
ctx.setMode(MODE.AST_OPTIMIZATIONS, True)
ctx.setMode(MODE.CONSTANT_FOLDING, False)
```

Sources: [src/libtriton/ast/astContext.cpp:23-25](), [src/libtriton/ast/astContext.cpp:111-119]()

## API Reference

### TritonContext Methods

| Method | Description |
|--------|-------------|
| `simplify(node)` | Apply user callbacks to simplify an AST node |
| `simplify(block, padding)` | Apply dead store elimination to a basic block |
| `addCallback(SYMBOLIC_SIMPLIFICATION, callback)` | Register a simplification callback |
| `removeCallback(SYMBOLIC_SIMPLIFICATION, callback)` | Unregister a simplification callback |
| `clearCallbacks()` | Remove all registered callbacks |

### AstContext Methods

All node builder methods (`bvadd()`, `bvand()`, `bvxor()`, etc.) automatically apply built-in simplifications and constant folding based on the current mode settings.

Sources: [src/libtriton/engines/symbolic/symbolicSimplification.cpp:183-223](), [src/libtriton/callbacks/callbacks.cpp:78-88]()

## Best Practices

1. **Layer simplifications**: Use built-in optimizations for simple algebraic rules, callbacks for domain-specific patterns, and Z3 for complex reductions
2. **Test equivalence**: Always verify that simplifications preserve semantic equivalence using `ctx.isSat(lnot(original == simplified))`
3. **Avoid infinite loops**: Ensure callback transformations terminate (don't create cycles)
4. **Mind performance**: Callbacks are invoked frequently; keep them efficient
5. **Return unchanged nodes**: Always return the original node if no rule applies
6. **Consider readability**: Z3 simplifications may be mathematically optimal but less human-readable

Sources: [src/testers/unittests/test_ast_simplification.py:155-159](), [src/examples/python/simplification.py:74-112]()

---

# Page: Taint Engine

# Taint Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.build_number](.build_number)
- [src/libtriton/arch/x86/x86Semantics.cpp](src/libtriton/arch/x86/x86Semantics.cpp)
- [src/libtriton/bindings/python/modules/tritonCallbacks.cpp](src/libtriton/bindings/python/modules/tritonCallbacks.cpp)
- [src/libtriton/bindings/python/objects/pyTritonContext.cpp](src/libtriton/bindings/python/objects/pyTritonContext.cpp)
- [src/libtriton/engines/symbolic/symbolicEngine.cpp](src/libtriton/engines/symbolic/symbolicEngine.cpp)
- [src/libtriton/includes/triton/pythonObjects.hpp](src/libtriton/includes/triton/pythonObjects.hpp)
- [src/libtriton/includes/triton/symbolicEngine.hpp](src/libtriton/includes/triton/symbolicEngine.hpp)
- [src/libtriton/includes/triton/x86Semantics.hpp](src/libtriton/includes/triton/x86Semantics.hpp)
- [src/testers/x86/unicorn_test_x86.py](src/testers/x86/unicorn_test_x86.py)

</details>



## Purpose and Scope

The Taint Engine is Triton's data flow tracking system that monitors how data propagates through instructions by marking memory locations and registers as "tainted" or "untainted". This system enables analysts to track the influence of untrusted or interesting data as it flows through program execution, making it essential for vulnerability analysis, information flow tracking, and input validation.

For information about symbolic execution and constraint solving, see [SymbolicEngine](#3.1). For AST representation and manipulation, see [AST System](#3.2).

---

## Taint Analysis Fundamentals

Taint analysis tracks whether data derived from specific sources (typically untrusted input) can influence program behavior. The Taint Engine marks CPU state elements as either:

- **Tainted**: Data influenced by tainted sources
- **Untainted**: Data not influenced by tainted sources (concrete/trusted)

The engine propagates taint information through instruction semantics, enabling analysts to answer questions like "can user input influence this memory write?" or "which registers are affected by this network packet?"

**Sources:** [pyTritonContext.cpp:398-459]()

---

## Architecture and Integration

The Taint Engine integrates tightly with Triton's instruction processing pipeline:

```mermaid
graph TB
    subgraph "Instruction Processing"
        Inst["Instruction Object"]
        IrBuilder["IR Builder"]
        Semantics["Architecture Semantics<br/>(x86Semantics, etc.)"]
    end
    
    subgraph "Taint Engine Components"
        TaintEngine["TaintEngine"]
        TaintedRegs["Tainted Registers<br/>Map: register_e → bool"]
        TaintedMem["Tainted Memory<br/>Map: address → bool"]
    end
    
    subgraph "Operations"
        TaintAssign["taintAssignment()<br/>dst = src_taint"]
        TaintUnion["taintUnion()<br/>dst = dst_taint | src_taint"]
        SetTaint["setTaint*()<br/>Explicit taint"]
        QueryTaint["isTainted()<br/>Query status"]
    end
    
    subgraph "Related Systems"
        SymEngine["Symbolic Engine<br/>Expression tracking"]
        Architecture["Architecture<br/>CPU State"]
    end
    
    Inst --> IrBuilder
    IrBuilder --> Semantics
    Semantics --> TaintEngine
    Semantics --> Architecture
    
    TaintEngine --> TaintedRegs
    TaintEngine --> TaintedMem
    
    TaintEngine --> TaintAssign
    TaintEngine --> TaintUnion
    TaintEngine --> SetTaint
    TaintEngine --> QueryTaint
    
    TaintEngine -.propagates with.-> SymEngine
    TaintEngine -.reads state from.-> Architecture
```

**Sources:** [x86Semantics.hpp:56](), [x86Semantics.cpp:425-444](), [pyTritonContext.cpp:398-459]()

---

## Taint Propagation Semantics

The Taint Engine supports two fundamental propagation models:

### Assignment Semantics

**Operation**: `taintAssignment(dst, src)`

The destination is tainted **only if** the source is tainted. Otherwise, the destination is untainted.

| Source Taint | Destination Result |
|--------------|-------------------|
| Tainted      | Tainted           |
| Untainted    | Untainted         |

**Typical Use**: Direct data movement operations like `MOV`, where the destination completely replaces its value with the source.

### Union Semantics

**Operation**: `taintUnion(dst, src)`

The destination is tainted **if either** the destination or source is tainted.

| Destination Taint | Source Taint | Result  |
|-------------------|--------------|---------|
| Untainted         | Untainted    | Untainted |
| Tainted           | Untainted    | Tainted   |
| Untainted         | Tainted      | Tainted   |
| Tainted           | Tainted      | Tainted   |

**Typical Use**: Operations that combine values like `ADD`, `XOR`, `AND`, where both operands influence the result.

**Sources:** [pyTritonContext.cpp:398-450]()

---

## Taint Operations Overview

```mermaid
graph LR
    subgraph "Taint State"
        MemTaint["Memory Taint<br/>address → bool"]
        RegTaint["Register Taint<br/>register → bool"]
    end
    
    subgraph "Propagation Operations"
        Assign["taintAssignment<br/>dst = src_taint"]
        Union["taintUnion<br/>dst = dst|src"]
    end
    
    subgraph "Explicit Operations"
        SetTaint["taintMemory()<br/>taintRegister()"]
        UnsetTaint["untaintMemory()<br/>untaintRegister()"]
        SetFlag["setTaintMemory()<br/>setTaintRegister()"]
    end
    
    subgraph "Query Operations"
        IsTainted["isMemoryTainted()<br/>isRegisterTainted()"]
        GetTainted["getTaintedMemory()<br/>getTaintedRegisters()<br/>getTaintedSymbolicExpressions()"]
    end
    
    Assign --> MemTaint
    Assign --> RegTaint
    Union --> MemTaint
    Union --> RegTaint
    
    SetTaint --> MemTaint
    SetTaint --> RegTaint
    UnsetTaint --> MemTaint
    UnsetTaint --> RegTaint
    SetFlag --> MemTaint
    SetFlag --> RegTaint
    
    IsTainted -.queries.-> MemTaint
    IsTainted -.queries.-> RegTaint
    GetTainted -.queries.-> MemTaint
    GetTainted -.queries.-> RegTaint
```

**Sources:** [pyTritonContext.cpp:398-459](), [pyTritonContext.cpp:223-230](), [pyTritonContext.cpp:254-269]()

---

## API Reference

### Propagation Methods

The Taint Engine provides propagation methods for all operand combinations:

#### Assignment Operations

| Method | Description | Return Value |
|--------|-------------|--------------|
| `taintAssignment(MemoryAccess memDst, Immediate immSrc)` | Untaints memory (immediates are concrete) | `bool` - taint status of `memDst` |
| `taintAssignment(MemoryAccess memDst, MemoryAccess memSrc)` | Propagates taint from memory to memory | `bool` - taint status of `memDst` |
| `taintAssignment(MemoryAccess memDst, Register regSrc)` | Propagates taint from register to memory | `bool` - taint status of `memDst` |
| `taintAssignment(Register regDst, Immediate immSrc)` | Untaints register (immediates are concrete) | `bool` - taint status of `regDst` |
| `taintAssignment(Register regDst, MemoryAccess memSrc)` | Propagates taint from memory to register | `bool` - taint status of `regDst` |
| `taintAssignment(Register regDst, Register regSrc)` | Propagates taint from register to register | `bool` - taint status of `regDst` |

#### Union Operations

| Method | Description | Return Value |
|--------|-------------|--------------|
| `taintUnion(MemoryAccess memDst, Immediate immSrc)` | No change (immediates don't add taint) | `bool` - taint status of `memDst` |
| `taintUnion(MemoryAccess memDst, MemoryAccess memSrc)` | Unions taint from memory to memory | `bool` - taint status of `memDst` |
| `taintUnion(MemoryAccess memDst, Register regSrc)` | Unions taint from register to memory | `bool` - taint status of `memDst` |
| `taintUnion(Register regDst, Immediate immSrc)` | No change (immediates don't add taint) | `bool` - taint status of `regDst` |
| `taintUnion(Register regDst, MemoryAccess memSrc)` | Unions taint from memory to register | `bool` - taint status of `regDst` |
| `taintUnion(Register regDst, Register regSrc)` | Unions taint from register to register | `bool` - taint status of `regDst` |

**Sources:** [pyTritonContext.cpp:398-450]()

### Explicit Taint Control

| Method | Description | Return Value |
|--------|-------------|--------------|
| `taintMemory(integer addr)` | Marks memory address as tainted | `bool` - `True` if now tainted |
| `taintMemory(MemoryAccess mem)` | Marks memory area as tainted | `bool` - `True` if now tainted |
| `taintRegister(Register reg)` | Marks register as tainted | `bool` - `True` if now tainted |
| `untaintMemory(integer addr)` | Marks memory address as untainted | `bool` - `True` if still tainted |
| `untaintMemory(MemoryAccess mem)` | Marks memory area as untainted | `bool` - `True` if still tainted |
| `untaintRegister(Register reg)` | Marks register as untainted | `bool` - `True` if still tainted |
| `setTaintMemory(MemoryAccess mem, bool flag)` | Sets memory taint to specific state | `bool` - resulting taint status |
| `setTaintRegister(Register reg, bool flag)` | Sets register taint to specific state | `bool` - resulting taint status |

**Sources:** [pyTritonContext.cpp:420-427](), [pyTritonContext.cpp:451-458](), [pyTritonContext.cpp:366-370]()

### Query Methods

| Method | Description | Return Value |
|--------|-------------|--------------|
| `isMemoryTainted(integer addr)` | Checks if memory address is tainted | `bool` |
| `isMemoryTainted(MemoryAccess mem)` | Checks if memory area is tainted | `bool` |
| `isRegisterTainted(Register reg)` | Checks if register is tainted | `bool` |
| `getTaintedMemory()` | Returns all tainted memory addresses | `[integer, ...]` |
| `getTaintedRegisters()` | Returns all tainted registers | `[Register, ...]` |
| `getTaintedSymbolicExpressions()` | Returns all tainted symbolic expressions | `[SymbolicExpression, ...]` |

**Sources:** [pyTritonContext.cpp:223-230](), [pyTritonContext.cpp:254-269]()

---

## Integration with Instruction Semantics

The Taint Engine operates alongside the Symbolic Engine during instruction processing. Each architecture-specific semantic handler determines the appropriate taint propagation:

```mermaid
graph TB
    subgraph "Instruction Semantics Example: ADD"
        AddInst["ADD RAX, RBX"]
        ReadOps["Read Operands:<br/>RAX (reg)<br/>RBX (reg)"]
        CheckTaint["Check Taint:<br/>isRegisterTainted(RAX)<br/>isRegisterTainted(RBX)"]
        PropTaint["Propagate Taint:<br/>taintUnion(RAX, RBX)"]
        WriteResult["Write Result:<br/>RAX = RAX + RBX"]
    end
    
    subgraph "Instruction Semantics Example: MOV"
        MovInst["MOV [RDI], RSI"]
        MovRead["Read Operands:<br/>[RDI] (mem)<br/>RSI (reg)"]
        MovCheck["Check Taint:<br/>isRegisterTainted(RSI)"]
        MovProp["Propagate Taint:<br/>taintAssignment([RDI], RSI)"]
        MovWrite["Write Result:<br/>[RDI] = RSI"]
    end
    
    AddInst --> ReadOps --> CheckTaint --> PropTaint --> WriteResult
    MovInst --> MovRead --> MovCheck --> MovProp --> MovWrite
    
    style PropTaint fill:#f9f9f9
    style MovProp fill:#f9f9f9
```

The semantic handler for each instruction calls the appropriate taint method (`taintAssignment` or `taintUnion`) based on the instruction's data flow semantics.

**Sources:** [x86Semantics.cpp:425-444]()

---

## Relationship with Symbolic Expressions

The Taint Engine and Symbolic Engine maintain parallel state. A symbolic expression can be marked as tainted, establishing the relationship:

```mermaid
graph LR
    subgraph "Symbolic State"
        SymExpr["SymbolicExpression<br/>ID: 42<br/>AST: bvadd(ref!10, ref!11)"]
        TaintFlag["isTainted: bool"]
    end
    
    subgraph "Taint State"
        RegTaint["Register Taint<br/>RAX → tainted"]
        MemTaint["Memory Taint<br/>0x400000 → tainted"]
    end
    
    subgraph "Query"
        GetTaintedExprs["getTaintedSymbolicExpressions()"]
    end
    
    SymExpr --> TaintFlag
    RegTaint -.influences.-> TaintFlag
    MemTaint -.influences.-> TaintFlag
    
    GetTaintedExprs -.returns.-> SymExpr
```

When a register or memory location is tainted, any symbolic expression assigned to that location is also marked as tainted. This allows analysts to identify which symbolic expressions are influenced by tainted data.

**Sources:** [pyTritonContext.cpp:229-230]()

---

## Usage Example

A typical taint analysis workflow:

```python
from triton import TritonContext, ARCH, MemoryAccess, Instruction

# Initialize context
ctx = TritonContext(ARCH.X86_64)

# Mark input source as tainted (e.g., user-controlled buffer)
input_addr = 0x400000
ctx.taintMemory(MemoryAccess(input_addr, 8))

# Process instructions
inst1 = Instruction(b"\x48\x8b\x04\x25\x00\x00\x40\x00")  # mov rax, [0x400000]
ctx.processing(inst1)

# Check if RAX is now tainted
if ctx.isRegisterTainted(ctx.registers.rax):
    print("RAX is tainted by user input")

# Process an operation
inst2 = Instruction(b"\x48\x01\xd8")  # add rax, rbx
ctx.processing(inst2)

# RAX remains tainted if either RAX or RBX was tainted (union semantics)

# Query all tainted registers
tainted_regs = ctx.getTaintedRegisters()
print(f"Tainted registers: {[r.getName() for r in tainted_regs]}")

# Query all tainted symbolic expressions
tainted_exprs = ctx.getTaintedSymbolicExpressions()
for expr in tainted_exprs:
    print(f"Tainted expression #{expr.getId()}: {expr.getComment()}")
```

**Sources:** [pyTritonContext.cpp:398-459]()

---

## Implementation Notes

### Operand Type Handling

Immediate operands are always treated as untainted (concrete values). When an immediate is involved in a taint operation:

- **Assignment**: Destination becomes untainted (concrete value assigned)
- **Union**: Destination taint unchanged (adding concrete value doesn't introduce taint)

### Memory Granularity

Taint is tracked at byte granularity. Operations on multi-byte memory regions (e.g., `MemoryAccess(addr, 4)`) apply taint operations to all constituent bytes.

### Register Hierarchies

Taint operations on sub-registers affect the parent register. For example, tainting `AL` (8-bit) also affects `RAX` (64-bit). The architecture layer manages these relationships.

**Sources:** [pyTritonContext.cpp:398-450]()

---

## Performance Considerations

The Taint Engine maintains lightweight boolean state (tainted/untainted) for each memory location and register. Key performance characteristics:

- **Space**: One bit per memory byte, one bit per register
- **Time**: Constant-time taint queries and updates
- **Overhead**: Minimal compared to symbolic execution

The engine's efficiency makes it suitable for large-scale program analysis where full symbolic execution might be too expensive.

**Sources:** [x86Semantics.hpp:56](), [x86Semantics.cpp:425-444]()

---

# Page: Solver Engine

# Solver Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/libtriton/ast/ast.cpp](src/libtriton/ast/ast.cpp)
- [src/libtriton/ast/astContext.cpp](src/libtriton/ast/astContext.cpp)
- [src/libtriton/ast/representations/astPythonRepresentation.cpp](src/libtriton/ast/representations/astPythonRepresentation.cpp)
- [src/libtriton/ast/representations/astSmtRepresentation.cpp](src/libtriton/ast/representations/astSmtRepresentation.cpp)
- [src/libtriton/bindings/python/modules/tritonCallbacks.cpp](src/libtriton/bindings/python/modules/tritonCallbacks.cpp)
- [src/libtriton/bindings/python/namespaces/initAstNodeNamespace.cpp](src/libtriton/bindings/python/namespaces/initAstNodeNamespace.cpp)
- [src/libtriton/bindings/python/objects/pyAstContext.cpp](src/libtriton/bindings/python/objects/pyAstContext.cpp)
- [src/libtriton/bindings/python/objects/pyTritonContext.cpp](src/libtriton/bindings/python/objects/pyTritonContext.cpp)
- [src/libtriton/engines/symbolic/symbolicEngine.cpp](src/libtriton/engines/symbolic/symbolicEngine.cpp)
- [src/libtriton/includes/triton/ast.hpp](src/libtriton/includes/triton/ast.hpp)
- [src/libtriton/includes/triton/astContext.hpp](src/libtriton/includes/triton/astContext.hpp)
- [src/libtriton/includes/triton/astEnums.hpp](src/libtriton/includes/triton/astEnums.hpp)
- [src/libtriton/includes/triton/astPythonRepresentation.hpp](src/libtriton/includes/triton/astPythonRepresentation.hpp)
- [src/libtriton/includes/triton/astSmtRepresentation.hpp](src/libtriton/includes/triton/astSmtRepresentation.hpp)
- [src/libtriton/includes/triton/pythonObjects.hpp](src/libtriton/includes/triton/pythonObjects.hpp)
- [src/libtriton/includes/triton/symbolicEngine.hpp](src/libtriton/includes/triton/symbolicEngine.hpp)

</details>



The Solver Engine is a core component of Triton that provides an interface for constraint solving by leveraging SMT (Satisfiability Modulo Theories) solvers like Z3 and Bitwuzla. It enables Triton to determine if a symbolic expression can be satisfied, retrieve concrete values (models) for variables in constraints, and perform simplification of symbolic expressions.

For information about symbolic expressions and the AST system that represents them, see [AST System](#3.2). For information about managing symbolic variables and expressions, see [SymbolicEngine](#3.1).

## Architecture

The Solver Engine follows a modular design with a central `SolverEngine` class that delegates to specific solver implementations through a common interface. This design allows Triton to support multiple SMT solvers while providing a unified API for users.

```mermaid
classDiagram
    class SolverEngine {
        -solver_e kind
        -unique_ptr<SolverInterface> solver
        +getSolver(): solver_e
        +getSolverInstance(): SolverInterface*
        +setSolver(solver_e): void
        +setCustomSolver(SolverInterface*): void
        +isValid(): bool
        +getModel(node): Map<usize, SolverModel>
        +getModels(node, limit): Vector<Map<usize, SolverModel>>
        +isSat(node): bool
        +getName(): string
        +setTimeout(ms): void
        +setMemoryLimit(mem): void
    }
    
    class SolverInterface {
        <<interface>>
        +getModel(node): Map<usize, SolverModel>
        +getModels(node, limit): Vector<Map<usize, SolverModel>>
        +isSat(node): bool
        +getName(): string
        +setTimeout(ms): void
        +setMemoryLimit(mem): void
    }
    
    class Z3Solver {
        -timeout: uint32
        -memoryLimit: uint32
        +getModel(node): Map<usize, SolverModel>
        +getModels(node, limit): Vector<Map<usize, SolverModel>>
        +isSat(node): bool
        +simplify(node): SharedAbstractNode
        +evaluate(node): uint512
        +getName(): string
        +setTimeout(ms): void
        +setMemoryLimit(mem): void
    }
    
    class BitwuzlaSolver {
        -timeout: uint32
        -memoryLimit: uint32
        +getModel(node): Map<usize, SolverModel>
        +getModels(node, limit): Vector<Map<usize, SolverModel>>
        +isSat(node): bool
        +simplify(node): SharedAbstractNode
        +evaluate(node): uint512
        +getName(): string
        +setTimeout(ms): void
        +setMemoryLimit(mem): void
    }
    
    SolverInterface <|-- Z3Solver
    SolverInterface <|-- BitwuzlaSolver
    SolverEngine --> SolverInterface
```

Sources: [src/libtriton/includes/triton/solverEngine.hpp](), [src/libtriton/includes/triton/solverInterface.hpp](), [src/libtriton/includes/triton/z3Solver.hpp]()

The Solver Engine integrates with other key components of Triton:

```mermaid
flowchart TD
    subgraph "User API"
        TritonContext["TritonContext"]
    end
    
    subgraph "Solver System"
        SolverEngine["SolverEngine"]
        SolverInterface["SolverInterface"]
        Z3Solver["Z3Solver"]
        BitwuzlaSolver["BitwuzlaSolver"]
        SolverModels["SolverModel"]
    end
    
    subgraph "AST System"
        AstContext["AstContext"]
        AbstractNode["AbstractNode"]
        TritonToZ3["TritonToZ3"]
        Z3ToTriton["Z3ToTriton"]
    end
    
    subgraph "External Libraries"
        Z3["Z3 Library"]
        Bitwuzla["Bitwuzla Library"]
    end
    
    TritonContext --> SolverEngine
    SolverEngine --> SolverInterface
    SolverInterface <-- "implements" --> Z3Solver
    SolverInterface <-- "implements" --> BitwuzlaSolver
    Z3Solver --> TritonToZ3
    Z3Solver --> Z3ToTriton
    Z3Solver --> Z3
    BitwuzlaSolver --> Bitwuzla
    TritonToZ3 --> AbstractNode
    Z3ToTriton --> AbstractNode
    AstContext --> AbstractNode
```

Sources: [src/libtriton/engines/solver/solverEngine.cpp](), [src/libtriton/engines/solver/z3/z3Solver.cpp]()

## Solver Interface

The `SolverInterface` is an abstract class that defines the contract for all solver implementations. This interface allows Triton to work with different solvers in a uniform way and makes it possible to add new solvers without modifying existing code.

### Key Methods

| Method | Purpose |
|--------|---------|
| `getModel(node)` | Finds a solution that makes the constraint true |
| `getModels(node, limit)` | Finds multiple solutions (up to `limit`) |
| `isSat(node)` | Checks if the constraint is satisfiable |
| `getName()` | Returns the solver name |
| `setTimeout(ms)` | Sets solver timeout in milliseconds |
| `setMemoryLimit(mem)` | Sets memory limit in megabytes |

Sources: [src/libtriton/includes/triton/solverInterface.hpp:45-78]()

### Custom Solvers

Triton allows users to implement and register custom solvers by creating a class that implements the `SolverInterface` and then registering it with the `SolverEngine` using `setCustomSolver()`.

```cpp
// Example of registering a custom solver
MyCustomSolver* customSolver = new MyCustomSolver();
context.setSolverEngine(triton::engines::solver::SOLVER_CUSTOM);
context.setCustomSolver(customSolver);
```

Sources: [src/libtriton/engines/solver/solverEngine.cpp:71-80]()

## Supported Solvers

Triton currently supports two SMT solvers:

### Z3 Solver

Z3 is a high-performance theorem prover developed by Microsoft Research. It provides comprehensive support for bitvectors, arrays, and other theories required for binary analysis.

Key features of the Z3 integration:
- Conversion between Triton AST and Z3 expressions
- Support for multiple models generation
- Expression simplification
- Timeout and memory limit configuration

Sources: [src/libtriton/engines/solver/z3/z3Solver.cpp]()

### Bitwuzla Solver

Bitwuzla is a modern SMT solver specialized in bit-vectors, floating-point arithmetic, and arrays. It's designed to be efficient and competitive in SMT competitions.

Sources: Files related to Bitwuzla were not provided in the context, but based on the source code mentions, it follows a similar implementation pattern as Z3.

### Solver Selection

The solver can be selected during initialization or changed at runtime:

```cpp
// At initialization
TritonContext ctx;
ctx.setSolver(SOLVER.Z3);  // or SOLVER.BITWUZLA

// Or later
ctx.setSolver(SOLVER.BITWUZLA);
```

By default, Triton will use Z3 if available, otherwise Bitwuzla if available.

Sources: [src/libtriton/engines/solver/solverEngine.cpp:18-25]()

## Operation Flow

The following sequence diagram illustrates the typical flow of a constraint solving operation:

```mermaid
sequenceDiagram
    participant User
    participant TritonContext
    participant SolverEngine
    participant Z3Solver
    participant Z3Library
    
    User->>TritonContext: isSat(constraint)
    TritonContext->>SolverEngine: isSat(constraint)
    SolverEngine->>Z3Solver: isSat(constraint)
    Z3Solver->>Z3Solver: Convert Triton AST to Z3 expressions
    Z3Solver->>Z3Library: Create solver
    Z3Solver->>Z3Library: Add expression
    Z3Solver->>Z3Library: Set timeout and memory limits
    Z3Solver->>Z3Library: Check satisfiability
    Z3Library-->>Z3Solver: Return result
    Z3Solver-->>SolverEngine: Return result
    SolverEngine-->>TritonContext: Return result
    TritonContext-->>User: Return result
```

Sources: [src/libtriton/engines/solver/z3/z3Solver.cpp:168-225]()

## Key Operations

### Checking Satisfiability

The `isSat` method determines if a symbolic constraint can be satisfied:

```cpp
triton::ast::SharedAbstractNode constraint = ...;
bool sat = ctx.isSat(constraint);
```

Implementation flow:
1. The constraint is converted to the solver's native format
2. The solver attempts to find a solution
3. A boolean result is returned (true if satisfiable)

Sources: [src/libtriton/engines/solver/z3/z3Solver.cpp:168-225]()

### Getting Models

The `getModel` method returns a concrete solution for a constraint:

```cpp
triton::ast::SharedAbstractNode constraint = ...;
auto model = ctx.getModel(constraint);
```

Implementation flow:
1. The constraint is converted to the solver's native format
2. The solver solves the constraint
3. If satisfiable, a model containing concrete values for each symbolic variable is returned

Sources: [src/libtriton/engines/solver/z3/z3Solver.cpp:228-237]()

### Getting Multiple Models

The `getModels` method returns multiple solutions for a constraint:

```cpp
triton::ast::SharedAbstractNode constraint = ...;
triton::uint32 limit = 10;
auto models = ctx.getModels(constraint, limit);
```

Implementation flow:
1. The constraint is converted to the solver's native format
2. The solver solves the constraint
3. For each found solution, values are recorded
4. The solver adds a constraint to exclude the found solution
5. The process repeats until the limit is reached or no more solutions exist

Sources: [src/libtriton/engines/solver/z3/z3Solver.cpp:42-165]()

### Evaluation and Simplification

Triton can also use the solver to evaluate and simplify expressions:

```cpp
// Evaluate an expression to a concrete value
triton::uint512 value = ctx.evaluateAstViaSolver(expression);

// Simplify an expression
auto simplified = ctx.simplify(expression, true);
```

Sources: [src/libtriton/engines/solver/z3/z3Solver.cpp:240-286]()

## Status Handling

Solver operations can return different status codes to indicate the result:

| Status | Description |
|--------|-------------|
| `SAT` | The constraint is satisfiable |
| `UNSAT` | The constraint is unsatisfiable |
| `TIMEOUT` | The solver exceeded the time limit |
| `OUTOFMEM` | The solver exceeded the memory limit |
| `UNKNOWN` | The solver could not determine satisfiability |

```cpp
triton::engines::solver::status_e status;
bool result = ctx.isSat(constraint, &status);
if (status == triton::engines::solver::TIMEOUT) {
    // Handle timeout
}
```

Sources: [src/libtriton/includes/triton/solverEnums.hpp:50-57](), [src/libtriton/engines/solver/z3/z3Solver.cpp:289-313]()

## Solver Configuration

### Timeouts

To prevent the solver from running indefinitely on complex constraints, you can set a timeout:

```cpp
// Set a default timeout for all solver calls
ctx.setSolverTimeout(10000);  // 10 seconds

// Set a timeout for a specific call
status_e status;
ctx.isSat(constraint, &status, 5000);  // 5 seconds
```

Sources: [src/libtriton/engines/solver/solverEngine.cpp:118-122](), [src/libtriton/engines/solver/z3/z3Solver.cpp:321-323]()

### Memory Limits

You can also set memory limits to prevent the solver from consuming too much memory:

```cpp
// Set a memory limit in megabytes
ctx.setSolverMemoryLimit(4096);  // 4 GB
```

Sources: [src/libtriton/engines/solver/solverEngine.cpp:125-129](), [src/libtriton/engines/solver/z3/z3Solver.cpp:326-328]()

## Testing and Validation

Triton includes extensive testing of the Solver Engine to ensure correct operation and compatibility between different solvers:

1. AST conversion tests verify that expressions are correctly translated between Triton and solver-specific formats
2. Evaluation tests verify that solver evaluations match Triton's built-in evaluator
3. Simplification tests ensure that expressions are simplified correctly

```python
# Example test checking AST operations with Z3 and Bitwuzla
def test_binop_z3(self):
    if 'Z3' in dir(SOLVER):
        self.ctx.setSolver(SOLVER.Z3)
        self.do_test_binop()

def test_binop_bitwuzla(self):
    if 'BITWUZLA' in dir(SOLVER):
        self.ctx.setSolver(SOLVER.BITWUZLA)
        self.do_test_binop()
```

Sources: [src/testers/unittests/test_ast_conversion.py](), [src/testers/unittests/test_ast_eval.py]()

## Summary

The Solver Engine is a critical component of Triton that enables symbolic constraint solving through integration with SMT solvers. It provides a flexible and extensible architecture that allows Triton to leverage different solvers while maintaining a consistent API. The Solver Engine supports operations like satisfiability checking, model generation, and expression simplification, with configurable timeout and memory limits to handle complex constraints efficiently.

---

# Page: Python API

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/libtriton/bindings/python/modules/tritonCallbacks.cpp](src/libtriton/bindings/python/modules/tritonCallbacks.cpp)
- [src/libtriton/bindings/python/objects/pyAstNode.cpp](src/libtriton/bindings/python/objects/pyAstNode.cpp)
- [src/libtriton/bindings/python/objects/pyBitsVector.cpp](src/libtriton/bindings/python/objects/pyBitsVector.cpp)
- [src/libtriton/bindings/python/objects/pyImmediate.cpp](src/libtriton/bindings/python/objects/pyImmediate.cpp)
- [src/libtriton/bindings/python/objects/pyInstruction.cpp](src/libtriton/bindings/python/objects/pyInstruction.cpp)
- [src/libtriton/bindings/python/objects/pyMemoryAccess.cpp](src/libtriton/bindings/python/objects/pyMemoryAccess.cpp)
- [src/libtriton/bindings/python/objects/pyPathConstraint.cpp](src/libtriton/bindings/python/objects/pyPathConstraint.cpp)
- [src/libtriton/bindings/python/objects/pyRegister.cpp](src/libtriton/bindings/python/objects/pyRegister.cpp)
- [src/libtriton/bindings/python/objects/pySolverModel.cpp](src/libtriton/bindings/python/objects/pySolverModel.cpp)
- [src/libtriton/bindings/python/objects/pySymbolicExpression.cpp](src/libtriton/bindings/python/objects/pySymbolicExpression.cpp)
- [src/libtriton/bindings/python/objects/pySymbolicVariable.cpp](src/libtriton/bindings/python/objects/pySymbolicVariable.cpp)
- [src/libtriton/bindings/python/objects/pyTritonContext.cpp](src/libtriton/bindings/python/objects/pyTritonContext.cpp)
- [src/libtriton/engines/symbolic/symbolicEngine.cpp](src/libtriton/engines/symbolic/symbolicEngine.cpp)
- [src/libtriton/includes/triton/pythonObjects.hpp](src/libtriton/includes/triton/pythonObjects.hpp)
- [src/libtriton/includes/triton/symbolicEngine.hpp](src/libtriton/includes/triton/symbolicEngine.hpp)

</details>



## Overview

This page provides detailed documentation on Triton's Python API, which offers a high-level interface to Triton's dynamic binary analysis framework. The Python bindings allow users to leverage Triton's powerful capabilities including symbolic execution, taint analysis, and SMT solving without dealing directly with the C++ core implementation.

The Python API serves as the primary way most users interact with Triton, enabling quick prototyping and development of binary analysis tools, vulnerability research, and reverse engineering scripts.

For information about the underlying Symbolic Execution Engine, see [Symbolic Execution Engine](#3). For information about core architecture support, see [Architecture Support](#2.2).

## Core Components

The Python API revolves around several key components that provide access to Triton's functionality.

### TritonContext

The `TritonContext` class is the main entry point to Triton's functionality. It manages the state of the analysis and provides methods to access all of Triton's features.

```mermaid
classDiagram
    class TritonContext {
        +setArchitecture(arch)
        +processing(instruction)
        +getAstContext()
        +symbolizeRegister(reg)
        +symbolizeMemory(mem)
        +getSymbolicRegister(reg)
        +getSymbolicMemory(addr)
        +getModel(constraint)
        +setConcreteRegisterValue(reg, value)
        +getConcreteRegisterValue(reg)
        +setConcreteMemoryValue(addr, value)
        +getConcreteMemoryValue(addr)
        +taintRegister(reg)
        +taintMemory(mem)
        +buildSemantics(instruction)
        +disassembly(instruction)
    }
```

Basic usage of `TritonContext`:

```python
from triton import TritonContext, ARCH

# Create a Triton context
ctx = TritonContext()

# Set the target architecture
ctx.setArchitecture(ARCH.X86_64)

# Process an instruction
inst = Instruction(b"\x48\x31\xC0")  # xor rax, rax
ctx.processing(inst)
```

Sources: [src/libtriton/bindings/python/objects/pyTritonContext.cpp:18-457](src/libtriton/bindings/python/objects/pyTritonContext.cpp:18-457)

### Creating and Managing Objects

The Python API provides several constructors for creating Triton objects:

```mermaid
flowchart LR
    subgraph "Object Creation"
        User["Python User"] --> Create["Create Objects"]
        Create --> Inst["Instruction()"]
        Create --> MemAcc["MemoryAccess()"]
        Create --> Imm["Immediate()"]
        Create --> BB["BasicBlock()"]
    end
    
    subgraph "Context Processing"
        Inst --> TritonContext
        TritonContext --> Analysis["Analyze"]
        Analysis --> SymExpr["Symbolic Expressions"]
        Analysis --> Constraints["Constraints"]
        Analysis --> TaintInfo["Taint Information"]
    end
```

These objects can be created independently and then passed to the `TritonContext` for processing.

Sources: [src/libtriton/bindings/python/modules/tritonCallbacks.cpp:79-241](src/libtriton/bindings/python/modules/tritonCallbacks.cpp:79-241)

## Working with Architecture

The Python API supports multiple architectures, allowing for architecture-independent binary analysis.

```mermaid
flowchart TD
    TritonContext --> SetArch["setArchitecture()"]
    SetArch --> Architectures
    
    subgraph "Architectures"
        ARCH_X86["ARCH.X86"]
        ARCH_X86_64["ARCH.X86_64"]
        ARCH_ARM32["ARCH.ARM32"]
        ARCH_AARCH64["ARCH.AARCH64"]
        ARCH_RISCV["ARCH.RV32/RV64"]
    end
    
    Architectures --> Architecture["Internal Architecture Object"]
    Architecture --> Registers["Architecture-specific Registers"]
    Architecture --> Instructions["Architecture-specific Instructions"]
    Architecture --> Semantics["Instruction Semantics"]
```

Example of setting architecture and accessing architecture-specific features:

```python
# Set architecture to x86-64
ctx.setArchitecture(ARCH.X86_64)

# Access architecture-specific registers
rax = ctx.registers.rax
rbx = ctx.registers.rbx

# Set concrete values
ctx.setConcreteRegisterValue(rax, 0x1234)
```

Sources: [src/libtriton/arch/architecture.cpp:52-64](src/libtriton/arch/architecture.cpp:52-64), [src/libtriton/arch/x86/x8664Cpu.cpp:26-46](src/libtriton/arch/x86/x8664Cpu.cpp:26-46), [src/libtriton/arch/x86/x86Cpu.cpp:26-46](src/libtriton/arch/x86/x86Cpu.cpp:26-46)

## Working with Instructions and Operands

The Python API provides classes for working with machine code instructions and their operands.

### Instruction

The `Instruction` class represents a machine code instruction and provides methods to access its properties and operands.

```python
# Create an instruction
inst = Instruction()
inst.setOpcode(b"\x48\x89\xD8")  # mov rax, rbx
inst.setAddress(0x1000)

# Disassemble the instruction
ctx.disassembly(inst)

# Process the instruction
ctx.processing(inst)

# Get instruction information
print(inst)                     # 0x1000: mov rax, rbx
print(inst.getDisassembly())    # mov rax, rbx
print(inst.getOperands())       # [rax, rbx]
print(inst.getType())           # OPCODE.X86.MOV
```

Sources: [src/libtriton/bindings/python/objects/pyInstruction.cpp:19-198](src/libtriton/bindings/python/objects/pyInstruction.cpp:19-198)

### Register

The `Register` class represents a CPU register and provides methods to access its properties.

```python
# Get a register
rax = ctx.registers.rax

# Get register information
print(rax)                     # rax:64 bv[63..0]
print(rax.getName())           # rax
print(rax.getBitSize())        # 64
print(rax.getSize())           # 8 (bytes)
```

Sources: [src/libtriton/bindings/python/objects/pyRegister.cpp:31-134](src/libtriton/bindings/python/objects/pyRegister.cpp:31-134)

### MemoryAccess

The `MemoryAccess` class represents a memory access and provides methods to access its properties.

```python
# Create a memory access
mem = MemoryAccess(0x1000, 4)  # 4 bytes at address 0x1000

# Get memory information
print(mem)                     # [@0x1000]:32 bv[31..0]
print(mem.getAddress())        # 0x1000
print(mem.getSize())           # 4
print(mem.getBitSize())        # 32
```

More complex memory accesses with base, index, and scale:

```python
# Example of a memory access with base, index, and scale
# [rax + rbx*2 + 0x10]
mem = MemoryAccess()
mem.setBaseRegister(ctx.registers.rax)
mem.setIndexRegister(ctx.registers.rbx)
mem.setScale(2)
mem.setDisplacement(0x10)
```

Sources: [src/libtriton/bindings/python/objects/pyMemoryAccess.cpp:31-116](src/libtriton/bindings/python/objects/pyMemoryAccess.cpp:31-116)

### Immediate

The `Immediate` class represents an immediate value in an instruction.

```python
# Create an immediate
imm = Immediate(0x1234, 4)  # 4-byte (32-bit) immediate with value 0x1234

# Get immediate information
print(imm)                    # 0x1234:32 bv[31..0]
print(imm.getValue())         # 0x1234
print(imm.getSize())          # 4
print(imm.getBitSize())       # 32
```

Sources: [src/libtriton/bindings/python/objects/pyImmediate.cpp:32-112](src/libtriton/bindings/python/objects/pyImmediate.cpp:32-112)

## Symbolic Execution

The Python API provides classes for working with symbolic execution, allowing users to reason about program behavior symbolically.

```mermaid
flowchart TD
    TritonContext --> SymExec["Symbolic Execution"]
    
    SymExec --> Symbolize["Symbolize Variables"]
    Symbolize --> SymReg["symbolizeRegister()"]
    Symbolize --> SymMem["symbolizeMemory()"]
    
    SymExec --> GetExpr["Get Expressions"]
    GetExpr --> GetRegExpr["getSymbolicRegister()"]
    GetExpr --> GetMemExpr["getSymbolicMemory()"]
    
    SymExec --> AstManip["AST Manipulation"]
    AstManip --> AstContext["getAstContext()"]
    
    SymExec --> Solve["Constraint Solving"]
    Solve --> GetModel["getModel()"]
    Solve --> GetModels["getModels()"]
    
    AstContext --> Operations["AST Operations"]
    Operations --> BvOps["bvadd, bvsub, bvand, ..."]
    Operations --> LogicOps["equal, land, lor, ..."]
    
    GetModel --> Models["Concrete Models"]
```

### SymbolicVariable

The `SymbolicVariable` class represents a symbolic variable, which can represent an unknown value.

```python
# Symbolize a register
sym_rax = ctx.symbolizeRegister(ctx.registers.rax)

# Get symbolic variable information
print(sym_rax)                    # SymVar_0:64
print(sym_rax.getName())          # SymVar_0
print(sym_rax.getId())            # 0
print(sym_rax.getBitSize())       # 64
print(sym_rax.getType())          # SYMBOLIC.REGISTER_VARIABLE
```

Sources: [src/libtriton/bindings/python/objects/pySymbolicVariable.cpp:27-79](src/libtriton/bindings/python/objects/pySymbolicVariable.cpp:27-79)

### SymbolicExpression

The `SymbolicExpression` class represents a symbolic expression, which can describe how values are computed.

```python
# Process an instruction
inst = Instruction(b"\x48\x01\xD8")  # add rax, rbx
ctx.processing(inst)

# Get the symbolic expressions generated
exprs = inst.getSymbolicExpressions()

# Get symbolic expression information
for expr in exprs:
    print(expr)                     # (define-fun ref!0 () (_ BitVec 64) (bvadd rax rbx))
    print(expr.getId())             # 0
    print(expr.getAst())            # (bvadd rax rbx)
    print(expr.getType())           # SYMBOLIC.REGISTER_EXPRESSION
    if expr.isRegister():
        print(expr.getOrigin())     # rax:64 bv[63..0]
```

Sources: [src/libtriton/bindings/python/objects/pySymbolicExpression.cpp:19-132](src/libtriton/bindings/python/objects/pySymbolicExpression.cpp:19-132)

### AST System

The AST (Abstract Syntax Tree) system is used to represent symbolic expressions and manipulate them.

```python
# Get the AST context
ast_ctx = ctx.getAstContext()

# Create AST nodes
bv1 = ast_ctx.bv(10, 64)           # 10 as a 64-bit bitvector
bv2 = ast_ctx.bv(20, 64)           # 20 as a 64-bit bitvector
add_node = ast_ctx.bvadd(bv1, bv2) # bvadd(10, 20)

# Evaluate the expression
result = add_node.evaluate()        # 30

# Use Python operators
result_node = bv1 + bv2             # Same as ast_ctx.bvadd(bv1, bv2)
result_node = bv1 & bv2             # Same as ast_ctx.bvand(bv1, bv2)
result_node = bv1 == bv2            # Same as ast_ctx.equal(bv1, bv2)
```

```mermaid
classDiagram
    class AstNode {
        +evaluate()
        +getBitvectorSize()
        +getChildren()
        +isSymbolized()
        +simplify()
    }
    
    class AbstractNode {
        <<abstract>>
    }
    
    class BinaryNode {
        <<abstract>>
    }
    
    class BvaddNode {
    }
    
    class BvandNode {
    }
    
    class VariableNode {
    }
    
    class BvNode {
    }
    
    AbstractNode <|-- BinaryNode
    AbstractNode <|-- VariableNode
    AbstractNode <|-- BvNode
    
    BinaryNode <|-- BvaddNode
    BinaryNode <|-- BvandNode
    
    AstNode --> AbstractNode
```

Sources: [src/libtriton/bindings/python/objects/pyAstNode.cpp:140-376](src/libtriton/bindings/python/objects/pyAstNode.cpp:140-376)

## Solver and Constraints

The Python API provides classes for working with constraints and solving them to find concrete values.

### SolverModel

The `SolverModel` class represents a model returned by the solver, which assigns concrete values to symbolic variables.

```python
# Symbolize a register
sym_rax = ctx.symbolizeRegister(ctx.registers.rax)

# Create a constraint
ast_ctx = ctx.getAstContext()
constraint = ast_ctx.equal(ctx.getSymbolicRegister(ctx.registers.rax).getAst(), 
                           ast_ctx.bv(0x1234, 64))

# Solve the constraint
model = ctx.getModel(constraint)

# Get model information
for sym_var_id, model_data in model.items():
    print(model_data)               # SymVar_0:64 = 0x1234
    print(model_data.getVariable()) # SymVar_0:64
    print(hex(model_data.getValue())) # 0x1234
```

Sources: [src/libtriton/bindings/python/objects/pySolverModel.cpp:19-81](src/libtriton/bindings/python/objects/pySolverModel.cpp:19-81)

### PathConstraint

The `PathConstraint` class represents a constraint on the execution path, which is used to explore different execution paths.

```python
# Get path constraints
constraints = ctx.getPathConstraints()

# Explore path constraints
for pc in constraints:
    if pc.isMultipleBranches():
        branches = pc.getBranchConstraints()
        for branch in branches:
            print(branch['constraint'])  # The constraint for this branch
            print(branch['srcAddr'])     # Source address
            print(branch['dstAddr'])     # Destination address
            print(branch['isTaken'])     # Whether this branch was taken
```

Sources: [src/libtriton/bindings/python/objects/pyPathConstraint.cpp:27-75](src/libtriton/bindings/python/objects/pyPathConstraint.cpp:27-75)

## Integration Flow

The following diagram illustrates how the different components of the Python API interact:

```mermaid
sequenceDiagram
    participant User as "Python User"
    participant TritonContext as "TritonContext"
    participant Instruction as "Instruction"
    participant SymEngine as "Symbolic Engine"
    participant SolverEngine as "Solver Engine"
    
    User->>TritonContext: Create context
    User->>TritonContext: setArchitecture(ARCH)
    User->>Instruction: Create instruction
    User->>TritonContext: processing(instruction)
    TritonContext->>Instruction: disassembly()
    TritonContext->>Instruction: buildSemantics()
    Instruction->>SymEngine: createSymbolicExpression()
    User->>TritonContext: symbolizeRegister(reg)
    TritonContext->>SymEngine: symbolizeRegister(reg)
    SymEngine-->>User: SymbolicVariable
    User->>TritonContext: getSymbolicRegister(reg)
    TritonContext->>SymEngine: getSymbolicRegister(reg)
    SymEngine-->>User: SymbolicExpression
    User->>TritonContext: getModel(constraint)
    TritonContext->>SolverEngine: getModel(constraint)
    SolverEngine-->>User: Model with concrete values
```

Sources: [src/libtriton/bindings/python/objects/pyTritonContext.cpp:461-650](src/libtriton/bindings/python/objects/pyTritonContext.cpp:461-650), [src/libtriton/engines/symbolic/symbolicEngine.cpp:23-140](src/libtriton/engines/symbolic/symbolicEngine.cpp:23-140)

## Example Use Cases

### Basic Block Analysis

```python
from triton import TritonContext, ARCH, Instruction

ctx = TritonContext()
ctx.setArchitecture(ARCH.X86_64)

# Define a basic block of instructions
opcodes = [
    b"\x48\x89\xD8",  # mov rax, rbx
    b"\x48\x01\xC8",  # add rax, rcx
    b"\x48\xC1\xE0\x02",  # shl rax, 2
    b"\x48\x83\xC0\x10",  # add rax, 0x10
]

# Process the basic block
addr = 0x1000
for opcode in opcodes:
    inst = Instruction(addr, opcode)
    ctx.processing(inst)
    print(inst)
    addr += len(opcode)
```

### Symbolic Execution and Constraint Solving

```python
from triton import TritonContext, ARCH, Instruction

ctx = TritonContext()
ctx.setArchitecture(ARCH.X86_64)

# Symbolize a register
sym_rax = ctx.symbolizeRegister(ctx.registers.rax)

# Process an instruction
inst = Instruction(b"\x48\x35\x34\x12\x00\x00")  # xor rax, 0x1234
ctx.processing(inst)

# Get the resulting expression
expr = ctx.getSymbolicRegister(ctx.registers.rax)
print(expr)  # (define-fun ref!0 () (_ BitVec 64) (bvxor SymVar_0 (_ bv4660 64)))

# Create a constraint
ast_ctx = ctx.getAstContext()
constraint = ast_ctx.equal(expr.getAst(), ast_ctx.bv(0, 64))

# Solve the constraint
model = ctx.getModel(constraint)
print(model)  # {0: SymVar_0:64 = 0x1234}
```

### Taint Analysis

```python
from triton import TritonContext, ARCH, Instruction, MemoryAccess

ctx = TritonContext()
ctx.setArchitecture(ARCH.X86_64)

# Taint a register
ctx.taintRegister(ctx.registers.rax)

# Check if register is tainted
print(ctx.isRegisterTainted(ctx.registers.rax))  # True

# Process an instruction that propagates taint
inst = Instruction(b"\x48\x89\xC3")  # mov rbx, rax
ctx.processing(inst)

# Check if taint propagated
print(ctx.isRegisterTainted(ctx.registers.rbx))  # True
```

## Python API vs. C++ API

The Python API provides a simplified interface to Triton's C++ core, making it easier to use while still providing access to all of Triton's functionality. Here's a comparison of the two APIs:

| Feature | Python API | C++ API |
|---------|------------|---------|
| Ease of use | Higher-level, more accessible | Lower-level, more complex |
| Performance | Slightly slower due to overhead | Faster, direct access |
| Integration | Easy integration with Python tools | Integration with C++ applications |
| Prototyping | Rapid prototyping and development | More verbose, slower development |
| Flexibility | Dynamic typing, easier to experiment | Static typing, more rigorous |

In most cases, the Python API is recommended for users who want to quickly develop analysis tools or scripts, while the C++ API is more appropriate for performance-critical applications or for extending Triton itself.

Sources: [src/libtriton/bindings/python/objects/pyTritonContext.cpp:18-30](src/libtriton/bindings/python/objects/pyTritonContext.cpp:18-30)

---

# Page: PyTritonContext

# PyTritonContext

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/libtriton/bindings/python/modules/tritonCallbacks.cpp](src/libtriton/bindings/python/modules/tritonCallbacks.cpp)
- [src/libtriton/bindings/python/objects/pyAstNode.cpp](src/libtriton/bindings/python/objects/pyAstNode.cpp)
- [src/libtriton/bindings/python/objects/pyBitsVector.cpp](src/libtriton/bindings/python/objects/pyBitsVector.cpp)
- [src/libtriton/bindings/python/objects/pyImmediate.cpp](src/libtriton/bindings/python/objects/pyImmediate.cpp)
- [src/libtriton/bindings/python/objects/pyInstruction.cpp](src/libtriton/bindings/python/objects/pyInstruction.cpp)
- [src/libtriton/bindings/python/objects/pyMemoryAccess.cpp](src/libtriton/bindings/python/objects/pyMemoryAccess.cpp)
- [src/libtriton/bindings/python/objects/pyPathConstraint.cpp](src/libtriton/bindings/python/objects/pyPathConstraint.cpp)
- [src/libtriton/bindings/python/objects/pyRegister.cpp](src/libtriton/bindings/python/objects/pyRegister.cpp)
- [src/libtriton/bindings/python/objects/pySolverModel.cpp](src/libtriton/bindings/python/objects/pySolverModel.cpp)
- [src/libtriton/bindings/python/objects/pySymbolicExpression.cpp](src/libtriton/bindings/python/objects/pySymbolicExpression.cpp)
- [src/libtriton/bindings/python/objects/pySymbolicVariable.cpp](src/libtriton/bindings/python/objects/pySymbolicVariable.cpp)
- [src/libtriton/bindings/python/objects/pyTritonContext.cpp](src/libtriton/bindings/python/objects/pyTritonContext.cpp)
- [src/libtriton/engines/symbolic/symbolicEngine.cpp](src/libtriton/engines/symbolic/symbolicEngine.cpp)
- [src/libtriton/includes/triton/pythonObjects.hpp](src/libtriton/includes/triton/pythonObjects.hpp)
- [src/libtriton/includes/triton/symbolicEngine.hpp](src/libtriton/includes/triton/symbolicEngine.hpp)

</details>



## Purpose and Scope

The PyTritonContext class is the primary Python interface to the Triton Dynamic Binary Analysis framework. It serves as a comprehensive Python wrapper around the C++ TritonContext class, providing access to all of Triton's core functionality: architecture representation, symbolic execution, taint analysis, AST manipulation, and constraint solving. This page covers the creation, configuration, and usage of PyTritonContext objects to perform binary analysis tasks in Python.

For information about the underlying C++ TritonContext implementation, see [TritonContext](#2.1).

## Overview

PyTritonContext acts as a self-contained environment for analyzing binary code. Each instance maintains its own distinct state, including register values, memory contents, symbolic expressions, and configuration settings. This allows for parallel analysis of different execution contexts without interference.

**PyTritonContext Binding Architecture**

```mermaid
graph TD
    User["Python User Code"] --> triton_TritonContext["triton_TritonContext()"]
    
    subgraph "Python Binding Layer"
        triton_TritonContext --> TritonContext_Object["TritonContext_Object"]
        TritonContext_Object --> PyTritonContext_AsTritonContext["PyTritonContext_AsTritonContext()"]
        
        subgraph "Object Wrappers"
            PyAstContext_Type["PyAstContext"]
            PyRegister_Type["PyRegister"] 
            PyInstruction_Type["PyInstruction"]
            PySymbolicExpression_Type["PySymbolicExpression"]
        end
    end
    
    subgraph "C++ Core (triton::Context)"
        PyTritonContext_AsTritonContext --> tritonContext["triton::Context*"]
        tritonContext --> symbolicEngine["SymbolicEngine"]
        tritonContext --> taintEngine["TaintEngine"]
        tritonContext --> astCtxt["AstContext"]
        tritonContext --> architecture["Architecture"]
        tritonContext --> solverEngine["SolverEngine"]
    end
```

Sources: [src/libtriton/bindings/python/objects/pyTritonContext.cpp:1-15](), [src/libtriton/bindings/python/modules/tritonCallbacks.cpp:211-230](), [src/libtriton/includes/triton/pythonObjects.hpp:204-213]()

## Initialization

A PyTritonContext object is created via the `triton_TritonContext()` factory function, which can accept either no arguments or a specific architecture.

### Constructor Implementation

The constructor is implemented in [src/libtriton/bindings/python/modules/tritonCallbacks.cpp:211-230]():

```python
# Default constructor - architecture must be set later
ctx = TritonContext()

# Constructor with specific architecture
ctx = TritonContext(ARCH.X86_64)
```

Internally, this calls:
- `PyTritonContext()` - Creates a new `triton::Context` instance
- `PyTritonContext(architecture_e)` - Creates a new context with the specified architecture set

The binding implementation allocates a `TritonContext_Object` structure containing:
- `triton::Context* ctx` - Pointer to the C++ context
- `bool ref` - Whether this is a reference or owned instance
- `PyObject* regAttr` - Dictionary of register objects for convenient access

### Architecture Constants

| Architecture | Constant | Value |
|--------------|----------|-------|
| x86 32-bit   | ARCH.X86 | triton::arch::ARCH_X86 |
| x86 64-bit   | ARCH.X86_64 | triton::arch::ARCH_X86_64 |
| ARM 32-bit   | ARCH.ARM32 | triton::arch::ARCH_ARM32 |
| AArch64      | ARCH.AARCH64 | triton::arch::ARCH_AARCH64 |
| RISC-V 32-bit | ARCH.RV32 | triton::arch::ARCH_RV32 |
| RISC-V 64-bit | ARCH.RV64 | triton::arch::ARCH_RV64 |

Sources: [src/libtriton/bindings/python/modules/tritonCallbacks.cpp:211-230](), [src/libtriton/includes/triton/pythonObjects.hpp:204-213]()

## Core API Structure

The PyTritonContext API is organized into several major categories, each implemented as static methods in the Python binding layer.

**API Method Categories**

```mermaid
graph TD
    subgraph "TritonContext_callbacks Methods"
        addCallback["TritonContext_addCallback()"]
        setArchitecture["TritonContext_setArchitecture()"]
        processing["TritonContext_processing()"]
        buildSemantics["TritonContext_buildSemantics()"]
        disassembly["TritonContext_disassembly()"]
        
        subgraph "Memory Operations"
            getConcreteMemoryValue["TritonContext_getConcreteMemoryValue()"]
            setConcreteMemoryValue["TritonContext_setConcreteMemoryValue()"]
            getConcreteMemoryAreaValue["TritonContext_getConcreteMemoryAreaValue()"]
            setConcreteMemoryAreaValue["TritonContext_setConcreteMemoryAreaValue()"]
        end
        
        subgraph "Register Operations"
            getConcreteRegisterValue["TritonContext_getConcreteRegisterValue()"]
            setConcreteRegisterValue["TritonContext_setConcreteRegisterValue()"]
            getAllRegisters["TritonContext_getAllRegisters()"]
            getRegister["TritonContext_getRegister()"]
        end
        
        subgraph "Symbolic Operations"
            newSymbolicExpression["TritonContext_newSymbolicExpression()"]
            newSymbolicVariable["TritonContext_newSymbolicVariable()"]
            getSymbolicExpression["TritonContext_getSymbolicExpression()"]
            symbolizeMemory["TritonContext_symbolizeMemory()"]
            symbolizeRegister["TritonContext_symbolizeRegister()"]
        end
        
        subgraph "Taint Operations"
            taintMemory["TritonContext_taintMemory()"]
            taintRegister["TritonContext_taintRegister()"]
            taintAssignment["TritonContext_taintAssignment()"]
            isMemoryTainted["TritonContext_isMemoryTainted()"]
        end
        
        subgraph "Solver Operations"
            getModel["TritonContext_getModel()"]
            getModels["TritonContext_getModels()"]
            isSat["TritonContext_isSat()"]
            setSolver["TritonContext_setSolver()"]
        end
    end
    
    TritonContext_callbacks --> tritonContext["triton::Context"]
```

Each Python method follows the naming pattern `TritonContext_<methodName>` in the C++ binding layer and is exposed to Python as simply `<methodName>` on the TritonContext instance.

Sources: [src/libtriton/bindings/python/objects/pyTritonContext.cpp:42-460](), [src/libtriton/bindings/python/objects/pyTritonContext.cpp:2809-2914]()

## Architecture Management

Before performing any analysis, the architecture must be specified. This configures the instruction set, register details, and other architecture-specific behaviors.

```python
# Set architecture after creation
ctx = TritonContext()
ctx.setArchitecture(ARCH.X86_64)

# Check if architecture is valid
if ctx.isArchitectureValid():
    # Continue with analysis
```

The architecture setting affects:
- Register definitions and sizes
- Instruction semantics
- Memory model (endianness)
- Default AST behavior

Sources: [src/libtriton/arch/architecture.cpp:53-72](), [src/libtriton/bindings/python/objects/pyTritonContext.cpp:322-324]()

## Memory and Register Operations

PyTritonContext provides comprehensive methods for reading and writing both concrete and symbolic values to memory and registers.

### Memory API Methods

| Method | Implementation | Description |
|--------|----------------|-------------|
| `getConcreteMemoryValue(addr)` | TritonContext_getConcreteMemoryValue | Returns the concrete value of a memory cell |
| `getConcreteMemoryValue(mem)` | TritonContext_getConcreteMemoryValue | Returns the concrete value of memory cells |
| `getConcreteMemoryAreaValue(addr, size)` | TritonContext_getConcreteMemoryAreaValue | Returns concrete values of a memory area as bytes |
| `setConcreteMemoryValue(addr, value)` | TritonContext_setConcreteMemoryValue | Sets the concrete value of a memory cell |
| `setConcreteMemoryValue(mem, value)` | TritonContext_setConcreteMemoryValue | Sets the concrete value of memory cells |
| `setConcreteMemoryAreaValue(addr, values)` | TritonContext_setConcreteMemoryAreaValue | Sets concrete values of a memory area |
| `isConcreteMemoryValueDefined(mem)` | TritonContext_isConcreteMemoryValueDefined | Returns true if memory has defined value |
| `clearConcreteMemoryValue(mem)` | TritonContext_clearConcreteMemoryValue | Clears concrete memory values |
| `symbolizeMemory(mem)` | TritonContext_symbolizeMemory | Converts memory to symbolic variable |
| `getSymbolicMemory()` | TritonContext_getSymbolicMemory | Returns dict of all symbolic memory |
| `getSymbolicMemory(addr)` | TritonContext_getSymbolicMemory | Returns symbolic expression for address |
| `getSymbolicMemoryValue(addr/mem)` | TritonContext_getSymbolicMemoryValue | Returns evaluated symbolic memory value |
| `concretizeMemory(addr/mem)` | TritonContext_concretizeMemory | Concretizes symbolic memory reference |
| `concretizeAllMemory()` | TritonContext_concretizeAllMemory | Concretizes all symbolic memory |

### Register API Methods

| Method | Implementation | Description |
|--------|----------------|-------------|
| `getConcreteRegisterValue(reg)` | TritonContext_getConcreteRegisterValue | Returns the concrete value of a register |
| `setConcreteRegisterValue(reg, value)` | TritonContext_setConcreteRegisterValue | Sets the concrete value of a register |
| `getRegister(id/name)` | TritonContext_getRegister | Returns Register object by ID or name |
| `getAllRegisters()` | TritonContext_getAllRegisters | Returns list of all registers |
| `getParentRegister(reg)` | TritonContext_getParentRegister | Returns parent Register from sub-register |
| `getParentRegisters()` | TritonContext_getParentRegisters | Returns list of parent registers |
| `symbolizeRegister(reg)` | TritonContext_symbolizeRegister | Converts register to symbolic variable |
| `getSymbolicRegister(reg)` | TritonContext_getSymbolicRegister | Returns symbolic expression for register |
| `getSymbolicRegisters()` | TritonContext_getSymbolicRegisters | Returns dict of symbolic registers |
| `getSymbolicRegisterValue(reg)` | TritonContext_getSymbolicRegisterValue | Returns evaluated symbolic register value |
| `concretizeRegister(reg)` | TritonContext_concretizeRegister | Concretizes symbolic register |
| `concretizeAllRegister()` | TritonContext_concretizeAllRegister | Concretizes all symbolic registers |

**Example: Memory and Register Operations**

```python
# Set concrete memory value
ctx.setConcreteMemoryValue(0x1000, 0x42)

# Read it back
value = ctx.getConcreteMemoryValue(0x1000)

# Set concrete register value
ctx.setConcreteRegisterValue(ctx.registers.rax, 0x1234)

# Symbolize register
symvar = ctx.symbolizeRegister(ctx.registers.rax, "input")

# Get symbolic expression
expr = ctx.getSymbolicRegister(ctx.registers.rax)
```

Sources: [src/libtriton/bindings/python/objects/pyTritonContext.cpp:122-142](), [src/libtriton/bindings/python/objects/pyTritonContext.cpp:175-213](), [src/libtriton/bindings/python/objects/pyTritonContext.cpp:331-349]()

## Disassembly and Instruction Processing

PyTritonContext provides methods to disassemble machine code and process instructions:

```python
# Disassemble a single instruction
instruction = Instruction(bytes_data)
ctx.disassembly(instruction)

# Process the instruction (build semantics, update symbolic state)
ctx.processing(instruction)

# Disassemble multiple instructions from memory
instructions = ctx.disassembly(address, count)
```

The instruction processing flow is:

```mermaid
sequenceDiagram
    participant User
    participant PyTritonContext as "PyTritonContext"
    participant Instruction
    participant Disassembly
    participant Semantics
    participant SymbolicEngine as "Symbolic Engine"
    
    User->>PyTritonContext: processing(instruction)
    PyTritonContext->>Disassembly: disassembly(instruction)
    Disassembly-->>Instruction: Populate operands
    
    PyTritonContext->>Semantics: buildSemantics(instruction)
    Semantics->>SymbolicEngine: createSymbolicExpressions()
    SymbolicEngine-->>Instruction: Add symbolic expressions
    SymbolicEngine-->>SymbolicEngine: Update state
    PyTritonContext-->>User: Return exception status
```

Sources: [src/libtriton/bindings/python/objects/pyTritonContext.cpp:95-106](), [src/libtriton/bindings/python/objects/pyTritonContext.cpp:307-312]()

## Symbolic Execution

The symbolic execution capabilities are central to Triton's functionality. PyTritonContext provides methods to:

1. Create symbolic variables
2. Symbolize memory locations and registers
3. Build and manipulate symbolic expressions
4. Solve constraints on symbolic values

### Symbolic Variable Management

```python
# Create a new symbolic variable
symbolic_var = ctx.newSymbolicVariable(64, "user_input")

# Symbolize a register
rax_var = ctx.symbolizeRegister(ctx.registers.rax, "rax_input")

# Symbolize memory
mem_var = ctx.symbolizeMemory(MemoryAccess(0x1000, 4), "mem_input")
```

### Symbolic Expression Operations

```python
# Get symbolic expression
expr = ctx.getSymbolicExpression(expr_id)

# Get all expressions
all_exprs = ctx.getSymbolicExpressions()

# Create a new expression
node = ctx.getAstContext().bvadd(a, b)
expr = ctx.newSymbolicExpression(node, "a + b")
```

### Constraint Solving

```python
# Get a model that satisfies a constraint
constraint = ctx.getRegisterAst(ctx.registers.rax) == 0x1234
model = ctx.getModel(constraint)

# Check if constraint is satisfiable
is_sat = ctx.isSat(constraint)
```

Sources: [src/libtriton/bindings/python/objects/pyTritonContext.cpp:86-88](), [src/libtriton/bindings/python/objects/pyTritonContext.cpp:143-174](), [src/libtriton/bindings/python/objects/pyTritonContext.cpp:386-393](), [src/libtriton/engines/symbolic/symbolicEngine.cpp:583-628]()

## Taint Analysis

PyTritonContext supports taint analysis to track information flow:

```python
# Taint a register
ctx.taintRegister(ctx.registers.rax)

# Taint memory
ctx.taintMemory(0x1000)

# Check taint status
if ctx.isRegisterTainted(ctx.registers.rax):
    # Handle tainted register

# Taint propagation modes
ctx.taintAssignment(ctx.registers.rbx, ctx.registers.rax)  # rbx tainted if rax is
ctx.taintUnion(ctx.registers.rbx, ctx.registers.rax)  # rbx tainted if rbx or rax is
```

Sources: [src/libtriton/bindings/python/objects/pyTritonContext.cpp:395-446]()

## Callback System

PyTritonContext provides a callback mechanism to hook into internal events. Callbacks are registered via `TritonContext_addCallback()` at [src/libtriton/bindings/python/objects/pyTritonContext.cpp:489-807]().

**Callback Implementation Pattern**

```mermaid
sequenceDiagram
    participant Python as "Python Callback"
    participant TritonContext_addCallback as "TritonContext_addCallback()"
    participant Lambda as "C++ Lambda Wrapper"
    participant Context as "triton::Context"
    
    Python->>TritonContext_addCallback: addCallback(kind, func)
    TritonContext_addCallback->>TritonContext_addCallback: Extract function/method
    TritonContext_addCallback->>Lambda: Create lambda with captured PyObject*
    TritonContext_addCallback->>Context: ctx->addCallback(kind, lambda)
    
    Note over Context: Event occurs...
    Context->>Lambda: Invoke callback
    Lambda->>Python: PyObject_CallObject(cb, args)
    Python-->>Lambda: Return result
    Lambda-->>Context: Return
```

### Callback Types

| Callback Type | Implementation Lines | Description |
|---------------|---------------------|-------------|
| GET_CONCRETE_MEMORY_VALUE | 519-550 | Called when reading concrete memory value |
| GET_CONCRETE_REGISTER_VALUE | 552-583 | Called when reading concrete register value |
| SET_CONCRETE_MEMORY_VALUE | 585-618 | Called when writing concrete memory value |
| SET_CONCRETE_REGISTER_VALUE | 620-653 | Called when writing concrete register value |
| SYMBOLIC_SIMPLIFICATION | 655-691 | Called to simplify symbolic expressions |

### Example: Custom Memory Provider

```python
def get_memory_callback(ctx, mem):
    """Provide memory values from external source"""
    addr = mem.getAddress()
    size = mem.getSize()
    # Custom logic to fetch memory
    return value

ctx.addCallback(CALLBACK.GET_CONCRETE_MEMORY_VALUE, get_memory_callback)
```

The binding layer handles:
1. Converting Python functions/methods to C++ callbacks
2. Creating tuple arguments for Python calls
3. Reference counting (Py_INCREF/Py_DECREF)
4. Exception handling via `triton::exceptions::PyCallbacks`

Sources: [src/libtriton/bindings/python/objects/pyTritonContext.cpp:489-807]()

## Modes

PyTritonContext supports various modes that modify its behavior:

```python
# Enable a mode
ctx.setMode(MODE.ALIGNED_MEMORY, True)

# Check if a mode is enabled
if ctx.isModeEnabled(MODE.SYMBOLIC):
    # Handle symbolic mode behavior
```

Common modes:

| Mode | Description |
|------|-------------|
| MODE.ALIGNED_MEMORY | Optimize memory accesses to aligned boundaries |
| MODE.AST_OPTIMIZATIONS | Enable AST simplifications |
| MODE.CONSTANT_FOLDING | Replace known expressions with constants |
| MODE.MEMORY_ARRAY | Use array model for symbolic memory |
| MODE.ONLY_ON_SYMBOLIZED | Perform symbolic execution only on symbolized expressions |
| MODE.TAINT | Enable taint analysis |

Sources: [src/libtriton/bindings/python/objects/pyTritonContext.cpp:256-260](), [src/libtriton/bindings/python/objects/pyTritonContext.cpp:351-353]()

## Path Constraints Management

Path constraints are used to track conditional branches during symbolic execution:

```python
# Push a constraint onto the path predicate
ctx.pushPathConstraint(constraint)

# Get the current path predicate
predicate = ctx.getPathPredicate()

# Get individual path constraints
constraints = ctx.getPathConstraints()

# Clear all path constraints
ctx.clearPathConstraints()
```

Sources: [src/libtriton/bindings/python/objects/pyTritonContext.cpp:304-306](), [src/libtriton/bindings/python/objects/pyTritonContext.cpp:162-174]()

## Solver Interface

PyTritonContext provides interfaces to SMT solvers:

```python
# Set the solver
ctx.setSolver(SOLVER.Z3)

# Get a model from a constraint
model = ctx.getModel(constraint)

# Get multiple models
models = ctx.getModels(constraint, 10)  # Get up to 10 models

# Evaluate an AST via the solver
value = ctx.evaluateAstViaSolver(ast)
```

Available solvers:

| Solver | Description |
|--------|-------------|
| SOLVER.Z3 | Z3 SMT solver |
| SOLVER.BITWUZLA | Bitwuzla SMT solver |

Sources: [src/libtriton/bindings/python/objects/pyTritonContext.cpp:149-154](), [src/libtriton/bindings/python/objects/pyTritonContext.cpp:184-186](), [src/libtriton/bindings/python/objects/pyTritonContext.cpp:354-359]()

## Complete Example Usage

Here's a complete example showcasing PyTritonContext usage for symbolic execution:

```python
from triton import TritonContext, ARCH, MODE, SOLVER

# Initialize context with x86-64 architecture
ctx = TritonContext(ARCH.X86_64)

# Enable optimization modes
ctx.setMode(MODE.ALIGNED_MEMORY, True)
ctx.setMode(MODE.AST_OPTIMIZATIONS, True)

# Set solver
ctx.setSolver(SOLVER.Z3)

# Set initial register state
ctx.setConcreteRegisterValue(ctx.registers.rip, 0x40000)

# Symbolize a register (make it a symbolic variable)
ctx.symbolizeRegister(ctx.registers.rax, "user_input")

# Create and process instructions
instruction1 = Instruction(b"\x48\x35\x34\x12\x00\x00")  # xor rax, 0x1234
ctx.processing(instruction1)

instruction2 = Instruction(b"\x48\x89\xc1")  # mov rcx, rax
ctx.processing(instruction2)

# Get the symbolic expression for rcx
rcx_expr = ctx.getSymbolicRegister(ctx.registers.rcx)

# Solve for a specific value
model = ctx.getModel(rcx_expr.getAst() == 0xdead)
if model:
    print(f"Input value for rax: {model[0].getValue()}")
```

Sources: [README.md:62-91](), [src/libtriton/bindings/python/objects/pyTritonContext.cpp:42-456]()

## Internal Implementation Details

Internally, PyTritonContext is implemented as a `TritonContext_Object` structure defined in [src/libtriton/includes/triton/pythonObjects.hpp:204-213]():

```cpp
typedef struct {
  PyObject_HEAD
  triton::Context* ctx;  // Pointer to the C++ context
  bool ref;              // Is this a reference?
  PyObject* regAttr;     // Register attribute dictionary
} TritonContext_Object;
```

**Binding Layer Architecture**

```mermaid
graph TB
    subgraph "Python Layer"
        PythonCall["ctx.processing(inst)"]
    end
    
    subgraph "Binding Layer (pyTritonContext.cpp)"
        TritonContext_processing["TritonContext_processing(PyObject* self, PyObject* args)"]
        PyArg_ParseTuple["PyArg_ParseTuple()"]
        PyTritonContext_AsTritonContext["PyTritonContext_AsTritonContext(self)"]
        PyInstruction_AsInstruction["PyInstruction_AsInstruction(inst)"]
    end
    
    subgraph "C++ Core"
        tritonContext["triton::Context* ctx"]
        processing["ctx->processing(Instruction&)"]
        symbolicEngine["SymbolicEngine"]
        architecture["Architecture"]
    end
    
    PythonCall --> TritonContext_processing
    TritonContext_processing --> PyArg_ParseTuple
    TritonContext_processing --> PyTritonContext_AsTritonContext
    TritonContext_processing --> PyInstruction_AsInstruction
    PyTritonContext_AsTritonContext --> tritonContext
    TritonContext_processing --> processing
    processing --> symbolicEngine
    processing --> architecture
```

### Key Helper Macros

The bindings use several helper macros defined in [src/libtriton/includes/triton/pythonObjects.hpp:240-272]():

- `PyTritonContext_AsTritonContext(v)` - Extracts the `triton::Context*` pointer
- `PyInstruction_AsInstruction(v)` - Extracts `triton::arch::Instruction*`
- `PyRegister_AsRegister(v)` - Extracts `triton::arch::Register*`
- `PyMemoryAccess_AsMemoryAccess(v)` - Extracts `triton::arch::MemoryAccess*`
- `PyAstNode_AsAstNode(v)` - Extracts `triton::ast::SharedAbstractNode`

### Register Attribute Dictionary

The `regAttr` member is populated by `TritonContext_fillRegistersAttribute()` at [src/libtriton/bindings/python/objects/pyTritonContext.cpp:476-486]():

```cpp
static void TritonContext_fillRegistersAttribute(PyObject* self) {
  auto& regs = PyTritonContext_AsTritonContext(self)->getAllRegisters();
  
  PyObject* registersDict = xPyDict_New();
  for (auto& reg : regs)
    xPyDict_SetItem(registersDict, 
                    xPyString_FromString(reg.second.getName().c_str()),
                    PyRegister(reg.second));
  
  ((TritonContext_Object*)(self))->regAttr = 
      xPyClass_New(nullptr, registersDict, xPyString_FromString("registers"));
}
```

This enables the convenient Python syntax:
```python
ctx.registers.rax  # Access register by name
ctx.registers.eax  # Sub-register
```

### Method Table

All methods are registered in the `TritonContext_callbacks` table at [src/libtriton/bindings/python/objects/pyTritonContext.cpp:2809-2914]():

```cpp
PyMethodDef TritonContext_callbacks[] = {
  {"addCallback",                    TritonContext_addCallback,                    METH_VARARGS, ""},
  {"assignSymbolicExpressionToMemory", TritonContext_assignSymbolicExpressionToMemory, METH_VARARGS, ""},
  // ... 100+ methods
  {nullptr, nullptr, 0, nullptr}
};
```

Sources: [src/libtriton/includes/triton/pythonObjects.hpp:204-213](), [src/libtriton/bindings/python/objects/pyTritonContext.cpp:468-486](), [src/libtriton/bindings/python/objects/pyTritonContext.cpp:2809-2914]()

## Limitations and Best Practices

1. Always set the architecture before performing any operations
2. Be aware of memory usage when creating large numbers of symbolic variables
3. For performance-critical applications, consider using aligned memory mode
4. Use callbacks to integrate with external memory sources (e.g., emulators, debuggers)
5. Symbolic execution can be resource-intensive for complex code paths
6. Enable AST_OPTIMIZATIONS mode for better performance with complex symbolic expressions
7. Taint analysis has a lower overhead than full symbolic execution when only tracking data flow

Sources: [src/libtriton/bindings/python/objects/pyTritonContext.cpp:256-260](), [src/libtriton/bindings/python/objects/pyTritonContext.cpp:322-324]()

---

# Page: Instruction and Operand Bindings

# Instruction and Operand Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/examples/cpp/ctest_api.cpp](src/examples/cpp/ctest_api.cpp)
- [src/examples/cpp/info_reg.cpp](src/examples/cpp/info_reg.cpp)
- [src/examples/cpp/taint_reg.cpp](src/examples/cpp/taint_reg.cpp)
- [src/libtriton/arch/instruction.cpp](src/libtriton/arch/instruction.cpp)
- [src/libtriton/arch/operandWrapper.cpp](src/libtriton/arch/operandWrapper.cpp)
- [src/libtriton/bindings/python/objects/pyAstNode.cpp](src/libtriton/bindings/python/objects/pyAstNode.cpp)
- [src/libtriton/bindings/python/objects/pyBitsVector.cpp](src/libtriton/bindings/python/objects/pyBitsVector.cpp)
- [src/libtriton/bindings/python/objects/pyImmediate.cpp](src/libtriton/bindings/python/objects/pyImmediate.cpp)
- [src/libtriton/bindings/python/objects/pyInstruction.cpp](src/libtriton/bindings/python/objects/pyInstruction.cpp)
- [src/libtriton/bindings/python/objects/pyMemoryAccess.cpp](src/libtriton/bindings/python/objects/pyMemoryAccess.cpp)
- [src/libtriton/bindings/python/objects/pyPathConstraint.cpp](src/libtriton/bindings/python/objects/pyPathConstraint.cpp)
- [src/libtriton/bindings/python/objects/pyRegister.cpp](src/libtriton/bindings/python/objects/pyRegister.cpp)
- [src/libtriton/bindings/python/objects/pySolverModel.cpp](src/libtriton/bindings/python/objects/pySolverModel.cpp)
- [src/libtriton/bindings/python/objects/pySymbolicExpression.cpp](src/libtriton/bindings/python/objects/pySymbolicExpression.cpp)
- [src/libtriton/bindings/python/objects/pySymbolicVariable.cpp](src/libtriton/bindings/python/objects/pySymbolicVariable.cpp)
- [src/libtriton/includes/triton/instruction.hpp](src/libtriton/includes/triton/instruction.hpp)
- [src/libtriton/includes/triton/operandWrapper.hpp](src/libtriton/includes/triton/operandWrapper.hpp)
- [src/libtriton/includes/triton/symbolicEnums.hpp](src/libtriton/includes/triton/symbolicEnums.hpp)

</details>



This page documents the Python bindings for instruction and operand classes in Triton. These bindings expose the core instruction representation and operand types (registers, memory accesses, immediates) to Python, enabling users to inspect and manipulate instruction semantics from Python code.

For information about the TritonContext wrapper, see [PyTritonContext](#4.1). For AST node bindings used in symbolic expressions, see [AST Node Bindings](#4.3).

## Overview

The instruction and operand bindings provide Python wrappers around the following C++ classes:

| Python Class | C++ Class | Purpose |
|--------------|-----------|---------|
| `Instruction` | `triton::arch::Instruction` | Represents a disassembled instruction with operands and semantics |
| `Register` | `triton::arch::Register` | Represents a CPU register operand |
| `MemoryAccess` | `triton::arch::MemoryAccess` | Represents a memory operand with address calculation |
| `Immediate` | `triton::arch::Immediate` | Represents an immediate (constant) operand |
| `BitsVector` | `triton::arch::BitsVector` | Base class representing bit positions [high:low] |

These classes form the foundation of Triton's instruction representation, providing access to operands, access tracking, and integration with the symbolic execution engine.

**Sources:** [src/libtriton/bindings/python/objects/pyInstruction.cpp:19-238](), [src/libtriton/includes/triton/instruction.hpp:1-338]()

## Binding Architecture

**Diagram: Python Bindings Wrapper Architecture**

```mermaid
graph TB
    subgraph "Python Layer"
        PyInst["PyInstruction<br/>Python Object"]
        PyReg["PyRegister<br/>Python Object"]
        PyMem["PyMemoryAccess<br/>Python Object"]
        PyImm["PyImmediate<br/>Python Object"]
        PyBV["PyBitsVector<br/>Python Object"]
    end
    
    subgraph "Binding Layer"
        InstCallbacks["Instruction_callbacks[]<br/>PyMethodDef"]
        RegCallbacks["Register_callbacks[]<br/>PyMethodDef"]
        MemCallbacks["MemoryAccess_callbacks[]<br/>PyMethodDef"]
        ImmCallbacks["Immediate_callbacks[]<br/>PyMethodDef"]
    end
    
    subgraph "C++ Layer"
        CppInst["triton::arch::Instruction"]
        CppReg["triton::arch::Register"]
        CppMem["triton::arch::MemoryAccess"]
        CppImm["triton::arch::Immediate"]
        CppBV["triton::arch::BitsVector"]
        OpWrapper["triton::arch::OperandWrapper"]
    end
    
    PyInst --> InstCallbacks
    PyReg --> RegCallbacks
    PyMem --> MemCallbacks
    PyImm --> ImmCallbacks
    
    InstCallbacks --> CppInst
    RegCallbacks --> CppReg
    MemCallbacks --> CppMem
    ImmCallbacks --> CppImm
    
    CppInst --> OpWrapper
    OpWrapper --> CppReg
    OpWrapper --> CppMem
    OpWrapper --> CppImm
    
    CppReg --> CppBV
    CppMem --> CppBV
    CppImm --> CppBV
    PyBV -.inherits.-> CppBV
    
    style PyInst fill:#f9f9f9
    style CppInst fill:#e8e8e8
```

Each Python object wraps a pointer to its corresponding C++ object. Method calls from Python are translated through the binding layer using `PyMethodDef` callback arrays. The `OperandWrapper` class provides a unified interface for the three operand types.

**Sources:** [src/libtriton/bindings/python/objects/pyInstruction.cpp:245-251](), [src/libtriton/bindings/python/objects/pyRegister.cpp:146-151](), [src/libtriton/includes/triton/operandWrapper.hpp:1-132]()

## PyInstruction Class

The `PyInstruction` class wraps `triton::arch::Instruction` and provides access to instruction properties, operands, and access tracking information.

### Class Definition and Constructors

```python
# Constructor forms
inst = Instruction()                           # Empty instruction
inst = Instruction(opcode_bytes)              # With opcode
inst = Instruction(addr, opcode_bytes)        # With address and opcode
```

The Python object contains a pointer to the C++ `Instruction` object, which stores:
- Instruction address and opcode bytes
- Disassembly string and instruction type
- List of operands (as `OperandWrapper`)
- Access tracking sets (loads, stores, register reads/writes)
- Symbolic expressions and taint information

**Sources:** [src/libtriton/bindings/python/objects/pyInstruction.cpp:112-141](), [src/libtriton/arch/instruction.cpp:20-49]()

### Instruction Properties Methods

**Diagram: PyInstruction Property Access**

```mermaid
graph LR
    subgraph "Python Methods"
        getAddress["getAddress()"]
        getNextAddress["getNextAddress()"]
        getOpcode["getOpcode()"]
        getSize["getSize()"]
        getType["getType()"]
        getDisassembly["getDisassembly()"]
        getPrefix["getPrefix()"]
        getCodeCondition["getCodeCondition()"]
        getThreadId["getThreadId()"]
    end
    
    subgraph "C++ Instruction Fields"
        address["address: uint64"]
        size["size: uint32"]
        opcode["opcode[16]: uint8"]
        type["type: uint32"]
        disassembly["disassembly: stringstream"]
        prefix["prefix: x86::prefix_e"]
        codeCondition["codeCondition: arm::condition_e"]
        tid["tid: uint32"]
    end
    
    getAddress --> address
    getNextAddress --> address
    getNextAddress --> size
    getOpcode --> opcode
    getSize --> size
    getType --> type
    getDisassembly --> disassembly
    getPrefix --> prefix
    getCodeCondition --> codeCondition
    getThreadId --> tid
    
    style getAddress fill:#f9f9f9
    style address fill:#e8e8e8
```

| Method | Return Type | Description |
|--------|-------------|-------------|
| `getAddress()` | `integer` | Returns instruction address |
| `getNextAddress()` | `integer` | Returns address + size |
| `getOpcode()` | `bytes` | Returns opcode bytes |
| `getSize()` | `integer` | Returns instruction size in bytes |
| `getType()` | `OPCODE` enum | Returns instruction type (e.g., `ID_INS_MOV`) |
| `getDisassembly()` | `string` | Returns disassembly string |
| `getPrefix()` | `PREFIX` enum | Returns x86 prefix (e.g., `ID_PREFIX_REP`) |
| `getCodeCondition()` | `CONDITION` enum | Returns ARM condition code |
| `getThreadId()` | `integer` | Returns thread ID |

**Sources:** [src/libtriton/bindings/python/objects/pyInstruction.cpp:254-496](), [src/libtriton/arch/instruction.cpp:104-169]()

### Operand Access Methods

Instructions contain a list of operands accessed via `getOperands()`, which returns a list of `Register`, `MemoryAccess`, or `Immediate` objects depending on operand types.

```python
# Example: Accessing operands
inst = Instruction(0x400000, b"\x48\x89\xC3")  # mov rbx, rax
ctxt.processing(inst)

operands = inst.getOperands()
# operands[0] is a Register (rbx)
# operands[1] is a Register (rax)

for op in operands:
    if op.getType() == OPERAND.REG:
        print(f"Register: {op.getName()}")
    elif op.getType() == OPERAND.MEM:
        print(f"Memory: @{hex(op.getAddress())}")
    elif op.getType() == OPERAND.IMM:
        print(f"Immediate: {hex(op.getValue())}")
```

**Sources:** [src/libtriton/bindings/python/objects/pyInstruction.cpp:363-399](), [src/libtriton/arch/instruction.cpp:122]()

### Access Tracking Methods

The `Instruction` class tracks all memory and register accesses (both implicit and explicit) during instruction execution. These are populated by the semantic handlers.

**Diagram: Access Tracking Data Flow**

```mermaid
graph TB
    subgraph "Python Access Methods"
        getLoadAccess["getLoadAccess()"]
        getStoreAccess["getStoreAccess()"]
        getReadRegisters["getReadRegisters()"]
        getWrittenRegisters["getWrittenRegisters()"]
        getReadImmediates["getReadImmediates()"]
        getUndefinedRegisters["getUndefinedRegisters()"]
    end
    
    subgraph "C++ Instruction Sets"
        loadAccess["loadAccess<br/>set&lt;MemoryAccess, AstNode&gt;"]
        storeAccess["storeAccess<br/>set&lt;MemoryAccess, AstNode&gt;"]
        readRegisters["readRegisters<br/>set&lt;Register, AstNode&gt;"]
        writtenRegisters["writtenRegisters<br/>set&lt;Register, AstNode&gt;"]
        readImmediates["readImmediates<br/>set&lt;Immediate, AstNode&gt;"]
        undefinedRegisters["undefinedRegisters<br/>set&lt;Register&gt;"]
    end
    
    subgraph "Semantic Handlers"
        setLoadAccess["setLoadAccess()"]
        setStoreAccess["setStoreAccess()"]
        setReadRegister["setReadRegister()"]
        setWrittenRegister["setWrittenRegister()"]
        setReadImmediate["setReadImmediate()"]
        setUndefinedRegister["setUndefinedRegister()"]
    end
    
    getLoadAccess --> loadAccess
    getStoreAccess --> storeAccess
    getReadRegisters --> readRegisters
    getWrittenRegisters --> writtenRegisters
    getReadImmediates --> readImmediates
    getUndefinedRegisters --> undefinedRegisters
    
    setLoadAccess --> loadAccess
    setStoreAccess --> storeAccess
    setReadRegister --> readRegisters
    setWrittenRegister --> writtenRegisters
    setReadImmediate --> readImmediates
    setUndefinedRegister --> undefinedRegisters
    
    style getLoadAccess fill:#f9f9f9
    style loadAccess fill:#e8e8e8
    style setLoadAccess fill:#d0d0d0
```

Each access tracking method returns a list of tuples pairing the accessed operand with its symbolic AST representation:

| Method | Return Type | Description |
|--------|-------------|-------------|
| `getLoadAccess()` | `[(MemoryAccess, AstNode), ...]` | Memory read operations |
| `getStoreAccess()` | `[(MemoryAccess, AstNode), ...]` | Memory write operations |
| `getReadRegisters()` | `[(Register, AstNode), ...]` | Register inputs (including flags) |
| `getWrittenRegisters()` | `[(Register, AstNode), ...]` | Register outputs (including flags) |
| `getReadImmediates()` | `[(Immediate, AstNode), ...]` | Immediate operand inputs |
| `getUndefinedRegisters()` | `[Register, ...]` | Registers with undefined values |

**Sources:** [src/libtriton/bindings/python/objects/pyInstruction.cpp:287-537](), [src/libtriton/arch/instruction.cpp:172-199](), [src/libtriton/arch/instruction.cpp:202-294]()

### Instruction Query Methods

| Method | Return Type | Description |
|--------|-------------|-------------|
| `isBranch()` | `bool` | True if instruction is a branch (JMP, JCC) |
| `isControlFlow()` | `bool` | True if instruction modifies control flow |
| `isConditionTaken()` | `bool` | True if conditional branch was taken |
| `isMemoryRead()` | `bool` | True if instruction reads memory |
| `isMemoryWrite()` | `bool` | True if instruction writes memory |
| `isPrefixed()` | `bool` | True if instruction has a prefix (x86) |
| `isSymbolized()` | `bool` | True if any expression contains symbolic variables |
| `isTainted()` | `bool` | True if any expression is tainted |
| `isWriteBack()` | `bool` | True if instruction performs write-back (ARM) |
| `isUpdateFlag()` | `bool` | True if instruction updates flags (ARM) |
| `isThumb()` | `bool` | True if Thumb instruction (ARM32) |

**Sources:** [src/libtriton/bindings/python/objects/pyInstruction.cpp:540-669](), [src/libtriton/arch/instruction.cpp:367-501]()

### Instruction Mutation Methods

| Method | Parameters | Description |
|--------|------------|-------------|
| `setAddress(addr)` | `integer` | Sets instruction address |
| `setOpcode(bytes)` | `bytes` | Sets opcode bytes |
| `setThreadId(tid)` | `integer` | Sets thread ID |

**Sources:** [src/libtriton/bindings/python/objects/pyInstruction.cpp:672-716](), [src/libtriton/arch/instruction.cpp:124-152]()

## PyRegister Class

The `PyRegister` class wraps `triton::arch::Register` and represents a CPU register operand.

### Register Properties

**Diagram: Register Hierarchy and Properties**

```mermaid
graph TB
    subgraph "PyRegister Methods"
        getId["getId()"]
        getName["getName()"]
        getSize["getSize()"]
        getBitSize["getBitSize()"]
        getBitvector["getBitvector()"]
        getType["getType()"]
    end
    
    subgraph "Register Core"
        id["id: register_e"]
        name["name: string"]
        parent["parent: Register"]
        bitvector["BitsVector<br/>high, low"]
    end
    
    subgraph "Architecture-Specific"
        ShiftAttr["Shift Attributes<br/>shiftType, shiftImm, shiftReg"]
        ExtendAttr["Extend Attributes<br/>extendType, extendSize"]
        VASAttr["VAS Attribute<br/>vasType"]
        MutableAttr["mutable flag"]
    end
    
    getId --> id
    getName --> name
    getSize --> bitvector
    getBitSize --> bitvector
    getBitvector --> bitvector
    getType --> id
    
    id --> ShiftAttr
    id --> ExtendAttr
    id --> VASAttr
    id --> MutableAttr
    
    style getId fill:#f9f9f9
    style id fill:#e8e8e8
```

| Method | Return Type | Description |
|--------|-------------|-------------|
| `getId()` | `REG` enum | Returns register ID (e.g., `REG.X86_64.RAX`) |
| `getName()` | `string` | Returns register name (e.g., `"rax"`) |
| `getSize()` | `integer` | Returns size in bytes |
| `getBitSize()` | `integer` | Returns size in bits |
| `getBitvector()` | `BitsVector` | Returns bit range (high:low) |
| `getType()` | `OPERAND` enum | Returns `OPERAND.REG` |
| `isMutable()` | `bool` | True if register is mutable (not XZR/WZR) |
| `isOverlapWith(other)` | `bool` | True if registers overlap |

**Sources:** [src/libtriton/bindings/python/objects/pyRegister.cpp:154-301](), [src/libtriton/bindings/python/objects/pyRegister.cpp:31-138]()

### ARM-Specific Register Attributes

For AArch64 and ARM32 architectures, registers may have additional attributes:

| Method | Return Type | Description | Architecture |
|--------|-------------|-------------|--------------|
| `getShiftType()` | `SHIFT` enum | Returns shift type (LSL, LSR, ASR, ROR) | AArch64, ARM32 |
| `getShiftImmediate()` | `integer` | Returns shift immediate value | AArch64, ARM32 |
| `getShiftRegister()` | `REG` enum | Returns shift register | ARM32 |
| `getExtendType()` | `EXTEND` enum | Returns extend type (UXTB, SXTW, etc.) | AArch64 |
| `getExtendSize()` | `integer` | Returns extend size in bits | AArch64 |
| `getVASType()` | `VAS` enum | Returns vector arrangement (v8B, v4H, etc.) | AArch64 |

**Sources:** [src/libtriton/bindings/python/objects/pyRegister.cpp:174-271](), [src/libtriton/bindings/python/objects/pyRegister.cpp:83-131]()

## PyMemoryAccess Class

The `PyMemoryAccess` class wraps `triton::arch::MemoryAccess` and represents a memory operand with complex addressing modes.

### Memory Access Components

**Diagram: Memory Addressing Components**

```mermaid
graph LR
    subgraph "Memory Address Calculation"
        LEA["Effective Address<br/>LEA Computation"]
        Base["Base Register"]
        Index["Index Register"]
        Scale["Scale<br/>Immediate"]
        Disp["Displacement<br/>Immediate"]
        Segment["Segment Register"]
    end
    
    subgraph "PyMemoryAccess Methods"
        getAddress["getAddress()"]
        getLeaAst["getLeaAst()"]
        getBaseRegister["getBaseRegister()"]
        getIndexRegister["getIndexRegister()"]
        getScale["getScale()"]
        getDisplacement["getDisplacement()"]
        getSegmentRegister["getSegmentRegister()"]
        getSize["getSize()"]
    end
    
    LEA --> Base
    LEA --> Index
    LEA --> Scale
    LEA --> Disp
    LEA --> Segment
    
    getAddress --> LEA
    getLeaAst --> LEA
    getBaseRegister --> Base
    getIndexRegister --> Index
    getScale --> Scale
    getDisplacement --> Disp
    getSegmentRegister --> Segment
    getSize --> LEA
    
    style LEA fill:#e8e8e8
    style getAddress fill:#f9f9f9
```

The effective address is computed as: `segment:(base + index * scale + displacement)`

| Method | Return Type | Description |
|--------|-------------|-------------|
| `getAddress()` | `integer` | Returns computed effective address |
| `getLeaAst()` | `AstNode` | Returns AST for address computation |
| `getBaseRegister()` | `Register` | Returns base register |
| `getIndexRegister()` | `Register` | Returns index register |
| `getScale()` | `Immediate` | Returns scale factor |
| `getDisplacement()` | `Immediate` | Returns displacement offset |
| `getSegmentRegister()` | `Register` | Returns segment register (x86) |
| `getSize()` | `integer` | Returns access size in bytes |
| `getBitSize()` | `integer` | Returns access size in bits |
| `getBitvector()` | `BitsVector` | Returns bit range |
| `getType()` | `OPERAND` enum | Returns `OPERAND.MEM` |
| `isOverlapWith(other)` | `bool` | True if memory regions overlap |

**Sources:** [src/libtriton/bindings/python/objects/pyMemoryAccess.cpp:165-299](), [src/libtriton/bindings/python/objects/pyMemoryAccess.cpp:31-149]()

### Memory Access Mutation Methods

| Method | Parameters | Description |
|--------|------------|-------------|
| `setBaseRegister(reg)` | `Register` | Sets base register |
| `setIndexRegister(reg)` | `Register` | Sets index register |
| `setScale(imm)` | `Immediate` | Sets scale factor |
| `setDisplacement(imm)` | `Immediate` | Sets displacement |

**Sources:** [src/libtriton/bindings/python/objects/pyMemoryAccess.cpp:302-377]()

## PyImmediate Class

The `PyImmediate` class wraps `triton::arch::Immediate` and represents a constant operand.

### Immediate Properties

| Method | Return Type | Description |
|--------|-------------|-------------|
| `getValue()` | `integer` | Returns immediate value |
| `getSize()` | `integer` | Returns size in bytes |
| `getBitSize()` | `integer` | Returns size in bits |
| `getBitvector()` | `BitsVector` | Returns bit range |
| `getType()` | `OPERAND` enum | Returns `OPERAND.IMM` |
| `setValue(value, size)` | `void` | Sets value and size |

### ARM-Specific Immediate Attributes

Similar to registers, immediates in ARM architectures may have shift attributes:

| Method | Return Type | Description | Architecture |
|--------|-------------|-------------|--------------|
| `getShiftType()` | `SHIFT` enum | Returns shift type | AArch64, ARM32 |
| `getShiftImmediate()` | `integer` | Returns shift immediate | AArch64, ARM32 |
| `getShiftRegister()` | `REG` enum | Returns shift register | ARM32 |

**Sources:** [src/libtriton/bindings/python/objects/pyImmediate.cpp:128-231](), [src/libtriton/bindings/python/objects/pyImmediate.cpp:32-112]()

## PyBitsVector Class

The `PyBitsVector` class wraps `triton::arch::BitsVector` and represents bit position ranges used by registers, memory, and immediates.

| Method | Return Type | Description |
|--------|-------------|-------------|
| `getHigh()` | `integer` | Returns highest bit position |
| `getLow()` | `integer` | Returns lowest bit position |
| `getVectorSize()` | `integer` | Returns size in bits (high - low + 1) |
| `getMaxValue()` | `integer` | Returns maximum value (2^size - 1) |

Example: For an 8-bit register like `ah` with bits [15:8], `getHigh()` returns 15, `getLow()` returns 8, and `getVectorSize()` returns 8.

**Sources:** [src/libtriton/bindings/python/objects/pyBitsVector.cpp:82-119](), [src/libtriton/bindings/python/objects/pyBitsVector.cpp:27-66]()

## Type Conversion and Wrapper Pattern

**Diagram: C++ to Python Object Conversion**

```mermaid
graph TB
    subgraph "Python Conversion Functions"
        PyInstruction_fn["PyInstruction(Instruction&)"]
        PyRegister_fn["PyRegister(Register&)"]
        PyMemoryAccess_fn["PyMemoryAccess(MemoryAccess&)"]
        PyImmediate_fn["PyImmediate(Immediate&)"]
        PyBitsVector_fn["PyBitsVector(BitsVector&)"]
    end
    
    subgraph "Python Object Creation"
        PyObject_NEW["PyObject_NEW()"]
        PyType_Ready["PyType_Ready()"]
    end
    
    subgraph "C++ Objects"
        CppInst2["C++ Instruction"]
        CppReg2["C++ Register"]
        CppMem2["C++ MemoryAccess"]
        CppImm2["C++ Immediate"]
        CppBV2["C++ BitsVector"]
    end
    
    subgraph "Python Objects"
        Instruction_Object["Instruction_Object<br/>inst: Instruction*"]
        Register_Object["Register_Object<br/>reg: Register*"]
        MemoryAccess_Object["MemoryAccess_Object<br/>mem: MemoryAccess*"]
        Immediate_Object["Immediate_Object<br/>imm: Immediate*"]
        BitsVector_Object["BitsVector_Object<br/>bv: BitsVector*"]
    end
    
    CppInst2 --> PyInstruction_fn
    CppReg2 --> PyRegister_fn
    CppMem2 --> PyMemoryAccess_fn
    CppImm2 --> PyImmediate_fn
    CppBV2 --> PyBitsVector_fn
    
    PyInstruction_fn --> PyType_Ready
    PyRegister_fn --> PyType_Ready
    PyMemoryAccess_fn --> PyType_Ready
    PyImmediate_fn --> PyType_Ready
    PyBitsVector_fn --> PyType_Ready
    
    PyType_Ready --> PyObject_NEW
    
    PyObject_NEW --> Instruction_Object
    PyObject_NEW --> Register_Object
    PyObject_NEW --> MemoryAccess_Object
    PyObject_NEW --> Immediate_Object
    PyObject_NEW --> BitsVector_Object
    
    style PyInstruction_fn fill:#f9f9f9
    style CppInst2 fill:#e8e8e8
    style Instruction_Object fill:#d0d0d0
```

Each Python wrapper function (e.g., `PyInstruction()`) performs the following steps:

1. **Type Initialization**: Calls `PyType_Ready()` to ensure the Python type is initialized
2. **Object Allocation**: Uses `PyObject_NEW()` to allocate a new Python object
3. **C++ Object Copy**: Creates a new copy of the C++ object (by value) and stores the pointer
4. **Return**: Returns the `PyObject*` to Python

This pattern ensures that Python objects own their C++ counterparts, managing memory through Python's reference counting.

**Sources:** [src/libtriton/bindings/python/objects/pyInstruction.cpp:810-828](), [src/libtriton/bindings/python/objects/pyRegister.cpp:453-462](), [src/libtriton/bindings/python/objects/pyMemoryAccess.cpp:438-447](), [src/libtriton/bindings/python/objects/pyImmediate.cpp:333-342]()

## Method Callback Tables

Each Python class defines a `PyMethodDef` array mapping Python method names to C function callbacks:

**Instruction_callbacks example:**
```cpp
PyMethodDef Instruction_callbacks[] = {
    {"getAddress",       Instruction_getAddress,       METH_NOARGS, ""},
    {"getOperands",      Instruction_getOperands,      METH_NOARGS, ""},
    {"getLoadAccess",    Instruction_getLoadAccess,    METH_NOARGS, ""},
    {"setAddress",       Instruction_setAddress,       METH_O,      ""},
    {nullptr,            nullptr,                      0,           nullptr}
};
```

The callback functions follow this pattern:
1. Extract the C++ object pointer from the Python object
2. Call the corresponding C++ method
3. Convert the result to a Python object
4. Handle exceptions and return the result or error

**Sources:** [src/libtriton/bindings/python/objects/pyInstruction.cpp:738-757](), [src/libtriton/bindings/python/objects/pyRegister.cpp:368-384](), [src/libtriton/bindings/python/objects/pyMemoryAccess.cpp:393-413](), [src/libtriton/bindings/python/objects/pyImmediate.cpp:253-264]()

## Usage Example

```python
from triton import TritonContext, ARCH, Instruction, OPERAND

ctxt = TritonContext()
ctxt.setArchitecture(ARCH.X86_64)

# Create and process instruction: mov rax, [rbx + rcx*8 + 0x10]
inst = Instruction(0x400000, b"\x48\x8b\x44\xcb\x10")
ctxt.processing(inst)

print(f"Address: {hex(inst.getAddress())}")
print(f"Size: {inst.getSize()} bytes")
print(f"Disassembly: {inst.getDisassembly()}")

# Access operands
for idx, op in enumerate(inst.getOperands()):
    print(f"Operand {idx}: ", end="")
    
    if op.getType() == OPERAND.REG:
        print(f"Register {op.getName()}, size={op.getSize()}")
    
    elif op.getType() == OPERAND.MEM:
        print(f"Memory @{hex(op.getAddress())}, size={op.getSize()}")
        print(f"  Base: {op.getBaseRegister().getName()}")
        print(f"  Index: {op.getIndexRegister().getName()}")
        print(f"  Scale: {op.getScale().getValue()}")
        print(f"  Disp: {hex(op.getDisplacement().getValue())}")
        print(f"  LEA: {op.getLeaAst()}")
    
    elif op.getType() == OPERAND.IMM:
        print(f"Immediate {hex(op.getValue())}, size={op.getSize()}")

# Check access tracking
for mem, ast in inst.getLoadAccess():
    print(f"Load from {hex(mem.getAddress())}: {ast}")

for reg, ast in inst.getReadRegisters():
    print(f"Read register {reg.getName()}: {ast}")
```

**Sources:** [src/libtriton/bindings/python/objects/pyInstruction.cpp:19-107](), [src/libtriton/bindings/python/objects/pyMemoryAccess.cpp:19-93]()

---

# Page: AST Node Bindings

# AST Node Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/libtriton/ast/ast.cpp](src/libtriton/ast/ast.cpp)
- [src/libtriton/ast/astContext.cpp](src/libtriton/ast/astContext.cpp)
- [src/libtriton/ast/representations/astPythonRepresentation.cpp](src/libtriton/ast/representations/astPythonRepresentation.cpp)
- [src/libtriton/ast/representations/astSmtRepresentation.cpp](src/libtriton/ast/representations/astSmtRepresentation.cpp)
- [src/libtriton/bindings/python/namespaces/initAstNodeNamespace.cpp](src/libtriton/bindings/python/namespaces/initAstNodeNamespace.cpp)
- [src/libtriton/bindings/python/objects/pyAstContext.cpp](src/libtriton/bindings/python/objects/pyAstContext.cpp)
- [src/libtriton/bindings/python/objects/pyAstNode.cpp](src/libtriton/bindings/python/objects/pyAstNode.cpp)
- [src/libtriton/bindings/python/objects/pyBitsVector.cpp](src/libtriton/bindings/python/objects/pyBitsVector.cpp)
- [src/libtriton/bindings/python/objects/pyImmediate.cpp](src/libtriton/bindings/python/objects/pyImmediate.cpp)
- [src/libtriton/bindings/python/objects/pyInstruction.cpp](src/libtriton/bindings/python/objects/pyInstruction.cpp)
- [src/libtriton/bindings/python/objects/pyMemoryAccess.cpp](src/libtriton/bindings/python/objects/pyMemoryAccess.cpp)
- [src/libtriton/bindings/python/objects/pyPathConstraint.cpp](src/libtriton/bindings/python/objects/pyPathConstraint.cpp)
- [src/libtriton/bindings/python/objects/pyRegister.cpp](src/libtriton/bindings/python/objects/pyRegister.cpp)
- [src/libtriton/bindings/python/objects/pySolverModel.cpp](src/libtriton/bindings/python/objects/pySolverModel.cpp)
- [src/libtriton/bindings/python/objects/pySymbolicExpression.cpp](src/libtriton/bindings/python/objects/pySymbolicExpression.cpp)
- [src/libtriton/bindings/python/objects/pySymbolicVariable.cpp](src/libtriton/bindings/python/objects/pySymbolicVariable.cpp)
- [src/libtriton/includes/triton/ast.hpp](src/libtriton/includes/triton/ast.hpp)
- [src/libtriton/includes/triton/astContext.hpp](src/libtriton/includes/triton/astContext.hpp)
- [src/libtriton/includes/triton/astEnums.hpp](src/libtriton/includes/triton/astEnums.hpp)
- [src/libtriton/includes/triton/astPythonRepresentation.hpp](src/libtriton/includes/triton/astPythonRepresentation.hpp)
- [src/libtriton/includes/triton/astSmtRepresentation.hpp](src/libtriton/includes/triton/astSmtRepresentation.hpp)

</details>



This document describes the Python bindings for AST (Abstract Syntax Tree) nodes in Triton. AST nodes are the fundamental building blocks for representing symbolic expressions, and the Python bindings provide a natural, operator-based interface for constructing and manipulating them.

For information about creating AST nodes through the factory methods, see PyTritonContext [4.1](#4.1). For information about symbolic expressions that contain AST nodes, see Symbolic Execution Bindings [4.4](#4.4). For the underlying C++ AST node types, see AST Node Types [3.2.1](#3.2.1).

## PyAstNode Wrapper Class

The `PyAstNode` class wraps the C++ `SharedAbstractNode` (a `shared_ptr<AbstractNode>`) and exposes it to Python. This wrapper enables Python scripts to work with AST nodes using Pythonic syntax, including operator overloading for arithmetic, bitwise, and comparison operations.

```mermaid
graph TB
    subgraph "Python Space"
        PyAstNode["PyAstNode<br/>Python Object"]
        PyOperators["Python Operators<br/>+, -, *, /, &, |, ^, <<, >>, ~, ==, !="]
        PyMethods["Python Methods<br/>evaluate(), getBitvectorSize()<br/>getChildren(), getHash()"]
    end
    
    subgraph "C++ Space"
        SharedAbstractNode["SharedAbstractNode<br/>shared_ptr&lt;AbstractNode&gt;"]
        AbstractNode["AbstractNode<br/>Base Class"]
        ConcreteNodes["Concrete Node Types<br/>BvaddNode, BvandNode<br/>BvorNode, etc."]
    end
    
    subgraph "Binding Layer"
        PyAstNode_AsAstNode["PyAstNode_AsAstNode<br/>Macro Accessor"]
        OperatorFunctions["Operator Functions<br/>AstNode_operatorAdd<br/>AstNode_operatorSub<br/>AstNode_operatorAnd"]
        MethodFunctions["Method Functions<br/>AstNode_evaluate<br/>AstNode_getBitvectorSize"]
    end
    
    PyAstNode --> PyAstNode_AsAstNode
    PyOperators --> OperatorFunctions
    PyMethods --> MethodFunctions
    
    PyAstNode_AsAstNode --> SharedAbstractNode
    OperatorFunctions --> SharedAbstractNode
    MethodFunctions --> SharedAbstractNode
    
    SharedAbstractNode --> AbstractNode
    AbstractNode --> ConcreteNodes
```

**Sources:** [src/libtriton/bindings/python/objects/pyAstNode.cpp:1-944]()

## Python Operator Overloading

The Python bindings overload standard Python operators to create corresponding AST nodes. This enables writing symbolic expressions using natural arithmetic syntax.

### Operator Mapping Table

| Python Operator | SMT-LIB2 Operation | AST Node Type | Implementation Function |
|-----------------|-------------------|---------------|-------------------------|
| `a + b` | `(bvadd a b)` | BVADD_NODE | `AstNode_operatorAdd` |
| `a - b` | `(bvsub a b)` | BVSUB_NODE | `AstNode_operatorSub` |
| `a * b` | `(bvmul a b)` | BVMUL_NODE | `AstNode_operatorMul` |
| `a / b` | `(bvudiv a b)` | BVUDIV_NODE | `AstNode_operatorDiv` |
| `a % b` | `(bvurem a b)` | BVUREM_NODE | `AstNode_operatorRem` |
| `a & b` | `(bvand a b)` | BVAND_NODE | `AstNode_operatorAnd` |
| `a \| b` | `(bvor a b)` | BVOR_NODE | `AstNode_operatorOr` |
| `a ^ b` | `(bvxor a b)` | BVXOR_NODE | `AstNode_operatorXor` |
| `a << b` | `(bvshl a b)` | BVSHL_NODE | `AstNode_operatorShl` |
| `a >> b` | `(bvlshr a b)` | BVLSHR_NODE | `AstNode_operatorShr` |
| `~a` | `(bvnot a)` | BVNOT_NODE | `AstNode_operatorNot` |
| `-a` | `(bvneg a)` | BVNEG_NODE | `AstNode_operatorNeg` |
| `a == b` | `(= a b)` | EQUAL_NODE | `AstNode_richcompare` |
| `a != b` | `(not (= a b))` | LNOT(EQUAL_NODE) | `AstNode_richcompare` |
| `a < b` | `(bvult a b)` | BVULT_NODE | `AstNode_richcompare` |
| `a <= b` | `(bvule a b)` | BVULE_NODE | `AstNode_richcompare` |
| `a > b` | `(bvugt a b)` | BVUGT_NODE | `AstNode_richcompare` |
| `a >= b` | `(bvuge a b)` | BVUGE_NODE | `AstNode_richcompare` |

**Sources:** [src/libtriton/bindings/python/objects/pyAstNode.cpp:118-140](), [src/libtriton/bindings/python/objects/pyAstNode.cpp:445-816]()

### Operator Implementation Flow

```mermaid
graph LR
    subgraph "Python Expression"
        PythonExpr["rax + 0x10"]
    end
    
    subgraph "Operator Overload"
        PyAdd["__add__<br/>AstNode_operatorAdd"]
        TypeCheck["PyAstNode_Check"]
        GetContext["node->getContext()"]
    end
    
    subgraph "AST Construction"
        ContextBvadd["astContext->bvadd()"]
        BvaddNode["new BvaddNode"]
        InitNode["node->init()"]
    end
    
    subgraph "Result"
        ReturnPyAstNode["PyAstNode()<br/>Wrap result"]
    end
    
    PythonExpr --> PyAdd
    PyAdd --> TypeCheck
    TypeCheck --> GetContext
    GetContext --> ContextBvadd
    ContextBvadd --> BvaddNode
    BvaddNode --> InitNode
    InitNode --> ReturnPyAstNode
```

**Sources:** [src/libtriton/bindings/python/objects/pyAstNode.cpp:445-471]()

## Mixed-Type Operations

The Python 3 bindings support mixed-type operations between `AstNode` objects and Python integers. When an integer is used with an AST node, it is automatically converted to a bitvector node with the same size as the AST operand.

### Type Conversion Logic

```mermaid
graph TD
    OpCall["Operator Called<br/>e.g., rax + 5"]
    CheckLeft{"Left operand<br/>is AstNode?"}
    CheckRight{"Right operand<br/>is AstNode?"}
    CheckIntLeft{"Left is<br/>integer?"}
    CheckIntRight{"Right is<br/>integer?"}
    
    ConvertLeft["Convert left int to BV<br/>ast->bv(value, right->size)"]
    ConvertRight["Convert right int to BV<br/>ast->bv(value, left->size)"]
    DirectOp["Direct operation<br/>Both are AstNodes"]
    ErrorReturn["Return TypeError"]
    
    OpCall --> CheckLeft
    CheckLeft -->|Yes| CheckRight
    CheckLeft -->|No| CheckIntLeft
    
    CheckRight -->|Yes| DirectOp
    CheckRight -->|No| CheckIntRight
    
    CheckIntLeft -->|Yes| ConvertLeft
    CheckIntLeft -->|No| ErrorReturn
    
    CheckIntRight -->|Yes| ConvertRight
    CheckIntRight -->|No| ErrorReturn
    
    ConvertLeft --> DirectOp
    ConvertRight --> DirectOp
```

**Example from implementation:**
```python
# In Python 3, this code:
rax_node + 0x10

# Triggers conversion at pyAstNode.cpp:455-460
# The integer 0x10 is converted to:
ast->bv(0x10, rax_node->getBitvectorSize())
```

**Sources:** [src/libtriton/bindings/python/objects/pyAstNode.cpp:447-460](), [src/libtriton/bindings/python/objects/pyAstNode.cpp:474-490]()

## PyAstNode Methods

The `PyAstNode` class exposes the following methods to Python:

### Core Query Methods

| Method | Return Type | Description | C++ Source |
|--------|-------------|-------------|------------|
| `equalTo(AstNode)` | `bool` | Compares trees for structural equality | `AbstractNode::equalTo` |
| `evaluate()` | `integer` | Returns concrete evaluation of the tree | `AbstractNode::evaluate` |
| `getHash()` | `integer` | Returns hash signature of the AST | `AbstractNode::getHash` |
| `getLevel()` | `integer` | Returns the depth level of the tree | `AbstractNode::getLevel` |
| `getBitvectorSize()` | `integer` | Returns size in bits | `AbstractNode::getBitvectorSize` |
| `getBitvectorMask()` | `integer` | Returns mask for the bitvector size | `AbstractNode::getBitvectorMask` |
| `getType()` | `AST_NODE` enum | Returns node type (e.g., BVADD_NODE) | `AbstractNode::getType` |

### Tree Structure Methods

| Method | Return Type | Description |
|--------|-------------|-------------|
| `getChildren()` | `[AstNode, ...]` | Returns list of child nodes |
| `getParents()` | `[AstNode, ...]` | Returns list of parent nodes |
| `setChild(index, node)` | `void` | Replaces child at index |

### Type Check Methods

| Method | Return Type | Description |
|--------|-------------|-------------|
| `isArray()` | `bool` | True for ARRAY_NODE or STORE_NODE |
| `isLogical()` | `bool` | True for logical nodes (EQUAL, LAND, etc.) |
| `isSigned()` | `bool` | True if MSB is 1 |
| `isSymbolized()` | `bool` | True if contains symbolic variables |

### Specialized Accessor Methods

| Method | Return Type | Description | Availability |
|--------|-------------|-------------|--------------|
| `getInteger()` | `integer` | Returns integer value | INTEGER_NODE only |
| `getString()` | `string` | Returns string value | STRING_NODE only |
| `getSymbolicExpression()` | `SymbolicExpression` | Returns symbolic expression | REFERENCE_NODE only |
| `getSymbolicVariable()` | `SymbolicVariable` | Returns symbolic variable | VARIABLE_NODE only |

**Sources:** [src/libtriton/bindings/python/objects/pyAstNode.cpp:157-402](), [src/libtriton/bindings/python/objects/pyAstNode.cpp:28-141]()

## PyAstNode Type Definition

The Python type object for `AstNode` is configured with operator and method slots:

```mermaid
graph TB
    subgraph "PyTypeObject AstNode_Type"
        TypeName["tp_name: 'AstNode'"]
        Dealloc["tp_dealloc<br/>AstNode_dealloc"]
        Hash["tp_hash<br/>AstNode_hash"]
        Str["tp_repr/tp_str<br/>AstNode_str"]
        RichCompare["tp_richcompare<br/>AstNode_richcompare"]
    end
    
    subgraph "Number Protocol"
        NumAdd["nb_add<br/>AstNode_operatorAdd"]
        NumSub["nb_subtract<br/>AstNode_operatorSub"]
        NumMul["nb_multiply<br/>AstNode_operatorMul"]
        NumDiv["nb_true_divide<br/>AstNode_operatorDiv"]
        NumRem["nb_remainder<br/>AstNode_operatorRem"]
        NumNeg["nb_negative<br/>AstNode_operatorNeg"]
        NumAnd["nb_and<br/>AstNode_operatorAnd"]
        NumOr["nb_or<br/>AstNode_operatorOr"]
        NumXor["nb_xor<br/>AstNode_operatorXor"]
        NumInvert["nb_invert<br/>AstNode_operatorNot"]
        NumLshift["nb_lshift<br/>AstNode_operatorShl"]
        NumRshift["nb_rshift<br/>AstNode_operatorShr"]
    end
    
    subgraph "Methods"
        Methods["tp_methods<br/>AstNode_callbacks"]
        MethodList["equalTo, evaluate<br/>getBitvectorSize<br/>getChildren, etc."]
    end
    
    TypeName --> Dealloc
    TypeName --> Hash
    TypeName --> Str
    TypeName --> RichCompare
    TypeName --> NumAdd
    NumAdd --> NumSub
    NumSub --> NumMul
    TypeName --> Methods
    Methods --> MethodList
```

**Sources:** [src/libtriton/bindings/python/objects/pyAstNode.cpp:847-944]()

## Object Lifecycle and Memory Management

The Python binding manages memory through shared pointers. When a `PyAstNode` is created, it holds a `SharedAbstractNode` (shared pointer) to the underlying C++ AST node.

### Reference Counting Flow

```mermaid
graph LR
    subgraph "Creation"
        CreatePyObj["PyObject_New<br/>AstNode_Object"]
        StoreSharedPtr["Store SharedAbstractNode<br/>in PyObject"]
    end
    
    subgraph "Usage"
        PythonRef["Python references<br/>refcount managed by Python"]
        SharedPtrRef["SharedAbstractNode refcount<br/>managed by shared_ptr"]
    end
    
    subgraph "Destruction"
        PyDealloc["Python __del__<br/>AstNode_dealloc"]
        SharedPtrRelease["shared_ptr reset<br/>Automatic C++ cleanup"]
    end
    
    CreatePyObj --> StoreSharedPtr
    StoreSharedPtr --> PythonRef
    PythonRef --> SharedPtrRef
    PythonRef --> PyDealloc
    PyDealloc --> SharedPtrRelease
```

The destructor at line 150-154 sets the `SharedAbstractNode` to `nullptr`, which decrements the shared pointer reference count and triggers C++ object cleanup when the last reference is released.

**Sources:** [src/libtriton/bindings/python/objects/pyAstNode.cpp:150-154](), [src/libtriton/bindings/python/objects/pyAstNode.cpp:847-851]()

## Usage Examples

### Building AST Expressions with Operators

```python
# Given two register AST nodes from symbolic execution
rax_ast = ctx.getSymbolicRegister(ctx.registers.rax).getAst()
rbx_ast = ctx.getSymbolicRegister(ctx.registers.rbx).getAst()

# Use operators to build complex expressions
result = (rax_ast & 0xFF) | (rbx_ast << 8)
# Equivalent to: (bvor (bvand rax (_ bv255 64)) (bvshl rbx (_ bv8 64)))

# Comparison operators return logical nodes
constraint = rax_ast == 0x1234
# Equivalent to: (= rax (_ bv4660 64))

# Combine with bitwise NOT
masked = ~(rax_ast ^ rbx_ast)
# Equivalent to: (bvnot (bvxor rax rbx))
```

### Querying AST Node Properties

```python
# Create an expression
expr = rax_ast + rbx_ast

# Query properties
print(f"Type: {expr.getType()}")              # AST_NODE.BVADD
print(f"Size: {expr.getBitvectorSize()}")     # 64
print(f"Hash: {hex(expr.getHash())}")         # Unique hash
print(f"Evaluated: {expr.evaluate()}")        # Concrete value
print(f"Symbolized: {expr.isSymbolized()}")   # True if has symvars

# Traverse children
for child in expr.getChildren():
    print(f"Child: {child}")
```

### Type-Specific Node Access

```python
# For REFERENCE_NODE - get the symbolic expression it refers to
if node.getType() == AST_NODE.REFERENCE:
    sym_expr = node.getSymbolicExpression()
    print(f"References expression #{sym_expr.getId()}")

# For VARIABLE_NODE - get the symbolic variable
if node.getType() == AST_NODE.VARIABLE:
    sym_var = node.getSymbolicVariable()
    print(f"Variable: {sym_var.getName()}")

# For INTEGER_NODE - get the integer value
if node.getType() == AST_NODE.INTEGER:
    value = node.getInteger()
    print(f"Integer: {value}")
```

**Sources:** [src/libtriton/bindings/python/objects/pyAstNode.cpp:28-52](), [src/libtriton/bindings/python/objects/pyAstNode.cpp:231-314]()

## Relationship to AstContext

While this page covers the `PyAstNode` wrapper itself, AST nodes are typically created through the `AstContext` factory methods (documented in [4.1](#4.1)). The operator overloading on `PyAstNode` internally calls back to the `AstContext` to create new nodes:

```python
# When you write:
result = node1 + node2

# The implementation does:
ast_context = node1.getContext()
return ast_context.bvadd(node1, node2)
```

This ensures all nodes are properly registered with the context and benefit from optimizations and constant folding.

**Sources:** [src/libtriton/bindings/python/objects/pyAstNode.cpp:463-464]()

---

# Page: Symbolic Execution Bindings

# Symbolic Execution Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/libtriton/bindings/python/objects/pyAstNode.cpp](src/libtriton/bindings/python/objects/pyAstNode.cpp)
- [src/libtriton/bindings/python/objects/pyBitsVector.cpp](src/libtriton/bindings/python/objects/pyBitsVector.cpp)
- [src/libtriton/bindings/python/objects/pyImmediate.cpp](src/libtriton/bindings/python/objects/pyImmediate.cpp)
- [src/libtriton/bindings/python/objects/pyInstruction.cpp](src/libtriton/bindings/python/objects/pyInstruction.cpp)
- [src/libtriton/bindings/python/objects/pyMemoryAccess.cpp](src/libtriton/bindings/python/objects/pyMemoryAccess.cpp)
- [src/libtriton/bindings/python/objects/pyPathConstraint.cpp](src/libtriton/bindings/python/objects/pyPathConstraint.cpp)
- [src/libtriton/bindings/python/objects/pyRegister.cpp](src/libtriton/bindings/python/objects/pyRegister.cpp)
- [src/libtriton/bindings/python/objects/pySolverModel.cpp](src/libtriton/bindings/python/objects/pySolverModel.cpp)
- [src/libtriton/bindings/python/objects/pySymbolicExpression.cpp](src/libtriton/bindings/python/objects/pySymbolicExpression.cpp)
- [src/libtriton/bindings/python/objects/pySymbolicVariable.cpp](src/libtriton/bindings/python/objects/pySymbolicVariable.cpp)

</details>



This page documents the Python bindings for Triton's symbolic execution objects. These bindings provide Python wrappers for four core symbolic execution classes: `SymbolicVariable`, `SymbolicExpression`, `SolverModel`, and `PathConstraint`. These objects represent the key data structures used during symbolic execution, including symbolic variables that mark inputs, symbolic expressions that describe operations, solver models that contain constraint solutions, and path constraints that track branch conditions.

For information about the underlying C++ symbolic engine, see [SymbolicEngine](#3.1). For AST node bindings used within symbolic expressions, see [AST Node Bindings](#4.3). For the main Python context that orchestrates these objects, see [PyTritonContext](#4.1).

## Architecture Overview

The symbolic execution bindings wrap four primary C++ classes into Python objects, each serving a distinct role in symbolic analysis:

```mermaid
graph TB
    subgraph "Python Layer"
        PySymVar["PySymbolicVariable<br/>Wrapper Object"]
        PySymExpr["PySymbolicExpression<br/>Wrapper Object"]
        PySolverMod["PySolverModel<br/>Wrapper Object"]
        PyPathCons["PyPathConstraint<br/>Wrapper Object"]
    end
    
    subgraph "C++ Core Layer"
        SymVar["SharedSymbolicVariable<br/>shared_ptr"]
        SymExpr["SharedSymbolicExpression<br/>shared_ptr"]
        SolverModel["SolverModel<br/>raw object"]
        PathConstraint["PathConstraint<br/>raw object"]
    end
    
    subgraph "Related C++ Objects"
        AstNode["SharedAbstractNode<br/>AST representation"]
        RegMem["Register / MemoryAccess<br/>Origin tracking"]
    end
    
    PySymVar -.wraps.-> SymVar
    PySymExpr -.wraps.-> SymExpr
    PySolverMod -.wraps.-> SolverModel
    PyPathCons -.wraps.-> PathConstraint
    
    SymVar -.has.-> RegMem
    SymExpr -.has.-> AstNode
    SymExpr -.has.-> RegMem
    SolverModel -.references.-> SymVar
    PathConstraint -.has.-> AstNode
```

**Sources:** [src/libtriton/bindings/python/objects/pySymbolicVariable.cpp:1-367](), [src/libtriton/bindings/python/objects/pySymbolicExpression.cpp:1-432](), [src/libtriton/bindings/python/objects/pySolverModel.cpp:1-234](), [src/libtriton/bindings/python/objects/pyPathConstraint.cpp:1-309]()

## SymbolicVariable Bindings

The `SymbolicVariable` class represents a symbolic input or unknown value in the symbolic execution engine. Each symbolic variable has a unique identifier and can be associated with a register or memory location.

### SymbolicVariable Structure

```mermaid
graph LR
    subgraph "SymbolicVariable_Object"
        PyObj["PyObject_HEAD"]
        SymVarPtr["SharedSymbolicVariable symVar"]
    end
    
    subgraph "SharedSymbolicVariable Properties"
        ID["usize id<br/>Unique identifier"]
        Name["string name<br/>SymVar_N format"]
        Alias["string alias<br/>User-defined"]
        Comment["string comment<br/>User annotation"]
        Size["uint32 size<br/>Bit size"]
        Type["SYMBOLIC type<br/>REGISTER/MEMORY/UNDEFINED"]
        Origin["uint64 origin<br/>Register ID or address"]
    end
    
    SymVarPtr --> ID
    SymVarPtr --> Name
    SymVarPtr --> Alias
    SymVarPtr --> Comment
    SymVarPtr --> Size
    SymVarPtr --> Type
    SymVarPtr --> Origin
```

**Sources:** [src/libtriton/bindings/python/objects/pySymbolicVariable.cpp:281-344]()

### Key Methods

| Method | Return Type | Description |
|--------|-------------|-------------|
| `getAlias()` | `string` | Returns user-defined alias for the variable |
| `getBitSize()` | `integer` | Returns bit size of the variable (e.g., 64) |
| `getComment()` | `string` | Returns user annotation |
| `getId()` | `integer` | Returns unique variable ID |
| `getName()` | `string` | Returns canonical name (e.g., `SymVar_18`) |
| `getOrigin()` | `integer` | Returns register ID or memory address |
| `getType()` | `SYMBOLIC` | Returns `REGISTER_VARIABLE`, `MEMORY_VARIABLE`, or `UNDEFINED_VARIABLE` |
| `setAlias(string)` | `void` | Sets alias for the variable |
| `setComment(string)` | `void` | Sets annotation |

**Sources:** [src/libtriton/bindings/python/objects/pySymbolicVariable.cpp:267-278]()

### Type System

The `SymbolicVariable` type determines its origin:

| Type | Origin Meaning | Usage |
|------|----------------|-------|
| `REGISTER_VARIABLE` | Register ID from `REG` namespace | Variable represents a register's symbolic state |
| `MEMORY_VARIABLE` | 64-bit memory address | Variable represents a memory cell's symbolic state |
| `UNDEFINED_VARIABLE` | Always 0 | Variable created without specific origin |

**Sources:** [src/libtriton/bindings/python/objects/pySymbolicVariable.cpp:64-69]()

### Identity and Comparison

The Python wrapper implements hash and rich comparison based on the variable's ID:

```mermaid
graph TD
    Hash["__hash__()<br/>Returns variable ID"]
    RichCmp["__richcompare__()<br/>Compares IDs"]
    
    Hash --> UseCase1["Dictionary keys<br/>Set membership"]
    RichCmp --> UseCase2["Sorting<br/>Equality checks"]
```

**Sources:** [src/libtriton/bindings/python/objects/pySymbolicVariable.cpp:222-264]()

## SymbolicExpression Bindings

The `SymbolicExpression` class represents a symbolic computation assigned to a register or memory location. Each expression contains an AST that describes the symbolic operation and metadata about its origin.

### SymbolicExpression Structure

```mermaid
graph TB
    subgraph "SymbolicExpression_Object"
        PyObj2["PyObject_HEAD"]
        SymExprPtr["SharedSymbolicExpression symExpr"]
    end
    
    subgraph "SharedSymbolicExpression Properties"
        ExprID["usize id<br/>Expression ID"]
        AST["SharedAbstractNode ast<br/>Symbolic AST tree"]
        ExprComment["string comment"]
        Disasm["string disassembly<br/>Source instruction"]
        ExprType["SYMBOLIC type<br/>REGISTER/MEMORY"]
        OriginReg["Register originRegister"]
        OriginMem["MemoryAccess originMemory"]
        Tainted["bool isTainted"]
    end
    
    SymExprPtr --> ExprID
    SymExprPtr --> AST
    SymExprPtr --> ExprComment
    SymExprPtr --> Disasm
    SymExprPtr --> ExprType
    SymExprPtr --> OriginReg
    SymExprPtr --> OriginMem
    SymExprPtr --> Tainted
```

**Sources:** [src/libtriton/bindings/python/objects/pySymbolicExpression.cpp:348-411]()

### Key Methods

| Method | Return Type | Description |
|--------|-------------|-------------|
| `getAst()` | `AstNode` | Returns AST root representing the expression |
| `getComment()` | `string` | Returns user annotation |
| `getDisassembly()` | `string` | Returns disassembly of source instruction |
| `getId()` | `integer` | Returns unique expression ID |
| `getNewAst()` | `AstNode` | Returns duplicate AST for modification |
| `getOrigin()` | `Register` or `MemoryAccess` | Returns where expression is assigned |
| `getType()` | `SYMBOLIC` | Returns `REGISTER_EXPRESSION` or `MEMORY_EXPRESSION` |
| `isMemory()` | `bool` | True if assigned to memory |
| `isRegister()` | `bool` | True if assigned to register |
| `isSymbolized()` | `bool` | True if AST contains symbolic variables |
| `isTainted()` | `bool` | True if expression is tainted |
| `setAst(node)` | `void` | Replaces AST root |
| `setComment(string)` | `void` | Sets annotation |

**Sources:** [src/libtriton/bindings/python/objects/pySymbolicExpression.cpp:330-345]()

### Origin Tracking

The `getOrigin()` method returns different types based on the expression's assignment target:

```mermaid
graph TD
    GetOrigin["getOrigin() called"]
    
    GetOrigin --> CheckType{"Expression Type?"}
    
    CheckType -->|isRegister=true| ReturnReg["Return PyRegister<br/>originRegister"]
    CheckType -->|isMemory=true| ReturnMem["Return PyMemoryAccess<br/>originMemory"]
    CheckType -->|neither| ReturnNone["Return Py_None"]
```

**Sources:** [src/libtriton/bindings/python/objects/pySymbolicExpression.cpp:198-212]()

### AST Relationship

Each `SymbolicExpression` contains a root AST node that can be accessed and modified:

- `getAst()` returns a shared reference to the expression's AST
- `getNewAst()` creates a duplicate for safe modification
- `setAst(node)` replaces the expression's AST entirely

**Sources:** [src/libtriton/bindings/python/objects/pySymbolicExpression.cpp:148-155](), [src/libtriton/bindings/python/objects/pySymbolicExpression.cpp:188-195](), [src/libtriton/bindings/python/objects/pySymbolicExpression.cpp:273-284]()

## SolverModel Bindings

The `SolverModel` class represents a solution from the SMT solver, providing concrete values for symbolic variables that satisfy a given constraint. Each model associates a symbolic variable with its solved value.

### SolverModel Structure

```mermaid
graph LR
    subgraph "SolverModel_Object"
        PyObj3["PyObject_HEAD"]
        ModelPtr["SolverModel* model"]
    end
    
    subgraph "SolverModel Properties"
        ModelID["usize id<br/>Variable ID"]
        Value["uint512 value<br/>Concrete value"]
        Variable["SharedSymbolicVariable<br/>Reference to variable"]
    end
    
    ModelPtr --> ModelID
    ModelPtr --> Value
    ModelPtr --> Variable
```

**Sources:** [src/libtriton/bindings/python/objects/pySolverModel.cpp:154-217]()

### Key Methods

| Method | Return Type | Description |
|--------|-------------|-------------|
| `getId()` | `integer` | Returns model ID (same as variable ID) |
| `getValue()` | `integer` | Returns concrete value assigned by solver |
| `getVariable()` | `SymbolicVariable` | Returns the symbolic variable this models |

**Sources:** [src/libtriton/bindings/python/objects/pySolverModel.cpp:146-151]()

### Usage Pattern

The typical workflow for using solver models:

```mermaid
sequenceDiagram
    participant User
    participant PyTritonContext as TritonContext
    participant Solver as SMT Solver
    participant Model as SolverModel
    
    User->>PyTritonContext: getModel(constraint_ast)
    PyTritonContext->>Solver: Solve constraint
    Solver->>PyTritonContext: Return models dict
    PyTritonContext->>User: {var_id: SolverModel}
    User->>Model: getId()
    Model->>User: variable_id
    User->>Model: getValue()
    Model->>User: 0x11223344
    User->>Model: getVariable()
    Model->>User: SymbolicVariable
```

The `getModel()` call returns a dictionary where keys are symbolic variable IDs and values are `SolverModel` objects containing the solved values.

**Sources:** [src/libtriton/bindings/python/objects/pySolverModel.cpp:19-81]()

## PathConstraint Bindings

The `PathConstraint` class represents a branch condition in the execution path, tracking both the taken branch and alternative branches. This enables path exploration and constraint negation for concolic execution.

### PathConstraint Structure

```mermaid
graph TB
    subgraph "PathConstraint_Object"
        PyObj4["PyObject_HEAD"]
        PCPtr["PathConstraint* pc"]
    end
    
    subgraph "PathConstraint Properties"
        Branches["vector<tuple> branchConstraints<br/>isTaken, srcAddr, dstAddr, constraint"]
        SrcAddr["uint64 sourceAddress<br/>Branch instruction address"]
        TakenAddr["uint64 takenAddress<br/>Taken target address"]
        TakenPred["SharedAbstractNode takenPredicate<br/>Taken condition AST"]
        ThreadID["uint32 threadId"]
        PCComment["string comment"]
        Multiple["bool isMultipleBranches"]
    end
    
    PCPtr --> Branches
    PCPtr --> SrcAddr
    PCPtr --> TakenAddr
    PCPtr --> TakenPred
    PCPtr --> ThreadID
    PCPtr --> PCComment
    PCPtr --> Multiple
```

**Sources:** [src/libtriton/bindings/python/objects/pyPathConstraint.cpp:233-292]()

### Key Methods

| Method | Return Type | Description |
|--------|-------------|-------------|
| `getBranchConstraints()` | `list[dict]` | Returns list of all branch constraints |
| `getComment()` | `string` | Returns user annotation |
| `getSourceAddress()` | `integer` | Returns address of branch instruction |
| `getTakenAddress()` | `integer` | Returns target address of taken branch |
| `getTakenPredicate()` | `AstNode` | Returns AST of taken condition |
| `getThreadId()` | `integer` | Returns thread ID or -1 if undefined |
| `isMultipleBranches()` | `bool` | True if not a direct jump |
| `setComment(string)` | `void` | Sets annotation |

**Sources:** [src/libtriton/bindings/python/objects/pyPathConstraint.cpp:220-230]()

### Branch Constraints Format

The `getBranchConstraints()` method returns a list of dictionaries with the following structure:

| Key | Type | Description |
|-----|------|-------------|
| `isTaken` | `bool` | True if this branch was taken during execution |
| `srcAddr` | `integer` | Address of the branch instruction |
| `dstAddr` | `integer` | Target address if branch goes this way |
| `constraint` | `AstNode` | AST predicate for this branch |

For a conditional branch like `jne 0x55667788` at `0x11223344`:
- If taken: `{isTaken: True, srcAddr: 0x11223344, dstAddr: 0x55667788, constraint: ZF == 0}`
- If not taken: `{isTaken: False, srcAddr: 0x11223344, dstAddr: 0x11223349, constraint: ZF == 1}`

**Sources:** [src/libtriton/bindings/python/objects/pyPathConstraint.cpp:120-140]()

## Type Conversion and Object Lifecycle

The Python bindings implement wrapper functions that convert between C++ and Python representations:

```mermaid
graph TD
    subgraph "C++ to Python Conversion"
        CppSymVar["SharedSymbolicVariable"]
        CppSymExpr["SharedSymbolicExpression"]
        CppModel["SolverModel"]
        CppPC["PathConstraint"]
    end
    
    subgraph "Conversion Functions"
        PySymVarFunc["PySymbolicVariable(symVar)"]
        PySymExprFunc["PySymbolicExpression(symExpr)"]
        PySolverModelFunc["PySolverModel(model)"]
        PyPathConstraintFunc["PyPathConstraint(pc)"]
    end
    
    subgraph "Python Objects"
        PySymVarObj["SymbolicVariable<br/>Python object"]
        PySymExprObj["SymbolicExpression<br/>Python object"]
        PySolverModelObj["SolverModel<br/>Python object"]
        PyPathConstraintObj["PathConstraint<br/>Python object"]
    end
    
    CppSymVar --> PySymVarFunc
    CppSymExpr --> PySymExprFunc
    CppModel --> PySolverModelFunc
    CppPC --> PyPathConstraintFunc
    
    PySymVarFunc --> PySymVarObj
    PySymExprFunc --> PySymExprObj
    PySolverModelFunc --> PySolverModelObj
    PyPathConstraintFunc --> PyPathConstraintObj
```

**Sources:** [src/libtriton/bindings/python/objects/pySymbolicVariable.cpp:347-362](), [src/libtriton/bindings/python/objects/pySymbolicExpression.cpp:414-427](), [src/libtriton/bindings/python/objects/pySolverModel.cpp:220-229](), [src/libtriton/bindings/python/objects/pyPathConstraint.cpp:295-304]()

### Memory Management

Different classes use different memory management strategies:

| Class | C++ Storage | Python Lifetime |
|-------|-------------|-----------------|
| `SymbolicVariable` | `SharedSymbolicVariable` (shared_ptr) | Reference counted, shared with C++ |
| `SymbolicExpression` | `SharedSymbolicExpression` (shared_ptr) | Reference counted, shared with C++ |
| `SolverModel` | `SolverModel*` (raw pointer) | Owned by Python object, deleted on dealloc |
| `PathConstraint` | `PathConstraint*` (raw pointer) | Owned by Python object, deleted on dealloc |

The shared_ptr classes (`SymbolicVariable` and `SymbolicExpression`) are created using `PyObject_CallObject` to ensure proper shared_ptr initialization, while raw pointer classes are created directly with `PyObject_NEW`.

**Sources:** [src/libtriton/bindings/python/objects/pySymbolicVariable.cpp:347-362](), [src/libtriton/bindings/python/objects/pySymbolicExpression.cpp:414-427](), [src/libtriton/bindings/python/objects/pySolverModel.cpp:220-229](), [src/libtriton/bindings/python/objects/pyPathConstraint.cpp:295-304]()

### Deallocation Pattern

All four classes implement the same deallocation pattern to ensure proper cleanup:

1. Flush `stdout` to prevent buffering issues
2. Delete or decrement reference to underlying C++ object
3. Call `tp_free` to release Python memory

**Sources:** [src/libtriton/bindings/python/objects/pySymbolicVariable.cpp:89-93](), [src/libtriton/bindings/python/objects/pySymbolicExpression.cpp:141-145](), [src/libtriton/bindings/python/objects/pySolverModel.cpp:90-94](), [src/libtriton/bindings/python/objects/pyPathConstraint.cpp:113-117]()

## Common Patterns and Integration

These symbolic execution bindings integrate with the broader Triton Python API to enable symbolic analysis workflows:

```mermaid
graph TB
    subgraph "Symbolic Execution Workflow"
        Start["ctxt.symbolizeRegister(reg)"]
        Start --> CreateVar["Returns SymbolicVariable"]
        
        Process["ctxt.processing(inst)"]
        Process --> CreateExpr["Creates SymbolicExpression"]
        
        GetExpr["inst.getSymbolicExpressions()"]
        GetExpr --> ReturnExprs["Returns list of<br/>SymbolicExpression"]
        
        GetModel["ctxt.getModel(constraint)"]
        GetModel --> ReturnModels["Returns dict of<br/>SolverModel"]
        
        GetPC["ctxt.getPathConstraints()"]
        GetPC --> ReturnPCs["Returns list of<br/>PathConstraint"]
    end
    
    subgraph "Query Operations"
        CreateVar --> QueryVar["var.getId()<br/>var.getName()<br/>var.getOrigin()"]
        
        CreateExpr --> QueryExpr["expr.getAst()<br/>expr.isSymbolized()<br/>expr.isTainted()"]
        
        ReturnModels --> QueryModel["model.getValue()<br/>model.getVariable()"]
        
        ReturnPCs --> QueryPC["pc.getBranchConstraints()<br/>pc.isMultipleBranches()"]
    end
```

**Sources:** [src/libtriton/bindings/python/objects/pySymbolicVariable.cpp:37-43](), [src/libtriton/bindings/python/objects/pySymbolicExpression.cpp:29-84](), [src/libtriton/bindings/python/objects/pySolverModel.cpp:29-67](), [src/libtriton/bindings/python/objects/pyPathConstraint.cpp:37-73]()

---

# Page: Python Namespaces

# Python Namespaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/libtriton/arch/x86/x86Specifications.cpp](src/libtriton/arch/x86/x86Specifications.cpp)
- [src/libtriton/bindings/python/namespaces/initArchNamespace.cpp](src/libtriton/bindings/python/namespaces/initArchNamespace.cpp)
- [src/libtriton/bindings/python/namespaces/initOpcodesNamespace.cpp](src/libtriton/bindings/python/namespaces/initOpcodesNamespace.cpp)
- [src/libtriton/bindings/python/namespaces/initRegNamespace.cpp](src/libtriton/bindings/python/namespaces/initRegNamespace.cpp)
- [src/libtriton/context/context.cpp](src/libtriton/context/context.cpp)
- [src/libtriton/includes/triton/archEnums.hpp](src/libtriton/includes/triton/archEnums.hpp)
- [src/libtriton/includes/triton/context.hpp](src/libtriton/includes/triton/context.hpp)
- [src/libtriton/includes/triton/externalLibs.hpp](src/libtriton/includes/triton/externalLibs.hpp)
- [src/libtriton/includes/triton/shortcutRegister.hpp](src/libtriton/includes/triton/shortcutRegister.hpp)
- [src/libtriton/includes/triton/x86Specifications.hpp](src/libtriton/includes/triton/x86Specifications.hpp)

</details>



## Purpose and Scope

This page documents Triton's Python namespaces, which provide enumeration constants for architectures, registers, opcodes, AST node types, and callback events. These namespaces enable type-safe, readable code when working with Triton's Python API by exposing internal C++ enumerations as Python constants.

For information about the overall Python API structure, see [Python API](#4). For specific Python class bindings like `PyTritonContext`, see [PyTritonContext](#4.1).

## Namespace Architecture

Triton exposes five primary namespaces to Python users, each serving a specific purpose in the API:

```mermaid
graph TB
    TritonModule["triton module"]
    
    ARCH["ARCH namespace<br/>Architecture types"]
    REG["REG namespace<br/>Register enumerations"]
    OPCODE["OPCODE namespace<br/>Instruction opcodes"]
    AST_NODE["AST_NODE namespace<br/>AST node types"]
    CALLBACK["CALLBACK namespace<br/>Event callback types"]
    
    TritonModule --> ARCH
    TritonModule --> REG
    TritonModule --> OPCODE
    TritonModule --> AST_NODE
    TritonModule --> CALLBACK
    
    subgraph "Architecture-Specific Sub-namespaces"
        REG_X86["REG.X86"]
        REG_X86_64["REG.X86_64"]
        REG_AARCH64["REG.AARCH64"]
        REG_ARM32["REG.ARM32"]
        REG_RV32["REG.RV32"]
        REG_RV64["REG.RV64"]
    end
    
    REG --> REG_X86
    REG --> REG_X86_64
    REG --> REG_AARCH64
    REG --> REG_ARM32
    REG --> REG_RV32
    REG --> REG_RV64
    
    subgraph "Opcode Sub-namespaces"
        OPCODE_X86["OPCODE.X86"]
        OPCODE_AARCH64["OPCODE.AARCH64"]
        OPCODE_ARM32["OPCODE.ARM32"]
    end
    
    OPCODE --> OPCODE_X86
    OPCODE --> OPCODE_AARCH64
    OPCODE --> OPCODE_ARM32
```

**Sources:** [src/libtriton/bindings/python/namespaces/initRegNamespace.cpp:86-170](), [src/libtriton/bindings/python/namespaces/initArchNamespace.cpp:43-50](), [src/libtriton/bindings/python/namespaces/initOpcodesNamespace.cpp:1-55]()

## ARCH Namespace

The `ARCH` namespace contains constants representing supported CPU architectures. These constants are used when initializing a `TritonContext` with `setArchitecture()`.

### Available Constants

| Constant | C++ Enum | Description |
|----------|----------|-------------|
| `ARCH.AARCH64` | `triton::arch::ARCH_AARCH64` | 64-bit ARM architecture |
| `ARCH.ARM32` | `triton::arch::ARCH_ARM32` | 32-bit ARM architecture |
| `ARCH.RV32` | `triton::arch::ARCH_RV32` | 32-bit RISC-V architecture |
| `ARCH.RV64` | `triton::arch::ARCH_RV64` | 64-bit RISC-V architecture |
| `ARCH.X86` | `triton::arch::ARCH_X86` | 32-bit x86 architecture |
| `ARCH.X86_64` | `triton::arch::ARCH_X86_64` | 64-bit x86 architecture |

### Implementation Mapping

```mermaid
graph LR
    initArchNamespace["initArchNamespace()"]
    archDict["archDict<br/>PyObject*"]
    archEnum["architecture_e<br/>C++ enum"]
    
    PyLongUint32["PyLong_FromUint32()"]
    xPyDict_SetItemString["xPyDict_SetItemString()"]
    
    initArchNamespace --> archDict
    archEnum --> PyLongUint32
    PyLongUint32 --> xPyDict_SetItemString
    archDict --> xPyDict_SetItemString
    
    subgraph "C++ Enums in archEnums.hpp"
        ARCH_AARCH64["ARCH_AARCH64"]
        ARCH_ARM32["ARCH_ARM32"]
        ARCH_X86["ARCH_X86"]
        ARCH_X86_64["ARCH_X86_64"]
        ARCH_RV32["ARCH_RV32"]
        ARCH_RV64["ARCH_RV64"]
    end
    
    archEnum -.contains.-> ARCH_AARCH64
    archEnum -.contains.-> ARCH_ARM32
    archEnum -.contains.-> ARCH_X86
    archEnum -.contains.-> ARCH_X86_64
    archEnum -.contains.-> ARCH_RV32
    archEnum -.contains.-> ARCH_RV64
```

**Sources:** [src/libtriton/bindings/python/namespaces/initArchNamespace.cpp:43-50](), [src/libtriton/includes/triton/archEnums.hpp:32-40]()

## REG Namespace

The `REG` namespace provides architecture-specific register enumerations. Each architecture has its own sub-namespace containing all available registers for that architecture.

### Sub-namespace Structure

Each architecture-specific sub-namespace (e.g., `REG.X86_64`) is implemented as a Python class object containing register ID constants:

```mermaid
graph TB
    initRegNamespace["initRegNamespace()<br/>src/libtriton/bindings/python/namespaces/initRegNamespace.cpp"]
    
    subgraph "Specification Files"
        x86spec["x86.spec<br/>REG_SPEC macros"]
        aarch64spec["aarch64.spec<br/>REG_SPEC macros"]
        arm32spec["arm32.spec<br/>REG_SPEC macros"]
        riscv64spec["riscv64.spec<br/>REG_SPEC macros"]
        riscv32spec["riscv32.spec<br/>REG_SPEC macros"]
    end
    
    subgraph "Generated Namespaces"
        X86_Class["REG.X86 class<br/>xPyClass_New()"]
        X86_64_Class["REG.X86_64 class<br/>xPyClass_New()"]
        AARCH64_Class["REG.AARCH64 class<br/>xPyClass_New()"]
        ARM32_Class["REG.ARM32 class<br/>xPyClass_New()"]
        RV32_Class["REG.RV32 class<br/>xPyClass_New()"]
        RV64_Class["REG.RV64 class<br/>xPyClass_New()"]
    end
    
    subgraph "C++ Register Enums"
        ID_REG_X86_RAX["ID_REG_X86_RAX"]
        ID_REG_AARCH64_X0["ID_REG_AARCH64_X0"]
        ID_REG_ARM32_R0["ID_REG_ARM32_R0"]
        ID_REG_RV64_X0["ID_REG_RV64_X0"]
    end
    
    x86spec --> initRegNamespace
    aarch64spec --> initRegNamespace
    arm32spec --> initRegNamespace
    riscv64spec --> initRegNamespace
    riscv32spec --> initRegNamespace
    
    initRegNamespace --> X86_Class
    initRegNamespace --> X86_64_Class
    initRegNamespace --> AARCH64_Class
    initRegNamespace --> ARM32_Class
    initRegNamespace --> RV32_Class
    initRegNamespace --> RV64_Class
    
    X86_Class -.contains.-> ID_REG_X86_RAX
    AARCH64_Class -.contains.-> ID_REG_AARCH64_X0
    ARM32_Class -.contains.-> ID_REG_ARM32_R0
    RV64_Class -.contains.-> ID_REG_RV64_X0
```

**Sources:** [src/libtriton/bindings/python/namespaces/initRegNamespace.cpp:86-170](), [src/libtriton/includes/triton/archEnums.hpp:66-97]()

### Register Specification Generation

Register constants are generated from architecture specification files using C preprocessor macros. The `REG_SPEC` macro is expanded for each register defined in the `.spec` files:

```mermaid
graph LR
    subgraph "x86.spec File"
        REG_SPEC_Macro["REG_SPEC(UPPER_NAME, ...)"]
    end
    
    subgraph "initRegNamespace.cpp Processing"
        MacroExpansion["#define REG_SPEC(...)<br/>xPyDict_SetItemString()"]
        IncludeSpec["#include triton/x86.spec"]
    end
    
    subgraph "Python Dictionary"
        x8664RegistersDict["x8664RegistersDict"]
        RegisterEntry["'RAX' -> ID_REG_X86_RAX"]
    end
    
    subgraph "Python Class Object"
        X86_64Class["REG.X86_64<br/>xPyClass_New()"]
    end
    
    REG_SPEC_Macro --> MacroExpansion
    MacroExpansion --> IncludeSpec
    IncludeSpec --> x8664RegistersDict
    x8664RegistersDict --> RegisterEntry
    RegisterEntry --> X86_64Class
```

**Sources:** [src/libtriton/bindings/python/namespaces/initRegNamespace.cpp:93-98](), [src/libtriton/bindings/python/namespaces/initRegNamespace.cpp:107-111]()

### Example Register Constants

#### x86_64 Registers (REG.X86_64)

| Constant | Value | Description |
|----------|-------|-------------|
| `REG.X86_64.RAX` | `ID_REG_X86_RAX` | 64-bit accumulator register |
| `REG.X86_64.RBX` | `ID_REG_X86_RBX` | 64-bit base register |
| `REG.X86_64.RCX` | `ID_REG_X86_RCX` | 64-bit counter register |
| `REG.X86_64.RIP` | `ID_REG_X86_RIP` | 64-bit instruction pointer |
| `REG.X86_64.XMM0` | `ID_REG_X86_XMM0` | 128-bit SSE register |
| `REG.X86_64.ZF` | `ID_REG_X86_ZF` | Zero flag |

#### AArch64 Registers (REG.AARCH64)

| Constant | Value | Description |
|----------|-------|-------------|
| `REG.AARCH64.X0` | `ID_REG_AARCH64_X0` | 64-bit general purpose register 0 |
| `REG.AARCH64.SP` | `ID_REG_AARCH64_SP` | Stack pointer |
| `REG.AARCH64.PC` | `ID_REG_AARCH64_PC` | Program counter |
| `REG.AARCH64.V0` | `ID_REG_AARCH64_V0` | 128-bit SIMD register 0 |
| `REG.AARCH64.NZCV` | `ID_REG_AARCH64_NZCV` | Condition flags |

**Sources:** [src/libtriton/bindings/python/namespaces/initRegNamespace.cpp:105-114](), [src/libtriton/bindings/python/namespaces/initRegNamespace.cpp:116-128]()

### Register Access via getRegister()

The namespace constants are used with `TritonContext.getRegister()` to obtain `Register` objects:

```python
# Using REG namespace to get a Register object
rax_register = ctx.getRegister(REG.X86_64.RAX)
print(rax_register)  # Output: rax:64 bv[63..0]

# Alternatively, access via ctx.registers shortcut
rax_register = ctx.registers.x86_rax
```

The `ShortcutRegister` class provides an alternative access pattern, where registers are pre-constructed as attributes on `ctx.registers`.

**Sources:** [src/libtriton/includes/triton/shortcutRegister.hpp:34-175]()

## OPCODE Namespace

The `OPCODE` namespace provides architecture-specific instruction opcode enumerations. These constants are used to identify instruction types when analyzing disassembled code.

### Opcode Mapping Pipeline

```mermaid
graph TB
    subgraph "Capstone Disassembler"
        CapstoneID["Capstone Instruction ID<br/>e.g., X86_INS_ADD"]
    end
    
    subgraph "x86Specifications.cpp"
        capstoneToTriton["capstoneInstructionToTritonInstruction()"]
    end
    
    subgraph "C++ Enum Definition"
        TritonOpcodeEnum["triton::arch::x86::instruction_e<br/>ID_INS_ADD"]
    end
    
    subgraph "Python Namespace"
        initOpcodesNamespace["initOpcodesNamespace()"]
        OPCODE_X86_ADD["OPCODE.X86.ADD"]
    end
    
    CapstoneID --> capstoneToTriton
    capstoneToTriton --> TritonOpcodeEnum
    TritonOpcodeEnum --> initOpcodesNamespace
    initOpcodesNamespace --> OPCODE_X86_ADD
```

**Sources:** [src/libtriton/arch/x86/x86Specifications.cpp:85-2185](), [src/libtriton/bindings/python/namespaces/initOpcodesNamespace.cpp:1-55]()

### x86 Opcode Examples

The x86 architecture has the most extensive opcode set (200+ instructions):

| Constant | Value | Description |
|----------|-------|-------------|
| `OPCODE.X86.ADD` | `ID_INS_ADD` | Add instruction |
| `OPCODE.X86.MOV` | `ID_INS_MOV` | Move instruction |
| `OPCODE.X86.CALL` | `ID_INS_CALL` | Call procedure |
| `OPCODE.X86.JE` | `ID_INS_JE` | Jump if equal |
| `OPCODE.X86.IMUL` | `ID_INS_IMUL` | Signed multiply |
| `OPCODE.X86.PUSH` | `ID_INS_PUSH` | Push to stack |

### Capstone to Triton Opcode Translation

The `x86Specifications::capstoneInstructionToTritonInstruction()` method translates Capstone's instruction IDs to Triton's internal representation:

```mermaid
graph LR
    subgraph "Capstone Library"
        X86_INS_ADD["capstone::X86_INS_ADD"]
        X86_INS_MOV["capstone::X86_INS_MOV"]
    end
    
    subgraph "Translation Method"
        switchStatement["switch (capstone_id)"]
    end
    
    subgraph "Triton Enums"
        ID_INS_ADD["arch::x86::ID_INS_ADD"]
        ID_INS_MOV["arch::x86::ID_INS_MOV"]
    end
    
    X86_INS_ADD --> switchStatement
    X86_INS_MOV --> switchStatement
    switchStatement --> ID_INS_ADD
    switchStatement --> ID_INS_MOV
```

**Sources:** [src/libtriton/arch/x86/x86Specifications.cpp:85-2185](), [src/libtriton/includes/triton/x86Specifications.hpp:54-64]()

## AST_NODE Namespace

The `AST_NODE` namespace contains constants for all Abstract Syntax Tree node types used in symbolic execution. These node types represent operations, values, and references in symbolic expressions.

### AST Node Categories

The namespace organizes approximately 50 AST node types into logical categories:

| Category | Example Constants | Purpose |
|----------|-------------------|---------|
| Concrete Values | `BV_NODE`, `INTEGER_NODE` | Represent concrete bitvector and integer values |
| Arithmetic Operations | `BVADD`, `BVSUB`, `BVMUL`, `BVSDIV` | Bitvector arithmetic |
| Bitwise Operations | `BVAND`, `BVOR`, `BVXOR`, `BVNOT` | Bitwise logic operations |
| Logical Operations | `LAND`, `LOR`, `LNOT`, `ITE` | Boolean logic and conditionals |
| Comparison Operations | `EQUAL`, `BVULT`, `BVUGT`, `BVSLT` | Comparisons (signed/unsigned) |
| Memory Operations | `ARRAY`, `STORE`, `SELECT`, `EXTRACT` | Memory access and manipulation |
| References | `VARIABLE_NODE`, `REFERENCE_NODE` | Symbolic variables and expression references |

**Sources:** Based on system description in Diagram 4 from high-level overview

## CALLBACK Namespace

The `CALLBACK` namespace defines event types that can trigger user-defined callback functions during symbolic execution. This enables users to hook into Triton's execution engine at specific points.

### Callback Event Types

| Constant | Event Trigger | Use Case |
|----------|---------------|----------|
| `GET_CONCRETE_MEMORY_VALUE` | Before reading concrete memory | Provide custom memory values |
| `GET_CONCRETE_REGISTER_VALUE` | Before reading concrete register | Provide custom register values |
| `SET_CONCRETE_MEMORY_VALUE` | Before writing concrete memory | Intercept memory writes |
| `SET_CONCRETE_REGISTER_VALUE` | Before writing concrete register | Intercept register writes |
| `SYMBOLIC_SIMPLIFICATION` | During AST simplification | Apply custom simplification rules |

### Callback Registration Pattern

```python
# Register a callback for memory reads
def my_memory_callback(ctx, mem):
    addr = mem.getAddress()
    print(f"Reading memory at: {hex(addr)}")
    # Return None to use default behavior

ctx.addCallback(CALLBACK.GET_CONCRETE_MEMORY_VALUE, my_memory_callback)
```

**Sources:** [src/libtriton/includes/triton/context.hpp:315-336]()

## Namespace Implementation Details

### Python Object Creation Flow

```mermaid
graph TB
    subgraph "Initialization Phase"
        PyInit["PyInit_triton()"]
        tritonModule["triton module<br/>PyModule"]
    end
    
    subgraph "Dictionary Creation"
        archDict["archDict = xPyDict_New()"]
        regDict["registersDict = xPyDict_New()"]
        opcodeDict["opcodeDict = xPyDict_New()"]
    end
    
    subgraph "Namespace Population"
        initArchNS["initArchNamespace(archDict)"]
        initRegNS["initRegNamespace(regDict)"]
        initOpcodeNS["initOpcodesNamespace(opcodeDict)"]
    end
    
    subgraph "Module Attachment"
        PyModule_AddObject["PyModule_AddObject(tritonModule, 'ARCH', archDict)"]
    end
    
    PyInit --> tritonModule
    tritonModule --> archDict
    tritonModule --> regDict
    tritonModule --> opcodeDict
    
    archDict --> initArchNS
    regDict --> initRegNS
    opcodeDict --> initOpcodeNS
    
    initArchNS --> PyModule_AddObject
    initRegNS --> PyModule_AddObject
    initOpcodeNS --> PyModule_AddObject
```

**Sources:** [src/libtriton/bindings/python/namespaces/initArchNamespace.cpp:43-50](), [src/libtriton/bindings/python/namespaces/initRegNamespace.cpp:86-170]()

### xPyDict_SetItemString and xPyClass_New

The namespace implementation uses two key utility functions:

1. **xPyDict_SetItemString()**: Adds constant entries to Python dictionaries
2. **xPyClass_New()**: Creates class objects for nested namespaces (e.g., `REG.X86_64`)

```mermaid
graph LR
    subgraph "For Simple Namespaces (ARCH)"
        Dict1["Python Dict"]
        SetItem1["xPyDict_SetItemString(dict, 'X86_64', value)"]
    end
    
    subgraph "For Nested Namespaces (REG)"
        Dict2["Python Dict"]
        Class["xPyClass_New(None, dict, 'X86_64')"]
        SetItem2["xPyDict_SetItemString(parent, 'X86_64', class)"]
    end
    
    Dict1 --> SetItem1
    Dict2 --> Class
    Class --> SetItem2
```

**Sources:** [src/libtriton/bindings/python/namespaces/initArchNamespace.cpp:44-49](), [src/libtriton/bindings/python/namespaces/initRegNamespace.cpp:100-101]()

## Common Usage Patterns

### Pattern 1: Architecture Initialization

```python
from triton import TritonContext, ARCH

ctx = TritonContext()
ctx.setArchitecture(ARCH.X86_64)
```

### Pattern 2: Register Manipulation

```python
from triton import REG

# Get register object
rax = ctx.getRegister(REG.X86_64.RAX)

# Set concrete value
ctx.setConcreteRegisterValue(rax, 0x4141414141414141)

# Get concrete value
value = ctx.getConcreteRegisterValue(rax)
```

### Pattern 3: Instruction Type Checking

```python
from triton import OPCODE

inst = Instruction(b"\x48\x01\xd8")  # add rax, rbx
ctx.disassembly(inst)

if inst.getType() == OPCODE.X86.ADD:
    print("This is an ADD instruction")
```

### Pattern 4: AST Node Type Inspection

```python
from triton import AST_NODE

# Get symbolic expression
expr = ctx.getSymbolicExpression(42)
ast = expr.getAst()

if ast.getType() == AST_NODE.BVADD:
    print("Root node is a bitvector addition")
```

**Sources:** Based on usage examples from documentation comments in [src/libtriton/bindings/python/namespaces/initRegNamespace.cpp:34-39]()

## Namespace Constant Values

All namespace constants resolve to C++ enum integer values. The Python bindings use `PyLong_FromUint32()` to convert these values to Python integers:

| Namespace | Python Type | Underlying C++ Type |
|-----------|-------------|---------------------|
| `ARCH.*` | `int` | `triton::arch::architecture_e` |
| `REG.*.*` | `int` | `triton::arch::register_e` |
| `OPCODE.*.*` | `int` | `triton::arch::x86::instruction_e` (and equivalents) |
| `AST_NODE.*` | `int` | AST node type enums |
| `CALLBACK.*` | `int` | `triton::callbacks::callback_e` |

These integer values can be compared directly and stored in Python data structures without requiring special handling.

**Sources:** [src/libtriton/includes/triton/archEnums.hpp:32-40](), [src/libtriton/includes/triton/archEnums.hpp:66-97]()

---

# Page: Build System and Development

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codecov.yml](.github/workflows/codecov.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/linux.yml](.github/workflows/linux.yml)
- [.github/workflows/osx.yml](.github/workflows/osx.yml)
- [.github/workflows/python.yml](.github/workflows/python.yml)
- [.github/workflows/vcpkg.yml](.github/workflows/vcpkg.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [Dockerfile](Dockerfile)
- [doc/CMakeLists.txt](doc/CMakeLists.txt)
- [setup.py](setup.py)
- [src/libtriton/CMakeLists.txt](src/libtriton/CMakeLists.txt)
- [src/libtriton/arch/irBuilder.cpp](src/libtriton/arch/irBuilder.cpp)
- [src/libtriton/includes/triton/irBuilder.hpp](src/libtriton/includes/triton/irBuilder.hpp)
- [src/scripts/docker/Dockerfile](src/scripts/docker/Dockerfile)
- [src/scripts/docker/build-docker-image.sh](src/scripts/docker/build-docker-image.sh)
- [src/scripts/docker/build-wheel-linux.sh](src/scripts/docker/build-wheel-linux.sh)
- [src/scripts/macos/delocate-wheel-custom.py](src/scripts/macos/delocate-wheel-custom.py)
- [src/testers/CMakeLists.txt](src/testers/CMakeLists.txt)
- [src/testers/unittests/test_examples.py](src/testers/unittests/test_examples.py)

</details>



This document explains Triton's build system, focusing on how to configure, compile, and package the library across different platforms. The build system is based on CMake and supports several important configuration options, dependencies, and platform-specific considerations.

For information about testing the framework, see [Testing Framework](#5.1).

## 1. Overview

Triton uses CMake (minimum version 3.20) as its primary build system, supporting Windows, Linux, and macOS platforms. The build system handles:

1. Configuration and compilation of the core C++ library
2. Generation of Python bindings
3. Management of external dependencies
4. Testing across different architectures
5. Packaging and distribution

```mermaid
flowchart TD
    subgraph "Build System Components"
        CMake["CMake Build System"]
        MainCMake["Main CMakeLists.txt"]
        LibTritonCMake["src/libtriton/CMakeLists.txt"]
        TestCMake["src/testers/CMakeLists.txt"]
        DocCMake["doc/CMakeLists.txt"]
        SetupPy["setup.py"]
        CIDeploy["CI/CD Workflows"]
    end

    CMake --> MainCMake
    MainCMake --> LibTritonCMake
    MainCMake --> TestCMake
    MainCMake --> DocCMake
    MainCMake -.-> SetupPy
    CIDeploy -.-> SetupPy
    CIDeploy -.-> MainCMake
```

Sources: [CMakeLists.txt:7-232](), [src/libtriton/CMakeLists.txt:1-381](), [src/testers/CMakeLists.txt:1-88](), [doc/CMakeLists.txt:1-71](), [setup.py:1-219]()

## 2. Configuration and Build Options

The build system provides several configuration options that control which features are enabled and how the library is built.

### 2.1 Core Build Options

| Option | Default | Description |
|--------|---------|-------------|
| `BUILD_SHARED_LIBS` | ON | Build Triton as a shared library (DLL/SO/DYLIB) |
| `Z3_INTERFACE` | ON | Enable Z3 SMT solver support |
| `BITWUZLA_INTERFACE` | OFF | Enable Bitwuzla SMT solver support |
| `LLVM_INTERFACE` | OFF | Enable LLVM lifting support |
| `BOOST_INTERFACE` | OFF | Use Boost for multiprecision (falls back to wide-integer if OFF) |
| `ASAN` | OFF | Enable Address Sanitizer |
| `GCOV` | OFF | Enable code coverage |
| `MSVC_STATIC` | OFF | Use statically-linked runtime library (Windows only) |

### 2.2 Dependent Options

These options depend on `BUILD_SHARED_LIBS` being enabled:

| Option | Default | Description |
|--------|---------|-------------|
| `BUILD_EXAMPLES` | ON | Build example programs |
| `ENABLE_TEST` | ON | Enable test suite |
| `PYTHON_BINDINGS` | ON | Build Python bindings |
| `PYTHON_BINDINGS_AUTOCOMPLETE` | OFF | Generate Python autocomplete stub file |

Sources: [CMakeLists.txt:22-38]()

## 3. Build Process Flow

The following diagram illustrates the standard build process:

```mermaid
flowchart TD
    Start(["Start Build"]) --> Configure["Configure with CMake"]
    Configure --> Dependencies["Resolve Dependencies"]
    Dependencies --> CompileCore["Compile Core Library"]
    CompileCore --> BuildBindings["Build Python Bindings\n(if enabled)"]
    BuildBindings --> RunTests["Run Tests\n(if enabled)"]
    RunTests --> Package["Package Library"]
    Package --> Install["Install"]
    
    subgraph "Configuration Steps"
        Configure -- "Define Build Options" --> SetFlags["Set Compiler Flags"]
        Configure -- "Platform Detection" --> SetPlatform["Set Platform-Specific Options"]
        Configure -- "Dependency Check" --> FindDeps["Find Required Dependencies"]
    end
    
    subgraph "Compilation Steps"
        CompileCore --> SymbolicEngine["Build Symbolic Engine"]
        CompileCore --> TaintEngine["Build Taint Engine"]
        CompileCore --> SolverBackends["Build Solver Backends"]
        CompileCore --> Architecture["Build Architecture Support"]
    end
```

Sources: [CMakeLists.txt:7-232](), [src/libtriton/CMakeLists.txt:1-381](), [setup.py:42-186]()

## 4. Dependency Management

Triton requires several external libraries to function properly. The build system attempts to locate these dependencies and provides configuration options to specify their locations manually.

### 4.1 Core Dependencies

- **Capstone** (required, version ≥ 5.0): Disassembly framework
- **Python** (required for Python bindings): Used for scripting and bindings
- **CMake** (required, version ≥ 3.20): Build system

### 4.2 Optional Dependencies

- **Z3** (optional): SMT solver, enabled with `Z3_INTERFACE`
- **Bitwuzla** (optional): SMT solver, enabled with `BITWUZLA_INTERFACE`
- **LLVM** (optional): Used for code lifting, enabled with `LLVM_INTERFACE`
- **Boost** (optional): Used for multiprecision, enabled with `BOOST_INTERFACE`

### 4.3 Dependency Resolution Process

```mermaid
flowchart TD
    Start(["Build Starts"]) --> CheckCMake["Check CMake Version ≥ 3.20"]
    CheckCMake --> CheckCapstone["Find Capstone (Required)"]
    
    CheckCapstone --> CheckZ3["Find Z3\n(if Z3_INTERFACE=ON)"]
    CheckCapstone --> CheckBitwuzla["Find Bitwuzla\n(if BITWUZLA_INTERFACE=ON)"]
    CheckCapstone --> CheckLLVM["Find LLVM\n(if LLVM_INTERFACE=ON)"]
    CheckCapstone --> CheckBoost["Find Boost\n(if BOOST_INTERFACE=ON)"]
    
    CheckZ3 -- "Z3 Found" --> ConfigZ3["Configure Z3 Support"]
    CheckZ3 -- "Z3 Not Found" --> ErrorZ3["Error: Z3 Required"]
    
    CheckBitwuzla -- "Bitwuzla Found" --> ConfigBitwuzla["Configure Bitwuzla Support"]
    CheckBitwuzla -- "Bitwuzla Not Found" --> ErrorBitwuzla["Error: Bitwuzla Required"]
    
    CheckLLVM -- "LLVM Found" --> ConfigLLVM["Configure LLVM Support"]
    CheckLLVM -- "LLVM Not Found" --> ErrorLLVM["Error: LLVM Required"]
    
    CheckBoost -- "Boost Found" --> ConfigBoost["Configure Boost Support"]
    CheckBoost -- "Boost Not Found" --> FallbackWideInt["Fallback to wide-integer"]
    
    ConfigZ3 --> ContinueBuild
    ConfigBitwuzla --> ContinueBuild
    ConfigLLVM --> ContinueBuild
    ConfigBoost --> ContinueBuild
    FallbackWideInt --> ContinueBuild
    
    ContinueBuild(["Continue Build Process"])
```

Sources: [CMakeLists.txt:151-226](), [setup.py:65-143]()

## 5. Platform-Specific Details

The build system includes specific configurations for different operating systems:

### 5.1 Linux

- Uses the standard shared library format (.so)
- RPATH is set to allow finding dependencies
- Python library detection is automatic
- Code coverage (GCOV) is available on Linux

### 5.2 macOS

- Special OSX policies are set for correct handling of RPATH and Clang
- Uses the .dylib extension for shared libraries
- Python framework detection is handled differently
- Additional processing for wheel packages using `delocate`

### 5.3 Windows

- MSVC settings for static/dynamic runtime linking
- Parallel building with `/MP` flag
- Uses .dll for shared libraries and .pyd for Python extensions
- Special handling for Windows Store Python detection

Sources: [CMakeLists.txt:50-77](), [CMakeLists.txt:141-149](), [src/libtriton/CMakeLists.txt:303-321](), [.github/workflows/python.yml:67-149](), [.github/workflows/osx.yml:1-95]()

## 6. Python Bindings and Packaging

When enabled, the build system generates Python bindings and can create wheel packages for distribution.

```mermaid
flowchart TD
    Start(["Python Bindings Build"]) --> CheckPython["Check Python Version"]
    CheckPython --> BuildTriton["Build C++ Triton Library"]
    BuildTriton --> BindingCode["Compile Python Binding Code"]
    BindingCode --> CreateModule["Create Python Module"]
    
    subgraph "Optional Steps"
        CreateModule -- "If PYTHON_BINDINGS_AUTOCOMPLETE=ON" --> GenStub["Generate Autocomplete Stub"]
        CreateModule -- "For Wheel Distribution" --> BuildWheel["Create Wheel Package"]
        BuildWheel --> RepairWheel["Repair Wheel (Platform-specific)"]
    end
    
    CreateModule --> CopyModule["Copy Module to Install Location"]
    GenStub -- "If enabled" --> CopyStub["Copy Stub to Install Location"]
    
    CopyModule --> Finish(["Python Bindings Ready"])
    CopyStub --> Finish
```

### 6.1 Python Version Detection

The build system searches for Python in a specific order, respecting virtual environments and user-specified versions.

### 6.2 Wheel Package Building

For distribution, Triton can be packaged as a Python wheel:

1. On Linux, wheels are built using the manylinux container
2. On Windows, wheels are built and repaired using delvewheel
3. On macOS, wheels are built and repaired using delocate

Sources: [CMakeLists.txt:47-121](), [src/libtriton/CMakeLists.txt:366-380](), [.github/workflows/python.yml:1-270](), [setup.py:42-186]()

## 7. Testing Integration

The build system integrates with CTest for running tests:

```mermaid
flowchart LR
    subgraph "Test Types"
        UnitTests["Unit Tests"]
        ArchTests["Architecture Tests"]
        PythonTests["Python Tests"]
        GCOVTests["Coverage Tests"]
    end

    subgraph "Test Infrastructure"
        CTest["CTest"]
        PythonUnittest["Python unittest"]
        CMakeCheck["make check"]
    end
    
    CTest --> UnitTests
    CTest --> ArchTests
    PythonUnittest --> PythonTests
    CMakeCheck --> CTest
    CMakeCheck --> PythonUnittest
    CMakeCheck -- "If GCOV=ON" --> GCOVTests
```

Tests are run automatically on various platforms through GitHub Actions workflows.

Sources: [CMakeLists.txt:40-45](), [src/testers/CMakeLists.txt:1-88](), [.github/workflows/linux.yml:1-89](), [.github/workflows/osx.yml:1-95](), [.github/workflows/codecov.yml:1-87]()

## 8. Installation and Packaging

The build system provides targets for installation and packaging:

### 8.1 Library Installation

Triton installs the following components:

- The main Triton library (shared or static)
- Header files to `${CMAKE_INSTALL_INCLUDEDIR}/triton`
- CMake package configuration files to `lib/cmake/triton`
- Python bindings to the appropriate Python site-packages directory

### 8.2 CMake Package

Triton provides a CMake package that can be used by other projects:

- `tritonConfig.cmake`
- `tritonConfigVersion.cmake`
- `tritonTargets.cmake`

This allows using Triton in other CMake projects with `find_package(triton)`.

Sources: [src/libtriton/CMakeLists.txt:324-363](), [setup.py:191-218]()

## 9. Docker Build Support

Triton provides Docker containers for building and testing:

1. A general development container defined in the root `Dockerfile`
2. A specialized container for building Python wheels

```mermaid
flowchart TD
    subgraph "Docker Containers"
        DevDocker["Development Docker"]
        WheelDocker["Wheel Building Docker"]
    end
    
    subgraph "Docker Build Scripts"
        BuildImage["build-docker-image.sh"]
        BuildWheel["build-wheel-linux.sh"]
    end
    
    BuildImage --> WheelDocker
    WheelDocker --> BuildWheel
    BuildWheel --> Wheels["Python Wheels\n(manylinux)"]
    
    DevDocker --> FullBuild["Complete Triton Build"]
```

Sources: [Dockerfile:1-90](), [src/scripts/docker/Dockerfile:1-53](), [src/scripts/docker/build-docker-image.sh:1-15](), [src/scripts/docker/build-wheel-linux.sh:1-113](), [.github/workflows/docker.yml:1-14]()

## 10. Continuous Integration

Triton uses GitHub Actions for continuous integration, with workflows for:

1. Testing on Linux, macOS, and Windows
2. Building Python wheels
3. Measuring code coverage
4. Testing vcpkg integration
5. Building and testing Docker images

Each workflow runs builds with different configurations to ensure compatibility.

Sources: [.github/workflows/linux.yml:1-89](), [.github/workflows/osx.yml:1-95](), [.github/workflows/python.yml:1-270](), [.github/workflows/codecov.yml:1-87](), [.github/workflows/vcpkg.yml:1-96](), [.github/workflows/docker.yml:1-14]()

## 11. Custom Configuration Examples

### Using Custom Dependency Paths

When building with CMake directly:

```bash
cmake -DZ3_INCLUDE_DIRS=/path/to/z3/include \
      -DZ3_LIBRARIES=/path/to/z3/lib/libz3.so \
      -DBITWUZLA_INCLUDE_DIRS=/path/to/bitwuzla/include \
      -DBITWUZLA_LIBRARIES=/path/to/bitwuzla/lib/libbitwuzla.so \
      -DLLVM_INTERFACE=ON \
      -DCMAKE_PREFIX_PATH=/path/to/llvm \
      ..
```

When using setup.py:

```bash
Z3_INCLUDE_DIRS=/path/to/z3/include \
Z3_LIBRARIES=/path/to/z3/lib/libz3.so \
BITWUZLA_INTERFACE=ON \
BITWUZLA_INCLUDE_DIRS=/path/to/bitwuzla/include \
BITWUZLA_LIBRARIES=/path/to/bitwuzla/lib/libbitwuzla.so \
python setup.py build
```

Sources: [CMakeLists.txt:154-180](), [setup.py:73-143]()

---

# Page: CMake Configuration

# CMake Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [doc/CMakeLists.txt](doc/CMakeLists.txt)
- [src/libtriton/CMakeLists.txt](src/libtriton/CMakeLists.txt)
- [src/libtriton/arch/irBuilder.cpp](src/libtriton/arch/irBuilder.cpp)
- [src/libtriton/includes/triton/irBuilder.hpp](src/libtriton/includes/triton/irBuilder.hpp)
- [src/testers/CMakeLists.txt](src/testers/CMakeLists.txt)
- [src/testers/unittests/test_examples.py](src/testers/unittests/test_examples.py)

</details>



This document describes Triton's CMake-based build system, including configuration options, dependency management, multi-level build structure, and target generation. For information about CI/CD workflows that use this build system, see [CI/CD Workflows](#5.3). For dependency details and version requirements, see [Dependencies](#5.2).

## Overview

Triton uses CMake 3.20+ to configure a multi-level build system spanning the core library, Python bindings, examples, tests, and documentation. The build system is organized hierarchically with a root [CMakeLists.txt:1-234]() that defines project-wide options and includes three subdirectories: `src/libtriton/` for the core library, `src/testers/` for test configuration, and `doc/` for documentation generation.

**Sources:** [CMakeLists.txt:1-234](), [src/libtriton/CMakeLists.txt:1-381]()

## CMake Hierarchy

```mermaid
graph TB
    Root["Root CMakeLists.txt<br/>(Project: triton, Version: 1.0.BUILD_NUMBER)"]
    LibTriton["src/libtriton/CMakeLists.txt<br/>(Target: triton)"]
    Testers["src/testers/CMakeLists.txt<br/>(Test Targets)"]
    Doc["doc/CMakeLists.txt<br/>(Documentation Targets)"]
    
    Root -->|add_subdirectory| LibTriton
    Root -->|add_subdirectory| Testers
    Root -->|add_subdirectory| Doc
    
    Root -->|defines| Options["Configuration Options:<br/>Z3_INTERFACE, BITWUZLA_INTERFACE,<br/>LLVM_INTERFACE, PYTHON_BINDINGS,<br/>BUILD_SHARED_LIBS, etc."]
    Root -->|finds| Dependencies["Dependencies:<br/>Capstone (required),<br/>Z3, Bitwuzla, LLVM, Boost (optional)"]
    
    LibTriton -->|generates| ConfigFiles["Generated Files:<br/>includes/triton/version.hpp<br/>includes/triton/config.hpp"]
    LibTriton -->|builds| Artifacts["Build Artifacts:<br/>libtriton.so/.a<br/>triton.pyd/.so (Python)"]
    
    Testers -->|defines| UnicornTests["Unicorn Semantic Tests:<br/>UnicornAArch64Semantics,<br/>UnicornX86Semantics,<br/>UnicornARM32Semantics1-35,<br/>UnicornRiscv64/32Semantics"]
    
    Doc -->|generates| DocTargets["Documentation Targets:<br/>gen_x86_doc_from_spec,<br/>gen_aarch64_doc_from_spec,<br/>gen_arm32_doc_from_spec,<br/>python_autocomplete"]
    
    Options -.controls.-> LibTriton
    Options -.controls.-> Testers
    Options -.controls.-> Doc
    Dependencies -.links to.-> LibTriton
```

**Diagram: CMake Project Structure**

The root CMakeLists defines project metadata [CMakeLists.txt:14-20]() with version numbers read from `.build_number`. It includes subdirectories at [CMakeLists.txt:232-233]() that define specific build targets and test configurations.

**Sources:** [CMakeLists.txt:7-234](), [src/libtriton/CMakeLists.txt:1-381](), [src/testers/CMakeLists.txt:1-89](), [doc/CMakeLists.txt:1-71]()

## Configuration Options

Triton provides multiple CMake options to customize the build. These are defined at [CMakeLists.txt:22-38]() and control which features are compiled into the library.

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `ASAN` | `option` | `OFF` | Enable AddressSanitizer for memory debugging |
| `BITWUZLA_INTERFACE` | `option` | `OFF` | Enable Bitwuzla SMT solver support |
| `BUILD_SHARED_LIBS` | `option` | `ON` | Build shared library instead of static |
| `GCOV` | `option` | `OFF` | Enable code coverage instrumentation |
| `LLVM_INTERFACE` | `option` | `OFF` | Enable LLVM lifting support |
| `MSVC_STATIC` | `option` | `OFF` | Use statically-linked MSVC runtime |
| `Z3_INTERFACE` | `option` | `ON` | Enable Z3 SMT solver support (default) |
| `BOOST_INTERFACE` | `option` | `OFF` | Use Boost multiprecision library |
| `PYTHON_BINDINGS_AUTOCOMPLETE` | `option` | `OFF` | Generate Python stub file for autocomplete |
| `BUILD_EXAMPLES` | `cmake_dependent_option` | `ON` if `BUILD_SHARED_LIBS` | Build C++ examples |
| `ENABLE_TEST` | `cmake_dependent_option` | `ON` if `BUILD_SHARED_LIBS` | Enable testing |
| `PYTHON_BINDINGS` | `cmake_dependent_option` | `ON` if `BUILD_SHARED_LIBS` | Build Python bindings |

**Table: CMake Configuration Options**

Dependent options automatically disable themselves when their dependencies are not met. For example, `PYTHON_BINDINGS` is only available when `BUILD_SHARED_LIBS=ON` [CMakeLists.txt:38]().

**Sources:** [CMakeLists.txt:22-38]()

## Dependency Management

```mermaid
graph LR
    subgraph "Required Dependencies"
        Capstone["Capstone 5+<br/>(Disassembler)"]
    end
    
    subgraph "Optional Dependencies"
        Z3["Z3<br/>(SMT Solver)"]
        Bitwuzla["Bitwuzla<br/>(SMT Solver)"]
        LLVM["LLVM<br/>(Lifting)"]
        Boost["Boost 1.55.0+<br/>(Multiprecision)"]
    end
    
    subgraph "Conditional Dependencies"
        Python3["Python3<br/>(Interpreter + Development)"]
    end
    
    Options["CMake Options"]
    
    Options -->|always required| Capstone
    Options -->|if Z3_INTERFACE=ON| Z3
    Options -->|if BITWUZLA_INTERFACE=ON| Bitwuzla
    Options -->|if LLVM_INTERFACE=ON| LLVM
    Options -->|if BOOST_INTERFACE=ON| Boost
    Options -->|if PYTHON_BINDINGS=ON| Python3
    
    Capstone -->|links to| TritonLib["triton library"]
    Z3 -.optional link.-> TritonLib
    Bitwuzla -.optional link.-> TritonLib
    LLVM -.optional link.-> TritonLib
    Boost -.optional link.-> TritonLib
    Python3 -.conditional link.-> TritonLib
```

**Diagram: Dependency Resolution Flow**

### Capstone (Required)

Capstone is required and must be version 5 or higher [CMakeLists.txt:200-210](). The build system uses `find_package(CAPSTONE 5 REQUIRED)` and links via either the `capstone::capstone` target or `CAPSTONE_INCLUDE_DIRS`/`CAPSTONE_LIBRARIES` variables.

### Z3 (Optional, Default ON)

When `Z3_INTERFACE=ON` [CMakeLists.txt:155-167](), the build system:
1. Calls `find_package(Z3 REQUIRED)`
2. Links to `z3::libz3` target or includes `Z3_INCLUDE_DIRS`
3. Sets `TRITON_Z3_INTERFACE` preprocessor definition
4. Compiles additional source files: [src/libtriton/CMakeLists.txt:172-180]()
   - `ast/z3/tritonToZ3.cpp`
   - `ast/z3/z3ToTriton.cpp`
   - `engines/solver/z3/z3Solver.cpp`

### Bitwuzla (Optional)

When `BITWUZLA_INTERFACE=ON` [CMakeLists.txt:169-181](), similar to Z3:
1. Calls `find_package(BITWUZLA REQUIRED)`
2. Links to `Bitwuzla::bitwuzla` target
3. Sets `TRITON_BITWUZLA_INTERFACE` preprocessor definition
4. Compiles additional source files: [src/libtriton/CMakeLists.txt:182-189]()
   - `ast/bitwuzla/tritonToBitwuzla.cpp`
   - `engines/solver/bitwuzla/bitwuzlaSolver.cpp`

### LLVM (Optional)

When `LLVM_INTERFACE=ON` [CMakeLists.txt:183-198]():
1. Calls `find_package(LLVM REQUIRED CONFIG)`
2. Links to `LLVM` or `LLVM_AVAILABLE_LIBS` depending on `LLVM_LINK_LLVM_DYLIB`
3. Sets `TRITON_LLVM_INTERFACE` preprocessor definition
4. Compiles additional source files: [src/libtriton/CMakeLists.txt:191-199]()
   - `ast/llvm/llvmToTriton.cpp`
   - `ast/llvm/tritonToLLVM.cpp`
   - `engines/lifters/liftingToLLVM.cpp`

### Boost (Optional)

When `BOOST_INTERFACE=ON` [CMakeLists.txt:212-226]():
1. Calls `find_package(Boost 1.55.0)`
2. If found, includes Boost headers and sets `TRITON_BOOST_INTERFACE`
3. If not found, falls back to `wide-integer` headers with `TRITON_BOOST_INTERFACE=OFF`

### Python3 (Conditional)

When `PYTHON_BINDINGS=ON` [CMakeLists.txt:47-121](), the build system performs extensive Python configuration:
1. Locates Python executable [CMakeLists.txt:50-81]()
   - Searches for `python3` or `python` based on platform
   - Validates the executable is not broken
2. Calls `find_package(Python3 COMPONENTS Interpreter Development REQUIRED)` [CMakeLists.txt:98]()
3. Sets up Python paths with `Python3_EXECUTABLE`, `Python3_LIBRARY`, `Python3_INCLUDE_DIR`
4. Configures test targets [CMakeLists.txt:105-120]()

**Sources:** [CMakeLists.txt:151-226](), [src/libtriton/CMakeLists.txt:172-199](), [src/libtriton/CMakeLists.txt:289-301]()

## Source File Organization

```mermaid
graph TB
    subgraph "Core Source Files"
        CoreSrc["LIBTRITON_SOURCE_FILES<br/>(73 files)"]
        CoreHdr["LIBTRITON_HEADER_FILES<br/>(87 files)"]
        CoreRes["LIBTRITON_RESOURCE_FILES<br/>(version.hpp.in, config.hpp.in)"]
    end
    
    subgraph "Conditional Source Files"
        Z3Src["Z3_INTERFACE_SOURCE_FILES<br/>(3 files)"]
        BitwuzlaSrc["BITWUZLA_INTERFACE_SOURCE_FILES<br/>(2 files)"]
        LLVMSrc["LLVM_INTERFACE_SOURCE_FILES<br/>(3 files)"]
        PythonSrc["LIBTRITON_PYTHON_SOURCE_FILES<br/>(18 files)"]
        PythonHdr["LIBTRITON_PYTHON_HEADER_FILES<br/>(5 files)"]
    end
    
    Target["add_library(triton ...)"]
    
    CoreSrc --> Target
    CoreHdr --> Target
    CoreRes --> Target
    
    Z3Src -.if Z3_INTERFACE.-> Target
    BitwuzlaSrc -.if BITWUZLA_INTERFACE.-> Target
    LLVMSrc -.if LLVM_INTERFACE.-> Target
    PythonSrc -.if PYTHON_BINDINGS.-> Target
    PythonHdr -.if PYTHON_BINDINGS.-> Target
```

**Diagram: Source File Aggregation**

The core library target aggregates source files based on configuration [src/libtriton/CMakeLists.txt:268-277]():

### Core Source Files (Always Included)

The `LIBTRITON_SOURCE_FILES` list [src/libtriton/CMakeLists.txt:18-73]() includes:
- Architecture implementations: `arch/architecture.cpp`, `arch/irBuilder.cpp`
- CPU implementations: `arch/arm/aarch64/*.cpp`, `arch/arm/arm32/*.cpp`, `arch/x86/*.cpp`, `arch/riscv/*.cpp`
- AST system: `ast/ast.cpp`, `ast/astContext.cpp`, `ast/representations/*.cpp`
- Engines: `engines/symbolic/*.cpp`, `engines/taint/*.cpp`, `engines/solver/*.cpp`, `engines/synthesis/*.cpp`
- Support: `callbacks/callbacks.cpp`, `context/context.cpp`, `modes/modes.cpp`, `utils/*.cpp`, `stubs/*.cpp`

### Core Header Files (Always Included)

The `LIBTRITON_HEADER_FILES` list [src/libtriton/CMakeLists.txt:76-160]() includes architecture spec files:
- `includes/triton/x86.spec`
- `includes/triton/aarch64.spec`
- `includes/triton/arm32.spec`
- `includes/triton/riscv32.spec`, `includes/triton/riscv64.spec`

### Conditional Compilation

Source files are conditionally added based on CMake options [src/libtriton/CMakeLists.txt:172-251](). This allows the build system to exclude code for disabled features, reducing binary size and dependencies.

**Sources:** [src/libtriton/CMakeLists.txt:18-251]()

## Generated Configuration Files

The build system generates two configuration headers from templates using `configure_file()`:

### version.hpp

Generated from [src/libtriton/CMakeLists.txt:254-258]():
```cmake
configure_file(
    ${CMAKE_CURRENT_SOURCE_DIR}/includes/triton/version.hpp.in
    ${CMAKE_CURRENT_BINARY_DIR}/includes/triton/version.hpp
    IMMEDIATE @ONLY
)
```

This file contains version information read from `.build_number` [CMakeLists.txt:14-17]():
- `VERSION_MAJOR`: 1
- `VERSION_MINOR`: 0
- `VERSION_BUILD`: Content of `.build_number` file

### config.hpp

Generated from [src/libtriton/CMakeLists.txt:261-265]():
```cmake
configure_file(
    ${CMAKE_CURRENT_SOURCE_DIR}/includes/triton/config.hpp.in
    ${CMAKE_CURRENT_BINARY_DIR}/includes/triton/config.hpp
    IMMEDIATE @ONLY
)
```

This file contains preprocessor definitions for enabled features:
- `TRITON_Z3_INTERFACE`: Defined if `Z3_INTERFACE=ON`
- `TRITON_BITWUZLA_INTERFACE`: Defined if `BITWUZLA_INTERFACE=ON`
- `TRITON_LLVM_INTERFACE`: Defined if `LLVM_INTERFACE=ON`
- `TRITON_BOOST_INTERFACE`: Defined if Boost is found

These generated files are included in the public header installation [src/libtriton/CMakeLists.txt:280-282]().

**Sources:** [src/libtriton/CMakeLists.txt:253-265](), [CMakeLists.txt:14-17]()

## Build Targets

```mermaid
graph TB
    subgraph "Primary Targets"
        TritonLib["triton<br/>(Library Target)"]
        PythonTriton["python-triton<br/>(Python Module)"]
    end
    
    subgraph "Test Targets"
        Check["check<br/>(Run All Tests)"]
        TestPython["test-python<br/>(Python Unit Tests)"]
        GcovTest["gcov-test<br/>(Code Coverage)"]
    end
    
    subgraph "Documentation Targets"
        Doc["doc<br/>(Doxygen Documentation)"]
        SpecDocs["gen_*_doc_from_spec<br/>(Extract Architecture Docs)"]
        PyAutocomplete["python_autocomplete<br/>(Stub Generation)"]
    end
    
    TritonLib -->|depends on| PythonTriton
    Check -->|depends on| TritonLib
    TestPython -->|depends on| PythonTriton
    GcovTest -->|depends on| TritonLib
    GcovTest -->|runs| TestPython
    
    Doc -->|depends on| SpecDocs
    PyAutocomplete -->|depends on| SpecDocs
```

**Diagram: Build Target Dependencies**

### triton (Library Target)

The primary library target is defined at [src/libtriton/CMakeLists.txt:268-277](). It:
- Compiles all source files (core + conditional)
- Sets C++17 standard [src/libtriton/CMakeLists.txt:305]() or [src/libtriton/CMakeLists.txt:316]()
- Links dependencies [src/libtriton/CMakeLists.txt:290-301]()
- Exports public headers [src/libtriton/CMakeLists.txt:280-282]()
- Supports both shared and static builds via `BUILD_SHARED_LIBS`

### python-triton (Python Module)

When `PYTHON_BINDINGS=ON`, a custom target creates the Python module [src/libtriton/CMakeLists.txt:367-370]():
```cmake
add_custom_target(python-triton ALL
    COMMAND ${CMAKE_COMMAND} -E copy "$<TARGET_FILE_DIR:triton>/${CMAKE_SHARED_MODULE_PREFIX}triton${CMAKE_SHARED_LIBRARY_SUFFIX}" "$<TARGET_FILE_DIR:triton>/triton${PYTHON_SUFFIX}"
    DEPENDS triton
)
```

This copies the shared library to `triton.pyd` (Windows) or `triton.so` (Unix) [src/libtriton/CMakeLists.txt:11-15]().

### check (Test Execution)

The `check` target [CMakeLists.txt:42-45]() runs CTest with the Python path configured:
```cmake
add_custom_target(check
    COMMAND ${CMAKE_COMMAND} -E env PYTHONPATH="${CMAKE_CURRENT_BINARY_DIR}/src/libtriton" ctest --output-on-failure
    DEPENDS triton
)
```

### test-python (Python Unit Tests)

Defined at [CMakeLists.txt:106-120](), this target:
1. Discovers tests in `src/testers/unittests`
2. Runs with `PYTHONPATH` set to the build directory
3. Uses Python's `unittest` module for test discovery

### gcov-test (Code Coverage)

When `GCOV=ON` on Linux [CMakeLists.txt:123-139](), this target:
1. Zeroes coverage counters with `lcov --zerocounters`
2. Captures initial coverage state
3. Runs `test-python` and `ctest`
4. Captures final coverage with `lcov --capture`
5. Filters system includes
6. Generates HTML report with `genhtml`

**Sources:** [CMakeLists.txt:40-139](), [src/libtriton/CMakeLists.txt:268-380]()

## Test Configuration

The test suite is configured in [src/testers/CMakeLists.txt:1-89]() and only runs on Linux/macOS with Python bindings enabled [src/testers/CMakeLists.txt:3]().

### Test Suites

| Test Name | Command | Count |
|-----------|---------|-------|
| `UnicornAArch64Semantics` | `unicorn_test_aarch64.py` | 1 test |
| `UnicornX86Semantics` | `unicorn_test_x86.py` | 1 test |
| `UnicornRiscv64Semantics` | `unicorn_test_riscv64.py` | 1 test |
| `UnicornRiscv32Semantics` | `unicorn_test_riscv32.py` | 1 test |
| `UnicornARM32Semantics1-35` | Various ARM32 test scripts | 35 tests |

**Table: Semantic Validation Tests**

ARM32 has extensive test coverage [src/testers/CMakeLists.txt:10-44]() with 35 separate tests covering:
- Branch instructions (ARM and Thumb modes)
- Data processing operations
- Load/store instructions
- ARM/Thumb interworking
- Conditional execution (`IT` blocks)
- Crypto test programs at different optimization levels (O0, O1, O2, O3, Os, Oz)

All tests set `PYTHONPATH=$<TARGET_FILE_DIR:triton>` [src/testers/CMakeLists.txt:46-87]() to locate the Python module.

**Sources:** [src/testers/CMakeLists.txt:1-89]()

## Documentation Generation

```mermaid
graph LR
    subgraph "Spec Files"
        X86Spec["includes/triton/x86.spec"]
        AArch64Spec["includes/triton/aarch64.spec"]
        ARM32Spec["includes/triton/arm32.spec"]
        RV64Spec["includes/triton/riscv64.spec"]
        RV32Spec["includes/triton/riscv32.spec"]
    end
    
    ExtractDoc["extract_doc.py<br/>(Python Script)"]
    
    X86Spec --> ExtractDoc
    AArch64Spec --> ExtractDoc
    ARM32Spec --> ExtractDoc
    RV64Spec --> ExtractDoc
    RV32Spec --> ExtractDoc
    
    ExtractDoc --> GenTargets["gen_*_doc_from_spec<br/>(Custom Targets)"]
    
    GenTargets --> DocTarget["doc<br/>(Doxygen)"]
    GenTargets --> PyAutocomplete["python_autocomplete<br/>(.pyi stub)"]
    
    Doxyfile["Doxyfile.in"] -.configured to.-> DoxyfileOut["Doxyfile"]
    DoxyfileOut --> DocTarget
```

**Diagram: Documentation Build Pipeline**

### Architecture Documentation Extraction

For each architecture, a custom target extracts documentation from `.spec` files [doc/CMakeLists.txt:9-37]():

```cmake
add_custom_target(gen_x86_doc_from_spec
    COMMAND ${PYTHON_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/extract_doc.py ${TRITON_ROOT}/src/libtriton/includes/triton/x86.spec "${CMAKE_CURRENT_BINARY_DIR}"
    DEPENDS ${CMAKE_CURRENT_SOURCE_DIR}/extract_doc.py
    DEPENDS ${TRITON_ROOT}/src/libtriton/includes/triton/x86.spec
)
```

Similar targets exist for AArch64, ARM32, RISC-V 32, and RISC-V 64 architectures.

### doc Target

The `doc` target [doc/CMakeLists.txt:39-46]() runs Doxygen after generating architecture documentation:
```cmake
add_custom_target(doc
    COMMAND doxygen ${CMAKE_CURRENT_BINARY_DIR}/Doxyfile
    DEPENDS gen_x86_doc_from_spec
    DEPENDS gen_aarch64_doc_from_spec
    DEPENDS gen_arm32_doc_from_spec
    DEPENDS gen_rv64_doc_from_spec
    DEPENDS gen_rv32_doc_from_spec
)
```

The Doxyfile is generated from `Doxyfile.in` [doc/CMakeLists.txt:66-70]().

### python_autocomplete Target

When `PYTHON_BINDINGS_AUTOCOMPLETE=ON` [doc/CMakeLists.txt:48-64](), this target generates a `.pyi` stub file for IDE autocomplete:
```cmake
add_custom_target(python_autocomplete
    COMMAND ${PYTHON_EXECUTABLE} ${CMAKE_CURRENT_LIST_DIR}/autocomplete/generate_autocomplete.py "--basedir" "${CMAKE_CURRENT_BINARY_DIR}" "$<$<BOOL:${BITWUZLA_INTERFACE}>:--bitwuzla>" "$<$<BOOL:${Z3_INTERFACE}>:--z3>"
    DEPENDS gen_x86_doc_from_spec
    ...
)
```

The generated `triton.pyi` file is installed to the Python site-packages directory [doc/CMakeLists.txt:60-63]().

**Sources:** [doc/CMakeLists.txt:1-71]()

## Platform-Specific Configuration

### Windows (MSVC)

- Static runtime library option: `MSVC_STATIC` [src/libtriton/CMakeLists.txt:309-311]()
- Parallel compilation: `/MP` flag [src/libtriton/CMakeLists.txt:314-317]()
- DLL export definition: `BUILDING_DLL` [src/libtriton/CMakeLists.txt:319-321]()
- Python extension suffix: `.pyd` [src/libtriton/CMakeLists.txt:12]()

### Linux

- Coverage instrumentation: `--coverage` flag [CMakeLists.txt:137-138]()
- Default build type: `Release` with `-O3` [src/libtriton/CMakeLists.txt:2-9]()
- Python extension suffix: `.so` [src/libtriton/CMakeLists.txt:14]()

### macOS

- CMake policies: CMP0025 (Clang detection), CMP0042 (MACOSX_RPATH) [CMakeLists.txt:142-149]()
- Uses same settings as Linux for most configurations

### C++ Standard

- Non-MSVC compilers: C++17 via property [src/libtriton/CMakeLists.txt:304-306]()
- MSVC: C++17 via property [src/libtriton/CMakeLists.txt:314-317]()
- Enables `namespace linux` support with `-std=gnu++11` workaround

**Sources:** [src/libtriton/CMakeLists.txt:1-322](), [CMakeLists.txt:123-149]()

## Installation Configuration

The library supports standard CMake installation with package configuration files:

### Library Installation

[src/libtriton/CMakeLists.txt:333-341]():
```cmake
install(
    TARGETS triton
    EXPORT tritonTargets
    PUBLIC_HEADER DESTINATION "${CMAKE_INSTALL_INCLUDEDIR}/triton"
    INCLUDES DESTINATION ${CMAKE_INSTALL_INCLUDEDIR}
    RUNTIME DESTINATION ${CMAKE_INSTALL_LIBDIR}
    ARCHIVE DESTINATION ${CMAKE_INSTALL_LIBDIR}
    LIBRARY DESTINATION ${CMAKE_INSTALL_LIBDIR}
)
```

### CMake Package Files

Generated at [src/libtriton/CMakeLists.txt:343-363]():
- `tritonConfig.cmake`: Package configuration
- `tritonConfigVersion.cmake`: Version compatibility (SameMajorVersion)
- `tritonTargets.cmake`: Exported targets with `triton::` namespace

### Python Module Installation

When `PYTHON_BINDINGS=ON` [src/libtriton/CMakeLists.txt:366-380]():
1. If `CMAKE_INSTALL_PREFIX` is default, install to Python's `platlib` site-packages
2. Otherwise, install to `${CMAKE_INSTALL_PREFIX}/lib/python{X.Y}/site-packages`

The installation path is determined dynamically using Python's `sysconfig.get_path()` [src/libtriton/CMakeLists.txt:373]() or `sys.version_info` [src/libtriton/CMakeLists.txt:377]().

**Sources:** [src/libtriton/CMakeLists.txt:323-380]()

---

# Page: Dependencies

# Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [doc/CMakeLists.txt](doc/CMakeLists.txt)
- [doc/Doxyfile.in](doc/Doxyfile.in)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/examples/CMakeLists.txt](src/examples/CMakeLists.txt)
- [src/examples/cpp/CMakeLists.txt](src/examples/cpp/CMakeLists.txt)
- [src/examples/cpp/hooking_libc.cpp](src/examples/cpp/hooking_libc.cpp)
- [src/libtriton/CMakeLists.txt](src/libtriton/CMakeLists.txt)
- [src/libtriton/arch/irBuilder.cpp](src/libtriton/arch/irBuilder.cpp)
- [src/libtriton/includes/triton/irBuilder.hpp](src/libtriton/includes/triton/irBuilder.hpp)
- [src/testers/CMakeLists.txt](src/testers/CMakeLists.txt)
- [src/testers/unittests/test_examples.py](src/testers/unittests/test_examples.py)

</details>



This page documents all dependencies required and optional for building Triton, their purposes, versions, and integration mechanisms. For information about the CMake build configuration that uses these dependencies, see [CMake Configuration](#5.1). For testing infrastructure that validates these dependencies, see [Testing Framework](#5.4).

## Overview

Triton has one required dependency (Capstone) and several optional dependencies that enable additional features. The build system uses CMake to detect and link these dependencies conditionally based on user-selected options.

```mermaid
graph TB
    subgraph Required
        Capstone["Capstone >= 5.0.x<br/>Disassembly Engine"]
    end
    
    subgraph "Optional: SMT Solvers"
        Z3["Z3 >= 4.6.0<br/>SMT Solver"]
        Bitwuzla["Bitwuzla >= 0.4.x<br/>SMT Solver"]
    end
    
    subgraph "Optional: Lifting"
        LLVM["LLVM >= 12<br/>IR Lifting"]
    end
    
    subgraph "Optional: Language Bindings"
        Python["Python >= 3.6<br/>Python API"]
    end
    
    subgraph "Optional: Numeric Libraries"
        Boost["Boost >= 1.55.0<br/>Multiprecision"]
    end
    
    TritonCore["libtriton Core"]
    
    Capstone --> TritonCore
    Z3 -.optional.-> TritonCore
    Bitwuzla -.optional.-> TritonCore
    LLVM -.optional.-> TritonCore
    Python -.optional.-> TritonCore
    Boost -.optional.-> TritonCore
```

**Diagram: Triton Dependency Structure**

Sources: [CMakeLists.txt:104-226](), [README.md:104-113]()

---

## Required Dependencies

### Capstone Disassembly Engine

**Version Required**: >= 5.0.x  
**Purpose**: Disassembles raw instruction bytes into structured instruction representations for all supported architectures (x86/x86_64, AArch64, ARM32, RISC-V).

| Property | Details |
|----------|---------|
| **Repository** | https://github.com/capstone-engine/capstone |
| **CMake Target** | `capstone::capstone` or `CAPSTONE_INCLUDE_DIRS` |
| **Usage in Triton** | Instruction disassembly in `Architecture` layer |
| **Linked to** | `libtriton` (public linkage) |

#### Integration Details

Capstone is detected and linked in the root CMakeLists.txt:

```
find_package(CAPSTONE 5 REQUIRED)
```

The build system supports two discovery patterns:
- **Modern CMake**: Uses imported target `capstone::capstone` [CMakeLists.txt:204-205]()
- **Legacy CMake**: Uses variables `CAPSTONE_INCLUDE_DIRS` and `CAPSTONE_LIBRARIES` [CMakeLists.txt:206-209]()

```mermaid
graph LR
    RawBytes["Raw Instruction Bytes"]
    CapstoneLib["Capstone Library"]
    TritonArch["Architecture Layer<br/>x86Cpu, AArch64Cpu, etc."]
    InstructionObj["Instruction Object"]
    
    RawBytes --> CapstoneLib
    CapstoneLib --> TritonArch
    TritonArch --> InstructionObj
```

**Diagram: Capstone Integration in Instruction Processing**

Sources: [CMakeLists.txt:200-210](), [README.md:107]()

---

## Optional Dependencies

### Z3 SMT Solver

**Version Required**: >= 4.6.0  
**Purpose**: Constraint solving for symbolic execution, including satisfiability checking, model generation, and AST simplification.

| Property | Details |
|----------|---------|
| **Repository** | https://github.com/Z3Prover/z3 |
| **CMake Option** | `Z3_INTERFACE` (default: ON) |
| **CMake Target** | `z3::libz3` or `Z3_INCLUDE_DIRS` |
| **Compile Flag** | `TRITON_Z3_INTERFACE` |
| **Source Files** | `ast/z3/tritonToZ3.cpp`, `ast/z3/z3ToTriton.cpp`, `engines/solver/z3/z3Solver.cpp` |

#### Z3 Integration

Z3 provides the primary SMT solving backend for Triton. When enabled, the following modules are compiled:

```mermaid
graph TB
    subgraph "Z3 Integration Components"
        TritonToZ3["tritonToZ3.cpp<br/>AST → Z3 Translation"]
        Z3ToTriton["z3ToTriton.cpp<br/>Z3 → AST Translation"]
        Z3Solver["z3Solver.cpp<br/>Solver Implementation"]
    end
    
    subgraph "Core Triton"
        AstNodes["AST Nodes<br/>50+ Node Types"]
        SolverEngine["SolverEngine<br/>Unified Interface"]
        SymbolicEngine["SymbolicEngine"]
    end
    
    AstNodes --> TritonToZ3
    TritonToZ3 --> Z3API["Z3 C++ API"]
    Z3API --> Z3Solver
    Z3Solver --> SolverEngine
    Z3ToTriton --> AstNodes
    Z3API --> Z3ToTriton
    SymbolicEngine --> SolverEngine
```

**Diagram: Z3 Solver Integration Architecture**

The CMake configuration detects Z3 and conditionally compiles the interface:

```
if(Z3_INTERFACE)
    find_package(Z3 REQUIRED)
    set(TRITON_Z3_INTERFACE ON)
endif()
```

Sources: [CMakeLists.txt:154-167](), [src/libtriton/CMakeLists.txt:172-180](), [README.md:110]()

---

### Bitwuzla SMT Solver

**Version Required**: >= 0.4.x  
**Purpose**: Alternative SMT solver providing similar functionality to Z3, often with different performance characteristics.

| Property | Details |
|----------|---------|
| **Repository** | https://github.com/bitwuzla/bitwuzla |
| **CMake Option** | `BITWUZLA_INTERFACE` (default: OFF) |
| **CMake Target** | `Bitwuzla::bitwuzla` or `BITWUZLA_INCLUDE_DIRS` |
| **Compile Flag** | `TRITON_BITWUZLA_INTERFACE` |
| **Source Files** | `ast/bitwuzla/tritonToBitwuzla.cpp`, `engines/solver/bitwuzla/bitwuzlaSolver.cpp` |

#### Bitwuzla Integration

Bitwuzla can be used as an alternative to Z3. Both solvers can be enabled simultaneously, and the choice is made at runtime:

```
if(BITWUZLA_INTERFACE)
    find_package(BITWUZLA REQUIRED)
    set(TRITON_BITWUZLA_INTERFACE ON)
endif()
```

The integration follows the same pattern as Z3, with translation layers between Triton AST and Bitwuzla's representation.

| Component | File Path |
|-----------|-----------|
| AST Translation | `ast/bitwuzla/tritonToBitwuzla.cpp` |
| Solver Implementation | `engines/solver/bitwuzla/bitwuzlaSolver.cpp` |
| Header Interface | `includes/triton/bitwuzlaSolver.hpp` |

Sources: [CMakeLists.txt:169-181](), [src/libtriton/CMakeLists.txt:182-189](), [README.md:111]()

---

### LLVM Intermediate Representation

**Version Required**: >= 12 (documentation mentions 14.0)  
**Purpose**: Enables lifting of Triton AST expressions to LLVM IR for optimization and code generation.

| Property | Details |
|----------|---------|
| **CMake Option** | `LLVM_INTERFACE` (default: OFF) |
| **CMake Target** | `LLVM` or `LLVM_AVAILABLE_LIBS` |
| **Compile Flag** | `TRITON_LLVM_INTERFACE` |
| **Source Files** | `ast/llvm/llvmToTriton.cpp`, `ast/llvm/tritonToLLVM.cpp`, `engines/lifters/liftingToLLVM.cpp` |

#### LLVM Lifting Architecture

LLVM support enables bidirectional translation between Triton's AST and LLVM IR:

```mermaid
graph LR
    subgraph "Triton Domain"
        TritonAST["Triton AST<br/>Symbolic Expressions"]
        LiftingEngine["LiftingEngine"]
    end
    
    subgraph "Translation Layer"
        TritonToLLVM["tritonToLLVM.cpp<br/>AST → LLVM IR"]
        LLVMToTriton["llvmToTriton.cpp<br/>LLVM IR → AST"]
    end
    
    subgraph "LLVM Domain"
        LLVMIR["LLVM IR"]
        LLVMOpts["LLVM Optimizations"]
    end
    
    TritonAST --> TritonToLLVM
    TritonToLLVM --> LLVMIR
    LLVMIR --> LLVMOpts
    LLVMIR --> LLVMToTriton
    LLVMToTriton --> TritonAST
    LiftingEngine --> TritonToLLVM
```

**Diagram: Bidirectional Triton-LLVM Translation**

The LLVM configuration uses `LLVMConfig.cmake` to determine the correct libraries:

```
find_package(LLVM REQUIRED CONFIG)
if(LLVM_LINK_LLVM_DYLIB)
    set(LLVM_LIBRARIES LLVM)
else()
    set(LLVM_LIBRARIES ${LLVM_AVAILABLE_LIBS})
endif()
```

Sources: [CMakeLists.txt:183-198](), [src/libtriton/CMakeLists.txt:191-199](), [README.md:112]()

---

### Boost Multiprecision Library

**Version Required**: >= 1.55.0 (documentation mentions >= 1.68)  
**Purpose**: Provides multiprecision integer types for wide integer arithmetic. If unavailable, Triton falls back to the bundled `wide-integer` header library.

| Property | Details |
|----------|---------|
| **CMake Option** | `BOOST_INTERFACE` (default: OFF) |
| **Compile Flag** | `TRITON_BOOST_INTERFACE` |
| **Fallback** | `includes/triton/uintwide_t.h` (wide-integer library) |

#### Boost Integration Logic

The CMake configuration gracefully handles Boost's absence:

```
if(BOOST_INTERFACE)
    find_package(Boost 1.55.0)
    if(Boost_FOUND)
        set(TRITON_BOOST_INTERFACE ON)
    else()
        # Falls back to wide-integer
        set(TRITON_BOOST_INTERFACE OFF)
    endif()
else()
    # Uses wide-integer by default
    set(TRITON_BOOST_INTERFACE OFF)
endif()
```

| Scenario | Library Used | Header File |
|----------|--------------|-------------|
| `BOOST_INTERFACE=ON` and Boost found | Boost Multiprecision | Boost headers |
| `BOOST_INTERFACE=ON` and Boost not found | wide-integer | `uintwide_t.h` |
| `BOOST_INTERFACE=OFF` | wide-integer | `uintwide_t.h` |

Sources: [CMakeLists.txt:212-226](), [README.md:108]()

---

### Python Language Bindings

**Version Required**: >= 3.6 (supports 3.6-3.13)  
**Purpose**: Enables Python API for Triton, providing Pythonic interfaces to all core functionality.

| Property | Details |
|----------|---------|
| **CMake Option** | `PYTHON_BINDINGS` (default: ON when `BUILD_SHARED_LIBS=ON`) |
| **CMake Package** | `Python3` (Interpreter + Development) |
| **Output** | `triton.so` (Linux/macOS) or `triton.pyd` (Windows) |
| **Source Directory** | `bindings/python/` |

#### Python Detection and Configuration

The build system uses CMake's `FindPython3` module with several configuration options:

```mermaid
graph TB
    CMakeConfig["CMake Configuration"]
    
    subgraph "Python Detection"
        FindPython["FindPython3 Module"]
        Hints["Hints<br/>Python3_EXECUTABLE<br/>Python3_LIBRARY<br/>Python3_INCLUDE_DIR"]
    end
    
    subgraph "Python Components"
        Interpreter["Python Interpreter"]
        Development["Python Development<br/>headers + libraries"]
    end
    
    subgraph "Build Outputs"
        LibTriton["libtriton.so"]
        PythonModule["triton.so/.pyd<br/>Python Module"]
    end
    
    CMakeConfig --> FindPython
    Hints --> FindPython
    FindPython --> Interpreter
    FindPython --> Development
    Development --> LibTriton
    LibTriton --> PythonModule
```

**Diagram: Python Bindings Build Process**

The CMake configuration provides backward compatibility with older Triton versions that used `PYTHON_EXECUTABLE`, `PYTHON_LIBRARY`, and `PYTHON_INCLUDE_DIRS` variables [CMakeLists.txt:83-96]().

#### Python Binding Source Files

When `PYTHON_BINDINGS=ON`, additional source files are compiled:

| Category | Files |
|----------|-------|
| **Initialization** | `bindings/python/init.cpp` |
| **Modules** | `bindings/python/modules/tritonCallbacks.cpp` |
| **Namespaces** | `initArchNamespace.cpp`, `initAstNodeNamespace.cpp`, `initCallbackNamespace.cpp`, etc. (14 files) |
| **Objects** | `pyAstNode.cpp`, `pyInstruction.cpp`, `pyTritonContext.cpp`, etc. (11 files) |
| **Utilities** | `pyXFunctions.cpp`, `utils.cpp` |

The final module is installed to Python's site-packages directory, determined by:

```python
from sysconfig import get_path
print(get_path('platlib'))
```

Sources: [CMakeLists.txt:47-121](), [src/libtriton/CMakeLists.txt:201-251, 298-380](), [README.md:109]()

---

## Dependency Configuration Matrix

The following table summarizes all CMake options and their effects:

| Option | Default | Compile Flag | Effect |
|--------|---------|--------------|--------|
| `Z3_INTERFACE` | ON | `TRITON_Z3_INTERFACE` | Enables Z3 SMT solver |
| `BITWUZLA_INTERFACE` | OFF | `TRITON_BITWUZLA_INTERFACE` | Enables Bitwuzla SMT solver |
| `LLVM_INTERFACE` | OFF | `TRITON_LLVM_INTERFACE` | Enables LLVM IR lifting |
| `BOOST_INTERFACE` | OFF | `TRITON_BOOST_INTERFACE` | Uses Boost (vs. wide-integer) |
| `PYTHON_BINDINGS` | ON* | N/A | Builds Python bindings |
| `BUILD_SHARED_LIBS` | ON | N/A | Builds shared library (required for Python) |

\* Default is ON only when `BUILD_SHARED_LIBS=ON`

### Example CMake Configuration

**Minimal build (Capstone only)**:
```bash
cmake ..
```

**Full-featured build**:
```bash
cmake -DLLVM_INTERFACE=ON \
      -DCMAKE_PREFIX_PATH=$(llvm-config --prefix) \
      -DBITWUZLA_INTERFACE=ON \
      ..
```

**Static library without Python**:
```bash
cmake -DBUILD_SHARED_LIBS=OFF \
      -DPYTHON_BINDINGS=OFF \
      ..
```

Sources: [CMakeLists.txt:22-38](), [README.md:126-130]()

---

## Conditional Compilation

Dependencies affect which source files are compiled into `libtriton`. The CMake build system uses conditional file lists:

```mermaid
graph TB
    subgraph "Core Sources"
        CoreFiles["LIBTRITON_SOURCE_FILES<br/>~70 files"]
    end
    
    subgraph "Conditional Z3"
        Z3Check{Z3_INTERFACE?}
        Z3Files["Z3_INTERFACE_SOURCE_FILES<br/>3 files"]
        Z3Empty["Empty list"]
    end
    
    subgraph "Conditional Bitwuzla"
        BitwuzlaCheck{BITWUZLA_INTERFACE?}
        BitwuzlaFiles["BITWUZLA_INTERFACE_SOURCE_FILES<br/>2 files"]
        BitwuzlaEmpty["Empty list"]
    end
    
    subgraph "Conditional LLVM"
        LLVMCheck{LLVM_INTERFACE?}
        LLVMFiles["LLVM_INTERFACE_SOURCE_FILES<br/>3 files"]
        LLVMEmpty["Empty list"]
    end
    
    subgraph "Conditional Python"
        PythonCheck{PYTHON_BINDINGS?}
        PythonFiles["LIBTRITON_PYTHON_SOURCE_FILES<br/>27 files"]
        PythonEmpty["Empty list"]
    end
    
    LibTriton["add_library(triton)"]
    
    CoreFiles --> LibTriton
    
    Z3Check -->|Yes| Z3Files
    Z3Check -->|No| Z3Empty
    Z3Files --> LibTriton
    Z3Empty --> LibTriton
    
    BitwuzlaCheck -->|Yes| BitwuzlaFiles
    BitwuzlaCheck -->|No| BitwuzlaEmpty
    BitwuzlaFiles --> LibTriton
    BitwuzlaEmpty --> LibTriton
    
    LLVMCheck -->|Yes| LLVMFiles
    LLVMCheck -->|No| LLVMEmpty
    LLVMFiles --> LibTriton
    LLVMEmpty --> LibTriton
    
    PythonCheck -->|Yes| PythonFiles
    PythonCheck -->|No| PythonEmpty
    PythonFiles --> LibTriton
    PythonEmpty --> LibTriton
```

**Diagram: Conditional Source File Compilation**

Sources: [src/libtriton/CMakeLists.txt:172-251]()

---

## Platform-Specific Considerations

### Windows

- CMake generates Visual Studio solutions (`.sln` files)
- Python module extension: `.pyd` instead of `.so` [src/libtriton/CMakeLists.txt:12-15]()
- Static runtime linkage option: `MSVC_STATIC` [src/libtriton/CMakeLists.txt:309-311]()

### macOS M1/ARM64

Special handling for Python detection on Apple Silicon:

```bash
cmake -DCMAKE_INSTALL_PREFIX=/opt/homebrew/ \
      -DPYTHON_EXECUTABLE=/opt/homebrew/bin/python3 \
      -DPYTHON_LIBRARIES=/opt/homebrew/Cellar/python@3.10/.../libpython3.10.dylib \
      -DPYTHON_INCLUDE_DIRS=/opt/homebrew/opt/python@3.10/.../include/python3.10/ \
      ..
```

Sources: [README.md:132-157]()

### Linux

- No special configuration required
- Uses standard library paths (`/usr/lib`, `/usr/include`)
- Supports both system-installed and locally-built dependencies

Sources: [README.md:115-124]()

---

## Dependency Version Validation

The build system enforces minimum versions:

| Dependency | Enforced By | Minimum Version |
|------------|-------------|-----------------|
| Capstone | `find_package(CAPSTONE 5 REQUIRED)` | 5.0.0 |
| Python | `find_package(Python3 ${PYTHON_VERSION} ... REQUIRED)` | 3.6 |
| Boost | `find_package(Boost 1.55.0)` | 1.55.0 |
| Z3 | Detected from Z3 package | 4.6.0 (documented) |
| Bitwuzla | Detected from Bitwuzla package | 0.4.x (documented) |
| LLVM | Detected from LLVM package | 12 (documented) |

Version information is displayed during configuration:
- `"Z3 version: ${Z3_VERSION}"` [CMakeLists.txt:158]()
- `"CAPSTONE version: ${CAPSTONE_VERSION}"` [CMakeLists.txt:203]()
- `"Found LLVM ${LLVM_PACKAGE_VERSION}"` [CMakeLists.txt:188]()

Sources: [CMakeLists.txt:154-226]()

---

## Usage Example in Code

The `hooking_libc.cpp` example demonstrates dependency usage in a complete program:

```mermaid
graph LR
    Example["hooking_libc.cpp"]
    
    subgraph "Required Dependencies"
        TritonAPI["triton/context.hpp<br/>triton/x86Specifications.hpp"]
    end
    
    subgraph "Optional Dependencies"
        LIEF["LIEF/ELF.hpp<br/>Binary Parsing"]
        FMT["fmt/format.h<br/>String Formatting"]
    end
    
    Example --> TritonAPI
    Example --> LIEF
    Example --> FMT
```

**Diagram: Dependency Usage in Example Code**

The example's CMakeLists.txt conditionally builds based on dependency availability:

```cmake
find_package(LIEF QUIET)
find_package(fmt QUIET)
if(LIEF_FOUND AND fmt_FOUND)
    add_executable(hooking_libc hooking_libc.cpp)
    target_link_libraries(hooking_libc triton LIEF::LIEF fmt::fmt)
endif()
```

Sources: [src/examples/cpp/CMakeLists.txt:53-63](), [src/examples/cpp/hooking_libc.cpp:1-12]()

---

# Page: CI/CD Workflows

# CI/CD Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codecov.yml](.github/workflows/codecov.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/linux.yml](.github/workflows/linux.yml)
- [.github/workflows/osx.yml](.github/workflows/osx.yml)
- [.github/workflows/python.yml](.github/workflows/python.yml)
- [.github/workflows/vcpkg.yml](.github/workflows/vcpkg.yml)
- [Dockerfile](Dockerfile)
- [setup.py](setup.py)
- [src/scripts/docker/Dockerfile](src/scripts/docker/Dockerfile)
- [src/scripts/docker/build-docker-image.sh](src/scripts/docker/build-docker-image.sh)
- [src/scripts/docker/build-wheel-linux.sh](src/scripts/docker/build-wheel-linux.sh)
- [src/scripts/macos/delocate-wheel-custom.py](src/scripts/macos/delocate-wheel-custom.py)

</details>



## Purpose and Scope

This document describes Triton's GitHub Actions-based CI/CD infrastructure, which automates building, testing, and packaging across multiple platforms. The workflows handle Python package distribution, cross-platform testing, code coverage analysis, and container image validation. For information about the build system configuration itself, see [CMake Configuration](#5.1). For details about the testing framework, see [Testing Framework](#5.4).

## Workflow Architecture

Triton's CI/CD system consists of six independent GitHub Actions workflows that run on push, pull request, and manual dispatch events:

```mermaid
graph TB
    subgraph Triggers["Event Triggers"]
        Push["push"]
        PR["pull_request"]
        Manual["workflow_dispatch"]
    end
    
    subgraph Workflows["GitHub Actions Workflows"]
        PythonWF[".github/workflows/python.yml<br/>Build Python Package"]
        LinuxWF[".github/workflows/linux.yml<br/>Tests on Linux"]
        OSXWF[".github/workflows/osx.yml<br/>Tests on OSX"]
        CodecovWF[".github/workflows/codecov.yml<br/>Test the code coverage"]
        DockerWF[".github/workflows/docker.yml<br/>Docker Image CI"]
        VcpkgWF[".github/workflows/vcpkg.yml<br/>Test the VCPKG install"]
    end
    
    subgraph Artifacts["Build Artifacts"]
        LinuxWheels["manylinux_2_34_x86_64 wheels<br/>Python 3.9-3.13"]
        WindowsWheels["win_amd64 wheels<br/>Python 3.9-3.13"]
        MacOSWheels["macosx wheels<br/>Currently disabled"]
        VcpkgArtifacts["triton-x64-{platform}"]
    end
    
    subgraph TestResults["Test Results"]
        LinuxTests["Linux test results<br/>Multiple Python/Boost combinations"]
        OSXTests["macOS test results<br/>Python 3.9-3.13"]
        Coverage["Code coverage report<br/>Uploaded to Codecov"]
        DockerTests["Docker container tests"]
        VcpkgTests["VCPKG build tests"]
    end
    
    Push --> PythonWF
    Push --> LinuxWF
    Push --> OSXWF
    Push --> CodecovWF
    Push --> DockerWF
    Push --> VcpkgWF
    
    PR --> PythonWF
    PR --> LinuxWF
    PR --> OSXWF
    PR --> CodecovWF
    PR --> DockerWF
    PR --> VcpkgWF
    
    Manual --> PythonWF
    Manual --> LinuxWF
    Manual --> OSXWF
    Manual --> CodecovWF
    Manual --> DockerWF
    Manual --> VcpkgWF
    
    PythonWF --> LinuxWheels
    PythonWF --> WindowsWheels
    
    LinuxWF --> LinuxTests
    OSXWF --> OSXTests
    CodecovWF --> Coverage
    DockerWF --> DockerTests
    VcpkgWF --> VcpkgArtifacts
    VcpkgWF --> VcpkgTests
```

Sources: [.github/workflows/python.yml:1-3](), [.github/workflows/linux.yml:1-3](), [.github/workflows/osx.yml:1-3](), [.github/workflows/codecov.yml:1-3](), [.github/workflows/docker.yml:1-3](), [.github/workflows/vcpkg.yml:1-3]()

## Python Package Build Workflow

### Workflow: python.yml

The `python.yml` workflow builds distributable Python wheel packages for Linux and Windows platforms. It produces manylinux-compatible wheels for maximum compatibility.

**Jobs:**
- `build-linux`: Builds wheels for Python 3.9-3.13 on manylinux_2_34_x86_64
- `build-windows`: Builds wheels for Python 3.9-3.13 on Windows using a matrix strategy
- `build-macos`: Currently disabled (commented out) pending resolution of macOS 14 issues

```mermaid
flowchart TD
    subgraph LinuxBuild["build-linux Job"]
        LCheckout["actions/checkout@v4"]
        LDockerBuild["Create Docker image<br/>src/scripts/docker/build-docker-image.sh"]
        LLLVMInstall["Install LLVM 14.0<br/>KyleMayes/install-llvm-action@v2"]
        LBuildWheel["Build Wheel packages<br/>src/scripts/docker/build-wheel-linux.sh"]
        LUpload39["Upload Python 3.9 wheel"]
        LUpload310["Upload Python 3.10 wheel"]
        LUpload311["Upload Python 3.11 wheel"]
        LUpload312["Upload Python 3.12 wheel"]
        LUpload313["Upload Python 3.13 wheel"]
        
        LCheckout --> LDockerBuild
        LDockerBuild --> LLLVMInstall
        LLLVMInstall --> LBuildWheel
        LBuildWheel --> LUpload39
        LBuildWheel --> LUpload310
        LBuildWheel --> LUpload311
        LBuildWheel --> LUpload312
        LBuildWheel --> LUpload313
    end
    
    subgraph WindowsBuild["build-windows Job<br/>Matrix: Python 3.9-3.13"]
        WCheckout["actions/checkout@v4"]
        WPythonSetup["Setup Python<br/>actions/setup-python@v5"]
        WCMake["Get CMake<br/>lukka/get-cmake@latest"]
        WMSVC["Setup MSVC<br/>ilammy/msvc-dev-cmd@v1"]
        WPipUpgrade["Upgrade pip"]
        WInstallBuild["Install build package"]
        WZ3Download["Download Z3 4.12.2"]
        WCapstoneDownload["Download Capstone 5.0.3"]
        WBuildTriton["Build Triton Python package<br/>python -m build"]
        WRepairWheel["Repair wheel<br/>delvewheel repair"]
        WUpload["Upload artifact"]
        
        WCheckout --> WPythonSetup
        WPythonSetup --> WCMake
        WCMake --> WMSVC
        WMSVC --> WPipUpgrade
        WPipUpgrade --> WInstallBuild
        WInstallBuild --> WZ3Download
        WZ3Download --> WCapstoneDownload
        WCapstoneDownload --> WBuildTriton
        WBuildTriton --> WRepairWheel
        WRepairWheel --> WUpload
    end
```

Sources: [.github/workflows/python.yml:8-151]()

### Linux Wheel Build Process

The Linux build uses a Docker-based approach for maximum compatibility:

**Build Process:**
1. Creates Docker image from `quay.io/pypa/manylinux_2_34_x86_64` base
2. Runs `build-wheel-linux.sh` inside container with mounted volumes
3. Builds wheels for Python 3.9, 3.10, 3.11, 3.12, and 3.13
4. Uses `auditwheel repair` to create manylinux-compliant wheels

**Environment Variables Set:**
| Variable | Value |
|----------|-------|
| `Z3_INCLUDE_DIRS` | `$DEPENDENCIES_DIR/z3-4.12.2-x64-glibc-2.31/include` |
| `Z3_LIBRARIES` | `$DEPENDENCIES_DIR/z3-4.12.2-x64-glibc-2.31/bin/libz3.so` |
| `BITWUZLA_INTERFACE` | `On` |
| `BITWUZLA_INCLUDE_DIRS` | `$DEPENDENCIES_DIR/bitwuzla/install/include` |
| `BITWUZLA_LIBRARIES` | `$DEPENDENCIES_DIR/bitwuzla/install/lib64/libbitwuzla.so` |
| `LLVM_INTERFACE` | `ON` |
| `CMAKE_PREFIX_PATH` | `/llvm` |

Sources: [src/scripts/docker/build-wheel-linux.sh:22-113]()

### Windows Wheel Build Process

Windows builds use a matrix strategy to build for each Python version individually:

**Matrix Configuration:**
| Python Version | Platform Tag | Python Library |
|---------------|--------------|----------------|
| 3.9 | cp39-cp39 | python39.lib |
| 3.10 | cp310-cp310 | python310.lib |
| 3.11 | cp311-cp311 | python311.lib |
| 3.12 | cp312-cp312 | python312.lib |
| 3.13 | cp313-cp313 | python313.lib |

**Dependencies:**
- Z3 4.12.2 (downloaded from GitHub releases)
- Capstone 5.0.3 (built from source using `nmake.bat`)
- Uses `delvewheel` to bundle required DLLs into wheel

Sources: [.github/workflows/python.yml:67-150]()

### Disabled macOS Build

The macOS build job is currently commented out due to issues with macOS 14 runners and Unicorn v2.0.0 compatibility. The commented configuration shows:
- Used macOS 12 runner
- Supported Python 3.8, 3.9, 3.10
- Included Z3, Bitwuzla, Capstone, and LLVM dependencies
- Used `delocate` tool for wheel repair

Sources: [.github/workflows/python.yml:152-269]()

## Platform Testing Workflows

### Workflow: linux.yml

Tests Triton on Ubuntu with multiple Python versions and Boost configurations.

**Matrix Parameters:**
| Parameter | Values |
|-----------|--------|
| `python-version` | 3.9, 3.10, 3.11, 3.12, 3.13 |
| `boost-interface` | ON, OFF |
| `capstone-version` | 5.0.3 |

**Build Configuration:**
```
cmake -DZ3_INTERFACE=ON \
      -DBITWUZLA_INTERFACE=ON \
      -DBITWUZLA_INCLUDE_DIRS=/usr/local/include \
      -DBITWUZLA_LIBRARIES=/usr/local/lib/x86_64-linux-gnu/libbitwuzla.so \
      -DLLVM_INTERFACE=ON \
      -DCMAKE_PREFIX_PATH=$LLVM_PATH \
      -DBOOST_INTERFACE=${{ matrix.boost-interface }} ..
```

**Test Execution:**
- Runs `ctest --test-dir build --output-on-failure`
- Total configurations tested: 5 Python versions × 2 Boost options = 10 builds

Sources: [.github/workflows/linux.yml:6-88]()

### Workflow: osx.yml

Tests Triton on macOS 14 (ARM M1) with multiple Python versions.

**Configuration:**
- Runner: `macos-14` (ARM64 architecture)
- Python versions: 3.9, 3.10, 3.11, 3.12, 3.13
- Z3 version: 4.13.3 (ARM64 build)
- Includes Bitwuzla, Capstone, LLVM 14.0, Unicorn, and LIEF

**Known Issue:**
Tests fail because they require Unicorn v2.0.0, which does not build on macOS 14 runners. The workflow still runs but test failures are expected.

Sources: [.github/workflows/osx.yml:6-92]()

### Workflow: codecov.yml

Generates code coverage reports and uploads to Codecov.

**Configuration:**
- Single Python version: 3.11
- Enables `GCOV=on` in CMake build
- Runs `make -C build check` to generate coverage data
- Uses `curl` to upload coverage to Codecov

**Build Flags:**
```
cmake -DGCOV=on \
      -DZ3_INTERFACE=on \
      -DBITWUZLA_INTERFACE=on \
      -DBITWUZLA_INCLUDE_DIRS=/usr/local/include \
      -DBITWUZLA_LIBRARIES=/usr/local/lib/x86_64-linux-gnu/libbitwuzla.so \
      -DLLVM_INTERFACE=on \
      -DCMAKE_PREFIX_PATH=$LLVM_PATH ..
```

Sources: [.github/workflows/codecov.yml:6-86]()

## Docker and VCPKG Workflows

### Workflow: docker.yml

Validates that Triton builds and tests pass in Docker containers.

```mermaid
flowchart LR
    Checkout["actions/checkout@v4"]
    SetTimestamp["Set TIMESTAMP variable"]
    BuildImage["docker build<br/>--file Dockerfile<br/>--tag triton-docker:$TIMESTAMP"]
    RunTests["docker run<br/>ctest --test-dir /tmp/triton-build"]
    
    Checkout --> SetTimestamp
    SetTimestamp --> BuildImage
    BuildImage --> RunTests
```

**Process:**
1. Builds Docker image from root `Dockerfile`
2. Tags with timestamp
3. Runs `ctest` inside container to validate build

Sources: [.github/workflows/docker.yml:6-15]()

### Workflow: vcpkg.yml

Tests Triton installation using Microsoft's VCPKG package manager.

**Matrix Configuration:**
| OS | Platform | VCPKG Triplet | CMake Preset |
|----|----------|---------------|--------------|
| macOS-latest | macos | x64-osx-release | macos-x64 |
| ubuntu-latest | linux | x64-linux-release | linux-x64 |
| windows-2022 | windows | x64-windows-static-release-md | windows-x64 |

**Process:**
1. Checks out VCPKG at specific ref `2025.06.13`
2. Configures with CMake presets and VCPKG triplets
3. Builds with `cmake --build --preset build-{preset}`
4. Tests with `ctest --preset test-{preset}`
5. Installs and uploads artifacts

**Artifacts Produced:**
- `triton-x64-linux`
- `triton-x64-macos`
- `triton-x64-windows`

Sources: [.github/workflows/vcpkg.yml:6-96]()

## Build Scripts and Container Images

### Docker Image for Linux Wheels

**Dockerfile: src/scripts/docker/Dockerfile**

Base image: `quay.io/pypa/manylinux_2_34_x86_64`

**Installed Dependencies:**

| Dependency | Purpose |
|------------|---------|
| cmake, clang, git, ninja-build | Build tools |
| libxml2-devel, libzstd-devel, ncurses-devel | LLVM dependencies |
| Bitwuzla (built from source) | SMT solver |
| Z3 4.12.2 | SMT solver |
| Capstone 5.0.3 | Disassembler |

**Build Process:**
- Bitwuzla built with `python3.10 ./configure.py --shared --prefix $(pwd)/install`
- Z3 downloaded as pre-built binary
- Capstone built with `CAPSTONE_ARCHS="arm aarch64 riscv x86" ./make.sh`

Sources: [src/scripts/docker/Dockerfile:1-52]()

### Wheel Build Script

**Script: src/scripts/docker/build-wheel-linux.sh**

This script runs inside the Docker container to build wheels for all Python versions.

**Key Operations:**

1. **Set environment variables** for Z3, Capstone, Bitwuzla, and LLVM paths
2. **For each Python version (3.9-3.13):**
   - Set `PYTHON_BINARY` to version-specific interpreter
   - Clean build artifacts
   - Run `$PYTHON_BINARY -m build --wheel --outdir $WHEEL_DIR/linux_x86_64`
3. **Repair wheels** with `auditwheel repair --plat manylinux_2_34_x86_64`
4. **Change ownership** to user 1000:1000

**Python Binary Paths:**
```bash
/opt/_internal/cpython-3.9.*/bin/python
/opt/_internal/cpython-3.10.*/bin/python
/opt/_internal/cpython-3.11.*/bin/python
/opt/_internal/cpython-3.12.*/bin/python
/opt/_internal/cpython-3.13.*/bin/python
```

Sources: [src/scripts/docker/build-wheel-linux.sh:22-113]()

### Main Dockerfile

**File: Dockerfile**

The root Dockerfile creates a development and testing environment.

**Base:** Ubuntu 24.04 (amd64)

**Installed Packages:**
- Build tools: build-essential, clang, cmake (via pip)
- Libraries: libboost-all-dev, libgmp-dev, libpython3-dev
- LLVM 16, ninja-build, pkg-config
- Python tools: pip, venv, setuptools, lief, meson, unicorn, z3-solver

**Python Virtual Environment:**
- Creates venv at `/Triton-venv`
- Activates by setting `PATH="$VIRTUAL_ENV/bin:$PATH"`

**Build Process:**
1. Install Capstone 5.0.1 with ARM/AArch64/RISC-V/x86 support
2. Build Bitwuzla from source
3. Configure Triton with LLVM, Z3, and Bitwuzla interfaces
4. Build and install Triton
5. Validate installation by importing `triton` module

**Validation Command:**
```python
from triton import *
ctx = TritonContext(ARCH.X86_64)
ctx.setSolver(SOLVER.Z3)
ctx.setSolver(SOLVER.BITWUZLA)
```

Sources: [Dockerfile:1-90]()

## Python Package Setup

### File: setup.py

The `setup.py` file implements a custom CMake-based build process for the Python package.

**Key Classes:**

| Class | Purpose |
|-------|---------|
| `CMakeExtension` | Extension stub that stores source directory |
| `CMakeBuild` | Custom build_ext command that invokes CMake |

**Version Configuration:**
```python
VERSION_MAJOR = 1
VERSION_MINOR = 0
VERSION_PATCH = 0
RELEASE_CANDIDATE = 4
# Results in version: 1.0.0rc4
```

**Environment Variables Supported:**

| Variable | Default | Purpose |
|----------|---------|---------|
| `Z3_INTERFACE` | On | Enable Z3 solver |
| `LLVM_INTERFACE` | Off | Enable LLVM lifting |
| `BITWUZLA_INTERFACE` | Off | Enable Bitwuzla solver |
| `BOOST_INTERFACE` | Off | Enable Boost support |
| `PYTHON_BINDINGS_AUTOCOMPLETE` | ON | Generate `.pyi` stub files |

**Platform-Specific Configuration:**

**Linux/macOS:**
```python
build_args = ['--', '-j4']
```

**Windows:**
```python
cmake_args += ['-G Visual Studio 17 2022']
build_args = ['--', '/m:4']
```

**Build Targets:**
1. `python-triton` - Main Python extension
2. `python_autocomplete` - Type stub generation (optional)

**Artifact Locations:**

| Platform | Source Path | Destination |
|----------|-------------|-------------|
| Linux | `build_temp/src/libtriton/triton.so` | `build_lib/` |
| macOS | `build_temp/src/libtriton/libtriton.dylib` | `build_lib/` |
| Windows | `build_temp/src/libtriton/Release/triton.pyd` | `build_lib/` |

**Autocomplete Stub:**
- Generated at `build_temp/doc/triton_autocomplete/triton.pyi`
- Copied to `build_lib/` if present

Sources: [setup.py:1-219]()

## Dependency Matrix

The following table summarizes dependency versions across all workflows:

| Dependency | Linux CI | OSX CI | Windows CI | Docker | VCPKG |
|------------|----------|--------|------------|--------|-------|
| Python | 3.9-3.13 | 3.9-3.13 | 3.9-3.13 | 3.12+ | 3.11 |
| Capstone | 5.0.3 | 5.0.3 | 5.0.3 | 5.0.1 | vcpkg |
| Z3 | System | 4.13.3 | 4.12.2 | pip | vcpkg |
| Bitwuzla | Source | Source | - | Source | vcpkg |
| LLVM | 14.0 | 14.0 | - | 16.0 | vcpkg |
| Boost | Optional | - | - | System | vcpkg |
| Unicorn | pip | pip | - | pip | pip |
| LIEF | pip | pip | - | pip | pip |

Sources: [.github/workflows/linux.yml:10-12](), [.github/workflows/osx.yml:12](), [.github/workflows/python.yml:71](), [Dockerfile:11-22](), [.github/workflows/vcpkg.yml:48-51]()

## Artifact Management

### Wheel Package Naming

**Linux (manylinux_2_34_x86_64):**
```
triton_library-{version}-cp{py_major}{py_minor}-cp{py_major}{py_minor}-manylinux_2_34_x86_64.whl
```

**Windows (win_amd64):**
```
triton_library-{version}-cp{py_major}{py_minor}-cp{py_major}{py_minor}-win_amd64.whl
```

**macOS (disabled):**
```
triton_library-{version}-cp{py_major}{py_minor}-cp{py_major}{py_minor}-macosx_12_0_x86_64.whl
```

### Upload Actions

All workflows use `actions/upload-artifact@v4` to store build artifacts:

**Configuration:**
```yaml
- name: Upload
  uses: actions/upload-artifact@v4
  with:
    name: artifact-name
    path: path/to/artifact
    if-no-files-found: warn
```

Artifacts are retained for the GitHub Actions default retention period and can be downloaded from workflow run pages.

Sources: [.github/workflows/python.yml:32-65](), [.github/workflows/vcpkg.yml:90-95]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codecov.yml](.github/workflows/codecov.yml)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/linux.yml](.github/workflows/linux.yml)
- [.github/workflows/osx.yml](.github/workflows/osx.yml)
- [.github/workflows/python.yml](.github/workflows/python.yml)
- [.github/workflows/vcpkg.yml](.github/workflows/vcpkg.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [Dockerfile](Dockerfile)
- [doc/CMakeLists.txt](doc/CMakeLists.txt)
- [setup.py](setup.py)
- [src/libtriton/CMakeLists.txt](src/libtriton/CMakeLists.txt)
- [src/libtriton/arch/arm/arm32/arm32Semantics.cpp](src/libtriton/arch/arm/arm32/arm32Semantics.cpp)
- [src/libtriton/arch/irBuilder.cpp](src/libtriton/arch/irBuilder.cpp)
- [src/libtriton/includes/triton/arm32Semantics.hpp](src/libtriton/includes/triton/arm32Semantics.hpp)
- [src/libtriton/includes/triton/irBuilder.hpp](src/libtriton/includes/triton/irBuilder.hpp)
- [src/scripts/docker/Dockerfile](src/scripts/docker/Dockerfile)
- [src/scripts/docker/build-docker-image.sh](src/scripts/docker/build-docker-image.sh)
- [src/scripts/docker/build-wheel-linux.sh](src/scripts/docker/build-wheel-linux.sh)
- [src/scripts/macos/delocate-wheel-custom.py](src/scripts/macos/delocate-wheel-custom.py)
- [src/testers/CMakeLists.txt](src/testers/CMakeLists.txt)
- [src/testers/arm32/unicorn_test_arm32_branch_arm_1.py](src/testers/arm32/unicorn_test_arm32_branch_arm_1.py)
- [src/testers/arm32/unicorn_test_arm32_branch_arm_2.py](src/testers/arm32/unicorn_test_arm32_branch_arm_2.py)
- [src/testers/arm32/unicorn_test_arm32_branch_pc_arm_1.py](src/testers/arm32/unicorn_test_arm32_branch_pc_arm_1.py)
- [src/testers/arm32/unicorn_test_arm32_branch_pc_arm_2.py](src/testers/arm32/unicorn_test_arm32_branch_pc_arm_2.py)
- [src/testers/arm32/unicorn_test_arm32_branch_thumb_1.py](src/testers/arm32/unicorn_test_arm32_branch_thumb_1.py)
- [src/testers/arm32/unicorn_test_arm32_branch_thumb_2.py](src/testers/arm32/unicorn_test_arm32_branch_thumb_2.py)
- [src/testers/arm32/unicorn_test_arm32_data_arm.py](src/testers/arm32/unicorn_test_arm32_data_arm.py)
- [src/testers/arm32/unicorn_test_arm32_data_thumb.py](src/testers/arm32/unicorn_test_arm32_data_thumb.py)
- [src/testers/arm32/unicorn_test_arm32_interworking_thumb.py](src/testers/arm32/unicorn_test_arm32_interworking_thumb.py)
- [src/testers/arm32/unicorn_test_arm32_loadstore_arm_1.py](src/testers/arm32/unicorn_test_arm32_loadstore_arm_1.py)
- [src/testers/arm32/unicorn_test_arm32_loadstore_arm_4.py](src/testers/arm32/unicorn_test_arm32_loadstore_arm_4.py)
- [src/testers/arm32/unicorn_test_arm32_loadstore_thumb_1.py](src/testers/arm32/unicorn_test_arm32_loadstore_thumb_1.py)
- [src/testers/unittests/test_examples.py](src/testers/unittests/test_examples.py)

</details>



## Purpose and Scope

This document describes Triton's testing infrastructure, which validates the correctness of instruction semantics, symbolic execution, taint analysis, and API functionality across multiple architectures. The testing framework includes unit tests, semantic validation tests using the Unicorn emulator, integration tests, and comprehensive CI/CD pipelines.

For information about building Triton, see [Installation and Building](#1.1). For details on CI/CD workflows beyond testing, see [CI/CD Workflows](#5.3).

---

## Test Infrastructure Architecture

The testing framework is organized into three primary layers: CMake-based test configuration, semantic validation using Unicorn, and CI/CD automation.

### Overall Test Organization

```mermaid
graph TB
    subgraph "Test Entry Points"
        CTest["CTest Framework<br/>CMakeLists.txt"]
        CheckTarget["make check<br/>Custom Target"]
        PythonUnittest["python -m unittest<br/>Direct Execution"]
    end
    
    subgraph "Test Categories"
        UnitTests["Unit Tests<br/>src/testers/unittests/"]
        UnicornTests["Semantic Validation<br/>Unicorn-based"]
        ExampleTests["Example Tests<br/>Integration"]
    end
    
    subgraph "Semantic Test Suites"
        X86Suite["x86/x86_64 Tests<br/>unicorn_test_x86.py"]
        AArch64Suite["AArch64 Tests<br/>unicorn_test_aarch64.py"]
        RISCVSuite["RISC-V Tests<br/>unicorn_test_riscv*.py"]
        ARM32Suite["ARM32 Tests<br/>35 test files"]
    end
    
    subgraph "ARM32 Test Organization"
        ARM32Data["Data Processing<br/>_data_arm/thumb.py"]
        ARM32Branch["Branch Instructions<br/>_branch_*.py"]
        ARM32LoadStore["Load/Store<br/>_loadstore_*.py"]
        ARM32Interwork["ARM/Thumb Interworking<br/>_interworking_*.py"]
        ARM32IT["IT Blocks<br/>_it_thumb.py"]
        ARM32Crypto["Crypto Tests<br/>crypto_test/*.py"]
    end
    
    subgraph "CI/CD Integration"
        LinuxCI["linux.yml<br/>Multi-config"]
        OSXCI["osx.yml<br/>macOS Testing"]
        CodecovCI["codecov.yml<br/>Coverage"]
        DockerCI["docker.yml<br/>Container"]
    end
    
    CTest --> CheckTarget
    CheckTarget --> UnitTests
    CheckTarget --> UnicornTests
    PythonUnittest --> UnitTests
    
    UnicornTests --> X86Suite
    UnicornTests --> AArch64Suite
    UnicornTests --> RISCVSuite
    UnicornTests --> ARM32Suite
    
    ARM32Suite --> ARM32Data
    ARM32Suite --> ARM32Branch
    ARM32Suite --> ARM32LoadStore
    ARM32Suite --> ARM32Interwork
    ARM32Suite --> ARM32IT
    ARM32Suite --> ARM32Crypto
    
    CTest --> LinuxCI
    CTest --> OSXCI
    CTest --> CodecovCI
    CTest --> DockerCI
    
    style ARM32Suite fill:#f9f9f9,stroke:#333,stroke-width:2px
    style UnicornTests fill:#f0f0f0,stroke:#333,stroke-width:2px
```

**Sources:** [CMakeLists.txt:40-45](), [src/testers/CMakeLists.txt:1-88]()

---

## CMake Test Configuration

Triton's test infrastructure is configured through CMake and uses CTest as the test runner. The configuration enables multiple test targets and integrates with code coverage tools.

### Test Target Configuration

| Target | Purpose | Command | Scope |
|--------|---------|---------|-------|
| `check` | Run all tests | `make check` | CTest with custom environment |
| `test-python` | Python unit tests | `python -m unittest discover` | Unit tests in `src/testers/unittests/` |
| `gcov-test` | Code coverage | `make gcov-test` | Coverage analysis with lcov |

The root CMake configuration defines these test targets:

```mermaid
graph LR
    subgraph "Root CMakeLists.txt"
        EnableTest["ENABLE_TEST option<br/>Line 37"]
        CTestInclude["include(CTest)<br/>Line 41"]
        CheckTarget["add_custom_target(check)<br/>Lines 42-45"]
        PythonTarget["add_custom_target(test-python)<br/>Lines 106-121"]
        GcovTarget["add_custom_target(gcov-test)<br/>Lines 123-139"]
    end
    
    subgraph "Test Execution"
        CTestCmd["ctest --output-on-failure"]
        PythonCmd["python -m unittest discover"]
        LcovCmd["lcov + genhtml"]
    end
    
    EnableTest --> CheckTarget
    CTestInclude --> CheckTarget
    CheckTarget --> CTestCmd
    
    EnableTest --> PythonTarget
    PythonTarget --> PythonCmd
    
    EnableTest --> GcovTarget
    GcovTarget --> LcovCmd
    
    PythonTarget --> CheckTarget
```

**Sources:** [CMakeLists.txt:40-45](), [CMakeLists.txt:106-121](), [CMakeLists.txt:123-139]()

### Environment Setup

The test execution requires proper environment configuration, particularly the `PYTHONPATH`:

- **Build Environment:** `PYTHONPATH=$<TARGET_FILE_DIR:triton>/`
- **Test Environment:** Set via CMake property `ENVIRONMENT`
- **CI/CD Environment:** Configured per workflow

**Sources:** [CMakeLists.txt:105](), [CMakeLists.txt:114-116]()

---

## Semantic Validation Framework

The semantic validation framework uses the Unicorn CPU emulator to verify that Triton's instruction semantics match real CPU behavior. This approach provides high confidence in semantic correctness across architectures.

### Unicorn-Based Testing Architecture

```mermaid
graph TB
    subgraph "Test Script Structure"
        TestCode["Test Code<br/>Instruction bytes + disassembly"]
        InitState["Initial State<br/>Random registers/memory"]
    end
    
    subgraph "Dual Execution"
        UnicornExec["Unicorn Execution<br/>Real CPU emulation"]
        TritonExec["Triton Execution<br/>Symbolic semantics"]
    end
    
    subgraph "State Comparison"
        RegCompare["Register Comparison<br/>All GPRs + flags"]
        MemCompare["Memory Comparison<br/>Heap/Stack regions"]
        FlagCompare["Flag Comparison<br/>NZCV/EFLAGS"]
    end
    
    subgraph "Test Result"
        Pass["PASS: States match"]
        Fail["FAIL: Discrepancy found"]
    end
    
    TestCode --> UnicornExec
    TestCode --> TritonExec
    InitState --> UnicornExec
    InitState --> TritonExec
    
    UnicornExec --> RegCompare
    TritonExec --> RegCompare
    UnicornExec --> MemCompare
    TritonExec --> MemCompare
    UnicornExec --> FlagCompare
    TritonExec --> FlagCompare
    
    RegCompare --> Pass
    RegCompare --> Fail
    MemCompare --> Pass
    MemCompare --> Fail
    FlagCompare --> Pass
    FlagCompare --> Fail
```

**Sources:** [src/testers/CMakeLists.txt:1-10](), [src/testers/arm32/unicorn_test_arm32_data_arm.py:1-100]()

### Test Case Organization by Architecture

The semantic validation tests are organized by architecture, with ARM32 having the most extensive coverage:

```mermaid
graph TB
    subgraph "Architecture Test Coverage"
        x86Tests["x86/x86_64<br/>unicorn_test_x86.py<br/>1 test suite"]
        AArch64Tests["AArch64<br/>unicorn_test_aarch64.py<br/>1 test suite"]
        RISCV64Tests["RISC-V 64<br/>unicorn_test_riscv64.py<br/>1 test suite"]
        RISCV32Tests["RISC-V 32<br/>unicorn_test_riscv32.py<br/>1 test suite"]
        ARM32Tests["ARM32<br/>35 test files<br/>Extensive coverage"]
    end
    
    subgraph "ARM32 Test Categories"
        DataARM["Data Processing ARM<br/>UnicornARM32Semantics9"]
        DataThumb["Data Processing Thumb<br/>UnicornARM32Semantics10"]
        BranchARM1["Branch ARM 1<br/>UnicornARM32Semantics1"]
        BranchARM2["Branch ARM 2<br/>UnicornARM32Semantics2"]
        BranchThumb1["Branch Thumb 1-4<br/>Semantics5-8"]
        BranchPC["Branch PC ARM<br/>Semantics3-4"]
        LoadStoreARM["LoadStore ARM 1-5<br/>Semantics15-19"]
        LoadStoreThumb["LoadStore Thumb 1-3,5<br/>Semantics20-23"]
        Interwork["Interworking 1-3<br/>Semantics11-13"]
        ITBlock["IT Blocks<br/>Semantics14"]
        CryptoTests["Crypto Tests<br/>Semantics24-35<br/>6 opt levels × 2 modes"]
    end
    
    ARM32Tests --> DataARM
    ARM32Tests --> DataThumb
    ARM32Tests --> BranchARM1
    ARM32Tests --> BranchARM2
    ARM32Tests --> BranchThumb1
    ARM32Tests --> BranchPC
    ARM32Tests --> LoadStoreARM
    ARM32Tests --> LoadStoreThumb
    ARM32Tests --> Interwork
    ARM32Tests --> ITBlock
    ARM32Tests --> CryptoTests
```

**Sources:** [src/testers/CMakeLists.txt:6-44]()

---

## ARM32 Semantic Test Suite

ARM32 has the most comprehensive semantic validation due to its complexity (conditional execution, ARM/Thumb modes, interworking). The suite includes 35 separate test files organized by instruction category and mode.

### ARM32 Test File Naming Convention

| Pattern | Purpose | Example Files |
|---------|---------|---------------|
| `unicorn_test_arm32_data_*.py` | Data processing instructions | `data_arm.py`, `data_thumb.py` |
| `unicorn_test_arm32_branch_*.py` | Branch/control flow | `branch_arm_1.py`, `branch_thumb_1.py` |
| `unicorn_test_arm32_branch_pc_*.py` | PC as destination | `branch_pc_arm_1.py` |
| `unicorn_test_arm32_loadstore_*.py` | Load/store operations | `loadstore_arm_1.py` through `loadstore_arm_5.py` |
| `unicorn_test_arm32_interworking_*.py` | ARM/Thumb switching | `interworking_arm_1.py`, `interworking_thumb.py` |
| `unicorn_test_arm32_it_thumb.py` | IT block (if-then) | Conditional execution in Thumb |
| `crypto_test/crypto_test-*.py` | Real-world code | Optimization levels: O0, O1, O2, O3, Os, Oz |

**Sources:** [src/testers/CMakeLists.txt:10-44]()

### Data Processing Test Coverage

The data processing tests cover arithmetic, logical, and bitwise operations in both ARM and Thumb modes:

**ARM Mode Test Cases** ([src/testers/arm32/unicorn_test_arm32_data_arm.py]())
- Shift operations: ASR, LSL, LSR, ROR, RRX (lines 20-88)
- Bitwise operations: AND, ORR, EOR, BIC, MVN, TST (lines 23-38)
- Arithmetic: ADC with all condition codes (lines 119-184)
- Shifter operands: Immediate, register, and shifted register (lines 186-283)
- Bit field operations: BFC, BFI (lines 108-116)

**Thumb Mode Test Cases** ([src/testers/arm32/unicorn_test_arm32_data_thumb.py]())
- Wide instructions: ADDW, SUBW (lines 20-21)
- Compact encodings: 16-bit arithmetic/logical (lines 22-60)
- IT-block aware testing (lines 47-59)
- Flag-setting variants: ADDS, SUBS, ANDS, etc. (lines 24-52)

**Sources:** [src/testers/arm32/unicorn_test_arm32_data_arm.py:18-300](), [src/testers/arm32/unicorn_test_arm32_data_thumb.py:18-150]()

### Load/Store Test Coverage

Load/store tests verify memory addressing modes, which are particularly complex in ARM32:

```mermaid
graph TB
    subgraph "Addressing Modes Tested"
        Offset["Offset Addressing<br/>[Rn, #imm]<br/>[Rn, Rm]"]
        PreIdx["Pre-indexed<br/>[Rn, #imm]!<br/>[Rn, Rm]!"]
        PostIdx["Post-indexed<br/>[Rn], #imm<br/>[Rn], Rm"]
    end
    
    subgraph "Load Instructions"
        LDR["LDR<br/>Word load"]
        LDRB["LDRB<br/>Byte load"]
        LDRH["LDRH<br/>Halfword load"]
        LDRSB["LDRSB<br/>Signed byte"]
        LDRSH["LDRSH<br/>Signed halfword"]
        LDRD["LDRD<br/>Double word"]
        LDM["LDM<br/>Multiple registers"]
    end
    
    subgraph "Store Instructions"
        STR["STR<br/>Word store"]
        STRB["STRB<br/>Byte store"]
        STRH["STRH<br/>Halfword store"]
        STRD["STRD<br/>Double word"]
        STM["STM<br/>Multiple registers"]
        STMIB["STMIB<br/>Increment before"]
    end
    
    subgraph "Special Cases"
        PCRelative["PC-relative<br/>ADR instruction"]
        SPOperand["SP as operand<br/>Stack operations"]
        Writeback["Writeback behavior<br/>! suffix"]
    end
    
    Offset --> LDR
    PreIdx --> LDR
    PostIdx --> LDR
    
    Offset --> STR
    PreIdx --> STR
    PostIdx --> STR
```

**Test File Split:** Load/store tests are split into 5 ARM mode files and 3 Thumb mode files due to the large number of addressing mode combinations.

**Sources:** [src/testers/arm32/unicorn_test_arm32_loadstore_arm_1.py:18-230](), [src/testers/arm32/unicorn_test_arm32_loadstore_thumb_1.py:18-130]()

### Branch and Interworking Tests

Branch tests verify control flow instructions and ARM/Thumb mode switching:

**Branch Instructions Tested:**
- **B (Branch):** Conditional and unconditional (all 15 condition codes)
- **BL (Branch with Link):** Function calls
- **BLX (Branch with Link and Exchange):** Mode-switching calls
- **BX (Branch and Exchange):** Mode-switching branches
- **CBZ/CBNZ:** Compare and branch (Thumb only)
- **TBB/TBH:** Table branch (Thumb only)

**PC as Destination Tests:** Special cases where PC is the destination register for data processing instructions (ADC, ADD, SUB, etc.), triggering branches.

**Interworking Tests:** Verify correct behavior when switching between ARM (32-bit) and Thumb (16-bit) instruction sets via:
- BX/BLX instructions
- PC loads with LSB indicating mode
- ISS (Instruction Set Selection) bit management

**Sources:** [src/testers/arm32/unicorn_test_arm32_branch_arm_1.py:26-230](), [src/testers/arm32/unicorn_test_arm32_interworking_thumb.py:19-30](), [src/testers/CMakeLists.txt:10-23]()

### Crypto Test Suite

The crypto test suite validates Triton's semantics against real-world compiled code at different optimization levels:

```mermaid
graph LR
    subgraph "Optimization Levels"
        O0["O0<br/>No optimization"]
        O1["O1<br/>Basic optimization"]
        O2["O2<br/>Moderate optimization"]
        O3["O3<br/>Aggressive optimization"]
        Os["Os<br/>Size optimization"]
        Oz["Oz<br/>Aggressive size"]
    end
    
    subgraph "Compilation Modes"
        NoThumb["No Thumb<br/>ARM mode only"]
        Thumb["Thumb<br/>Thumb mode"]
    end
    
    subgraph "Test Matrix"
        Test24["Semantics24<br/>nothumb-O0"]
        Test25["Semantics25<br/>nothumb-O1"]
        Test26["Semantics26<br/>nothumb-O2"]
        Test27["Semantics27<br/>nothumb-O3"]
        Test28["Semantics28<br/>nothumb-Os"]
        Test29["Semantics29<br/>nothumb-Oz"]
        Test30["Semantics30<br/>thumb-O0"]
        Test31["Semantics31<br/>thumb-O1"]
        Test32["Semantics32<br/>thumb-O2"]
        Test33["Semantics33<br/>thumb-O3"]
        Test34["Semantics34<br/>thumb-Os"]
        Test35["Semantics35<br/>thumb-Oz"]
    end
    
    O0 --> Test24
    O0 --> Test30
    O1 --> Test25
    O1 --> Test31
    O2 --> Test26
    O2 --> Test32
    O3 --> Test27
    O3 --> Test33
    Os --> Test28
    Os --> Test34
    Oz --> Test29
    Oz --> Test35
    
    NoThumb --> Test24
    NoThumb --> Test25
    NoThumb --> Test26
    NoThumb --> Test27
    NoThumb --> Test28
    NoThumb --> Test29
    
    Thumb --> Test30
    Thumb --> Test31
    Thumb --> Test32
    Thumb --> Test33
    Thumb --> Test34
    Thumb --> Test35
```

**Purpose:** These tests ensure Triton correctly handles complex instruction sequences generated by real compilers, including:
- Register allocation patterns
- Instruction scheduling
- Optimization artifacts
- Mixed ARM/Thumb code

**Sources:** [src/testers/CMakeLists.txt:33-44]()

---

## Unit Tests

Unit tests focus on API functionality, Python bindings, and integration testing of examples. They complement semantic validation by testing higher-level behavior.

### Unit Test Organization

```mermaid
graph TB
    subgraph "Unit Test Suite"
        TestExamples["test_examples.py<br/>Example validation"]
    end
    
    subgraph "Example Categories"
        BasicExamples["Basic Examples<br/>*.py in examples/python/"]
        NestedExamples["Nested Examples<br/>*/*/*.py paths"]
        SampleBased["Sample-based<br/>Requires input files"]
    end
    
    subgraph "Test Discovery"
        GlobPattern["glob.iglob()<br/>Multiple depth levels"]
        DynamicTests["Dynamic test generation<br/>setattr(TestExample, ...)"]
    end
    
    subgraph "Execution"
        SubprocessRun["subprocess.Popen<br/>Isolated execution"]
        ReturnCheck["Check returncode == 0"]
        OutputCapture["Capture stdout/stderr"]
    end
    
    TestExamples --> GlobPattern
    GlobPattern --> BasicExamples
    GlobPattern --> NestedExamples
    GlobPattern --> SampleBased
    
    BasicExamples --> DynamicTests
    NestedExamples --> DynamicTests
    SampleBased --> DynamicTests
    
    DynamicTests --> SubprocessRun
    SubprocessRun --> ReturnCheck
    SubprocessRun --> OutputCapture
```

**Sources:** [src/testers/unittests/test_examples.py:1-46]()

### Example Test Configuration

The example test framework dynamically generates test cases from example files:

**Discovery Pattern:** Uses `glob.iglob()` to find Python files at depths 1-4 in `examples/python/`

**Execution:** Each example runs in a subprocess with:
- Python executable: `sys.executable`
- Arguments: Defined in `ARGS` dictionary (e.g., sample files)
- Success criteria: Exit code 0

**Special Handling:**
- Travis/AppVeyor environments skip certain examples
- Examples requiring input files get arguments from `ARGS` dict
- Test names generated as `test_{index}_{basename}`

**Sources:** [src/testers/unittests/test_examples.py:12-46]()

---

## CI/CD Test Integration

The testing framework integrates with multiple CI/CD pipelines for continuous validation across platforms and configurations.

### CI/CD Test Matrix

```mermaid
graph TB
    subgraph "Linux Testing"
        LinuxMatrix["Linux Matrix<br/>Python 3.9-3.13<br/>Boost ON/OFF"]
        LinuxDeps["Dependencies<br/>Z3, Bitwuzla, LLVM, Capstone"]
        LinuxRun["ctest --test-dir build"]
    end
    
    subgraph "macOS Testing"
        OSXMatrix["macOS Matrix<br/>Python 3.9-3.13<br/>ARM64 (M1)"]
        OSXDeps["Dependencies<br/>Homebrew packages"]
        OSXRun["DYLD_LIBRARY_PATH ctest"]
    end
    
    subgraph "Windows Testing"
        WinMatrix["Windows Matrix<br/>Python 3.9-3.13"]
        WinDeps["Dependencies<br/>Z3, Capstone (wget)"]
        WinRun["Build only<br/>No test execution"]
    end
    
    subgraph "Code Coverage"
        CodecovSetup["Python 3.11<br/>GCOV=on"]
        CodecovRun["make check<br/>lcov + genhtml"]
        CodecovUpload["codecov.io upload"]
    end
    
    subgraph "Docker Testing"
        DockerBuild["Build Image<br/>Ubuntu 24.04"]
        DockerTest["Run in Container<br/>ctest"]
    end
    
    subgraph "VCPKG Testing"
        VCPKGMatrix["Multi-platform<br/>Linux/macOS/Windows"]
        VCPKGBuild["Build with vcpkg<br/>Dependencies"]
        VCPKGTest["ctest --preset test-*"]
    end
    
    LinuxMatrix --> LinuxDeps
    LinuxDeps --> LinuxRun
    
    OSXMatrix --> OSXDeps
    OSXDeps --> OSXRun
    
    WinMatrix --> WinDeps
    WinDeps --> WinRun
    
    CodecovSetup --> CodecovRun
    CodecovRun --> CodecovUpload
    
    DockerBuild --> DockerTest
    
    VCPKGMatrix --> VCPKGBuild
    VCPKGBuild --> VCPKGTest
```

**Sources:** [.github/workflows/linux.yml:1-88](), [.github/workflows/osx.yml:1-92](), [.github/workflows/codecov.yml:1-86](), [.github/workflows/docker.yml:1-15](), [.github/workflows/vcpkg.yml:1-96]()

### Platform-Specific Test Configuration

| Platform | Runner | Python Versions | Special Configuration |
|----------|--------|-----------------|----------------------|
| Linux | `ubuntu-latest` | 3.9, 3.10, 3.11, 3.12, 3.13 | Boost ON/OFF matrix, Capstone 5.0.3 |
| macOS | `macos-14` (ARM64) | 3.9, 3.10, 3.11, 3.12, 3.13 | DYLD_LIBRARY_PATH, Unicorn 2.0.0 issues |
| Windows | `windows-latest` | 3.9, 3.10, 3.11, 3.12, 3.13 | Visual Studio 2022, no test execution |
| Docker | `ubuntu-latest` | Fixed in Dockerfile | Complete isolated environment |
| VCPKG | Multi-OS | 3.11 | Package manager integration |

**macOS Testing Note:** Tests may fail on macOS-14 due to Unicorn 2.0.0 incompatibility with ARM64 (noted in workflow).

**Sources:** [.github/workflows/linux.yml:6-12](), [.github/workflows/osx.yml:9-12](), [.github/workflows/python.yml:69-87](), [.github/workflows/osx.yml:87-91]()

---

## Running Tests

### Local Test Execution

**Run All Tests:**
```bash
cd build
make check
# Or directly:
ctest --output-on-failure
```

**Run Python Unit Tests Only:**
```bash
cd build
make test-python
# Or directly:
PYTHONPATH=./src/libtriton python -m unittest discover ../src/testers/unittests
```

**Run Code Coverage:**
```bash
cd build
make gcov-test
# View report in: coverage/index.html
```

**Sources:** [CMakeLists.txt:42-45](), [CMakeLists.txt:106-109](), [CMakeLists.txt:123-134]()

### Individual Test Execution

**Run Specific Semantic Test:**
```bash
PYTHONPATH=./build/src/libtriton python src/testers/arm32/unicorn_test_arm32_data_arm.py
```

**Run Specific CTest:**
```bash
ctest --test-dir build --output-on-failure -R "UnicornARM32Semantics1"
```

**Sources:** [src/testers/CMakeLists.txt:86-87]()

### Docker-Based Testing

**Build and Test in Docker:**
```bash
docker build . -f Dockerfile -t triton-test
docker run --rm triton-test ctest --test-dir /tmp/triton-build/ --output-on-failure
```

**Sources:** [Dockerfile:1-90](), [.github/workflows/docker.yml:12-15]()

---

## Test Coverage and Reporting

### Code Coverage Infrastructure

The code coverage system uses `lcov` and `genhtml` to generate HTML reports:

```mermaid
graph LR
    subgraph "Coverage Collection"
        GCOVFlag["GCOV=on<br/>--coverage flag"]
        ZeroCounters["lcov --zerocounters"]
        InitCapture["lcov --capture --initial"]
    end
    
    subgraph "Test Execution"
        RunPython["make test-python"]
        RunCTest["ctest"]
    end
    
    subgraph "Coverage Processing"
        FinalCapture["lcov --capture"]
        FilterSystem["Remove /usr*, pintools*"]
        FilterExamples["Remove examples*"]
    end
    
    subgraph "Report Generation"
        GenHTML["genhtml coverage.info"]
        HTMLReport["coverage/index.html"]
    end
    
    GCOVFlag --> ZeroCounters
    ZeroCounters --> InitCapture
    InitCapture --> RunPython
    RunPython --> RunCTest
    RunCTest --> FinalCapture
    FinalCapture --> FilterSystem
    FilterSystem --> FilterExamples
    FilterExamples --> GenHTML
    GenHTML --> HTMLReport
```

**Coverage Upload:** Results are uploaded to codecov.io for tracking over time.

**Sources:** [CMakeLists.txt:123-139](), [.github/workflows/codecov.yml:75-85]()

### Coverage Configuration Details

**Compiler Flags:** Added via `add_compile_options(--coverage)` and `add_link_options(--coverage)`

**Filtered Paths:**
- `/usr*` - System libraries
- `pintools*` - Pin tool integration
- `examples*` - Example code

**Report Location:** `build/coverage/index.html`

**Sources:** [CMakeLists.txt:137-138](), [CMakeLists.txt:131]()

---

## Testing Best Practices

### Adding New Semantic Tests

When adding support for new instructions, follow the semantic validation pattern:

1. **Add test cases** to appropriate `unicorn_test_*.py` file
2. **Include varied operands**: immediates, registers, memory
3. **Test all addressing modes**: offset, pre-indexed, post-indexed
4. **Cover condition codes**: all 15 conditions for ARM32
5. **Randomize initial state**: registers and memory
6. **Compare full state**: registers, flags, memory changes

**Example Test Structure:**
```python
CODE = [
    (b"\x01\x00\xa1\xe2", "adc r0, r1, #1"),
    (b"\x02\x00\xa1\xe0", "adc r0, r1, r2"),
    # ... more variants
]
```

**Sources:** [src/testers/arm32/unicorn_test_arm32_data_arm.py:18-50]()

### Testing ARM32-Specific Features

ARM32 requires special attention to:

**Conditional Execution:** Test all 15 condition codes (EQ, NE, CS, CC, MI, PL, VS, VC, HI, LS, GE, LT, GT, LE, AL)

**Mode Switching:** Verify ARM/Thumb interworking:
- BX/BLX instructions
- PC LSB (bit 0) interpretation
- ISS (Instruction Set Selection) bit management

**PC Behavior:** PC reads return current address + 8 (ARM) or + 4 (Thumb)

**Sources:** [src/libtriton/arch/arm/arm32/arm32Semantics.cpp:473-589](), [src/testers/arm32/unicorn_test_arm32_interworking_thumb.py:19-30]()

---

## Summary

Triton's testing framework provides comprehensive validation through:

- **35+ ARM32 semantic tests** covering data processing, branches, loads/stores, and interworking
- **Unicorn-based validation** comparing against real CPU emulation
- **Multi-platform CI/CD** testing on Linux, macOS, Windows via GitHub Actions
- **Code coverage tracking** with lcov/codecov integration
- **Example integration tests** ensuring API usability

The extensive ARM32 test suite (35 files) reflects the architecture's complexity with conditional execution, dual instruction sets (ARM/Thumb), and numerous addressing modes.

**Related Documentation:**
- For build configuration, see [CMake Configuration](#5.1)
- For CI/CD workflows, see [CI/CD Workflows](#5.3)
- For architecture-specific semantics, see [ARM32 Architecture](#2.2.4)