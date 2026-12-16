<!-- source: DeepWiki mcp.deepwiki.com · repo flashinfer-ai/flashinfer · extra page Specialized and Low-Latency MoE Kernels · fetched 2026-11-17 -->

# Specialized and Low-Latency MoE Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/bench_frost_low_latency_deepseek_fp8.py](benchmarks/bench_frost_low_latency_deepseek_fp8.py)
- [benchmarks/bench_frost_low_latency_fp8.py](benchmarks/bench_frost_low_latency_fp8.py)
- [benchmarks/bench_frost_low_latency_grouped_tc.py](benchmarks/bench_frost_low_latency_grouped_tc.py)
- [benchmarks/bench_frost_low_latency_w4a16.py](benchmarks/bench_frost_low_latency_w4a16.py)
- [benchmarks/bench_router_gemm.py](benchmarks/bench_router_gemm.py)
- [benchmarks/cake_warp_decode.py](benchmarks/cake_warp_decode.py)
- [benchmarks/frost_vllm_device_baseline.py](benchmarks/frost_vllm_device_baseline.py)
- [csrc/alphamoe_nvfp4_c346_finalize.cu](csrc/alphamoe_nvfp4_c346_finalize.cu)
- [csrc/alphamoe_nvfp4_c368_finalize.cu](csrc/alphamoe_nvfp4_c368_finalize.cu)
- [csrc/alphamoe_nvfp4_c376_alignment.cu](csrc/alphamoe_nvfp4_c376_alignment.cu)
- [csrc/alphamoe_nvfp4_c386_up.cu](csrc/alphamoe_nvfp4_c386_up.cu)
- [csrc/alphamoe_nvfp4_c388_up.cu](csrc/alphamoe_nvfp4_c388_up.cu)
- [csrc/alphamoe_nvfp4_sm100.cu](csrc/alphamoe_nvfp4_sm100.cu)
- [csrc/alphamoe_nvfp4_sm100_device_helpers.cuh](csrc/alphamoe_nvfp4_sm100_device_helpers.cuh)
- [csrc/cake_bgmv_moe/cake_bgmv_moe_bf16_h2688_sm107a.cu](csrc/cake_bgmv_moe/cake_bgmv_moe_bf16_h2688_sm107a.cu)
- [csrc/cake_bgmv_moe/cake_bgmv_moe_bf16_h3072_sm107a.cu](csrc/cake_bgmv_moe/cake_bgmv_moe_bf16_h3072_sm107a.cu)
- [csrc/cake_bgmv_moe/cake_bgmv_moe_generic_bf16_r32_sm107a.cu](csrc/cake_bgmv_moe/cake_bgmv_moe_generic_bf16_r32_sm107a.cu)
- [csrc/cake_router_gemm/cake_router_gemm.cu](csrc/cake_router_gemm/cake_router_gemm.cu)
- [csrc/cake_router_gemm/cake_router_gemm_m10_k7168_narrow_device.cu](csrc/cake_router_gemm/cake_router_gemm_m10_k7168_narrow_device.cu)
- [csrc/cake_router_gemm/cake_router_gemm_m11_k7168_narrow_device.cu](csrc/cake_router_gemm/cake_router_gemm_m11_k7168_narrow_device.cu)
- [csrc/cake_router_gemm/cake_router_gemm_m12_k7168_narrow_device.cu](csrc/cake_router_gemm/cake_router_gemm_m12_k7168_narrow_device.cu)
- [csrc/dsv3_router_gemm.cu](csrc/dsv3_router_gemm.cu)
- [csrc/experimental/mega_moe_v3/generated/deepgemm_mega_moe_v3_pipeline_fp4_e384_i384_t1024_sm103a_kernel.cu](csrc/experimental/mega_moe_v3/generated/deepgemm_mega_moe_v3_pipeline_fp4_e384_i384_t1024_sm103a_kernel.cu)
- [csrc/experimental/mega_moe_v3/generated/deepgemm_mega_moe_v3_pipeline_fp4_e384_i384_t128_sm103a_kernel.cu](csrc/experimental/mega_moe_v3/generated/deepgemm_mega_moe_v3_pipeline_fp4_e384_i384_t128_sm103a_kernel.cu)
- [csrc/experimental/mega_moe_v3/generated/deepgemm_mega_moe_v3_pipeline_fp4_e384_i384_t16_sm103a_kernel.cu](csrc/experimental/mega_moe_v3/generated/deepgemm_mega_moe_v3_pipeline_fp4_e384_i384_t16_sm103a_kernel.cu)
- [csrc/experimental/mega_moe_v3/generated/deepgemm_mega_moe_v3_pipeline_fp4_e384_i384_t32_sm103a_kernel.cu](csrc/experimental/mega_moe_v3/generated/deepgemm_mega_moe_v3_pipeline_fp4_e384_i384_t32_sm103a_kernel.cu)
- [csrc/experimental/mega_moe_v3/generated/deepgemm_mega_moe_v3_pipeline_fp4_e384_i384_t4096_sm103a_binding.cu](csrc/experimental/mega_moe_v3/generated/deepgemm_mega_moe_v3_pipeline_fp4_e384_i384_t4096_sm103a_binding.cu)
- [csrc/experimental/mega_moe_v3/generated/deepgemm_mega_moe_v3_pipeline_fp4_e384_i384_t4096_sm103a_kernel.cu](csrc/experimental/mega_moe_v3/generated/deepgemm_mega_moe_v3_pipeline_fp4_e384_i384_t4096_sm103a_kernel.cu)
- [csrc/experimental/mega_moe_v3/generated/deepgemm_mega_moe_v3_pipeline_fp4_e384_i384_t512_sm103a_kernel.cu](csrc/experimental/mega_moe_v3/generated/deepgemm_mega_moe_v3_pipeline_fp4_e384_i384_t512_sm103a_kernel.cu)
- [csrc/experimental/mega_moe_v3/generated/deepgemm_mega_moe_v3_pipeline_fp4_e384_i640_t1024_sm103a_kernel.cu](csrc/experimental/mega_moe_v3/generated/deepgemm_mega_moe_v3_pipeline_fp4_e384_i640_t1024_sm103a_kernel.cu)
- [csrc/experimental/mega_moe_v3/generated/deepgemm_mega_moe_v3_pipeline_fp4_e384_i640_t128_sm103a_kernel.cu](csrc/experimental/mega_moe_v3/generated/deepgemm_mega_moe_v3_pipeline_fp4_e384_i640_t128_sm103a_kernel.cu)
- [csrc/experimental/mega_moe_v3/generated/deepgemm_mega_moe_v3_pipeline_fp4_e384_i640_t32_sm103a_kernel.cu](csrc/experimental/mega_moe_v3/generated/deepgemm_mega_moe_v3_pipeline_fp4_e384_i640_t32_sm103a_kernel.cu)
- [csrc/experimental/mega_moe_v3/generated/deepgemm_mega_moe_v3_pipeline_fp4_e384_i640_t4096_sm103a_binding.cu](csrc/experimental/mega_moe_v3/generated/deepgemm_mega_moe_v3_pipeline_fp4_e384_i640_t4096_sm103a_binding.cu)
- [csrc/experimental/mega_moe_v3/generated/deepgemm_mega_moe_v3_pipeline_fp4_e384_i640_t4096_sm103a_kernel.cu](csrc/experimental/mega_moe_v3/generated/deepgemm_mega_moe_v3_pipeline_fp4_e384_i640_t4096_sm103a_kernel.cu)
- [csrc/experimental/mega_moe_v3/generated/deepgemm_mega_moe_v3_pipeline_fp4_e384_i640_t512_sm103a_kernel.cu](csrc/experimental/mega_moe_v3/generated/deepgemm_mega_moe_v3_pipeline_fp4_e384_i640_t512_sm103a_kernel.cu)
- [csrc/experimental/mega_moe_v3/generated/deepgemm_mega_moe_v3_pipeline_fp4_e48_i2304_t1024_sm103a_binding.cu](csrc/experimental/mega_moe_v3/generated/deepgemm_mega_moe_v3_pipeline_fp4_e48_i2304_t1024_sm103a_binding.cu)
- [csrc/experimental/mega_moe_v3/generated/deepgemm_mega_moe_v3_pipeline_fp4_e48_i2304_t1024_sm103a_kernel.cu](csrc/experimental/mega_moe_v3/generated/deepgemm_mega_moe_v3_pipeline_fp4_e48_i2304_t1024_sm103a_kernel.cu)
- [csrc/experimental/mega_moe_v3/generated/deepgemm_mega_moe_v3_pipeline_fp4_e48_i2304_t128_sm103a_binding.cu](csrc/experimental/mega_moe_v3/generated/deepgemm_mega_moe_v3_pipeline_fp4_e48_i2304_t128_sm103a_binding.cu)
- [csrc/experimental/mega_moe_v3/generated/deepgemm_mega_moe_v3_pipeline_fp4_e48_i2304_t128_sm103a_kernel.cu](csrc/experimental/mega_moe_v3/generated/deepgemm_mega_moe_v3_pipeline_fp4_e48_i2304_t128_sm103a_kernel.cu)
- [csrc/experimental/mega_moe_v3/generated/deepgemm_mega_moe_v3_pipeline_fp4_e48_i2304_t32_sm103a_kernel.cu](csrc/experimental/mega_moe_v3/generated/deepgemm_mega_moe_v3_pipeline_fp4_e48_i2304_t32_sm103a_kernel.cu)
- [csrc/experimental/mega_moe_v3/generated/deepgemm_mega_moe_v3_pipeline_fp4_e48_i2304_t4096_sm103a_kernel.cu](csrc/experimental/mega_moe_v3/generated/deepgemm_mega_moe_v3_pipeline_fp4_e48_i2304_t4096_sm103a_kernel.cu)
- [csrc/experimental/mega_moe_v3/generated/deepgemm_mega_moe_v3_pipeline_fp4_e48_i2304_t512_sm103a_kernel.cu](csrc/experimental/mega_moe_v3/generated/deepgemm_mega_moe_v3_pipeline_fp4_e48_i2304_t512_sm103a_kernel.cu)
- [csrc/experimental/mega_moe_v3/generated/deepgemm_mega_moe_v3_pipeline_fp4_e96_i2304_t1024_sm103a_kernel.cu](csrc/experimental/mega_moe_v3/generated/deepgemm_mega_moe_v3_pipeline_fp4_e96_i2304_t1024_sm103a_kernel.cu)
- [csrc/experimental/mega_moe_v3/generated/deepgemm_mega_moe_v3_pipeline_fp4_e96_i2304_t128_sm103a_binding.cu](csrc/experimental/mega_moe_v3/generated/deepgemm_mega_moe_v3_pipeline_fp4_e96_i2304_t128_sm103a_binding.cu)
- [csrc/experimental/mega_moe_v3/generated/deepgemm_mega_moe_v3_pipeline_fp4_e96_i2304_t128_sm103a_kernel.cu](csrc/experimental/mega_moe_v3/generated/deepgemm_mega_moe_v3_pipeline_fp4_e96_i2304_t128_sm103a_kernel.cu)
- [csrc/experimental/mega_moe_v3/generated/deepgemm_mega_moe_v3_pipeline_fp4_e96_i2304_t32_sm103a_kernel.cu](csrc/experimental/mega_moe_v3/generated/deepgemm_mega_moe_v3_pipeline_fp4_e96_i2304_t32_sm103a_kernel.cu)
- [csrc/experimental/mega_moe_v3/generated/deepgemm_mega_moe_v3_pipeline_fp4_e96_i2304_t4096_sm103a_kernel.cu](csrc/experimental/mega_moe_v3/generated/deepgemm_mega_moe_v3_pipeline_fp4_e96_i2304_t4096_sm103a_kernel.cu)
- [csrc/experimental/mega_moe_v3/generated/deepgemm_mega_moe_v3_pipeline_fp4_e96_i2304_t512_sm103a_kernel.cu](csrc/experimental/mega_moe_v3/generated/deepgemm_mega_moe_v3_pipeline_fp4_e96_i2304_t512_sm103a_kernel.cu)
- [csrc/fused_moe/cake_deepseek_fused_routing/cake_deepseek_fused_routing_kernels.cu](csrc/fused_moe/cake_deepseek_fused_routing/cake_deepseek_fused_routing_kernels.cu)
- [csrc/fused_moe/cake_deepseek_fused_routing/cake_deepseek_fused_routing_kernels_sm107a_mt.cu](csrc/fused_moe/cake_deepseek_fused_routing/cake_deepseek_fused_routing_kernels_sm107a_mt.cu)
- [csrc/fused_moe/cake_deepseek_fused_routing/cake_deepseek_fused_routing_kernels_sm107a_single.cu](csrc/fused_moe/cake_deepseek_fused_routing/cake_deepseek_fused_routing_kernels_sm107a_single.cu)
- [csrc/fused_moe/cake_deepseek_fused_routing_launch.cuh](csrc/fused_moe/cake_deepseek_fused_routing_launch.cuh)
- [csrc/fused_moe/cake_kimi_k3_situ/cake_kimi_k3_nvfp4_situ_routed_moe_177a36ce879102b71f56_binding.cu](csrc/fused_moe/cake_kimi_k3_situ/cake_kimi_k3_nvfp4_situ_routed_moe_177a36ce879102b71f56_binding.cu)
- [csrc/fused_moe/cake_kimi_k3_situ/cake_kimi_k3_nvfp4_situ_routed_moe_177a36ce879102b71f56_kernel.cu](csrc/fused_moe/cake_kimi_k3_situ/cake_kimi_k3_nvfp4_situ_routed_moe_177a36ce879102b71f56_kernel.cu)
- [csrc/fused_moe/cake_kimi_k3_situ/cake_kimi_k3_nvfp4_situ_routed_moe_1f5e15666872ca2273c0_binding.cu](csrc/fused_moe/cake_kimi_k3_situ/cake_kimi_k3_nvfp4_situ_routed_moe_1f5e15666872ca2273c0_binding.cu)
- [csrc/fused_moe/cake_kimi_k3_situ/cake_kimi_k3_nvfp4_situ_routed_moe_1f5e15666872ca2273c0_kernel.cu](csrc/fused_moe/cake_kimi_k3_situ/cake_kimi_k3_nvfp4_situ_routed_moe_1f5e15666872ca2273c0_kernel.cu)
- [csrc/fused_moe/cake_kimi_k3_situ/cake_kimi_k3_nvfp4_situ_routed_moe_5f1134ff62964abafd6b_binding.cu](csrc/fused_moe/cake_kimi_k3_situ/cake_kimi_k3_nvfp4_situ_routed_moe_5f1134ff62964abafd6b_binding.cu)
- [csrc/fused_moe/cake_kimi_k3_situ/cake_kimi_k3_nvfp4_situ_routed_moe_5f1134ff62964abafd6b_kernel.cu](csrc/fused_moe/cake_kimi_k3_situ/cake_kimi_k3_nvfp4_situ_routed_moe_5f1134ff62964abafd6b_kernel.cu)
- [csrc/fused_moe/cake_kimi_k3_situ/cake_kimi_k3_nvfp4_situ_routed_moe_d879256424e97e4fe373_kernel.cu](csrc/fused_moe/cake_kimi_k3_situ/cake_kimi_k3_nvfp4_situ_routed_moe_d879256424e97e4fe373_kernel.cu)
- [csrc/fused_moe/cake_kimi_k3_situ/cake_kimi_k3_nvfp4_situ_routed_moe_ffc17ea7b5160932a22c_kernel.cu](csrc/fused_moe/cake_kimi_k3_situ/cake_kimi_k3_nvfp4_situ_routed_moe_ffc17ea7b5160932a22c_kernel.cu)
- [csrc/fused_moe/noAuxTcKernels.cu](csrc/fused_moe/noAuxTcKernels.cu)
- [csrc/fused_moe/warp_decode/cake_warp_decode_binding.cu](csrc/fused_moe/warp_decode/cake_warp_decode_binding.cu)
- [csrc/fused_moe/warp_decode/cake_warp_decode_contract.cuh](csrc/fused_moe/warp_decode/cake_warp_decode_contract.cuh)
- [csrc/fused_moe/warp_decode/generated/cake_warp_decode_generated_manifest.cuh](csrc/fused_moe/warp_decode/generated/cake_warp_decode_generated_manifest.cuh)
- [csrc/fused_moe/warp_decode/generated/cake_warp_decode_tile_n8_fc2.cuh](csrc/fused_moe/warp_decode/generated/cake_warp_decode_tile_n8_fc2.cuh)
- [csrc/fused_moe/warp_decode/generated/common/cake_warp_decode_0b0064c2b6a78da3094a_kernel.cu](csrc/fused_moe/warp_decode/generated/common/cake_warp_decode_0b0064c2b6a78da3094a_kernel.cu)
- [csrc/fused_moe/warp_decode/generated/common/cake_warp_decode_30aabe6953736fdeda01_kernel.cu](csrc/fused_moe/warp_decode/generated/common/cake_warp_decode_30aabe6953736fdeda01_kernel.cu)
- [csrc/fused_moe/warp_decode/generated/common/cake_warp_decode_6729f7918be8ef4c8c1e_kernel.cu](csrc/fused_moe/warp_decode/generated/common/cake_warp_decode_6729f7918be8ef4c8c1e_kernel.cu)
- [csrc/fused_moe/warp_decode/generated/common/cake_warp_decode_89860cc863e69f0b65a6_kernel.cu](csrc/fused_moe/warp_decode/generated/common/cake_warp_decode_89860cc863e69f0b65a6_kernel.cu)
- [csrc/fused_moe/warp_decode/generated/common/cake_warp_decode_a7c926e4f62a2e693b44_kernel.cu](csrc/fused_moe/warp_decode/generated/common/cake_warp_decode_a7c926e4f62a2e693b44_kernel.cu)
- [csrc/fused_moe/warp_decode/generated/common/cake_warp_decode_b13a3c739fad28717595_kernel.cu](csrc/fused_moe/warp_decode/generated/common/cake_warp_decode_b13a3c739fad28717595_kernel.cu)
- [csrc/fused_moe/warp_decode/generated/common/cake_warp_decode_cd21fb851016fd6c8700_kernel.cu](csrc/fused_moe/warp_decode/generated/common/cake_warp_decode_cd21fb851016fd6c8700_kernel.cu)
- [csrc/fused_moe/warp_decode/generated/common/cake_warp_decode_dec95a54bfb9b2c25e78_kernel.cu](csrc/fused_moe/warp_decode/generated/common/cake_warp_decode_dec95a54bfb9b2c25e78_kernel.cu)
- [csrc/fused_moe/warp_decode/generated/common/cake_warp_decode_ecc887263394f9e50152_kernel.cu](csrc/fused_moe/warp_decode/generated/common/cake_warp_decode_ecc887263394f9e50152_kernel.cu)
- [csrc/fused_moe/warp_decode/generated/dsv4_clamped_e256/declarations.cuh](csrc/fused_moe/warp_decode/generated/dsv4_clamped_e256/declarations.cuh)
- [csrc/fused_moe/warp_decode/generated/dsv4_clamped_e256/dsv4_clamped_e256_manifest.cuh](csrc/fused_moe/warp_decode/generated/dsv4_clamped_e256/dsv4_clamped_e256_manifest.cuh)
- [docs/frost_low_latency_moe.md](docs/frost_low_latency_moe.md)
- [flashinfer/dsv3_ops/__init__.py](flashinfer/dsv3_ops/__init__.py)
- [flashinfer/experimental/mega_moe_v3/catalog.json](flashinfer/experimental/mega_moe_v3/catalog.json)
- [flashinfer/fused_moe/alphamoe_nvfp4_sm100.py](flashinfer/fused_moe/alphamoe_nvfp4_sm100.py)
- [flashinfer/fused_moe/backends/frost_low_latency/fma/bf16/fma_fc1.py](flashinfer/fused_moe/backends/frost_low_latency/fma/bf16/fma_fc1.py)
- [flashinfer/fused_moe/backends/frost_low_latency/fma/bf16/fma_fc2.py](flashinfer/fused_moe/backends/frost_low_latency/fma/bf16/fma_fc2.py)
- [flashinfer/fused_moe/backends/frost_low_latency/fma/bf16/runtime.py](flashinfer/fused_moe/backends/frost_low_latency/fma/bf16/runtime.py)
- [flashinfer/fused_moe/backends/frost_low_latency/fma/fp4_weight_only.py](flashinfer/fused_moe/backends/frost_low_latency/fma/fp4_weight_only.py)
- [flashinfer/fused_moe/backends/frost_low_latency/fma/fp8_per_tensor.py](flashinfer/fused_moe/backends/frost_low_latency/fma/fp8_per_tensor.py)
- [flashinfer/fused_moe/backends/frost_low_latency/fma/route_group.py](flashinfer/fused_moe/backends/frost_low_latency/fma/route_group.py)
- [flashinfer/fused_moe/backends/frost_low_latency/fp4_weight_only.py](flashinfer/fused_moe/backends/frost_low_latency/fp4_weight_only.py)
- [flashinfer/fused_moe/backends/frost_low_latency/fp8_per_tensor.py](flashinfer/fused_moe/backends/frost_low_latency/fp8_per_tensor.py)
- [flashinfer/fused_moe/backends/frost_low_latency/prepare.py](flashinfer/fused_moe/backends/frost_low_latency/prepare.py)
- [flashinfer/fused_moe/backends/frost_low_latency/runner.py](flashinfer/fused_moe/backends/frost_low_latency/runner.py)
- [flashinfer/fused_moe/backends/frost_low_latency/runtime.py](flashinfer/fused_moe/backends/frost_low_latency/runtime.py)
- [flashinfer/fused_moe/backends/frost_low_latency/tc/__init__.py](flashinfer/fused_moe/backends/frost_low_latency/tc/__init__.py)
- [flashinfer/fused_moe/backends/frost_low_latency/tc/ampere.py](flashinfer/fused_moe/backends/frost_low_latency/tc/ampere.py)
- [flashinfer/fused_moe/backends/frost_low_latency/tc/block_scale.py](flashinfer/fused_moe/backends/frost_low_latency/tc/block_scale.py)
- [flashinfer/fused_moe/backends/frost_low_latency/tc/deepseek_fp8.py](flashinfer/fused_moe/backends/frost_low_latency/tc/deepseek_fp8.py)
- [flashinfer/fused_moe/backends/frost_low_latency/tc/hopper.py](flashinfer/fused_moe/backends/frost_low_latency/tc/hopper.py)
- [flashinfer/fused_moe/backends/frost_low_latency/tc/nvfp4.py](flashinfer/fused_moe/backends/frost_low_latency/tc/nvfp4.py)
- [flashinfer/fused_moe/backends/frost_low_latency/tc/nvfp4_config.py](flashinfer/fused_moe/backends/frost_low_latency/tc/nvfp4_config.py)
- [flashinfer/fused_moe/backends/frost_low_latency/tc/route_members.py](flashinfer/fused_moe/backends/frost_low_latency/tc/route_members.py)
- [flashinfer/fused_moe/backends/frost_low_latency/tc/runtime.py](flashinfer/fused_moe/backends/frost_low_latency/tc/runtime.py)
- [flashinfer/fused_moe/backends/frost_low_latency/tc/warp.py](flashinfer/fused_moe/backends/frost_low_latency/tc/warp.py)
- [flashinfer/fused_moe/cake_kimi_k3_situ.py](flashinfer/fused_moe/cake_kimi_k3_situ.py)
- [flashinfer/fused_moe/fused_routing_dsv3.py](flashinfer/fused_moe/fused_routing_dsv3.py)
- [flashinfer/jit/cake_fused_moe_warp_decode.py](flashinfer/jit/cake_fused_moe_warp_decode.py)
- [flashinfer/jit/cake_kimi_k3_situ.py](flashinfer/jit/cake_kimi_k3_situ.py)
- [flashinfer/jit/cake_router_gemm.py](flashinfer/jit/cake_router_gemm.py)
- [include/flashinfer/gemm/dsv3_router_gemm.cuh](include/flashinfer/gemm/dsv3_router_gemm.cuh)
- [include/flashinfer/trtllm/fused_moe/noAuxTcKernels.h](include/flashinfer/trtllm/fused_moe/noAuxTcKernels.h)
- [tests/model_optimizations/test_dsv3_fused_routing.py](tests/model_optimizations/test_dsv3_fused_routing.py)
- [tests/model_optimizations/test_router_gemms.py](tests/model_optimizations/test_router_gemms.py)
- [tests/moe/test_alphamoe_nvfp4_selfroute.py](tests/moe/test_alphamoe_nvfp4_selfroute.py)
- [tests/moe/test_alphamoe_nvfp4_sm100.py](tests/moe/test_alphamoe_nvfp4_sm100.py)
- [tests/moe/test_alphamoe_nvfp4_source_route.py](tests/moe/test_alphamoe_nvfp4_source_route.py)
- [tests/moe/test_cake_kimi_k3_situ.py](tests/moe/test_cake_kimi_k3_situ.py)
- [tests/moe/test_cake_warp_decode.py](tests/moe/test_cake_warp_decode.py)
- [tests/moe/test_frost_low_latency.py](tests/moe/test_frost_low_latency.py)
- [tests/moe/test_frost_low_latency_activation_symbols.py](tests/moe/test_frost_low_latency_activation_symbols.py)
- [tests/moe/test_frost_low_latency_bf16.py](tests/moe/test_frost_low_latency_bf16.py)
- [tests/moe/test_frost_low_latency_fp16.py](tests/moe/test_frost_low_latency_fp16.py)
- [tests/moe/test_frost_low_latency_fp4_route_reuse.py](tests/moe/test_frost_low_latency_fp4_route_reuse.py)
- [tests/moe/test_frost_low_latency_grouped_fp8.py](tests/moe/test_frost_low_latency_grouped_fp8.py)
- [tests/moe/test_frost_low_latency_grouped_nvfp4.py](tests/moe/test_frost_low_latency_grouped_nvfp4.py)
- [tests/moe/test_frost_low_latency_grouped_tc.py](tests/moe/test_frost_low_latency_grouped_tc.py)
- [tests/moe/test_frost_low_latency_host.py](tests/moe/test_frost_low_latency_host.py)
- [tests/moe/test_frost_low_latency_nvfp4_compiler.py](tests/moe/test_frost_low_latency_nvfp4_compiler.py)
- [tests/moe/test_frost_low_latency_tactic_scope.py](tests/moe/test_frost_low_latency_tactic_scope.py)
- [tests/moe/test_frost_low_latency_w4a16.py](tests/moe/test_frost_low_latency_w4a16.py)

