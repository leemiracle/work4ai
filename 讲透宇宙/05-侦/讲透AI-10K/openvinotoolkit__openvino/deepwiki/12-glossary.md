<!-- source: DeepWiki mcp.deepwiki.com · repo openvinotoolkit/openvino · page 12 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/common/snippets/include/snippets/generator.hpp](src/common/snippets/include/snippets/generator.hpp)
- [src/common/snippets/include/snippets/lowered/linear_ir.hpp](src/common/snippets/include/snippets/lowered/linear_ir.hpp)
- [src/common/snippets/include/snippets/lowered/loop_info.hpp](src/common/snippets/include/snippets/lowered/loop_info.hpp)
- [src/common/snippets/include/snippets/lowered/loop_manager.hpp](src/common/snippets/include/snippets/lowered/loop_manager.hpp)
- [src/common/snippets/include/snippets/lowered/pass/insert_specific_iterations.hpp](src/common/snippets/include/snippets/lowered/pass/insert_specific_iterations.hpp)
- [src/common/snippets/include/snippets/lowered/pass/split_loops.hpp](src/common/snippets/include/snippets/lowered/pass/split_loops.hpp)
- [src/common/snippets/include/snippets/op/subgraph.hpp](src/common/snippets/include/snippets/op/subgraph.hpp)
- [src/common/snippets/include/snippets/runtime_configurator.hpp](src/common/snippets/include/snippets/runtime_configurator.hpp)
- [src/common/snippets/src/generator.cpp](src/common/snippets/src/generator.cpp)
- [src/common/snippets/src/lowered/linear_ir.cpp](src/common/snippets/src/lowered/linear_ir.cpp)
- [src/common/snippets/src/lowered/loop_info.cpp](src/common/snippets/src/lowered/loop_info.cpp)
- [src/common/snippets/src/lowered/loop_manager.cpp](src/common/snippets/src/lowered/loop_manager.cpp)
- [src/common/snippets/src/lowered/pass/assign_registers.cpp](src/common/snippets/src/lowered/pass/assign_registers.cpp)
- [src/common/snippets/src/lowered/pass/define_buffer_clusters.cpp](src/common/snippets/src/lowered/pass/define_buffer_clusters.cpp)
- [src/common/snippets/src/lowered/pass/extract_loop_invariants.cpp](src/common/snippets/src/lowered/pass/extract_loop_invariants.cpp)
- [src/common/snippets/src/lowered/pass/fuse_loops.cpp](src/common/snippets/src/lowered/pass/fuse_loops.cpp)
- [src/common/snippets/src/lowered/pass/init_loops.cpp](src/common/snippets/src/lowered/pass/init_loops.cpp)
- [src/common/snippets/src/lowered/pass/insert_broadcastmove.cpp](src/common/snippets/src/lowered/pass/insert_broadcastmove.cpp)
- [src/common/snippets/src/lowered/pass/insert_buffers.cpp](src/common/snippets/src/lowered/pass/insert_buffers.cpp)
- [src/common/snippets/src/lowered/pass/insert_loops.cpp](src/common/snippets/src/lowered/pass/insert_loops.cpp)
- [src/common/snippets/src/lowered/pass/insert_specific_iterations.cpp](src/common/snippets/src/lowered/pass/insert_specific_iterations.cpp)
- [src/common/snippets/src/lowered/pass/load_movebroadcast_to_broadcastload.cpp](src/common/snippets/src/lowered/pass/load_movebroadcast_to_broadcastload.cpp)
- [src/common/snippets/src/lowered/pass/split_loops.cpp](src/common/snippets/src/lowered/pass/split_loops.cpp)
- [src/common/snippets/src/lowered/pass/validate.cpp](src/common/snippets/src/lowered/pass/validate.cpp)
- [src/common/snippets/src/lowered/pass/validate_expanded_loops.cpp](src/common/snippets/src/lowered/pass/validate_expanded_loops.cpp)
- [src/common/snippets/src/op/subgraph.cpp](src/common/snippets/src/op/subgraph.cpp)
- [src/common/snippets/src/pass/collapse_subgraph.cpp](src/common/snippets/src/pass/collapse_subgraph.cpp)
- [src/common/snippets/src/pass/validate.cpp](src/common/snippets/src/pass/validate.cpp)
- [src/common/snippets/src/runtime_configurator.cpp](src/common/snippets/src/runtime_configurator.cpp)
- [src/common/snippets/src/shape_inference/shape_inference.cpp](src/common/snippets/src/shape_inference/shape_inference.cpp)
- [src/common/snippets/tests/include/lir_comparator.hpp](src/common/snippets/tests/include/lir_comparator.hpp)
- [src/common/snippets/tests/include/lir_test_utils.hpp](src/common/snippets/tests/include/lir_test_utils.hpp)
- [src/common/snippets/tests/src/lir_comparator.cpp](src/common/snippets/tests/src/lir_comparator.cpp)
- [src/common/snippets/tests/src/lir_test_utils.cpp](src/common/snippets/tests/src/lir_test_utils.cpp)
- [src/common/snippets/tests/src/lowered/pass/compute_buffer_allocation_size.cpp](src/common/snippets/tests/src/lowered/pass/compute_buffer_allocation_size.cpp)
- [src/common/snippets/tests/src/lowered/pass/extracted_loop_invariants.cpp](src/common/snippets/tests/src/lowered/pass/extracted_loop_invariants.cpp)
- [src/common/snippets/tests/src/lowered/pass/insert_specific_iterations.cpp](src/common/snippets/tests/src/lowered/pass/insert_specific_iterations.cpp)
- [src/common/snippets/tests/src/lowered/pass/loop.cpp](src/common/snippets/tests/src/lowered/pass/loop.cpp)
- [src/common/snippets/tests/src/lowered/pass/split_loops.cpp](src/common/snippets/tests/src/lowered/pass/split_loops.cpp)
- [src/common/util/CMakeLists.txt](src/common/util/CMakeLists.txt)
- [src/common/util/include/openvino/util/file_util.hpp](src/common/util/include/openvino/util/file_util.hpp)
- [src/common/util/include/openvino/util/ov_version.hpp](src/common/util/include/openvino/util/ov_version.hpp)
- [src/common/util/src/file_util.cpp](src/common/util/src/file_util.cpp)
- [src/core/dev_api/openvino/core/so_extension.hpp](src/core/dev_api/openvino/core/so_extension.hpp)
- [src/core/src/graph_util.cpp](src/core/src/graph_util.cpp)
- [src/core/tests/extension.cpp](src/core/tests/extension.cpp)
- [src/core/tests/ov_version.cpp](src/core/tests/ov_version.cpp)
- [src/frontends/common/src/manager.cpp](src/frontends/common/src/manager.cpp)
- [src/frontends/common/src/plugin_loader.hpp](src/frontends/common/src/plugin_loader.hpp)
- [src/frontends/common/src/utils.hpp](src/frontends/common/src/utils.hpp)
- [src/inference/dev_api/openvino/runtime/icache_manager.hpp](src/inference/dev_api/openvino/runtime/icache_manager.hpp)
- [src/inference/dev_api/openvino/runtime/icore.hpp](src/inference/dev_api/openvino/runtime/icore.hpp)
- [src/inference/dev_api/openvino/runtime/internal_properties.hpp](src/inference/dev_api/openvino/runtime/internal_properties.hpp)
- [src/inference/dev_api/openvino/runtime/single_file_storage.hpp](src/inference/dev_api/openvino/runtime/single_file_storage.hpp)
- [src/inference/dev_api/openvino/runtime/tlv_format.hpp](src/inference/dev_api/openvino/runtime/tlv_format.hpp)
- [src/inference/include/openvino/runtime/core.hpp](src/inference/include/openvino/runtime/core.hpp)
- [src/inference/src/cache_manager.hpp](src/inference/src/cache_manager.hpp)
- [src/inference/src/cpp/core.cpp](src/inference/src/cpp/core.cpp)
- [src/inference/src/dev/core_impl.cpp](src/inference/src/dev/core_impl.cpp)
- [src/inference/src/dev/core_impl.hpp](src/inference/src/dev/core_impl.hpp)
- [src/inference/src/dev/iplugin.cpp](src/inference/src/dev/iplugin.cpp)
- [src/inference/src/dev/tlv_format.cpp](src/inference/src/dev/tlv_format.cpp)
- [src/inference/src/model_reader.cpp](src/inference/src/model_reader.cpp)
- [src/inference/src/single_file_storage.cpp](src/inference/src/single_file_storage.cpp)
- [src/inference/tests/functional/caching_test.cpp](src/inference/tests/functional/caching_test.cpp)
- [src/inference/tests/functional/ov_core_test.cpp](src/inference/tests/functional/ov_core_test.cpp)
- [src/inference/tests/unit/single_file_storage.cpp](src/inference/tests/unit/single_file_storage.cpp)
- [src/inference/tests/unit/tlv_format.cpp](src/inference/tests/unit/tlv_format.cpp)
- [src/plugins/intel_cpu/src/emitters/snippets/cpu_runtime_configurator.cpp](src/plugins/intel_cpu/src/emitters/snippets/cpu_runtime_configurator.cpp)
- [src/plugins/intel_cpu/src/emitters/snippets/cpu_runtime_configurator.hpp](src/plugins/intel_cpu/src/emitters/snippets/cpu_runtime_configurator.hpp)
- [src/plugins/intel_cpu/src/emitters/snippets/x64/cpu_generator.cpp](src/plugins/intel_cpu/src/emitters/snippets/x64/cpu_generator.cpp)
- [src/plugins/intel_gpu/docs/gpu_plugin_with_sycl.md](src/plugins/intel_gpu/docs/gpu_plugin_with_sycl.md)
- [src/plugins/intel_gpu/include/intel_gpu/graph/network.hpp](src/plugins/intel_gpu/include/intel_gpu/graph/network.hpp)
- [src/plugins/intel_gpu/include/intel_gpu/graph/tensor_conversion.hpp](src/plugins/intel_gpu/include/intel_gpu/graph/tensor_conversion.hpp)
- [src/plugins/intel_gpu/include/intel_gpu/plugin/common_utils.hpp](src/plugins/intel_gpu/include/intel_gpu/plugin/common_utils.hpp)
- [src/plugins/intel_gpu/include/intel_gpu/plugin/sync_infer_request.hpp](src/plugins/intel_gpu/include/intel_gpu/plugin/sync_infer_request.hpp)
- [src/plugins/intel_gpu/include/intel_gpu/plugin/variable_state.hpp](src/plugins/intel_gpu/include/intel_gpu/plugin/variable_state.hpp)
- [src/plugins/intel_gpu/include/intel_gpu/runtime/file_util.hpp](src/plugins/intel_gpu/include/intel_gpu/runtime/file_util.hpp)
- [src/plugins/intel_gpu/src/graph/graph_optimizer/mark_runtime_skippable_nodes.cpp](src/plugins/intel_gpu/src/graph/graph_optimizer/mark_runtime_skippable_nodes.cpp)
- [src/plugins/intel_gpu/src/graph/graph_optimizer/mark_state_init_subgraphs.cpp](src/plugins/intel_gpu/src/graph/graph_optimizer/mark_state_init_subgraphs.cpp)
- [src/plugins/intel_gpu/src/graph/impls/common/wait_for_events.cpp](src/plugins/intel_gpu/src/graph/impls/common/wait_for_events.cpp)
- [src/plugins/intel_gpu/src/graph/impls/cpu/assign.cpp](src/plugins/intel_gpu/src/graph/impls/cpu/assign.cpp)
- [src/plugins/intel_gpu/src/graph/impls/cpu/read_value.cpp](src/plugins/intel_gpu/src/graph/impls/cpu/read_value.cpp)
- [src/plugins/intel_gpu/src/graph/impls/ocl/kv_cache.cpp](src/plugins/intel_gpu/src/graph/impls/ocl/kv_cache.cpp)
- [src/plugins/intel_gpu/src/graph/impls/ocl/multi_stage_primitive.hpp](src/plugins/intel_gpu/src/graph/impls/ocl/multi_stage_primitive.hpp)
- [src/plugins/intel_gpu/src/graph/impls/ocl/primitive_base.hpp](src/plugins/intel_gpu/src/graph/impls/ocl/primitive_base.hpp)
- [src/plugins/intel_gpu/src/graph/impls/sycl/impl_example.cpp](src/plugins/intel_gpu/src/graph/impls/sycl/impl_example.cpp)
- [src/plugins/intel_gpu/src/graph/impls/sycl/primitive_sycl_base.h](src/plugins/intel_gpu/src/graph/impls/sycl/primitive_sycl_base.h)
- [src/plugins/intel_gpu/src/graph/include/kv_cache_inst.h](src/plugins/intel_gpu/src/graph/include/kv_cache_inst.h)
- [src/plugins/intel_gpu/src/graph/include/primitive_inst.h](src/plugins/intel_gpu/src/graph/include/primitive_inst.h)
- [src/plugins/intel_gpu/src/graph/include/read_value_inst.h](src/plugins/intel_gpu/src/graph/include/read_value_inst.h)
- [src/plugins/intel_gpu/src/graph/kv_cache.cpp](src/plugins/intel_gpu/src/graph/kv_cache.cpp)
- [src/plugins/intel_gpu/src/graph/network.cpp](src/plugins/intel_gpu/src/graph/network.cpp)
- [src/plugins/intel_gpu/src/graph/primitive_inst.cpp](src/plugins/intel_gpu/src/graph/primitive_inst.cpp)
- [src/plugins/intel_gpu/src/graph/read_value.cpp](src/plugins/intel_gpu/src/graph/read_value.cpp)
- [src/plugins/intel_gpu/src/graph/tensor_conversion.cpp](src/plugins/intel_gpu/src/graph/tensor_conversion.cpp)
- [src/plugins/intel_gpu/src/kernel_selector/cl_kernels/include/batch_headers/bf16_utils.cl](src/plugins/intel_gpu/src/kernel_selector/cl_kernels/include/batch_headers/bf16_utils.cl)
- [src/plugins/intel_gpu/src/kernel_selector/cl_kernels/reorder_data.cl](src/plugins/intel_gpu/src/kernel_selector/cl_kernels/reorder_data.cl)
- [src/plugins/intel_gpu/src/kernel_selector/kernel_selector_params.cpp](src/plugins/intel_gpu/src/kernel_selector/kernel_selector_params.cpp)
- [src/plugins/intel_gpu/src/kernel_selector/kernels/reorder/reorder_kernel.cpp](src/plugins/intel_gpu/src/kernel_selector/kernels/reorder/reorder_kernel.cpp)
- [src/plugins/intel_gpu/src/kernel_selector/kernels/reorder/reorder_kernel_base.cpp](src/plugins/intel_gpu/src/kernel_selector/kernels/reorder/reorder_kernel_base.cpp)
- [src/plugins/intel_gpu/src/plugin/common_utils.cpp](src/plugins/intel_gpu/src/plugin/common_utils.cpp)
- [src/plugins/intel_gpu/src/plugin/multi_tensor_variable_state.cpp](src/plugins/intel_gpu/src/plugin/multi_tensor_variable_state.cpp)
- [src/plugins/intel_gpu/src/plugin/ops/variable.cpp](src/plugins/intel_gpu/src/plugin/ops/variable.cpp)
- [src/plugins/intel_gpu/src/plugin/sync_infer_request.cpp](src/plugins/intel_gpu/src/plugin/sync_infer_request.cpp)
- [src/plugins/intel_gpu/src/plugin/transformations/op/kv_cache.cpp](src/plugins/intel_gpu/src/plugin/transformations/op/kv_cache.cpp)
- [src/plugins/intel_gpu/src/plugin/variable_state.cpp](src/plugins/intel_gpu/src/plugin/variable_state.cpp)
- [src/plugins/intel_gpu/src/runtime/file_util.cpp](src/plugins/intel_gpu/src/runtime/file_util.cpp)
- [src/plugins/intel_gpu/tests/functional/behavior/infer_request.cpp](src/plugins/intel_gpu/tests/functional/behavior/infer_request.cpp)
- [src/plugins/intel_gpu/tests/functional/shared_tests_instances/behavior/ov_infer_request/inference.cpp](src/plugins/intel_gpu/tests/functional/shared_tests_instances/behavior/ov_infer_request/inference.cpp)
- [src/plugins/intel_gpu/tests/unit/dynamic_execution/stateful_model.cpp](src/plugins/intel_gpu/tests/unit/dynamic_execution/stateful_model.cpp)
- [src/plugins/intel_gpu/tests/unit/dynamic_execution/zero_copy_output_test.cpp](src/plugins/intel_gpu/tests/unit/dynamic_execution/zero_copy_output_test.cpp)
- [src/plugins/intel_gpu/tests/unit/module_tests/convert_and_copy_test.cpp](src/plugins/intel_gpu/tests/unit/module_tests/convert_and_copy_test.cpp)
- [src/plugins/intel_gpu/tests/unit/passes/mark_state_init_subgraphs_test.cpp](src/plugins/intel_gpu/tests/unit/passes/mark_state_init_subgraphs_test.cpp)
- [src/plugins/intel_gpu/tests/unit/test_cases/reorder_gpu_test.cpp](src/plugins/intel_gpu/tests/unit/test_cases/reorder_gpu_test.cpp)
- [src/plugins/intel_gpu/tests/unit/test_cases/variable.cpp](src/plugins/intel_gpu/tests/unit/test_cases/variable.cpp)
- [src/plugins/intel_npu/src/al/include/intel_npu/config/npuw.hpp](src/plugins/intel_npu/src/al/include/intel_npu/config/npuw.hpp)
- [src/plugins/intel_npu/src/al/include/intel_npu/config/npuw_option_defs.inc](src/plugins/intel_npu/src/al/include/intel_npu/config/npuw_option_defs.inc)
- [src/plugins/intel_npu/src/al/include/intel_npu/npuw_private_properties.hpp](src/plugins/intel_npu/src/al/include/intel_npu/npuw_private_properties.hpp)
- [src/plugins/intel_npu/src/al/src/config/npuw.cpp](src/plugins/intel_npu/src/al/src/config/npuw.cpp)
- [src/plugins/intel_npu/src/plugin/npuw/base_sync_infer_request.cpp](src/plugins/intel_npu/src/plugin/npuw/base_sync_infer_request.cpp)
- [src/plugins/intel_npu/src/plugin/npuw/base_sync_infer_request.hpp](src/plugins/intel_npu/src/plugin/npuw/base_sync_infer_request.hpp)
- [src/plugins/intel_npu/src/plugin/npuw/compiled_model.cpp](src/plugins/intel_npu/src/plugin/npuw/compiled_model.cpp)
- [src/plugins/intel_npu/src/plugin/npuw/compiled_model.hpp](src/plugins/intel_npu/src/plugin/npuw/compiled_model.hpp)
- [src/plugins/intel_npu/src/plugin/npuw/just_sync_infer_request.cpp](src/plugins/intel_npu/src/plugin/npuw/just_sync_infer_request.cpp)
- [src/plugins/intel_npu/src/plugin/npuw/just_sync_infer_request.hpp](src/plugins/intel_npu/src/plugin/npuw/just_sync_infer_request.hpp)
- [src/plugins/intel_npu/src/plugin/npuw/lazy_tensor.cpp](src/plugins/intel_npu/src/plugin/npuw/lazy_tensor.cpp)
- [src/plugins/intel_npu/src/plugin/npuw/lazy_tensor.hpp](src/plugins/intel_npu/src/plugin/npuw/lazy_tensor.hpp)
- [src/plugins/intel_npu/src/plugin/npuw/llm_compiled_model.cpp](src/plugins/intel_npu/src/plugin/npuw/llm_compiled_model.cpp)
- [src/plugins/intel_npu/src/plugin/npuw/llm_compiled_model.hpp](src/plugins/intel_npu/src/plugin/npuw/llm_compiled_model.hpp)
- [src/plugins/intel_npu/src/plugin/npuw/llm_infer_request.cpp](src/plugins/intel_npu/src/plugin/npuw/llm_infer_request.cpp)
- [src/plugins/intel_npu/src/plugin/npuw/llm_infer_request.hpp](src/plugins/intel_npu/src/plugin/npuw/llm_infer_request.hpp)
- [src/plugins/intel_npu/src/plugin/npuw/llm_stored_tokens_state.hpp](src/plugins/intel_npu/src/plugin/npuw/llm_stored_tokens_state.hpp)
- [src/plugins/intel_npu/src/plugin/npuw/npuw_transformations/cut_lm_head.cpp](src/plugins/intel_npu/src/plugin/npuw/npuw_transformations/cut_lm_head.cpp)
- [src/plugins/intel_npu/src/plugin/npuw/npuw_transformations/cut_lm_head.hpp](src/plugins/intel_npu/src/plugin/npuw/npuw_transformations/cut_lm_head.hpp)
- [src/plugins/intel_npu/src/plugin/npuw/npuw_transformations/insert_vocab_sub128.cpp](src/plugins/intel_npu/src/plugin/npuw/npuw_transformations/insert_vocab_sub128.cpp)
- [src/plugins/intel_npu/src/plugin/npuw/npuw_transformations/insert_vocab_sub128.hpp](src/plugins/intel_npu/src/plugin/npuw/npuw_transformations/insert_vocab_sub128.hpp)
- [src/plugins/intel_npu/src/plugin/npuw/partitioning/partitioning.cpp](src/plugins/intel_npu/src/plugin/npuw/partitioning/partitioning.cpp)
- [src/plugins/intel_npu/src/plugin/npuw/partitioning/partitioning.hpp](src/plugins/intel_npu/src/plugin/npuw/partitioning/partitioning.hpp)
- [src/plugins/intel_npu/src/plugin/npuw/partitioning/patterns/dcoff.cpp](src/plugins/intel_npu/src/plugin/npuw/partitioning/patterns/dcoff.cpp)
- [src/plugins/intel_npu/src/plugin/npuw/partitioning/patterns/dcoff.hpp](src/plugins/intel_npu/src/plugin/npuw/partitioning/patterns/dcoff.hpp)
- [src/plugins/intel_npu/src/plugin/npuw/partitioning/patterns/opt.cpp](src/plugins/intel_npu/src/plugin/npuw/partitioning/patterns/opt.cpp)
- [src/plugins/intel_npu/src/plugin/npuw/partitioning/patterns/opt.hpp](src/plugins/intel_npu/src/plugin/npuw/partitioning/patterns/opt.hpp)
- [src/plugins/intel_npu/src/plugin/npuw/serialization.cpp](src/plugins/intel_npu/src/plugin/npuw/serialization.cpp)
- [src/plugins/intel_npu/src/plugin/npuw/serialization.hpp](src/plugins/intel_npu/src/plugin/npuw/serialization.hpp)
- [src/plugins/intel_npu/src/plugin/npuw/unfold_sync_infer_request.cpp](src/plugins/intel_npu/src/plugin/npuw/unfold_sync_infer_request.cpp)
- [src/plugins/intel_npu/src/plugin/npuw/unfold_sync_infer_request.hpp](src/plugins/intel_npu/src/plugin/npuw/unfold_sync_infer_request.hpp)
- [src/plugins/intel_npu/src/plugin/npuw/util.cpp](src/plugins/intel_npu/src/plugin/npuw/util.cpp)
- [src/plugins/intel_npu/src/plugin/npuw/util.hpp](src/plugins/intel_npu/src/plugin/npuw/util.hpp)
- [src/plugins/intel_npu/src/plugin/npuw/variable_state.hpp](src/plugins/intel_npu/src/plugin/npuw/variable_state.hpp)
- [src/plugins/intel_npu/src/plugin/npuw/weights_bank.cpp](src/plugins/intel_npu/src/plugin/npuw/weights_bank.cpp)
- [src/plugins/intel_npu/src/plugin/npuw/weights_bank.hpp](src/plugins/intel_npu/src/plugin/npuw/weights_bank.hpp)
- [src/plugins/intel_npu/src/plugin/sources.cmake](src/plugins/intel_npu/src/plugin/sources.cmake)
- [src/plugins/intel_npu/tests/unit/CMakeLists.txt](src/plugins/intel_npu/tests/unit/CMakeLists.txt)
- [src/plugins/intel_npu/tests/unit/npuw/compress_dict_matmul_f32_test.cpp](src/plugins/intel_npu/tests/unit/npuw/compress_dict_matmul_f32_test.cpp)
- [src/plugins/intel_npu/tests/unit/npuw/dq_matmul_cwi_shared_weight_test.cpp](src/plugins/intel_npu/tests/unit/npuw/dq_matmul_cwi_shared_weight_test.cpp)
- [src/plugins/intel_npu/tests/unit/npuw/gather_sub128_matcher_test.cpp](src/plugins/intel_npu/tests/unit/npuw/gather_sub128_matcher_test.cpp)
- [src/plugins/intel_npu/tests/unit/npuw/history_size_state_test.cpp](src/plugins/intel_npu/tests/unit/npuw/history_size_state_test.cpp)
- [src/plugins/intel_npu/tests/unit/npuw/host_gather_id_clamp_test.cpp](src/plugins/intel_npu/tests/unit/npuw/host_gather_id_clamp_test.cpp)
- [src/plugins/intel_npu/tests/unit/npuw/llm_infer_request_variant_switch_test.cpp](src/plugins/intel_npu/tests/unit/npuw/llm_infer_request_variant_switch_test.cpp)
- [src/plugins/intel_npu/tests/unit/npuw/make_tensor_slice_bounds_test.cpp](src/plugins/intel_npu/tests/unit/npuw/make_tensor_slice_bounds_test.cpp)
- [src/plugins/intel_npu/tests/unit/npuw/npuw_options_smoke_test.cpp](src/plugins/intel_npu/tests/unit/npuw/npuw_options_smoke_test.cpp)
- [src/plugins/intel_npu/tests/unit/npuw/partitioning_options_test.cpp](src/plugins/intel_npu/tests/unit/npuw/partitioning_options_test.cpp)
- [src/plugins/intel_npu/tests/unit/npuw/pipeline_passes/cut_lm_head_test.cpp](src/plugins/intel_npu/tests/unit/npuw/pipeline_passes/cut_lm_head_test.cpp)
- [src/plugins/intel_npu/tests/unit/npuw/preserve_const_matmul_pattern_test.cpp](src/plugins/intel_npu/tests/unit/npuw/preserve_const_matmul_pattern_test.cpp)
- [src/plugins/intel_npu/tests/unit/npuw/serialization.cpp](src/plugins/intel_npu/tests/unit/npuw/serialization.cpp)
- [src/plugins/intel_npu/tests/unit/npuw/subgraph_behavior_infer_test.cpp](src/plugins/intel_npu/tests/unit/npuw/subgraph_behavior_infer_test.cpp)
- [src/plugins/intel_npu/tests/unit/npuw/untangle_weight_converts_test.cpp](src/plugins/intel_npu/tests/unit/npuw/untangle_weight_converts_test.cpp)
- [src/tests/test_utils/common_test_utils/include/common_test_utils/file_utils.hpp](src/tests/test_utils/common_test_utils/include/common_test_utils/file_utils.hpp)
- [src/tests/test_utils/common_test_utils/include/common_test_utils/unicode_utils.hpp](src/tests/test_utils/common_test_utils/include/common_test_utils/unicode_utils.hpp)
- [src/tests/test_utils/common_test_utils/src/file_utils.cpp](src/tests/test_utils/common_test_utils/src/file_utils.cpp)
- [src/tests/test_utils/common_test_utils/src/unicode_utils.cpp](src/tests/test_utils/common_test_utils/src/unicode_utils.cpp)
- [src/tests/test_utils/common_test_utils/tests/file_util_test.cpp](src/tests/test_utils/common_test_utils/tests/file_util_test.cpp)
- [src/tests/test_utils/unit_test_utils/mocks/openvino/runtime/mock_icore.hpp](src/tests/test_utils/unit_test_utils/mocks/openvino/runtime/mock_icore.hpp)

