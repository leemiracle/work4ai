<!-- source: DeepWiki mcp.deepwiki.com · repo mlc-ai/mlc-llm · page 9 Build System and CI · fetched 2026-11-19 -->

# Build System and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/documentation.yaml](.github/workflows/documentation.yaml)
- [.github/workflows/update-relax.yaml](.github/workflows/update-relax.yaml)
- [.github/workflows/windows-build.yaml](.github/workflows/windows-build.yaml)
- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [CONTRIBUTORS.md](CONTRIBUTORS.md)
- [android/mlc4j/CMakeLists.txt](android/mlc4j/CMakeLists.txt)
- [android/mlc4j/src/cpp/tvm_runtime.h](android/mlc4j/src/cpp/tvm_runtime.h)
- [ci/bash.sh](ci/bash.sh)
- [ci/build-environment.yaml](ci/build-environment.yaml)
- [ci/jenkinsfile.groovy](ci/jenkinsfile.groovy)
- [ci/task/black.sh](ci/task/black.sh)
- [ci/task/build_clean.sh](ci/task/build_clean.sh)
- [ci/task/build_lib.sh](ci/task/build_lib.sh)
- [ci/task/build_win.bat](ci/task/build_win.bat)
- [ci/task/clang-format.sh](ci/task/clang-format.sh)
- [ci/task/isort.sh](ci/task/isort.sh)
- [ci/task/mypy.sh](ci/task/mypy.sh)
- [ci/task/pylint.sh](ci/task/pylint.sh)
- [ci/task/test_model_compile.sh](ci/task/test_model_compile.sh)
- [ci/task/test_unittest.sh](ci/task/test_unittest.sh)
- [cmake/gen_cmake_config.py](cmake/gen_cmake_config.py)
- [docs/.gitignore](docs/.gitignore)
- [docs/Makefile](docs/Makefile)
- [docs/README.md](docs/README.md)
- [docs/_static/img/mlc-logo-with-text-landscape.svg](docs/_static/img/mlc-logo-with-text-landscape.svg)
- [docs/conf.py](docs/conf.py)
- [docs/make.bat](docs/make.bat)
- [docs/requirements.txt](docs/requirements.txt)
- [ios/MLCSwift/Package.swift](ios/MLCSwift/Package.swift)
- [ios/MLCSwift/Sources/ObjC/LLMEngine.mm](ios/MLCSwift/Sources/ObjC/LLMEngine.mm)
- [pyproject.toml](pyproject.toml)
- [python/requirements.txt](python/requirements.txt)
- [scripts/build_mlc_for_docs.sh](scripts/build_mlc_for_docs.sh)
- [scripts/build_site.sh](scripts/build_site.sh)
- [scripts/gh_deploy_site.sh](scripts/gh_deploy_site.sh)
- [tests/python/integration/test_model_compile.py](tests/python/integration/test_model_compile.py)
- [tests/python/serve/test_radix_tree.py](tests/python/serve/test_radix_tree.py)
- [web/Makefile](web/Makefile)
- [web/emcc/mlc_wasm_runtime.cc](web/emcc/mlc_wasm_runtime.cc)

</details>



This page documents how MLC LLM is built and tested. It covers the CMake build system, third-party submodule dependencies, Python package configuration via `scikit-build-core`, the interactive backend configuration helper, and the Jenkins and GitHub Actions CI pipelines.

