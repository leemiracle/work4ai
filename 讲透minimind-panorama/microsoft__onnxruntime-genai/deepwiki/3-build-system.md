<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/onnxruntime-genai · page 3 Build System · fetched 2026-11-26 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [build.bat](build.bat)
- [build.py](build.py)
- [build.sh](build.sh)
- [cmake/global_variables.cmake](cmake/global_variables.cmake)
- [cmake/options.cmake](cmake/options.cmake)
- [src/python/CMakeLists.txt](src/python/CMakeLists.txt)
- [src/python/__init__.py.in](src/python/__init__.py.in)
- [src/python/py/_dll_directory.py](src/python/py/_dll_directory.py)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/python/builder/test_build_metadata.py](test/python/builder/test_build_metadata.py)

</details>



The ONNX Runtime GenAI build system manages the compilation, testing, and packaging of the library across multiple platforms and configurations. This page documents the architecture of the build system, available build options, and how to use it to build the project from source.

## Build System Architecture

The build system consists of three primary components:

1.  **CMake Configuration**: Core build files that define targets, dependencies, and hardware-specific compilation flags [CMakeLists.txt:1-13](), [cmake/options.cmake:1-26]().
2.  **Python Build Driver**: A command-line interface (`build.py`) that orchestrates the update, build, and test phases [build.py:39-51]().
3.  **CI/CD Integration**: Workflows for multi-platform builds, packaging, and compliance (e.g., BinSkim, PoliCheck).

### Component Diagram: Build Driver to CMake Entity Mapping

This diagram illustrates how the `build.py` command-line arguments map to internal CMake targets and configuration logic.

```mermaid
flowchart TD
    subgraph "Natural Language Space (CLI)"
        arg_cuda["--use_cuda"]
        arg_dml["--use_dml"]
        arg_trt["--use_trt_rtx"]
        arg_py["--skip_wheel (default: OFF)"]
        arg_cs["--build_csharp"]
        arg_java["--build_java"]
    end

    subgraph "Code Entity Space (CMake)"
        opt_cuda["USE_CUDA (options.cmake)"]
        opt_dml["USE_DML (options.cmake)"]
        opt_trt["USE_TRT_RTX (options.cmake)"]
        tgt_genai["onnxruntime-genai (Shared Lib)"]
        tgt_py["python (pybind11_add_module)"]
        tgt_tests["unit_tests (Executable)"]
        tgt_wheel["PyPackageBuild (Custom Target)"]
    end

    arg_cuda --> opt_cuda
    arg_dml --> opt_dml
    arg_trt --> opt_trt
    
    opt_cuda --> tgt_genai
    opt_dml --> tgt_genai
    
    arg_py --> tgt_py
    tgt_py --> tgt_wheel
    arg_cs --> tgt_genai
    arg_java --> tgt_genai
    
    tgt_genai --> tgt_tests
```

Sources: [build.py:125-152](), [cmake/options.cmake:1-26](), [CMakeLists.txt:158-168](), [src/python/CMakeLists.txt:8-17](), [test/CMakeLists.txt:8-21]()

## Build Options

The build system provides a variety of options to customize hardware acceleration and language bindings. These are primarily defined in `cmake/options.cmake` [cmake/options.cmake:1-26]().

### Hardware Acceleration Options

| Option | Description | File Reference |
| :--- | :--- | :--- |
| `USE_CUDA` | Build with NVIDIA CUDA support | [cmake/options.cmake:4]() |
| `USE_TRT_RTX` | Build with TensorRT-RTX support | [cmake/options.cmake:5]() |
| `USE_DML` | Build with DirectML support (Windows) | [cmake/options.cmake:6]() |
| `USE_WINML` | Build with WinML support | [cmake/options.cmake:7]() |
| `USE_WEBGPU` | Build with WebGPU support | [CMakeLists.txt:83-86]() |

### Security and Compliance
On Windows, the build system enforces several security standards via MSVC compiler and linker flags to pass BinSkim checks, including:
*   **Stack Protection**: `/GS` [CMakeLists.txt:32-34]()
*   **Control Flow Guard**: `/guard:cf` [CMakeLists.txt:36-39]()
*   **Spectre Mitigations**: `/Qspectre` [CMakeLists.txt:32-34]()
*   **CET Shadow Stack**: `/CETCOMPAT` [CMakeLists.txt:32-34]()

Sources: [CMakeLists.txt:32-34]()

## Building from Source

The primary tool for building is `build.py` (or the `build.sh`/`build.bat` wrappers) [build.sh:7-7](), [build.bat:8-8]().

### Build Phases
The driver supports three distinct phases [build.py:39-51]():
1.  **Update (`--update`)**: Runs CMake to generate build files and resolve dependencies [build.py:75]().
2.  **Build (`--build`)**: Compiles the C++ core and enabled bindings [build.py:76]().
3.  **Test (`--test`)**: Runs unit tests [build.py:77]().

For detailed platform-specific instructions, hardware flags, and cross-compilation (Android, iOS), see [Building from Source](#3.1).

## Python Wheel Construction

The Python API is built as a `pybind11` module named `onnxruntime_genai` [src/python/CMakeLists.txt:110]() [src/python/CMakeLists.txt:119](). The build system dynamically determines the package name based on the hardware provider (e.g., `onnxruntime-genai-cuda`) and manages dependencies on the corresponding `onnxruntime` flavor [src/python/CMakeLists.txt:143-153](). The `_dll_directory.py` module handles loading ONNX Runtime and CUDA DLLs on Windows and Linux to ensure dependencies are met at runtime [src/python/py/_dll_directory.py:23-88]().

### Wheel Packaging Flow

```mermaid
graph LR
    subgraph "Compilation"
        cpp_lib["onnxruntime-genai.so/dll"]
        py_ext["onnxruntime_genai.pyd/so"]
    end

    subgraph "Packaging (setup.py)"
        wheel_dir["WHEEL_FILES_DIR"]
        audit["auditwheel (Linux only)"]
    end

    cpp_lib --> wheel_dir
    py_ext --> wheel_dir
    wheel_dir --> audit
    audit --> final_whl["Final .whl"]
```

Sources: [src/python/CMakeLists.txt:26-56](), [src/python/CMakeLists.txt:82-107](), [src/python/CMakeLists.txt:130-155]()

## CI/CD and Release Pipeline

The project utilizes multi-platform CI/CD workflows to ensure code quality and automate releases.
*   **GitHub Actions**: Used for Linux, Windows, macOS, Android, and iOS builds.
*   **Azure DevOps**: Handles NuGet and PyPI publishing, including code signing (ESRP).

For details on the automation infrastructure, see [CI/CD and Release Pipeline](#3.2).

## Testing System

The C++ unit tests are defined in the `test/` directory and compiled into a `unit_tests` executable [test/CMakeLists.txt:8-13]().
*   **CUDA Tests**: Specifically enabled if `USE_CUDA` is set, including kernel-level tests [test/CMakeLists.txt:5-6]().
*   **Model Tests**: Tests can be filtered or enabled for specific models like Phi-2 or Qwen-2.5 [cmake/options.cmake:19-20]() [cmake/options.cmake:20-21]().

Sources: [test/CMakeLists.txt:1-70](), [cmake/options.cmake:18-21]()

---

