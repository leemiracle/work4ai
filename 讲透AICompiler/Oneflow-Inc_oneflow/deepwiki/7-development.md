<!-- source: DeepWiki mcp.deepwiki.com · repo Oneflow-Inc/oneflow · page 7 Development · fetched 2026-11-17 -->

# Development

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
- [docs/source/cuda.rst](docs/source/cuda.rst)
- [docs/source/environment_variables.rst](docs/source/environment_variables.rst)
- [docs/source/troubleshooting.md](docs/source/troubleshooting.md)
- [oneflow/api/python/env/env.cpp](oneflow/api/python/env/env.cpp)
- [oneflow/api/python/env/env.h](oneflow/api/python/env/env.h)
- [oneflow/api/python/framework/autocast.cpp](oneflow/api/python/framework/autocast.cpp)
- [oneflow/api/python/framework/random_generator.cpp](oneflow/api/python/framework/random_generator.cpp)
- [oneflow/core/autograd/gradient_funcs/broadcast_binary_ops.cpp](oneflow/core/autograd/gradient_funcs/broadcast_binary_ops.cpp)
- [oneflow/core/ep/common/primitive/broadcast_elementwise_unary.h](oneflow/core/ep/common/primitive/broadcast_elementwise_unary.h)
- [oneflow/core/ep/common/primitive/util.h](oneflow/core/ep/common/primitive/util.h)
- [oneflow/core/ep/cpu/primitive/broadcast_elementwise_unary.cpp](oneflow/core/ep/cpu/primitive/broadcast_elementwise_unary.cpp)
- [oneflow/core/ep/cuda/primitive/broadcast_elementwise_unary.cu](oneflow/core/ep/cuda/primitive/broadcast_elementwise_unary.cu)
- [oneflow/core/ep/test/primitive/unary_test.cpp](oneflow/core/ep/test/primitive/unary_test.cpp)
- [oneflow/core/framework/autocast.cpp](oneflow/core/framework/autocast.cpp)
- [oneflow/core/framework/autocast.h](oneflow/core/framework/autocast.h)
- [oneflow/core/framework/random_generator.cpp](oneflow/core/framework/random_generator.cpp)
- [oneflow/core/framework/random_generator.h](oneflow/core/framework/random_generator.h)
- [oneflow/core/functional/tensor_processor.cpp](oneflow/core/functional/tensor_processor.cpp)
- [oneflow/core/functional/tensor_processor.h](oneflow/core/functional/tensor_processor.h)
- [oneflow/core/job/env.proto](oneflow/core/job/env.proto)
- [oneflow/core/job/env_global_objects_scope.cpp](oneflow/core/job/env_global_objects_scope.cpp)
- [oneflow/core/job/env_global_objects_scope.h](oneflow/core/job/env_global_objects_scope.h)
- [oneflow/core/job/graph_scope_vars.cpp](oneflow/core/job/graph_scope_vars.cpp)
- [oneflow/core/job/graph_scope_vars.h](oneflow/core/job/graph_scope_vars.h)
- [oneflow/core/job_rewriter/auto_mixed_precision.h](oneflow/core/job_rewriter/auto_mixed_precision.h)
- [oneflow/ir/oneflow-lite/schemas/install_flatcc.cmake](oneflow/ir/oneflow-lite/schemas/install_flatcc.cmake)
- [oneflow/user/kernels/distributions/distribution_template_util.cuh](oneflow/user/kernels/distributions/distribution_template_util.cuh)
- [oneflow/user/kernels/random_mask_generator.cpp](oneflow/user/kernels/random_mask_generator.cpp)
- [oneflow/user/kernels/random_mask_generator.cu](oneflow/user/kernels/random_mask_generator.cu)
- [oneflow/user/kernels/random_seed_util.cpp](oneflow/user/kernels/random_seed_util.cpp)
- [oneflow/user/kernels/random_seed_util.h](oneflow/user/kernels/random_seed_util.h)
- [oneflow/user/kernels/reduce_like_kernels.cpp](oneflow/user/kernels/reduce_like_kernels.cpp)
- [python/oneflow/__main__.py](python/oneflow/__main__.py)
- [python/oneflow/cuda/__init__.py](python/oneflow/cuda/__init__.py)
- [python/oneflow/cuda/_utils.py](python/oneflow/cuda/_utils.py)
- [python/oneflow/cuda/random.py](python/oneflow/cuda/random.py)
- [python/oneflow/framework/generator.py](python/oneflow/framework/generator.py)
- [python/oneflow/test/graph/test_graph_normal_inplace.py](python/oneflow/test/graph/test_graph_normal_inplace.py)
- [python/oneflow/test/misc/test_env_cuda.py](python/oneflow/test/misc/test_env_cuda.py)
- [python/oneflow/test/modules/test_add.py](python/oneflow/test/modules/test_add.py)
- [python/oneflow/test/modules/test_cast.py](python/oneflow/test/modules/test_cast.py)
- [python/oneflow/test/modules/test_constant_pad.py](python/oneflow/test/modules/test_constant_pad.py)
- [python/oneflow/test/modules/test_div.py](python/oneflow/test/modules/test_div.py)
- [python/oneflow/test/modules/test_equal.py](python/oneflow/test/modules/test_equal.py)
- [python/oneflow/test/modules/test_generator.py](python/oneflow/test/modules/test_generator.py)
- [python/oneflow/test/modules/test_mul.py](python/oneflow/test/modules/test_mul.py)
- [python/oneflow/test/modules/test_sub.py](python/oneflow/test/modules/test_sub.py)
- [python/oneflow/test/modules/test_sum.py](python/oneflow/test/modules/test_sum.py)
- [python/oneflow/test/tensor/test_autocast.py](python/oneflow/test/tensor/test_autocast.py)
- [python/oneflow/test/tensor/test_complex.py](python/oneflow/test/tensor/test_complex.py)
- [python/oneflow/test_utils/automated_test_util/generators.py](python/oneflow/test_utils/automated_test_util/generators.py)
- [python/oneflow/test_utils/automated_test_util/torch_flow_dual_object.py](python/oneflow/test_utils/automated_test_util/torch_flow_dual_object.py)
- [python/oneflow/test_utils/test_util.py](python/oneflow/test_utils/test_util.py)
- [tools/clean_generated_api.py](tools/clean_generated_api.py)
- [tools/create_pip_index.py](tools/create_pip_index.py)
- [tools/generate_header_list.py](tools/generate_header_list.py)
- [tools/generate_pip_version.py](tools/generate_pip_version.py)
- [tools/oneflow-tblgen/CMakeLists.txt](tools/oneflow-tblgen/CMakeLists.txt)
- [tools/oneflow-tblgen/op_schema_emitter.cpp](tools/oneflow-tblgen/op_schema_emitter.cpp)