</details>



This glossary defines codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the OpenVINO codebase. It serves as an authoritative technical reference for onboarding engineers to map natural language concepts, architecture acronyms, and subsystem names to their exact classes, file paths, and implementation details.

## Core Runtime Concepts

### ov::Model
The primary in-memory representation of a deep learning model within OpenVINO. It is a Directed Acyclic Graph (DAG) consisting of `ov::Node` objects, input parameters, and results.
*   **Implementation**: Defined in `src/core/include/openvino/core/model.hpp`.
*   **Data Flow**: Frontends convert source frameworks (PyTorch, ONNX, TF, etc.) into an `ov::Model`. The Core runtime then passes this model to device plugins for compilation.
*   **Sources**: [src/plugins/intel_cpu/src/graph.cpp:158-162](), [src/plugins/intel_gpu/src/graph/program.cpp:5-25]()

### ov::Core / CoreImpl
The main facade for the OpenVINO runtime. `ov::Core` provides the public C++ API, while `ov::CoreImpl` handles internal device plugin loading, model reading via frontends, configuration management, property flattening, and caching.
*   **Implementation**: `ov::CoreImpl` is defined in `src/inference/src/dev/core_impl.hpp` and implemented in `src/inference/src/dev/core_impl.cpp`.
*   **Key Operations**: 
    *   `read_model`: Delegates to `FrontEndManager` [src/inference/src/dev/core_impl.cpp:13-13]().
    *   `compile_model`: Handles property parsing, configuration flattening, and plugin dispatch [src/inference/src/dev/core_impl.cpp:25-25]().
