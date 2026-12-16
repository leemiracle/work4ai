<!-- source: DeepWiki mcp.deepwiki.com · repo abetlen/llama-cpp-python · page 9 Build System · fetched 2026-11-19 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [Makefile](Makefile)

</details>





The llama-cpp-python build system orchestrates the compilation of C++ code from `vendor/llama.cpp` and its packaging into a Python wheel. It uses `scikit-build-core` to bridge Python packaging with CMake-based native compilation.

## Overview

The build system performs three primary tasks:

1.  **Native Compilation**: CMake builds the `llama.cpp` C++ library and GGML backends with platform-specific optimizations.
2.  **Python Packaging**: `scikit-build-core` integrates the compiled libraries into a Python package structure.
3.  **Distribution**: Creates platform-specific wheels containing pre-compiled binaries.

For detailed configuration, see [Package Configuration](#9.1) and [Native Compilation](#9.2).

### Build System Architecture

```mermaid
graph TB
    subgraph "Python Build System"
        pyproject["pyproject.toml<br/>[build-system]"]
        skbuild["scikit-build-core"]
        pip["pip install"]
    end
    
    subgraph "Native Build System"
        cmake["CMakeLists.txt"]
        llama_build["LLAMA_BUILD option"]
        llava_build["LLAVA_BUILD option"]
    end
    
    subgraph "Source Code"
        vendor["vendor/llama.cpp/"]
        llama_src["llama.cpp sources"]
        ggml_src["GGML sources"]
    end
    
    subgraph "Compiled Targets"
        llama_target["llama (shared lib)"]
        ggml_target["ggml (shared lib)"]
        ggml_backends["ggml-{cuda,metal,cpu,...}"]
    end
    
    subgraph "Install Locations"
        source_install["llama_cpp/lib/<br/>(source dir)"]
        wheel_install["SKBUILD_PLATLIB_DIR/<br/>llama_cpp/lib/"]
    end
    
    pip --> skbuild
    pyproject --> skbuild
    skbuild --> cmake
    
    cmake --> llama_build
    cmake --> llava_build
    
    llama_build --> vendor
    vendor --> llama_src
    vendor --> ggml_src
    
    llama_src --> llama_target
    ggml_src --> ggml_target
    ggml_src --> ggml_backends
    
    llama_target --> source_install
    llama_target --> wheel_install
    ggml_target --> source_install
    ggml_target --> wheel_install
    ggml_backends --> source_install
    ggml_backends --> wheel_install
```

Sources: [CMakeLists.txt:1-6]()

## Build Components

### Two-Stage Build Process

The build executes in two stages coordinated by `scikit-build-core`:

**Stage 1: Python Package Setup**
- `pyproject.toml` declares `scikit_build_core.build` as the build backend.
- Defines package metadata, dependencies, and version extraction.
- Configures `[tool.scikit-build]` settings for CMake integration.

**Stage 2: Native Compilation**
- `CMakeLists.txt` is invoked by `scikit-build-core` [CMakeLists.txt:1-3]().
- Compiles C++ sources from `vendor/llama.cpp/` [CMakeLists.txt:134-134]().
- Installs compiled libraries to the `llama_cpp/lib/` directory [CMakeLists.txt:20-27]().

### Build Flow Diagram

```mermaid
flowchart LR
    subgraph "Entry Point"
        install["pip install<br/>llama-cpp-python"]
    end
    
    subgraph "Python Build Backend"
        skbuild["scikit_build_core.build"]
        pyproject_load["Load pyproject.toml"]
        metadata["Extract metadata<br/>(version, dependencies)"]
    end
    
    subgraph "CMake Build"
        cmake_config["CMake configuration"]
        detect["Platform detection<br/>(OS, architecture)"]
        compile["Compile C++ sources"]
        targets["Build targets:<br/>llama, ggml, ggml-*"]
    end
    
    subgraph "Installation"
        install_func["llama_cpp_python_install_target()"]
        copy_libs["Copy .so/.dylib/.dll<br/>to llama_cpp/lib/"]
        wheel["Create wheel"]
    end
    
    install --> skbuild
    skbuild --> pyproject_load
    pyproject_load --> metadata
    metadata --> cmake_config
    
    cmake_config --> detect
    detect --> compile
    compile --> targets
    
    targets --> install_func
    install_func --> copy_libs
    copy_libs --> wheel
```

Sources: [CMakeLists.txt:1-6](), [CMakeLists.txt:8-40]()

### Key Configuration Files

| File | Purpose | Key Sections |
|------|---------|--------------|
| `pyproject.toml` | Python package metadata and build system configuration | `[build-system]`, `[project]`, `[tool.scikit-build]` |
| `CMakeLists.txt` | Native compilation configuration | Build options, platform detection, target installation |
| `Makefile` | Developer shortcuts for common build commands | `build`, `build.cuda`, `build.metal` |

See [Package Configuration](#9.1) for details on `pyproject.toml` and [Native Compilation](#9.2) for `CMakeLists.txt`.

Sources: [CMakeLists.txt](), [Makefile:12-58]()

## Platform-Specific Compilation

The build system adapts to the host platform and hardware capabilities during the CMake configuration phase.

### Platform Detection Flow

```mermaid
flowchart TD
    cmake_start["CMake invoked"]
    
    cmake_start --> platform{"Platform?"}
    
    platform -->|"Apple"| apple_detect["Execute: uname -m"]
    platform -->|"Windows"| win_config["Enable WINDOWS_EXPORT_ALL_SYMBOLS"]
    platform -->|"Emscripten"| em_config["Set WASM32 properties"]
    
    apple_detect --> arch{"CMAKE_OSX_ARCHITECTURES?"}
    
    arch -->|"Not set"| host_arch["Use HOST_ARCH from uname"]
    arch -->|"Set"| target_arch["Use specified architecture"]
    
    host_arch --> is_x86{"Architecture is x86_64?"}
    target_arch --> is_x86
    
    is_x86 -->|"Yes"| disable_avx["Disable GGML_AVX, GGML_AVX2,<br/>GGML_FMA, GGML_F16C"]
    is_x86 -->|"No (arm64)"| metal["Enable GGML_METAL=ON<br/>GGML_METAL_EMBED_LIBRARY=ON"]
    
    disable_avx --> metal
    win_config --> build["Build targets"]
    em_config --> build
    metal --> build
```

Sources: [CMakeLists.txt:13-17](), [CMakeLists.txt:76-100](), [CMakeLists.txt:103-131](), [CMakeLists.txt:136-140]()

### Hardware Acceleration Backend Configuration

The build system compiles multiple GGML backend implementations based on available hardware and user-specified `CMAKE_ARGS`.

| Backend Target | Environment Variable | Platforms | Description |
|----------------|---------------------|-----------|-------------|
| `ggml-cpu` | Default | All | CPU-only implementation [CMakeLists.txt:150-150]() |
| `ggml-cuda` | `CMAKE_ARGS="-DGGML_CUDA=on"` | Linux, Windows | NVIDIA CUDA acceleration [Makefile:33-34](), [CMakeLists.txt:151-151]() |
| `ggml-metal` | Enabled by default on macOS | Apple | Metal GPU acceleration [CMakeLists.txt:129-130](), [CMakeLists.txt:154-154]() |
| `ggml-blas` | `CMAKE_ARGS="-DGGML_BLAS=ON"` | All | BLAS acceleration [Makefile:36-37](), [CMakeLists.txt:148-148]() |
| `ggml-vulkan` | `CMAKE_ARGS="-DGGML_VULKAN=on"` | All | Vulkan acceleration [Makefile:45-46](), [CMakeLists.txt:158-158]() |

Sources: [CMakeLists.txt:142-158](), [Makefile:33-55]()

## Library Installation and RPATH

### Installation Function

The `llama_cpp_python_install_target()` function handles installation of compiled targets to two locations:
1.  **Source directory**: `${CMAKE_CURRENT_SOURCE_DIR}/llama_cpp/lib` [CMakeLists.txt:20-27]().
2.  **Wheel directory**: `${SKBUILD_PLATLIB_DIR}/llama_cpp/lib` [CMakeLists.txt:29-36]().

### Target Installation Sequence

```mermaid
flowchart TD
    subgraph "Core Targets"
        llama["llama_cpp_python_install_target(llama)"]
        ggml["llama_cpp_python_install_target(ggml)"]
        ggml_base["llama_cpp_python_install_target(ggml-base)"]
    end
    
    subgraph "Backend Targets (conditional)"
        ggml_amx["llama_cpp_python_install_target(ggml-amx)"]
        ggml_blas["llama_cpp_python_install_target(ggml-blas)"]
        ggml_cuda["llama_cpp_python_install_target(ggml-cuda)"]
        ggml_metal["llama_cpp_python_install_target(ggml-metal)"]
        ggml_vulkan["llama_cpp_python_install_target(ggml-vulkan)"]
    end
    
    subgraph "Function Logic"
        check["if(NOT TARGET ${target})<br/>return()"]
        install_cmd["install(TARGETS ${target}<br/>LIBRARY/RUNTIME/ARCHIVE<br/>DESTINATION ...)"]
        rpath["set_target_properties<br/>INSTALL_RPATH<br/>BUILD_WITH_INSTALL_RPATH"]
    end
    
    llama --> check
    ggml --> check
    ggml_base --> check
    ggml_amx --> check
    ggml_cuda --> check
    
    check --> install_cmd
    install_cmd --> rpath
```

Sources: [CMakeLists.txt:8-54](), [CMakeLists.txt:142-158]()

### RPATH Configuration

RPATH is configured to ensure shared libraries find their dependencies at runtime.

| Platform | RPATH Value | Set At |
|----------|-------------|--------|
| Linux | `$ORIGIN` | [CMakeLists.txt:49]() |
| macOS | `@loader_path` | [CMakeLists.txt:44]() |

Sources: [CMakeLists.txt:37-53]()

### Windows-Specific Handling

Windows requires explicit bundling of runtime DLLs using the `$<TARGET_RUNTIME_DLLS>` generator expression [CMakeLists.txt:162-178](). This ensures that necessary dependencies for the `llama` and `ggml` targets are placed in the `llama_cpp/lib` directory for both source and wheel builds.

Sources: [CMakeLists.txt:161-178]()

## Integration with Python Packaging

### Dependency Management

The `pyproject.toml` defines core and optional dependency sets:

| Dependency Set | Declared In | Purpose |
|----------------|-------------|---------|
| Core | `[project.dependencies]` | Required: `numpy`, `diskcache`, `jinja2`, `typing-extensions` |
| `server` | `[project.optional-dependencies]` | FastAPI web server: `uvicorn`, `fastapi`, `pydantic-settings` |
| `test` | `[project.optional-dependencies]` | Testing: `pytest`, `httpx`, `huggingface-hub` |

### Version Extraction

The package version is dynamically extracted from `llama_cpp/__init__.py` using the `scikit-build-core` regex provider.

```toml
[tool.scikit-build.metadata.version]
provider = "scikit_build_core.metadata.regex"
input = "llama_cpp/__init__.py"
```

---

