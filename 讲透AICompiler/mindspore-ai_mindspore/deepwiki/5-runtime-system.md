<!-- source: DeepWiki mcp.deepwiki.com · repo mindspore-ai/mindspore · page 5 Runtime System · fetched 2026-11-17 -->

# Runtime System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mindspore/ccsrc/backend/common/optimizer/dynamic_shape/convert_custom_op.cc](mindspore/ccsrc/backend/common/optimizer/dynamic_shape/convert_custom_op.cc)
- [mindspore/ccsrc/backend/common/optimizer/dynamic_shape/convert_custom_op.h](mindspore/ccsrc/backend/common/optimizer/dynamic_shape/convert_custom_op.h)
- [mindspore/ccsrc/backend/common/optimizer/dynamic_shape/dynamic_shape_helper.cc](mindspore/ccsrc/backend/common/optimizer/dynamic_shape/dynamic_shape_helper.cc)
- [mindspore/ccsrc/backend/common/optimizer/dynamic_shape/dynamic_shape_helper.h](mindspore/ccsrc/backend/common/optimizer/dynamic_shape/dynamic_shape_helper.h)
- [mindspore/ccsrc/backend/common/optimizer/dynamic_shape/link_custom_op.cc](mindspore/ccsrc/backend/common/optimizer/dynamic_shape/link_custom_op.cc)
- [mindspore/ccsrc/backend/common/optimizer/dynamic_shape/link_custom_op.h](mindspore/ccsrc/backend/common/optimizer/dynamic_shape/link_custom_op.h)
- [mindspore/ccsrc/backend/common/pass/insert_type_transform_op.cc](mindspore/ccsrc/backend/common/pass/insert_type_transform_op.cc)
- [mindspore/ccsrc/backend/common/pass/insert_type_transform_op.h](mindspore/ccsrc/backend/common/pass/insert_type_transform_op.h)
- [mindspore/ccsrc/backend/common/session/anf_runtime_algorithm.cc](mindspore/ccsrc/backend/common/session/anf_runtime_algorithm.cc)
- [mindspore/ccsrc/backend/common/session/executor.cc](mindspore/ccsrc/backend/common/session/executor.cc)
- [mindspore/ccsrc/backend/common/session/executor.h](mindspore/ccsrc/backend/common/session/executor.h)
- [mindspore/ccsrc/backend/common/session/executor_manager.cc](mindspore/ccsrc/backend/common/session/executor_manager.cc)
- [mindspore/ccsrc/backend/common/session/executor_manager.h](mindspore/ccsrc/backend/common/session/executor_manager.h)
- [mindspore/ccsrc/backend/common/session/kernel_graph.cc](mindspore/ccsrc/backend/common/session/kernel_graph.cc)
- [mindspore/ccsrc/backend/common/session/kernel_graph_mgr.cc](mindspore/ccsrc/backend/common/session/kernel_graph_mgr.cc)
- [mindspore/ccsrc/backend/common/session/kernel_graph_mgr.h](mindspore/ccsrc/backend/common/session/kernel_graph_mgr.h)
- [mindspore/ccsrc/backend/common/session/session_basic.cc](mindspore/ccsrc/backend/common/session/session_basic.cc)
- [mindspore/ccsrc/backend/common/session/session_basic.h](mindspore/ccsrc/backend/common/session/session_basic.h)
- [mindspore/ccsrc/backend/graph_compiler/backend.cc](mindspore/ccsrc/backend/graph_compiler/backend.cc)
- [mindspore/ccsrc/backend/graph_compiler/backend.h](mindspore/ccsrc/backend/graph_compiler/backend.h)
- [mindspore/ccsrc/backend/graph_compiler/backend_base.cc](mindspore/ccsrc/backend/graph_compiler/backend_base.cc)
- [mindspore/ccsrc/backend/graph_compiler/backend_base.h](mindspore/ccsrc/backend/graph_compiler/backend_base.h)
- [mindspore/ccsrc/common/thread_pool.cc](mindspore/ccsrc/common/thread_pool.cc)
- [mindspore/ccsrc/include/backend/anf_runtime_algorithm.h](mindspore/ccsrc/include/backend/anf_runtime_algorithm.h)
- [mindspore/ccsrc/include/backend/device_address.h](mindspore/ccsrc/include/backend/device_address.h)
- [mindspore/ccsrc/include/backend/kernel_graph.h](mindspore/ccsrc/include/backend/kernel_graph.h)
- [mindspore/ccsrc/include/common/thread_pool.h](mindspore/ccsrc/include/common/thread_pool.h)
- [mindspore/ccsrc/include/common/utils/anfalgo.h](mindspore/ccsrc/include/common/utils/anfalgo.h)
- [mindspore/ccsrc/include/common/utils/stub_tensor.h](mindspore/ccsrc/include/common/utils/stub_tensor.h)
- [mindspore/ccsrc/kernel/common_utils.cc](mindspore/ccsrc/kernel/common_utils.cc)
- [mindspore/ccsrc/kernel/common_utils.h](mindspore/ccsrc/kernel/common_utils.h)
- [mindspore/ccsrc/kernel/kernel.cc](mindspore/ccsrc/kernel/kernel.cc)
- [mindspore/ccsrc/kernel/kernel.h](mindspore/ccsrc/kernel/kernel.h)
- [mindspore/ccsrc/kernel/kernel_build_info.cc](mindspore/ccsrc/kernel/kernel_build_info.cc)
- [mindspore/ccsrc/kernel/kernel_build_info.h](mindspore/ccsrc/kernel/kernel_build_info.h)
- [mindspore/ccsrc/pipeline/pynative/predict_out_type_map.h](mindspore/ccsrc/pipeline/pynative/predict_out_type_map.h)
- [mindspore/ccsrc/plugin/device/ascend/optimizer/ge/inputs_unify_mindir.cc](mindspore/ccsrc/plugin/device/ascend/optimizer/ge/inputs_unify_mindir.cc)
- [mindspore/ccsrc/plugin/device/ascend/optimizer/ge/inputs_unify_mindir.h](mindspore/ccsrc/plugin/device/ascend/optimizer/ge/inputs_unify_mindir.h)
- [mindspore/ccsrc/plugin/device/ascend/optimizer/ge/maketuple_unify_mindir.cc](mindspore/ccsrc/plugin/device/ascend/optimizer/ge/maketuple_unify_mindir.cc)
- [mindspore/ccsrc/plugin/device/ascend/optimizer/ge/maketuple_unify_mindir.h](mindspore/ccsrc/plugin/device/ascend/optimizer/ge/maketuple_unify_mindir.h)
- [mindspore/ccsrc/plugin/device/ascend/optimizer/ge/remove_tensor_to_scalar_or_tuple_ops.cc](mindspore/ccsrc/plugin/device/ascend/optimizer/ge/remove_tensor_to_scalar_or_tuple_ops.cc)
- [mindspore/ccsrc/plugin/device/ascend/optimizer/ge/remove_tensor_to_scalar_or_tuple_ops.h](mindspore/ccsrc/plugin/device/ascend/optimizer/ge/remove_tensor_to_scalar_or_tuple_ops.h)
- [mindspore/ccsrc/plugin/device/ascend/optimizer/ge/scalar_ops_output_unify_mindir.cc](mindspore/ccsrc/plugin/device/ascend/optimizer/ge/scalar_ops_output_unify_mindir.cc)
- [mindspore/ccsrc/plugin/device/ascend/optimizer/ge/scalar_ops_output_unify_mindir.h](mindspore/ccsrc/plugin/device/ascend/optimizer/ge/scalar_ops_output_unify_mindir.h)
- [mindspore/ccsrc/plugin/device/ascend/optimizer/ge/scalar_unify_mindir.cc](mindspore/ccsrc/plugin/device/ascend/optimizer/ge/scalar_unify_mindir.cc)
- [mindspore/ccsrc/plugin/device/ascend/optimizer/ge/scalar_unify_mindir.h](mindspore/ccsrc/plugin/device/ascend/optimizer/ge/scalar_unify_mindir.h)
- [mindspore/ccsrc/plugin/device/ascend/optimizer/ge/shape_unify_mindir.cc](mindspore/ccsrc/plugin/device/ascend/optimizer/ge/shape_unify_mindir.cc)
- [mindspore/ccsrc/plugin/device/ascend/optimizer/ge/shape_unify_mindir.h](mindspore/ccsrc/plugin/device/ascend/optimizer/ge/shape_unify_mindir.h)
- [mindspore/ccsrc/plugin/device/ascend/optimizer/ge/tuple_unify_mindir.cc](mindspore/ccsrc/plugin/device/ascend/optimizer/ge/tuple_unify_mindir.cc)
- [mindspore/ccsrc/plugin/device/ascend/optimizer/ge/tuple_unify_mindir.h](mindspore/ccsrc/plugin/device/ascend/optimizer/ge/tuple_unify_mindir.h)
- [mindspore/ccsrc/plugin/device/cpu/hal/device/kernel_select_cpu.cc](mindspore/ccsrc/plugin/device/cpu/hal/device/kernel_select_cpu.cc)
- [mindspore/ccsrc/plugin/device/cpu/kernel/cpu_kernel.cc](mindspore/ccsrc/plugin/device/cpu/kernel/cpu_kernel.cc)
- [mindspore/ccsrc/plugin/device/cpu/kernel/cpu_kernel.h](mindspore/ccsrc/plugin/device/cpu/kernel/cpu_kernel.h)
- [mindspore/ccsrc/plugin/device/gpu/hal/device/kernel_info_setter.cc](mindspore/ccsrc/plugin/device/gpu/hal/device/kernel_info_setter.cc)
- [mindspore/ccsrc/plugin/device/gpu/kernel/gpu_kernel.cc](mindspore/ccsrc/plugin/device/gpu/kernel/gpu_kernel.cc)
- [mindspore/ccsrc/plugin/device/gpu/kernel/gpu_kernel.h](mindspore/ccsrc/plugin/device/gpu/kernel/gpu_kernel.h)
- [mindspore/ccsrc/runtime/device/device_address_utils.cc](mindspore/ccsrc/runtime/device/device_address_utils.cc)
- [mindspore/ccsrc/runtime/device/device_address_utils.h](mindspore/ccsrc/runtime/device/device_address_utils.h)
- [mindspore/ccsrc/runtime/device/kernel_runtime.cc](mindspore/ccsrc/runtime/device/kernel_runtime.cc)
- [mindspore/ccsrc/runtime/device/kernel_runtime.h](mindspore/ccsrc/runtime/device/kernel_runtime.h)
- [mindspore/ccsrc/runtime/graph_scheduler/actor/abstract_actor.cc](mindspore/ccsrc/runtime/graph_scheduler/actor/abstract_actor.cc)
- [mindspore/ccsrc/runtime/graph_scheduler/actor/abstract_actor.h](mindspore/ccsrc/runtime/graph_scheduler/actor/abstract_actor.h)
- [mindspore/ccsrc/runtime/graph_scheduler/actor/actor_common.cc](mindspore/ccsrc/runtime/graph_scheduler/actor/actor_common.cc)
- [mindspore/ccsrc/runtime/graph_scheduler/actor/actor_common.h](mindspore/ccsrc/runtime/graph_scheduler/actor/actor_common.h)
- [mindspore/ccsrc/runtime/graph_scheduler/actor/actor_dump.cc](mindspore/ccsrc/runtime/graph_scheduler/actor/actor_dump.cc)
- [mindspore/ccsrc/runtime/graph_scheduler/actor/actor_set.h](mindspore/ccsrc/runtime/graph_scheduler/actor/actor_set.h)
- [mindspore/ccsrc/runtime/graph_scheduler/actor/control_flow/control_actor.cc](mindspore/ccsrc/runtime/graph_scheduler/actor/control_flow/control_actor.cc)
- [mindspore/ccsrc/runtime/graph_scheduler/actor/control_flow/control_actor.h](mindspore/ccsrc/runtime/graph_scheduler/actor/control_flow/control_actor.h)
- [mindspore/ccsrc/runtime/graph_scheduler/actor/control_flow/entrance_actor.cc](mindspore/ccsrc/runtime/graph_scheduler/actor/control_flow/entrance_actor.cc)
- [mindspore/ccsrc/runtime/graph_scheduler/actor/control_flow/exit_actor.cc](mindspore/ccsrc/runtime/graph_scheduler/actor/control_flow/exit_actor.cc)
- [mindspore/ccsrc/runtime/graph_scheduler/actor/control_flow/exit_actor.h](mindspore/ccsrc/runtime/graph_scheduler/actor/control_flow/exit_actor.h)
- [mindspore/ccsrc/runtime/graph_scheduler/actor/control_flow/gather_actor.h](mindspore/ccsrc/runtime/graph_scheduler/actor/control_flow/gather_actor.h)
- [mindspore/ccsrc/runtime/graph_scheduler/actor/control_flow/stack_actor.cc](mindspore/ccsrc/runtime/graph_scheduler/actor/control_flow/stack_actor.cc)
- [mindspore/ccsrc/runtime/graph_scheduler/actor/control_flow/stack_actor.h](mindspore/ccsrc/runtime/graph_scheduler/actor/control_flow/stack_actor.h)
- [mindspore/ccsrc/runtime/graph_scheduler/actor/copy_actor.cc](mindspore/ccsrc/runtime/graph_scheduler/actor/copy_actor.cc)
- [mindspore/ccsrc/runtime/graph_scheduler/actor/data_prepare_actor.cc](mindspore/ccsrc/runtime/graph_scheduler/actor/data_prepare_actor.cc)
- [mindspore/ccsrc/runtime/graph_scheduler/actor/data_prepare_actor.h](mindspore/ccsrc/runtime/graph_scheduler/actor/data_prepare_actor.h)
- [mindspore/ccsrc/runtime/graph_scheduler/actor/data_source_actor.cc](mindspore/ccsrc/runtime/graph_scheduler/actor/data_source_actor.cc)
- [mindspore/ccsrc/runtime/graph_scheduler/actor/data_source_actor.h](mindspore/ccsrc/runtime/graph_scheduler/actor/data_source_actor.h)
- [mindspore/ccsrc/runtime/graph_scheduler/actor/fusion/fusion_actor.cc](mindspore/ccsrc/runtime/graph_scheduler/actor/fusion/fusion_actor.cc)
- [mindspore/ccsrc/runtime/graph_scheduler/actor/fusion/fusion_actor.h](mindspore/ccsrc/runtime/graph_scheduler/actor/fusion/fusion_actor.h)
- [mindspore/ccsrc/runtime/graph_scheduler/actor/kernel_actor.cc](mindspore/ccsrc/runtime/graph_scheduler/actor/kernel_actor.cc)
- [mindspore/ccsrc/runtime/graph_scheduler/actor/kernel_actor.h](mindspore/ccsrc/runtime/graph_scheduler/actor/kernel_actor.h)
- [mindspore/ccsrc/runtime/graph_scheduler/actor/memory_manager_actor.cc](mindspore/ccsrc/runtime/graph_scheduler/actor/memory_manager_actor.cc)
- [mindspore/ccsrc/runtime/graph_scheduler/actor/memory_manager_actor.h](mindspore/ccsrc/runtime/graph_scheduler/actor/memory_manager_actor.h)
- [mindspore/ccsrc/runtime/graph_scheduler/actor/output_actor.cc](mindspore/ccsrc/runtime/graph_scheduler/actor/output_actor.cc)
- [mindspore/ccsrc/runtime/graph_scheduler/actor/super_kernel_actor.cc](mindspore/ccsrc/runtime/graph_scheduler/actor/super_kernel_actor.cc)
- [mindspore/ccsrc/runtime/graph_scheduler/actor/super_kernel_actor.h](mindspore/ccsrc/runtime/graph_scheduler/actor/super_kernel_actor.h)
- [mindspore/ccsrc/runtime/graph_scheduler/control_node_parser.cc](mindspore/ccsrc/runtime/graph_scheduler/control_node_parser.cc)
- [mindspore/ccsrc/runtime/graph_scheduler/control_node_parser.h](mindspore/ccsrc/runtime/graph_scheduler/control_node_parser.h)
- [mindspore/ccsrc/runtime/graph_scheduler/control_node_scheduler.cc](mindspore/ccsrc/runtime/graph_scheduler/control_node_scheduler.cc)
- [mindspore/ccsrc/runtime/graph_scheduler/control_node_scheduler.h](mindspore/ccsrc/runtime/graph_scheduler/control_node_scheduler.h)
- [mindspore/ccsrc/runtime/graph_scheduler/graph_compiler.cc](mindspore/ccsrc/runtime/graph_scheduler/graph_compiler.cc)
- [mindspore/ccsrc/runtime/graph_scheduler/graph_compiler.h](mindspore/ccsrc/runtime/graph_scheduler/graph_compiler.h)
- [mindspore/ccsrc/runtime/graph_scheduler/graph_scheduler.cc](mindspore/ccsrc/runtime/graph_scheduler/graph_scheduler.cc)
- [mindspore/ccsrc/runtime/graph_scheduler/graph_scheduler.h](mindspore/ccsrc/runtime/graph_scheduler/graph_scheduler.h)
- [mindspore/ccsrc/runtime/graph_scheduler/optimizer/multi_actor_fusion.cc](mindspore/ccsrc/runtime/graph_scheduler/optimizer/multi_actor_fusion.cc)
- [mindspore/ccsrc/runtime/graph_scheduler/optimizer/multi_actor_fusion.h](mindspore/ccsrc/runtime/graph_scheduler/optimizer/multi_actor_fusion.h)
- [mindspore/ccsrc/runtime/graph_scheduler/scheduler_helper.cc](mindspore/ccsrc/runtime/graph_scheduler/scheduler_helper.cc)
- [mindspore/ccsrc/runtime/graph_scheduler/scheduler_helper.h](mindspore/ccsrc/runtime/graph_scheduler/scheduler_helper.h)
- [mindspore/ccsrc/runtime/pynative/CMakeLists.txt](mindspore/ccsrc/runtime/pynative/CMakeLists.txt)
- [mindspore/ccsrc/runtime/pynative/graph_adapter.cc](mindspore/ccsrc/runtime/pynative/graph_adapter.cc)
- [mindspore/ccsrc/runtime/pynative/graph_adapter.h](mindspore/ccsrc/runtime/pynative/graph_adapter.h)
- [mindspore/ccsrc/runtime/pynative/op_compiler.cc](mindspore/ccsrc/runtime/pynative/op_compiler.cc)
- [mindspore/ccsrc/runtime/pynative/op_compiler.h](mindspore/ccsrc/runtime/pynative/op_compiler.h)
- [mindspore/ccsrc/runtime/pynative/op_executor.cc](mindspore/ccsrc/runtime/pynative/op_executor.cc)
- [mindspore/ccsrc/runtime/pynative/op_executor.h](mindspore/ccsrc/runtime/pynative/op_executor.h)
- [mindspore/ccsrc/transform/graph_ir/op_declare/nn_quantize_declare.cc](mindspore/ccsrc/transform/graph_ir/op_declare/nn_quantize_declare.cc)
- [mindspore/ccsrc/transform/graph_ir/op_declare/nn_quantize_declare.h](mindspore/ccsrc/transform/graph_ir/op_declare/nn_quantize_declare.h)
- [mindspore/ccsrc/utils/anfalgo.cc](mindspore/ccsrc/utils/anfalgo.cc)
- [mindspore/ccsrc/utils/stub_tensor.cc](mindspore/ccsrc/utils/stub_tensor.cc)
- [mindspore/core/ir/device_sync.h](mindspore/core/ir/device_sync.h)
- [mindspore/core/ops/ops_def/doc/strided_slice_doc.yaml](mindspore/core/ops/ops_def/doc/strided_slice_doc.yaml)
- [mindspore/core/ops/ops_func_impl/scalar_to_tensor.cc](mindspore/core/ops/ops_func_impl/scalar_to_tensor.cc)
- [mindspore/core/utils/anf_utils.cc](mindspore/core/utils/anf_utils.cc)
- [mindspore/core/utils/anf_utils.h](mindspore/core/utils/anf_utils.h)
- [mindspore/lite/test/config_level0/ascend/model_all_quant_random_49.941.onnx.config](mindspore/lite/test/config_level0/ascend/model_all_quant_random_49.941.onnx.config)
- [mindspore/lite/test/config_level0/models_with_large_model_acl_with_config_cloud_ascend.cfg](mindspore/lite/test/config_level0/models_with_large_model_acl_with_config_cloud_ascend.cfg)
- [mindspore/lite/tools/converter/adapter/acl/mapper/layernorm_fusion_mapper.h](mindspore/lite/tools/converter/adapter/acl/mapper/layernorm_fusion_mapper.h)
- [mindspore/lite/tools/converter/adapter/acl/mapper/matmul_fusion_mapper.cc](mindspore/lite/tools/converter/adapter/acl/mapper/matmul_fusion_mapper.cc)
- [mindspore/lite/tools/converter/adapter/acl/mapper/matmul_fusion_mapper.h](mindspore/lite/tools/converter/adapter/acl/mapper/matmul_fusion_mapper.h)
- [mindspore/lite/tools/converter/parser/onnx/onnx_quantize_linear_adjust.cc](mindspore/lite/tools/converter/parser/onnx/onnx_quantize_linear_adjust.cc)
- [mindspore/lite/tools/converter/parser/onnx/onnx_quantize_linear_adjust.h](mindspore/lite/tools/converter/parser/onnx/onnx_quantize_linear_adjust.h)
- [mindspore/lite/tools/converter/parser/onnx/onnx_quantize_linear_parser.cc](mindspore/lite/tools/converter/parser/onnx/onnx_quantize_linear_parser.cc)
- [mindspore/lite/tools/converter/parser/onnx/onnx_quantize_linear_parser.h](mindspore/lite/tools/converter/parser/onnx/onnx_quantize_linear_parser.h)
- [mindspore/lite/tools/optimizer/graph/scalar_op_pass.cc](mindspore/lite/tools/optimizer/graph/scalar_op_pass.cc)
- [tests/ut/cpp/pre_activate/pass/insert_type_transform_op_test.cc](tests/ut/cpp/pre_activate/pass/insert_type_transform_op_test.cc)
- [tests/ut/cpp/python_input/gtest_input/pre_activate/insert_type_transform_op_test.py](tests/ut/cpp/python_input/gtest_input/pre_activate/insert_type_transform_op_test.py)

