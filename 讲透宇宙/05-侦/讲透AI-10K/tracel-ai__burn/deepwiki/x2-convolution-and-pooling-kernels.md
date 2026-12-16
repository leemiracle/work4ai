<!-- source: DeepWiki mcp.deepwiki.com · repo tracel-ai/burn · extra page Convolution and Pooling Kernels · fetched 2026-11-19 -->

# Convolution and Pooling Kernels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/burn-backend-tests/tests/autodiff/adaptive_avgpool3d.rs](crates/burn-backend-tests/tests/autodiff/adaptive_avgpool3d.rs)
- [crates/burn-backend-tests/tests/autodiff/conv2d.rs](crates/burn-backend-tests/tests/autodiff/conv2d.rs)
- [crates/burn-backend-tests/tests/autodiff/nearest_interpolate.rs](crates/burn-backend-tests/tests/autodiff/nearest_interpolate.rs)
- [crates/burn-backend-tests/tests/autodiff_f16.rs](crates/burn-backend-tests/tests/autodiff_f16.rs)
- [crates/burn-backend-tests/tests/cubecl/conv1d.rs](crates/burn-backend-tests/tests/cubecl/conv1d.rs)
- [crates/burn-backend-tests/tests/cubecl/conv2d.rs](crates/burn-backend-tests/tests/cubecl/conv2d.rs)
- [crates/burn-backend-tests/tests/cubecl/slice.rs](crates/burn-backend-tests/tests/cubecl/slice.rs)
- [crates/burn-backend-tests/tests/tensor/float/module/adaptive_avgpool2d.rs](crates/burn-backend-tests/tests/tensor/float/module/adaptive_avgpool2d.rs)
- [crates/burn-backend-tests/tests/tensor/float/module/adaptive_avgpool3d.rs](crates/burn-backend-tests/tests/tensor/float/module/adaptive_avgpool3d.rs)
- [crates/burn-backend-tests/tests/tensor/float/module/bicubic_interpolate.rs](crates/burn-backend-tests/tests/tensor/float/module/bicubic_interpolate.rs)
- [crates/burn-backend-tests/tests/tensor/float/module/bilinear_interpolate.rs](crates/burn-backend-tests/tests/tensor/float/module/bilinear_interpolate.rs)
- [crates/burn-backend-tests/tests/tensor/float/module/nearest_interpolate.rs](crates/burn-backend-tests/tests/tensor/float/module/nearest_interpolate.rs)
- [crates/burn-backend-tests/tests/tensor/float/ops/grid_sample.rs](crates/burn-backend-tests/tests/tensor/float/ops/grid_sample.rs)
- [crates/burn-backend-tests/tests/tensor_f16.rs](crates/burn-backend-tests/tests/tensor_f16.rs)
- [crates/burn-backend/src/backend/ops/modules/grid_sample.rs](crates/burn-backend/src/backend/ops/modules/grid_sample.rs)
- [crates/burn-cubecl/src/kernel/conv/backward_data/implicit_gemm/mod.rs](crates/burn-cubecl/src/kernel/conv/backward_data/implicit_gemm/mod.rs)
- [crates/burn-cubecl/src/kernel/conv/backward_data/mod.rs](crates/burn-cubecl/src/kernel/conv/backward_data/mod.rs)
- [crates/burn-cubecl/src/kernel/conv/backward_data/stride_phases.rs](crates/burn-cubecl/src/kernel/conv/backward_data/stride_phases.rs)
- [crates/burn-cubecl/src/kernel/conv/backward_data/tune.rs](crates/burn-cubecl/src/kernel/conv/backward_data/tune.rs)
- [crates/burn-cubecl/src/kernel/conv/backward_weight/depthwise.rs](crates/burn-cubecl/src/kernel/conv/backward_weight/depthwise.rs)
- [crates/burn-cubecl/src/kernel/conv/backward_weight/fallback.rs](crates/burn-cubecl/src/kernel/conv/backward_weight/fallback.rs)
- [crates/burn-cubecl/src/kernel/conv/backward_weight/mod.rs](crates/burn-cubecl/src/kernel/conv/backward_weight/mod.rs)
- [crates/burn-cubecl/src/kernel/conv/backward_weight/split_implicit.rs](crates/burn-cubecl/src/kernel/conv/backward_weight/split_implicit.rs)
- [crates/burn-cubecl/src/kernel/conv/backward_weight/tune.rs](crates/burn-cubecl/src/kernel/conv/backward_weight/tune.rs)
- [crates/burn-cubecl/src/kernel/conv/conv_transpose2d/col2im.rs](crates/burn-cubecl/src/kernel/conv/conv_transpose2d/col2im.rs)
- [crates/burn-cubecl/src/kernel/conv/conv_transpose2d/transpose_direct.rs](crates/burn-cubecl/src/kernel/conv/conv_transpose2d/transpose_direct.rs)
- [crates/burn-cubecl/src/kernel/conv/deform_conv2d.rs](crates/burn-cubecl/src/kernel/conv/deform_conv2d.rs)
- [crates/burn-cubecl/src/kernel/conv/deform_conv_transpose2d.rs](crates/burn-cubecl/src/kernel/conv/deform_conv_transpose2d.rs)
- [crates/burn-cubecl/src/kernel/conv/direct.rs](crates/burn-cubecl/src/kernel/conv/direct.rs)
- [crates/burn-cubecl/src/kernel/conv/forward/depthwise.rs](crates/burn-cubecl/src/kernel/conv/forward/depthwise.rs)
- [crates/burn-cubecl/src/kernel/conv/forward/tune.rs](crates/burn-cubecl/src/kernel/conv/forward/tune.rs)
- [crates/burn-cubecl/src/kernel/conv/im2col.rs](crates/burn-cubecl/src/kernel/conv/im2col.rs)
- [crates/burn-cubecl/src/kernel/conv/mod.rs](crates/burn-cubecl/src/kernel/conv/mod.rs)
- [crates/burn-cubecl/src/kernel/conv/unit.rs](crates/burn-cubecl/src/kernel/conv/unit.rs)
- [crates/burn-cubecl/src/kernel/ctc.rs](crates/burn-cubecl/src/kernel/ctc.rs)
- [crates/burn-cubecl/src/kernel/grid_sample/base.rs](crates/burn-cubecl/src/kernel/grid_sample/base.rs)
- [crates/burn-cubecl/src/kernel/grid_sample/bilinear.rs](crates/burn-cubecl/src/kernel/grid_sample/bilinear.rs)
- [crates/burn-cubecl/src/kernel/grid_sample/mod.rs](crates/burn-cubecl/src/kernel/grid_sample/mod.rs)
- [crates/burn-cubecl/src/kernel/index/repeat_dim.rs](crates/burn-cubecl/src/kernel/index/repeat_dim.rs)
- [crates/burn-cubecl/src/kernel/index/slice.rs](crates/burn-cubecl/src/kernel/index/slice.rs)
- [crates/burn-cubecl/src/kernel/interpolate/base.rs](crates/burn-cubecl/src/kernel/interpolate/base.rs)
- [crates/burn-cubecl/src/kernel/interpolate/tune.rs](crates/burn-cubecl/src/kernel/interpolate/tune.rs)
- [crates/burn-cubecl/src/kernel/pool/avg_pool3d.rs](crates/burn-cubecl/src/kernel/pool/avg_pool3d.rs)
- [crates/burn-cubecl/src/kernel/pool/base.rs](crates/burn-cubecl/src/kernel/pool/base.rs)
- [crates/burn-cubecl/src/kernel/pool/max_pool3d.rs](crates/burn-cubecl/src/kernel/pool/max_pool3d.rs)
- [crates/burn-flex/src/ops/grid_sample.rs](crates/burn-flex/src/ops/grid_sample.rs)
- [crates/burn-flex/src/ops/mod.rs](crates/burn-flex/src/ops/mod.rs)
- [crates/burn-nn/src/modules/interpolate/interpolate1d.rs](crates/burn-nn/src/modules/interpolate/interpolate1d.rs)
- [crates/burn-nn/src/modules/interpolate/interpolate2d.rs](crates/burn-nn/src/modules/interpolate/interpolate2d.rs)
- [examples/custom-cubecl-kernel/src/kernel.rs](examples/custom-cubecl-kernel/src/kernel.rs)

