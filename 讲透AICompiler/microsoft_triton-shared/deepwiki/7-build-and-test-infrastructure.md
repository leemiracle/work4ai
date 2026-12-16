<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/triton-shared · page 7 Build and Test Infrastructure · fetched 2026-11-17 -->

# Build and Test Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/integration-tests.yml](.github/workflows/integration-tests.yml)

</details>



## Purpose and Scope

This document covers the comprehensive build and test infrastructure for triton-shared, including the CI/CD pipeline, automated testing workflows, and cross-platform validation systems. The infrastructure ensures code quality through multiple test categories spanning MLIR conversion validation, Python kernel testing, and end-to-end CPU backend execution.

For specific details about the GitHub Actions workflows and CI/CD implementation, see [GitHub Actions and CI/CD Pipeline](#7.1). For example usage patterns that serve as integration tests, see [Python Kernel Examples](#8.1) and [Conversion Test Cases and Patterns](#8.2).

## Testing Architecture Overview

The triton-shared testing infrastructure is built around GitHub Actions workflows that orchestrate multiple test categories across different platforms. The system validates both the correctness of MLIR transformations and the runtime behavior of generated kernels.

```mermaid
graph TB
    subgraph "CI_Triggers" ["CI/CD Triggers"]
        PR["Pull Requests"]
        Push["Push to main"]
        Schedule["Nightly Schedule"]
    end
    
    subgraph "Workflow_Files" ["GitHub Actions Workflows"]
        IntegrationTests["integration-tests.yml"]
        TestPlugin["test-plugin.yml"] 
        NightlyTests["nightly-tests.yml"]
    end
    
    subgraph "Test_Categories" ["Test Categories"]
        MLIRTests["MLIR Conversion Tests<br/>.mlir files"]
        PythonTests["Python Kernel Tests<br/>Runtime validation"]
        CPUTests["CPU Backend Tests<br/>End-to-end execution"]
        SanitizerTests["Sanitizer Tests<br/>Memory safety"]
    end
    
    subgraph "Test_Platforms" ["Target Platforms"]
        Ubuntu_x86["x86_64 Ubuntu"]
        Ubuntu_ARM["ARM64 Ubuntu"]
        CPU_Runtime["CPU Runtime Environment"]
    end
    
    subgraph "Build_Tools" ["Build and Analysis Tools"]
        TritonOpt["triton-shared-opt"]
        LLVMTools["LLVM toolchain<br/>mlir-opt, llc, clang++"]
        Sanitizers["AddressSanitizer<br/>MemorySanitizer"]
    end
    
    PR --> IntegrationTests
    Push --> IntegrationTests
    Schedule --> NightlyTests
    
    IntegrationTests --> TestPlugin
    NightlyTests --> TestPlugin
    
    TestPlugin --> MLIRTests
    TestPlugin --> PythonTests  
    TestPlugin --> CPUTests
    TestPlugin --> SanitizerTests
    
    MLIRTests --> Ubuntu_x86
    PythonTests --> Ubuntu_x86
    CPUTests --> Ubuntu_ARM
    SanitizerTests --> Ubuntu_x86
    
    MLIRTests --> TritonOpt
    CPUTests --> LLVMTools
    SanitizerTests --> Sanitizers
    
    PythonTests --> CPU_Runtime
    CPUTests --> CPU_Runtime
```

Sources: [.github/workflows/integration-tests.yml:1-14]()

## Workflow Orchestration

The testing infrastructure uses a hierarchical workflow system where the main `integration-tests.yml` workflow delegates execution to the `test-plugin.yml` workflow. This design enables reusability and parameterization of test execution.

### Integration Tests Workflow

The primary entry point for CI testing is the integration tests workflow, which triggers on pull requests and pushes to the main branch:

```mermaid
graph LR
    subgraph "integration_tests_yml" ["integration-tests.yml"]
        Triggers["on: pull_request, push"]
        CallWorkflow["uses: ./.github/workflows/test-plugin.yml"]
        WithParams["with: triton-shared-ref: github.ref"]
    end
    
    subgraph "test_plugin_yml" ["test-plugin.yml"]  
        ExecutionEngine["Test Execution Engine"]
        MultiPlatform["Multi-platform Testing"]
        TestMatrix["Test Matrix Configuration"]
    end
    
    Triggers --> CallWorkflow
    CallWorkflow --> WithParams
    WithParams --> ExecutionEngine
    ExecutionEngine --> MultiPlatform
    ExecutionEngine --> TestMatrix
```

The workflow passes the current Git reference to enable testing of specific commits or branches, supporting both development and production validation scenarios.

Sources: [.github/workflows/integration-tests.yml:3-13]()

## Test Categories and Validation

The testing infrastructure encompasses multiple validation layers, each targeting different aspects of the triton-shared compilation pipeline:

| Test Category | Purpose | File Types | Validation Method |
|---------------|---------|------------|-------------------|
| MLIR Conversion Tests | Validate transformation passes | `.mlir` files | Pattern matching against expected IR |
| Python Kernel Tests | Runtime correctness validation | `.py` files | Numerical result comparison |
| CPU Backend Tests | End-to-end compilation and execution | Python kernels | Full pipeline validation |
| Sanitizer Tests | Memory safety and error detection | All test types | Runtime error detection |

### MLIR Conversion Testing

MLIR tests validate the correctness of conversion passes by comparing the output of transformation passes against expected results. These tests use the `triton-shared-opt` tool to apply specific passes and verify the resulting IR structure.

### Python Kernel Runtime Testing

Python kernel tests execute actual Triton kernels using the CPU backend and validate numerical correctness. These tests exercise the complete compilation pipeline from Python source through MLIR transformations to executable code.

### Cross-Platform Validation

The infrastructure supports multiple target platforms to ensure compatibility across different architectures:

```mermaid
graph TB
    subgraph "Platform_Matrix" ["Platform Testing Matrix"]
        x86_64["x86_64 Ubuntu<br/>Primary platform"]
        ARM64["ARM64 Ubuntu<br/>Cross-platform validation"]
    end
    
    subgraph "Runtime_Config" ["Runtime Configuration"]
        CPUDriver["triton.runtime.driver.set_active('cpu')"]
        DeviceConfig["torch.device('cpu')"]
        MemoryConfig["CRunnerUtils integration"]
    end
    
    subgraph "Tool_Dependencies" ["Tool Dependencies"]
        LLVM["LLVM toolchain"]
        PyTorch["PyTorch integration"]
        TritonSubmodule["Triton submodule"]
    end
    
    x86_64 --> CPUDriver
    ARM64 --> CPUDriver
    CPUDriver --> DeviceConfig
    DeviceConfig --> MemoryConfig
    
    x86_64 --> LLVM
    ARM64 --> LLVM
    LLVM --> PyTorch
    PyTorch --> TritonSubmodule
```

Sources: Based on system architecture diagrams and testing infrastructure overview

## Build System Integration

The testing infrastructure integrates with the broader build system through external tool dependencies and runtime components:

### External Tool Dependencies

The build and test system relies on several external tools that must be available in the CI environment:

- **LLVM toolchain**: `mlir-opt`, `llc`, `clang++` for MLIR processing and code generation
- **triton-shared-opt**: Custom MLIR optimization tool for dialect-specific transformations
- **Python ecosystem**: PyTorch, NumPy, and Triton for kernel development and validation
- **Sanitizer tools**: AddressSanitizer and MemorySanitizer for memory safety validation

### Runtime Environment Configuration

The test environment must be configured to use the CPU backend through the Triton plugin system:

```mermaid
graph LR
    subgraph "Environment_Setup" ["Environment Configuration"]
        PluginDiscovery["TRITON_PLUGIN_DIRS"]
        BackendSelection["triton.runtime.driver.set_active('cpu')"]
        DeviceMapping["torch.device('cpu')"]
    end
    
    subgraph "Backend_Components" ["CPU Backend Components"]
        CPUBackend["CPUBackend compilation"]
        CPUDriver["CPUDriver runtime"]
        CPULauncher["CPULauncher execution"]
    end
    
    subgraph "Test_Execution" ["Test Execution"]
        KernelLaunch["Kernel launch"]
        ResultValidation["Result validation"]
        MemoryChecking["Memory safety checks"]
    end
    
    PluginDiscovery --> BackendSelection
    BackendSelection --> DeviceMapping
    DeviceMapping --> CPUBackend
    CPUBackend --> CPUDriver
    CPUDriver --> CPULauncher
    CPULauncher --> KernelLaunch
    KernelLaunch --> ResultValidation
    ResultValidation --> MemoryChecking
```

This configuration ensures that tests execute using the CPU backend rather than requiring GPU hardware, enabling CI testing in standard cloud environments.

Sources: Based on CPU backend architecture and testing infrastructure requirements

---