</details>



The MindSpore Runtime System is responsible for executing the compiled computational graphs on target devices. It bridges the gap between the frontend graph representation and the actual device execution, managing memory allocation, graph scheduling, kernel execution, and device interaction. This document covers the architecture, components, and execution flow of the runtime system.

## Architecture Overview

The Runtime System sits between the graph compilation phase and the hardware execution layer. It takes a compiled graph, schedules it for execution using an actor-based approach, and handles memory management and device interactions.

```mermaid
graph TB
    subgraph "Frontend"
        FrontendAPI["Python API Layer"]
        Cell["nn.Cell (Network Definition)"]
    end
    
    subgraph "Compilation"
        Optimizer["Graph Optimizer"]
        KernelGraph["Kernel Graph"]
        GraphCompiler["Graph Compiler"]
    end
    
    subgraph "Runtime System"
        GraphScheduler["Graph Scheduler"]
        KernelRuntime["Kernel Runtime"]
        MemoryManager["Memory Manager"]
        
        subgraph "Actor System"
            DataPrepare["Data Prepare Actor"]
            KernelActor["Kernel Actor"]
            SuperKernelActor["Super Kernel Actor"]
            OutputActor["Output Actor"]
            ControlActor["Control Flow Actor"]
        end
    end
    
    subgraph "Device Backends"
        CPUBackend["CPU Backend"]
        GPUBackend["GPU Backend"] 
        AscendBackend["Ascend Backend"]
    end
    
    FrontendAPI --> Cell
    Cell --> Optimizer
    Optimizer --> KernelGraph
    KernelGraph --> GraphCompiler
    GraphCompiler --> GraphScheduler
    
    GraphScheduler --> DataPrepare
    GraphScheduler --> KernelActor
    GraphScheduler --> SuperKernelActor
    GraphScheduler --> OutputActor
    GraphScheduler --> ControlActor
    
    KernelActor --> KernelRuntime
    SuperKernelActor --> KernelRuntime
    
    KernelRuntime --> MemoryManager
    KernelRuntime --> CPUBackend
    KernelRuntime --> GPUBackend
    KernelRuntime --> AscendBackend
```

