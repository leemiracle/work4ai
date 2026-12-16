<!-- source: DeepWiki mcp.deepwiki.com · repo pytorch/pytorch · extra page OpInfo Testing Framework · fetched 2026-11-17 -->

# OpInfo Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aten/src/ATen/Dispatch.h](aten/src/ATen/Dispatch.h)
- [aten/src/ATen/EmptyTensor.cpp](aten/src/ATen/EmptyTensor.cpp)
- [aten/src/ATen/OpMathType.h](aten/src/ATen/OpMathType.h)
- [aten/src/ATen/ScalarOps.cpp](aten/src/ATen/ScalarOps.cpp)
- [aten/src/ATen/SparseCsrTensorUtils.h](aten/src/ATen/SparseCsrTensorUtils.h)
- [aten/src/ATen/cuda/jiterator_impl.h](aten/src/ATen/cuda/jiterator_impl.h)
- [aten/src/ATen/native/Activation.cpp](aten/src/ATen/native/Activation.cpp)
- [aten/src/ATen/native/BatchLinearAlgebra.cpp](aten/src/ATen/native/BatchLinearAlgebra.cpp)
- [aten/src/ATen/native/BinaryOps.cpp](aten/src/ATen/native/BinaryOps.cpp)
- [aten/src/ATen/native/BinaryOps.h](aten/src/ATen/native/BinaryOps.h)
- [aten/src/ATen/native/ComplexHelper.h](aten/src/ATen/native/ComplexHelper.h)
- [aten/src/ATen/native/Copy.cpp](aten/src/ATen/native/Copy.cpp)
- [aten/src/ATen/native/Correlation.cpp](aten/src/ATen/native/Correlation.cpp)
- [aten/src/ATen/native/Distributions.h](aten/src/ATen/native/Distributions.h)
- [aten/src/ATen/native/Integration.cpp](aten/src/ATen/native/Integration.cpp)
- [aten/src/ATen/native/LinearAlgebraUtils.h](aten/src/ATen/native/LinearAlgebraUtils.h)
- [aten/src/ATen/native/Pooling.cpp](aten/src/ATen/native/Pooling.cpp)
- [aten/src/ATen/native/TensorCompare.cpp](aten/src/ATen/native/TensorCompare.cpp)
- [aten/src/ATen/native/TensorFactories.cpp](aten/src/ATen/native/TensorFactories.cpp)
- [aten/src/ATen/native/cuda/AbsKernel.cu](aten/src/ATen/native/cuda/AbsKernel.cu)
- [aten/src/ATen/native/cuda/ForeachUnaryOp.cu](aten/src/ATen/native/cuda/ForeachUnaryOp.cu)
- [aten/src/ATen/native/cuda/Sort.cpp](aten/src/ATen/native/cuda/Sort.cpp)
- [aten/src/ATen/native/mkldnn/Linear.cpp](aten/src/ATen/native/mkldnn/Linear.cpp)
- [aten/src/ATen/native/mps/kernels/BinaryKernel.metal](aten/src/ATen/native/mps/kernels/BinaryKernel.metal)
- [aten/src/ATen/native/mps/kernels/Distributions.metal](aten/src/ATen/native/mps/kernels/Distributions.metal)
- [aten/src/ATen/native/mps/kernels/LinearAlgebra.h](aten/src/ATen/native/mps/kernels/LinearAlgebra.h)
- [aten/src/ATen/native/mps/kernels/LinearAlgebra.metal](aten/src/ATen/native/mps/kernels/LinearAlgebra.metal)
- [aten/src/ATen/native/mps/operations/BinaryKernel.mm](aten/src/ATen/native/mps/operations/BinaryKernel.mm)
- [aten/src/ATen/native/mps/operations/BinaryOps.mm](aten/src/ATen/native/mps/operations/BinaryOps.mm)
- [aten/src/ATen/native/mps/operations/Distributions.mm](aten/src/ATen/native/mps/operations/Distributions.mm)
- [aten/src/ATen/native/mps/operations/LinearAlgebra.mm](aten/src/ATen/native/mps/operations/LinearAlgebra.mm)
- [aten/src/ATen/native/native_functions.yaml](aten/src/ATen/native/native_functions.yaml)
- [aten/src/ATen/native/sparse/SparseCsrTensorMath.cpp](aten/src/ATen/native/sparse/SparseCsrTensorMath.cpp)
- [aten/src/ATen/native/sparse/SparseMatMul.cpp](aten/src/ATen/native/sparse/SparseMatMul.cpp)
- [aten/src/ATen/native/sparse/cuda/SparseBlas.cpp](aten/src/ATen/native/sparse/cuda/SparseBlas.cpp)
- [aten/src/ATen/native/vulkan/ops/Layernorm.cpp](aten/src/ATen/native/vulkan/ops/Layernorm.cpp)
- [c10/metal/error.h](c10/metal/error.h)
- [c10/metal/random.h](c10/metal/random.h)
- [test/cpp_extensions/open_registration_extension/torch_openreg/tests/test_testing.py](test/cpp_extensions/open_registration_extension/torch_openreg/tests/test_testing.py)
- [test/distributions/test_distributions.py](test/distributions/test_distributions.py)
- [test/jit/test_builtins.py](test/jit/test_builtins.py)
- [test/jit/test_save_load.py](test/jit/test_save_load.py)
- [test/test_mps.py](test/test_mps.py)
- [test/test_privateuseone_python_backend.py](test/test_privateuseone_python_backend.py)
- [test/test_sparse_csr.py](test/test_sparse_csr.py)
- [test/test_unary_ufuncs.py](test/test_unary_ufuncs.py)
- [torch/_dynamo/polyfills/__init__.py](torch/_dynamo/polyfills/__init__.py)
- [torch/_refs/__init__.py](torch/_refs/__init__.py)
- [torch/_refs/linalg/__init__.py](torch/_refs/linalg/__init__.py)
- [torch/_refs/nn/functional/__init__.py](torch/_refs/nn/functional/__init__.py)
- [torch/testing/_internal/common_device_type.py](torch/testing/_internal/common_device_type.py)
- [torch/testing/_internal/common_methods_invocations.py](torch/testing/_internal/common_methods_invocations.py)
- [torch/testing/_internal/common_mps.py](torch/testing/_internal/common_mps.py)
- [torch/testing/_internal/opinfo/definitions/linalg.py](torch/testing/_internal/opinfo/definitions/linalg.py)