</details>



This page documents FlashInfer's specialized, low-latency Mixture of Experts (MoE) kernel architectures. These backends bypass standard multi-stage padding overheads by fusing routing, activations, quantization, and GEMM execution paths into unified pipelines targeting NVIDIA Ampere (SM80), Hopper (SM90/SM100/SM103), and Blackwell (SM120) architectures.

---

## 1. Frost Low-Latency MoE Architecture

The Frost low-latency backend (`FrostLowLatencyConfig`) provides an explicit low-token MoE execution path optimized for small batch sizes and low latency [docs/frost_low_latency.md:1-5](). It is integrated into the unified `MoELayer` API via `FrostLowLatencyRunner` [flashinfer/fused_moe/backends/frost_low_latency/runner.py:27-28]() and executed through `execute()` [flashinfer/fused_moe/backends/frost_low_latency/runtime.py:41-56]().

### Key Features and Implementation
- **Quantization Support**: Supports BF16, FP16, ordinary per-tensor FP8, DeepSeek block FP8, NVFP4, MXFP4, MXINT4 weights with BF16/FP16 activations [docs/frost_low_latency.md:6-8]().
- **CuTe DSL Integration**: The MX Tensor Core path uses CuTe DSL and FlashInfer's blockscaled GEMM TMA producers and epilogues without depending on cuDNN [docs/frost_low_latency.md:9-11]().
- **Pipeline Fusion**: Combines up-projection, activation (e.g., SwiGLU, SiLU, GeGLU, SiTU), and downstream projections into single-launch or dependent kernel configurations using Programmatic Dependent Launch (PDL) [docs/frost_low_latency.md:110-118]().

