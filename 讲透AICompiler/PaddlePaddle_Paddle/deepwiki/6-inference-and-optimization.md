<!-- source: DeepWiki mcp.deepwiki.com · repo PaddlePaddle/Paddle · page 6 Inference and Optimization · fetched 2026-11-17 -->

# Inference and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [paddle/cinn/hlir/dialect/operator/transforms/add_cinn_pass.cc](paddle/cinn/hlir/dialect/operator/transforms/add_cinn_pass.cc)
- [paddle/cinn/hlir/dialect/operator/transforms/add_cinn_pass.h](paddle/cinn/hlir/dialect/operator/transforms/add_cinn_pass.h)
- [paddle/cinn/hlir/dialect/operator/transforms/check_infer_symbolic_pass.cc](paddle/cinn/hlir/dialect/operator/transforms/check_infer_symbolic_pass.cc)
- [paddle/cinn/hlir/dialect/operator/transforms/check_infer_symbolic_util.cc](paddle/cinn/hlir/dialect/operator/transforms/check_infer_symbolic_util.cc)
- [paddle/cinn/hlir/dialect/operator/transforms/fuse_shape_ops_into_generate_shape_op_pass.cc](paddle/cinn/hlir/dialect/operator/transforms/fuse_shape_ops_into_generate_shape_op_pass.cc)
- [paddle/cinn/hlir/dialect/operator/transforms/group_merge/convert_dynamic_to_static_dim_pass.cc](paddle/cinn/hlir/dialect/operator/transforms/group_merge/convert_dynamic_to_static_dim_pass.cc)
- [paddle/cinn/hlir/dialect/operator/transforms/group_merge/convert_static_dim_to_dynamic_pass.cc](paddle/cinn/hlir/dialect/operator/transforms/group_merge/convert_static_dim_to_dynamic_pass.cc)
- [paddle/cinn/hlir/dialect/operator/transforms/group_merge/simplify_dim_expr_pass.cc](paddle/cinn/hlir/dialect/operator/transforms/group_merge/simplify_dim_expr_pass.cc)
- [paddle/cinn/hlir/dialect/operator/transforms/group_merge/simplify_dim_expr_pass.h](paddle/cinn/hlir/dialect/operator/transforms/group_merge/simplify_dim_expr_pass.h)
- [paddle/cinn/hlir/dialect/operator/transforms/lowering_pass/collect_sym_expr.cc](paddle/cinn/hlir/dialect/operator/transforms/lowering_pass/collect_sym_expr.cc)
- [paddle/cinn/hlir/dialect/operator/transforms/lowering_pass/collect_sym_expr.h](paddle/cinn/hlir/dialect/operator/transforms/lowering_pass/collect_sym_expr.h)
- [paddle/cinn/hlir/dialect/operator/transforms/split_generate_shape_into_shape_ops_pass.cc](paddle/cinn/hlir/dialect/operator/transforms/split_generate_shape_into_shape_ops_pass.cc)
- [paddle/common/flags.cc](paddle/common/flags.cc)
- [paddle/common/union_find_set.h](paddle/common/union_find_set.h)
- [paddle/fluid/framework/ir/CMakeLists.txt](paddle/fluid/framework/ir/CMakeLists.txt)
- [paddle/fluid/framework/ir/pass.cc](paddle/fluid/framework/ir/pass.cc)
- [paddle/fluid/inference/analysis/argument.h](paddle/fluid/inference/analysis/argument.h)
- [paddle/fluid/inference/analysis/ir_pass_manager.cc](paddle/fluid/inference/analysis/ir_pass_manager.cc)
- [paddle/fluid/inference/analysis/ir_passes/tensorrt_subgraph_pass.cc](paddle/fluid/inference/analysis/ir_passes/tensorrt_subgraph_pass.cc)
- [paddle/fluid/inference/api/analysis_config.cc](paddle/fluid/inference/api/analysis_config.cc)
- [paddle/fluid/inference/api/analysis_predictor.cc](paddle/fluid/inference/api/analysis_predictor.cc)
- [paddle/fluid/inference/api/paddle_analysis_config.h](paddle/fluid/inference/api/paddle_analysis_config.h)
- [paddle/fluid/inference/api/paddle_pass_builder.cc](paddle/fluid/inference/api/paddle_pass_builder.cc)
- [paddle/fluid/inference/api/paddle_pass_builder.h](paddle/fluid/inference/api/paddle_pass_builder.h)
- [paddle/fluid/inference/capi/paddle_c_api.h](paddle/fluid/inference/capi/paddle_c_api.h)
- [paddle/fluid/inference/capi/pd_config.cc](paddle/fluid/inference/capi/pd_config.cc)
- [paddle/fluid/inference/capi_exp/pd_config.cc](paddle/fluid/inference/capi_exp/pd_config.cc)
- [paddle/fluid/inference/capi_exp/pd_config.h](paddle/fluid/inference/capi_exp/pd_config.h)
- [paddle/fluid/inference/goapi/config.go](paddle/fluid/inference/goapi/config.go)
- [paddle/fluid/inference/goapi/config_test.go](paddle/fluid/inference/goapi/config_test.go)
- [paddle/fluid/inference/tensorrt/plugin/pool3d_op_plugin.cu](paddle/fluid/inference/tensorrt/plugin/pool3d_op_plugin.cu)
- [paddle/fluid/inference/tensorrt/plugin/pool3d_op_plugin.h](paddle/fluid/inference/tensorrt/plugin/pool3d_op_plugin.h)
- [paddle/fluid/pir/dialect/operator/utils/shape_analysis_utils.cc](paddle/fluid/pir/dialect/operator/utils/shape_analysis_utils.cc)
- [paddle/fluid/pir/transforms/onednn/operator_reshape_onednn_fuse_pass.cc](paddle/fluid/pir/transforms/onednn/operator_reshape_onednn_fuse_pass.cc)
- [paddle/fluid/pir/transforms/onednn/operator_reshape_onednn_fuse_pass.h](paddle/fluid/pir/transforms/onednn/operator_reshape_onednn_fuse_pass.h)
- [paddle/fluid/pir/transforms/passes.h](paddle/fluid/pir/transforms/passes.h)
- [paddle/fluid/pir/transforms/tensorrt/trt_op_marker_pass.cc](paddle/fluid/pir/transforms/tensorrt/trt_op_marker_pass.cc)
- [paddle/fluid/pybind/inference_api.cc](paddle/fluid/pybind/inference_api.cc)
- [paddle/phi/backends/xpu/xpu2_op_list.cc](paddle/phi/backends/xpu/xpu2_op_list.cc)
- [paddle/phi/infermeta/fusion.cc](paddle/phi/infermeta/fusion.cc)
- [paddle/phi/infermeta/fusion.h](paddle/phi/infermeta/fusion.h)
- [paddle/phi/kernels/funcs/multinomial_kernel_helper.h](paddle/phi/kernels/funcs/multinomial_kernel_helper.h)
- [paddle/phi/kernels/xpu/multinomial_kernel.cc](paddle/phi/kernels/xpu/multinomial_kernel.cc)
- [paddle/phi/ops/yaml/fused_ops.yaml](paddle/phi/ops/yaml/fused_ops.yaml)
- [paddle/pir/include/dialect/shape/utils/constraints_manager.h](paddle/pir/include/dialect/shape/utils/constraints_manager.h)
- [paddle/pir/include/dialect/shape/utils/dim_expr.h](paddle/pir/include/dialect/shape/utils/dim_expr.h)
- [paddle/pir/include/dialect/shape/utils/dim_expr_builder.h](paddle/pir/include/dialect/shape/utils/dim_expr_builder.h)
- [paddle/pir/include/dialect/shape/utils/dim_expr_util.h](paddle/pir/include/dialect/shape/utils/dim_expr_util.h)
- [paddle/pir/include/dialect/shape/utils/shape_analysis.h](paddle/pir/include/dialect/shape/utils/shape_analysis.h)
- [paddle/pir/include/dialect/shape/utils/shape_or_data_expr.h](paddle/pir/include/dialect/shape/utils/shape_or_data_expr.h)
- [paddle/pir/src/dialect/shape/transforms/shape_optimization_pass.cc](paddle/pir/src/dialect/shape/transforms/shape_optimization_pass.cc)
- [paddle/pir/src/dialect/shape/utils/constraints_manager.cc](paddle/pir/src/dialect/shape/utils/constraints_manager.cc)
- [paddle/pir/src/dialect/shape/utils/dim_expr.cc](paddle/pir/src/dialect/shape/utils/dim_expr.cc)
- [paddle/pir/src/dialect/shape/utils/dim_expr_builder.cc](paddle/pir/src/dialect/shape/utils/dim_expr_builder.cc)
- [paddle/pir/src/dialect/shape/utils/dim_expr_util.cc](paddle/pir/src/dialect/shape/utils/dim_expr_util.cc)
- [paddle/pir/src/dialect/shape/utils/shape_analysis.cc](paddle/pir/src/dialect/shape/utils/shape_analysis.cc)
- [paddle/pir/src/dialect/shape/utils/shape_or_data_expr.cc](paddle/pir/src/dialect/shape/utils/shape_or_data_expr.cc)
- [python/paddle/tensorrt/__init__.py](python/paddle/tensorrt/__init__.py)
- [python/paddle/tensorrt/converter.py](python/paddle/tensorrt/converter.py)
- [python/paddle/tensorrt/converter_utils.py](python/paddle/tensorrt/converter_utils.py)
- [python/paddle/tensorrt/export.py](python/paddle/tensorrt/export.py)
- [python/paddle/tensorrt/impls/activation.py](python/paddle/tensorrt/impls/activation.py)
- [python/paddle/tensorrt/impls/common.py](python/paddle/tensorrt/impls/common.py)
- [python/paddle/tensorrt/impls/conv.py](python/paddle/tensorrt/impls/conv.py)
- [python/paddle/tensorrt/impls/creation.py](python/paddle/tensorrt/impls/creation.py)
- [python/paddle/tensorrt/impls/linalg.py](python/paddle/tensorrt/impls/linalg.py)
- [python/paddle/tensorrt/impls/manipulation.py](python/paddle/tensorrt/impls/manipulation.py)
- [python/paddle/tensorrt/impls/math.py](python/paddle/tensorrt/impls/math.py)
- [python/paddle/tensorrt/impls/norm.py](python/paddle/tensorrt/impls/norm.py)
- [python/paddle/tensorrt/impls/ops.py](python/paddle/tensorrt/impls/ops.py)
- [python/paddle/tensorrt/impls/others.py](python/paddle/tensorrt/impls/others.py)
- [python/paddle/tensorrt/impls/pooling.py](python/paddle/tensorrt/impls/pooling.py)
- [python/paddle/tensorrt/impls/search.py](python/paddle/tensorrt/impls/search.py)
- [python/paddle/tensorrt/util.py](python/paddle/tensorrt/util.py)
- [test/cpp/inference/api/analyzer_capi_exp_pd_config_tester.cc](test/cpp/inference/api/analyzer_capi_exp_pd_config_tester.cc)
- [test/cpp/inference/api/analyzer_capi_exp_tester.cc](test/cpp/inference/api/analyzer_capi_exp_tester.cc)
- [test/cpp/pir/shape_dialect/CMakeLists.txt](test/cpp/pir/shape_dialect/CMakeLists.txt)
- [test/cpp/pir/shape_dialect/constraints_manager_test.cc](test/cpp/pir/shape_dialect/constraints_manager_test.cc)
- [test/cpp/pir/shape_dialect/dim_expr_util_test.cc](test/cpp/pir/shape_dialect/dim_expr_util_test.cc)
- [test/cpp/pir/shape_dialect/simplify_dim_expr_test.cc](test/cpp/pir/shape_dialect/simplify_dim_expr_test.cc)
- [test/cpp/pir/shape_dialect/symbol_dim_expr_test.cc](test/cpp/pir/shape_dialect/symbol_dim_expr_test.cc)
- [test/ir/pir/cinn/sub_graphs/test_sub_graph_19.py](test/ir/pir/cinn/sub_graphs/test_sub_graph_19.py)
- [test/ir/pir/cinn/symbolic/test_check_infer_symbolic.py](test/ir/pir/cinn/symbolic/test_check_infer_symbolic.py)
- [test/ir/pir/cinn/symbolic/test_cinn_reduce_symbolic_demo.py](test/ir/pir/cinn/symbolic/test_cinn_reduce_symbolic_demo.py)
- [test/ir/pir/cinn/symbolic/test_cinn_sub_graph_symbolic.py](test/ir/pir/cinn/symbolic/test_cinn_sub_graph_symbolic.py)
- [test/ir/pir/cinn/symbolic/test_dyshape_rms_norm.py](test/ir/pir/cinn/symbolic/test_dyshape_rms_norm.py)
- [test/ir/pir/cinn/symbolic/test_sub_graph_for_backend.py](test/ir/pir/cinn/symbolic/test_sub_graph_for_backend.py)
- [test/ir/pir/cinn/symbolic/test_sub_graph_for_frontend.py](test/ir/pir/cinn/symbolic/test_sub_graph_for_frontend.py)
- [test/ir/pir/fused_pass/onednn/test_operator_reshape_onednn_fuse_pass.py](test/ir/pir/fused_pass/onednn/test_operator_reshape_onednn_fuse_pass.py)
- [test/tensorrt/CMakeLists.txt](test/tensorrt/CMakeLists.txt)
- [test/tensorrt/get_program.py](test/tensorrt/get_program.py)
- [test/tensorrt/tensorrt_test_base.py](test/tensorrt/tensorrt_test_base.py)
- [test/tensorrt/test_converter_activation.py](test/tensorrt/test_converter_activation.py)
- [test/tensorrt/test_converter_attribute.py](test/tensorrt/test_converter_attribute.py)
- [test/tensorrt/test_converter_common.py](test/tensorrt/test_converter_common.py)
- [test/tensorrt/test_converter_conv.py](test/tensorrt/test_converter_conv.py)
- [test/tensorrt/test_converter_creation.py](test/tensorrt/test_converter_creation.py)
- [test/tensorrt/test_converter_input.py](test/tensorrt/test_converter_input.py)
- [test/tensorrt/test_converter_manipulation.py](test/tensorrt/test_converter_manipulation.py)
- [test/tensorrt/test_converter_math.py](test/tensorrt/test_converter_math.py)
- [test/tensorrt/test_converter_model_bert.py](test/tensorrt/test_converter_model_bert.py)
- [test/tensorrt/test_converter_model_dummy.py](test/tensorrt/test_converter_model_dummy.py)
- [test/tensorrt/test_converter_model_resnet50.py](test/tensorrt/test_converter_model_resnet50.py)
- [test/tensorrt/test_converter_norm.py](test/tensorrt/test_converter_norm.py)
- [test/tensorrt/test_converter_ops.py](test/tensorrt/test_converter_ops.py)
- [test/tensorrt/test_converter_others.py](test/tensorrt/test_converter_others.py)
- [test/tensorrt/test_converter_pooling.py](test/tensorrt/test_converter_pooling.py)
- [test/tensorrt/test_converter_search.py](test/tensorrt/test_converter_search.py)
- [test/tensorrt/test_export.py](test/tensorrt/test_export.py)
- [test/xpu/test_multinomial_op_xpu.py](test/xpu/test_multinomial_op_xpu.py)

