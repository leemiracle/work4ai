<!-- source: DeepWiki mcp.deepwiki.com · repo MegEngine/MegEngine · page 5 Optimization · fetched 2026-11-17 -->

# Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dnn/include/megdnn/oprs/linalg.h](dnn/include/megdnn/oprs/linalg.h)
- [dnn/src/common/dot.cpp](dnn/src/common/dot.cpp)
- [src/gopt/impl/folding_conv_dimshuffle.cpp](src/gopt/impl/folding_conv_dimshuffle.cpp)
- [src/gopt/impl/framework.cpp](src/gopt/impl/framework.cpp)
- [src/gopt/impl/inference.cpp](src/gopt/impl/inference.cpp)
- [src/gopt/impl/padding_channel.cpp](src/gopt/impl/padding_channel.cpp)
- [src/gopt/impl/tensor_reformat.cpp](src/gopt/impl/tensor_reformat.cpp)
- [src/gopt/include/megbrain/gopt/framework.h](src/gopt/include/megbrain/gopt/framework.h)
- [src/gopt/include/megbrain/gopt/inference.h](src/gopt/include/megbrain/gopt/inference.h)
- [src/gopt/test/inference.cpp](src/gopt/test/inference.cpp)
- [src/gopt/test/padding_channel.cpp](src/gopt/test/padding_channel.cpp)
- [src/opr/impl/blas.cpp](src/opr/impl/blas.cpp)
- [src/opr/impl/blas.oprdecl](src/opr/impl/blas.oprdecl)
- [src/opr/impl/blas.sereg.h](src/opr/impl/blas.sereg.h)
- [src/opr/impl/dnn/convolution.cpp](src/opr/impl/dnn/convolution.cpp)
- [src/opr/impl/internal/megdnn_opr_wrapper.inl](src/opr/impl/internal/megdnn_opr_wrapper.inl)
- [src/opr/impl/internal/megdnn_opr_wrapper_megdnn_opr_meth_invoker_impl.inl](src/opr/impl/internal/megdnn_opr_wrapper_megdnn_opr_meth_invoker_impl.inl)
- [src/opr/impl/search_policy/algo_chooser.cpp](src/opr/impl/search_policy/algo_chooser.cpp)
- [src/opr/impl/search_policy/workspace_need_limit_getter.inl](src/opr/impl/search_policy/workspace_need_limit_getter.inl)
- [src/opr/include/megbrain/opr/blas.h](src/opr/include/megbrain/opr/blas.h)
- [src/opr/include/megbrain/opr/dnn/convolution.h](src/opr/include/megbrain/opr/dnn/convolution.h)
- [src/opr/include/megbrain/opr/search_policy/algo_chooser.h](src/opr/include/megbrain/opr/search_policy/algo_chooser.h)
- [src/opr/test/algo_chooser.cpp](src/opr/test/algo_chooser.cpp)
- [src/opr/test/blas.cpp](src/opr/test/blas.cpp)
- [src/opr/test/dnn/convolution.cpp](src/opr/test/dnn/convolution.cpp)
- [test/src/helper.cpp](test/src/helper.cpp)
- [test/src/include/megbrain/test/helper.h](test/src/include/megbrain/test/helper.h)

</details>



This page provides a comprehensive overview of MegEngine's optimization system, focusing on how computational graphs are transformed to enhance performance across different hardware platforms. The document covers the architecture of the optimization framework, available optimization passes, algorithm selection mechanisms, and specialized techniques for inference acceleration.