```mermaid
flowchart TD
  W["One prepared MX weight view"] --> A["FrostLowLatencyRunner and per-call workspace"]
  A --> T["Tensor Core tactic: tile K 128 or 256"]
  A --> F["FMA tactic: top-k at most 32"]
  T --> S["Shared FP32 activation and MXFP8 intermediate contract"]
  F --> S
  S --> O["BF16 expert results and ordered FP32 FMA combine"]
```
*Sources: `docs/frost_low_latency.md:83-94`*, `flashinfer/fused_moe/backends/frost_low_latency/runner.py:27-28`

Sources: `docs/frost_low_latency.md:1-122` [docs/frost_low_latency.md:1-122](), `flashinfer/fused_moe/backends/frost_low_latency/runner.py:27-72` [flashinfer/fused_moe/backends/frost_low_latency/runner.py:27-72](), `flashinfer/fused_moe/backends/frost_low_latency/runtime.py:41-95` [flashinfer/fused_moe/backends/frost_low_latency/runtime.py:41-95]()

---

## 2. AlphaMoE NVFP4 Kernels

AlphaMoE provides specialized NVFP4 up-projection, SwiGLU activation, temporary workspace storage, and down-projection fused pipelines for SM100 architectures [csrc/alphamoe_nvfp4_sm100.cu:17-20]().

