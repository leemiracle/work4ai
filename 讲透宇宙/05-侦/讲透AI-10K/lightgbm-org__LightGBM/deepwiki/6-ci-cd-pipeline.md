<!-- source: DeepWiki mcp.deepwiki.com · repo lightgbm-org/LightGBM · page 6 CI/CD Pipeline · fetched 2026-11-19 -->

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ci/setup.sh](.ci/setup.sh)
- [.ci/test.sh](.ci/test.sh)
- [.github/workflows/cuda.yml](.github/workflows/cuda.yml)
- [.github/workflows/optional_checks.yml](.github/workflows/optional_checks.yml)
- [.github/workflows/python_package.yml](.github/workflows/python_package.yml)
- [.github/workflows/r_configure.yml](.github/workflows/r_configure.yml)
- [.github/workflows/r_package.yml](.github/workflows/r_package.yml)
- [.github/workflows/r_valgrind.yml](.github/workflows/r_valgrind.yml)
- [.github/workflows/static_analysis.yml](.github/workflows/static_analysis.yml)

</details>



## Purpose and Scope

The CI/CD Pipeline system automates testing, building, and artifact generation for LightGBM across multiple platforms, compilers, and configurations. This page documents the continuous integration infrastructure, test orchestration scripts, and workflow definitions.

