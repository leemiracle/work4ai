<!-- source: DeepWiki mcp.deepwiki.com · repo openxla/xla · page 10 Glossary · fetched 2026-11-17 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_toc.yaml](docs/_toc.yaml)
- [docs/developer_environment.md](docs/developer_environment.md)
- [docs/error_codes.md](docs/error_codes.md)
- [docs/errors/error_0100.md](docs/errors/error_0100.md)
- [docs/errors/error_0101.md](docs/errors/error_0101.md)
- [docs/errors/error_0102.md](docs/errors/error_0102.md)
- [docs/errors/error_0200.md](docs/errors/error_0200.md)
- [docs/errors/error_1000.md](docs/errors/error_1000.md)
- [docs/errors/error_1001.md](docs/errors/error_1001.md)
- [docs/errors/error_1200.md](docs/errors/error_1200.md)
- [docs/errors/error_2001.md](docs/errors/error_2001.md)
- [docs/errors/error_2002.md](docs/errors/error_2002.md)
- [docs/errors/error_2003.md](docs/errors/error_2003.md)
- [docs/errors/error_3000.md](docs/errors/error_3000.md)
- [docs/errors/error_3001.md](docs/errors/error_3001.md)
- [docs/flags_guidance.md](docs/flags_guidance.md)
- [docs/images/oom_debugging_example_memory_viewer.png](docs/images/oom_debugging_example_memory_viewer.png)
- [docs/lhs_cost_model.md](docs/lhs_cost_model.md)
- [docs/oom_debugging.md](docs/oom_debugging.md)
- [xla/BUILD](xla/BUILD)
- [xla/backends/gpu/BUILD](xla/backends/gpu/BUILD)
- [xla/backends/gpu/codegen/BUILD](xla/backends/gpu/codegen/BUILD)
- [xla/backends/gpu/codegen/cudnn_test.cc](xla/backends/gpu/codegen/cudnn_test.cc)
- [xla/backends/gpu/codegen/custom.cc](xla/backends/gpu/codegen/custom.cc)
- [xla/backends/gpu/codegen/dynamic_slice_fusion_test.cc](xla/backends/gpu/codegen/dynamic_slice_fusion_test.cc)
- [xla/backends/gpu/codegen/fusion_emitter.cc](xla/backends/gpu/codegen/fusion_emitter.cc)
- [xla/backends/gpu/codegen/fusion_emitter.h](xla/backends/gpu/codegen/fusion_emitter.h)
- [xla/backends/gpu/codegen/triton/BUILD](xla/backends/gpu/codegen/triton/BUILD)
- [xla/backends/gpu/codegen/triton/collective_emitter.cc](xla/backends/gpu/codegen/triton/collective_emitter.cc)
- [xla/backends/gpu/codegen/triton/collective_emitter.h](xla/backends/gpu/codegen/triton/collective_emitter.h)
- [xla/backends/gpu/codegen/triton/collective_emitter_test.cc](xla/backends/gpu/codegen/triton/collective_emitter_test.cc)
- [xla/backends/gpu/codegen/triton/fusion.cc](xla/backends/gpu/codegen/triton/fusion.cc)
- [xla/backends/gpu/codegen/triton/fusion.h](xla/backends/gpu/codegen/triton/fusion.h)
- [xla/backends/gpu/codegen/triton/fusion_test.cc](xla/backends/gpu/codegen/triton/fusion_test.cc)
- [xla/backends/gpu/codegen/triton/support.cc](xla/backends/gpu/codegen/triton/support.cc)
- [xla/backends/gpu/codegen/triton/support_legacy.cc](xla/backends/gpu/codegen/triton/support_legacy.cc)
- [xla/backends/gpu/codegen/triton/support_legacy_test.cc](xla/backends/gpu/codegen/triton/support_legacy_test.cc)
- [xla/backends/gpu/codegen/triton/support_test.cc](xla/backends/gpu/codegen/triton/support_test.cc)
- [xla/backends/gpu/codegen/triton/test_utils.cc](xla/backends/gpu/codegen/triton/test_utils.cc)
- [xla/backends/gpu/codegen/triton/test_utils.h](xla/backends/gpu/codegen/triton/test_utils.h)
- [xla/backends/gpu/codegen/triton/triton_gemm_fusion_test.cc](xla/backends/gpu/codegen/triton/triton_gemm_fusion_test.cc)
- [xla/backends/gpu/codegen/triton/xtile_compiler.cc](xla/backends/gpu/codegen/triton/xtile_compiler.cc)
- [xla/backends/gpu/codegen/triton/xtile_compiler.h](xla/backends/gpu/codegen/triton/xtile_compiler.h)
- [xla/backends/gpu/ffi.h](xla/backends/gpu/ffi.h)
- [xla/backends/gpu/runtime/BUILD](xla/backends/gpu/runtime/BUILD)
- [xla/backends/gpu/runtime/custom_call_thunk.cc](xla/backends/gpu/runtime/custom_call_thunk.cc)
- [xla/backends/gpu/runtime/custom_call_thunk.h](xla/backends/gpu/runtime/custom_call_thunk.h)
- [xla/backends/gpu/runtime/custom_call_thunk_test.cc](xla/backends/gpu/runtime/custom_call_thunk_test.cc)
- [xla/backends/gpu/runtime/thunk.cc](xla/backends/gpu/runtime/thunk.cc)
- [xla/backends/gpu/runtime/thunk.h](xla/backends/gpu/runtime/thunk.h)
- [xla/backends/gpu/runtime/thunk.proto](xla/backends/gpu/runtime/thunk.proto)
- [xla/backends/gpu/runtime/thunk_kind.proto](xla/backends/gpu/runtime/thunk_kind.proto)
- [xla/backends/gpu/runtime/thunk_proto_deserialization.cc](xla/backends/gpu/runtime/thunk_proto_deserialization.cc)
- [xla/backends/gpu/runtime/thunk_proto_deserialization.h](xla/backends/gpu/runtime/thunk_proto_deserialization.h)
- [xla/backends/gpu/runtime/thunk_proto_deserialization_test.cc](xla/backends/gpu/runtime/thunk_proto_deserialization_test.cc)
- [xla/debug_options_flags.cc](xla/debug_options_flags.cc)
- [xla/debug_options_flags.h](xla/debug_options_flags.h)
- [xla/debug_options_flags_test.cc](xla/debug_options_flags_test.cc)
- [xla/debug_options_parsers.cc](xla/debug_options_parsers.cc)
- [xla/debug_options_parsers.h](xla/debug_options_parsers.h)
- [xla/debug_options_parsers_test.cc](xla/debug_options_parsers_test.cc)
- [xla/ffi/BUILD](xla/ffi/BUILD)
- [xla/ffi/api/api.h](xla/ffi/api/api.h)
- [xla/ffi/api/c_api.h](xla/ffi/api/c_api.h)
- [xla/ffi/api/c_api_internal.h](xla/ffi/api/c_api_internal.h)
- [xla/ffi/api/ffi.h](xla/ffi/api/ffi.h)
- [xla/ffi/api/ffi_test.cc](xla/ffi/api/ffi_test.cc)
- [xla/ffi/execution_state.cc](xla/ffi/execution_state.cc)
- [xla/ffi/execution_state.h](xla/ffi/execution_state.h)
- [xla/ffi/execution_state_test.cc](xla/ffi/execution_state_test.cc)
- [xla/ffi/ffi.h](xla/ffi/ffi.h)
- [xla/ffi/ffi_api.cc](xla/ffi/ffi_api.cc)
- [xla/ffi/ffi_api.h](xla/ffi/ffi_api.h)
- [xla/ffi/ffi_internal_api.cc](xla/ffi/ffi_internal_api.cc)
- [xla/ffi/ffi_registry.cc](xla/ffi/ffi_registry.cc)
- [xla/ffi/ffi_registry.h](xla/ffi/ffi_registry.h)
- [xla/ffi/ffi_structs.h](xla/ffi/ffi_structs.h)
- [xla/ffi/ffi_test.cc](xla/ffi/ffi_test.cc)
- [xla/ffi/type_registry.cc](xla/ffi/type_registry.cc)
- [xla/ffi/type_registry.h](xla/ffi/type_registry.h)
- [xla/ffi/type_registry_test.cc](xla/ffi/type_registry_test.cc)
- [xla/hlo/ir/BUILD](xla/hlo/ir/BUILD)
- [xla/hlo/ir/hlo_computation.cc](xla/hlo/ir/hlo_computation.cc)
- [xla/hlo/ir/hlo_computation.h](xla/hlo/ir/hlo_computation.h)
- [xla/hlo/ir/hlo_instruction.cc](xla/hlo/ir/hlo_instruction.cc)
- [xla/hlo/ir/hlo_instruction.h](xla/hlo/ir/hlo_instruction.h)
- [xla/hlo/ir/hlo_instruction_test.cc](xla/hlo/ir/hlo_instruction_test.cc)
- [xla/hlo/ir/hlo_instructions.cc](xla/hlo/ir/hlo_instructions.cc)
- [xla/hlo/ir/hlo_instructions.h](xla/hlo/ir/hlo_instructions.h)
- [xla/hlo/ir/hlo_module.cc](xla/hlo/ir/hlo_module.cc)
- [xla/hlo/ir/hlo_module.h](xla/hlo/ir/hlo_module.h)
- [xla/hlo/ir/hlo_module_metadata.h](xla/hlo/ir/hlo_module_metadata.h)
- [xla/hlo/ir/hlo_module_test.cc](xla/hlo/ir/hlo_module_test.cc)
- [xla/hlo/ir/hlo_schedule.cc](xla/hlo/ir/hlo_schedule.cc)
- [xla/hlo/ir/hlo_schedule.h](xla/hlo/ir/hlo_schedule.h)
- [xla/hlo/ir/hlo_sharding.cc](xla/hlo/ir/hlo_sharding.cc)
- [xla/hlo/ir/hlo_sharding.h](xla/hlo/ir/hlo_sharding.h)
- [xla/hlo/ir/mesh_and_axis.cc](xla/hlo/ir/mesh_and_axis.cc)
- [xla/hlo/ir/mesh_and_axis.h](xla/hlo/ir/mesh_and_axis.h)
- [xla/hlo/ir/mesh_and_axis_test.cc](xla/hlo/ir/mesh_and_axis_test.cc)
- [xla/hlo/ir/named_sharding.cc](xla/hlo/ir/named_sharding.cc)
- [xla/hlo/ir/named_sharding.h](xla/hlo/ir/named_sharding.h)
- [xla/hlo/ir/named_sharding_test.cc](xla/hlo/ir/named_sharding_test.cc)
- [xla/hlo/ir/replica_group.cc](xla/hlo/ir/replica_group.cc)
- [xla/hlo/ir/replica_group.h](xla/hlo/ir/replica_group.h)
- [xla/hlo/ir/replica_group_test.cc](xla/hlo/ir/replica_group_test.cc)
- [xla/hlo/ir/stack_frames.cc](xla/hlo/ir/stack_frames.cc)
- [xla/hlo/ir/stack_frames.h](xla/hlo/ir/stack_frames.h)
- [xla/hlo/ir/stack_frames_test.cc](xla/hlo/ir/stack_frames_test.cc)
- [xla/hlo/parser/hlo_parser.cc](xla/hlo/parser/hlo_parser.cc)
- [xla/hlo/parser/hlo_parser_test.cc](xla/hlo/parser/hlo_parser_test.cc)
- [xla/hlo/transforms/simplifiers/flatten_call_graph.cc](xla/hlo/transforms/simplifiers/flatten_call_graph.cc)
- [xla/hlo/transforms/simplifiers/flatten_call_graph.h](xla/hlo/transforms/simplifiers/flatten_call_graph.h)
- [xla/hlo/transforms/simplifiers/flatten_call_graph_test.cc](xla/hlo/transforms/simplifiers/flatten_call_graph_test.cc)
- [xla/hlo/utils/hlo_sharding_util.cc](xla/hlo/utils/hlo_sharding_util.cc)
- [xla/hlo/utils/hlo_sharding_util.h](xla/hlo/utils/hlo_sharding_util.h)
- [xla/hlo/utils/hlo_sharding_util_test.cc](xla/hlo/utils/hlo_sharding_util_test.cc)
- [xla/pjrt/BUILD](xla/pjrt/BUILD)
- [xla/pjrt/abstract_tracked_device_buffer.cc](xla/pjrt/abstract_tracked_device_buffer.cc)
- [xla/pjrt/abstract_tracked_device_buffer.h](xla/pjrt/abstract_tracked_device_buffer.h)
- [xla/pjrt/common_pjrt_client.cc](xla/pjrt/common_pjrt_client.cc)
- [xla/pjrt/common_pjrt_client.h](xla/pjrt/common_pjrt_client.h)
- [xla/pjrt/cpu/BUILD](xla/pjrt/cpu/BUILD)
- [xla/pjrt/cpu/cpu_client.cc](xla/pjrt/cpu/cpu_client.cc)
- [xla/pjrt/cpu/cpu_client.h](xla/pjrt/cpu/cpu_client.h)
- [xla/pjrt/cpu/cpu_client_test.cc](xla/pjrt/cpu/cpu_client_test.cc)
- [xla/pjrt/cpu/raw_buffer.cc](xla/pjrt/cpu/raw_buffer.cc)
- [xla/pjrt/cpu/raw_buffer.h](xla/pjrt/cpu/raw_buffer.h)
- [xla/pjrt/cpu/tracked_cpu_device_buffer.cc](xla/pjrt/cpu/tracked_cpu_device_buffer.cc)
- [xla/pjrt/cpu/tracked_cpu_device_buffer.h](xla/pjrt/cpu/tracked_cpu_device_buffer.h)
- [xla/pjrt/gpu/BUILD](xla/pjrt/gpu/BUILD)
- [xla/pjrt/gpu/se_gpu_pjrt_client.cc](xla/pjrt/gpu/se_gpu_pjrt_client.cc)
- [xla/pjrt/gpu/se_gpu_pjrt_client.h](xla/pjrt/gpu/se_gpu_pjrt_client.h)
- [xla/pjrt/gpu/se_gpu_pjrt_client_test.cc](xla/pjrt/gpu/se_gpu_pjrt_client_test.cc)
- [xla/pjrt/host_callback.cc](xla/pjrt/host_callback.cc)
- [xla/pjrt/host_callback.h](xla/pjrt/host_callback.h)
- [xla/pjrt/host_callback_test.cc](xla/pjrt/host_callback_test.cc)
- [xla/pjrt/infer_dispatch_info.cc](xla/pjrt/infer_dispatch_info.cc)
- [xla/pjrt/infer_dispatch_info.h](xla/pjrt/infer_dispatch_info.h)
- [xla/pjrt/pjrt_client.cc](xla/pjrt/pjrt_client.cc)
- [xla/pjrt/pjrt_client_test.cc](xla/pjrt/pjrt_client_test.cc)
- [xla/pjrt/pjrt_stream_executor_client.cc](xla/pjrt/pjrt_stream_executor_client.cc)
- [xla/pjrt/pjrt_stream_executor_client.h](xla/pjrt/pjrt_stream_executor_client.h)
- [xla/pjrt/plugin/xla_cpu/cpu_client_options.h](xla/pjrt/plugin/xla_cpu/cpu_client_options.h)
- [xla/pjrt/plugin/xla_cpu/cpu_memory.h](xla/pjrt/plugin/xla_cpu/cpu_memory.h)
- [xla/pjrt/raw_buffer.cc](xla/pjrt/raw_buffer.cc)
- [xla/pjrt/raw_buffer.h](xla/pjrt/raw_buffer.h)
- [xla/pjrt/se_raw_buffer.cc](xla/pjrt/se_raw_buffer.cc)
- [xla/pjrt/se_raw_buffer.h](xla/pjrt/se_raw_buffer.h)
- [xla/pjrt/tracked_device_buffer.cc](xla/pjrt/tracked_device_buffer.cc)
- [xla/pjrt/tracked_device_buffer.h](xla/pjrt/tracked_device_buffer.h)
- [xla/python/custom_call_batch_partitioner.cc](xla/python/custom_call_batch_partitioner.cc)
- [xla/python/ifrt/BUILD](xla/python/ifrt/BUILD)
- [xla/python/ifrt/attribute_map.cc](xla/python/ifrt/attribute_map.cc)
- [xla/python/ifrt/attribute_map.h](xla/python/ifrt/attribute_map.h)
- [xla/python/ifrt/attribute_map_test.cc](xla/python/ifrt/attribute_map_test.cc)
- [xla/python/ifrt/memory.cc](xla/python/ifrt/memory.cc)
- [xla/python/ifrt/memory.h](xla/python/ifrt/memory.h)
- [xla/python/ifrt/serdes.cc](xla/python/ifrt/serdes.cc)
- [xla/python/ifrt/test_util.cc](xla/python/ifrt/test_util.cc)
- [xla/python/ifrt/test_util.h](xla/python/ifrt/test_util.h)
- [xla/python/ifrt/user_context.cc](xla/python/ifrt/user_context.cc)
- [xla/python/ifrt/user_context.h](xla/python/ifrt/user_context.h)
- [xla/python/ifrt/user_context_registry.cc](xla/python/ifrt/user_context_registry.cc)
- [xla/python/ifrt/user_context_registry.h](xla/python/ifrt/user_context_registry.h)
- [xla/python/ifrt/user_context_registry_test.cc](xla/python/ifrt/user_context_registry_test.cc)
- [xla/python/ifrt/user_context_status_util.cc](xla/python/ifrt/user_context_status_util.cc)
- [xla/python/ifrt/user_context_status_util.h](xla/python/ifrt/user_context_status_util.h)
- [xla/python/ifrt/user_context_status_util_test.cc](xla/python/ifrt/user_context_status_util_test.cc)
- [xla/python/ifrt/user_context_test.cc](xla/python/ifrt/user_context_test.cc)
- [xla/python/ifrt/user_context_test_util.h](xla/python/ifrt/user_context_test_util.h)
- [xla/python/ifrt_proxy/contrib/pathways/BUILD](xla/python/ifrt_proxy/contrib/pathways/BUILD)
- [xla/python/ifrt_proxy/contrib/pathways/status_annotator.proto](xla/python/ifrt_proxy/contrib/pathways/status_annotator.proto)
- [xla/python/ifrt_proxy/contrib/pathways/status_annotator_util.cc](xla/python/ifrt_proxy/contrib/pathways/status_annotator_util.cc)
- [xla/python/ifrt_proxy/contrib/pathways/status_annotator_util.h](xla/python/ifrt_proxy/contrib/pathways/status_annotator_util.h)
- [xla/python/ifrt_proxy/contrib/pathways/status_annotator_util_test.cc](xla/python/ifrt_proxy/contrib/pathways/status_annotator_util_test.cc)
- [xla/python/pjrt_ifrt/pjrt_attribute_map_util.cc](xla/python/pjrt_ifrt/pjrt_attribute_map_util.cc)
- [xla/python/pjrt_ifrt/pjrt_attribute_map_util_test.cc](xla/python/pjrt_ifrt/pjrt_attribute_map_util_test.cc)
- [xla/python/pjrt_ifrt/pjrt_memory.cc](xla/python/pjrt_ifrt/pjrt_memory.cc)
- [xla/service/executable.h](xla/service/executable.h)
- [xla/service/gpu/BUILD](xla/service/gpu/BUILD)
- [xla/service/gpu/amdgpu_compiler.cc](xla/service/gpu/amdgpu_compiler.cc)
- [xla/service/gpu/amdgpu_compiler.h](xla/service/gpu/amdgpu_compiler.h)
- [xla/service/gpu/custom_call_test.cc](xla/service/gpu/custom_call_test.cc)
- [xla/service/gpu/determinism_test.cc](xla/service/gpu/determinism_test.cc)
- [xla/service/gpu/dot_algorithm_support_test.cc](xla/service/gpu/dot_algorithm_support_test.cc)
- [xla/service/gpu/gpu_compiler.cc](xla/service/gpu/gpu_compiler.cc)
- [xla/service/gpu/gpu_compiler.h](xla/service/gpu/gpu_compiler.h)
- [xla/service/gpu/gpu_compiler_test.cc](xla/service/gpu/gpu_compiler_test.cc)
- [xla/service/gpu/gpu_executable.cc](xla/service/gpu/gpu_executable.cc)
- [xla/service/gpu/gpu_executable.h](xla/service/gpu/gpu_executable.h)
- [xla/service/gpu/gpu_executable.proto](xla/service/gpu/gpu_executable.proto)
- [xla/service/gpu/gpu_executable_test.cc](xla/service/gpu/gpu_executable_test.cc)
- [xla/service/gpu/nvptx_compiler.cc](xla/service/gpu/nvptx_compiler.cc)
- [xla/service/gpu/nvptx_compiler.h](xla/service/gpu/nvptx_compiler.h)
- [xla/service/hlo.proto](xla/service/hlo.proto)
- [xla/service/hlo_instruction_test.cc](xla/service/hlo_instruction_test.cc)
- [xla/service/hlo_module_test.cc](xla/service/hlo_module_test.cc)
- [xla/service/hlo_sharding_test.cc](xla/service/hlo_sharding_test.cc)
- [xla/service/hlo_verifier.cc](xla/service/hlo_verifier.cc)
- [xla/service/hlo_verifier.h](xla/service/hlo_verifier.h)
- [xla/service/hlo_verifier_test.cc](xla/service/hlo_verifier_test.cc)
- [xla/service/sharding_propagation.cc](xla/service/sharding_propagation.cc)
- [xla/service/spmd/BUILD](xla/service/spmd/BUILD)
- [xla/service/spmd/convolution_handler.cc](xla/service/spmd/convolution_handler.cc)
- [xla/service/spmd/convolution_handler.h](xla/service/spmd/convolution_handler.h)
- [xla/service/spmd/custom_call_handler.cc](xla/service/spmd/custom_call_handler.cc)
- [xla/service/spmd/custom_call_handler.h](xla/service/spmd/custom_call_handler.h)
- [xla/service/spmd/dot_handler.cc](xla/service/spmd/dot_handler.cc)
- [xla/service/spmd/dot_handler.h](xla/service/spmd/dot_handler.h)
- [xla/service/spmd/dot_handler_test.cc](xla/service/spmd/dot_handler_test.cc)
- [xla/service/spmd/fft_handler.cc](xla/service/spmd/fft_handler.cc)
- [xla/service/spmd/gather_scatter_handler.cc](xla/service/spmd/gather_scatter_handler.cc)
- [xla/service/spmd/sharding_format_picker.cc](xla/service/spmd/sharding_format_picker.cc)
- [xla/service/spmd/sharding_format_picker.h](xla/service/spmd/sharding_format_picker.h)
- [xla/service/spmd/spmd_partitioner.cc](xla/service/spmd/spmd_partitioner.cc)
- [xla/service/spmd/spmd_partitioner.h](xla/service/spmd/spmd_partitioner.h)
- [xla/service/spmd/spmd_partitioner_test.cc](xla/service/spmd/spmd_partitioner_test.cc)
- [xla/service/spmd/spmd_partitioner_util.cc](xla/service/spmd/spmd_partitioner_util.cc)
- [xla/service/spmd/spmd_partitioner_util.h](xla/service/spmd/spmd_partitioner_util.h)
- [xla/service/spmd/spmd_partitioner_util_internal.h](xla/service/spmd/spmd_partitioner_util_internal.h)
- [xla/service/spmd/spmd_partitioner_util_test.cc](xla/service/spmd/spmd_partitioner_util_test.cc)
- [xla/service/spmd/stateful_rng_spmd_partitioner.h](xla/service/spmd/stateful_rng_spmd_partitioner.h)
- [xla/xla.proto](xla/xla.proto)