*   **Sources**: [src/inference/src/dev/core_impl.cpp:5-40](), [src/inference/src/dev/core_impl.hpp]()

### Property Flattening
The process of extracting and merging device-specific properties from a general `ov::AnyMap` (such as nested `ov::device::properties`). For example, converting `ov::device::properties("GPU", ov::cache_path("/tmp"))` into direct configuration properties when compiling for a target device.
*   **Implementation**: `flatten_sub_properties` in `src/inference/src/dev/core_impl.cpp`.
*   **Sources**: [src/inference/src/dev/core_impl.cpp:95-141]()

Sources: [src/inference/src/dev/core_impl.cpp:5-141](), [src/plugins/intel_cpu/src/graph.cpp:158-162]()

## Subsystem and Framework Jargon

### FrontEnd & FrontEndManager
The subsystem responsible for reading models from various third-party formats (ONNX, TensorFlow, PyTorch, PaddlePaddle, GGUF) and converting them into OpenVINO's native `ov::Model`. `FrontEndManager` dynamically discovers and loads available frontends.
*   **Implementation**: Defined under `src/frontends/`.
*   **Sources**: [src/inference/src/dev/core_impl.cpp:13-13](), [src/frontends/pytorch/src/frontend.cpp]()

### Opset
OpenVINO's versioned set of neural network operations (ranging from `opset1` through `opset16`). Each operation defines its own schema, validation, and evaluation logic.
*   **Implementation**: Located in `src/core/include/openvino/opsets/` and individual opset headers.
*   **Sources**: [src/frontends/pytorch/src/op_table.cpp:5-12]()