</details>



This page provides comprehensive information for contributors who want to develop, build, test, and contribute to the OneFlow project. It covers setting up a development environment, understanding the build system, running tests, and navigating the continuous integration (CI) process.

## Environment Setup

Before you start contributing to OneFlow, you need to set up your development environment.

### System Requirements

OneFlow supports the following environments:

- **Operating Systems**: Linux (primary development platform), macOS (limited features)
- **Python Versions**: 3.7-3.11
- **Compilers**:
  - GCC 9+ 
  - Clang 5+ 
  - Apple Clang 12+
- **CUDA** (optional):
  - CUDA Toolkit 10.0 or above
  - CUDA architecture 60 or above
  - Nvidia driver version 440.33 or above

### Setting Up the Development Environment

1. **Clone the repository**:
   ```bash
   git clone https://github.com/Oneflow-Inc/oneflow.git
   cd oneflow
   ```

2. **Install dependencies**:
   ```bash
   apt install -y libopenblas-dev nasm g++ gcc python3-pip cmake autoconf libtool
   python3 -m pip install -r ci/requirements.txt
   python3 -m pip install -r dev-requirements.txt
   ```

3. **Build OneFlow from source**:
   ```bash
   mkdir build
   cd build
   cmake .. -C ../cmake/caches/international/cuda.cmake -DCMAKE_CUDA_ARCHITECTURES=80
   make -j$(nproc)
   ```

4. **Set up PYTHONPATH**:
   ```bash
   source source.sh
   ```

Sources: [README.md:76-165](), [.github/workflows/test.yml:157-164]()

## Build System

OneFlow uses CMake as its build system. Understanding the build system is important for developers to contribute effectively.

### Directory Structure

```
oneflow/
├── cmake/             # CMake modules and configuration files
├── ci/                # Continuous Integration scripts
├── oneflow/           # C++ source code
│   ├── core/          # Core implementation
│   ├── user/          # User-facing functionality
│   ├── api/           # API implementation (C++ and Python)
│   └── python/        # Python binding code
├── python/            # Python package
├── tools/             # Development and build tools
└── test/              # Tests
```

### CMake Configuration Options

OneFlow's build system provides several configuration options to customize the build:

| Option | Description | Default |
|--------|-------------|---------|
| `BUILD_CUDA` | Build with CUDA support | ON |
| `BUILD_PYTHON` | Build Python API | ON |
| `BUILD_TESTING` | Enable testing | OFF |
| `BUILD_CPP_API` | Build C++ API | OFF |
| `WITH_MLIR` | Build with MLIR support | OFF |
| `WITH_ONEDNN` | Build with OneDNN support | ON |
| `WITH_COCOAPI` | Build with COCO API | ON |
| `THIRD_PARTY_MIRROR` | Mirror for third-party dependencies | "" |

To configure the build with specific options:

```bash
cmake .. -DBUILD_CUDA=ON -DBUILD_TESTING=ON
```

### Pre-configured Cache Files

For convenience, OneFlow provides pre-configured cache files for common build configurations:

- `cmake/caches/ci/cpu.cmake`: CPU-only build for CI
- `cmake/caches/ci/cuda.cmake`: CUDA-enabled build for CI
- `cmake/caches/international/cpu.cmake`: CPU-only build with international mirrors
- `cmake/caches/international/cuda.cmake`: CUDA-enabled build with international mirrors
- `cmake/caches/cn/cpu.cmake`: CPU-only build with China-specific mirrors
- `cmake/caches/cn/cuda.cmake`: CUDA-enabled build with China-specific mirrors

To use a cache file:

```bash
cmake .. -C ../cmake/caches/international/cuda.cmake
```

### Third-Party Dependencies

OneFlow depends on several third-party libraries which are automatically downloaded and built by the build system:

- protobuf
- glog
- googletest
- libjpeg-turbo
- opencv
- eigen
- half
- re2
- json
- flatbuffers
- hwloc
- oneDNN (if enabled)
- CUDA libraries (if CUDA is enabled)

The build system downloads these dependencies from either their original sources or from mirrors specified by the `THIRD_PARTY_MIRROR` option.

Sources: [CMakeLists.txt:1-230](), [cmake/oneflow.cmake:1-240](), [cmake/third_party.cmake:1-100]()

## Build Process Diagram

```mermaid
flowchart TD
    subgraph "Build Process"
        cmake["CMake Configuration"]
        third_party["Build Third-Party Dependencies"]
        proto["Build Protocol Buffers"]
        functional["Generate Functional API"]
        core["Build Core Library"]
        python["Build Python Bindings"]
        test["Build Tests"]
        package["Create Package"]

        cmake --> third_party
        third_party --> proto
        proto --> functional
        functional --> core
        core --> python
        core --> test
        python --> package
    end
```

Sources: [cmake/oneflow.cmake:184-246](), [CMakeLists.txt:219-230]()

## Code Style and Formatting

OneFlow maintains a consistent code style across the codebase. The project uses automated formatting tools to ensure consistency.

### C++ Code Style

OneFlow uses clang-format to automatically format C++ code. The style is defined in the `.clang-format` file at the repository root.

To format C++ code:

```bash
python3 ci/check/run_clang_format.py --source_dir oneflow --fix
```

### Python Code Style

OneFlow uses black for Python code formatting.

To format Python code:

```bash
python3 ci/check/run_py_format.py --source_dir $PWD --fix
```

### CMake Code Style

For CMake files, the codebase uses cmake-format.

To format CMake files:

```bash
python3 ci/check/run_cmake_format.py --source_dir $PWD --fix
```

### License Headers

All source files must have the appropriate license header. The CI system checks for this.

To add missing license headers:

```bash
python3 ci/check/run_license_format.py -i oneflow --fix
python3 ci/check/run_license_format.py -i python --fix
```

Sources: [.github/workflows/test.yml:87-139](), [cmake/oneflow.cmake:133-146]()

## Testing Framework

OneFlow has a comprehensive testing framework to ensure code quality and correctness.

### Test Types

1. **Unit Tests**: Test individual components of the codebase.
2. **Module Tests**: Test specific functionality modules.
3. **Integration Tests**: Test the interaction between different components.
4. **Automated Tests**: Automatically generated tests that compare OneFlow's behavior with PyTorch.

### Running Tests

To run tests locally:

1. **Build with testing enabled**:
   ```bash
   cmake .. -DBUILD_TESTING=ON
   make -j$(nproc)
   ```

2. **Run C++ tests**:
   ```bash
   ./bin/oneflow_testexe
   ```

3. **Run Python tests**:
   ```bash
   source build/source.sh
   python3 -m oneflow.test.modules.test_add
   ```

4. **Run all tests**:
   ```bash
   bash ci/test/1node_op_test.sh
   ```

### Automated Testing Against PyTorch