</details>



This page provides definitions and technical details for core concepts, jargon, and abbreviations used throughout the XLA (Accelerated Linear Algebra) codebase. It serves as a reference for onboarding engineers to bridge the gap between high-level machine learning concepts and their specific implementations in XLA.

## Core Compilation & IR

### HLO (High-Level Optimizer)
The primary intermediate representation (IR) used by XLA. It represents a computation as a graph of instructions.
*   **HloModule**: The top-level container for an XLA computation, containing one or more `HloComputation`s [xla/hlo/ir/hlo_module.h:120-130]().
*   **HloComputation**: A collection of instructions that represent a functional block (e.g., the entry computation or a fusion) [xla/hlo/ir/hlo_computation.h:50-60]().
*   **HloInstruction**: A single operation in the HLO graph, such as `Dot`, `Convolution`, or `Add` [xla/hlo/ir/hlo_instruction.h:100-110]().

### Sharding
The specification of how a tensor's data is distributed across multiple devices.
*   **HloSharding**: The class representing sharding metadata [xla/hlo/ir/hlo_sharding.h:150-160]().
*   **SPMD (Single Program Multiple Data)**: A technique where the same program runs on all devices, but operates on different subsets of data based on the sharding spec [xla/service/spmd/spmd_partitioner.cc:16-30]().