### Implementation Details
- **Programmatic Stream Serialization**: Uses `AlphamoeNvfp4LaunchPdl` with `cudaLaunchAttributeProgrammaticStreamSerialization` to sequence dependent decode chains without host roundtrips [csrc/alphamoe_nvfp4_sm100.cu:84-106]().
- **Deferred Finalize**: Certain routing paths (such as route ID 9) defer finalization using `DeferrableCompleteRoute` to handle small token bands efficiently [csrc/alphamoe_nvfp4_sm100.cu:108-120]().
- **Tensor-Map Management**: Uses `AlphamoeTensorMap64` wrapping `CUtensorMap` descriptors (aligned to 64 bytes) for asynchronous TMA operations [csrc/alphamoe_nvfp4_sm100.cu:36-50]().

```mermaid
flowchart LR
  X["NVFP4 Input + Scales"] --> P["AlphamoeNvfp4LaunchPdl"]
  P --> UP["Up-Projection GEMM"]
  UP --> ACT["SwiGLU Activation"]
  ACT --> WS["Workspace Intermediate Pool"]
  WS --> DOWN["Down-Projection Split-K Merge"]
  DOWN --> Y["BF16/FP16 Final Output"]
```
*Sources: `csrc/alphamoe_nvfp4_sm100.cu:17-20`*, `csrc/alphamoe_nvfp4_sm100.cu:84-106`

