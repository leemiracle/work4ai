<!-- source: DeepWiki mcp.deepwiki.com · repo google/XNNPACK · page 6 Testing Framework · fetched 2026-11-17 -->

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/on-pr-merge-to-master.yml](.github/workflows/on-pr-merge-to-master.yml)
- [bench/gemm-benchmark.h](bench/gemm-benchmark.h)
- [cmake/x64_arm64.toolchain](cmake/x64_arm64.toolchain)
- [scripts/build-windows-arm64.cmd](scripts/build-windows-arm64.cmd)
- [scripts/build-windows-x64.cmd](scripts/build-windows-x64.cmd)
- [scripts/build-windows-x86.cmd](scripts/build-windows-x86.cmd)
- [src/qs8-gemm/c4-hvx.c.in](src/qs8-gemm/c4-hvx.c.in)
- [src/qs8-igemm/c4-hvx.c.in](src/qs8-igemm/c4-hvx.c.in)
- [src/qs8-qc8w-gemm/gen/qs8-qc8w-gemm-1x32c4-minmax-fp32-hvx.c](src/qs8-qc8w-gemm/gen/qs8-qc8w-gemm-1x32c4-minmax-fp32-hvx.c)
- [src/qs8-qc8w-gemm/gen/qs8-qc8w-gemm-4x32c4-minmax-fp32-hvx.c](src/qs8-qc8w-gemm/gen/qs8-qc8w-gemm-4x32c4-minmax-fp32-hvx.c)
- [src/qs8-qc8w-gemm/gen/qs8-qc8w-gemm-8x32c4-minmax-fp32-hvx.c](src/qs8-qc8w-gemm/gen/qs8-qc8w-gemm-8x32c4-minmax-fp32-hvx.c)
- [src/qs8-qc8w-igemm/gen/qs8-qc8w-igemm-1x32c4-minmax-fp32-hvx.c](src/qs8-qc8w-igemm/gen/qs8-qc8w-igemm-1x32c4-minmax-fp32-hvx.c)
- [src/qs8-qc8w-igemm/gen/qs8-qc8w-igemm-4x32c4-minmax-fp32-hvx.c](src/qs8-qc8w-igemm/gen/qs8-qc8w-igemm-4x32c4-minmax-fp32-hvx.c)
- [src/qs8-qc8w-igemm/gen/qs8-qc8w-igemm-8x32c4-minmax-fp32-hvx.c](src/qs8-qc8w-igemm/gen/qs8-qc8w-igemm-8x32c4-minmax-fp32-hvx.c)
- [src/xnnpack/simd/f16-avx512fp16.h](src/xnnpack/simd/f16-avx512fp16.h)
- [src/xnnpack/simd/f16-neonfp16arith.h](src/xnnpack/simd/f16-neonfp16arith.h)
- [src/xnnpack/simd/f16-scalar.h](src/xnnpack/simd/f16-scalar.h)
- [src/xnnpack/simd/f32-avx.h](src/xnnpack/simd/f32-avx.h)
- [src/xnnpack/simd/f32-avx2.h](src/xnnpack/simd/f32-avx2.h)
- [src/xnnpack/simd/f32-fma3.h](src/xnnpack/simd/f32-fma3.h)
- [test/gemm-microkernel-tester.cc](test/gemm-microkernel-tester.cc)
- [test/gemm-microkernel-tester.h](test/gemm-microkernel-tester.h)
- [test/simd/f16-simd-avx512fp16.cc](test/simd/f16-simd-avx512fp16.cc)
- [test/simd/f16-simd-neonfp16arith.cc](test/simd/f16-simd-neonfp16arith.cc)
- [test/simd/f16-simd-scalar.cc](test/simd/f16-simd-scalar.cc)
- [test/simd/f16-simd.cc.in](test/simd/f16-simd.cc.in)
- [test/simd/f32-simd.cc](test/simd/f32-simd.cc)
- [tools/generate-gemm-test.py](tools/generate-gemm-test.py)

</details>



This page documents the comprehensive testing framework used within XNNPACK to ensure correctness and performance across different platforms, architectures, and data types. The testing framework is designed to validate the various neural network operators implemented in XNNPACK, with particular emphasis on the microkernel implementations that provide architecture-specific optimizations.

## Overview of the Testing Framework

