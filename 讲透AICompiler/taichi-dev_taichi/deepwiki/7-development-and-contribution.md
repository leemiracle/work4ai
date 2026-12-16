<!-- source: DeepWiki mcp.deepwiki.com · repo taichi-dev/taichi · page 7 Development and Contribution · fetched 2026-11-17 -->

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actionlint.yaml](.github/actionlint.yaml)
- [.github/workflows/build.yaml](.github/workflows/build.yaml)
- [.github/workflows/ghstack_land.yml](.github/workflows/ghstack_land.yml)
- [.github/workflows/initiator.yaml](.github/workflows/initiator.yaml)
- [.github/workflows/perf.yml](.github/workflows/perf.yml)
- [.github/workflows/pull_request.yml](.github/workflows/pull_request.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/scripts/aot-demo.sh](.github/workflows/scripts/aot-demo.sh)
- [.github/workflows/scripts/common-utils.ps1](.github/workflows/scripts/common-utils.ps1)
- [.github/workflows/scripts/common-utils.sh](.github/workflows/scripts/common-utils.sh)
- [.github/workflows/scripts/ghstack-perm-check.py](.github/workflows/scripts/ghstack-perm-check.py)
- [.github/workflows/scripts/ti_build/llvm.py](.github/workflows/scripts/ti_build/llvm.py)
- [.github/workflows/scripts/ti_build/vulkan.py](.github/workflows/scripts/ti_build/vulkan.py)
- [.github/workflows/scripts/unix_test.sh](.github/workflows/scripts/unix_test.sh)
- [.github/workflows/scripts/win_test.ps1](.github/workflows/scripts/win_test.ps1)
- [.github/workflows/testing.yml](.github/workflows/testing.yml)
- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [c_api/tests/c_api_behavior_test.cpp](c_api/tests/c_api_behavior_test.cpp)
- [ci/Dockerfile.tpl](ci/Dockerfile.tpl)
- [ci/assets/dot-android.tgz](ci/assets/dot-android.tgz)
- [ci/fix-ci-image-version](ci/fix-ci-image-version)
- [cmake/TaichiCore.cmake](cmake/TaichiCore.cmake)
- [cpp_examples/rhi_examples/shaders/2_triangle.vert.spv.h](cpp_examples/rhi_examples/shaders/2_triangle.vert.spv.h)
- [misc/make_changelog.py](misc/make_changelog.py)
- [requirements_test.txt](requirements_test.txt)
- [taichi/analysis/gather_dynamically_indexed_pointers.cpp](taichi/analysis/gather_dynamically_indexed_pointers.cpp)
- [taichi/rhi/cuda/cuda_profiler.cpp](taichi/rhi/cuda/cuda_profiler.cpp)
- [taichi/transforms/cache_loop_invariant_global_vars.cpp](taichi/transforms/cache_loop_invariant_global_vars.cpp)
- [taichi/transforms/loop_invariant_detector.h](taichi/transforms/loop_invariant_detector.h)
- [tests/python/conftest.py](tests/python/conftest.py)
- [tests/python/test_cache_loop_invariant.py](tests/python/test_cache_loop_invariant.py)
- [tests/run_tests.py](tests/run_tests.py)

</details>



