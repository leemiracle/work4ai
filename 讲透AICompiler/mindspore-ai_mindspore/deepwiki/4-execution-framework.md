<!-- source: DeepWiki mcp.deepwiki.com · repo mindspore-ai/mindspore · page 4 Execution Framework · fetched 2026-11-17 -->

# Execution Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/api_python/mindspore/mindspore.JitConfig.rst](docs/api/api_python/mindspore/mindspore.JitConfig.rst)
- [docs/api/api_python/mindspore/mindspore.get_ps_context.rst](docs/api/api_python/mindspore/mindspore.get_ps_context.rst)
- [docs/api/api_python/mindspore/mindspore.ms_function.rst](docs/api/api_python/mindspore/mindspore.ms_function.rst)
- [docs/api/api_python/mindspore/mindspore.reset_auto_parallel_context.rst](docs/api/api_python/mindspore/mindspore.reset_auto_parallel_context.rst)
- [docs/api/api_python/mindspore/mindspore.set_algo_parameters.rst](docs/api/api_python/mindspore/mindspore.set_algo_parameters.rst)
- [docs/api/api_python/mindspore/mindspore.set_auto_parallel_context.rst](docs/api/api_python/mindspore/mindspore.set_auto_parallel_context.rst)
- [docs/api/api_python/mindspore/mindspore.set_context.rst](docs/api/api_python/mindspore/mindspore.set_context.rst)
- [docs/api/api_python/mindspore/mindspore.set_ps_context.rst](docs/api/api_python/mindspore/mindspore.set_ps_context.rst)
- [docs/api/api_python/ops/mindspore.ops.func_scatter_nd.rst](docs/api/api_python/ops/mindspore.ops.func_scatter_nd.rst)
- [mindspore/ccsrc/backend/common/pass/communication_op_fusion.cc](mindspore/ccsrc/backend/common/pass/communication_op_fusion.cc)
- [mindspore/ccsrc/backend/common/pass/communication_op_fusion.h](mindspore/ccsrc/backend/common/pass/communication_op_fusion.h)
- [mindspore/ccsrc/backend/common/pass/erase_visit_attr.h](mindspore/ccsrc/backend/common/pass/erase_visit_attr.h)
- [mindspore/ccsrc/backend/common/pass/getitem_tuple.h](mindspore/ccsrc/backend/common/pass/getitem_tuple.h)
- [mindspore/ccsrc/backend/common/pass/optimize_dependence.h](mindspore/ccsrc/backend/common/pass/optimize_dependence.h)
- [mindspore/ccsrc/backend/common/pass/optimize_updatestate.h](mindspore/ccsrc/backend/common/pass/optimize_updatestate.h)
- [mindspore/ccsrc/frontend/operator/composite/starred_operation.cc](mindspore/ccsrc/frontend/operator/composite/starred_operation.cc)
- [mindspore/ccsrc/frontend/operator/composite/starred_operation.h](mindspore/ccsrc/frontend/operator/composite/starred_operation.h)
- [mindspore/ccsrc/frontend/optimizer/ad/adjoint.cc](mindspore/ccsrc/frontend/optimizer/ad/adjoint.cc)
- [mindspore/ccsrc/frontend/optimizer/ad/adjoint.h](mindspore/ccsrc/frontend/optimizer/ad/adjoint.h)
- [mindspore/ccsrc/frontend/optimizer/ad/dfunctor.cc](mindspore/ccsrc/frontend/optimizer/ad/dfunctor.cc)
- [mindspore/ccsrc/frontend/optimizer/ad/dfunctor.h](mindspore/ccsrc/frontend/optimizer/ad/dfunctor.h)
- [mindspore/ccsrc/frontend/optimizer/ad/grad.cc](mindspore/ccsrc/frontend/optimizer/ad/grad.cc)
- [mindspore/ccsrc/frontend/optimizer/ad/grad.h](mindspore/ccsrc/frontend/optimizer/ad/grad.h)
- [mindspore/ccsrc/frontend/optimizer/ad/kprim.cc](mindspore/ccsrc/frontend/optimizer/ad/kprim.cc)
- [mindspore/ccsrc/frontend/optimizer/ad/prim_bprop_optimizer.cc](mindspore/ccsrc/frontend/optimizer/ad/prim_bprop_optimizer.cc)
- [mindspore/ccsrc/frontend/optimizer/ad/prim_bprop_optimizer.h](mindspore/ccsrc/frontend/optimizer/ad/prim_bprop_optimizer.h)
- [mindspore/ccsrc/frontend/optimizer/irpass/add_forward_monad_depend.h](mindspore/ccsrc/frontend/optimizer/irpass/add_forward_monad_depend.h)
- [mindspore/ccsrc/frontend/optimizer/irpass/grad_partial_transform.h](mindspore/ccsrc/frontend/optimizer/irpass/grad_partial_transform.h)
- [mindspore/ccsrc/frontend/optimizer/irpass/inline.h](mindspore/ccsrc/frontend/optimizer/irpass/inline.h)
- [mindspore/ccsrc/frontend/optimizer/irpass/j_node_and_user_rematch.h](mindspore/ccsrc/frontend/optimizer/irpass/j_node_and_user_rematch.h)
- [mindspore/ccsrc/frontend/optimizer/irpass/pynative_no_grad_eliminate.h](mindspore/ccsrc/frontend/optimizer/irpass/pynative_no_grad_eliminate.h)
- [mindspore/ccsrc/frontend/optimizer/irpass/symbol_resolver.cc](mindspore/ccsrc/frontend/optimizer/irpass/symbol_resolver.cc)
- [mindspore/ccsrc/frontend/optimizer/irpass/symbol_resolver.h](mindspore/ccsrc/frontend/optimizer/irpass/symbol_resolver.h)
- [mindspore/ccsrc/frontend/parallel/auto_parallel/stage_compute.cc](mindspore/ccsrc/frontend/parallel/auto_parallel/stage_compute.cc)
- [mindspore/ccsrc/frontend/parallel/auto_parallel/stage_compute.h](mindspore/ccsrc/frontend/parallel/auto_parallel/stage_compute.h)
- [mindspore/ccsrc/frontend/parallel/pass/comp_comm_scheduling.cc](mindspore/ccsrc/frontend/parallel/pass/comp_comm_scheduling.cc)
- [mindspore/ccsrc/frontend/parallel/pass/comp_comm_scheduling.h](mindspore/ccsrc/frontend/parallel/pass/comp_comm_scheduling.h)
- [mindspore/ccsrc/include/common/utils/compile_cache_context.h](mindspore/ccsrc/include/common/utils/compile_cache_context.h)
- [mindspore/ccsrc/include/common/utils/parallel_context.h](mindspore/ccsrc/include/common/utils/parallel_context.h)
- [mindspore/ccsrc/pipeline/jit/pi/graph_compiler/abstract_type_deducer.cc](mindspore/ccsrc/pipeline/jit/pi/graph_compiler/abstract_type_deducer.cc)
- [mindspore/ccsrc/pipeline/jit/ps/action.cc](mindspore/ccsrc/pipeline/jit/ps/action.cc)
- [mindspore/ccsrc/pipeline/jit/ps/action.h](mindspore/ccsrc/pipeline/jit/ps/action.h)
- [mindspore/ccsrc/pipeline/jit/ps/compile_cache_manager.cc](mindspore/ccsrc/pipeline/jit/ps/compile_cache_manager.cc)
- [mindspore/ccsrc/pipeline/jit/ps/compile_cache_manager.h](mindspore/ccsrc/pipeline/jit/ps/compile_cache_manager.h)
- [mindspore/ccsrc/pipeline/jit/ps/fallback.cc](mindspore/ccsrc/pipeline/jit/ps/fallback.cc)
- [mindspore/ccsrc/pipeline/jit/ps/fallback.h](mindspore/ccsrc/pipeline/jit/ps/fallback.h)
- [mindspore/ccsrc/pipeline/jit/ps/init.cc](mindspore/ccsrc/pipeline/jit/ps/init.cc)
- [mindspore/ccsrc/pipeline/jit/ps/parse/data_converter.cc](mindspore/ccsrc/pipeline/jit/ps/parse/data_converter.cc)
- [mindspore/ccsrc/pipeline/jit/ps/parse/data_converter.h](mindspore/ccsrc/pipeline/jit/ps/parse/data_converter.h)
- [mindspore/ccsrc/pipeline/jit/ps/parse/function_block.cc](mindspore/ccsrc/pipeline/jit/ps/parse/function_block.cc)
- [mindspore/ccsrc/pipeline/jit/ps/parse/function_block.h](mindspore/ccsrc/pipeline/jit/ps/parse/function_block.h)
- [mindspore/ccsrc/pipeline/jit/ps/parse/parse.cc](mindspore/ccsrc/pipeline/jit/ps/parse/parse.cc)
- [mindspore/ccsrc/pipeline/jit/ps/parse/parse.h](mindspore/ccsrc/pipeline/jit/ps/parse/parse.h)
- [mindspore/ccsrc/pipeline/jit/ps/parse/parse_base.h](mindspore/ccsrc/pipeline/jit/ps/parse/parse_base.h)
- [mindspore/ccsrc/pipeline/jit/ps/parse/resolve.cc](mindspore/ccsrc/pipeline/jit/ps/parse/resolve.cc)
- [mindspore/ccsrc/pipeline/jit/ps/parse/resolve.h](mindspore/ccsrc/pipeline/jit/ps/parse/resolve.h)
- [mindspore/ccsrc/pipeline/jit/ps/pass.h](mindspore/ccsrc/pipeline/jit/ps/pass.h)
- [mindspore/ccsrc/pipeline/jit/ps/pipeline.cc](mindspore/ccsrc/pipeline/jit/ps/pipeline.cc)
- [mindspore/ccsrc/pipeline/jit/ps/pipeline.h](mindspore/ccsrc/pipeline/jit/ps/pipeline.h)
- [mindspore/ccsrc/pipeline/jit/ps/resource.cc](mindspore/ccsrc/pipeline/jit/ps/resource.cc)
- [mindspore/ccsrc/pipeline/jit/ps/resource.h](mindspore/ccsrc/pipeline/jit/ps/resource.h)
- [mindspore/ccsrc/pipeline/jit/ps/static_analysis/auto_monad.cc](mindspore/ccsrc/pipeline/jit/ps/static_analysis/auto_monad.cc)
- [mindspore/ccsrc/pipeline/jit/ps/static_analysis/order_enforce.cc](mindspore/ccsrc/pipeline/jit/ps/static_analysis/order_enforce.cc)
- [mindspore/ccsrc/pipeline/jit/ps/static_analysis/prim.cc](mindspore/ccsrc/pipeline/jit/ps/static_analysis/prim.cc)
- [mindspore/ccsrc/pipeline/jit/ps/static_analysis/prim.h](mindspore/ccsrc/pipeline/jit/ps/static_analysis/prim.h)
- [mindspore/ccsrc/pipeline/jit/ps/static_analysis/program_specialize.cc](mindspore/ccsrc/pipeline/jit/ps/static_analysis/program_specialize.cc)
- [mindspore/ccsrc/pipeline/jit/ps/static_analysis/stack_frame.cc](mindspore/ccsrc/pipeline/jit/ps/static_analysis/stack_frame.cc)
- [mindspore/ccsrc/pipeline/jit/ps/static_analysis/static_analysis.cc](mindspore/ccsrc/pipeline/jit/ps/static_analysis/static_analysis.cc)
- [mindspore/ccsrc/pipeline/jit/ps/static_analysis/static_analysis.h](mindspore/ccsrc/pipeline/jit/ps/static_analysis/static_analysis.h)
- [mindspore/ccsrc/pipeline/pynative/base.h](mindspore/ccsrc/pipeline/pynative/base.h)
- [mindspore/ccsrc/pipeline/pynative/forward/cast_base.cc](mindspore/ccsrc/pipeline/pynative/forward/cast_base.cc)
- [mindspore/ccsrc/pipeline/pynative/forward/cast_base.h](mindspore/ccsrc/pipeline/pynative/forward/cast_base.h)
- [mindspore/ccsrc/pipeline/pynative/forward/do_cast.cc](mindspore/ccsrc/pipeline/pynative/forward/do_cast.cc)
- [mindspore/ccsrc/pipeline/pynative/forward/do_cast.h](mindspore/ccsrc/pipeline/pynative/forward/do_cast.h)
- [mindspore/ccsrc/pipeline/pynative/forward/do_infer.cc](mindspore/ccsrc/pipeline/pynative/forward/do_infer.cc)
- [mindspore/ccsrc/pipeline/pynative/forward/do_infer.h](mindspore/ccsrc/pipeline/pynative/forward/do_infer.h)
- [mindspore/ccsrc/pipeline/pynative/forward/do_pyboost_cast.cc](mindspore/ccsrc/pipeline/pynative/forward/do_pyboost_cast.cc)
- [mindspore/ccsrc/pipeline/pynative/forward/do_pyboost_cast.h](mindspore/ccsrc/pipeline/pynative/forward/do_pyboost_cast.h)
- [mindspore/ccsrc/pipeline/pynative/forward/forward.cc](mindspore/ccsrc/pipeline/pynative/forward/forward.cc)
- [mindspore/ccsrc/pipeline/pynative/forward/forward.h](mindspore/ccsrc/pipeline/pynative/forward/forward.h)
- [mindspore/ccsrc/pipeline/pynative/grad/auto_grad.h](mindspore/ccsrc/pipeline/pynative/grad/auto_grad.h)
- [mindspore/ccsrc/pipeline/pynative/grad/grad.cc](mindspore/ccsrc/pipeline/pynative/grad/grad.cc)
- [mindspore/ccsrc/pipeline/pynative/grad/grad.h](mindspore/ccsrc/pipeline/pynative/grad/grad.h)
- [mindspore/ccsrc/pipeline/pynative/grad/top_cell.cc](mindspore/ccsrc/pipeline/pynative/grad/top_cell.cc)
- [mindspore/ccsrc/pipeline/pynative/grad/top_cell.h](mindspore/ccsrc/pipeline/pynative/grad/top_cell.h)
- [mindspore/ccsrc/pipeline/pynative/pynative_execute.cc](mindspore/ccsrc/pipeline/pynative/pynative_execute.cc)
- [mindspore/ccsrc/pipeline/pynative/pynative_execute.h](mindspore/ccsrc/pipeline/pynative/pynative_execute.h)
- [mindspore/ccsrc/pipeline/pynative/pynative_utils.cc](mindspore/ccsrc/pipeline/pynative/pynative_utils.cc)
- [mindspore/ccsrc/pipeline/pynative/pynative_utils.h](mindspore/ccsrc/pipeline/pynative/pynative_utils.h)
- [mindspore/ccsrc/plugin/device/ascend/hal/hardware/ge_device_context.cc](mindspore/ccsrc/plugin/device/ascend/hal/hardware/ge_device_context.cc)
- [mindspore/ccsrc/plugin/device/ascend/hal/hardware/ge_device_context.h](mindspore/ccsrc/plugin/device/ascend/hal/hardware/ge_device_context.h)
- [mindspore/ccsrc/pybind_api/ir/primitive_py.cc](mindspore/ccsrc/pybind_api/ir/primitive_py.cc)
- [mindspore/ccsrc/pybind_api/ir/primitive_py.h](mindspore/ccsrc/pybind_api/ir/primitive_py.h)
- [mindspore/ccsrc/pybind_api/utils/ms_context_py.cc](mindspore/ccsrc/pybind_api/utils/ms_context_py.cc)
- [mindspore/ccsrc/utils/compile_cache_context.cc](mindspore/ccsrc/utils/compile_cache_context.cc)
- [mindspore/ccsrc/utils/parallel_context.cc](mindspore/ccsrc/utils/parallel_context.cc)
- [mindspore/core/abstract/abstract_function.cc](mindspore/core/abstract/abstract_function.cc)
- [mindspore/core/abstract/abstract_function.h](mindspore/core/abstract/abstract_function.h)
- [mindspore/core/abstract/abstract_value.cc](mindspore/core/abstract/abstract_value.cc)
- [mindspore/core/abstract/abstract_value.h](mindspore/core/abstract/abstract_value.h)
- [mindspore/core/abstract/analysis_context.cc](mindspore/core/abstract/analysis_context.cc)
- [mindspore/core/abstract/analysis_context.h](mindspore/core/abstract/analysis_context.h)
- [mindspore/core/ir/anf.cc](mindspore/core/ir/anf.cc)
- [mindspore/core/ir/anf.h](mindspore/core/ir/anf.h)
- [mindspore/core/ir/func_graph.cc](mindspore/core/ir/func_graph.cc)
- [mindspore/core/ir/func_graph.h](mindspore/core/ir/func_graph.h)
- [mindspore/core/ir/func_graph_cloner.cc](mindspore/core/ir/func_graph_cloner.cc)
- [mindspore/core/ir/func_graph_cloner.h](mindspore/core/ir/func_graph_cloner.h)
- [mindspore/core/ir/func_graph_extends.cc](mindspore/core/ir/func_graph_extends.cc)
- [mindspore/core/ir/func_graph_transform.cc](mindspore/core/ir/func_graph_transform.cc)
- [mindspore/core/ir/func_graph_transform.h](mindspore/core/ir/func_graph_transform.h)
- [mindspore/core/ir/manager.cc](mindspore/core/ir/manager.cc)
- [mindspore/core/ir/manager.h](mindspore/core/ir/manager.h)
- [mindspore/core/ir/primitive.cc](mindspore/core/ir/primitive.cc)
- [mindspore/core/ir/primitive.h](mindspore/core/ir/primitive.h)
- [mindspore/core/ops/structure_ops.h](mindspore/core/ops/structure_ops.h)
- [mindspore/core/utils/ms_context.cc](mindspore/core/utils/ms_context.cc)
- [mindspore/core/utils/ms_context.h](mindspore/core/utils/ms_context.h)
- [mindspore/python/mindspore/_extends/parse/__init__.py](mindspore/python/mindspore/_extends/parse/__init__.py)
- [mindspore/python/mindspore/_extends/parse/compile_config.py](mindspore/python/mindspore/_extends/parse/compile_config.py)
- [mindspore/python/mindspore/_extends/parse/parser.py](mindspore/python/mindspore/_extends/parse/parser.py)
- [mindspore/python/mindspore/_extends/parse/resources.py](mindspore/python/mindspore/_extends/parse/resources.py)
- [mindspore/python/mindspore/_extends/parse/trope.py](mindspore/python/mindspore/_extends/parse/trope.py)
- [mindspore/python/mindspore/common/_jit_fallback_utils.py](mindspore/python/mindspore/common/_jit_fallback_utils.py)
- [mindspore/python/mindspore/common/_utils.py](mindspore/python/mindspore/common/_utils.py)
- [mindspore/python/mindspore/common/jit_config.py](mindspore/python/mindspore/common/jit_config.py)
- [mindspore/python/mindspore/context.py](mindspore/python/mindspore/context.py)
- [mindspore/python/mindspore/ops/_primitive_cache.py](mindspore/python/mindspore/ops/_primitive_cache.py)
- [mindspore/python/mindspore/parallel/_auto_parallel_context.py](mindspore/python/mindspore/parallel/_auto_parallel_context.py)
- [mindspore/python/mindspore/parallel/_cell_wrapper.py](mindspore/python/mindspore/parallel/_cell_wrapper.py)
- [mindspore/python/mindspore/parallel/_cost_model_context.py](mindspore/python/mindspore/parallel/_cost_model_context.py)
- [mindspore/python/mindspore/parallel/_dp_allreduce_fusion.py](mindspore/python/mindspore/parallel/_dp_allreduce_fusion.py)
- [mindspore/python/mindspore/parallel/algo_parameter_config.py](mindspore/python/mindspore/parallel/algo_parameter_config.py)
- [tests/st/debugger/op_debug_option/shell_run_test.sh](tests/st/debugger/op_debug_option/shell_run_test.sh)
- [tests/st/debugger/op_debug_option/test_add.py](tests/st/debugger/op_debug_option/test_add.py)
- [tests/st/debugger/op_debug_option/test_op_debug_option.py](tests/st/debugger/op_debug_option/test_op_debug_option.py)
- [tests/st/ge/ge_graph_mode_jit_level.py](tests/st/ge/ge_graph_mode_jit_level.py)
- [tests/st/rl/test_cell_list_getattr.py](tests/st/rl/test_cell_list_getattr.py)
- [tests/ut/cpp/optimizer/renormalize_test.cc](tests/ut/cpp/optimizer/renormalize_test.cc)
- [tests/ut/cpp/pipeline/parse/boost_parse_test.cc](tests/ut/cpp/pipeline/parse/boost_parse_test.cc)
- [tests/ut/cpp/pipeline/static_analysis/static_analysis_test.cc](tests/ut/cpp/pipeline/static_analysis/static_analysis_test.cc)
- [tests/ut/cpp/python_input/gtest_input/optimizer/renormalize_test.py](tests/ut/cpp/python_input/gtest_input/optimizer/renormalize_test.py)
- [tests/ut/cpp/python_input/gtest_input/pipeline/parse/boost_parse.py](tests/ut/cpp/python_input/gtest_input/pipeline/parse/boost_parse.py)
- [tests/ut/python/graph_syntax/operators/test_bitwise_operator.py](tests/ut/python/graph_syntax/operators/test_bitwise_operator.py)
- [tests/ut/python/graph_syntax/operators/test_shift_operator.py](tests/ut/python/graph_syntax/operators/test_shift_operator.py)
- [tests/ut/python/graph_syntax/python_builtin_functions/test_sum.py](tests/ut/python/graph_syntax/python_builtin_functions/test_sum.py)
- [tests/ut/python/parallel/test_allreduce_fusion.py](tests/ut/python/parallel/test_allreduce_fusion.py)
- [tests/ut/python/parallel/test_auto_parallel_matmul_seq_parallel.py](tests/ut/python/parallel/test_auto_parallel_matmul_seq_parallel.py)
- [tests/ut/python/parallel/test_auto_parallel_mem_coef_interface.py](tests/ut/python/parallel/test_auto_parallel_mem_coef_interface.py)
- [tests/ut/python/parallel/test_parallel_optimizer.py](tests/ut/python/parallel/test_parallel_optimizer.py)
- [tests/ut/python/parallel/test_set_auto_parallel_context.py](tests/ut/python/parallel/test_set_auto_parallel_context.py)
- [tests/ut/python/pipeline/parse/test_use_local_vaiable.py](tests/ut/python/pipeline/parse/test_use_local_vaiable.py)
- [tests/ut/python/pynative_mode/test_context.py](tests/ut/python/pynative_mode/test_context.py)
- [tests/ut/python/pynative_mode/test_user_define_bprop_check.py](tests/ut/python/pynative_mode/test_user_define_bprop_check.py)