XNNPACK's testing framework is built around two key components:
1. **Test generators** - Python scripts that create parametrized C++ test files
2. **Test harnesses** - C++ classes that perform thorough validation of operator implementations

The framework is integrated with both GitHub Actions for continuous integration and local test runners to ensure correctness across a wide range of platforms, from mobile ARM devices to x86 servers.

```mermaid
flowchart TD
    subgraph "Test Generation"
        PY["Python Generators\n(tools/*.py)"] --> |"Generate"| TEST["Generated Test Files\n(test/*.cc)"]
    end
    
    subgraph "Test Execution"
        TEST --> |"Compile and Run"| RESULT["Test Results"]
        TESTER["Test Harnesses\n(test/*-tester.h)"] --> TEST
    end
    
    subgraph "Build & CI System"
        CI["GitHub Actions\n(.github/workflows)"] --> |"Triggers"| BUILD["Build System\n(CMake/Bazel)"]
        BUILD --> |"Executes"| TEST
    end
    
    subgraph "Architecture Support"
        CPU["CPU Architecture Detection"] --> TEST
        ISA["Instruction Set\nAvailability Checks"] --> TEST
    end
```

Sources:
- [.github/workflows/build.yml:1-586]()
- [tools/generate-gemm-test.py:1-690]()
- [test/gemm-microkernel-tester.h:1-519]()

## Test Generation System

XNNPACK uses Python scripts to automatically generate test files. These generators create comprehensive test suites that cover a wide range of parameters and edge cases for each operator implementation.

```mermaid
flowchart LR
    subgraph "Test Generation System"
        SP["Template Specs\n(YAML Files)"] --> GEN["Generator Script\n(tools/generate-*.py)"]
        TEMPL["Code Templates\n(*.cc.in)"] --> GEN
        
        GEN --> |"Generate"| TEST["Generated Tests\n(test/*.cc)"]
        
        GEN --> |"Generate"| BENCH["Generated Benchmarks\n(bench/*.cc)"]
    end
    
    subgraph "Test Parameters"
        PARAMS["Test Parameters:\n- Matrix Dimensions\n- Data Types\n- Kernel Sizes\n- Edge Cases"] --> GEN
    end
```

The test generation process typically involves:

1. Template specifications in YAML format
2. Code templates with parametrization placeholders
3. Python generator scripts that combine the above to create test files

For example, the GEMM test generator creates tests for different:
- Matrix dimensions (M, N, K)
- Block sizes and kernel dimensions
- Data types (fp32, fp16, int8, etc.)
- Quantization parameters
- Activation functions

Sources:
- [tools/generate-gemm-test.py:1-600]()
- [src/qs8-gemm/c4-hvx.c.in:1-62]()

### Example of Test Generation

The GEMM test generator creates comprehensive test cases for each microkernel implementation:

```python
# Example of how test cases are created (simplified)
gemm_tests.push_back(GemmTestParams(
    "k_eq_" + kbs,                 # Test name
    tester.clone()                 # Clone the tester
        .m(mr).n(nr).k(k_block)    # Set dimensions
        .b_zero_point(8)           # Set quantization parameters
    , test_func, isa_check));      # Set test function and ISA check
```

This approach ensures consistent test coverage across all implementations.

Sources:
- [tools/generate-gemm-test.py:144-152]()
- [tools/generate-gemm-test.py:166-176]()

## Microkernel Testing Architecture

XNNPACK's microkernel testing is centered around specialized tester classes like `GemmMicrokernelTester`, which provide a structured way to validate each implementation against a reference.

```mermaid
classDiagram
    class GemmMicrokernelTester {
        +size_t mr()
        +size_t nr()
        +size_t kr()
        +size_t m()
        +size_t n()
        +size_t k()
        +Test(gemm_ukernel_fn, init_params, pack)
        -Generate reference outputs()
        -Compare results()
    }
    
    class GemmTest {
        +SetUp()
        +Test()
    }
    
    class GemmTestParams {
        +std::string test_name
        +GemmMicrokernelTester tester
        +std::function test_func
        +std::function isa_check
    }
    
    GemmTest --> GemmTestParams : uses
    GemmTestParams --> GemmMicrokernelTester : contains
```

The microkernel testing workflow generally follows these steps:

1. Setup test parameters (dimensions, data types, etc.)
2. Generate input data (using controlled random generation)
3. Run the reference implementation to get "expected" results
4. Run the optimized implementation being tested
5. Compare results and validate within tolerance limits