Sources: `csrc/alphamoe_nvfp4_sm100.cu:17-125` [csrc/alphamoe_nvfp4_sm100.cu:17-125]()

---

## 3. CAKE Warp-Decode MoE Kernels

The CAKE warp-decode MoE subsystem supplies generated kernel manifests and contracts optimized for exact SM100a (`Target::kSm100a`) and SM103a (`Target::kSm103a`) targets [csrc/fused_moe/warp_decode/cake_warp_decode_contract.cuh:28-44]().

### Manifest and Geometry Routing
- **Contract Structures**: `Shape` and `Schedule` structures define token bounds (`kMaximumTokens = 32`), workfeed CTAs, and layout policies (`RouteLayout`, `RoutePacker`, `Fc1Schedule`, `Fc2Schedule`) [csrc/fused_moe/warp_decode/cake_warp_decode_contract.cuh:113-132]().
- **Geometry Variants**: Supports specialized hidden/intermediate configurations such as `Geometry::kH3584I3072E896K16` (SiTU activation) and various sharded tensor-parallel expert slices [csrc/fused_moe/warp_decode/cake_warp_decode_contract.cuh:46-65]().
- **Generated Bindings**: Low-level kernels like `kernel_cake_warp_decode_3aa297e8ff45f1333ec9` handle TMA loads, scale factors, and clamp limits directly [csrc/fused_moe/warp_decode/generated/cake_warp_decode_generated_manifest.cuh:44-49]().