</details>



The OpInfo Testing Framework is PyTorch's systematic infrastructure designed to validate the correctness and consistency of operators across different devices, data types (dtypes), and execution modes. It provides a declarative metadata system for operators via `OpInfo` and `ModuleInfo` classes, automated generation of sample inputs for exhaustive testing, and per-device customizations through modifiers like `xfail` and `skip`.

## Overview

The framework aims to verify operator semantic correctness, numerical fidelity, and autograd support on backends such as CPU, CUDA, MPS, and XPU. It integrates with the common unittest infrastructure and gradcheck utilities, enabling automated and parametrized tests for thousands of operators.

Key aspects include:
- **Declarative operator definitions** (`OpInfo`, `ModuleInfo`) specifying operator schemas, device/dtype support, and input generation [torch/testing/_internal/opinfo/core.py:62-112]().
- **SampleInput generation** producing diverse inputs exercising operator argument signatures and corner cases [torch/testing/_internal/common_methods_invocations.py:180-193]().
- **Device- and dtype-specific test modifiers**, allowing selective test skipping or expected failures [torch/testing/_internal/common_mps.py:12-17]().
- **Reference comparisons** using NumPy, SciPy, or Python implementations (Python Refs) for numerical correctness [torch/testing/_internal/opinfo/refs.py:117-124]().
- **Gradient and autograd correctness checks** via `gradcheck` and `gradgradcheck` [test/test_mps.py:28-30]().
- **Test coverage across devices, dtypes, and operator variants** to ensure backend consistency.