Sources:
- [test/gemm-microkernel-tester.h:28-386]()
- [test/gemm-microkernel-tester.cc:29-96]()

## Test Execution Process

When a test is executed, it goes through a comprehensive verification process:

```mermaid
flowchart TD
    subgraph "Test Execution Process"
        SETUP["Setup Test Parameters"] --> GEN["Generate Input Data"]
        GEN --> REF["Run Reference Implementation"]
        GEN --> OPT["Run Optimized Implementation"]
        REF --> COMP["Compare Results"]
        OPT --> COMP
        COMP --> |"Within Tolerance?"| PASS["Pass"]
        COMP --> |"Exceeds Tolerance?"| FAIL["Fail"]
    end
    
    subgraph "Input Generation"
        RAND["Controlled Random Generation\n(ReplicableRandomDevice)"] --> |"Feeds"| GEN
    end
    
    subgraph "Result Verification"
        TOL["Tolerance Calculation\nBased on Computation Complexity"] --> COMP
    end
```

The testing framework applies appropriate tolerances based on:
- The numerical precision of the data type
- The complexity of the computation
- The specific architectural features (e.g., FMA operations)

Sources:
- [test/gemm-microkernel-tester.cc:98-113]()
- [test/gemm-microkernel-tester.cc:123-296]()

### Testing Data Generation

XNNPACK uses controlled random data generation to thoroughly test implementations:

```cpp
// Example of input data generation (simplified)
xnnpack::ReplicableRandomDevice rng;
auto f32rng = std::bind(std::uniform_real_distribution<float>(-1.f, 1.f),
                         std::ref(rng));
std::generate(input.begin(), input.end(), std::ref(f32rng));
```

The framework uses `ReplicableRandomDevice` to ensure that tests are reproducible while still covering a wide range of input values.

Sources:
- [test/gemm-microkernel-tester.cc:128-131]()
- [test/gemm-microkernel-tester.cc:331-334]()

## Cross-Platform Testing Infrastructure

XNNPACK's testing framework runs on a wide variety of platforms and architectures through GitHub Actions:

```mermaid
flowchart TD
    subgraph "Cross-Platform Testing"
        GHA["GitHub Actions"] --> |"Builds & Tests"| PLAT["Multiple Platforms"]
        
        PLAT --> X86["x86/x64\n(Windows/Linux/macOS)"]
        PLAT --> ARM["ARM\n(32/64-bit)"]
        PLAT --> RISCV["RISC-V"]
        PLAT --> ANDROID["Android"]
        PLAT --> IOS["iOS"]
        
        subgraph "Build Systems"
            CMAKE["CMake"] --> |"Builds"| TESTS["Test Executables"]
            BAZEL["Bazel"] --> |"Builds"| TESTS
        end
        
        X86 & ARM & RISCV & ANDROID & IOS --> |"Run"| TESTS
    end
```

Each platform runs tests for the relevant architecture-specific implementations:

| Platform | Architectures Tested | Examples |
|----------|----------------------|----------|
| Linux x86_64 | x86, x86_64, SSE, AVX, AVX2, AVX512 | cmake-linux-x86_64, bazel-linux-x86_64-clang-18 |
| Linux ARM | AArch32, AArch64, NEON, SVE | cmake-linux-aarch64, cmake-linux-armhf |
| Windows | x86, x64, ARM64 | cmake-windows-x64, cmake-windows-arm64 |
| Android | ARM32, ARM64, x86 | cmake-android |
| iOS | ARM64, x86_64 simulator | cmake-ios-arm64, cmake-ios-x86_64 |
| RISC-V | RV64GC, Vector extensions | cmake-linux-riscv64, cmake-linux-riscv64-rvv |

Sources:
- [.github/workflows/build.yml:22-75]()
- [.github/workflows/build.yml:106-189]()
- [.github/workflows/build.yml:274-307]()

## Microkernel Test Implementation

The actual test implementations thoroughly verify microkernels by comparing against reference implementations:

```mermaid
flowchart TD
    subgraph "Microkernel Test Process"
        PARAMS["Set Test Parameters"] --> BUFFER["Allocate Buffers"]
        BUFFER --> GENIN["Generate Inputs"]
        GENIN --> PACKW["Pack Weights\n(if needed)"]
        PACKW --> REFCOMP["Compute Reference Output"]
        REFCOMP --> RUNMK["Run Microkernel Implementation"]
        RUNMK --> VERIFY["Verify Results\nWithin Tolerance"]
    end
    
    subgraph "Tolerance Handling"
        PREC["Numerical Precision"] --> TOL["Tolerance Calculation"]
        DEPTH["Computation Depth"] --> TOL
        TOL --> VERIFY
    end
```

For example, in GEMM testing:

1. Matrices A, B, and output buffer C are allocated
2. Random input values are generated
3. Weights are packed in the format expected by the microkernel
4. Reference computation performs the matrix multiplication
5. The microkernel is executed with the same input
6. Results are compared within appropriate tolerance

Sources:
- [test/gemm-microkernel-tester.cc:470-570]()
- [test/gemm-microkernel-tester.cc:123-296]()

### Testing Parameter Variations

Tests systematically vary parameters to ensure comprehensive coverage:

```cpp
// Example of parameter variations in test generation
gemm_tests.push_back(GemmTestParams(
    "k_eq_" + kbs + "_subtile",      // Test name for small dimensions
    tester.clone()
        .k(k_block)                  // Fixed K dimension
        .b_zero_point(8)             // Fixed quantization parameter
    , test_func, isa_check)
    .loop_n(1, nr)                   // Loop N from 1 to nr
    .loop_m(1, mr));                 // Loop M from 1 to mr
```

Common parameter variations include:
- Input/output dimensions (particularly handling edge cases)
- Stride values for memory layout testing
- Zero points for quantized operations
- Activation min/max values

Sources:
- [tools/generate-gemm-test.py:166-176]()
- [tools/generate-gemm-test.py:187-196]()
- [tools/generate-gemm-test.py:293-304]()

## Instruction Set Architecture Testing

The framework includes mechanisms to detect available instruction sets and appropriately skip tests on unsupported platforms:

```cpp
// Example of ISA check in test execution
if (params.isa_check) {
  params.isa_check();
  if (IsSkipped()) {
    return;
  }
}
```

This ensures that architecture-specific optimizations are only tested on platforms that support them.

Sources:
- [test/gemm-microkernel-tester.cc:35-40]()
- [tools/generate-gemm-test.py:617-622]()

## Integration with CI/CD

XNNPACK's testing framework is deeply integrated with the CI/CD pipeline through GitHub Actions:

```mermaid
flowchart LR
    subgraph "CI/CD Integration"
        PR["Pull Request"] --> GHWF["GitHub Workflow\n(.github/workflows)"]
        GHWF --> |"Triggers"| TEST["Run Tests"]
        TEST --> |"Success"| MERGE["Can Merge"]
        TEST --> |"Failure"| FIX["Needs Fix"]
        
        MERGE --> MASTER["Merge to Master"]
        MASTER --> CACHE["Update Build Caches\n(on-pr-merge-to-master.yml)"]
    end
```

The testing framework runs on every pull request and updates build caches on merges to master.

Sources:
- [.github/workflows/build.yml:1-586]()
- [.github/workflows/on-pr-merge-to-master.yml:1-14]()

## Benchmarking Integration

The testing framework is closely tied to the benchmarking system, which uses the same infrastructure to measure performance:

```cpp
void GEMMBenchmark(benchmark::State& state, xnn_qs8_gemm_minmax_ukernel_fn gemm,
                   xnn_init_qs8_conv_minmax_params_fn init_params,
                   xnn_pack_qs8_gemm_fn pack, size_t mr, size_t nr, size_t kr,
                   size_t sr, benchmark::utils::IsaCheckFunction isa_check);
```

Test generators often create both test and benchmark files from the same template.

Sources:
- [bench/gemm-benchmark.h:22-26]()
- [tools/generate-gemm-test.py:87-112]()

## Conclusion

XNNPACK's testing framework provides comprehensive validation of neural network operators across many platforms and architectures. It combines:

1. Automated test generation to ensure consistent test coverage
2. Thorough parameter space exploration to catch edge cases
3. Cross-platform execution to validate architecture-specific optimizations
4. Precise tolerance handling for different numerical precisions
5. Deep integration with CI/CD to prevent regressions

This framework is essential for maintaining the high performance and correctness guarantees of XNNPACK across its supported platforms.

---