Sources: `csrc/fused_moe/warp_decode/generated/cake_warp_decode_generated_manifest.cuh:1-64` [csrc/fused_moe/warp_decode/generated/cake_warp_decode_generated_manifest.cuh:1-64](), `csrc/fused_moe/warp_decode/cake_warp_decode_contract.cuh:38-111` [csrc/fused_moe/warp_decode/cake_warp_decode_contract.cuh:38-111]()

---

## 4. Kimi-K3 SiTU Routed MoE

The Kimi-K3 SiTU routed MoE backend (`flashinfer.fused_moe.cake_kimi_k3_situ`) implements specialized routing selectors, quantization fusions, and dynamic workfeed pools for NVFP4 models [flashinfer/fused_moe/cake_kimi_k3_situ.py:33-113]().

### Execution Stages and Selectors
- **Selectors**: Maps token quantities to specific execution pipelines, such as `m1_s2a` (single-token), `n8_feature` (8-token feature quantization), and `large_q8i` (large batching with per-CTA shared memory privatization) [flashinfer/fused_moe/cake_kimi_k3_situ.py:108-142]().
- **Module Registry**: Compiled device programs are cataloged in `MODULES` with explicit TVM FFI argument plans (`arg_plan`) specifying TMA buffers, scalar parameters, and grid launch dimensions [flashinfer/jit/cake_kimi_k3_situ.py:32-64]().