</details>



The Execution Framework in MindSpore provides the core mechanisms for running computations in different execution modes. It manages how operations are compiled, optimized, and executed across various devices. This document explains the architecture and components of the execution framework, focusing on execution modes, context management, and execution pipelines.

For information on model training and the overall neural network architecture, see [Neural Network Framework](#3). For details about the runtime system implementation, see [Runtime System](#5).

## Execution Modes

MindSpore supports two primary execution modes: Graph Mode and PyNative Mode. These modes represent different approaches to executing computational graphs with their own advantages and tradeoffs.

```mermaid
flowchart LR
    subgraph "Execution Modes"
        GRAPH["GRAPH_MODE"]
        PYNATIVE["PYNATIVE_MODE"]
    end
    
    subgraph "Graph Mode Pipeline"
        Parser["Parser (ANF)"]
        AbstractAnalyze["Abstract Analysis"]
        ProgramSpecialize["Program Specialization"]
        GraphOptimize["Graph Optimization"]
        GraphCompile["Graph Compilation"]
        GraphExecute["Graph Execution"]
    end
    
    subgraph "PyNative Mode Pipeline"
        RunOpStub["RunOpStub"]
        OpRunInfo["OpRunInfo Generation"]
        InferShape["Shape/Type Inference"]
        OpExecution["Operator Execution"]
        GradExecution["Gradient Computation"]
    end
    
    GRAPH --> Parser
    Parser --> AbstractAnalyze
    AbstractAnalyze --> ProgramSpecialize
    ProgramSpecialize --> GraphOptimize
    GraphOptimize --> GraphCompile
    GraphCompile --> GraphExecute
    
    PYNATIVE --> RunOpStub
    RunOpStub --> OpRunInfo
    OpRunInfo --> InferShape
    InferShape --> OpExecution
    OpExecution --> GradExecution
```

Sources:
- [mindspore/python/mindspore/context.py:43-55](mindspore/python/mindspore/context.py:43-55)
- [mindspore/ccsrc/pipeline/pynative/pynative_execute.cc:95-123](mindspore/ccsrc/pipeline/pynative/pynative_execute.cc:95-123)
- [mindspore/ccsrc/pipeline/pynative/pynative_execute.h:32-98](mindspore/ccsrc/pipeline/pynative/pynative_execute.h:32-98)

### Graph Mode

Graph Mode (static graph) compiles the entire computational graph before execution, enabling significant performance optimizations. This mode is well-suited for training and production deployment.

Key characteristics:
- Complete graph compilation before execution
- Extensive graph-level optimizations
- Better performance but less flexibility for debugging
- Fixed input shapes (unless dynamic shape is enabled)

The compiled graph is executed by the device-specific runtime systems, allowing for optimized memory allocation and operation scheduling.

Sources:
- [mindspore/python/mindspore/context.py:197-223](mindspore/python/mindspore/context.py:197-223)
- [mindspore/ccsrc/plugin/device/ascend/hal/hardware/ge_device_context.cc:136-163](mindspore/ccsrc/plugin/device/ascend/hal/hardware/ge_device_context.cc:136-163)

### PyNative Mode

PyNative Mode (dynamic execution) executes operations eagerly as they are encountered. This mode provides better debugging experience and supports dynamic shapes naturally, but with potentially lower performance.

Key characteristics:
- Operators are executed immediately when called
- Supports dynamic shapes and control flow naturally
- Better for debugging and experimentation
- Can utilize synchronous or asynchronous execution

PyNative execution is handled primarily by the `PyNativeExecutor` which orchestrates operator execution and gradient computation.

Sources:
- [mindspore/ccsrc/pipeline/pynative/pynative_execute.cc:45-340](mindspore/ccsrc/pipeline/pynative/pynative_execute.cc:45-340)
- [mindspore/ccsrc/pipeline/pynative/forward/forward.cc:252-350](mindspore/ccsrc/pipeline/pynative/forward/forward.cc:252-350)

## Context System

The context system in MindSpore manages the execution environment configuration. It provides a centralized way to set and retrieve parameters that control the behavior of the execution framework.

```mermaid
flowchart TB
    subgraph "Context Management System"
        direction TB
        MS_Context["MsContext"]
        
        subgraph "Execution Settings"
            direction LR
            ExecutionMode["Execution Mode<br>(GRAPH_MODE/PYNATIVE_MODE)"]
            BackendPolicy["Backend Policy<br>(ge/vm/ms)"]
            DeviceTarget["Device Target<br>(CPU/GPU/Ascend)"]
        end
        
        subgraph "Memory Settings"
            direction LR
            MemoryPool["Memory Pool Block Size"]
            MaxDeviceMemory["Max Device Memory"]
            MemoryOffload["Memory Offload"]
        end
        
        subgraph "Optimization Settings"
            direction LR
            JitConfig["JIT Configuration"]
            MemoryOptLevel["Memory Optimization Level"]
            AscendConfig["Ascend Configuration"]
            GPUConfig["GPU Configuration"]
        end
        
        MS_Context --> ExecutionSettings
        MS_Context --> MemorySettings
        MS_Context --> OptimizationSettings
    end
```

Sources:
- [mindspore/python/mindspore/context.py:146-199](mindspore/python/mindspore/context.py:146-199)
- [mindspore/core/utils/ms_context.h:147-287](mindspore/core/utils/ms_context.h:147-287)

### Key Context Parameters

The context system supports numerous configuration parameters that affect execution behavior:

| Parameter Category | Key Parameters | Description |
|--------------------|----------------|-------------|
| Execution Mode | `mode` | Sets execution mode (GRAPH_MODE or PYNATIVE_MODE) |
| Device Configuration | `device_target`, `device_id` | Target device and device ID |
| Memory Settings | `max_device_memory`, `mempool_block_size` | Control device memory usage |
| Optimization | `memory_optimize_level`, `jit_config` | Control optimization strategies |
| Backend | `backend_policy` | Sets backend execution strategy (ge/vm/ms) |
| Debug | `save_graphs`, `print_file_path` | Debug outputs and graph visualization |

Using the context API, users can configure the execution environment before running their models:

```python
import mindspore as ms
from mindspore import context

# Configure for Graph mode execution on Ascend
context.set_context(mode=context.GRAPH_MODE, device_target="Ascend", device_id=0)

# Configure memory settings
context.set_context(max_device_memory="16GB", mempool_block_size="1GB")

# Configure JIT compilation level
context.set_context(jit_config={"jit_level": "O2"})
```

Sources:
- [mindspore/python/mindspore/context.py:620-646](mindspore/python/mindspore/context.py:620-646)
- [mindspore/core/utils/ms_context.cc:87-210](mindspore/core/utils/ms_context.cc:87-210)
- [docs/api/api_python/mindspore/mindspore.set_context.rst:1-80](docs/api/api_python/mindspore/mindspore.set_context.rst:1-80)

## PyNative Execution Pipeline

The PyNative execution pipeline manages the dynamic execution of operators and provides mechanisms for both synchronous and asynchronous execution modes.

```mermaid
sequenceDiagram
    participant User
    participant PyNativeExecutor
    participant ForwardExecutor
    participant GradExecutor
    participant OpExecutor
    participant DeviceContext
    
    User->>PyNativeExecutor: RunOpStub(args)
    PyNativeExecutor->>ForwardExecutor: GenerateOpRunInfo(args)
    ForwardExecutor->>PyNativeExecutor: op_run_info
    
    alt EnablePipeline is True
        PyNativeExecutor->>+PyNativeExecutor: Create stub tensor
        PyNativeExecutor->>ForwardExecutor: DispatchFrontendTask(op_run_info)
        ForwardExecutor-->>OpExecutor: RunOpAsync
        OpExecutor-->>DeviceContext: Launch kernel
        PyNativeExecutor->>-User: Return stub tensor
    else EnablePipeline is False
        PyNativeExecutor->>ForwardExecutor: RunOpS(op_run_info)
        ForwardExecutor->>OpExecutor: RunOp
        OpExecutor->>DeviceContext: Launch kernel synchronously
        OpExecutor->>ForwardExecutor: Return result
        ForwardExecutor->>PyNativeExecutor: Update op_run_info.real_out
        PyNativeExecutor->>User: Return real tensor
    end
    
    opt If requires_grad is True
        ForwardExecutor->>GradExecutor: ProcessOpGradInfo(op_run_info)
        GradExecutor->>GradExecutor: Record gradient information
    end
```

Sources:
- [mindspore/ccsrc/pipeline/pynative/pynative_execute.cc:95-123](mindspore/ccsrc/pipeline/pynative/pynative_execute.cc:95-123)
- [mindspore/ccsrc/pipeline/pynative/pynative_execute.cc:142-152](mindspore/ccsrc/pipeline/pynative/pynative_execute.cc:142-152)
- [mindspore/ccsrc/pipeline/pynative/forward/forward.cc:251-340](mindspore/ccsrc/pipeline/pynative/forward/forward.cc:251-340)

### Components of PyNative Execution

1. **PyNativeExecutor**: The main controller for PyNative execution, handling both forward pass and gradient computation.
   - Provides public APIs for running operations in PyNative mode
   - Manages execution mode and gradient flags
   - Coordinates between forward execution and gradient computation

2. **ForwardExecutor**: Responsible for the forward pass execution.
   - Generates operation run information
   - Handles asynchronous execution through task dispatching
   - Manages device target and stream selection

3. **GradExecutor**: Handles gradient computation.
   - Tracks dependencies for backpropagation
   - Builds gradient graphs
   - Executes the backward pass when needed

4. **OpExecutor**: Low-level operator execution controller.
   - Manages the actual kernel launching
   - Allocates memory for operator execution
   - Handles device-specific execution details

Sources:
- [mindspore/ccsrc/pipeline/pynative/pynative_execute.h:34-98](mindspore/ccsrc/pipeline/pynative/pynative_execute.h:34-98)
- [mindspore/ccsrc/pipeline/pynative/forward/forward.cc:272-332](mindspore/ccsrc/pipeline/pynative/forward/forward.cc:272-332)
- [mindspore/ccsrc/pipeline/pynative/grad/grad.cc:485-565](mindspore/ccsrc/pipeline/pynative/grad/grad.cc:485-565)

### Asynchronous Execution

The PyNative mode supports asynchronous execution to improve performance by:

1. Creating stub tensors that stand in for the actual results
2. Dispatching the computation to a separate thread
3. Updating the stub tensors with real values when computation completes

This approach allows the Python frontend to continue execution without waiting for operations to complete, while maintaining the correct data dependencies.

Sources:
- [mindspore/ccsrc/pipeline/pynative/pynative_execute.cc:95-123](mindspore/ccsrc/pipeline/pynative/pynative_execute.cc:95-123)
- [mindspore/ccsrc/pipeline/pynative/forward/forward.cc:319-340](mindspore/ccsrc/pipeline/pynative/forward/forward.cc:319-340)
- [mindspore/include/common/utils/stub_tensor.h](mindspore/include/common/utils/stub_tensor.h)

### Gradient Computation

The PyNative execution framework includes a sophisticated auto-differentiation system:

1. **Gradient Tracking**: Records dependencies during forward execution
2. **Custom Gradient Support**: Allows operators to define custom gradient functions
3. **Just-In-Time Gradient Compilation**: Optimizes gradient computation

When a model is executed with gradients enabled, the framework automatically builds and updates the gradient graph, which is then executed during the backward pass.

Sources:
- [mindspore/ccsrc/pipeline/pynative/grad/grad.cc:484-628](mindspore/ccsrc/pipeline/pynative/grad/grad.cc:484-628)
- [mindspore/ccsrc/pipeline/pynative/pynative_execute.cc:269-277](mindspore/ccsrc/pipeline/pynative/pynative_execute.cc:269-277)

## Graph Mode Execution Pipeline

The Graph Mode execution pipeline compiles the entire computational graph before execution, enabling extensive optimizations.

```mermaid
flowchart TD
    subgraph "Graph Compilation Pipeline"
        direction TB
        InputGraph["Input Function Graph"]
        ParseGraph["Parse to ANF Graph"]
        ResolveGraph["Resolve Variables & Types"]
        AbstractAnalysis["Abstract Interpretation"]
        ProgramSpecialize["Specialize Program"]
        GraphOptimize["Optimize Graph"]
        GraphPartition["Partition Graph"]
        KernelSelect["Kernel Selection"]
        GraphCompile["Compile Graph"]
        GraphExecute["Execute Graph"]
    end
    
    subgraph "Backend Interfaces"
        GeBackend["GE Backend<br>(Ascend)"]
        VMBackend["VM Backend<br>(CPU/GPU)"]
        MSBackend["MS Backend"]
    end
    
    InputGraph --> ParseGraph
    ParseGraph --> ResolveGraph
    ResolveGraph --> AbstractAnalysis
    AbstractAnalysis --> ProgramSpecialize
    ProgramSpecialize --> GraphOptimize
    GraphOptimize --> GraphPartition
    GraphPartition --> KernelSelect
    KernelSelect --> GraphCompile
    GraphCompile --> GraphExecute
    
    GraphCompile --> GeBackend
    GraphCompile --> VMBackend
    GraphCompile --> MSBackend
    GeBackend --> GraphExecute
    VMBackend --> GraphExecute
    MSBackend --> GraphExecute
```

Sources:
- [mindspore/ccsrc/pipeline/jit/ps/pipeline.cc](mindspore/ccsrc/pipeline/jit/ps/pipeline.cc)
- [mindspore/ccsrc/pipeline/jit/ps/action.cc](mindspore/ccsrc/pipeline/jit/ps/action.cc)
- [mindspore/ccsrc/pipeline/jit/ps/static_analysis/prim.cc](mindspore/ccsrc/pipeline/jit/ps/static_analysis/prim.cc)

### ANF IR Representation

MindSpore uses Abstract Syntax Notation (ANF) as its intermediate representation (IR). In ANF, all computation results are assigned to variables, and each function application takes only atomic values as arguments.

Key characteristics of ANF:
- Every operation result is explicitly named
- Nested expressions are flattened
- Each operation has at most one operation as its input
- Control flow is explicit

This representation simplifies analysis and optimization of the computational graph.

Sources:
- [mindspore/core/ir/anf.h](mindspore/core/ir/anf.h)
- [mindspore/core/ir/anf.cc](mindspore/core/ir/anf.cc)

### Backend Selection and Policy

The Graph Mode execution can use different backends based on the context configuration:

1. **GE (Graph Engine)**: Used primarily for Ascend devices
2. **VM (Virtual Machine)**: Used for CPU and GPU devices
3. **MS (MindSpore)**: MindSpore's native backend

The backend policy can be set through the context system:

```python
# Use GE backend with priority
context.set_context(backend_policy="ge")

# Use VM backend only
context.set_context(backend_policy="vm")

# Use MS backend with priority
context.set_context(backend_policy="ms")
```

Sources:
- [mindspore/core/utils/ms_context.cc:155-174](mindspore/core/utils/ms_context.cc:155-174)
- [mindspore/core/utils/ms_context.h:32-40](mindspore/core/utils/ms_context.h:32-40)

### Abstract Interpretation

Abstract interpretation is a key phase in the graph compilation process. It analyzes the program to determine the types, shapes, and other properties of each value without executing the actual computation.

The abstract value system includes:
- Type information (e.g., float32, int64)
- Shape information (dimensions of tensors)
- Value information (constants, special values)

This abstract information is used for operator selection, memory allocation, and various optimizations.

Sources:
- [mindspore/core/abstract/abstract_value.h:46-74](mindspore/core/abstract/abstract_value.h:46-74)
- [mindspore/core/abstract/abstract_value.cc:39-73](mindspore/core/abstract/abstract_value.cc:39-73)

## Integration with Runtime System

The execution framework interfaces with the runtime system to perform the actual computations on different devices.

```mermaid
flowchart TB
    subgraph "Execution Framework"
        PyNativeExecutor["PyNative Executor"]
        GraphExecutor["Graph Executor"]
    end
    
    subgraph "Runtime System"
        GraphScheduler["Graph Scheduler"]
        KernelRuntime["Kernel Runtime"]
        MemoryManager["Memory Manager"]
        DeviceContext["Device Context"]
    end
    
    subgraph "Device Backends"
        CPU["CPU Backend"]
        GPU["GPU Backend"]
        Ascend["Ascend Backend"]
    end
    
    PyNativeExecutor --> KernelRuntime
    GraphExecutor --> GraphScheduler
    GraphScheduler --> KernelRuntime
    KernelRuntime --> MemoryManager
    KernelRuntime --> DeviceContext
    
    DeviceContext --> CPU
    DeviceContext --> GPU
    DeviceContext --> Ascend
```

Sources:
- [mindspore/ccsrc/plugin/device/ascend/hal/hardware/ge_device_context.cc:165-214](mindspore/ccsrc/plugin/device/ascend/hal/hardware/ge_device_context.cc:165-214)
- [mindspore/ccsrc/pipeline/pynative/forward/forward.cc:347-389](mindspore/ccsrc/pipeline/pynative/forward/forward.cc:347-389)

### Device Context

The Device Context manages device-specific resources and execution:

1. **Initialization**: Sets up device-specific resources and kernels
2. **Memory Management**: Allocates and manages device memory
3. **Kernel Launching**: Controls the execution of kernels on the device
4. **Synchronization**: Manages synchronization between host and device

Each supported device (CPU, GPU, Ascend) has its own Device Context implementation with device-specific behaviors.

Sources:
- [mindspore/ccsrc/plugin/device/ascend/hal/hardware/ge_device_context.cc:164-265](mindspore/ccsrc/plugin/device/ascend/hal/hardware/ge_device_context.cc:164-265)

### Kernel Runtime

The Kernel Runtime is responsible for executing the actual computational kernels:

1. **Kernel Selection**: Chooses the appropriate kernel implementation for each operation
2. **Kernel Launching**: Controls the execution of kernels on the device
3. **Memory Allocation**: Allocates temporary memory needed for kernel execution
4. **Stream Management**: Handles the scheduling of operations on device streams

The kernel runtime interfaces with the device-specific libraries and drivers to execute the computational tasks.

Sources:
- [mindspore/ccsrc/pipeline/pynative/forward/forward.cc:349-366](mindspore/ccsrc/pipeline/pynative/forward/forward.cc:349-366)

## Conclusion

The Execution Framework in MindSpore provides a flexible and powerful system for executing neural network computations in both static (Graph Mode) and dynamic (PyNative Mode) paradigms. It manages the compilation, optimization, and execution of operations across different devices through a unified interface, while allowing fine-grained control through the context system.

The framework balances performance, flexibility, and ease of use, enabling users to choose the execution mode that best fits their needs, whether it's highly optimized training on specialized hardware or interactive debugging with dynamic shapes.

Understanding this framework is essential for effective development with MindSpore, as it affects everything from model definition to training performance and deployment options.

---