### LPT (Low Precision Transformations)
A framework of graph transformation passes that optimize models for low-precision execution (INT8 and FP8 quantization), handling `FakeQuantize` decomposition, zero-point alignment, and precision conversions.
*   **Implementation**: Managed via transformation pipelines in CPU and GPU plugins.
*   **Sources**: [src/plugins/intel_cpu/src/transformations/transformation_pipeline.cpp:18-22]()

### MOC (Model Optimizer Common)
A collection of common graph transformations and optimization passes shared across frontends and model converters (like `ovc`) before handing off the model to hardware plugins.
*   **Sources**: [src/plugins/intel_cpu/src/transformations/transformation_pipeline.cpp:61-61]()

### Snippets
A subgraph JIT tokenization and code generation framework inside OpenVINO CPU backend that collapses small element-wise or reduction subgraphs into custom low-level JIT kernels (supporting x64, AArch64, and RISC-V), reducing memory roundtrips and loop overhead.
*   **Implementation**: Managed via `ov::snippets`, `CPUTargetMachine`, and `CPUGenerator`.
*   **Sources**: [src/plugins/intel_cpu/src/transformations/transformation_pipeline.cpp:9-12]()

### cldnn (Client-Driver Neural Network)
The internal framework name for the Intel GPU plugin. It manages its own program compilation pipeline, memory pools, graph optimization passes, and kernel dispatch.
*   **Implementation**: Located in `src/plugins/intel_gpu/src/`.
*   **Sources**: [src/plugins/intel_gpu/src/graph/primitive_inst.cpp:71-75]()

