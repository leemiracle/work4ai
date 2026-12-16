<!-- source: DeepWiki mcp.deepwiki.com · repo openxla/xla · page 8 Testing and Validation · fetched 2026-11-17 -->

# Testing and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build_tools/lint/tags.py](build_tools/lint/tags.py)
- [xla/backends/gpu/tests/hlo_pjrt_gpu_test_base.cc](xla/backends/gpu/tests/hlo_pjrt_gpu_test_base.cc)
- [xla/hlo/builder/lib/math_test.cc](xla/hlo/builder/lib/math_test.cc)
- [xla/hlo/builder/lib/svd_test.cc](xla/hlo/builder/lib/svd_test.cc)
- [xla/primitive_util.cc](xla/primitive_util.cc)
- [xla/primitive_util.h](xla/primitive_util.h)
- [xla/primitive_util_test.cc](xla/primitive_util_test.cc)
- [xla/service/gpu/intel_gpu_compiler_test.cc](xla/service/gpu/intel_gpu_compiler_test.cc)
- [xla/service/hlo_module_util.cc](xla/service/hlo_module_util.cc)
- [xla/service/hlo_runner.cc](xla/service/hlo_runner.cc)
- [xla/service/hlo_runner.h](xla/service/hlo_runner.h)
- [xla/service/hlo_runner_interface.h](xla/service/hlo_runner_interface.h)
- [xla/service/hlo_runner_pjrt.h](xla/service/hlo_runner_pjrt.h)
- [xla/service/hlo_runner_test.cc](xla/service/hlo_runner_test.cc)
- [xla/tests/BUILD](xla/tests/BUILD)
- [xla/tests/aot_utils.cc](xla/tests/aot_utils.cc)
- [xla/tests/aot_utils.h](xla/tests/aot_utils.h)
- [xla/tests/array_elementwise_ops_test.cc](xla/tests/array_elementwise_ops_test.cc)
- [xla/tests/batch_norm_grad_test.cc](xla/tests/batch_norm_grad_test.cc)
- [xla/tests/batch_norm_training_test.cc](xla/tests/batch_norm_training_test.cc)
- [xla/tests/bitcast_convert_test.cc](xla/tests/bitcast_convert_test.cc)
- [xla/tests/build_defs.bzl](xla/tests/build_defs.bzl)
- [xla/tests/collective_pipeliner_execution_test.cc](xla/tests/collective_pipeliner_execution_test.cc)
- [xla/tests/constants_test.cc](xla/tests/constants_test.cc)
- [xla/tests/convert_test.cc](xla/tests/convert_test.cc)
- [xla/tests/copy_test.cc](xla/tests/copy_test.cc)
- [xla/tests/dot_operation_test.cc](xla/tests/dot_operation_test.cc)
- [xla/tests/dynamic_reshape_test.cc](xla/tests/dynamic_reshape_test.cc)
- [xla/tests/get_dimension_size_test.cc](xla/tests/get_dimension_size_test.cc)
- [xla/tests/hlo_pjrt_interpreter_reference_mixin.h](xla/tests/hlo_pjrt_interpreter_reference_mixin.h)
- [xla/tests/hlo_pjrt_test_base.h](xla/tests/hlo_pjrt_test_base.h)
- [xla/tests/hlo_runner_agnostic_test_base.cc](xla/tests/hlo_runner_agnostic_test_base.cc)
- [xla/tests/hlo_runner_agnostic_test_base.h](xla/tests/hlo_runner_agnostic_test_base.h)
- [xla/tests/hlo_test_base.cc](xla/tests/hlo_test_base.cc)
- [xla/tests/hlo_test_base.h](xla/tests/hlo_test_base.h)
- [xla/tests/matrix_ops_simple_test.cc](xla/tests/matrix_ops_simple_test.cc)
- [xla/tests/numerics_test.cc](xla/tests/numerics_test.cc)
- [xla/tests/pjrt_gpu_client_registry.cc](xla/tests/pjrt_gpu_client_registry.cc)
- [xla/tests/reduce_window_test.cc](xla/tests/reduce_window_test.cc)
- [xla/tests/scalar_computations_test.cc](xla/tests/scalar_computations_test.cc)
- [xla/tests/while_test.cc](xla/tests/while_test.cc)
- [xla/tests/xla_test_backend_predicates.cc](xla/tests/xla_test_backend_predicates.cc)
- [xla/tests/xla_test_backend_predicates.h](xla/tests/xla_test_backend_predicates.h)
- [xla/types.h](xla/types.h)

</details>



## Purpose and Scope

This document describes XLA's comprehensive testing infrastructure, focusing on the `HloRunner` framework and test base classes that enable systematic validation of HLO module compilation and execution. This infrastructure supports backend-agnostic testing, reference implementation comparison, and specialized testing scenarios like multi-device collective operations.