### Buffer Assignment
The process of determining where in memory each HLO value will reside and for how long.
*   **BufferAssignment**: The result of the analysis that maps `HloValue`s to `BufferAllocation::Slice`s [xla/service/buffer_assignment.h:300-310]().

---

## GPU Backend Concepts

### Thunk
A runtime object that encapsulates a single unit of work to be executed on a GPU (or CPU). Thunks are emitted during compilation and executed by the runtime.
*   **Thunk**: The base class for all executable units in the GPU/CPU backends [xla/backends/gpu/runtime/thunk.h:110-120]().
*   **KernelThunk**: Wraps a GPU kernel launch [xla/backends/gpu/runtime/kernel_thunk.h:30-40]().
*   **SequentialThunk**: A container for a sequence of thunks executed in order [xla/backends/gpu/runtime/sequential_thunk.h:25-35]().

### Triton Code Generation
An alternative code generation path for GPU fusions using the Triton compiler.
*   **TritonFusionAnalysis**: Analyzes HLO fusions to determine if they can be lowered to Triton [xla/backends/gpu/codegen/triton/support.h:40-50]().
*   **XTile**: A dialect used within the Triton pipeline to represent tiled operations [xla/backends/gpu/codegen/triton/xtile_compiler.cc:20-30]().

### Command Buffer
A mechanism to record a sequence of GPU operations (kernels, copies) and replay them efficiently, reducing host-side overhead.
*   **CommandBuffer**: The abstraction for recording and executing GPU commands [xla/stream_executor/command_buffer.h:50-60]().
*   **ThunkExecutor**: Responsible for executing a set of thunks, potentially using command buffers for optimization [xla/backends/gpu/runtime/thunk_executor.h:40-50]().