</details>



## Purpose and Scope

This document details the implementation of convolution, transposed convolution, backward gradient data/weight kernels, pooling, interpolation, and grid sample operations within the `burn-cubecl` backend. These kernels provide optimized, GPU-accelerated execution paths for convolutional neural networks and spatial transformations, leveraging multiple algorithmic strategies such as direct evaluation, `im2col`/GEMM reduction, implicit GEMM, deformable extensions, and dynamic autotuning.

Sources:  
[crates/burn-cubecl/src/kernel/conv/direct.rs:16-78](),  
[crates/burn-cubecl/src/kernel/interpolate/base.rs:48-132](),  
[crates/burn-cubecl/src/kernel/conv/deform_conv_transpose2d.rs:40-122]()

---

## Convolution Strategy Overview

The CubeCL backend selects convolution strategies dynamically based on convolution parameters such as kernel size, stride, dilation, padding, group count, and hardware characteristics. 

Diagram: Convolution Dispatch Routing
```mermaid
graph TD
    subgraph "Execution Dispatch"
        module_conv2d["module::conv2d"]
        conv_im2col_1x1["conv_im2col_1x1"]
        conv_direct["conv_direct"]
        deform_conv2d_backward["deform_conv2d_backward"]
        conv_transpose2d_direct["conv_transpose2d_direct"]
        wgrad_autotune["wgrad_autotune"]
        dgrad_autotune["dgrad_autotune"]
    end

    subgraph "Autotune & Fallback Targets"
        wgrad_fallback["conv_weight_backward_fallback"]
        wgrad_im2col["wgrad_im2col"]
        wgrad_gemm["wgrad_gemm_simple_sync"]
        dgrad_fallback["conv_data_backward_fallback"]
        dgrad_im2col["dgrad_im2col"]
        dgrad_gemm["dgrad_gemm_simple_sync"]
    end

    module_conv2d --> conv_im2col_1x1
    module_conv2d --> conv_direct
    module_conv2d --> deform_conv2d_backward
    module_conv2d --> conv_transpose2d_direct
    module_conv2d --> wgrad_autotune
    module_conv2d --> dgrad_autotune

    wgrad_autotune --> wgrad_fallback
    wgrad_autotune --> wgrad_im2col
    wgrad_autotune --> wgrad_gemm

    dgrad_autotune --> dgrad_fallback
    dgrad_autotune --> dgrad_im2col
    dgrad_autotune --> dgrad_gemm

    style module_conv2d fill:none,stroke:#333,stroke-width:1px
    style conv_direct fill:none,stroke:#333,stroke-width:1px
```
Sources:  
[crates/burn-cubecl/src/kernel/conv/im2col.rs:70-119](),  
[crates/burn-cubecl/src/kernel/conv/direct.rs:16-78](),  
[crates/burn-cubecl/src/kernel/conv/deform_conv_transpose2d.rs:40-122](),  
[crates/burn-cubecl/src/kernel/conv/conv_transpose2d/transpose_direct.rs:74-87](),  
[crates/burn-cubecl/src/kernel/conv/backward_weight/tune.rs:21-105](),  
[crates/burn-cubecl/src/kernel/conv/backward_data/tune.rs:25-178]()