### primitive_inst
The runtime instance of a GPU primitive in `cldnn`. Unlike `program_node` (which exists during graph compilation and optimization), `primitive_inst` maintains runtime state, tensor allocations, and shape inference during execution.
*   **Implementation**: Defined in `src/plugins/intel_gpu/src/graph/include/primitive_inst.h` and implemented in `src/plugins/intel_gpu/src/graph/primitive_inst.cpp`.
*   **Sources**: [src/plugins/intel_gpu/src/graph/primitive_inst.cpp:1-45](), [src/plugins/intel_gpu/src/graph/include/primitive_inst.h]()

### kernel_selector
The GPU plugin subsystem responsible for selecting and generating optimized OpenCL or CM (C for Metal) GPU kernels based on hardware capabilities, input layouts, and primitive parameters.
*   **Sources**: [src/plugins/intel_gpu/src/graph/primitive_inst.cpp:192-197]()

### oneDNN & ACL
*   **oneDNN (oneAPI Deep Neural Network Library)**: An open-source cross-platform library of primitive building blocks for deep learning used heavily by the Intel CPU and GPU plugins.
*   **ACL (Arm Compute Library)**: A collection of accelerated functions optimized for Arm architectures, integrated into the CPU plugin for non-x86 acceleration.
*   **Sources**: [src/plugins/intel_cpu/src/graph.cpp:7-26](), [src/plugins/intel_cpu/src/graph.cpp:95-100]()

