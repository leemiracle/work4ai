# Page: MindSpore Overview

# MindSpore Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.jenkins/check/config/filter_cppcheck.txt](.jenkins/check/config/filter_cppcheck.txt)
- [.jenkins/check/config/filter_cpplint.txt](.jenkins/check/config/filter_cpplint.txt)
- [.jenkins/check/config/filter_pylint.txt](.jenkins/check/config/filter_pylint.txt)
- [.jenkins/check/config/whitelizard.txt](.jenkins/check/config/whitelizard.txt)
- [docs/api/api_python/mindspore.common.initializer.rst](docs/api/api_python/mindspore.common.initializer.rst)
- [docs/api/api_python/mindspore.communication.rst](docs/api/api_python/mindspore.communication.rst)
- [docs/api/api_python/mindspore.ops.primitive.rst](docs/api/api_python/mindspore.ops.primitive.rst)
- [docs/api/api_python/mindspore.ops.rst](docs/api/api_python/mindspore.ops.rst)
- [docs/api/api_python/mindspore/mindspore.JitConfig.rst](docs/api/api_python/mindspore/mindspore.JitConfig.rst)
- [docs/api/api_python/mindspore/mindspore.Parameter.rst](docs/api/api_python/mindspore/mindspore.Parameter.rst)
- [docs/api/api_python/mindspore/mindspore.Tensor.rst](docs/api/api_python/mindspore/mindspore.Tensor.rst)
- [docs/api/api_python/mindspore/mindspore.async_ckpt_thread_status.rst](docs/api/api_python/mindspore/mindspore.async_ckpt_thread_status.rst)
- [docs/api/api_python/mindspore/mindspore.build_searched_strategy.rst](docs/api/api_python/mindspore/mindspore.build_searched_strategy.rst)
- [docs/api/api_python/mindspore/mindspore.export.rst](docs/api/api_python/mindspore/mindspore.export.rst)
- [docs/api/api_python/mindspore/mindspore.get_ps_context.rst](docs/api/api_python/mindspore/mindspore.get_ps_context.rst)
- [docs/api/api_python/mindspore/mindspore.load.rst](docs/api/api_python/mindspore/mindspore.load.rst)
- [docs/api/api_python/mindspore/mindspore.load_checkpoint.rst](docs/api/api_python/mindspore/mindspore.load_checkpoint.rst)
- [docs/api/api_python/mindspore/mindspore.load_distributed_checkpoint.rst](docs/api/api_python/mindspore/mindspore.load_distributed_checkpoint.rst)
- [docs/api/api_python/mindspore/mindspore.load_param_into_net.rst](docs/api/api_python/mindspore/mindspore.load_param_into_net.rst)
- [docs/api/api_python/mindspore/mindspore.merge_sliced_parameter.rst](docs/api/api_python/mindspore/mindspore.merge_sliced_parameter.rst)
- [docs/api/api_python/mindspore/mindspore.ms_function.rst](docs/api/api_python/mindspore/mindspore.ms_function.rst)
- [docs/api/api_python/mindspore/mindspore.obfuscate_model.rst](docs/api/api_python/mindspore/mindspore.obfuscate_model.rst)
- [docs/api/api_python/mindspore/mindspore.parse_print.rst](docs/api/api_python/mindspore/mindspore.parse_print.rst)
- [docs/api/api_python/mindspore/mindspore.reset_auto_parallel_context.rst](docs/api/api_python/mindspore/mindspore.reset_auto_parallel_context.rst)
- [docs/api/api_python/mindspore/mindspore.save_checkpoint.rst](docs/api/api_python/mindspore/mindspore.save_checkpoint.rst)
- [docs/api/api_python/mindspore/mindspore.set_algo_parameters.rst](docs/api/api_python/mindspore/mindspore.set_algo_parameters.rst)
- [docs/api/api_python/mindspore/mindspore.set_auto_parallel_context.rst](docs/api/api_python/mindspore/mindspore.set_auto_parallel_context.rst)
- [docs/api/api_python/mindspore/mindspore.set_context.rst](docs/api/api_python/mindspore/mindspore.set_context.rst)
- [docs/api/api_python/mindspore/mindspore.set_ps_context.rst](docs/api/api_python/mindspore/mindspore.set_ps_context.rst)
- [docs/api/api_python/nn/mindspore.nn.CTCLoss.rst](docs/api/api_python/nn/mindspore.nn.CTCLoss.rst)
- [docs/api/api_python/nn/mindspore.nn.Cell.rst](docs/api/api_python/nn/mindspore.nn.Cell.rst)
- [docs/api/api_python/nn/mindspore.nn.GetNextSingleOp.rst](docs/api/api_python/nn/mindspore.nn.GetNextSingleOp.rst)
- [docs/api/api_python/nn/mindspore.nn.GraphCell.rst](docs/api/api_python/nn/mindspore.nn.GraphCell.rst)
- [docs/api/api_python/nn/mindspore.nn.thor.rst](docs/api/api_python/nn/mindspore.nn.thor.rst)
- [docs/api/api_python/ops/mindspore.ops.func_ctc_loss.rst](docs/api/api_python/ops/mindspore.ops.func_ctc_loss.rst)
- [docs/api/api_python/train/mindspore.train.BackupAndRestore.rst](docs/api/api_python/train/mindspore.train.BackupAndRestore.rst)
- [docs/api/api_python/train/mindspore.train.CheckpointConfig.rst](docs/api/api_python/train/mindspore.train.CheckpointConfig.rst)
- [docs/api/api_python/train/mindspore.train.ConvertModelUtils.rst](docs/api/api_python/train/mindspore.train.ConvertModelUtils.rst)
- [docs/api/api_python/train/mindspore.train.EarlyStopping.rst](docs/api/api_python/train/mindspore.train.EarlyStopping.rst)
- [docs/api/api_python/train/mindspore.train.LossMonitor.rst](docs/api/api_python/train/mindspore.train.LossMonitor.rst)
- [docs/api/api_python/train/mindspore.train.Model.rst](docs/api/api_python/train/mindspore.train.Model.rst)
- [docs/api/api_python/train/mindspore.train.ReduceLROnPlateau.rst](docs/api/api_python/train/mindspore.train.ReduceLROnPlateau.rst)
- [docs/api/api_python/train/mindspore.train.TimeMonitor.rst](docs/api/api_python/train/mindspore.train.TimeMonitor.rst)
- [docs/api/api_python_en/Tensor_list.rst](docs/api/api_python_en/Tensor_list.rst)
- [docs/api/api_python_en/mindspore.communication.rst](docs/api/api_python_en/mindspore.communication.rst)
- [docs/api/api_python_en/mindspore.ops.primitive.rst](docs/api/api_python_en/mindspore.ops.primitive.rst)
- [docs/api/api_python_en/mindspore.ops.rst](docs/api/api_python_en/mindspore.ops.rst)
- [mindspore/ccsrc/backend/common/pass/communication_op_fusion.cc](mindspore/ccsrc/backend/common/pass/communication_op_fusion.cc)
- [mindspore/ccsrc/backend/common/pass/communication_op_fusion.h](mindspore/ccsrc/backend/common/pass/communication_op_fusion.h)
- [mindspore/ccsrc/backend/common/pass/erase_visit_attr.h](mindspore/ccsrc/backend/common/pass/erase_visit_attr.h)
- [mindspore/ccsrc/backend/common/pass/getitem_tuple.h](mindspore/ccsrc/backend/common/pass/getitem_tuple.h)
- [mindspore/ccsrc/backend/common/pass/optimize_dependence.h](mindspore/ccsrc/backend/common/pass/optimize_dependence.h)
- [mindspore/ccsrc/backend/common/pass/optimize_updatestate.h](mindspore/ccsrc/backend/common/pass/optimize_updatestate.h)
- [mindspore/ccsrc/frontend/optimizer/ad/adjoint.cc](mindspore/ccsrc/frontend/optimizer/ad/adjoint.cc)
- [mindspore/ccsrc/frontend/optimizer/ad/adjoint.h](mindspore/ccsrc/frontend/optimizer/ad/adjoint.h)
- [mindspore/ccsrc/frontend/optimizer/ad/prim_bprop_optimizer.cc](mindspore/ccsrc/frontend/optimizer/ad/prim_bprop_optimizer.cc)
- [mindspore/ccsrc/frontend/optimizer/ad/prim_bprop_optimizer.h](mindspore/ccsrc/frontend/optimizer/ad/prim_bprop_optimizer.h)
- [mindspore/ccsrc/frontend/optimizer/irpass/pynative_no_grad_eliminate.h](mindspore/ccsrc/frontend/optimizer/irpass/pynative_no_grad_eliminate.h)
- [mindspore/ccsrc/frontend/parallel/auto_parallel/stage_compute.cc](mindspore/ccsrc/frontend/parallel/auto_parallel/stage_compute.cc)
- [mindspore/ccsrc/frontend/parallel/auto_parallel/stage_compute.h](mindspore/ccsrc/frontend/parallel/auto_parallel/stage_compute.h)
- [mindspore/ccsrc/frontend/parallel/pass/comp_comm_scheduling.cc](mindspore/ccsrc/frontend/parallel/pass/comp_comm_scheduling.cc)
- [mindspore/ccsrc/frontend/parallel/pass/comp_comm_scheduling.h](mindspore/ccsrc/frontend/parallel/pass/comp_comm_scheduling.h)
- [mindspore/ccsrc/include/common/utils/dynamic_obfuscation/dynamic_obfuscation.h](mindspore/ccsrc/include/common/utils/dynamic_obfuscation/dynamic_obfuscation.h)
- [mindspore/ccsrc/include/common/utils/dynamic_obfuscation/registry_opaque_predicate.h](mindspore/ccsrc/include/common/utils/dynamic_obfuscation/registry_opaque_predicate.h)
- [mindspore/ccsrc/include/common/utils/parallel_context.h](mindspore/ccsrc/include/common/utils/parallel_context.h)
- [mindspore/ccsrc/include/common/utils/utils.h](mindspore/ccsrc/include/common/utils/utils.h)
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
- [mindspore/ccsrc/plugin/device/ascend/kernel/aicpu/aicpu_ops/CMakeLists.txt](mindspore/ccsrc/plugin/device/ascend/kernel/aicpu/aicpu_ops/CMakeLists.txt)
- [mindspore/ccsrc/plugin/device/ascend/kernel/aicpu/aicpu_util.h](mindspore/ccsrc/plugin/device/ascend/kernel/aicpu/aicpu_util.h)
- [mindspore/ccsrc/plugin/device/cpu/kernel/opaque_predicate_kernel.cc](mindspore/ccsrc/plugin/device/cpu/kernel/opaque_predicate_kernel.cc)
- [mindspore/ccsrc/plugin/device/cpu/kernel/opaque_predicate_kernel.h](mindspore/ccsrc/plugin/device/cpu/kernel/opaque_predicate_kernel.h)
- [mindspore/ccsrc/pybind_api/ir/param_info_py.cc](mindspore/ccsrc/pybind_api/ir/param_info_py.cc)
- [mindspore/ccsrc/pybind_api/utils/ms_context_py.cc](mindspore/ccsrc/pybind_api/utils/ms_context_py.cc)
- [mindspore/ccsrc/utils/dynamic_obfuscation/OWNERS](mindspore/ccsrc/utils/dynamic_obfuscation/OWNERS)
- [mindspore/ccsrc/utils/dynamic_obfuscation/dynamic_obfuscation.cc](mindspore/ccsrc/utils/dynamic_obfuscation/dynamic_obfuscation.cc)
- [mindspore/ccsrc/utils/dynamic_obfuscation/registry_opaque_predicate.cc](mindspore/ccsrc/utils/dynamic_obfuscation/registry_opaque_predicate.cc)
- [mindspore/ccsrc/utils/parallel_context.cc](mindspore/ccsrc/utils/parallel_context.cc)
- [mindspore/core/abstract/ops/infer_functions.cc](mindspore/core/abstract/ops/infer_functions.cc)
- [mindspore/core/abstract/ops/infer_functions.h](mindspore/core/abstract/ops/infer_functions.h)
- [mindspore/core/abstract/ops/prim_arrays.cc](mindspore/core/abstract/ops/prim_arrays.cc)
- [mindspore/core/abstract/ops/prim_nn.cc](mindspore/core/abstract/ops/prim_nn.cc)
- [mindspore/core/abstract/ops/prim_others.cc](mindspore/core/abstract/ops/prim_others.cc)
- [mindspore/core/abstract/ops/primitive_infer_map.cc](mindspore/core/abstract/ops/primitive_infer_map.cc)
- [mindspore/core/ir/param_info.h](mindspore/core/ir/param_info.h)
- [mindspore/core/ops/op_name.h](mindspore/core/ops/op_name.h)
- [mindspore/core/utils/ms_context.cc](mindspore/core/utils/ms_context.cc)
- [mindspore/core/utils/ms_context.h](mindspore/core/utils/ms_context.h)
- [mindspore/python/mindspore/_checkparam.py](mindspore/python/mindspore/_checkparam.py)
- [mindspore/python/mindspore/_extends/parse/standard_method.py](mindspore/python/mindspore/_extends/parse/standard_method.py)
- [mindspore/python/mindspore/common/api.py](mindspore/python/mindspore/common/api.py)
- [mindspore/python/mindspore/common/initializer.py](mindspore/python/mindspore/common/initializer.py)
- [mindspore/python/mindspore/common/jit_config.py](mindspore/python/mindspore/common/jit_config.py)
- [mindspore/python/mindspore/common/parameter.py](mindspore/python/mindspore/common/parameter.py)
- [mindspore/python/mindspore/common/tensor.py](mindspore/python/mindspore/common/tensor.py)
- [mindspore/python/mindspore/communication/__init__.py](mindspore/python/mindspore/communication/__init__.py)
- [mindspore/python/mindspore/communication/_comm_helper.py](mindspore/python/mindspore/communication/_comm_helper.py)
- [mindspore/python/mindspore/communication/management.py](mindspore/python/mindspore/communication/management.py)
- [mindspore/python/mindspore/context.py](mindspore/python/mindspore/context.py)
- [mindspore/python/mindspore/nn/cell.py](mindspore/python/mindspore/nn/cell.py)
- [mindspore/python/mindspore/nn/layer/activation.py](mindspore/python/mindspore/nn/layer/activation.py)
- [mindspore/python/mindspore/nn/loss/__init__.py](mindspore/python/mindspore/nn/loss/__init__.py)
- [mindspore/python/mindspore/nn/loss/loss.py](mindspore/python/mindspore/nn/loss/loss.py)
- [mindspore/python/mindspore/nn/optim/thor.py](mindspore/python/mindspore/nn/optim/thor.py)
- [mindspore/python/mindspore/ops/_grad_experimental/grad_math_ops.py](mindspore/python/mindspore/ops/_grad_experimental/grad_math_ops.py)
- [mindspore/python/mindspore/ops/_grad_experimental/grad_nn_ops.py](mindspore/python/mindspore/ops/_grad_experimental/grad_nn_ops.py)
- [mindspore/python/mindspore/ops/_op_impl/aicpu/__init__.py](mindspore/python/mindspore/ops/_op_impl/aicpu/__init__.py)
- [mindspore/python/mindspore/ops/_register_for_op.py](mindspore/python/mindspore/ops/_register_for_op.py)
- [mindspore/python/mindspore/ops/function/__init__.py](mindspore/python/mindspore/ops/function/__init__.py)
- [mindspore/python/mindspore/ops/function/array_func.py](mindspore/python/mindspore/ops/function/array_func.py)
- [mindspore/python/mindspore/ops/function/math_func.py](mindspore/python/mindspore/ops/function/math_func.py)
- [mindspore/python/mindspore/ops/function/nn_func.py](mindspore/python/mindspore/ops/function/nn_func.py)
- [mindspore/python/mindspore/ops/functional.py](mindspore/python/mindspore/ops/functional.py)
- [mindspore/python/mindspore/ops/operations/__init__.py](mindspore/python/mindspore/ops/operations/__init__.py)
- [mindspore/python/mindspore/ops/operations/_grad_ops.py](mindspore/python/mindspore/ops/operations/_grad_ops.py)
- [mindspore/python/mindspore/ops/operations/_opaque_predicate_registry.py](mindspore/python/mindspore/ops/operations/_opaque_predicate_registry.py)
- [mindspore/python/mindspore/ops/operations/array_ops.py](mindspore/python/mindspore/ops/operations/array_ops.py)
- [mindspore/python/mindspore/ops/operations/math_ops.py](mindspore/python/mindspore/ops/operations/math_ops.py)
- [mindspore/python/mindspore/ops/operations/nn_ops.py](mindspore/python/mindspore/ops/operations/nn_ops.py)
- [mindspore/python/mindspore/parallel/_auto_parallel_context.py](mindspore/python/mindspore/parallel/_auto_parallel_context.py)
- [mindspore/python/mindspore/parallel/_cell_wrapper.py](mindspore/python/mindspore/parallel/_cell_wrapper.py)
- [mindspore/python/mindspore/parallel/_cost_model_context.py](mindspore/python/mindspore/parallel/_cost_model_context.py)
- [mindspore/python/mindspore/parallel/_dp_allreduce_fusion.py](mindspore/python/mindspore/parallel/_dp_allreduce_fusion.py)
- [mindspore/python/mindspore/parallel/algo_parameter_config.py](mindspore/python/mindspore/parallel/algo_parameter_config.py)
- [mindspore/python/mindspore/train/callback/_checkpoint.py](mindspore/python/mindspore/train/callback/_checkpoint.py)
- [mindspore/python/mindspore/train/dataset_helper.py](mindspore/python/mindspore/train/dataset_helper.py)
- [mindspore/python/mindspore/train/model.py](mindspore/python/mindspore/train/model.py)
- [mindspore/python/mindspore/train/serialization.py](mindspore/python/mindspore/train/serialization.py)
- [mindspore/python/mindspore/train/train_thor/convert_utils.py](mindspore/python/mindspore/train/train_thor/convert_utils.py)
- [tests/st/debugger/op_debug_option/shell_run_test.sh](tests/st/debugger/op_debug_option/shell_run_test.sh)
- [tests/st/debugger/op_debug_option/test_add.py](tests/st/debugger/op_debug_option/test_add.py)
- [tests/st/debugger/op_debug_option/test_op_debug_option.py](tests/st/debugger/op_debug_option/test_op_debug_option.py)
- [tests/st/export_and_load/test_ckpt.py](tests/st/export_and_load/test_ckpt.py)
- [tests/st/ge/ge_graph_mode_jit_level.py](tests/st/ge/ge_graph_mode_jit_level.py)
- [tests/st/nn/test_ctc_loss.py](tests/st/nn/test_ctc_loss.py)
- [tests/st/ops/ascend/test_tbe_ops/test_dropout.py](tests/st/ops/ascend/test_tbe_ops/test_dropout.py)
- [tests/st/ops/cpu/test_dot_op.py](tests/st/ops/cpu/test_dot_op.py)
- [tests/ut/python/mindir/ori_net.mindir](tests/ut/python/mindir/ori_net.mindir)
- [tests/ut/python/mindir/test_dynamic_obfuscation.py](tests/ut/python/mindir/test_dynamic_obfuscation.py)
- [tests/ut/python/nn/test_dynamic_lr.py](tests/ut/python/nn/test_dynamic_lr.py)
- [tests/ut/python/nn/test_loss.py](tests/ut/python/nn/test_loss.py)
- [tests/ut/python/nn/test_msssim.py](tests/ut/python/nn/test_msssim.py)
- [tests/ut/python/nn/test_nn_embedding.py](tests/ut/python/nn/test_nn_embedding.py)
- [tests/ut/python/nn/test_psnr.py](tests/ut/python/nn/test_psnr.py)
- [tests/ut/python/nn/test_ssim.py](tests/ut/python/nn/test_ssim.py)
- [tests/ut/python/ops/test_math_ops.py](tests/ut/python/ops/test_math_ops.py)
- [tests/ut/python/ops/test_nn_ops.py](tests/ut/python/ops/test_nn_ops.py)
- [tests/ut/python/ops/test_ops.py](tests/ut/python/ops/test_ops.py)
- [tests/ut/python/parallel/test_allreduce_fusion.py](tests/ut/python/parallel/test_allreduce_fusion.py)
- [tests/ut/python/parallel/test_auto_parallel_matmul_seq_parallel.py](tests/ut/python/parallel/test_auto_parallel_matmul_seq_parallel.py)
- [tests/ut/python/parallel/test_auto_parallel_mem_coef_interface.py](tests/ut/python/parallel/test_auto_parallel_mem_coef_interface.py)
- [tests/ut/python/parallel/test_parallel_optimizer.py](tests/ut/python/parallel/test_parallel_optimizer.py)
- [tests/ut/python/parallel/test_set_auto_parallel_context.py](tests/ut/python/parallel/test_set_auto_parallel_context.py)
- [tests/ut/python/pynative_mode/ops/test_isinstance.py](tests/ut/python/pynative_mode/ops/test_isinstance.py)
- [tests/ut/python/pynative_mode/test_context.py](tests/ut/python/pynative_mode/test_context.py)

</details>



MindSpore is an open-source deep learning framework that delivers on-device, edge, and cloud capabilities. It provides a unified training and inference framework with native support for different hardware platforms, enabling development for AI applications across various scenarios.

## Architecture Overview

MindSpore follows a layered architecture that separates the frontend API from the backend execution system, allowing for flexibility and hardware independence.

```mermaid
graph TB
    subgraph "Frontend"
        API["Python API"]
        Cell["nn.Cell (Network Definition)"]
        Tensor["Tensor System"]
        Ops["Operations (ops)"]
        Dataset["Dataset Loading"]
    end
    
    subgraph "Execution Framework"
        PyNative["PyNative Mode (Dynamic)"]
        GraphMode["Graph Mode (Static)"]
        Context["Context System"]
    end
    
    subgraph "Compiler & Runtime"
        IR["Intermediate Representation"]
        Optimizer["Graph Optimizer"]
        Scheduler["Graph Scheduler"]
        KernelRuntime["Kernel Runtime"]
    end
    
    subgraph "Hardware Backends"
        Ascend["Ascend"]
        GPU["GPU"]
        CPU["CPU"]
        Lite["MindSpore Lite"]
    end
    
    API --> Cell
    API --> Tensor
    API --> Ops
    API --> Dataset
    
    Cell --> PyNative
    Cell --> GraphMode
    Context --> PyNative
    Context --> GraphMode
    
    PyNative --> IR
    GraphMode --> IR
    IR --> Optimizer
    Optimizer --> Scheduler
    Scheduler --> KernelRuntime
    
    KernelRuntime --> Ascend
    KernelRuntime --> GPU
    KernelRuntime --> CPU
    KernelRuntime --> Lite
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources:
- [mindspore/python/mindspore/ops/function/math_func.py]()
- [mindspore/python/mindspore/ops/function/array_func.py]()
- [mindspore/python/mindspore/common/tensor.py]()
- [mindspore/python/mindspore/nn/cell.py]()
- [mindspore/python/mindspore/context.py]()

## Execution Modes

MindSpore supports two execution modes, configurable through the context system:

```mermaid
graph TB
    subgraph "Execution Modes"
        PYNATIVE["PyNative Mode
        (Dynamic Graph)"]
        GRAPH["Graph Mode
        (Static Graph)"]
    end
    
    subgraph "PyNative Execution"
        RunOp["Run Operations One-by-one"]
        AutoGrad["Automatic Differentiation"]
        PyDebug["Python Debugging"]
    end
    
    subgraph "Graph Execution"
        Parse["Parse Python Code"]
        ANF["Convert to ANF Graph"]
        Optimize["Optimize & Compile"]
        Execute["Batch Execution"]
    end
    
    PYNATIVE --> RunOp
    RunOp --> AutoGrad
    AutoGrad --> PyDebug
    
    GRAPH --> Parse
    Parse --> ANF
    ANF --> Optimize
    Optimize --> Execute
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

### Graph Mode (Static Graph)

Graph Mode compiles the entire model into an optimized computation graph before execution, providing better performance for training and inference:

- Enables extensive graph-level optimizations
- Better performance on large-scale models
- Defined with `GRAPH_MODE = 0` in context system
- Limited debugging capability compared to PyNative mode

### PyNative Mode (Dynamic Graph)

PyNative Mode executes operations one by one, similar to eager execution in other frameworks:

- Easier debugging and step-by-step execution
- More flexible for dynamic models
- Defined with `PYNATIVE_MODE = 1` in context system 
- Typically slower than Graph mode for large models

To set the execution mode:

```python
import mindspore as ms
ms.set_context(mode=ms.GRAPH_MODE)  # or ms.PYNATIVE_MODE
```

Sources:
- [mindspore/python/mindspore/context.py:44-45]()
- [mindspore/ccsrc/pipeline/pynative/pynative_execute.cc]()
- [mindspore/ccsrc/pipeline/pynative/forward/forward.cc]()
- [mindspore/python/mindspore/common/api.py]()

## Core Components

### Tensor System

The Tensor is the fundamental data structure in MindSpore, representing multi-dimensional arrays for storing and processing data.

```mermaid
graph LR
    subgraph "Tensor System"
        Tensor["Tensor"] --> BaseTensor["Storage & Data Type"]
        Tensor --> Operations["Mathematical Operations"]
        Tensor --> TypeConversion["Type Conversion"]
        Tensor --> Gradient["Gradient Information"]
    end
    
    subgraph "Creation Methods"
        FromNumpy["From NumPy"]
        FromPython["From Python Primitives"]
        FromList["From Lists/Tuples"]
        FromTensor["From Other Tensors"]
    end
    
    FromNumpy --> Tensor
    FromPython --> Tensor
    FromList --> Tensor
    FromTensor --> Tensor
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Key features:
- Support for various data types (float32, int32, etc.)
- NumPy-like creation and operations
- Automatic differentiation support
- Device-agnostic representation

Example of tensor creation:
```python
import mindspore as ms
from mindspore import Tensor
import numpy as np

# Create from various sources
t1 = Tensor(np.array([1, 2, 3]), ms.float32)
t2 = Tensor(2.5)
t3 = Tensor([[1, 2], [3, 4]])
```

Sources:
- [mindspore/python/mindspore/common/tensor.py:115-596]()
- [docs/api/api_python/mindspore/mindspore.Tensor.rst]()

### Operations System

MindSpore provides a comprehensive set of operations through the `mindspore.ops` module:

```mermaid
graph TB
    subgraph "Operations Categories"
        MathOps["Mathematical Operations"]
        ArrayOps["Array Operations"]
        NNOps["Neural Network Operations"]
        ImageOps["Image Operations"]
        LinalgOps["Linear Algebra Operations"]
    end
    
    subgraph "Implementation"
        PrimOps["Primitive Operations"]
        CompositeOps["Composite Operations"]
        FunctionalAPI["Functional API"]
    end
    
    MathOps --> PrimOps
    ArrayOps --> PrimOps
    NNOps --> PrimOps
    ImageOps --> PrimOps
    LinalgOps --> PrimOps
    
    PrimOps --> CompositeOps
    CompositeOps --> FunctionalAPI
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Operation types:
- **Mathematical operations**: add, multiply, exp, log, etc.
- **Array operations**: reshape, transpose, concat, etc.
- **Neural network operations**: convolution, pooling, activation, etc.
- **Functional API**: User-friendly functional interfaces

Example:
```python
import mindspore.ops as ops
import mindspore as ms
from mindspore import Tensor

x = Tensor([1, 2, 3], ms.float32)
y = Tensor([4, 5, 6], ms.float32)

# Using functional API
result = ops.add(x, y)
```

Sources:
- [mindspore/python/mindspore/ops/function/math_func.py]()
- [mindspore/python/mindspore/ops/function/array_func.py]()
- [mindspore/python/mindspore/ops/function/nn_func.py]()
- [mindspore/python/mindspore/ops/operations/math_ops.py]()
- [mindspore/python/mindspore/ops/operations/array_ops.py]()
- [mindspore/python/mindspore/ops/operations/nn_ops.py]()

### Neural Network Framework (nn.Cell)

The `Cell` class is the fundamental building block for neural networks in MindSpore:

```mermaid
graph TD
    subgraph "Cell Structure"
        Cell["nn.Cell (Base Class)"]
        Cell --> Layers["Pre-built Layers<br>(Conv2d, Dense, etc.)"]
        Cell --> Loss["Loss Functions"]
        Cell --> Networks["User-defined Networks"]
    end
    
    subgraph "Cell Features"
        Parameters["Parameter Management"]
        Forward["Forward Method (construct)"]
        Training["Training/Inference Modes"]
        Grad["Gradient Computation"]
    end
    
    Cell --> Parameters
    Cell --> Forward
    Cell --> Training
    Cell --> Grad
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Key features:
- Base class for building neural networks
- Parameter management
- Forward computation defined in `construct()` method
- Training and inference mode switching
- Support for both Graph and PyNative modes

Example of defining a neural network:
```python
import mindspore.nn as nn
from mindspore import Tensor

class MyNetwork(nn.Cell):
    def __init__(self):
        super(MyNetwork, self).__init__()
        self.flatten = nn.Flatten()
        self.dense1 = nn.Dense(28*28, 512)
        self.dense2 = nn.Dense(512, 10)
        self.relu = nn.ReLU()
        
    def construct(self, x):
        x = self.flatten(x)
        x = self.relu(self.dense1(x))
        x = self.dense2(x)
        return x
```

Sources:
- [mindspore/python/mindspore/nn/cell.py:49-779]()

### Context System

The context system manages the execution environment configuration:

```mermaid
graph TB
    subgraph "Context System"
        Context["MsContext"]
        Mode["Execution Mode"]
        Device["Device Target"]
        Parallel["Parallelism Settings"]
        Mixed["Mixed Precision"]
    end
    
    Context --> Mode
    Context --> Device
    Context --> Parallel
    Context --> Mixed
    
    Mode --> GraphMode["GRAPH_MODE (0)"]
    Mode --> PyNativeMode["PYNATIVE_MODE (1)"]
    
    Device --> CPU["CPU"]
    Device --> GPU["GPU"]
    Device --> Ascend["Ascend"]
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Key configurations:
- Execution mode (Graph or PyNative)
- Device target (CPU, GPU, Ascend)
- Parallel execution settings
- Memory optimization
- Mixed precision options

Example:
```python
import mindspore as ms

# Set global context
ms.set_context(
    mode=ms.GRAPH_MODE,
    device_target="GPU",
    enable_graph_kernel=True
)
```

Sources:
- [mindspore/python/mindspore/context.py:18-217]()

## Execution Flow

### PyNative Mode Execution

```mermaid
graph TB
    Start["Python Code"] --> Ops["Execute Operations One by One"]
    Ops --> OpRunInfo["Generate Operation Runtime Info"]
    OpRunInfo --> RunOpStub["Execute Operation"]
    RunOpStub --> Result["Return Results"]
    
    subgraph "PyNative Execution Details"
        OpRunInfo --> InferShape["Infer Shape/Type"]
        InferShape --> CompileKernel["Compile Kernel"]
        CompileKernel --> AllocMem["Allocate Memory"]
        AllocMem --> Launch["Launch Kernel"]
    end
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

In PyNative mode:
1. Operations are executed one by one as they are encountered
2. Each operation generates runtime information
3. The operation is compiled and executed
4. Results are returned immediately
5. Enables debugging and dynamic control flow

Sources:
- [mindspore/ccsrc/pipeline/pynative/pynative_execute.cc:96-152]()
- [mindspore/ccsrc/pipeline/pynative/forward/forward.cc]()

### Graph Mode Execution

```mermaid
graph TB
    Start["Python Code"] --> Parse["Parse Python Code"]
    Parse --> ANF["Convert to ANF IR"]
    ANF --> Analysis["Type/Shape Analysis"]
    Analysis --> Optimize["Graph Optimization"]
    Optimize --> Compile["Compile & Lower to Backend IR"]
    Compile --> Execute["Execute Graph"]
    Execute --> Result["Return Results"]
    
    subgraph "Graph Optimizations"
        CSE["Common Subexpression Elimination"]
        ConstFolding["Constant Folding"]
        Layout["Layout Optimization"]
        Fusion["Operator Fusion"]
    end
    
    Optimize --> CSE
    Optimize --> ConstFolding
    Optimize --> Layout
    Optimize --> Fusion
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

In Graph mode:
1. Python code is parsed and converted to MindSpore's Abstract Syntax Tree (ANF IR)
2. Type and shape inference is performed
3. Multiple optimization passes are applied
4. The graph is compiled to backend IR
5. The entire graph is executed at once
6. Better performance but less flexibility than PyNative mode

Sources:
- [mindspore/python/mindspore/common/api.py]()

## Training and Inference

MindSpore provides a high-level API for model training and inference through the Model class:

```mermaid
graph TB
    subgraph "Model Training Components"
        Model["Model"]
        Network["Neural Network (nn.Cell)"]
        Loss["Loss Function"]
        Optimizer["Optimizer"]
        Metrics["Evaluation Metrics"]
    end
    
    subgraph "Training Methods"
        Train["model.train"]
        Evaluate["model.eval"]
        Predict["model.predict"]
    end
    
    subgraph "Data Pipeline"
        Dataset["Dataset"]
        DataLoader["Data Loading"]
        Augmentation["Data Augmentation"]
    end
    
    Network --> Model
    Loss --> Model
    Optimizer --> Model
    Metrics --> Model
    
    Model --> Train
    Model --> Evaluate
    Model --> Predict
    
    Dataset --> DataLoader
    DataLoader --> Augmentation
    Augmentation --> Train
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Example:
```python
import mindspore as ms
import mindspore.nn as nn
from mindspore import Model

# Define network, loss, optimizer
network = MyNetwork()
loss_fn = nn.SoftmaxCrossEntropyWithLogits(sparse=True, reduction='mean')
optimizer = nn.Adam(network.trainable_params())

# Create model
model = Model(
    network,
    loss_fn,
    optimizer,
    metrics={'accuracy': nn.Accuracy()}
)

# Train model
model.train(epochs, dataset, callbacks=[LossMonitor()])
```

Sources:
- [mindspore/python/mindspore/train/model.py]()
- [mindspore/python/mindspore/nn/loss/loss.py]()

## Advanced Features

### Automatic Differentiation

MindSpore supports automatic differentiation for both execution modes:

```mermaid
graph TB
    subgraph "Gradient Computation"
        ForwardFunc["Forward Function"]
        GradFunc["GradOperation"]
        BackProp["Backpropagation"]
    end
    
    subgraph "PyNative Mode"
        PyNativeGrad["Record & Compute Gradients"]
    end
    
    subgraph "Graph Mode"
        GraphGrad["Static Graph Differentiation"]
    end
    
    ForwardFunc --> GradFunc
    GradFunc --> BackProp
    
    BackProp --> PyNativeGrad
    BackProp --> GraphGrad
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources:
- [mindspore/ccsrc/pipeline/pynative/grad/grad.cc]()

### Serialization and Checkpointing

MindSpore provides mechanisms to save and load models and parameters:

```mermaid
graph TB
    subgraph "Serialization"
        Save["save_checkpoint"]
        Load["load_checkpoint"]
        LoadParam["load_param_into_net"]
        Export["export"]
    end
    
    subgraph "Model Formats"
        Checkpoint["Checkpoint (.ckpt)"]
        MindIR["MindIR (.mindir)"]
        ONNX["ONNX (.onnx)"]
    end
    
    Save --> Checkpoint
    Load --> Checkpoint
    LoadParam --> Checkpoint
    Export --> MindIR
    Export --> ONNX
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources:
- [mindspore/python/mindspore/train/serialization.py]()

## Hardware Support

MindSpore provides support for multiple hardware platforms:

```mermaid
graph TB
    MindSpore["MindSpore Framework"]
    
    subgraph "Hardware Backends"
        CPU["CPU"]
        GPU["NVIDIA GPU"]
        Ascend["Huawei Ascend"]
        NPU["Mobile NPU"]
    end
    
    subgraph "Deployment Options"
        Cloud["Cloud"]
        Edge["Edge Devices"]
        Mobile["Mobile Devices"]
    end
    
    MindSpore --> CPU
    MindSpore --> GPU
    MindSpore --> Ascend
    MindSpore --> NPU
    
    CPU --> Cloud
    GPU --> Cloud
    Ascend --> Cloud
    Ascend --> Edge
    NPU --> Mobile
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources:
- [mindspore/python/mindspore/context.py]()
- [mindspore/ccsrc/include/common/utils/utils.h]()
- [mindspore/ccsrc/plugin/device/ascend/hal/hardware/ge_device_context.cc]()

## Summary

MindSpore is a comprehensive deep learning framework that provides:

- Two execution modes: Graph Mode (static) and PyNative Mode (dynamic)
- A unified API for various hardware platforms
- A complete Tensor system with rich operations
- Neural network building blocks through the Cell system
- Flexible context configuration
- Automatic differentiation
- Model serialization and deployment options

The framework is designed to support the full AI development lifecycle from research to production deployment across cloud, edge, and device scenarios.

---

# Page: Tensor System

# Tensor System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.jenkins/check/config/filter_cppcheck.txt](.jenkins/check/config/filter_cppcheck.txt)
- [.jenkins/check/config/filter_cpplint.txt](.jenkins/check/config/filter_cpplint.txt)
- [.jenkins/check/config/filter_pylint.txt](.jenkins/check/config/filter_pylint.txt)
- [.jenkins/check/config/whitelizard.txt](.jenkins/check/config/whitelizard.txt)
- [docs/api/api_python/mindspore.ops.primitive.rst](docs/api/api_python/mindspore.ops.primitive.rst)
- [docs/api/api_python/mindspore.ops.rst](docs/api/api_python/mindspore.ops.rst)
- [docs/api/api_python/mindspore/mindspore.Tensor.rst](docs/api/api_python/mindspore/mindspore.Tensor.rst)
- [docs/api/api_python/nn/mindspore.nn.CTCLoss.rst](docs/api/api_python/nn/mindspore.nn.CTCLoss.rst)
- [docs/api/api_python/ops/mindspore.ops.func_ctc_loss.rst](docs/api/api_python/ops/mindspore.ops.func_ctc_loss.rst)
- [docs/api/api_python_en/Tensor_list.rst](docs/api/api_python_en/Tensor_list.rst)
- [docs/api/api_python_en/mindspore.ops.primitive.rst](docs/api/api_python_en/mindspore.ops.primitive.rst)
- [docs/api/api_python_en/mindspore.ops.rst](docs/api/api_python_en/mindspore.ops.rst)
- [mindspore/ccsrc/include/backend/mbuf_device_address.h](mindspore/ccsrc/include/backend/mbuf_device_address.h)
- [mindspore/ccsrc/include/common/utils/utils.h](mindspore/ccsrc/include/common/utils/utils.h)
- [mindspore/ccsrc/plugin/device/ascend/kernel/aicpu/aicpu_ops/CMakeLists.txt](mindspore/ccsrc/plugin/device/ascend/kernel/aicpu/aicpu_ops/CMakeLists.txt)
- [mindspore/ccsrc/plugin/device/ascend/kernel/aicpu/aicpu_util.h](mindspore/ccsrc/plugin/device/ascend/kernel/aicpu/aicpu_util.h)
- [mindspore/ccsrc/pybind_api/ir/tensor_py.cc](mindspore/ccsrc/pybind_api/ir/tensor_py.cc)
- [mindspore/ccsrc/pybind_api/ir/tensor_py.h](mindspore/ccsrc/pybind_api/ir/tensor_py.h)
- [mindspore/core/abstract/ops/infer_functions.cc](mindspore/core/abstract/ops/infer_functions.cc)
- [mindspore/core/abstract/ops/infer_functions.h](mindspore/core/abstract/ops/infer_functions.h)
- [mindspore/core/abstract/ops/prim_arrays.cc](mindspore/core/abstract/ops/prim_arrays.cc)
- [mindspore/core/abstract/ops/prim_nn.cc](mindspore/core/abstract/ops/prim_nn.cc)
- [mindspore/core/abstract/ops/prim_others.cc](mindspore/core/abstract/ops/prim_others.cc)
- [mindspore/core/abstract/ops/primitive_infer_map.cc](mindspore/core/abstract/ops/primitive_infer_map.cc)
- [mindspore/core/ir/meta_tensor.cc](mindspore/core/ir/meta_tensor.cc)
- [mindspore/core/ir/meta_tensor.h](mindspore/core/ir/meta_tensor.h)
- [mindspore/core/ir/tensor.cc](mindspore/core/ir/tensor.cc)
- [mindspore/core/ir/tensor.h](mindspore/core/ir/tensor.h)
- [mindspore/core/ops/op_name.h](mindspore/core/ops/op_name.h)
- [mindspore/python/mindspore/_checkparam.py](mindspore/python/mindspore/_checkparam.py)
- [mindspore/python/mindspore/_extends/parse/standard_method.py](mindspore/python/mindspore/_extends/parse/standard_method.py)
- [mindspore/python/mindspore/common/tensor.py](mindspore/python/mindspore/common/tensor.py)
- [mindspore/python/mindspore/nn/layer/activation.py](mindspore/python/mindspore/nn/layer/activation.py)
- [mindspore/python/mindspore/nn/loss/__init__.py](mindspore/python/mindspore/nn/loss/__init__.py)
- [mindspore/python/mindspore/nn/loss/loss.py](mindspore/python/mindspore/nn/loss/loss.py)
- [mindspore/python/mindspore/ops/_grad_experimental/grad_math_ops.py](mindspore/python/mindspore/ops/_grad_experimental/grad_math_ops.py)
- [mindspore/python/mindspore/ops/_grad_experimental/grad_nn_ops.py](mindspore/python/mindspore/ops/_grad_experimental/grad_nn_ops.py)
- [mindspore/python/mindspore/ops/_op_impl/aicpu/__init__.py](mindspore/python/mindspore/ops/_op_impl/aicpu/__init__.py)
- [mindspore/python/mindspore/ops/function/__init__.py](mindspore/python/mindspore/ops/function/__init__.py)
- [mindspore/python/mindspore/ops/function/array_func.py](mindspore/python/mindspore/ops/function/array_func.py)
- [mindspore/python/mindspore/ops/function/math_func.py](mindspore/python/mindspore/ops/function/math_func.py)
- [mindspore/python/mindspore/ops/function/nn_func.py](mindspore/python/mindspore/ops/function/nn_func.py)
- [mindspore/python/mindspore/ops/functional.py](mindspore/python/mindspore/ops/functional.py)
- [mindspore/python/mindspore/ops/operations/__init__.py](mindspore/python/mindspore/ops/operations/__init__.py)
- [mindspore/python/mindspore/ops/operations/_grad_ops.py](mindspore/python/mindspore/ops/operations/_grad_ops.py)
- [mindspore/python/mindspore/ops/operations/array_ops.py](mindspore/python/mindspore/ops/operations/array_ops.py)
- [mindspore/python/mindspore/ops/operations/math_ops.py](mindspore/python/mindspore/ops/operations/math_ops.py)
- [mindspore/python/mindspore/ops/operations/nn_ops.py](mindspore/python/mindspore/ops/operations/nn_ops.py)
- [tests/st/nn/test_ctc_loss.py](tests/st/nn/test_ctc_loss.py)
- [tests/st/ops/ascend/test_tbe_ops/test_dropout.py](tests/st/ops/ascend/test_tbe_ops/test_dropout.py)
- [tests/st/ops/cpu/test_dot_op.py](tests/st/ops/cpu/test_dot_op.py)
- [tests/ut/cpp/ir/meta_tensor_test.cc](tests/ut/cpp/ir/meta_tensor_test.cc)
- [tests/ut/python/ir/test_flatten_tensors.py](tests/ut/python/ir/test_flatten_tensors.py)
- [tests/ut/python/ir/test_tensor.py](tests/ut/python/ir/test_tensor.py)
- [tests/ut/python/ir/test_tensor_py.py](tests/ut/python/ir/test_tensor_py.py)
- [tests/ut/python/mindir/test_mindir_export.py](tests/ut/python/mindir/test_mindir_export.py)
- [tests/ut/python/mindir/test_mindir_export_larger_than_2g.py](tests/ut/python/mindir/test_mindir_export_larger_than_2g.py)
- [tests/ut/python/nn/test_dynamic_lr.py](tests/ut/python/nn/test_dynamic_lr.py)
- [tests/ut/python/nn/test_loss.py](tests/ut/python/nn/test_loss.py)
- [tests/ut/python/nn/test_msssim.py](tests/ut/python/nn/test_msssim.py)
- [tests/ut/python/nn/test_nn_embedding.py](tests/ut/python/nn/test_nn_embedding.py)
- [tests/ut/python/nn/test_parameter.py](tests/ut/python/nn/test_parameter.py)
- [tests/ut/python/nn/test_psnr.py](tests/ut/python/nn/test_psnr.py)
- [tests/ut/python/nn/test_ssim.py](tests/ut/python/nn/test_ssim.py)
- [tests/ut/python/ops/test_filter.py](tests/ut/python/ops/test_filter.py)
- [tests/ut/python/ops/test_math_ops.py](tests/ut/python/ops/test_math_ops.py)
- [tests/ut/python/ops/test_nn_ops.py](tests/ut/python/ops/test_nn_ops.py)
- [tests/ut/python/ops/test_ops.py](tests/ut/python/ops/test_ops.py)
- [tests/ut/python/pynative_mode/ops/test_isinstance.py](tests/ut/python/pynative_mode/ops/test_isinstance.py)

</details>



The Tensor System is the core data structure foundation of MindSpore that represents and manipulates multi-dimensional arrays. This page describes the tensor classes, memory management, and operations available in MindSpore. For information about neural network building components, see [Neural Network Framework](#3).

## Core Tensor Classes

MindSpore provides several tensor classes to represent different types of data:

```mermaid
classDiagram
    class "Tensor" {
        +shape
        +dtype
        +init_data()
        +asnumpy()
        +astype()
        +assign_value()
    }
    
    class "MetaTensor" {
        +shape
        +dtype
    }
    
    class "Parameter" {
        +name
        +requires_grad
        +layerwise_parallel
    }
    
    class "CSRTensor" {
        +indptr
        +indices
        +values
        +shape
    }
    
    class "COOTensor" {
        +indices
        +values
        +shape
    }
    
    Tensor <|-- MetaTensor
    Tensor <|-- Parameter
    MetaTensor <|-- CSRTensor
    MetaTensor <|-- COOTensor
```

### Tensor Class

The core `Tensor` class is defined as a Python wrapper around a C++ implementation, providing a versatile data structure for numerical operations. Tensors can be created from various sources including Python native types, NumPy arrays, and other tensors.

```python
# Example of Tensor creation
import numpy as np
import mindspore as ms
from mindspore import Tensor

# From NumPy array
t1 = Tensor(np.zeros([1, 2, 3]), ms.float32)

# From scalar
t2 = Tensor(0.1)  # Default dtype: float32

# From list/tuple
t3 = Tensor([1, 2, 3])  # Default dtype: int64
```

Key attributes of the `Tensor` class:
- `shape`: Tuple representing dimensions of the tensor
- `dtype`: Data type of the tensor elements
- `size`: Total number of elements in the tensor

Key methods:
- `asnumpy()`: Convert tensor to NumPy array
- `astype()`: Convert tensor to a different data type
- `assign_value()`: Assign new values to the tensor

Sources: [mindspore/python/mindspore/common/tensor.py:115-276](), [mindspore/python/mindspore/common/tensor.py:206-270]()

### Parameter Class

The `Parameter` class extends `Tensor` to represent trainable parameters in neural networks. It adds additional properties for gradient calculation and parameter updates.

Key additional attributes:
- `name`: Parameter identifier
- `requires_grad`: Flag indicating whether gradients should be calculated
- `layerwise_parallel`: Flag indicating parallelization strategy

Sources: [mindspore/python/mindspore/common/tensor.py:115-125]()

### Sparse Tensor Types

MindSpore supports two main sparse tensor formats:

1. **CSRTensor** (Compressed Sparse Row): Efficient for row-based operations with three components:
   - `indptr`: Pointer array indicating where each row starts and ends
   - `indices`: Column indices for non-zero elements
   - `values`: Non-zero values

2. **COOTensor** (Coordinate Format): Stores coordinates of non-zero elements:
   - `indices`: 2D array containing coordinates of non-zero elements
   - `values`: Non-zero values

Sources: [mindspore/python/mindspore/common/tensor.py:33-34]()

## Tensor Creation and Memory Management

```mermaid
flowchart TD
    subgraph "Tensor Creation"
        A["Direct Initialization"] --> |"Tensor(data)"| B["Tensor Object"]
        C["From NumPy"] --> |"Tensor(np.array)"| B
        D["From Python Types"] --> |"Tensor(list/tuple/scalar)"| B
        E["Lazy Initialization"] --> |"Tensor(shape=..., init=...)"| B
        F["Constant Operators"] --> |"ops.ones/zeros/full"| B
    end
    
    subgraph "Memory Management"
        B --> G["TensorData"]
        G --> H["Device Memory"]
        G --> I["Host Memory"]
        J["sync_data"] --> K["Data Synchronization"]
        L["flush_from_cache"] --> K
    end
```

### Creation Methods

1. **Direct Initialization**:
   ```python
   tensor = Tensor(input_data, dtype=None)
   ```

2. **With Specified Shape and Type**:
   ```python
   tensor = Tensor(shape=(2, 3), dtype=ms.float32, init=One())
   ```

3. **From Factory Functions**:
   ```python
   tensor = ops.ones((2, 3), ms.float32)
   tensor = ops.zeros((2, 3), ms.float32)
   tensor = ops.full((2, 3), 1.0)
   ```

4. **From Ranges and Sequences**:
   ```python
   tensor = ops.arange(0, 10, 1)  # Create tensor with values [0, 1, ..., 9]
   ```

Sources: [mindspore/python/mindspore/common/tensor.py:208-270](), [mindspore/python/mindspore/ops/function/array_func.py:208-340]()

### Memory Management

Tensors in MindSpore manage memory for both the host (CPU) and device (GPU, Ascend, etc.). Key aspects include:

1. **Data Synchronization**: Data is synchronized between host and device memory when needed.
   ```python
   # Access numpy data (triggers sync to host)
   np_data = tensor.asnumpy()
   ```

2. **Lazy Initialization**: Parameters can be initialized lazily to optimize memory usage in distributed training.
   ```python
   param = Parameter(initializer=initializer, shape=shape, dtype=dtype)
   param.init_data()  # Explicit initialization when needed
   ```

3. **Memory Optimization**:
   - Copy-on-write semantics for tensor operations
   - Reference counting to manage memory lifecycle
   - Caching mechanisms for frequently used data

Sources: [mindspore/python/mindspore/common/tensor.py:315-322]()

## Tensor Operations

MindSpore provides a comprehensive set of operations for tensors, organized into different categories:

```mermaid
flowchart TD
    subgraph "Tensor Operations"
        direction LR
        A["MindSpore Tensor"] --> B["Math Operations"]
        A --> C["Array Operations"]
        A --> D["Neural Network Operations"]
        
        B --> B1["Arithmetic"]
        B --> B2["Advanced Math"]
        B --> B3["Reduction"]
        B --> B4["Linear Algebra"]
        
        C --> C1["Shape Operations"]
        C --> C2["Indexing & Slicing"]
        C --> C3["Concatenation & Splitting"]
        
        D --> D1["Activations"]
        D --> D2["Pooling"]
        D --> D3["Normalization"]
    end
```

### Mathematical Operations

Mathematical operations provide element-wise and tensor-level mathematical functions:

1. **Element-wise Arithmetic**:
   - Basic: `add`, `subtract`, `multiply`, `divide`
   - Advanced: `pow`, `sqrt`, `exp`, `log`

2. **Trigonometric Functions**:
   - Basic: `sin`, `cos`, `tan`
   - Inverse: `asin`, `acos`, `atan`
   - Hyperbolic: `sinh`, `cosh`, `tanh`

3. **Reduction Operations**:
   - `sum`, `mean`, `prod`, `min`, `max`
   - Example: `tensor.sum(axis=0)`

4. **Linear Algebra**:
   - `matmul`, `dot`, `norm`
   - Matrix decompositions: `cholesky`, `lu_solve`

Sources: [mindspore/python/mindspore/ops/function/math_func.py:97-440](), [mindspore/python/mindspore/ops/function/math_func.py:700-790]()

### Array Operations

Array operations manipulate the structure and layout of tensors:

1. **Shape Manipulation**:
   - `reshape`, `flatten`, `squeeze`, `expand_dims`
   - Example: `tensor.reshape(new_shape)`

2. **Indexing and Slicing**:
   - Standard Python indexing: `tensor[0, :, 1:5]`
   - Advanced indexing: `gather`, `gather_nd`

3. **Concatenation and Splitting**:
   - `concat`/`cat`, `stack`, `split`
   - Example: `ops.concat([tensor1, tensor2], axis=0)`

4. **Broadcasting and Tiling**:
   - `broadcast_to`, `tile`
   - Example: `ops.broadcast_to(tensor, (2, 3, 4))`

Sources: [mindspore/python/mindspore/ops/function/array_func.py:175-350](), [mindspore/python/mindspore/ops/function/array_func.py:600-700]()

### Neural Network Operations

These operations are specifically designed for neural network computations:

1. **Activation Functions**:
   - `relu`, `sigmoid`, `tanh`, `softmax`, `gelu`
   - Example: `ops.relu(tensor)`

2. **Pooling Operations**:
   - `max_pool2d`, `avg_pool2d`, `adaptive_avg_pool2d`
   - Example: `ops.max_pool2d(tensor, kernel_size=3, stride=1)`

3. **Normalization**:
   - `batch_norm`, `layer_norm`, `group_norm`
   - Example: `ops.layer_norm(tensor, normalized_shape)`

Sources: [mindspore/python/mindspore/ops/function/nn_func.py:109-199](), [mindspore/python/mindspore/ops/function/nn_func.py:400-450]()

## Tensor Interaction with Framework Components

```mermaid
flowchart TB
    A["Tensor"] --> B["Graph Compilation"]
    A --> C["Execution"]
    A --> D["Auto Differentiation"]
    
    B --> B1["MetaTensor"]
    B --> B2["Abstract Tensor"]
    B --> B3["Type Inference"]
    
    C --> C1["Device Memory Allocation"]
    C --> C2["Kernel Selection"]
    C --> C3["Operation Execution"]
    
    D --> D1["grad"]
    D --> D2["requires_grad"]
    D --> D3["retain_grad"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:2px
```

### Integration with Graph Compilation

When used in Graph Mode:

1. **Abstract Type System**:
   - Tensors are abstracted during compilation to track shapes and types
   - MetaTensors store tensor metadata without actual data

2. **IR Conversion**:
   - Tensor operations are converted to graph nodes
   - Constant tensors may be folded during optimization

### Auto Differentiation

Tensors support automatic differentiation:

1. **Gradient Tracking**:
   - `requires_grad`: Controls whether gradients are calculated
   - `grad`: Stores gradient information

2. **Gradient APIs**:
   ```python
   # Setting up gradient tracking
   x = Tensor(np.array([1.0, 2.0]), ms.float32)
   x.set_requires_grad()
   ```

Sources: [mindspore/python/mindspore/common/tensor.py:280-285]()

### Example: Tensor Creation and Operations

Here's a comprehensive example showing tensor creation and operations:

```python
import mindspore as ms
from mindspore import Tensor, ops
import numpy as np

# Create tensors
x = Tensor(np.array([[1, 2], [3, 4]]), ms.float32)
y = Tensor(np.array([[5, 6], [7, 8]]), ms.float32)

# Mathematical operations
z = ops.add(x, y)  # Element-wise addition
w = ops.matmul(x, y)  # Matrix multiplication

# Shape operations
reshaped = ops.reshape(z, (4,))  # Reshape to 1D tensor
expanded = ops.expand_dims(reshaped, 0)  # Add dimension

# Reduction operations
sum_result = ops.sum(x, axis=0)  # Sum along first dimension
mean_result = ops.mean(y)  # Mean of all elements

# Neural network operations
relu_result = ops.relu(x)  # Apply ReLU activation
```

## Data Types

The Tensor System supports various data types, defined in `mindspore.dtype`:

| Category | Data Types |
|----------|------------|
| Integer | int8, int16, int32, int64, uint8, uint16, uint32, uint64 |
| Floating-point | float16, float32, float64, bfloat16 |
| Boolean | bool_ |
| Complex | complex64, complex128 |
| String | string |

Sources: [mindspore/python/mindspore/common/tensor.py:40-42](), [mindspore/python/mindspore/common/tensor.py:72-91]()

## Conclusion

The Tensor System provides the foundational data structure for all numerical computations in MindSpore. It offers comprehensive functionality for creating, manipulating and operating on multi-dimensional arrays across various devices and execution modes. The tensor system integrates deeply with other framework components, enabling efficient compilation, execution, and automatic differentiation.

---

# Page: Tensor Operations

# Tensor Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.jenkins/check/config/filter_cppcheck.txt](.jenkins/check/config/filter_cppcheck.txt)
- [.jenkins/check/config/filter_cpplint.txt](.jenkins/check/config/filter_cpplint.txt)
- [.jenkins/check/config/filter_pylint.txt](.jenkins/check/config/filter_pylint.txt)
- [.jenkins/check/config/whitelizard.txt](.jenkins/check/config/whitelizard.txt)
- [docs/api/api_python/mindspore.ops.primitive.rst](docs/api/api_python/mindspore.ops.primitive.rst)
- [docs/api/api_python/mindspore.ops.rst](docs/api/api_python/mindspore.ops.rst)
- [docs/api/api_python/mindspore/mindspore.Tensor.rst](docs/api/api_python/mindspore/mindspore.Tensor.rst)
- [docs/api/api_python/nn/mindspore.nn.CTCLoss.rst](docs/api/api_python/nn/mindspore.nn.CTCLoss.rst)
- [docs/api/api_python/ops/mindspore.ops.func_ctc_loss.rst](docs/api/api_python/ops/mindspore.ops.func_ctc_loss.rst)
- [docs/api/api_python_en/Tensor_list.rst](docs/api/api_python_en/Tensor_list.rst)
- [docs/api/api_python_en/mindspore.ops.primitive.rst](docs/api/api_python_en/mindspore.ops.primitive.rst)
- [docs/api/api_python_en/mindspore.ops.rst](docs/api/api_python_en/mindspore.ops.rst)
- [mindspore/ccsrc/include/common/utils/utils.h](mindspore/ccsrc/include/common/utils/utils.h)
- [mindspore/ccsrc/plugin/device/ascend/kernel/aicpu/aicpu_ops/CMakeLists.txt](mindspore/ccsrc/plugin/device/ascend/kernel/aicpu/aicpu_ops/CMakeLists.txt)
- [mindspore/ccsrc/plugin/device/ascend/kernel/aicpu/aicpu_util.h](mindspore/ccsrc/plugin/device/ascend/kernel/aicpu/aicpu_util.h)
- [mindspore/core/abstract/ops/infer_functions.cc](mindspore/core/abstract/ops/infer_functions.cc)
- [mindspore/core/abstract/ops/infer_functions.h](mindspore/core/abstract/ops/infer_functions.h)
- [mindspore/core/abstract/ops/prim_arrays.cc](mindspore/core/abstract/ops/prim_arrays.cc)
- [mindspore/core/abstract/ops/prim_nn.cc](mindspore/core/abstract/ops/prim_nn.cc)
- [mindspore/core/abstract/ops/prim_others.cc](mindspore/core/abstract/ops/prim_others.cc)
- [mindspore/core/abstract/ops/primitive_infer_map.cc](mindspore/core/abstract/ops/primitive_infer_map.cc)
- [mindspore/core/ops/op_name.h](mindspore/core/ops/op_name.h)
- [mindspore/python/mindspore/_checkparam.py](mindspore/python/mindspore/_checkparam.py)
- [mindspore/python/mindspore/_extends/parse/standard_method.py](mindspore/python/mindspore/_extends/parse/standard_method.py)
- [mindspore/python/mindspore/common/tensor.py](mindspore/python/mindspore/common/tensor.py)
- [mindspore/python/mindspore/nn/layer/activation.py](mindspore/python/mindspore/nn/layer/activation.py)
- [mindspore/python/mindspore/nn/loss/__init__.py](mindspore/python/mindspore/nn/loss/__init__.py)
- [mindspore/python/mindspore/nn/loss/loss.py](mindspore/python/mindspore/nn/loss/loss.py)
- [mindspore/python/mindspore/ops/_grad_experimental/grad_math_ops.py](mindspore/python/mindspore/ops/_grad_experimental/grad_math_ops.py)
- [mindspore/python/mindspore/ops/_grad_experimental/grad_nn_ops.py](mindspore/python/mindspore/ops/_grad_experimental/grad_nn_ops.py)
- [mindspore/python/mindspore/ops/_op_impl/aicpu/__init__.py](mindspore/python/mindspore/ops/_op_impl/aicpu/__init__.py)
- [mindspore/python/mindspore/ops/function/__init__.py](mindspore/python/mindspore/ops/function/__init__.py)
- [mindspore/python/mindspore/ops/function/array_func.py](mindspore/python/mindspore/ops/function/array_func.py)
- [mindspore/python/mindspore/ops/function/math_func.py](mindspore/python/mindspore/ops/function/math_func.py)
- [mindspore/python/mindspore/ops/function/nn_func.py](mindspore/python/mindspore/ops/function/nn_func.py)
- [mindspore/python/mindspore/ops/functional.py](mindspore/python/mindspore/ops/functional.py)
- [mindspore/python/mindspore/ops/operations/__init__.py](mindspore/python/mindspore/ops/operations/__init__.py)
- [mindspore/python/mindspore/ops/operations/_grad_ops.py](mindspore/python/mindspore/ops/operations/_grad_ops.py)
- [mindspore/python/mindspore/ops/operations/array_ops.py](mindspore/python/mindspore/ops/operations/array_ops.py)
- [mindspore/python/mindspore/ops/operations/math_ops.py](mindspore/python/mindspore/ops/operations/math_ops.py)
- [mindspore/python/mindspore/ops/operations/nn_ops.py](mindspore/python/mindspore/ops/operations/nn_ops.py)
- [tests/st/nn/test_ctc_loss.py](tests/st/nn/test_ctc_loss.py)
- [tests/st/ops/ascend/test_tbe_ops/test_dropout.py](tests/st/ops/ascend/test_tbe_ops/test_dropout.py)
- [tests/st/ops/cpu/test_dot_op.py](tests/st/ops/cpu/test_dot_op.py)
- [tests/ut/python/nn/test_dynamic_lr.py](tests/ut/python/nn/test_dynamic_lr.py)
- [tests/ut/python/nn/test_loss.py](tests/ut/python/nn/test_loss.py)
- [tests/ut/python/nn/test_msssim.py](tests/ut/python/nn/test_msssim.py)
- [tests/ut/python/nn/test_nn_embedding.py](tests/ut/python/nn/test_nn_embedding.py)
- [tests/ut/python/nn/test_psnr.py](tests/ut/python/nn/test_psnr.py)
- [tests/ut/python/nn/test_ssim.py](tests/ut/python/nn/test_ssim.py)
- [tests/ut/python/ops/test_math_ops.py](tests/ut/python/ops/test_math_ops.py)
- [tests/ut/python/ops/test_nn_ops.py](tests/ut/python/ops/test_nn_ops.py)
- [tests/ut/python/ops/test_ops.py](tests/ut/python/ops/test_ops.py)
- [tests/ut/python/pynative_mode/ops/test_isinstance.py](tests/ut/python/pynative_mode/ops/test_isinstance.py)

</details>



Tensor Operations in MindSpore provide a comprehensive suite of functions for manipulating tensor data. This document explains the various operations available for tensors, their categories, and how to use them effectively. For information about the tensor data structure itself, see [Tensor System](#2).

## Overview

MindSpore offers a rich set of tensor operations across three main categories: mathematical operations, array operations, and neural network operations. These operations can be executed in either Graph mode (static compilation) or PyNative mode (dynamic execution).

```mermaid
graph TB
    subgraph "Tensor Operations"
        Math["Mathematical Operations"]
        Array["Array Operations"]
        NN["Neural Network Operations"]
    end
    
    subgraph "Mathematical Operations"
        BasicMath["Basic Arithmetic<br>(add, subtract, multiply, divide)"]
        Trig["Trigonometric<br>(sin, cos, tan)"]
        ExpLog["Exponential & Logarithmic<br>(exp, log)"]
        LinAlg["Linear Algebra<br>(matmul, det)"]
        StatOps["Statistical<br>(mean, std)"]
        BitOps["Bitwise<br>(and, or, xor)"]
        CompOps["Comparison<br>(equal, greater)"]
    end
    
    subgraph "Array Operations"
        Create["Creation<br>(ones, zeros, eye)"]
        Manipulate["Manipulation<br>(reshape, transpose)"]
        IndexSlice["Indexing & Slicing<br>(gather, slice)"]
        ConcatSplit["Concatenation & Splitting<br>(concat, split)"]
    end
    
    subgraph "Neural Network Operations"
        Activation["Activation Functions<br>(relu, sigmoid)"]
        ConvPool["Convolution & Pooling<br>(conv2d, max_pool2d)"]
        Norm["Normalization<br>(batch_norm, layer_norm)"]
        Loss["Loss Functions<br>(cross_entropy)"]
    end
    
    Math --> BasicMath
    Math --> Trig
    Math --> ExpLog
    Math --> LinAlg
    Math --> StatOps
    Math --> BitOps
    Math --> CompOps
    
    Array --> Create
    Array --> Manipulate
    Array --> IndexSlice
    Array --> ConcatSplit
    
    NN --> Activation
    NN --> ConvPool
    NN --> Norm
    NN --> Loss
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources:
- [mindspore/python/mindspore/ops/function/math_func.py:1-458]()
- [mindspore/python/mindspore/ops/function/array_func.py:1-146]()
- [mindspore/python/mindspore/ops/function/nn_func.py:1-132]()
- [mindspore/python/mindspore/ops/function/__init__.py:1-60]()

## Integration with MindSpore Architecture

Tensor operations are an integral part of the MindSpore framework, serving as the building blocks for performing computations on tensor data.

```mermaid
graph TB
    subgraph "MindSpore Frontend"
        PythonAPI["Python API"]
        Tensor["Tensor"]
        Cell["nn.Cell"]
        
        subgraph "Operations"
            MathOps["math_func.py<br>Mathematical Operations"]
            ArrayOps["array_func.py<br>Array Operations"]
            NNOps["nn_func.py<br>Neural Network Operations"]
        end
    end
    
    subgraph "Execution Modes"
        GraphMode["Graph Mode<br>(Static Compilation)"]
        PyNativeMode["PyNative Mode<br>(Dynamic Execution)"]
    end
    
    Tensor --> MathOps
    Tensor --> ArrayOps
    Tensor --> NNOps
    
    MathOps --> GraphMode
    ArrayOps --> GraphMode
    NNOps --> GraphMode
    
    MathOps --> PyNativeMode
    ArrayOps --> PyNativeMode
    NNOps --> PyNativeMode
    
    Cell --> MathOps
    Cell --> ArrayOps
    Cell --> NNOps
    
    PythonAPI --> Tensor
    PythonAPI --> Cell
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources:
- [mindspore/python/mindspore/ops/function/__init__.py:17-41]()
- [mindspore/python/mindspore/common/tensor.py:115-166]()

## Mathematical Operations

Mathematical operations allow you to perform arithmetic, trigonometric, exponential, logarithmic, and other mathematical computations on tensors.

### Basic Arithmetic Operations

These are the fundamental operations for performing element-wise arithmetic on tensors.

| Operation | Description | Example Usage |
|-----------|-------------|---------------|
| `add` | Adds two tensors element-wise | `ops.add(x, y)` |
| `subtract` | Subtracts one tensor from another element-wise | `ops.subtract(x, y, alpha=1)` |
| `multiply` | Multiplies two tensors element-wise | `ops.multiply(x, y)` |
| `div` | Divides the first tensor by the second element-wise | `ops.div(x, y, rounding_mode=None)` |
| `neg` | Computes the negative of a tensor element-wise | `ops.neg(x)` |
| `abs` | Computes the absolute value of a tensor element-wise | `ops.abs(x)` |
| `square` | Computes the square of a tensor element-wise | `ops.square(x)` |
| `sqrt` | Computes the square root of a tensor element-wise | `ops.sqrt(x)` |
| `pow` | Raises elements of a tensor to a power | `ops.pow(x, y)` |

Sources:
- [mindspore/python/mindspore/ops/function/math_func.py:662-695]()
- [mindspore/python/mindspore/ops/function/math_func.py:699-707]()
- [mindspore/python/mindspore/ops/function/math_func.py:709-785]()

### Trigonometric Functions

Trigonometric functions for tensors include operations like sine, cosine, and tangent.

| Operation | Description | Example Usage |
|-----------|-------------|---------------|
| `sin` | Computes sine of tensor elements | `ops.sin(x)` |
| `cos` | Computes cosine of tensor elements | `ops.cos(x)` |
| `tan` | Computes tangent of tensor elements | `ops.tan(x)` |
| `asin` | Computes inverse sine of tensor elements | `ops.asin(x)` |
| `acos` | Computes inverse cosine of tensor elements | `ops.acos(x)` |
| `atan` | Computes inverse tangent of tensor elements | `ops.atan(x)` |
| `sinh` | Computes hyperbolic sine of tensor elements | `ops.sinh(x)` |
| `cosh` | Computes hyperbolic cosine of tensor elements | `ops.cosh(x)` |
| `tanh` | Computes hyperbolic tangent of tensor elements | `ops.tanh(x)` |

Sources:
- [mindspore/python/mindspore/ops/function/math_func.py:42-45]()
- [mindspore/python/mindspore/ops/operations/math_ops.py:37-40]()

### Advanced Mathematical Functions

These operations include exponential, logarithmic, and other advanced mathematical functions.

| Operation | Description | Example Usage |
|-----------|-------------|---------------|
| `exp` | Computes exponential of tensor elements | `ops.exp(x)` |
| `expm1` | Computes exp(x)-1 element-wise | `ops.expm1(x)` |
| `log` | Computes natural logarithm of tensor elements | `ops.log(x)` |
| `log1p` | Computes log(1+x) element-wise | `ops.log1p(x)` |
| `erf` | Computes error function of tensor elements | `ops.erf(x)` |
| `erfc` | Computes complementary error function | `ops.erfc(x)` |
| `erfinv` | Computes inverse error function | `ops.erfinv(x)` |
| `logit` | Computes log(x/(1-x)) element-wise | `ops.logit(x)` |

Sources:
- [mindspore/python/mindspore/ops/function/math_func.py:118-133]()
- [mindspore/python/mindspore/ops/auto_generate.py:36-39]()

### Linear Algebra Operations

Operations for performing linear algebra computations on tensors.

| Operation | Description | Example Usage |
|-----------|-------------|---------------|
| `matmul` | Matrix multiplication | `ops.matmul(x, y)` |
| `batch_matmul` | Batch matrix multiplication | `ops.batch_matmul(x, y)` |
| `norm` | Computes vector norm along specified dimension | `ops.norm(x, ord=None, axis=None, keepdim=False)` |
| `det` | Computes determinant of a square matrix | `ops.det(x)` |
| `matrix_inverse` | Computes inverse of a matrix | `ops.matrix_inverse(x)` |
| `matrix_exp` | Computes matrix exponential | `ops.matrix_exp(x)` |
| `cholesky` | Computes Cholesky decomposition | `ops.cholesky(x)` |
| `qr` | Computes QR decomposition | `ops.qr(x, full_matrices=False)` |
| `svd` | Computes singular value decomposition | `ops.svd(x, full_matrices=False, compute_uv=True)` |

Sources:
- [mindspore/python/mindspore/ops/function/math_func.py:197-206]()
- [mindspore/python/mindspore/ops/operations/math_ops.py:153-157]()
- [mindspore/python/mindspore/ops/operations/math_ops.py:40-41]()

### Statistical Operations

Operations for computing statistical measures on tensors.

| Operation | Description | Example Usage |
|-----------|-------------|---------------|
| `mean` | Computes mean along specified dimensions | `ops.mean(x, axis=None, keep_dims=False)` |
| `std` | Computes standard deviation along specified dimensions | `ops.std(x, axis=None, keepdims=False)` |
| `var` | Computes variance along specified dimensions | `ops.var(x, axis=None, keepdims=False)` |
| `median` | Computes median along specified dimensions | `ops.median(x, axis=None, keepdims=False)` |
| `prod` | Computes product of elements along specified dimensions | `ops.prod(x, axis=None, keepdims=False)` |
| `sum` | Computes sum of elements along specified dimensions | `ops.sum(x, axis=None, keepdims=False)` |
| `max` | Computes maximum of elements along specified dimensions | `ops.max(x, axis=None, keepdims=False)` |
| `min` | Computes minimum of elements along specified dimensions | `ops.min(x, axis=None, keepdims=False)` |

Sources:
- [mindspore/python/mindspore/_extends/parse/standard_method.py:73-96]()
- [mindspore/python/mindspore/ops/function/math_func.py:33-39]()

## Array Operations

Array operations enable manipulation of tensor shape, creation of new tensors, and various indexing and slicing operations.

### Tensor Creation Operations

These operations allow you to create tensors with specific patterns or values.

| Operation | Description | Example Usage |
|-----------|-------------|---------------|
| `ones` | Creates a tensor filled with ones | `ops.ones(shape, dtype=mstype.float32)` |
| `zeros` | Creates a tensor filled with zeros | `ops.zeros(shape, dtype=mstype.float32)` |
| `eye` | Creates an identity matrix | `ops.eye(n, m=None, dtype=None)` |
| `arange` | Creates a tensor with values in a specified range | `ops.arange(start, end, step=1, dtype=None)` |
| `linspace` | Creates a tensor with evenly spaced values | `ops.linspace(start, end, num)` |
| `fill` | Creates a tensor filled with a scalar value | `ops.fill(type, shape, value)` |
| `full` | Creates a tensor with all elements set to a specified value | `ops.full(size, fill_value, dtype=None)` |
| `full_like` | Creates a tensor with the same shape as another tensor and filled with a value | `ops.full_like(input, fill_value, dtype=None)` |

Sources:
- [mindspore/python/mindspore/ops/function/array_func.py:357-410]()
- [mindspore/python/mindspore/ops/function/array_func.py:717-785]()
- [mindspore/python/mindspore/ops/function/array_func.py:208-340]()

### Tensor Manipulation Operations

Operations for reshaping, transposing, and otherwise manipulating the structure of tensors.

| Operation | Description | Example Usage |
|-----------|-------------|---------------|
| `reshape` | Reshapes a tensor to a new shape | `ops.reshape(input, shape)` |
| `transpose` | Permutes the dimensions of a tensor | `ops.transpose(input, perm)` |
| `squeeze` | Removes dimensions of size 1 from a tensor | `ops.squeeze(input, axis=None)` |
| `expand_dims` | Adds a dimension of size 1 to a tensor | `ops.expand_dims(input, axis)` |
| `flatten` | Flattens a tensor to 1D | `ops.flatten(input)` |
| `broadcast_to` | Broadcasts a tensor to a new shape | `ops.broadcast_to(input, shape)` |
| `permute` | Permutes the dimensions of a tensor | `ops.permute(input, dims)` |
| `swapaxes` | Interchanges two axes of a tensor | `ops.swapaxes(input, axis1, axis2)` |

Sources:
- [mindspore/python/mindspore/ops/function/array_func.py:522-547]()
- [mindspore/python/mindspore/ops/function/array_func.py:627-658]()
- [mindspore/python/mindspore/ops/function/math_func.py:627-660]()

### Indexing and Slicing Operations

Operations for selecting or modifying specific elements or sections of tensors.

| Operation | Description | Example Usage |
|-----------|-------------|---------------|
| `gather` | Gathers values along an axis | `ops.gather(params, indices, axis=0)` |
| `gather_nd` | Gathers slices from params according to indices | `ops.gather_nd(params, indices)` |
| `scatter_nd` | Scatters updates into a new tensor according to indices | `ops.scatter_nd(indices, updates, shape)` |
| `slice` | Extracts a slice from a tensor | `ops.slice(input, begin, size)` |
| `strided_slice` | Extracts a strided slice from a tensor | `ops.strided_slice(input, begin, end, strides)` |
| `masked_select` | Selects elements according to a mask | `ops.masked_select(input, mask)` |
| `where` | Selects elements from two tensors based on a condition | `ops.where(condition, x, y)` |
| `index_select` | Selects elements from a tensor along a dimension | `ops.index_select(input, dim, index)` |

Sources:
- [mindspore/python/mindspore/ops/function/array_func.py:86-94]()
- [mindspore/python/mindspore/ops/function/array_func.py:476-512]()
- [mindspore/python/mindspore/ops/function/array_func.py:87-95]()

### Concatenation and Splitting Operations

Operations for combining tensors or splitting them along specified dimensions.

| Operation | Description | Example Usage |
|-----------|-------------|---------------|
| `concat` | Concatenates tensors along a dimension | `ops.concat(tensors, axis=0)` |
| `split` | Splits a tensor into sub-tensors along a dimension | `ops.split(input, split_size_or_sections, axis=0)` |
| `stack` | Stacks tensors along a new dimension | `ops.stack(tensors, axis=0)` |
| `unstack` | Unstacks a tensor along a dimension to a list of tensors | `ops.unstack(input, axis=0)` |
| `chunk` | Splits a tensor into chunks along a dimension | `ops.chunk(input, chunks, axis=0)` |
| `hstack` | Stacks tensors horizontally (column-wise) | `ops.hstack(tensors)` |
| `vstack` | Stacks tensors vertically (row-wise) | `ops.vstack(tensors)` |
| `dstack` | Stacks tensors depth-wise (along third dimension) | `ops.dstack(tensors)` |

Sources:
- [mindspore/python/mindspore/ops/function/array_func.py:343-354]()
- [mindspore/python/mindspore/ops/function/array_func.py:65-72]()

## Neural Network Operations

Neural network operations provide functionality specific to building and training neural networks, including activation functions, convolution, pooling, and normalization.

### Activation Functions

Operations that apply non-linear activation functions to tensors.

| Operation | Description | Example Usage |
|-----------|-------------|---------------|
| `relu` | Applies Rectified Linear Unit activation | `ops.relu(input)` |
| `sigmoid` | Applies Sigmoid activation | `ops.sigmoid(input)` |
| `tanh` | Applies Hyperbolic Tangent activation | `ops.tanh(input)` |
| `softmax` | Applies Softmax activation | `ops.softmax(input, axis=-1)` |
| `elu` | Applies Exponential Linear Unit activation | `ops.elu(input, alpha=1.0)` |
| `silu` | Applies Sigmoid Linear Unit activation | `ops.silu(input)` |
| `gelu` | Applies Gaussian Error Linear Unit activation | `ops.gelu(input)` |
| `fast_gelu` | Applies Fast Gaussian Error Linear Unit activation | `ops.fast_gelu(input)` |
| `prelu` | Applies Parametric Rectified Linear Unit activation | `ops.prelu(input, weight)` |

Sources:
- [mindspore/python/mindspore/ops/function/nn_func.py:44-45]()
- [mindspore/python/mindspore/ops/auto_generate.py:44-45]()

### Convolution and Pooling Operations

Operations for applying convolution and pooling to tensors.

| Operation | Description | Example Usage |
|-----------|-------------|---------------|
| `conv2d` | Applies 2D convolution | `ops.conv2d(input, weight, stride=1, padding=0)` |
| `max_pool2d` | Applies 2D max pooling | `ops.max_pool2d(input, kernel_size, stride=None, padding=0)` |
| `avg_pool2d` | Applies 2D average pooling | `ops.avg_pool2d(input, kernel_size, stride=1, padding=0)` |
| `adaptive_avg_pool2d` | Applies 2D adaptive average pooling | `ops.adaptive_avg_pool2d(input, output_size)` |
| `adaptive_max_pool2d` | Applies 2D adaptive max pooling | `ops.adaptive_max_pool2d(input, output_size)` |
| `avg_pool1d` | Applies 1D average pooling | `ops.avg_pool1d(input, kernel_size, stride=1, padding=0)` |
| `max_pool1d` | Applies 1D max pooling | `ops.max_pool1d(input, kernel_size, stride=None, padding=0)` |
| `adaptive_avg_pool1d` | Applies 1D adaptive average pooling | `ops.adaptive_avg_pool1d(input, output_size)` |
| `adaptive_max_pool1d` | Applies 1D adaptive max pooling | `ops.adaptive_max_pool1d(input, output_size)` |

Sources:
- [mindspore/python/mindspore/ops/function/nn_func.py:109-196]()
- [mindspore/python/mindspore/ops/function/nn_func.py:201-273]()
- [mindspore/python/mindspore/ops/function/nn_func.py:434-516]()
- [mindspore/python/mindspore/ops/operations/nn_ops.py:108-246]()

### Normalization Operations

Operations for normalizing tensor values.

| Operation | Description | Example Usage |
|-----------|-------------|---------------|
| `batch_norm` | Applies batch normalization | `ops.batch_norm(input, running_mean, running_var, weight, bias)` |
| `layer_norm` | Applies layer normalization | `ops.layer_norm(input, normalized_shape, weight, bias)` |
| `group_norm` | Applies group normalization | `ops.group_norm(input, num_groups, weight, bias)` |
| `instance_norm` | Applies instance normalization | `ops.instance_norm(input, weight, bias)` |
| `local_response_norm` | Applies local response normalization | `ops.local_response_norm(input, size)` |
| `rms_norm` | Applies RMS normalization | `ops.rms_norm(input, normalized_shape, weight)` |

Sources:
- [mindspore/python/mindspore/ops/auto_generate.py:44-46]()
- [mindspore/python/mindspore/ops/function/nn_func.py:44-46]()

### Loss Functions

Operations for computing various loss functions used in training neural networks.

| Operation | Description | Example Usage |
|-----------|-------------|---------------|
| `binary_cross_entropy` | Computes binary cross-entropy loss | `ops.binary_cross_entropy(input, target)` |
| `cross_entropy` | Computes cross-entropy loss | `ops.cross_entropy(logits, labels)` |
| `mse_loss` | Computes mean squared error loss | `ops.mse_loss(input, target)` |
| `l1_loss` | Computes L1 loss (mean absolute error) | `ops.l1_loss(input, target)` |
| `nll_loss` | Computes negative log likelihood loss | `ops.nll_loss(input, target)` |
| `smooth_l1_loss` | Computes smooth L1 loss | `ops.smooth_l1_loss(input, target)` |
| `kl_div` | Computes Kullback-Leibler divergence loss | `ops.kl_div(input, target)` |
| `huber_loss` | Computes Huber loss | `ops.huber_loss(input, target, delta=1.0)` |

Sources:
- [mindspore/python/mindspore/ops/auto_generate.py:41]()
- [mindspore/python/mindspore/nn/loss/loss.py:1-20]()

## Execution Modes

Tensor operations in MindSpore can be executed in two different modes: Graph mode and PyNative mode.

### Graph Mode

In Graph mode, tensor operations are compiled into a static computational graph before execution, which offers better performance optimization.

Features:
- Static compilation for better optimization
- Higher performance for stable neural network structures
- Better utilization of hardware accelerators
- Reduced Python overhead
- Limited support for dynamic shapes and control flow

### PyNative Mode

In PyNative mode, tensor operations are executed eagerly, similar to dynamic graph frameworks like PyTorch, offering better flexibility and easier debugging.

Features:
- Dynamic execution for easier debugging
- Better support for dynamic shapes and control flow
- More intuitive Python programming experience
- Simpler debugging with regular Python tools
- Generally lower performance compared to Graph mode

The choice between these modes depends on your specific use case, with Graph mode preferred for training and inference of stable network architectures, and PyNative mode preferred for research and development with frequently changing network structures.

Sources:
- [mindspore/python/mindspore/ops/function/__init__.py:16-41]()
- [mindspore/python/mindspore/common/tensor.py:115-130]()

## Implementation Details

Tensor operations in MindSpore are implemented across several key modules:

1. **Function modules**: High-level wrappers for tensor operations
   - `math_func.py`: Mathematical operations
   - `array_func.py`: Array operations
   - `nn_func.py`: Neural network operations

2. **Operations modules**: Lower-level implementation of primitive operators
   - `math_ops.py`: Mathematical primitive operators
   - `array_ops.py`: Array primitive operators
   - `nn_ops.py`: Neural network primitive operators

3. **Auto-generated operators**: Generated from backend implementation
   - `auto_generate.py`: Auto-generated operator bindings

Most of the operations follow a similar pattern where the function modules provide a user-friendly API that wraps the primitive operators from the operations modules.

Sources:
- [mindspore/python/mindspore/ops/function/__init__.py:22-31]()
- [mindspore/python/mindspore/ops/operations/__init__.py:1-20]()

## Conclusion

MindSpore's tensor operations provide a comprehensive set of tools for manipulating tensor data in various ways, from basic arithmetic to complex neural network operations. Understanding these operations and their categories is essential for effectively using the MindSpore framework for deep learning tasks.

By choosing the appropriate execution mode (Graph or PyNative) and leveraging the right tensor operations, you can build efficient and powerful neural network models with MindSpore.

---

# Page: Neural Network Framework

# Neural Network Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/api_python/mindspore.common.initializer.rst](docs/api/api_python/mindspore.common.initializer.rst)
- [docs/api/api_python/mindspore.communication.rst](docs/api/api_python/mindspore.communication.rst)
- [docs/api/api_python/mindspore/mindspore.Parameter.rst](docs/api/api_python/mindspore/mindspore.Parameter.rst)
- [docs/api/api_python/mindspore/mindspore.async_ckpt_thread_status.rst](docs/api/api_python/mindspore/mindspore.async_ckpt_thread_status.rst)
- [docs/api/api_python/mindspore/mindspore.build_searched_strategy.rst](docs/api/api_python/mindspore/mindspore.build_searched_strategy.rst)
- [docs/api/api_python/mindspore/mindspore.export.rst](docs/api/api_python/mindspore/mindspore.export.rst)
- [docs/api/api_python/mindspore/mindspore.load.rst](docs/api/api_python/mindspore/mindspore.load.rst)
- [docs/api/api_python/mindspore/mindspore.load_checkpoint.rst](docs/api/api_python/mindspore/mindspore.load_checkpoint.rst)
- [docs/api/api_python/mindspore/mindspore.load_distributed_checkpoint.rst](docs/api/api_python/mindspore/mindspore.load_distributed_checkpoint.rst)
- [docs/api/api_python/mindspore/mindspore.load_param_into_net.rst](docs/api/api_python/mindspore/mindspore.load_param_into_net.rst)
- [docs/api/api_python/mindspore/mindspore.merge_sliced_parameter.rst](docs/api/api_python/mindspore/mindspore.merge_sliced_parameter.rst)
- [docs/api/api_python/mindspore/mindspore.obfuscate_model.rst](docs/api/api_python/mindspore/mindspore.obfuscate_model.rst)
- [docs/api/api_python/mindspore/mindspore.parse_print.rst](docs/api/api_python/mindspore/mindspore.parse_print.rst)
- [docs/api/api_python/mindspore/mindspore.save_checkpoint.rst](docs/api/api_python/mindspore/mindspore.save_checkpoint.rst)
- [docs/api/api_python/nn/mindspore.nn.Cell.rst](docs/api/api_python/nn/mindspore.nn.Cell.rst)
- [docs/api/api_python/nn/mindspore.nn.GetNextSingleOp.rst](docs/api/api_python/nn/mindspore.nn.GetNextSingleOp.rst)
- [docs/api/api_python/nn/mindspore.nn.GraphCell.rst](docs/api/api_python/nn/mindspore.nn.GraphCell.rst)
- [docs/api/api_python/nn/mindspore.nn.thor.rst](docs/api/api_python/nn/mindspore.nn.thor.rst)
- [docs/api/api_python/train/mindspore.train.BackupAndRestore.rst](docs/api/api_python/train/mindspore.train.BackupAndRestore.rst)
- [docs/api/api_python/train/mindspore.train.CheckpointConfig.rst](docs/api/api_python/train/mindspore.train.CheckpointConfig.rst)
- [docs/api/api_python/train/mindspore.train.ConvertModelUtils.rst](docs/api/api_python/train/mindspore.train.ConvertModelUtils.rst)
- [docs/api/api_python/train/mindspore.train.EarlyStopping.rst](docs/api/api_python/train/mindspore.train.EarlyStopping.rst)
- [docs/api/api_python/train/mindspore.train.LossMonitor.rst](docs/api/api_python/train/mindspore.train.LossMonitor.rst)
- [docs/api/api_python/train/mindspore.train.Model.rst](docs/api/api_python/train/mindspore.train.Model.rst)
- [docs/api/api_python/train/mindspore.train.ReduceLROnPlateau.rst](docs/api/api_python/train/mindspore.train.ReduceLROnPlateau.rst)
- [docs/api/api_python/train/mindspore.train.TimeMonitor.rst](docs/api/api_python/train/mindspore.train.TimeMonitor.rst)
- [docs/api/api_python_en/mindspore.communication.rst](docs/api/api_python_en/mindspore.communication.rst)
- [mindspore/ccsrc/include/common/utils/dynamic_obfuscation/dynamic_obfuscation.h](mindspore/ccsrc/include/common/utils/dynamic_obfuscation/dynamic_obfuscation.h)
- [mindspore/ccsrc/include/common/utils/dynamic_obfuscation/registry_opaque_predicate.h](mindspore/ccsrc/include/common/utils/dynamic_obfuscation/registry_opaque_predicate.h)
- [mindspore/ccsrc/plugin/device/cpu/kernel/opaque_predicate_kernel.cc](mindspore/ccsrc/plugin/device/cpu/kernel/opaque_predicate_kernel.cc)
- [mindspore/ccsrc/plugin/device/cpu/kernel/opaque_predicate_kernel.h](mindspore/ccsrc/plugin/device/cpu/kernel/opaque_predicate_kernel.h)
- [mindspore/ccsrc/pybind_api/ir/param_info_py.cc](mindspore/ccsrc/pybind_api/ir/param_info_py.cc)
- [mindspore/ccsrc/utils/dynamic_obfuscation/OWNERS](mindspore/ccsrc/utils/dynamic_obfuscation/OWNERS)
- [mindspore/ccsrc/utils/dynamic_obfuscation/dynamic_obfuscation.cc](mindspore/ccsrc/utils/dynamic_obfuscation/dynamic_obfuscation.cc)
- [mindspore/ccsrc/utils/dynamic_obfuscation/registry_opaque_predicate.cc](mindspore/ccsrc/utils/dynamic_obfuscation/registry_opaque_predicate.cc)
- [mindspore/core/ir/param_info.h](mindspore/core/ir/param_info.h)
- [mindspore/python/mindspore/common/api.py](mindspore/python/mindspore/common/api.py)
- [mindspore/python/mindspore/common/initializer.py](mindspore/python/mindspore/common/initializer.py)
- [mindspore/python/mindspore/common/parameter.py](mindspore/python/mindspore/common/parameter.py)
- [mindspore/python/mindspore/communication/__init__.py](mindspore/python/mindspore/communication/__init__.py)
- [mindspore/python/mindspore/communication/_comm_helper.py](mindspore/python/mindspore/communication/_comm_helper.py)
- [mindspore/python/mindspore/communication/management.py](mindspore/python/mindspore/communication/management.py)
- [mindspore/python/mindspore/nn/cell.py](mindspore/python/mindspore/nn/cell.py)
- [mindspore/python/mindspore/nn/optim/thor.py](mindspore/python/mindspore/nn/optim/thor.py)
- [mindspore/python/mindspore/ops/_register_for_op.py](mindspore/python/mindspore/ops/_register_for_op.py)
- [mindspore/python/mindspore/ops/operations/_opaque_predicate_registry.py](mindspore/python/mindspore/ops/operations/_opaque_predicate_registry.py)
- [mindspore/python/mindspore/train/callback/_checkpoint.py](mindspore/python/mindspore/train/callback/_checkpoint.py)
- [mindspore/python/mindspore/train/dataset_helper.py](mindspore/python/mindspore/train/dataset_helper.py)
- [mindspore/python/mindspore/train/model.py](mindspore/python/mindspore/train/model.py)
- [mindspore/python/mindspore/train/serialization.py](mindspore/python/mindspore/train/serialization.py)
- [mindspore/python/mindspore/train/train_thor/convert_utils.py](mindspore/python/mindspore/train/train_thor/convert_utils.py)
- [tests/st/export_and_load/test_ckpt.py](tests/st/export_and_load/test_ckpt.py)
- [tests/ut/python/mindir/ori_net.mindir](tests/ut/python/mindir/ori_net.mindir)
- [tests/ut/python/mindir/test_dynamic_obfuscation.py](tests/ut/python/mindir/test_dynamic_obfuscation.py)

</details>



The Neural Network Framework in MindSpore provides the foundation for building, training, and deploying neural networks. This document explains the core components of this framework, focusing on the `Cell` class architecture, parameter management, and how networks are built and executed in MindSpore.

For information about execution modes (Graph Mode vs PyNative Mode), see [Execution Framework](#4).

## Architecture Overview

The Neural Network Framework centers around the `Cell` class, which serves as the basic building block for constructing neural networks. Models and network layers inherit from this base class, creating a hierarchical structure of cells and parameters that make up deep learning models.

```mermaid
graph TD
    subgraph "MindSpore Neural Network Framework"
        Cell["nn.Cell (Base Class)"]
        Parameter["Parameter"]
        Tensor["Tensor"]
        
        subgraph "Common Cells"
            LayerNorm["nn.LayerNorm"]
            Conv2d["nn.Conv2d"]
            Dense["nn.Dense"]
            ReLU["nn.ReLU"]
            CustomCell["Custom Cells"]
        end
        
        subgraph "Training Components"
            Model["train.Model"]
            Optimizer["nn.Optimizer"]
            LossFunction["nn.LossFunction"]
            WithLossCell["nn.WithLossCell"]
            TrainOneStepCell["nn.TrainOneStepCell"]
        end
        
        Cell --> Parameter
        Cell --> Tensor
        
        LayerNorm --> Cell
        Conv2d --> Cell
        Dense --> Cell
        ReLU --> Cell
        CustomCell --> Cell
        
        Model --> Cell
        WithLossCell --> Cell
        TrainOneStepCell --> Cell
        
        Parameter --> Tensor
        
        Model --> Parameter
        Model --> LossFunction
        Model --> Optimizer
    end
```

Sources:
- [mindspore/python/mindspore/nn/cell.py:49-109](). The `Cell` class definition.
- [mindspore/python/mindspore/common/parameter.py:122-187](). The `Parameter` class definition.
- [mindspore/python/mindspore/train/model.py:258-347](). The `Model` class definition.

## The Cell Class

The `Cell` class is the foundation of neural networks in MindSpore. It manages a cell's parameters, child cells, and defines its computation behavior. All neural network layers and models inherit from `Cell`.

```mermaid
classDiagram
    class Cell {
        -OrderedDict _cells
        -OrderedDict _params
        -bool training
        -bool requires_grad
        +__init__(auto_prefix, flags)
        +construct(*args, **kwargs)
        +__call__(*args, **kwargs)
        +set_train(mode)
        +trainable_params()
        +get_parameters()
        +update_cell_prefix()
        +compile_and_run(*args, **kwargs)
    }
    
    class Parameter {
        -name
        -requires_grad
        -layerwise_parallel
        -init_data()
        -set_data()
    }
    
    class CustomCell {
        -Layer1 layer1
        -Layer2 layer2
        +construct(x)
    }
    
    Cell *-- Parameter : contains
    Cell *-- Cell : contains child cells
    CustomCell --|> Cell : inherits
```

### Key Properties of Cell

1. **Child Cells Management**: Cells can contain other cells as attributes, forming a hierarchical structure.
2. **Parameter Management**: Cells automatically track parameters assigned to them.
3. **Computation Definition**: The `construct` method defines the forward computation.
4. **Execution Control**: Supports both Graph Mode (static) and PyNative Mode (dynamic) execution.
5. **Training State**: Controls whether the cell is in training or inference mode.

Sources:
- [mindspore/python/mindspore/nn/cell.py:114-168](). Cell class initialization.
- [mindspore/python/mindspore/nn/cell.py:683-723](). The `__call__` method showing execution mode handling.
- [mindspore/python/mindspore/nn/cell.py:517-523](). The `set_train` method for toggling training mode.

### Cell Lifecycle

When a `Cell` is created and used, it goes through the following lifecycle:

```mermaid
sequenceDiagram
    participant User
    participant Cell as Cell Class
    participant Compiler as Graph Compiler
    participant Runtime as Runtime System
    
    User->>Cell: Create nn.Cell subclass
    User->>Cell: Define construct method
    User->>Cell: Add parameters/child cells
    
    User->>Cell: __call__(inputs)
    
    alt Graph Mode
        Cell->>Compiler: compile(inputs)
        Compiler->>Runtime: Generate execution graph
        Runtime->>Cell: Execute and return result
    else PyNative Mode
        Cell->>Cell: run_construct(inputs)
        Cell->>Runtime: Execute ops dynamically
        Runtime->>Cell: Return computation result
    end
    
    User->>Cell: set_train(True/False)
    User->>Cell: save/load parameters
```

Sources:
- [mindspore/python/mindspore/nn/cell.py:685-723](). The `__call__` method that initiates execution.
- [mindspore/python/mindspore/nn/cell.py:478-493](). The `_run_construct` method for executing the network.
- [mindspore/docs/api/api_python/nn/mindspore.nn.Cell.rst:517-532](). Documentation for `set_train` method.

## Parameter Management

Parameters are special tensors that represent trainable weights in a neural network. They are automatically registered to cells when assigned as attributes.

```mermaid
graph TD
    subgraph "Parameter Management"
        Cell["nn.Cell"]
        Params["_params OrderedDict"]
        ChildCells["_cells OrderedDict"]
        ParamTuple["ParameterTuple"]
        
        subgraph "Parameter Lifecycle"
            Create["Create Parameter"]
            Register["Register to Cell"]
            Access["Access during forward pass"]
            Update["Update during backprop"]
            Save["Save to checkpoint"]
            Load["Load from checkpoint"]
        end
        
        Cell --> Params
        Cell --> ChildCells
        Params --> ParamTuple
        
        Create --> Register
        Register --> Access
        Access --> Update
        Update --> Save
        Save --> Load
        Load --> Access
    end
```

### Key Aspects of Parameter Management

1. **Auto Registration**: When a `Parameter` is assigned to a cell attribute, it's automatically added to the cell's parameter list.
2. **Naming**: Parameters have unique names for identification in saved models.
3. **Initialization**: Parameters can be initialized with values or initializers.
4. **Gradient Tracking**: Controls whether parameters are updated during training.
5. **Data Access**: Parameters provide access to their data for forward computation.

Sources:
- [mindspore/python/mindspore/common/parameter.py:246-267](). Parameter `__init__` method.
- [mindspore/python/mindspore/nn/cell.py:764-767](). Parameter registration in Cell's `__setattr__`.
- [mindspore/python/mindspore/common/parameter.py:300-308](). Parameter initialization handling.

## Building Neural Networks

Custom neural networks are created by extending the `Cell` class and implementing the `construct` method. Components of a network are defined in the `__init__` method and connected in the `construct` method.

### Example Structure of a Custom Network

```mermaid
graph TD
    subgraph "Custom Network Implementation"
        MyNet["class MyNet(nn.Cell)"]
        Init["__init__\n- Define layers\n- Initialize parameters"]
        Construct["construct\n- Define forward pass\n- Connect layers"]
        
        Layers["Layers\n- nn.Conv2d\n- nn.BatchNorm2d\n- nn.Dense\n- etc."]
        Params["Parameters\n- weights\n- biases"]
        Activations["Activations\n- nn.ReLU\n- nn.Sigmoid\n- etc."]
        
        MyNet --> Init
        MyNet --> Construct
        
        Init --> Layers
        Init --> Params
        Init --> Activations
        
        Construct --> Layers
        Construct --> Params
        Construct --> Activations
    end
```

### Key Patterns in Network Building

1. **Layer Definition**: Layers are defined as class attributes in `__init__`.
2. **Forward Propagation**: The computation flow is defined in the `construct` method.
3. **Parameter Sharing**: Parameters can be shared across layers by reusing the same parameter instance.
4. **Custom Operations**: Operations from the `ops` module can be used for custom computation.
5. **Composite Cells**: Complex networks can be composed of multiple cell modules.

Sources:
- [mindspore/python/mindspore/nn/cell.py:83-96](). Example of a custom cell definition.
- [mindspore/docs/api/api_python/nn/mindspore.nn.Cell.rst:132-144](). Documentation for the `construct` method.

## Training and Inference

The `Model` class provides a high-level API for training and inference using neural networks. It wraps the network, loss function, and optimizer to streamline the training process.

```mermaid
graph TD
    subgraph "Training and Inference"
        Network["nn.Cell Network"]
        Loss["Loss Function"]
        Optim["Optimizer"]
        
        Model["train.Model"]
        
        Dataset["Dataset"]
        
        Train["model.train(epochs, dataset)"]
        Eval["model.eval(dataset)"]
        Predict["model.predict(inputs)"]
        
        Network --> Model
        Loss --> Model
        Optim --> Model
        
        Dataset --> Train
        Dataset --> Eval
        
        Model --> Train
        Model --> Eval
        Model --> Predict
    end
```

### Training Components

1. **Network**: The neural network model (`nn.Cell`).
2. **Loss Function**: Defines the optimization objective.
3. **Optimizer**: Updates model parameters based on gradients.
4. **Dataset**: Provides data for training and evaluation.
5. **Callbacks**: Monitor and control the training process.

Sources:
- [mindspore/python/mindspore/train/model.py:346-378](). The `Model` class initialization.
- [mindspore/python/mindspore/train/model.py:1078-1254](). The `train` method implementation.
- [mindspore/docs/api/api_python/train/mindspore.train.Model.rst:1-14](). Model class documentation.

## Integration with Other Systems

The Neural Network Framework integrates with other MindSpore systems to provide a complete deep learning platform.

```mermaid
flowchart TD
    subgraph "Neural Network Framework Integration"
        NNF["Neural Network Framework"]
        
        subgraph "Core Components"
            Cell["nn.Cell"]
            Parameter["Parameter"]
            Model["train.Model"]
        end
        
        subgraph "Connected Systems"
            Tensor["Tensor System"]
            Execution["Execution Framework"]
            Dataset["Dataset System"]
            Checkpoint["Checkpoint System"]
            Parallel["Parallel Execution"]
            Context["Context System"]
        end
        
        NNF --- Cell
        NNF --- Parameter
        NNF --- Model
        
        Cell --- Tensor
        Cell --- Execution
        Cell --- Context
        
        Model --- Dataset
        Model --- Checkpoint
        Model --- Parallel
        
        Parameter --- Tensor
        Parameter --- Checkpoint
    end
```

### Key Integration Points

1. **Tensor System**: Networks operate on tensors as inputs and outputs.
2. **Execution Framework**: Determines how networks are compiled and executed.
3. **Dataset System**: Provides data for training and evaluation.
4. **Checkpoint System**: Saves and loads model parameters.
5. **Parallel Execution**: Enables distributed training of neural networks.
6. **Context System**: Configures execution environment (device, mode, etc.).

Sources:
- [mindspore/python/mindspore/train/dataset_helper.py:213-261](). Integration with the dataset system.
- [mindspore/python/mindspore/train/serialization.py:436-496](). Checkpoint saving functionality.
- [mindspore/python/mindspore/communication/management.py:108-206](). Distributed communication initialization.

## Serialization and Checkpoints

The Neural Network Framework provides mechanisms for saving and loading model parameters, allowing trained models to be persisted and reused.

```mermaid
graph TD
    subgraph "Model Serialization"
        Net["nn.Cell Network"]
        Params["Parameters"]
        
        Save["save_checkpoint()"]
        Load["load_checkpoint()"]
        Export["export()"]
        
        CheckpointFile["Checkpoint File (.ckpt)"]
        MindIRFile["MindIR File (.mindir)"]
        ONNXFile["ONNX File (.onnx)"]
        
        Net --> Params
        Params --> Save
        Save --> CheckpointFile
        
        CheckpointFile --> Load
        Load --> Params
        
        Net --> Export
        Export --> MindIRFile
        Export --> ONNXFile
    end
```

### Serialization Features

1. **Checkpoints**: Save and load model parameters for resuming training.
2. **Model Export**: Convert models to portable formats (MINDIR, ONNX).
3. **Encryption**: Secure model parameters with encryption.
4. **Selective Loading**: Load specific parameters from checkpoints.
5. **Callback Integration**: Automatically save checkpoints during training.

Sources:
- [mindspore/python/mindspore/train/serialization.py:436-496](). The `save_checkpoint` function.
- [mindspore/docs/api/api_python/mindspore/mindspore.save_checkpoint.rst:1-14](). Save checkpoint documentation.
- [mindspore/python/mindspore/train/callback/_checkpoint.py:101-171](). Checkpoint configuration options.

## Advanced Features

The Neural Network Framework includes several advanced features for specialized network architectures and training scenarios.

### Mixed Precision Training

Supports automatic mixed precision training to improve performance while maintaining accuracy.

### Distributed Training

Enables training across multiple devices or machines through data and model parallelism.

### Model Security

Provides model obfuscation to protect intellectual property in deployed models.

### Graph Optimization

Applies automatic optimizations to improve execution efficiency in graph mode.

Sources:
- [mindspore/python/mindspore/train/model.py:403-409](). Mixed precision configuration.
- [mindspore/python/mindspore/nn/cell.py:574-642](). Sharding support for distributed training.
- [mindspore/ccsrc/utils/dynamic_obfuscation/dynamic_obfuscation.cc:36-98](). Model obfuscation implementation.

## Conclusion

MindSpore's Neural Network Framework provides a comprehensive foundation for building, training, and deploying deep learning models. The `Cell` class serves as the core building block, enabling hierarchical composition of networks and automatic parameter management. The framework supports flexible execution modes, distributed training, and integration with various systems to create a complete deep learning platform.

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/api_python/mindspore.common.initializer.rst](docs/api/api_python/mindspore.common.initializer.rst)
- [docs/api/api_python/mindspore.communication.rst](docs/api/api_python/mindspore.communication.rst)
- [docs/api/api_python/mindspore/mindspore.Parameter.rst](docs/api/api_python/mindspore/mindspore.Parameter.rst)
- [docs/api/api_python/mindspore/mindspore.async_ckpt_thread_status.rst](docs/api/api_python/mindspore/mindspore.async_ckpt_thread_status.rst)
- [docs/api/api_python/mindspore/mindspore.build_searched_strategy.rst](docs/api/api_python/mindspore/mindspore.build_searched_strategy.rst)
- [docs/api/api_python/mindspore/mindspore.export.rst](docs/api/api_python/mindspore/mindspore.export.rst)
- [docs/api/api_python/mindspore/mindspore.load.rst](docs/api/api_python/mindspore/mindspore.load.rst)
- [docs/api/api_python/mindspore/mindspore.load_checkpoint.rst](docs/api/api_python/mindspore/mindspore.load_checkpoint.rst)
- [docs/api/api_python/mindspore/mindspore.load_distributed_checkpoint.rst](docs/api/api_python/mindspore/mindspore.load_distributed_checkpoint.rst)
- [docs/api/api_python/mindspore/mindspore.load_param_into_net.rst](docs/api/api_python/mindspore/mindspore.load_param_into_net.rst)
- [docs/api/api_python/mindspore/mindspore.merge_sliced_parameter.rst](docs/api/api_python/mindspore/mindspore.merge_sliced_parameter.rst)
- [docs/api/api_python/mindspore/mindspore.obfuscate_model.rst](docs/api/api_python/mindspore/mindspore.obfuscate_model.rst)
- [docs/api/api_python/mindspore/mindspore.parse_print.rst](docs/api/api_python/mindspore/mindspore.parse_print.rst)
- [docs/api/api_python/mindspore/mindspore.save_checkpoint.rst](docs/api/api_python/mindspore/mindspore.save_checkpoint.rst)
- [docs/api/api_python/nn/mindspore.nn.Cell.rst](docs/api/api_python/nn/mindspore.nn.Cell.rst)
- [docs/api/api_python/nn/mindspore.nn.GetNextSingleOp.rst](docs/api/api_python/nn/mindspore.nn.GetNextSingleOp.rst)
- [docs/api/api_python/nn/mindspore.nn.GraphCell.rst](docs/api/api_python/nn/mindspore.nn.GraphCell.rst)
- [docs/api/api_python/nn/mindspore.nn.thor.rst](docs/api/api_python/nn/mindspore.nn.thor.rst)
- [docs/api/api_python/train/mindspore.train.BackupAndRestore.rst](docs/api/api_python/train/mindspore.train.BackupAndRestore.rst)
- [docs/api/api_python/train/mindspore.train.CheckpointConfig.rst](docs/api/api_python/train/mindspore.train.CheckpointConfig.rst)
- [docs/api/api_python/train/mindspore.train.ConvertModelUtils.rst](docs/api/api_python/train/mindspore.train.ConvertModelUtils.rst)
- [docs/api/api_python/train/mindspore.train.EarlyStopping.rst](docs/api/api_python/train/mindspore.train.EarlyStopping.rst)
- [docs/api/api_python/train/mindspore.train.LossMonitor.rst](docs/api/api_python/train/mindspore.train.LossMonitor.rst)
- [docs/api/api_python/train/mindspore.train.Model.rst](docs/api/api_python/train/mindspore.train.Model.rst)
- [docs/api/api_python/train/mindspore.train.ReduceLROnPlateau.rst](docs/api/api_python/train/mindspore.train.ReduceLROnPlateau.rst)
- [docs/api/api_python/train/mindspore.train.TimeMonitor.rst](docs/api/api_python/train/mindspore.train.TimeMonitor.rst)
- [docs/api/api_python_en/mindspore.communication.rst](docs/api/api_python_en/mindspore.communication.rst)
- [mindspore/ccsrc/include/common/utils/dynamic_obfuscation/dynamic_obfuscation.h](mindspore/ccsrc/include/common/utils/dynamic_obfuscation/dynamic_obfuscation.h)
- [mindspore/ccsrc/include/common/utils/dynamic_obfuscation/registry_opaque_predicate.h](mindspore/ccsrc/include/common/utils/dynamic_obfuscation/registry_opaque_predicate.h)
- [mindspore/ccsrc/plugin/device/cpu/kernel/opaque_predicate_kernel.cc](mindspore/ccsrc/plugin/device/cpu/kernel/opaque_predicate_kernel.cc)
- [mindspore/ccsrc/plugin/device/cpu/kernel/opaque_predicate_kernel.h](mindspore/ccsrc/plugin/device/cpu/kernel/opaque_predicate_kernel.h)
- [mindspore/ccsrc/pybind_api/ir/param_info_py.cc](mindspore/ccsrc/pybind_api/ir/param_info_py.cc)
- [mindspore/ccsrc/utils/dynamic_obfuscation/OWNERS](mindspore/ccsrc/utils/dynamic_obfuscation/OWNERS)
- [mindspore/ccsrc/utils/dynamic_obfuscation/dynamic_obfuscation.cc](mindspore/ccsrc/utils/dynamic_obfuscation/dynamic_obfuscation.cc)
- [mindspore/ccsrc/utils/dynamic_obfuscation/registry_opaque_predicate.cc](mindspore/ccsrc/utils/dynamic_obfuscation/registry_opaque_predicate.cc)
- [mindspore/core/ir/param_info.h](mindspore/core/ir/param_info.h)
- [mindspore/python/mindspore/common/api.py](mindspore/python/mindspore/common/api.py)
- [mindspore/python/mindspore/common/initializer.py](mindspore/python/mindspore/common/initializer.py)
- [mindspore/python/mindspore/common/parameter.py](mindspore/python/mindspore/common/parameter.py)
- [mindspore/python/mindspore/communication/__init__.py](mindspore/python/mindspore/communication/__init__.py)
- [mindspore/python/mindspore/communication/_comm_helper.py](mindspore/python/mindspore/communication/_comm_helper.py)
- [mindspore/python/mindspore/communication/management.py](mindspore/python/mindspore/communication/management.py)
- [mindspore/python/mindspore/nn/cell.py](mindspore/python/mindspore/nn/cell.py)
- [mindspore/python/mindspore/nn/optim/thor.py](mindspore/python/mindspore/nn/optim/thor.py)
- [mindspore/python/mindspore/ops/_register_for_op.py](mindspore/python/mindspore/ops/_register_for_op.py)
- [mindspore/python/mindspore/ops/operations/_opaque_predicate_registry.py](mindspore/python/mindspore/ops/operations/_opaque_predicate_registry.py)
- [mindspore/python/mindspore/train/callback/_checkpoint.py](mindspore/python/mindspore/train/callback/_checkpoint.py)
- [mindspore/python/mindspore/train/dataset_helper.py](mindspore/python/mindspore/train/dataset_helper.py)
- [mindspore/python/mindspore/train/model.py](mindspore/python/mindspore/train/model.py)
- [mindspore/python/mindspore/train/serialization.py](mindspore/python/mindspore/train/serialization.py)
- [mindspore/python/mindspore/train/train_thor/convert_utils.py](mindspore/python/mindspore/train/train_thor/convert_utils.py)
- [tests/st/export_and_load/test_ckpt.py](tests/st/export_and_load/test_ckpt.py)
- [tests/ut/python/mindir/ori_net.mindir](tests/ut/python/mindir/ori_net.mindir)
- [tests/ut/python/mindir/test_dynamic_obfuscation.py](tests/ut/python/mindir/test_dynamic_obfuscation.py)

</details>



The MindSpore training pipeline provides a standardized workflow for model training, from network definition to model evaluation. This document explains the architecture and components of the training pipeline, how they interact during the training process, and how to customize training behavior.

## Overview of the Training Pipeline

The training pipeline in MindSpore consists of several interconnected components that work together to facilitate efficient model training. At its core is the `Model` class, which serves as a high-level API for training neural networks.

```mermaid
flowchart TD
    subgraph "Model Definition"
        A["nn.Cell (Base Network)"] --> B["Loss Function"]
        B --> C["Optimizer"]
    end
    
    subgraph "Training Infrastructure"
        D["Model API"] --> E["Training Loop"]
        E --> F["Dataset Helper"]
        E --> G["Callbacks"]
        E --> H["Checkpointing"]
    end
    
    subgraph "Execution Modes"
        I["Graph Mode"] 
        J["PyNative Mode"]
    end
    
    subgraph "Training Features"
        K["Mixed Precision"]
        L["Distributed Training"]
        M["Parameter Management"]
    end
    
    A --> D
    B --> D
    C --> D
    I --> E
    J --> E
    E --> K
    E --> L
    E --> M
```

Sources:
- [mindspore/python/mindspore/train/model.py:346-375](). The `Model` class initialization.
- [mindspore/python/mindspore/train/model.py:972-1013](). The `train` method.
- [mindspore/python/mindspore/nn/cell.py:49-107](). The `Cell` class initialization.

## Key Components of the Training Pipeline

### 1. Model Definition

A neural network in MindSpore is defined by inheriting from the `nn.Cell` class, which serves as the basic building block. Every network must override the `construct` method to define the forward computation.

```mermaid
classDiagram
    class Cell {
        +__init__(auto_prefix, flags)
        +construct(*inputs, **kwargs)
        +trainable_params()
        +set_train(mode)
        +compile_and_run()
        +get_parameters()
    }
    
    class Network {
        +__init__()
        +construct(x)
    }
    
    class TrainOneStepCell {
        +__init__(network, optimizer, sens)
        +construct(inputs)
    }
    
    Cell <|-- Network
    Cell <|-- TrainOneStepCell
```

Sources:
- [mindspore/python/mindspore/nn/cell.py:49-107](). The `Cell` class definition.
- [mindspore/python/mindspore/nn/cell.py:132-145](). The `construct` method.
- [mindspore/python/mindspore/nn/cell.py:183-196](). Getting parameters from the cell.

### 2. Model Training with `Model` Class

The `Model` class encapsulates the training process by integrating the network, loss function, optimizer, and metrics, providing a high-level API for training and evaluation.

```mermaid
flowchart TD
    A["Model(network, loss_fn, optimizer)"] --> B["Model.train(epoch_size, dataset)"]
    B --> C["_train"]
    C --> D["_run_step"]
    D --> E["Forward Pass"]
    E --> F["Loss Calculation"]
    F --> G["Backward Pass"]
    G --> H["Parameter Update"]
    
    I["Callbacks"] --> C
    J["Dataset Helper"] --> C
    K["Checkpoint"] --> C
```

Sources:
- [mindspore/python/mindspore/train/model.py:346-375](). The `Model` class initialization.
- [mindspore/python/mindspore/train/model.py:972-1013](). The `train` method.
- [mindspore/python/mindspore/train/model.py:1052-1174](). The `_train` method implementation.

### 3. Dataset Processing

Datasets are processed and fed into the model using the `DatasetHelper` class, which handles the data pipeline and iteration.

```mermaid
flowchart LR
    A["Dataset Creation"] --> B["dataset.create_dataset()"]
    B --> C["DatasetHelper(dataset, sink_mode)"]
    C --> D["Model.train(epoch, dataset_helper)"]
    
    subgraph "Data Flow"
        E["GetNext Operator"] --> F["Network Input"]
        F --> G["Forward Computation"]
    end
    
    C --> E
```

Sources:
- [mindspore/python/mindspore/train/dataset_helper.py:86-119](). The `_DataWrapper` class.
- [mindspore/python/mindspore/train/dataset_helper.py:136-161](). The `_generate_network_with_dataset` function.
- [mindspore/python/mindspore/train/model.py:984-1013](). Dataset processing in the `train` method.

### 4. Parameter Management

Parameters in MindSpore are managed through the `Parameter` class, which is a subclass of `Tensor`. They represent the trainable weights of the network.

```mermaid
classDiagram
    class Parameter {
        +name: str
        +requires_grad: bool
        +data: Tensor
        +__init__(default_input, name, requires_grad)
        +init_data(layout, set_sliced)
        +set_data(data, slice_shape)
        +set_param_ps(init_in_server)
    }
    
    class Cell {
        +parameters_dict(recurse)
        +trainable_params()
        +get_parameters(expand)
    }
    
    Parameter --o Cell : contained in
```

Sources:
- [mindspore/python/mindspore/common/parameter.py:122-267](). The `Parameter` class definition.
- [mindspore/python/mindspore/nn/cell.py:186-197](). The `get_parameters` method in `Cell`.
- [mindspore/python/mindspore/common/initializer.py:32-67](). The `Initializer` class for parameter initialization.

### 5. Training Loop

The training loop is implemented in the `_train` method of the `Model` class, which handles dataset iteration, forward and backward passes, parameter updates, and callback invocations.

```mermaid
flowchart TD
    A["Model.train(epoch, dataset)"] --> B["_train method"]
    
    subgraph "Training Loop"
        B --> C["Initialize Context"]
        C --> D["epoch loop start"]
        D --> E["step loop start"]
        E --> F["callback.step_begin()"]
        F --> G["Forward and Backward Pass"]
        G --> H["callback.step_end()"]
        H --> I["step loop end"]
        I --> J["callback.epoch_end()"]
        J --> K["epoch loop end"]
    end
    
    L["Callbacks"] --> F
    L --> H
    L --> J
```

Sources:
- [mindspore/python/mindspore/train/model.py:1052-1174](). The `_train` method implementation.
- [mindspore/python/mindspore/train/model.py:972-1013](). The `train` method.
- [mindspore/python/mindspore/train/callback/_callback.py](). Callback mechanism.

### 6. Callbacks for Training Customization

Callbacks provide a flexible way to customize the training process by adding behaviors at specific points, such as before/after epochs or steps.

```mermaid
classDiagram
    class Callback {
        +begin(run_context)
        +epoch_begin(run_context)
        +step_begin(run_context)
        +step_end(run_context)
        +epoch_end(run_context)
        +end(run_context)
    }
    
    class ModelCheckpoint {
        +__init__(prefix, directory, config)
        +step_end(run_context)
        +end(run_context)
    }
    
    class TimeMonitor {
        +__init__(data_size)
        +epoch_begin(run_context)
        +step_end(run_context)
    }
    
    Callback <|-- ModelCheckpoint
    Callback <|-- TimeMonitor
```

Sources:
- [mindspore/python/mindspore/train/callback/_callback.py](). The `Callback` base class.
- [mindspore/python/mindspore/train/callback/_checkpoint.py:101-201](). The `CheckpointConfig` class.
- [mindspore/python/mindspore/train/model.py:972-1013](). Callback usage in the `train` method.

### 7. Checkpoint Saving and Loading

Checkpoints are used to save and load model states during training, allowing for resuming training and model persistence.

```mermaid
flowchart TD
    A["ModelCheckpoint(prefix, directory, config)"] --> B["Model.train(callbacks=ckpt_cb)"]
    B --> C["Training Loop"]
    C --> D["ModelCheckpoint.step_end()"]
    D --> E["save_checkpoint(network, filename)"]
    
    F["load_checkpoint(filename)"] --> G["load_param_into_net(network, param_dict)"]
```

Sources:
- [mindspore/python/mindspore/train/callback/_checkpoint.py:101-201](). The `CheckpointConfig` class.
- [mindspore/python/mindspore/train/callback/_checkpoint.py:691-873](). The `ModelCheckpoint` class.
- [mindspore/python/mindspore/train/serialization.py:438-496](). The `save_checkpoint` function.

### 8. Mixed Precision Training

MindSpore supports mixed precision training to improve performance and reduce memory usage. It can be configured through the `amp_level` parameter in the `Model` class.

```mermaid
flowchart LR
    A["Model(network, loss_fn, optimizer, amp_level='O1')"] --> B["amp.build_train_network"]
    B --> C["_build_train_network"]
    C --> D["Train with Mixed Precision"]
    
    subgraph "AMP Levels"
        E["O0: No Change"]
        F["O1: White List Operations to FP16"]
        G["O2: Network to FP16 (BatchNorm in FP32)"]
        H["O3: Full Network to FP16"]
    end
    
    D --> E
    D --> F
    D --> G
    D --> H
```

Sources:
- [mindspore/python/mindspore/train/model.py:346-375](). The `amp_level` parameter in `Model`.
- [mindspore/python/mindspore/train/model.py:463-468](). The `amp.build_train_network` call in `_build_train_network`.
- [mindspore/python/mindspore/train/model.py:290-313](). Documentation of `amp_level` parameter.

### 9. Distributed Training

MindSpore supports distributed training across multiple devices using the communication management APIs.

```mermaid
flowchart TD
    A["communication.init()"] --> B["get_rank()"]
    A --> C["get_group_size()"]
    
    D["Model(network)"] --> E["Model.train(dataset)"]
    E --> F["Distributed Training"]
    
    B --> F
    C --> F
    
    subgraph "Parallel Modes"
        G["DATA_PARALLEL"]
        H["MODEL_PARALLEL"]
        I["HYBRID_PARALLEL"]
    end
    
    F --> G
    F --> H
    F --> I
```

Sources:
- [mindspore/python/mindspore/communication/management.py:108-206](). The `init` function.
- [mindspore/python/mindspore/communication/management.py:300-356](). The `get_rank` and `get_group_size` functions.
- [mindspore/python/mindspore/nn/cell.py:574-642](). The `shard` method for distributed execution.

## Training Pipeline Execution Flow

The following diagram illustrates the complete flow of the training pipeline, from model definition to training completion:

```mermaid
sequenceDiagram
    participant User
    participant Model
    participant Cell
    participant DatasetHelper
    participant CallbackManager
    participant Optimizer
    
    User->>Cell: Define Network (inherit from Cell)
    User->>Model: Create Model(network, loss_fn, optimizer)
    User->>Model: train(epoch_size, dataset, callbacks)
    
    Model->>DatasetHelper: Create DatasetHelper
    Model->>CallbackManager: Create CallbackManager
    
    loop For each epoch
        CallbackManager->>CallbackManager: callbacks.epoch_begin()
        
        loop For each step
            CallbackManager->>CallbackManager: callbacks.step_begin()
            Model->>Cell: Forward pass
            Cell->>Model: Return outputs
            Model->>Cell: Compute loss
            Model->>Optimizer: Update parameters
            CallbackManager->>CallbackManager: callbacks.step_end()
        end
        
        CallbackManager->>CallbackManager: callbacks.epoch_end()
    end
    
    CallbackManager->>CallbackManager: callbacks.end()
    Model->>User: Return training result
```

Sources:
- [mindspore/python/mindspore/train/model.py:972-1013](). The `train` method.
- [mindspore/python/mindspore/train/model.py:1052-1174](). The `_train` method implementation.
- [mindspore/python/mindspore/train/callback/_callback.py](). Callback mechanism.

## Practical Example of a Training Pipeline

Here's an example of how to build and use a complete training pipeline in MindSpore:

1. Define your network by inheriting from `nn.Cell`
2. Create loss function, optimizer, and metrics
3. Create a `Model` instance
4. Configure checkpointing
5. Train the model with a dataset

```python
# Define the network inheriting from nn.Cell
class MyNetwork(nn.Cell):
    def __init__(self):
        super(MyNetwork, self).__init__()
        self.conv1 = nn.Conv2d(1, 32, 3, 1)
        self.conv2 = nn.Conv2d(32, 64, 3, 1)
        self.fc1 = nn.Dense(9216, 128)
        self.fc2 = nn.Dense(128, 10)
        self.relu = nn.ReLU()
        self.max_pool2d = nn.MaxPool2d(kernel_size=2)
        self.flatten = nn.Flatten()

    def construct(self, x):
        x = self.relu(self.conv1(x))
        x = self.max_pool2d(x)
        x = self.relu(self.conv2(x))
        x = self.max_pool2d(x)
        x = self.flatten(x)
        x = self.relu(self.fc1(x))
        x = self.fc2(x)
        return x

# Create model components
network = MyNetwork()
loss_fn = nn.SoftmaxCrossEntropyWithLogits(sparse=True, reduction='mean')
optimizer = nn.Momentum(network.trainable_params(), learning_rate=0.01, momentum=0.9)
metrics = {'accuracy'}

# Create Model instance
model = Model(network, loss_fn=loss_fn, optimizer=optimizer, metrics=metrics, amp_level="O2")

# Configure checkpointing
config = CheckpointConfig(save_checkpoint_steps=100, keep_checkpoint_max=10)
ckpt_cb = ModelCheckpoint(prefix="checkpoint", directory="./checkpoint", config=config)
time_cb = TimeMonitor()

# Train the model
dataset = create_dataset()  # Your dataset creation function
model.train(epoch=10, train_dataset=dataset, callbacks=[ckpt_cb, time_cb])
```

Sources:
- [mindspore/python/mindspore/train/model.py:346-375](). The `Model` class initialization.
- [mindspore/python/mindspore/train/model.py:972-1013](). The `train` method.
- [mindspore/python/mindspore/train/callback/_checkpoint.py:101-201](). The `CheckpointConfig` class.

## Summary

The MindSpore training pipeline provides a flexible and efficient framework for model training. It integrates multiple components including network definition, parameter management, dataset processing, optimization, checkpointing, and evaluation. The pipeline supports both Graph and PyNative execution modes, mixed precision training, and distributed training across multiple devices.

By understanding and utilizing the training pipeline effectively, users can implement complex deep learning models with optimal performance and flexibility.

---

# Page: Execution Framework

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

# Page: PyNative Mode

# PyNative Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mindspore/ccsrc/frontend/optimizer/ad/adjoint.cc](mindspore/ccsrc/frontend/optimizer/ad/adjoint.cc)
- [mindspore/ccsrc/frontend/optimizer/ad/adjoint.h](mindspore/ccsrc/frontend/optimizer/ad/adjoint.h)
- [mindspore/ccsrc/frontend/optimizer/ad/prim_bprop_optimizer.cc](mindspore/ccsrc/frontend/optimizer/ad/prim_bprop_optimizer.cc)
- [mindspore/ccsrc/frontend/optimizer/ad/prim_bprop_optimizer.h](mindspore/ccsrc/frontend/optimizer/ad/prim_bprop_optimizer.h)
- [mindspore/ccsrc/frontend/optimizer/irpass/pynative_no_grad_eliminate.h](mindspore/ccsrc/frontend/optimizer/irpass/pynative_no_grad_eliminate.h)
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

</details>



PyNative Mode is the dynamic execution mode in MindSpore that enables eager execution and provides better debugging capabilities. Unlike Graph Mode (static graph compilation), PyNative Mode executes operations one by one as they are encountered, making it more intuitive for Python users and easier to debug.

## Overview

PyNative Mode provides several key capabilities:

- **Immediate Execution**: Operations are executed immediately when encountered
- **Easy Debugging**: Values can be inspected at any point in the code
- **Dynamic Control Flow**: Native Python control flow (if/else, loops) works as expected
- **Flexibility**: Network structures can be changed during runtime
- **Gradient Computation**: Automatic differentiation is supported through a dynamic computation system

For static graph compilation that optimizes performance, see [Graph Mode](#4.2).

Sources: [mindspore/ccsrc/pipeline/pynative/pynative_execute.h:17-99](), [mindspore/ccsrc/pipeline/pynative/base.h:17-226]()

## Architecture

PyNative Mode is built around three core components that work together to enable dynamic execution and automatic differentiation:

```mermaid
graph TD
    subgraph "PyNative Execution System"
        A["PyNativeExecutor"] --> B["ForwardExecutor"]
        A --> C["GradExecutor"]
        B <--> C
        
        B --> D["InferOperation"]
        B --> E["CastOperation"]
        B --> F["ViewOperation"]
        
        C --> G["TopCellInfo"]
        C --> H["AutoGrad"]
        C --> I["BpropTask"]
        
        J["Runtime System"]
        B --> J
        C --> J
    end
    
    A --> K["Python User Code"]
    J --> L["Device Execution"]
    
    classDef normal fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class A,B,C,D,E,F,G,H,I,J,K,L normal;
```

### PyNativeExecutor

The `PyNativeExecutor` is the main entry point for PyNative mode execution. It manages both forward computation and gradient calculation by coordinating between `ForwardExecutor` and `GradExecutor`. It exposes a set of interfaces to Python, including:

- `RunOpStub`: Creates stub tensors and dispatches asynchronous tasks
- `NewGraph`/`EndGraph`: Manages cell execution boundaries
- `RunGrad`: Computes gradients for networks
- `CheckAlreadyRun`: Checks if a graph has already been executed

The executor maintains state about gradient flags and provides synchronization mechanisms to ensure proper execution order.

Sources: [mindspore/ccsrc/pipeline/pynative/pynative_execute.cc:16-379](), [mindspore/ccsrc/pipeline/pynative/pynative_execute.h:17-99]()

### ForwardExecutor

The `ForwardExecutor` handles the forward computation path in PyNative mode:

- Parses Python inputs and prepares for execution
- Infers shapes and types of operation outputs
- Handles type casting and implicit type conversion
- Executes operations on the backend device
- Manages asynchronous execution of operations
- Provides special handling for view operations

```mermaid
graph TD
    subgraph "ForwardExecutor Flow"
        A["GenerateOpRunInfo"] --> B["SetCastForInputs"]
        B --> C["InferOutputAbstract"]
        C --> D["PrepareOpInputs"]
        D --> E["RunOpBackend"]
        E --> F["UpdateStubTensor"]
    end
    
    subgraph "Runtime"
        G["OpExecutor"] 
        H["Device Context"]
    end
    
    E --> G
    G --> H
    
    classDef normal fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class A,B,C,D,E,F,G,H normal;
```

Sources: [mindspore/ccsrc/pipeline/pynative/forward/forward.cc:16-571](), [mindspore/ccsrc/pipeline/pynative/forward/forward.h:16-170]()

### GradExecutor

The `GradExecutor` handles automatic differentiation in PyNative mode:

- Creates and manages "top cells" that track execution boundaries
- Records forward graph information for gradient computation
- Builds backward graphs for gradient calculation 
- Manages gradient propagation during backpropagation
- Supports high-order derivatives

It utilizes two key approaches for gradient computation:
- `FuncGrad`: Function-based gradient calculation
- `IrGrad`: IR-based gradient calculation with more optimizations

Sources: [mindspore/ccsrc/pipeline/pynative/grad/grad.cc:16-150](), [mindspore/ccsrc/pipeline/pynative/grad/grad.h:16-287]()

## Execution Flow

PyNative mode execution follows this general flow:

```mermaid
sequenceDiagram
    participant User as "Python Code"
    participant Exec as "PyNativeExecutor"
    participant Forward as "ForwardExecutor"
    participant Infer as "InferOperation"
    participant Runtime as "Runtime System"
    participant Grad as "GradExecutor"

    User->>Exec: Call operation
    Exec->>Forward: RunOpStub()
    Forward->>Infer: InferOutputAbstract()
    Infer-->>Forward: Return abstract
    Forward->>Runtime: Execute operation
    Runtime-->>Forward: Return result
    Forward-->>Exec: Return stub tensor
    
    Note over User,Exec: Later when value is needed
    User->>Exec: Access tensor value
    Exec->>Runtime: Sync and get value
    Runtime-->>User: Actual tensor value
    
    Note over User,Grad: When gradients are needed
    User->>Exec: RunGrad()
    Exec->>Grad: Compute gradients
    Grad->>Runtime: Execute backward ops
    Runtime-->>Grad: Return gradients
    Grad-->>User: Return gradient tensors
```

### Operation Execution

1. When an operation is encountered in PyNative mode:
   - `PyNativeExecutor.RunOpStub()` is called
   - Inputs are parsed and prepared
   - Output shapes and types are inferred
   - A stub tensor is created and returned while computation happens asynchronously

2. The actual operation execution involves:
   - Converting any Python objects to MindSpore values
   - Performing type casting if needed (implicit or mixed precision)
   - Inferring output types and shapes
   - Creating device addresses for tensors
   - Executing the operation on the device
   - Updating the stub tensor with the result

Sources: [mindspore/ccsrc/pipeline/pynative/pynative_execute.cc:96-123](), [mindspore/ccsrc/pipeline/pynative/forward/forward.cc:521-570]()

### Asynchronous Execution

PyNative mode supports asynchronous execution to improve performance:

1. When an operation is executed, it returns a stub tensor immediately
2. The actual computation is dispatched to an asynchronous task queue
3. When the value is needed, the stub tensor waits for the computation to complete
4. Multiple operations can be in flight at the same time

This enables a balance between eager execution semantics and performance.

Sources: [mindspore/ccsrc/pipeline/pynative/pynative_execute.cc:124-152](), [mindspore/ccsrc/pipeline/pynative/forward/forward.cc:333-339]()

## Dynamic Features

### Dynamic Shape Support

PyNative mode supports dynamic shapes, where tensor dimensions can change during execution:

- Shape inference is performed for each operation
- Tensors can have different shapes in different executions
- Special handling for view operations that share memory with input tensors

Sources: [mindspore/ccsrc/pipeline/pynative/forward/forward.cc:408-453](), [mindspore/ccsrc/pipeline/pynative/forward/do_infer.cc:250-257]()

### Type Casting

PyNative mode supports automatic type casting to ensure compatible types:

1. **Mixed Precision Casting**: Automatically converts tensor types based on mixed precision settings
2. **Implicit Type Conversion**: Handles type conversion between different input types
3. **View Operations**: Special handling for operations that create views of existing tensors

Sources: [mindspore/ccsrc/pipeline/pynative/forward/do_cast.cc:16-135](), [mindspore/ccsrc/pipeline/pynative/forward/do_pyboost_cast.cc:16-100]()

## Automatic Differentiation

PyNative mode supports automatic differentiation for gradient computation through its `GradExecutor` component:

```mermaid
graph TD
    subgraph "Gradient Computation Flow"
        A["NewGraph - Start Recording"] --> B["Run Forward Ops"]
        B --> C["EndGraph - Finish Recording"]
        C --> D["RunGrad - Compute Gradients"]
        D --> E["Return Gradients"]
    end
    
    subgraph "TopCellInfo"
        F["Graph Info"]
        G["Auto Grad Cell"]
        H["Meta Gradient Info"]
    end
    
    B --> F
    D --> G
    G --> H
    
    classDef normal fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class A,B,C,D,E,F,G,H normal;
```

### Gradient Computation Process

1. **Graph Recording**:
   - `NewGraph` is called when entering a cell (network)
   - Forward operations are recorded for later gradient computation
   - `EndGraph` is called when exiting the cell

2. **TopCell Management**:
   - Each gradient computation context is managed by a `TopCellInfo`
   - It tracks operations, inputs, and outputs for building gradient graphs
   - Supports nested cells and high-order derivatives

3. **Backward Graph Building**:
   - Gradients are computed based on the recorded forward graph
   - Supports both function-based and IR-based gradient computation
   - Special handling for custom gradient functions via `bprop`

4. **Gradient Propagation**:
   - Gradients are propagated backward through the computation graph
   - Memory optimization to free tensors that are no longer needed
   - Support for advanced features like gradient accumulation

Sources: [mindspore/ccsrc/pipeline/pynative/grad/grad.cc:212-233](), [mindspore/ccsrc/pipeline/pynative/grad/grad.cc:644-665](), [mindspore/ccsrc/pipeline/pynative/grad/grad.cc:268-273]()

### Memory Optimization

PyNative mode includes several memory optimizations to improve performance:

1. **Device Memory Management**:
   - Clears device memory for tensors that are no longer needed
   - Special handling for parameters and output tensors

2. **Gradient Memory Optimization**:
   - Frees forward tensors after they're not needed for backpropagation
   - Special handling for operations with known gradient patterns

3. **View Operations**:
   - Memory-efficient handling of view operations that share memory with input tensors

Sources: [mindspore/ccsrc/pipeline/pynative/grad/top_cell.cc:45-89](), [mindspore/ccsrc/pipeline/pynative/grad/grad.cc:351-373]()

## Comparison with Graph Mode

| Feature | PyNative Mode | Graph Mode |
|---------|--------------|------------|
| **Execution Flow** | Dynamic, operation-by-operation | Static, compiled graph |
| **Debugging** | Easy, values available at any point | Harder, values only available after execution |
| **Performance** | Lower due to Python overhead | Higher due to optimization |
| **Flexibility** | High, supports dynamic control flow | Limited by static compilation |
| **Memory Usage** | Generally higher | Generally lower |
| **Use Case** | Development, debugging, research | Production, deployment |
| **Gradient Computation** | Dynamic, operation-by-operation | Static, optimized |
| **Control Flow** | Native Python control flow | Control flow primitives |

PyNative Mode provides a more intuitive development experience, especially for those familiar with eager execution frameworks like PyTorch, while Graph Mode provides better performance for production deployment.

Sources: [mindspore/ccsrc/pipeline/pynative/pynative_execute.h:17-99](), [mindspore/ccsrc/pipeline/pynative/pynative_utils.h:17-258]()

## Implementation Details

### Stub Tensors

PyNative mode uses stub tensors to enable asynchronous execution:

1. When an operation is executed, it returns a stub tensor immediately
2. The stub tensor holds a reference to a future result
3. When the value is needed, the stub tensor waits for the actual computation to complete
4. This allows for both eager semantics and asynchronous performance

Sources: [mindspore/ccsrc/pipeline/pynative/pynative_execute.cc:96-123](), [mindspore/ccsrc/pipeline/pynative/pynative_utils.cc:560-572]()

### Runtime Integration

PyNative mode integrates with the MindSpore runtime system:

1. Operations are compiled to device-specific kernels
2. Memory is allocated on the device for inputs and outputs
3. Kernels are executed on the device (CPU, GPU, Ascend)
4. Results are transferred back when needed

The runtime integration allows PyNative mode to execute operations efficiently on different hardware backends.

Sources: [mindspore/ccsrc/pipeline/pynative/forward/forward.cc:119-127](), [mindspore/ccsrc/pipeline/pynative/pynative_execute.cc:169-200]()

## Best Practices

### When to Use PyNative Mode

- During model development and debugging
- When you need to inspect intermediate values
- When working with dynamic networks whose structure changes during execution
- When using complex Python control flow

### Performance Optimization

1. **Minimize Python Overhead**:
   - Use vectorized operations where possible
   - Avoid frequent small operations

2. **Leverage Asynchronous Execution**:
   - Allow operations to execute in parallel
   - Use `Sync()` only when necessary

3. **Memory Management**:
   - Clear variables that are no longer needed
   - Use memory optimizations in gradient computation

4. **Consider Graph Mode**:
   - For stable networks, consider switching to Graph Mode for better performance

Sources: [mindspore/ccsrc/pipeline/pynative/pynative_execute.cc:180-199](), [mindspore/ccsrc/pipeline/pynative/forward/forward.cc:251-254]()

---

# Page: Graph Mode

# Graph Mode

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
- [mindspore/ccsrc/frontend/optimizer/ad/dfunctor.cc](mindspore/ccsrc/frontend/optimizer/ad/dfunctor.cc)
- [mindspore/ccsrc/frontend/optimizer/ad/dfunctor.h](mindspore/ccsrc/frontend/optimizer/ad/dfunctor.h)
- [mindspore/ccsrc/frontend/optimizer/ad/grad.cc](mindspore/ccsrc/frontend/optimizer/ad/grad.cc)
- [mindspore/ccsrc/frontend/optimizer/ad/grad.h](mindspore/ccsrc/frontend/optimizer/ad/grad.h)
- [mindspore/ccsrc/frontend/optimizer/ad/kprim.cc](mindspore/ccsrc/frontend/optimizer/ad/kprim.cc)
- [mindspore/ccsrc/frontend/optimizer/irpass/add_forward_monad_depend.h](mindspore/ccsrc/frontend/optimizer/irpass/add_forward_monad_depend.h)
- [mindspore/ccsrc/frontend/optimizer/irpass/grad_partial_transform.h](mindspore/ccsrc/frontend/optimizer/irpass/grad_partial_transform.h)
- [mindspore/ccsrc/frontend/optimizer/irpass/inline.h](mindspore/ccsrc/frontend/optimizer/irpass/inline.h)
- [mindspore/ccsrc/frontend/optimizer/irpass/j_node_and_user_rematch.h](mindspore/ccsrc/frontend/optimizer/irpass/j_node_and_user_rematch.h)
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



Graph Mode is the static execution mode in MindSpore that compiles neural network models into optimized computational graphs before execution. This mode provides significant performance benefits through comprehensive graph-level optimizations, but has some limitations in terms of flexibility compared to PyNative Mode (for dynamic execution information, see [PyNative Mode](#4.1)).

## Overview of Graph Mode

Graph Mode represents one of MindSpore's two fundamental execution paradigms. When a neural network is defined and executed in Graph Mode, MindSpore first builds a complete computational graph of the entire model, optimizes it, then executes the optimized graph. This approach enables advanced optimizations such as operator fusion, automatic differentiation, memory reuse, and parallel execution strategies.

```mermaid
graph TB
    subgraph "Execution Modes in MindSpore"
        GM["Graph Mode (GRAPH_MODE=0)"]
        PM["PyNative Mode (PYNATIVE_MODE=1)"]
    end
    
    subgraph "Graph Mode Execution Flow"
        PythonCode["Python Model Definition"]
        Parse["Parse & Convert to ANF IR"]
        Analyze["Static Analysis"]
        Optimize["Graph Optimization"]
        Compile["Device-specific Compilation"]
        Execute["Optimized Graph Execution"]
        
        PythonCode --> Parse
        Parse --> Analyze
        Analyze --> Optimize
        Optimize --> Compile
        Compile --> Execute
    end
    
    subgraph "PyNative Mode Execution Flow"
        PyCode["Python Model Definition"]
        PyOp["Convert to Primitive Operations"]
        PyInfer["Per-Operator Shape/Type Inference"]
        PyExec["Execute Individual Operators"]
        
        PyCode --> PyOp
        PyOp --> PyInfer
        PyInfer --> PyExec
    end
    
    GM --> PythonCode
    PM --> PyCode
```

Sources:
- [mindspore/python/mindspore/context.py:43-46]()
- [mindspore/ccsrc/pipeline/jit/ps/pipeline.cc:127-148]()
- [mindspore/ccsrc/plugin/device/ascend/hal/hardware/ge_device_context.cc:136-162]()

## Enabling Graph Mode

Graph Mode can be enabled using the `context` API before model creation and execution. By default, MindSpore uses PyNative Mode, so Graph Mode must be explicitly enabled.

### Basic Configuration

```python
import mindspore as ms
from mindspore import context

# Enable Graph Mode
context.set_context(mode=context.GRAPH_MODE)

# Optional: Set target device
context.set_context(device_target="Ascend")  # or "GPU" or "CPU"
```

### Advanced Configuration Options

Graph Mode's behavior can be further customized through additional context parameters:

| Parameter | Description | Values |
|-----------|-------------|--------|
| `memory_optimize_level` | Memory optimization level | `"O0"` (disabled), `"O1"` (enabled) |
| `save_graphs` | Save intermediate compilation graphs | `0` (disabled), `1`, `2`, `True` (detailed) |
| `save_graphs_path` | Directory to save intermediate graphs | path string |
| `jit_level` | JIT compilation optimization level | `"O0"`, `"O1"`, `"O2"` |

Sources:
- [mindspore/python/mindspore/context.py:60-94]()
- [mindspore/python/mindspore/context.py:143-157]()
- [mindspore/core/utils/ms_context.h:60-79]()
- [docs/api/api_python/mindspore/mindspore.set_context.rst:94-144]()

## Graph Mode Architecture and Components

Graph Mode in MindSpore is implemented through a multi-stage pipeline that transforms Python code into an optimized computational graph and then efficiently executes it on the target hardware.

```mermaid
graph TB
    subgraph "Frontend (User Code Interface)"
        Cell["nn.Cell Class"]
        Construct["construct() Method"]
        Context["MsContext (mode=GRAPH_MODE)"]
    end
    
    subgraph "Intermediate Representation"
        Parser["Python Parser"]
        ANF["ANF Graph IR"]
        Abstract["Abstract Interpretation"]
        ProgramSpecialize["Program Specialization"]
    end
    
    subgraph "Optimization"
        GraphOpt["Graph Optimization"]
        GraphCompile["Graph Compilation"]
        BackendOpt["Backend-specific Optimization"]
    end
    
    subgraph "Runtime"
        GraphScheduler["Graph Scheduler"]
        KernelRuntime["Kernel Runtime"]
        DeviceExecution["Device Execution"]
        MemoryManager["Memory Manager"]
    end
    
    Cell --> Construct
    Construct --> Parser
    Context --> Parser
    
    Parser --> ANF
    ANF --> Abstract
    Abstract --> ProgramSpecialize
    
    ProgramSpecialize --> GraphOpt
    GraphOpt --> GraphCompile
    GraphCompile --> BackendOpt
    
    BackendOpt --> GraphScheduler
    GraphScheduler --> KernelRuntime
    KernelRuntime --> DeviceExecution
    KernelRuntime --> MemoryManager
```

Sources:
- [mindspore/ccsrc/pipeline/jit/ps/pipeline.cc:145-208]()
- [mindspore/ccsrc/plugin/device/ascend/hal/hardware/ge_device_context.cc:81-134]()
- [mindspore/ccsrc/pipeline/jit/ps/action.cc:245-268]()

### Key Components of Graph Mode

#### 1. Python Code Parsing and ANF Conversion

The first step in Graph Mode is parsing the Python code and converting it to MindSpore's Intermediate Representation (IR) format known as Abstract Notation Form (ANF). This involves:

- Parsing Python functions and classes into an abstract syntax tree
- Converting the syntax tree into ANF IR
- Creating a `FuncGraph` representation of the computational graph

#### 2. Static Analysis and Abstract Interpretation

After creating the initial graph representation, MindSpore performs static analysis to determine:

- Data types of all tensors
- Shapes of tensors and operations
- Execution dependencies between operations
- Value propagation where possible

This phase is crucial for enabling optimizations and detecting errors before runtime.

#### 3. Graph Optimization

The optimization phase includes multiple passes that transform the graph to improve performance:

- Operator fusion (combining multiple small operations)
- Common subexpression elimination
- Constant folding
- Dead code elimination
- Layout optimization
- Memory reuse optimization

#### 4. Backend-specific Compilation

The optimized graph is then compiled for the specific hardware backend:

- CPU: Compiled to executable kernels
- GPU: Compiled to CUDA kernels
- Ascend: Compiled through Graph Engine (GE)

#### 5. Graph Execution

Finally, the compiled graph is executed by:

- Allocating memory for tensors
- Scheduling kernel execution
- Managing dependencies between operations
- Handling device interaction
- Collecting results and returning them to Python

Sources:
- [mindspore/python/_extends/parse/parser.py:17-148]()
- [mindspore/ccsrc/pipeline/jit/ps/static_analysis/prim.cc:72-219]()
- [mindspore/core/abstract/abstract_value.cc:18-107]()
- [mindspore/ccsrc/pipeline/jit/ps/action.cc:245-350]()

## Compilation Process in Detail

### Phase 1: Graph Construction

When a neural network model is defined using the `nn.Cell` class and its `construct()` method is called in Graph Mode, MindSpore first constructs a complete computational graph:

1. The Python code is parsed and converted to Abstract Syntax Trees (ASTs)
2. The ASTs are resolved to identify variable scopes and dependencies
3. The resolved ASTs are converted to MindSpore's ANF (Abstract Notation Form) IR
4. A `FuncGraph` object is created to represent the computational graph

```mermaid
graph TB
    subgraph "Graph Construction Phase"
        PythonCode["Python Code (nn.Cell)"]
        AST["Abstract Syntax Tree"]
        Resolve["Symbol Resolution"]
        ANF["ANF IR"]
        FuncGraph["FuncGraph"]
        
        PythonCode --> AST
        AST --> Resolve
        Resolve --> ANF
        ANF --> FuncGraph
    end
    
    subgraph "Key Components"
        Parser["Parser (parse.cc)"]
        DataConverter["Data Converter"]
        Resolver["Resolver (resolve.cc)"]
        FuncGraphManager["FuncGraph Manager"]
    end
    
    Parser --> AST
    Resolver --> Resolve
    DataConverter --> ANF
    FuncGraphManager --> FuncGraph
```

Sources:
- [mindspore/ccsrc/pipeline/jit/ps/pipeline.cc:127-165]()
- [mindspore/ccsrc/pipeline/jit/ps/parse/parse.cc:51-82]()
- [mindspore/python/_extends/parse/parser.py:17-113]()

### Phase 2: Static Analysis and Type Inference

After constructing the initial graph, MindSpore performs static analysis to determine the shapes and types of all tensors:

1. Abstract interpretation is applied to infer the shapes and types
2. Value propagation is performed where possible
3. Symbolic shape analysis for dynamic shapes
4. Type checking and validation

```mermaid
graph TB
    subgraph "Static Analysis Phase"
        FuncGraph["FuncGraph"]
        AbstractValue["Abstract Value Inference"]
        ShapeInfer["Shape Inference"]
        TypeInfer["Type Inference"]
        Validate["Validation"]
        AnalyzedGraph["Analyzed Graph"]
        
        FuncGraph --> AbstractValue
        AbstractValue --> ShapeInfer
        AbstractValue --> TypeInfer
        ShapeInfer --> Validate
        TypeInfer --> Validate
        Validate --> AnalyzedGraph
    end
    
    subgraph "Key Components"
        AbstractBase["AbstractBase"]
        AbstractTensor["AbstractTensor"]
        AbstractScalar["AbstractScalar"]
        AnalysisEngine["Analysis Engine"]
    end
    
    AbstractBase --> AbstractValue
    AbstractTensor --> ShapeInfer
    AbstractScalar --> TypeInfer
    AnalysisEngine --> AnalyzedGraph
```

Sources:
- [mindspore/core/abstract/abstract_value.cc:18-107]()
- [mindspore/ccsrc/pipeline/jit/ps/static_analysis/prim.cc:72-168]()
- [mindspore/ccsrc/pipeline/jit/ps/static_analysis/static_analysis.cc:246-279]()

### Phase 3: Graph Optimization

The analyzed graph then undergoes multiple optimization passes:

1. Common subexpression elimination
2. Operator fusion
3. Constant folding
4. Dead code elimination
5. Layout optimization
6. Memory optimization

```mermaid
graph TB
    subgraph "Graph Optimization Phase"
        AnalyzedGraph["Analyzed Graph"]
        CSE["Common Subexpression Elimination"]
        OpFusion["Operator Fusion"]
        ConstFold["Constant Folding"]
        DCE["Dead Code Elimination"]
        Layout["Layout Optimization"]
        Memory["Memory Optimization"]
        OptimizedGraph["Optimized Graph"]
        
        AnalyzedGraph --> CSE
        CSE --> OpFusion
        OpFusion --> ConstFold
        ConstFold --> DCE
        DCE --> Layout
        Layout --> Memory
        Memory --> OptimizedGraph
    end
    
    subgraph "Optimization Levels"
        O0["O0 (No Optimization)"]
        O1["O1 (Basic Optimization)"]
        O2["O2 (Full Optimization)"]
    end
    
    O0 -.-> AnalyzedGraph
    O1 -.-> CSE
    O2 -.-> OpFusion
```

Sources:
- [mindspore/ccsrc/pipeline/jit/ps/action.cc:245-279]()
- [mindspore/core/utils/ms_context.cc:470-481]()
- [mindspore/ccsrc/frontend/optimizer/irpass/inline.h:1-30]()

### Phase 4: Graph Compilation and Execution

Finally, the optimized graph is compiled for the target hardware and executed:

1. Device-specific IR conversion
2. Kernel selection and compilation
3. Memory allocation
4. Graph scheduling and execution
5. Result collection

```mermaid
graph TB
    subgraph "Compilation and Execution Phase"
        OptimizedGraph["Optimized Graph"]
        DeviceIR["Device-specific IR"]
        KernelSelect["Kernel Selection"]
        MemAlloc["Memory Allocation"]
        Schedule["Graph Scheduling"]
        Execute["Execution"]
        Results["Results"]
        
        OptimizedGraph --> DeviceIR
        DeviceIR --> KernelSelect
        KernelSelect --> MemAlloc
        MemAlloc --> Schedule
        Schedule --> Execute
        Execute --> Results
    end
    
    subgraph "Device Backends"
        CPU["CPU Backend"]
        GPU["GPU Backend"]
        Ascend["Ascend Backend"]
    end
    
    CPU -.-> DeviceIR
    GPU -.-> DeviceIR
    Ascend -.-> DeviceIR
```

Sources:
- [mindspore/ccsrc/plugin/device/ascend/hal/hardware/ge_device_context.cc:164-208]()
- [mindspore/ccsrc/pipeline/jit/ps/action.cc:175-186]()
- [mindspore/ccsrc/pipeline/jit/ps/pipeline.cc:187-210]()

## Advantages of Graph Mode

### 1. Performance Optimization

Graph Mode enables comprehensive optimizations that significantly improve performance:

- **Operator Fusion**: Multiple small operations are combined into larger ones to reduce overhead
- **Memory Reuse**: Memory is allocated more efficiently by analyzing the entire graph
- **Parallel Execution**: Independent operations can be executed in parallel
- **Device-specific Optimizations**: Computations are optimized for the target hardware

### 2. Deployment Benefits

Graph Mode is ideal for production deployment:

- **Smaller Runtime Size**: Only the compiled graph is needed, not the Python interpreter
- **Deterministic Execution**: The compiled graph ensures consistent execution
- **Cross-platform Support**: The same model can be deployed on different hardware
- **Performance Predictability**: Execution time is more consistent

### 3. Multi-device Support

Graph Mode provides better support for specialized hardware:

- **Ascend NPU**: Optimized for Huawei's AI accelerators
- **GPU**: CUDA optimization and tensor core utilization
- **CPU**: Vector instruction utilization
- **Heterogeneous Execution**: Distribution of operations across devices

Sources:
- [mindspore/core/utils/ms_context.cc:113-153]()
- [mindspore/ccsrc/plugin/device/ascend/hal/hardware/ge_device_context.cc:296-331]()
- [mindspore/ccsrc/pipeline/jit/ps/action.cc:77-172]()

## Limitations and Considerations

While Graph Mode offers significant performance benefits, it also comes with limitations:

### 1. Programming Constraints

- **Static Graph**: Once compiled, the graph structure cannot change dynamically
- **Limited Python Features**: Not all Python language features are supported
- **Control Flow**: Dynamic control flow is more difficult to implement
- **JIT Syntax Level**: Depending on the configuration, certain Python operations may not be supported

### 2. Debugging Challenges

- **Error Messages**: Less intuitive error messages compared to PyNative Mode
- **Debugging**: Harder to inspect intermediate results during execution
- **Traceability**: Mapping between Python code and optimized graph can be complex

### 3. When to Use PyNative Mode Instead

PyNative Mode might be more suitable in the following scenarios:

- During model development and debugging
- When using dynamic control flows extensively
- When using Python features not supported in Graph Mode
- For rapid prototyping and experimentation

Sources:
- [mindspore/python/mindspore/context.py:223-226]()
- [mindspore/core/utils/ms_context.h:48-52]()
- [docs/api/api_python/mindspore/mindspore.set_context.rst:144-154]()

## Graph Mode Configuration Options

MindSpore provides various configuration options to fine-tune Graph Mode behavior:

### 1. JIT Compilation Levels

```python
# Different JIT compilation levels
context.set_context(jit_config={"jit_level": "O0"})  # No optimization
context.set_context(jit_config={"jit_level": "O1"})  # Basic optimization
context.set_context(jit_config={"jit_level": "O2"})  # Full optimization
```

### 2. Memory Optimization

```python
# Configure memory optimization
context.set_context(memory_optimize_level="O0")  # Disable memory optimization
context.set_context(memory_optimize_level="O1")  # Enable memory optimization

# Set maximum device memory
context.set_context(max_device_memory="16GB")
```

### 3. JIT Syntax Level

```python
# Different JIT syntax support levels
context.set_context(jit_syntax_level=context.STRICT)       # Strict mode, no fallback
context.set_context(jit_syntax_level=context.COMPATIBLE)   # Limited fallback support
context.set_context(jit_syntax_level=context.LAX)          # Extensive fallback support
```

### 4. Debug Configuration

```python
# Debug configuration
context.set_context(save_graphs=True)  # Save intermediate compilation graphs
context.set_context(save_graphs_path="./graph_ir")  # Set path to save graphs
```

Sources:
- [mindspore/python/mindspore/context.py:402-427]()
- [mindspore/core/utils/ms_context.cc:470-481]()
- [docs/api/api_python/mindspore/mindspore.set_context.rst:88-93]()
- [docs/api/api_python/mindspore/mindspore.set_context.rst:144-175]()

## Best Practices for Using Graph Mode

### Recommended Patterns

1. **Define complete model logic in `construct()`**
   - Avoid calling external Python functions that are not traceable
   - Include all computational logic within the `nn.Cell` subclass

2. **Prefer static shapes and types**
   - Use static shapes where possible for better optimization
   - Avoid changing tensor shapes dynamically if possible

3. **Use MindSpore native operations**
   - Prefer `mindspore.ops` over NumPy operations
   - Use MindSpore's functional APIs instead of imperative code

4. **Structure models hierarchically**
   - Compose complex models from smaller `nn.Cell` modules
   - Use `nn.CellList` and `nn.SequentialCell` for structured composition

### Performance Tips

1. **Use appropriate memory optimization level**
   ```python
   context.set_context(memory_optimize_level="O1")  # Enable memory optimization
   ```

2. **Set the right JIT level for your needs**
   ```python
   context.set_context(jit_config={"jit_level": "O2"})  # Full optimization
   ```

3. **Batch operations where possible**
   - Process data in batches rather than individual samples
   - Use vectorized operations instead of loops

4. **Avoid unnecessary recompilation**
   - Keep input shapes consistent to avoid recompilation
   - Enable compilation cache for faster startup

### Debugging in Graph Mode

1. **Enable graph IR saving**
   ```python
   context.set_context(save_graphs=True)
   context.set_context(save_graphs_path="./ir_files")
   ```

2. **Use print operators for debugging**
   ```python
   from mindspore.ops import Print
   print_op = Print()
   output = print_op(tensor)  # Will print tensor info during execution
   ```

3. **Gradually migrate from PyNative to Graph Mode**
   - Start with PyNative Mode for development
   - Test components in Graph Mode incrementally
   - Finally run the entire model in Graph Mode

Sources:
- [mindspore/python/mindspore/context.py:144-154]()
- [mindspore/python/mindspore/context.py:402-427]()
- [mindspore/core/utils/ms_context.cc:418-453]()
- [docs/api/api_python/mindspore/mindspore.set_context.rst:176-202]()

## Integration with MindSpore Ecosystem

Graph Mode integrates with the broader MindSpore ecosystem through:

### 1. Automatic Differentiation

Graph Mode supports automatic differentiation for training neural networks:

```python
# Define model in Graph Mode
context.set_context(mode=context.GRAPH_MODE)
model = MyModel()
loss_fn = nn.Loss()
optimizer = nn.Optimizer(model.trainable_params())

# Define forward function
def forward_fn(data, label):
    logits = model(data)
    loss = loss_fn(logits, label)
    return loss

# Use grad operations in Graph Mode
grad_fn = ms.value_and_grad(forward_fn, None, optimizer.parameters)
```

### 2. Parallel Execution

Graph Mode provides integration with MindSpore's distributed training capabilities:

```python
# Enable parallel execution in Graph Mode
context.set_context(mode=context.GRAPH_MODE)
context.set_auto_parallel_context(parallel_mode=ms.ParallelMode.DATA_PARALLEL)
```

### 3. Model Serialization

Graph Mode models can be efficiently serialized and deserialized:

```python
# Save model in MindIR format
ms.save(model, "model.mindir")

# Load model back
loaded_model = ms.load("model.mindir")
```

Sources:
- [mindspore/ccsrc/frontend/optimizer/ad/dfunctor.cc:49-78]()
- [mindspore/ccsrc/pipeline/jit/ps/pipeline.cc:225-265]()
- [mindspore/ccsrc/pipeline/jit/ps/static_analysis/prim.cc:82-134]()

## Conclusion

Graph Mode is a powerful execution paradigm in MindSpore that provides significant performance benefits through comprehensive graph-level optimizations. It is particularly well-suited for production deployment and performance-critical applications. While it has some limitations in terms of flexibility compared to PyNative Mode, these are often outweighed by the performance gains, especially for stable, production-ready models.

By understanding the compilation process, optimization capabilities, and configuration options of Graph Mode, developers can effectively leverage MindSpore's capabilities to build and deploy high-performance deep learning models.

Sources:
- [mindspore/python/mindspore/context.py:43-46]()
- [mindspore/ccsrc/pipeline/jit/ps/pipeline.cc:127-148]()
- [mindspore/ccsrc/plugin/device/ascend/hal/hardware/ge_device_context.cc:136-162]()
- [mindspore/core/utils/ms_context.cc:59-83]()

---

# Page: Context System

# Context System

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
- [mindspore/ccsrc/backend/common/pass/communication_op_fusion.cc](mindspore/ccsrc/backend/common/pass/communication_op_fusion.cc)
- [mindspore/ccsrc/backend/common/pass/communication_op_fusion.h](mindspore/ccsrc/backend/common/pass/communication_op_fusion.h)
- [mindspore/ccsrc/backend/common/pass/erase_visit_attr.h](mindspore/ccsrc/backend/common/pass/erase_visit_attr.h)
- [mindspore/ccsrc/backend/common/pass/getitem_tuple.h](mindspore/ccsrc/backend/common/pass/getitem_tuple.h)
- [mindspore/ccsrc/backend/common/pass/optimize_dependence.h](mindspore/ccsrc/backend/common/pass/optimize_dependence.h)
- [mindspore/ccsrc/backend/common/pass/optimize_updatestate.h](mindspore/ccsrc/backend/common/pass/optimize_updatestate.h)
- [mindspore/ccsrc/frontend/parallel/auto_parallel/stage_compute.cc](mindspore/ccsrc/frontend/parallel/auto_parallel/stage_compute.cc)
- [mindspore/ccsrc/frontend/parallel/auto_parallel/stage_compute.h](mindspore/ccsrc/frontend/parallel/auto_parallel/stage_compute.h)
- [mindspore/ccsrc/frontend/parallel/pass/comp_comm_scheduling.cc](mindspore/ccsrc/frontend/parallel/pass/comp_comm_scheduling.cc)
- [mindspore/ccsrc/frontend/parallel/pass/comp_comm_scheduling.h](mindspore/ccsrc/frontend/parallel/pass/comp_comm_scheduling.h)
- [mindspore/ccsrc/include/common/utils/parallel_context.h](mindspore/ccsrc/include/common/utils/parallel_context.h)
- [mindspore/ccsrc/plugin/device/ascend/hal/hardware/ge_device_context.cc](mindspore/ccsrc/plugin/device/ascend/hal/hardware/ge_device_context.cc)
- [mindspore/ccsrc/plugin/device/ascend/hal/hardware/ge_device_context.h](mindspore/ccsrc/plugin/device/ascend/hal/hardware/ge_device_context.h)
- [mindspore/ccsrc/pybind_api/utils/ms_context_py.cc](mindspore/ccsrc/pybind_api/utils/ms_context_py.cc)
- [mindspore/ccsrc/utils/parallel_context.cc](mindspore/ccsrc/utils/parallel_context.cc)
- [mindspore/core/utils/ms_context.cc](mindspore/core/utils/ms_context.cc)
- [mindspore/core/utils/ms_context.h](mindspore/core/utils/ms_context.h)
- [mindspore/python/mindspore/common/jit_config.py](mindspore/python/mindspore/common/jit_config.py)
- [mindspore/python/mindspore/context.py](mindspore/python/mindspore/context.py)
- [mindspore/python/mindspore/parallel/_auto_parallel_context.py](mindspore/python/mindspore/parallel/_auto_parallel_context.py)
- [mindspore/python/mindspore/parallel/_cell_wrapper.py](mindspore/python/mindspore/parallel/_cell_wrapper.py)
- [mindspore/python/mindspore/parallel/_cost_model_context.py](mindspore/python/mindspore/parallel/_cost_model_context.py)
- [mindspore/python/mindspore/parallel/_dp_allreduce_fusion.py](mindspore/python/mindspore/parallel/_dp_allreduce_fusion.py)
- [mindspore/python/mindspore/parallel/algo_parameter_config.py](mindspore/python/mindspore/parallel/algo_parameter_config.py)
- [tests/st/debugger/op_debug_option/shell_run_test.sh](tests/st/debugger/op_debug_option/shell_run_test.sh)
- [tests/st/debugger/op_debug_option/test_add.py](tests/st/debugger/op_debug_option/test_add.py)
- [tests/st/debugger/op_debug_option/test_op_debug_option.py](tests/st/debugger/op_debug_option/test_op_debug_option.py)
- [tests/st/ge/ge_graph_mode_jit_level.py](tests/st/ge/ge_graph_mode_jit_level.py)
- [tests/ut/python/parallel/test_allreduce_fusion.py](tests/ut/python/parallel/test_allreduce_fusion.py)
- [tests/ut/python/parallel/test_auto_parallel_matmul_seq_parallel.py](tests/ut/python/parallel/test_auto_parallel_matmul_seq_parallel.py)
- [tests/ut/python/parallel/test_auto_parallel_mem_coef_interface.py](tests/ut/python/parallel/test_auto_parallel_mem_coef_interface.py)
- [tests/ut/python/parallel/test_parallel_optimizer.py](tests/ut/python/parallel/test_parallel_optimizer.py)
- [tests/ut/python/parallel/test_set_auto_parallel_context.py](tests/ut/python/parallel/test_set_auto_parallel_context.py)
- [tests/ut/python/pynative_mode/test_context.py](tests/ut/python/pynative_mode/test_context.py)

</details>



The Context System in MindSpore provides the central configuration mechanism for controlling how the framework executes models, manages hardware resources, and interacts with different devices. It serves as the environment in which operations are executed, allowing users to configure execution modes, device targets, memory settings, and various optimization options.

This document covers the core design of the Context System, its key components, parameter categories, and common usage patterns. For information about specific parallel execution contexts, see [Auto Parallel Context](#4.3) and for parameter server settings, see [PS Context](#set_ps_context).

## Architecture Overview

The Context System follows a singleton pattern with components in both Python and C++. It consists of a Python `_Context` class that wraps the C++ `MsContext` class, providing a user-friendly interface through `set_context()` and `get_context()` functions.

```mermaid
graph TD
    subgraph "Python API Layer"
        set_context["set_context()"]
        get_context["get_context()"]
        PyContext["_Context (Singleton)"]
    end
    
    subgraph "C++ Implementation Layer"
        MsContext["MsContext (Singleton)"]
        ParamArrays["Parameter Storage\nbool_params_[]\nint_params_[]\nstring_params_[]"]
    end
    
    set_context --> PyContext
    get_context --> PyContext
    PyContext <--> MsContext
    MsContext --> ParamArrays
    
    classDef default stroke-width:1px;
```

Sources: [mindspore/python/mindspore/context.py:147-164](mindspore/python/mindspore/context.py:147-164), [mindspore/core/utils/ms_context.h:215-347](mindspore/core/utils/ms_context.h:215-347)

The Context System interacts with specialized context systems and influences all aspects of MindSpore's execution:

```mermaid
graph LR
    MS_Context["MsContext"]
    
    subgraph "Specialized Contexts"
        Auto_Context["Auto Parallel Context"]
        PS_Context["Parameter Server Context"]
        Offload_Context["Offload Context"]
    end
    
    subgraph "Execution Components"
        Device_Target["Device Management"]
        Execution_Mode["Execution Mode Control"]
        Memory_Mgmt["Memory Management"]
        Debug["Debugging & Profiling"]
    end
    
    MS_Context --> Auto_Context
    MS_Context --> PS_Context
    MS_Context --> Offload_Context
    
    MS_Context --> Device_Target
    MS_Context --> Execution_Mode
    MS_Context --> Memory_Mgmt
    MS_Context --> Debug
    
    classDef default stroke-width:1px;
```

Sources: [mindspore/python/mindspore/context.py:40-42](mindspore/python/mindspore/context.py:40-42), [mindspore/core/utils/ms_context.cc:87-97](mindspore/core/utils/ms_context.cc:87-97)

## Core Components

### MsContext (C++ Side)

The C++ `MsContext` class is defined as a singleton that stores all context parameters in typed arrays. It provides type-specific getters and setters for accessing parameters and manages parameter dependencies.

Key features:
- Stores parameters in type-specific arrays (bool_params_, int_params_, etc.)
- Tracks parameter read/write status to prevent conflicting configurations
- Refreshes settings based on dependencies between parameters
- Contains device-specific functionality for different hardware targets

Sources: [mindspore/core/utils/ms_context.h:215-347](mindspore/core/utils/ms_context.h:215-347), [mindspore/core/utils/ms_context.cc:35-673](mindspore/core/utils/ms_context.cc:35-673)

### _Context (Python Side)

The Python `_Context` class wraps the C++ `MsContext` and provides a user-friendly interface with validation logic and Python-specific handling.

Key features:
- Validates parameter values before passing them to C++
- Provides setters for various parameter types with appropriate error handling
- Manages context switches between execution modes
- Implements device-specific configuration dictionaries for advanced settings

Sources: [mindspore/python/mindspore/context.py:147-646](mindspore/python/mindspore/context.py:147-646)

### Key Functions

- `set_context()`: Sets one or more context parameters with validation
- `get_context()`: Retrieves the value of a context parameter
- `GRAPH_MODE` and `PYNATIVE_MODE` constants: Define the two execution modes

Sources: [mindspore/python/mindspore/context.py:654-945](mindspore/python/mindspore/context.py:654-945)

## Execution Modes

MindSpore supports two primary execution modes controlled by the Context System:

```mermaid
graph TD
    subgraph "Execution Modes"
        GRAPH["GRAPH_MODE (0)"]
        PYNATIVE["PYNATIVE_MODE (1)"]
    end
    
    subgraph "Graph Mode Pipeline"
        Parser["Parser (ANF Graph)"]
        Optimize["Graph Optimization"]
        Compile["Graph Compilation"]
        Execute["Graph Execution"]
    end
    
    subgraph "PyNative Mode Pipeline"
        RunOp["RunOpStub"]
        OpInfo["OpRunInfo Generation"]
        InferShape["Shape/Type Inference"]
        OpExec["Operator Execution"]
    end
    
    GRAPH --> Parser
    Parser --> Optimize
    Optimize --> Compile
    Compile --> Execute
    
    PYNATIVE --> RunOp
    RunOp --> OpInfo
    OpInfo --> InferShape
    InferShape --> OpExec
    
    classDef default stroke-width:1px;
```

### Graph Mode (GRAPH_MODE)

In Graph Mode, MindSpore compiles Python functions into a computational graph before execution:
- Static compilation for better performance through graph-level optimizations
- Complete optimization of the entire computational graph
- Less overhead during execution
- Limited support for dynamic Python features
- Better performance but less debugging flexibility

### PyNative Mode (PYNATIVE_MODE)

In PyNative Mode, operations are executed one by one as encountered:
- Dynamic execution for better debugging and development experience
- Each operation is executed immediately when encountered
- Better support for dynamic Python features and Python control flow
- Easier to debug with more transparent execution
- More flexible but potentially lower performance

Sources: [mindspore/python/mindspore/context.py:214-222](mindspore/python/mindspore/context.py:214-222), [mindspore/ccsrc/plugin/device/ascend/hal/hardware/ge_device_context.cc:136-163](mindspore/ccsrc/plugin/device/ascend/hal/hardware/ge_device_context.cc:136-163)

## Parameter Categories

The Context System manages numerous parameters that can be categorized based on their functionality:

### System Configuration Parameters

| Parameter | Description | Values | Default |
|-----------|-------------|--------|---------|
| `device_id` | Target device ID | 0-4095 | 0 |
| `device_target` | Target hardware device | "CPU", "GPU", "Ascend" | "CPU" |
| `max_device_memory` | Maximum device memory | "xxGB" (e.g., "8GB") | "1024GB" |
| `mempool_block_size` | Memory pool block size | "xxGB" (e.g., "1GB") | "1GB" |
| `op_timeout` | Maximum operator execution time (seconds) | Integer ≥ 0 | 900 |

Sources: [mindspore/python/mindspore/context.py:436-457](mindspore/python/mindspore/context.py:436-457), [mindspore/python/mindspore/context.py:536-612](mindspore/python/mindspore/context.py:536-612)

### Execution Control Parameters

| Parameter | Description | Values | Default |
|-----------|-------------|--------|---------|
| `mode` | Execution mode | GRAPH_MODE (0), PYNATIVE_MODE (1) | PYNATIVE_MODE |
| `jit_syntax_level` | JIT syntax support level | STRICT (0), COMPATIBLE (1), LAX (2) | LAX |
| `debug_level` | Debugging level | RELEASE (0), DEBUG (1) | RELEASE |
| `max_call_depth` | Maximum function call depth | Integer > 0 | 1000 |
| `memory_optimize_level` | Memory optimization level | "O0", "O1" | Device-dependent |
| `memory_offload` | Enable memory offload | "ON", "OFF" | "OFF" |
| `jit_config` | JIT compilation configuration | Dictionary | {} |

Sources: [mindspore/python/mindspore/context.py:224-238](mindspore/python/mindspore/context.py:224-238), [mindspore/core/utils/ms_context.h:48-60](mindspore/core/utils/ms_context.h:48-60)

### Debugging Parameters

| Parameter | Description | Values | Default |
|-----------|-------------|--------|---------|
| `save_graphs` | Save computation graphs | 0/1/2/3 or False/True | 0 |
| `save_graphs_path` | Path to save graphs | String | "." |
| `print_file_path` | Path to save print output | String | "" |
| `enable_dump` | Enable data dumping | Boolean | False |
| `save_dump_path` | Path to save dump data | String | "." |
| `deterministic` | Enable deterministic execution | "ON", "OFF" | "OFF" |

Sources: [mindspore/python/mindspore/context.py:568-583](mindspore/python/mindspore/context.py:568-583), [mindspore/docs/api/api_python/mindspore/mindspore.set_context.rst:102-113](mindspore/docs/api/api_python/mindspore/mindspore.set_context.rst:102-113)

### Device-specific Configuration Parameters

#### Ascend Configuration

```python
ascend_config = {
    "precision_mode": "allow_fp32_to_fp16",  # Controls precision conversion
    "jit_compile": True,                     # Enables JIT compilation
    "atomic_clean_policy": 1,                # Atomic clean policy (0 or 1)
    "exception_dump": "2",                   # Exception dump mode
    "op_precision_mode": "path/to/config",   # Custom operator precision config
    "ge_options": {                          # CANN framework options
        "global": {"key": "value"},
        "session": {"key": "value"}
    }
}
context.set_context(device_target="Ascend", ascend_config=ascend_config)
```

Sources: [mindspore/python/mindspore/context.py:284-358](mindspore/python/mindspore/context.py:284-358), [mindspore/ccsrc/plugin/device/ascend/hal/hardware/ge_device_context.cc:296-331](mindspore/ccsrc/plugin/device/ascend/hal/hardware/ge_device_context.cc:296-331)

#### GPU Configuration

```python
gpu_config = {
    "conv_fprop_algo": "performance",  # Convolution forward algorithm
    "conv_dgrad_algo": "performance",  # Convolution data grad algorithm
    "conv_wgrad_algo": "performance",  # Convolution weight grad algorithm
    "conv_allow_tf32": True,           # Allow TF32 for convolution
    "matmul_allow_tf32": False         # Allow TF32 for matrix multiplication
}
context.set_context(device_target="GPU", gpu_config=gpu_config)
```

Sources: [mindspore/python/mindspore/context.py:360-400](mindspore/python/mindspore/context.py:360-400)

### JIT Configuration

```python
jit_config = {
    "jit_level": "O2",      # Compilation optimization level (O0, O1, O2)
    "infer_boost": "off"    # Enable inference boost mode (on, off)
}
context.set_context(jit_config=jit_config)
```

Sources: [mindspore/python/mindspore/context.py:402-426](mindspore/python/mindspore/context.py:402-426), [mindspore/python/mindspore/common/jit_config.py:17-99](mindspore/python/mindspore/common/jit_config.py:17-99)

## How the Context System Affects Execution Flow

The Context System has a significant impact on how MindSpore executes neural networks. Here's how different context settings influence the execution flow:

```mermaid
flowchart TD
    start["Initialize MindSpore"]
    set_ctx["Set Context\n(mode, device, etc.)"]
    
    subgraph "Graph Mode Flow"
        parse_graph["Parse Network to Graph"]
        optimize["Optimize Graph"]
        compile["Compile Graph"]
        execute_graph["Execute Graph"]
    end
    
    subgraph "PyNative Mode Flow"
        parse_op["Parse Individual Op"]
        infer["Infer Shape/Type"]
        execute_op["Execute Op"]
        next_op["Move to Next Op"]
    end
    
    start --> set_ctx
    
    set_ctx -- "mode=GRAPH_MODE" --> parse_graph
    parse_graph --> optimize
    optimize --> compile
    compile --> execute_graph
    
    set_ctx -- "mode=PYNATIVE_MODE" --> parse_op
    parse_op --> infer
    infer --> execute_op
    execute_op --> next_op
    next_op -- "More ops" --> parse_op
    
    classDef default stroke-width:1px;
```

Sources: [mindspore/python/mindspore/context.py:214-222](mindspore/python/mindspore/context.py:214-222), [mindspore/ccsrc/plugin/device/ascend/hal/hardware/ge_device_context.cc:136-163](mindspore/ccsrc/plugin/device/ascend/hal/hardware/ge_device_context.cc:136-163)

## Integration with Other Context Systems

### Auto Parallel Context

The Auto Parallel Context controls settings for parallel execution and distributed training. It's configured via `set_auto_parallel_context()`.

Key parameters:
- `parallel_mode`: Parallel execution mode (stand_alone, data_parallel, etc.)
- `device_num`: Number of devices for parallel execution
- `global_rank`: Global rank ID for distributed training
- `gradients_mean`: Whether to average gradients in data parallel mode
- `parameter_broadcast`: Whether to broadcast parameters before training

Sources: [mindspore/python/mindspore/parallel/_auto_parallel_context.py:81-293](mindspore/python/mindspore/parallel/_auto_parallel_context.py:81-293), [mindspore/docs/api/api_python/mindspore/mindspore.set_auto_parallel_context.rst:39-65](mindspore/docs/api/api_python/mindspore/mindspore.set_auto_parallel_context.rst:39-65)

### Parameter Server Context

The Parameter Server Context configures settings for parameter server-based distributed training. It's configured via `set_ps_context()`.

### Offload Context

The Offload Context controls memory offload settings when device memory is limited. It's configured via `set_offload_context()`.

## Common Usage Patterns

### Basic Configuration

```python
import mindspore as ms
from mindspore import context

# Set basic execution environment
context.set_context(
    mode=ms.GRAPH_MODE,           # Use static graph compilation
    device_target="GPU",          # Run on GPU
    device_id=0                   # Use first GPU
)
```

### Memory Configuration

```python
from mindspore import context

# Configure memory settings
context.set_context(
    max_device_memory="16GB",            # Set maximum device memory
    mempool_block_size="2GB",            # Set memory pool block size
    memory_optimize_level="O1"           # Enable memory optimizations
)
```

### Debugging Configuration

```python
from mindspore import context

# Configure for debugging
context.set_context(
    save_graphs=True,                    # Save computation graphs
    save_graphs_path="./ir_files",       # Directory to save graphs
    print_file_path="./print_output.txt" # File to save print outputs
)
```

### Advanced Device Configuration

```python
from mindspore import context

# Configure Ascend-specific settings
ascend_config = {
    "precision_mode": "allow_fp32_to_fp16",
    "jit_compile": True,
    "exception_dump": "1"
}

context.set_context(
    device_target="Ascend",
    device_id=0,
    ascend_config=ascend_config
)
```

Sources: [mindspore/python/mindspore/context.py:147-646](mindspore/python/mindspore/context.py:147-646), [mindspore/docs/api/api_python/mindspore/mindspore.set_context.rst:95-138](mindspore/docs/api/api_python/mindspore/mindspore.set_context.rst:95-138)

## Context Parameter Access and Change Tracking

The Context System tracks when parameters are read or written to prevent certain parameters from being modified after they've been used. This is implemented through read/write status tracking:

```mermaid
graph TD
    set_param["set_param()"] --> validate["Validate Value"]
    validate --> check_read["Check if already read"]
    check_read -- "Not read yet" --> store["Store Parameter Value"]
    check_read -- "Already read" --> throw["Throw Exception"]
    
    store --> mark_write["Mark as Written"]
    
    get_param["get_param()"] --> retrieve["Retrieve Parameter Value"]
    retrieve --> mark_read["Mark as Read"]
    
    classDef default stroke-width:1px;
```

Sources: [mindspore/core/utils/ms_context.cc:374-417](mindspore/core/utils/ms_context.cc:374-417), [mindspore/core/utils/ms_context.h:263-274](mindspore/core/utils/ms_context.h:263-274)

## Advanced Topics

### Just-In-Time Compilation and Execution

The JIT (Just-In-Time) configuration controls how MindSpore compiles and executes models. Key parameters:

- `jit_level`: Compilation optimization level ("O0", "O1", "O2")
- `jit_syntax_level`: Syntax support level (STRICT, LAX)
- `debug_level`: Debugging level (RELEASE, DEBUG)

The JIT level significantly impacts execution:
- O0: Minimal optimizations, uses kernel-by-kernel execution
- O1: Common optimizations and operator fusion, still uses kernel-by-kernel execution
- O2: Maximum optimizations, uses graph sink execution for best performance

Sources: [mindspore/python/mindspore/common/jit_config.py:17-99](mindspore/python/mindspore/common/jit_config.py:17-99), [mindspore/core/utils/ms_context.cc:463-545](mindspore/core/utils/ms_context.cc:463-545)

### Communication Fusion

For distributed training, MindSpore can fuse communication operations to improve performance. This is configured through:

- `all_reduce_fusion_config`: Controls fusion of AllReduce operations
- `comm_fusion`: More granular control of communication fusion

Communication fusion parameters can be configured both in the main context and auto parallel context:

```python
# In main context
context.set_context(
    enable_reduce_precision=True,
    enable_graph_kernel=True
)

# In auto parallel context
context.set_auto_parallel_context(
    parallel_mode="data_parallel",
    all_reduce_fusion_config=[8, 16, 32]  # Fuse gradients at indices 8, 16, 32
)
```

Sources: [mindspore/ccsrc/backend/common/pass/communication_op_fusion.cc:36-97](mindspore/ccsrc/backend/common/pass/communication_op_fusion.cc:36-97), [mindspore/python/mindspore/parallel/_auto_parallel_context.py:136-169](mindspore/python/mindspore/parallel/_auto_parallel_context.py:136-169)

## Summary

The Context System is a fundamental component of MindSpore that controls all aspects of model execution, from basic configuration like device targeting to advanced settings like JIT compilation and memory management. By properly configuring the context, users can optimize model performance, debug execution, and leverage different hardware platforms effectively.

The modular design with specialized context systems allows fine-grained control over diverse aspects of MindSpore's behavior, making it adaptable to various scenarios from single-device training to large-scale distributed deployments.

Sources: [mindspore/python/mindspore/context.py:15-18](mindspore/python/mindspore/context.py:15-18), [mindspore/core/utils/ms_context.h:215-347](mindspore/core/utils/ms_context.h:215-347)

---

# Page: Runtime System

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

# Page: Graph Scheduler

# Graph Scheduler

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
- [mindspore/ccsrc/include/backend/anf_runtime_algorithm.h](mindspore/ccsrc/include/backend/anf_runtime_algorithm.h)
- [mindspore/ccsrc/include/backend/device_address.h](mindspore/ccsrc/include/backend/device_address.h)
- [mindspore/ccsrc/include/backend/kernel_graph.h](mindspore/ccsrc/include/backend/kernel_graph.h)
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



## Purpose and Scope

The Graph Scheduler is a core runtime component in MindSpore responsible for transforming computational graphs into an actor-based execution model and managing their execution. It serves as the bridge between the compiled graphs and the actual execution on hardware devices. The Graph Scheduler handles graph transformation, memory management, control flow operations, execution optimization, and error recovery.

This document covers the design, architecture, and key workflows of the Graph Scheduler. For information about graph compilation, see [Graph Compiler](#4.2). For details about kernel execution, see [Kernel Runtime](#5.2).

## Architecture Overview

### Graph Scheduler in MindSpore's Runtime System

```mermaid
graph TD
    subgraph "Frontend"
        PythonAPI["Python API"] --> Compile["Compilation System"]
    end
    
    subgraph "Backend"
        Compile --> GraphCompiler["Graph Compiler"]
        GraphCompiler --> GraphScheduler["Graph Scheduler"]
        GraphScheduler --> KernelRuntime["Kernel Runtime"]
        KernelRuntime --> Devices["Device Backends<br/>(CPU/GPU/Ascend)"]
    end
    
    style GraphScheduler stroke:#333,stroke-width:2px
```

Sources: [mindspore/ccsrc/runtime/graph_scheduler/graph_scheduler.cc:17-26](), [mindspore/ccsrc/runtime/graph_scheduler/graph_compiler.cc:17-25]()

### Internal Architecture of Graph Scheduler

```mermaid
graph TD
    GraphCompilerInfo["GraphCompilerInfo<br/>(Graphs, DeviceContexts)"] --> GraphScheduler

    subgraph "Graph Scheduler"
        Transform["Transform()"] --> |"Creates"| ActorSet
        Schedule["Schedule()"] --> |"Spawns"| ActorMgr
        Run["Run()"] --> |"Executes"| ActorSet
    end
    
    ActorSet --> |"Contains"| Actors["Actor Types"]

    subgraph "Actors"
        DataPrepare["DataPrepareActor"]
        Kernel["KernelActor"]
        SuperKernel["SuperKernelActor"]
        Output["OutputActor"]
        Control["ControlActors"]
        MemoryManager["MemoryManagerActor"]
    end
    
    ActorMgr --> |"Manages"| Actors
    
    Devices["Device Contexts"] --> KernelActor
```

Sources: [mindspore/ccsrc/runtime/graph_scheduler/graph_scheduler.cc:322-325](), [mindspore/ccsrc/runtime/graph_scheduler/graph_scheduler.cc:566-665](), [mindspore/ccsrc/runtime/graph_scheduler/graph_scheduler.cc:724-750](), [mindspore/ccsrc/runtime/graph_scheduler/graph_scheduler.cc:782-881]()

## Actor-Based Execution Model

The Graph Scheduler employs an actor-based execution model, where computational nodes are represented as actors that communicate through message passing. This model enables efficient parallel execution and better resource utilization.

### Actor Components and Relationships

```mermaid
graph TD
    subgraph "ActorSet"
        DataPrepareActor["DataPrepareActor"] --> KernelActor
        DataPrepareActor --> SuperKernelActor["SuperKernelActor"]
        DataPrepareActor --> ControlActors["Control Flow Actors"]

        KernelActor --> |"Data<br/>Dependency"| OutputActor
        SuperKernelActor --> |"Data<br/>Dependency"| OutputActor
        ControlActors --> |"Control<br/>Dependency"| OutputActor
        
        KernelActor <--> |"Memory<br/>Request"| MemoryManagerActor
        SuperKernelActor <--> |"Memory<br/>Request"| MemoryManagerActor
    end
    
    Inputs["Input Tensors"] --> DataPrepareActor
    OutputActor --> Results["Output Tensors"]
```

Sources: [mindspore/ccsrc/runtime/graph_scheduler/actor/data_prepare_actor.cc:362-389](), [mindspore/ccsrc/runtime/graph_scheduler/actor/kernel_actor.cc:61-147](), [mindspore/ccsrc/runtime/graph_scheduler/actor/super_kernel_actor.cc:34-73]()

### Actor Types and Their Responsibilities

| Actor Type | Responsibility |
|------------|---------------|
| DataPrepareActor | Entry point of execution, prepares input data, sends data to dependent actors |
| KernelActor | Executes a single kernel operation, manages input/output tensors |
| SuperKernelActor | Executes a group of kernel operations in a specific order |
| HostDataSourceActor | Manages input data from host memory |
| DeviceDataSourceActor | Manages input data from device memory |
| ControlActors | Manage control flow operations (conditionals, loops) |
| MemoryManagerActor | Centralizes memory allocation and deallocation |
| OutputActor | Collects results and returns them to the client |

Sources: [mindspore/ccsrc/runtime/graph_scheduler/actor/data_prepare_actor.cc:363-373](), [mindspore/ccsrc/runtime/graph_scheduler/actor/kernel_actor.cc:61-83](), [mindspore/ccsrc/runtime/graph_scheduler/actor/super_kernel_actor.cc:33-47]()

## Graph Transformation Process

The Graph Scheduler transforms kernel graphs into actor sets through a multi-stage process. This transformation is the key to enabling efficient execution.

### Transformation Workflow

```mermaid
flowchart TD
    Start["GraphCompilerInfo<br/>(Graphs, DeviceContexts)"] --> Build["Build():<br/>Create Actor Instances"]
    Build --> Link["Link():<br/>Establish Dependencies"]
    Link --> Optimize["Optimize():<br/>Apply Optimizations"]
    Optimize --> ActorSet["ActorSet"]
    
    subgraph "Build Stage"
        CreateDataSourceActors["Create DataSourceActors"]
        CreateKernelActors["Create KernelActors"]
        CreateControlActors["Create ControlActors"]
        CreateOutputActor["Create OutputActor"]
    end
    
    subgraph "Link Stage"
        LinkDataArrows["Link Data Dependencies"]
        LinkControlArrows["Link Control Dependencies"]
    end
    
    subgraph "Optimize Stage"
        BatchDataArrowFusion["Batch Data Arrow Fusion"]
        InvalidDataArrowElimination["Invalid Data Arrow Elimination"]
        MultiActorFusion["Multi-Actor Fusion"]
    end
```

Sources: [mindspore/ccsrc/runtime/graph_scheduler/graph_scheduler.cc:566-621](), [mindspore/ccsrc/runtime/graph_scheduler/graph_scheduler.cc:609-621]()

### Actor Creation and Linkage

During transformation, the Graph Scheduler creates different types of actors based on the nodes in the kernel graphs:

1. **Data Source Actors**: Created for input nodes, parameter nodes, and value nodes.
2. **Kernel Actors**: Created for computational nodes.
3. **Super Kernel Actors**: Created for groups of kernel nodes that can be executed together.
4. **Control Flow Actors**: Created for control flow operations.
5. **Output Actor**: Created to collect and return results.

After actor creation, the Graph Scheduler establishes data and control dependencies between actors, ensuring correct execution order.

Sources: [mindspore/ccsrc/runtime/graph_scheduler/graph_scheduler.cc:427-451](), [mindspore/ccsrc/runtime/graph_scheduler/graph_scheduler.cc:609-610]()

## Execution Strategies

The Graph Scheduler supports different execution strategies to cater to various scenarios.

### Pipeline Execution vs. Step Execution

**Pipeline Execution**:
- Actors execute as soon as their dependencies are satisfied
- Multiple actors can execute in parallel
- Better performance, but more complex scheduling

**Step Execution**:
- Actors execute step by step
- Each step represents a complete pass through the graph
- Simpler scheduling, but potentially lower performance

Sources: [mindspore/ccsrc/runtime/graph_scheduler/graph_scheduler.cc:782-881](), [mindspore/ccsrc/runtime/graph_scheduler/graph_scheduler.cc:902-913]()

### Multi-Thread Execution Optimization

The Graph Scheduler employs various optimizations for multi-thread execution:

1. **Asynchronous Kernel Launch**: Kernel operations are launched asynchronously to overlap computation and scheduling.
2. **Runtime Pipeline Optimization**: Multiple stages of the execution pipeline run in parallel.
3. **Dynamic Thread Pool Adjustment**: The thread pool size is adjusted based on the workload and execution mode.

Sources: [mindspore/ccsrc/runtime/graph_scheduler/graph_scheduler.cc:667-722](), [mindspore/ccsrc/runtime/graph_scheduler/graph_scheduler.cc:752-779]()

## Memory Management

Memory management is a critical aspect of the Graph Scheduler's responsibilities.

### Device Memory Allocation and Deallocation

```mermaid
sequenceDiagram
    participant Actor
    participant MemoryManagerActor
    participant DeviceContext
    
    Actor->>MemoryManagerActor: Send memory allocation request
    MemoryManagerActor->>DeviceContext: AllocateMemory()
    DeviceContext-->>MemoryManagerActor: Return device address
    MemoryManagerActor-->>Actor: Return device address
    
    Note over Actor: Execute with allocated memory
    
    Actor->>MemoryManagerActor: Send memory free request
    MemoryManagerActor->>DeviceContext: FreeMemory()
    DeviceContext-->>MemoryManagerActor: Memory freed
    MemoryManagerActor-->>Actor: Acknowledgment
```

Sources: [mindspore/ccsrc/runtime/graph_scheduler/actor/kernel_actor.cc:150-300](), [mindspore/ccsrc/runtime/graph_scheduler/graph_scheduler.cc:497-508]()

### Reference Counting Mechanism

The Graph Scheduler uses a reference counting mechanism to manage memory allocation and deallocation:

1. **Static Reference Count**: Determined at compile time based on the graph structure.
2. **Dynamic Reference Count**: Adjusted at runtime based on actual execution paths.
3. **Original Reference Count**: The initial reference count value, used to reset when needed.

When the reference count of a device tensor reaches zero, it is freed automatically or returned to the memory pool.

Sources: [mindspore/ccsrc/kernel/kernel.h:72-191](), [mindspore/ccsrc/runtime/graph_scheduler/actor/kernel_actor.cc:150-191]()

## Control Flow Handling

The Graph Scheduler handles control flow operations like conditionals and loops through specialized control flow actors.

### Control Flow Actors

```mermaid
graph TD
    subgraph "Control Flow Actors"
        SwitchActor["SwitchActor<br/>(For conditionals)"]
        StackActor["StackActor<br/>(For stack operations)"]
        LoopCountActor["LoopCountActor<br/>(For loop count)"]
        GatherActor["GatherActor<br/>(For result gathering)"]
    end
    
    DataPrepareActor --> SwitchActor
    SwitchActor --> |"True Branch"| TrueExecutors["True Branch Actors"]
    SwitchActor --> |"False Branch"| FalseExecutors["False Branch Actors"]
    TrueExecutors --> GatherActor
    FalseExecutors --> GatherActor
    GatherActor --> OutputActor
```

Sources: [mindspore/ccsrc/runtime/graph_scheduler/control_node_parser.cc:35-46](), [mindspore/ccsrc/runtime/graph_scheduler/control_node_scheduler.cc:16-26]()

### Control Flow Execution

Control flow operations are executed as follows:

1. **Switch Actor**: Evaluates a condition and directs execution to either the true or false branch.
2. **Stack Actor**: Manages a stack of values for nested control flow operations.
3. **Loop Count Actor**: Manages loop iterations and termination conditions.
4. **Gather Actor**: Gathers results from different execution branches.

The control flow parser analyzes control flow nodes in the graph and creates corresponding control flow actors.

Sources: [mindspore/ccsrc/runtime/graph_scheduler/control_node_parser.cc:35-46](), [mindspore/ccsrc/runtime/graph_scheduler/control_node_scheduler.cc:16-26]()

## Runtime Optimization Techniques

The Graph Scheduler employs various optimization techniques to improve execution performance.

### Actor-Level Optimizations

1. **Batch Data Arrow Fusion**: Fuses multiple data arrows between the same pair of actors into a batch data arrow.
2. **Invalid Data Arrow Elimination**: Eliminates data arrows that don't affect execution results.
3. **Multi-Actor Fusion**: Fuses multiple actors into a single actor when possible.

Sources: [mindspore/ccsrc/runtime/graph_scheduler/graph_scheduler.cc:616-617](), [mindspore/ccsrc/runtime/graph_scheduler/graph_scheduler.cc:32-34]()

### Execution-Level Optimizations

1. **Asynchronous Kernel Launch**: Kernels are launched asynchronously to overlap computation and scheduling.
2. **Runtime Pipeline Optimization**: Different stages of the execution pipeline run in parallel.
3. **Dynamic Shape Support**: Special handling for graphs with dynamic shapes.
4. **Multi-Stream Processing**: Multiple streams are used for parallel execution on devices that support it.

Sources: [mindspore/ccsrc/runtime/graph_scheduler/graph_scheduler.cc:667-722](), [mindspore/ccsrc/runtime/graph_scheduler/graph_scheduler.cc:752-779](), [mindspore/ccsrc/runtime/graph_scheduler/graph_scheduler.cc:647-653]()

## Error Handling and Recovery

The Graph Scheduler includes mechanisms for error detection, reporting, and recovery.

### Error Detection and Recovery Flow

```mermaid
sequenceDiagram
    participant Client
    participant GraphScheduler
    participant Actors
    participant RecoveryContext
    
    Client->>GraphScheduler: Run(ActorSet, inputs)
    GraphScheduler->>Actors: Execute
    
    alt Execution Succeeds
        Actors-->>GraphScheduler: Success result
        GraphScheduler-->>Client: Return outputs
    else Execution Fails
        Actors->>GraphScheduler: Error message
        GraphScheduler->>ActorSet: Mark as failed
        GraphScheduler->>RecoveryContext: Trigger recovery
        RecoveryContext->>GraphScheduler: Reset execution
        GraphScheduler-->>Client: Throw exception
    end
```

Sources: [mindspore/ccsrc/runtime/graph_scheduler/graph_scheduler.cc:782-881](), [mindspore/ccsrc/runtime/graph_scheduler/graph_scheduler.cc:847-866]()

### Disaster Recovery and Device Synchronization

For distributed training scenarios, the Graph Scheduler supports disaster recovery:

1. **Collective Communication Reinitialization**: Reinitializes collective communication when a failure is detected.
2. **Checkpoint Restoration**: Restores from the latest checkpoint after reinitialization.
3. **Weight Synchronization**: Synchronizes weights across devices after recovery.

Sources: [mindspore/ccsrc/runtime/graph_scheduler/graph_scheduler.cc:280-304](), [mindspore/ccsrc/runtime/graph_scheduler/graph_scheduler.cc:879-880]()

## Practical Usage and Integration

The Graph Scheduler is integrated with other MindSpore components and provides interfaces for different execution scenarios.

### Integration with Session and Executor

```mermaid
sequenceDiagram
    participant Session
    participant GraphCompiler
    participant GraphScheduler
    participant DeviceContext
    
    Session->>GraphCompiler: CompileGraph(func_graph)
    GraphCompiler->>GraphCompiler: ConstructKernelGraph()
    GraphCompiler->>GraphCompiler: OptimizeGraph()
    GraphCompiler->>DeviceContext: CreateKernel()
    
    Session->>GraphScheduler: Transform(GraphCompilerInfo)
    GraphScheduler->>GraphScheduler: Build(), Link(), Optimize()
    GraphScheduler-->>Session: Return ActorSet
    
    Session->>GraphScheduler: Schedule(ActorSet)
    GraphScheduler->>GraphScheduler: Spawn actors
    
    Session->>GraphScheduler: Run(ActorSet, inputs)
    GraphScheduler->>GraphScheduler: Execute actors
    GraphScheduler-->>Session: Return outputs
```

Sources: [mindspore/ccsrc/backend/graph_compiler/backend.cc:16-66](), [mindspore/ccsrc/backend/graph_compiler/backend.cc:648-704](), [mindspore/ccsrc/runtime/graph_scheduler/graph_compiler.cc:423-517]()

### Configuration Options and Performance Tuning

The Graph Scheduler provides various configuration options for performance tuning:

1. **Thread Pool Size**: Controls the number of threads used for actor execution.
2. **Execution Strategy**: Determines how actors are scheduled (pipeline, step, etc.).
3. **Runtime Pipeline Optimization**: Enables or disables pipeline optimization.
4. **Multi-Stream Processing**: Enables or disables multi-stream processing.
5. **Dynamic Shape Support**: Controls how dynamic shapes are handled.

Sources: [mindspore/ccsrc/runtime/graph_scheduler/graph_scheduler.cc:430-495](), [mindspore/ccsrc/runtime/graph_scheduler/graph_scheduler.cc:752-779]()

## Conclusion

The Graph Scheduler is a crucial component in MindSpore's runtime system, responsible for transforming computational graphs into an actor-based execution model and managing their execution. It enables efficient parallel execution, memory management, and control flow handling. Through various optimization techniques, it improves execution performance for different scenarios, including distributed training and dynamic shape support.

---

# Page: Kernel Runtime

# Kernel Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mindspore/ccsrc/common/thread_pool.cc](mindspore/ccsrc/common/thread_pool.cc)
- [mindspore/ccsrc/include/common/thread_pool.h](mindspore/ccsrc/include/common/thread_pool.h)
- [mindspore/ccsrc/runtime/device/kernel_runtime.cc](mindspore/ccsrc/runtime/device/kernel_runtime.cc)
- [mindspore/ccsrc/runtime/device/kernel_runtime.h](mindspore/ccsrc/runtime/device/kernel_runtime.h)
- [mindspore/core/ir/device_sync.h](mindspore/core/ir/device_sync.h)

</details>



## Purpose and Scope

The Kernel Runtime system in MindSpore is responsible for managing kernel execution and device memory allocation across different hardware backends. It serves as the bridge between the compiled computation graph and the actual hardware execution, handling critical tasks like memory assignment, data movement, and kernel launching. This document covers the architecture, memory management mechanisms, and execution flow of the Kernel Runtime.

For information about the Graph Scheduler which works closely with Kernel Runtime, see [Graph Scheduler](#5.1).

Sources: [mindspore/ccsrc/runtime/device/kernel_runtime.h:52-228]()

## Architecture Overview

The Kernel Runtime sits between the Graph Scheduler and the hardware-specific backends (CPU, GPU, Ascend, etc.), providing a consistent interface for kernel execution while abstracting device-specific details.

```mermaid
graph TB
    subgraph "MindSpore Runtime Architecture"
        GraphScheduler["Graph Scheduler"]
        KernelRuntime["Kernel Runtime"]
        MemoryManager["Memory Manager"]
        
        subgraph "Device-Specific Components"
            CPURuntime["CPU Kernel Runtime"]
            GPURuntime["GPU Kernel Runtime"]
            AscendRuntime["Ascend Kernel Runtime"]
        end
        
        subgraph "Hardware"
            CPU["CPU"]
            GPU["GPU"]
            Ascend["Ascend"]
        end
    end
    
    GraphScheduler --> |"Schedules execution"| KernelRuntime
    KernelRuntime --> |"Uses"| MemoryManager
    KernelRuntime --> CPURuntime
    KernelRuntime --> GPURuntime
    KernelRuntime --> AscendRuntime
    
    CPURuntime --> CPU
    GPURuntime --> GPU
    AscendRuntime --> Ascend
```

Sources: 
- [mindspore/ccsrc/runtime/device/kernel_runtime.h:52-228]()
- [mindspore/ccsrc/runtime/device/kernel_runtime.cc:47-122]()

## Core Components

### KernelRuntime Base Class

The `KernelRuntime` serves as an abstract base class that defines the common interface for all device-specific runtime implementations. Each device type (CPU, GPU, Ascend) has its own implementation that inherits from this class.

```mermaid
classDiagram
    class KernelRuntime {
        <<abstract>>
        #device_id_: uint32_t
        #stream_: void*
        #communication_stream_: void*
        #mem_manager_: shared_ptr<MemoryManager>
        +Init() bool
        +Load(KernelGraph, bool) bool
        +Run(KernelGraph, bool) bool
        +AssignMemory(KernelGraph)
        +RunOpAssignMemory(vector<TensorPtr>, KernelGraph, bool)
        +GetTargetDeviceType() DeviceType
    }
    
    KernelRuntime <|-- CPUKernelRuntime
    KernelRuntime <|-- GPUKernelRuntime
    KernelRuntime <|-- AscendKernelRuntime
    
    class MemoryManager {
        <<abstract>>
        +MallocMem(MemType, size_t, DeviceAddressPtr) uint8_t*
        +MallocOutputMem(AnfNodePtr, size_t, MemType, size_t, DeviceAddressPtr, bool) uint8_t*
        +MallocWorkSpaceMem(AnfNodePtr, size_t, MemType, size_t) uint8_t*
    }
    
    KernelRuntime --> MemoryManager : uses
```

Sources: 
- [mindspore/ccsrc/runtime/device/kernel_runtime.h:52-228]()
- [mindspore/ccsrc/runtime/device/kernel_runtime.cc:122-147]()

### Device Address and Synchronization

The Kernel Runtime system manages memory through device addresses that abstract the actual memory locations on different hardware. The `DeviceSync` interface ensures data consistency between host and device memory.

```mermaid
classDiagram
    class DeviceSync {
        <<interface>>
        +SyncDeviceToHost(size_t, void*) bool
        +SyncHostToDevice(size_t, void*) bool
        +SyncDeviceToHost(ShapeVector, size_t, TypeId, void*) bool
        +SyncHostToDevice(ShapeVector, size_t, TypeId, void*) bool
        +GetMutablePtr() void*
        +ClearDeviceMemory()
    }
    
    class DeviceAddress {
        +GetPtr() void*
        +size() size_t
        +GetDeviceType() DeviceType
        +format() string
        +type_id() TypeId
    }
    
    DeviceAddress --|> DeviceSync : implements
```

Sources:
- [mindspore/core/ir/device_sync.h:32-71]()

## Memory Management

The Kernel Runtime is responsible for assigning and managing device memory for inputs, outputs, workspaces, and parameters. It handles different memory types:

1. **Static Memory** - Allocated during graph compilation
2. **Dynamic Memory** - Allocated during runtime execution
3. **Communication Memory** - Specialized memory for distributed training operations

### Memory Assignment Process

```mermaid
flowchart TD
    A["AssignMemory()"] --> B["UseMemScheduler?"]
    
    B -->|"Yes"| C["AssignStaticMemoryValueNode()"]
    B -->|"Yes"| D["ResetNodeAddress()"]
    B -->|"Yes"| E["AddCommunicationMemInfo()"]
    
    B -->|"No"| F["AssignStaticMemory()"]
    B -->|"No"| G["AssignDynamicMemory()"]
    
    F --> H["AssignStaticMemoryInput()"]
    F --> I["AssignStaticMemoryValueNode()"]
    F --> J["AssignStaticMemoryOutput()"]
    
    A --> K["UpdateRefNodeOutputMem()"]
```

Sources:
- [mindspore/ccsrc/runtime/device/kernel_runtime.cc:171-185]()
- [mindspore/ccsrc/runtime/device/kernel_runtime.cc:397-401]()
- [mindspore/ccsrc/runtime/device/kernel_runtime.cc:572-637]()
- [mindspore/ccsrc/runtime/device/kernel_runtime.cc:690-719]()
- [mindspore/ccsrc/runtime/device/kernel_runtime.cc:757-766]()

### Communication Memory Handling

The Kernel Runtime provides special handling for communication operations (like AllReduce, AllGather) in distributed training scenarios. It allocates continuous memory for these operations to optimize performance.

```mermaid
graph TB
    subgraph "Communication Memory Management"
        AssignCommunicationNodeMem["AssignCommunicationNodeMem()"]
        AssignCommunicationNodeInputMem["AssignCommunicationNodeInputMem()"]
        AssignCommunicationNodeOutputMem["AssignCommunicationNodeOutputMem()"]
        AssignWorkSpaceMem["AssignWorkSpaceMem()"]
        
        MallocContinuousMemFromMemPool["MallocContinuousMemFromMemPool()"]
    end
    
    AssignCommunicationNodeMem --> AssignCommunicationNodeInputMem
    AssignCommunicationNodeMem --> AssignCommunicationNodeOutputMem
    AssignCommunicationNodeMem --> AssignWorkSpaceMem
    
    AssignCommunicationNodeInputMem --> MallocContinuousMemFromMemPool
    AssignCommunicationNodeOutputMem --> MallocContinuousMemFromMemPool
```

Sources:
- [mindspore/ccsrc/runtime/device/kernel_runtime.cc:768-775]()
- [mindspore/ccsrc/runtime/device/kernel_runtime.cc:777-848]()
- [mindspore/ccsrc/runtime/device/kernel_runtime.cc:869-945]()

## Kernel Execution

The Kernel Runtime is responsible for launching kernels on their respective devices. It handles the preparation of input/output addresses, workspace allocation, and execution synchronization.

### Launch Process

```mermaid
flowchart TD
    A["Run(KernelGraph, bool)"] --> B["LaunchKernels(KernelGraph)"]
    B --> C["For each kernel in execution order"]
    C --> D["LaunchKernel(kernel)"]
    D --> E["GenLaunchArgs()"]
    E --> F["Device-specific kernel launch"]
    F --> G["SyncStream() if needed"]
```

Sources:
- [mindspore/ccsrc/runtime/device/kernel_runtime.h:73-75]()
- [mindspore/ccsrc/runtime/device/kernel_runtime.h:95-96]()

### Thread Management

For operations that can benefit from parallelization, the Kernel Runtime leverages the ThreadPool to execute tasks across multiple CPU cores.

```mermaid
classDiagram
    class ThreadPool {
        -max_thread_num_: size_t
        -sync_run_threads_: vector~unique_ptr~thread~~
        -contexts_: vector~shared_ptr~ThreadContext~~
        +GetInstance() ThreadPool&
        +SyncRun(vector~Task~, vector~int~) bool
        +SetCpuAffinity(vector~int~) bool
    }
    
    class ThreadContext {
        +mutex: std::mutex
        +cond_var: unique_ptr~condition_variable~
        +task: const Task*
    }
    
    ThreadPool --> ThreadContext : contains
```

Sources:
- [mindspore/ccsrc/include/common/thread_pool.h:61-88]()
- [mindspore/ccsrc/common/thread_pool.cc:27-65]()
- [mindspore/ccsrc/common/thread_pool.cc:142-207]()

## PyNative Mode Support

The Kernel Runtime provides specialized handling for PyNative mode (immediate execution), which differs from the standard Graph mode execution:

1. In Graph mode, memory is typically pre-allocated during graph compilation
2. In PyNative mode, memory is allocated on-demand for each individual operator

The runtime uses `RunOpAssignMemory()` for PyNative mode memory allocation, which handles each operator separately.

```mermaid
flowchart TD
    A["RunOpAssignMemory()"] --> B["Reset dynamic memory"]
    B --> C["For each node in execution order"]
    C --> D["AssignCommunicationOutputFromMemoryPool()"]
    C --> E["AssignCommunicationInputFromMemoryPool()"]
    A --> F["RunOpAssignInputMemory()"]
    A --> G["AssignStaticMemoryValueNode()"]
    A --> H["For each node in execution order"]
    H --> I["RunOpAssignOutputMemory()"]
    H --> J["RunOpAssignWorkSpaceMemory()"]
    A --> K["UpdateRefNodeOutputMem()"]
```

Sources:
- [mindspore/ccsrc/runtime/device/kernel_runtime.cc:327-345]()
- [mindspore/ccsrc/runtime/device/kernel_runtime.cc:403-452]()
- [mindspore/ccsrc/runtime/device/kernel_runtime.cc:453-504]()
- [mindspore/ccsrc/runtime/device/kernel_runtime.cc:506-523]()

## Device-Specific Implementations

While the `KernelRuntime` class defines the common interface, each device type has its specific implementation:

| Device | Implementation Details |
|--------|------------------------|
| CPU | Simplest implementation with direct memory access |
| GPU | Uses CUDA/cuDNN for kernel execution and memory management |
| Ascend | Uses Huawei's Ascend hardware and ACL (Ascend Compute Library) |

Each implementation must provide:

1. Device-specific memory allocation
2. Device-specific kernel launch mechanisms
3. Device-specific data synchronization
4. Device-specific stream (execution queue) management

Sources:
- [mindspore/ccsrc/runtime/device/kernel_runtime.h:52-228]()
- [mindspore/ccsrc/runtime/device/kernel_runtime.cc:149-152]()

## Reference Management

The Kernel Runtime includes mechanisms for handling references between nodes in the graph, ensuring that memory sharing is properly managed:

```mermaid
flowchart TD
    A["UpdateRefNodeOutputMem()"] --> B["For each kernel in execution order"]
    B --> C["UpdateSingleRefNodeMem(kernel, false)"]
    A --> D["For each kernel in reverse order"]
    D --> E["UpdateSingleRefNodeMem(kernel, true)"]
    
    C --> F["For each output of kernel"]
    F --> G["Check if output is in RefOutputMap"]
    G --> H["Update address if needed"]
    
    E --> I["Similar process in reverse"]
```

Sources:
- [mindspore/ccsrc/runtime/device/kernel_runtime.cc:721-766]()

## Integration with Graph Scheduler

The Kernel Runtime works closely with the Graph Scheduler ([#5.1](#5.1)), with the following division of responsibilities:

1. **Graph Scheduler** determines the execution order of kernels and manages control flow
2. **Kernel Runtime** handles the actual memory allocation and kernel execution

The Graph Scheduler calls into the Kernel Runtime's methods like `AssignMemory()`, `Load()`, and `Run()` to prepare for and execute the computational graph.

Sources:
- [mindspore/ccsrc/runtime/device/kernel_runtime.h:56-75]()

## Summary

The Kernel Runtime is a crucial component of MindSpore's execution framework, responsible for bridging the gap between the compiled computation graph and the actual hardware execution. It provides an abstraction over different hardware backends, handles memory management, and ensures efficient kernel execution. Understanding the Kernel Runtime is essential for anyone looking to optimize MindSpore performance or extend it to new hardware platforms.

---

# Page: Parallel Execution

# Parallel Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mindspore/ccsrc/frontend/parallel/allreduce_fusion/allreduce_fusion.cc](mindspore/ccsrc/frontend/parallel/allreduce_fusion/allreduce_fusion.cc)
- [mindspore/ccsrc/frontend/parallel/allreduce_fusion/allreduce_fusion.h](mindspore/ccsrc/frontend/parallel/allreduce_fusion/allreduce_fusion.h)
- [mindspore/ccsrc/frontend/parallel/allreduce_fusion/step_allreduce_fusion.cc](mindspore/ccsrc/frontend/parallel/allreduce_fusion/step_allreduce_fusion.cc)
- [mindspore/ccsrc/frontend/parallel/auto_parallel/costmodel.h](mindspore/ccsrc/frontend/parallel/auto_parallel/costmodel.h)
- [mindspore/ccsrc/frontend/parallel/auto_parallel/dp_algo_costmodel.cc](mindspore/ccsrc/frontend/parallel/auto_parallel/dp_algo_costmodel.cc)
- [mindspore/ccsrc/frontend/parallel/auto_parallel/dp_algo_costmodel.h](mindspore/ccsrc/frontend/parallel/auto_parallel/dp_algo_costmodel.h)
- [mindspore/ccsrc/frontend/parallel/auto_parallel/edge_costmodel.cc](mindspore/ccsrc/frontend/parallel/auto_parallel/edge_costmodel.cc)
- [mindspore/ccsrc/frontend/parallel/auto_parallel/edge_costmodel.h](mindspore/ccsrc/frontend/parallel/auto_parallel/edge_costmodel.h)
- [mindspore/ccsrc/frontend/parallel/auto_parallel/graph_costmodel.cc](mindspore/ccsrc/frontend/parallel/auto_parallel/graph_costmodel.cc)
- [mindspore/ccsrc/frontend/parallel/auto_parallel/graph_costmodel.h](mindspore/ccsrc/frontend/parallel/auto_parallel/graph_costmodel.h)
- [mindspore/ccsrc/frontend/parallel/auto_parallel/operator_costmodel.cc](mindspore/ccsrc/frontend/parallel/auto_parallel/operator_costmodel.cc)
- [mindspore/ccsrc/frontend/parallel/auto_parallel/operator_costmodel.h](mindspore/ccsrc/frontend/parallel/auto_parallel/operator_costmodel.h)
- [mindspore/ccsrc/frontend/parallel/auto_parallel/rec_core/rec_cost.cc](mindspore/ccsrc/frontend/parallel/auto_parallel/rec_core/rec_cost.cc)
- [mindspore/ccsrc/frontend/parallel/auto_parallel/rec_core/rec_cost.h](mindspore/ccsrc/frontend/parallel/auto_parallel/rec_core/rec_cost.h)
- [mindspore/ccsrc/frontend/parallel/auto_parallel/rec_core/rec_generate_strategy.cc](mindspore/ccsrc/frontend/parallel/auto_parallel/rec_core/rec_generate_strategy.cc)
- [mindspore/ccsrc/frontend/parallel/auto_parallel/rec_core/rec_generate_strategy.h](mindspore/ccsrc/frontend/parallel/auto_parallel/rec_core/rec_generate_strategy.h)
- [mindspore/ccsrc/frontend/parallel/auto_parallel/rec_core/rec_graph.h](mindspore/ccsrc/frontend/parallel/auto_parallel/rec_core/rec_graph.h)
- [mindspore/ccsrc/frontend/parallel/auto_parallel/rec_core/rec_parse_graph.cc](mindspore/ccsrc/frontend/parallel/auto_parallel/rec_core/rec_parse_graph.cc)
- [mindspore/ccsrc/frontend/parallel/auto_parallel/rec_core/rec_parse_graph.h](mindspore/ccsrc/frontend/parallel/auto_parallel/rec_core/rec_parse_graph.h)
- [mindspore/ccsrc/frontend/parallel/auto_parallel/rec_core/rec_partition.cc](mindspore/ccsrc/frontend/parallel/auto_parallel/rec_core/rec_partition.cc)
- [mindspore/ccsrc/frontend/parallel/auto_parallel/rec_core/rec_partition.h](mindspore/ccsrc/frontend/parallel/auto_parallel/rec_core/rec_partition.h)
- [mindspore/ccsrc/frontend/parallel/costmodel_context.cc](mindspore/ccsrc/frontend/parallel/costmodel_context.cc)
- [mindspore/ccsrc/frontend/parallel/costmodel_context.h](mindspore/ccsrc/frontend/parallel/costmodel_context.h)
- [mindspore/ccsrc/frontend/parallel/device_manager.cc](mindspore/ccsrc/frontend/parallel/device_manager.cc)
- [mindspore/ccsrc/frontend/parallel/device_manager.h](mindspore/ccsrc/frontend/parallel/device_manager.h)
- [mindspore/ccsrc/frontend/parallel/dynamic_creator.h](mindspore/ccsrc/frontend/parallel/dynamic_creator.h)
- [mindspore/ccsrc/frontend/parallel/graph_util/node_info.cc](mindspore/ccsrc/frontend/parallel/graph_util/node_info.cc)
- [mindspore/ccsrc/frontend/parallel/graph_util/node_info.h](mindspore/ccsrc/frontend/parallel/graph_util/node_info.h)
- [mindspore/ccsrc/frontend/parallel/graph_util/pipeline_split_utils.cc](mindspore/ccsrc/frontend/parallel/graph_util/pipeline_split_utils.cc)
- [mindspore/ccsrc/frontend/parallel/graph_util/pipeline_split_utils.h](mindspore/ccsrc/frontend/parallel/graph_util/pipeline_split_utils.h)
- [mindspore/ccsrc/frontend/parallel/group_manager.cc](mindspore/ccsrc/frontend/parallel/group_manager.cc)
- [mindspore/ccsrc/frontend/parallel/group_manager.h](mindspore/ccsrc/frontend/parallel/group_manager.h)
- [mindspore/ccsrc/frontend/parallel/node_check.cc](mindspore/ccsrc/frontend/parallel/node_check.cc)
- [mindspore/ccsrc/frontend/parallel/node_check.h](mindspore/ccsrc/frontend/parallel/node_check.h)
- [mindspore/ccsrc/frontend/parallel/ops_info/activation_info.cc](mindspore/ccsrc/frontend/parallel/ops_info/activation_info.cc)
- [mindspore/ccsrc/frontend/parallel/ops_info/activation_info.h](mindspore/ccsrc/frontend/parallel/ops_info/activation_info.h)
- [mindspore/ccsrc/frontend/parallel/ops_info/arithmetic_info.cc](mindspore/ccsrc/frontend/parallel/ops_info/arithmetic_info.cc)
- [mindspore/ccsrc/frontend/parallel/ops_info/arithmetic_info.h](mindspore/ccsrc/frontend/parallel/ops_info/arithmetic_info.h)
- [mindspore/ccsrc/frontend/parallel/ops_info/bias_add_info.cc](mindspore/ccsrc/frontend/parallel/ops_info/bias_add_info.cc)
- [mindspore/ccsrc/frontend/parallel/ops_info/bias_add_info.h](mindspore/ccsrc/frontend/parallel/ops_info/bias_add_info.h)
- [mindspore/ccsrc/frontend/parallel/ops_info/concat_info.cc](mindspore/ccsrc/frontend/parallel/ops_info/concat_info.cc)
- [mindspore/ccsrc/frontend/parallel/ops_info/concat_info.h](mindspore/ccsrc/frontend/parallel/ops_info/concat_info.h)
- [mindspore/ccsrc/frontend/parallel/ops_info/layer_norm_info.cc](mindspore/ccsrc/frontend/parallel/ops_info/layer_norm_info.cc)
- [mindspore/ccsrc/frontend/parallel/ops_info/layer_norm_info.h](mindspore/ccsrc/frontend/parallel/ops_info/layer_norm_info.h)
- [mindspore/ccsrc/frontend/parallel/ops_info/matmul_info.cc](mindspore/ccsrc/frontend/parallel/ops_info/matmul_info.cc)
- [mindspore/ccsrc/frontend/parallel/ops_info/matmul_info.h](mindspore/ccsrc/frontend/parallel/ops_info/matmul_info.h)
- [mindspore/ccsrc/frontend/parallel/ops_info/operator_info.cc](mindspore/ccsrc/frontend/parallel/ops_info/operator_info.cc)
- [mindspore/ccsrc/frontend/parallel/ops_info/operator_info.h](mindspore/ccsrc/frontend/parallel/ops_info/operator_info.h)
- [mindspore/ccsrc/frontend/parallel/ops_info/ops_utils.h](mindspore/ccsrc/frontend/parallel/ops_info/ops_utils.h)
- [mindspore/ccsrc/frontend/parallel/ops_info/stand_alone_info.cc](mindspore/ccsrc/frontend/parallel/ops_info/stand_alone_info.cc)
- [mindspore/ccsrc/frontend/parallel/ops_info/stand_alone_info.h](mindspore/ccsrc/frontend/parallel/ops_info/stand_alone_info.h)
- [mindspore/ccsrc/frontend/parallel/ops_info/transpose_info.cc](mindspore/ccsrc/frontend/parallel/ops_info/transpose_info.cc)
- [mindspore/ccsrc/frontend/parallel/ops_info/transpose_info.h](mindspore/ccsrc/frontend/parallel/ops_info/transpose_info.h)
- [mindspore/ccsrc/frontend/parallel/parameter_manager.cc](mindspore/ccsrc/frontend/parallel/parameter_manager.cc)
- [mindspore/ccsrc/frontend/parallel/parameter_manager.h](mindspore/ccsrc/frontend/parallel/parameter_manager.h)
- [mindspore/ccsrc/frontend/parallel/pass/handle_group_info.cc](mindspore/ccsrc/frontend/parallel/pass/handle_group_info.cc)
- [mindspore/ccsrc/frontend/parallel/pass/handle_group_info.h](mindspore/ccsrc/frontend/parallel/pass/handle_group_info.h)
- [mindspore/ccsrc/frontend/parallel/pass/micro_interleaved_order_control.h](mindspore/ccsrc/frontend/parallel/pass/micro_interleaved_order_control.h)
- [mindspore/ccsrc/frontend/parallel/pass/overlap_opt_shard_in_pipeline.cc](mindspore/ccsrc/frontend/parallel/pass/overlap_opt_shard_in_pipeline.cc)
- [mindspore/ccsrc/frontend/parallel/pass/overlap_opt_shard_in_pipeline.h](mindspore/ccsrc/frontend/parallel/pass/overlap_opt_shard_in_pipeline.h)
- [mindspore/ccsrc/frontend/parallel/pass/swap_dp_allreduce_reducescatter.cc](mindspore/ccsrc/frontend/parallel/pass/swap_dp_allreduce_reducescatter.cc)
- [mindspore/ccsrc/frontend/parallel/pass/swap_dp_allreduce_reducescatter.h](mindspore/ccsrc/frontend/parallel/pass/swap_dp_allreduce_reducescatter.h)
- [mindspore/ccsrc/frontend/parallel/pipeline_transformer/pipeline_transformer.cc](mindspore/ccsrc/frontend/parallel/pipeline_transformer/pipeline_transformer.cc)
- [mindspore/ccsrc/frontend/parallel/pipeline_transformer/pipeline_transformer.h](mindspore/ccsrc/frontend/parallel/pipeline_transformer/pipeline_transformer.h)
- [mindspore/ccsrc/frontend/parallel/step_auto_parallel.cc](mindspore/ccsrc/frontend/parallel/step_auto_parallel.cc)
- [mindspore/ccsrc/frontend/parallel/step_auto_parallel.h](mindspore/ccsrc/frontend/parallel/step_auto_parallel.h)
- [mindspore/ccsrc/frontend/parallel/step_parallel.cc](mindspore/ccsrc/frontend/parallel/step_parallel.cc)
- [mindspore/ccsrc/frontend/parallel/step_parallel.h](mindspore/ccsrc/frontend/parallel/step_parallel.h)
- [mindspore/ccsrc/frontend/parallel/step_parallel_utils.cc](mindspore/ccsrc/frontend/parallel/step_parallel_utils.cc)
- [mindspore/ccsrc/frontend/parallel/step_parallel_utils.h](mindspore/ccsrc/frontend/parallel/step_parallel_utils.h)
- [mindspore/ccsrc/frontend/parallel/strategy.h](mindspore/ccsrc/frontend/parallel/strategy.h)
- [mindspore/python/mindspore/ops/_grad_experimental/grad_comm_ops.py](mindspore/python/mindspore/ops/_grad_experimental/grad_comm_ops.py)
- [mindspore/python/mindspore/parallel/_tensor.py](mindspore/python/mindspore/parallel/_tensor.py)
- [mindspore/python/mindspore/parallel/_utils.py](mindspore/python/mindspore/parallel/_utils.py)
- [tests/ut/cpp/parallel/auto_parallel/rec_partition_test.cc](tests/ut/cpp/parallel/auto_parallel/rec_partition_test.cc)
- [tests/ut/python/parallel/test_autoparallel_rec_shared_param_strmodif.py](tests/ut/python/parallel/test_autoparallel_rec_shared_param_strmodif.py)
- [tests/ut/python/parallel/test_concat.py](tests/ut/python/parallel/test_concat.py)
- [tests/ut/python/parallel/test_dynamic_data_sink.py](tests/ut/python/parallel/test_dynamic_data_sink.py)
- [tests/ut/python/parallel/test_layout_compare.py](tests/ut/python/parallel/test_layout_compare.py)
- [tests/ut/python/parallel/test_pipeline_inference.py](tests/ut/python/parallel/test_pipeline_inference.py)
- [tests/ut/python/parallel/test_pipeline_shared_parameter.py](tests/ut/python/parallel/test_pipeline_shared_parameter.py)
- [tests/ut/python/parallel/test_pipeline_split.py](tests/ut/python/parallel/test_pipeline_split.py)
- [tests/ut/python/parallel/test_stand_alone.py](tests/ut/python/parallel/test_stand_alone.py)

</details>



## Introduction

Parallel Execution in MindSpore refers to the framework and mechanisms that enable distributed training of neural networks across multiple devices and nodes. MindSpore supports various parallelism strategies including data parallelism, model parallelism, pipeline parallelism, and hybrid parallelism to address the challenges of training large-scale models efficiently.

This document explains the architecture, components, and principles of MindSpore's parallel execution subsystem, which enables automatic or semi-automatic partitioning of computation graphs and execution across multiple computing devices.

Sources:
- [mindspore/ccsrc/frontend/parallel/step_parallel.cc:1-243]()
- [mindspore/python/mindspore/parallel/_utils.py:1-42]()

## Parallel Execution Architecture

The parallel execution system in MindSpore consists of multiple interdependent components that work together to optimize and distribute neural network training across devices.

```mermaid
flowchart TB
    subgraph "Parallel Context Management"
        ParallelContext["ParallelContext"] --> ParallelMode{"Parallel Mode"}
        ParallelMode -->|"AUTO_PARALLEL"| AutoParallel["Auto Strategy Search"]
        ParallelMode -->|"SEMI_AUTO_PARALLEL"| SemiAutoParallel["Semi-auto Parallelism"]
        ParallelMode -->|"DATA_PARALLEL"| DataParallel["Data Parallelism"]
        ParallelMode -->|"HYBRID_PARALLEL"| HybridParallel["Hybrid Parallelism"]
        ParallelMode -->|"STAND_ALONE"| StandAlone["Stand Alone"]
    end

    subgraph "Device Management"
        DeviceManager["DeviceManager"] --> DeviceMatrix["Device Matrix"]
        DeviceManager --> DeviceNum["Device Number"]
        DeviceManager --> StageNum["Stage Number"]
        DeviceManager --> StageID["Stage ID"]
    end

    subgraph "Strategy Generation"
        StrategySearch["Strategy Search"] --> DP["Dynamic Programming"]
        StrategySearch --> RP["Recursive Programming"]
        StrategySearch --> SP["Sharding Propagation"]
        CostModel["Cost Model"] --> GraphCostModel["Graph Cost Model"]
        CostModel --> EdgeCostModel["Edge Cost Model"]
        CostModel --> OperatorCostModel["Operator Cost Model"]
    end

    subgraph "Graph Transformation"
        StepParallel["StepParallel"] --> StrategyApplication["Strategy Application"]
        StrategyApplication --> TensorRedistribution["Tensor Redistribution"]
        StrategyApplication --> CommOpInsertion["Communication Op Insertion"]
        PipelineTransformer["PipelineTransformer"] --> Coloring["Graph Coloring"]
        PipelineTransformer --> CutGraph["Graph Cutting"]
        PipelineTransformer --> MicroBatchInsertion["Micro-Batch Insertion"]
    end

    ParallelContext -- "Configure" --> DeviceManager
    ParallelContext -- "Select" --> StrategySearch
    StrategySearch -- "Uses" --> CostModel
    DeviceManager -- "Informs" --> StepParallel
    StepParallel -- "Transforms" --> PipelineTransformer

    classDef noColor fill:#fff;
    class ParallelContext,DeviceManager,StrategySearch,CostModel,StepParallel,PipelineTransformer,ParallelMode,AutoParallel,SemiAutoParallel,DataParallel,HybridParallel,StandAlone,DeviceMatrix,DeviceNum,StageNum,StageID,DP,RP,SP,GraphCostModel,EdgeCostModel,OperatorCostModel,StrategyApplication,TensorRedistribution,CommOpInsertion,Coloring,CutGraph,MicroBatchInsertion noColor;
```

Sources:
- [mindspore/ccsrc/frontend/parallel/step_parallel.cc:1-243]()
- [mindspore/ccsrc/frontend/parallel/device_manager.cc:1-100]()
- [mindspore/ccsrc/frontend/parallel/step_auto_parallel.cc:128-214]()
- [mindspore/ccsrc/frontend/parallel/pipeline_transformer/pipeline_transformer.cc:176-475]()

## Parallel Context

The Parallel Context is a central component that manages configurations for parallelism in MindSpore. It stores and provides access to various parameters that control how a model is distributed across devices.

```mermaid
classDiagram
    class ParallelContext {
        +parallel_mode: string
        +device_num: int
        +gradients_mean: bool
        +gradient_fp32_sync: bool
        +loss_repeated_mean: bool
        +auto_parallel_search_mode: string
        +strategy_ckpt_load_file: string
        +strategy_ckpt_save_file: string
        +set_parallel_mode()
        +set_device_num()
        +set_gradients_mean()
        +set_gradient_fp32_sync()
        +set_strategy_search_mode()
        +get_parallel_mode()
        +get_device_num()
        +get_gradient_fp32_sync()
        +get_strategy_search_mode()
    }
```

The Parallel Context can be configured with different parallel modes:

| Parallel Mode | Description |
|---------------|-------------|
| AUTO_PARALLEL | Automatically searches for the optimal parallelization strategy |
| SEMI_AUTO_PARALLEL | Partially specified by user, partially determined automatically |
| DATA_PARALLEL | Traditional data parallelism where each device processes different batches |
| HYBRID_PARALLEL | Combination of data, model and pipeline parallelism |
| STAND_ALONE | Single device execution without parallelism |

Sources:
- [mindspore/python/mindspore/parallel/_utils.py:33-36]()
- [mindspore/ccsrc/frontend/parallel/step_auto_parallel.cc:101-124]()

## Device Management

The Device Manager handles the allocation of devices for distributed execution. It manages the device matrix, which maps logical parallelism dimensions to physical devices.

```mermaid
classDiagram
    class DeviceManager {
        -RankList global_device_list
        -int64_t stage_num
        -int64_t device_num_per_stage
        -int64_t global_rank
        -int64_t stage_id
        +Init()
        +CreateGroupForPipelineParallel()
        +FindRankListByHashName()
        +GetDeviceListInThisStage()
        +GetDeviceListByStageId()
        +DeviceNum()
        +global_rank()
        +stage_id()
        +stage_num()
    }
```

For pipeline parallelism, the device manager also assigns devices to different pipeline stages.

Sources:
- [mindspore/ccsrc/frontend/parallel/device_manager.cc:1-100]()
- [mindspore/ccsrc/frontend/parallel/ops_info/operator_info.h:126-135]()

## Operator Information for Parallelism

Each operator in MindSpore's computational graph has associated parallelism information that describes how it should be partitioned across devices.

```mermaid
classDiagram
    class OperatorInfo {
        +std::string name
        +Shapes inputs_shape
        +Shapes outputs_shape
        +PrimitiveAttrs attrs
        +std::vector~bool~ is_parameter
        +Init()
        +GenerateStrategies()
        +SetCostUnderStrategy()
        +CheckStrategyByVector()
    }

    class MatMulInfo {
        -bool transpose_a
        -bool transpose_b
        -std::vector~int~ batch_dims
        +InferForwardCommunication()
        +GenerateStrategies()
        +GetCommonShape()
        +CheckStrategy()
    }

    class ActivationInfo {
        +GenerateStrategies()
        +SetCostUnderStrategy()
    }

    OperatorInfo <|-- MatMulInfo
    OperatorInfo <|-- ActivationInfo
```

The `OperatorInfo` base class defines methods for generating valid parallelization strategies and calculating their costs. Different operator types inherit from it and implement specialized logic.

Sources:
- [mindspore/ccsrc/frontend/parallel/ops_info/operator_info.h:117-599]()
- [mindspore/ccsrc/frontend/parallel/ops_info/matmul_info.cc:38-93]()
- [mindspore/ccsrc/frontend/parallel/ops_info/activation_info.cc:1-25]()

## Strategy Generation and Search

MindSpore supports several algorithms for searching and determining the best parallelization strategy.

```mermaid
flowchart TD
    subgraph "Strategy Search Process"
        Start["Start Strategy Search"] --> Mode{"Strategy Search Mode"}
        Mode -->|"Dynamic Programming"| DP["Dynamic Programming Search"]
        Mode -->|"Recursive Programming"| RP["Recursive Strategy Search"]
        Mode -->|"Sharding Propagation"| SP["Sharding Propagation"]
        
        DP --> CostModel["Operator Cost Models"]
        RP --> PropagateInputs["PropagateFromInputs()"]
        RP --> PropagateOutputs["PropagateFromOutputs()"]
        SP --> ShardingPropRules["Sharding Propagation Rules"]
        
        CostModel --> OptimalStrategy["Optimal Strategy"]
        PropagateInputs --> RPStrategy["RP Strategy"]
        PropagateOutputs --> RPStrategy
        ShardingPropRules --> SPStrategy["SP Strategy"]
        
        OptimalStrategy --> Apply["Apply Strategy"]
        RPStrategy --> Apply
        SPStrategy --> Apply
    end
```

The strategy search algorithms include:

| Search Mode | Description | Benefits |
|-------------|-------------|----------|
| Dynamic Programming | Uses cost models to find the optimal strategy | Optimal performance but higher search cost |
| Recursive Programming | Propagates strategies from inputs to outputs and vice versa | Faster than DP, good for large models |
| Sharding Propagation | Propagates sharding specifications through the graph | Efficient for very large models, works with limited memory |

Sources:
- [mindspore/ccsrc/frontend/parallel/step_auto_parallel.cc:65-88]()
- [mindspore/ccsrc/frontend/parallel/auto_parallel/rec_core/rec_generate_strategy.cc:111-120]()
- [mindspore/ccsrc/frontend/parallel/auto_parallel/rec_core/rec_generate_strategy.h:32-88]()

## Tensor Redistribution

When two connected operators have different parallelization strategies, tensor redistribution is needed to transform the data between them.

```mermaid
flowchart TB
    subgraph "Tensor Redistribution Process"
        direction TB
        OpA["Operator A with Strategy S1"] --> OutputTensor["Output Tensor with Layout L1"]
        OutputTensor --> Redistribution["Tensor Redistribution"]
        Redistribution --> InputTensor["Input Tensor with Layout L2"]
        InputTensor --> OpB["Operator B with Strategy S2"]
        
        Redistribution --> |"If needed"| AllGather["AllGather"]
        Redistribution --> |"If needed"| AllToAll["AllToAll"]
        Redistribution --> |"If needed"| Split["Split"]
        Redistribution --> |"If needed"| Concat["Concat"]
    end
```

This mechanism inserts the necessary communication operators (like AllGather, AllReduce, Split) when data needs to be rearranged between operators with different distribution patterns.

Sources:
- [mindspore/ccsrc/frontend/parallel/step_parallel.cc:514-607]()
- [mindspore/ccsrc/frontend/parallel/step_parallel_utils.cc:429-545]()

## Pipeline Parallelism

Pipeline parallelism splits the model vertically across stages, with each stage executing on different devices and processing data in a pipeline fashion.

```mermaid
flowchart LR
    subgraph "Pipeline Parallel Execution"
        direction TB
        Input["Input Data"] --> Micro["Micro Batch Division"]
        
        subgraph "Stage 0"
            S0L1["Layer 1"] --> S0L2["Layer 2"]
        end
        
        subgraph "Stage 1"
            S1L3["Layer 3"] --> S1L4["Layer 4"]
        end
        
        subgraph "Stage 2"
            S2L5["Layer 5"] --> S2L6["Layer 6"]
        end
        
        Micro -->|"Micro-batch 0"| S0L1
        S0L2 -->|"Send/Receive"| S1L3
        S1L4 -->|"Send/Receive"| S2L5
        S2L6 --> Output["Output"]
    end
```

The `PipelineTransformer` class handles:
1. Graph coloring to identify stages
2. Graph cutting to separate stages
3. Send/Receive operator insertion for cross-stage communication
4. Micro-batch insertion for pipeline execution

Sources:
- [mindspore/ccsrc/frontend/parallel/pipeline_transformer/pipeline_transformer.cc:176-475]()
- [mindspore/ccsrc/frontend/parallel/pipeline_transformer/pipeline_transformer.h:42-67]()
- [mindspore/ccsrc/frontend/parallel/graph_util/pipeline_split_utils.cc:58-163]()

## Step Parallel Process

The main parallel execution process in MindSpore is implemented in the `StepParallel` function, which transforms the computation graph for distributed execution.

```mermaid
flowchart TB
    subgraph "StepParallel Process"
        direction TB
        Input["Input Graph"] --> MarkForward["Mark Forward Nodes"]
        MarkForward --> ExtractInfo["Extract Operator Information"]
        ExtractInfo --> ParallelCC["Parallel CNode Creator"]
        ParallelCC --> InsertComm["Insert Communication Operators"]
        InsertComm --> Redistribution["Insert Redistribution Operators"]
        Redistribution --> Output["Parallel Execution Graph"]
    end
```

Key steps in this process include:
1. Marking forward-computation nodes
2. Extracting operator information
3. Creating parallel computation nodes
4. Inserting communication operators for gradient synchronization
5. Inserting redistribution operators for tensor layout transformation

Sources:
- [mindspore/ccsrc/frontend/parallel/step_parallel.cc:1-243]()
- [mindspore/ccsrc/frontend/parallel/step_parallel_utils.cc:72-83]()

## Cost Models for Strategy Selection

MindSpore uses various cost models to evaluate and select parallelization strategies.

```mermaid
classDiagram
    class CostModel {
        +double communication_cost
        +double computation_cost
        +double communication_without_para_cost
        +double communication_with_para_cost
        +double memory_cost
        +CalculateCommunicationCost()
        +CalculateComputationCost()
        +CalculateMemoryCost()
    }

    class OperatorCost {
        +Slog()
        +PReduce()
        +PCommunicationOutput()
        +PCommunicationBiasAdd()
        +PCommunicationIn2Out()
    }

    class GraphCostModel {
        -std::vector<std::shared_ptr<Edge>> edges_
        -std::vector<std::shared_ptr<OperatorInfo>> ops_
        +Init()
        +CalculateEdgeCost()
        +CalculateOpsAndEdgesCost()
    }

    class EdgeCostModel {
        -std::vector<std::shared_ptr<Edge>> edges_
        +CalculateEdgesCost()
    }

    CostModel <|-- OperatorCost
    CostModel <|-- GraphCostModel
    CostModel <|-- EdgeCostModel
```

These cost models consider:
1. Computation costs - execution time for operators
2. Communication costs - data exchange between devices
3. Memory costs - memory usage of intermediate results

Sources:
- [mindspore/ccsrc/frontend/parallel/auto_parallel/graph_costmodel.cc:1-14]()
- [mindspore/ccsrc/frontend/parallel/auto_parallel/edge_costmodel.cc:1-5]()
- [mindspore/ccsrc/frontend/parallel/auto_parallel/operator_costmodel.h:1-13]()

## Data Parallelism Implementation

Data parallelism is the simplest and most commonly used form of parallelism in MindSpore.

```mermaid
flowchart TB
    subgraph "Data Parallelism"
        direction TB
        DataSet["Dataset"] --> Split["Data Split"]
        
        Split -->|"Batch 1"| GPU1["Device 1"]
        Split -->|"Batch 2"| GPU2["Device 2"]
        Split -->|"Batch 3"| GPU3["Device 3"]
        Split -->|"Batch 4"| GPU4["Device 4"]
        
        GPU1 --> GradSync["Gradient Synchronization (AllReduce)"]
        GPU2 --> GradSync
        GPU3 --> GradSync
        GPU4 --> GradSync
        
        GradSync --> ParamUpdate["Parameter Update"]
    end
```

In data parallelism:
1. Each device has a complete copy of the model
2. Data is split among devices, with each processing different batches
3. After forward and backward passes, gradients are synchronized using AllReduce operations
4. Parameters are updated identically on all devices

Sources:
- [mindspore/ccsrc/frontend/parallel/step_parallel.cc:50-63]()
- [mindspore/ccsrc/frontend/parallel/parameter_manager.cc:58-106]()

## Model Parallelism Implementation

Model parallelism splits the model itself across devices, with each device handling a portion of the model.

```mermaid
flowchart TB
    subgraph "Model Parallelism"
        direction TB
        Input["Input Data"] --> Device1["Device 1: Layers 1-3"]
        Device1 -->|"Intermediate Results"| Device2["Device 2: Layers 4-6"]
        Device2 -->|"Intermediate Results"| Device3["Device 3: Layers 7-9"]
        Device3 --> Output["Output"]
        
        Device1 -->|"Parameter Gradients"| Device1Update["Update Parameters"]
        Device2 -->|"Parameter Gradients"| Device2Update["Update Parameters"]
        Device3 -->|"Parameter Gradients"| Device3Update["Update Parameters"]
    end
```

Key aspects of model parallelism:
1. Each device contains a portion of the model's layers or operators
2. Communication between devices occurs for intermediate activations
3. Synchronization happens only for connected layers across devices
4. Each device updates only its portion of parameters

Sources:
- [mindspore/ccsrc/frontend/parallel/step_auto_parallel.cc:216-243]()
- [mindspore/ccsrc/frontend/parallel/ops_info/matmul_info.cc:38-127]()

## Micro-Batch Processing in Pipeline Parallelism

Pipeline parallelism uses micro-batches to improve device utilization and throughput.

```mermaid
flowchart TB
    subgraph "Micro-Batch Processing"
        direction TB
        Batch["Original Batch"] --> MicroBatches["Split into Micro-Batches"]
        
        subgraph "Timeline"
            direction LR
            T1["Time 1"] --- T2["Time 2"] --- T3["Time 3"] --- T4["Time 4"] --- T5["Time 5"] --- T6["Time 6"]
            
            subgraph "Stage 0"
                S0T1["MB1"] --- S0T2["MB2"] --- S0T3["MB3"] --- S0T4["MB4"] --- S0T5["Idle"] --- S0T6["Idle"]
            end
            
            subgraph "Stage 1"
                S1T1["Idle"] --- S1T2["MB1"] --- S1T3["MB2"] --- S1T4["MB3"] --- S1T5["MB4"] --- S1T6["Idle"]
            end
            
            subgraph "Stage 2"
                S2T1["Idle"] --- S2T2["Idle"] --- S2T3["MB1"] --- S2T4["MB2"] --- S2T5["MB3"] --- S2T6["MB4"]
            end
        end
    end
```

The micro-batch mechanism:
1. Splits input batches into smaller micro-batches
2. Processes micro-batches in a pipeline manner
3. Enables better utilization of all pipeline stages
4. Reduces pipeline bubble overheads

Sources:
- [mindspore/ccsrc/frontend/parallel/pipeline_transformer/pipeline_transformer.cc:237-395]()
- [mindspore/ccsrc/frontend/parallel/graph_util/pipeline_split_utils.cc:123-163]()

## Auto-Parallel Strategy Generation

Auto-parallel mode automatically determines the best parallelization strategy based on cost models and constraints.

```mermaid
flowchart TB
    subgraph "Auto-Parallel Strategy Generation"
        direction TB
        Input["Computation Graph"] --> ExtractInfo["Extract Operator Information"]
        ExtractInfo --> GenCandidates["Generate Strategy Candidates"]
        GenCandidates --> CostEval["Cost Evaluation"]
        CostEval --> StrategySelect["Strategy Selection"]
        StrategySelect --> Apply["Apply Selected Strategy"]
        Apply --> Output["Parallelized Graph"]
    end
```

Key steps in auto-parallel strategy generation:
1. Extract operator information from the computation graph
2. Generate valid parallelization strategy candidates for each operator
3. Evaluate costs for each strategy using cost models
4. Select the optimal strategy for each operator, considering the entire graph
5. Apply the selected strategies by transforming the graph

Sources:
- [mindspore/ccsrc/frontend/parallel/step_auto_parallel.cc:65-88]()
- [mindspore/ccsrc/frontend/parallel/auto_parallel/rec_core/rec_generate_strategy.cc:222-238]()
- [mindspore/ccsrc/frontend/parallel/ops_info/operator_info.cc:191-201]()

## Communication Operations

MindSpore inserts various communication operations to support parallel execution.

| Operation | Purpose | Usage Scenario |
|-----------|---------|----------------|
| AllReduce | Sum tensors across devices and distribute results to all devices | Gradient synchronization in data parallelism |
| AllGather | Collect tensors from all devices | Model parallelism, tensor redistribution |
| ReduceScatter | Reduce tensors across devices and scatter results | Efficient communication for large models |
| Broadcast | Send tensor from one device to all others | Parameter sharing |
| Send/Receive | Point-to-point communication | Pipeline parallelism between stages |
| AllToAll | Exchange different portions of tensors between devices | Tensor redistribution |

```mermaid
flowchart LR
    subgraph "Communication Operations"
        direction TB
        G1D1["Device 1 in Group 1"] <-->|"AllReduce"| G1D2["Device 2 in Group 1"]
        G1D1 <-->|"AllGather"| G1D2
        
        G2D1["Device 1 in Group 2"] <-->|"AllReduce"| G2D2["Device 2 in Group 2"]
        G2D1 <-->|"AllGather"| G2D2
        
        G1D2 -->|"Send/Receive"| G2D1
        G2D2 -->|"Send/Receive"| G1D1
    end
```

Sources:
- [mindspore/ccsrc/frontend/parallel/step_parallel.cc:189-243]()
- [mindspore/ccsrc/frontend/parallel/ops_info/ops_utils.h:366-391]()

## Integration with Neural Network Framework

MindSpore's parallel execution system integrates seamlessly with the neural network framework.

```mermaid
flowchart TB
    subgraph "Integration with NN Framework"
        direction TB
        NNModel["Neural Network Model (nn.Cell)"] --> Compile["Graph Compilation"]
        Compile --> ParallelizeGraph["Parallelize Graph"]
        ParallelizeGraph --> StepParallel["Step Parallel"]
        ParallelizeGraph --> AutoParallel["Auto Parallel"]
        StepParallel --> ParallelExecution["Parallel Execution"]
        AutoParallel --> ParallelExecution
        ParallelExecution --> Execution["Device Execution"]
    end
```

Key integration points:
1. Models are defined using the `nn.Cell` abstraction
2. During the compilation phase, parallel transformations are applied
3. Device assignments and communication operations are added
4. The transformed graph is then executed on multiple devices

Sources:
- [mindspore/ccsrc/frontend/parallel/step_parallel.cc:56-67]()
- [mindspore/ccsrc/frontend/parallel/step_auto_parallel.cc:128-166]()

## Checkpointing and Saving Strategies

MindSpore supports saving and loading parallel strategies for reuse.

```mermaid
flowchart TB
    subgraph "Strategy Checkpointing"
        direction TB
        Train["Training"] --> GenStrat["Generate Strategy"]
        GenStrat --> SaveStrat["Save Strategy to File"]
        SaveStrat --> LoadStrat["Load Strategy in Future Runs"]
        LoadStrat --> SkipSearch["Skip Strategy Search"]
        SkipSearch --> Apply["Apply Loaded Strategy"]
    end
```

Strategy checkpoint features:
1. Generated strategies can be saved to files
2. Previously saved strategies can be loaded to skip search phase
3. Improves compilation efficiency for repeated runs

Sources:
- [mindspore/ccsrc/frontend/parallel/step_auto_parallel.cc:65-88]()
- [mindspore/ccsrc/frontend/parallel/strategy_checkpoint/parallel_strategy_checkpoint.h:1-15]() (referenced in the imports)

## Conclusion

MindSpore's parallel execution framework provides a comprehensive solution for distributed training of neural networks. It supports various parallelism strategies (data, model, pipeline, hybrid) and offers automatic strategy search to optimize performance. The framework handles the necessary graph transformations, tensor redistributions, and communication operations required for efficient parallel execution.

By abstracting away the complexities of parallel execution, MindSpore enables users to scale their training to large clusters with minimal modifications to their model definitions.

---

# Page: Graph Transformation

# Graph Transformation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mindspore/ccsrc/backend/common/pass/add_parallel_group_id_attr.cc](mindspore/ccsrc/backend/common/pass/add_parallel_group_id_attr.cc)
- [mindspore/ccsrc/backend/common/pass/add_parallel_group_id_attr.h](mindspore/ccsrc/backend/common/pass/add_parallel_group_id_attr.h)
- [mindspore/ccsrc/frontend/parallel/ops_info/kv_cache_scatter_update_info.cc](mindspore/ccsrc/frontend/parallel/ops_info/kv_cache_scatter_update_info.cc)
- [mindspore/ccsrc/frontend/parallel/ops_info/kv_cache_scatter_update_info.h](mindspore/ccsrc/frontend/parallel/ops_info/kv_cache_scatter_update_info.h)
- [mindspore/ccsrc/include/transform/graph_ir/utils.h](mindspore/ccsrc/include/transform/graph_ir/utils.h)
- [mindspore/ccsrc/plugin/device/ascend/hal/hardware/ge_graph_executor.cc](mindspore/ccsrc/plugin/device/ascend/hal/hardware/ge_graph_executor.cc)
- [mindspore/ccsrc/plugin/device/ascend/hal/hardware/ge_graph_executor.h](mindspore/ccsrc/plugin/device/ascend/hal/hardware/ge_graph_executor.h)
- [mindspore/ccsrc/plugin/device/ascend/hal/hardware/ge_utils.cc](mindspore/ccsrc/plugin/device/ascend/hal/hardware/ge_utils.cc)
- [mindspore/ccsrc/plugin/device/ascend/hal/hardware/ge_utils.h](mindspore/ccsrc/plugin/device/ascend/hal/hardware/ge_utils.h)
- [mindspore/ccsrc/pybind_api/utils/op_enum_py.cc](mindspore/ccsrc/pybind_api/utils/op_enum_py.cc)
- [mindspore/ccsrc/transform/express_ir/onnx_exporter.cc](mindspore/ccsrc/transform/express_ir/onnx_exporter.cc)
- [mindspore/ccsrc/transform/graph_ir/convert.cc](mindspore/ccsrc/transform/graph_ir/convert.cc)
- [mindspore/ccsrc/transform/graph_ir/convert.h](mindspore/ccsrc/transform/graph_ir/convert.h)
- [mindspore/ccsrc/transform/graph_ir/df_graph_manager.cc](mindspore/ccsrc/transform/graph_ir/df_graph_manager.cc)
- [mindspore/ccsrc/transform/graph_ir/df_graph_manager.h](mindspore/ccsrc/transform/graph_ir/df_graph_manager.h)
- [mindspore/ccsrc/transform/graph_ir/graph_builder.h](mindspore/ccsrc/transform/graph_ir/graph_builder.h)
- [mindspore/ccsrc/transform/graph_ir/graph_runner.cc](mindspore/ccsrc/transform/graph_ir/graph_runner.cc)
- [mindspore/ccsrc/transform/graph_ir/graph_runner.h](mindspore/ccsrc/transform/graph_ir/graph_runner.h)
- [mindspore/ccsrc/transform/graph_ir/op_adapter.cc](mindspore/ccsrc/transform/graph_ir/op_adapter.cc)
- [mindspore/ccsrc/transform/graph_ir/op_adapter.h](mindspore/ccsrc/transform/graph_ir/op_adapter.h)
- [mindspore/ccsrc/transform/graph_ir/op_adapter_base.h](mindspore/ccsrc/transform/graph_ir/op_adapter_base.h)
- [mindspore/ccsrc/transform/graph_ir/op_adapter_util.cc](mindspore/ccsrc/transform/graph_ir/op_adapter_util.cc)
- [mindspore/ccsrc/transform/graph_ir/op_adapter_util.h](mindspore/ccsrc/transform/graph_ir/op_adapter_util.h)
- [mindspore/ccsrc/transform/graph_ir/op_declare/op_declare_macro.h](mindspore/ccsrc/transform/graph_ir/op_declare/op_declare_macro.h)
- [mindspore/ccsrc/transform/graph_ir/storage_format_config_factory.cc](mindspore/ccsrc/transform/graph_ir/storage_format_config_factory.cc)
- [mindspore/ccsrc/transform/graph_ir/storage_format_config_factory.h](mindspore/ccsrc/transform/graph_ir/storage_format_config_factory.h)
- [mindspore/ccsrc/transform/graph_ir/storage_format_convertor.cc](mindspore/ccsrc/transform/graph_ir/storage_format_convertor.cc)
- [mindspore/ccsrc/transform/graph_ir/storage_format_convertor.h](mindspore/ccsrc/transform/graph_ir/storage_format_convertor.h)
- [mindspore/ccsrc/transform/graph_ir/storage_format_operator.cc](mindspore/ccsrc/transform/graph_ir/storage_format_operator.cc)
- [mindspore/ccsrc/transform/graph_ir/transform_util.cc](mindspore/ccsrc/transform/graph_ir/transform_util.cc)
- [mindspore/ccsrc/transform/graph_ir/transform_util.h](mindspore/ccsrc/transform/graph_ir/transform_util.h)
- [mindspore/ccsrc/transform/graph_ir/utils.cc](mindspore/ccsrc/transform/graph_ir/utils.cc)
- [mindspore/core/mindapi/base/types.h](mindspore/core/mindapi/base/types.h)
- [mindspore/core/ops/dynamic_gru_v2.h](mindspore/core/ops/dynamic_gru_v2.h)
- [mindspore/core/ops/dynamic_gru_v2_grad.h](mindspore/core/ops/dynamic_gru_v2_grad.h)
- [mindspore/core/ops/op_enum.cc](mindspore/core/ops/op_enum.cc)
- [mindspore/core/ops/op_enum.h](mindspore/core/ops/op_enum.h)
- [mindspore/core/ops/ops_def/doc/kv_cache_scatter_update_doc.yaml](mindspore/core/ops/ops_def/doc/kv_cache_scatter_update_doc.yaml)
- [mindspore/core/ops/string_to_enum.cc](mindspore/core/ops/string_to_enum.cc)
- [mindspore/lite/tools/converter/parser/onnx/onnx_gridsample3d_parser.cc](mindspore/lite/tools/converter/parser/onnx/onnx_gridsample3d_parser.cc)
- [mindspore/lite/tools/converter/parser/onnx/onnx_gridsample_parser.cc](mindspore/lite/tools/converter/parser/onnx/onnx_gridsample_parser.cc)
- [mindspore/python/mindspore/ops_generate/arg_handler.py](mindspore/python/mindspore/ops_generate/arg_handler.py)
- [mindspore/python/mindspore/ops_generate/gen_ops_inner_prim.py](mindspore/python/mindspore/ops_generate/gen_ops_inner_prim.py)
- [tests/st/ops/ascend/test_dynamic_gru_v2.py](tests/st/ops/ascend/test_dynamic_gru_v2.py)
- [tests/st/ops/ascend/test_dynamic_gru_v2_grad.py](tests/st/ops/ascend/test_dynamic_gru_v2_grad.py)
- [tests/ut/cpp/stub/transform/util.cc](tests/ut/cpp/stub/transform/util.cc)
- [tests/ut/python/parallel/test_kv_cache_scatter_update.py](tests/ut/python/parallel/test_kv_cache_scatter_update.py)

</details>



Graph Transformation in MindSpore is the process of converting the internal graph representation (AnfGraph) into device-specific formats (DfGraph), particularly optimized for Ascend AI processors. This transformation enables efficient execution of neural network models on various hardware devices by applying hardware-specific optimizations, memory management strategies, and operator adaptations.

For information about runtime execution of these graphs, see [Runtime System](#5).

## Overview of Graph Transformation

Graph Transformation bridges the gap between MindSpore's device-agnostic representation and the hardware-specific execution environment. The process involves converting operators, managing memory layouts, optimizing graph structures, and preparing the graph for efficient execution.

```mermaid
graph TB
    subgraph "MindSpore Frontend"
        AnfGraph["AnfGraph (Python model)"]
    end
    
    subgraph "Graph Transformation"
        DfGraphConvertor["DfGraphConvertor"]
        OpAdapter["OpAdapter"]
        TransformUtil["TransformUtil"]
        StorageFormatConvertor["StorageFormatConvertor"]
        
        DfGraphConvertor -->|"uses"| OpAdapter
        DfGraphConvertor -->|"uses"| TransformUtil
        DfGraphConvertor -->|"uses"| StorageFormatConvertor
    end
    
    subgraph "Hardware Execution"
        DfGraph["DfGraph (Device-specific)"]
        GraphRunner["GraphRunner"]
        GeSession["GE Session"]
    end
    
    AnfGraph -->|"input"| DfGraphConvertor
    DfGraphConvertor -->|"output"| DfGraph
    DfGraph -->|"executed by"| GraphRunner
    GraphRunner -->|"uses"| GeSession
```

Sources: [mindspore/ccsrc/transform/graph_ir/convert.h]()), [mindspore/ccsrc/transform/graph_ir/convert.cc]()), [mindspore/ccsrc/transform/graph_ir/graph_runner.h]()), [mindspore/ccsrc/transform/graph_ir/graph_runner.cc]())

## Core Components

### DfGraphConvertor

The central component of graph transformation is the `DfGraphConvertor` class, which is responsible for:

1. Converting all nodes in the AnfGraph to DfGraph format
2. Establishing connections between operators
3. Managing parameter initialization
4. Applying graph optimizations
5. Handling device-specific requirements

```mermaid
classDiagram
    class DfGraphConvertor {
        -AnfGraph anf_graph_
        -DfGraph df_graph_
        -HashMap~AnfNode*, OperatorPtr~ op_cache_
        -HashMap~string, OperatorPtr~ vars_
        +ConvertAllNode()
        +BuildGraph(string name)
        +InitParam(TensorOrderMap tensors)
        +GetComputeGraph()
        +GetInitGraph()
    }
    
    class OpAdapter {
        -string op_type_obj_
        -OpAdapterImpl impl_
        +generate(AnfNodePtr anf)
        +setInput(OperatorPtr op, int index, OperatorPtr input)
        +setAttr(OperatorPtr op, string attr_key, ValuePtr attr_value)
    }
    
    class TransformUtil {
        +ConvertDataType(MeDataType type)
        +ConvertFormat(string format, size_t shape_size)
        +ConvertTensor(MeTensorPtr tensor, string format)
    }
    
    DfGraphConvertor --> OpAdapter : uses
    DfGraphConvertor --> TransformUtil : uses
```

Sources: [mindspore/ccsrc/transform/graph_ir/convert.h:93-408]()), [mindspore/ccsrc/transform/graph_ir/convert.cc:485-914]())

### OpAdapter

The `OpAdapter` class serves as an adapter between MindSpore operators and GE (Graph Engine) operators. It handles:

1. Operator generation for target platforms
2. Input/output connection setup
3. Attribute configuration
4. Custom operator handling

```cpp
// Example operations performed by OpAdapter:
OperatorPtr op = adpt->generate(node);  // Generate operator
adpt->setInput(op, index, input);       // Connect inputs
adpt->setAttr(op, attr_name, attr_val); // Set attributes
```

Sources: [mindspore/ccsrc/transform/graph_ir/op_adapter.h:138-574]()), [mindspore/ccsrc/transform/graph_ir/op_adapter.cc:31-386]())

### TransformUtil

The `TransformUtil` class provides utility functions for data conversion, including:

1. Data type conversion between MindSpore and GE
2. Format conversion
3. Tensor conversion
4. Shape transformation

| MindSpore Type | GE Type |
|----------------|---------|
| kNumberTypeFloat16 | DT_FLOAT16 |
| kNumberTypeFloat32 | DT_FLOAT |
| kNumberTypeInt8 | DT_INT8 |
| kNumberTypeInt32 | DT_INT32 |
| kNumberTypeInt64 | DT_INT64 |
| kNumberTypeBool | DT_BOOL |

Sources: [mindspore/ccsrc/transform/graph_ir/transform_util.h:38-222]()), [mindspore/ccsrc/transform/graph_ir/transform_util.cc:91-220]())

### GraphRunner

The `GraphRunner` class manages the execution of transformed graphs on the target hardware:

1. Adding graphs to execution sessions
2. Running graphs synchronously or asynchronously
3. Memory allocation and management
4. Graph compilation

Sources: [mindspore/ccsrc/transform/graph_ir/graph_runner.h:63-151]()), [mindspore/ccsrc/transform/graph_ir/graph_runner.cc:44-136]())

## Transformation Process

### From AnfGraph to DfGraph

The transformation process begins with the `ConvertAllNode` method, which iterates through all nodes in the AnfGraph and converts them to their GE counterparts:

```mermaid
flowchart TD
    Start["ConvertAllNode()"] --> ProcessNodes["Process AnfGraph nodes"]
    ProcessNodes --> NodeType{"Node type?"}
    
    NodeType -->|"CNode"| ConvertCNode["ConvertCNode()"]
    NodeType -->|"Parameter"| ConvertParameter["ConvertParameter()"]
    NodeType -->|"ValueNode"| ConvertValueNode["ConvertValueNode()"]
    
    ConvertCNode --> FindAdapter["FindAdapter(node)"]
    ConvertParameter --> FindAdapter
    ConvertValueNode --> FindAdapter
    
    FindAdapter --> GenerateOp["op = adapter->generate(node)"]
    GenerateOp --> CacheOp["Cache operator"]
    CacheOp --> SetNodeInput["SetNodeInput(node)"]
    SetNodeInput --> UpdateOpDesc["UpdateOpDesc(node)"]
    UpdateOpDesc --> End["Return DfGraphConvertor"]
```

This process involves:

1. Determining the type of each node (CNode, Parameter, or ValueNode)
2. Finding the appropriate adapter for the node type
3. Generating a GE operator using the adapter
4. Caching the generated operator
5. Setting up inputs, outputs, and attributes

Sources: [mindspore/ccsrc/transform/graph_ir/convert.cc:182-276]())

### Graph Optimization

After node conversion, several optimizations are applied:

1. **Identity Optimization**: Removes redundant Identity operators
   ```cpp
   void IdentityOptimization();
   bool IsIdentityRedundant(const ::ge::GNode &node) const;
   void RemoveIdentity(::ge::GNode identity_node);
   ```

2. **NoOp Optimization**: Removes unnecessary NoOp operators
   ```cpp
   void NoOpOptimization();
   bool IsNoOpRedundant(const ::ge::GNode &node) const;
   void RemoveNoOp(::ge::GNode noop);
   ```

3. **Storage Format Optimization**: Adjusts data formats for optimal hardware performance

Sources: [mindspore/ccsrc/transform/graph_ir/convert.cc:316-334]()), [mindspore/ccsrc/transform/graph_ir/storage_format_convertor.cc:63-79]())

## Device-Specific Adaptations

### Ascend Hardware Support

MindSpore provides specialized optimizations for Ascend AI processors:

1. **Format Adaptation**: Converting between different data formats (NCHW, NHWC, NC1HWC0, etc.)
2. **Operator Fusion**: Combining multiple operators for efficient execution
3. **Memory Layout Optimization**: Optimizing memory layouts for Ascend's architecture

```mermaid
graph TD
    subgraph "Ascend Graph Transformation"
        Format["Format Conversion"]
        Storage["Storage Format Optimization"]
        Fusion["Operator Fusion"]
        Layout["Memory Layout Optimization"]
    end
    
    ConvertGraph["DfGraphConvertor::BuildGraph()"] --> Format
    Format --> Storage
    Storage --> Fusion
    Fusion --> Layout
    Layout --> GeGraph["Optimized GE Graph"]
```

Sources: [mindspore/ccsrc/plugin/device/ascend/hal/hardware/ge_utils.cc:57-83]()), [mindspore/ccsrc/transform/graph_ir/storage_format_convertor.cc:17-110]())

### Storage Format Conversion

The `StorageFormatConvertor` specializes in optimizing data storage formats for specific hardware, particularly Ascend:

```cpp
// Example of storage format conversion
void StorageFormatConvertor::SetupStorageFormat(const FuncGraphPtr &graph, const AnfNodePtr &node, 
                                               const std::shared_ptr<GeTensorDesc> &desc)
```

This includes:
- Converting between different tensor formats
- Optimizing data layouts
- Handling hardware-specific format requirements

Sources: [mindspore/ccsrc/transform/graph_ir/storage_format_convertor.h:37-59]()), [mindspore/ccsrc/transform/graph_ir/storage_format_convertor.cc:37-79]())

## Graph Execution

### Execution Workflow

Once a graph is transformed, it can be executed via the `GraphRunner`:

```mermaid
sequenceDiagram
    participant App as Application
    participant GR as GraphRunner
    participant DGM as DfGraphManager
    participant GE as GE Session
    
    App->>GR: RunGraph(options, inputs)
    GR->>DGM: GetGraphByName(name)
    DGM-->>GR: DfGraphWrapperPtr
    GR->>GE: RunGraph(id, inputs, outputs)
    GE-->>GR: Execution Result
    GR-->>App: Outputs
```

The execution process involves:
1. Retrieving the transformed graph
2. Preparing inputs and outputs
3. Executing the graph on the target hardware
4. Retrieving execution results

Sources: [mindspore/ccsrc/transform/graph_ir/graph_runner.cc:137-198]())

### Memory Management

Effective memory management is crucial for graph execution:

1. **Constant Memory**: For invariant data like model weights
   ```cpp
   void GeGraphExecutor::AllocConstMemory(const transform::RunOptions &options, 
                                         const KernelGraphPtr &graph, size_t memory_size)
   ```

2. **Feature Memory**: For intermediate results and feature maps
   ```cpp
   void GeGraphExecutor::AllocFeatureMemory(const transform::RunOptions &options, size_t memory_size)
   ```

3. **Parameter Memory**: For model parameters
   ```cpp
   void GeGraphExecutor::AllocParameterMemory(const KernelGraphPtr &kernel_graph, std::set<KernelGraphPtr> *memo)
   ```

Sources: [mindspore/ccsrc/plugin/device/ascend/hal/hardware/ge_graph_executor.cc:562-713]())

## Integration with MindSpore

Graph Transformation integrates with other MindSpore components:

```mermaid
graph TB
    subgraph "Frontend"
        PythonAPI["Python API"]
        nn["nn.Cell"]
        Session["Session"]
    end
    
    subgraph "Graph Transformation"
        DfGraphConvertor["DfGraphConvertor"]
        OpAdapter["OpAdapter"]
        GraphRunner["GraphRunner"]
    end
    
    subgraph "Backend"
        GeDevice["GE Device"]
        AscendDevice["Ascend Device"]
    end
    
    PythonAPI -->|"Builds"| nn
    nn -->|"Compiled by"| Session
    Session -->|"Transforms with"| DfGraphConvertor
    DfGraphConvertor -->|"Uses"| OpAdapter
    DfGraphConvertor -->|"Produces"| GraphRunner
    GraphRunner -->|"Executes on"| GeDevice
    GeDevice -->|"Runs on"| AscendDevice
```

This integration ensures a seamless flow from model definition to hardware execution.

Sources: [mindspore/ccsrc/plugin/device/ascend/hal/hardware/ge_graph_executor.cc:723-900]()), [mindspore/ccsrc/transform/graph_ir/df_graph_manager.cc:67-126]())

## Summary

MindSpore's Graph Transformation provides a robust mechanism for converting high-level neural network models into hardware-optimized execution graphs. The transformation process applies various optimizations and adaptations to ensure efficient execution on the target hardware, particularly Ascend AI processors.

Key components like `DfGraphConvertor`, `OpAdapter`, and `GraphRunner` work together to provide a seamless pipeline from model definition to hardware execution, enabling MindSpore to achieve high performance across different hardware platforms.

---

# Page: Dataset System

# Dataset System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mindspore/ccsrc/minddata/dataset/api/datasets.cc](mindspore/ccsrc/minddata/dataset/api/datasets.cc)
- [mindspore/ccsrc/minddata/dataset/api/iterator.cc](mindspore/ccsrc/minddata/dataset/api/iterator.cc)
- [mindspore/ccsrc/minddata/dataset/api/python/bindings/dataset/engine/ir/datasetops/source/bindings.cc](mindspore/ccsrc/minddata/dataset/api/python/bindings/dataset/engine/ir/datasetops/source/bindings.cc)
- [mindspore/ccsrc/minddata/dataset/api/samplers.cc](mindspore/ccsrc/minddata/dataset/api/samplers.cc)
- [mindspore/ccsrc/minddata/dataset/engine/datasetops/source/CMakeLists.txt](mindspore/ccsrc/minddata/dataset/engine/datasetops/source/CMakeLists.txt)
- [mindspore/ccsrc/minddata/dataset/engine/ir/datasetops/dataset_node.h](mindspore/ccsrc/minddata/dataset/engine/ir/datasetops/dataset_node.h)
- [mindspore/ccsrc/minddata/dataset/engine/ir/datasetops/source/CMakeLists.txt](mindspore/ccsrc/minddata/dataset/engine/ir/datasetops/source/CMakeLists.txt)
- [mindspore/ccsrc/minddata/dataset/include/dataset/datasets.h](mindspore/ccsrc/minddata/dataset/include/dataset/datasets.h)
- [mindspore/ccsrc/minddata/dataset/include/dataset/samplers.h](mindspore/ccsrc/minddata/dataset/include/dataset/samplers.h)
- [mindspore/ccsrc/minddata/dataset/text/vocab.cc](mindspore/ccsrc/minddata/dataset/text/vocab.cc)
- [mindspore/ccsrc/minddata/dataset/util/json_helper.cc](mindspore/ccsrc/minddata/dataset/util/json_helper.cc)
- [tests/ut/cpp/dataset/CMakeLists.txt](tests/ut/cpp/dataset/CMakeLists.txt)
- [tests/ut/cpp/dataset/build_vocab_test.cc](tests/ut/cpp/dataset/build_vocab_test.cc)
- [tests/ut/cpp/dataset/c_api_dataset_album_test.cc](tests/ut/cpp/dataset/c_api_dataset_album_test.cc)
- [tests/ut/cpp/dataset/c_api_dataset_cifar_test.cc](tests/ut/cpp/dataset/c_api_dataset_cifar_test.cc)
- [tests/ut/cpp/dataset/c_api_dataset_clue_test.cc](tests/ut/cpp/dataset/c_api_dataset_clue_test.cc)
- [tests/ut/cpp/dataset/c_api_dataset_coco_test.cc](tests/ut/cpp/dataset/c_api_dataset_coco_test.cc)
- [tests/ut/cpp/dataset/c_api_dataset_csv_test.cc](tests/ut/cpp/dataset/c_api_dataset_csv_test.cc)
- [tests/ut/cpp/dataset/c_api_dataset_manifest_test.cc](tests/ut/cpp/dataset/c_api_dataset_manifest_test.cc)
- [tests/ut/cpp/dataset/c_api_dataset_minddata_test.cc](tests/ut/cpp/dataset/c_api_dataset_minddata_test.cc)
- [tests/ut/cpp/dataset/c_api_dataset_ops_test.cc](tests/ut/cpp/dataset/c_api_dataset_ops_test.cc)
- [tests/ut/cpp/dataset/c_api_dataset_randomdata_test.cc](tests/ut/cpp/dataset/c_api_dataset_randomdata_test.cc)
- [tests/ut/cpp/dataset/c_api_dataset_textfile_test.cc](tests/ut/cpp/dataset/c_api_dataset_textfile_test.cc)
- [tests/ut/cpp/dataset/c_api_dataset_tfrecord_test.cc](tests/ut/cpp/dataset/c_api_dataset_tfrecord_test.cc)
- [tests/ut/cpp/dataset/c_api_dataset_voc_test.cc](tests/ut/cpp/dataset/c_api_dataset_voc_test.cc)
- [tests/ut/cpp/dataset/c_api_datasets_test.cc](tests/ut/cpp/dataset/c_api_datasets_test.cc)
- [tests/ut/cpp/dataset/c_api_samplers_test.cc](tests/ut/cpp/dataset/c_api_samplers_test.cc)
- [tests/ut/data/dataset/golden/sampler_chain_manifest_repeat_result.npz](tests/ut/data/dataset/golden/sampler_chain_manifest_repeat_result.npz)
- [tests/ut/python/dataset/test_datasets_celeba.py](tests/ut/python/dataset/test_datasets_celeba.py)
- [tests/ut/python/dataset/test_datasets_imagefolder.py](tests/ut/python/dataset/test_datasets_imagefolder.py)
- [tests/ut/python/dataset/test_sampler.py](tests/ut/python/dataset/test_sampler.py)
- [tests/ut/python/dataset/test_sampler_chain.py](tests/ut/python/dataset/test_sampler_chain.py)

</details>



The MindSpore Dataset System provides a comprehensive data loading and preprocessing framework for machine learning applications. It supports loading data from various sources, applying transformations, and efficiently iterating through the data during model training and evaluation.

This document covers the core components, architecture, and functionality of the Dataset System. For information about training pipelines, see [Training Pipeline](#3.1).

## Architecture Overview

The Dataset System in MindSpore follows a data pipeline architecture where various operations can be chained together to build sophisticated data processing flows.

```mermaid
flowchart TB
    subgraph "Dataset Creation"
        Sources["Source Datasets"]
        Samplers["Samplers"]
        Sources --> DatasetObj["Dataset Object"]
        Samplers --> DatasetObj
    end
    
    subgraph "Dataset Operations"
        Map["Map (Transformations)"]
        Batch["Batch"]
        Shuffle["Shuffle"]
        Project["Project (Column Selection)"]
        Repeat["Repeat"]
        Filter["Filter"]
        Others["Other Operations"]
    end
    
    subgraph "Execution"
        Iterator["Iterator"]
        TreeBuild["Build Execution Tree"]
        GetData["Get Data Row by Row"]
    end
    
    DatasetObj --> Map
    Map --> Batch
    Batch --> Shuffle
    Shuffle --> Project
    Project --> Repeat
    Repeat --> Filter
    Filter --> Others
    
    Others --> TreeBuild
    TreeBuild --> Iterator
    Iterator --> GetData
```

Sources:
- [mindspore/ccsrc/minddata/dataset/include/dataset/datasets.h](mindspore/ccsrc/minddata/dataset/include/dataset/datasets.h)
- [mindspore/ccsrc/minddata/dataset/api/datasets.cc](mindspore/ccsrc/minddata/dataset/api/datasets.cc)
- [mindspore/ccsrc/minddata/dataset/engine/ir/datasetops/dataset_node.h](mindspore/ccsrc/minddata/dataset/engine/ir/datasetops/dataset_node.h)

## Dataset Class Hierarchy

The Dataset System is built on a hierarchy of C++ classes representing different types of datasets and operations.

```mermaid
classDiagram
    class Dataset {
        +CreateIterator()
        +GetDatasetSize()
        +GetOutputTypes()
        +GetOutputShapes()
        +GetColumnNames()
        +Map()
        +Batch()
        +Shuffle()
        +Repeat()
        +Filter()
        +Project()
        +Concat()
        +...()
    }
    
    class DatasetNode {
        +Build()
        +ValidateParams()
        +GetDatasetSize()
        +Children()
        +SetNumWorkers()
        #mappable_
        #dataset_size_
        #num_workers_
    }
    
    class MappableSourceNode {
        +Sampler()
        +SetSampler()
    }
    
    class NonMappableSourceNode {
        +SetupSamplerForCache()
        +MakeSimpleProducer()
    }
    
    DatasetNode <|-- MappableSourceNode
    DatasetNode <|-- NonMappableSourceNode
    
    class SourceDatasets {
        +Mnist()
        +Cifar10()
        +ImageFolder()
        +TFRecord()
        +...()
    }
    
    class OperationDatasets {
        +BatchDataset
        +MapDataset
        +RepeatDataset
        +ShuffleDataset
        +...()
    }
    
    Dataset --> DatasetNode : contains
    MappableSourceNode --> SourceDatasets : implementations
    NonMappableSourceNode --> SourceDatasets : implementations
    Dataset --> OperationDatasets : operations
```

Sources:
- [mindspore/ccsrc/minddata/dataset/include/dataset/datasets.h](mindspore/ccsrc/minddata/dataset/include/dataset/datasets.h)
- [mindspore/ccsrc/minddata/dataset/engine/ir/datasetops/dataset_node.h](mindspore/ccsrc/minddata/dataset/engine/ir/datasetops/dataset_node.h)

## Source Datasets

MindSpore supports numerous dataset types out of the box, categorized by their domain and usage. Source datasets are the entry points to the data pipeline.

### Image Datasets

| Dataset | Description | Key Features |
|---------|-------------|--------------|
| `ImageFolder` | Generic folder-based image dataset | Automatically labels based on subfolder names |
| `Mnist` | MNIST handwritten digits | Grayscale 28×28 images |
| `Cifar10` | CIFAR-10 image classification | 10 classes, 60,000 32×32 color images |
| `Cifar100` | CIFAR-100 image classification | 100 classes, 60,000 32×32 color images |
| `CelebA` | Celebrity faces with attributes | Face attributes, landmarks, identity info |
| `VOC` | PASCAL VOC dataset | Object detection, segmentation |
| `COCO` | Common Objects in Context | Object detection, segmentation, captioning |

### Text Datasets

| Dataset | Description | Key Features |
|---------|-------------|--------------|
| `TextFile` | Generic text file dataset | Line-by-line processing |
| `IMDB` | Movie reviews sentiment analysis | Positive/negative sentiment |
| `CLUE` | Chinese Language Understanding | Multiple Chinese NLP tasks |
| `WikiText` | Wikipedia text | Long-form text documents |

### Structured Data Datasets

| Dataset | Description | Key Features |
|---------|-------------|--------------|
| `CSV` | Comma-separated values | Custom delimiters, column types |
| `TFRecord` | TensorFlow's data format | Requires schema for parsing |
| `MindData` | MindSpore's own data format | High-performance data storage |
| `Manifest` | JSON-based manifest files | Flexible annotation format |

Sources:
- [mindspore/ccsrc/minddata/dataset/engine/ir/datasetops/source/CMakeLists.txt](mindspore/ccsrc/minddata/dataset/engine/ir/datasetops/source/CMakeLists.txt)
- [mindspore/ccsrc/minddata/dataset/engine/datasetops/source/CMakeLists.txt](mindspore/ccsrc/minddata/dataset/engine/datasetops/source/CMakeLists.txt)
- [tests/ut/cpp/dataset/c_api_datasets_test.cc](tests/ut/cpp/dataset/c_api_datasets_test.cc)

## Samplers

Samplers control how data is extracted from source datasets, enabling strategies like random sampling, sequential processing, or distributed training.

```mermaid
classDiagram
    class Sampler {
        +AddChild()
        #Parse()
        #BuildChildren()
    }
    
    class SamplerObj {
        +GetNextSample()
        +Reset()
        +AddChildSampler()
    }
    
    Sampler <|-- DistributedSampler
    Sampler <|-- PKSampler
    Sampler <|-- RandomSampler
    Sampler <|-- SequentialSampler
    Sampler <|-- SubsetSampler
    Sampler <|-- SubsetRandomSampler
    Sampler <|-- WeightedRandomSampler
    
    class DistributedSampler {
        +num_shards_
        +shard_id_
        +shuffle_
    }
    
    class RandomSampler {
        +replacement_
        +num_samples_
    }
    
    class SequentialSampler {
        +start_index_
        +num_samples_
    }
    
    Sampler -- SamplerObj : creates
    SamplerObj <|-- DistributedSamplerObj
    SamplerObj <|-- PKSamplerObj
    SamplerObj <|-- RandomSamplerObj
    SamplerObj <|-- SequentialSamplerObj
```

### Common Samplers

- **SequentialSampler**: Samples elements sequentially from start_index
- **RandomSampler**: Samples elements randomly with or without replacement
- **DistributedSampler**: For distributed training, samples a subset of the data for each worker
- **PKSampler**: Samples K elements for each P class
- **SubsetSampler**: Samples from a specified subset of indices
- **WeightedRandomSampler**: Random sampling with probabilities proportional to weights

Sources:
- [mindspore/ccsrc/minddata/dataset/include/dataset/samplers.h](mindspore/ccsrc/minddata/dataset/include/dataset/samplers.h)
- [mindspore/ccsrc/minddata/dataset/api/samplers.cc](mindspore/ccsrc/minddata/dataset/api/samplers.cc)
- [tests/ut/cpp/dataset/c_api_samplers_test.cc](tests/ut/cpp/dataset/c_api_samplers_test.cc)
- [tests/ut/python/dataset/test_sampler.py](tests/ut/python/dataset/test_sampler.py)

## Dataset Operations

Operations transform or manipulate datasets to prepare data for model training. These operations form a pipeline where each one produces a new dataset that can be further processed.

### Core Operations

```mermaid
flowchart TB
    subgraph "Source Datasets"
        ImageFolder["ImageFolder"]
        Mnist["Mnist"]
        CSV["CSV"]
        TFRecord["TFRecord"]
    end
    
    subgraph "Transformation Operations"
        Map["Map\n(Apply transformations)"]
        Batch["Batch\n(Group samples)"]
        Repeat["Repeat\n(Repeat dataset)"]
        Shuffle["Shuffle\n(Randomize order)"]
        Project["Project\n(Select columns)"]
        Rename["Rename\n(Rename columns)"]
        Filter["Filter\n(Filter samples)"]
    end
    
    subgraph "Combination Operations"
        Concat["Concat\n(Append datasets)"]
        Zip["Zip\n(Combine datasets)"]
    end
    
    ImageFolder --> Map
    Mnist --> Map
    CSV --> Map
    TFRecord --> Map
    
    Map --> Batch
    Batch --> Repeat
    Repeat --> Shuffle
    
    Map --> Project
    Project --> Rename
    Rename --> Filter
    
    Map --> Concat
    Batch --> Zip
```

#### Map Operation

The `Map` operation applies transformations (e.g., decode, resize, normalize) to dataset rows.

```cpp
// Create a decode operation
std::shared_ptr<TensorTransform> decode_op = std::make_shared<vision::Decode>();

// Apply the decode operation to the "image" column
ds = ds->Map({decode_op}, {"image"});
```

#### Batch Operation

The `Batch` operation combines multiple dataset rows into a single batch.

```cpp
// Create a batch of size 32, dropping the remainder
ds = ds->Batch(32, true);
```

#### Shuffle Operation

The `Shuffle` operation randomizes the order of dataset rows.

```cpp
// Shuffle the dataset with a buffer size of 1000
ds = ds->Shuffle(1000);
```

#### Repeat Operation

The `Repeat` operation repeats the dataset a specified number of times.

```cpp
// Repeat the dataset 10 times
ds = ds->Repeat(10);
```

Sources:
- [mindspore/ccsrc/minddata/dataset/include/dataset/datasets.h:396-416](mindspore/ccsrc/minddata/dataset/include/dataset/datasets.h:396-416)
- [mindspore/ccsrc/minddata/dataset/api/datasets.cc:417-515](mindspore/ccsrc/minddata/dataset/api/datasets.cc:417-515)
- [tests/ut/cpp/dataset/c_api_dataset_ops_test.cc](tests/ut/cpp/dataset/c_api_dataset_ops_test.cc)

## Iterators

Iterators provide a mechanism to traverse and retrieve data from the dataset. Once an iterator is created, it builds and launches the execution tree for the dataset pipeline.

```mermaid
classDiagram
    class Iterator {
        +GetNextRow()
        +Stop()
        -BuildAndLaunchTree()
        -consumer_
        -runtime_context_
    }
    
    class PullIterator {
        +GetNextRow()
        +GetRows()
        -BuildAndLaunchTree()
        -pull_consumer_
    }
    
    class TreeConsumer {
        +GetNextAsMap()
        +GetNextAsVector()
    }
    
    class PullBasedTreeConsumer {
        +GetNextAsMap()
        +GetNextAsVector()
    }
    
    Iterator o-- TreeConsumer : uses
    PullIterator o-- PullBasedTreeConsumer : uses
```

### Iterator Types

- **Iterator**: Standard iterator for traversing the dataset
- **PullIterator**: Pull-based iterator for scenarios that require direct control over iteration

### Creating and Using Iterators

```cpp
// Create an iterator
std::shared_ptr<Iterator> iter = ds->CreateIterator();

// Get data row by row
std::unordered_map<std::string, mindspore::MSTensor> row;
ASSERT_OK(iter->GetNextRow(&row));

// Process the data
while (row.size() != 0) {
    auto image = row["image"];
    auto label = row["label"];
    // Process image and label
    ASSERT_OK(iter->GetNextRow(&row));
}

// Stop the iterator when done
iter->Stop();
```

Sources:
- [mindspore/ccsrc/minddata/dataset/api/iterator.cc](mindspore/ccsrc/minddata/dataset/api/iterator.cc)
- [mindspore/ccsrc/minddata/dataset/include/dataset/iterator.h](mindspore/ccsrc/minddata/dataset/include/dataset/iterator.h)

## Dataset Building Process

When a dataset pipeline is constructed, it builds an Intermediate Representation (IR) tree of dataset nodes, which is then converted to an execution tree when an iterator is created.

```mermaid
flowchart TB
    subgraph "Dataset Creation Phase"
        DatasetConstructors["Dataset Constructors\n(Mnist, ImageFolder, etc.)"]
        Operations["Dataset Operations\n(Map, Batch, Shuffle, etc.)"]
        IRTree["IR Tree\n(DatasetNode hierarchy)"]
        
        DatasetConstructors --> Operations
        Operations --> IRTree
    end
    
    subgraph "Execution Phase"
        Iterator["Iterator Creation"]
        ExecutionTree["Execution Tree"]
        TreeBuild["Build and Launch Tree"]
        Data["Data Processing and Retrieval"]
        
        Iterator --> TreeBuild
        TreeBuild --> ExecutionTree
        ExecutionTree --> Data
    end
    
    IRTree --> Iterator
```

### Dataset Node Hierarchy

The dataset IR tree consists of:

- **Source Nodes**: Leaf nodes that provide the initial data (e.g., MnistNode, ImageFolderNode)
- **Operation Nodes**: Non-leaf nodes that transform data (e.g., MapNode, BatchNode, ShuffleNode)
- **Root Node**: The final node representing the complete dataset pipeline

### Execution Flow

1. User creates a dataset using source constructors (e.g., `Mnist()`, `ImageFolder()`)
2. User applies operations to the dataset (e.g., `Map()`, `Batch()`, `Shuffle()`)
3. Each operation creates a new node in the IR tree
4. User creates an iterator from the final dataset
5. The iterator builds and launches the execution tree
6. Data flows through the execution tree as the user retrieves rows from the iterator

Sources:
- [mindspore/ccsrc/minddata/dataset/api/datasets.cc:174-203](mindspore/ccsrc/minddata/dataset/api/datasets.cc:174-203)
- [mindspore/ccsrc/minddata/dataset/engine/ir/datasetops/dataset_node.h:183-408](mindspore/ccsrc/minddata/dataset/engine/ir/datasetops/dataset_node.h:183-408)

## Example Usage

Here's a complete example demonstrating how to use the Dataset System:

### Basic Dataset Pipeline

```cpp
// Create a MNIST dataset
std::string folder_path = "/path/to/mnist_data/";
std::shared_ptr<Dataset> ds = Mnist(folder_path, "all", std::make_shared<RandomSampler>(false, 10));

// Apply shuffle operation
ds = ds->Shuffle(4);

// Apply map operation to decode images
std::shared_ptr<TensorTransform> decode_op = std::make_shared<vision::Decode>();
ds = ds->Map({decode_op}, {"image"});

// Batch the dataset
ds = ds->Batch(2);

// Repeat the dataset
ds = ds->Repeat(2);

// Create an iterator
std::shared_ptr<Iterator> iter = ds->CreateIterator();

// Iterate the dataset and get each row
std::unordered_map<std::string, mindspore::MSTensor> row;
ASSERT_OK(iter->GetNextRow(&row));

uint64_t i = 0;
while (row.size() != 0) {
    i++;
    auto image = row["image"];
    auto label = row["label"];
    
    // Process the data
    std::cout << "Tensor image shape: " << image.Shape() << std::endl;
    std::cout << "Label: " << label.Data() << std::endl;
    
    ASSERT_OK(iter->GetNextRow(&row));
}

// Terminate the iterator
iter->Stop();
```

### Using Schema

```cpp
// Create a schema
std::shared_ptr<SchemaObj> schema = Schema();
ASSERT_OK(schema->add_column("image", mindspore::DataType::kNumberTypeUInt8, {28, 28, 1}));
ASSERT_OK(schema->add_column("label", mindspore::DataType::kNumberTypeUInt8, {1}));

// Apply schema to a TFRecord dataset
std::string file_path = "/path/to/data.tfrecord";
std::shared_ptr<Dataset> ds = TFRecord({file_path}, schema, {"image", "label"}, 0);
```

Sources:
- [tests/ut/cpp/dataset/c_api_dataset_ops_test.cc:139-198](tests/ut/cpp/dataset/c_api_dataset_ops_test.cc:139-198)
- [tests/ut/cpp/dataset/c_api_dataset_randomdata_test.cc:30-73](tests/ut/cpp/dataset/c_api_dataset_randomdata_test.cc:30-73)
- [tests/ut/cpp/dataset/c_api_dataset_manifest_test.cc:60-113](tests/ut/cpp/dataset/c_api_dataset_manifest_test.cc:60-113)

## Advanced Features

### Data Sampling for Distributed Training

For distributed training scenarios, you can use `DistributedSampler` to partition the dataset across multiple workers:

```cpp
// Create a distributed sampler with 4 shards, current worker is shard 0
std::shared_ptr<Sampler> sampler = std::make_shared<DistributedSampler>(4, 0, true);

// Create a dataset with the distributed sampler
std::shared_ptr<Dataset> ds = ImageFolder(folder_path, false, sampler);
```

### Custom Transformations

You can create custom transformations by implementing the `TensorTransform` interface:

```cpp
class MyTransform : public TensorTransform {
public:
    MyTransform() {}
    
protected:
    std::shared_ptr<TensorOperation> Parse() override {
        return std::make_shared<transforms::PreBuiltOperation>(std::make_shared<MyOp>());
    }
};

class MyOp : public TensorOp {
public:
    Status Compute(const std::shared_ptr<Tensor> &input, std::shared_ptr<Tensor> *output) override {
        // Custom transformation logic
        return Status::OK();
    }
};
```

Sources:
- [tests/ut/cpp/dataset/c_api_dataset_ops_test.cc:29-90](tests/ut/cpp/dataset/c_api_dataset_ops_test.cc:29-90)
- [tests/ut/cpp/dataset/c_api_samplers_test.cc:162-190](tests/ut/cpp/dataset/c_api_samplers_test.cc:162-190)
- [tests/ut/python/dataset/test_sampler_chain.py](tests/ut/python/dataset/test_sampler_chain.py)

## Performance Considerations

- **Number of Workers**: Use `SetNumWorkers()` to specify the number of threads for parallel processing
- **Prefetching**: Dataset operations automatically prefetch data to minimize waiting time
- **Caching**: Some datasets support caching to reduce I/O operations
- **Batch Size**: Choose appropriate batch sizes to optimize memory usage and computation efficiency

```cpp
// Set the number of worker threads to 8
ds = ds->SetNumWorkers(8);
```

Sources:
- [mindspore/ccsrc/minddata/dataset/include/dataset/datasets.h:125-134](mindspore/ccsrc/minddata/dataset/include/dataset/datasets.h:125-134)
- [tests/ut/cpp/dataset/c_api_dataset_randomdata_test.cc:161-190](tests/ut/cpp/dataset/c_api_dataset_randomdata_test.cc:161-190)

---

# Page: MindSpore Lite

# MindSpore Lite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/package_lite.cmake](cmake/package_lite.cmake)
- [mindspore/ccsrc/plugin/device/cpu/kernel/nnacl/infer/select_infer.c](mindspore/ccsrc/plugin/device/cpu/kernel/nnacl/infer/select_infer.c)
- [mindspore/lite/CMakeLists.txt](mindspore/lite/CMakeLists.txt)
- [mindspore/lite/build_lite.sh](mindspore/lite/build_lite.sh)
- [mindspore/lite/include/registry/register_kernel.h](mindspore/lite/include/registry/register_kernel.h)
- [mindspore/lite/src/CMakeLists.txt](mindspore/lite/src/CMakeLists.txt)
- [mindspore/lite/src/common/tensor_util.cc](mindspore/lite/src/common/tensor_util.cc)
- [mindspore/lite/src/common/tensor_util.h](mindspore/lite/src/common/tensor_util.h)
- [mindspore/lite/src/control_flow/actor/entrance_actor.cc](mindspore/lite/src/control_flow/actor/entrance_actor.cc)
- [mindspore/lite/src/control_flow/actor/entrance_actor.h](mindspore/lite/src/control_flow/actor/entrance_actor.h)
- [mindspore/lite/src/control_flow/actor/exit_actor.cc](mindspore/lite/src/control_flow/actor/exit_actor.cc)
- [mindspore/lite/src/control_flow/actor/exit_actor.h](mindspore/lite/src/control_flow/actor/exit_actor.h)
- [mindspore/lite/src/control_flow/actor/switch_actor.cc](mindspore/lite/src/control_flow/actor/switch_actor.cc)
- [mindspore/lite/src/control_flow/actor/switch_actor.h](mindspore/lite/src/control_flow/actor/switch_actor.h)
- [mindspore/lite/src/control_flow/control_flow_scheduler.cc](mindspore/lite/src/control_flow/control_flow_scheduler.cc)
- [mindspore/lite/src/control_flow/control_flow_scheduler.h](mindspore/lite/src/control_flow/control_flow_scheduler.h)
- [mindspore/lite/src/extendrt/CMakeLists.txt](mindspore/lite/src/extendrt/CMakeLists.txt)
- [mindspore/lite/src/registry/kernel_interface_registry.cc](mindspore/lite/src/registry/kernel_interface_registry.cc)
- [mindspore/lite/src/registry/kernel_interface_registry.h](mindspore/lite/src/registry/kernel_interface_registry.h)
- [mindspore/lite/src/registry/register_kernel.cc](mindspore/lite/src/registry/register_kernel.cc)
- [mindspore/lite/src/registry/register_kernel_impl.cc](mindspore/lite/src/registry/register_kernel_impl.cc)
- [mindspore/lite/src/registry/register_kernel_impl.h](mindspore/lite/src/registry/register_kernel_impl.h)
- [mindspore/lite/src/registry/register_kernel_interface.cc](mindspore/lite/src/registry/register_kernel_interface.cc)
- [mindspore/lite/src/tensor.cc](mindspore/lite/src/tensor.cc)
- [mindspore/lite/src/tensor.h](mindspore/lite/src/tensor.h)
- [mindspore/lite/src/tensorlist.cc](mindspore/lite/src/tensorlist.cc)
- [mindspore/lite/src/tensorlist.h](mindspore/lite/src/tensorlist.h)
- [mindspore/lite/test/CMakeLists.txt](mindspore/lite/test/CMakeLists.txt)
- [mindspore/lite/test/runtest.sh](mindspore/lite/test/runtest.sh)
- [mindspore/lite/tools/benchmark/CMakeLists.txt](mindspore/lite/tools/benchmark/CMakeLists.txt)
- [mindspore/lite/tools/benchmark/benchmark_base.cc](mindspore/lite/tools/benchmark/benchmark_base.cc)
- [mindspore/lite/tools/benchmark/benchmark_base.h](mindspore/lite/tools/benchmark/benchmark_base.h)
- [mindspore/lite/tools/benchmark/benchmark_unified_api.cc](mindspore/lite/tools/benchmark/benchmark_unified_api.cc)
- [mindspore/lite/tools/benchmark/benchmark_unified_api.h](mindspore/lite/tools/benchmark/benchmark_unified_api.h)
- [mindspore/lite/tools/benchmark/main.cc](mindspore/lite/tools/benchmark/main.cc)
- [mindspore/lite/tools/benchmark/run_benchmark.cc](mindspore/lite/tools/benchmark/run_benchmark.cc)
- [mindspore/lite/tools/benchmark/run_benchmark.h](mindspore/lite/tools/benchmark/run_benchmark.h)
- [mindspore/lite/tools/benchmark_train/main.cc](mindspore/lite/tools/benchmark_train/main.cc)
- [mindspore/lite/tools/converter/CMakeLists.txt](mindspore/lite/tools/converter/CMakeLists.txt)
- [mindspore/lite/tools/converter/anf_transform.cc](mindspore/lite/tools/converter/anf_transform.cc)
- [mindspore/lite/tools/converter/anf_transform.h](mindspore/lite/tools/converter/anf_transform.h)
- [mindspore/lite/tools/cropper/main.cc](mindspore/lite/tools/cropper/main.cc)

</details>



MindSpore Lite is a lightweight deep learning framework designed for edge computing, mobile devices, and IoT scenarios. It provides a compact runtime solution for deploying AI models with high performance on resource-constrained environments. MindSpore Lite focuses on efficient inference capabilities while supporting various hardware backends and optimization techniques.

## 1. Architecture Overview

MindSpore Lite is architected to provide efficient model execution for edge devices and mobile platforms. It offers comprehensive support for model conversion, inference optimization, and cross-platform deployment.

### High-level Architecture

```mermaid
graph TB
    subgraph "Frontend"
        API["API Layer (C++/C/Java)"]
        ModelConverter["Model Converter"]
        Parser["Model Parser"]
    end
    
    subgraph "Core Runtime"
        Session["Lite Session"]
        Scheduler["Scheduler"]
        MemoryManager["Memory Manager"]
        Executor["Executor"]
        Kernel["Kernel Registry"]
    end
    
    subgraph "Hardware Acceleration"
        CPU["CPU Kernels"]
        GPU["GPU (OpenCL/CUDA)"]
        NPU["NPU/NNAPI"]
        Ascend["Ascend"]
        CoreML["CoreML"]
    end
    
    subgraph "Optimizations"
        Quantization["Quantization"]
        Fusion["Operator Fusion"]
        Compression["Weight Compression"]
        RunTimePass["Runtime Optimization"]
    end
    
    API --> Session
    ModelConverter --> Parser
    Parser --> Session
    
    Session --> Scheduler
    Scheduler --> Executor
    Executor --> Kernel
    MemoryManager --> Session
    
    Kernel --> CPU
    Kernel --> GPU
    Kernel --> NPU
    Kernel --> Ascend
    Kernel --> CoreML
    
    Optimizations --> Core Runtime
```

Sources: [mindspore/lite/CMakeLists.txt:1-692](mindspore/lite/CMakeLists.txt:1-692), [mindspore/lite/src/CMakeLists.txt:1-127](mindspore/lite/src/CMakeLists.txt:1-127)

### Component Interaction Flow

```mermaid
sequenceDiagram
    participant App as Application
    participant API as API Layer
    participant Session as Lite Session
    participant Executor as Executor
    participant Kernel as Kernel Registry
    participant HW as Hardware Backend
    
    App->>API: Load Model
    API->>Session: BuildModel
    Session->>Session: Initialize
    Session->>Executor: PrepareExecute
    Executor->>Kernel: Register Kernels
    
    App->>API: Input Data
    API->>Session: RunModel
    Session->>Executor: Execute
    Executor->>Kernel: Invoke Kernels
    Kernel->>HW: Execute Operations
    HW->>Kernel: Return Results
    Kernel->>Executor: Return Results
    Executor->>Session: Aggregate Results
    Session->>API: Return Output
    API->>App: Return Inference Results
```

Sources: [mindspore/lite/src/litert/lite_session.cc](mindspore/lite/src/litert/lite_session.cc), [mindspore/lite/src/litert/executor.cc](mindspore/lite/src/litert/executor.cc)

## 2. Core Components

### 2.1 Tensor System

MindSpore Lite's tensor system provides the fundamental data structures for neural network operations. It supports various data types, memory layouts, and efficient memory management.

```mermaid
classDiagram
    class Tensor {
        -TensorC tensor_c_
        -std::string tensor_name_
        -TypeId data_type()
        -std::vector<int> shape()
        -void* data()
        +MallocData()
        +FreeData()
        +Size()
    }
    
    class LiteQuantParam {
        +double scale
        +int32_t zeroPoint
        +float var_corr
        +float mean_corr
        +double min
        +double max
    }
    
    class TensorC {
        +bool enable_fp16_
        +int data_type_
        +int format_
        +Category category_
        +void* data_
        +int shape_size_
        +int shape_[MAX_SHAPE_SIZE]
    }
    
    Tensor --> TensorC : contains
    Tensor --> LiteQuantParam : contains
```

The Tensor class is the primary data container in MindSpore Lite. It encapsulates:
- Memory allocation and deallocation
- Shape and data type information
- Quantization parameters
- Reference counting for memory optimization

Sources: [mindspore/lite/src/tensor.h:17-607](mindspore/lite/src/tensor.h:17-607), [mindspore/lite/src/tensor.cc:1-461](mindspore/lite/src/tensor.cc:1-461), [mindspore/lite/src/common/tensor_util.h:1-69](mindspore/lite/src/common/tensor_util.h:1-69)

### 2.2 Model Representation and Session

The MindSpore Lite session manages model execution and resource allocation throughout the inference process.

```mermaid
graph TB
    subgraph "Model Loading"
        Model["Model"]
        LiteModel["LiteModel"]
        MetaGraph["MetaGraph"]
        Context["Context"]
    end
    
    subgraph "Execution"
        LiteSession["LiteSession"]
        Scheduler["Scheduler"]
        SubGraphKernel["SubGraphKernel"]
        LiteKernel["LiteKernel"]
    end
    
    Model --> LiteModel
    LiteModel --> LiteSession
    Context --> LiteSession
    MetaGraph --> LiteModel
    
    LiteSession --> Scheduler
    Scheduler --> SubGraphKernel
    SubGraphKernel --> LiteKernel
```

The session handles:
- Model loading and parsing
- Memory allocation
- Inference scheduling
- Resource management

Sources: [mindspore/lite/src/litert/lite_session.cc](mindspore/lite/src/litert/lite_session.cc), [mindspore/lite/src/litert/lite_model.cc](mindspore/lite/src/litert/lite_model.cc)

### 2.3 Kernel Registry and Execution

The kernel system provides implementations for neural network operations across different hardware backends.

```mermaid
graph TB
    subgraph "Kernel Registry"
        KernelRegistry["KernelRegistry"]
        CPUKernel["CPU Kernels"]
        GPUKernel["GPU Kernels"]
        NPUKernel["NPU Kernels"]
        CustomKernel["Custom Kernels"]
    end
    
    subgraph "Kernel Execution"
        LiteKernel["LiteKernel"]
        KernelExec["KernelExec"]
        SubGraphKernel["SubGraphKernel"]
    end
    
    KernelRegistry --> CPUKernel
    KernelRegistry --> GPUKernel
    KernelRegistry --> NPUKernel
    KernelRegistry --> CustomKernel
    
    CPUKernel --> LiteKernel
    GPUKernel --> LiteKernel
    NPUKernel --> LiteKernel
    CustomKernel --> LiteKernel
    
    LiteKernel --> KernelExec
    KernelExec --> SubGraphKernel
```

The kernel system includes:
- A registry for different operation implementations
- CPU kernels with architecture-specific optimizations (ARM, x86)
- GPU kernels for OpenCL and CUDA
- Delegate mechanisms for NPU, NNAPI, and custom accelerators
- Support for custom kernel registration

Sources: [mindspore/lite/src/litert/kernel_registry.cc](mindspore/lite/src/litert/kernel_registry.cc), [mindspore/lite/src/registry/register_kernel.cc](mindspore/lite/src/registry/register_kernel.cc), [mindspore/lite/include/registry/register_kernel.h](mindspore/lite/include/registry/register_kernel.h)

## 3. Execution Modes

### 3.1 Graph Mode Execution

MindSpore Lite primarily uses a graph-based execution model where the entire computation graph is optimized before execution.

```mermaid
graph TB
    subgraph "Graph Compilation"
        ModelLoading["Model Loading"]
        GraphOptimization["Graph Optimization"]
        KernelSelection["Kernel Selection"]
        MemoryPlanning["Memory Planning"]
    end
    
    subgraph "Graph Execution"
        NodeExecution["Node Execution"]
        TensorAllocation["Tensor Allocation"]
        ResultCollection["Result Collection"]
    end
    
    ModelLoading --> GraphOptimization
    GraphOptimization --> KernelSelection
    KernelSelection --> MemoryPlanning
    
    MemoryPlanning --> TensorAllocation
    TensorAllocation --> NodeExecution
    NodeExecution --> ResultCollection
```

Graph mode offers:
- Static optimization before execution
- Reduced overhead during inference
- Memory optimization across the entire graph
- Fusion of operations for better performance

Sources: [mindspore/lite/tools/converter/anf_transform.cc:203-447](mindspore/lite/tools/converter/anf_transform.cc:203-447)

### 3.2 Control Flow Execution

MindSpore Lite supports control flow operations for dynamic execution paths within models.

```mermaid
graph TB
    subgraph "Control Flow Components"
        CFScheduler["ControlFlowScheduler"]
        SubgraphCreator["ControlSubgraphCreator"]
        SwitchKernel["SwitchKernel"]
        WhileKernel["WhileKernel"]
        IfKernel["IfKernel"]
    end
    
    subgraph "MindRT Control Flow"
        EntranceActor["EntranceActor"]
        SwitchActor["SwitchActor"]
        ExitActor["ExitActor"]
        ControlActor["ControlActor"]
    end
    
    CFScheduler --> SubgraphCreator
    SubgraphCreator --> SwitchKernel
    SubgraphCreator --> WhileKernel
    SubgraphCreator --> IfKernel
    
    SwitchKernel --> SwitchActor
    WhileKernel --> ControlActor
    IfKernel --> ControlActor
    EntranceActor --> SwitchActor
    SwitchActor --> ExitActor
```

Control flow enables:
- Conditional execution (if/else)
- Loop structures (while)
- Dynamic shapes and variable-length sequences
- TensorList operations for sequence data

Sources: [mindspore/lite/src/control_flow/control_flow_scheduler.cc:1-33](mindspore/lite/src/control_flow/control_flow_scheduler.cc:1-33), [mindspore/lite/src/control_flow/control_flow_scheduler.h:1-12](mindspore/lite/src/control_flow/control_flow_scheduler.h:1-12), [mindspore/lite/src/control_flow/actor/switch_actor.cc:1-13](mindspore/lite/src/control_flow/actor/switch_actor.cc:1-13), [mindspore/lite/src/control_flow/actor/exit_actor.cc:1-8](mindspore/lite/src/control_flow/actor/exit_actor.cc:1-8), [mindspore/lite/src/control_flow/actor/entrance_actor.cc:1-6](mindspore/lite/src/control_flow/actor/entrance_actor.cc:1-6)

### 3.3 Memory Management

MindSpore Lite employs sophisticated memory management strategies to minimize memory usage on resource-constrained devices.

```mermaid
graph TB
    subgraph "Memory Management"
        Allocator["Allocator"]
        InnerAllocator["InnerAllocator"]
        RuntimeAllocator["RuntimeAllocator"]
        BFCMemory["BFC Memory Allocator"]
        DynamicMemManager["DynamicMemManager"]
    end
    
    subgraph "Memory Optimization"
        WeightDecode["Weight Decoder"]
        TensorRefCount["Tensor Reference Counting"]
        MemoryReuse["Memory Reuse"]
        SharedWeights["Weight Sharing"]
    end
    
    Allocator --> InnerAllocator
    Allocator --> RuntimeAllocator
    Allocator --> BFCMemory
    BFCMemory --> DynamicMemManager
    
    TensorRefCount --> MemoryReuse
    WeightDecode --> SharedWeights
```

Memory management features include:
- Customizable allocators for different scenarios
- Reference counting for efficient memory reuse
- Weight sharing between multiple model instances
- BFC (Best-Fit with Coalescing) memory allocation for large models
- Weight compression and lazy decompression

Sources: [mindspore/lite/src/litert/inner_allocator.cc](mindspore/lite/src/litert/inner_allocator.cc), [mindspore/lite/src/litert/runtime_allocator.cc](mindspore/lite/src/litert/runtime_allocator.cc), [mindspore/lite/src/CMakeLists.txt:182-210](mindspore/lite/src/CMakeLists.txt:182-210)

## 4. Hardware Acceleration and Optimization

### 4.1 CPU Optimizations

MindSpore Lite includes extensive CPU optimizations for different architectures.

| Architecture | Optimization Features |
|--------------|----------------------|
| ARM64        | NEON, FP16, Assembly-level optimizations |
| ARM32        | NEON, Assembly-level optimizations |
| x86_64       | SSE, AVX, AVX512 instruction sets |
| Embedded     | Architecture-specific tuning |

Sources: [mindspore/lite/CMakeLists.txt:23-39](mindspore/lite/CMakeLists.txt:23-39), [mindspore/lite/src/CMakeLists.txt:543-557](mindspore/lite/src/CMakeLists.txt:543-557)

### 4.2 GPU Acceleration

MindSpore Lite supports multiple GPU backends for acceleration.

```mermaid
graph TB
    subgraph "GPU Backends"
        OpenCL["OpenCL (ARM Mali, Qualcomm Adreno)"]
        CUDA["CUDA (NVIDIA)"]
        TensorRT["TensorRT (NVIDIA)"]
    end
    
    subgraph "GPU Features"
        Delegate["Delegate Mechanism"]
        FP16["FP16 Computation"]
        TextureComputing["Texture Computing"]
        KernelTuning["Kernel Auto-Tuning"]
    end
    
    OpenCL --> Delegate
    CUDA --> Delegate
    TensorRT --> Delegate
    
    Delegate --> FP16
    Delegate --> TextureComputing
    Delegate --> KernelTuning
```

GPU acceleration provides:
- OpenCL support for mobile GPUs (Mali, Adreno)
- CUDA and TensorRT support for NVIDIA GPUs
- Texture-based computing for specific operations
- FP16 precision for faster computation
- Kernel tuning for different GPU architectures

Sources: [mindspore/lite/CMakeLists.txt:12-17](mindspore/lite/CMakeLists.txt:12-17), [mindspore/lite/src/CMakeLists.txt:477-481](mindspore/lite/src/CMakeLists.txt:477-481), [mindspore/lite/src/CMakeLists.txt:785-837](mindspore/lite/src/CMakeLists.txt:785-837)

### 4.3 NPU, NNAPI, and Other Accelerators

MindSpore Lite supports various dedicated neural processing units and acceleration APIs.

| Accelerator | Supported Hardware | Key Features |
|-------------|-------------------|--------------|
| NPU         | Huawei HiSilicon, other NPUs | Custom operator implementation, delegation |
| NNAPI       | Android devices | Android Neural Networks API integration |
| CoreML      | Apple devices | iOS/macOS acceleration |
| Ascend      | Huawei Ascend AI processors | Optimized kernels for Ascend hardware |

Sources: [mindspore/lite/CMakeLists.txt:19-22](mindspore/lite/CMakeLists.txt:19-22), [mindspore/lite/src/CMakeLists.txt:484-495](mindspore/lite/src/CMakeLists.txt:484-495)

## 5. Advanced Features

### 5.1 Model Conversion and Optimization

MindSpore Lite includes a comprehensive converter tool for transforming models from other frameworks.

```mermaid
graph TB
    subgraph "Input Formats"
        TFLite["TensorFlow Lite"]
        TF["TensorFlow"]
        ONNX["ONNX"]
        Caffe["Caffe"]
        PyTorch["PyTorch (Optional)"]
    end
    
    subgraph "Conversion Process"
        Parser["Format Parser"]
        ANF["ANF Graph"]
        GraphOpt["Graph Optimization"]
        Fusion["Operator Fusion"]
        Quantization["Quantization"]
    end
    
    subgraph "Output Formats"
        MindIR["MindIR"]
        FlatBuffer["FlatBuffer"]
    end
    
    TFLite --> Parser
    TF --> Parser
    ONNX --> Parser
    Caffe --> Parser
    PyTorch --> Parser
    
    Parser --> ANF
    ANF --> GraphOpt
    GraphOpt --> Fusion
    Fusion --> Quantization
    
    Quantization --> MindIR
    Quantization --> FlatBuffer
```

The converter offers:
- Multi-format support (TFLite, TF, ONNX, Caffe)
- Extensive graph optimizations
- Operator fusion for better performance
- Post-training quantization (INT8, FP16)
- Dynamic shape support
- Custom operator mapping

Sources: [mindspore/lite/tools/converter/CMakeLists.txt:1-101](mindspore/lite/tools/converter/CMakeLists.txt:1-101), [mindspore/lite/tools/converter/anf_transform.cc:1-146](mindspore/lite/tools/converter/anf_transform.cc:1-146), [mindspore/lite/tools/converter/anf_transform.h:1-25](mindspore/lite/tools/converter/anf_transform.h:1-25)

### 5.2 Quantization

MindSpore Lite supports various quantization methods to reduce model size and improve performance.

| Quantization Type | Description | Benefits |
|-------------------|-------------|----------|
| Post-training Quantization | Quantize weights and activations after training | 4x size reduction, 2-3x performance improvement |
| Weight-only Quantization | Quantize only weights, keeping activations in FP32 | Balance between accuracy and performance |
| FP16 Quantization | Convert FP32 to FP16 | 2x size reduction, GPU acceleration |
| INT8 Quantization | Full 8-bit integer quantization | 4x size reduction, significant speedup |
| Mixed Precision | Different precision for different operations | Optimal accuracy-performance tradeoff |

Sources: [mindspore/lite/CMakeLists.txt:39-41](mindspore/lite/CMakeLists.txt:39-41), [mindspore/lite/tools/converter/quantizer/quantization_optimizer.cc](mindspore/lite/tools/converter/quantizer/quantization_optimizer.cc)

### 5.3 Benchmarking and Performance Analysis

MindSpore Lite includes tools for benchmarking and analyzing model performance.

```mermaid
graph TB
    subgraph "Benchmark Tools"
        BenchmarkBase["BenchmarkBase"]
        BenchmarkUnifiedAPI["BenchmarkUnifiedAPI"]
        BenchmarkCAPI["BenchmarkCAPI"]
    end
    
    subgraph "Performance Metrics"
        Latency["Latency Measurement"]
        Memory["Memory Usage Tracking"]
        Accuracy["Accuracy Validation"]
    end
    
    subgraph "Analysis"
        PerOpStats["Per-Operation Statistics"]
        MemoryAnalysis["Memory Analysis"]
        ComparisonTool["Backend Comparison"]
    end
    
    BenchmarkBase --> BenchmarkUnifiedAPI
    BenchmarkBase --> BenchmarkCAPI
    
    BenchmarkUnifiedAPI --> Latency
    BenchmarkUnifiedAPI --> Memory
    BenchmarkUnifiedAPI --> Accuracy
    
    Latency --> PerOpStats
    Memory --> MemoryAnalysis
    Accuracy --> ComparisonTool
```

The benchmark system provides:
- Accurate measurement of model inference time
- Per-operation performance analysis
- Memory usage tracking
- Comparison between different hardware backends
- Automatic random data generation or custom input data
- Support for various model formats

Sources: [mindspore/lite/tools/benchmark/benchmark_base.h:1-85](mindspore/lite/tools/benchmark/benchmark_base.h:1-85), [mindspore/lite/tools/benchmark/benchmark_unified_api.h:1-45](mindspore/lite/tools/benchmark/benchmark_unified_api.h:1-45), [mindspore/lite/tools/benchmark/benchmark_base.cc:1-57](mindspore/lite/tools/benchmark/benchmark_base.cc:1-57), [mindspore/lite/tools/benchmark/benchmark_unified_api.cc:1-35](mindspore/lite/tools/benchmark/benchmark_unified_api.cc:1-35), [mindspore/lite/tools/benchmark/CMakeLists.txt:1-34](mindspore/lite/tools/benchmark/CMakeLists.txt:1-34)

### 5.4 Custom Operator Registration

MindSpore Lite allows developers to register custom operators to extend its functionality.

```mermaid
graph TB
    subgraph "Custom Operator Registration"
        KernelInterface["Kernel Interface Definition"]
        RegisterKernel["Register Kernel API"]
        KernelRegistry["Kernel Registry"]
        CustomImplementation["Custom Implementation"]
    end
    
    subgraph "Integration"
        KernelResolver["Kernel Resolver"]
        OpParameter["Operation Parameters"]
        KernelExecution["Kernel Execution"]
    end
    
    KernelInterface --> CustomImplementation
    CustomImplementation --> RegisterKernel
    RegisterKernel --> KernelRegistry
    
    KernelRegistry --> KernelResolver
    OpParameter --> KernelResolver
    KernelResolver --> KernelExecution
```

Custom operator support includes:
- Well-defined registration API
- Runtime kernel resolution
- Support for CPU, GPU, and other backends
- Integration with the standard operator pipeline
- Platform-specific optimizations

Sources: [mindspore/lite/include/registry/register_kernel.h](mindspore/lite/include/registry/register_kernel.h), [mindspore/lite/src/registry/register_kernel.cc](mindspore/lite/src/registry/register_kernel.cc)

## 6. Deployment and Cross-Platform Support

MindSpore Lite supports deployment across multiple platforms with optimized binaries for each target.

| Platform | Supported Architectures | Features |
|----------|------------------------|----------|
| Android  | ARM64, ARM32 | Java API, NDK integration, NNAPI delegation |
| iOS      | ARM64 | CoreML integration, Metal support |
| Linux    | x86_64, ARM64, ARM32 | Server deployment, embedded systems |
| Windows  | x86_64 | Desktop applications |
| Embedded | Various MCUs, SoCs | Specialized builds for IoT devices |

Sources: [mindspore/lite/CMakeLists.txt:663-693](mindspore/lite/CMakeLists.txt:663-693), [cmake/package_lite.cmake:1-74](cmake/package_lite.cmake:1-74)

### 6.1 Integration APIs

MindSpore Lite provides multiple APIs for different integration scenarios:

| API Type | Target Users | Key Features |
|----------|--------------|--------------|
| C++ API | Native applications | Full feature set, high performance |
| C API | Cross-language binding | Language independence, standard ABI |
| Java API | Android applications | Android integration, Java ecosystem |
| Python API | Research, rapid prototyping | Ease of use, Python ecosystem |

Sources: [mindspore/lite/src/CMakeLists.txt:85-101](mindspore/lite/src/CMakeLists.txt:85-101), [mindspore/lite/build_lite.sh:80-234](mindspore/lite/build_lite.sh:80-234)

## 7. Building and Testing

MindSpore Lite uses CMake as its build system with extensive configuration options for different deployment targets.

```mermaid
graph TB
    subgraph "Build Options"
        Platforms["Platforms (Android/iOS/Linux/Windows)"]
        Backends["Backends (CPU/GPU/NPU/etc.)"]
        Features["Features (Train/Convert/etc.)"]
    end
    
    subgraph "Build Process"
        Configure["CMake Configuration"]
        Compile["Compilation"]
        Package["Packaging"]
    end
    
    subgraph "Testing"
        UnitTests["Unit Tests"]
        BenchmarkTests["Benchmark Tests"]
        IntegrationTests["Integration Tests"]
    end
    
    Platforms --> Configure
    Backends --> Configure
    Features --> Configure
    
    Configure --> Compile
    Compile --> Package
    
    Compile --> UnitTests
    UnitTests --> BenchmarkTests
    BenchmarkTests --> IntegrationTests
```

The build system supports:
- Cross-compilation for various targets
- Configurable feature flags
- Custom build options for specialized deployments
- Comprehensive test suite
- Packaging for different platforms

Sources: [mindspore/lite/CMakeLists.txt:1-100](mindspore/lite/CMakeLists.txt:1-100), [mindspore/lite/build_lite.sh:1-79](mindspore/lite/build_lite.sh:1-79), [mindspore/lite/test/CMakeLists.txt:1-50](mindspore/lite/test/CMakeLists.txt:1-50), [mindspore/lite/test/runtest.sh:1-40](mindspore/lite/test/runtest.sh:1-40)

## 8. Summary

MindSpore Lite provides a comprehensive framework for deploying deep learning models on edge devices and mobile platforms. Its key strengths include:

1. **Versatility**: Support for multiple platforms, hardware backends, and model formats
2. **Performance**: Extensive optimizations for CPU, GPU, NPU, and specialized hardware
3. **Flexibility**: Various execution modes including graph execution and control flow
4. **Efficiency**: Advanced memory management and optimization techniques
5. **Extensibility**: Custom operator support and hardware delegation mechanisms

These capabilities make MindSpore Lite a powerful solution for edge AI deployment across diverse scenarios from mobile applications to industrial IoT systems.

Sources: [mindspore/lite/CMakeLists.txt](mindspore/lite/CMakeLists.txt), [mindspore/lite/src/CMakeLists.txt](mindspore/lite/src/CMakeLists.txt), [cmake/package_lite.cmake](cmake/package_lite.cmake)