For implementation details of distributed training optimizations, see [Distributed Training](#6). For JIT compilation and tracing, which involve their own optimization techniques, see [JIT and Tracing](#7).

## Graph Optimization Framework

MegEngine's optimization system is built around a flexible graph transformation framework that allows various optimization techniques to be applied as passes over the computational graph.

```mermaid
flowchart TB
    subgraph "Optimization Framework"
        GraphOptimizer["GraphOptimizer<br>Manages optimization process"]
        Pass["Pass<br>Base class for all optimization passes"]
        OptState["OptState<br>Maintains state during optimization"]
        SubGraph["SubGraph<br>Represents graph being optimized"]
        Rewriter["SubGraph::Rewriter<br>Handles var replacements"]
    end

    User["User Model<br>(SymbolVarArray)"] --> GraphOptimizer
    GraphOptimizer --> OptState
    OptState --> SubGraph
    SubGraph --> Rewriter
    Pass --> OptState

    GraphOptimizer --> |"apply()"| OptimizedModel["Optimized Model<br>(SymbolVarArray)"]
```

Sources: [src/gopt/impl/framework.cpp:101-108](), [src/gopt/include/megbrain/gopt/framework.h:41-65](), [src/gopt/include/megbrain/gopt/framework.h:77-111]()

### GraphOptimizer

The `GraphOptimizer` class is the entry point for the optimization process. It manages a collection of passes that are applied sequentially to a computational graph.

```cpp
// Creating and applying a graph optimizer
SymbolVarArray optimize_for_inference(
    const SymbolVarArray& dest_vars, 
    const OptimizeForInferenceOptions& opt) {
    return gopt::GraphOptimizer()
        .add_preset_passes(false, &opt, &dest_vars[0].node()->owner_graph()->options())
        .apply({dest_vars})
        .endpoint_vars();
}
```

Sources: [src/gopt/impl/inference.cpp:101-108]()

### Pass

The `Pass` class is the abstract base class for all optimization passes. Each pass implements a specific transformation on the graph.

```cpp
// Base class for all optimization passes
class Pass {
public:
    virtual const char* name() const = 0;
    virtual void apply(OptState& opt) const = 0;
    virtual ~Pass() = default;
};
```

Passes are responsible for traversing the graph, identifying optimization opportunities, and transforming the graph accordingly.

Sources: [src/gopt/include/megbrain/gopt/framework.h:316-321]()

### OptState

The `OptState` class represents the state of the optimization process. It maintains information about the graph being optimized, tracks variable replacements, and provides utilities for pass implementation.

Sources: [src/gopt/impl/framework.cpp:243-423]()

### SubGraph and Rewriter

The `SubGraph` class represents a computational graph to be optimized. It provides methods for traversing the graph in topological order and accessing the nodes.

The `SubGraph::Rewriter` class handles variable replacements during optimization. It ensures that when a variable is replaced, all its uses are correctly updated.

```cpp
// Example of using SubGraph::Rewriter to replace variables
auto rewriter = opt_state.graph().make_rewriter();
rewriter.replace_var(src_var, dst_var, "optimization reason");
rewriter.apply_inplace();
```

Sources: [src/gopt/impl/framework.cpp:31-146](), [src/gopt/impl/framework.cpp:77-111]()

## Optimization Passes

MegEngine provides a variety of optimization passes that target different aspects of the computational graph. Here's a visual overview of the main categories:

```mermaid
flowchart TD
    subgraph "Optimization Passes"
        direction TB
        
        subgraph "Parameter Optimization"
            ParamRedistribute["ParamRedistributePass<br>Redistributes parameters across operations"]
            ParamFuse["ParamFusePass<br>Fuses parameter operations"]
            ParamMerge["ParamMergePass<br>Merges multiple device tensors"]
        end
        
        subgraph "Format Optimization"
            TensorReformat["TensorReformatPass<br>Base class for tensor format conversions"]
            EnableTensorCore["EnableTensorCorePass<br>Enables NVIDIA Tensor Cores"]
            EnableCHWN4["EnableCHWN4Pass<br>Converts to CHWN4 format"]
            EnableNCHW4["EnableNCHW4Pass<br>Converts to NCHW4 format"]
            PaddingChannel["PaddingChannelPass<br>Pads channels to alignment boundary"]
        end
        
        subgraph "Operator Fusion"
            FuseConvBias["FuseConvBiasNonlinPass<br>Fuses convolution, bias and activation"]
            FuseConvBiasZ["FuseConvBiasZPass<br>Fuses ConvBias with element-wise operations"]
            FuseTypecvt["FuseTypecvtElemwisePass<br>Fuses type conversion with element-wise operations"]
        end
        
        subgraph "Type Conversion"
            ConvertF32ToF16["ConvertF32ToF16Pass<br>Converts float32 to float16"]
            ConvertBatchNorm["ConvertBatchNormToElemwisePass<br>Converts batch norm to element-wise operations"]
        end
    end
    
    TensorReformat --> EnableTensorCore
    TensorReformat --> EnableCHWN4
    TensorReformat --> EnableNCHW4
```

Sources: [src/gopt/include/megbrain/gopt/inference.h:16-30](), [src/gopt/include/megbrain/gopt/inference.h:40-66](), [src/gopt/include/megbrain/gopt/inference.h:98-118](), [src/gopt/include/megbrain/gopt/inference.h:190-234]()

### Parameter Optimization Passes

#### ParamRedistributePass

This pass redistributes parameters to optimize computations. For example, it can transform `conv(x, w) * k` to `conv(x, w*k)`, which eliminates the multiplication operation.

```cpp
// Example of ParamRedistributePass application
SymbolVar y0 = opr::Convolution::make(x * k, w);  // Before: multiply then convolve
SymbolVar y1;
unpack_vector(
    gopt::GraphOptimizer{}
        .add_pass<gopt::ParamRedistributePass>()
        .apply({{y0}})
        .endpoint_vars(),
    y1);  // After: equivalent to convolve with scaled weights
```

Sources: [src/gopt/impl/inference.cpp:216-424](), [src/gopt/include/megbrain/gopt/inference.h:16-30]()

#### ParamFusePass

This pass fuses operations that only depend on compile-time constants. It evaluates these operations at compile-time and replaces them with the resulting constant values.

```cpp
// Example of ParamFusePass application
auto p0 = mkcvar("p0", {1}), p1 = mkcvar("p1", {1});
auto z0 = x * (p0 + p1) + x / (p0 + p1);  // Operations on constants
SymbolVar z1;
unpack_vector(
    gopt::GraphOptimizer{}
        .add_pass<gopt::ParamFusePass>()
        .apply({{z0}})
        .endpoint_vars(),
    z1);  // Constants operations evaluated at compile-time
```

Sources: [src/gopt/impl/inference.cpp:425-605](), [src/gopt/include/megbrain/gopt/inference.h:40-66]()

#### ParamMergePass

This pass merges multiple `SharedDeviceTensor` operations into a single `MultipleDeviceTensorHolder`, reducing the number of operators in the graph.

Sources: [src/gopt/impl/inference.cpp:45-95](), [src/gopt/include/megbrain/gopt/inference.h:190-194]()

### Format Optimization Passes

#### TensorReformatPass

This is the base class for passes that convert tensor formats to optimize performance on specific hardware platforms.

Sources: [src/gopt/impl/tensor_reformat.cpp:49-187](), [src/gopt/include/megbrain/gopt/inference.h:209-234]()

#### EnableTensorCorePass

This pass converts tensors to the NCHWc32 format to enable NVIDIA Tensor Cores, which can significantly accelerate computation on supported GPUs.

```cpp
// Example of EnableTensorCorePass
SymbolVarArray optimize_with_tensorcore(const SymbolVarArray& vars) {
    return gopt::GraphOptimizer{}
        .add_pass<gopt::EnableTensorCorePass>()
        .apply({vars})
        .endpoint_vars();
}
```

Sources: [src/gopt/impl/tensor_reformat.cpp:189-621](), [src/gopt/include/megbrain/gopt/inference.h:239-249]()

#### EnableCHWN4Pass

This pass converts tensors to the CHWNc4 format, which can improve performance on NVIDIA GPUs by better utilizing the cache hierarchy.

Sources: [src/gopt/impl/tensor_reformat.cpp:623-706](), [src/gopt/include/megbrain/gopt/inference.h:255-264]()

#### EnableNCHW4Pass

This pass converts tensors to the NCHWc4 format, which is optimized for 4-channel tensor operations on CUDA devices.

Sources: [src/gopt/include/megbrain/gopt/inference.h:269-277]()

#### PaddingChannelPass

This pass pads tensor channels to specific alignment boundaries (like 4, 8, or 32), which can improve memory access patterns and vectorization on certain hardware.

```cpp
// Example of PaddingChannelPass
auto options = gopt::OptimizeForInferenceOptions{};
options.enable_nchw44();  // This will enable channel padding to multiple of 4
SymbolVar y_opt;
unpack_vector(gopt::optimize_for_inference({y}, options), y_opt);
```

Sources: [src/gopt/impl/padding_channel.cpp:37-181](), [src/gopt/test/padding_channel.cpp:63-140]()

### Operator Fusion Passes

#### FuseConvBiasNonlinPass

This pass fuses convolution, bias addition, and activation operations into a single operation, which can reduce memory bandwidth requirements and improve performance.

Sources: [src/gopt/include/megbrain/gopt/inference.h:132-137]()

#### FuseConvBiasZPass

This pass fuses `ConvBias` operations with element-wise operations, further reducing memory bandwidth requirements.

Sources: [src/gopt/include/megbrain/gopt/inference.h:142-146]()

#### FuseTypecvtElemwisePass

This pass fuses type conversion operations with element-wise operations, reducing memory bandwidth requirements and improving performance.

Sources: [src/gopt/include/megbrain/gopt/inference.h:199-203]()

### Type Conversion Passes

#### ConvertF32ToF16Pass

This pass converts operations from float32 to float16 precision, which can significantly reduce memory usage and potentially improve performance on hardware with float16 support.

```cpp
// Example of ConvertF32ToF16Pass
auto options = gopt::OptimizeForInferenceOptions{};
options.enable_f16_io_comp();  // This will enable float16 computation
SymbolVar y_opt;
unpack_vector(gopt::optimize_for_inference({y}, options), y_opt);
```

Sources: [src/gopt/impl/inference.cpp:608-685](), [src/gopt/include/megbrain/gopt/inference.h:71-93]()

#### ConvertBatchNormToElemwisePass

This pass converts batch normalization operations to equivalent element-wise operations, which can be more efficient for inference.

Sources: [src/gopt/include/megbrain/gopt/inference.h:123-128]()

## Algorithm Selection

MegEngine uses an algorithm selection mechanism to choose the most efficient implementation for each operation based on the specific inputs and hardware.

```mermaid
flowchart TB
    subgraph "Algorithm Selection Process"
        Input["Operation and Input Shapes"]
        Cache["Algorithm Cache<br>Check for cached algorithm"]
        Profiling["Profile Algorithms<br>Measure performance of candidates"]
        Heuristic["Heuristic Selection<br>Based on operation properties"]
        Selection["Algorithm Selection<br>Choose fastest or most efficient"]
        Output["Selected Algorithm and Workspace Size"]
    end
    
    Input --> Cache
    Cache -- "Cache Hit" --> Output
    Cache -- "Cache Miss" --> Strategy
    
    subgraph "Selection Strategy"
        Strategy["Determine Strategy<br>Based on ExecutionPolicy"]
        Strategy -- "PROFILE" --> Profiling
        Strategy -- "HEURISTIC" --> Heuristic
    end
    
    Profiling --> Selection
    Heuristic --> Selection
    Selection --> Output
```

Sources: [src/opr/impl/search_policy/algo_chooser.cpp:22-95](), [src/opr/include/megbrain/opr/search_policy/algo_chooser.h:40-56]()

### AlgoChooser

The `AlgoChooser` template class handles algorithm selection for operations. It supports caching, profiling, and heuristic-based selection.

```cpp
// Example of algorithm selection setup
size_t workspace = AlgoChooser<megdnn::ConvolutionForward>::setup_algo(
    {input_layout, filter_layout, output_layout},
    megdnn_opr, this, allow_weight_preprocess);
```

The algorithm selection process involves:
1. Checking if the algorithm is already cached for the given input shapes
2. If not cached, determining the selection strategy (profile, heuristic, etc.)
3. Selecting the algorithm based on the strategy
4. Caching the selected algorithm for future use

Sources: [src/opr/impl/search_policy/algo_chooser.cpp:22-95](), [src/opr/include/megbrain/opr/search_policy/algo_chooser.h:40-56]()

### ExecutionPolicy

The `ExecutionPolicy` struct controls how algorithms are selected. It includes:

- `strategy`: Selection strategy (PROFILE, HEURISTIC, REPRODUCIBLE)
- `workspace_limit`: Maximum workspace size allowed
- `algo`: Pre-selected algorithm (if any)

```cpp
// Example of modifying the execution policy
void modify_opr_algo_strategy_inplace(
    const VarNodeArrayView& dest_vars,
    opr::mixin::AlgoChooserHelper::ExecutionPolicy::Strategy strategy) {
    // Apply the given strategy to all operations in dest_vars
}
```

Sources: [src/gopt/impl/inference.cpp:152-186]()

### Weight Preprocessing

For operations like convolution, MegEngine can preprocess weights to optimize execution. This is handled by the `WeightPreprocessExecutor` mixin.

```cpp
// Example of weight preprocessing for convolution
void ConvolutionForward::scn_do_execute_preprocess() {
    megdnn_opr()->exec_preprocess(
        input(0)->layout(), input(1)->dev_tensor().as_megdnn(), output(0)->layout(),
        preprocessed_filter(),
        intl::get_megdnn_workspace_from_var(output().back()));
}
```

Sources: [src/opr/impl/dnn/convolution.cpp:195-354]()

## Optimizing for Inference

MegEngine provides specialized optimizations for inference through the `optimize_for_inference` function.

```mermaid
flowchart LR
    subgraph "Inference Optimization Pipeline"
        Input["Input Model"]
        ParamOpt["Parameter Optimization<br>Redistribute, Fuse, Merge"]
        FormatOpt["Format Optimization<br>Tensor format conversion"]
        FusionOpt["Operator Fusion<br>Fuse operations"]
        TypeOpt["Type Optimization<br>FP32->FP16 conversion"]
        Output["Optimized Model"]
    end
    
    Input --> ParamOpt --> FormatOpt --> FusionOpt --> TypeOpt --> Output
```

Sources: [src/gopt/impl/inference.cpp:101-108](), [src/gopt/include/megbrain/gopt/inference.h:321-341]()

### OptimizeForInferenceOptions

The `OptimizeForInferenceOptions` class provides control over which optimizations are applied during inference optimization.

Key options include:

- `enable_f16_io_comp()`: Enable float16 I/O computation
- `enable_f16_io_f32_comp()`: Enable float16 I/O with float32 computation
- `enable_nchw4()`: Enable NCHW4 tensor format
- `enable_nchw44()`: Enable NCHW44 tensor format
- `enable_nchw44_dot()`: Enable NCHW44_DOT tensor format for ARM dot product instructions
- `enable_nchw88()`: Enable NCHW88 tensor format
- `enable_nhwcd4()`: Enable NHWCD4 tensor format
- `enable_fuse_conv_bias_nonlinearity()`: Enable fusion of conv + bias + activation
- `enable_fuse_conv_bias_with_z()`: Enable fusion of conv + bias + z operations

Example usage:
```cpp
// Optimize for inference with specific options
auto options = gopt::OptimizeForInferenceOptions{};
options.enable_f16_io_comp();  // Use float16 for computation
options.enable_nchw4();        // Use NCHW4 tensor format
options.enable_fuse_conv_bias_nonlinearity(); // Fuse conv+bias+activation
SymbolVar optimized_model;
unpack_vector(gopt::optimize_for_inference({original_model}, options), 
              optimized_model);
```

Sources: [src/gopt/include/megbrain/gopt/inference.h:321-446]()

## Hardware-Specific Optimizations

MegEngine provides optimizations tailored to specific hardware platforms.

### NVIDIA GPU Optimizations

1. **Tensor Cores** - Enabled through `EnableTensorCorePass`, which converts tensors to NCHWc32 format
2. **CHWN4 Format** - Enabled through `EnableCHWN4Pass`, optimized for NVIDIA GPUs
3. **CUDA Algorithm Selection** - Profiles and selects the best CUDA kernels for operations

Sources: [src/gopt/impl/tensor_reformat.cpp:189-621](), [src/gopt/impl/tensor_reformat.cpp:623-706]()

### ARM CPU Optimizations

1. **NCHW44_DOT Format** - Enabled through `EnableNchw44DotPass`, optimized for ARM dot product instructions
2. **Channel Padding** - Aligns channels to architecture-specific boundaries for better vectorization

Sources: [src/gopt/include/megbrain/gopt/inference.h:311-319]()

## Optimization in Practice

To optimize a model using MegEngine's optimization system:

1. Create an instance of `OptimizeForInferenceOptions` and enable desired optimizations
2. Call `gopt::optimize_for_inference()` with the model and options
3. Use the optimized model for inference

```cpp
// Complete example of model optimization
SymbolVar original_model = /* your model */;

// Configure optimization options
auto options = gopt::OptimizeForInferenceOptions{};
options.enable_f16_io_comp();  // Use float16 computation
options.enable_nchw4();        // Use NCHW4 tensor format
options.enable_fuse_conv_bias_nonlinearity(); // Fuse operations

// Apply optimizations
SymbolVar optimized_model;
unpack_vector(gopt::optimize_for_inference({original_model}, options), 
              optimized_model);

// Compile and execute the optimized model
auto func = optimized_model.node()->owner_graph()->compile({optimized_model});
func->execute();
```

Sources: [src/gopt/test/inference.cpp:862-913]()

## Performance Considerations

When using MegEngine's optimization system, consider:

1. **Memory-Computation Tradeoffs** - Some optimizations (like algorithm selection) may use more memory for faster computation
2. **Precision Tradeoffs** - Float16 operations may be faster but less precise than float32
3. **Target Hardware** - Different optimizations are effective on different hardware platforms
4. **Model Characteristics** - Some optimizations are more effective for certain types of models

Sources: [src/gopt/impl/inference.cpp:130-150](), [src/opr/impl/search_policy/algo_chooser.cpp:49-52]()

---