---

## Direct Convolution Implementation

The function `conv_direct` implements the straightforward convolution algorithm using explicit loops over kernel spatial dimensions and channel groups [crates/burn-cubecl/src/kernel/conv/direct.rs:16-21](). This method is used when stride, dilation, or padding patterns do not align with GEMM-based mappings.

- Input and weight tensors are checked for contiguity and aligned via `into_contiguous_aligned` [crates/burn-cubecl/src/kernel/conv/direct.rs:27-32]().
- Output dimensions are determined using `calculate_conv_output_sizes` [crates/burn-cubecl/src/kernel/conv/direct.rs:39-45]().
- Execution is dispatched via `launch_direct` [crates/burn-cubecl/src/kernel/conv/direct.rs:75]().

Sources:  
[crates/burn-cubecl/src/kernel/conv/direct.rs:16-78]()

---

## Matrix Multiplication and GEMM-based Convolutions

Many spatial convolutions reduce to general matrix multiplication (GEMM) to saturate GPU compute units.

- **1x1 Convolutions**: Implemented in `conv_im2col_1x1`, reshaping NHWC inputs `[N, H, W, C_in]` into 2D matrices `[M, K]` where `M = N*H*W` and `K = C_in`, and mapping weights to `[K, N_out]` [crates/burn-cubecl/src/kernel/conv/im2col.rs:70-115]().
- **General `im2col`**: For larger kernels, `conv_im2col` materializes an `im2col` matrix, then performs a GEMM [crates/burn-cubecl/src/kernel/conv/im2col.rs:129-175](). This approach is limited by `MAX_WORKSPACE_BYTES` to prevent excessive memory usage [crates/burn-cubecl/src/kernel/conv/im2col.rs:177-191]().
- **Weight Gradient Autotuning (`wgrad_autotune`)**: Benchmarks multiple backward weight implementations, including fallback convolutions, im2col variants (`wgrad_im2col`, `wgrad_im2col_1x1`, `wgrad_im2col_1x1_split`), implicit GEMM variants (`wgrad_split_implicit`, `wgrad_gemm_simple_sync`, `wgrad_gemm_simple_async`), and unit strategies (`wgrad_unit`) [crates/burn-cubecl/src/kernel/conv/backward_weight/tune.rs:21-175]().
- **Data Gradient Autotuning (`dgrad_autotune`)**: Similar to weight gradients, this function selects the optimal strategy for data gradients, including fallback, `im2col` variants (`dgrad_im2col`, `dgrad_im2col_1x1`), implicit GEMM (`dgrad_gemm_simple_sync`, `dgrad_gemm_simple_async`), and unit strategies (`dgrad_unit`, `dgrad_stride_phases`) [crates/burn-cubecl/src/kernel/conv/backward_data/tune.rs:25-178]().