Sources: `flashinfer/fused_moe/cake_kimi_k3_situ.py:33-142` [flashinfer/fused_moe/cake_kimi_k3_situ.py:33-142](), `flashinfer/jit/cake_kimi_k3_situ.py:32-64` [flashinfer/jit/cake_kimi_k3_situ.py:32-64]()

---

## 5. MegaMoE v3 Generated Kernels

MegaMoE v3 (`flashinfer/experimental/mega_moe_v3/catalog.json`) defines an advanced JIT-generated pipeline schema (`mega_moe_v3.v3`) targeting `sm_100a` and `sm_103a` architectures [flashinfer/experimental/mega_moe_v3/catalog.json:1-6]().

### Pipeline Architecture
- **Buffer Allocation**: The `arg_plan` pipeline declares explicit `buffer`, `tma_buffer`, and `parameter` bindings for indices, weights, scale factors (`x_sf`, `SFA2`), intermediate pools (`pool_fp8`, `expert_output`), and synchronization semaphores (`histogram_done`, `dispatch_done`) [flashinfer/experimental/mega_moe_v3/catalog.json:7-140]().
- **Programs**: Implements highly specialized entry points such as `deepgemm_mega_moe_v3_pipeline_fp4_t16_sm100a`, utilizing fast-math compilation flags and fixed workspace sizes [flashinfer/experimental/mega_moe_v3/catalog.json:266-281]().

