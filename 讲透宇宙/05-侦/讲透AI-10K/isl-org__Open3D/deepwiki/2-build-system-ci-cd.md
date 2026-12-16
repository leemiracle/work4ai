<!-- source: DeepWiki mcp.deepwiki.com · repo isl-org/Open3D · page 2 Build System & CI/CD · fetched 2026-11-19 -->

# Build System & CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/documentation.yml](.github/workflows/documentation.yml)
- [.github/workflows/macos.yml](.github/workflows/macos.yml)
- [.github/workflows/style.yml](.github/workflows/style.yml)
- [.github/workflows/ubuntu-cuda.yml](.github/workflows/ubuntu-cuda.yml)
- [.github/workflows/ubuntu-openblas.yml](.github/workflows/ubuntu-openblas.yml)
- [.github/workflows/ubuntu-sycl.yml](.github/workflows/ubuntu-sycl.yml)
- [.github/workflows/ubuntu-wheel.yml](.github/workflows/ubuntu-wheel.yml)
- [.github/workflows/ubuntu.yml](.github/workflows/ubuntu.yml)
- [.github/workflows/vtk_packages.yml](.github/workflows/vtk_packages.yml)
- [.github/workflows/webrtc.yml](.github/workflows/webrtc.yml)
- [.github/workflows/windows.yml](.github/workflows/windows.yml)
- [3rdparty/find_dependencies.cmake](3rdparty/find_dependencies.cmake)
- [CMakeLists.txt](CMakeLists.txt)
- [cpp/pybind/CMakeLists.txt](cpp/pybind/CMakeLists.txt)
- [docker/Dockerfile.ci](docker/Dockerfile.ci)
- [docker/Dockerfile.wheel](docker/Dockerfile.wheel)
- [docker/docker_build.sh](docker/docker_build.sh)
- [docker/docker_test.sh](docker/docker_test.sh)
- [util/ci_utils.sh](util/ci_utils.sh)

</details>



## Purpose and Scope

This page documents Open3D's build infrastructure, continuous integration workflows, and distribution pipeline. It covers:

- **CMake build system**: Configuration, options, and compilation orchestration
- **CI/CD workflows**: Automated building, testing, and packaging across platforms
- **Docker integration**: Reproducible build environments
- **Third-party dependency management**: External library integration
- **Python package building**: Wheel generation and multi-backend distribution