Sources:  
[crates/burn-cubecl/src/kernel/conv/im2col.rs:70-191](),  
[crates/burn-cubecl/src/kernel/conv/backward_weight/tune.rs:21-175](),  
[crates/burn-cubecl/src/kernel/conv/backward_data/tune.rs:25-178]()

---

## Transposed Convolution

Transposed convolution kernels serve as the backward operator for convolutions, used in decoders and upsampling layers.

### Direct Transposed Convolution
- `conv_transpose2d_direct` executes transposed convolution over NHWC tensors after metadata permutations [crates/burn-cubecl/src/kernel/conv/conv_transpose2d/transpose_direct.rs:74-87]().
- Threads map to output coordinates via `decompose_linear`, calculating contributing input ranges via `contributing_range` [crates/burn-cubecl/src/kernel/conv/conv_transpose2d/transpose_direct.rs:44-61]().
- The core kernel `conv_transpose2d_direct_nhwc_kernel` performs the computation, handling batch, spatial, and channel dimensions [crates/burn-cubecl/src/kernel/conv/conv_transpose2d/transpose_direct.rs:105-177]().

### Col2Im Strategy
- Implemented in `conv_transpose2d_col2im`, combining matrix multiplication with a `col2im` scatter kernel to reconstruct output feature maps [crates/burn-cubecl/src/kernel/conv/conv_transpose2d/col2im.rs:30-172]().
- The `col2im` function handles the scattering of columns back into the image, potentially with bias addition [crates/burn-cubecl/src/kernel/conv/conv_transpose2d/col2im.rs:177-209]().

Sources:  
[crates/burn-cubecl/src/kernel/conv/conv_transpose2d/transpose_direct.rs:27-186](),  
[crates/burn-cubecl/src/kernel/conv/conv_transpose2d/col2im.rs:30-209]()

---

## Depthwise Convolution

Depthwise convolutions are a special case of grouped convolutions where the number of groups equals the number of input channels. Each input channel is convolved with its own filter.

- `conv_depthwise` handles 2D depthwise convolutions [crates/burn-cubecl/src/kernel/conv/forward/depthwise.rs]().
- It checks for constraints and conditions, falling back to `conv_direct` for unsupported configurations or large filters [crates/burn-cubecl/src/kernel/conv/forward/depthwise.rs]().
- The `launch_depthwise` function from `cubek` is used for the actual computation, taking a `DepthwiseStrategy` to optimize tiling [crates/burn-cubecl/src/kernel/conv/forward/depthwise.rs]().

Sources:  
[crates/burn-cubecl/src/kernel/conv/forward/depthwise.rs]()

---

## Deformable Convolution

Deformable convolutions dynamically calculate sampling locations using learned offset and mask tensors.