### KleidiAI
A collection of highly optimized kernels for AI workloads, often used as a backend for specific operations within OpenVINO plugins.
*   **Sources**: [src/plugins/intel_cpu/src/graph.cpp:95-100]()

### NPUW (NPU Wrapper / Workload Partitioning)
An execution path and sub-plugin framework within the Intel NPU plugin designed for hybrid/heterogeneous model partitioning, LLM optimizations, and memory management.
*   **Key Components**: `CompiledModel` [src/plugins/intel_npu/src/plugin/npuw/compiled_model.cpp:4-35](), `LLMCompiledModel` [src/plugins/intel_npu/src/plugin/npuw/llm_compiled_model.cpp:4-25](), and partitioning patterns [src/plugins/intel_npu/src/plugin/npuw/partitioning/partitioning.cpp:1-55]().
*   **Sources**: [src/plugins/intel_npu/src/plugin/npuw/compiled_model.cpp:35-45](), [src/plugins/intel_npu/src/plugin/npuw/llm_compiled_model.cpp:4-25]()

### DCOFF (Dynamic Constant Offloading / Decompression Offload)
An NPUW partitioning pattern and optimization technique where weight decompression or constant folding operations are offloaded or fused to handle memory constraints during LLM inference. It is implemented as a pattern within the NPUW partitioning framework.
*   **Sources**: [src/plugins/intel_npu/src/plugin/npuw/partitioning/patterns/dcoff.cpp]()