For information about HLO IR structure and verification, see [HLO IR and Shape System](#2.1). For runtime execution details, see [Runtime Systems (PjRT and IFRT)](#6).

---

## HloRunner Framework

The HloRunner framework provides an abstract interface for executing HLO modules and comparing results across different backends. It is the foundation for XLA's testing infrastructure.

### Core Abstractions

```mermaid
graph TB
    HloRunnerInterface["HloRunnerInterface<br/>(Abstract Interface)"]
    HloRunner["HloRunner<br/>(PjRt-based Implementation)"]
    HloRunnerPjRt["HloRunnerPjRt<br/>(Deprecated Alias)"]
    
    OpaqueExecutable["OpaqueExecutable<br/>(Runner-specific executable)"]
    
    HloRunnerInterface --> HloRunner
    HloRunnerPjRt -.-> HloRunner
    
    HloRunnerInterface --> OpaqueExecutable

    style HloRunnerInterface fill:#e1f5ff
    style HloRunner fill:#ffe1e1
    style OpaqueExecutable fill:#e1ffe1
```

**Key Classes:**

| Class | Purpose | File Location |
|-------|---------|---------------|
| `HloRunnerInterface` | Abstract interface for HLO execution | [xla/service/hlo_runner_interface.h:50]() |
| `HloRunner` | Primary PjRt-based implementation | [xla/service/hlo_runner.h:48]() |
| `HloRunnerPjRt` | Deprecated alias for `HloRunner` | [xla/service/hlo_runner_pjrt.h:24]() |
| `OpaqueExecutable` | Backend-agnostic executable wrapper | [xla/service/hlo_runner_interface.h:92]() |

**Sources:** [xla/service/hlo_runner_interface.h:50-130](), [xla/service/hlo_runner.h:48-141](), [xla/service/hlo_runner_pjrt.h:24-26]()

---

### HloRunnerInterface API

The `HloRunnerInterface` defines methods for compilation and execution:

```mermaid
graph LR
    subgraph "Compilation"
        CreateExecutable["CreateExecutable()<br/>HloModule → OpaqueExecutable"]
        DeserializeExecutable["DeserializeExecutable()<br/>serialized → OpaqueExecutable"]
    end
    
    subgraph "Execution"
        Execute["Execute()<br/>Single device execution"]
        ExecuteReplicated["ExecuteReplicated()<br/>Multi-device execution"]
        ExecuteWithExecutable["ExecuteWithExecutable()<br/>Pre-compiled execution"]
    end
    
    subgraph "Utilities"
        HloModuleFromWrapped["HloModuleFromWrapped()<br/>Extract HloModule"]
        GetDefaultDeviceAssignment["GetDefaultDeviceAssignment()<br/>Device topology"]
    end
    
    CreateExecutable --> ExecuteWithExecutable
    Execute --> CreateExecutable
    ExecuteReplicated --> CreateExecutable
```

**Key Methods:**

- **`CreateExecutable(module, run_hlo_passes)`**: Compiles an HLO module to an executable [xla/service/hlo_runner_interface.h:150]().
- **`Execute(module, arguments, run_hlo_passes)`**: Compiles and executes in one step [xla/service/hlo_runner_interface.h:139]().
- **`ExecuteReplicated(module, options)`**: Executes on multiple devices with replica/partition support [xla/service/hlo_runner_interface.h:170]().
- **`ExecuteWithExecutable(executable, arguments)`**: Executes a pre-compiled executable [xla/service/hlo_runner_interface.h:163]().

**Sources:** [xla/service/hlo_runner_interface.h:134-237]()

---

### HloRunner Implementation

`HloRunner` is the primary runner implementation using the PjRt API:

```mermaid
graph TB
    subgraph "HloRunner Core"
        Client["pjrt_client_<br/>(std::unique_ptr&lt;PjRtClient&gt;)"]
        TransferLiterals["TransferLiteralsToDefaultDevice()<br/>Literals → PjRtBuffers"]
    end
    
    subgraph "Execution Flow"
        CreateExec["CreateExecutable()"]
        Compile["PjRtClient::Compile()"]
        ExecuteSharded["PjRtLoadedExecutable::Execute()"]
    end
    
    subgraph "Buffer Management"
        TransferToDevice["TransferLiteralsToDevice()"]
        TransferFromDevice["TransferLiteralsFromDevice()"]
    end
    
    CreateExec --> Compile
    Compile --> ExecuteSharded
    
    TransferLiterals --> TransferToDevice
    ExecuteSharded --> TransferFromDevice
```

**Key Features:**

- **Layout Handling**: Supports parameter layout validation via `SanityCheckParameterLayouts` [xla/service/hlo_runner.cc:80]().
- **Tuple Flattening**: Automatically flattens tuple parameters when required by PjRt via `MustFlattenInputTuple` [xla/service/hlo_runner.cc:108]().
- **Device Assignment**: Manages placement via `GetStaticDeviceAssignmentOrComputeDefault` [xla/service/hlo_runner.cc:173]().
- **Replicated Execution**: Supports multi-device execution with per-device arguments via `ExecuteReplicatedImpl` [xla/service/hlo_runner.cc:387]().

**Sources:** [xla/service/hlo_runner.cc:80-450](), [xla/service/hlo_runner.h:48-141]()

---

## Test Base Classes

XLA provides a hierarchy of test base classes that support different testing scenarios, from hardware-independent IR validation to full backend execution.

### Test Base Class Hierarchy

```mermaid
graph TB
    GoogleTest["::testing::Test<br/>(GoogleTest)"]
    
    HloHardwareIndep["HloHardwareIndependentTestBase<br/>(HLO verification only)"]
    
    RunnerAgnostic["HloRunnerAgnosticTestBase<br/>(Backend-agnostic execution)"]
    
    HloTestBase["HloTestBase<br/>(Primary PjRt-based)"]
    
    GoogleTest --> HloHardwareIndep
    HloHardwareIndep --> RunnerAgnostic
    RunnerAgnostic --> HloTestBase
    
    style HloHardwareIndep fill:#e1f5ff
    style RunnerAgnostic fill:#ffe1e1
    style HloTestBase fill:#e1ffe1
```

**Sources:** [xla/tests/hlo_runner_agnostic_test_base.h:99](), [xla/tests/hlo_test_base.h:35]()

---

### HloRunnerAgnosticTestBase

Extends `HloHardwareIndependentTestBase` with execution capabilities via `HloRunnerInterface`. It provides the infrastructure for building and running HLO code on a test backend and comparing results against a reference.

**Key Features:**
- **Module Creation**: `CreateNewVerifiedModule()` creates an `HloModule` that runs the verifier on destruction [xla/tests/hlo_runner_agnostic_test_base.h:130]().
- **HLO Parsing**: `ParseAndReturnVerifiedModule()` converts text IR to a verified module [xla/tests/hlo_runner_agnostic_test_base.h:140]().
- **Execution**: `Execute()` runs a module and returns a `Literal` [xla/tests/hlo_runner_agnostic_test_base.h:161]().
- **Replicated Execution**: `ExecuteReplicated()` handles multi-device workloads [xla/tests/hlo_runner_agnostic_test_base.h:168]().

**Sources:** [xla/tests/hlo_runner_agnostic_test_base.h:58-180](), [xla/tests/hlo_runner_agnostic_test_base.cc:63-165]()

---

### HloTestBase

The standard base class for tests requiring a PjRt-based backend. It automatically constructs an `HloRunner` using a registered `PjRtClient`.

**Construction Flow:**
1. Calls `GetPjRtClientForTest()` to obtain a client from the global factory [xla/tests/hlo_test_base.cc:32]().
2. Wraps the client in an AOT-aware `HloRunner` via `MakeAotAwareHloRunner` [xla/tests/hlo_test_base.cc:68]().
3. Configures layout sensitivity and precision options [xla/tests/hlo_test_base.cc:41]().

**Sources:** [xla/tests/hlo_test_base.cc:32-71](), [xla/tests/hlo_test_base.h:35-60]()

---

## Specialized Testing Support

### Reference Comparison

Tests often use the interpreter as a reference backend to ensure correctness. This is frequently achieved using mixins like `HloPjRtInterpreterReferenceMixin` which links the `HloEvaluator` based reference backend.

**Example Usage:**
```cpp
class DotOperationTest
    : public ClientLibraryTestRunnerMixin<
          HloPjRtInterpreterReferenceMixin<HloPjRtTestBase>> {
  ErrorSpec error_spec_{0.0001, 1e-5};
};
```
**Sources:** [xla/tests/dot_operation_test.cc:60-65](), [xla/tests/array_elementwise_ops_test.cc:107-115]()

### AOT Testing and Fingerprinting

XLA supports separating compilation and execution for AOT validation. This relies on fingerprinting the `HloModule` and its environment to cache/load executables.

**Sources:** [xla/tests/aot_utils.h:20-40](), [xla/tests/hlo_test_base.cc:49]()

### Backend Suites and Tags

The build system generates test suites for different backends using `generate_backend_suites()` [xla/tests/BUILD:34](). These are controlled by tags documenting hardware requirements:

| Tag | Documentation |
|-----|---------------|
| `requires-gpu-nvidia` | Requires NVIDIA GPU to execute [build_tools/lint/tags.py:66]() |
| `requires-gpu-sm80-only` | Requires exactly sm80 (A100) [build_tools/lint/tags.py:70]() |
| `xla_cpu` | Uses CPU backend [build_tools/lint/tags.py:86]() |

**Sources:** [xla/tests/build_defs.bzl:23-57](), [build_tools/lint/tags.py:29-119]()

---

## Child Pages

For more detailed technical documentation, see the following child pages:

- [HloRunner Framework](#8.1) — Detailed documentation of the `HloRunner` abstraction, `OpaqueExecutable` management, AOT support, and `HloRunnerInterface` implementations.
- [Collective Operations Testing](#8.2) — Explanation of specialized testing for multi-device collectives, including async verification and sharded vs. unsharded comparison logic.

---
**Sources:** [xla/tests/BUILD](), [xla/service/hlo_runner.h](), [xla/service/hlo_runner_interface.h](), [xla/tests/hlo_runner_agnostic_test_base.h](), [xla/tests/hlo_test_base.cc]()

---