OneFlow includes an automated testing framework that compares its behavior with PyTorch. This helps ensure API compatibility and identical results.

```python
# Example of using automated testing
from oneflow.test_utils.automated_test_util import *

@autotest(n=5)
def test_example(test_case):
    x = random_tensor().to(float)
    y = random_tensor().to(float)
    z = torch.add(x, y)
    return z
```

This system automatically generates test cases and verifies that OneFlow produces the same results as PyTorch.

Sources: [.github/workflows/test.yml:638-636](), [python/oneflow/test_utils/automated_test_util/torch_flow_dual_object.py:1-200]()

## Testing Architecture

```mermaid
flowchart TD
    subgraph "Testing System"
        unit["C++ Unit Tests"]
        module["Python Module Tests"]
        integration["Integration Tests"]
        automated["Automated Tests vs PyTorch"]
        
        test_runner["Test Runner"]
        ci["CI System"]
        
        unit --> test_runner
        module --> test_runner
        integration --> test_runner
        automated --> test_runner
        
        test_runner --> ci
    end
    
    subgraph "Automated Test Framework"
        generator["Test Case Generator"]
        dual_obj["PyTorch/OneFlow Dual Object"]
        comparator["Result Comparator"]
        
        generator --> dual_obj
        dual_obj --> comparator
    end
```

Sources: [python/oneflow/test_utils/automated_test_util/torch_flow_dual_object.py:64-106](), [.github/workflows/test.yml:638-636]()

## Continuous Integration and Deployment

OneFlow uses GitHub Actions for continuous integration and deployment. The CI system automatically builds and tests the code on multiple platforms and configurations.

### CI Workflow

The CI workflow consists of several jobs:

1. **Check license and format**: Verifies that all files have proper license headers and code formatting.
2. **Static analysis**: Performs static code analysis to catch potential issues.
3. **Build**: Builds OneFlow in various configurations (CPU, CUDA, Debug, Release).
4. **Test**: Runs tests on the built artifacts.
5. **Release**: Builds and publishes release packages.

### Build Matrix

The CI system builds OneFlow with different configurations:

| Configuration | Description |
|---------------|-------------|
| CPU | Build without CUDA support |
| CUDA | Build with CUDA support |
| Debug | Debug build with debugging symbols |
| Release | Optimized release build |
| ASAN/UBSAN | Build with address and undefined behavior sanitizers |
| TSAN | Build with thread sanitizer |

### Release Process

OneFlow releases are automatically built and published by the CI system. The release process includes:

1. Building OneFlow for different platforms and Python versions
2. Running tests to ensure quality
3. Creating wheel packages
4. Publishing the packages to PyPI

### Local Testing Before Push

Before pushing code, it's recommended to run the same checks locally that the CI system will run:

```bash
# Check formatting
python3 ci/check/run_clang_format.py --source_dir oneflow
python3 ci/check/run_py_format.py --source_dir python
python3 ci/check/run_cmake_format.py --source_dir $PWD

# Check license headers
python3 ci/check/run_license_format.py -i oneflow -c
python3 ci/check/run_license_format.py -i python -c

# Run tests
bash ci/test/1node_op_test.sh
```

Sources: [.github/workflows/test.yml:1-636](), [.github/workflows/release.yml:1-253](), [.github/workflows/simple.yml:1-228]()

## CI/CD Pipeline Diagram

```mermaid
flowchart TD
    PR["Pull Request"]
    checkFormat["Check Format & License"]
    staticAnalysis["Static Analysis"]
    buildMatrix["Build Matrix"]
    testSuite["Test Suite"]
    release["Release"]
    
    PR --> checkFormat
    checkFormat --> staticAnalysis
    staticAnalysis --> buildMatrix
    buildMatrix --> testSuite
    
    subgraph "Build Matrix"
        buildCPU["Build CPU"]
        buildCUDA["Build CUDA"]
        buildASAN["Build ASAN/UBSAN"]
        buildTSAN["Build TSAN"]
    end
    
    subgraph "Test Suite"
        testCPU["Test CPU"]
        testCUDA["Test CUDA"]
        testDistr["Test Distributed"]
    end
    
    merge["Merge to Master"]
    testSuite --> merge
    merge --> release
    
    classDef critical fill:#f9f,stroke:#333,stroke-width:1px;
    class checkFormat,testSuite critical;
```

Sources: [.github/workflows/test.yml:32-636](), [.github/workflows/release.yml:50-252]()

## Contributing Workflow

To contribute to OneFlow, follow these steps:

1. **Fork the repository**: Create your own fork of the repository on GitHub.

