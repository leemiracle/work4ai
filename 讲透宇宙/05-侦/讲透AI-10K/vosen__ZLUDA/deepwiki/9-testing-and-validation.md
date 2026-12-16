<!-- source: DeepWiki mcp.deepwiki.com · repo vosen/ZLUDA · page 9 Testing and Validation · fetched 2026-11-19 -->

# Testing and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/nightly_tests.yml](.github/workflows/nightly_tests.yml)
- [.github/workflows/pr_master.yml](.github/workflows/pr_master.yml)
- [.github/workflows/push_master.yml](.github/workflows/push_master.yml)
- [.github/workflows/rocm_setup_run.sh](.github/workflows/rocm_setup_run.sh)
- [.github/workflows/trigger_nightly_tests.yml](.github/workflows/trigger_nightly_tests.yml)
- [ptx/src/pass/insert_post_saturation.rs](ptx/src/pass/insert_post_saturation.rs)
- [ptx/src/pass/instruction_mode_to_global_mode/mod.rs](ptx/src/pass/instruction_mode_to_global_mode/mod.rs)
- [ptx/src/pass/llvm/emit.rs](ptx/src/pass/llvm/emit.rs)
- [ptx/src/pass/test/expand_operands/vector_extract.ptx](ptx/src/pass/test/expand_operands/vector_extract.ptx)
- [ptx/src/pass/test/insert_implicit_conversions/default.ptx](ptx/src/pass/test/insert_implicit_conversions/default.ptx)
- [ptx/src/pass/test/insert_implicit_conversions/default_reg_b32_reg_f16x2.ptx](ptx/src/pass/test/insert_implicit_conversions/default_reg_b32_reg_f16x2.ptx)
- [ptx/src/pass/test/insert_implicit_conversions/default_reg_b32_reg_v2_b16.ptx](ptx/src/pass/test/insert_implicit_conversions/default_reg_b32_reg_v2_b16.ptx)
- [ptx/src/pass/test/insert_implicit_conversions/default_relaxed.ptx](ptx/src/pass/test/insert_implicit_conversions/default_relaxed.ptx)
- [ptx/src/pass/test/insert_implicit_conversions/mod.rs](ptx/src/pass/test/insert_implicit_conversions/mod.rs)
- [ptx/src/pass/test/mod.rs](ptx/src/pass/test/mod.rs)
- [ptx/src/test/spirv_run/mod.rs](ptx/src/test/spirv_run/mod.rs)
- [ptx_parser/src/ast.rs](ptx_parser/src/ast.rs)
- [ptx_parser/src/lib.rs](ptx_parser/src/lib.rs)

</details>



This document describes ZLUDA's comprehensive testing infrastructure that validates PTX-to-LLVM compilation correctness and ensures binary compatibility between NVIDIA CUDA and AMD ROCm execution. The testing system operates at multiple levels: unit tests for individual PTX instructions, integration tests on actual GPU hardware, and nightly validation against extensive test suites.