For Python package initialization and device selection, see [Package Initialization & Device Selection](#7.1). For C++ library linking and installation, see [CMake Configuration](#2.1).

---

## Build System Architecture

### Root CMake Configuration

The root [CMakeLists.txt:1-605]() orchestrates the entire build process. It defines build options, configures compilers, detects platforms, and coordinates all subsystems.

**Key Build Options:**

| Option | Default | Description |
|--------|---------|-------------|
| `BUILD_SHARED_LIBS` | OFF | Build shared libraries instead of static |
| `BUILD_PYTHON_MODULE` | ON | Build Python bindings |
| `BUILD_CUDA_MODULE` | OFF | Enable CUDA support |
| `BUILD_SYCL_MODULE` | OFF | Enable SYCL (Intel oneAPI) support |
| `BUILD_ISPC_MODULE` | ON* | Enable ISPC acceleration (*except ARM) |
| `BUILD_GUI` | ON | Build GUI components with Filament |
| `BUILD_WEBRTC` | ON* | Build WebRTC visualizer (*platform-dependent) |
| `BUILD_TENSORFLOW_OPS` | OFF | Build TensorFlow operations |
| `BUILD_PYTORCH_OPS` | OFF | Build PyTorch operations |
| `DEVELOPER_BUILD` | ON | Include git commit hash in version |

Platform detection occurs at [CMakeLists.txt:10-32](), setting flags like `LINUX_AARCH64` and `APPLE_AARCH64` that influence subsequent configuration decisions.

**Version Management:**

Version information is parsed from [cpp/open3d/version.txt]() at [CMakeLists.txt:249-271](), with the format:
```
OPEN3D_VERSION = MAJOR.MINOR.PATCH[+commit_hash]
```

When `DEVELOPER_BUILD=ON`, the git commit hash is appended to enable development tracking.

**Compiler Configuration:**

[CMakeLists.txt:397-452]() handles CUDA compiler setup, including:
- MSVC compatibility workarounds for CUDA 11.7-12.4 with MSVC ≥1940
- Architecture selection: native detection or common architectures for release
- Minimum CUDA version: 11.5+ required

Sources: [CMakeLists.txt:1-605]()

### CMake Build Flow

```mermaid
graph TB
    Start["CMakeLists.txt"]
    
    Start --> VersionParse["Parse version.txt<br/>Set OPEN3D_VERSION"]
    Start --> Options["Process build options<br/>BUILD_CUDA_MODULE<br/>BUILD_PYTHON_MODULE<br/>etc."]
    Start --> Platform["Platform detection<br/>LINUX_AARCH64<br/>APPLE_AARCH64<br/>CMAKE_OSX_DEPLOYMENT_TARGET"]
    
    VersionParse --> DevBuild{"DEVELOPER_BUILD?"}
    DevBuild -->|ON| GitHash["Append git commit hash"]
    DevBuild -->|OFF| ReleaseVer["Release version only"]
    
    Options --> CUDA{"BUILD_CUDA_MODULE?"}
    CUDA -->|ON| CUDASetup["Enable CUDA language<br/>Set CMAKE_CUDA_ARCHITECTURES<br/>Find CUDAToolkit"]
    
    Options --> ISPC{"BUILD_ISPC_MODULE?"}
    ISPC -->|ON| ISPCSetup["Fetch ISPC compiler<br/>Set instruction sets<br/>Enable ISPC language"]
    
    Platform --> FindDeps["3rdparty/find_dependencies.cmake"]
    FindDeps --> DepResolve["Resolve dependencies:<br/>Eigen, Filament, Embree<br/>pybind11, GLFW, GLEW<br/>etc."]
    
    DepResolve --> BuildCore["Build cpp/open3d library"]
    BuildCore --> BuildPython{"BUILD_PYTHON_MODULE?"}
    BuildPython -->|ON| Pybind["Build cpp/pybind module"]
    
    BuildCore --> Examples["Build examples"]
    
    Pybind --> PythonPackage["Python package target<br/>make python-package<br/>make pip-package"]
    
    BuildCore --> Install["Install targets<br/>Headers, libraries<br/>CMake config files"]
    
    style Start fill:#e1f5ff
    style FindDeps fill:#ffe1e1
    style BuildCore fill:#fff4e1
    style Pybind fill:#e1ffe1
```

Sources: [CMakeLists.txt:1-605]()

---

## Third-party Dependency Management

### Dependency Resolution System

The [3rdparty/find_dependencies.cmake:1-1700]() file implements a sophisticated dependency management system with multiple resolution strategies:

**Resolution Functions:**

1. **`open3d_build_3rdparty_library()`** [3rdparty/find_dependencies.cmake:74-159]()
   - Builds dependencies from source in `3rdparty/` directory
   - Creates CMake targets with proper include paths and visibility
   - Options: `PUBLIC`, `HEADER`, `INCLUDE_ALL`, `VISIBLE`

2. **`open3d_find_package_3rdparty_library()`** [3rdparty/find_dependencies.cmake:276-344]()
   - Uses `find_package()` for system-installed dependencies
   - Fallback when `USE_SYSTEM_*=ON` options are set
   - Creates interface targets wrapping system libraries

3. **`open3d_import_3rdparty_library()`** [3rdparty/find_dependencies.cmake:400-482]()
   - Imports pre-built libraries from ExternalProject builds
   - Handles library installation and renaming (e.g., `libOpen3D_${name}.a`)
   - Symbol hiding via `-Wl,--exclude-libs` on Linux or `-load_hidden` on macOS

**ExternalProject Arguments:**

[3rdparty/find_dependencies.cmake:163-193]() defines common CMake arguments for external projects:
- Compiler settings propagated from parent
- Release-only builds for dependencies (ignored by multi-config generators)
- Position-independent code enforced
- Symbol visibility control

**Dependency Categories:**

The system tracks dependencies in separate lists [3rdparty/find_dependencies.cmake:16-35]():

| List | Description |
|------|-------------|
| `Open3D_3RDPARTY_PUBLIC_TARGETS_FROM_CUSTOM` | Built from source, part of public API |
| `Open3D_3RDPARTY_PUBLIC_TARGETS_FROM_SYSTEM` | System-installed, part of public API |
| `Open3D_3RDPARTY_HEADER_TARGETS_FROM_CUSTOM` | Headers public, library linked privately |
| `Open3D_3RDPARTY_PRIVATE_TARGETS_FROM_CUSTOM` | Internal use only |
| `Open3D_3RDPARTY_EXTERNAL_MODULES` | Modules required by `find_package()` in config |

Sources: [3rdparty/find_dependencies.cmake:1-1700]()

### Key Dependencies

```mermaid
graph TB
    subgraph "Required Dependencies"
        Threads["Threads<br/>(pthreads)"]
        Eigen["Eigen3<br/>(Linear algebra)"]
    end
    
    subgraph "Rendering Stack"
        Filament["Filament<br/>(Rendering engine)"]
        GLFW["GLFW<br/>(Window creation)"]
        GLEW["GLEW<br/>(OpenGL loader)"]
        GUI{"BUILD_GUI?"}
        GUI -->|ON| Filament
        GUI -->|ON| GLFW
        GUI -->|ON| GLEW
    end
    
    subgraph "Acceleration"
        CUDA{"BUILD_CUDA_MODULE?"}
        CUDA -->|ON| CUDAToolkit["CUDAToolkit<br/>(CUDA runtime)"]
        CUDA -->|ON| Cutlass["Cutlass<br/>(CUDA templates)"]
        CUDA -->|ON| CUB["CUB<br/>(CUDA utilities)"]
        
        ISPC{"BUILD_ISPC_MODULE?"}
        ISPC -->|ON| ISPCCompiler["ISPC Compiler<br/>(CPU SIMD)"]
        
        SYCL{"BUILD_SYCL_MODULE?"}
        SYCL -->|ON| IntelLLVM["Intel oneAPI<br/>(SYCL compiler)"]
    end
    
    subgraph "Algorithms"
        NanoFlann["NanoFlann<br/>(KNN search)"]
        Embree["Embree<br/>(Ray tracing)"]
        Assimp["Assimp<br/>(Mesh import)"]
    end
    
    subgraph "I/O & Utilities"
        JPEG["libjpeg-turbo"]
        PNG["libpng"]
        jsoncpp["jsoncpp"]
        liblzf["liblzf<br/>(Compression)"]
    end
    
    subgraph "ML Frameworks"
        MLOPS{"BUILD_*_OPS?"}
        MLOPS -->|TensorFlow| TF["TensorFlow"]
        MLOPS -->|PyTorch| Torch["PyTorch"]
    end
    
    subgraph "Python Bindings"
        pybind11["pybind11"]
        BUILD_PYTHON{"BUILD_PYTHON_MODULE?"}
        BUILD_PYTHON -->|ON| pybind11
    end
    
    style Threads fill:#e1f5ff
    style Eigen fill:#e1f5ff
    style Filament fill:#ffe1e1
    style CUDAToolkit fill:#fff4e1
```

Sources: [3rdparty/find_dependencies.cmake:492-1700]()

### System vs Custom Dependencies

Each dependency has a `USE_SYSTEM_*` option [CMakeLists.txt:86-143]() that controls resolution:

```cmake
if(USE_SYSTEM_EIGEN3)
    open3d_find_package_3rdparty_library(3rdparty_eigen3
        PUBLIC
        PACKAGE Eigen3
        TARGETS Eigen3::Eigen
    )
else()
    include(${Open3D_3RDPARTY_DIR}/eigen/eigen.cmake)
    open3d_import_3rdparty_library(3rdparty_eigen3
        PUBLIC
        INCLUDE_DIRS ${EIGEN_INCLUDE_DIRS}
        DEPENDS ext_eigen
    )
endif()
```

Platform-specific defaults [CMakeLists.txt:86-135]():
- ARM64: `USE_BLAS=ON` (required), `BUILD_FILAMENT_FROM_SOURCE=ON`
- macOS: `USE_SYSTEM_CURL=ON`, `PREFER_OSX_HOMEBREW=ON`

Sources: [3rdparty/find_dependencies.cmake:588-631](), [CMakeLists.txt:86-143]()

---

## CI/CD Pipeline Architecture

### Workflow Overview

Open3D uses GitHub Actions for CI/CD across multiple platforms and configurations. Workflows are defined in `.github/workflows/`:

**Primary Workflows:**

| Workflow | Trigger | Purpose |
|----------|---------|---------|
| `ubuntu.yml` | PR, main push | CPU builds (static/shared, with/without ML) |
| `ubuntu-wheel.yml` | PR, main push | CUDA Python wheels for Ubuntu |
| `ubuntu-cuda.yml` | PR, main push | CUDA builds on GCE GPU VMs |
| `ubuntu-sycl.yml` | PR, main push | Intel oneAPI SYCL builds |
| `ubuntu-openblas.yml` | PR, main push | OpenBLAS wheels (AMD64/ARM64) |
| `windows.yml` | PR, main push | Windows builds (static/shared, CUDA/CPU) |
| `macos.yml` | PR, main push | macOS ARM64 builds and wheels |
| `documentation.yml` | PR, main push | Sphinx documentation and Jupyter notebooks |
| `style.yml` | PR, main push | Code style enforcement (clang-format, yapf) |

All workflows use `concurrency` groups [e.g., windows.yml:25-27]() to cancel outdated runs when new commits are pushed.

### Workflow Trigger and Matrix Pattern

```mermaid
graph TB
    Trigger["GitHub Event<br/>push to main<br/>pull_request<br/>workflow_dispatch"]
    
    Trigger --> Matrix["Matrix Strategy<br/>Multiple configurations"]
    
    Matrix --> Build1["Build Job 1<br/>e.g., Ubuntu static"]
    Matrix --> Build2["Build Job 2<br/>e.g., Ubuntu shared+ML"]
    Matrix --> Build3["Build Job 3<br/>e.g., Python 3.10"]
    Matrix --> Build4["Build Job 4<br/>e.g., Python 3.11"]
    
    Build1 --> Test1["Test Job 1<br/>C++ unit tests<br/>Python tests"]
    Build2 --> Test2["Test Job 2<br/>C++ unit tests<br/>Python tests"]
    Build3 --> TestWheel1["Test Wheel 1<br/>Install & import<br/>Run pytest"]
    Build4 --> TestWheel2["Test Wheel 2<br/>Install & import<br/>Run pytest"]
    
    Test1 --> Artifact1["Upload Artifacts<br/>Packages, logs"]
    Test2 --> Artifact2["Upload Artifacts<br/>Packages, logs"]
    TestWheel1 --> Artifact3["Upload Artifacts<br/>Wheels"]
    TestWheel2 --> Artifact4["Upload Artifacts<br/>Wheels"]
    
    Artifact1 --> MainCheck{"On main branch?"}
    Artifact2 --> MainCheck
    Artifact3 --> MainCheck
    Artifact4 --> MainCheck
    
    MainCheck -->|Yes| Release["Upload to<br/>main-devel release"]
    MainCheck -->|No| Skip["Skip upload"]
    
    style Trigger fill:#e1f5ff
    style Matrix fill:#ffe1e1
    style MainCheck fill:#fff4e1
    style Release fill:#e1ffe1
```

Sources: [.github/workflows/windows.yml:1-438](), [.github/workflows/ubuntu.yml:1-90](), [.github/workflows/macos.yml:1-277]()

### Build Matrix Examples

**Windows Matrix** [.github/workflows/windows.yml:42-56]():
```yaml
matrix:
  BUILD_SHARED_LIBS: [ON, OFF]
  STATIC_RUNTIME: [ON, OFF]
  BUILD_CUDA_MODULE: [ON, OFF]
  CONFIG: [Release, Debug]
  exclude:
    - BUILD_SHARED_LIBS: ON
      STATIC_RUNTIME: ON
    - BUILD_CUDA_MODULE: ON
      CONFIG: Debug  # Known issue
```

**Python Version Matrix** (conditional on branch):
```yaml
matrix:
  python_version: ['3.10', '3.11', '3.12', '3.13', '3.14']
  is_main:
    - ${{ github.ref == 'refs/heads/main' }}
  exclude:
    - is_main: false
      python_version: '3.10'  # Only test latest on PRs
```

This pattern appears in [windows.yml:262-273](), [macos.yml:129-140](), [ubuntu-wheel.yml:36-47]().

### Environment Variables and Secrets

**Common Environment Variables:**

| Variable | Source | Purpose |
|----------|--------|---------|
| `DEVELOPER_BUILD` | Workflow input/default | Controls version string format |
| `BUILD_CUDA_MODULE` | Matrix/env | Enable CUDA compilation |
| `NPROC` | Static/computed | Parallel build job count |
| `PIP_VER` | Static | Pin pip version for reproducibility |
| `CUDA_VERSION` | Static | CUDA toolkit version to install |
| `CMAKE_BUILD_TYPE` | Static | Build configuration (Release/Debug) |

**GCE GPU CI Secrets** [ubuntu-cuda.yml:22-25]():
- `GCE_GPU_CI_SA`: Service account for GCE authentication
- `GCE_PROJECT`: GCP project ID
- `GCE_SA_KEY_GPU_CI`: Service account key JSON

GPU-accelerated tests run on Google Compute Engine VMs with Tesla T4 GPUs, created dynamically [ubuntu-cuda.yml:89-128]().

Sources: [.github/workflows/windows.yml:29-36](), [.github/workflows/ubuntu-cuda.yml:20-44]()

---

## Docker-based Build System

### Docker Image Variants

Open3D uses multiple Dockerfiles for different purposes:

| Dockerfile | Base Image | Purpose |
|------------|------------|---------|
| `Dockerfile.ci` | `nvidia/cuda:*` or `ubuntu:*` | CI builds and tests |
| `Dockerfile.wheel` | `nvidia/cuda:12.6.3-cudnn` | CUDA Python wheels |
| `Dockerfile.openblas` | `ubuntu:22.04` or `arm64v8/ubuntu:22.04` | CPU-only wheels (AMD64/ARM64) |
| `Dockerfile.docs` | `ubuntu:22.04` | Documentation generation |

All images use `SHELL ["/bin/bash", "-c"]` for bash-specific features.

### docker_build.sh Options

[docker/docker_build.sh:21-76]() provides a flat list of build configurations:

**Example configurations:**
```bash
# CPU-only Ubuntu builds
./docker_build.sh cpu-static              # Static libraries, no ML
./docker_build.sh cpu-shared-ml           # Shared libraries with TensorFlow/PyTorch

# CUDA builds (for CI)
./docker_build.sh 2-jammy                 # CUDA, Ubuntu 22.04, basic
./docker_build.sh 3-ml-shared-jammy       # CUDA + ML ops, shared libs

# Python wheels
./docker_build.sh cuda_wheel_py312_dev    # CUDA wheel, Python 3.12, dev mode
./docker_build.sh openblas-arm64-py312    # OpenBLAS wheel, ARM64, Python 3.12
```

### Docker Build Flow

```mermaid
graph TB
    Script["docker_build.sh OPTION"]
    
    Script --> ParseOption["Parse option string<br/>Extract: platform, python_version,<br/>developer_build, ml_ops"]
    
    ParseOption --> SetEnv["Set environment variables:<br/>DOCKER_TAG<br/>BASE_IMAGE<br/>BUILD_CUDA_MODULE<br/>PYTHON_VERSION<br/>etc."]
    
    SetEnv --> DockerBuild["docker build with args:<br/>--build-arg BASE_IMAGE<br/>--build-arg DEVELOPER_BUILD<br/>--build-arg CMAKE_VERSION<br/>etc."]
    
    DockerBuild --> Dockerfile{"Which Dockerfile?"}
    
    Dockerfile -->|Wheel| WheelSteps["Dockerfile.wheel:<br/>1. Install pyenv + Python<br/>2. Install CMake<br/>3. Download ccache from GCS<br/>4. Clone Open3D-ML<br/>5. Install system deps<br/>6. Install Python deps<br/>7. Build pip wheel"]
    
    Dockerfile -->|CI| CISteps["Dockerfile.ci:<br/>1. Install pyenv + Python<br/>2. Install CMake<br/>3. Download ccache from GCS<br/>4. Clone Open3D-ML<br/>5. Install system deps<br/>6. Install Python deps<br/>7. Build library + tests<br/>8. Install pip package<br/>9. Package artifacts"]
    
    Dockerfile -->|OpenBLAS| OpenBLASSteps["Dockerfile.openblas:<br/>1. Install Miniconda<br/>2. Create conda env<br/>3. Install CMake<br/>4. Install build deps<br/>5. Build pip wheel"]
    
    WheelSteps --> CopyArtifacts["docker run to copy artifacts:<br/>- *.whl files<br/>- ccache archive"]
    CISteps --> CopyArtifacts
    OpenBLASSteps --> CopyArtifacts
    
    CopyArtifacts --> HostArtifacts["Artifacts on host filesystem"]
    
    style Script fill:#e1f5ff
    style DockerBuild fill:#ffe1e1
    style CopyArtifacts fill:#fff4e1
```

Sources: [docker/docker_build.sh:1-415](), [docker/Dockerfile.ci:1-231](), [docker/Dockerfile.wheel:1-151]()

### ccache Management

To accelerate rebuilds, Docker images download and upload ccache archives to Google Cloud Storage [docker/Dockerfile.ci:117-135]():

```dockerfile
# Download ccache
RUN ccache --version \
 && CCACHE_DIR=$(ccache -p | grep cache_dir | grep -oE "[^ ]+$") \
 && cd $(dirname ${CCACHE_DIR}) \
 && wget -q https://storage.googleapis.com/open3d-ci-cache/${CCACHE_TAR_NAME}.tar.xz \
 && tar -xf ${CCACHE_TAR_NAME}.tar.xz \
 && ccache -M 4G \
 && ccache -s
```

After build, ccache is compressed and uploaded [docker/Dockerfile.ci:220-225]():
```dockerfile
RUN CCACHE_DIR=$(ccache -p | grep cache_dir | grep -oE "[^ ]+$") \
 && cd $(dirname ${CCACHE_DIR}) \
 && tar -caf /${CCACHE_TAR_NAME}.tar.xz $(basename ${CCACHE_DIR})
```

Uploads to GCS occur in CI workflows [ubuntu-wheel.yml:118-121](), [ubuntu-cuda.yml:176-182]().

Sources: [docker/Dockerfile.ci:117-135](), [docker/Dockerfile.ci:220-225]()

### docker_test.sh

[docker/docker_test.sh:1-254]() runs tests inside Docker containers:

**Test sequence** [docker/docker_test.sh:101-247]():
1. C++ unit tests: `./bin/tests --gtest_shuffle`
2. Python unit tests: `pytest python/test`
3. Command-line tool tests: `open3d -h`, etc.
4. Linking test: Build example against installed Open3D
5. Uninstall test: `make uninstall` and verify cleanup

GPU tests require `--gpus all` flag [docker/docker_test.sh:119-122]():
```bash
docker_run="docker run --cpus ${NPROC}"
if [ "${BUILD_CUDA_MODULE}" == "ON" ]; then
    docker_run="${docker_run} --gpus all"
fi
```

Sources: [docker/docker_test.sh:1-254]()

---

## Python Package Building

### Build Targets and Process

Python packaging is orchestrated by [cpp/pybind/CMakeLists.txt:1-278]().

**Key Targets:**

| Target | Command | Output |
|--------|---------|--------|
| `pybind` | (automatic) | `pybind.so`/`pybind.pyd` compiled module |
| `python-package` | `make python-package` | Staged package in `lib/python_package/` |
| `pip-package` | `make pip-package` | Wheel in `lib/python_package/pip_package/` |
| `install-pip-package` | `make install-pip-package` | Installed to current Python env |

**Build Flow:**

```mermaid
graph TB
    PyBind["pybind target<br/>pybind11_add_module(pybind)"]
    
    PyBind --> CompileModule["Compile C++ bindings:<br/>open3d_pybind.cpp<br/>geometry/*.cpp<br/>io/*.cpp<br/>visualization/*.cpp<br/>etc."]
    
    CompileModule --> OutputDir["Output to:<br/>lib/Python/cpu/pybind.so<br/>or lib/Python/cuda/pybind.so"]
    
    OutputDir --> BuildConfig["Generate _build_config.py<br/>from _build_config.py.in"]
    
    BuildConfig --> MLOps{"ML Ops enabled?"}
    
    MLOps -->|TensorFlow| TFOps["Generate TF ops.py<br/>from ops.py.in<br/>Target: open3d_tf_ops"]
    MLOps -->|PyTorch| TorchOps["Generate PyTorch ops.py<br/>and return_types.py<br/>Target: open3d_torch_ops"]
    MLOps -->|None| SkipML["Skip ML ops"]
    
    TFOps --> PythonPackage["python-package target<br/>Copy files to lib/python_package/"]
    TorchOps --> PythonPackage
    SkipML --> PythonPackage
    
    PythonPackage --> CopySteps["Copy steps:<br/>1. Pure Python code from python/<br/>2. Compiled pybind module<br/>3. Generated _build_config.py<br/>4. ML ops if enabled<br/>5. GUI resources if enabled<br/>6. Extra libraries (TBB, libc++)"]
    
    CopySteps --> PipPackage["pip-package target<br/>python setup.py bdist_wheel"]
    
    PipPackage --> Wheel["Output:<br/>open3d-X.Y.Z-cpXY-platform.whl"]
    
    style PyBind fill:#e1f5ff
    style PythonPackage fill:#ffe1e1
    style Wheel fill:#e1ffe1
```

Sources: [cpp/pybind/CMakeLists.txt:1-278]()

### Multi-backend Wheel Generation

When `BUILD_CUDA_MODULE=ON`, the CI generates two wheels [util/ci_utils.sh:183-233]():

1. **CPU wheel** (`open3d_cpu-*.whl`):
   - Built first with `BUILD_CUDA_MODULE=OFF`
   - Smaller size, works everywhere
   - Moved aside temporarily

2. **Full wheel** (`open3d-*.whl`):
   - Rebuild with `BUILD_CUDA_MODULE=ON`
   - Replaces compiled files from CPU build
   - Includes CUDA kernels and libraries
   - CPU wheel restored to package directory

Build script excerpt [util/ci_utils.sh:204-227]():
```bash
cmake -DBUILD_CUDA_MODULE=OFF "${cmakeOptions[@]}" ..
make pip-package
mv lib/python_package/pip_package/open3d*.whl .  # save CPU wheel

if [ "$BUILD_CUDA_MODULE" == ON ]; then
    # Remove CPU compiled files
    rm -r bin lib/Release/*.a lib/_build_config.py cpp lib/ml
    
    cmake -DBUILD_CUDA_MODULE=ON -DBUILD_COMMON_CUDA_ARCHS=ON "${cmakeOptions[@]}" ..
    make pip-package
    
    mv open3d*.whl lib/python_package/pip_package/  # restore CPU wheel
fi
```

Sources: [util/ci_utils.sh:139-234]()

### Generated Python Files

**_build_config.py** [cpp/pybind/_build_config.py.in]():
```python
BUILD_CUDA_MODULE = "@BUILD_CUDA_MODULE@"
CUDA_VERSION = "@CUDAToolkit_VERSION@"
BUILD_PYTORCH_OPS = "@BUILD_PYTORCH_OPS@"
Pytorch_VERSION = "@Pytorch_VERSION@"
BUILD_TENSORFLOW_OPS = "@BUILD_TENSORFLOW_OPS@"
Tensorflow_VERSION = "@Tensorflow_VERSION@"
BUILD_GUI = "@BUILD_GUI@"
# ... etc.
```

Generated at configure time [cpp/pybind/CMakeLists.txt:211-216]() and used by Python code for runtime feature detection.

**ML ops wrappers**:
- TensorFlow: [cpp/pybind/CMakeLists.txt:154-161]() generates `ops.py` from template
- PyTorch: [cpp/pybind/CMakeLists.txt:169-175]() generates `ops.py` and `return_types.py`

Sources: [cpp/pybind/CMakeLists.txt:152-183](), [cpp/pybind/CMakeLists.txt:211-216]()

### Wheel Testing

[util/ci_utils.sh:236-283]() defines `test_wheel()` function used across CI:

```bash
test_wheel() {
    wheel_path="$1"
    python -m venv open3d_test.venv
    source open3d_test.venv/bin/activate
    
    python -m pip install "$wheel_path"
    python -c "import open3d; print('Installed:', open3d)"
    python -c "import open3d; print('CUDA available: ', open3d.core.cuda.is_available())"
    
    # Test ML ops if built
    if python -c "import sys, open3d; sys.exit(not open3d._build_config['BUILD_PYTORCH_OPS'])"; then
        python -m pip install -r "$OPEN3D_ML_ROOT/requirements-torch.txt"
        python -c "import open3d.ml.torch; print('PyTorch Ops loaded:', open3d.ml.torch._loaded)"
    fi
    # ... similar for TensorFlow
    
    deactivate
}
```

Used in workflows like [ubuntu-wheel.yml:169-179](), [macos.yml:266-276](), [windows.yml:401-423]().

Sources: [util/ci_utils.sh:236-283]()

---

## Platform-specific Build Configurations

### Windows Builds

[.github/workflows/windows.yml:1-438]() handles Windows compilation with Visual Studio 2022.

**CUDA Installation** [windows.yml:62-93]():
- Downloads CUDA network installer from NVIDIA
- Installs specific packages: `nvcc`, `visual_studio_integration`, `cublas`, etc.
- Sets `CUDA_PATH` environment variables

**MSVC Configuration:**
- Multi-config generator: `Visual Studio 17 2022 -A x64`
- Runtime library: `MultiThreaded$<$<CONFIG:Debug>:Debug>[DLL]` [CMakeLists.txt:514-517]()
- Large object support: `/bigobj /Ob2` for MSVC [CMakeLists.txt:500-511]()

**PyTorch Compatibility Issue** [windows.yml:56]():
```yaml
BUILD_PYTORCH_OPS: ${{ ( matrix.BUILD_CUDA_MODULE == 'ON' || matrix.CONFIG == 'Debug' ) && 'OFF' || 'ON' }}
```
PyTorch ops disabled in Debug mode and with CUDA due to DLL initialization errors.

Sources: [.github/workflows/windows.yml:1-438](), [CMakeLists.txt:489-518]()

### macOS Builds

[.github/workflows/macos.yml:1-277]() uses `macos-14` (Apple Silicon ARM64).

**Platform-specific Settings:**
- Deployment target: macOS 11.0 for ARM64, 10.15 for x86_64 [CMakeLists.txt:19-32]()
- `BUILD_FILAMENT_FROM_SOURCE=ON` for ARM64 [util/ci_utils.sh:145-150]()
- `USE_BLAS=ON` (OpenBLAS instead of MKL) [CMakeLists.txt:86-90]()

**ccache Strategy** [macos.yml:47-59]():
```yaml
- name: Setup cache
  uses: actions/cache@v4
  with:
    path: ~/.ccache
    key: ${{ runner.os }}-${{ runner.arch }}-ccache-${{ github.sha }}
    restore-keys: |
      ${{ runner.os }}-${{ runner.arch }}-ccache
```

**ML Framework Limitations** [macos.yml:143-146]():
- TensorFlow only supports Python 3.9-3.12 on macOS-14 ARM64
- PyTorch only supports Python 3.9-3.13 (3.14 requires PyTorch ≥2.9)
- Both disabled on macOS-13 x86_64

Sources: [.github/workflows/macos.yml:1-277](), [CMakeLists.txt:19-32]()

### Ubuntu CUDA Builds

[.github/workflows/ubuntu-cuda.yml:1-191]() runs GPU tests on GCE VMs.

**VM Provisioning** [ubuntu-cuda.yml:89-128]():
- Machine type: `n1-standard-8` (GCE requirement for GPU)
- GPU: 2x `nvidia-tesla-t4`
- Maintenance policy: `TERMINATE` (required for GPU VMs)
- Boot disk: 128GB SSD
- Image family: `ubuntu-os-docker-gpu-2004-lts`
- Tries multiple zones until successful: `us-west1-a`, `us-central1-a`, `europe-west2-b`, etc.

**Auto-cleanup Script** [ubuntu-cuda.yml:120]():
VM includes `metadata-from-file=startup-script=./util/gcloud_auto_clean.sh` to automatically delete itself after a timeout, preventing runaway costs.

**Docker Run on GCE** [ubuntu-cuda.yml:170-174]():
```bash
gcloud compute ssh "${INSTANCE_NAME}" \
  --zone="${GCE_ZONE}" \
  --command="sudo Open3D/docker/docker_test.sh ${CI_CONFIG}"
```

Sources: [.github/workflows/ubuntu-cuda.yml:1-191]()

### Ubuntu SYCL Builds

[.github/workflows/ubuntu-sycl.yml:1-93]() uses Intel oneAPI for SYCL support.

**Compiler Requirements** [CMakeLists.txt:288-301]():
```cmake
if (BUILD_SYCL_MODULE AND NOT CMAKE_CXX_COMPILER_ID MATCHES "IntelLLVM")
    message(FATAL_ERROR "BUILD_SYCL_MODULE requires IntelLLVM (DPC++) compiler")
endif()
if (BUILD_SYCL_MODULE AND (NOT UNIX OR APPLE))
    message(FATAL_ERROR "Open3D SYCL support is only available on Linux")
endif()
if(BUILD_SYCL_MODULE AND NOT GLIBCXX_USE_CXX11_ABI)
    message(FATAL_ERROR "BUILD_SYCL_MODULE=ON requires GLIBCXX_USE_CXX11_ABI=ON")
endif()
```

**Incompatibilities** [CMakeLists.txt:73-75]():
- `BUILD_ISPC_MODULE` forced OFF
- `BUILD_CUDA_MODULE` forced OFF
- Cannot be enabled simultaneously

Docker build sets compiler [docker/Dockerfile.ci:180-188]():
```dockerfile
if [ "${BUILD_SYCL_MODULE}" = "ON" ]; then
    export CMAKE_CXX_COMPILER=icpx
    export CMAKE_C_COMPILER=icx
    export BUILD_ISPC_MODULE=OFF
else
    export CMAKE_CXX_COMPILER=g++
    export CMAKE_C_COMPILER=gcc
    export BUILD_ISPC_MODULE=ON
fi
```

Sources: [.github/workflows/ubuntu-sycl.yml:1-93](), [CMakeLists.txt:288-301](), [docker/Dockerfile.ci:180-188]()

---

## Release and Artifact Management

### Artifact Upload Strategy

All workflows use `actions/upload-artifact@v4` to preserve build outputs:

**Artifact Types:**

| Artifact | Pattern | Workflow |
|----------|---------|----------|
| Development packages | `open3d-devel-*.tar.xz` | ubuntu.yml, ubuntu-cuda.yml |
| Python wheels | `open3d-*.whl`, `open3d_cpu-*.whl` | *-wheel.yml, windows.yml, macos.yml |
| Viewer application | `open3d-*-app-*.zip`, `*.deb` | windows.yml, ubuntu.yml, macos.yml |
| Documentation | `open3d-*-docs.tar.gz` | documentation.yml |
| ccache archives | `*-ccache.tar.xz` | (internal, uploaded to GCS) |

**Conditional Upload** pattern [windows.yml:167-173]():
```yaml
- name: Upload Package
  if: ${{ matrix.BUILD_SHARED_LIBS == 'ON' && matrix.BUILD_CUDA_MODULE == 'OFF' }}
  uses: actions/upload-artifact@v4
  with:
    name: ${{ env.DEVEL_PKG_NAME }}
    path: ${{ env.BUILD_DIR }}/package/${{ env.DEVEL_PKG_NAME }}
```

Sources: Multiple workflow files

### Devel Release Updates

On pushes to `main` branch, artifacts are uploaded to the `main-devel` GitHub release [ubuntu.yml:79-89]():

```yaml
- name: Update devel release
  if: ${{ github.ref == 'refs/heads/main' }}
  env:
    GH_TOKEN: ${{ github.token }}
  run: |
    gh release upload main-devel open3d-devel-*.tar.xz --clobber
    gh release view main-devel
```

The `--clobber` flag replaces existing files with the same name, ensuring the latest builds are always available at a stable URL.

**Release Upload Pattern:**
1. Check if on main branch: `if: ${{ github.ref == 'refs/heads/main' }}`
2. Upload artifacts: `gh release upload main-devel $ARTIFACT --clobber`
3. Verify upload: `gh release view main-devel`

This pattern appears in all major workflows: [ubuntu.yml:79-89](), [windows.yml:175-181](), [macos.yml:103-109](), [ubuntu-wheel.yml:98-105](), etc.

Sources: [.github/workflows/ubuntu.yml:79-89](), [.github/workflows/windows.yml:175-181]()

### Package Versioning

Package names include version information [Open3DPackaging.cmake]():

**Format:**
```
open3d-{version}-{platform}-{arch}[-{variant}].{ext}

Examples:
- open3d-0.18.0+abc1234-devel-linux-x86_64.tar.xz
- open3d-0.18.0-cp312-cp312-win_amd64.whl
- open3d_cpu-0.18.0-cp312-cp312-manylinux_2_27_x86_64.whl
```

Version extraction [windows.yml:206]():
```powershell
$Env:OPEN3D_VERSION_FULL = (Select-String -Path "C:/Open3D/build/CMakeCache.txt" -Pattern "OPEN3D_VERSION_FULL").Line.Split('=')[1]
```

Sources: [.github/workflows/windows.yml:201-210]()

### ccache Upload to GCS

After successful main branch builds, ccache archives are uploaded to Google Cloud Storage [ubuntu-wheel.yml:118-121]():

```bash
if [[ "$GITHUB_REF" == "refs/heads/main" ]]; then
    gsutil cp ${GITHUB_WORKSPACE}/${CCACHE_TAR_NAME}.tar.xz gs://open3d-ci-cache/
fi
```

Bucket: `gs://open3d-ci-cache/`

File naming convention [docker/docker_build.sh:179]():
- `open3d-ubuntu-2204-cuda-ci-ccache.tar.xz`
- `open3d-ci-2-jammy.tar.xz`
- `open3d-ci-3-ml-shared-jammy.tar.xz`

Downloaded at the start of Docker builds [docker/Dockerfile.ci:131](), providing ~2x speedup for incremental builds.

Sources: [.github/workflows/ubuntu-wheel.yml:118-121](), [docker/Dockerfile.ci:117-135]()

---

## Style Enforcement

[.github/workflows/style.yml:1-64]() enforces code formatting standards.

**Tools:**
- **C++/CUDA**: clang-format
- **Python**: yapf
- **Jupyter notebooks**: nbformat

**Behavior:**

| Event | Action |
|-------|--------|
| Pull Request (from main repo) | Apply formatting and auto-commit |
| Pull Request (from fork) | Check only, fail if changes needed |
| Push to main | Check only, fail if not formatted |

Implementation [style.yml:34-63]():
```yaml
- name: Apply style formatting
  if: github.event_name == 'pull_request'
  run: python util/check_style.py --apply

- name: Commit and push changes
  if: github.event_name == 'pull_request' && 
      github.event.pull_request.head.repo.full_name == github.repository
  run: |
    git config --global user.name 'github-actions[bot]'
    git add -u
    if ! git diff --staged --quiet; then
      git commit -m "Apply automatic code formatting"
      git push
    fi

- name: Check for formatting changes from fork
  if: github.event_name == 'pull_request' && 
      github.event.pull_request.head.repo.full_name != github.repository
  run: |
    if ! git diff --staged --quiet; then
      echo "::error::This PR requires formatting changes but is from a fork."
      exit 1
    fi
```

**Manual Usage:**
```bash
make check-style        # Check only (requires Python in venv)
make apply-style        # Apply fixes
make check-cpp-style    # C++ only, works outside venv
make apply-cpp-style    # Apply C++ fixes
```

Sources: [.github/workflows/style.yml:1-64](), [CMakeLists.txt:569-602]()

---

## Build Utilities and Scripts

### ci_utils.sh Functions

[util/ci_utils.sh:1-455]() provides reusable shell functions for CI and local builds.

**Key Functions:**

| Function | Purpose | Lines |
|----------|---------|-------|
| `install_python_dependencies()` | Install Python packages, handle CUDA/ML variants | [40-99]() |
| `build_all()` | Configure and build Open3D C++ library | [101-137]() |
| `build_pip_package()` | Build Python wheels (CPU + CUDA) | [139-234]() |
| `test_wheel()` | Install wheel in venv and verify import | [236-283]() |
| `run_python_tests()` | Run pytest with appropriate filters | [286-299]() |
| `run_cpp_unit_tests()` | Run Google Test C++ suite | [302-308]() |
| `test_cpp_example()` | Build and run example against installed Open3D | [312-337]() |
| `install_docs_dependencies()` | Install Sphinx, Doxygen, and doc tooling | [340-374]() |
| `build_docs()` | Build documentation with two passes | [377-442]() |
| `maximize_ubuntu_github_actions_build_space()` | Free up disk space on GitHub runners | [444-454]() |

**Python Dependency Management** [ci_utils.sh:40-99]():

Handles CUDA vs CPU variants:
```bash
if [[ "with-cuda" =~ ^($options)$ ]]; then
    TF_ARCH_NAME=tensorflow
    CUDA_VER=$(nvcc --version | grep "release " | cut -c33-37 | sed 's|[^0-9]||g')
    TORCH_GLNX="torch==${TORCH_VER}+cu${CUDA_VER}"
else
    TF_ARCH_NAME=tensorflow-cpu
    TORCH_GLNX="torch==${TORCH_VER}+cpu"
fi
```

Sources: [util/ci_utils.sh:1-455]()

### Specialized Build Workflows

**Documentation Build** [.github/workflows/documentation.yml:1-67]():

Two-pass build strategy [util/ci_utils.sh:377-442]():
1. **Headless pass**: `ENABLE_HEADLESS_RENDERING=ON`, `BUILD_GUI=OFF`
   - Executes Jupyter notebooks with OSMesa
2. **GUI pass**: `ENABLE_HEADLESS_RENDERING=OFF`, `BUILD_GUI=ON`
   - Generates API docs for visualization modules
   - Runs Sphinx and Doxygen

**WebRTC Build** [.github/workflows/webrtc.yml:1-176]():

Builds WebRTC library from Chromium source for gui module:
- Checks out specific WebRTC commit (default: April 2021)
- Uses `depot_tools` for dependency management
- Generates CMake-compatible packages
- Separate builds for Unix (Ubuntu, macOS) and Windows

**VTK Packages** [.github/workflows/vtk_packages.yml:1-117]():

Builds VTK wheels for optional VTK integration:
- Linux, Windows (dllrt and staticrt), macOS
- Used when `USE_SYSTEM_VTK=OFF` and `BUILD_VTK_FROM_SOURCE=ON`

Sources: [.github/workflows/documentation.yml:1-67](), [.github/workflows/webrtc.yml:1-176](), [.github/workflows/vtk_packages.yml:1-117]()

---

## Summary

Open3D's build system integrates:

1. **CMake** for cross-platform C++ compilation with extensive customization via build options
2. **GitHub Actions** workflows providing CI/CD across Windows, macOS, and Ubuntu with matrix builds
3. **Docker** for reproducible builds with multiple image variants and ccache acceleration
4. **Third-party dependency management** with flexible resolution (system vs custom) and symbol hiding
5. **Python packaging** with multi-backend wheels (CPU/CUDA) and comprehensive testing
6. **Release automation** uploading artifacts to GitHub releases and GCS for public distribution

The system supports diverse configurations: static/shared libraries, CPU/CUDA/SYCL backends, ML framework integration, and multiple Python versions, while maintaining build reproducibility through Docker and dependency pinning.

Sources: [CMakeLists.txt:1-605](), [3rdparty/find_dependencies.cmake:1-1700](), [util/ci_utils.sh:1-455](), [docker/docker_build.sh:1-415](), [.github/workflows/*]()

---

