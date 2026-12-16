<!-- source: DeepWiki mcp.deepwiki.com · repo mirage-project/mirage · page 6 Build System and Development · fetched 2026-11-17 -->

# Build System and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-test.yml](.github/workflows/build-test.yml)
- [.github/workflows/code-format.yml](.github/workflows/code-format.yml)
- [.github/workflows/gpu-tests.yml](.github/workflows/gpu-tests.yml)
- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [cmake/cuda.cmake](cmake/cuda.cmake)
- [conda/mirage.yml](conda/mirage.yml)
- [python/cython_setup.py](python/cython_setup.py)
- [python/mirage/__init__.py](python/mirage/__init__.py)
- [python/mirage/threadblock.py](python/mirage/threadblock.py)
- [setup.py](setup.py)
- [src/threadblock/reduction.cc](src/threadblock/reduction.cc)

</details>



This document describes Mirage's multi-language build system, which compiles Rust verification libraries, C++/CUDA runtime components, and Cython Python extensions into a unified Python package. It covers the build architecture, component dependencies, build process, and development workflow.

For detailed information about the CI/CD pipeline and automated testing, see [CI/CD Pipeline](#6.2). For testing infrastructure documentation, see [Testing Infrastructure](#6.3).

## Build System Architecture

Mirage uses a hybrid build system that combines multiple build tools to handle its polyglot codebase:

```mermaid
graph TB
    subgraph "Build Orchestration"
        setup["setup.py<br/>Main build entry point"]
    end
    
    subgraph "Rust Components"
        cargo1["abstract_subexpr/<br/>Cargo.toml"]
        cargo2["formal_verifier/<br/>Cargo.toml"]
        rust_build["cargo build --release"]
        lib1["libabstract_subexpr.so"]
        lib2["libformal_verifier.so"]
    end
    
    subgraph "C++ Runtime"
        cmake["CMakeLists.txt"]
        cpp_src["src/**/*.cc<br/>src/**/*.cu"]
        make["make -j8"]
        runtime_lib["libmirage_runtime.so"]
    end
    
    subgraph "Python Extensions"
        cython_src["python/mirage/_cython/*.pyx"]
        config_cython["config_cython()"]
        cythonize["Cython.Build.cythonize"]
        ext_modules["Extension modules<br/>core.so"]
    end
    
    subgraph "Package Assembly"
        build_py["build_py command"]
        lib_dir["python/mirage/lib/"]
        package["mirage-project<br/>Python package"]
    end
    
    setup --> rust_build
    setup --> cmake
    setup --> config_cython
    
    cargo1 --> rust_build
    cargo2 --> rust_build
    rust_build --> lib1
    rust_build --> lib2
    
    cmake --> cpp_src
    cpp_src --> make
    make --> runtime_lib
    
    cython_src --> config_cython
    config_cython --> cythonize
    cythonize --> ext_modules
    
    lib1 --> build_py
    lib2 --> build_py
    runtime_lib --> config_cython
    ext_modules --> build_py
    build_py --> lib_dir
    lib_dir --> package
```

**Sources:** [setup.py:1-189](), [CMakeLists.txt:1-207]()

The build process is orchestrated by `setup.py`, which sequentially builds Rust libraries, compiles C++/CUDA code via CMake, generates Cython extensions, and assembles the final Python package.

## Component Build Details

### Rust Components

Mirage includes Rust libraries for verification and symbolic expression handling. The build process automatically detects or installs the Rust toolchain using `rustup` [setup.py:149-161]().

| Component | Purpose | Build Target Directory |
|-----------|---------|------------------------|
| `abstract_subexpr` | Abstract expression manipulation | `build/abstract_subexpr` |
| `formal_verifier` | Formal verification for graph equivalence | `build/formal_verifier` |

**Sources:** [setup.py:170-189](), [CMakeLists.txt:157-178]()

### C++ Runtime Library

The C++ runtime (`libmirage_runtime.so`) is built using CMake and contains the core graph data structures and CUDA kernel implementations [CMakeLists.txt:121-122]().

The CMake configuration manages several critical backend flags based on `config.cmake`:
- `MIRAGE_BACKEND_USE_CUDA`: Enabled if `USE_CUDA` is ON [CMakeLists.txt:185]().
- `MIRAGE_BACKEND_USE_NKI`: Enabled if `USE_NKI` is ON (for AWS Trainium) [CMakeLists.txt:190]().
- `MIRAGE_USE_FORMAL_VERIFIER`: Enabled if formal verification is required [CMakeLists.txt:195]().

**Sources:** [CMakeLists.txt:184-197](), [setup.py:57-81]()

### Cython Extensions

Cython extensions bridge C++ and Python. The `config_cython()` function in `setup.py` generates extensions for all `.pyx` files in `python/mirage/_cython` [setup.py:83-145]().

```mermaid
graph LR
    pyx["*.pyx files"]
    config["config_cython()"]
    ext["Extension objects"]
    cythonize["cythonize()"]
    cpp["Generated core.cpp"]
    compile["C++ compiler"]
    so["mirage.core.so"]
    
    pyx --> config
    config --> ext
    ext --> cythonize
    cythonize --> cpp
    cpp --> compile
    compile --> so
```

**Sources:** [setup.py:92-142](), [python/cython_setup.py:29-55]()

## Build Process Flow

The complete build sequence involves native compilation followed by Python package assembly:

1.  **Environment Setup**: Detects `nvcc`, `gcc`, and `g++` paths [setup.py:36-48]().
2.  **Rust Build**: Executes `cargo build --release` for `abstract_subexpr` and `formal_verifier` [setup.py:170-189]().
3.  **C++ Build**: CMake configures the project and builds `mirage_runtime` [CMakeLists.txt:121-198]().
4.  **Cython Build**: `cythonize` transforms `.pyx` into C++ and compiles them into shared objects linked against `libmirage_runtime.so`, `libz3.so`, and the Rust libraries [setup.py:110-121]().

**Sources:** [setup.py:147-189](), [CMakeLists.txt:1-207]()

## Native Library Loading

At runtime, Mirage uses a discovery mechanism in `python/mirage/__init__.py` to locate and preload native libraries.

```mermaid
graph TD
    init["python/mirage/__init__.py"]
    find["_find_native_lib()"]
    bundled["Check python/mirage/lib/"]
    editable["Check build/XXX/release/"]
    preload["preload_so()"]
    ctypes["ctypes.CDLL()"]
    
    init --> find
    find --> bundled
    bundled -- "Not Found" --> editable
    bundled -- "Found" --> preload
    editable -- "Found" --> preload
    preload --> ctypes
```

**Sources:** [python/mirage/__init__.py:5-37]()

The system preloads `libz3.so`, `libabstract_subexpr.so`, and `libformal_verifier.so` before importing the Cythonized `core` module to ensure all symbols are resolved [python/mirage/__init__.py:11-37]().

## Development Workflow

### Editable Installation
For development, Mirage is typically installed in editable mode:
```bash
pip install -e .
```
The build system respects the `--inplace` flag to place Cython extensions correctly for development [setup.py:27-32]().

### Build Configuration
Developers can toggle backends and features by modifying `config.cmake`. The `setup.py` script parses this file to set appropriate compiler macros [setup.py:57-81]().

### Source Code Organization
The codebase is organized into logical components:
- `src/`: C++ and CUDA implementations for the runtime and transpiler [CMakeLists.txt:31-47]().
- `python/mirage/`: Python API and Cython wrappers [setup.py:92]().
- `include/`: Header files for the C++ runtime [CMakeLists.txt:22]().
- `deps/`: External dependencies including `cutlass`, `json`, and `z3` [CMakeLists.txt:90-110]().

**Sources:** [CMakeLists.txt:1-207](), [setup.py:57-81]()

## Troubleshooting Common Build Issues

-   **Missing Rust**: `setup.py` will attempt to install Rust via `rustup` if `cargo` is not found [setup.py:149-161]().
-   **Z3 Location**: The build system looks for Z3 headers and libraries in the path provided by the `z3` Python package [setup.py:50-51](), [setup.py:107]().
-   **CUDA Architectures**: CMake is configured to target architectures `75;80;86;89;90` by default [CMakeLists.txt:28]().
-   **Separable Compilation**: Note that `CUDA_SEPARABLE_COMPILATION` is explicitly avoided to maintain compatibility with Cython's installation process [CMakeLists.txt:123-130]().

**Sources:** [setup.py:149-161](), [CMakeLists.txt:28-130]()

---

