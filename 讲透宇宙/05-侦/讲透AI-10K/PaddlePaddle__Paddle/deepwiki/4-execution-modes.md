<!-- source: DeepWiki mcp.deepwiki.com · repo PaddlePaddle/Paddle · page 4 Execution Modes · fetched 2026-11-19 -->

# Execution Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [paddle/cinn/hlir/dialect/operator/ir/CMakeLists.txt](paddle/cinn/hlir/dialect/operator/ir/CMakeLists.txt)
- [paddle/cinn/hlir/dialect/operator/transforms/specify_input_dynamic_dim_util.cc](paddle/cinn/hlir/dialect/operator/transforms/specify_input_dynamic_dim_util.cc)
- [paddle/cinn/hlir/dialect/operator/transforms/specify_input_dynamic_dim_util.h](paddle/cinn/hlir/dialect/operator/transforms/specify_input_dynamic_dim_util.h)
- [paddle/cinn/hlir/framework/pir/broadcast_with_cf.cc](paddle/cinn/hlir/framework/pir/broadcast_with_cf.cc)
- [paddle/fluid/eager/api/manual/eager_manual/forwards/add_n_fwd_func.cc](paddle/fluid/eager/api/manual/eager_manual/forwards/add_n_fwd_func.cc)
- [paddle/fluid/eager/api/manual/eager_manual/forwards/conv2d_fwd_function.cc](paddle/fluid/eager/api/manual/eager_manual/forwards/conv2d_fwd_function.cc)
- [paddle/fluid/eager/api/manual/eager_manual/forwards/multiply_fwd_func.cc](paddle/fluid/eager/api/manual/eager_manual/forwards/multiply_fwd_func.cc)
- [paddle/fluid/eager/api/manual/eager_manual/forwards/sync_batch_norm_fwd_func.cc](paddle/fluid/eager/api/manual/eager_manual/forwards/sync_batch_norm_fwd_func.cc)
- [paddle/fluid/eager/api/manual/eager_manual/nodes/add_n_node.cc](paddle/fluid/eager/api/manual/eager_manual/nodes/add_n_node.cc)
- [paddle/fluid/eager/api/manual/eager_manual/nodes/conv2d_nodes.cc](paddle/fluid/eager/api/manual/eager_manual/nodes/conv2d_nodes.cc)
- [paddle/fluid/eager/api/manual/eager_manual/nodes/multiply_node.cc](paddle/fluid/eager/api/manual/eager_manual/nodes/multiply_node.cc)
- [paddle/fluid/eager/api/manual/eager_manual/nodes/reshard_node.cc](paddle/fluid/eager/api/manual/eager_manual/nodes/reshard_node.cc)
- [paddle/fluid/eager/api/manual/eager_manual/nodes/sync_batch_norm_node.cc](paddle/fluid/eager/api/manual/eager_manual/nodes/sync_batch_norm_node.cc)
- [paddle/fluid/eager/api/utils/global_utils.h](paddle/fluid/eager/api/utils/global_utils.h)
- [paddle/fluid/eager/auto_code_generator/generator/eager_gen.py](paddle/fluid/eager/auto_code_generator/generator/eager_gen.py)
- [paddle/fluid/eager/backward.cc](paddle/fluid/eager/backward.cc)
- [paddle/fluid/eager/grad_tensor_holder.cc](paddle/fluid/eager/grad_tensor_holder.cc)
- [paddle/fluid/eager/pylayer/py_layer_node.cc](paddle/fluid/eager/pylayer/py_layer_node.cc)
- [paddle/fluid/eager/utils.cc](paddle/fluid/eager/utils.cc)
- [paddle/fluid/eager/utils.h](paddle/fluid/eager/utils.h)
- [paddle/fluid/framework/executor.cc](paddle/fluid/framework/executor.cc)
- [paddle/fluid/framework/ir/fuse_optimizer_ops_pass/fuse_optimizer_op_pass.cc](paddle/fluid/framework/ir/fuse_optimizer_ops_pass/fuse_optimizer_op_pass.cc)
- [paddle/fluid/framework/new_executor/instruction/control_flow/if_instruction.cc](paddle/fluid/framework/new_executor/instruction/control_flow/if_instruction.cc)
- [paddle/fluid/framework/new_executor/instruction/control_flow/if_instruction.h](paddle/fluid/framework/new_executor/instruction/control_flow/if_instruction.h)
- [paddle/fluid/framework/new_executor/instruction/control_flow/pylayer_instruction.cc](paddle/fluid/framework/new_executor/instruction/control_flow/pylayer_instruction.cc)
- [paddle/fluid/framework/new_executor/instruction/control_flow/pylayer_instruction.h](paddle/fluid/framework/new_executor/instruction/control_flow/pylayer_instruction.h)
- [paddle/fluid/framework/new_executor/instruction/control_flow/while_instruction.cc](paddle/fluid/framework/new_executor/instruction/control_flow/while_instruction.cc)
- [paddle/fluid/framework/new_executor/instruction/control_flow/while_instruction.h](paddle/fluid/framework/new_executor/instruction/control_flow/while_instruction.h)
- [paddle/fluid/framework/new_executor/instruction/control_flow/yield_instruction.cc](paddle/fluid/framework/new_executor/instruction/control_flow/yield_instruction.cc)
- [paddle/fluid/framework/new_executor/instruction/control_flow/yield_instruction.h](paddle/fluid/framework/new_executor/instruction/control_flow/yield_instruction.h)
- [paddle/fluid/framework/new_executor/instruction/custom_kernel_instruction.cc](paddle/fluid/framework/new_executor/instruction/custom_kernel_instruction.cc)
- [paddle/fluid/framework/new_executor/instruction/instruction_base.cc](paddle/fluid/framework/new_executor/instruction/instruction_base.cc)
- [paddle/fluid/framework/new_executor/instruction/instruction_base.h](paddle/fluid/framework/new_executor/instruction/instruction_base.h)
- [paddle/fluid/framework/new_executor/instruction/instruction_util.cc](paddle/fluid/framework/new_executor/instruction/instruction_util.cc)
- [paddle/fluid/framework/new_executor/instruction/instruction_util.h](paddle/fluid/framework/new_executor/instruction/instruction_util.h)
- [paddle/fluid/framework/new_executor/instruction/legacy_kernel_instruction.cc](paddle/fluid/framework/new_executor/instruction/legacy_kernel_instruction.cc)
- [paddle/fluid/framework/new_executor/instruction/phi_kernel_instruction.cc](paddle/fluid/framework/new_executor/instruction/phi_kernel_instruction.cc)
- [paddle/fluid/framework/new_executor/interpreter/interpreter_util.cc](paddle/fluid/framework/new_executor/interpreter/interpreter_util.cc)
- [paddle/fluid/framework/new_executor/interpreter/interpreter_util.h](paddle/fluid/framework/new_executor/interpreter/interpreter_util.h)
- [paddle/fluid/framework/new_executor/interpreter/static_build.cc](paddle/fluid/framework/new_executor/interpreter/static_build.cc)
- [paddle/fluid/framework/new_executor/interpreter/static_build.h](paddle/fluid/framework/new_executor/interpreter/static_build.h)
- [paddle/fluid/framework/new_executor/interpreter/stream_analyzer.cc](paddle/fluid/framework/new_executor/interpreter/stream_analyzer.cc)
- [paddle/fluid/framework/new_executor/interpreter/stream_analyzer.h](paddle/fluid/framework/new_executor/interpreter/stream_analyzer.h)
- [paddle/fluid/framework/new_executor/new_executor_defs.cc](paddle/fluid/framework/new_executor/new_executor_defs.cc)
- [paddle/fluid/framework/new_executor/new_executor_defs.h](paddle/fluid/framework/new_executor/new_executor_defs.h)
- [paddle/fluid/framework/new_executor/pir_adaptor/pir_adaptor_util.cc](paddle/fluid/framework/new_executor/pir_adaptor/pir_adaptor_util.cc)
- [paddle/fluid/framework/new_executor/pir_adaptor/pir_adaptor_util.h](paddle/fluid/framework/new_executor/pir_adaptor/pir_adaptor_util.h)
- [paddle/fluid/framework/new_executor/pir_interpreter.cc](paddle/fluid/framework/new_executor/pir_interpreter.cc)
- [paddle/fluid/framework/new_executor/program_interpreter.cc](paddle/fluid/framework/new_executor/program_interpreter.cc)
- [paddle/fluid/framework/op_call_stack.cc](paddle/fluid/framework/op_call_stack.cc)
- [paddle/fluid/framework/op_call_stack.h](paddle/fluid/framework/op_call_stack.h)
- [paddle/fluid/operators/generator/generate_op.py](paddle/fluid/operators/generator/generate_op.py)
- [paddle/fluid/operators/generator/ops_extra_info_gen.py](paddle/fluid/operators/generator/ops_extra_info_gen.py)
- [paddle/fluid/operators/generator/templates/op.c.j2](paddle/fluid/operators/generator/templates/op.c.j2)
- [paddle/fluid/operators/generator/templates/sparse_ks.c.j2](paddle/fluid/operators/generator/templates/sparse_ks.c.j2)
- [paddle/fluid/pir/dialect/CMakeLists.txt](paddle/fluid/pir/dialect/CMakeLists.txt)
- [paddle/fluid/pir/dialect/op_generator/cache_grad_op_symbol_shape_gen.py](paddle/fluid/pir/dialect/op_generator/cache_grad_op_symbol_shape_gen.py)
- [paddle/fluid/pir/dialect/op_generator/gen_utils.py](paddle/fluid/pir/dialect/op_generator/gen_utils.py)
- [paddle/fluid/pir/dialect/op_generator/op_gen.py](paddle/fluid/pir/dialect/op_generator/op_gen.py)
- [paddle/fluid/pir/dialect/op_generator/ops_onednn_extra_parser.py](paddle/fluid/pir/dialect/op_generator/ops_onednn_extra_parser.py)
- [paddle/fluid/pir/dialect/operator/interface/infermeta.h](paddle/fluid/pir/dialect/operator/interface/infermeta.h)
- [paddle/fluid/pir/dialect/operator/ir/control_flow_op.cc](paddle/fluid/pir/dialect/operator/ir/control_flow_op.cc)
- [paddle/fluid/pir/dialect/operator/ir/control_flow_op.h](paddle/fluid/pir/dialect/operator/ir/control_flow_op.h)
- [paddle/fluid/pir/dialect/operator/ir/manual_onednn_op.cc](paddle/fluid/pir/dialect/operator/ir/manual_onednn_op.cc)
- [paddle/fluid/pir/dialect/operator/ir/manual_onednn_op.h](paddle/fluid/pir/dialect/operator/ir/manual_onednn_op.h)
- [paddle/fluid/pir/dialect/operator/ir/manual_op.cc](paddle/fluid/pir/dialect/operator/ir/manual_op.cc)
- [paddle/fluid/pir/dialect/operator/ir/manual_op.h](paddle/fluid/pir/dialect/operator/ir/manual_op.h)
- [paddle/fluid/pir/dialect/operator/ir/manual_pylayer_op.cc](paddle/fluid/pir/dialect/operator/ir/manual_pylayer_op.cc)
- [paddle/fluid/pir/dialect/operator/ir/manual_pylayer_op.h](paddle/fluid/pir/dialect/operator/ir/manual_pylayer_op.h)
- [paddle/fluid/pir/dialect/operator/utils/shape_analysis_utils.h](paddle/fluid/pir/dialect/operator/utils/shape_analysis_utils.h)
- [paddle/fluid/pir/transforms/pd_op_to_kernel_pass.cc](paddle/fluid/pir/transforms/pd_op_to_kernel_pass.cc)
- [paddle/fluid/pybind/control_flow_api.cc](paddle/fluid/pybind/control_flow_api.cc)
- [paddle/fluid/pybind/eager.cc](paddle/fluid/pybind/eager.cc)
- [paddle/fluid/pybind/eager_functions.cc](paddle/fluid/pybind/eager_functions.cc)
- [paddle/fluid/pybind/eager_method.cc](paddle/fluid/pybind/eager_method.cc)
- [paddle/fluid/pybind/eager_properties.cc](paddle/fluid/pybind/eager_properties.cc)
- [paddle/fluid/pybind/eager_py_layer.cc](paddle/fluid/pybind/eager_py_layer.cc)
- [paddle/fluid/pybind/eager_utils.cc](paddle/fluid/pybind/eager_utils.cc)
- [paddle/fluid/pybind/eager_utils.h](paddle/fluid/pybind/eager_utils.h)
- [paddle/fluid/pybind/jit.cc](paddle/fluid/pybind/jit.cc)
- [paddle/fluid/pybind/slice_utils.h](paddle/fluid/pybind/slice_utils.h)
- [paddle/fluid/pybind/sot/guards.cc](paddle/fluid/pybind/sot/guards.cc)
- [paddle/fluid/pybind/sot/guards.h](paddle/fluid/pybind/sot/guards.h)
- [paddle/phi/kernels/cpu/index_elementwise_get_grad_kernel.cc](paddle/phi/kernels/cpu/index_elementwise_get_grad_kernel.cc)
- [paddle/phi/kernels/cpu/index_elementwise_get_kernel.cc](paddle/phi/kernels/cpu/index_elementwise_get_kernel.cc)
- [paddle/phi/kernels/cpu/index_elementwise_put_grad_kernel.cc](paddle/phi/kernels/cpu/index_elementwise_put_grad_kernel.cc)
- [paddle/phi/kernels/cpu/index_elementwise_put_kernel.cc](paddle/phi/kernels/cpu/index_elementwise_put_kernel.cc)
- [paddle/phi/kernels/funcs/index_elementwise.cu.h](paddle/phi/kernels/funcs/index_elementwise.cu.h)
- [paddle/phi/kernels/funcs/index_elementwise_utils.h](paddle/phi/kernels/funcs/index_elementwise_utils.h)
- [paddle/phi/kernels/funcs/stride_utils.h](paddle/phi/kernels/funcs/stride_utils.h)
- [paddle/phi/kernels/gpu/index_elementwise_get_grad_kernel.cu](paddle/phi/kernels/gpu/index_elementwise_get_grad_kernel.cu)
- [paddle/phi/kernels/gpu/index_elementwise_get_kernel.cu](paddle/phi/kernels/gpu/index_elementwise_get_kernel.cu)
- [paddle/phi/kernels/gpu/index_elementwise_put_grad_kernel.cu](paddle/phi/kernels/gpu/index_elementwise_put_grad_kernel.cu)
- [paddle/phi/kernels/gpu/index_elementwise_put_kernel.cu](paddle/phi/kernels/gpu/index_elementwise_put_kernel.cu)
- [paddle/phi/kernels/stride/indexing_kernel.cu](paddle/phi/kernels/stride/indexing_kernel.cu)
- [paddle/pir/include/dialect/shape/utils/original_attributes_filter.h](paddle/pir/include/dialect/shape/utils/original_attributes_filter.h)
- [paddle/pir/src/dialect/shape/utils/original_attributes_filter.cc](paddle/pir/src/dialect/shape/utils/original_attributes_filter.cc)
- [python/paddle/jit/dy2static/py_layer.py](python/paddle/jit/dy2static/py_layer.py)
- [python/paddle/jit/sot/infer_meta.py](python/paddle/jit/sot/infer_meta.py)
- [python/paddle/jit/sot/opcode_translator/executor/executor_cache.py](python/paddle/jit/sot/opcode_translator/executor/executor_cache.py)
- [python/paddle/jit/sot/opcode_translator/executor/function_graph.py](python/paddle/jit/sot/opcode_translator/executor/function_graph.py)
- [python/paddle/jit/sot/opcode_translator/executor/guard.py](python/paddle/jit/sot/opcode_translator/executor/guard.py)
- [python/paddle/jit/sot/opcode_translator/executor/instr_flag.py](python/paddle/jit/sot/opcode_translator/executor/instr_flag.py)
- [python/paddle/jit/sot/opcode_translator/executor/opcode_executor.py](python/paddle/jit/sot/opcode_translator/executor/opcode_executor.py)
- [python/paddle/jit/sot/opcode_translator/executor/opcode_inline_executor.py](python/paddle/jit/sot/opcode_translator/executor/opcode_inline_executor.py)
- [python/paddle/jit/sot/opcode_translator/executor/pycode_generator.py](python/paddle/jit/sot/opcode_translator/executor/pycode_generator.py)
- [python/paddle/jit/sot/opcode_translator/executor/tracker.py](python/paddle/jit/sot/opcode_translator/executor/tracker.py)
- [python/paddle/jit/sot/opcode_translator/executor/variable_dispatch.py](python/paddle/jit/sot/opcode_translator/executor/variable_dispatch.py)
- [python/paddle/jit/sot/opcode_translator/executor/variables/__init__.py](python/paddle/jit/sot/opcode_translator/executor/variables/__init__.py)
- [python/paddle/jit/sot/opcode_translator/executor/variables/base.py](python/paddle/jit/sot/opcode_translator/executor/variables/base.py)
- [python/paddle/jit/sot/opcode_translator/executor/variables/basic.py](python/paddle/jit/sot/opcode_translator/executor/variables/basic.py)
- [python/paddle/jit/sot/opcode_translator/executor/variables/callable.py](python/paddle/jit/sot/opcode_translator/executor/variables/callable.py)
- [python/paddle/jit/sot/opcode_translator/executor/variables/container.py](python/paddle/jit/sot/opcode_translator/executor/variables/container.py)
- [python/paddle/jit/sot/opcode_translator/executor/variables/iter.py](python/paddle/jit/sot/opcode_translator/executor/variables/iter.py)
- [python/paddle/jit/sot/opcode_translator/executor/virtual_frame.py](python/paddle/jit/sot/opcode_translator/executor/virtual_frame.py)
- [python/paddle/jit/sot/opcode_translator/instruction_utils/__init__.py](python/paddle/jit/sot/opcode_translator/instruction_utils/__init__.py)
- [python/paddle/jit/sot/opcode_translator/instruction_utils/instruction_pass.py](python/paddle/jit/sot/opcode_translator/instruction_utils/instruction_pass.py)
- [python/paddle/jit/sot/opcode_translator/instruction_utils/instruction_utils.py](python/paddle/jit/sot/opcode_translator/instruction_utils/instruction_utils.py)
- [python/paddle/jit/sot/opcode_translator/instruction_utils/opcode_analysis.py](python/paddle/jit/sot/opcode_translator/instruction_utils/opcode_analysis.py)
- [python/paddle/jit/sot/opcode_translator/instruction_utils/opcode_info.py](python/paddle/jit/sot/opcode_translator/instruction_utils/opcode_info.py)
- [python/paddle/jit/sot/symbolic/compile_cache.py](python/paddle/jit/sot/symbolic/compile_cache.py)
- [python/paddle/jit/sot/translate.py](python/paddle/jit/sot/translate.py)
- [python/paddle/jit/sot/utils/__init__.py](python/paddle/jit/sot/utils/__init__.py)
- [python/paddle/jit/sot/utils/envs.py](python/paddle/jit/sot/utils/envs.py)
- [python/paddle/jit/sot/utils/exceptions.py](python/paddle/jit/sot/utils/exceptions.py)
- [python/paddle/jit/sot/utils/info_collector.py](python/paddle/jit/sot/utils/info_collector.py)
- [python/paddle/jit/sot/utils/utils.py](python/paddle/jit/sot/utils/utils.py)
- [python/paddle/static/nn/static_pylayer.py](python/paddle/static/nn/static_pylayer.py)
- [test/auto_parallel/pir/test_elementwise_spmd_rule.py](test/auto_parallel/pir/test_elementwise_spmd_rule.py)
- [test/auto_parallel/reshard_api.py](test/auto_parallel/reshard_api.py)
- [test/collective/fleet/c_comm_init_op.py](test/collective/fleet/c_comm_init_op.py)
- [test/dygraph_to_static/test_ifelse.py](test/dygraph_to_static/test_ifelse.py)
- [test/dygraph_to_static/test_pylayer.py](test/dygraph_to_static/test_pylayer.py)
- [test/ir/inference/test_onednn_matmul_elementwise_add_fuse_pass.py](test/ir/inference/test_onednn_matmul_elementwise_add_fuse_pass.py)
- [test/legacy_test/test_pylayer_op.py](test/legacy_test/test_pylayer_op.py)
- [test/sot/test_09_f_string.py](test/sot/test_09_f_string.py)
- [test/sot/test_analysis_inputs.py](test/sot/test_analysis_inputs.py)
- [test/sot/test_break_graph.py](test/sot/test_break_graph.py)
- [test/sot/test_call_ast.py](test/sot/test_call_ast.py)
- [test/sot/test_delete_fast.py](test/sot/test_delete_fast.py)
- [test/sot/test_enum.py](test/sot/test_enum.py)
- [test/sot/test_faster_guard.py](test/sot/test_faster_guard.py)
- [test/sot/test_force_breakgraph_api.py](test/sot/test_force_breakgraph_api.py)
- [test/sot/test_force_dynamic.py](test/sot/test_force_dynamic.py)
- [test/sot/test_numpy.py](test/sot/test_numpy.py)
- [test/sot/test_numpy_array.py](test/sot/test_numpy_array.py)
- [test/sot/test_numpy_var_if.py](test/sot/test_numpy_var_if.py)
- [test/sot/test_sot_dynamic_shape.py](test/sot/test_sot_dynamic_shape.py)
- [test/sot/test_trace_list_arg.py](test/sot/test_trace_list_arg.py)
- [tools/get_quick_disable_lt.py](tools/get_quick_disable_lt.py)