For information about the build system itself (CMake configuration, build scripts), see [Build System](#5). For language-specific package structures, see [Python Package](#3) and [R Package](#4).

**Sources:** [.ci/test.sh:1-302](), [.github/workflows/python_package.yml:1-488](), [.github/workflows/r_package.yml:1-365]()

## Architecture Overview

The CI/CD system consists of three layers: CI platforms (GitHub Actions, AppVeyor), orchestration scripts, and build/test targets.

```mermaid
graph TB
    subgraph "CI Platforms"
        GHA["GitHub Actions<br/>Linux/macOS"]
        AppVeyor["AppVeyor<br/>Windows"]
    end
    
    subgraph "Orchestration Scripts"
        setup["setup.sh<br/>Environment & Dependencies"]
        test["test.sh<br/>Task Router & Build Orchestrator"]
        testWindows["test-windows.ps1<br/>Windows Task Router"]
    end
    
    subgraph "Build Scripts"
        buildPython["build-python.sh<br/>Python Package Builder"]
        buildR["build_r.R<br/>R Package Builder"]
        CMake["CMake<br/>C++ Core Build"]
    end
    
    subgraph "Test Suites"
        pytestSuite["pytest<br/>Python Tests"]
        rCmdCheck["R CMD check<br/>R Tests"]
        cppTests["testlightgbm<br/>C++ Unit Tests"]
        sanitizers["Sanitizers<br/>ASAN/UBSAN/Valgrind"]
    end
    
    subgraph "Artifacts"
        wheels["Python Wheels<br/>.whl files"]
        rPkg["R Packages<br/>.tar.gz"]
        libs["Shared Libraries<br/>.so/.dll/.dylib"]
        nuget["NuGet Package<br/>.nupkg"]
    end
    
    GHA --> setup
    AppVeyor --> setup
    setup --> test
    setup --> testWindows
    
    test --> buildPython
    test --> buildR
    test --> CMake
    testWindows --> buildPython
    testWindows --> CMake
    
    buildPython --> pytestSuite
    buildR --> rCmdCheck
    CMake --> cppTests
    CMake --> sanitizers
    
    pytestSuite --> wheels
    rCmdCheck --> rPkg
    CMake --> libs
    libs --> nuget
```

**Sources:** [.ci/test.sh:1-302](), [.ci/setup.sh:1-163](), [.github/workflows/python_package.yml:1-488]()

## CI Script System

### setup.sh - Environment Preparation

The `setup.sh` script installs compilers, dependencies, and CMake on CI runners before tests execute.

**Key Responsibilities:**
- Installs CMake 3.30.0 on Linux [.ci/setup.sh:45-51]()
- Configures Xcode version on macOS [.ci/setup.sh:15-21]()
- Installs compilers: gcc-14, clang, clang-17 [.ci/setup.sh:22-84]()
- Installs task-specific dependencies (MPI, OpenCL, CUDA support) [.ci/setup.sh:94-145]()
- Sets up Miniforge conda environment [.ci/setup.sh:149-162]()

**Environment Variables:**
| Variable | Purpose | Example Values |
|----------|---------|----------------|
| `OS_NAME` | Operating system | `linux`, `macos` |
| `COMPILER` | Compiler toolchain | `gcc`, `clang`, `clang-17` |
| `TASK` | Test task to run | `regular`, `gpu`, `cuda`, `mpi`, `r-package` |
| `IN_UBUNTU_BASE_CONTAINER` | Running in bare Ubuntu container | `true`, `false` |
| `SETUP_CONDA` | Whether to install conda | `true`, `false` |

**Sources:** [.ci/setup.sh:1-163]()

### test.sh - Task Orchestration

The `test.sh` script is the central orchestrator that routes execution to different build and test configurations based on the `TASK` environment variable.

```mermaid
graph TB
    testsh["test.sh<br/>Entry Point"]
    
    subgraph "Task Routing Logic"
        taskCheck{{"TASK value"}}
    end
    
    subgraph "Task Handlers"
        rpackage["r-package task<br/>Delegates to test-r-package.sh"]
        swig["swig task<br/>BUILD_SWIG=ON"]
        cppTests["cpp-tests task<br/>BUILD_CPP_TEST=ON"]
        ifelse["if-else task<br/>C++ Prediction Code Gen"]
        sdist["sdist task<br/>Source Distribution"]
        bdist["bdist task<br/>Binary Wheel"]
        gpu["gpu task<br/>USE_GPU=ON"]
        cuda["cuda task<br/>USE_CUDA=ON"]
        mpi["mpi task<br/>USE_MPI=ON"]
        regular["regular task<br/>Standard Build + Examples"]
    end
    
    subgraph "Build Methods"
        pip["METHOD=pip<br/>pip install with cmake.define"]
        wheel["METHOD=wheel<br/>build-python.sh bdist_wheel"]
        source["METHOD=source<br/>cmake + install --precompile"]
        withSanitizers["METHOD=with-sanitizers<br/>ASAN/UBSAN/Valgrind"]
    end
    
    testsh --> taskCheck
    taskCheck -->|"r-package"| rpackage
    taskCheck -->|"swig"| swig
    taskCheck -->|"cpp-tests"| cppTests
    taskCheck -->|"if-else"| ifelse
    taskCheck -->|"sdist"| sdist
    taskCheck -->|"bdist"| bdist
    taskCheck -->|"gpu"| gpu
    taskCheck -->|"cuda"| cuda
    taskCheck -->|"mpi"| mpi
    taskCheck -->|"regular"| regular
    
    gpu --> pip
    gpu --> wheel
    gpu --> source
    cuda --> pip
    cuda --> wheel
    cuda --> source
    mpi --> pip
    mpi --> wheel
    mpi --> source
    cppTests --> withSanitizers
```

**Task Implementations:**

**`r-package`** [.ci/test.sh:48-50]()
- Delegates to `test-r-package.sh`
- Exits immediately after R package tests complete

**`swig`** [.ci/test.sh:55-67]()
- Builds Java wrapper with `-DUSE_SWIG=ON`
- Checks dynamic dependencies with `objdump` on Linux/gcc
- Produces `lightgbmlib.jar` artifact

**`cpp-tests`** [.ci/test.sh:69-84]()
- Compiles C++ unit tests with `-DBUILD_CPP_TEST=ON -DUSE_DEBUG=ON`
- Optionally enables sanitizers: `-DUSE_SANITIZER=ON -DENABLED_SANITIZERS=$SANITIZERS`
- Executes `./testlightgbm` binary

**`if-else`** [.ci/test.sh:90-102]()
- Converts GBDT model to C++ if-else prediction code
- Tests that generated code produces identical predictions
- Uses `convert_model_language=cpp` parameter

**`sdist`** [.ci/test.sh:126-134]()
- Creates source distribution: `build-python.sh sdist`
- Validates distribution with `check-python-dists.sh`
- Installs from tarball: `pip install "./dist/lightgbm-${LGB_VER}.tar.gz"`
- Runs pytest on installed package

**`bdist`** [.ci/test.sh:135-182]()
- Creates binary wheel: `build-python.sh bdist_wheel`
- On Linux: repairs wheel with `auditwheel` to set manylinux tags [.ci/test.sh:146-175]()
- Excludes `libgomp.so` from vendoring to prevent OpenMP conflicts [.ci/test.sh:153-154]()
- Sets `LIGHTGBM_TEST_DUAL_CPU_GPU=1` on Linux to test both CPU and GPU modes [.ci/test.sh:177]()

**`gpu`** [.ci/test.sh:184-205]()
- Modifies config.h to set `device_type = "gpu"` [.ci/test.sh:185-186]()
- Supports three methods: `pip`, `wheel`, `source`
- `pip`: installs from sdist with `--config-settings=cmake.define.USE_GPU=ON`
- `wheel`: builds wheel with `--gpu` flag
- `source`: builds with `cmake -DUSE_GPU=ON`

**`cuda`** [.ci/test.sh:206-230]()
- Modifies config.h to set `device_type = "cuda"` [.ci/test.sh:207-208]()
- Sets `gpu_use_dp = true` for exact CI test results [.ci/test.sh:210-211]()
- Supports same three methods as `gpu` with `USE_CUDA` instead

**`mpi`** [.ci/test.sh:231-250]()
- Builds with MPI support for distributed training
- Supports three methods: `pip`, `wheel`, `source`

**`regular`** [.ci/test.sh:260-301]()
- Standard CPU build with all features
- Runs all Python examples in `examples/python-guide/` [.ci/test.sh:283]()
- Executes Jupyter notebooks [.ci/test.sh:286]()
- Tests that package imports work without optional dependencies [.ci/test.sh:289-300]()

**Environment Variables:**

| Variable | Purpose | Set By |
|----------|---------|--------|
| `BUILD_DIRECTORY` | Repository root path | GitHub Actions |
| `BUILD_ARTIFACTSTAGINGDIRECTORY` | Artifact output directory | GitHub Actions |
| `TASK` | Task identifier | Workflow matrix |
| `METHOD` | Build method for gpu/cuda/mpi | Workflow matrix |
| `COMPILER` | Compiler name | Workflow matrix |
| `OS_NAME` | Platform name | Workflow/script |
| `PYTHON_VERSION` | Python version | Workflow matrix |
| `PRODUCES_ARTIFACTS` | Whether to copy artifacts | Workflow matrix |
| `SANITIZERS` | Which sanitizers to enable | Workflow matrix |
| `CONDA_ENV` | Conda environment name | Script [.ci/test.sh:6]() |
| `MACOSX_DEPLOYMENT_TARGET` | macOS minimum version | Script [.ci/test.sh:43-46]() |

**Sources:** [.ci/test.sh:1-302]()

## GitHub Actions Workflows

### Python Package Workflow

The `python_package.yml` workflow tests Python package builds across platforms, compilers, and Python versions.

**Workflow Structure:**

```mermaid
graph TB
    subgraph "Jobs"
        aarch64["test-linux-aarch64<br/>ARM64 wheel build"]
        test["test<br/>Main test matrix"]
        nuget["create-nuget<br/>NuGet package"]
        latest["test-latest-versions<br/>Latest dependencies"]
        oldest["test-old-versions<br/>Oldest dependencies"]
        success["all-python-package-jobs-successful<br/>Status aggregator"]
    end
    
    subgraph "Test Matrix Dimensions"
        os["OS: ubuntu/macos/windows"]
        task["Task: regular/sdist/bdist/gpu/cuda/mpi"]
        compiler["Compiler: gcc/clang/clang-17/MSVC"]
        python["Python: 3.9-3.13"]
        method["Method: pip/wheel/source"]
    end
    
    aarch64 --> success
    test --> success
    test --> nuget
    latest --> success
    oldest --> success
```

**Key Test Configurations:**

| OS | Task | Compiler | Python | Container | Purpose |
|----|------|----------|--------|-----------|---------|
| ubuntu22.04 | regular | clang-17 | 3.13 | ubuntu:22.04 | Standard CPU build |
| ubuntu22.04 | sdist | clang-17 | 3.13 | ubuntu:22.04 | Source distribution |
| ubuntu22.04-with-gpu | bdist | clang-17 | 3.11 | cuda:12.9.1 | GPU wheel on real GPU |
| ubuntu22.04-with-gpu | gpu | clang-17 | 3.12 | cuda:12.9.1 | GPU source build |
| manylinux_2_28 | gpu | gcc | 3.13 | manylinux image | GPU build (CPU-only test) |
| manylinux_2_28 | mpi | gcc | 3.10 | manylinux image | MPI source build |
| ubuntu22.04 | mpi | clang-17 | 3.13/3.12/3.10 | ubuntu:22.04 | MPI all methods |
| macos-15-intel | mpi | gcc | 3.12/3.13/3.10 | none | MPI all methods |
| macos-15-intel | bdist | clang | 3.13 | none | macOS AMD64 wheel |
| macos-14 | bdist | clang | 3.11 | none | macOS ARM64 wheel |
| windows-2022 | bdist | MSVC | 3.13 | none | Windows wheel |
| windows-2022 | regular | MSVC | 3.11 | none | Windows CLI + lib |

**Artifact Production:**

The workflow produces artifacts when `produces-artifacts: 'true'` [.github/workflows/python_package.yml:218-277]():

- **macOS wheels:** `lightgbm-{ver}-py3-none-macosx_{arch}.whl`
- **Linux wheels:** `lightgbm-{ver}-py3-none-manylinux_2_27_x86_64.whl` (AMD64) [.ci/test.sh:174]()
- **Linux wheels:** `lightgbm-{ver}-py3-none-manylinux2014_aarch64.whl` (ARM64)
- **Windows wheel:** `lightgbm-{ver}-py3-none-win_amd64.whl`
- **Source distribution:** `lightgbm-{ver}.tar.gz`
- **Shared libraries:** `lib_lightgbm.so/dylib/dll`

**Wheel Repair Process (Linux):**

Linux wheels are processed through `auditwheel repair` to ensure manylinux compatibility [.ci/test.sh:146-174]():

1. Build wheel with `build-python.sh bdist_wheel --integrated-opencl`
2. Check GLIBC version with `auditwheel show`
3. Repair wheel: `auditwheel repair --exclude 'libgomp.so*' --lib-sdir '' --wheel-dir dist-fixed/`
4. Verify platform tag matches expected manylinux version

**NuGet Package Job:**

The `create-nuget` job [.github/workflows/python_package.yml:370-410]():
1. Downloads all platform-specific `lib_lightgbm` artifacts
2. Runs `create-nuget.py` to organize files
3. Builds `.nupkg` with `nuget pack .ci/nuget/LightGBM.nuspec`

**Dependency Testing:**

- **Latest versions:** Tests with newest available package versions [.github/workflows/python_package.yml:412-439]()
- **Oldest versions:** Tests with minimum supported versions (Python 3.9) [.github/workflows/python_package.yml:440-474]()

**Sources:** [.github/workflows/python_package.yml:1-488](), [.ci/test.sh:126-301]()

### R Package Workflow

The `r_package.yml` workflow tests R package builds with multiple compilers and build types.

**Job Structure:**

```mermaid
graph TB
    subgraph "Main Test Job"
        test["test<br/>Matrix across OS/compiler/build-type"]
    end
    
    subgraph "Sanitizer Jobs"
        san["test-r-sanitizers<br/>gcc ASAN/UBSAN"]
        csan["test-r-sanitizers<br/>clang ASAN/UBSAN"]
    end
    
    subgraph "Extra Checks"
        clang16["clang16"]
        clang17["clang17"]
        clang18["clang18"]
        clang19["clang19"]
        clang20["clang20"]
        gcc14["gcc14"]
        intel["intel"]
        rchk["rchk"]
    end
    
    subgraph "Build Types"
        cmake["cmake<br/>Standard CMake build"]
        cran["cran<br/>CRAN submission build"]
    end
    
    test --> cmake
    test --> cran
    san -.-> extraChecks
    csan -.-> extraChecks
    clang16 -.-> extraChecks
    clang17 -.-> extraChecks
```

**Test Matrix:**

| OS | Compiler | R Version | Build Type | Container | Special |
|----|----------|-----------|------------|-----------|---------|
| ubuntu22.04 | gcc | 4.3 | cmake | ubuntu:22.04 | Standard |
| ubuntu22.04 | clang | 4.3 | cmake | ubuntu:22.04 | Standard |
| macos-15-intel | gcc | 4.3 | cmake | none | Standard |
| macos-15-intel | clang | 4.3 | cmake | none | Standard |
| windows-latest | MINGW | 4.3 | cmake | none | MSYS toolchain |
| windows-2022 | MSVC | 4.3 | cmake | none | Visual Studio |
| ubuntu22.04 | gcc | 4.3 | cran | ubuntu:22.04 | Produces artifact |
| macos-15-intel | clang | 4.3 | cran | none | Standard |
| macos-14 | clang | 4.3 | cran | none | ARM64 |

**Build Type Differences:**

**CMake build:**
- Uses standard CMake workflow
- Compiles with full feature set
- Tests with `R CMD check`

**CRAN build:**
- Uses `build-cran-package.sh` script
- Creates CRAN-compliant package structure
- Strips unnecessary files
- Single artifact: `lightgbm_*.tar.gz` [.github/workflows/r_package.yml:123-124]()

**Sanitizer Testing:**

The `test-r-sanitizers` job [.github/workflows/r_package.yml:219-255]() runs with specialized R-devel builds:
- Container: `wch1/r-debug` (contains R-devel with sanitizers)
- gcc sanitizers: `RDscriptsan` and `RDsan`
- clang sanitizers: `RDscriptcsan` and `RDcsan`
- Installs dependencies with `.ci/install-r-deps.R`
- Builds with `build-cran-package.sh --r-executable=RD{san|csan}`
- Runs tests with sanitizer-enabled R

**Extra Compiler Checks:**

The `test-r-extra-checks` job [.github/workflows/r_package.yml:256-355]() tests against multiple compiler versions:
- Uses R-hub containers: `ghcr.io/r-hub/containers/{image}:latest`
- Tests clang 16-20, gcc 14, Intel compiler
- Special `rchk` check for memory safety using `r-check` tool [.github/workflows/r_package.yml:317-333]()

**Environment Variables:**

| Variable | Purpose | Value |
|----------|---------|-------|
| `BUILD_ARTIFACTSTAGINGDIRECTORY` | Artifact directory | `${{ github.workspace }}/artifacts` |
| `CMAKE_BUILD_PARALLEL_LEVEL` | Parallel compilation | `4` |
| `DEBIAN_FRONTEND` | Non-interactive apt | `noninteractive` |
| `DSYMUTIL_REPRODUCER_PATH` | Suppress dsymutil artifacts | `/dev/null` |
| `MAKEFLAGS` | Parallel make | `-j4` |
| `_R_CHECK_SYSTEM_CLOCK_` | Ignore clock check | `0` |
| `_R_CHECK_CRAN_INCOMING_REMOTE_` | Skip submission check | `0` |
| `_R_CHECK_PKG_SIZES_THRESHOLD_` | Size limit in MB | `100` |

**Sources:** [.github/workflows/r_package.yml:1-365]()

### CUDA Workflow

The `cuda.yml` workflow tests CUDA builds on GPU-enabled runners.

**Configuration:**

```mermaid
graph LR
    subgraph "Test Matrix"
        wheel["METHOD=wheel<br/>gcc, Python 3.11<br/>CUDA 12.8.0"]
        source["METHOD=source<br/>gcc, Python 3.13<br/>CUDA 12.2.2"]
        pip["METHOD=pip<br/>clang, Python 3.12<br/>CUDA 11.8.0"]
    end
    
    subgraph "Runner Configuration"
        runner["runs-on: LightGBM-GPU<br/>Self-hosted GPU runner"]
        container["nvcr.io/nvidia/cuda:{version}-devel-ubuntu{22.04|20.04}"]
        gpuOptions["--gpus all<br/>GPU access"]
    end
    
    wheel --> runner
    source --> runner
    pip --> runner
    runner --> container
    container --> gpuOptions
```

**Test Configurations:**

| Method | Compiler | Python | CUDA | Linux | Task |
|--------|----------|--------|------|-------|------|
| wheel | gcc | 3.11 | 12.8.0 | ubuntu22.04 | cuda |
| source | gcc | 3.13 | 12.2.2 | ubuntu22.04 | cuda |
| pip | clang | 3.12 | 11.8.0 | ubuntu20.04 | cuda |

**Key Features:**

- Runs on `LightGBM-GPU` self-hosted runner with NVIDIA GPUs [.github/workflows/cuda.yml:24]()
- Uses official NVIDIA CUDA development containers [.github/workflows/cuda.yml:26]()
- Sets `--gpus all` option for GPU access [.github/workflows/cuda.yml:37]()
- Checks GPU with `nvidia-smi` before testing [.github/workflows/cuda.yml:86]()
- Environment variable `TASK=cuda` triggers CUDA-specific build in test.sh [.github/workflows/cuda.yml:35]()

**Sources:** [.github/workflows/cuda.yml:1-100]()

### Static Analysis Workflow

The `static_analysis.yml` workflow performs non-functional checks on code quality and documentation.

**Jobs:**

```mermaid
graph TB
    subgraph "Static Analysis Jobs"
        lint["lint<br/>Code style checks"]
        checkDocs["check-docs<br/>Python/C++ docs"]
        rCheckDocs["r-check-docs<br/>R documentation"]
    end
    
    subgraph "Lint Tools"
        ruff["ruff<br/>Python linter"]
        mypy["mypy<br/>Type checker"]
        cpplint["C++ style checks"]
    end
    
    subgraph "Documentation Tools"
        sphinx["Sphinx<br/>Python docs"]
        doxygen["Doxygen<br/>C++ docs"]
        roxygen2["roxygen2<br/>R docs"]
    end
    
    lint --> ruff
    lint --> mypy
    lint --> cpplint
    checkDocs --> sphinx
    checkDocs --> doxygen
    rCheckDocs --> roxygen2
```

**Lint Job** [.github/workflows/static_analysis.yml:24-42]():
- Runs `.ci/lint-all.sh` script
- Checks Python code with `ruff` and `mypy`
- Checks C++ code style
- No compilation required

**Check-Docs Job** [.github/workflows/static_analysis.yml:43-61]():
- Runs `.ci/build-docs.sh` script
- Builds Sphinx documentation for Python
- Builds Doxygen documentation for C++
- Validates links and formatting

**R-Check-Docs Job** [.github/workflows/static_analysis.yml:62-98]():
- Container: `rocker/verse` (R + LaTeX + pandoc)
- Installs R build dependencies with `.ci/install-r-deps.R --build --include=roxygen2`
- Builds CRAN package with `build-cran-package.sh`
- Regenerates documentation with `roxygen2::roxygenize()`
- Fails if documentation changed (indicates uncommitted changes) [.github/workflows/static_analysis.yml:87-98]()

**Sources:** [.github/workflows/static_analysis.yml:1-108]()

### Valgrind and Optional Checks

**R Valgrind Workflow** [.github/workflows/r_valgrind.yml:1-99]():

This is a manually-triggered workflow for memory leak detection:
- Trigger: `workflow_dispatch` with PR branch and number as inputs
- Container: `wch1/r-debug` (R with Valgrind)
- Runtime: Up to 6 hours [.github/workflows/r_valgrind.yml:42]()
- Runs `.ci/test-r-package-valgrind.sh`
- Reports status back to PR via GitHub CLI
- Re-triggers `optional_checks.yml` workflow after completion

**Optional Checks Workflow** [.github/workflows/optional_checks.yml:1-31]():

Monitors completion of manually-triggered workflows:
- Runs on every PR
- Checks status of `r_valgrind.yml` workflow for current branch
- Uses `.ci/check-workflow-status.sh` to verify completion
- Blocks PR merge if Valgrind tests haven't completed

**R Configure Workflow** [.github/workflows/r_configure.yml:1-62]():

Auto-generates R package configure script:
- Trigger: `workflow_dispatch` with target branch
- Runs `R-package/recreate-configure.sh`
- Commits and pushes updated `R-package/configure` file
- Used when Autoconf configuration needs regeneration

**Sources:** [.github/workflows/r_valgrind.yml:1-99](), [.github/workflows/optional_checks.yml:1-31](), [.github/workflows/r_configure.yml:1-62]()

## Build Configurations and Tasks

### Task Classification

Tasks are classified by their primary purpose:

```mermaid
graph TB
    subgraph "Package Build Tasks"
        sdist["sdist<br/>Python source distribution"]
        bdist["bdist<br/>Python binary wheel"]
        rpkg["r-package<br/>R package"]
    end
    
    subgraph "Feature-Specific Tasks"
        gpu["gpu<br/>OpenCL GPU support"]
        cuda["cuda<br/>NVIDIA CUDA support"]
        mpi["mpi<br/>MPI distributed training"]
        swig["swig<br/>Java binding"]
    end
    
    subgraph "Testing Tasks"
        regular["regular<br/>Standard CPU build + examples"]
        cppTests["cpp-tests<br/>C++ unit tests"]
        ifelse["if-else<br/>C++ code generation"]
    end
```

**Sources:** [.ci/test.sh:48-301]()

### Build Method Matrix

For tasks supporting multiple build methods (gpu, cuda, mpi):

| Method | Installation Command | Configuration |
|--------|---------------------|---------------|
| `pip` | `pip install --config-settings=cmake.define.USE_{FEATURE}=ON ./dist/*.tar.gz` | CMake define via pip config |
| `wheel` | `build-python.sh bdist_wheel --{feature}` | Pre-built wheel with feature |
| `source` | `cmake -DUSE_{FEATURE}=ON && build-python.sh install --precompile` | Manual CMake + install |

**GPU Task Methods** [.ci/test.sh:184-205]():
- `pip`: Source install with `--config-settings=cmake.define.USE_GPU=ON` [.ci/test.sh:190-194]()
- `wheel`: Wheel build with `--gpu` flag [.ci/test.sh:197-202]()
- `source`: CMake build with `-DUSE_GPU=ON` [.ci/test.sh:203-205]()

**CUDA Task Methods** [.ci/test.sh:206-230]():
- `pip`: Source install with `--config-settings=cmake.define.USE_CUDA=ON` [.ci/test.sh:215-220]()
- `wheel`: Wheel build with `--cuda` flag [.ci/test.sh:222-227]()
- `source`: CMake build with `-DUSE_CUDA=ON` [.ci/test.sh:228-230]()

**MPI Task Methods** [.ci/test.sh:231-250]():
- `pip`: Source install with `--config-settings=cmake.define.USE_MPI=ON` [.ci/test.sh:235-241]()
- `wheel`: Wheel build with `--mpi` flag [.ci/test.sh:242-247]()
- `source`: CMake build with `-DUSE_MPI=ON -DUSE_DEBUG=ON` [.ci/test.sh:248-250]()

**Sources:** [.ci/test.sh:184-250]()

### Platform and Compiler Matrix

**Linux Platforms:**

| Container | Purpose | Python | Usage |
|-----------|---------|--------|-------|
| `ubuntu:22.04` | Base Ubuntu | System | Clean environment tests |
| `manylinux_2_28_x86_64` | Wheel building | 3.9-3.13 | AMD64 wheels |
| `manylinux2014_aarch64` | Wheel building | 3.13 | ARM64 wheels |
| `nvcr.io/nvidia/cuda:*` | CUDA development | 3.11-3.13 | GPU/CUDA builds |
| `wch1/r-debug` | R sanitizers | R-devel | ASAN/UBSAN testing |
| `ghcr.io/r-hub/containers/*` | R compilers | R-devel | Extra compiler checks |

**Compiler Configurations:**

| Platform | Compiler Options | Selection Logic |
|----------|------------------|-----------------|
| macOS | gcc-14, clang | Xcode 15.0/16.0 based on OS version [.ci/setup.sh:15-26]() |
| Linux | gcc, clang, clang-17 | Installed via apt/yum [.ci/setup.sh:70-84]() |
| Windows | MSVC, MINGW | MSYS or Visual Studio toolchain |

**Compiler Setup (test.sh)** [.ci/test.sh:19-28]():
```
if [[ $OS_NAME == "macos" ]] && [[ $COMPILER == "gcc" ]]; then
    export CXX=g++-14
    export CC=gcc-14
elif [[ $OS_NAME == "linux" ]] && [[ $COMPILER == "clang" ]]; then
    export CXX=clang++
    export CC=clang
elif [[ $OS_NAME == "linux" ]] && [[ $COMPILER == "clang-17" ]]; then
    export CXX=clang++-17
    export CC=clang-17
fi
```

**macOS Deployment Targets** [.ci/test.sh:42-46]():
- x86_64: `MACOSX_DEPLOYMENT_TARGET=10.15`
- ARM64: `MACOSX_DEPLOYMENT_TARGET=12.0`

**Sources:** [.ci/test.sh:19-46](), [.ci/setup.sh:12-145](), [.github/workflows/python_package.yml:113-277]()

## Artifact Generation and Collection

### Artifact Types and Locations

```mermaid
graph TB
    subgraph "Build Jobs"
        pythonBuild["Python Package Build Jobs"]
        rBuild["R Package Build Jobs"]
        cudaBuild["CUDA Build Jobs"]
    end
    
    subgraph "Artifact Staging"
        staging["BUILD_ARTIFACTSTAGINGDIRECTORY<br/>Temporary collection directory"]
    end
    
    subgraph "Uploaded Artifacts"
        pyWheels["Python Wheels<br/>platform-specific .whl"]
        pySdist["Source Distribution<br/>lightgbm-{ver}.tar.gz"]
        libs["Shared Libraries<br/>lib_lightgbm.{so,dll,dylib}"]
        rPkg["R CRAN Package<br/>lightgbm_*.tar.gz"]
        nuget["NuGet Package<br/>LightGBM.{ver}.nupkg"]
        swig["SWIG JAR<br/>lightgbmlib_{os}.jar"]
    end
    
    pythonBuild --> staging
    rBuild --> staging
    cudaBuild --> staging
    
    staging --> pyWheels
    staging --> pySdist
    staging --> libs
    staging --> rPkg
    staging --> swig
    libs --> nuget
```

**Artifact Collection Logic:**

Jobs set `produces-artifacts: 'true'` to enable artifact collection [.github/workflows/python_package.yml:218]():

```yaml
- os: macos-15-intel
  task: bdist
  compiler: clang
  method: wheel
  produces-artifacts: 'true'
  artifact-name: 'macosx-amd64-wheel'
  python_version: '3.13'
```

The `test.sh` script copies files when `PRODUCES_ARTIFACTS=true`:

**Python Wheels (bdist)** [.ci/test.sh:139-175]():
- macOS: `cp "$(echo "dist/lightgbm-${LGB_VER}-py3-none-macosx"*.whl)" "${BUILD_ARTIFACTSTAGINGDIRECTORY}"`
- Linux: `cp "dist/lightgbm-${LGB_VER}-py3-none-${PLATFORM}.whl" "${BUILD_ARTIFACTSTAGINGDIRECTORY}"`

**Source Distribution (sdist)** [.ci/test.sh:130-131]():
- `cp "./dist/lightgbm-${LGB_VER}.tar.gz" "${BUILD_ARTIFACTSTAGINGDIRECTORY}"`

**Shared Libraries (regular)** [.ci/test.sh:261-270]():
- macOS: `cp ./lib_lightgbm.dylib "${BUILD_ARTIFACTSTAGINGDIRECTORY}/lib_lightgbm.dylib"`
- Linux: `cp ./lib_lightgbm.so "${BUILD_ARTIFACTSTAGINGDIRECTORY}/lib_lightgbm.so"`

**SWIG JAR (swig)** [.ci/test.sh:63-65]():
- `cp ./build/lightgbmlib.jar "${BUILD_ARTIFACTSTAGINGDIRECTORY}/lightgbmlib_${OS_NAME}.jar"`

**R CRAN Package** [.github/workflows/r_package.yml:212-218]():
- `cp "${BUILD_ARTIFACTSTAGINGDIRECTORY}"/*.tar.gz`
- Only produced by `build_type: cran` with `produces-artifacts: 'true'`

**Artifact Upload Action:**

All workflows use `actions/upload-artifact@v7` [.github/workflows/python_package.yml:357-369]():

```yaml
- name: Upload artifacts
  if: ${{ matrix.produces-artifacts == 'true' }}
  uses: actions/upload-artifact@v7
  with:
    name: ${{ matrix.artifact-name }}
    path: |
      artifacts/*.dll
      artifacts/*.dylib
      artifacts/*.exe
      artifacts/*.so
      artifacts/*.tar.gz
      artifacts/*.whl
    if-no-files-found: error
```

**NuGet Package Creation:**

The `create-nuget` job [.github/workflows/python_package.yml:370-410]():
1. Depends on `test` job completion
2. Downloads all platform-specific library artifacts with pattern `*amd64*-liblightgbm`
3. Runs `python .ci/create-nuget.py` to organize files
4. Executes `nuget pack .ci/nuget/LightGBM.nuspec`
5. Uploads resulting `.nupkg` file

**Sources:** [.ci/test.sh:63-270](), [.github/workflows/python_package.yml:212-410](), [.github/workflows/r_package.yml:212-218]()

## Test Execution Flow

### Conda Environment Setup

All Python-based tasks create a conda environment before testing:

```mermaid
graph TB
    condaReq["Determine requirements file"]
    condaReq --> py39Check{{"Python 3.9?"}}
    py39Check -->|"Yes"| useCore39["Use .ci/conda-envs/ci-core-py39.txt"]
    py39Check -->|"No"| useCore["Use .ci/conda-envs/ci-core.txt"]
    
    useCore39 --> condaCreate["conda create -y -n test-env<br/>--file {requirements}<br/>python={version}"]
    useCore --> condaCreate
    
    condaCreate --> condaList["conda list -n test-env<br/>Print environment"]
    condaList --> activate["source activate test-env"]
```

**Environment Creation** [.ci/test.sh:104-122]():
```bash
if [[ $PYTHON_VERSION == "3.9" ]]; then
    CONDA_REQUIREMENT_FILE="${BUILD_DIRECTORY}/.ci/conda-envs/ci-core-py39.txt"
else
    CONDA_REQUIREMENT_FILE="${BUILD_DIRECTORY}/.ci/conda-envs/ci-core.txt"
fi

conda create \
    -y \
    -n "${CONDA_ENV}" \
    --file "${CONDA_REQUIREMENT_FILE}" \
    "${CONDA_PYTHON_REQUIREMENT}" \
|| exit 1
```

**Sources:** [.ci/test.sh:104-122]()

### Test Suite Execution

**Python Tests:**

All Python tasks except `cpp-tests`, `if-else`, and `swig` run pytest:
- Main test suite: `pytest ./tests` [.ci/test.sh:258]()
- Package-only tests: `pytest ./tests/python_package_test` [.ci/test.sh:133]()

**R Tests:**

R package testing is handled by separate scripts:
- Standard tests: `test-r-package.sh` [.ci/test.sh:49]()
- Valgrind tests: `test-r-package-valgrind.sh` [.github/workflows/r_valgrind.yml:78]()
- Sanitizer tests: Explicit `RDscript{san,csan} testthat.R` [.github/workflows/r_package.yml:253]()

**C++ Tests:**

C++ unit tests run via compiled binary [.ci/test.sh:82]():
```bash
./testlightgbm || exit 1
```

**Example Validation (regular task):**

The regular task runs all Python examples and notebooks [.ci/test.sh:272-286]():
1. Modifies `plot_example.py` to disable interactive plotting
2. Installs additional dependencies: h5py, ipywidgets, notebook
3. Runs all `.py` files: `for f in *.py **/*.py; do python "${f}"; done`
4. Executes notebooks: `jupyter nbconvert --ExecutePreprocessor.timeout=180 --execute`

**Import-Only Test:**

The regular task verifies package works without optional dependencies [.ci/test.sh:289-300]():
```bash
conda uninstall -n $CONDA_ENV --force --yes \
    cffi \
    dask \
    distributed \
    joblib \
    matplotlib-base \
    pandas \
    psutil \
    pyarrow \
    python-graphviz \
    scikit-learn || exit 1
python -c "import lightgbm" || exit 1
```

**Sources:** [.ci/test.sh:133-300](), [.github/workflows/r_package.yml:242-255]()

### Dynamic Dependency Checking

Linux builds with gcc check shared library dependencies to prevent unintended symbols [.ci/test.sh:59-61](), [.ci/test.sh:266-267]():

```bash
objdump -T ./lib_lightgbm.so > ./objdump.log || exit 1
./.ci/check-dynamic-dependencies.sh ./objdump.log || exit 1
```

This ensures the library doesn't link against unexpected system libraries that might not be available on user systems.

**Sources:** [.ci/test.sh:59-67](), [.ci/test.sh:260-270]()

## Workflow Orchestration Patterns

### Job Dependencies

**Python Package Workflow:**
```mermaid
graph LR
    test["test<br/>Main matrix"] --> nuget["create-nuget<br/>Assembles libs"]
    aarch64["test-linux-aarch64"] --> success
    test --> success["all-python-package-jobs-successful"]
    latest["test-latest-versions"] --> success
    oldest["test-old-versions"] --> success
```

**Sources:** [.github/workflows/python_package.yml:370-487]()

### Concurrency Control

All workflows use automatic cancellation of in-progress builds [.github/workflows/python_package.yml:12-14]():

```yaml
concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true
```

This prevents redundant builds when new commits are pushed to a PR.

**Sources:** [.github/workflows/python_package.yml:12-14](), [.github/workflows/r_package.yml:12-14]()

### Matrix Strategy

Workflows use `fail-fast: false` to continue testing other configurations even if one fails [.github/workflows/python_package.yml:88]():

```yaml
strategy:
  fail-fast: false
  matrix:
    include:
      - os: macos-15-intel
        task: regular
        compiler: gcc
        python_version: '3.11'
      # ... more configurations
```

**Sources:** [.github/workflows/python_package.yml:87-277](), [.github/workflows/r_package.yml:58-137]()

---