Sources: [mindspore/ccsrc/runtime/graph_scheduler/graph_scheduler.cc](mindspore/ccsrc/runtime/graph_scheduler/graph_scheduler.cc), [mindspore/ccsrc/runtime/device/kernel_runtime.cc](mindspore/ccsrc/runtime/device/kernel_runtime.cc), [mindspore/ccsrc/backend/graph_compiler/backend.cc](mindspore/ccsrc/backend/graph_compiler/backend.cc)

## Key Components

### Graph Scheduler

The Graph Scheduler is the central orchestration component that transforms a compiled graph into an actor set and schedules these actors for execution. It's implemented as a singleton class that manages the entire execution lifecycle.

Key responsibilities include:
- Transforming computational graphs into actor-based execution units
- Scheduling actors for execution
- Managing actor lifecycle and relationships
- Handling synchronization between actors

```mermaid
graph TD
    subgraph "GraphScheduler"
        Transform["Transform()"]
        Schedule["Schedule()"]
        Run["Run()"]
        BuildActors["BuildAndScheduleGlobalActor()"]
    end
    
    subgraph "GraphCompilerInfo Input"
        Graphs["Kernel Graphs"]
        DeviceContexts["Device Contexts"]
        Strategy["Execution Strategy"]
    end
    
    subgraph "Actor System"
        DataPrepareActor["DataPrepareActor"]
        KernelActor["KernelActor"]
        SuperKernelActor["SuperKernelActor"]
        OutputActor["OutputActor"]
        MemoryManagerActor["MemoryManagerActor"]
        ControlNodeActor["ControlNodeActor"]
    end
    
    Graphs --> Transform
    DeviceContexts --> Transform
    Strategy --> Transform
    
    Transform --> ActorSet
    ActorSet --> Schedule
    
    Schedule --> DataPrepareActor
    Schedule --> KernelActor
    Schedule --> SuperKernelActor
    Schedule --> OutputActor
    BuildActors --> MemoryManagerActor
    
    Run --> DataPrepareActor
```

