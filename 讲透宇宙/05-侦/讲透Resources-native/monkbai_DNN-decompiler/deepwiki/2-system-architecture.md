<!-- source: DeepWiki mcp.deepwiki.com · repo monkbai/DNN-decompiler · page 2 System Architecture · fetched 2026-11-16 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [artifact-appendix-badges.pdf](artifact-appendix-badges.pdf)
- [config.py](config.py)
- [explain.py](explain.py)
- [mem_slices.py](mem_slices.py)
- [operator_inference/AE/accuracy.py](operator_inference/AE/accuracy.py)
- [operator_inference/AE/run_accuracy.py](operator_inference/AE/run_accuracy.py)
- [operator_inference/AE/transform.json](operator_inference/AE/transform.json)
- [operator_inference/README.md](operator_inference/README.md)
- [operator_inference/data_loader.py](operator_inference/data_loader.py)
- [operator_inference/engine.py](operator_inference/engine.py)
- [operator_inference/models.py](operator_inference/models.py)
- [operator_inference/utils.py](operator_inference/utils.py)
- [pin_tools.py](pin_tools.py)
- [se_engine.py](se_engine.py)
- [trace_filter.py](trace_filter.py)
- [utils.py](utils.py)

</details>



This page provides a comprehensive overview of BTD's architecture - a system designed to decompile Deep Neural Network (DNN) executables compiled by frameworks like TVM, Glow, and NNFusion. BTD extracts full model specifications including operator types, network topology, dimensions, and parameters to recreate functional models that closely match the original.

