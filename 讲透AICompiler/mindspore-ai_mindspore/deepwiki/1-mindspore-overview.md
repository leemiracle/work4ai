<!-- source: DeepWiki mcp.deepwiki.com · repo mindspore-ai/mindspore · page 1 MindSpore Overview · fetched 2026-11-17 -->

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

