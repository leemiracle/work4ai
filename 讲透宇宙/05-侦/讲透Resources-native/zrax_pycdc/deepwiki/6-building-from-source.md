<!-- source: DeepWiki mcp.deepwiki.com · repo zrax/pycdc · page 6 Building from Source · fetched 2026-11-16 -->

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/linux-ci.yml](.github/workflows/linux-ci.yml)
- [.github/workflows/msvc-ci.yml](.github/workflows/msvc-ci.yml)
- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [README.markdown](README.markdown)
- [bytecode_ops.inl](bytecode_ops.inl)
- [bytes/python_3_13.cpp](bytes/python_3_13.cpp)
- [pyc_module.cpp](pyc_module.cpp)
- [pyc_module.h](pyc_module.h)
- [tests/run_tests.py](tests/run_tests.py)

</details>



This document provides detailed instructions for building the Decompyle++ tools (`pycdc` and `pycdas`) from source code. It covers build requirements, platform-specific instructions, and testing procedures.

## Prerequisites

Before building Decompyle++, ensure you have the following tools installed:

- C++ compiler (GCC, Clang, or MSVC) supporting C++11 [CMakeLists.txt:4-5]()
- [CMake](https://cmake.org/) (version 3.12 or later) [CMakeLists.txt:1]()
- Python 3.6 or later (required for running the test suite) [CMakeLists.txt:79-80]()

## Build Process Overview

The build process involves generating project files or makefiles with CMake and then building the actual executables using your platform's build tools.

```mermaid
flowchart TD
    Clone["git clone repository"]
    Configure["CMake configuration"]
    Generate["Generate project/makefile"]
    Build["Build executables"]
    Test["Run tests (optional)"]
    
    Clone --> Configure
    Configure --> Generate
    Generate --> Build
    Build --> Test
    
    Configure -- "-DCMAKE_BUILD_TYPE=Debug" --> Configure
    Configure -- "-DENABLE_BLOCK_DEBUG=ON" --> Configure
    Configure -- "-DENABLE_STACK_DEBUG=ON" --> Configure
```

Sources: [README.markdown:16-26]()

## Building on Linux/macOS

The project uses a standard CMake workflow. The `pycxx` static library is compiled first, containing the core logic for bytecode parsing and version-specific opcode maps [CMakeLists.txt:28-65]().

1. Clone the repository:
   ```bash
   git clone https://github.com/zrax/pycdc.git
   cd pycdc
   ```

2. Create build directories and configure with CMake:
   ```bash
   # For release build
   mkdir build-release && cd build-release
   cmake -DCMAKE_BUILD_TYPE=Release ..
   
   # For debug build
   mkdir build-debug && cd build-debug
   cmake -DCMAKE_BUILD_TYPE=Debug ..
   ```

3. Build the project:
   ```bash
   make -j4
   ```

Sources: [.github/workflows/linux-ci.yml:12-24](), [CMakeLists.txt:28-74]()

## Building on Windows

On Windows, the build system supports MSVC and generates solution files for Visual Studio.

1. Clone the repository:
   ```cmd
   git clone https://github.com/zrax/pycdc.git
   cd pycdc
   ```

2. Create a build directory and configure with CMake:
   ```cmd
   mkdir build
   cd build
   cmake -G "Visual Studio 17 2022" -A Win32 ..
   ```

3. Build the project using the CMake CLI:
   ```cmd
   cmake --build . --config Release
   ```

Sources: [.github/workflows/msvc-ci.yml:12-18](), [CMakeLists.txt:21-24]()

## CMake Build Options

The `CMakeLists.txt` file defines several options to control the build and enable internal debugging features.

| Option | Preprocessor Flag | Description |
|--------|-------------------|-------------|
| `-DCMAKE_BUILD_TYPE=Debug` | N/A | Build with debugging symbols. |
| `-DENABLE_BLOCK_DEBUG=ON` | `BLOCK_DEBUG` | Enable debug output for AST block processing. |
| `-DENABLE_STACK_DEBUG=ON` | `STACK_DEBUG` | Enable debug output for stack operations. |

Sources: [CMakeLists.txt:8-17](), [README.markdown:18-24]()

## Project Components and Build Outputs

The build produces two primary executables and a supporting library.

```mermaid
graph TD
    subgraph "pycxx (STATIC LIBRARY)"
        direction LR
        BMap["bytes/python_X_Y.cpp"]
        POBJ["pyc_object.cpp"]
        PMOD["pyc_module.cpp"]
    end
    
    subgraph "Tools"
        pycdas["pycdas.cpp"]
        pycdc["pycdc.cpp"]
        AST["ASTree.cpp / ASTNode.cpp"]
    end
    
    BMap --> pycxx
    POBJ --> pycxx
    PMOD --> pycxx
    
    pycxx -- "target_link_libraries" --> pycdas
    pycxx -- "target_link_libraries" --> pycdc
    AST -- "Source File" --> pycdc
```

Sources: [CMakeLists.txt:28-74]()

## Running Tests

The project includes a comprehensive test suite orchestrated by `run_tests.py` [tests/run_tests.py:112]().

### Running via CMake
If Python 3.6+ is detected, a `check` target is created [CMakeLists.txt:79-81]().
```bash
# On Linux/macOS
make check JOBS=4

# On Windows
cmake --build . --config Release --target check
```

### Manual Invocation
The test runner compares the tokenized output of `pycdc` against reference files in `tests/tokenized/` [tests/run_tests.py:43-51]().
```bash
python3 tests/run_tests.py --jobs 4 --filter lambda
```

```mermaid
flowchart TD
    Build["Build pycdc"]
    RunTests["run_tests.py"]
    TestPyc["compiled/*.pyc"]
    PycdcExec["pycdc.cpp"]
    TokenDump["scripts/token_dump"]
    Compare["difflib.unified_diff"]
    
    Build --> RunTests
    RunTests --> TestPyc
    TestPyc --> PycdcExec
    PycdcExec -- "decompiled source" --> TokenDump
    TokenDump -- "tokens" --> Compare
    Compare -- "match" --> Result["PASS"]
```

Sources: [tests/run_tests.py:14-53](), [CMakeLists.txt:79-85]()

## Child Pages

For more granular details on specific parts of the build and automation infrastructure, see:
- [CMake Build Configuration](#6.1) — Details on `pycxx` targets, compiler flags, and installation rules.
- [CI/CD and Multi-Version Build Scripts](#6.2) — Documentation for GitHub Actions and `scripts/pymultic`.

---