Sources: [mindspore/ccsrc/runtime/graph_scheduler/graph_scheduler.cc:322-324](mindspore/ccsrc/runtime/graph_scheduler/graph_scheduler.cc:322-324), [mindspore/ccsrc/runtime/graph_scheduler/graph_scheduler.cc:566-665](mindspore/ccsrc/runtime/graph_scheduler/graph_scheduler.cc:566-665), [mindspore/ccsrc/runtime/graph_scheduler/graph_scheduler.cc:724-750](mindspore/ccsrc/runtime/graph_scheduler/graph_scheduler.cc:724-750)

### Actor System

The actor system implements an asynchronous execution model based on message passing between actors. Each actor represents a specific execution role in the system.

#### Actor Types:

1. **Data Prepare Actor**: Prepares input data for execution, including host-to-device transfers
   
2. **Kernel Actor**: Executes individual kernels on the device
   
3. **Super Kernel Actor**: Executes multiple kernels together for better performance
   
4. **Output Actor**: Collects and processes output data, including device-to-host transfers
   
5. **Memory Manager Actor**: Handles memory allocation and deallocation
   
6. **Control Flow Actor**: Manages control flow operations like conditionals and loops

Actors communicate through messages, forming a dataflow graph that drives execution:

```mermaid
sequenceDiagram
    participant DPA as DataPrepareActor
    participant KA as KernelActor
    participant MMA as MemoryManagerActor
    participant OA as OutputActor
    
    Note over DPA: Execution Starts
    DPA->>MMA: AllocateMemory
    MMA-->>DPA: MemoryAllocated
    DPA->>KA: SendData
    KA->>MMA: AllocateWorkspace
    MMA-->>KA: WorkspaceAllocated
    KA->>KA: LaunchKernel
    KA->>OA: SendResult
    OA->>OA: CopyToHost
    Note over OA: Execution Completes
```

