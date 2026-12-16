<!-- source: DeepWiki mcp.deepwiki.com · repo onnxsim/onnxsim · page 6 Building from Source · fetched 2026-11-17 -->

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [MANIFEST.in](MANIFEST.in)
- [VERSION](VERSION)
- [setup.py](setup.py)

</details>



This page covers the two distinct build paths available in the onnxsim repository, the third-party dependencies shared between them, and how the top-level build files (`CMakeLists.txt`, `setup.py`, and `build_wasm.sh`) relate to each other. It is intended as an orientation before diving into either build in detail.

- For step-by-step instructions on building the **native Python wheel**, see [Native Python Package Build](#6.1).
- For step-by-step instructions on building the **WebAssembly module**, see [WebAssembly Build](#6.2).

---

## Repository Prerequisites

Before building, initialize the `onnx-optimizer` git submodule. It is the only submodule in the repository.

| Dependency | Type | Location |
|---|---|---|
| `onnx-optimizer` | git submodule | `third_party/onnx-optimizer/` |
| ONNX Runtime (ORT) | downloaded by CMake or system-installed | controlled by `ONNXSIM_BUILTIN_ORT` |
| CMake ≥ 3.22 | system tool | required by `CMakeLists.txt` |
| Python ≥ 3.7 | system tool | required by `setup.py` |
| Emscripten SDK | system tool | required only for WASM build |

The submodule declaration is in [.gitmodules:1-4]().

```bash
git submodule update --init --recursive
```

---

## Build System Overview

**Diagram: Build files and their output artifacts**

```mermaid
flowchart TD
    subgraph "Source Files"
        CMAKELISTS["CMakeLists.txt"]
        SETUP["setup.py"]
        BUILD_WASM["build_wasm.sh"]
        THIRD["third_party/onnx-optimizer\n(git submodule)"]
        SRC_CPP["onnxsim/onnxsim.cpp\nonnxsim/cpp2py_export.cc\nonnxsim/bin/onnxsim_bin.cpp"]
        SRC_WASM["scripts/convertmodel/interface.cpp"]
    end

    SETUP -->|"cmake_build command invokes"| CMAKELISTS
    BUILD_WASM -->|"emcmake cmake"| CMAKELISTS
    THIRD --> CMAKELISTS
    SRC_CPP --> CMAKELISTS
    SRC_WASM -->|"only when EMSCRIPTEN"| CMAKELISTS

    CMAKELISTS -->|"ONNXSIM_PYTHON=ON"| EXT["onnxsim_cpp2py_export.so/.pyd"]
    CMAKELISTS -->|"native target onnxsim_bin"| CLI["onnxsim CLI binary"]
    CMAKELISTS -->|"EMSCRIPTEN target onnxsim_bin"| WASM["onnxsim.js + onnxsim.wasm"]

    EXT -->|"copied into package"| WHEEL["onnxsim wheel (.whl)"]
    SETUP -->|"find_packages + SRC_PY"| WHEEL
```

Sources: [CMakeLists.txt:1-90](), [setup.py:1-330](), [MANIFEST.in:1-10]()

---

## Shared Dependencies

### `onnx-optimizer` Submodule

The optimizer submodule is added unconditionally in all build paths:

[CMakeLists.txt:48]()

```
add_subdirectory(third_party/onnx-optimizer EXCLUDE_FROM_ALL)
```

The `EXCLUDE_FROM_ALL` flag means its targets are only built on demand (i.e., when `onnxsim` links against `onnx_optimizer`). The MANIFEST.in includes all submodule source files in the sdist, excluding pre-built artifacts:

[MANIFEST.in:3-4]()

### ONNX Runtime

ORT integration is controlled by the `ONNXSIM_BUILTIN_ORT` CMake option.

| `ONNXSIM_BUILTIN_ORT` | Behavior |
|---|---|
| `ON` (default) | ORT is downloaded and built by `cmake/build_ort.cmake`; a `NO_BUILTIN_ORT` compile definition is **not** set. |
| `OFF` | Used by `setup.py` for the Python wheel build; the system-installed ORT (e.g., `onnxruntime` pip package) is used at runtime. |

The `setup.py` build explicitly passes `-DONNXSIM_BUILTIN_ORT=OFF` so that the pip-installed `onnxruntime` package provides the ORT shared library at runtime rather than linking it statically. The WASM build requires `ONNXSIM_BUILTIN_ORT=ON` because there is no system-level ORT for Emscripten targets.

[CMakeLists.txt:18](), [CMakeLists.txt:25-27](), [CMakeLists.txt:38-45](), [setup.py:151]()

---

## CMakeLists.txt: Key Options

**Diagram: CMake options and their effects on build targets**

```mermaid
flowchart LR
    subgraph "CMake Options"
        OPT_PYTHON["ONNXSIM_PYTHON\n(default: OFF)"]
        OPT_ORT["ONNXSIM_BUILTIN_ORT\n(default: ON)"]
        OPT_WASM["ONNXSIM_WASM_NODE\n(default: OFF)"]
        EMSCRIPTEN_FLAG["EMSCRIPTEN\n(set by Emscripten toolchain)"]
    end

    subgraph "Targets"
        LIB["onnxsim (static library)\nonnxsim/onnxsim.cpp"]
        BIN["onnxsim_bin (executable)\noutput name: onnxsim"]
        PYEXT["onnxsim_cpp2py_export\n(nanobind module)\ncpp2py_export.cc"]
        WASM_IF["WASM interface\nscripts/convertmodel/interface.cpp"]
    end

    OPT_PYTHON -->|"adds nanobind_add_module"| PYEXT
    OPT_ORT -->|"ON: build_ort.cmake"| LIB
    OPT_ORT -->|"OFF: -DNO_BUILTIN_ORT"| LIB
    EMSCRIPTEN_FLAG -->|"adds interface.cpp to onnxsim_bin"| WASM_IF
    EMSCRIPTEN_FLAG -->|"sets LINK_FLAGS for WASM"| BIN
    OPT_WASM -->|"WITH_NODE_RAW_FS behavior"| BIN

    LIB --> BIN
    LIB --> PYEXT
```

Sources: [CMakeLists.txt:17-89]()

The full table of options:

| CMake Option | Default | Purpose |
|---|---|---|
| `ONNXSIM_PYTHON` | `OFF` | Builds the `onnxsim_cpp2py_export` nanobind Python extension module. |
| `ONNXSIM_BUILTIN_ORT` | `ON` | Downloads and statically links ORT via `cmake/build_ort.cmake`. Turn `OFF` when system ORT is available (Python wheel build). |
| `ONNXSIM_WASM_NODE` | `OFF` | Enables Node.js-specific WASM flags (e.g., `NODERAWFS`) for server-side WASM execution. |

[CMakeLists.txt:17-19]()

---

## Core Library and Executables

The `CMakeLists.txt` defines three build artifacts at all times:

| Target | Source(s) | Output |
|---|---|---|
| `onnxsim` (library) | `onnxsim/onnxsim.cpp` | Static library; core simplification logic |
| `onnxsim_bin` | `onnxsim/bin/onnxsim_bin.cpp`, `onnxsim/bin/onnxsim_option.cpp` | CLI binary (named `onnxsim`) |
| `onnxsim_cpp2py_export` | `onnxsim/cpp2py_export.cc` | Python `.so`/`.pyd` (only when `ONNXSIM_PYTHON=ON`) |

When building for Emscripten, `scripts/convertmodel/interface.cpp` is appended to the `onnxsim_bin` sources, and WASM-specific linker flags are applied.

[CMakeLists.txt:50-89]()

---

## Environment Variables Recognized by `setup.py`

The `cmake_build` command in `setup.py` reads several environment variables to customize the CMake invocation.

| Variable | Effect |
|---|---|
| `CMAKE_ARGS` | Appended verbatim to the CMake configure command. Consumed and deleted to prevent downstream interference. |
| `MAX_JOBS` | Parallelism for the build step (also settable via `-j` flag). |
| `ONNXSIM_RELEASE` | When set, overrides the version to `0.0.0` and clears git version info. |
| `ONNX_OPT_USE_SYSTEM_PROTOBUF` | Passes `-DONNX_OPT_USE_SYSTEM_PROTOBUF=ON` to CMake. |
| `USE_MSVC_STATIC_RUNTIME` | Windows only; passes `-DONNX_USE_MSVC_STATIC_RUNTIME=ON`. |
| `ARCHFLAGS` | macOS only; parsed for `-arch` values to set `CMAKE_OSX_ARCHITECTURES`. |
| `DEBUG` or `COVERAGE` | Switches build type to `Debug` and optionally enables coverage flags. |

[setup.py:33-41](), [setup.py:135-198]()

---

## Stable ABI / py-limited-api

For Python ≥ 3.12, `setup.py` enables the stable ABI (`py_limited_api = 'cp312'`) so that a single wheel binary is compatible with Python 3.12 and later. This is reflected in the `nanobind_add_module` call with the `STABLE_ABI` keyword in `CMakeLists.txt`.

[setup.py:247-255](), [CMakeLists.txt:87]()

---

## MANIFEST.in and sdist Scope

The `MANIFEST.in` controls what is included when building a source distribution (sdist). This is relevant for users who want to build onnxsim from an sdist rather than a git clone.

[MANIFEST.in:1-10]()

| Pattern | Action |
|---|---|
| `recursive-include onnxsim *.h *.hpp *.cc *.cpp` | All C/C++ source and headers in `onnxsim/` |
| `recursive-include cmake *` | All CMake helper scripts |
| `recursive-include third_party/onnx-optimizer *` | Entire submodule source tree |
| `recursive-exclude third_party/onnx-optimizer/*build* *` | Excludes any pre-built directories |
| `include CMakeLists.txt` | Top-level CMake file |
| `include VERSION` | Fallback version file (`0.4.36`) |
| `recursive-exclude third_party *.onnx *.pb *.zip *.so` | Strips binary blobs from the sdist |

---

For the detailed build procedure for each path, see [Native Python Package Build](#6.1) and [WebAssembly Build](#6.2).

---