### LazyTensor
A utility class in NPUW that defers tensor allocation and data loading/decompression until execution time, enabling weightless model loading and memory savings.
*   **Implementation**: `ov::npuw::LazyTensor` defined in `src/plugins/intel_npu/src/plugin/npuw/lazy_tensor.cpp` and `src/plugins/intel_npu/src/plugin/npuw/lazy_tensor.hpp`.
*   **Sources**: [src/plugins/intel_npu/tests/unit/CMakeLists.txt:81-81](), [src/plugins/intel_npu/src/plugin/npuw/lazy_tensor.cpp](), [src/plugins/intel_npu/src/plugin/npuw/lazy_tensor.hpp]()

### ORC (OpenVINO Runtime Container)
A serialization format used by the NPUW plugin to store compiled models, including partitioned submodels and associated metadata. It allows for efficient loading and sharing of compiled artifacts.
*   **Implementation**: The schema is defined in `src/plugins/intel_npu/src/plugin/npuw/orc/schema_npuw.hpp`. Serialization and deserialization logic is in `src/plugins/intel_npu/src/plugin/npuw/serialization.cpp` and `src/plugins/intel_npu/src/plugin/npuw/orc.cpp`.
*   **Sources**: [src/plugins/intel_npu/src/plugin/npuw/compiled_model.hpp:22-22](), [src/plugins/intel_npu/src/plugin/npuw/compiled_model.cpp:28-28](), [src/plugins/intel_npu/src/plugin/npuw/orc.cpp]()

### Level Zero & USM
*   **Level Zero**: A low-level, direct-to-metal driver interface used by Intel GPU and NPU plugins for device control, command queue management, and memory allocation.
*   **USM (Unified Shared Memory)**: A pointer-based memory management model where allocations can be accessed transparently by both host CPU and device accelerators.
*   **Sources**: [src/plugins/intel_gpu/src/graph/primitive_inst.cpp:138-142](), [src/plugins/intel_npu/tests/unit/CMakeLists.txt:41-42]()

### SDPA, PagedAttention, and KV-Cache
*   **SDPA (Scaled Dot Product Attention)**: A high-level attention operation fused into specialized hardware kernels across CPU, GPU, and NPU plugins.
*   **KV-Cache (Key-Value Cache)**: Memory buffering mechanism for autoregressive transformer models to store past key and value activations.
*   **PagedAttention**: An advanced memory management technique for KV-caches (akin to virtual memory paging) to eliminate fragmentation during LLM generation.
*   **Implementation**: `paged_attention_inst.h` and `paged_attention_inst.cpp` for GPU [src/plugins/intel_gpu/src/graph/primitive_inst.cpp:48-48](). NPUW has `LLMBlockKVCacheStrategy` and `LLMContinuousKVCacheStrategy` [src/plugins/intel_npu/src/plugin/npuw/llm_infer_request.cpp:13-14]().
*   **Sources**: [src/plugins/intel_gpu/src/graph/primitive_inst.cpp:43-48](), [src/plugins/intel_npu/src/plugin/npuw/compiled_model.cpp:13-28](), [src/plugins/intel_npu/src/plugin/npuw/llm_infer_request.cpp:13-14]()

### MoE / SwiGLU
*   **MoE (Mixture of Experts)**: A sparse transformer layer architecture where tokens are routed to specific expert networks. OpenVINO includes specialized graph transformations and execution primitives (e.g. in GPU kernel selectors and NPUW `moe/` executors).
*   **SwiGLU**: A gated activation function commonly used in modern LLMs (like LLaMA), often fused into specialized compute kernels.
*   **Sources**: [src/plugins/intel_gpu/src/graph/primitive_inst.cpp:65-65](), [src/plugins/intel_npu/src/plugin/npuw/compiled_model.cpp:20-20]()

### GQA (Group Query Attention)
An attention variant where multiple query heads share a smaller number of key/value heads, optimizing memory bandwidth during LLM decoding. Implemented via specialized classes such as `GQACompiledModel`.
*   **Sources**: [src/plugins/intel_npu/src/plugin/npuw/compiled_model.cpp:16-16]()

### Selective SSM (State Space Model)
A core mechanism of Mamba-style architectures that dynamically selects and updates states based on input tokens, handled via specialized GPU/CPU kernels (e.g., `selective_ssm`).
*   **Sources**: [src/plugins/intel_gpu/src/graph/primitive_inst.cpp:1-67]()

### Smart CI & Conditional Compilation
*   **Smart CI**: An automated test selection mechanism (`affected_components`) that runs only tests impacted by modified files in a pull request.
*   **Conditional Compilation**: A build-time feature that strips unused operations, frontends, and plugins to minimize OpenVINO binary size. This is often controlled by CMake flags like `ENABLE_INTEL_CPU`, `ENABLE_INTEL_GPU`, etc.
*   **Sources**: [src/inference/src/dev/core_impl.cpp:5-40]()

### ovc and pyopenvino
*   **ovc (OpenVINO Converter)**: The standard command-line utility and Python API (`ov::tools::ovc`) for converting models from source frameworks into OpenVINO IR.
*   **pyopenvino**: The Python C extension module providing pybind11-based bindings for `ov::Core`, `ov::Model`, `ov::Tensor`, and execution classes.
*   **Sources**: [src/inference/src/dev/core_impl.cpp:13-25]()