Sources: [mindspore/ccsrc/runtime/graph_scheduler/actor/data_prepare_actor.cc](mindspore/ccsrc/runtime/graph_scheduler/actor/data_prepare_actor.cc), [mindspore/ccsrc/runtime/graph_scheduler/actor/kernel_actor.cc](mindspore/ccsrc/runtime/graph_scheduler/actor/kernel_actor.cc), [mindspore/ccsrc/runtime/graph_scheduler/actor/super_kernel_actor.cc](mindspore/ccsrc/runtime/graph_scheduler/actor/super_kernel_actor.cc), [mindspore/ccsrc/runtime/graph_scheduler/actor/output_actor.cc](mindspore/ccsrc/runtime/graph_scheduler/actor/output_actor.cc)

### Kernel Runtime

The Kernel Runtime is responsible for the actual execution of kernels on target devices. It provides an abstraction layer over different device backends and handles:

- Kernel execution on the device
- Memory allocation and management
- Device synchronization
- Data transfers between host and device

The `KernelRuntime` class is the base class for device-specific implementations:

```mermaid
classDiagram
    class KernelRuntime {
        +Load(KernelGraph) bool
        +LoadData(KernelGraph) bool
        +RunGraph(KernelGraph, vector~tensor::Tensor~) bool
        +RunOpAssignMemory() void
        +AssignMemory(KernelGraph) void
        +AssignStaticMemory(KernelGraph) void
        +AssignDynamicMemory(KernelGraph) void
        +RunOpClearMemory(KernelGraph) void
    }
    
    class CPUKernelRuntime {
        +LaunchKernel() bool
    }
    
    class GPUKernelRuntime {
        +LaunchKernel() bool
    }
    
    class AscendKernelRuntime {
        +LaunchKernel() bool
    }
    
    KernelRuntime <|-- CPUKernelRuntime
    KernelRuntime <|-- GPUKernelRuntime
    KernelRuntime <|-- AscendKernelRuntime
```