For information about how compiled artifacts are consumed at runtime, see [Compilation System](#4). For packaging for mobile platforms, see [Packaging and Distribution](#4.5).

---

## CMake Build System

The root [CMakeLists.txt]() drives all C++ compilation. The minimum required CMake version is 3.18, and the project requires C++17 [CMakeLists.txt:1-46]().

### Build Targets

**Target diagram: CMake libraries and their relationships**

```mermaid
graph TD
    srcs["cpp/*.cc\n+ xgrammar cpp/*.cc"]
    mlc_llm_objs["mlc_llm_objs\n(OBJECT library)"]
    mlc_llm["mlc_llm\n(SHARED)"]
    mlc_llm_static["mlc_llm_static\n(STATIC)"]
    mlc_llm_module["mlc_llm_module\n(SHARED)"]
    mlc_llm_cpp_tests["mlc_llm_cpp_tests\n(EXECUTABLE, optional)"]
    tvm_runtime["tvm_runtime"]
    tvm["tvm"]
    tokenizers_cpp["tokenizers_cpp"]
    gtest["gtest / gtest_main"]

    srcs --> mlc_llm_objs
    mlc_llm_objs --> mlc_llm
    mlc_llm_objs --> mlc_llm_static
    mlc_llm_objs --> mlc_llm_module
    mlc_llm --> tvm_runtime
    mlc_llm --> tokenizers_cpp
    mlc_llm_module --> tvm
    mlc_llm_module --> tokenizers_cpp
    mlc_llm_static --> tvm_runtime
    mlc_llm_static --> tokenizers_cpp
    mlc_llm_cpp_tests --> mlc_llm
    mlc_llm_cpp_tests --> gtest
```

Sources: [CMakeLists.txt:74-147]()

| Target | Type | Purpose |
|---|---|---|
| `mlc_llm_objs` | `OBJECT` | Compiled object files shared across all output targets [CMakeLists.txt:78]() |
| `mlc_llm` | `SHARED` | Main shared library, links `tvm_runtime` [CMakeLists.txt:96-102]() |
| `mlc_llm_static` | `STATIC` | Static library variant; links `tokenizers_cpp`, `sentencepiece-static`, `tvm_runtime` [CMakeLists.txt:97-99]() |
| `mlc_llm_module` | `SHARED` | TVM module variant, links against the full `tvm` target (not just runtime) [CMakeLists.txt:142-143]() |
| `mlc_llm_cpp_tests` | Executable | C++ unit test binary, enabled by `BUILD_CPP_TEST=ON` [CMakeLists.txt:123-134]() |

Sources: [CMakeLists.txt:78-143]()

### CMake Options

| Option | Default | Description |
|---|---|---|
| `MLC_HIDE_PRIVATE_SYMBOLS` | `ON` | Passes `-fvisibility=hidden` on non-MSVC [CMakeLists.txt:26-41]() |
| `MLC_LLM_BUILD_PYTHON_MODULE` | `OFF` | Configures install paths for Python wheel packaging [CMakeLists.txt:27-28]() |
| `BUILD_CPP_TEST` | `OFF` | Builds `mlc_llm_cpp_tests` against GoogleTest [CMakeLists.txt:43]() |
| `MLC_LLM_INSTALL_STATIC_LIB` | *(unset)* | When set, installs only static libraries and Rust-built `libtokenizers_c` [CMakeLists.txt:30-32, 162-173]() |

Sources: [CMakeLists.txt:26-43](), [CMakeLists.txt:162-173]()

### TVM Runtime Minimization

To keep the binary size small, MLC LLM disables unnecessary TVM runtime components by default:

```cmake
set(USE_RPC OFF)
set(USE_MICRO OFF)
set(USE_GRAPH_EXECUTOR OFF)
set(USE_AOT_EXECUTOR OFF)
set(USE_PROFILER OFF)
set(USE_GTEST OFF)
set(USE_LIBBACKTRACE OFF)
BUILD_DUMMY_LIBTVM ON
```

Sources: [CMakeLists.txt:50-58]()

### Compile Definitions

The object library `mlc_llm_objs` is built with the following compile definitions:

| Definition | Value | Effect |
|---|---|---|
| `__STDC_FORMAT_MACROS` | `1` | Enables standard integer format macros [CMakeLists.txt:82]() |
| `XGRAMMAR_ENABLE_LOG_DEBUG` | `0` | Disables XGrammar debug logging [CMakeLists.txt:83]() |
| `MLC_LLM_EXPORTS` | *(defined)* | Marks symbols for export [CMakeLists.txt:86]() |
| `TVM_LOG_DEBUG` | *(defined in Debug)* | Enables verbose TVM logging when `CMAKE_BUILD_TYPE` is `Debug` [CMakeLists.txt:117-121]() |
| `MLC_SINGLE_GPU_ONLY` | *(defined in Android)* | Defined when building for Android [android/mlc4j/CMakeLists.txt:87]() |

Sources: [CMakeLists.txt:82-121](), [android/mlc4j/CMakeLists.txt:87]()

---

## Third-Party Submodules

MLC LLM relies on several submodules located in `3rdparty/`.

| Submodule | Path | Role |
|---|---|---|
| `tvm` | `3rdparty/tvm` | Core compiler and runtime backend [CMakeLists.txt:63]() |
| `tokenizers-cpp` | `3rdparty/tokenizers-cpp` | C++ bindings for HuggingFace tokenizers [CMakeLists.txt:70]() |
| `xgrammar` | `3rdparty/xgrammar` | Structured output generation [CMakeLists.txt:73]() |
| `googletest` | `3rdparty/googletest` | C++ unit testing [CMakeLists.txt:125]() |
| `stb` | `3rdparty/stb` | Image loading for multimodal models [CMakeLists.txt:88]() |

Sources: [CMakeLists.txt:63-125]()

The `TVM_SOURCE_DIR` can be overridden via environment variables or CMake variables; it defaults to `3rdparty/tvm` [CMakeLists.txt:59-66]().

---

## Python Package: `pyproject.toml` and `scikit-build-core`

The Python package is built using `scikit-build-core`, which provides a modern interface between `pip` and CMake.

```toml
[build-system]
requires = ["scikit-build-core>=0.10.0"]
build-backend = "scikit_build_core.build"

[tool.scikit-build]
cmake.source-dir = "."
cmake.build-type = "Release"
cmake.args = ["-DMLC_LLM_BUILD_PYTHON_MODULE=ON"]
wheel.packages = ["python/mlc_llm"]
```

Sources: [pyproject.toml:65-84]()

### Python Runtime Dependencies

Key dependencies include:
- `apache-tvm-ffi`: TVM Foreign Function Interface.
- `flashinfer-python`: High-performance kernels (Linux only).
- `torch`, `transformers`, `safetensors`: For model weight conversion and loading.
- `fastapi`, `uvicorn`: For the REST API server.

Sources: [pyproject.toml:37-55](), [python/requirements.txt:1-17]()

---

## Interactive CMake Configuration: `gen_cmake_config.py`

[cmake/gen_cmake_config.py]() provides an interactive CLI to generate `config.cmake`. It prompts the user for the `TVM_SOURCE_DIR` and various hardware backends.

**Interactive Configuration Flow**

```mermaid
flowchart TD
    start["python cmake/gen_cmake_config.py"]
    tvm_path["Prompt: TVM_SOURCE_DIR\n(default: 3rdparty/tvm)"]
    cuda["Prompt: USE_CUDA"]
    cutlass["Prompt: USE_CUTLASS\n(only if CUDA=ON)"]
    cublas["Prompt: USE_CUBLAS\n(only if CUDA=ON)"]
    rocm["Prompt: USE_ROCM"]
    vulkan["Prompt: USE_VULKAN"]
    metal["Prompt: USE_METAL"]
    opencl["Prompt: USE_OPENCL"]
    thrust["Auto: USE_THRUST=ON\n(if CUDA enabled)"]
    write["Write config.cmake"]

    start --> tvm_path --> cuda --> cutlass --> cublas --> rocm --> vulkan --> metal --> opencl --> thrust --> write
```

Sources: [cmake/gen_cmake_config.py:1-60]()

---

## CI Pipeline

MLC LLM uses **Jenkins** as the primary CI engine, with **GitHub Actions** for documentation and Windows builds.

### Infrastructure: Docker Runner (`ci/bash.sh`)

Jenkins tasks run inside specialized Docker containers managed by [ci/bash.sh](). It handles environment variable passthrough and GPU device mapping [ci/bash.sh:1-103]().

**Docker images used in CI:**
- `mlcaidev/ci-cpu`: General linting and CPU tasks [ci/jenkinsfile.groovy:20]().
- `mlcaidev/package-cu128`: CUDA 12.8 packaging [ci/jenkinsfile.groovy:25]().
- `mlcaidev/package-rocm61`: ROCm 6.1 packaging [ci/jenkinsfile.groovy:26]().

### Jenkins Pipeline Stages

**CI Pipeline Overview**

```mermaid
flowchart TD
    subgraph "Stage: Lint"
        isort["isort.sh"]
        black["black.sh"]
        mypy["mypy.sh"]
        pylint["pylint.sh"]
        clang["clang-format.sh"]
    end
    subgraph "Stage: Build"
        build_cuda["CUDA Build\n(build_lib.sh)"]
        build_metal["Metal Build\n(build_lib.sh)"]
        build_vulkan["Vulkan Build\n(build_lib.sh)"]
    end
    subgraph "Stage: Test"
        ut_cuda["CUDA Unittest\n(test_unittest.sh)"]
        mc_cuda["CUDA Compile Test\n(test_model_compile.sh)"]
        mc_android["Android Compile Test\n(test_model_compile.sh)"]
    end

    isort & black & mypy & pylint & clang --> build_cuda & build_metal & build_vulkan
    build_cuda --> ut_cuda & mc_cuda
    build_vulkan --> mc_android
```

Sources: [ci/jenkinsfile.groovy:64-272]()

#### Stage: Build (`build_lib.sh`)

The script `ci/task/build_lib.sh` prepares the environment, writes `config.cmake` for the target GPU, and builds the Python wheel.

- **CUDA**: Sets `USE_CUDA`, `USE_CUBLAS`, and `USE_NCCL` [ci/task/build_lib.sh:33-35]().
- **ROCm**: Sets `USE_ROCM` and `USE_RCCL` [ci/task/build_lib.sh:26-27]().
- **Metal**: Sets `USE_METAL` [ci/task/build_lib.sh:38]().

On Linux, `auditwheel repair` is used to bundle dependencies into the wheel, excluding system libraries like `libcuda` or `libvulkan` [ci/task/build_lib.sh:45-60]().

#### Stage: Model Compilation (`test_model_compile.sh`)

This stage validates that the engine can compile models for various targets. It installs the nightly wheels and runs `tests/python/integration/test_model_compile.py` [ci/task/test_model_compile.sh:8-42]().

### GitHub Actions

- **Windows Build**: Uses `ci/task/build_win.bat` on `windows-latest` [.github/workflows/windows-build.yaml]().
- **Documentation**: Generates and deploys the site using `scripts/build_site.sh` [.github/workflows/documentation.yaml]().

---

## Build Flow Summary

**End-to-end build flow**

```mermaid
flowchart LR
    subgraph "Developer / CI"
        config["config.cmake\n(via gen_cmake_config.py\nor build_lib.sh)"]
        pip["pip wheel / pip install"]
    end
    subgraph "scikit-build-core (pyproject.toml)"
        skbuild["scikit_build_core.build\nMLC_LLM_BUILD_PYTHON_MODULE=ON"]
    end
    subgraph "CMake (CMakeLists.txt)"
        tvm_subdir["add_subdirectory(3rdparty/tvm)"]
        tok_subdir["add_subdirectory(3rdparty/tokenizers-cpp)"]
        objs["mlc_llm_objs\n(cpp/*.cc + xgrammar/*.cc)"]
        mlc_llm_so["mlc_llm.so"]
    end
    subgraph "Output"
        wheel[".whl\n(mlc_llm package\n+ shared libs)"]
    end

    config --> pip
    pip --> skbuild --> tvm_subdir & tok_subdir & objs
    objs --> mlc_llm_so
    mlc_llm_so --> wheel
```

Sources: [pyproject.toml:65-86](), [CMakeLists.txt:67-217](), [ci/task/build_lib.sh:53-65]()

---