### TorchDecoder & GGUF
*   **TorchDecoder**: The decoding abstraction used by the PyTorch frontend to parse TorchScript or PyTorch FX graphs into OpenVINO nodes (`TorchScriptPythonDecoder`, `TorchFXPythonDecoder`).
*   **GGUF**: A file format for storing large language models, often used for quantized models. OpenVINO includes a frontend to parse GGUF files.
*   **Sources**: [src/frontends/pytorch/src/frontend.cpp]()

### Blob/Weightless Caching
A serialization mechanism that stores model topology and metadata separately from weights (`ov::enable_weightless`, `ov::WeightlessCacheAttribute`), speeding up model compilation and reducing disk footprint. This is particularly relevant for large models where weights constitute the majority of the model size.
*   **Implementation**: The `ov::WeightlessCacheAttribute` is used to mark constants that can be externalized. The NPUW plugin's `CompiledModel` uses this for `should_use_weightless_flow` [src/plugins/intel_npu/src/plugin/npuw/compiled_model.cpp:97-118]().
*   **Sources**: [src/plugins/intel_npu/src/plugin/npuw/compiled_model.cpp:42-44](), [src/plugins/intel_npu/src/plugin/npuw/compiled_model.cpp:97-118]()

Sources: [src/frontends/pytorch/src/frontend.cpp](), [src/inference/src/dev/core_impl.cpp:13-25](), [src/plugins/intel_gpu/src/graph/primitive_inst.cpp:43-75](), [src/plugins/intel_npu/src/plugin/npuw/compiled_model.cpp:4-118]()

## Code Entity Mapping Diagrams

### Inference Lifecycle: API to Plugin Implementation
This diagram bridges natural language inference concepts to the exact C++ classes and methods across OpenVINO subsystems.

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        A["User calls compile_model"]
        B["Plugin registers device graph"]
        C["Plugin optimizes Graph and Kernels"]
        D["Runtime executes Inference Request"]
    end

    subgraph CodeEntitySpace
        A --> AA["ov::Core::compile_model"]
        AA --> AB["ov::CoreImpl::flatten_sub_properties"]
        
        B --> BA["ov::intel_cpu::Graph::Init"]
        B --> BB["cldnn::program::build_program"]
        
        C --> CA["ov::intel_cpu::GraphOptimizer"]
        C --> CB["cldnn::program_node & cldnn::layout_optimizer"]
        
        D --> DA["ov::intel_cpu::InferRequest::infer"]
        D --> DB["cldnn::network::execute"]
    end
    
    style A stroke-dasharray: 5 5
    style B stroke-dasharray: 5 5
    style C stroke-dasharray: 5 5
    style D stroke-dasharray: 5 5
```
Sources: [src/inference/src/dev/core_impl.cpp:95-141](), [src/plugins/intel_cpu/src/graph.cpp:111-147](), [src/plugins/intel_gpu/src/graph/network.hpp](), [src/plugins/intel_gpu/src/graph/network.cpp:5-25]()

### NPUW Partitioning and Execution Flow
Mapping heterogeneous workload partitioning and weights management to their internal implementations.

```mermaid
graph LR
    subgraph NaturalLanguageSpace
        P1["Partition Model across Devices"]
        P2["Manage Weights via Lazy Loading"]
        P3["Execute Synchronous Request"]
    end

    subgraph CodeEntitySpace
        P1 --> E1["ov::npuw::v1::subgraphs::PatternRegistry"]
        E1 --> E2["ov::npuw::LLMCompiledModel"]
        
        P2 --> E3["ov::npuw::weights::Bank"]
        E3 --> E4["ov::npuw::LazyTensor"]
        
        P3 --> E5["ov::npuw::JustSyncInferRequest"]
        E5 --> E6["ov::npuw::LLMInferRequest"]
    end
```
Sources: [src/plugins/intel_npu/src/plugin/npuw/compiled_model.cpp:4-35](), [src/plugins/intel_npu/src/plugin/npuw/llm_compiled_model.cpp:4-25](), [src/plugins/intel_npu/src/plugin/npuw/weights_bank.cpp](), [src/plugins/intel_npu/src/plugin/npuw/lazy_tensor.cpp](), [src/plugins/intel_npu/src/plugin/npuw/just_sync_infer_request.cpp](), [src/plugins/intel_npu/src/plugin/npuw/llm_infer_request.cpp]()

---

## Common Abbreviations Reference

| Abbreviation | Full Term | Context / Code Pointer |
| :--- | :--- | :--- |
| **IR** | Intermediate Representation | OpenVINO's native model format (`.xml` and `.bin`). |
| **SDPA** | Scaled Dot Product Attention | Transformer attention optimization [src/plugins/intel_npu/src/plugin/npuw/compiled_model.cpp:49-51](). |
| **GQA** | Group Query Attention | LLM attention structure; see `gqa_compiled_model.hpp` [src/plugins/intel_npu/src/plugin/npuw/compiled_model.cpp:15-15](). |
| **KV Cache** | Key-Value Cache | Autoregressive inference optimization [src/plugins/intel_gpu/src/graph/primitive_inst.cpp:43-43](). |
| **LPT** | Low Precision Transformations | INT8/FP8 quantization framework. |
| **MOC** | Model Optimizer Common | Shared frontend transformation passes. |
| **NPUW** | NPU Wrapper / Workload | Heterogeneous execution and LLM backend for NPU [src/plugins/intel_npu/src/plugin/npuw/compiled_model.cpp:4-35](). |
| **JIT** | Just-In-Time | Dynamic kernel compilation, e.g., via `CPUGenerator`. |
| **USM** | Unified Shared Memory | Zero-copy host/device memory sharing via Level Zero. |
| **DCOFF** | Dynamic Constant Offloading | NPUW weight folding and partitioning pattern [src/plugins/intel_npu/src/plugin/npuw/partitioning/patterns/dcoff.cpp](). |

Sources: [src/plugins/intel_npu/src/plugin/npuw/compiled_model.cpp:4-51](), [src/plugins/intel_gpu/src/graph/primitive_inst.cpp:43-48](), [src/plugins/intel_npu/src/plugin/npuw/partitioning/patterns/dcoff.cpp]()