Sources: [mindspore/ccsrc/runtime/device/kernel_runtime.cc:149-157](mindspore/ccsrc/runtime/device/kernel_runtime.cc:149-157), [mindspore/ccsrc/runtime/device/kernel_runtime.cc:171-185](mindspore/ccsrc/runtime/device/kernel_runtime.cc:171-185), [mindspore/ccsrc/runtime/device/kernel_runtime.h](mindspore/ccsrc/runtime/device/kernel_runtime.h)

### Memory Management

The Runtime System implements sophisticated memory management to efficiently allocate and reuse memory across execution:

1. **Static Memory Allocation**: Memory allocated during graph compilation and reused across executions
2. **Dynamic Memory Allocation**: Memory allocated during execution and released afterward
3. **Reference Counting**: Tracks tensor references to determine when memory can be freed
4. **Device Address Management**: Manages the mapping between host and device memory

```mermaid
graph TB
    subgraph "Memory Management"
        MM["MemoryManager"]
        MA["Memory Allocation"]
        MR["Memory Reuse"]
        MD["Memory Deallocation"]
    end
    
    subgraph "Memory Types"
        SM["Static Memory"]
        DM["Dynamic Memory"]
        WS["Workspace Memory"]
    end
    
    subgraph "Address Management"
        DA["Device Address"]
        KT["Kernel Tensor"]
        RC["Reference Counting"]
    end
    
    MM --> MA
    MM --> MR
    MM --> MD
    
    MA --> SM
    MA --> DM
    MA --> WS
    
    DA --> KT
    DA --> RC
```

