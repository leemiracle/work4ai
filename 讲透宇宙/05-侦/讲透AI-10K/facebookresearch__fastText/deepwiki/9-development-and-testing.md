<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/fastText · page 9 Development and Testing · fetched 2026-11-19 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [Makefile](Makefile)
- [runtests.py](runtests.py)
- [src/densematrix.cc](src/densematrix.cc)
- [tests/fetch_test_data.sh](tests/fetch_test_data.sh)

</details>



This document provides a comprehensive guide to the build system and testing infrastructure for the fastText library. It covers how to build the library from source code, configure different build options, and run the test suite to ensure everything works as expected. For information about the code structure and architecture, see [Core Components](#2).

## 1. Build System

fastText offers both a traditional Makefile build system and CMake support, providing flexibility for different development environments.

### 1.1 Makefile Build System

The Makefile defines several build targets for different purposes:

| Target | Description | Compilation Flags |
|--------|-------------|------------------|
| `opt` | Optimized build for production use | `-O3 -funroll-loops -DNDEBUG` |
| `debug` | Debug build with symbols | `-g -O0 -fno-inline` |
| `coverage` | Build with coverage instrumentation | `-O0 -fno-inline -fprofile-arcs --coverage` |
| `wasm` | WebAssembly build for browser use | Various WASM-specific flags |

```mermaid
graph TD
    A["make target"] --> B{Target Type}
    B -->|"make opt"| C["Optimized Build"]
    B -->|"make debug"| D["Debug Build"]
    B -->|"make coverage"| E["Coverage Build"]
    B -->|"make wasm"| F["WebAssembly Build"]
    C --> G["fasttext binary"]
    D --> G
    E --> G
    F --> H["webassembly/fasttext_wasm.js"]
```

The Makefile compiles each source file separately and then links them to create the final binary. Dependencies are tracked to ensure proper rebuilds when files change.

Sources: [Makefile:9-124]()

### 1.2 CMake Build System

CMake provides a more modern build system with better platform compatibility:

```mermaid
flowchart TD
    A["CMake Configuration"] --> B["cmake_minimum_required: 2.8.9"]
    A --> C["C++17 Standard"]
    A --> D["Compiler Flags"]
    A --> E["Target Libraries"]
    E --> F["fasttext-shared"]
    E --> G["fasttext-static"]
    E --> H["fasttext-static_pic"]
    E --> I["fasttext-bin"]
    A --> J["Installation Rules"]
```

The CMake configuration defines multiple targets:
- `fasttext-shared` - Shared library (.so/.dll)
- `fasttext-static` - Static library (.a/.lib)
- `fasttext-static_pic` - Position-independent static library
- `fasttext-bin` - Executable binary

Sources: [CMakeLists.txt:9-80]()

## 2. Building from Source

### 2.1 Building with Make

To build fastText using the Makefile:

1. Optimized build (recommended for production):
   ```bash
   make
   # or explicitly
   make opt
   ```

2. Debug build (for development):
   ```bash
   make debug
   ```

3. Build with code coverage:
   ```bash
   make coverage
   ```

4. Build WebAssembly version:
   ```bash
   make wasm
   ```

5. Clean build artifacts:
   ```bash
   make clean
   ```

Sources: [Makefile:14-72]()

### 2.2 Building with CMake

To build fastText using CMake:

1. Create and enter a build directory:
   ```bash
   mkdir build
   cd build
   ```

2. Configure with CMake:
   ```bash
   cmake ..
   ```

3. Build:
   ```bash
   make
   ```

4. Install (optional):
   ```bash
   make install
   ```

CMake supports various options for configuration. For example, to create a debug build:

```bash
cmake -DCMAKE_BUILD_TYPE=Debug ..
```

Sources: [CMakeLists.txt:9-80]()

## 3. Source Code Organization

The fastText source code is organized as follows:

```mermaid
graph TD
    A["fastText Repository"] --> B["src/"]
    A --> C["webassembly/"]
    A --> D["tests/"]
    A --> E["python/"]
    B --> F["Core Components"]
    F --> F1["fasttext.h/cc"]
    F --> F2["model.h/cc"]
    F --> F3["dictionary.h/cc"]
    F --> F4["args.h/cc"]
    B --> G["Matrix Operations"]
    G --> G1["matrix.h/cc"]
    G --> G2["densematrix.h/cc"]
    G --> G3["quantmatrix.h/cc"]
    G --> G4["vector.h/cc"]
    B --> H["Learning Components"]
    H --> H1["loss.h/cc"]
    H --> H2["productquantizer.h/cc"]
    H --> H3["meter.h/cc"]
    C --> I["WebAssembly Interface"]
    D --> J["Testing Code"]
    E --> K["Python Bindings"]
```

Sources: [Makefile:11-65](), [CMakeLists.txt:22-52]()

## 4. Testing Infrastructure

fastText includes a comprehensive testing framework to verify correctness of the implementation through both unit tests and integration tests.

### 4.1 Test Runner

Tests are executed using the `runtests.py` Python script, which supports both unit tests and integration tests:

```mermaid
flowchart TD
    A["runtests.py"] --> B{"Test Type"}
    B -->|"--unit-tests"| C["Unit Tests"]
    B -->|"--integration-tests"| D["Integration Tests"]
    D --> E["Requires Test Data"]
    E --> F["fetch_test_data.sh"]
    C --> G["Test Results"]
    D --> G
```

The test runner provides the following options:
- `--unit-tests` - Run unit tests only
- `--integration-tests` - Run integration tests (requires test data)
- `--verbose` - Control verbosity level
- `--data-dir` - Specify test data directory

Sources: [runtests.py:1-61]()

### 4.2 Test Data Preparation

Integration tests require test datasets, which can be obtained using the `fetch_test_data.sh` script:

```mermaid
flowchart TD
    A["fetch_test_data.sh"] --> B["Download Resources"]
    B --> C["Unsupervised Datasets"]
    B --> D["Supervised Datasets"]
    C --> C1["enwik9"]
    C --> C2["rw dataset"]
    D --> D1["dbpedia"]
    D --> D2["cooking"]
    D --> D3["langid"]
    D --> D4["ag_news"]
    D --> D5["Other classification datasets"]
    B --> E["Preprocessing"]
    E --> F["Text Normalization"]
    E --> G["Train/Test Splitting"]
```

The script downloads various datasets used for testing fastText's performance on both unsupervised tasks (word vectors) and supervised tasks (text classification).

Sources: [tests/fetch_test_data.sh:1-204]()

### 4.3 Running Tests

To run the test suite:

1. First, fetch the required test data:
   ```bash
   cd tests
   ./fetch_test_data.sh
   ```

2. Run unit tests:
   ```bash
   python runtests.py --unit-tests
   ```

3. Run integration tests (requires test data):
   ```bash
   python runtests.py --integration-tests --data-dir /path/to/test/data
   ```

4. Run both unit and integration tests:
   ```bash
   python runtests.py --unit-tests --integration-tests --data-dir /path/to/test/data
   ```

Sources: [runtests.py:26-60]()

## 5. Debugging and Profiling

### 5.1 Debug Build

The debug build configuration includes debug symbols and disables optimizations to facilitate debugging:

```bash
make debug
```

This creates a binary with debug information that can be used with GDB or other debuggers:

```bash
gdb ./fasttext
```

Sources: [Makefile:20-21]()

### 5.2 Coverage Analysis

For code coverage analysis, use the coverage build target:

```bash
make coverage
```

After running tests, you can generate coverage reports using tools like gcov/lcov:

```bash
lcov --capture --directory . --output-file coverage.info
genhtml coverage.info --output-directory coverage_report
```

Sources: [Makefile:17-18]()

## 6. WebAssembly Support

fastText can be compiled to WebAssembly for use in web browsers:

```mermaid
flowchart TD
    A["make wasm"] --> B["Emscripten Compiler"]
    B --> C["fasttext_wasm.js"]
    B --> D["fasttext_wasm.wasm"]
    C --> E["JavaScript API"]
    D --> F["WebAssembly Binary"]
    E --> G["Web Browser Usage"]
    F --> G
```

The WebAssembly build uses Emscripten to compile the C++ code to WebAssembly with JavaScript bindings. The build process creates:

1. `webassembly/fasttext_wasm.js` - JavaScript interface
2. `webassembly/fasttext_wasm.wasm` - WebAssembly binary

The build configuration includes special flags for browser compatibility and file system emulation.

Sources: [Makefile:23-26](), [Makefile:75-123]()

## 7. Continuous Integration

While not explicitly described in the provided files, the repository structure suggests support for continuous integration workflows:

1. The presence of a test runner script (`runtests.py`)
2. Support for code coverage builds
3. Automated test data fetching (`fetch_test_data.sh`)

These components enable automated testing in CI environments to ensure code quality and prevent regressions when changes are made to the codebase.

## 8. Common Development Tasks

| Task | Command |
|------|---------|
| Build optimized binary | `make opt` |
| Build debug version | `make debug` |
| Run unit tests | `python runtests.py --unit-tests` |
| Run integration tests | `python runtests.py --integration-tests --data-dir /path/to/data` |
| Clean build artifacts | `make clean` |
| Build WebAssembly version | `make wasm` |
| Generate coverage report | `make coverage` followed by coverage tool commands |

Sources: [Makefile:14-72](), [runtests.py:26-60]()

## 9. Advanced Compilation Options

The compilation process supports various processor-specific optimizations through the detection of SIMD instruction sets:

```mermaid
flowchart TD
    A["Matrix Operations"] --> B{"CPU Feature Detection"}
    B -->|"__AVX512F__ defined"| C["AVX-512 Optimizations"]
    B -->|"__AVX__ defined"| D["AVX Optimizations"]
    B -->|"__SSE__ defined"| E["SSE Optimizations"]
    B -->|"None detected"| F["Generic Implementation"]
    C --> G["Fastest Performance"]
    D --> H["Fast Performance"]
    E --> I["Improved Performance"]
    F --> J["Baseline Performance"]
```

The code uses preprocessor directives to select the appropriate SIMD implementation based on the target CPU capabilities, which can significantly improve performance for numerical operations.

Sources: [src/densematrix.cc:18-169]()

---

