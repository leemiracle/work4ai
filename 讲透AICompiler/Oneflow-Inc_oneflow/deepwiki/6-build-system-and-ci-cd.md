<!-- source: DeepWiki mcp.deepwiki.com · repo Oneflow-Inc/oneflow · page 6 Build System and CI/CD · fetched 2026-11-17 -->

# Build System and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/upload_oss/action.yml](.github/actions/upload_oss/action.yml)
- [.github/actions/whl/action.yml](.github/actions/whl/action.yml)
- [.github/workflows/canary.yml](.github/workflows/canary.yml)
- [.github/workflows/community_release.yml](.github/workflows/community_release.yml)
- [.github/workflows/on_merge.yml](.github/workflows/on_merge.yml)
- [.github/workflows/priv_release.yml](.github/workflows/priv_release.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/simple.yml](.github/workflows/simple.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [ci/check/clang_tidy_warnings_as_errors_on_diff](ci/check/clang_tidy_warnings_as_errors_on_diff)
- [ci/check/lintutils.py](ci/check/lintutils.py)
- [ci/check/run_clang_format.py](ci/check/run_clang_format.py)
- [ci/check/run_clang_tidy.py](ci/check/run_clang_tidy.py)
- [ci/check/run_py_format.py](ci/check/run_py_format.py)
- [ci/manylinux/build-gcc9.sh](ci/manylinux/build-gcc9.sh)
- [ci/manylinux/build.sh](ci/manylinux/build.sh)
- [cmake/caches/ci/canary/cuda.cmake](cmake/caches/ci/canary/cuda.cmake)
- [cmake/caches/ci/cpu.cmake](cmake/caches/ci/cpu.cmake)
- [cmake/caches/ci/cuda-xla.cmake](cmake/caches/ci/cuda-xla.cmake)
- [cmake/caches/ci/cuda.cmake](cmake/caches/ci/cuda.cmake)
- [cmake/oneflow.cmake](cmake/oneflow.cmake)
- [cmake/third_party.cmake](cmake/third_party.cmake)
- [cmake/third_party/absl.cmake](cmake/third_party/absl.cmake)
- [cmake/third_party/eigen.cmake](cmake/third_party/eigen.cmake)
- [cmake/third_party/flash_attention.cmake](cmake/third_party/flash_attention.cmake)
- [cmake/third_party/glog.cmake](cmake/third_party/glog.cmake)
- [cmake/third_party/googletest.cmake](cmake/third_party/googletest.cmake)
- [cmake/third_party/grpc.cmake](cmake/third_party/grpc.cmake)
- [cmake/third_party/json.cmake](cmake/third_party/json.cmake)
- [cmake/third_party/libjpeg-turbo.cmake](cmake/third_party/libjpeg-turbo.cmake)
- [cmake/third_party/opencv.cmake](cmake/third_party/opencv.cmake)
- [cmake/third_party/protobuf.cmake](cmake/third_party/protobuf.cmake)
- [cmake/third_party/re2.cmake](cmake/third_party/re2.cmake)
- [cmake/third_party/zlib.cmake](cmake/third_party/zlib.cmake)
- [cmake/util.cmake](cmake/util.cmake)
- [docker/package/manylinux/build_wheel.py](docker/package/manylinux/build_wheel.py)
- [docs/source/environment_variables.rst](docs/source/environment_variables.rst)
- [docs/source/troubleshooting.md](docs/source/troubleshooting.md)
- [oneflow/ir/oneflow-lite/schemas/install_flatcc.cmake](oneflow/ir/oneflow-lite/schemas/install_flatcc.cmake)
- [python/oneflow/__main__.py](python/oneflow/__main__.py)
- [tools/clean_generated_api.py](tools/clean_generated_api.py)
- [tools/create_pip_index.py](tools/create_pip_index.py)
- [tools/generate_header_list.py](tools/generate_header_list.py)
- [tools/generate_pip_version.py](tools/generate_pip_version.py)
- [tools/oneflow-tblgen/CMakeLists.txt](tools/oneflow-tblgen/CMakeLists.txt)
- [tools/oneflow-tblgen/op_schema_emitter.cpp](tools/oneflow-tblgen/op_schema_emitter.cpp)

</details>



This document describes OneFlow's build system and continuous integration/continuous deployment (CI/CD) pipeline. It covers the CMake-based build process, dependency management, supported platforms, and the automated testing and release workflows. This information is useful for developers wanting to build OneFlow from source or understand the automated build, test, and release processes.

## Build System Overview

OneFlow uses CMake as its build system to manage compilation across different platforms, handle dependencies, and generate appropriate build files. The build system supports both CPU-only and CUDA-enabled configurations, various compiler toolchains, and can produce both Python bindings and a C++ API.

```mermaid
graph TD
    subgraph "Build System Components"
        CMakeLists["CMakeLists.txt"] --> BuildConfig["Build Configuration"]
        BuildConfig --> CPUConfig["CPU Config"]
        BuildConfig --> CUDAConfig["CUDA Config"]
        CMakeLists --> ThirdParty["Third-Party Dependencies"]
        CMakeLists --> BuildTargets["Build Targets"]
        BuildTargets --> PythonAPI["Python API\n(oneflow_internal)"]
        BuildTargets --> CPPAPI["C++ API\n(oneflow_cpp)"]
        BuildTargets --> CoreLib["Core Library\n(oneflow)"]
        CMakeLists --> CacheConfigs["Cache Configurations\n(cmake/caches/)"]
    end
```

Sources: [CMakeLists.txt](), [cmake/oneflow.cmake](), [cmake/third_party.cmake]()

### CMake Configuration and Build Options

The main configuration is defined in `CMakeLists.txt` with additional logic in supporting files like `cmake/oneflow.cmake` and `cmake/third_party.cmake`. The build system uses CMake cache files in `cmake/caches/` for different predefined configurations.

Key build options include:

| Option | Default | Description |
|--------|---------|-------------|
| `BUILD_CUDA` | ON | Enable CUDA support |
| `BUILD_PYTHON` | ON | Build Python bindings |
| `BUILD_CPP_API` | OFF | Build C++ API |
| `BUILD_TESTING` | OFF | Enable tests |
| `BUILD_RDMA` | OFF | Enable RDMA support |
| `WITH_MLIR` | OFF | Enable MLIR support |
| `WITH_COCOAPI` | ON | Include COCO API |
| `WITH_ONEDNN` | ON | Include OneDNN support |

The build system defines a variety of targets, as illustrated below:

```mermaid
graph TD
    subgraph "Build Targets"
        oneflow_deps["oneflow_deps\n(third party dependencies)"]
        of_protoobj["of_protoobj\n(protobuf objects)"]
        of_functional_obj["of_functional_obj\n(functional API)"]
        of_git_version["of_git_version\n(versioning)"]
        
        oneflow_deps --> oneflow["oneflow\n(core library)"]
        of_protoobj --> oneflow
        of_functional_obj --> oneflow
        of_git_version --> oneflow
        
        oneflow --> oneflow_internal["oneflow_internal\n(Python bindings)"]
        oneflow --> oneflow_cpp["oneflow_cpp\n(C++ API)"]
        oneflow --> oneflow_testexe["oneflow_testexe\n(test executable)"]
        
        of_format["of_format\n(code formatting)"]
        of_tidy["of_tidy\n(static analysis)"]
    end
```

Sources: [cmake/oneflow.cmake:223-245](), [cmake/oneflow.cmake:460-483](), [CMakeLists.txt:8-25]()

### Building from Source

To build OneFlow from source, you typically follow these steps:

1. Clone the repository
2. Create a build directory
3. Configure with CMake, selecting the appropriate cache configuration
4. Build using make or ninja
5. Install or add to your Python path

For specific platforms, there are predefined cache files that set appropriate options:

```bash
# For CPU-only configuration (in China)
cmake .. -C ../cmake/caches/cn/cpu.cmake

# For CUDA configuration (in China)
cmake .. -C ../cmake/caches/cn/cuda.cmake -DCMAKE_CUDA_ARCHITECTURES=80 \
  -DCUDA_TOOLKIT_ROOT_DIR=/usr/local/cuda -DCUDNN_ROOT_DIR=/usr/local/cudnn
```

Sources: [README.md:97-142](), [cmake/caches/ci/cpu.cmake](), [cmake/caches/ci/cuda.cmake]()

### Third-Party Dependencies

OneFlow depends on numerous third-party libraries that are either downloaded or built from source during the build process. The main ones include:

```mermaid
graph TD
    subgraph "Third-Party Dependencies"
        ThirdParty["third_party.cmake"] --> Protobuf["protobuf.cmake"]
        ThirdParty --> Glog["glog.cmake"]
        ThirdParty --> GTest["googletest.cmake"]
        ThirdParty --> Eigen["eigen.cmake"]
        ThirdParty --> OpenCV["opencv.cmake"]
        ThirdParty --> Zlib["zlib.cmake"]
        ThirdParty --> RE2["re2.cmake"]
        ThirdParty --> JSON["json.cmake"]
        
        ThirdParty --> CUDA["CUDA Dependencies"]
        CUDA --> NCCL["nccl.cmake"]
        CUDA --> CUDNN["cudnn"]
        CUDA --> CUTLASS["cutlass.cmake"]
        CUDA --> FlashAttention["flash_attention.cmake"]
        
        ThirdParty --> Network["Network Dependencies"]
        Network --> GRPC["grpc.cmake"]
        Network --> ABSL["absl.cmake"]
    end
```

The third-party dependencies are managed in `cmake/third_party.cmake` with individual CMake files for each library in `cmake/third_party/`. The build system can use mirrors for downloading dependencies, which is particularly useful in regions with restricted internet access.

Sources: [cmake/third_party.cmake](), [cmake/third_party/protobuf.cmake](), [cmake/third_party/grpc.cmake](), [cmake/third_party/eigen.cmake](), [cmake/third_party/googletest.cmake](), [cmake/third_party/glog.cmake]()

## CI/CD Pipeline

OneFlow uses GitHub Actions for continuous integration and continuous deployment. The CI/CD system automates building, testing, and releasing the library.

### CI/CD Workflow Overview

The CI/CD pipeline consists of several GitHub Actions workflows:

```mermaid
graph TD
    subgraph "CI/CD Workflows"
        PR["Pull Request"] --> TestWorkflow["test.yml\n(Main CI Workflow)"]
        PR --> CheckFormat["Check license and format"]
        MergeToMaster["Merge to master"] --> ReleaseWorkflow["release.yml\n(Release Workflow)"]
        MergeToMaster --> SimpleCI["simple.yml\n(Fast CI)"]
        MergeToMaster --> CanaryWorkflow["canary.yml\n(Canary Workflow)"]
        Schedule["Scheduled builds"] --> NightlyRelease["Nightly Release"]
        
        TestWorkflow --> BuildMatrix["Build Matrix (CPU/CUDA)"]
        TestWorkflow --> TestMatrix["Test Matrix"]
        
        BuildMatrix --> BuildOneflow["Build OneFlow"]
        TestMatrix --> TestOneflow["Test OneFlow"]
        
        ReleaseWorkflow --> BuildWheel["Build Wheels"]
        ReleaseWorkflow --> PublishArtifacts["Publish to OSS Bucket"]
        
        CanaryWorkflow --> BuildCanary["Build Canary Release"]
        CanaryWorkflow --> PublishCanary["Publish Canary"]
    end
```

Sources: [.github/workflows/test.yml](), [.github/workflows/release.yml](), [.github/workflows/simple.yml](), [.github/workflows/canary.yml]()

### Main CI Workflow (test.yml)

The main CI workflow is defined in `test.yml` and runs on every pull request. It:

1. Checks license headers and code formatting
2. Builds OneFlow with different configurations (CPU, CUDA, etc.)
3. Runs tests (unit tests, module API tests, distributed tests)
4. Reports status back to the PR

This workflow uses a build matrix to test across different configurations and platforms, and employs a caching system to speed up builds.

```mermaid
graph TD
    subgraph "test.yml Workflow"
        PR["Pull Request"] --> CheckLicense["Check License/Format"]
        PR --> SourceInfo["Collect Source Info"]
        PR --> FindBuildCache["Find Build Cache"]
        
        FindBuildCache --> BuildMatrix["Generate Build Matrix"]
        BuildMatrix --> BuildCPU["Build CPU"]
        BuildMatrix --> BuildCUDA["Build CUDA"]
        BuildMatrix --> BuildSanitized["Build Sanitized Versions"]
        
        BuildCPU --> FindTestCache["Find Test Cache"]
        BuildCUDA --> FindTestCache
        
        FindTestCache --> TestMatrix["Generate Test Matrix"]
        TestMatrix --> TestCPU["Test CPU Builds"]
        TestMatrix --> TestCUDA["Test CUDA Builds"]
        
        TestMatrix --> DistTestMatrix["Distributed Test Matrix"]
        DistTestMatrix --> TestDistributed["Run Distributed Tests"]
    end
```

The build and test matrix covers:
- Different platforms (CPU, CUDA)
- Various Python versions
- Different compiler configurations
- Standard and sanitized builds (ASAN, TSAN, etc.)

Sources: [.github/workflows/test.yml:32-638]()

### Release Process

The release process is automated through the `release.yml` workflow and can be triggered by:
- Pushing to a release branch
- Scheduled runs (for nightly builds)
- Manual dispatch

The release process:
1. Builds wheels for different Python versions and platforms (CPU, CUDA)
2. Uploads artifacts to an OSS bucket
3. Creates PyPI indexes for installation
4. Updates API documentation

```mermaid
graph TD
    subgraph "Release Process"
        Trigger["Release Trigger"] --> BuildMatrix["Generate Build Matrix"]
        BuildMatrix --> BuildCPU["Build CPU Wheels"]
        BuildMatrix --> BuildCUDA["Build CUDA Wheels"]
        
        BuildCPU --> UploadCPU["Upload CPU Artifacts"]
        BuildCUDA --> UploadCUDA["Upload CUDA Artifacts"]
        
        UploadCPU --> CreateIndex["Create PyPI Index"]
        UploadCUDA --> CreateIndex
        
        CreateIndex --> PublishRelease["Publish Release"]
    end
```

For specialized releases, there are additional workflows:
- `canary.yml` for experimental builds
- `priv_release.yml` for private releases
- `community_release.yml` for community-edition releases

Sources: [.github/workflows/release.yml](), [.github/workflows/canary.yml](), [.github/workflows/priv_release.yml](), [.github/workflows/community_release.yml]()

### Building Wheels for Distribution

The build system includes scripts and Docker configurations for building manylinux-compatible wheels. This ensures that the released wheels work across a wide range of Linux distributions.

The main wheel building process is handled by:

1. Docker images for building in a manylinux environment
2. Python scripts (`build_wheel.py`) to coordinate the build process
3. GitHub Actions workflows to automate the process

Sources: [docker/package/manylinux/build_wheel.py](), [tools/generate_pip_version.py](), [tools/create_pip_index.py]()

## Utility Tools and Scripts

OneFlow includes various utility tools and scripts for development:

### Code Formatting and Static Analysis

The build system includes targets for code formatting and static analysis:

- `of_format`: Formats code using clang-format and other formatters
- `of_tidy`: Runs clang-tidy for static analysis

These tools help maintain code quality and consistency.

Sources: [cmake/oneflow.cmake:133-155](), [ci/check/run_clang_format.py](), [ci/check/run_clang_tidy.py]()

### Version Generation

The build system generates version information based on git tags and builds:

```bash
python tools/generate_pip_version.py --cuda=11.8 --src=. --out=version.py
```

This script creates a version string that includes:
- Base version (e.g., 1.0.0)
- For nightly builds: a date suffix
- Compute platform (e.g., +cu118 for CUDA 11.8)
- For development builds: Git hash

Sources: [tools/generate_pip_version.py](), [cmake/oneflow.cmake:157-170]()

## Troubleshooting Build Issues

Common build issues include:

| Issue | Solution |
|-------|----------|
| Missing dependencies | Install required system packages |
| CUDA compatibility issues | Ensure NVIDIA driver version meets requirements |
| CMake configuration errors | Check that the selected configuration is appropriate for your system |
| Compilation failures | See detailed error messages, update compiler if needed |

For more detailed troubleshooting information, refer to the [Troubleshooting guide](docs/source/troubleshooting.md).

Sources: [docs/source/troubleshooting.md]()

## Platform Support

OneFlow's build system primarily targets:
- Linux (full support, including CUDA)
- macOS (limited support, CPU-only)

Windows support is limited and may require additional configuration.

The build system automatically detects the platform and applies appropriate settings, but you may need to specify platform-specific options for optimal performance.

Sources: [CMakeLists.txt:60-64](), [cmake/platform.cmake](), [cmake/oneflow.cmake:14-20]()

---

