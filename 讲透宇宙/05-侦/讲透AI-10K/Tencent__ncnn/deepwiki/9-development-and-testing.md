<!-- source: DeepWiki mcp.deepwiki.com · repo Tencent/ncnn · page 9 Development and Testing · fetched 2026-11-19 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/android.yml](.github/workflows/android.yml)
- [.github/workflows/compare-binary-size-pr-comment.yml](.github/workflows/compare-binary-size-pr-comment.yml)
- [.github/workflows/compare-binary-size.yml](.github/workflows/compare-binary-size.yml)
- [.github/workflows/esp32.yml](.github/workflows/esp32.yml)
- [.github/workflows/harmonyos.yml](.github/workflows/harmonyos.yml)
- [.github/workflows/ios.yml](.github/workflows/ios.yml)
- [.github/workflows/linux-aarch64.yml](.github/workflows/linux-aarch64.yml)
- [.github/workflows/linux-arm.yml](.github/workflows/linux-arm.yml)
- [.github/workflows/linux-mips.yml](.github/workflows/linux-mips.yml)
- [.github/workflows/linux-mips64.yml](.github/workflows/linux-mips64.yml)
- [.github/workflows/linux-ppc64.yml](.github/workflows/linux-ppc64.yml)
- [.github/workflows/linux-x64-cpu-clang.yml](.github/workflows/linux-x64-cpu-clang.yml)
- [.github/workflows/linux-x64-cpu-gcc.yml](.github/workflows/linux-x64-cpu-gcc.yml)
- [.github/workflows/linux-x64-gpu-clang.yml](.github/workflows/linux-x64-gpu-clang.yml)
- [.github/workflows/linux-x64-gpu-gcc.yml](.github/workflows/linux-x64-gpu-gcc.yml)
- [.github/workflows/linux-x86-cpu-clang.yml](.github/workflows/linux-x86-cpu-clang.yml)
- [.github/workflows/linux-x86-cpu-gcc.yml](.github/workflows/linux-x86-cpu-gcc.yml)
- [.github/workflows/mac-catalyst.yml](.github/workflows/mac-catalyst.yml)
- [.github/workflows/macos.yml](.github/workflows/macos.yml)
- [.github/workflows/pnnx.yml](.github/workflows/pnnx.yml)
- [.github/workflows/python.yml](.github/workflows/python.yml)
- [.github/workflows/release-python.yml](.github/workflows/release-python.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/test-coverage.yml](.github/workflows/test-coverage.yml)
- [.github/workflows/tvos.yml](.github/workflows/tvos.yml)
- [.github/workflows/visionos.yml](.github/workflows/visionos.yml)
- [.github/workflows/watchos.yml](.github/workflows/watchos.yml)
- [.github/workflows/web-assembly.yml](.github/workflows/web-assembly.yml)
- [.github/workflows/windows-arm.yml](.github/workflows/windows-arm.yml)
- [.github/workflows/windows.yml](.github/workflows/windows.yml)
- [toolchains/esp32.toolchain.cmake](toolchains/esp32.toolchain.cmake)
- [tools/pnnx/tests/onnx/test_transformers_funnel_attention.py](tools/pnnx/tests/onnx/test_transformers_funnel_attention.py)

</details>