</details>



## Purpose and Scope

This document covers PaddlePaddle's inference and optimization systems, which are responsible for deploying trained models with maximum performance. The inference system takes a trained model and applies a series of graph optimizations, operator fusions, and backend-specific optimizations to minimize latency and maximize throughput during inference.

For information about training execution modes, see [Execution Modes](#4). For distributed training, see [Distributed Training](#5).

## Overview

The PaddlePaddle inference pipeline transforms a trained model through multiple optimization stages before execution:

```mermaid
graph LR
    Model["Trained Model<br/>(PIR Program)"]
    Predictor["AnalysisPredictor<br/>Load & Configure"]
    IRPasses["IR Optimization<br/>Fusion, Memory Planning"]
    Backend["Backend Offloading<br/>TensorRT, OneDNN, CINN"]
    Execute["Optimized Execution<br/>Hardware Kernels"]
    
    Model --> Predictor
    Predictor --> IRPasses
    IRPasses --> Backend
    Backend --> Execute
```

**Inference Pipeline Stages:**

| Stage | Purpose | Key Components |
|-------|---------|----------------|
| Model Loading | Load saved model parameters and program | `AnalysisPredictor`, `AnalysisConfig` |
| IR Optimization | Apply graph-level optimizations | Pass system, fusion passes |
| Precision Conversion | Convert to lower precision (FP16, INT8) | Auto mixed precision pass |
| Backend Offloading | Offload subgraphs to specialized backends | TensorRT, OneDNN, CINN |
| Execution | Run optimized kernels on hardware | Executor, kernel implementations |

Sources: [paddle/fluid/inference/api/analysis_predictor.cc:379-584](), [Diagram 3 from high-level architecture]()

## Inference Predictor API

The `AnalysisPredictor` class is the main entry point for inference in PaddlePaddle. It manages model loading, optimization, and execution.

```mermaid
graph TB
    subgraph "AnalysisPredictor Initialization"
        Config["AnalysisConfig<br/>Configuration settings"]
        Init["Init()<br/>Prepare predictor"]
        LoadModel["PrepareProgram()<br/>Load model or PIR"]
        CreateExec["CreateExecutor()<br/>Initialize executor"]
        PrepExec["PrepareExecutor()<br/>Setup execution"]
    end
    
    subgraph "Optimization Phase"
        OptimPIR["OptimizeInferencePirProgram()<br/>Apply PIR passes"]
        Passes["Pass System<br/>Fusion, quantization, layout"]
    end
    
    subgraph "Execution Phase"
        Run["Run()<br/>Execute inference"]
        FeedFetch["PrepareFeedFetch()<br/>Handle inputs/outputs"]
        Executor["Executor/Interpreter<br/>Run kernels"]
    end
    
    Config --> Init
    Init --> LoadModel
    LoadModel --> CreateExec
    CreateExec --> OptimPIR
    OptimPIR --> Passes
    Passes --> PrepExec
    PrepExec --> FeedFetch
    FeedFetch --> Run
    Run --> Executor
```

**Key Classes and Methods:**

| Class/Method | Purpose | Location |
|--------------|---------|----------|
| `AnalysisPredictor` | Main predictor class | [paddle/fluid/inference/api/analysis_predictor.cc:379-430]() |
| `AnalysisConfig` | Configuration for inference | [paddle/fluid/inference/api/paddle_analysis_config.h]() |
| `Init()` | Initialize predictor with configuration | [paddle/fluid/inference/api/analysis_predictor.cc:431-584]() |
| `Run()` | Execute inference on inputs | [paddle/fluid/inference/api/analysis_predictor.cc]() |
| `OptimizeInferencePirProgram()` | Apply optimization passes | [paddle/fluid/inference/api/analysis_predictor.cc:848-1102]() |

**Initialization Flow:**

1. **Configuration** - Create `AnalysisConfig` and set options:
   - Model paths (`SetModel()`, `SetProgFile()`)
   - Device placement (CPU, GPU, XPU)
   - Precision mode (FP32, FP16, INT8)
   - Backend enablement (TensorRT, OneDNN)
   - Memory optimizations

2. **Model Loading** - Load model based on format:
   - PIR format (`.json` files): `PreparePirProgram()` [paddle/fluid/inference/api/analysis_predictor.cc:1104-1233]()
   - Legacy format: `PrepareProgram()` [paddle/fluid/inference/api/analysis_predictor.cc:1235-1489]()

3. **Optimization** - Apply IR passes based on configuration:
   - Operator fusion passes
   - Memory optimization passes
   - Precision conversion passes
   - Backend-specific passes

4. **Executor Setup** - Create executor for running optimized program

Sources: [paddle/fluid/inference/api/analysis_predictor.cc:379-1489](), [paddle/fluid/inference/api/paddle_analysis_config.h]()

## IR Optimization Passes

PaddlePaddle applies a sequence of optimization passes to transform the inference graph. The pass system is managed by `PaddlePassBuilder` and its subclasses.

```mermaid
graph TB
    subgraph "Pass Categories"
        OpFusion["Operator Fusion<br/>conv_bn_fuse_pass<br/>fc_fuse_pass<br/>multihead_matmul_fuse"]
        MemOpt["Memory Optimization<br/>memory_optimize_pass<br/>inplace_pass"]
        PrecConv["Precision Conversion<br/>auto_mixed_precision_pass<br/>quant/dequant passes"]
        Layout["Layout Optimization<br/>transfer_layout_pass<br/>auto_layout_pass"]
        Backend["Backend-Specific<br/>tensorrt_subgraph_pass<br/>onednn_placement_pass"]
    end
    
    Program["Input Program"] --> OpFusion
    OpFusion --> MemOpt
    MemOpt --> PrecConv
    PrecConv --> Layout
    Layout --> Backend
    Backend --> Optimized["Optimized Program"]
```

**Common Optimization Passes:**

| Pass Name | Purpose | When Applied |
|-----------|---------|--------------|
| `conv_bn_fuse_pass` | Fuse Conv2D + BatchNorm | Always for CNN models |
| `fc_fuse_pass` | Fuse Matmul + Add into FC | Always for dense layers |
| `multihead_matmul_fuse_pass_v2` | Fuse multi-head attention | Transformer models |
| `auto_mixed_precision_pass` | Convert to FP16/BF16 | When precision mode enabled |
| `tensorrt_subgraph_pass` | Offload to TensorRT | When TensorRT enabled |
| `constant_folding_pass` | Compute constant expressions | Always |
| `inplace_pass` | Reduce memory copies | When memory optimization enabled |
| `transfer_layout_pass` | Optimize data layout | GPU inference |

**Pass Application Strategy:**

The pass pipeline varies by backend and configuration. Key pass sequences include:

1. **GPU Strategy** (`GpuPassStrategy`):
   ```
   map_op_to_another_pass → simplify_with_basic_ops_pass → 
   conv_bn_fuse_pass → multihead_matmul_fuse_pass_v2 → 
   fc_fuse_pass → transfer_layout_pass → auto_mixed_precision_pass
   ```
   [paddle/fluid/inference/api/paddle_pass_builder.cc:253-305]()

2. **CPU Strategy** (`CpuPassStrategy`):
   ```
   layer_norm_fuse_pass → fc_lstm_fuse_pass → 
   fc_gru_fuse_pass → conv_bn_fuse_pass → 
   matmul_v2_scale_fuse_pass
   ```
   [paddle/fluid/inference/api/paddle_pass_builder.cc:346-352]()

3. **TensorRT Strategy** (`kTRTSubgraphPasses`):
   ```
   quant_conv2d_dequant_fuse_pass → 
   trt_embedding_eltwise_layernorm_fuse_pass → 
   trt_multihead_matmul_fuse_pass_v2 → 
   tensorrt_subgraph_pass → auto_mixed_precision_pass
   ```
   [paddle/fluid/inference/api/paddle_pass_builder.cc:92-167]()

Sources: [paddle/fluid/inference/api/paddle_pass_builder.cc:33-502](), [paddle/fluid/pir/transforms/passes.h:1-116](), [paddle/fluid/inference/api/analysis_predictor.cc:848-1102]()

## Backend Integration

PaddlePaddle supports multiple inference backends for hardware-specific optimizations:

```mermaid
graph TB
    subgraph "Backend Selection"
        Config["AnalysisConfig"]
        TRT["EnableTensorRT()"]
        OneDNN["EnableONEDNN()"]
        CINN["EnableCINN()"]
    end
    
    subgraph "TensorRT Path"
        TRTMarker["trt_op_marker_pass<br/>Mark TRT-compatible ops"]
        TRTExtract["trt_sub_graph_extract_pass<br/>Extract subgraphs"]
        TRTConvert["TensorRT Converter<br/>Convert to TRT layers"]
        TRTEngine["TensorRT Engine<br/>Optimized execution"]
    end
    
    subgraph "OneDNN Path"
        OneDNNPlace["onednn_placement_pass<br/>Mark OneDNN ops"]
        OneDNNFuse["OneDNN fusion passes<br/>conv_bias, fc_act"]
        OneDNNExec["OneDNN Kernels<br/>CPU-optimized execution"]
    end
    
    subgraph "CINN Path"
        CINNGroup["BuildCinnPass<br/>Create fusion groups"]
        CINNLower["LowerCinnFusionOp<br/>Generate code"]
        CINNCompile["JIT Compilation<br/>Runtime code generation"]
    end
    
    Config --> TRT
    Config --> OneDNN
    Config --> CINN
    
    TRT --> TRTMarker
    TRTMarker --> TRTExtract
    TRTExtract --> TRTConvert
    TRTConvert --> TRTEngine
    
    OneDNN --> OneDNNPlace
    OneDNNPlace --> OneDNNFuse
    OneDNNFuse --> OneDNNExec
    
    CINN --> CINNGroup
    CINNGroup --> CINNLower
    CINNLower --> CINNCompile
```

### TensorRT Integration

TensorRT integration provides GPU acceleration through NVIDIA's inference optimizer. The integration involves three main steps:

**1. Operation Marking** - Identify TensorRT-compatible operations:

The `trt_op_marker_pass` analyzes each operation and sets the `can_run_trt` attribute if the operation is supported by TensorRT. Operation patterns check data types, shapes, and attributes:

```mermaid
graph LR
    Op["Operation"] --> Check{"TensorRT<br/>Compatible?"}
    Check -->|Yes| Mark["Set can_run_trt=true"]
    Check -->|No| Skip["Leave in PaddlePaddle"]
    Mark --> TRTSubgraph["TensorRT Subgraph"]
    Skip --> PDSubgraph["PaddlePaddle Subgraph"]
```

Key compatibility checks include:
- Data type support (FP32, FP16, INT8, BOOL)
- Shape constraints (no 0-dim tensors for TRT < 8.6)
- Attribute requirements (pooling types, padding modes)

[paddle/fluid/pir/transforms/tensorrt/trt_op_marker_pass.cc:31-1274]()

**2. Subgraph Extraction** - Group compatible operations:

The `trt_sub_graph_extract_pass` groups consecutive TensorRT-compatible operations into subgraphs. Each subgraph becomes a single `tensorrt_engine` operation in the final program.

**3. Operator Conversion** - Convert PaddlePaddle ops to TensorRT layers:

The `PaddleToTensorRTConverter` class converts each PaddlePaddle operation in a subgraph to corresponding TensorRT layers:

| PaddlePaddle Op | TensorRT Layer | Converter Location |
|-----------------|----------------|-------------------|
| `pd_op.conv2d` | `IConvolutionLayer` | [python/paddle/tensorrt/impls/conv.py]() |
| `pd_op.matmul` | `IMatrixMultiplyLayer` | [python/paddle/tensorrt/impls/linalg.py]() |
| `pd_op.relu` | `IActivationLayer` | [python/paddle/tensorrt/impls/activation.py]() |
| `pd_op.batch_norm` | `IScaleLayer` | [python/paddle/tensorrt/impls/norm.py]() |
| `pd_op.reshape` | `IShuffleLayer` | [python/paddle/tensorrt/impls/manipulation.py]() |

The converter maintains:
- **Value mapping** - Maps PIR values to TensorRT ITensors
- **Weight management** - Handles model parameters as TensorRT Weights
- **Shape inference** - Tracks dynamic shapes through the network
- **Optimization profiles** - Configures min/opt/max shapes for dynamic inputs

[python/paddle/tensorrt/converter.py:72-464]()

### OneDNN Integration

OneDNN (formerly MKL-DNN) provides CPU optimizations through Intel's Deep Neural Network Library:

**Placement Pass** - `onednn_placement_pass` marks operations for OneDNN execution
[paddle/fluid/inference/api/paddle_pass_builder.cc:362-404]()

**Fusion Passes** - OneDNN-specific fusion passes:
- `conv_bias_onednn_fuse_pass` - Fuse Conv + Bias
- `fc_onednn_pass` - Optimize fully connected layers
- `matmul_elementwise_add_onednn_fuse_pass` - Fuse Matmul + Add
- `batch_norm_act_fuse_pass` - Fuse BatchNorm + Activation

**Kernel Execution** - OneDNN kernels provide optimized CPU implementations with:
- Vectorization (AVX-512, AVX2)
- Cache optimization
- Thread parallelism

Sources: [paddle/fluid/inference/api/paddle_pass_builder.cc:346-434](), [paddle/fluid/pir/transforms/passes.h:58-95]()

### CINN Compiler

CINN (Compiler for INference and Neural networks) provides just-in-time compilation for generating optimized kernels:

```mermaid
graph TB
    subgraph "CINN Compilation Pipeline"
        Input["PIR Program"] --> PreProcess["Preprocessing<br/>PdOpToCinnOp"]
        PreProcess --> BuildGroup["Build Groups<br/>BuildCinnPass"]
        BuildGroup --> ShapeOpt["Shape Optimization<br/>FuseShapeOps"]
        ShapeOpt --> Cluster["Group Clustering<br/>CinnGroupCluster"]
        Cluster --> Lower["Lowering<br/>LowerCinnFusionOp"]
        Lower --> CodeGen["Code Generation<br/>C++ Kernel Code"]
        CodeGen --> JIT["JIT Compilation<br/>Runtime compilation"]
        JIT --> Execute["Kernel Execution"]
    end
    
    subgraph "Dynamic Shape Handling"
        SymShape["Symbolic Shape<br/>Analysis"]
        GenShape["GenerateShapeOp<br/>Fused shape computation"]
        ShapeOpt --> GenShape
        SymShape --> GenShape
    end
```

**CINN Pass Pipeline:**

The CINN compilation process applies multiple transformation passes:

1. **Preprocessing** (`ApplyPdToCinnPass`):
   - Convert PaddlePaddle ops to CINN ops
   - Apply fusion passes (gemm_epilogue, parallel_matmul)
   - Remove unnecessary operations
   [paddle/cinn/hlir/dialect/operator/transforms/add_cinn_pass.cc:132-164]()

2. **Group Building** (`ApplyBuildGroupOpPass`):
   - Identify fusible operation clusters
   - Create `GroupOp` regions for each cluster
   [paddle/cinn/hlir/dialect/operator/transforms/add_cinn_pass.cc:183-193]()

3. **Shape Optimization** (`ApplyGroupOpPass`):
   - Fuse shape operations into `GenerateShapeOp`
   - Handle dynamic shapes efficiently
   - Move shape ops to prologue
   [paddle/cinn/hlir/dialect/operator/transforms/add_cinn_pass.cc:195-214]()

4. **Clustering** (`ApplyDivideGroupOpToFusionOpPass`):
   - Merge compatible groups
   - Create `FusionOp` for code generation
   - Apply fallback for unsupported ops
   [paddle/cinn/hlir/dialect/operator/transforms/add_cinn_pass.cc:216-229]()

5. **Lowering** (`ApplyCinnLowerPass`):
   - Convert `FusionOp` to generated code
   - Apply symbolic simplification
   - Generate kernel functions
   [paddle/cinn/hlir/dialect/operator/transforms/add_cinn_pass.cc:269-309]()

**Shape Operation Fusion:**

CINN optimizes dynamic shape handling by fusing multiple shape-related operations (`pd_op.shape`, `pd_op.slice`, arithmetic ops) into a single `cinn_op.generate_shape` operation. This reduces overhead from querying shapes at runtime.

[paddle/cinn/hlir/dialect/operator/transforms/fuse_shape_ops_into_generate_shape_op_pass.cc]()

Sources: [paddle/cinn/hlir/dialect/operator/transforms/add_cinn_pass.cc:85-388](), [paddle/fluid/inference/api/analysis_predictor.cc:896-1102]()

## Precision Optimization

PaddlePaddle supports multiple precision modes for inference to balance accuracy and performance:

| Precision Mode | Data Type | Use Case | Relative Speed |
|----------------|-----------|----------|----------------|
| FP32 | 32-bit float | Default, highest accuracy | 1x (baseline) |
| FP16 | 16-bit float | GPU inference, good accuracy | 2-3x |
| BF16 | bfloat16 | Training-like range, CPU/GPU | 2x |
| INT8 | 8-bit integer | Quantized inference, fast | 3-4x |

**Auto Mixed Precision Pass:**

The `auto_mixed_precision_pass` automatically converts operations to lower precision while maintaining accuracy:

```mermaid
graph LR
    Analyze["Analyze Operations<br/>Identify conversion candidates"]
    WhiteList["White List<br/>Safe to convert"]
    BlackList["Black List<br/>Keep in FP32"]
    Convert["Insert Cast Ops<br/>FP32 ↔ FP16"]
    
    Analyze --> WhiteList
    Analyze --> BlackList
    WhiteList --> Convert
    BlackList --> Convert
```

Operations are categorized:
- **White list**: Convolution, matrix multiplication, linear layers
- **Black list**: Softmax, layer normalization, loss functions
- **Gray list**: Context-dependent operations

The pass inserts `cast` operations to convert between precisions as needed.

[paddle/fluid/pir/transforms/general/auto_mixed_precision_pass.h](), [paddle/fluid/inference/api/analysis_predictor.cc:872-894]()

**Quantization:**

INT8 quantization uses calibration data to determine scale factors for weights and activations:
- `quant_conv2d_dequant_fuse_pass` - Fuse quantization/dequantization into conv
- `delete_quant_dequant_linear_op_pass` - Remove redundant quant/dequant ops
- `add_support_int8_pass` - Mark INT8 support

Sources: [paddle/fluid/inference/api/paddle_pass_builder.cc:172-213](), [paddle/fluid/pir/transforms/general/auto_mixed_precision_pass.h]()

## Configuration and Flags

Inference behavior is controlled through `AnalysisConfig` and runtime flags:

**Key Configuration Methods:**

| Method | Purpose | Example Usage |
|--------|---------|---------------|
| `SetModel()` | Set model and params paths | `config.SetModel("model.pdmodel", "model.pdiparams")` |
| `EnableUseGpu()` | Enable GPU inference | `config.EnableUseGpu(memory_mb, device_id)` |
| `EnableTensorRtEngine()` | Enable TensorRT | `config.EnableTensorRtEngine(workspace_size, max_batch, min_subgraph, precision, use_static, use_calib)` |
| `EnableMKLDNN()` | Enable OneDNN | `config.EnableMKLDNN()` |
| `SwitchIrOptim()` | Enable/disable IR optimization | `config.SwitchIrOptim(true)` |
| `EnableMemoryOptim()` | Enable memory optimization | `config.EnableMemoryOptim()` |
| `DeletePass()` | Disable specific pass | `config.DeletePass("conv_bn_fuse_pass")` |

**Important Runtime Flags:**

| Flag | Purpose | Default |
|------|---------|---------|
| `FLAGS_allocator_strategy` | Memory allocation strategy | `"auto_growth"` |
| `FLAGS_fraction_of_gpu_memory_to_use` | GPU memory fraction | `0.92` |
| `FLAGS_eager_delete_tensor_gb` | Garbage collection threshold | `0.0` |
| `FLAGS_check_nan_inf` | Check for NaN/Inf values | `false` |
| `FLAGS_enable_cublas_tensor_op_math` | Use Tensor Cores | `false` |

[paddle/common/flags.cc:31-847]()

**Optimization Presets:**

```mermaid
graph TB
    Config["AnalysisConfig"]
    
    Preset1["GPU + TensorRT<br/>High Performance"]
    Preset2["CPU + OneDNN<br/>x86 Optimized"]
    Preset3["XPU<br/>Kunlun Accelerator"]
    
    Config --> Preset1
    Config --> Preset2
    Config --> Preset3
    
    Preset1 --> P1A["EnableUseGpu()"]
    Preset1 --> P1B["EnableTensorRtEngine()"]
    Preset1 --> P1C["Enable FP16/INT8"]
    
    Preset2 --> P2A["DisableGpu()"]
    Preset2 --> P2B["EnableMKLDNN()"]
    Preset2 --> P2C["SetCpuMathLibraryNumThreads()"]
    
    Preset3 --> P3A["EnableXpu()"]
    Preset3 --> P3B["SetXpuDeviceId()"]
    Preset3 --> P3C["SetXpuConfig()"]
```

Sources: [paddle/fluid/inference/api/paddle_analysis_config.h](), [paddle/fluid/inference/api/analysis_config.cc](), [paddle/common/flags.cc]()

## Memory and Performance Optimization

**Memory Optimization Techniques:**

1. **Inplace Operations** - `inplace_pass` reuses memory for operations that don't need to preserve inputs
   [paddle/fluid/pir/transforms/general/inplace_pass.h]()

2. **Memory Planning** - Analyzes tensor lifetimes and reuses memory pools
   [paddle/fluid/inference/analysis/passes/memory_optimize_pass.h]()

3. **Garbage Collection** - Controlled by `FLAGS_eager_delete_tensor_gb`, releases unused tensors
   [paddle/common/flags.cc:394-433]()

4. **Allocator Strategy**:
   - `auto_growth`: Allocate on demand (recommended)
   - `naive_best_fit`: Pre-allocate fixed memory pool
   [paddle/common/flags.cc:481-502]()

**Performance Optimization:**

1. **Operator Fusion** - Reduces kernel launch overhead and memory bandwidth:
   - Vertical fusion: Sequential ops (Conv → BN → ReLU)
   - Horizontal fusion: Parallel ops (Multiple independent computations)

2. **Layout Optimization** - `transfer_layout_pass` minimizes data layout conversions (NCHW ↔ NHWC)
   [paddle/fluid/pir/transforms/general/transfer_layout_pass.h]()

3. **Constant Folding** - `constant_folding_pass` computes constant expressions at compile time
   [paddle/fluid/pir/transforms/general/constant_folding_pass.h]()

4. **Dead Code Elimination** - `dead_code_elimination_pass` removes unused operations
   [paddle/fluid/pir/transforms/general/dead_code_elimination_pass.h]()

Sources: [paddle/fluid/inference/api/analysis_predictor.cc:653-710](), [paddle/common/flags.cc:394-664](), [paddle/fluid/pir/transforms/general/inplace_pass.h]()

---