### System Architecture: HLO to Execution
The following diagram illustrates the flow from HLO instructions to hardware execution via Thunks and StreamExecutor.

**Diagram: HLO to Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        HLO["HLO Instructions"]
        COMP["Compilation"]
        EXEC["Execution"]
    end

    subgraph "Code Entity Space"
        HloModule["HloModule"] --> GpuCompiler["GpuCompiler::Compile"]
        GpuCompiler --> ThunkEmitter["ThunkEmitter"]
        ThunkEmitter --> ThunkSequence["std::vector<std::unique_ptr<Thunk>>"]
        
        ThunkSequence --> ThunkExecutor["ThunkExecutor::Execute"]
        ThunkExecutor --> Stream["se::Stream"]
        Stream --> GPU["Hardware Device"]
    end

    HLO -.-> HloModule
    COMP -.-> GpuCompiler
    EXEC -.-> ThunkExecutor
```
Sources: [xla/service/gpu/gpu_compiler.cc:16-100](), [xla/backends/gpu/runtime/thunk.h:110-120](), [xla/backends/gpu/runtime/thunk_executor.h:40-50]()

---

## Runtime Systems (PjRT & IFRT)

### PjRT (Portable Runtime)
The standard interface for frameworks (like JAX or PyTorch) to interact with XLA backends.
*   **PjRtClient**: The main entry point for managing devices, buffers, and executing programs [xla/pjrt/pjrt_client.h:100-110]().
*   **PjRtBuffer**: Represents a tensor living on a device [xla/pjrt/pjrt_client.h:400-410]().
*   **PjRtExecutable**: A compiled program ready for execution [xla/pjrt/pjrt_executable.h:50-60]().

### IFRT (Interim Framework Runtime)
A higher-level, multi-device runtime abstraction built on top of PjRT.
*   **IfrtClient**: Manages multi-device programs and sharded arrays [xla/python/ifrt/client.h:30-40]().

### StreamExecutor
XLA's hardware abstraction layer that provides a unified API for different accelerators (CUDA, ROCm, SYCL).
*   **StreamExecutor**: The interface for managing a specific device [xla/stream_executor/stream_executor.h:100-110]().
*   **Stream**: Represents a queue of operations on a device [xla/stream_executor/stream.h:100-110]().

### System Architecture: PjRT and Hardware Abstraction
This diagram shows how the `PjRtClient` interacts with `StreamExecutor` to manage device-specific operations.

**Diagram: PjRT to StreamExecutor Mapping**
```mermaid
graph LR
    subgraph "PjRT Layer"
        PjRtClient["PjRtStreamExecutorClient"]
        PjRtBuffer["PjRtBuffer"]
        PjRtExec["PjRtExecutable"]
    end

    subgraph "StreamExecutor Layer"
        Executor["se::StreamExecutor"]
        DeviceMem["se::DeviceMemoryBase"]
        SE_Stream["se::Stream"]
    end

    PjRtClient --> Executor
    PjRtBuffer --> DeviceMem
    PjRtExec --> SE_Stream