This page outlines the process and requirements for contributing to the Taichi programming language. It covers setting up a development environment, building from source, running tests, and the overall contribution workflow. For information about specific language features, please refer to [Core Language Features](#2).

## Development Environment Setup

Before contributing to Taichi, you'll need to set up your development environment.

```mermaid
flowchart LR
    git["Clone Repository"] --> submodules["Initialize Submodules"]
    submodules --> deps["Install Dependencies"]
    deps --> buildenv["Setup Build Environment"] 
    buildenv --> build["Build from Source"]
    build --> test["Run Tests"]
```

### Prerequisites

- Git
- Python 3.9 or above
- C++17 compatible compiler (Clang recommended)
- CMake 3.17+
- LLVM 10.0 or newer (for CPU and CUDA backends)
- GPU drivers (optional, for corresponding GPU backends)

### Getting the Source Code

```bash
# Clone the repository
git clone https://github.com/taichi-dev/taichi.git
cd taichi

# Initialize the submodules
git submodule update --init --recursive
```

### Installing Development Dependencies

Taichi uses several Python packages for development:

```bash
# Install development dependencies
pip install -r requirements_test.txt
```

The requirements file includes packages for building, testing, and code quality tools like `pytest`, `pytest-xdist`, `pytest-rerunfailures`, `numpy`, and other dependencies needed for testing.

Sources: [requirements_test.txt:1-19]()

## Building Taichi from Source

Taichi uses CMake as its build system, with Python's `setup.py` as the entry point.

```mermaid
flowchart TB
    subgraph "Build Process"
        setuppy["setup.py"] --> skbuild["scikit-build"]
        skbuild --> cmake["CMakeLists.txt"]
        cmake --> taichicore["TaichiCore.cmake"]
        taichicore --> compiler["C++ Compiler"]
        compiler --> libs["Native Libraries"]
        libs --> wheel["Python Wheel"]
    end
    
    subgraph "Backend Options"
        llvm["TI_WITH_LLVM"]
        cuda["TI_WITH_CUDA"]
        metal["TI_WITH_METAL"]
        opengl["TI_WITH_OPENGL"]
        vulkan["TI_WITH_VULKAN"]
        dx11["TI_WITH_DX11"]
        dx12["TI_WITH_DX12"]
        amdgpu["TI_WITH_AMDGPU"]
    end
    
    taichicore --> llvm & cuda & metal & opengl & vulkan & dx11 & dx12 & amdgpu
```

### Basic Build

```bash
# Build Taichi in development mode
python setup.py develop
```

For CI environments, you can use the build scripts:

```bash
# For Linux/macOS
.github/workflows/scripts/build.py

# For Windows
.github\workflows\scripts\build.py
```

### Build Options

You can customize the build with environment variables:

| Environment Variable | Description | Default |
|----------------------|-------------|---------|
| `PY` | Python version to build for | Current Python version |
| `TAICHI_CMAKE_ARGS` | Additional CMake arguments | - |
| `TI_WITH_LLVM` | Build with LLVM backends | ON |
| `TI_WITH_CUDA` | Build with CUDA backend | ON |
| `TI_WITH_METAL` | Build with Metal backend | ON (macOS only) |
| `TI_WITH_OPENGL` | Build with OpenGL backend | ON |
| `TI_WITH_VULKAN` | Build with Vulkan backend | OFF |
| `TI_WITH_DX11` | Build with DirectX 11 backend | OFF |
| `TI_WITH_DX12` | Build with DirectX 12 backend | OFF |
| `TI_WITH_AMDGPU` | Build with AMDGPU backend | OFF |
| `TI_WITH_C_API` | Build with C API | ON |
| `TI_WITH_BACKTRACE` | Build with backtrace support | OFF |
| `TI_WITH_LTO` | Enable Link Time Optimization | OFF |

Sources: [CMakeLists.txt:1-243](), [cmake/TaichiCore.cmake:1-438](), [.github/workflows/scripts/build.py]()

## Project Structure

```mermaid
flowchart TB
    subgraph "Python Layer"
        pyinterface["Python Interface"]
        examples["Examples"]
        pytests["Python Tests"]
    end
    
    subgraph "C++ Core"
        taichicore["Taichi Core"]
        language["Language Core"]
        ir["IR System"]
        transforms["IR Transforms"]
        analysis["Analysis"]
        codegen["Code Generation"]
    end
    
    subgraph "Backends"
        llvm["LLVM Program Impl"]
        cpu["CPU Codegen"]
        cuda["CUDA Codegen"]
        spirv["SPIRV Codegen"]
        gfx["GFX Program Impl"]
        metal["Metal Program Impl"]
        opengl["OpenGL Program Impl"]
        vulkan["Vulkan Program Impl"]
        dx["DX Program Impl"]
        dx12["DX12 Program Impl"]
        amdgpu["AMDGPU Codegen"]
    end
    
    subgraph "Runtime"
        rhi["RHI (Device API)"]
        compilation["Compilation Manager"]
        aot["AOT System"]
    end
    
    pyinterface --> taichicore
    taichicore --> language
    language --> ir
    ir --> transforms
    ir --> analysis
    transforms --> codegen
    codegen --> llvm & spirv
    llvm --> cpu & cuda & amdgpu & dx12
    spirv --> gfx
    gfx --> metal & opengl & vulkan & dx
    taichicore --> rhi
    taichicore --> compilation
    taichicore --> aot
```

Taichi's codebase is organized into several key components:

- **Python Interface**: Located in `python/taichi/` directory, provides the Python API
- **C++ Core**: Located in `taichi/` directory, implements the compiler and runtime
  - `taichi/ir/`: IR system definitions
  - `taichi/transforms/`: IR transformation passes
  - `taichi/analysis/`: IR analysis passes
  - `taichi/codegen/`: Code generation for different backends
  - `taichi/runtime/`: Runtime implementations
  - `taichi/rhi/`: Rendering Hardware Interface (Device API)
  - `taichi/aot/`: Ahead-of-Time compilation system
- **Backends**: Implementations for different architectures
  - LLVM-based: CPU, CUDA, AMDGPU, DX12
  - SPIRV-based: Vulkan, OpenGL, Metal, DirectX 11
- **Tests**: Python tests in `tests/python/` and C++ tests in `tests/cpp/`
- **Examples**: Example programs in `python/taichi/examples/`

Sources: [taichi/ir/](), [taichi/transforms/](), [taichi/analysis/](), [taichi/codegen/](), [taichi/runtime/](), [taichi/rhi/](), [taichi/aot/]()

## Testing Framework

```mermaid
flowchart TB
    subgraph "Test Types"
        python["Python Tests"]
        cpp["C++ Tests"]
        arch["Architecture-specific Tests"]
        docs["Documentation Tests"]
    end
    
    subgraph "Test Runner"
        runtests["tests/run_tests.py"]
        pytest["pytest"]
        xdist["pytest-xdist"]
        rerun["pytest-rerunfailures"]
    end
    
    subgraph "CI System"
        workflows["GitHub Workflows"]
        testing[".github/workflows/testing.yml"]
        release[".github/workflows/release.yml"]
        perf[".github/workflows/perf.yml"]
    end
    
    python --> runtests
    cpp --> runtests
    arch --> runtests
    docs --> runtests
    runtests --> pytest
    pytest --> xdist
    pytest --> rerun
    pytest --> workflows
    workflows --> testing
    workflows --> release
    workflows --> perf
```

### Running Tests

Taichi uses `pytest` for testing both Python and C++ code. The test runner is `tests/run_tests.py`.

```bash
# Run all Python tests
python tests/run_tests.py

# Run C++ tests
python tests/run_tests.py --cpp

# Run tests on a specific architecture
python tests/run_tests.py -a cuda

# Run tests with specific markers
python tests/run_tests.py -m "not torch"

# Run tests with multiple threads
python tests/run_tests.py -t4

# Run tests with verbose output
python tests/run_tests.py -v

# Rerun failed tests
python tests/run_tests.py -r 3
```

### Writing Tests

- Python tests should be placed in `tests/python/` with a `test_` prefix
- C++ tests should be placed in `tests/cpp/`
- Use the `@test_utils.test()` decorator with appropriate parameters
- Special markers:
  - `run_in_serial`: Tests that need to be run serially
  - `torch`: Tests that require PyTorch
  - `paddle`: Tests that require PaddlePaddle
  - `sm70`: Tests specific to NVIDIA SM70+ architectures

Sources: [tests/run_tests.py:1-287](), [tests/python/conftest.py:1-70](), [.github/workflows/scripts/unix_test.sh:1-130](), [.github/workflows/scripts/win_test.ps1:1-106]()

## CI/CD Pipeline

Taichi uses GitHub Actions for continuous integration and delivery.

```mermaid
flowchart TB
    pr["Pull Request"] --> check_files["Check Modified Files"]
    check_files --> workflows["GitHub Workflows"]
    
    workflows --> staticcheck["Static Analyzer Check"]
    workflows --> gpu_linux["GPU Linux Tests"]
    workflows --> amdgpu_linux["AMDGPU Linux Tests"]
    workflows --> windows["Windows Tests"]
    workflows --> m1["Apple M1 Tests"]
    workflows --> docs["Documentation Tests"]
    workflows --> aot["AOT Compatibility Tests"]
    
    subgraph "Test Matrix"
        cpuarch["CPU Architectures"]
        gpuarch["GPU Architectures (CUDA, Vulkan, OpenGL)"]
        amdgpu["AMDGPU"]
        dx["DirectX 11/12"]
        metal["Metal"]
        pyver["Python Versions (3.9-3.13)"]
        markers["Test Markers (sm70, etc.)"]
    end
    
    gpu_linux & amdgpu_linux & windows & m1 --> cpuarch & gpuarch & amdgpu & dx & metal & pyver & markers
    
    push["Push to master/rc"] --> release["Release Workflow"]
    release --> build_linux["Build Linux Wheels"]
    release --> build_windows["Build Windows Wheels"]
    release --> build_m1["Build M1 Wheels"]
    release --> upload["Upload to PyPI"]
    upload --> create_release["Create GitHub Release"]
```

The CI system automatically:

1. Checks if modified files require CI testing
2. Runs static analysis (clang-tidy) on code changes
3. Builds Taichi on multiple platforms (Linux, Windows, macOS, M1)
4. Tests with different Python versions (3.9-3.13)
5. Tests on different architectures (CPU, CUDA, Vulkan, OpenGL, AMDGPU, Metal, DirectX)
6. Tests AOT compatibility
7. Builds and uploads release packages to PyPI
8. Creates GitHub releases with changelogs

Sources: [.github/workflows/testing.yml:1-938](), [.github/workflows/release.yml:1-380](), [.github/workflows/perf.yml:1-93](), [.github/workflows/build.yaml:1-270]()

## Contribution Workflow

```mermaid
flowchart LR
    fork["Fork Repository"] --> clone["Clone Locally"]
    clone --> branch["Create Branch"]
    branch --> dev["Development"]
    dev --> test["Run Tests"]
    test --> pr["Create PR"]
    pr --> title_check["PR Title Check"]
    title_check --> review["Code Review"]
    review --> ci["CI Tests Pass"]
    ci --> merge["Merge"]
```

### Contribution Guidelines

1. **Fork and Clone**: Fork the Taichi repository and clone it locally
2. **Create a Branch**: Create a feature branch for your changes
3. **Development**:
   - Follow the [coding style guidelines](https://docs.taichi-lang.org/)
   - Write tests for new features
   - Document your code
4. **Testing**: Run relevant tests to verify your changes
5. **Pull Request**:
   - Submit a PR with a clear description of the changes
   - Use proper PR title format (see below)
   - Include test results
   - Reference any related issues
6. **Code Review**: Address feedback from reviewers
7. **Merge**: Once approved and CI passes, your PR will be merged

### PR Title Format

PR titles are checked automatically and should follow this format:

```
[tag1][tag2] Short description of the change
```

Common tags include:

- `[Metal]`: Changes to Metal backend
- `[CUDA]`: Changes to CUDA backend
- `[AMDGPU]`: Changes to AMDGPU backend
- `[lang]`: Language feature changes
- `[ir]`: IR system changes
- `[transform]`: IR transformation changes
- `[ci]`: CI pipeline changes
- `[doc]`: Documentation updates
- `[release]`: Release-related changes

These tags are used to automatically generate changelogs for releases.

Sources: [README.md:140-146](), [misc/make_changelog.py:1-117](), [.github/workflows/pull_request.yml:1-31]()

## Common Development Tasks

### Debugging

- Use `ti.init(debug=True)` to enable debug mode
- Set `TI_LOG_LEVEL=debug` for verbose logging
- Use C++ debuggers (GDB, LLDB, Visual Studio) for backend issues

### Profiling

- Use the `Timer` class for performance measurements
- Profile specific kernels with `ti.profiler.kernel_profiler_enable()`

Sources: [taichi/system/timer.cpp:1-236]()

### Writing Documentation

- Inline documentation uses standard Python docstrings
- External documentation is maintained at [docs.taichi-lang.org](https://docs.taichi-lang.org/)

## Additional Resources

- [Taichi Documentation](https://docs.taichi-lang.org/)
- [GitHub Issues](https://github.com/taichi-dev/taichi/issues)
- [Discord Server](https://discord.gg/f25GRdXRfg)
- [GitHub Discussions](https://github.com/taichi-dev/taichi/discussions)
- [Examples Repository](https://github.com/taichi-dev/taichi/tree/master/python/taichi/examples)

Sources: [README.md:129-186]()

---

