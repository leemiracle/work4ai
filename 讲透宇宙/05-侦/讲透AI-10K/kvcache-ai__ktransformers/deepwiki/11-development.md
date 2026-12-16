<!-- source: DeepWiki mcp.deepwiki.com · repo kvcache-ai/ktransformers · page 11 Development · fetched 2026-11-19 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODE_OF_CONDUCT.md](.github/CODE_OF_CONDUCT.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [kt-kernel/pytest.ini](kt-kernel/pytest.ini)
- [kt-kernel/scripts/README.md](kt-kernel/scripts/README.md)
- [kt-kernel/scripts/convert_gpu_weights.py](kt-kernel/scripts/convert_gpu_weights.py)
- [kt-kernel/test/__init__.py](kt-kernel/test/__init__.py)
- [kt-kernel/test/ci/__init__.py](kt-kernel/test/ci/__init__.py)
- [kt-kernel/test/ci/ci_register.py](kt-kernel/test/ci/ci_register.py)
- [kt-kernel/test/ci/ci_utils.py](kt-kernel/test/ci/ci_utils.py)
- [kt-kernel/test/per_commit/__init__.py](kt-kernel/test/per_commit/__init__.py)
- [kt-kernel/test/per_commit/test_amd_placeholder.py](kt-kernel/test/per_commit/test_amd_placeholder.py)

</details>



This page provides an overview of KTransformers' development architecture and workflows for contributors. It covers the core extension patterns, Python-C++ interface design, and development practices needed to add new features or backends to the project.

For detailed guides on specific topics, see:
- C++ operator development: [C++ Extension Development](#11.1)
- Testing infrastructure: [Testing Framework](#11.2)
- Release automation: [CI/CD Pipeline](#11.3)
- Contribution process: [Contributing Guidelines](#11.4)

---

## Project Architecture for Developers

KTransformers follows a dual-language architecture where performance-critical kernels are implemented in C++ and exposed to Python via `pybind11`. The system uses a factory pattern to support multiple backend implementations while maintaining a unified Python API.

### Module Structure

```mermaid
graph TB
    subgraph "Python Layer (kt-kernel/python/)"
        Factory["experts.py<br/>KTMoEWrapper Factory"]
        Base["experts_base.py<br/>BaseMoEWrapper"]
        AMX["utils/amx.py<br/>AMXMoEWrapper<br/>NativeMoEWrapper"]
        Llama["utils/llamafile.py<br/>LlamafileMoEWrapper"]
        Kernel["utils/moe_kernel.py<br/>GeneralMoEWrapper"]
        Loader["utils/loader.py<br/>SafeTensorLoader<br/>GGUFLoader<br/>CompressedSafeTensorLoader"]
    end
    
    subgraph "C++ Extension (kt-kernel/)"
        Bindings["ext_bindings.cpp<br/>PYBIND11_MODULE"]
        CPUInfer["cpu_backend/cpuinfer.h<br/>CPUInfer worker pool"]
        Interface["operators/common.hpp<br/>MoE_Interface<br/>TP_MOE template"]
        
        subgraph "Backend Implementations"
            AMXImpl["operators/amx/<br/>k2-moe.hpp<br/>awq-moe.hpp<br/>fp8-moe.hpp"]
            LlamaImpl["operators/llamafile/<br/>moe.hpp<br/>linear.h"]
            KernelImpl["operators/moe_kernel/<br/>moe.hpp"]
        end
    end
    
    Factory --> Base
    Factory --> AMX
    Factory --> Llama
    Factory --> Kernel
    
    AMX --> Loader
    Llama --> Loader
    
    AMX --> Bindings
    Llama --> Bindings
    Kernel --> Bindings
    
    Bindings --> CPUInfer
    Bindings --> Interface
    
    Interface --> AMXImpl
    Interface --> LlamaImpl
    Interface --> KernelImpl
    
    CPUInfer --> AMXImpl
    CPUInfer --> LlamaImpl
    CPUInfer --> KernelImpl
```

**Sources:** [kt-kernel/python/experts.py:1-155](), [kt-kernel/python/experts_base.py:1-50](), [kt-kernel/ext_bindings.cpp:1-739]()

---

## Python-C++ Interface Design

The Python-C++ boundary uses `pybind11` with a carefully designed interface that supports asynchronous task submission, NUMA-aware threading, and zero-copy memory access.

### Binding Architecture

```mermaid
graph LR
    subgraph "Python Side"
        PyAPI["KTMoEWrapper.__new__()"]
        PyBackend["AMXMoEWrapper"]
        PyMoE["self.moe instance"]
        PyTask["moe.forward_task()"]
    end
    
    subgraph "pybind11 Bridge"
        Module["PYBIND11_MODULE<br/>kt_kernel_ext"]
        ClassBind["py::class_<TP_MOE<T>>"]
        MethodBind["def('forward_task')"]
    end
    
    subgraph "C++ Side"
        SharedPtr["std::shared_ptr<TP_MOE<T>>"]
        TaskStruct["MOEBindings::ForwardBindings::Args"]
        InnerFunc["ForwardBindings::inner()"]
        CPPMoE["TP_MOE<T>::forward_binding()"]
    end
    
    PyAPI --> PyBackend
    PyBackend --> PyMoE
    PyMoE --> PyTask
    
    PyTask --> Module
    Module --> ClassBind
    ClassBind --> MethodBind
    
    MethodBind --> SharedPtr
    SharedPtr --> TaskStruct
    TaskStruct --> InnerFunc
    InnerFunc --> CPPMoE
```

**Key Binding Patterns:**

| Pattern | Purpose | Implementation |
|---------|---------|----------------|
| **Task Pattern** | Deferred execution on worker threads | [kt-kernel/ext_bindings.cpp:198-227]() |
| **Pointer Conversion** | Zero-copy tensor access | [kt-kernel/ext_bindings.cpp:143-153]() |
| **Shared Ownership** | Lifetime management across languages | [kt-kernel/ext_bindings.cpp:235-240]() |
| **Property Macros** | Pointer property exposure | [kt-kernel/ext_bindings.cpp:143-153]() |

**Sources:** [kt-kernel/ext_bindings.cpp:143-227](), [kt-kernel/ext_bindings.cpp:302-739]()

---

## Testing and Quality Assurance

KTransformers uses a hardware-aware testing framework adapted from SGLang. This system allows developers to register tests for specific backends (CPU, CUDA, AMD) and manage execution with timeouts.

### Test Registration System

Tests are registered using decorators or function calls that the CI registry parses to build a test suite.

```mermaid
graph TD
    TestFile["test_moe_amx_accuracy_int8.py"]
    Register["register_cpu_ci(est_time=120, suite='default')"]
    Registry["CIRegistry Object"]
    Collector["collect_tests()"]
    Runner["run_unittest_files()"]
    
    TestFile --> Register
    Register --> Registry
    Registry --> Collector
    Collector --> Runner
    Runner --> Process["subprocess.Popen('python3 ...')"]
```

**Key Testing Components:**
- **CI Registry**: Manages hardware-specific test metadata via `CIRegistry` [kt-kernel/test/ci/ci_register.py:15-20]().
- **Hardware Mapping**: Maps backends like `CPU`, `CUDA`, and `AMD` to specific registration functions like `register_amd_ci` [kt-kernel/test/ci/ci_register.py:34-38]().
- **Timeout Control**: The `run_with_timeout` utility ensures long-running kernels do not hang the CI pipeline [kt-kernel/test/ci/ci_utils.py:54-75]().
- **Test Discovery**: `RegistryVisitor` uses Python's `ast` module to parse test files and collect CI metadata [kt-kernel/test/ci/ci_register.py:41-88]().
- **Placeholder Support**: The framework supports placeholders for upcoming backends like AMD/ROCm [kt-kernel/test/per_commit/test_amd_placeholder.py:1-37]().

For details, see [Testing Framework](#11.2).

**Sources:** [kt-kernel/test/ci/ci_register.py:1-113](), [kt-kernel/test/ci/ci_utils.py:1-171](), [kt-kernel/test/per_commit/test_amd_placeholder.py:1-37](), [kt-kernel/pytest.ini:1-28]()

---

## Factory Pattern and Backend Selection

The `KTMoEWrapper` class uses `__new__()` to implement a factory pattern that returns different backend implementations based on the `method` parameter.

### Factory Implementation

```mermaid
graph TD
    Input["KTMoEWrapper(method='RAWINT4')"]
    Factory["KTMoEWrapper.__new__()"]
    
    Decision{"method type?"}
    
    AMXBackend["AMXMoEWrapper<br/>AMXINT4, AMXINT8"]
    NativeBackend["NativeMoEWrapper<br/>RAWINT4, FP8, BF16"]
    LlamaBackend["LlamafileMoEWrapper<br/>LLAMAFILE"]
    KernelBackend["GeneralMoEWrapper<br/>MOE_INT4, MOE_INT8"]
    
    Input --> Factory
    Factory --> Decision
    
    Decision -->|"AMXINT4/AMXINT8"| AMXBackend
    Decision -->|"RAWINT4/FP8/BF16"| NativeBackend
    Decision -->|"LLAMAFILE"| LlamaBackend
    Decision -->|"MOE_INT4/MOE_INT8"| KernelBackend
```

**Implementation Details:**
[kt-kernel/python/experts.py:53-120]() shows the factory logic:
```python
def __new__(cls, ..., method: str = "AMXINT4"):
    if method in ["AMXINT4", "AMXINT8"]:
        backend_cls = AMXMoEWrapper
    elif method in ["RAWINT4", "FP8", "BF16", "FP8_PERCHANNEL"]:
        backend_cls = NativeMoEWrapper
    # ...
    return backend_cls(layer_idx, num_experts, ..., method=method)
```

**Sources:** [kt-kernel/python/experts.py:53-120]()

---

## Release and Contribution

### CI/CD Pipeline
The project utilizes GitHub Actions for automated building and testing. The pipeline handles multi-variant wheel building for different CPU architectures and manages Docker image releases. For details, see [CI/CD Pipeline](#11.3).

### Contributing Guidelines
Contributors are expected to follow the standard pull request process, including writing new tests for features and adhering to the project's code style. A `PULL_REQUEST_TEMPLATE` is provided to ensure all requirements are met before submission [.github/PULL_REQUEST_TEMPLATE.md:1-8]().

The community follows a Code of Conduct to ensure a healthy environment [.github/CODE_OF_CONDUCT.md:1-85](). For details, see [Contributing Guidelines](#11.4).

**Sources:** [.github/PULL_REQUEST_TEMPLATE.md:1-8](), [.github/CODE_OF_CONDUCT.md:1-85]()

---