</details>



## Purpose and Scope

This document describes the three execution paradigms supported by PaddlePaddle: **Eager Mode** (dynamic graph), **Static Graph Execution**, and **JIT Compilation with SOT** (Symbolic Opcode Translator). These modes represent different trade-offs between flexibility, ease-of-use, and performance optimization.

- For information about the automatic differentiation system that works across execution modes, see [Automatic Differentiation](#3)
- For details on distributed training support, see [Distributed Training](#5)
- For inference-specific optimizations, see [Inference and Optimization](#6)

## Execution Paradigm Overview

PaddlePaddle supports three distinct execution paradigms, each suited for different use cases:

| Mode | Graph Type | Compilation | Primary Use Case | Performance | Flexibility |
|------|-----------|-------------|------------------|-------------|-------------|
| **Eager Mode** | Dynamic | None | Development, debugging, research | Baseline | High - Python control flow works naturally |
| **Static Graph** | Static | Explicit via `paddle.jit.to_static` | Training with known structure | High - full optimization | Low - Python control flow must be traced |
| **JIT with SOT** | Hybrid | Automatic via bytecode translation | Training with Python features | High - selective compilation | Medium - most Python features supported |

The execution path divergence happens at the Python API level, as shown below:

```mermaid
graph TB
    UserCode["User Python Code<br/>paddle.nn.Linear, paddle.matmul, etc."]
    
    EagerPath["Eager Path:<br/>_C_ops.matmul"]
    StaticPath["Static Path:<br/>paddle.jit.to_static"]
    SOTPath["SOT Path:<br/>@paddle.jit.to_static with SOT enabled"]
    
    EagerMethod["eager_method.cc<br/>TensorObject methods"]
    PIRBuilder["pir::Builder<br/>Construct PIR Program"]
    OpcodeExecutor["OpcodeExecutor<br/>Translate Python bytecode"]
    
    KernelDispatch["KernelFactory::SelectKernel<br/>phi::Kernel dispatch"]
    PDOpToKernel["PdOpToKernelPass<br/>Convert pd_op to kernel_op"]
    FunctionGraph["FunctionGraph<br/>Build computation graph"]
    
    Execute1["Execute on Device<br/>CPU/GPU/XPU"]
    PIRInterpreter["PirInterpreter<br/>Execute PIR instructions"]
    CompileAndCache["Compile & Cache<br/>Generate optimized code"]
    
    UserCode --> EagerPath
    UserCode --> StaticPath
    UserCode --> SOTPath
    
    EagerPath --> EagerMethod
    StaticPath --> PIRBuilder
    SOTPath --> OpcodeExecutor
    
    EagerMethod --> KernelDispatch
    PIRBuilder --> PDOpToKernel
    OpcodeExecutor --> FunctionGraph
    
    KernelDispatch --> Execute1
    PDOpToKernel --> PIRInterpreter
    FunctionGraph --> CompileAndCache
    
    PIRInterpreter --> Execute1
    CompileAndCache --> PIRInterpreter
```

**Sources:** [Diagram 3 from high-level diagrams](), [paddle/fluid/pybind/eager_method.cc](), [paddle/fluid/pir/transforms/pd_op_to_kernel_pass.cc](), [python/paddle/jit/sot/opcode_translator/executor/opcode_executor.py](), [paddle/fluid/framework/new_executor/pir_interpreter.cc]()

## Dynamic Graph (Eager Mode)

### Overview

Eager mode is PaddlePaddle's default execution paradigm, providing immediate operation execution without building a computation graph. Each operation executes as soon as it's called from Python, making it ideal for development, debugging, and research workflows.

**Key characteristics:**
- Operations execute immediately when called
- No graph construction or compilation phase
- Python control flow (if/for/while) works naturally
- Straightforward debugging with standard Python tools
- Baseline performance without graph-level optimizations

### Execution Flow

When a user calls a tensor operation in eager mode, the execution follows this path:

```mermaid
graph LR
    PythonAPI["Python API<br/>tensor.matmul(other)"]
    COps["_C_ops module<br/>Python extension"]
    EagerMethod["eager_method.cc<br/>tensor_method_matmul"]
    EagerUtils["eager_utils.cc<br/>CastPyArg2Tensor"]
    
    GeneratedAPI["Generated API<br/>matmul_ad_func"]
    KernelFactory["KernelFactory<br/>SelectKernelOrThrowError"]
    KernelKey["KernelKey<br/>backend, dtype, layout"]
    
    PhiKernel["phi::Kernel<br/>MatmulKernel<T, Context>"]
    AutogradMeta["AutogradMeta<br/>GradNode construction"]
    
    PythonAPI --> COps
    COps --> EagerMethod
    EagerMethod --> EagerUtils
    EagerUtils --> GeneratedAPI
    
    GeneratedAPI --> KernelFactory
    KernelFactory --> KernelKey
    KernelKey --> PhiKernel
    
    GeneratedAPI --> AutogradMeta
    
    PhiKernel --> Result["Return Result<br/>paddle::Tensor"]
    AutogradMeta --> Result
```

**Sources:** [paddle/fluid/pybind/eager_method.cc:1-100](), [paddle/fluid/pybind/eager_utils.cc:1-50](), [Diagram 7 from high-level diagrams]()

### Key Components

**1. Python Tensor API Layer**

The entry point for eager execution is the Python `paddle.Tensor` API, which exposes methods like `add`, `matmul`, `reshape`, etc.

```python
# User code
x = paddle.randn([2, 3])
y = paddle.randn([3, 4])
z = x.matmul(y)  # Executes immediately
```

**Sources:** [python/paddle/jit/sot/opcode_translator/executor/variables/basic.py:420-850]()

**2. C++ Eager Execution Layer**

Python operations dispatch to C++ through the `_C_ops` extension module, which maps to functions in `eager_method.cc`:

- `TensorObject` represents Python tensor objects in C++
- Methods like `tensor_method_numpy`, `tensor_method__copy_to` handle tensor operations
- Type conversion utilities in `eager_utils.cc` bridge Python and C++ types

**Sources:** [paddle/fluid/pybind/eager_method.cc:1-700](), [paddle/fluid/pybind/eager_utils.cc:58-200]()

**3. Kernel Dispatch**

The `KernelFactory` selects the appropriate kernel based on:
- Device backend (CPU, GPU, XPU, etc.)
- Data type (float32, float16, int64, etc.)
- Data layout (NCHW, NHWC, etc.)

```mermaid
graph TB
    Input["Tensor Input<br/>dtype, place, layout"]
    
    ParseKey["Parse KernelKey<br/>backend from place<br/>dtype from tensor<br/>layout from tensor"]
    
    Query["KernelFactory::SelectKernel<br/>Query registered kernels"]
    
    CPUKernel["CPU Kernel<br/>Eigen, OneDNN"]
    GPUKernel["GPU Kernel<br/>CUDA, cuDNN"]
    XPUKernel["XPU Kernel<br/>XDNN, XHPC"]
    
    Execute["Execute Kernel<br/>phi::DenseTensor operations"]
    
    Input --> ParseKey
    ParseKey --> Query
    
    Query --> CPUKernel
    Query --> GPUKernel
    Query --> XPUKernel
    
    CPUKernel --> Execute
    GPUKernel --> Execute
    XPUKernel --> Execute
```

**Sources:** [Diagram 7 from high-level diagrams](), [paddle/fluid/pybind/eager_method.cc]()

**4. Autograd Meta Construction**

For operations requiring gradient computation, `AutogradMeta` and `GradNode` objects are constructed during forward execution to enable backward propagation.

**Sources:** [paddle/fluid/pybind/eager_method.cc:20-30](), [Diagram 2 from high-level diagrams]()

### Memory Management

Eager mode uses immediate memory allocation and relies on reference counting for tensor lifecycle management. The `Allocator` manages device memory with strategies like:
- `auto_growth`: dynamically grow memory pools
- `naive`: allocate and free immediately

**Sources:** [Diagram 5 from high-level diagrams]()

### Limitations

While eager mode provides maximum flexibility, it has performance limitations:
- No graph-level optimization (operator fusion, memory planning)
- Higher Python-C++ crossing overhead
- Limited operator scheduling opportunities
- Cannot apply static analysis optimizations

These limitations motivate the need for static graph execution and JIT compilation.

**Sources:** [Diagram 3 from high-level diagrams]()

## Static Graph Execution

### Overview

Static graph execution compiles a computation graph into a `pir::Program` (Program Intermediate Representation) before execution. This enables comprehensive optimizations but requires the graph structure to be known ahead of time.

**Key characteristics:**
- Explicit graph construction via `paddle.jit.to_static` or `paddle.static` API
- Full program optimization before execution
- Efficient execution through the `PirInterpreter`
- Requires static control flow (Python if/for/while must be traced or converted)

### PIR Program Construction

Static execution begins by constructing a PIR program that represents the computation graph:

```mermaid
graph TB
    UserCode["User Code<br/>@paddle.jit.to_static<br/>def forward(x): ..."]
    
    Translate["dy2static.convert<br/>AST transformation"]
    
    BuilderAPI["pir::Builder API<br/>Build PIR operations"]
    
    Program["pir::Program<br/>Blocks and Operations"]
    
    PdOp["pd_op dialect<br/>High-level operations"]
    
    UserCode --> Translate
    Translate --> BuilderAPI
    BuilderAPI --> Program
    Program --> PdOp
    
    InferMeta["InferMeta<br/>Shape/dtype inference"]
    PdOp --> InferMeta
    
    SymShape["Symbolic Shape Analysis<br/>DimExpr, Constraints"]
    InferMeta --> SymShape
```

**Sources:** [paddle/fluid/pir/dialect/operator/ir/manual_op.cc:1-50](), [Diagram 1 from high-level diagrams]()

### Transformation: pd_op to kernel_op

The core transformation for static execution is the `PdOpToKernelPass`, which converts high-level operator IR (`pd_op` dialect) to executable kernel IR (`kernel_op` dialect):

**Transformation Process:**

1. **Operator Analysis**: Parse each `pd_op` operation to determine required transformations
2. **Kernel Selection**: Select appropriate kernel based on device, dtype, layout
3. **Type Conversion**: Convert `DenseTensorType` to `AllocatedDenseTensorType` with concrete device placement
4. **Insertion of Data Transfer**: Add `memcpy_h2d` / `memcpy_d2h` operations where needed
5. **Layout Transformation**: Insert layout conversion operations (NCHW ↔ NHWC) if needed

```mermaid
graph TB
    PDOp["pd_op.matmul<br/>DenseTensorType<br/>device-agnostic"]
    
    InferKernelKey["InferKernelKey<br/>Determine backend, dtype, layout"]
    
    SelectKernel["SelectKernel<br/>phi::KernelFactory::SelectKernel"]
    
    ConvertType["ConvertOpTypeToKernelType<br/>DenseTensorType → AllocatedDenseTensorType"]
    
    CheckTransfer["Need Place Transfer?<br/>Check input/output devices"]
    
    InsertMemcpy["Insert memcpy_h2d/memcpy_d2h<br/>AddPlaceTransferOp"]
    
    KernelOp["kernel_op.matmul<br/>AllocatedDenseTensorType<br/>specific device placement"]
    
    PDOp --> InferKernelKey
    InferKernelKey --> SelectKernel
    SelectKernel --> ConvertType
    ConvertType --> CheckTransfer
    
    CheckTransfer -->|Yes| InsertMemcpy
    CheckTransfer -->|No| KernelOp
    InsertMemcpy --> KernelOp
```

**Sources:** [paddle/fluid/pir/transforms/pd_op_to_kernel_pass.cc:1-260](), [paddle/fluid/pir/transforms/pd_op_to_kernel_pass.cc:479-565]()

### Key Transformation Logic

**Kernel Key Inference:**

The `KernelKey` encapsulates backend, dtype, and layout information needed for kernel selection:

```cpp
// Simplified from pd_op_to_kernel_pass.cc
phi::KernelKey GetKernelKey(Operation* op, 
                            const std::vector<pir::Value>& inputs) {
  phi::Backend backend = ParseBackend(op);
  phi::DataType dtype = ParseDataType(op, inputs);
  phi::DataLayout layout = ParseDataLayout(op, inputs);
  return phi::KernelKey(backend, layout, dtype);
}
```

**Sources:** [paddle/fluid/pir/transforms/pd_op_to_kernel_pass.cc:200-260]()

**Place Transfer Operations:**

When tensors need to move between devices, transfer operations are inserted:

- `memcpy_h2d`: CPU to GPU/XPU transfer
- `memcpy_d2h`: GPU/XPU to CPU transfer
- `memcpy_d2h_multi_io`: Multi-output device-to-host transfer

**Sources:** [paddle/fluid/pir/transforms/pd_op_to_kernel_pass.cc:479-565]()

**Fallback to CPU:**

Some operations may fallback to CPU execution:
- Custom device operations in blacklist
- Missing GPU/XPU kernel implementations
- Operations marked with `kForceBackendAttr = "cpu"`

**Sources:** [paddle/fluid/pir/transforms/pd_op_to_kernel_pass.cc:214-259]()

### PIR Interpreter Execution

The `PirInterpreter` executes the transformed PIR program:

```mermaid
graph TB
    Program["pir::Program<br/>Transformed to kernel_op"]
    
    BuildInstr["Build Instructions<br/>PhiKernelInstruction<br/>CustomKernelInstruction<br/>ControlFlowInstruction"]
    
    AnalyzeDep["Dependency Analysis<br/>ir_dependency_builder_<br/>Build instruction DAG"]
    
    StreamAnalysis["Stream Analysis<br/>ir_stream_analyzer_<br/>Assign CUDA streams"]
    
    ScheduleInstr["Schedule Instructions<br/>Async work queue<br/>Event synchronization"]
    
    Execute["Execute Instructions<br/>PhiKernelInstruction::Run<br/>Call phi::Kernel"]
    
    Program --> BuildInstr
    BuildInstr --> AnalyzeDep
    AnalyzeDep --> StreamAnalysis
    StreamAnalysis --> ScheduleInstr
    ScheduleInstr --> Execute
```

**Sources:** [paddle/fluid/framework/new_executor/pir_interpreter.cc:132-200](), [paddle/fluid/framework/new_executor/pir_interpreter.cc:1-100]()

### Instruction Types

The interpreter creates different instruction types based on operation characteristics:

| Instruction Type | Purpose | Example Operations |
|-----------------|---------|-------------------|
| `PhiKernelInstruction` | Execute phi kernels | matmul, conv2d, relu |
| `CustomKernelInstruction` | Custom device ops | XPU-specific operations |
| `LegacyKernelInstruction` | Old fluid framework ops | Legacy operators |
| `IfInstruction` | Conditional branching | `pd_op.if` |
| `WhileInstruction` | Loop execution | `pd_op.while` |
| `CINNJitInstruction` | CINN compiled kernels | Fused operations |

**Sources:** [paddle/fluid/framework/new_executor/pir_interpreter.cc:95-100]()

### Execution Modes: Trace vs. Non-Trace

The interpreter supports two execution modes:

**Trace Mode** (Fast path):
- Pre-computed instruction execution order
- No dynamic scheduling overhead
- Used when no asynchronous operations exist

**Non-Trace Mode** (General path):
- Dynamic instruction scheduling based on dependencies
- Supports asynchronous operations
- Handles control flow operations

**Sources:** [paddle/fluid/framework/new_executor/pir_interpreter.cc:118-125]()

### Optimization Opportunities

Static graph execution enables numerous optimizations:

1. **Operator Fusion**: Combine multiple operations (e.g., conv + bn + relu)
2. **Memory Planning**: Pre-allocate and reuse memory buffers
3. **Operator Scheduling**: Overlap computation and communication
4. **Constant Folding**: Evaluate constant expressions at compile time
5. **Dead Code Elimination**: Remove unused computations

**Sources:** [Diagram 1 from high-level diagrams](), [Diagram 2 from high-level diagrams]()

## JIT Compilation with SOT

### Overview

The **Symbolic Opcode Translator (SOT)** provides Just-In-Time (JIT) compilation by automatically translating Python bytecode to optimized static graphs. This combines the flexibility of eager mode with the performance of static graphs.

**Key innovation:** SOT enables most Python control flow and language features to work naturally while still achieving static graph optimization, bridging the gap between the other two modes.

**Key characteristics:**
- Automatic graph construction from Python bytecode
- Guard-based caching for reusing compiled code
- Support for Python control flow (if/for/while/break/continue)
- Gradual compilation - only hot paths are compiled
- Transparent to users - Python code works unchanged

**Sources:** [python/paddle/jit/sot/opcode_translator/executor/opcode_executor.py:1-50]()

### SOT Architecture

```mermaid
graph TB
    UserFunc["User Function<br/>def forward(x, y):"]
    
    Decorator["@paddle.jit.to_static<br/>Enable SOT"]
    
    EvalFrame["Custom Frame Evaluator<br/>_custom_eval_frame"]
    
    GetBytecode["Get Python Bytecode<br/>code.co_code"]
    
    CheckCache["Check Cache<br/>OpcodeExecutorCache"]
    
    CacheHit["Cache Hit<br/>Execute compiled code"]
    CacheCheck["Check Guards<br/>Validate assumptions"]
    
    OpcodeExecutor["OpcodeExecutor<br/>Simulate bytecode execution"]
    
    FunctionGraph["FunctionGraph<br/>Build computation graph"]
    
    CompileSIR["Compile to StatementIR<br/>Generate static graph"]
    
    GenResume["Generate Resume Functions<br/>Handle graph breaks"]
    
    CacheResult["Cache Result<br/>Store with guards"]
    
    UserFunc --> Decorator
    Decorator --> EvalFrame
    EvalFrame --> GetBytecode
    GetBytecode --> CheckCache
    
    CheckCache -->|Hit| CacheCheck
    CheckCache -->|Miss| OpcodeExecutor
    
    CacheCheck -->|Valid| CacheHit
    CacheCheck -->|Invalid| OpcodeExecutor
    
    OpcodeExecutor --> FunctionGraph
    FunctionGraph --> CompileSIR
    CompileSIR --> GenResume
    GenResume --> CacheResult
    CacheResult --> CacheHit
```

**Sources:** [python/paddle/jit/sot/opcode_translator/executor/opcode_executor.py:390-450](), [python/paddle/jit/sot/opcode_translator/executor/executor_cache.py:1-100]()

### Bytecode Translation Process

SOT translates Python bytecode instructions to graph operations through simulation:

**1. Opcode Execution Simulation**

The `OpcodeExecutor` maintains a virtual stack and simulates Python bytecode execution:

```mermaid
graph LR
    Instruction["Python Instruction<br/>LOAD_FAST, BINARY_ADD, etc."]
    
    VirtualStack["Virtual Stack<br/>VariableStack"]
    
    Variables["Variable Objects<br/>TensorVariable<br/>ConstantVariable<br/>ContainerVariable"]
    
    GraphOps["Graph Operations<br/>Record tensor operations<br/>in FunctionGraph"]
    
    Instruction --> VirtualStack
    VirtualStack --> Variables
    Variables --> GraphOps
    
    SideEffects["Side Effects<br/>Track mutations<br/>Print statements"]
    Variables --> SideEffects
```

**Sources:** [python/paddle/jit/sot/opcode_translator/executor/opcode_executor.py:611-670]()

**2. Variable Abstraction**

SOT uses `VariableBase` subclasses to abstract Python objects:

| Variable Type | Represents | Graph Behavior |
|--------------|------------|----------------|
| `TensorVariable` | `paddle.Tensor` | Records operations in graph |
| `ConstantVariable` | Python literals (int, float, str) | Used directly, no graph op |
| `ContainerVariable` | list, tuple, dict | Tracks element operations |
| `SymbolicVariable` | Dynamic shape dimensions | Symbolic shape computation |
| `CallableVariable` | Functions, methods | May inline or break graph |

**Sources:** [python/paddle/jit/sot/opcode_translator/executor/variables/basic.py:185-850](), [python/paddle/jit/sot/opcode_translator/executor/variables/callable.py:140-240]()

**3. Opcode Handling Examples**

**BINARY_ADD instruction:**
```python
# In OpcodeExecutor.BINARY_ADD
def BINARY_ADD(self, instr):
    b = self.stack.pop()  # Right operand
    a = self.stack.pop()  # Left operand
    # Dispatch to appropriate handler based on types
    result = BuiltinVariable(operator.add, self._graph)(a, b)
    self.stack.push(result)
```

**CALL_FUNCTION instruction:**
```python
# Simplified from OpcodeExecutor.CALL_FUNCTION
def CALL_FUNCTION(self, instr):
    args = self.stack.pop_n(instr.arg)  # Pop arguments
    fn = self.stack.pop()  # Pop function
    # May inline function or break graph
    result = fn.call_function(*args)
    self.stack.push(result)
```

**Sources:** [python/paddle/jit/sot/opcode_translator/executor/opcode_executor.py:843-877]()

### FunctionGraph Construction

The `FunctionGraph` records tensor operations during bytecode simulation:

```mermaid
graph TB
    OpCall["Operation Call<br/>graph.call_paddle_api(paddle.matmul, ...)"]
    
    InferMeta["Infer Meta<br/>Shape/dtype inference<br/>ast_infer_meta"]
    
    CreateSymbol["Create Symbol<br/>Symbol('var_0', 'var_1', ...)"]
    
    SIRBuilder["StatementIRBuilder<br/>Build StatementIR nodes"]
    
    TrackInputs["Track Inputs<br/>Add to input set"]
    
    TrackOutputs["Track Outputs<br/>Add to output set"]
    
    UpdateMeta["Update TensorVariable.meta<br/>Store inferred metadata"]
    
    OpCall --> InferMeta
    InferMeta --> CreateSymbol
    CreateSymbol --> SIRBuilder
    
    OpCall --> TrackInputs
    OpCall --> TrackOutputs
    OpCall --> UpdateMeta
```

**Sources:** [python/paddle/jit/sot/opcode_translator/executor/function_graph.py:230-350]()

### Graph Breaks

SOT may "break the graph" when encountering unsupported operations:

**Break Graph Scenarios:**
- Data-dependent control flow (if on tensor value)
- Unsupported Python operations
- Dynamic shape operations beyond symbolic capabilities
- Certain random operations
- User-requested breaks (`psdb.breakgraph()`)

**Resume Function Generation:**

When a graph break occurs, SOT generates a "resume function" to continue execution:

```python
# Generated resume function (conceptual)
def resume_fn(remaining_locals):
    # Resume Python execution from break point
    # May trigger another SOT compilation
    ...
```

**Sources:** [python/paddle/jit/sot/opcode_translator/executor/pycode_generator.py:80-85](), [python/paddle/jit/sot/opcode_translator/executor/opcode_executor.py:475-488]()

### Guard System

Guards ensure cached compiled code remains valid:

**Guard Types:**

```mermaid
graph TB
    Guards["Guard Checks"]
    
    ShapeGuard["Shape Guards<br/>tensor.shape == [2, 3]<br/>tensor.shape[0] >= 4"]
    
    DtypeGuard["Dtype Guards<br/>tensor.dtype == float32"]
    
    ValueGuard["Value Guards<br/>For constants and attributes"]
    
    TypeGuard["Type Guards<br/>type(x) == list"]
    
    LengthGuard["Length Guards<br/>len(container) == 5"]
    
    Guards --> ShapeGuard
    Guards --> DtypeGuard
    Guards --> ValueGuard
    Guards --> TypeGuard
    Guards --> LengthGuard
```

**Sources:** [python/paddle/jit/sot/opcode_translator/executor/variables/basic.py:576-690](), [python/paddle/jit/sot/opcode_translator/executor/guard.py]()

**Guard Checking:**

Guards are evaluated before executing cached code:

```python
# Conceptual guard checking
def check_guards(frame, guards):
    for guard in guards:
        if not guard(frame):
            return False  # Cache invalid
    return True  # Cache valid
```

**Faster Guard Implementation:**

PaddlePaddle includes optimized C++ guard checking:

```cpp
// From paddle/fluid/pybind/sot/guards.h
class GuardNodeBase {
  virtual bool check_guard(PyObject* frame) = 0;
};

class ShapeMatchGuard : public GuardNodeBase {
  // Fast shape checking without Python overhead
};
```

**Sources:** [paddle/fluid/pybind/sot/guards.h:1-50](), [paddle/fluid/pybind/sot/guards.cc:1-50]()

### Caching Strategy

The `OpcodeExecutorCache` implements a multi-level caching strategy:

**Cache Levels:**

1. **Guard Cache**: Fast path with compiled guards
2. **Function Cache**: Per-function cache with multiple guard chains
3. **Global Cache**: Cross-function shared compilation results

```mermaid
graph TB
    Entry["Function Call<br/>forward(x, y)"]
    
    FuncCache["Function-level Cache<br/>Keyed by code object"]
    
    GuardCheck1["Guard Chain 1<br/>Check guards"]
    GuardCheck2["Guard Chain 2<br/>Check guards"]
    GuardCheckN["Guard Chain N<br/>Check guards"]
    
    Execute["Execute Cached Code<br/>Fast path"]
    
    Recompile["Recompile<br/>Create new guard chain"]
    
    Entry --> FuncCache
    FuncCache --> GuardCheck1
    FuncCache --> GuardCheck2
    FuncCache --> GuardCheckN
    
    GuardCheck1 -->|Valid| Execute
    GuardCheck2 -->|Valid| Execute
    GuardCheckN -->|Valid| Execute
    
    GuardCheck1 -->|Invalid| GuardCheck2
    GuardCheck2 -->|Invalid| GuardCheckN
    GuardCheckN -->|Invalid| Recompile
    
    Recompile --> Execute
```

**Sources:** [python/paddle/jit/sot/opcode_translator/executor/executor_cache.py:54-150]()

### Dynamic Shape Support

SOT includes symbolic shape analysis for dynamic dimensions:

**Symbolic Variables:**

```python
# Conceptual example
def forward(x):  # x.shape may vary
    # SOT creates symbolic shape: [S0, S1]
    y = x + 1  # Shape: [S0, S1]
    z = y.reshape([-1, 4])  # Shape: [(S0*S1)/4, 4]
    return z
```

**Constraint Tracking:**

SOT tracks constraints on symbolic dimensions:
- `S0 >= 4` (minimum dimension)
- `S0 % 2 == 0` (divisibility)
- Relationships between dimensions

**Sources:** [python/paddle/jit/sot/opcode_translator/executor/variables/basic.py:430-490](), [python/paddle/jit/sot/symbolic_shape/]()

### SOT Performance Benefits

**Compilation Overhead vs. Execution Speedup:**

- First execution: Incurs compilation overhead
- Subsequent executions: Benefit from optimized graph
- Cache hit rate typically high in training loops

**Optimizations Enabled:**

1. **Operator Fusion**: Combine operations like in static mode
2. **Memory Planning**: Reuse buffers across iterations
3. **Reduced Python Overhead**: Most operations in compiled graph
4. **Selective Compilation**: Only compile performance-critical sections

**When SOT Helps Most:**

- Training loops with consistent input shapes
- Models with mostly tensor operations
- Limited Python control flow
- Repeated function calls with similar inputs

**Sources:** [python/paddle/jit/sot/utils/envs.py:1-50]()

## Execution Mode Selection Guide

### Decision Matrix

| Scenario | Recommended Mode | Rationale |
|----------|------------------|-----------|
| Development/Debugging | Eager Mode | Full Python flexibility, easy debugging |
| Research/Prototyping | Eager Mode or SOT | Natural Python, SOT adds performance |
| Production Training | SOT or Static Graph | Best performance, SOT easier to adopt |
| Inference Deployment | Static Graph | Maximum optimization, smallest overhead |
| Dynamic Inputs/Control Flow | SOT | Handles most dynamic patterns |
| Custom CUDA Kernels | Eager Mode or Static | Direct kernel integration |

### Mode Transitions

**Eager → SOT:**
```python
# Original eager code
def forward(x, y):
    return paddle.matmul(x, y)

# Add decorator for SOT
@paddle.jit.to_static
def forward(x, y):
    return paddle.matmul(x, y)
```

**SOT → Static Graph:**
```python
# SOT handles this automatically
@paddle.jit.to_static
def forward(x, y):
    # SOT compiles to static graph internally
    return paddle.matmul(x, y)
```

**Static Graph Export:**
```python
# Save for deployment
paddle.jit.save(layer, "model", input_spec=[...])
```

**Sources:** [paddle/fluid/pybind/jit.cc:1-50]()

### Performance Considerations

**Eager Mode:**
- Python call overhead on every operation
- No graph-level optimization
- Best for: Flexibility, debugging

**Static Graph:**
- One-time compilation cost
- Maximum optimization potential
- Best for: Inference, static models

**SOT:**
- Compilation cost amortized over iterations
- Near-static-graph performance
- Best for: Training with Python features

**Sources:** [Diagram 3 from high-level diagrams]()

## Implementation Files Reference

### Key Source Files by Mode

**Eager Mode:**
- [paddle/fluid/pybind/eager_method.cc]() - Tensor method implementations
- [paddle/fluid/pybind/eager_utils.cc]() - Type conversion utilities
- [paddle/fluid/eager/api/]() - Eager API implementation

**Static Graph:**
- [paddle/fluid/pir/transforms/pd_op_to_kernel_pass.cc]() - IR transformation
- [paddle/fluid/framework/new_executor/pir_interpreter.cc]() - PIR interpreter
- [paddle/fluid/framework/new_executor/instruction/]() - Instruction implementations

**SOT:**
- [python/paddle/jit/sot/opcode_translator/executor/opcode_executor.py]() - Bytecode translator
- [python/paddle/jit/sot/opcode_translator/executor/function_graph.py]() - Graph construction
- [python/paddle/jit/sot/opcode_translator/executor/executor_cache.py]() - Caching system
- [paddle/fluid/pybind/sot/guards.cc]() - Guard checking implementation

**Sources:** [File paths throughout document]()

---

