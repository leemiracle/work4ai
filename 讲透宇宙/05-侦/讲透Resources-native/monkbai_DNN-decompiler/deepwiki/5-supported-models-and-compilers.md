<!-- source: DeepWiki mcp.deepwiki.com · repo monkbai/DNN-decompiler · page 5 Supported Models and Compilers · fetched 2026-11-16 -->

# Supported Models and Compilers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [artifact-appendix-badges.pdf](artifact-appendix-badges.pdf)
- [decompile_eval.sh](decompile_eval.sh)
- [evaluation/fasttext_embedding_tvm_v07_O0/embedding_tvmO0_decompile.py](evaluation/fasttext_embedding_tvm_v07_O0/embedding_tvmO0_decompile.py)
- [evaluation/fasttext_embedding_tvm_v07_O0/embedding_tvmO0_rebuild.py](evaluation/fasttext_embedding_tvm_v07_O0/embedding_tvmO0_rebuild.py)
- [evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_decompile.py](evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_decompile.py)
- [evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_rebuild.py](evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_rebuild.py)
- [evaluation/shufflenet_tvm_v07_O0/shufflenet_tvm_O0_decompile.py](evaluation/shufflenet_tvm_v07_O0/shufflenet_tvm_O0_decompile.py)
- [evaluation/vgg16_tvm_v07_O0/vgg16_tvm_O0_decompile.py](evaluation/vgg16_tvm_v07_O0/vgg16_tvm_O0_decompile.py)
- [evaluation/vgg16_tvm_v07_O0/vgg16_tvm_O0_rebuild.py](evaluation/vgg16_tvm_v07_O0/vgg16_tvm_O0_rebuild.py)
- [operator_inference/AE/accuracy.py](operator_inference/AE/accuracy.py)
- [operator_inference/AE/run_accuracy.py](operator_inference/AE/run_accuracy.py)
- [operator_inference/AE/transform.json](operator_inference/AE/transform.json)
- [operator_inference/engine.py](operator_inference/engine.py)
- [statistic.py](statistic.py)

</details>