The `native_functions.yaml` file defines the core list of ATen native operators, which informs the operators covered by OpInfo [aten/src/ATen/native/native_functions.yaml:9-173]().

Sources: [torch/testing/_internal/common_methods_invocations.py:63-116](), [torch/testing/_internal/opinfo/core.py:62-112](), [aten/src/ATen/native/native_functions.yaml:1-175](), [test/test_mps.py:28-31]()

---

## `OpInfo` and `ModuleInfo` Class Structure

`OpInfo` is the primary class representing an operator's test metadata. It encodes operator identity, input generation logic, device-dtype support, decorators, and reference implementations. Similarly, `ModuleInfo` defines metadata for `torch.nn` modules.

### Core Attributes of `OpInfo`

```mermaid
graph TB
    OpInfo["OpInfo"] --> Identity["Identity Attributes"]
    OpInfo --> TestingConfig["Testing Configuration"]
    OpInfo --> InputGen["Sample Input Generation"]
    OpInfo --> Validation["Validation and Reference"]

    Identity --> name["name: str"]
    Identity --> op["op: Callable"]
    Identity --> variant_test_name["variant_test_name: str"]

    TestingConfig --> dtypes["dtypes: Sequence[dtype]"]
    TestingConfig --> device_type["device_type: str"]
    TestingConfig --> decorators["decorators: List[DecorateInfo]"]
    TestingConfig --> tags["tags: Set[str]"]

    InputGen --> sample_inputs_func["sample_inputs_func: Callable"]
    InputGen --> error_inputs_func["error_inputs_func: Callable"]

    Validation --> ref["ref: Optional[Callable]"]
    Validation --> supports_autograd["supports_autograd: bool"]
    Validation --> supports_forward_ad["supports_forward_ad: bool"]
```
Sources: [torch/testing/_internal/opinfo/core.py:62-116](), [torch/testing/_internal/common_methods_invocations.py:63-112]()

- **Identity:** Operator name (e.g., `"abs"`), the callable tested (e.g., `torch.abs`), and variant name if testing multiple variants [torch/testing/_internal/opinfo/core.py:78]().
- **TestingConfig:** Device and dtype sets to test. Lists of `DecorateInfo` for modifying test behavior (e.g., skipping, expected failures) [torch/testing/_internal/opinfo/core.py:73]().
- **InputGen:** Functions yielding `SampleInput` objects that produce concrete input tensors or arguments to test [torch/testing/_internal/opinfo/core.py:74]().
- **Validation:** Reference implementations for cross-validation (often stored in `op_db`), autograd support flags [torch/testing/_internal/common_methods_invocations.py:40-49]().

`OpInfo` subclasses specialize metadata and input generation for unary, binary, reduction, spectral, shape, and foreach operators [torch/testing/_internal/opinfo/core.py:82-108]().

Sources: [torch/testing/_internal/opinfo/core.py:62-116](), [torch/testing/_internal/common_methods_invocations.py:63-112]()

---

## `SampleInput` Generation and Error Inputs

The `sample_inputs_func` for each `OpInfo` yields diverse `SampleInput` objects representing concrete operator inputs to be exercised during tests.

### `SampleInput` Structure

```mermaid
graph TB
    SampleInput["SampleInput"] --> input["input: Tensor"]
    SampleInput --> args["args: Tuple"]
    SampleInput --> kwargs["kwargs: Dict"]
    SampleInput --> Metadata["Metadata"]

    Metadata --> name["name: str"]
    Metadata --> output_process_fn_grad["output_process_fn_grad: Callable"]
```
Sources: [torch/testing/_internal/opinfo/core.py:74-75]()

Typical `SampleInput` usage:
- The `input` is the primary tensor.
- `args` and `kwargs` supply additional operator arguments.
- Metadata can label specific inputs or apply `output_process_fn_grad` for postprocessing outputs during gradient checks [torch/testing/_internal/opinfo/definitions/linalg.py:124-125]().

### Example: Slice Input Generation

```python
# From torch/testing/_internal/common_methods_invocations.py:180-192
def sample_inputs_slice(op_info, device, dtype, requires_grad, **kwargs):
    ...
```