For information about the PTX translation pipeline being tested, see [PTX Translation System](#3). For CI/CD build infrastructure, see [CI/CD Pipelines](#8.3).

## Test Architecture Overview

ZLUDA's testing strategy validates three critical aspects of the system:

1.  **Functional Correctness**: PTX instructions produce identical results on AMD GPUs as they would on NVIDIA GPUs.
2.  **Compilation Correctness**: PTX code compiles to valid LLVM IR that matches expected structure.
3.  **Binary Compatibility**: Unmodified CUDA applications execute correctly through ZLUDA's interception layer.

The testing infrastructure uses parallel test generation to validate both NVIDIA CUDA execution (ground truth) and ZLUDA/AMD execution (implementation under test), comparing results to detect discrepancies.

Sources: [ptx/src/test/spirv_run/mod.rs:1-127]()

## Unit Testing Framework

For detailed information on the unit testing methodology, including pass validation and the statement formatter, see [Unit Testing Framework](#9.1).

### Test Generation Macros

The core of ZLUDA's unit testing is the `test_ptx!` macro system defined in [ptx/src/test/spirv_run/mod.rs:35-63](). This macro generates three distinct test functions from a single test specification:

```mermaid
graph TB
    TestSpec["Test Specification<br/>(PTX code + input/output data)"]
    Macro["test_ptx! Macro"]
    
    TestSpec --> Macro
    
    Macro --> TestAMD["[test_name]_amdgpu()<br/>HIP Execution Test"]
    Macro --> TestCUDA["[test_name]_cuda()<br/>CUDA Execution Test"]
    Macro --> TestLLVM["[test_name]_llvm()<br/>LLVM IR Validation"]
    
    TestAMD --> RunHIP["test_hip_assert()<br/>Compile PTX to LLVM IR<br/>Compile LLVM to GCN<br/>Execute on AMD GPU"]
    TestCUDA --> RunCUDA["test_cuda_assert()<br/>Load PTX directly<br/>Execute on NVIDIA GPU"]
    TestLLVM --> CompLLVM["test_llvm_assert()<br/>Generate LLVM IR<br/>Compare against expected"]
```

**Test Generation Pattern**

The macro accepts PTX code and input/output data, generating parallel test functions:

```rust
test_ptx!(mul_lo, [1u64], [2u64]);
```

This expands to:
*   `mul_lo_amdgpu()`: Executes PTX through ZLUDA's compilation pipeline on AMD GPU [ptx/src/test/spirv_run/mod.rs:39-44]().
*   `mul_lo_cuda()`: Executes same PTX on NVIDIA CUDA as ground truth [ptx/src/test/spirv_run/mod.rs:49-54]().
*   `mul_lo_llvm()`: Validates generated LLVM IR structure [ptx/src/test/spirv_run/mod.rs:57]().

The `test_ptx_with_32!` macro variant also generates tests for 32-bit ZLUDA environments [ptx/src/test/spirv_run/mod.rs:65-98]().

Sources: [ptx/src/test/spirv_run/mod.rs:22-127]()

### LLVM IR Validation

LLVM IR validation tests verify that the generated LLVM IR matches expected structure and semantics. The system uses a `StatementFormatter` to convert the internal `SpirvWord` representations back into readable strings for comparison [ptx/src/pass/test/mod.rs:163-195]().

**Example Test Cases**

The test suite includes comprehensive coverage:

| Test Category | Example Tests | Description |
| :--- | :--- | :--- |
| Arithmetic | `add`, `mul_lo`, `mul_hi` | Integer/FP arithmetic operations [ptx/src/test/spirv_run/mod.rs:131-134]() |
| Extended Math | `add_extended`, `mad_extended` | Carry/overflow handling [ptx/src/test/spirv_run/mod.rs:136-181]() |
| Control Flow | `bra`, `setp`, `exit` | Branching and predication [ptx/src/test/spirv_run/mod.rs:208-212]() |
| Logic | `not`, `shl`, `and` | Bitwise operations [ptx/src/test/spirv_run/mod.rs:213-214]() |

Sources: [ptx/src/test/spirv_run/mod.rs:129-224](), [ptx/src/pass/test/mod.rs:163-224]()

## Integration Testing

For details on SPIR-V run tests and HIP runtime integration, see [Integration Testing](#9.2).

### GPU Hardware Tests

Integration tests validate ZLUDA on actual AMD GPU hardware. The GitHub Actions infrastructure uses self-hosted runners with the label `gpu_small` or `gpu_large` that have AMD GPUs configured with ROCm drivers.

```mermaid
graph LR
    Runner["GitHub Runner<br/>gpu_small"]
    ROCm["ROCm Installation<br/>6.3.4"]
    ZLUDA["ZLUDA Binaries<br/>libcuda.so.1"]
    Tests["Test Suite<br/>cargo export"]
    
    Runner --> ROCm
    Runner --> ZLUDA
    Runner --> Tests
    
    ROCm --> GPU["AMD GPU Hardware"]
    ZLUDA --> GPU
    Tests --> GPU
```

The test environment includes:
*   **ROCm Version**: 6.3.4 [.github/workflows/push_master.yml:13]().
*   **AMDGPU Version**: 31.20 [.github/workflows/push_master.yml:14]().
*   **Test Export**: Tests are bundled using `cargo export` for execution on GPU runners [.github/workflows/push_master.yml:137-141]().

Sources: [.github/workflows/push_master.yml:111-175](), [.github/workflows/pr_master.yml:136-158]()

## Nightly Test Suite

For details on the 24-shard parallel testing and `ptx_tests` repository integration, see [Nightly Test Suite](#9.3).

### Comprehensive Validation

The nightly test workflow provides extensive validation against the `vosen/ptx_tests` repository.

**Test Sharding**

The `TEST_THREADS=24` configuration [.github/workflows/nightly_tests.yml:9]() divides the test suite into 24 independent shards. Each shard:
*   Receives a unique `--shard-index` parameter.
*   Processes a subset of tests determined by `--shard-count`.
*   Writes output to a dedicated log file (`output_$i.log`) [.github/workflows/nightly_tests.yml:41]().

Sources: [.github/workflows/nightly_tests.yml:1-60]()

## CI/CD Testing Workflows

### Pull Request Validation

The PR workflow (`pr_master.yml`) performs quality checks and builds:

| Job | Purpose | Key Steps |
| :--- | :--- | :--- |
| `check_whitespace` | Code quality | Verify no trailing whitespace using `fdfind` [.github/workflows/pr_master.yml:16-36]() |
| `formatting` | Code style | Run `rustfmt` [.github/workflows/pr_master.yml:37-45]() |
| `build_linux` | Compilation | Build with `cargo xtask zip` [.github/workflows/pr_master.yml:46-71]() |

Sources: [.github/workflows/pr_master.yml:1-158]()

### Release Pipeline

The push-to-master workflow (`push_master.yml`) performs comprehensive builds:

*   **Profile**: `release-lto` for link-time optimization [.github/workflows/push_master.yml:9]().
*   **Caching**: `sccache` for incremental compilation [.github/workflows/push_master.yml:10-11]().
*   **Versioning**: Calculates versions like `vX-preview.Y` based on git tags and commit offset [.github/workflows/push_master.yml:51-54]().

Sources: [.github/workflows/push_master.yml:1-110]()

## Error Handling and Debugging

### Compiler Verification

In debug builds, the compiler verifies LLVM module correctness before emission using `module.verify()` [ptx/src/pass/llvm/emit.rs:79-82]().

### Pass Testing Framework

ZLUDA uses a `test_pass!` macro to validate individual transformation passes [ptx/src/pass/test/mod.rs:16-35](). This allows developers to provide an input PTX snippet and compare the output of a specific pass against an expected PTX string, delimited by `// %%% output %%%` [ptx/src/pass/test/mod.rs:23-25]().

Example of a pass test input:
[ptx/src/pass/test/insert_implicit_conversions/default_relaxed.ptx:1-47]()

Sources: [ptx/src/pass/llvm/emit.rs:65-84](), [ptx/src/pass/test/mod.rs:1-35]()

---