This page documents the neural network models and compiler frameworks supported by the BTD decompilation system. BTD is designed to analyze and decompile x86 DNN executables, extracting the original model specifications, network topology, layer dimensions, and parameters. For details about the overall decompilation process, see [Core Decompilation Pipeline](#2.1).

## Overview

BTD supports multiple deep learning models compiled with various versions and optimization levels of modern DNN compilers, demonstrating its robustness across different compilation patterns and optimization strategies.

```mermaid
graph LR
    subgraph "Supported Compiler Frameworks"
        TVM["TVM Compiler<br>Versions: v0.7, v0.8, v0.9.dev<br>Optimizations: O0, O3"]
        Glow["Glow Compiler<br>Versions: 2020, 2021, 2022"]
        NNFusion["NNFusion<br>(Limited Support)"]
    end
    
    subgraph "Supported Models"
        CV["Computer Vision Models"]
        NLP["NLP Models"]
        
        CV --> ResNet["ResNet18"]
        CV --> VGG["VGG16"]
        CV --> MobileNet["MobileNet v2"]
        CV --> EfficientNet["EfficientNet Lite4"]
        CV --> Inception["Inception v1"]
        CV --> ShuffleNet["ShuffleNet v2"]
        
        NLP --> FastText["FastText Embedding"]
    end
    
    TVM -.-> Models["Model Exectuables"]
    Glow -.-> Models
    NNFusion -.-> Models
    
    Models --> BTD["BTD Decompiler"]
```

Sources: [README.md:43-48](), [decompile_eval.sh]()

## Supported Neural Network Models

BTD's decompilation capabilities have been evaluated on 7 popular neural network architectures, ranging from large models like VGG16 to optimized efficient models like MobileNet and ShuffleNet.

| Model | Type | Architecture Characteristics | Notes |
|-------|------|------------------------------|-------|
| ResNet18 | CV | Residual connections, batch normalization | Challenges with dimension inference |
| VGG16 | CV | Deep sequential architecture | High parameter count |
| MobileNet v2 | CV | Depthwise separable convolutions | Optimized for mobile devices |
| EfficientNet Lite4 | CV | Compound scaling, inverted residuals | Highly optimized architecture |
| Inception v1 | CV | Parallel convolutional filters | Also known as GoogLeNet |
| ShuffleNet v2 | CV | Channel shuffle operations | Optimized for edge devices |
| FastText Embedding | NLP | Word embeddings | Simpler architecture than vision models |

Each model presents different decompilation challenges due to their unique architectural features.

Sources: [README.md:43-48](), [decompile_eval.sh](), [statistic.py:22-149]()

## Supported Compilers

### TVM Support

TVM (Tensor Virtual Machine) is an open-source deep learning compiler framework designed to optimize model execution across diverse hardware platforms.

#### TVM Versions

BTD supports three versions of TVM with different optimization levels:

```mermaid
graph TD
    TVM["TVM Compiler"]
    TVM --> TVMv07["TVM v0.7"]
    TVM --> TVMv08["TVM v0.8"]
    TVM --> TVMv09["TVM v0.9.dev"]
    
    TVMv07 --> TVMv07O0["Optimization Level O0<br>(No optimization)"]
    TVMv07 --> TVMv07O3["Optimization Level O3<br>(High optimization)"]
    
    TVMv08 --> TVMv08O0["Optimization Level O0<br>(No optimization)"]
    TVMv08 --> TVMv08O3["Optimization Level O3<br>(High optimization)"]
    
    TVMv09 --> TVMv09O0["Optimization Level O0<br>(No optimization)"]
    TVMv09 --> TVMv09O3["Optimization Level O3<br>(High optimization)"]
```

#### TVM Optimization Levels

1. **O0 (No optimization)**
   - Function boundaries are clearly defined
   - Operator patterns are more easily recognizable
   - One-to-one mapping between operators and functions
   - Easier to decompile but less efficient code

2. **O3 (High optimization)**
   - Aggressive function inlining
   - Operator fusion
   - Loop optimizations
   - Memory layout optimizations
   - More challenging to decompile due to complex patterns

TVM binaries compiled with high optimization levels (O3) present additional challenges for decompilation, particularly in identifying operator boundaries and recovering the original network topology.

Sources: [decompile_eval.sh:124-203](), [decompile_eval.sh:202-276](), [decompile_eval.sh:279-353](), [operator_inference/AE/run_accuracy.py:5-7]()

### Glow Support

Glow (Graph Lowering) is a compiler for neural network hardware accelerators developed by Facebook.

#### Glow Versions

BTD supports three major releases of Glow:

```mermaid
graph TD
    Glow["Glow Compiler"]
    Glow --> Glow2020["Glow 2020"]
    Glow --> Glow2021["Glow 2021"]
    Glow --> Glow2022["Glow 2022"]
```

#### Glow Compilation Characteristics

- Function naming convention: Uses `libjit_` prefix for operator implementations
- Memory management: Different approach to memory allocation compared to TVM
- Operator implementation: More specialized operator implementations
- Optimization patterns: Different fusion strategies from TVM

Glow employs different optimization strategies than TVM, requiring specialized handling in BTD's decompilation pipeline.

Sources: [decompile_eval.sh:9-46](), [decompile_eval.sh:48-83](), [decompile_eval.sh:86-121](), [operator_inference/AE/transform.json]()

### NNFusion Support

NNFusion is a Microsoft-developed compiler framework for deep neural networks.

NNFusion-compiled executables are described in the BTD documentation as "easier" to decompile because they contain wrapper functions to invoke target operator implementations in kernel libraries. For this reason, the evaluation focuses primarily on the more challenging TVM and Glow compilers.

Sources: [README.md:47]()

## Compilation Statistics

The following table summarizes the characteristics of compiled DNN executables by compiler and model:

| Compiler | Model | Avg. Func Count | Avg. ASM Instructions |
|----------|-------|----------------|----------------------|
| TVM-O0   | VGG16 | ~77 | ~68,000 |
| TVM-O0   | ResNet18 | ~64 | ~46,000 |
| TVM-O0   | MobileNet v2 | ~97 | ~53,000 |
| TVM-O3   | VGG16 | ~22 | ~32,000 |
| TVM-O3   | ResNet18 | ~21 | ~24,000 |
| TVM-O3   | MobileNet v2 | ~27 | ~25,000 |
| Glow     | VGG16 | ~42 | ~39,000 |
| Glow     | ResNet18 | ~50 | ~42,000 |
| Glow     | MobileNet v2 | ~55 | ~46,000 |

These statistics highlight the impact of compiler optimization on code complexity. TVM-O3 produces significantly fewer functions than TVM-O0 due to function inlining and operator fusion, making decompilation more challenging.

Sources: [statistic.py:23-149]()

## Operator Type Recognition

BTD includes a machine learning-based operator inference system to identify operator types from disassembled code. This approach can adapt to different compiler patterns and versions.

```mermaid
graph LR
    subgraph "Operator Inference System"
        direction TB
        
        Assembly["Disassembled <br>Function Code"]
        Tokenize["BPE Tokenization"]
        Embedding["Embedding Layer"]
        Attention["Attention Model"]
        Classifier["Multi-label Classifier"]
        Prediction["Operator Type Prediction"]
        
        Assembly --> Tokenize
        Tokenize --> Embedding
        Embedding --> Attention
        Attention --> Classifier
        Classifier --> Prediction
    end
    
    subgraph "Supported Operator Types"
        direction TB
        
        Conv["conv2d"]
        Pool["max_pool2d/<br>avg_pool2d"]
        BN["batch_norm"]
        Activation["relu/clip"]
        MatMul["matmul/dense"]
        Add["add/bias_add"]
        Concat["concatenate"]
        Reshape["reshape"]
        
        Conv --- Pool
        Pool --- BN
        BN --- Activation
        Activation --- MatMul
        MatMul --- Add
        Add --- Concat
        Concat --- Reshape
    end
```

The operator inference system handles equivalent operations that may be named differently across compilers. The transformation mapping is defined in `transform.json`.

Examples of equivalent operations:
- TVM-O0: `global_avg_pool2d` → `avg_pool2d`
- TVM-O3: `multiply` → `conv2d` (in certain fusion patterns)
- Glow: `batchedadd` → `elementadd`

Sources: [operator_inference/engine.py:14-176](), [operator_inference/AE/transform.json](), [operator_inference/AE/accuracy.py:111-162]()

## Decompilation and Rebuilding Process

For each supported model and compiler combination, BTD follows a systematic decompilation and rebuilding process:

```mermaid
flowchart TD
    subgraph "Model-Specific Decompilation"
        Disassembly["Disassembly of Model Functions"]
        Tracing["Execution Tracing"]
        Filtering["Trace Filtering"]
        ShapeInference["Shape Inference"]
        ParameterExtraction["Parameter Extraction"]
        ModelRebuilding["PyTorch Model Rebuilding"]
        
        Disassembly --> Tracing
        Tracing --> Filtering
        Filtering --> ShapeInference
        ShapeInference --> ParameterExtraction
        ParameterExtraction --> ModelRebuilding
    end
    
    ModelRebuilding --> Verification["Verification with Same Input"]
    
    JSON1["topo_list.json<br>Network Topology"]
    JSON2["meta_data.json<br>Layer Dimensions"]
    JSON3["params_*.json<br>Model Parameters"]
    
    ModelRebuilding --> JSON1
    ModelRebuilding --> JSON2
    ModelRebuilding --> JSON3
```

The decompilation process extracts three key types of information:
1. Network topology (saved as `topo_list.json`)
2. Layer dimensions (saved as `meta_data.json`)
3. Model parameters (saved as various parameter JSON files)

This information is then used to rebuild a functionally equivalent PyTorch model.

Sources: [evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_decompile.py:37-195](), [evaluation/vgg16_tvm_v07_O0/vgg16_tvm_O0_rebuild.py:30-136](), [evaluation/fasttext_embedding_tvm_v07_O0/embedding_tvmO0_decompile.py:12-102]()

## Evaluation Matrix

The BTD evaluation covers a comprehensive matrix of 63 different model-compiler combinations (7 models × 9 compiler configurations):

| Model | Glow 2020 | Glow 2021 | Glow 2022 | TVM v0.7 O0 | TVM v0.7 O3 | TVM v0.8 O0 | TVM v0.8 O3 | TVM v0.9 O0 | TVM v0.9 O3 |
|-------|-----------|-----------|-----------|-------------|-------------|-------------|-------------|-------------|-------------|
| ResNet18 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| VGG16 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| MobileNet v2 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| EfficientNet | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Inception v1 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| ShuffleNet v2 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| FastText | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |

All 63 combinations can be successfully decompiled and rebuilt, though some (particularly ResNet18 with TVM) require manual fixing of certain shape parameters.

Sources: [decompile_eval.sh:9-353](), [README.md:184-194]()

## Compiler-Specific Considerations

### TVM-Specific Challenges

1. **Operator Fusion**: TVM-O3 aggressively fuses operators, making it difficult to identify individual operator boundaries.
2. **Memory Layout Optimization**: TVM applies memory layout transformations that complicate parameter extraction.
3. **Inlining**: Function inlining removes clear boundaries between operators.

### Glow-Specific Challenges

1. **Specialized Implementations**: Glow uses specialized operator implementations with the `libjit_` prefix.
2. **Different Optimization Patterns**: Glow's optimization strategies differ from TVM, requiring different handling.
3. **Year-to-Year Changes**: Different versions of Glow (2020, 2021, 2022) show evolutionary changes in compilation patterns.

Sources: [README.md:47](), [operator_inference/AE/transform.json]()

## Limitations and Special Cases

1. **ResNet18 Shape Recovery**: ResNet18 models sometimes require manual fixing of shapes, as mentioned in the decompilation code for ResNet18 TVM v0.7 O0.

2. **Operator Naming Inconsistencies**: Different compilers use different names for equivalent operations, requiring a transformation mapping to standardize operator types.

3. **NNFusion**: While mentioned in the repository, NNFusion-compiled executables are not the focus of the evaluation as they are considered easier to decompile due to their wrapper function structure.

Sources: [evaluation/resnet18_tvm_v07_O0/resnet18_tvm_O0_decompile.py:218-225](), [README.md:47](), [operator_inference/AE/transform.json]()

---