This function constructs several slice input cases with varied tensor sizes and slicing parameters [torch/testing/_internal/common_methods_invocations.py:180-193]().

### Validation with Error Inputs

`OpInfo` supports specifying error inputs via `ErrorInput` to test an operator's error handling path. This ensures that invalid inputs raise the correct exceptions with expected messages [torch/testing/_internal/opinfo/core.py:75]().

```python
# From torch/testing/_internal/opinfo/definitions/linalg.py:139-158
def error_inputs_cross(op_info, device, **kwargs):
    ...
```

Tests built with these `ErrorInput` instances confirm that `cross` raises errors on incompatible tensor shapes [torch/testing/_internal/opinfo/definitions/linalg.py:144-158]().

Sources: [torch/testing/_internal/opinfo/core.py:74-75](), [torch/testing/_internal/common_methods_invocations.py:180-193](), [torch/testing/_internal/opinfo/definitions/linalg.py:139-158]()

---

## Reference Implementations (`torch._refs` and `torch._prims`)

To ensure numerical correctness across backends, operators registered in `op_db` are compared against reference implementations. These references can be NumPy functions, SciPy wrappers, or Python reference implementations defined in `torch._refs` and `torch._prims` [torch/testing/_internal/opinfo/refs.py:117-124]().

- **`torch._refs`**: Contains prototype Python implementations of core PyTorch operations written using primitives and core functions [torch/_refs/__init__.py:57-58]().
- **`torch._prims`**: Lowest-level primitive operations that decompose complex operations into elementary mathematical and tensor manipulation blocks.

During testing, reference outputs are compared against the operator execution output using robust tolerances defined in `OpInfo` or test fixtures.

Sources: [torch/testing/_internal/opinfo/refs.py:117-124](), [torch/_refs/__init__.py:57-58]()

---

## The Operator Database (`op_db`)

`op_db` is a global list of `OpInfo` objects that define the PyTorch operators subject to testing. It is maintained primarily in `common_methods_invocations.py` to centralize operator metadata and input generation logic.

### Organization of `op_db`

```mermaid
graph TB
    op_db["op_db"] --> UnaryOps["Unary Operators"]
    op_db --> BinaryOps["Binary Operators"]
    op_db --> LinAlgOps["Linear Algebra Operators"]
    op_db --> SpecialOps["Special Operators"]
    op_db --> SparseOps["Sparse Operators"]

    LinAlgOps --> sample_inputs_cross["sample_inputs_cross"]
    SpecialOps --> sample_inputs_i0_i1["sample_inputs_i0_i1"]
    SparseOps --> sample_inputs_sparse_mul["sample_inputs_sparse_mul"]
```
Sources: [torch/testing/_internal/common_methods_invocations.py:39-159](), [torch/testing/_internal/opinfo/definitions/linalg.py:49-60](), [torch/testing/_internal/opinfo/definitions/special.py:144-148]()

This modular categorization allows for scalable extension with operator-specific input generation functions and test customizations. Linear algebra operations are defined in `torch/testing/_internal/opinfo/definitions/linalg.py` [torch/testing/_internal/opinfo/definitions/linalg.py:83-204]().

Sources: [torch/testing/_internal/common_methods_invocations.py:39-159](), [torch/testing/_internal/opinfo/definitions/linalg.py:49-60](), [torch/testing/_internal/opinfo/definitions/special.py:144-148]()

---

## Device-Specific Modifiers and Testing Adaptations

The framework supports per-device or dtype-specific test customizations to account for varying backend support and known limitations via decorators like `xfail`, `skip`, `toleranceOverride`, and backend-specific modifiers.

### Example: MPS Backend Modifier

In `torch/testing/_internal/common_mps.py`, the `mps_ops_modifier` function takes a sequence of `OpInfo` objects and applies MPS-specific logic [torch/testing/_internal/common_mps.py:12-17]():