Sources: [mindspore/ccsrc/runtime/device/kernel_runtime.cc:397-401](mindspore/ccsrc/runtime/device/kernel_runtime.cc:397-401), [mindspore/ccsrc/runtime/device/kernel_runtime.cc:327-345](mindspore/ccsrc/runtime/device/kernel_runtime.cc:327-345), [mindspore/ccsrc/kernel/kernel.h:73-189](mindspore/ccsrc/kernel/kernel.h:73-189)

## Execution Flow

The execution of a graph in the Runtime System follows these steps:

1. **Graph Compilation**: The graph is compiled into a form that can be executed by the runtime system
2. **Graph Transformation**: The compiled graph is transformed into an actor set
3. **Actor Scheduling**: The actors are scheduled for execution
4. **Data Preparation**: Input data is prepared and transferred to the device if needed
5. **Kernel Execution**: Kernels are executed on the target device
6. **Output Processing**: Output data is collected and transferred back to the host if needed
7. **Memory Management**: Memory is allocated and freed as needed during execution

```mermaid
graph TD
    Start["Start Execution"] --> GC["Graph Compilation"]
    GC --> GT["Graph Transformation"]
    GT --> AS["Actor Scheduling"]
    AS --> DP["Data Preparation"]
    DP --> KE["Kernel Execution"]
    KE --> OP["Output Processing"]
    OP --> End["End Execution"]
    
    subgraph "Memory Management"
        MA["Memory Allocation"]
        MF["Memory Freeing"]
    end
    
    DP --> MA
    KE --> MA
    KE --> MF
    OP --> MF
```

Sources: [mindspore/ccsrc/backend/graph_compiler/backend.cc:566-663](mindspore/ccsrc/backend/graph_compiler/backend.cc:566-663), [mindspore/ccsrc/runtime/graph_scheduler/graph_scheduler.cc:781-881](mindspore/ccsrc/runtime/graph_scheduler/graph_scheduler.cc:781-881)

## Execution Strategies

The Runtime System supports different execution strategies:

1. **Pipeline**: Executes the graph as a pipeline of actors, with data flowing between them
2. **Step**: Executes the graph step by step, waiting for each step to complete before starting the next
3. **KBKP (Kernel-By-Kernel Pipeline)**: Executes kernels one by one in a pipelined fashion