For detailed usage instructions, see [Usage Guide](#3). For technical implementation details, see [Technical Details](#4). For information about supported models and compilers, see [Supported Models and Compilers](#5).

## High-Level Architecture

BTD employs a multi-stage decompilation pipeline combined with machine learning techniques to reverse-engineer DNN executables.

```mermaid
flowchart TD
    subgraph "BTD System Architecture"
        direction LR
        
        input["DNN Executable"]
        
        subgraph decompilation["Core Decompilation Pipeline"]
            pin["Dynamic Instrumentation (PIN Tools)"]
            filter["Trace Filtering"]
            symex["Symbolic Execution"]
            shape["Shape Recovery"]
            param["Parameter Extraction"]
            
            pin --> filter
            filter --> symex
            symex --> shape
            shape --> param
        end
        
        subgraph inference["Operator Inference"]
            disasm["Disassembled Functions"] 
            model["Attention Neural Network"]
            predict["Operator Type Prediction"]
            
            disasm --> model
            model --> predict
        end
        
        subgraph reconstruction["Model Rebuilding"]
            topo["Network Topology"]
            dims["Layer Dimensions"]
            weights["Parameters (Weights/Biases)"]
            pytorch["PyTorch Model Generation"]
            
            topo --> pytorch
            dims --> pytorch
            weights --> pytorch
        end
        
        input --> pin
        input --> disasm
        
        predict -.-> shape
        param --> weights
        shape --> dims
        symex --> topo
        
        pytorch --> output["Rebuilt Functional Model"]
    end
```

Sources: [README.md:5-13](), [utils.py:10-20]()

## Decompilation Workflow

BTD follows a systematic workflow to transform compiled executables back into high-level model specifications:

```mermaid
sequenceDiagram
    participant Executable as DNN Executable
    participant PIN as PIN Tools
    participant Filter as Trace Filter
    participant SymEx as Symbolic Engine
    participant Shape as Shape Recovery
    participant Inference as Operator Inference
    participant Rebuild as Model Rebuilding
    
    Executable->>PIN: Binary instrumentation
    PIN->>Filter: Execute and log traces
    Filter->>SymEx: Filter and process traces
    SymEx->>Shape: Generate symbolic expressions
    
    Executable->>Inference: Extract function assembly
    Inference->>Shape: Predict operator types
    
    Shape->>Shape: Recover dimensions
    Shape->>Rebuild: Extract parameters
    Shape->>Rebuild: Generate dimension metadata
    SymEx->>Rebuild: Produce topology list
    
    Rebuild->>Rebuild: Construct PyTorch model
    Rebuild->>Rebuild: Validate against original
```

Sources: [pin_tools.py:119-147](), [trace_filter.py:146-182](), [se_engine.py:168-199](), [utils.py:562-680]()

## Core Components

BTD consists of three primary subsystems: the core decompilation pipeline, operator inference system, and model rebuilding mechanism.

### 1. Core Decompilation Pipeline

The decompilation pipeline extracts the network structure, dimensions, and parameters from binaries:

```mermaid
flowchart LR
    subgraph "Core Decompilation Pipeline"
        direction TB
        
        utils["utils.py<br/>Core orchestration & utilities"]
        
        pin["pin_tools.py<br/>Intel PIN interfaces"]
        
        trace["trace_filter.py<br/>Reverse taint analysis"]
        
        se["se_engine.py<br/>Symbolic execution engine"]
        
        explain["explain.py<br/>Shape recovery heuristics"]
        
        mem["mem_slices.py<br/>Memory region analysis"]
        
        utils -->|"instrumentation<br/>calls"| pin
        utils -->|"filtering<br/>requests"| trace
        utils -->|"symbolic<br/>execution"| se
        utils -->|"shape<br/>recovery"| explain
        explain -->|"memory region<br/>analysis"| mem
        se -->|"symbolic<br/>expressions"| explain
    end
```

Key responsibilities of each component:

- **Dynamic Instrumentation**: Uses Intel PIN to generate execution traces of the binary, instrumenting function calls, memory operations, and instructions.
- **Trace Filtering**: Applies reverse taint analysis to identify relevant instructions and reduce trace size.
- **Symbolic Execution**: Analyzes filtered traces to understand the computation logic and generate symbolic expressions.
- **Shape Recovery**: Applies heuristics to infer tensor shapes and operator dimensions.
- **Parameter Extraction**: Identifies and extracts weights and biases from memory regions.

Sources: [pin_tools.py:101-117](), [utils.py:65-134](), [trace_filter.py:16-47](), [se_engine.py:169-399](), [explain.py:5-89](), [mem_slices.py:9-136]()

### 2. Operator Inference System

The operator inference system identifies DNN operator types from disassembled functions:

```mermaid
flowchart LR
    subgraph "Operator Inference System"
        direction TB
        
        data["data_loader.py<br/>Load assembly functions"]
        
        bpe["fastBPE<br/>Tokenize assembly code"]
        
        model["models.py<br/>Attention neural network"]
        
        engine["engine.py<br/>Train & inference pipeline"]
        
        utils["utils.py<br/>Preprocessing & helpers"]
        
        data --> bpe
        bpe --> model
        model --> engine
        utils --> data
        utils --> engine
        
        engine --> results["Operator type predictions"]
    end
```

This system employs a neural network approach:

- **Data Loader**: Manages datasets of assembly code and operator labels.
- **BPE Tokenization**: Applies byte-pair encoding to tokenize assembly code.
- **Attention Model**: Uses an LSTM with attention mechanism to identify important patterns in assembly.
- **Training & Inference**: Handles model training and prediction of operator types.

Sources: [operator_inference/README.md:5-99](), [operator_inference/engine.py:14-174](), [operator_inference/models.py:8-95](), [operator_inference/data_loader.py:19-103]()

### 3. Model Rebuilding

The model rebuilding system constructs functional PyTorch models from decompilation results:

```mermaid
flowchart TD
    subgraph "Model Rebuilding"
        direction TB
        
        topo["topo_list.json<br/>Network topology"]
        meta["meta_data.json<br/>Layer dimensions"]
        params["*.weights_*.json<br/>Parameter values"]
        
        pytorch["PyTorch model construction"]
        
        validation["Validation against original"]
        
        topo --> pytorch
        meta --> pytorch
        params --> pytorch
        
        pytorch --> validation
        validation --> final["Functional neural network"]
    end
```

The rebuilding process involves:

- **Network Topology**: Reconstructing layer connectivity from `topo_list.json`
- **Layer Dimensions**: Applying dimensions from `meta_data.json`
- **Parameters**: Loading weights and biases from parameter JSON files
- **Model Validation**: Comparing outputs with the original executable

Sources: [README.md:110-121](), [README.md:183-194]()

## Data Formats and Exchange

BTD uses several intermediate formats for data exchange between components:

| Format | Purpose | Contents |
|--------|---------|----------|
| `topo_list.json` | Network topology | Graph structure with nodes representing operators and edges representing data flow |
| `meta_data.json` | Dimension information | Operator dimensions, strides, padding, and other attributes |
| `*.weights_*.json` | Parameter values | Weights and biases extracted from the executable |
| Execution traces | Behavior analysis | Recorded instruction execution with memory operations |
| Filtered traces | Relevant instructions | Trace subset focused on computation logic |
| Symbolic expressions | Computation logic | Mathematical representations of memory operations |

Sources: [README.md:113-178]()

## Supported Compilers and Optimizations

BTD handles various compiler configurations and optimization levels:

```mermaid
flowchart TD
    subgraph "Compiler Support"
        direction LR
        
        executable["DNN Executable"]
        
        subgraph "TVM"
            tvm_v07["TVM v0.7"]
            tvm_v08["TVM v0.8"]
            tvm_v09["TVM v0.9.dev"]
            
            subgraph "Optimization"
                opt_O0["Optimization O0<br/>(None)"]
                opt_O3["Optimization O3<br/>(High)"]
            end
            
            tvm_v07 --- opt_O0
            tvm_v07 --- opt_O3
            tvm_v08 --- opt_O0
            tvm_v08 --- opt_O3
            tvm_v09 --- opt_O0
            tvm_v09 --- opt_O3
        end
        
        subgraph "Glow"
            glow_2020["Glow 2020"]
            glow_2021["Glow 2021"]
            glow_2022["Glow 2022"]
        end
        
        executable --- TVM
        executable --- Glow
    end
```

BTD employs different strategies for each compiler and optimization level, handling compiler-specific patterns and optimizations such as operator fusion and memory layout transformations.

Sources: [README.md:42-47](), [utils.py:110-131](), [utils.py:713-775]()

## Design Considerations

The BTD architecture incorporates several key design considerations:

1. **Modularity**: Clear separation between dynamic analysis, operator inference, and model rebuilding allows for targeted improvements.

2. **Compiler Adaptation**: Different handling for TVM and Glow compilers to accommodate compiler-specific patterns.

3. **Shape Recovery Heuristics**: Specialized algorithms for different operator types and memory layouts.

4. **Machine Learning for Inference**: Neural networks to identify operator types instead of relying solely on pattern matching.

5. **Validation Process**: Comparison of rebuilt model outputs with original executable outputs for correctness verification.

Sources: [README.md:23-46](), [utils.py:562-680](), [explain.py:308-502]()

## Execution Flow

The typical execution flow of BTD involves:

1. **Disassembly**: Extracting assembly functions from the executable
2. **Dynamic Analysis**: Running the executable with instrumentation to collect traces
3. **Trace Filtering**: Reducing trace size through reverse taint analysis
4. **Symbolic Execution**: Analyzing filtered traces to understand computation
5. **Operator Inference**: Identifying operator types from disassembled functions
6. **Shape Recovery**: Determining dimensions of tensors and operators
7. **Parameter Extraction**: Extracting weights and biases
8. **Model Rebuilding**: Constructing a functional PyTorch model
9. **Validation**: Comparing outputs with the original executable

Sources: [README.md:108-194]()

---

