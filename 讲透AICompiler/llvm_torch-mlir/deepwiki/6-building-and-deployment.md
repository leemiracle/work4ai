<!-- source: DeepWiki mcp.deepwiki.com · repo llvm/torch-mlir · page 6 Building and Deployment · fetched 2026-11-17 -->

# Building and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-build/action.yml](.github/actions/setup-build/action.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [build-requirements.txt](build-requirements.txt)
- [build_tools/build_libtorch.sh](build_tools/build_libtorch.sh)
- [build_tools/build_python_wheels.sh](build_tools/build_python_wheels.sh)
- [build_tools/ci/install_python_deps.sh](build_tools/ci/install_python_deps.sh)
- [build_tools/python_deploy/.gitignore](build_tools/python_deploy/.gitignore)
- [build_tools/python_deploy/build_linux_packages.sh](build_tools/python_deploy/build_linux_packages.sh)
- [build_tools/python_deploy/build_macos_packages.sh](build_tools/python_deploy/build_macos_packages.sh)
- [build_tools/python_deploy/build_upload_m1_snapshot.sh](build_tools/python_deploy/build_upload_m1_snapshot.sh)
- [build_tools/python_deploy/build_windows.ps1](build_tools/python_deploy/build_windows.ps1)
- [build_tools/python_deploy/install_macos_deps.sh](build_tools/python_deploy/install_macos_deps.sh)
- [build_tools/update_abstract_interp_lib.sh](build_tools/update_abstract_interp_lib.sh)
- [pyproject.toml](pyproject.toml)
- [python/CMakeLists.txt](python/CMakeLists.txt)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [whl-requirements.txt](whl-requirements.txt)

</details>



This document covers the build system, packaging infrastructure, and deployment workflows for torch-mlir. It explains how to build the project from source, generate Python packages, and how the CI/CD pipelines automate testing and releases.