```
Sources: [xla/pjrt/pjrt_stream_executor_client.h:65-80](), [xla/stream_executor/stream_executor.h:100-110](), [xla/pjrt/se_raw_buffer.cc:20-30]()

---

## Distributed & SPMD Concepts

### SPMD Partitioner
A set of HLO passes that transform a program with sharding metadata into a partitioned program that runs across multiple devices.
*   **SpmdPartitioner**: The primary pass implementing the transformation [xla/service/spmd/spmd_partitioner.cc:16-50]().
*   **Sharding Propagation**: The process of inferring shardings for instructions that don't have them [xla/hlo/utils/hlo_sharding_util.cc:50-60]().

### Collective Operations
Operations that involve communication between multiple devices.
*   **AllReduce**: Sums (or otherwise reduces) tensors across devices [xla/xla.proto:69-70]().
*   **AllGather**: Concatenates tensors from all devices onto each device [xla/xla.proto:70-71]().
*   **CollectivePermute**: Sends data between devices in a user-defined pattern [xla/xla.proto:74-75]().

---

## Developer Tooling Jargon

### HloRunner
A testing utility that allows compiling and running HLO modules on a specific backend.
*   **HloRunner**: Used in C++ unit tests to verify HLO correctness [xla/tests/hlo_runner.h:30-40]().

### Autotuning
The process of trying multiple compilation strategies (e.g., different tile sizes for a GPU kernel) and selecting the fastest one.
*   **Autotuner**: Manages the collection and persistence of autotuning results [xla/backends/gpu/autotuner/autotuner.h:30-40]().
*   **GpuAutotuneLevel**: A debug flag that controls the aggressiveness of autotuning [xla/debug_options_flags.cc:181-182]().

### DebugOptions
A collection of flags that control compiler behavior, optimization levels, and logging.
*   **DebugOptions**: Defined in protobuf and accessible throughout the compiler [xla/xla.proto:64-100]().
*   **xla_gpu_cuda_data_dir**: Flag specifying the path to the CUDA SDK [xla/debug_options_flags.cc:185-186]().

---

## Abbreviations Summary Table

| Abbreviation | Full Name | Description |
| :--- | :--- | :--- |
| **AOT** | Ahead-Of-Time | Compilation performed before execution time. |
| **JIT** | Just-In-Time | Compilation performed at runtime, right before execution. |
| **HLO** | High-Level Optimizer | XLA's internal IR. |
| **SPMD** | Single Program Multiple Data | Parallelism where all devices run the same code. |
| **NCCL** | NVIDIA Collective Communications Library | Library used for GPU-to-GPU communication. |
| **PTX** | Parallel Thread Execution | NVIDIA's low-level virtual ISA for GPU kernels. |
| **IR** | Intermediate Representation | A data structure used by the compiler to represent code. |

Sources: [xla/xla.proto:1-100](), [xla/service/gpu/gpu_compiler.cc:1-100](), [xla/pjrt/pjrt_client.h:1-100]()