This document provides an overview of ncnn's development practices and testing infrastructure. It covers the testing framework, continuous integration pipelines, and development workflows for contributors. For detailed information about specific topics, see:
- Testing framework and test types: [Testing Framework](#9.1)
- CI/CD workflows and automation: [CI/CD Pipeline](#9.2)
- Release automation and packaging: [Release Process](#9.3)

## Purpose and Scope

ncnn maintains a comprehensive testing infrastructure to ensure correctness across diverse platforms, architectures, and hardware configurations. The development workflow emphasizes:

- **Multi-platform validation**: Native testing on Linux, Windows, macOS, Android, iOS, HarmonyOS, and WebAssembly [.github/workflows/harmonyos.yml:1-5](), [.github/workflows/web-assembly.yml:1-5]().
- **Cross-architecture coverage**: Testing ARM (v7, v8.x variants), x86 (SSE2 through AVX-512VNNI), RISC-V, LoongArch, POWER, and MIPS architectures [.github/workflows/test-coverage.yml:74-79](), [.github/workflows/linux-mips.yml:1-5]().
- **Hardware acceleration testing**: Both real GPU hardware (NVIDIA T4) and software Vulkan renderers (SwiftShader, llvmpipe) [.github/workflows/test-coverage.yml:30-31](), [.github/workflows/linux-x64-gpu-gcc.yml:47-52]().
- **Code quality enforcement**: Coverage tracking with `lcov`, sanitizer checks (ASAN), binary size monitoring, and cross-compiler validation [.github/workflows/test-coverage.yml:49-56](), [.github/workflows/linux-x64-cpu-gcc.yml:87-95](), [.github/workflows/compare-binary-size.yml:1-5]().

## Testing Infrastructure Overview

ncnn's test suite consists of multiple test types organized under `tests/`. These tests utilize a utility library `ncnntestutil` which provides common testing functions.

| Test Category | Purpose | Examples |
|---------------|---------|----------|
| **Layer tests** | Validate individual layer implementations against reference | `test_convolution.cpp`, `test_batchnorm.cpp` |
| **Architecture tests** | Test specialized SIMD paths | `test_convolution_arm`, `test_convolution_x86` |
| **Integration tests** | End-to-end model inference validation | `test_squeezenet` |
| **Quantization tests** | Validate low-precision arithmetic | `test_quantize`, `test_requantize` |

All tests follow a common pattern:
1. Build the test with CMake option `-DNCNN_BUILD_TESTS=ON` [.github/workflows/test-coverage.yml:43]().
2. Execute via CTest: `ctest --output-on-failure -j <parallel_count>` [.github/workflows/test-coverage.yml:48]().
3. Tests compare optimized implementations (CPU SIMD or Vulkan GPU) against a "naive" reference implementation.

**Sources:** [.github/workflows/test-coverage.yml:43-48](), [.github/workflows/linux-x64-cpu-gcc.yml:49-52]()

### Test Execution Flow

**Test Execution and Validation Pipeline**

```mermaid
graph TB
    CTest["ctest command<br/>from build/ directory"]
    Discover["Test Discovery<br/>ncnn_add_test / ncnn_add_layer_test"]
    Loader{"Executable Loader<br/>Needed?"}
    
    CTest --> Discover
    Discover --> Loader
    
    Loader -->|"Native execution"| NativeRun["./tests/test_convolution"]
    Loader -->|"Cross-architecture"| EmulRun["$TESTS_EXECUTABLE_LOADER<br/>qemu-aarch64-static / sde64"]
    
    subgraph "Test Binary Execution"
        NativeRun --> CPUDetect["Runtime CPU Dispatch<br/>AVX2 / NEON / RVV"]
        EmulRun --> CPUDetect
        
        CPUDetect --> LayerSelect["ncnn::create_layer()"]
        LayerSelect --> TestImpl["testutil.cpp<br/>RandomMat() / CompareMat()"]
        
        TestImpl --> Reference["Naive Implementation<br/>Reference C++ code"]
        TestImpl --> Optimized["Optimized Path<br/>SIMD or Vulkan layers"]
        
        Reference --> Compare["CompareMat(a, b, epsilon)"]
        Optimized --> Compare
        
        Compare -->|"Pass"| Success["return 0"]
        Compare -->|"Fail"| Failure["fprintf stderr<br/>return 1"]
    end
    
    Success --> Report["CTest aggregates results"]
    Failure --> Report
```

**Sources:** [.github/workflows/test-coverage.yml:48-56](), [.github/workflows/test-coverage.yml:181-185](), [.github/workflows/web-assembly.yml:54-76]()

## CI/CD Architecture

ncnn uses GitHub Actions for continuous integration with self-hosted and GitHub-hosted runners. The CI system validates every pull request and push to master across platforms.

### Workflow Organization

**CI/CD Workflow Structure and Job Dependencies**

```mermaid
graph TB
    subgraph "test-coverage.yml"
        CovGPU["linux-gcc-gpu-t4<br/>runs-on: [self-hosted, linux, t4]"]
        CovX64["linux-gcc-x64<br/>runs-on: [self-hosted, linux, ubuntu25]"]
        CovSDE["linux-gcc-x64-sde<br/>matrix: hsw/adl/arl/spr"]
        CovSimp["linux-gcc-x64-simplestl-simplemath"]
    end
    
    subgraph "Platform-Specific Workflows"
        LinuxGPU["linux-x64-gpu-gcc.yml / linux-x64-gpu-clang.yml"]
        Windows["windows.yml<br/>matrix: vs2015 to vs2022"]
        PNNX["pnnx.yml<br/>PyTorch/ONNX conversion tests"]
        Size["compare-binary-size.yml<br/>libncnn.so footprint tracking"]
    end
    
    subgraph "Quality Reporting"
        CodeCov["codecov/codecov-action@v6<br/>token: CODECOV_TOKEN"]
        TestResults["ctest --output-on-failure"]
    end
    
    CovGPU --> CodeCov
    CovX64 --> CodeCov
    CovSDE --> CodeCov
    CovSimp --> CodeCov
    
    LinuxGPU --> TestResults
    Windows --> TestResults
    PNNX --> TestResults
    Size --> TestResults
```

**Sources:** [.github/workflows/test-coverage.yml:30-185](), [.github/workflows/linux-x64-gpu-gcc.yml:40-128](), [.github/workflows/windows.yml:40-173](), [.github/workflows/pnnx.yml:32-67](), [.github/workflows/compare-binary-size.yml:44-92]()

### Key Workflow Jobs

The `test-coverage.yml` workflow provides the most comprehensive validation:

| Job | Runner | Key Features |
|-----|--------|--------------|
| `linux-gcc-gpu-t4` | `[self-hosted, linux, t4]` | Real NVIDIA T4 GPU validation with `-DNCNN_VULKAN=ON` [.github/workflows/test-coverage.yml:43]() |
| `linux-gcc-x64` | `[self-hosted, linux, ubuntu25]` | Matrix testing for `SSE2`, `AVX`, `AVX2`, `AVX512` [.github/workflows/test-coverage.yml:74-79]() |
| `linux-gcc-x64-sde` | `[self-hosted, linux, ubuntu25]` | Emulates future CPUs using Intel SDE (`SDE_PATH`) [.github/workflows/test-coverage.yml:185]() |
| `linux-gcc-x64-simplestl-simplemath` | `[self-hosted, linux, ubuntu25]` | Validates `-DNCNN_SIMPLESTL=ON` and `-DNCNN_SIMPLEMATH=ON` [.github/workflows/test-coverage.yml:158-159]() |

**Sources:** [.github/workflows/test-coverage.yml:30-194]()

## Code Coverage Collection

ncnn collects code coverage using `lcov` and uploads results to Codecov. The coverage build uses specific compiler flags enabled by `-DNCNN_COVERAGE=ON`.

```mermaid
graph TB
    Build["cmake -DNCNN_COVERAGE=ON<br/>-DCMAKE_BUILD_TYPE=debug"]
    Compile["cmake --build ."]
    Test["ctest --output-on-failure"]
    
    Build --> Compile
    Compile --> Test
    
    Test --> Collect["lcov -d ./src -c -o lcov.info"]
    
    Collect --> Filter["lcov -r lcov.info '/usr/*'<br/>-r '*/build/*'"]
    Filter --> Upload["codecov/codecov-action@v6"]
```

**Sources:** [.github/workflows/test-coverage.yml:49-65](), [.github/workflows/test-coverage.yml:103-109](), [.github/workflows/test-coverage.yml:133-147]()

## Cross-Architecture and GPU Testing

### Intel SDE and QEMU
ncnn validates newer instruction sets (like AVX-512 VNNI) using Intel SDE [.github/workflows/test-coverage.yml:181-194](). For other architectures, toolchains like `arm-linux-gnueabihf` or `aarch64-linux-gnu` are used for cross-compilation validation and binary size tracking [.github/workflows/compare-binary-size.yml:42-49]().

### Vulkan and SwiftShader
GPU testing is performed on real hardware (T4) and via **SwiftShader**, a software Vulkan implementation. CI workflows build SwiftShader from source, then set `VK_ICD_FILENAMES` to point to the SwiftShader ICD for `ctest` execution [.github/workflows/linux-x64-gpu-gcc.yml:47-80]().

**Sources:** [.github/workflows/linux-x64-gpu-gcc.yml:47-80](), [.github/workflows/test-coverage.yml:181-194](), [.github/workflows/compare-binary-size.yml:42-49]()

## Release Process

The release process is automated via GitHub Actions and triggered by tags [.github/workflows/release.yml:3-5]().

1. **Python Wheels**: Built using `cibuildwheel` for 32+ variants across Linux (manylinux/musllinux), Windows (x86/AMD64/ARM64), and macOS (Intel/Apple Silicon) [.github/workflows/release-python.yml:50-67]().
2. **Native Libraries**: Packaged for platforms including Ubuntu, macOS, iOS, Android, watchOS, and Windows [.github/workflows/release.yml:56-189](). Fat libraries are created for Apple platforms using `lipo` [.github/workflows/release.yml:156-159]().
3. **PNNX**: Binaries are built with LibTorch, TorchVision, and ONNXRuntime dependencies [.github/workflows/pnnx.yml:68-376]().

**Sources:** [.github/workflows/release.yml:1-189](), [.github/workflows/release-python.yml:1-155](), [.github/workflows/pnnx.yml:1-376]()

---