For information about configuring the Python environment and running tests, see [Development Guide](#7). For details on specific test suites, see [End-to-End Testing](#5).

## Build System Overview

Torch-mlir uses **CMake** as its primary build system with optional **Bazel** support. The build can be configured in two main modes: **in-tree** (building LLVM/MLIR alongside torch-mlir) or **out-of-tree** (using pre-built LLVM/MLIR).

### Build Mode Selection

The build system automatically detects whether to use in-tree or out-of-tree mode based on the source directory structure:

```mermaid
graph TD
    Start["Build Configuration"]
    CheckMode{"CMAKE_SOURCE_DIR ==<br/>CMAKE_CURRENT_SOURCE_DIR<br/>OR TORCH_MLIR_OUT_OF_TREE_BUILD"}
    InTree["In-Tree Build<br/>Build LLVM + torch-mlir together"]
    OutOfTree["Out-of-Tree Build<br/>Use pre-built LLVM/MLIR"]
    
    FindMLIR["find_package(MLIR REQUIRED CONFIG)"]
    ConfigLLVM["Configure LLVM_ENABLE_PROJECTS=mlir<br/>LLVM_EXTERNAL_PROJECTS=torch-mlir"]
    
    Start --> CheckMode
    CheckMode -->|"Yes (standalone)"| OutOfTree
    CheckMode -->|"No (LLVM subdirectory)"| InTree
    
    OutOfTree --> FindMLIR
    InTree --> ConfigLLVM
```

Sources: [CMakeLists.txt:98-148]()

### Key Build Options

The following CMake options control the build configuration:

| Option | Default | Description |
|--------|---------|-------------|
| `TORCH_MLIR_USE_INSTALLED_PYTORCH` | `ON` | Use PyTorch from Python environment vs build from source |
| `TORCH_MLIR_ENABLE_REFBACKEND` | `ON` | Enable reference backend |
| `TORCH_MLIR_ENABLE_STABLEHLO` | `ON` | Include StableHLO dialect support |
| `TORCH_MLIR_ENABLE_TOSA` | `ON` | Include TOSA dialect support |
| `TORCH_MLIR_ENABLE_PYTORCH_EXTENSIONS` | `OFF` | Enable PyTorch native extensions (JIT IR importer) |
| `TORCH_MLIR_ENABLE_LTC` | `OFF` | Enable Lazy Tensor Core backend |
| `MLIR_ENABLE_BINDINGS_PYTHON` | varies | Enable Python bindings |

Sources: [CMakeLists.txt:34-78]()

### In-Tree Build Configuration

In-tree builds compile LLVM, MLIR, and torch-mlir together. The CMake configuration sets up torch-mlir as an LLVM external project:

```mermaid
graph LR
    LLVM["externals/llvm-project/llvm"]
    MLIRConfig["LLVM_ENABLE_PROJECTS=mlir"]
    TorchConfig["LLVM_EXTERNAL_PROJECTS=torch-mlir<br/>LLVM_EXTERNAL_TORCH_MLIR_SOURCE_DIR"]
    BuildDir["build/"]
    
    LLVM --> MLIRConfig
    MLIRConfig --> TorchConfig
    TorchConfig --> BuildDir
    
    BuildDir --> TorchOps["build/tools/torch-mlir/"]
    BuildDir --> PythonPkg["build/tools/torch-mlir/python_packages/torch_mlir/"]
```

The in-tree build is configured by the `build_in_tree()` function in the Linux package build script:

Sources: [build_tools/python_deploy/build_linux_packages.sh:214-251](), [CMakeLists.txt:138-148]()

### Out-of-Tree Build Configuration

Out-of-tree builds use pre-built LLVM/MLIR installations, which speeds up incremental builds:

```mermaid
graph TB
    PrebuiltLLVM["Pre-built LLVM/MLIR<br/>(llvm-build/)"]
    TorchMLIRSrc["torch-mlir source"]
    CMakeConfig["CMake Configure<br/>-DMLIR_DIR=.../cmake/mlir/<br/>-DLLVM_DIR=.../cmake/llvm/"]
    BuildOOT["build_oot/"]
    
    PrebuiltLLVM --> CMakeConfig
    TorchMLIRSrc --> CMakeConfig
    CMakeConfig --> BuildOOT
    
    BuildOOT --> Libs["libtorch-mlir libraries"]
    BuildOOT --> Tools["torch-mlir-opt tool"]
```

The out-of-tree build process first builds LLVM/MLIR separately if not available, then builds torch-mlir against it:

Sources: [build_tools/python_deploy/build_linux_packages.sh:362-418](), [CMakeLists.txt:98-136]()

## Python Package Generation

Torch-mlir generates Python packages using `setuptools` with custom CMake build integration. The package can be built in two variants:

### Package Variants

| Package Name | Description | Build Flag |
|--------------|-------------|------------|
| `torch-mlir` | MLIR bindings only | `TORCH_MLIR_ENABLE_ONLY_MLIR_PYTHON_BINDINGS=1` |
| `torch-mlir-ext` | Includes PyTorch extensions | `TORCH_MLIR_ENABLE_PYTORCH_EXTENSIONS=ON` |

### setup.py Build Flow

```mermaid
graph TD
    SetupPy["setup.py"]
    CustomBuild["CustomBuild class"]
    CMakeBuild["CMakeBuild class"]
    
    SetupPy --> CustomBuild
    CustomBuild --> CMakeBuild
    
    CMakeBuild --> CheckBuildDir{"TORCH_MLIR_CMAKE_<br/>ALREADY_BUILT?"}
    CheckBuildDir -->|"No"| RunCMake["cmake_build()<br/>Run CMake configure + build"]
    CheckBuildDir -->|"Yes"| SkipCMake["Skip CMake"]
    
    RunCMake --> DetectMode{"LLVM_INSTALL_DIR<br/>set?"}
    DetectMode -->|"Yes"| OutOfTree["Out-of-tree config<br/>-DMLIR_DIR, -DLLVM_DIR"]
    DetectMode -->|"No"| InTree["In-tree config<br/>-DLLVM_ENABLE_PROJECTS=mlir<br/>-DLLVM_EXTERNAL_PROJECTS"]
    
    OutOfTree --> BuildTarget["cmake --build<br/>--target TorchMLIRPythonModules"]
    InTree --> BuildTarget
    SkipCMake --> CopyArtifacts
    BuildTarget --> CopyArtifacts["Copy python_packages/torch_mlir<br/>to build_lib/"]
    
    CopyArtifacts --> CopyOpt["Copy torch-mlir-opt<br/>to _mlir_libs/"]
```

Sources: [setup.py:92-213]()

### Python Package Structure

The Python package is organized by CMake declarations:

```mermaid
graph TB
    TorchMLIRPythonSources["TorchMLIRPythonSources<br/>(declared sources)"]
    TorchMLIRPythonExtensions["TorchMLIRPythonExtensions<br/>(C++ extensions)"]
    
    TorchMLIRPythonSources --> Dialects["Dialects<br/>dialects/torch/__init__.py"]
    TorchMLIRPythonSources --> Importers["Importers<br/>extras/fx_importer.py<br/>extras/onnx_importer.py"]
    TorchMLIRPythonSources --> PublicAPI["PublicAPI<br/>compiler_utils.py<br/>fx.py"]
    TorchMLIRPythonSources --> Tools["Tools<br/>tools/import_onnx<br/>tools/opt"]
    
    TorchMLIRPythonExtensions --> MainExt["_torchMlir extension<br/>TorchMLIRModule.cpp<br/>Links TorchMLIRCAPI"]
    
    TorchMLIRPythonSources --> Aggregate["TorchMLIRAggregateCAPI"]
    TorchMLIRPythonExtensions --> Aggregate
    
    Aggregate --> Output["python_packages/torch_mlir/<br/>torch_mlir/_mlir_libs/"]
```

Sources: [python/CMakeLists.txt:18-126]()

## Docker-Based Linux Builds

Linux package builds use Docker containers to ensure compatibility with manylinux specifications and to support multiple Python versions.

### Docker Build Architecture

```mermaid
graph TB
    Script["build_linux_packages.sh"]
    
    HostCheck{"Running in<br/>Docker?"}
    Script --> HostCheck
    
    HostCheck -->|"No (__MANYLINUX_BUILD_<br/>WHEELS_IN_DOCKER unset)"| SelectDocker
    HostCheck -->|"Yes"| RunInDocker["run_in_docker()"]
    
    SelectDocker["Select Docker Image"]
    SelectDocker --> CheckPackage{"Package Type"}
    
    CheckPackage -->|"torch-mlir<br/>torch-mlir-ext"| ReleaseImage["TM_RELEASE_DOCKER_IMAGE<br/>quay.io/pypa/manylinux_2_28_{arch}"]
    CheckPackage -->|"in-tree<br/>out-of-tree"| CIImage["TM_CI_DOCKER_IMAGE<br/>powderluv/torch-mlir-ci:latest"]
    
    ReleaseImage --> LaunchDocker["docker run<br/>Mount: torch-mlir source<br/>Mount: wheelhouse output<br/>Env: TM_PYTHON_VERSIONS"]
    CIImage --> LaunchDocker
    
    LaunchDocker --> RunInDocker
    
    RunInDocker --> LoopPython["For each Python version"]
    LoopPython --> LoopPackage["For each package"]
    
    LoopPackage --> BuildChoice{"Package"}
    BuildChoice -->|"torch-mlir-ext"| BuildExt["build_torch_mlir_ext()<br/>pip wheel with PyTorch"]
    BuildChoice -->|"torch-mlir"| BuildCore["build_torch_mlir()<br/>pip wheel MLIR only"]
    BuildChoice -->|"out-of-tree"| BuildOOT["build_out_of_tree()<br/>CMake out-of-tree"]
    BuildChoice -->|"in-tree"| BuildIT["build_in_tree()<br/>CMake in-tree"]
    
    BuildExt --> AuditWheel["run_audit_wheel()<br/>auditwheel repair"]
    BuildCore --> AuditWheel
    BuildOOT --> TestOOT["test_out_of_tree()"]
    BuildIT --> TestIT["test_in_tree()"]
```

Sources: [build_tools/python_deploy/build_linux_packages.sh:77-211]()

### Environment Variables

The Docker build script supports extensive configuration via environment variables:

| Variable | Default | Purpose |
|----------|---------|---------|
| `TM_PYTHON_VERSIONS` | `cp310-cp310 cp311-cp311 cp312-cp312` | Python versions to build for |
| `TM_PACKAGES` | `torch-mlir torch-mlir-ext` | Packages to build |
| `TM_OUTPUT_DIR` | `wheelhouse/` | Output directory for wheels |
| `TM_USE_PYTORCH_BINARY` | `ON` | Use binary PyTorch vs build from source |
| `TM_SKIP_TESTS` | `OFF` | Skip running tests |
| `TM_TORCH_VERSION` | `nightly` | Use nightly or stable PyTorch |
| `TORCH_MLIR_PYTHON_PACKAGE_VERSION` | `0.0.1` | Version string for package |

Sources: [build_tools/python_deploy/build_linux_packages.sh:49-64]()

## PyTorch Dependency Management

Torch-mlir can either use pre-built PyTorch binaries or build PyTorch from source.

### PyTorch Build from Source

The `build_libtorch.sh` script handles building PyTorch from a specific commit:

```mermaid
graph TD
    BuildLibTorch["build_libtorch.sh"]
    
    CheckRebuild{"TM_PYTORCH_INSTALL_<br/>WITHOUT_REBUILD?"}
    BuildLibTorch --> CheckRebuild
    
    CheckRebuild -->|"false or<br/>no wheel exists"| Checkout["checkout_pytorch()<br/>Clone from TORCH_MLIR_SRC_PYTORCH_REPO<br/>Fetch TORCH_MLIR_SRC_PYTORCH_BRANCH"]
    CheckRebuild -->|"true and<br/>wheel exists"| SkipBuild["Skip to install"]
    
    Checkout --> InstallReqs["install_requirements()<br/>pip install -r requirements.txt"]
    InstallReqs --> BuildPT["build_pytorch()<br/>python setup.py bdist_wheel"]
    
    BuildPT --> ConfigPT["Configure PyTorch Build<br/>BUILD_SHARED_LIBS=ON<br/>USE_CUDA=OFF<br/>USE_DISTRIBUTED=OFF<br/>...30+ options"]
    
    ConfigPT --> Package["package_pytorch()<br/>Copy lib/, include/, share/<br/>to libtorch/"]
    
    Package --> Install["install_pytorch()<br/>pip install wheel"]
    SkipBuild --> Install
```

Key build flags for PyTorch:

Sources: [build_tools/build_libtorch.sh:69-169]()

### Binary PyTorch Usage

When `TORCH_MLIR_USE_INSTALLED_PYTORCH=ON`, the build system uses PyTorch from the Python environment:

```mermaid
graph LR
    CMake["CMake Configure"]
    CheckFlag{"TORCH_MLIR_USE_<br/>INSTALLED_PYTORCH"}
    
    CMake --> CheckFlag
    CheckFlag -->|"ON"| FindPython["Find Python3_EXECUTABLE"]
    CheckFlag -->|"OFF"| BuildFromSrc["Build from source<br/>TORCH_MLIR_SRC_PYTORCH_REPO<br/>TORCH_MLIR_SRC_PYTORCH_BRANCH"]
    
    FindPython --> ImportTorch["Import torch module<br/>Use installed libraries"]
```

Sources: [CMakeLists.txt:35](), [build_tools/python_deploy/build_linux_packages.sh:242]()

## CI/CD Workflows

### RollPyTorch Workflow

The RollPyTorch workflow runs daily to keep torch-mlir synchronized with PyTorch nightlies:

```mermaid
graph TD
    Trigger["Daily Schedule (13:00 UTC)<br/>or Manual Dispatch"]
    
    Trigger --> Checkout["Checkout torch-mlir<br/>with submodules"]
    Checkout --> GetVersion["Determine Nightly Version<br/>1. Download latest torchvision<br/>2. Extract torch version<br/>3. Extract commit hash"]
    
    GetVersion --> CheckHash{"Commit hash<br/>changed?"}
    
    CheckHash -->|"No"| End["Skip build"]
    CheckHash -->|"Yes"| UpdateFiles["Update Files<br/>pytorch-requirements.txt<br/>pytorch-hash.txt<br/>torchvision-requirements.txt"]
    
    UpdateFiles --> BuildTest["Build and Test (out-of-tree)<br/>TM_UPDATE_ODS_AND_ABSTRACT_INTERP_LIB=ON"]
    
    BuildTest --> Success{"Build<br/>Successful?"}
    
    Success -->|"No"| PostIssue["Post failure comment<br/>to Issue #1690"]
    Success -->|"Yes"| UpdateCache["Update PyTorch Build Cache<br/>Cache key: pytorch-{hash}"]
    
    UpdateCache --> CommitChanges["Commit Changes<br/>user: Roll PyTorch Action"]
    
    CommitChanges --> CreatePR["Create Pull Request<br/>branch: rollpytorch<br/>title: update PyTorch version"]
```

Sources: [.github/workflows/RollPyTorch.yml:1-147]()

### Release Build Workflow

The release workflow builds wheels for multiple platforms:

```mermaid
graph TB
    Trigger["Manual Dispatch<br/>Inputs: release_id, python_package_version"]
    
    Trigger --> Linux["build_linux (Manylinux x86_64)<br/>Matrix: torch-mlir<br/>Python: cp38, cp311"]
    Trigger --> LinuxARM["build_linux_arm64<br/>Matrix: torch-mlir<br/>Python: cp311"]
    Trigger --> MacOS["build_macos<br/>Matrix: torch-mlir<br/>Python: 3.11"]
    Trigger --> Windows["build_windows<br/>Matrix: torch-mlir"]
    
    Linux --> BuildLinux["Build Steps<br/>1. Checkout with submodules<br/>2. Set TORCH_MLIR_PYTHON_PACKAGE_VERSION<br/>3. Run build_linux_packages.sh<br/>4. Store wheels in wheelhouse/"]
    LinuxARM --> BuildLinuxARM["Build Steps (ARM)<br/>TORCH_MLIR_ENABLE_LTC=0"]
    MacOS --> BuildMacOS["Build Steps<br/>1. Install deps (install_macos_deps.sh)<br/>2. Run build_macos_packages.sh<br/>3. Build universal (x86_64;arm64)"]
    Windows --> BuildWindows["Build Steps<br/>1. Setup MSVC<br/>2. Run build_windows.ps1"]
    
    BuildLinux --> UploadAssets["Upload Release Assets<br/>if release_id provided"]
    BuildLinuxARM --> UploadAssets
    BuildMacOS --> UploadAssets
    BuildWindows --> UploadAssets
    
    UploadAssets --> PublishRelease["Publish Release<br/>Make visible to pip"]
    
    PublishRelease --> CollectWheels["Collect wheels artifact<br/>from all jobs"]
    
    CollectWheels --> PublishJob["publish_releases job<br/>Invoke 'Publish releases page'"]
```

Sources: [.github/workflows/buildRelease.yml:1-310]()

### Continuous Integration

The CI workflow runs on every PR and push to main:

```mermaid
graph TD
    Trigger["PR or Push to main"]
    
    Trigger --> Matrix["Strategy Matrix<br/>torch-version: [nightly, stable]"]
    
    Matrix --> Setup["Setup Steps<br/>1. Checkout with submodules<br/>2. Enable cache (ccache)<br/>3. Setup Python"]
    
    Setup --> InstallDeps["Install Python Dependencies<br/>install_python_deps.sh {torch-version}"]
    
    InstallDeps --> Build["Build Project<br/>build_posix.sh<br/>Uses cache_dir for artifacts"]
    
    Build --> SaveCache["Save Cache<br/>key: build-test-cpp-asserts-manylinux-{version}-v2-{sha}"]
    
    SaveCache --> Test["Integration Tests<br/>test_posix.sh {torch-version}"]
    
    Test --> CheckSources{"torch-version<br/>== nightly?"}
    
    CheckSources -->|"Yes"| VerifyGenerated["Check Generated Sources<br/>check_generated_sources.sh<br/>Verify ODS and abstract interp lib up-to-date"]
    CheckSources -->|"No"| End["Complete"]
    VerifyGenerated --> End
```

Sources: [.github/workflows/ci.yml:1-83]()

## macOS Build Process

macOS builds require special handling for universal binaries and deployment targets:

```mermaid
graph TD
    Script["build_macos_packages.sh"]
    
    SetEnv["Set Environment<br/>MACOSX_DEPLOYMENT_TARGET=11.1<br/>CMAKE_OSX_ARCHITECTURES=arm64;x86_64<br/>TORCH_MLIR_ENABLE_LTC=0"]
    
    Script --> SetEnv
    SetEnv --> LoopPackage["For each package<br/>(torch-mlir, torch-mlir-ext)"]
    
    LoopPackage --> LoopPython["For each Python version<br/>(3.9, 3.10, 3.11)"]
    
    LoopPython --> CheckPython{"Python exists at<br/>/Library/Frameworks/<br/>Python.framework/?"}
    
    CheckPython -->|"No"| Skip["Skip version"]
    CheckPython -->|"Yes"| CleanWheels["clean_wheels()<br/>rm build/ and old .whl"]
    
    CleanWheels --> BuildType{"Package Type"}
    
    BuildType -->|"torch-mlir-ext"| BuildExt["build_torch_mlir_ext()<br/>1. Create venv<br/>2. Install pytorch-requirements.txt<br/>3. pip wheel with CMake"]
    BuildType -->|"torch-mlir"| BuildCore["build_torch_mlir()<br/>1. Create venv<br/>2. Install build-requirements.txt<br/>3. pip wheel MLIR only"]
    
    BuildExt --> Audit["run_audit_wheel()<br/>1. Create test venv<br/>2. Install wheel<br/>3. delocate-wheel (bundle deps)"]
    BuildCore --> Audit
```

Python installation is handled by `install_macos_deps.sh`, which downloads official Python.org installers:

Sources: [build_tools/python_deploy/build_macos_packages.sh:42-144](), [build_tools/python_deploy/install_macos_deps.sh:21-62]()

## Bazel Build Support

Torch-mlir provides Bazel support as an alternative build system:

```mermaid
graph TB
    Dockerfile["utils/bazel/docker/Dockerfile"]
    
    Dockerfile --> BuildImage["docker build torch-mlir:ci"]
    
    BuildImage --> Lint["Run buildifier (Bazel lint)<br/>bazel run @torch-mlir//:buildifier"]
    
    Lint --> Build["Build torch-mlir-opt<br/>bazel build @torch-mlir//:torch-mlir-opt"]
    
    Build --> Test["Run lit tests<br/>bazel test @torch-mlir//test/..."]
    
    Test --> Cache["Cache Management<br/>~/.cache/bazel<br/>Shared between runs"]
```

The Bazel workflow runs on pushes to main and uses Docker for isolation:

Sources: [.github/workflows/bazelBuildAndTest.yml:1-115]()

## Build Artifacts

### Output Locations

The build system produces several types of artifacts:

| Artifact | In-Tree Location | Out-of-Tree Location |
|----------|------------------|---------------------|
| `torch-mlir-opt` | `build/bin/torch-mlir-opt` | `build_oot/bin/torch-mlir-opt` |
| Python package | `build/tools/torch-mlir/python_packages/torch_mlir/` | `build_oot/python_packages/torch_mlir/` |
| C++ libraries | `build/lib/` | `build_oot/lib/` |
| Headers | `build/include/` | `build_oot/include/` |

### Wheel Naming Convention

Built wheels follow the Python packaging naming convention:

```
{package}-{version}-{python_tag}-{abi_tag}-{platform_tag}.whl

Examples:
torch_mlir-0.0.1-cp311-cp311-linux_x86_64.whl
torch_mlir-0.0.1-cp311-cp311-manylinux_2_28_x86_64.whl  (after auditwheel)
torch_mlir-20220330.357-cp310-cp310-macosx_11_0_universal2.whl
```

Sources: [build_tools/python_deploy/build_linux_packages.sh:463-469]()

## Snapshot Release Process

Snapshot releases are automated via the `releaseSnapshotPackage.yml` workflow:

```mermaid
graph TD
    Manual["Manual Dispatch<br/>or Scheduled (commented out)"]
    
    Manual --> ComputeVersion["Compute Version<br/>format: YYYYMMDD.{run_number}<br/>tag: snapshot-{version}"]
    
    ComputeVersion --> CreateTag["Create and Push Tag<br/>git tag snapshot-{version}<br/>git push tags"]
    
    CreateTag --> CreateRelease["Create Draft Release<br/>ncipollo/release-action<br/>Returns: release_id"]
    
    CreateRelease --> InvokeBuildTest["Invoke 'Build and Test'<br/>workflow_dispatch<br/>ref: snapshot tag"]
    
    CreateRelease --> InvokeReleaseBuild["Invoke 'Release Build'<br/>workflow_dispatch<br/>ref: snapshot tag<br/>inputs: release_id, package_version"]
    
    InvokeBuildTest --> BuildsComplete["Builds complete<br/>(separate workflow)"]
    InvokeReleaseBuild --> BuildsComplete
    
    BuildsComplete --> UploadAssets["Wheels uploaded to release<br/>(by Release Build workflow)"]
```

Sources: [.github/workflows/releaseSnapshotPackage.yml:1-73]()

## Version Management

Version numbers are managed through several mechanisms:

### Package Version File

The `torch_mlir_package_version` file (created during builds) sets the Python package version:

```bash
TORCH_MLIR_PYTHON_PACKAGE_VERSION=0.0.1
```

This is read by build scripts:

Sources: [build_tools/python_deploy/build_linux_packages.sh:63-65](), [.github/workflows/buildRelease.yml:42-43]()

### PyTorch Version Tracking

PyTorch versions are tracked in multiple files:

| File | Purpose |
|------|---------|
| `pytorch-requirements.txt` | Specifies nightly PyTorch version and index |
| `pytorch-hash.txt` | Contains PyTorch commit hash |
| `torchvision-requirements.txt` | Specifies torchvision version |

These files are automatically updated by the RollPyTorch workflow:

Sources: [.github/workflows/RollPyTorch.yml:47-84]()

## Build Optimization

### Compiler Caching

All build workflows use ccache to speed up compilation:

```mermaid
graph LR
    CMakeVars["CMake Variables<br/>CMAKE_C_COMPILER_LAUNCHER=ccache<br/>CMAKE_CXX_COMPILER_LAUNCHER=ccache"]
    
    GHAction["GitHub Actions<br/>hendrikmuhs/ccache-action"]
    
    DockerVol["Docker Volume Mount<br/>-e CCACHE_DIR=/path/.ccache"]
    
    CMakeVars --> Cache["Cached Object Files"]
    GHAction --> Cache
    DockerVol --> Cache
    
    Cache --> FasterBuilds["Faster Incremental Builds"]
```

Sources: [build_tools/python_deploy/build_linux_packages.sh:234-235](), [.github/workflows/ci.yml:44-48]()

### Multi-Stage Caching

The CI workflow employs multi-stage caching:

1. **Build artifact cache**: Stores compiled objects and libraries
   - Key: `build-test-cpp-asserts-manylinux-{torch-version}-v2-{sha}`
   - Restored from: `build-test-cpp-asserts-manylinux-{torch-version}-v2-`

2. **PyTorch build cache**: Stores built PyTorch wheels (RollPyTorch)
   - Key: `{os}-pytorch-{hash}`

3. **ccache**: Stores compiler cache
   - Key: `{job}-{torch-version}`

Sources: [.github/workflows/ci.yml:36-42](), [.github/workflows/RollPyTorch.yml:111-117]()

---