- Identifies `UNSUPPORTED_COMPLEX_OPS` that are not supported on MPS [torch/testing/_internal/common_mps.py:25-58]().
- Maintains an `UNIMPLEMENTED_XFAILLIST` for operations not yet implemented on the backend [torch/testing/_internal/common_mps.py:73-204]().
- Handles version-specific failures, such as `MACOS_BEFORE_14_4_XFAILLIST` [torch/testing/_internal/common_mps.py:60-63]().

```mermaid
graph TD
    op_db_global["op_db"] --> mps_ops_modifier["mps_ops_modifier"]
    mps_ops_modifier --> mps_op_db["ModifiedOpDb"]
    mps_op_db --> TestMps["TestMpsTestSuite"]
```
Sources: [torch/testing/_internal/common_mps.py:12-204]()

In `test/test_mps.py`, the global `op_db` is deep-copied to create `test_consistency_op_db` and test suites utilize `instantiate_device_type_tests` [test/test_mps.py:46-70]().

Sources: [torch/testing/_internal/common_mps.py:12-204](), [test/test_mps.py:46-70](), [torch/testing/_internal/common_device_type.py:75-175]()

---

## Test Validation Across Devices and Dtypes

Tests iterate through the registered `OpInfo` collection, executing test methods parameterized across devices (`CPU`, `CUDA`, `MPS`, `XPU`) and supported data types.

### Flow of Sample Input Usage

```mermaid
flowchart TD
    OpInfoInstance["OpInfo"] --> sample_inputs_func["sample_inputs_func"]
    sample_inputs_func --> SampleInputInstances["SampleInput"]
    SampleInputInstances --> TestRunner["TestRunner"]
    TestRunner --> ValidationChecks["ValidationChecks"]
```
Sources: [torch/testing/_internal/opinfo/core.py:74](), [torch/testing/_internal/common_methods_invocations.py:180-193]()

---

## System-level Architecture and Code Mapping

### Diagram 1: Natural Language Space to Code Entity Space (Metadata & Database)

```mermaid
graph LR
    ConceptOpInfo["OpInfo Concept"] --> OpInfoClass["OpInfo\n(torch/testing/_internal/opinfo/core.py)"]
    ConceptSampleInput["Sample Input Concept"] --> SampleInputClass["SampleInput\n(torch/testing/_internal/opinfo/core.py)"]
    ConceptErrorInput["Error Input Concept"] --> ErrorInputClass["ErrorInput\n(torch/testing/_internal/opinfo/core.py)"]

    OpInfoClass --> OpDbList["op_db\n(torch/testing/_internal/common_methods_invocations.py)"]
    OpDbList --> MpsModifier["mps_ops_modifier\n(torch/testing/_internal/common_mps.py)"]
    MpsModifier --> MpsTestFile["TestMps\n(test/test_mps.py)"]
```
Sources: [torch/testing/_internal/opinfo/core.py:62-116](), [torch/testing/_internal/common_methods_invocations.py:1-193](), [torch/testing/_internal/common_mps.py:12-25](), [test/test_mps.py:59-81]()

### Diagram 2: Natural Language Space to Code Entity Space (Reference Execution & Validation)

```mermaid
flowchart TD
    ConceptPythonRef["Python Reference Concept"] --> PythonRefInfo["PythonRefInfo\n(torch/testing/_internal/opinfo/refs.py)"]
    ConceptRefsModule["Refs Implementation"] --> TorchRefs["torch._refs\n(torch/_refs/__init__.py)"]
    ConceptDeviceParam["Device Parametrization"] --> Instantiator["instantiate_device_type_tests\n(torch/testing/_internal/common_device_type.py)"]

    PythonRefInfo --> TestRunner["Test Execution"]
    TorchRefs --> TestRunner
    Instantiator --> TestRunner
    TestRunner --> GradCheck["gradcheck\n(test/test_mps.py)"]
```
Sources: [torch/testing/_internal/opinfo/refs.py:117-124](), [torch/_refs/__init__.py:57-58](), [torch/testing/_internal/common_device_type.py:75-175](), [test/test_mps.py:28-31]()

---