2. **Clone your fork**: 
   ```bash
   git clone https://github.com/yourusername/oneflow.git
   ```

3. **Set up the development environment**: Follow the instructions in the "Environment Setup" section.

4. **Create a feature branch**:
   ```bash
   git checkout -b feature/my-new-feature
   ```

5. **Make your changes**: Implement your feature or bug fix.

6. **Format your code**:
   ```bash
   python3 ci/check/run_clang_format.py --source_dir oneflow --fix
   python3 ci/check/run_py_format.py --source_dir python --fix
   ```

7. **Run tests locally**:
   ```bash
   bash ci/test/1node_op_test.sh
   ```

8. **Commit your changes**:
   ```bash
   git commit -am "Add my new feature"
   ```

9. **Push to your fork**:
   ```bash
   git push origin feature/my-new-feature
   ```

10. **Create a pull request**: Go to the OneFlow repository and create a new pull request from your feature branch.

11. **Address review feedback**: Make changes as requested by reviewers.

12. **Merge**: Once approved, your pull request will be merged into the main codebase.

### Pull Request Guidelines

- Follow the code style guidelines
- Write tests for new features
- Keep pull requests focused on a single change
- Update documentation as needed
- Make sure all tests pass in CI

Sources: [README.md:166-212](), [.github/workflows/test.yml:78-139]()

## Troubleshooting

Here are solutions to common development issues:

### Build Issues

| Issue | Solution |
|-------|----------|
| 'libunwind.h' not found | Add CMake argument `-DWITH_UNWIND=OFF` or install libunwind |
| CUDNN initialization errors | Ensure CUDA and cuDNN are properly installed and compatible |
| Compiler version errors | Ensure you're using a supported compiler (GCC 9+, Clang 5+, or Apple Clang 12+) |
| Out of memory during build | Reduce parallel compilation with `-j` option or add more swap space |

### Test Issues

| Issue | Solution |
|-------|----------|
| Tests failing with CUDA errors | Check CUDA driver and toolkit compatibility |
| Tests failing with memory errors | Run tests with sanitizers enabled to detect memory issues |
| Tests failing in CI but passing locally | Ensure your local environment matches the CI environment |

### Common Runtime Errors

| Error | Solution |
|-------|----------|
| `CUDA_ERROR_ILLEGAL_ADDRESS` | Check for null pointer accesses in CUDA kernels |
| `CUDA_ERROR_OUT_OF_MEMORY` | Reduce batch size or model size to fit in GPU memory |
| `CUDA_ERROR_LAUNCH_FAILED` | Check for errors in CUDA kernel code |

### Getting Help

If you encounter issues not covered here:

1. Search existing GitHub issues
2. Ask for help in the community channels listed in the README
3. File a new issue with detailed information about your problem

Sources: [docs/source/troubleshooting.md:1-15](), [README.md:166-212](), [oneflow/core/job/env_global_objects_scope.cpp:62-304]()

## Development Environment Diagram

```mermaid
flowchart TD
    subgraph "Development Environment"
        source["Source Code"]
        build["Build System (CMake)"]
        test["Test Framework"]
        format["Code Formatting Tools"]
        
        source --> build
        build --> test
        source --> format
        format --> source
    end
    
    subgraph "CI Environment"
        github["GitHub Actions"]
        buildMatrix["Build Matrix"]
        testRunner["Test Runner"]
        
        github --> buildMatrix
        buildMatrix --> testRunner
    end
    
    subgraph "Deployment"
        release["Release Build"]
        package["Package (Wheel)"]
        pypi["PyPI"]
        
        release --> package
        package --> pypi
    end
    
    source --> github
    testRunner --> source
```

Sources: [.github/workflows/test.yml:1-50](), [cmake/oneflow.cmake:13-150](), [CMakeLists.txt:68-120]()

## Additional Resources

- **GitHub Repository**: [https://github.com/Oneflow-Inc/oneflow](https://github.com/Oneflow-Inc/oneflow)
- **Documentation**: [http://docs.oneflow.org/](http://docs.oneflow.org/)
- **API Reference**: [https://oneflow.readthedocs.io/en/master/](https://oneflow.readthedocs.io/en/master/)

For specific development topics, see:
- [Architecture](#2) - Overview of OneFlow's architecture
- [Tensor System](#3) - Details of the tensor system
- [Operator System](#4) - Details of the operator system
- [Neural Networks](#5) - Neural network capabilities
- [Build System and CI/CD](#6) - More on the build system and CI/CD

Sources: [README.md:176-181]()

---