- The backward pass is orchestrated by `deform_conv2d_backward` [crates/burn-cubecl/src/kernel/conv/deform_conv_transpose2d.rs:40-122]().
- Weight gradients are computed via `compute_weight_grad` using `deform_im2col` and `matmul` [crates/burn-cubecl/src/kernel/conv/deform_conv_transpose2d.rs:124-158]().
- Input, offset, and mask gradients are computed via `backward_gradient_inputs` [crates/burn-cubecl/src/kernel/conv/deform_conv_transpose2d.rs:162-210]().

Sources:  
[crates/burn-cubecl/src/kernel/conv/deform_conv_transpose2d.rs:40-210]()

---

## Pooling Kernels

Pooling operations such as max pooling and average pooling reduce spatial dimensions by aggregating neighborhood values.

- Implemented in `crates/burn-cubecl/src/kernel/pool/base.rs`, functions like `max_pool2d`, `max_pool2d_with_indices`, and `avg_pool2d` permute input tensors to NHWC layout, align memory via `into_contiguous_aligned`, and invoke underlying `cubek` pool primitives [crates/burn-cubecl/src/kernel/pool/base.rs:18-226]().
- Backward passes (`max_pool2d_with_indices_backward`, `avg_pool2d_backward`) propagate gradients back through recorded indices or spatial windows [crates/burn-cubecl/src/kernel/pool/base.rs:133-177]().
- 3D pooling operations are also supported, such as `max_pool3d` and `avg_pool3d` [crates/burn-cubecl/src/kernel/pool/max_pool3d.rs](), [crates/burn-cubecl/src/kernel/pool/avg_pool3d.rs]().

Sources:  
[crates/burn-cubecl/src/kernel/pool/base.rs:1-446]()

---

## Interpolation Kernels

Interpolation handles spatial resizing using modes such as nearest neighbor, bilinear, bicubic, and Lanczos3 [crates/burn-cubecl/src/kernel/interpolate/base.rs:47-142]().

- `interpolate` dispatches between fixed strategies and runtime autotuning (`interpolate_autotune`) [crates/burn-cubecl/src/kernel/interpolate/base.rs:48-61]().
- Execution permutes input to NHWC, allocates tensors, invokes `cubek_interpolate`, and permutes back to NCHW [crates/burn-cubecl/src/kernel/interpolate/base.rs:65-94]().
- Backward passes support nearest and bilinear modes via `interpolate_backward` [crates/burn-cubecl/src/kernel/interpolate/base.rs:99-132]().

Diagram: Interpolation Execution Flow (Code Entity Bridge)
```mermaid
graph TD
    subgraph "Public API Entry"
        interpolate["interpolate_fn"]
    end

    subgraph "Strategy Router"
        InterpolateStrategy["InterpolateStrategy::Specific"]
        execute_interpolate["execute_interpolate"]
        interpolate_autotune["interpolate_autotune"]
    end

    subgraph "Low-Level Operations"
        permute_nchw_to_nhwc["permute_nchw_to_nhwc"]
        into_contiguous["into_contiguous"]
        cubek_interpolate["cubek_interpolate"]
        permute_nhwc_to_nchw["permute_nhwc_to_nchw"]
    end

    interpolate --> InterpolateStrategy
    InterpolateStrategy -->|Specific| execute_interpolate
    InterpolateStrategy -->|Autotune| interpolate_autotune

    execute_interpolate --> permute_nchw_to_nhwc
    permute_nchw_to_nhwc --> into_contiguous
    into_contiguous --> cubek_interpolate
    cubek_interpolate --> permute_nhwc_to_nchw

    style interpolate fill:none,stroke:#333,stroke-width:1px
    style execute_interpolate fill:none,stroke:#333,stroke-width:1px
```
Sources:  
[crates/burn-cubecl/src/kernel/interpolate/base.rs:48-132](),  
[crates/burn-cubecl/src/kernel/interpolate/tune.rs:47-70]()

---

## Grid Sample Kernels

Grid sampling is a spatial transformer operation that samples input features at locations specified by a grid.

- The `grid_sample` function in `crates/burn-cubecl/src/kernel/grid_sample/base.rs` orchestrates the operation.
- It supports bilinear interpolation for sampling [crates/burn-cubecl/src/kernel/grid_sample/bilinear.rs]().
- The implementation handles different padding modes and alignment options.

Sources:  
[crates/burn-cubecl/src/kernel/grid_sample/base.rs](),  
[crates/burn-cubecl/src/kernel/grid_sample/bilinear.rs]()

---