Sources: `flashinfer/experimental/mega_moe_v3/catalog.json:1-65` [flashinfer/experimental/mega_moe_v3/catalog.json:1-65]()

---

## 6. DSv3 Fused Routing and Router GEMM

The DeepSeek V3 fused routing (`fused_topk_deepseek`) and router GEMM kernels optimize expert selection and group scoring in FP16, BF16, and FP32 precisions [tests/model_optimizations/test_dsv3_fused_routing.py:1-112](), [csrc/fused_moe/noAuxTcKernels.cu:35-43]().

### Algorithm and Kernel Design
1. **Scoring & Sigmoid**: Computes `sigmoid(scores) + bias` for each expert in `float32` accuracy [tests/model_optimizations/test_dsv3_fused_routing.py:160-162](), [csrc/fused_moe/noAuxTcKernels.cu:90-106]().
2. **Group Scores**: Reshapes scores into expert groups and sums the top-2 expert scores per group (`smemGroupScores`) [tests/model_optimizations/test_dsv3_fused_routing.py:165-171](), [csrc/fused_moe/noAuxTcKernels.cu:118-127]().
3. **Top-K Selection**: Identifies top groups and selects the final top-k experts from those groups using warp-level reduce primitives (`reduce_topk::reduceTopK`) [csrc/fused_moe/noAuxTcKernels.cu:133-156]().
4. **Synchronization**: Uses `cudaGridDependencySynchronize()` under CUDA compute capability 9.0+ to coordinate multi-stage dependent execution [csrc/fused_moe/noAuxTcKernels.cu:44-48]().

Sources: `csrc/fused_moe/noAuxTcKernels.cu:35-130` [csrc/fused_moe/noAuxTcKernels.cu:35-130](), `tests/model_optimizations/test_dsv3_fused_routing.py:1-112` [tests/model_optimizations/test_dsv3_fused_routing.py:1-112]()

---