```mermaid
graph TD
    subgraph "Execution Strategies"
        Pipeline["Pipeline Strategy"]
        Step["Step Strategy"]
        KBKP["Kernel-By-Kernel Pipeline"]
    end
    
    subgraph "Performance Characteristics"
        Throughput["High Throughput"]
        Latency["Low Latency"]
        Memory["Memory Efficiency"]
        Debug["Debugging Ease"]
    end
    
    Pipeline --> Throughput
    Step --> Latency
    Step --> Debug
    KBKP --> Memory
    KBKP --> Debug
```

Sources: [mindspore/ccsrc/runtime/graph_scheduler/graph_scheduler.cc:583-599](mindspore/ccsrc/runtime/graph_scheduler/graph_scheduler.cc:583-599), [mindspore/ccsrc/runtime/graph_scheduler/graph_compiler.cc:423-570](mindspore/ccsrc/runtime/graph_scheduler/graph_compiler.cc:423-570)

## Device Address System

Device Address is a crucial concept in the Runtime System. It manages the mapping between host memory and device memory, and provides operations like:

- Memory allocation and deallocation
- Data synchronization between host and device
- Format conversion
- Reference counting for memory reuse

```mermaid
classDiagram
    class DeviceAddress {
        +void* ptr
        +size_t size
        +string format
        +TypeId typeId
        +SyncHostToDevice() bool
        +SyncDeviceToHost() bool
        +GetPtr() void*
        +GetSize() size_t
        +set_original_ref_count() void
        +original_ref_count() size_t
        +DecreaseRefCount() size_t
        +ResetRefCount() void
    }
    
    class KernelTensor {
        +ShapeVector shape
        +TypeId typeId
        +SetShape() void
        +GetShape() abstract::BaseShapePtr
        +SetType() void
        +GetType() TypePtr
    }
    
    class AddressRefcount {
        +size_t original_ref_count
        +size_t ref_count
        +IncreaseOriginalRefCount() void
        +DecreaseOriginalRefCount() void
        +DecreaseRefCount() size_t
        +ResetRefCount() void
    }
    
    DeviceAddress --> KernelTensor: owns
    DeviceAddress --> AddressRefcount: uses
```

Sources: [mindspore/ccsrc/kernel/kernel.h:73-189](mindspore/ccsrc/kernel/kernel.h:73-189), [mindspore/ccsrc/runtime/device/device_address_utils.cc](mindspore/ccsrc/runtime/device/device_address_utils.cc)

## Control Flow Support

The Runtime System supports control flow operations like conditionals and loops through specialized components:

1. **Control Node Parser**: Parses control flow nodes in the graph
2. **Control Node Scheduler**: Schedules control flow nodes for execution
3. **Control Flow Actors**: Execute control flow operations

This enables the execution of complex control flow patterns in computational graphs.

Sources: [mindspore/ccsrc/runtime/graph_scheduler/control_node_parser.cc](mindspore/ccsrc/runtime/graph_scheduler/control_node_parser.cc), [mindspore/ccsrc/runtime/graph_scheduler/control_node_scheduler.cc](mindspore/ccsrc/runtime/graph_scheduler/control_node_scheduler.cc)

## Dynamic Shape Support

The Runtime System provides support for dynamic shape operations, where tensor shapes are determined at runtime. This includes:

1. **Shape Inference**: Infers shapes during execution
2. **Memory Reallocation**: Reallocates memory based on inferred shapes
3. **Kernel Rebuilding**: Rebuilds kernels with the new shapes

Sources: [mindspore/ccsrc/backend/common/optimizer/dynamic_shape/dynamic_shape_helper.cc](mindspore/ccsrc/backend/common/optimizer/dynamic_shape/dynamic_shape_helper.cc), [mindspore/ccsrc/runtime/graph_scheduler/actor/kernel_actor.cc:79-86](mindspore/ccsrc/runtime/graph_scheduler/actor/kernel_actor.cc:79-86)

## Integration with Other Systems

The Runtime System integrates with several other MindSpore systems:

1. **Compilation System**: Receives compiled graphs from the compilation system
2. **Device Backends**: Interfaces with device-specific backends for kernel execution
3. **Memory Management**: Uses device-specific memory managers
4. **Debuggers and Profilers**: Provides hooks for debugging and profiling

Sources: [mindspore/ccsrc/backend/graph_compiler/backend.cc](mindspore/ccsrc/backend/graph_compiler/backend.cc), [mindspore/ccsrc/runtime/graph_scheduler/graph_compiler.cc](mindspore/ccsrc/runtime/graph_scheduler/graph_compiler.cc)

## Conclusion

The MindSpore Runtime System provides a flexible and efficient execution framework for computational graphs. Its actor-based design enables asynchronous execution and better utilization of hardware resources, while its memory management system ensures efficient memory usage. The support for dynamic shapes and control flow operations enables the execution of complex machine learning models.

---

